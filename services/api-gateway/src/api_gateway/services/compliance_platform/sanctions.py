"""AML sanctions and PEP screening — OFAC, EU consolidated, UN, UK HMT lists."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from aiops_shared.audit.event_types import AuditEventType
from aiops_shared.audit.models import ActorType, AuditEventCreate, AuditOutcome

from api_gateway.models.compliance_platform import ScreeningResult
from api_gateway.services.audit import AuditService

SEEDS_DIR = Path(__file__).resolve().parents[4] / "seeds"
SANCTIONS_FILE = SEEDS_DIR / "sanctions_lists.yaml"

MATCH_REVIEW_THRESHOLD = 0.85
MATCH_BLOCK_THRESHOLD = 0.95

# Built-in fallback entries when seed file is absent (tests / dev)
DEFAULT_LISTS: dict[str, list[dict[str, str]]] = {
    "OFAC_SDN": [
        {"name": "OSAMA BIN LADEN", "entity_type": "individual"},
        {"name": "AL-QAIDA", "entity_type": "organization"},
    ],
    "EU_CONSOLIDATED": [
        {"name": "VLADIMIR PUTIN", "entity_type": "individual"},
    ],
    "UN_SANCTIONS": [
        {"name": "TALIBAN", "entity_type": "organization"},
    ],
    "UK_HMT": [
        {"name": "ALEXEI NAVALNY", "entity_type": "individual"},
    ],
    "PEP": [
        {"name": "JANE PEP OFFICIAL", "entity_type": "individual", "role": "minister"},
    ],
}


def _normalize(value: str) -> str:
    return " ".join(value.upper().split())


def _jaro(s1: str, s2: str) -> float:
    if s1 == s2:
        return 1.0
    len1, len2 = len(s1), len(s2)
    if len1 == 0 or len2 == 0:
        return 0.0
    match_distance = max(len1, len2) // 2 - 1
    s1_matches = [False] * len1
    s2_matches = [False] * len2
    matches = 0
    transpositions = 0
    for i in range(len1):
        start = max(0, i - match_distance)
        end = min(i + match_distance + 1, len2)
        for j in range(start, end):
            if s2_matches[j] or s1[i] != s2[j]:
                continue
            s1_matches[i] = True
            s2_matches[j] = True
            matches += 1
            break
    if matches == 0:
        return 0.0
    k = 0
    for i in range(len1):
        if not s1_matches[i]:
            continue
        while not s2_matches[k]:
            k += 1
        if s1[i] != s2[k]:
            transpositions += 1
        k += 1
    return (
        matches / len1 + matches / len2 + (matches - transpositions / 2) / matches
    ) / 3.0


def jaro_winkler(s1: str, s2: str, *, prefix_scale: float = 0.1) -> float:
    s1n, s2n = _normalize(s1), _normalize(s2)
    jaro_score = _jaro(s1n, s2n)
    prefix = 0
    for c1, c2 in zip(s1n, s2n, strict=False):
        if c1 != c2:
            break
        prefix += 1
        if prefix == 4:
            break
    return jaro_score + prefix * prefix_scale * (1.0 - jaro_score)


def load_sanctions_lists() -> dict[str, list[dict[str, str]]]:
    if SANCTIONS_FILE.exists():
        data = yaml.safe_load(SANCTIONS_FILE.read_text()) or {}
        return data.get("lists", DEFAULT_LISTS)
    return DEFAULT_LISTS


def classify_match(score: float) -> str:
    if score >= MATCH_BLOCK_THRESHOLD:
        return "blocked"
    if score >= MATCH_REVIEW_THRESHOLD:
        return "review"
    return "clear"


class SanctionsScreeningService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditService(session)
        self._lists = load_sanctions_lists()

    async def screen_subject(
        self,
        *,
        subject_id: str,
        subject_name: str,
        screening_types: list[str] | None = None,
    ) -> dict[str, Any]:
        types = screening_types or ["sanctions", "pep"]
        matches: list[dict[str, Any]] = []
        overall_status = "clear"

        for list_name, entries in self._lists.items():
            screening_type = "pep" if list_name == "PEP" else "sanctions"
            if screening_type not in types:
                continue
            best_score = 0.0
            best_entry: str | None = None
            for entry in entries:
                score = jaro_winkler(subject_name, entry["name"])
                if score > best_score:
                    best_score = score
                    best_entry = entry["name"]
            if best_score >= MATCH_REVIEW_THRESHOLD:
                status = classify_match(best_score)
                row = ScreeningResult(
                    subject_id=subject_id,
                    subject_name=subject_name,
                    list_name=list_name,
                    matched_entry=best_entry,
                    match_score=round(best_score, 4),
                    screening_type=screening_type,
                    status=status,
                )
                self._session.add(row)
                matches.append(
                    {
                        "list_name": list_name,
                        "matched_entry": best_entry,
                        "match_score": round(best_score, 4),
                        "screening_type": screening_type,
                        "status": status,
                    }
                )
                if status == "blocked":
                    overall_status = "blocked"
                elif status == "review" and overall_status != "blocked":
                    overall_status = "review"

        await self._session.flush()
        activation_allowed = overall_status != "blocked"
        await self._audit.emit(
            AuditEventCreate(
                event_type=AuditEventType.AML_SANCTIONS_SCREENED,
                actor_type=ActorType.SYSTEM,
                actor_id="sanctions-screening",
                resource_type="user",
                resource_id=subject_id,
                outcome=AuditOutcome.SUCCESS if activation_allowed else AuditOutcome.FAILURE,
                metadata={
                    "subject_name": subject_name,
                    "overall_status": overall_status,
                    "match_count": len(matches),
                },
            )
        )
        return {
            "subject_id": subject_id,
            "subject_name": subject_name,
            "overall_status": overall_status,
            "activation_allowed": activation_allowed,
            "matches": matches,
            "screened_at": datetime.now(UTC).isoformat(),
        }

    async def handle_keycloak_user_created(self, event: dict[str, Any]) -> dict[str, Any]:
        user_id = event.get("userId") or event.get("id") or event.get("user_id", "")
        first = event.get("firstName") or event.get("first_name", "")
        last = event.get("lastName") or event.get("last_name", "")
        username = event.get("username", "")
        subject_name = " ".join(part for part in (first, last) if part).strip() or username
        subject_id = str(user_id or username)
        if not subject_id:
            raise ValueError("Keycloak user event missing user identifier")
        return await self.screen_subject(subject_id=subject_id, subject_name=subject_name)

    async def run_recurring_screening(self, *, subject_ids: list[str] | None = None) -> dict[str, Any]:
        query = select(ScreeningResult).order_by(ScreeningResult.screened_at.desc())
        if subject_ids:
            query = query.where(ScreeningResult.subject_id.in_(subject_ids))
        result = await self._session.execute(query)
        seen: set[str] = set()
        rescreened: list[dict[str, Any]] = []
        for row in result.scalars().all():
            if row.subject_id in seen:
                continue
            seen.add(row.subject_id)
            outcome = await self.screen_subject(
                subject_id=row.subject_id,
                subject_name=row.subject_name,
            )
            rescreened.append(outcome)
        return {"rescreened_count": len(rescreened), "results": rescreened}

    async def review_match(
        self, screening_id: str, *, reviewed_by: str, decision: str
    ) -> dict[str, Any]:
        from uuid import UUID

        result = await self._session.execute(
            select(ScreeningResult).where(ScreeningResult.id == UUID(screening_id))
        )
        row = result.scalar_one_or_none()
        if not row:
            raise KeyError(f"Screening result not found: {screening_id}")
        if decision not in ("clear", "blocked"):
            raise ValueError("decision must be clear or blocked")
        row.status = decision
        row.reviewed_by = reviewed_by
        return {
            "id": str(row.id),
            "subject_id": row.subject_id,
            "status": row.status,
            "reviewed_by": reviewed_by,
        }

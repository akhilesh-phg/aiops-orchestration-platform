"""Authentication service — Keycloak OIDC token exchange and JWT validation."""

from __future__ import annotations

import logging
import time
from typing import Any

import httpx
from jose import JWTError, jwt
from jose.backends import RSAKey

from api_gateway.config import settings

logger = logging.getLogger(__name__)

_jwks_cache: dict[str, Any] | None = None
_jwks_fetched_at: float = 0.0
JWKS_TTL_SECONDS = 300


class AuthService:
    """Handles login via Keycloak and RS256 JWT validation."""

    def __init__(self) -> None:
        self._token_url = (
            f"{settings.keycloak_url}/realms/{settings.keycloak_realm}"
            "/protocol/openid-connect/token"
        )
        self._logout_url = (
            f"{settings.keycloak_url}/realms/{settings.keycloak_realm}"
            "/protocol/openid-connect/logout"
        )

    async def login(
        self,
        username: str,
        password: str,
        client_id: str | None = None,
        client_secret: str | None = None,
    ) -> dict[str, Any]:
        """Exchange username/password for OIDC tokens (resource owner password grant)."""
        data = {
            "grant_type": "password",
            "client_id": client_id or settings.keycloak_login_client_id,
            "username": username,
            "password": password,
            "scope": "openid profile email",
        }
        secret = client_secret or settings.keycloak_login_client_secret
        if secret:
            data["client_secret"] = secret

        async with httpx.AsyncClient(timeout=30.0) as client:
            logger.info("Keycloak token URL: %s, client_id: %s", self._token_url, data["client_id"])
            resp = await client.post(self._token_url, data=data)
            if resp.status_code != 200:
                logger.warning(
                    "Keycloak login failed: status=%s body=%s",
                    resp.status_code,
                    resp.text[:500],
                )
                resp.raise_for_status()
            return resp.json()

    async def refresh_token(self, refresh_token: str) -> dict[str, Any]:
        data = {
            "grant_type": "refresh_token",
            "client_id": settings.keycloak_login_client_id,
            "refresh_token": refresh_token,
        }
        if settings.keycloak_login_client_secret:
            data["client_secret"] = settings.keycloak_login_client_secret

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(self._token_url, data=data)
            resp.raise_for_status()
            return resp.json()

    async def logout(self, refresh_token: str) -> None:
        data = {
            "client_id": settings.keycloak_login_client_id,
            "refresh_token": refresh_token,
        }
        if settings.keycloak_login_client_secret:
            data["client_secret"] = settings.keycloak_login_client_secret
        async with httpx.AsyncClient(timeout=30.0) as client:
            await client.post(self._logout_url, data=data)

    async def _get_jwks(self) -> dict[str, Any]:
        global _jwks_cache, _jwks_fetched_at
        now = time.time()
        if _jwks_cache and (now - _jwks_fetched_at) < JWKS_TTL_SECONDS:
            return _jwks_cache

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(settings.keycloak_jwks_url)
            resp.raise_for_status()
            _jwks_cache = resp.json()
            _jwks_fetched_at = now
            return _jwks_cache

    def _get_signing_key(self, jwks: dict[str, Any], kid: str | None) -> RSAKey:
        for key in jwks.get("keys", []):
            if kid is None or key.get("kid") == kid:
                return RSAKey(key, algorithm=key.get("alg", "RS256"))
        raise JWTError("Unable to find signing key")

    async def decode_token(self, token: str) -> dict[str, Any]:
        """Validate JWT RS256 signature and return claims."""
        headers = jwt.get_unverified_header(token)
        jwks = await self._get_jwks()
        key = self._get_signing_key(jwks, headers.get("kid"))

        return jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            audience=settings.keycloak_audience,
            issuer=settings.keycloak_issuer,
            options={"verify_aud": bool(settings.keycloak_audience)},
        )

    @staticmethod
    def extract_roles(claims: dict[str, Any]) -> list[str]:
        realm_access = claims.get("realm_access", {})
        return realm_access.get("roles", [])

    @staticmethod
    def extract_user(claims: dict[str, Any]) -> dict[str, Any]:
        return {
            "sub": claims.get("sub"),
            "email": claims.get("email"),
            "preferred_username": claims.get("preferred_username"),
            "name": claims.get("name") or claims.get("preferred_username"),
            "roles": AuthService.extract_roles(claims),
        }

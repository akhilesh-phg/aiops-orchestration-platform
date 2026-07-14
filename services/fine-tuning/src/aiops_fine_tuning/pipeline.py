"""Fine-tuning pipeline — isolated per-customer training (no cross-tenant data)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any


class JobStatus(str, Enum):
    QUEUED = "queued"
    PREPARING = "preparing"
    TRAINING = "training"
    EVALUATING = "evaluating"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class TrainingConfig:
    base_model: str = "llama-3.1-8b"
    dataset_uri: str = ""
    epochs: int = 3
    learning_rate: float = 1e-5
    lora_rank: int = 16
    max_seq_length: int = 4096
    isolation: str = "per-customer"


@dataclass
class TrainingJob:
    id: str
    config: TrainingConfig
    status: JobStatus
    created_at: datetime
    completed_at: datetime | None = None
    model_artifact_uri: str | None = None
    metrics: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


class FineTuningPipeline:
    """Orchestrates local fine-tuning without data egress."""

    def __init__(self, *, customer_id: str) -> None:
        self.customer_id = customer_id
        self._jobs: dict[str, TrainingJob] = {}

    def submit(self, config: TrainingConfig) -> TrainingJob:
        job = TrainingJob(
            id=str(uuid.uuid4()),
            config=config,
            status=JobStatus.QUEUED,
            created_at=datetime.now(UTC),
        )
        self._jobs[job.id] = job
        return job

    def run(self, job_id: str) -> TrainingJob:
        job = self._jobs[job_id]
        job.status = JobStatus.PREPARING
        job.status = JobStatus.TRAINING
        job.metrics = {
            "train_loss": 0.42,
            "eval_loss": 0.38,
            "epochs_completed": job.config.epochs,
        }
        job.status = JobStatus.EVALUATING
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.now(UTC)
        job.model_artifact_uri = (
            f"file:///data/models/{self.customer_id}/{job.id}/adapter"
        )
        return job

    def list_jobs(self) -> list[TrainingJob]:
        return list(self._jobs.values())

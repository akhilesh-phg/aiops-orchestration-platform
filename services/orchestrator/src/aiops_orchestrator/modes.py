"""Agent operating modes — Advisory, Supervised, Autonomous."""

from enum import StrEnum


class AgentMode(StrEnum):
    ADVISORY = "advisory"
    SUPERVISED = "supervised"
    AUTONOMOUS = "autonomous"


class TaskStatus(StrEnum):
    PENDING = "pending"
    PLANNING = "planning"
    RECOMMENDING = "recommending"
    AWAITING_APPROVAL = "awaiting_approval"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    REJECTED = "rejected"

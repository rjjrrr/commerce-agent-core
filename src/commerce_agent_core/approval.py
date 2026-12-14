"""Review-gated action proposal lifecycle; intentionally no external executor."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ProposalStatus(StrEnum):
    PROPOSED = "proposed"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTING = "executing"
    EXECUTION_SUCCEEDED = "execution_succeeded"
    EXECUTION_FAILED = "execution_failed"
    READBACK_CONFIRMED = "readback_confirmed"
    READBACK_FAILED = "readback_failed"


HIGH_RISK_ACTIONS = frozenset({"price_update", "listing_update", "image_update", "ad_pause", "ad_budget_update"})


@dataclass
class ActionProposal:
    action_type: str
    subject_id: str
    risk_level: RiskLevel
    payload: dict[str, Any] = field(default_factory=dict)
    evidence: dict[str, Any] = field(default_factory=dict)
    requires_review: bool = True
    status: ProposalStatus = ProposalStatus.PROPOSED
    reviewer: str | None = None
    review_note: str | None = None

    def __post_init__(self) -> None:
        if self.action_type in HIGH_RISK_ACTIONS:
            self.requires_review = True

    def approve(self, reviewer: str, note: str | None = None) -> None:
        self._require(ProposalStatus.PROPOSED)
        if not reviewer.strip():
            raise ValueError("reviewer is required")
        self.status = ProposalStatus.APPROVED
        self.reviewer, self.review_note = reviewer, note

    def reject(self, reviewer: str, note: str | None = None) -> None:
        self._require(ProposalStatus.PROPOSED)
        if not reviewer.strip():
            raise ValueError("reviewer is required")
        self.status = ProposalStatus.REJECTED
        self.reviewer, self.review_note = reviewer, note

    def start_execution(self) -> None:
        if self.requires_review:
            self._require(ProposalStatus.APPROVED)
        else:
            self._require(ProposalStatus.PROPOSED)
        self.status = ProposalStatus.EXECUTING

    def record_execution(self, succeeded: bool) -> None:
        self._require(ProposalStatus.EXECUTING)
        self.status = ProposalStatus.EXECUTION_SUCCEEDED if succeeded else ProposalStatus.EXECUTION_FAILED

    def record_readback(self, confirmed: bool) -> None:
        self._require(ProposalStatus.EXECUTION_SUCCEEDED)
        self.status = ProposalStatus.READBACK_CONFIRMED if confirmed else ProposalStatus.READBACK_FAILED

    def _require(self, expected: ProposalStatus) -> None:
        if self.status != expected:
            raise ValueError(f"expected status {expected}, got {self.status}")

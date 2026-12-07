"""Structured records: what gets written to the log.

A ``DecisionRecord`` captures one automated decision from one of the
program's tools: which tool and model version made it, about which
(pseudonymous) subject, what was decided, the score and threshold behind it,
and the explanation (feature contributions). An ``OverrideRecord`` captures a
person changing that decision; it points back to the original log entry by
index and hash, and never edits it.

The dataclasses are plain containers and are already usable. The
completeness checks are stubs.

Never put raw personal data (names, account numbers, medical record
numbers) in a record. Use pseudonymous identifiers created upstream.

Milestone: weeks 1-4 (log format).
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

RECORD_TYPES = ("decision", "override")

# Fields every decision record must carry for the log to be useful in an
# audit. "Missing" means absent, None, an empty string, or an empty dict.
REQUIRED_DECISION_FIELDS = (
    "decision_id",
    "timestamp",
    "source_tool",
    "model_name",
    "model_version",
    "subject_id",
    "decision",
    "explanation",
)


def utc_now() -> str:
    """Current time as an ISO 8601 UTC string with milliseconds."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


@dataclass
class DecisionRecord:
    """One automated decision."""

    decision_id: str
    source_tool: str          # e.g. "fraud-stream-detector"
    model_name: str
    model_version: str        # e.g. a git commit, release tag, or model hash
    subject_id: str           # pseudonymous transaction / applicant / event id
    decision: str             # e.g. "flag_for_review", "approve"
    score: float | None = None
    threshold: float | None = None
    explanation: dict[str, float] = field(default_factory=dict)
    timestamp: str = field(default_factory=utc_now)
    metadata: dict[str, Any] = field(default_factory=dict)

    record_type = "decision"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class OverrideRecord:
    """A human changing an earlier decision. The original entry stays in the
    log unchanged; this record references it."""

    override_id: str
    original_index: int       # index of the overridden entry in the log
    original_hash: str        # that entry's hash, so the link is checkable
    reviewer_id: str          # pseudonymous reviewer id
    new_decision: str
    reason: str
    timestamp: str = field(default_factory=utc_now)

    record_type = "override"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def missing_fields(record: dict[str, Any],
                   required: Sequence[str] = REQUIRED_DECISION_FIELDS) -> list[str]:
    """Names of the ``required`` fields that are missing from ``record``, in
    the order of ``required``. A field counts as missing if it is absent, is
    None, is an empty string, or is an empty dict or list. A score of 0.0 is
    not missing."""
    raise NotImplementedError("missing_fields")


def completeness(records: Sequence[dict[str, Any]],
                 required: Sequence[str] = REQUIRED_DECISION_FIELDS) -> float:
    """Fraction of ``records`` with no missing required fields (see
    ``missing_fields``). Raise ``ValueError`` for an empty list. This is the
    "completeness of records" metric in the evaluation."""
    raise NotImplementedError("completeness")

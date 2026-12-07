"""The append-only, hash-chained decision log (a JSON Lines file).

Entries are only ever appended. Corrections are new entries (overrides) that
point back to the original; nothing is edited or deleted in place.

A hash chain shows that the file was changed, not who changed it, and it
cannot stop someone who rewrites the whole file and recomputes every hash.
To catch that, copy a ``Checkpoint`` (entry count + last hash) somewhere the
log writer cannot edit (a ticket, an email to the audit team, a separate
system) at regular intervals, and pass it to verification.

Milestones: weeks 1-4 (append, read, overrides), 5-8 (overhead measurement
during the integrations).
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .records import DecisionRecord, OverrideRecord


@dataclass(frozen=True)
class Checkpoint:
    """An external anchor for the log: how many entries it had and the hash
    of the last one at the time the checkpoint was taken."""

    n_entries: int
    head_hash: str


class AuditLog:
    """A decision log stored at ``path`` (created on first append).

    Opening an existing file continues its chain: the next entry's index is
    the number of existing entries and its ``prev_hash`` is the last entry's
    hash.
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def append(self, record: DecisionRecord | OverrideRecord) -> dict[str, Any]:
        """Append one record and return the stored entry.

        Build ``{"index", "prev_hash", "record_type", "record"}`` with
        ``record_type = record.record_type`` and ``record = record.to_dict()``,
        add ``"hash": canonical.entry_hash(entry)``, and write
        ``canonical.canonical_json(entry) + "\\n"`` in append mode (UTF-8).
        Flush and ``os.fsync`` before returning, so an entry reported as
        logged is on disk.
        """
        raise NotImplementedError("AuditLog.append")

    def entries(self) -> list[dict[str, Any]]:
        """All entries in file order (``read_entries(self.path)``); an empty
        list if the file does not exist yet."""
        raise NotImplementedError("AuditLog.entries")

    def checkpoint(self) -> Checkpoint:
        """``Checkpoint(len(entries), last entry's hash)``; for an empty log,
        ``Checkpoint(0, canonical.GENESIS_HASH)``."""
        raise NotImplementedError("AuditLog.checkpoint")

    def override(self, original_index: int, reviewer_id: str, new_decision: str,
                 reason: str, override_id: str | None = None,
                 timestamp: str | None = None) -> dict[str, Any]:
        """Append an ``OverrideRecord`` for the decision at ``original_index``.

        Look up that entry, copy its hash into ``original_hash``, and append.
        Raise ``IndexError`` if there is no such entry and ``ValueError`` if
        that entry is not a decision (overrides of overrides are not allowed;
        override the original decision again instead). If ``override_id`` is
        None, use ``f"override-{index of the new entry}"``.
        """
        raise NotImplementedError("AuditLog.override")


def read_entries(path: str | Path) -> list[dict[str, Any]]:
    """Parse every non-empty line of the file with ``json.loads``. Raise
    ``ValueError`` naming the 0-based line number if a line is not valid
    JSON. (``verify.verify_log`` reads lines itself so it can report
    unparseable lines as tampering instead of raising.)"""
    raise NotImplementedError("read_entries")


def effective_decisions(entries: Sequence[dict[str, Any]]) -> dict[str, str]:
    """Map each ``decision_id`` to its decision after overrides.

    Start from each decision entry's ``record["decision"]``; then, in log
    order, each override replaces the decision of the entry at its
    ``original_index`` with ``new_decision`` (so the latest override wins).
    """
    raise NotImplementedError("effective_decisions")


def measure_append_overhead(path: str | Path,
                            records: Sequence[DecisionRecord]) -> list[float]:
    """Append each record to a log at ``path`` and return the time each
    ``append`` took in milliseconds (``time.perf_counter``), one value per
    record, in order. Report the median and p95 in the evaluation, with the
    disk type, since ``fsync`` dominates."""
    raise NotImplementedError("measure_append_overhead")

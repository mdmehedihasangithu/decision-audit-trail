"""Verification: find the first entry that was edited, deleted, inserted, or
moved.

Walk the entries in file order. At position ``i`` check, in this order:

1. ``entry["index"] == i``                     else reason ``"index"``
2. ``entry["prev_hash"]`` equals the previous entry's stored ``hash``
   (``canonical.GENESIS_HASH`` for ``i == 0``)  else reason ``"prev_hash"``
3. ``canonical.entry_hash(entry) == entry["hash"]``  else reason ``"hash"``

The first failure gives ``first_bad_index = i``. What each attack looks like:

- a field edited in entry k, hash left alone: ``"hash"`` at k
- a field edited in entry k and its hash recomputed: ``"prev_hash"`` at k+1
- entry k deleted (k not last): ``"index"`` at k
- entries k and k+1 swapped: ``"index"`` at k

Deleting the last entries, or rewriting the whole chain, leaves a valid
chain; only a ``log.Checkpoint`` kept elsewhere can reveal it.

Milestone: weeks 1-4.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .log import Checkpoint

REASONS = ("unparseable", "index", "prev_hash", "hash", "truncated", "checkpoint")


@dataclass
class VerificationResult:
    """``ok`` is True only if no problem was found. ``n_entries`` is the
    number of lines/entries examined. ``first_bad_index`` and ``reason`` are
    None when ``ok``; otherwise ``reason`` is one of ``REASONS``."""

    ok: bool
    n_entries: int
    first_bad_index: int | None = None
    reason: str | None = None


def verify_entries(entries: Sequence[dict[str, Any]],
                   checkpoint: Checkpoint | None = None) -> VerificationResult:
    """Check the chain as described in the module docstring.

    A missing key in an entry counts as a failure at that entry, with the
    reason of the first check that cannot be done. If the chain is intact
    and a ``checkpoint`` is given:

    - fewer entries than ``checkpoint.n_entries``: ``first_bad_index =
      len(entries)`` (the first missing position), reason ``"truncated"``;
    - otherwise, if entry ``checkpoint.n_entries - 1`` does not have hash
      ``checkpoint.head_hash``: ``first_bad_index = checkpoint.n_entries - 1``,
      reason ``"checkpoint"``.

    Entries appended after the checkpoint are allowed. An empty list with no
    checkpoint is ``ok`` with ``n_entries = 0``.
    """
    raise NotImplementedError("verify_entries")


def verify_log(path: str | Path, checkpoint: Checkpoint | None = None) -> VerificationResult:
    """Verify a log file. Read it line by line (UTF-8, skipping empty lines;
    position ``i`` is the ``i``-th non-empty line) and check positions in
    order exactly like ``verify_entries``, except that a line that is not
    valid JSON fails at its position with reason ``"unparseable"``. The
    earliest problem of any kind is the one reported. A file that does not
    exist is an error (``FileNotFoundError``), not an empty log."""
    raise NotImplementedError("verify_log")

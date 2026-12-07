"""Canonical serialization and hashing.

A hash chain only works if the same entry always produces the same bytes.
Python dicts keep insertion order, so two equal records built in different
orders would serialize differently with plain ``json.dumps``. Canonical JSON
fixes the order (sorted keys) and the spacing.

Log entry layout (one JSON object per line of a JSON Lines file)::

    {"hash": "<64 hex>", "index": 0, "prev_hash": "<64 hex>",
     "record": {...}, "record_type": "decision"}

- ``index``: 0, 1, 2, ... in append order.
- ``prev_hash``: the previous entry's ``hash``; ``GENESIS_HASH`` for index 0.
- ``hash``: ``entry_hash(entry)``, the SHA-256 of the canonical JSON of the
  entry without its ``hash`` key.

Each line in the file is ``canonical_json(entry)``.

Milestone: weeks 1-4 (log format and hashing).
"""
from __future__ import annotations

from typing import Any

GENESIS_HASH = "0" * 64
ENTRY_FIELDS = ("hash", "index", "prev_hash", "record", "record_type")


def canonical_json(obj: Any) -> str:
    """Serialize ``obj`` deterministically.

    Use ``json.dumps`` with ``sort_keys=True``, ``separators=(",", ":")``,
    ``ensure_ascii=False`` and ``allow_nan=False``. Consequences the tests
    rely on: key order does not matter, there is no whitespace, NaN or
    infinity raises ``ValueError``, and objects that are not JSON types
    (sets, datetimes) raise ``TypeError``. Convert datetimes to ISO strings
    before logging.
    """
    raise NotImplementedError("canonical_json")


def sha256_hex(text: str) -> str:
    """SHA-256 of ``text`` encoded as UTF-8, as 64 lowercase hex characters."""
    raise NotImplementedError("sha256_hex")


def entry_hash(entry: dict[str, Any]) -> str:
    """Hash of a log entry: ``sha256_hex(canonical_json(e))`` where ``e`` is
    the entry with its ``hash`` key removed (if present). Every other key is
    covered, so adding, removing, or changing any field changes the hash.
    Do not modify ``entry`` itself."""
    raise NotImplementedError("entry_hash")

"""A simple review interface: a static HTML page and a command-line tool.

The HTML page lets a reviewer or auditor read the log without running code:
one table row per entry, the verification result at the top, overrides
shown next to the decisions they change. It is a single self-contained file
(no JavaScript, no external CSS), built with the standard library
(``html.escape``), so it can be attached to an audit ticket.

Command line (run with ``python -m decision_audit_trail.review``)::

    python -m decision_audit_trail.review verify decisions.jsonl
    python -m decision_audit_trail.review export decisions.jsonl review.html

Milestone: weeks 9-12 (review interface).
"""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

VERIFIED_TEXT = "Chain verified"
FAILED_TEXT = "Verification FAILED at entry {index} ({reason})"


def export_html(log_path: str | Path, out_path: str | Path) -> Path:
    """Write a static HTML review page for the log at ``log_path``.

    - Run ``verify.verify_log`` first and show ``VERIFIED_TEXT``, or
      ``FAILED_TEXT`` formatted with the first bad index and reason, near the
      top of the page.
    - One table row per parseable entry: index, timestamp, source tool,
      model version, subject id, decision, score, threshold, the explanation
      (feature: value pairs), and the entry hash (first 12 characters).
    - For an overridden decision, show the effective decision
      (``log.effective_decisions``), the reviewer id, and the reason.
    - Escape every value from the log with ``html.escape``. Log content is
      untrusted input; a reason containing ``<script>`` must appear as text.
    - Write UTF-8 and return ``Path(out_path)``.
    """
    raise NotImplementedError("export_html")


def main(argv: Sequence[str] | None = None) -> int:
    """Command-line entry point (``argparse``), returning the exit code.

    - ``verify LOG [--checkpoint-count N --checkpoint-hash H]``: print the
      verification result; return 0 if ok, 1 if not.
    - ``export LOG OUT.html``: call ``export_html``; return 0 if the chain
      verified, 1 if not (the page is written either way).
    """
    raise NotImplementedError("main")


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

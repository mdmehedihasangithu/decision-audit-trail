import json

from decision_audit_trail import review
from decision_audit_trail.log import AuditLog
from decision_audit_trail.records import DecisionRecord

TS = "2027-03-01T08:00:00.000+00:00"


def _log(tmp_path):
    path = tmp_path / "log.jsonl"
    log = AuditLog(path)
    for i, decision in enumerate(["approve", "flag_for_review", "approve"]):
        log.append(DecisionRecord(f"fraud-stream-detector:t{i}", "fraud-stream-detector", "arf",
                                  "v0.1.0", f"txn-{i}", decision, score=0.3 * i, threshold=0.5,
                                  explanation={"amount": 0.2}, timestamp=TS))
    log.override(1, "analyst-7", "approve", "<script>alert(1)</script>", timestamp=TS)
    return path


def test_export_lists_entries_and_verification(tmp_path):
    path = _log(tmp_path)
    out = review.export_html(path, tmp_path / "review.html")
    page = out.read_text(encoding="utf-8")
    for i in range(3):
        assert f"txn-{i}" in page
    assert review.VERIFIED_TEXT in page
    assert "analyst-7" in page          # the override's reviewer is shown


def test_export_escapes_log_content(tmp_path):
    path = _log(tmp_path)
    page = review.export_html(path, tmp_path / "review.html").read_text(encoding="utf-8")
    assert "&lt;script&gt;" in page
    assert "<script>" not in page


def test_export_reports_tampering(tmp_path):
    path = _log(tmp_path)
    lines = path.read_text(encoding="utf-8").splitlines()
    entry = json.loads(lines[1])
    entry["record"]["decision"] = "approve"
    lines[1] = json.dumps(entry)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    page = review.export_html(path, tmp_path / "review.html").read_text(encoding="utf-8")
    assert review.FAILED_TEXT.format(index=1, reason="hash") in page
    assert review.VERIFIED_TEXT not in page


def test_cli_verify_exit_codes(tmp_path):
    path = _log(tmp_path)
    assert review.main(["verify", str(path)]) == 0
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join(lines[:1] + lines[2:]) + "\n", encoding="utf-8")  # delete entry 1
    assert review.main(["verify", str(path)]) == 1


def test_cli_export_writes_page(tmp_path):
    path = _log(tmp_path)
    out = tmp_path / "page.html"
    assert review.main(["export", str(path), str(out)]) == 0
    assert out.exists()

import pytest

from decision_audit_trail import canonical
from decision_audit_trail.log import (AuditLog, Checkpoint, effective_decisions,
                                      measure_append_overhead, read_entries)
from decision_audit_trail.records import DecisionRecord
from decision_audit_trail.verify import verify_log

TS = "2027-01-04T12:00:00.000+00:00"


def _decision(i, decision="approve"):
    return DecisionRecord(
        decision_id=f"fraud-stream-detector:t{i}", source_tool="fraud-stream-detector",
        model_name="arf", model_version="v0.1.0", subject_id=f"t{i}",
        decision=decision, score=0.1 * i, threshold=0.5,
        explanation={"amount": 0.2, "hour": -0.1}, timestamp=TS)


def test_append_builds_a_chain(tmp_path):
    log = AuditLog(tmp_path / "log.jsonl")
    e0 = log.append(_decision(0))
    e1 = log.append(_decision(1))
    assert (e0["index"], e1["index"]) == (0, 1)
    assert e0["prev_hash"] == canonical.GENESIS_HASH
    assert e1["prev_hash"] == e0["hash"]
    assert e0["record_type"] == "decision"
    assert e0["record"] == _decision(0).to_dict()
    assert e0["hash"] == canonical.entry_hash(e0)


def test_file_lines_are_canonical_json(tmp_path):
    path = tmp_path / "log.jsonl"
    log = AuditLog(path)
    entries = [log.append(_decision(i)) for i in range(3)]
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines == [canonical.canonical_json(e) for e in entries]
    assert read_entries(path) == entries
    assert log.entries() == entries


def test_reopening_continues_the_chain(tmp_path):
    path = tmp_path / "log.jsonl"
    AuditLog(path).append(_decision(0))
    AuditLog(path).append(_decision(1))
    e2 = AuditLog(path).append(_decision(2))
    assert e2["index"] == 2
    assert verify_log(path).ok


def test_checkpoint(tmp_path):
    log = AuditLog(tmp_path / "log.jsonl")
    assert log.checkpoint() == Checkpoint(0, canonical.GENESIS_HASH)
    log.append(_decision(0))
    last = log.append(_decision(1))
    assert log.checkpoint() == Checkpoint(2, last["hash"])


def test_override_references_original(tmp_path):
    log = AuditLog(tmp_path / "log.jsonl")
    log.append(_decision(0))
    original = log.append(_decision(1, decision="flag_for_review"))
    ov = log.override(1, reviewer_id="analyst-7", new_decision="approve",
                      reason="customer confirmed purchase", timestamp=TS)
    assert ov["record_type"] == "override"
    assert ov["index"] == 2
    assert ov["record"]["original_index"] == 1
    assert ov["record"]["original_hash"] == original["hash"]
    assert ov["record"]["override_id"] == "override-2"
    # The original entry is untouched.
    assert log.entries()[1] == original


def test_override_errors(tmp_path):
    log = AuditLog(tmp_path / "log.jsonl")
    log.append(_decision(0))
    with pytest.raises(IndexError):
        log.override(5, "analyst-7", "approve", "no such entry")
    log.override(0, "analyst-7", "flag_for_review", "second look")
    with pytest.raises(ValueError):
        log.override(1, "analyst-8", "approve", "override of an override")


def test_effective_decisions_latest_override_wins(tmp_path):
    log = AuditLog(tmp_path / "log.jsonl")
    log.append(_decision(0, "approve"))
    log.append(_decision(1, "flag_for_review"))
    log.override(1, "analyst-7", "approve", "verified")
    log.override(1, "analyst-9", "flag_for_review", "new evidence")
    assert effective_decisions(log.entries()) == {
        "fraud-stream-detector:t0": "approve",
        "fraud-stream-detector:t1": "flag_for_review",
    }


def test_effective_decisions_single_override(tmp_path):
    log = AuditLog(tmp_path / "log.jsonl")
    log.append(_decision(0, "flag_for_review"))
    log.override(0, "analyst-7", "approve", "verified")
    assert effective_decisions(log.entries()) == {"fraud-stream-detector:t0": "approve"}


def test_read_entries_rejects_malformed_line(tmp_path):
    path = tmp_path / "log.jsonl"
    path.write_text('{"index": 0}\nnot json\n', encoding="utf-8")
    with pytest.raises(ValueError):
        read_entries(path)


def test_measure_append_overhead(tmp_path):
    path = tmp_path / "log.jsonl"
    times = measure_append_overhead(path, [_decision(i) for i in range(10)])
    assert len(times) == 10
    assert all(t >= 0 for t in times)
    assert verify_log(path).n_entries == 10

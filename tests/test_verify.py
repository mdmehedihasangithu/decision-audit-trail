"""Tamper-detection tests: the core evaluation of this tool."""
import json

from decision_audit_trail import canonical
from decision_audit_trail.log import AuditLog, Checkpoint
from decision_audit_trail.records import DecisionRecord
from decision_audit_trail.verify import verify_entries, verify_log

TS = "2027-01-04T12:00:00.000+00:00"


def _build(tmp_path, n=5):
    path = tmp_path / "log.jsonl"
    log = AuditLog(path)
    for i in range(n):
        log.append(DecisionRecord(
            decision_id=f"credit-risk-xai:a{i}", source_tool="credit-risk-xai",
            model_name="lgbm", model_version="v0.1.0", subject_id=f"a{i}",
            decision="approve", score=0.05 * i, threshold=0.3,
            explanation={"income": -0.2, "utilization": 0.1}, timestamp=TS))
    return path, log


def _load(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _save(path, entries):
    path.write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")


def _assert_bad(result, index, reason):
    assert not result.ok
    assert result.first_bad_index == index
    assert result.reason == reason


def test_untouched_chain_verifies(tmp_path):
    path, _ = _build(tmp_path)
    result = verify_log(path)
    assert result.ok
    assert result.n_entries == 5
    assert result.first_bad_index is None
    assert result.reason is None


def test_edited_field_is_detected_at_that_entry(tmp_path):
    path, _ = _build(tmp_path)
    entries = _load(path)
    entries[2]["record"]["decision"] = "decline"
    _save(path, entries)
    _assert_bad(verify_log(path), 2, "hash")


def test_edit_with_recomputed_hash_is_detected_at_next_entry(tmp_path):
    path, _ = _build(tmp_path)
    entries = _load(path)
    entries[2]["record"]["score"] = 0.99
    entries[2]["hash"] = canonical.entry_hash(entries[2])
    _save(path, entries)
    _assert_bad(verify_log(path), 3, "prev_hash")


def test_deleted_entry_is_detected(tmp_path):
    path, _ = _build(tmp_path)
    entries = _load(path)
    del entries[2]
    _save(path, entries)
    _assert_bad(verify_log(path), 2, "index")


def test_reordered_entries_are_detected(tmp_path):
    path, _ = _build(tmp_path)
    entries = _load(path)
    entries[1], entries[2] = entries[2], entries[1]
    _save(path, entries)
    _assert_bad(verify_log(path), 1, "index")


def test_unparseable_line_is_detected(tmp_path):
    path, _ = _build(tmp_path)
    lines = path.read_text(encoding="utf-8").splitlines()
    lines[1] = lines[1][:-5]          # cut off the end of the JSON object
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _assert_bad(verify_log(path), 1, "unparseable")


def test_truncation_needs_a_checkpoint(tmp_path):
    path, log = _build(tmp_path)
    cp = log.checkpoint()
    entries = _load(path)
    _save(path, entries[:-1])
    # The shortened chain is still internally valid ...
    assert verify_log(path).ok
    # ... but the checkpoint shows that entry 4 is missing.
    _assert_bad(verify_log(path, checkpoint=cp), 4, "truncated")


def test_rewritten_chain_is_caught_by_checkpoint(tmp_path):
    path, log = _build(tmp_path)
    cp = log.checkpoint()
    entries = _load(path)
    entries[1]["record"]["decision"] = "decline"
    prev = canonical.GENESIS_HASH
    for e in entries:                  # attacker recomputes every hash
        e["prev_hash"] = prev
        e["hash"] = canonical.entry_hash(e)
        prev = e["hash"]
    _save(path, entries)
    assert verify_log(path).ok
    _assert_bad(verify_log(path, checkpoint=cp), 4, "checkpoint")


def test_entries_after_checkpoint_are_allowed(tmp_path):
    path, log = _build(tmp_path, n=3)
    cp = log.checkpoint()
    log.append(DecisionRecord("x", "fraud-stream-detector", "arf", "v1", "t9", "approve",
                              explanation={"amount": 0.1}, timestamp=TS))
    result = verify_log(path, checkpoint=cp)
    assert result.ok
    assert result.n_entries == 4


def test_verify_entries_in_memory(tmp_path):
    path, _ = _build(tmp_path)
    entries = _load(path)
    assert verify_entries(entries).ok
    entries[0]["index"] = 7
    _assert_bad(verify_entries(entries), 0, "index")


def test_empty_log_verifies():
    result = verify_entries([])
    assert result.ok
    assert result.n_entries == 0
    _assert_bad(verify_entries([], checkpoint=Checkpoint(2, "ab" * 32)), 0, "truncated")

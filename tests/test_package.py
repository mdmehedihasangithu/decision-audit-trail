from dataclasses import fields

import decision_audit_trail
from decision_audit_trail import canonical, records
from decision_audit_trail.log import Checkpoint
from decision_audit_trail.records import DecisionRecord, OverrideRecord


def test_version_is_set():
    assert decision_audit_trail.__version__


def test_genesis_hash_is_64_zeros():
    assert canonical.GENESIS_HASH == "0" * 64


def test_required_fields_exist_on_decision_record():
    names = {f.name for f in fields(DecisionRecord)}
    assert set(records.REQUIRED_DECISION_FIELDS) <= names


def test_record_types():
    assert DecisionRecord.record_type == "decision"
    assert OverrideRecord.record_type == "override"
    assert set(records.RECORD_TYPES) == {"decision", "override"}


def test_decision_record_to_dict():
    rec = DecisionRecord("d1", "fraud-stream-detector", "m", "v1", "t1", "approve",
                         score=0.1, threshold=0.5, timestamp="2027-01-01T00:00:00.000+00:00")
    d = rec.to_dict()
    assert d["decision_id"] == "d1"
    assert d["explanation"] == {}
    assert "record_type" not in d


def test_utc_now_is_iso_utc():
    assert records.utc_now().endswith("+00:00")


def test_checkpoint_is_immutable_value():
    assert Checkpoint(3, "ab") == Checkpoint(3, "ab")

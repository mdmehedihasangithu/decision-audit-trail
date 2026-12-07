import pytest

from decision_audit_trail import records


def _complete(i=1):
    return {
        "decision_id": f"d{i}", "timestamp": "2027-01-01T00:00:00.000+00:00",
        "source_tool": "credit-risk-xai", "model_name": "m", "model_version": "v1",
        "subject_id": f"app{i}", "decision": "approve", "score": 0.0,
        "explanation": {"income": -0.2},
    }


def test_missing_fields_on_complete_record():
    assert records.missing_fields(_complete()) == []


def test_missing_fields_counts_empty_values_in_order():
    rec = _complete()
    rec["model_version"] = ""
    rec["explanation"] = {}
    del rec["subject_id"]
    assert records.missing_fields(rec) == ["model_version", "subject_id", "explanation"]


def test_completeness_fraction():
    incomplete = _complete(3)
    incomplete["decision"] = None
    assert records.completeness([_complete(1), _complete(2), incomplete]) == pytest.approx(2 / 3)


def test_completeness_of_empty_list_raises():
    with pytest.raises(ValueError):
        records.completeness([])

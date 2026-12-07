import pytest

from decision_audit_trail import integrations, records

TS = "2027-02-01T09:30:00.000+00:00"


def test_top_k_explanation_by_absolute_value():
    out = integrations.top_k_explanation({"a": 0.1, "b": -0.5, "c": 0.3}, k=2)
    assert out == {"b": -0.5, "c": 0.3}
    assert list(out) == ["b", "c"]


def test_top_k_explanation_ties_by_name():
    assert integrations.top_k_explanation({"x": 0.2, "a": -0.2, "m": 0.1}, k=1) == {"a": -0.2}


def test_fraud_adapter():
    rec = integrations.from_fraud_score("t1", score=0.7, threshold=0.5, model_version="v0.1.0",
                                        explanation={"amount": 0.4}, timestamp=TS)
    assert rec.decision == "flag_for_review"
    assert rec.decision_id == "fraud-stream-detector:t1"
    assert rec.source_tool == "fraud-stream-detector"
    assert rec.subject_id == "t1"
    assert (rec.score, rec.threshold, rec.timestamp) == (0.7, 0.5, TS)


def test_fraud_adapter_threshold_is_inclusive():
    at = integrations.from_fraud_score("t2", 0.5, 0.5, "v0.1.0", timestamp=TS)
    below = integrations.from_fraud_score("t3", 0.2, 0.5, "v0.1.0", timestamp=TS)
    assert at.decision == "flag_for_review"
    assert below.decision == "approve"
    assert below.explanation == {}


def test_credit_adapter_requires_explanation():
    rec = integrations.from_credit_decision("app9", 0.1, 0.3, "v0.2.0",
                                            explanation={"utilization": 0.05}, timestamp=TS)
    assert rec.decision == "approve"
    assert rec.source_tool == "credit-risk-xai"
    assert rec.decision_id == "credit-risk-xai:app9"
    with pytest.raises(ValueError):
        integrations.from_credit_decision("app10", 0.9, 0.3, "v0.2.0", explanation={})


def test_access_adapter():
    rec = integrations.from_access_alert("evt5", 3.2, 2.0, "v0.1.0",
                                         explanation={"after_hours": 1.5}, timestamp=TS)
    assert rec.decision == "alert"
    assert rec.source_tool == "ehr-access-anomaly"


def test_adapter_records_are_complete_only_with_explanations():
    with_reason = integrations.from_fraud_score("t1", 0.9, 0.5, "v1", {"amount": 0.4}, timestamp=TS)
    without = integrations.from_fraud_score("t2", 0.9, 0.5, "v1", None, timestamp=TS)
    assert records.completeness([with_reason.to_dict()]) == 1.0
    assert records.completeness([with_reason.to_dict(), without.to_dict()]) == 0.5

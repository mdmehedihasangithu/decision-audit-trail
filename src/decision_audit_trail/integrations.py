"""Adapters that turn the outputs of the program's other tools into
``DecisionRecord`` objects.

Each adapter takes plain Python values (ids, a score, a threshold, a dict of
feature contributions) rather than importing the other tool, so this package
keeps zero runtime dependencies. The calling tool passes its own model
version (for example its git commit or release tag).

Decision labels are recommendations for a person to act on, never final
outcomes:

| Tool | score >= threshold | score < threshold |
|---|---|---|
| fraud-stream-detector | ``"flag_for_review"`` | ``"approve"`` |
| credit-risk-xai | ``"refer_for_review"`` | ``"approve"`` |
| ehr-access-anomaly | ``"alert"`` | ``"no_alert"`` |

Milestone: weeks 5-8 (integrations with fraud-stream-detector and
credit-risk-xai; ehr-access-anomaly when that tool exists).
"""
from __future__ import annotations

from collections.abc import Mapping

from .records import DecisionRecord


def top_k_explanation(contributions: Mapping[str, float], k: int = 5) -> dict[str, float]:
    """Keep the ``k`` features with the largest absolute contribution
    (ties broken by feature name, ascending), as a new dict ordered from
    largest to smallest absolute value. Keeps log entries small while
    recording what drove the decision."""
    raise NotImplementedError("top_k_explanation")


def from_fraud_score(transaction_id: str, score: float, threshold: float,
                     model_version: str, explanation: Mapping[str, float] | None = None,
                     model_name: str = "streaming-fraud-model",
                     timestamp: str | None = None) -> DecisionRecord:
    """Record from a fraud-stream-detector score.

    ``source_tool = "fraud-stream-detector"``, ``subject_id = transaction_id``,
    ``decision_id = f"fraud-stream-detector:{transaction_id}"``, decision from
    the table in the module docstring, ``score`` and ``threshold`` copied,
    ``explanation`` = ``top_k_explanation(explanation)`` (or ``{}``).
    Use ``records.utc_now()`` if ``timestamp`` is None.
    """
    raise NotImplementedError("from_fraud_score")


def from_credit_decision(application_id: str, probability_of_default: float,
                         threshold: float, model_version: str,
                         explanation: Mapping[str, float],
                         model_name: str = "credit-risk-model",
                         timestamp: str | None = None) -> DecisionRecord:
    """Record from a credit-risk-xai prediction and its SHAP explanation.

    Same pattern as ``from_fraud_score`` with ``source_tool =
    "credit-risk-xai"``, ``subject_id = application_id``, ``decision_id =
    f"credit-risk-xai:{application_id}"``. The explanation is required:
    raise ``ValueError`` if it is empty, because a credit decision without
    reasons cannot support an adverse-action notice.
    """
    raise NotImplementedError("from_credit_decision")


def from_access_alert(event_id: str, anomaly_score: float, threshold: float,
                      model_version: str, explanation: Mapping[str, float] | None = None,
                      model_name: str = "access-anomaly-model",
                      timestamp: str | None = None) -> DecisionRecord:
    """Record from an ehr-access-anomaly score. Same pattern, with
    ``source_tool = "ehr-access-anomaly"``, ``subject_id = event_id``,
    ``decision_id = f"ehr-access-anomaly:{event_id}"``."""
    raise NotImplementedError("from_access_alert")

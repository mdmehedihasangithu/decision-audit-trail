# decision-audit-trail

**A tamper-evident, append-only log of automated decisions, their explanations, and human overrides.**

![tests](https://github.com/mdmehedihasangithu/decision-audit-trail/actions/workflows/tests.yml/badge.svg)
License: Apache-2.0 · Status: in development (pre-release)

## Problem

When a model flags a payment as fraud, refers a loan application, or raises
an alert about access to a health record, someone may later need to answer:
what did the system decide, which model version decided it, why, and did a
person change the outcome? Application logs rarely answer this. They are
scattered, they omit the explanation and model version, and they can be
edited without leaving a trace, so they carry little weight in an audit or a
dispute.

This tool records each automated decision as a structured record (tool,
model version, pseudonymous subject, decision, score, threshold, and the
top feature contributions) in an append-only JSON Lines file where every
entry contains the SHA-256 hash of the previous one. Editing, deleting, or
reordering any entry breaks the chain at a point the verifier reports.
Human overrides are new entries that reference the original decision; the
original is never changed. A static HTML page and a small command-line tool
let reviewers read and verify the log.

It is part of an open-source program on secure, explainable AI for real-time
risk detection in U.S. financial and healthcare information systems. It
supports the documentation and human-oversight practices described in:

> National Institute of Standards and Technology. (2023). *Artificial
> Intelligence Risk Management Framework (AI RMF 1.0)* (NIST AI 100-1).
> https://doi.org/10.6028/NIST.AI.100-1

This project is not affiliated with or endorsed by NIST, and using it does
not by itself make a system compliant with the AI RMF or any regulation.

## Installation

```bash
git clone https://github.com/mdmehedihasangithu/decision-audit-trail.git
cd decision-audit-trail
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
pip install -e .
pytest
```

Requires Python 3.11 or later. The package uses only the Python standard
library (`hashlib`, `json`, `dataclasses`, `html`, `argparse`).

## Quick start (planned API for v0.1)

```python
from decision_audit_trail.integrations import from_fraud_score
from decision_audit_trail.log import AuditLog
from decision_audit_trail.verify import verify_log

log = AuditLog("decisions.jsonl")

record = from_fraud_score("txn-000123", score=0.91, threshold=0.62,
                          model_version="fraud-stream-detector v0.1.0",
                          explanation={"amount": 0.41, "hour": 0.12, "merchant_risk": 0.30})
entry = log.append(record)

# An analyst reviews the flag and clears it; the original entry is kept.
log.override(entry["index"], reviewer_id="analyst-07", new_decision="approve",
             reason="Customer confirmed the purchase by phone.")

checkpoint = log.checkpoint()     # store this somewhere the log writer cannot edit
print(verify_log("decisions.jsonl", checkpoint=checkpoint))
```

```bash
python -m decision_audit_trail.review verify decisions.jsonl
python -m decision_audit_trail.review export decisions.jsonl review.html
```

## Inputs

No datasets are stored or needed. The inputs are decisions produced by the
program's other tools, passed in as plain values (ids, score, threshold,
feature contributions, model version):

| Source tool | Decision recorded | Explanation recorded |
|---|---|---|
| `fraud-stream-detector` | flag for review / approve, per transaction | Top feature contributions, if available |
| `credit-risk-xai` | refer for review / approve, per application | Top SHAP values (required) |
| `ehr-access-anomaly` | alert / no alert, per access event | Top contributing access features |

Tests use small synthetic records only. See [data/README.md](data/README.md).

## Evaluation

| Measure | How it is checked |
|---|---|
| Tamper detection | Tests edit a field, delete an entry, reorder entries, corrupt a line, truncate the log, and rewrite the whole chain; the verifier must report the correct first bad index (truncation and full rewrites need a stored checkpoint) |
| Logging overhead per decision (ms) | Median and p95 time of `AuditLog.append`, including `fsync`, on stated hardware |
| Completeness of records | Share of logged decisions with every required field present, including an explanation and model version |

## Results

No results yet. This table will be filled from `results/` once experiments
are run, with the commit and hardware used for each row.

| Source tool | Decisions logged | Tampering cases detected | Median append (ms) | p95 append (ms) | Completeness |
|---|---|---|---|---|---|
| — | — | — | — | — | — |

## Limitations

- A hash chain shows that the log was changed; it does not prevent the
  change or say who made it. Someone who can rewrite the whole file can
  recompute every hash; only checkpoints stored elsewhere reveal that.
- There are no digital signatures or trusted timestamps in v0.1; timestamps
  come from the logging machine's clock.
- One writer process per log file is assumed; concurrent writers need
  external locking.
- The log is only as complete as the integrations that call it. Decisions
  that bypass the logger are not recorded.

## Responsible use

Log pseudonymous identifiers only, never names, account numbers, or medical
record numbers; the log is append-only, so personal data written to it
cannot be removed later without breaking the chain. Decide retention and
access rules with the organization's privacy and compliance staff before
use. The overrides recorded here are for human review of model outputs;
they are not a substitute for an institution's own case-management or
adverse-action processes. Evaluation reports for the models that feed this
log can be produced with the companion tool `ai-rmf-report`.

## How to cite

Use the "Cite this repository" button on GitHub, which reads
[CITATION.cff](CITATION.cff). Each release is archived on Zenodo with a DOI.

## License

Apache License 2.0. See [LICENSE](LICENSE).

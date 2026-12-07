# Data

This tool does not use a dataset, and none is stored in this repository.
Its inputs are the decisions produced by the program's other tools:

| Source tool | What it passes to this tool |
|---|---|
| `fraud-stream-detector` | Transaction id, fraud score, decision threshold, model version, feature contributions |
| `credit-risk-xai` | Application id, probability of default, threshold, model version, SHAP values |
| `ehr-access-anomaly` | Access event id, anomaly score, threshold, model version, contributing features |

Those tools use public or synthetic datasets; see the `data/README.md` in
each of their repositories for sources and licenses.

Tests and examples use small hand-made synthetic records only. Log files
produced while running experiments (`*.jsonl`) can be written to this folder
for convenience; `.gitignore` keeps everything here except this file out of
git. Do not commit decision logs; if an example log is needed, generate it
from the synthetic records in the tests.

# Roadmap to v0.1

Project E, tool E1. Work begins **December 2026**. Every function below
currently raises `NotImplementedError`, and its tests are skipped until you
implement it; once implemented, the tests run and must pass.

## Before you start
- [x] GitHub repository created and this starter kit pushed as the first
      commit.
- [ ] Add your ORCID iD to CITATION.cff.
- [ ] Create a virtual environment, install `requirements.txt`, and confirm
      `pytest` runs. If pip reports a version conflict, adjust the pins and
      note the change in CHANGELOG.md.
- [ ] Connect the repository to Zenodo (zenodo.org → GitHub → enable this
      repo) so each GitHub release gets a DOI.

## Weeks 1–4: log format and hashing
- [ ] `canonical.canonical_json`, `canonical.sha256_hex`, `canonical.entry_hash`
- [ ] `log.AuditLog.append`, `log.AuditLog.entries`, `log.AuditLog.checkpoint`,
      `log.read_entries`
- [ ] `verify.verify_entries`, `verify.verify_log` (all tampering tests pass)
- [ ] `log.AuditLog.override`, `log.effective_decisions`
- [ ] `records.missing_fields`, `records.completeness`

## Weeks 5–8: integrations with fraud-stream-detector (A1) and credit-risk-xai (B1)
- [ ] `integrations.top_k_explanation`
- [ ] `integrations.from_fraud_score`, `integrations.from_credit_decision`
      (and `integrations.from_access_alert` if `ehr-access-anomaly` is ready)
- [ ] Call the logger from the A1 and B1 pipelines on synthetic or public data
- [ ] `log.measure_append_overhead`; notebook `01_logging_overhead.ipynb`;
      overhead and completeness tables saved to `results/`

## Weeks 9–12: review interface, release
- [ ] `review.export_html`
- [ ] `review.main` (the `verify` and `export` commands)
- [ ] Fill the Results table in README.md from `results/`
- [ ] Complete `docs/methods.md`, including what did not work
- [ ] Update CHANGELOG.md, set `version` in pyproject.toml and CITATION.cff
      to 0.1.0, and publish GitHub release `v0.1.0` (Zenodo mints the DOI)
- [ ] Add the DOI to CITATION.cff and README.md
- [ ] Short methods write-up or preprint that cites the repository and DOI

## Ground rules
- Commit your own work as you go; never backdate commits or releases.
- Public or synthetic data only; never commit data files or logs.
- Report results honestly, including limitations and negative results.
- Keep the package free of third-party runtime dependencies.

# Method notes

Working notes on design decisions. Write down what you tried, what you chose,
and why, including approaches that did not work. These notes become the
methods section of the write-up.

## 1. Record format
- Required fields and why each is needed in an audit:
- How subject ids are pseudonymized upstream (and confirmation that no raw
  identifiers reach the log):
- How model versions are identified (git commit, release tag, model file hash):
- Explanation format and how many features are kept (`top_k_explanation`):

## 2. Hash chain and canonical serialization
- Canonical JSON rules used (sorted keys, separators, `ensure_ascii`, NaN):
- Known limits of Python's float formatting for cross-language verification,
  and whether RFC 8785 (JSON Canonicalization Scheme) is needed:
- File write procedure (append mode, flush, `fsync`) and crash behavior:

## 3. Verification and checkpoints
- Order of checks and the reason codes reported:
- Tampering scenarios tested and the index each one is reported at:
- Where checkpoints are stored and how often they are taken:
- What the chain cannot detect without a checkpoint:

## 4. Human overrides
- Override record fields; why the original entry is never edited:
- How effective decisions are computed:

## 5. Integrations
- fraud-stream-detector: where in its pipeline the logger is called:
- credit-risk-xai: where in its pipeline the logger is called:
- ehr-access-anomaly (if available by release):

## 6. Logging overhead
- Hardware, OS, disk type, Python version:
- Number of appends timed, warm-up, median and p95 (ms), with and without
  `fsync`:

## 7. What did not work
-

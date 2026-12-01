# Fresh real-repository evaluation v7

V7 freezes six source changes from three repositories unused in the measured
v1–v6 selections. The merged reference is
`302fbbb57c14ed4c75269dd9cb3c832678badc9e`. The v6 sample now serves as
development and regression data.

- [Protocol](PROTOCOL.md) fixes eligibility, rank order, label rules, and the
  supplementary reserve order before measurement.
- [Candidate decisions](CANDIDATES.md), [commit ledger](candidates.json), and
  [selection](selection.json) record exact pins and exclusions.
- [Engine and settings](analyzer.json) and [frozen input hashes](frozen-inputs.json)
  pin the reference, complete supported trees, licenses, provenance, discovery,
  and draft labels.
- [Source-only review pack](REVIEW.md) provides the balanced review input.
  All 519 discovered head definitions have draft source labels. Independent
  review is pending. Start with the protocol and review source spans and
  uncertain routes before opening the results. Keep proposed revisions in
  a separate record and preserve the original labels.
- [First run](first-run.json) and [baseline](baseline.json) preserve the
  measured recommendations and discrepancies. [Evaluation results](../../docs/REAL_EVALUATION_V7.md)
  document the observed numbers.

The parse labels distinguish field-name syntax from format directives and
result access. The schema labels distinguish direct JSON Schema generation
from ordinary validation and separate nested names from null-type handling.
The zipp labels follow the captured overlay into Path string conversion
and record uncertainty for external performance and warning behavior.
The focal behavior is defined in the captured sources and standard library.
The zipp test harness also uses external helpers whose collection and
runtime effects remain outside the sample's claims. Counts are source
definitions; no upstream code or tests were run.

Run `make evaluate-real-v7` for the offline replay.

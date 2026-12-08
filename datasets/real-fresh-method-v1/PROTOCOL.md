# Immediate method calls on freshly constructed receivers

Recorded December 8, 2026 before inspecting candidate histories or running either
analyzer on a candidate. The authored replay at merged CodeImpact
`0fe27652cbd2035844b28485f4fcf50a2c7e13ba` passed. Its predecessor is
`7096f71172d5c6957ab5095e5407bd3c4ef15aa4`. Keep both engines frozen.

## Search order and stopping rule

Search the following previously unmeasured public projects in order. Their
domains include expansion, expression parsing, source generation, Markdown
conversion and grammar matching, each with a plausible helper-to-method path.

1. facelessuser/bracex
2. jmespath/jmespath.py
3. berkerpeksag/astor
4. trentm/python-markdown2
5. erikrose/parsimonious

Use the default branch's first-parent tip at or before 2024-12-31 23:59:59 UTC.
Inspect the newest 60 non-root first-parent pairs per repository (300 total).
Use path order, then source order, for ties. Stop at the first fully eligible
pair. Record every screened pair and the evidence for near misses. Read tree
entries, raw blobs and commit metadata as data. Never check out upstream code.

## Eligibility

* Require a functional edit confined to the body of one existing ordinary
  instance method of a source-owned class. Ignore comments and formatting
  for structural comparison. Permit companion test or documentation changes.
  Require complete supported snapshots within CodeImpact's existing limits,
  an MIT, BSD or Apache license, and at most 150 discovered head definitions
  for a complete source-label review.
* Start at the edited method. Look throughout both trees for a distinct,
  source-defined helper containing an immediate call on the constructor
  result, such as `Reader(text).scan()` or `module.Reader(text).scan()`.
  Resolve explicit aliases and check helpers in tests as well as production.
  Check a discoverable unchanged test's call to the helper, the arguments
  at construction, exact class and method lookup, and any relevant package
  initialization. Accept source-proven forms outside the current resolver.
* Require at least one other unchanged discoverable test that bypasses the
  edited operation with a source-backed explanation. Include uncertainties
  elsewhere in the discovery universe. Reject unresolved external setup,
  class rebinding, descriptor overrides or insufficient evidence for the
  positive or bypass. Record which link failed.
* Freeze full captures, hashes, license, draft per-definition labels and
  source ranges before viewing recommendations. Run the two frozen engines on
  the same unchanged-test universe at K=1, 3, 5, 10 using score and stable ID.
  Compare the full pair, production-only edit and any companion test edit.
  Preserve all outcomes, including unchanged orders and misses. No independent
  review is arranged. If no pair qualifies, preserve the exclusion ledger and
  report the real K=1 outcome and other budgets as unmeasured.

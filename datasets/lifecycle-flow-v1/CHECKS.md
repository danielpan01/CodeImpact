# Local verification ledger

The merged PR #176 hosted check and the local successor are different
observations. See [Validation](../../docs/VALIDATION.md) for versions,
failures, corrections and limits. All commands run from the repository
root unless otherwise noted. No analyzed test suite was run.

## Historical evaluation targets

The original 98 evaluation and audit invocations in
[ci.yml](../../.github/workflows/ci.yml) each returned exit code zero
in a local offline replay. Both additional real v6 and v7 evaluations
also passed. The list below is in workflow order. The experiments have
separate datasets and denominators. Passing an experiment means that
its recorded result, including any negative finding, was reproduced.

```sh
make evaluate
make evaluate-real
make evaluate-real-v2
make evaluate-real-v3
make evaluate-real-v4
make evaluate-real-v4-unittest
make evaluate-real-v4-variadic
make evaluate-real-v4-parameter-rows
make evaluate-real-v4-reexports
make evaluate-real-v5
make evaluate-real-v5-equality
make evaluate-real-v5-factories
make evaluate-real-v5-first-assertion
make evaluate-real-v5-less-than
make evaluate-real-v5-inequality
make evaluate-real-v5-dictionary-inequality
make evaluate-real-v5-parameterized-less-than
make evaluate-real-v5-string-parameter-less-than
make evaluate-real-v5-raises-less-than
make evaluate-real-v5-raises-greater-than
make evaluate-real-v5-keyed-extrema
make evaluate-real-v5-keyed-parameters
make evaluate-real-v5-parameter-dictionary-equality
make evaluate-real-v5-parameter-replace-equality
make evaluate-real-v5-comparison-helper
make evaluate-real-v5-dictionary-comparison-helper
make evaluate-real-v5-namespace-callback
make evaluate-real-v5-warning-callback
make evaluate-real-v6-suite
make evaluate-real-v7-suite
make evaluate-schema-validation
make evaluate-real-v8
make evaluate-real-v8-filename-dispatch
make evaluate-real-v8-descriptor-fixtures
make evaluate-real-v9
make evaluate-real-v9-cached-registration
make evaluate-fixture-getter-validation
make evaluate-fixture-marks
make evaluate-fixture-receivers
make evaluate-fixed-budget
make evaluate-branch-ranking
make evaluate-fixture-stream-budget
make evaluate-literal-parser-ranking
make evaluate-fresh-method-budget
make evaluate-real-fresh-method
make evaluate-consumed-generator
make evaluate-sqlparse-generator
make evaluate-outer-generator
make evaluate-inner-generator
make evaluate-lexer-rule
make evaluate-split-registration
make evaluate-eager-sql
make evaluate-joined-sql
make evaluate-heldout-ranking
make evaluate-local-receiver
make evaluate-bound-alias
make evaluate-real-bound-alias
make evaluate-package-method
make evaluate-module-fixture
make evaluate-export-list
make evaluate-real-export-list
make evaluate-export-membership
make evaluate-real-export-membership
make evaluate-export-reader-history
make evaluate-trendspyg-membership
make evaluate-export-loop
make evaluate-data-read-ties
make evaluate-export-equality
make evaluate-ulid-mock-api
make evaluate-fixture-instances
make evaluate-real-fixture-instances
make evaluate-inherited-members
make evaluate-real-inherited-members
make evaluate-construction-members
make evaluate-local-class-members
make evaluate-inherited-read-ties
make evaluate-setup-properties
make evaluate-evidence-priority
make evaluate-annotation-impact
make evaluate-postponed-imports
make evaluate-test-package-alias
make evaluate-guarded-typing
make evaluate-initialization-impact
make evaluate-module-scope
make evaluate-package-dispatch
make evaluate-batch-pipeline
make evaluate-exported-helper
make evaluate-argument-dispatch
make evaluate-receiver-dispatch
make evaluate-formatter-exports
make evaluate-returned-wrappers
make evaluate-retry-wrappers
make evaluate-retry-cells
make evaluate-async-dispatch
make evaluate-retry-policy
make evaluate-policy-transfer
make audit-accuracy
make evaluate-http-dispatch
make evaluate-real-v6
make evaluate-real-v7
make verify-semantic-determinism
```

All eight historical hash-seed, snapshot order and cold/prepared
combinations reproduced the three original digests. The historical
evaluation scripts and source archives remain unchanged.

## First findings

- The first focused development replay covered 426 cases before the final
  adapters. On the earlier 18, it recorded 137 TP, 75 FP and 12 FN
  unchanged. A later full development replay with the file validator,
  inherited lookup and remaining precision checks recorded 140 TP, 45 FP
  and nine FN. Both are development measurements. The first prospective
  observation was made only after the source, settings and code freeze.
- The independent review supplied failing controls for early execution,
  fixture and unittest lifecycle prerequisites, invalid annotations,
  identity leaks, class order, evidence category stability and cached
  depth limits. [Corrections and tests](EVIDENCE.md) document the fixes.
- An intermediate focused run passed 374 Python tests. The first
  overlapping fast run collected an earlier export contract and had
  1,955 passes and two failures. The demo receipt and ablation export
  disagreed with the updated validation of mechanisms. The original
  failure was retained for diagnosis. The illustration format is now
  explicitly distinct from measured authored cases.
- The initial full browser run under memory pressure and host suspension
  ended with 322 passes and 74 failures. The first accessibility run
  recorded 87 passes and one teardown timeout. The individual repeat
  passed. Baseline updates only cover intentionally changed screens.
- The macOS run cannot enforce the Linux address-space limit. The
  actual Linux-only regression passed separately in the ARM64 Python
  3.12.16 container, one test in 1.53 s. The selected test was
  `tests/test_execution.py::test_linux_address_space_limit`.

## Handoff checks

- `make check-static` passed after fixing one import-group spacing issue in
  a new CLI test. Ruff checked formatting on 722 Python files. Strict
  mypy on the production package covered 144 source files.
- The corrected `make check-fast` passed 2,034 tests plus the authored
  evaluation and fixed-budget replay. The final focused run
  (`.venv/bin/pytest --no-cov tests/test_lifecycle_*.py`) passed 391
  tests, including additional restoration, CLI and comparison controls.
  Rerunning `make check-fast` with those additions passed 2,048 tests
  and both evaluations. The final `make check` passed 6,749 tests with
  one macOS skip and 136 warnings. Production package coverage was 92%.
  See [Validation](../../docs/VALIDATION.md) for warning counts and scope.
- `make verify-lifecycle-determinism` passed all eight independent
  processes in 2,706.70 seconds of elapsed time under concurrent load.
  Each seed (11 and 73), snapshot order (forward and reverse), and mode
  (cold and prepared) reproduced the report and matrix hashes below,
  the original fresh observation and the negative release decision.
  Four syntax warnings per process came from parsing the captured
  source. The report references the same first resource trial each time.
- `make evaluate-lifecycle-flow` replayed 454 observations and reproduced
  the [pinned artifacts](pins.json). `make audit-lifecycle-flow` accounted
  for 1,313 distinct case and test pairs on the semantic reference.
  They comprised 58 misses, 568 draft false positives, 383 uncertain
  picks and 304 additional budget-only rows. The latter count excludes
  rows already counted for another issue.
- A separate handoff calculation read the materialized report and
  deduplicated views, verified the parent and fresh records verbatim,
  and recomputed all 199,760 case, order, pool and cutoff cells. It
  checked 54,480 protected count comparisons and verified edge direction
  and identities on 73,664 successor selections across the 32 projections.
  It reconciled the 49 additions, 61 removals and 42 restorations.
  This is a consistency check, with no independent human adjudication.
- `make compare-lifecycle-flow`, `make explain-lifecycle-flow` and
  `make export-lifecycle-comparison` all worked with `MATERIALIZED=1`.
  Seven locally generated files passed the actual TypeScript reader,
  covering 270 rows and 118 bilateral traces. The local workflow
  needs no analysis server to generate a comparison.
- The first streamed lifecycle check found an unavailable evidence
  projection for a restored Scrape.do fallback. The read-only correction
  checks the original evidence across all 32 successor arms. The complete
  rerun of `make verify-lifecycle-comparisons` accepted 14,708 files.
  [Review and reader timings](../../docs/DASHBOARD_REVIEW.md#lifecycle-comparison)
  preserve the first failure, measured reuse and stream digests.
- `make verify-pilot` passed locally after the UI build. The browser
  suite ran 396 tests successfully and then 398 successfully after
  adding two more comparisons. The latter included 118 desktop Chromium,
  118 Pixel 7, 54 Firefox, 54 desktop WebKit and 54 iPhone 13 checks.
  No failures, skips or retries. Node printed 15 color-environment notices
  and the test harness emitted one Starlette deprecation warning.
  Following a JSX spacing fix, 108 affected browser checks passed.
  The Linux ARM64 run matched all 26 visual comparisons. All 88 axe
  checks passed, including 38 with incomplete contrast checks. All
  20 affected scans passed again after the spacing correction.
  [Supplementary contrast inspection](../../docs/DASHBOARD_REVIEW.md#supplementary-contrast-inspection)
  documents every flagged target. These checks do not certify WCAG compliance.

## Materialized hashes

| Output | SHA-256 |
| --- | --- |
| Report | `5ed3a3fef3b438d94c3123a4f1f77a03e85b3b46ea384a990bbe1a04a7cb06bb` |
| Budget matrix | `04116daa4fc5a14b8b6a130f6490d4f4d1fbf28f40dfaddcb10edc3c89b7456a` |
| First prospective observation | `4bb10a093b759e136ac9a70617995b6dd0b5038c54a4a1427d3ef363e11b1bc8` |
| Audit | `2c2153d75ae9355180b64365410cbc8af3309005d79542a14351f0d11bd393fc` |
| Inventory | `c5971a529f405ae2914f39d5c06f6d8c7896245dde95cc943dd433483e487edb` |
| Deltas | `7748bf6e03ce581b8d87f8794288bcec0bdbee8f3f252a9f11aca78c3fd26424` |

The last three hashes document the derived audit outputs at handoff.
The pins cover the report, matrix, sealed inputs and original observations.
An invalid escape warning appeared four times on stderr in the default
evaluation, from parsing `tests/server.py` line 59 as data. It did not
alter JSON output. The source review for `life_registry` also reproduced
as valid JSON with stdout kept separate.

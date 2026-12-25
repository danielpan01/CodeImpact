# Local verification log

[Decision](README.md) · [Protocol](RELEASE.md) · [Fresh source screen](screen/TRACE.md) · [Cost](PERFORMANCE.md)

The starting branch was clean local main at
`349c2e7e1c8756c44fe0d5026544d511b19c37f3`. Use Python 3.12
from the CodeImpact environment. Times are elapsed seconds on macOS
ARM64, CPython 3.12.0. Some verification jobs ran concurrently.
The fresh-process benchmark ran separately. Do not compare timings
from concurrent runs as performance evidence.

## Original observations

The first measurement used exclusive file creation after checking
the candidate and source manifests. The rows below name the actual
offline entry points where a temporary capture driver was used.
The fresh job called `scripts.scope_study.fresh` and saved the result
before running historical replay. Assembly read that file and the
first raw trials. The aggregate elapsed time includes the three
capture steps. No command provided here rewrites those observations.
Run `make evaluate-module-scope` to verify them.

The early four scope replays compared the frozen results. The
subsequent replays also verify the extra vetoes and expanded budget
tables. Reverse means reverse file insertion order in both snapshots.
Cold repeats the historical reference arms and per-test proof work.
The first full check started before the final CLI and safety tests were
included. The final full check includes those tests.

| Record | SHA-256 |
| --- | --- |
| `../http-dispatch-v1/first-result.json` | `86287ad00c7bd81b5b1ef3bd5934604dc9134625d365adb9c2f2d25e5999905a` |
| `screen/freeze.json` | `2cd7c3d24c4745e600fe8bfeb11439917952957a4cfa55b51fbd0943ac6e8b6f` |
| `freeze.json` | `4ac85a62fddea06faff3bdcdcfb3108e775bafa872621599425e79d6e09501a6` |
| `sources.json` | `460277516d901a72c6c57ccd9fa7b07382ae0fc8752ed60222883fe4378fa815` |
| `resources.json` | `30caec2d6fed560e663fa0c8c63589e12f28d755d83afa7580b89d279c13bcd4` |
| `fresh-first.json` | `2f1657e655d1b38bc6265f7603ec4d2cda64ee8266397207fa56b0b0a020c48a` |
| `first-result.json` | `3396021037e5614d68ffb2af9bac4d699a8b9f095c12f5c6d8f69a37fe830e82` |
| `../../reports/module-scope-picks-v1.json` | `8c4ef3c6eb4180f7b35c6cde78a436afae5e3c2c73925db0c94e41ef1282ac4f` |
| `../../scripts/scope_safety.py` | `e8093d4815b2f2d90360716fbdb59240d9dfe6959509f1f1fac757e90c691db5` |

## Existing replays

| Job | Command or operation | Hash seed | Exit | Seconds |
| --- | --- | ---: | ---: | ---: |
| audit | `make audit-accuracy` | 11 | 0 | 4.127 |
| http | `make evaluate-http-dispatch` | 11 | 0 | 71.614 |
| evaluate-fixed-budget | `make evaluate-fixed-budget` | 11 | 0 | 0.927 |
| evaluate-real-v6-pytest-registration | `make evaluate-real-v6-pytest-registration` | 11 | 0 | 36.958 |
| evaluate-initialization-impact | `make evaluate-initialization-impact` | 11 | 0 | 19.373 |
| evaluate-split-registration | `make evaluate-split-registration` | 11 | 0 | 66.002 |
| evaluate-evidence-priority | `make evaluate-evidence-priority` | 11 | 0 | 15.504 |
| evaluate-fixture-instances | `make evaluate-fixture-instances` | 11 | 0 | 5.914 |
| evaluate-module-fixture | `make evaluate-module-fixture` | 11 | 0 | 29.850 |
| http-11-1 | `make evaluate-http-dispatch 'IMPACT_FLAGS=--verify-only --reverse'` | 11 | 0 | 96.361 |
| evaluate-fixture-marks | `make evaluate-fixture-marks` | 11 | 0 | 23.310 |
| evaluate-guarded-typing | `make evaluate-guarded-typing` | 11 | 0 | 12.566 |
| evaluate-test-package-alias | `make evaluate-test-package-alias` | 11 | 0 | 9.148 |
| evaluate-postponed-imports | `make evaluate-postponed-imports` | 11 | 0 | 3.622 |
| http-73-0 | `make evaluate-http-dispatch IMPACT_FLAGS=--verify-only` | 73 | 0 | 80.844 |
| http-73-1 | `make evaluate-http-dispatch 'IMPACT_FLAGS=--verify-only --reverse --cold'` | 73 | 0 | 177.313 |
| evaluate-returned-wrappers | `make evaluate-returned-wrappers` | 11 | 0 | 23.958 |
| evaluate-retry-wrappers | `make evaluate-retry-wrappers` | 11 | 0 | 39.215 |
| evaluate-retry-cells | `make evaluate-retry-cells` | 11 | 0 | 56.398 |
| evaluate-async-dispatch | `make evaluate-async-dispatch` | 11 | 0 | 90.267 |
| evaluate-retry-policy | `make evaluate-retry-policy` | 11 | 0 | 110.858 |
| evaluate-policy-transfer | `make evaluate-policy-transfer` | 11 | 0 | 360.879 |
| evaluate-annotation-impact | `make evaluate-annotation-impact` | 11 | 0 | 43.017 |
| evaluate-formatter-exports | `make evaluate-formatter-exports` | 11 | 0 | 33.696 |
| evaluate-eager-sql | `make evaluate-eager-sql` | 11 | 0 | 154.918 |
| evaluate-fixture-stream-budget | `make evaluate-fixture-stream-budget` | 11 | 0 | 4.873 |
| evaluate-real-fixture-instances | `make evaluate-real-fixture-instances` | 11 | 0 | 3.169 |
| evaluate-fixture-getter-validation | `make evaluate-fixture-getter-validation` | 11 | 0 | 33.585 |
| evaluate-fixture-receivers | `make evaluate-fixture-receivers` | 11 | 0 | 36.152 |
| evaluate-real-v9-cached-registration | `make evaluate-real-v9-cached-registration` | 11 | 0 | 8.135 |

## Source, measurements and replays

| Job | Command or operation | Hash seed | Exit | Seconds |
| --- | --- | ---: | ---: | ---: |
| development | `Pre-freeze historical comparison only` | 11 | 0 | 43.084 |
| profile | `make profile-scope` | 11 | 0 | 9.549 |
| quiet | `make benchmark-scope` | 11 | 0 | 230.339 |
| first-fresh | `scope_study.fresh (exclusive first capture)` | 11 | 0 | 8.798 |
| first-history | `scope_study.history (387 cases)` | 11 | 0 | 39.973 |
| first-assembly | `scope_study.assemble (exclusive first capture)` | 11 | 0 | 8.933 |
| initial-measurement | `Three capture steps including driver overhead` | 11 | 0 | 57.737 |
| screen | `.venv/bin/python -m scripts.scope_screen` | 11 | 0 | 0.491 |
| mirror | `.venv/bin/python -W ignore::SyntaxWarning -m scripts.scope_screen --mirrors PATH` | 11 | 0 | 28.752 |
| scope-11-0 | `make evaluate-module-scope` | 11 | 0 | 58.388 |
| scope-73-1 | `make evaluate-module-scope 'SCOPE_FLAGS=--reverse --cold --verify-only'` | 73 | 0 | 246.533 |
| scope-73-0 | `make evaluate-module-scope SCOPE_FLAGS=--verify-only` | 73 | 0 | 104.292 |
| scope-11-1 | `make evaluate-module-scope 'SCOPE_FLAGS=--reverse --verify-only'` | 11 | 0 | 94.484 |
| replay-11-0 | `make evaluate-module-scope` | 11 | 0 | 127.925 |
| replay-73-1 | `make evaluate-module-scope 'SCOPE_FLAGS=--reverse --cold --verify-only'` | 73 | 0 | 383.030 |
| replay-73-0 | `make evaluate-module-scope SCOPE_FLAGS=--verify-only` | 73 | 0 | 114.346 |
| replay-11-1 | `make evaluate-module-scope 'SCOPE_FLAGS=--reverse --verify-only'` | 11 | 0 | 124.121 |

## Checks

The independent reconstruction used sorted label eligibility, set differences and transitive graph closure from the two exported files. All 19,600 score views, 23,520 comparisons and 1,771 recommendation displays agreed. It counted 49,935 reachable edge occurrences across both revisions, including edges shared between tests. A separate pass also displayed and validated all 1,760 shipped witnesses, reading the pinned historical comparison once.

| Job | Command or operation | Hash seed | Exit | Seconds |
| --- | --- | ---: | ---: | ---: |
| verify-pilot | `make verify-pilot` | 11 | 0 | 1.882 |
| focused | `.venv/bin/pytest --no-cov tests/test_scope_body.py tests/test_scope_cli.py tests/test_scope_companion.py tests/test_scope_engine.py tests/test_scope_evaluation.py tests/test_scope_screen.py` | 11 | 0 | 16.663 |
| focused-final | `.venv/bin/pytest --no-cov tests/test_scope_body.py tests/test_scope_cli.py tests/test_scope_companion.py tests/test_scope_engine.py tests/test_scope_evaluation.py tests/test_scope_safety.py tests/test_scope_screen.py` | 11 | 0 | 44.486 |
| fast | `make check-fast` | 11 | 0 | 103.870 |
| pilot-final | `make verify-pilot` | 11 | 0 | 3.509 |
| views-independent | `Independent list, count and reachability reconstruction` | 73 | 0 | 5.214 |
| full | `make check TEST_WORKERS=6` | 73 | 0 | 842.718 |
| views-shipped | `Display and verify all shipped recommendation paths` | 73 | 0 | 3.655 |
| safety-replay | `scope_safety.Experiment, 392 cases, reverse insertion order, cold proof` | 73 | 0 | 87.959 |
| full-final | `make check TEST_WORKERS=6` | 73 | 0 | 1017.929 |

## Comparison commands

All paired terminal and JSON outputs matched across seeds. The two unknown-case probes are expected usage errors. The complete unchanged comparison export has SHA-256 `be4d15dbc0f365c8e267708171da1f1534e603823845c0d677667b1cdcbd048b`.

| Job | Command or operation | Hash seed | Exit | Seconds |
| --- | --- | ---: | ---: | ---: |
| cli-removed-11 | `make compare-scope CASE=backoff_giveup FILTER=removed` | 11 | 0 | 2.529 |
| cli-removed-73 | `make compare-scope CASE=backoff_giveup FILTER=removed` | 73 | 0 | 2.737 |
| cli-backoff-11 | `make explain-scope CASE=backoff_giveup TEST=tests/test_backoff.py::test_on_predicate` | 11 | 0 | 2.630 |
| cli-backoff-73 | `make explain-scope CASE=backoff_giveup TEST=tests/test_backoff.py::test_on_predicate` | 73 | 0 | 3.140 |
| cli-retained-11 | `make explain-scope CASE=backoff_giveup TEST=tests/test_backoff.py::test_on_predicate_max_time` | 11 | 0 | 3.164 |
| cli-retained-73 | `make explain-scope CASE=backoff_giveup TEST=tests/test_backoff.py::test_on_predicate_max_time` | 73 | 0 | 2.605 |
| cli-disabled-11 | `make explain-scope CASE=cachetools_locked TEST=tests/test_wrapper.py::NoneWrapperTest.test_decorator` | 11 | 0 | 2.420 |
| cli-disabled-73 | `make explain-scope CASE=cachetools_locked TEST=tests/test_wrapper.py::NoneWrapperTest.test_decorator` | 73 | 0 | 2.257 |
| cli-typed-11 | `make explain-scope CASE=cachetools_locked TEST=tests/test_wrapper.py::DecoratorTestMixin.test_decorator_typed` | 11 | 0 | 2.258 |
| cli-typed-73 | `make explain-scope CASE=cachetools_locked TEST=tests/test_wrapper.py::DecoratorTestMixin.test_decorator_typed` | 73 | 0 | 2.450 |
| cli-repaired-11 | `make explain-scope CASE=humanize_private TEST=tests/test_time.py::test_date_and_delta REFERENCE=shipped` | 11 | 0 | 2.662 |
| cli-repaired-73 | `make explain-scope CASE=humanize_private TEST=tests/test_time.py::test_date_and_delta REFERENCE=shipped` | 73 | 0 | 2.692 |
| cli-polite-11 | `make explain-scope CASE=polite_headers TEST=tests/test_cache.py::test_expires_caps_a_longer_local_ttl FORMAT=json` | 11 | 0 | 2.293 |
| cli-polite-73 | `make explain-scope CASE=polite_headers TEST=tests/test_cache.py::test_expires_caps_a_longer_local_ttl FORMAT=json` | 73 | 0 | 2.103 |
| cli-inherited-11 | `make explain-scope CASE=init_guard TEST=tests/test_i18n.py::TestActivate.test_none_locale REFERENCE=shipped` | 11 | 0 | 2.318 |
| cli-inherited-73 | `make explain-scope CASE=init_guard TEST=tests/test_i18n.py::TestActivate.test_none_locale REFERENCE=shipped` | 73 | 0 | 2.689 |
| cli-early-11 | `make compare-scope GROUP=stage-b FILTER=unaffected` | 11 | 0 | 2.989 |
| cli-early-73 | `make compare-scope GROUP=stage-b FILTER=unaffected` | 73 | 0 | 2.797 |
| cli-fresh-11 | `make compare-scope GROUP=fresh REFERENCE=shipped BUDGET=5` | 11 | 0 | 2.994 |
| cli-fresh-73 | `make compare-scope GROUP=fresh REFERENCE=shipped BUDGET=5` | 73 | 0 | 2.369 |
| cli-all-11 | `make compare-scope GROUP=all FORMAT=json` | 11 | 0 | 2.382 |
| cli-all-73 | `make compare-scope GROUP=all FORMAT=json` | 73 | 0 | 2.305 |
| cli-unknown-11 | `make compare-scope CASE=missing` | 11 | 2 | 2.348 |
| cli-unknown-73 | `make compare-scope CASE=missing` | 73 | 2 | 2.248 |

## Development tests

These are development observations, including expected failures before the corresponding implementation. The early integration probe named `engine-green` failed because the companion entry point was still under construction. `engine-linked` passed after integration. The [adversarial review](SAFETY.md) records the additional negative controls after measurement. The first error exploration and later targeted failures are separate from the full check.

| Job | Command or operation | Hash seed | Exit | Seconds |
| --- | --- | ---: | ---: | ---: |
| evaluate | `make evaluate` | 11 | 0 | 0.522 |
| body-red | `.venv/bin/pytest --no-cov -x tests/test_scope_body.py` | 11 | 1 | 2.100 |
| body-noop | `.venv/bin/pytest --no-cov tests/test_scope_body.py` | 11 | 1 | 6.323 |
| body-green | `.venv/bin/pytest --no-cov tests/test_scope_body.py` | 11 | 0 | 2.674 |
| engine-red | `.venv/bin/pytest --no-cov tests/test_scope_engine.py` | 11 | 1 | 0.584 |
| engine-green | `.venv/bin/pytest --no-cov tests/test_scope_engine.py` | 11 | 1 | 1.797 |
| engine-linked | `.venv/bin/pytest --no-cov tests/test_scope_engine.py` | 11 | 0 | 4.308 |
| profile-dev | `.venv/bin/python -m scripts.profile_scope` | 11 | 0 | 10.004 |
| metrics-red | `.venv/bin/pytest --no-cov tests/test_scope_evaluation.py` | 11 | 1 | 0.282 |
| metrics-green | `.venv/bin/pytest --no-cov tests/test_scope_evaluation.py` | 11 | 0 | 0.587 |
| cleanup-red | `.venv/bin/pytest --no-cov tests/test_scope_body.py -k 'cleanup or conftest'` | 11 | 1 | 1.160 |
| cleanup-green | `.venv/bin/pytest --no-cov tests/test_scope_body.py` | 11 | 0 | 3.102 |
| invalid-red | `.venv/bin/pytest --no-cov tests/test_scope_body.py -k malformed` | 11 | 1 | 0.598 |
| invalid-green | `.venv/bin/pytest --no-cov tests/test_scope_body.py -k malformed` | 11 | 0 | 0.594 |
| keys-red | `.venv/bin/pytest --no-cov tests/test_scope_engine.py -k alternate_key` | 11 | 1 | 3.206 |
| keys-green | `.venv/bin/pytest --no-cov tests/test_scope_engine.py -k alternate_key` | 11 | 0 | 2.958 |
| prefreeze-tests | `.venv/bin/pytest --no-cov tests/test_scope_body.py tests/test_scope_companion.py tests/test_scope_evaluation.py tests/test_scope_engine.py` | 11 | 0 | 11.072 |
| cli-red | `.venv/bin/pytest --no-cov tests/test_scope_cli.py -x` | 11 | 1 | 0.298 |
| cli-coverage-red | `.venv/bin/pytest --no-cov tests/test_scope_cli.py` | 11 | 1 | 3.600 |
| cli-coverage-green | `.venv/bin/pytest --no-cov tests/test_scope_cli.py` | 11 | 0 | 4.772 |
| safety-red | `.venv/bin/pytest --no-cov tests/test_scope_safety.py -x` | 11 | 1 | 1.181 |
| safety-frozen-red | `First 13 adversarial tests against original scope_engine` | 11 | 1 | 10.294 |
| safety-frozen-red2 | `Expanded 15 adversarial tests against original scope_engine` | 11 | 1 | 7.916 |
| safety-green | `.venv/bin/pytest --no-cov tests/test_scope_safety.py` | 11 | 0 | 11.737 |
| safety-alias-red | `.venv/bin/pytest --no-cov tests/test_scope_safety.py -k 'computed or maxsize'` | 11 | 1 | 3.025 |
| safety-final | `.venv/bin/pytest --no-cov tests/test_scope_safety.py` | 11 | 0 | 11.632 |
| views-red | `.venv/bin/pytest --no-cov tests/test_scope_cli.py -k pinned_matrix` | 11 | 1 | 4.723 |

## Linux-only test

The macOS suite skips `tests/test_execution.py::test_linux_address_space_limit`.
This test ran separately in the existing Colima profile with
the cached ARM64 image pinned to
`python@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76`.
The [previous read-only recipe](../http-dispatch-v1/COMMANDS.md) applies,
using `--pull=never`, the pinned digest and just the development lock.
Only CodeImpact source and the two worker test files were mounted with
that lock. Dependencies went into temporary container storage. Python
3.12.16 and pytest 9.2.0 reported one passed in 1.10 s, test call
0.14 s. The container exited and the profile returned to stopped state.
No upstream library under analysis was executed or installed.

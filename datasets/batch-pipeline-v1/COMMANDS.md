# Reproduction and verification

## Starting point

Local `main`, `origin/main` and the remote main ref matched the merge
of [PR 171](https://github.com/danielpan01/CodeImpact/pull/171) at
`b9fe7ffbf214805d93c14ffc706233a728cf35cb`. The worktree was clean.
[Hosted CI](https://github.com/danielpan01/CodeImpact/actions/runs/51720703284)
finished with six passing jobs for that commit. These checks cover
the starting point. The new candidate was tested locally.

Before editing, `PYTHONHASHSEED=11 make evaluate-package-dispatch`
passed in 127.376 s. The 395 cases matched the saved report,
SHA-256 `6c5a4b836de1d81fbfb323f5cf1c6a9e64224fd365aebdff028345aa8a61c18a`.
Budget export `63680509991bd396efaab9453fa11ccfd66a73711b5e2676f0e97137925f612f`
and first fresh `f57699ea6663a4744a2d4cdc39f5b2dac34119379de346b598e991059fb949d0`
also matched.

## Development and screen

The initial fixture, loop, path and integration regressions preceded
their implementations. The missing APIs failed first. Subsequent
negative controls exposed unsupported eager effects, configuration
and logging substitutions and an output collision. The development
checks passed after tightening the guards, before opening the holdout.
The separate screen verified the mechanical ledger for all 80 bare
stores and regenerated selected captures from them. No upstream
project was imported, installed, checked out or run.

```sh
.venv/bin/python -W 'ignore:invalid escape sequence:SyntaxWarning' -m scripts.batch_screen
# Optional reconstruction if the original bare stores are available
.venv/bin/python -W 'ignore:invalid escape sequence:SyntaxWarning' -m scripts.batch_screen --mirrors /private/tmp/ci172/holdout
```

The second command is the serial equivalent of checking the ledgers
in parallel and reconstructing the selected captures separately.
The first works offline with only this repository. See the
[screen protocol](screen/PROTOCOL.md) for quotas and stops and
[release contract](RELEASE.md) for the decision rules.

## First measurement

The frame and protocol preceded source inspection. The screen,
labels and implementation were sealed separately. The screen's
`freeze.json` hashes to
`21e25b974235f4d82f50a040892ea42e9fba64af278715eed8c24fe17f1aa050`.
After both study seals matched, a fresh seed-11 process called
`scripts.batch_study.fresh(FREEZE, SOURCE)` once. It wrote
`fresh-first.json` exclusively in 36.907 s including startup. The
resource receipt and first full comparison were also created
exclusively. No selection, labels, inference, budgets or gates changed
after measuring fresh data. Subsequent inspection and tests use the
frozen result. The [driver](../../scripts/evaluate_batch_pipeline.py)
recreates the result in memory and checks every byte before export.
It never replaces these receipts.

| Receipt | SHA-256 |
| --- | --- |
| [Implementation](freeze.json) | `1beef232893c5a2bcd60fd02fddb4a9d920bb982a0024f221f041dd68c76111d` |
| [Source and annotations](sources.json) | `68f271d881303df4b48f8e7fcc478540cb3f5f2a8eb02fdfd398e1ee04f99a26` |
| [First fresh](fresh-first.json) | `e8614635bed98d2915175bada6f8782d6e79a5145ad003dcb3eb5de8f3e0ae21` |
| [Resource trial](resources.json) | `4f2e00af3ccdc1c996b6947ff2d528f093ce64472176ab35ac26b46db532d2e8` |
| [First full result](first-result.json) | `0b80f22199020710032cb492f0698bbca79d653dbafa93c05c8f83cf1df54a46` |
| Generated budget tables | `28849f12e3643d1afdee7c13decd4aa5bb2a09ee55e244b48e39254821868600` |

## Inspection and platform checks

Text and JSON inspection passed for the Cucco rank changes, directory
proof and missing watcher callback. Rendering every definition in the
module-scope, package and new samples covered 243 detail views. A
comparison of all 395 older cases found no changes to the prior
exclusions or existing recommendation witnesses.

The Linux-only address-space test ran separately in the existing
Colima profile using the [read-only recipe](../http-dispatch-v1/COMMANDS.md#linux-check-and-screen-verification).
This run used `--pull=never` and cached image
`python@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76`.
Only CodeImpact source, the two worker test files and its development
lock were mounted. The ephemeral environment used Python 3.12.16 and
pytest 9.2.0. One test passed in 2.35 s, with a 0.26 s call. The
temporary container exited. The profile returned to its original
stopped state.

## Determinism and independent arithmetic

The standard replay regenerated both exports with the recorded hashes.
The four cold runs used separate processes, seeds 11 and 73, and
normal and reversed file insertion order on both snapshots. Revision
direction stayed fixed. All four reproduced the first fresh result,
full receipt and budget matrix byte for byte. The historical references
were rebuilt from source in cold mode. No analysis cache persisted
between processes.

A separate arithmetic pass over the exports reconstructed pool filters
and picks, classifications, missed affected IDs, precision and recall
fractions, first affected rank and saturation. It checked 35,730 scores,
55,580 deltas and 1,080 aggregate cells. The graph pass followed all
1,845 recommendation paths (159 direct, 263 resolved, 1,423 conservative)
from test to changed endpoint. It compared both sides of each new
call against the recorded edge ranges and checked all 395 inherited
orders, exclusions and witnesses. No drift was found.

## Test outcomes

The focused suite passed 253 tests. The fast target passed 919 tests
plus the corpus and fixed-budget checks. The full target passed 5,620
tests with one macOS skip, 92% reported coverage and a successful
production web build. The 94 warnings came from the test client
deprecation and escaped slashes in historical source. The skipped
Linux test passed separately. Pilot verification passed during the
run and again after the build. No dashboard changes required browser
testing.

## Local checks

Commands ran at repository root with the indicated `PYTHONHASHSEED`.
Elapsed times include startup. Verification jobs overlapped. The
[resource trial](PERFORMANCE.md) ran separately on a quiet host.
Exit 0 for the benchmark and evaluation indicates successful measurement
or reproduction. The decision inside the receipt remains negative.

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make benchmark-batch` | 11 | 0 | 680.558 |
| `.venv/bin/python -W 'ignore:invalid escape sequence:SyntaxWarning' -m scripts.batch_screen` | 11 | 0 | 5.727 |
| `.venv/bin/pytest --no-cov tests/test_batch_*.py` | 11 | 0 | 76.850 |
| `make check-fast` | 11 | 0 | 582.357 |
| `make check TEST_WORKERS=6` | 73 | 0 | 1333.835 |
| `make verify-pilot` | 11 | 0 | 9.238 |
| `make verify-pilot` | 11 | 0 | 1.534 |
| `make compare-batch CASE=pkg_cucco BUDGET=5` | 11 | 0 | 21.584 |
| `make compare-batch TEST=tests/test_batch.py::TestConfig.test_process_files FORMAT=json` | 11 | 0 | 24.368 |
| `make compare-batch TEST=tests/test_batch.py::TestConfig.test_watch` | 11 | 0 | 22.661 |
| `make evaluate-batch-pipeline` | 11 | 0 | 425.696 |
| `make evaluate-batch-pipeline 'BATCH_FLAGS=--cold --verify-only'` | 11 | 0 | 822.715 |
| `make evaluate-batch-pipeline 'BATCH_FLAGS=--cold --reverse --verify-only'` | 11 | 0 | 824.451 |
| `make evaluate-batch-pipeline 'BATCH_FLAGS=--cold --verify-only'` | 73 | 0 | 822.121 |
| `make evaluate-batch-pipeline 'BATCH_FLAGS=--cold --reverse --verify-only'` | 73 | 0 | 822.176 |

## Prior offline comparisons

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make evaluate-package-dispatch` | 11 | 0 | 127.376 |
| `make audit-accuracy` | 11 | 0 | 12.795 |
| `make evaluate-http-dispatch` | 11 | 0 | 242.903 |
| `make evaluate-module-scope` | 11 | 0 | 174.617 |
| `make evaluate-fixture-instances` | 11 | 0 | 14.567 |
| `make evaluate-real-fixture-instances` | 11 | 0 | 5.303 |
| `make evaluate-module-fixture` | 11 | 0 | 55.548 |
| `make evaluate-fixture-marks` | 11 | 0 | 51.636 |
| `make evaluate-fixture-receivers` | 11 | 0 | 38.739 |
| `make evaluate-fixture-stream-budget` | 11 | 0 | 4.581 |
| `make evaluate-real-v6-pytest-registration` | 11 | 0 | 57.969 |
| `make evaluate-evidence-priority` | 11 | 0 | 24.968 |
| `make evaluate-test-package-alias` | 11 | 0 | 9.972 |
| `make evaluate-formatter-exports` | 11 | 0 | 30.382 |
| `make evaluate-guarded-typing` | 11 | 0 | 17.524 |
| `make evaluate-annotation-impact` | 11 | 0 | 38.841 |
| `make evaluate-consumed-generator` | 11 | 0 | 25.091 |
| `make evaluate-inner-generator` | 11 | 0 | 124.353 |
| `make evaluate-outer-generator` | 11 | 0 | 54.520 |
| `make evaluate-sqlparse-generator` | 11 | 0 | 21.996 |
| `make evaluate-real-v4-reexports` | 11 | 0 | 41.286 |
| `make evaluate-split-registration` | 11 | 0 | 304.822 |
| `make evaluate-package-method` | 11 | 0 | 41.771 |
| `make evaluate-policy-transfer` | 11 | 0 | 453.010 |

All 948 tracked files in `datasets`, `benchmarks` and `corpus`
matched their original Git objects from the merge commit. Historical
labels, eligibility, source captures and first results remain intact.

# Verification log

## Starting point

Local `main`, its remote tracking ref and hosted `refs/heads/main`
pointed to `c166c103339d0352fd7170f66490bfd911490ed3`, the merge of
[PR #170](https://github.com/danielpan01/CodeImpact/pull/170). The
initial working tree and index were clean. Checked with
`git status --short --branch`, `git rev-parse HEAD`,
`git ls-remote origin refs/heads/main`, `gh pr view 170` and
`gh run view 51710637894`. The [hosted run](https://github.com/danielpan01/CodeImpact/actions/runs/51710637894)
covers the merged baseline only. All six jobs passed, including
the full check, browser, UI quality, evidence, corpus and retry jobs.

Before any edits, `PYTHONHASHSEED=11 make evaluate-module-scope`
returned 0 in 65.56 seconds. It verified four cases with prior
exclusions. The 392-case digest was
`3396021037e5614d68ffb2af9bac4d699a8b9f095c12f5c6d8f69a37fe830e82`
and its budget tables were
`8c4ef3c6eb4180f7b35c6cde78a436afae5e3c2c73925db0c94e41ef1282ac4f`.
The subsequent HTTP replay returned 387 cases at
`86287ad00c7bd81b5b1ef3bd5934604dc9134625d365adb9c2f2d25e5999905a`.

## Development and seals

The initial export tests failed without the resolver. Follow-up
red tests caught alias escapes, infeasible arguments, wildcard
filters, conditional comparisons, alternate writes, client imports
and package ancestry. Registry tests use synthetic renamed providers,
different orders and uncertain outcomes. Formatter controls distinguish
receiver identity from complete setup isolation. Projection tests
include direct edits, deletion, disabled settings and modified source
locations. Metrics tests require one common point of gain. Seal tests
mutate source and implementation records in temporary directories.

An early development-only integration run compared a raw input without
a default label to its normalized request and stopped on the mismatch.
The release checks both snapshot bodies against the original record
and separately validates the complete normalized request hash. The
corrected 392-case pass took 47.718 seconds. Only eight IDs entered.

The source-only reviewer verified the bounded bare mirrors and
screen before sharing the sealed inputs. The full mechanical capture
can be checked against the same bare stores without a checkout.

```sh
.venv/bin/python -m scripts.package_screen
.venv/bin/python -W 'ignore:invalid escape sequence:SyntaxWarning' -m scripts.package_screen --mirrors /private/tmp/ci171/holdout
```

The second command requires the local mirror directory, which is
outside the repository. The first and all evaluation commands work
offline from the pinned records. See [capture requirements](screen/TRACE.md#replay).

| Artifact | SHA-256 |
| --- | --- |
| [Source review](screen/freeze.json) | `92feed5178a1c0e3c9b33c570d8ca5b5d33c2158220eb07f7f1b7570d87f564c` |
| [Candidate](freeze.json) | `77d0ae2214c251d59924982bb3ee06eadc9714ac77d090fb78042c06149ea55c` |
| [Inputs and verifier](sources.json) | `568c0e39bb69cd55510925b440e006cb9aa77428ed65933ffa8d6ebb54c7ad80` |
| [First fresh result](fresh-first.json) | `f57699ea6663a4744a2d4cdc39f5b2dac34119379de346b598e991059fb949d0` |
| [First resource trial](resources.json) | `0da41b81ff1d70f4918ae27f9e89d614c6af6d46cfa7d33d6abf0188e4fe5c66` |
| [Combined study](first-result.json) | `6c5a4b836de1d81fbfb323f5cf1c6a9e64224fd365aebdff028345aa8a61c18a` |
| Generated budget tables | `63680509991bd396efaab9453fa11ccfd66a73711b5e2676f0e97137925f612f` |

The candidate and source inventory were saved with exclusive creation.
The first call to `scripts.package_study.fresh` ran after both seals
matched. It took 7.208 s with seed 11 and saved the three cases with
exclusive creation. The first resource measurement followed with no
other analysis jobs. Assembly used that first receipt directly.
The replay driver only reads these inputs. It writes into `reports/`.
Independent checks matched every score and comparison to the recorded
orders and labels, verified each added call and target in both
revisions, and followed all 1,780 evidence chains. The [inspector
examples](GUIDE.md) and README supplied ten distinct commands, all
successful. All 162 detail views from the scope sample and fresh
sample also rendered.

## Test reruns

An initial CLI fixture lacked the nested after-revision outcome.
The first focused and fast runs each failed that test. The concurrent
full run was interrupted after 1,159 passes to reload the corrected
fixture. All five replay and inspector tests then passed. No inference,
score, holdout label or decision code changed after freezing. The
repeated Python 3.12 warning about old regex escapes in captured text
is filtered in the source-screen test module. Its syntax errors remain
fatal.

The Linux-only address-space test skipped on macOS ran in the existing
Colima profile using the [read-only container recipe](../http-dispatch-v1/COMMANDS.md#linux-check-and-screen-verification).
The run used `--pull=never`, the cached
`python@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76`
image and the development lock only. Only CodeImpact source, the
two worker test files and that lock were mounted. The temporary
environment used Python 3.12.16 and pytest 9.2.0. One passed in
1.01 s, with a 0.13 s test call. The container exited and the
profile returned to its original stopped state.

## Successful local checks

Commands below ran in the repository root. Set `PYTHONHASHSEED` to
the indicated seed for the row. Elapsed times include command startup.
Several verification jobs overlapped. Only the separately scheduled
[resource run](PERFORMANCE.md) is suitable for the release timing gate.

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make benchmark-package` | 11 | 0 | 335.356 |
| `.venv/bin/pytest --no-cov tests/test_package_*.py` | 11 | 0 | 131.189 |
| `make check-fast` | 11 | 0 | 239.924 |
| `make check-fast` | 73 | 0 | 235.997 |
| `make check TEST_WORKERS=6` | 73 | 0 | 966.270 |
| `make verify-pilot` | 73 | 0 | 1.514 |
| `make evaluate-package-dispatch` | 11 | 0 | 169.616 |
| `make evaluate-package-dispatch 'PACKAGE_FLAGS=--cold --verify-only'` | 11 | 0 | 530.036 |
| `make evaluate-package-dispatch 'PACKAGE_FLAGS=--cold --reverse --verify-only'` | 11 | 0 | 583.524 |
| `make evaluate-package-dispatch 'PACKAGE_FLAGS=--cold --verify-only'` | 73 | 0 | 379.702 |
| `make evaluate-package-dispatch 'PACKAGE_FLAGS=--cold --reverse --verify-only'` | 73 | 0 | 582.751 |

All four cold runs matched the same first report, fresh receipt and
budget export. The canonical replay wrote both local reports. No
candidate or source bytes changed. The 223 focused tests passed.
Both fast checks passed 666 tests plus the corpus and fixed-budget
evaluations. The full run passed 5,367 tests with one platform skip,
92% reported coverage and a successful production web build. It
collected the screen module before the warning filter and reported
890 warnings. The focused and seed 73 fast reruns include that filter.
The pilot passed again against the rebuilt assets. No viewer behavior
changed, so the local browser suite was outside this change.

## Prior offline comparisons

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make audit-accuracy` | 11 | 0 | 4.181 |
| `make evaluate-http-dispatch` | 11 | 0 | 94.034 |
| `make evaluate-initialization-impact` | 11 | 0 | 24.258 |
| `make evaluate-test-package-alias` | 11 | 0 | 8.456 |
| `make evaluate-postponed-imports` | 11 | 0 | 3.223 |
| `make evaluate-guarded-typing` | 11 | 0 | 9.420 |
| `make evaluate-formatter-exports` | 11 | 0 | 20.226 |
| `make evaluate-returned-wrappers` | 11 | 0 | 24.944 |
| `make evaluate-fixture-instances` | 11 | 0 | 5.233 |
| `make evaluate-evidence-priority` | 11 | 0 | 16.790 |
| `make evaluate-real-v4-reexports` | 11 | 0 | 12.734 |
| `make evaluate-split-registration` | 11 | 0 | 77.460 |
| `make evaluate-module-fixture` | 11 | 0 | 17.107 |
| `make evaluate-fixture-marks` | 11 | 0 | 15.741 |
| `make evaluate-fixture-receivers` | 11 | 0 | 15.926 |
| `make evaluate-package-method` | 11 | 0 | 17.917 |
| `make evaluate-export-list` | 11 | 0 | 46.239 |
| `make evaluate-real-export-list` | 11 | 0 | 15.343 |
| `make evaluate-export-membership` | 11 | 0 | 45.686 |
| `make evaluate-real-export-membership` | 11 | 0 | 1.022 |
| `make evaluate-export-reader-history` | 11 | 0 | 0.818 |
| `make evaluate-export-loop` | 11 | 0 | 19.123 |
| `make evaluate-export-equality` | 11 | 0 | 19.874 |
| `make evaluate-real-v6-pytest-registration` | 11 | 0 | 80.226 |
| `make evaluate-bound-alias` | 11 | 0 | 3.857 |
| `make evaluate-real-bound-alias` | 11 | 0 | 11.687 |
| `make evaluate-policy-transfer` | 11 | 0 | 456.045 |

A final data integrity pass matched all 924 previously tracked files
under `datasets`, `corpus` and `benchmarks` to the merge commit. The
prior coverage, eligibility, labels and first observations remain
available in their original locations. No staging, commit or push
was performed.

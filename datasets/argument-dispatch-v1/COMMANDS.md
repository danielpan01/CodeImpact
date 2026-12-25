# Reproduction and checks

Local `main` was clean at [merged PR #173](https://github.com/danielpan01/CodeImpact/pull/173),
`71efba0d17e3d36705642d71df3f1c4d9c33b825`. Remote main matched.
All six jobs of [baseline CI](https://github.com/danielpan01/CodeImpact/actions/runs/51780225926)
passed. Only the baseline had hosted checks.

```sh
git status --short --branch
git rev-parse HEAD
git ls-remote origin refs/heads/main
PYTHONHASHSEED=11 make evaluate-exported-helper
```

Before editing the 401-case report reproduced SHA-256
`6dbb108efdbe16e7cd555a24612f87edbec8772d679b1ecc482cec34f8ff8e3e`,
budget matrix `5620d766fd8a8ea03c9f9f489b49e162d063573309adeda90f912e588a8b1837`
and first fresh `15b497c056bbbbdb01a2621c500b133bceb749838184fda5d479ea76aee5fe6c`.

## Before measurement

[Regressions](../../tests/test_argument_dispatch.py) preceded the
implementation. The first parser and bypass runs failed on missing
interfaces. Additional failing controls exposed eager setup, collection
and a second incoming call site at the same dispatcher. The last veto
requires location identity even when both calls share an edge.
[Release checks](../../tests/test_argument_release.py) cover the score
gate, resource populations, seals, capture and comparison details.

The [plan](screen/PROTOCOL.md) and [ordered frame](screen/frame.json)
preceded source inspection. Public metadata and file names came from the
local catalog. No target was checked out. Bare Git objects supplied the
first-parent pairs and complete supported source. The offline verifier
checks the screen freeze, ledger, disjoint histories, captured trees and
text, operation nodes, controls and labels. To additionally reconstruct
the mechanical screen from bare mirrors, supply the directory containing
`b01.git` through `b32.git` in frame order, with the pinned commits and
up to 40 first parents.

```sh
.venv/bin/python -m scripts.argument_screen
.venv/bin/python -W ignore::SyntaxWarning -m scripts.argument_screen --mirrors /path/to/mirrors
```

Candidate, references and rules were sealed in [freeze.json](freeze.json).
The review seal [sources.json](sources.json) includes the screen code,
receipts and labels. The first measurement [fresh-first.json](fresh-first.json)
was retained separately from [assembly](first-result.json). Inference
replay validates both seals, reproduces the holdout and full report
and verifies the per-budget matrix. Cold mode additionally reconstructs
the prior observations and disables the new definition-map reuse.
Reversing snapshot order reverses file insertion order within each
revision. The direction of the change remains base to head.

```sh
make evaluate-argument-dispatch
PYTHONHASHSEED=73 make evaluate-argument-dispatch ARGUMENT_FLAGS='--cold --reverse --verify-only'
make compare-arguments CASE=helper_partial TEST=tests/test_examples.py::test_fix
make compare-arguments CASE=helper_readsql TEST=tests/test_files.py::test_read_python_multifile_wrap
make compare-arguments CASE=helper_poyo TEST=tests/test_parser.py::test_parse_string_lists FORMAT=json
```

Run the timing command alone. Use separate output files for repeats.
The last diagnostic compares counts against the sealed profile.

```sh
make benchmark-arguments > /tmp/codeimpact-argument-trial.json
make profile-arguments > /tmp/codeimpact-argument-profile.json
PYTHONHASHSEED=11 .venv/bin/python -m scripts.argument_parse_counts
```

## Release hashes

| Artifact | SHA-256 |
| --- | --- |
| Candidate and rules | `a8337ff7872affa6fdbcc177e5ddcad95d8fe472daf392a813c0b69654ff671f` |
| Sources and judgments | `f2d348dda9fcefba45874c56b922923e7fd51b6d7eef43e2547af92e892baef5` |
| First fresh result | `d2403185c048ace185e3ff5fafd7a9c699930af3df242b7f1b5aaba14dfafb9e` |
| First timing trial | `b34fd733c1cc68f2f3925b520f56f62d4f1529909c696245f43b8397400f7198` |
| Cold profile | `b33af584a1f9f0624f43fef492a42c9286a0c25f3a30d2775d6364fd611c8fb5` |
| Source screen | `56e87bd13a8308d1f1686c6cfd35b53a5151f2acd591d3932780bc9976bc50cc` |
| Repeated input counts | `20f579695b7bf623377d24463c2c91049de66177bc43ce201bc5b11f2e755cb6` |
| First full report | `0c60d83cda1cad9b99ad4ec67e6ee56f6c4e375746cce5b7db76b4358097f12d` |
| Generated budget tables | `01eb0291671a60ec8ff5dfe50d945eec5a080dc3d37963074c0067ecc0c6f58e` |

The optional mirror replay from bare Git stores passed in 249.102 s.
The offline verifier needs no mirrors. The first inference took 21.730 s
with seed 11. The diagnostic parse count took 7.541 s. There was no
holdout retuning or case replacement.

## Platform check

The macOS-skipped worker limit test passed in the existing CodeImpact
Colima profile using the [Linux recipe](../http-dispatch-v1/COMMANDS.md#linux-check-and-screen-verification)
with `--pull=never` and the cached image
`python@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76`.
The temporary read-only container mounted only CodeImpact source,
two CodeImpact test files and `requirements-dev.lock`. Python 3.12.16
and pytest 9.2.0 on Linux ARM64 passed the test in 1.61 s (0.22 s call).
The container exited and the profile returned to its initial stopped
state. No dashboard behavior changed.

## Independent checks on the output

A separate local recomputation compared the generated matrix with
the first report, prior report and labels. It checked all 52,650 scores,
145,800 deltas and 1,820 population cells for eligible order, cutoff,
picks, misses, affected entrants and losses, removals, displacements,
saturation, first affected rank and both classified ratios. It checked
1,960 retained paths (293 resolved, 1,505 conservative, 162 direct),
six withheld witnesses, endpoints and direction, and both revisions'
call and definition ranges on the 28 additions across milestones.
It also checked all 401 earlier sets of labels, the parent orders,
retained witnesses, prior exclusions and isolated projections. The
413 comparison details from the five successive source screens
rendered with the expected label and proof status.

There are 92 inherited capped comparisons against the oldest four
references where an earlier affected ID is displaced. Affected counts
do not fall. No such displacement occurs against `exported`.
No affected, uncertain or unclassified ID is lost uncapped against
any reference. The [population tables](METRICS.md) give the individual
reference counts. These are consistency checks, separate from human
review of the judgments.

## Local checks

Commands ran at repository root with the indicated `PYTHONHASHSEED`.
Elapsed times include startup. Verification jobs overlapped. The
[resource trial](PERFORMANCE.md) ran separately on a quiet host.
Exit 0 for the benchmark and evaluation indicates successful measurement
or reproduction. The decision inside the receipt remains negative.

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make benchmark-arguments` | 11 | 0 | 764.329 |
| `make profile-arguments` | 11 | 0 | 27.487 |
| `.venv/bin/python -m scripts.argument_screen` | 11 | 0 | 0.635 |
| `.venv/bin/pytest --no-cov tests/test_argument_*.py` | 11 | 0 | 13.039 |
| `make check-fast` | 11 | 0 | 423.007 |
| `make check TEST_WORKERS=6` | 73 | 0 | 1455.844 |
| `make verify-pilot` | 11 | 0 | 5.740 |
| `make verify-pilot` | 11 | 0 | 3.933 |
| `make compare-arguments CASE=helper_partial` | 11 | 0 | 20.213 |
| `make compare-arguments CASE=helper_partial TEST=tests/test_examples.py::test_fix` | 11 | 0 | 23.296 |
| `make compare-arguments CASE=helper_poyo TEST=tests/test_parser.py::test_parse_string_lists FORMAT=json` | 11 | 0 | 21.716 |
| `make evaluate-argument-dispatch` | 11 | 0 | 332.230 |
| `make evaluate-argument-dispatch 'ARGUMENT_FLAGS=--cold --verify-only'` | 11 | 0 | 1223.425 |
| `make evaluate-argument-dispatch 'ARGUMENT_FLAGS=--cold --reverse --verify-only'` | 11 | 0 | 1228.230 |
| `make evaluate-argument-dispatch 'ARGUMENT_FLAGS=--cold --verify-only'` | 73 | 0 | 1222.423 |
| `make evaluate-argument-dispatch 'ARGUMENT_FLAGS=--cold --reverse --verify-only'` | 73 | 0 | 1230.740 |

## Prior offline comparisons

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make evaluate-exported-helper` | 11 | 0 | 96.338 |
| `make audit-accuracy` | 11 | 0 | 3.695 |
| `make evaluate-batch-pipeline` | 11 | 0 | 90.359 |
| `make evaluate-package-dispatch` | 11 | 0 | 62.834 |
| `make evaluate-http-dispatch` | 11 | 0 | 67.939 |
| `make evaluate-module-scope` | 11 | 0 | 62.977 |
| `make evaluate-fixture-instances` | 11 | 0 | 4.881 |
| `make evaluate-real-fixture-instances` | 11 | 0 | 1.552 |
| `make evaluate-module-fixture` | 11 | 0 | 18.276 |
| `make evaluate-fixture-marks` | 11 | 0 | 16.472 |
| `make evaluate-fixture-receivers` | 11 | 0 | 18.199 |
| `make evaluate-fixture-stream-budget` | 11 | 0 | 2.583 |
| `make evaluate-real-v6-pytest-registration` | 11 | 0 | 36.642 |
| `make evaluate-evidence-priority` | 11 | 0 | 13.535 |
| `make evaluate-test-package-alias` | 11 | 0 | 6.237 |
| `make evaluate-formatter-exports` | 11 | 0 | 19.485 |
| `make evaluate-guarded-typing` | 11 | 0 | 9.986 |
| `make evaluate-annotation-impact` | 11 | 0 | 23.388 |
| `make evaluate-consumed-generator` | 11 | 0 | 7.421 |
| `make evaluate-inner-generator` | 11 | 0 | 31.773 |
| `make evaluate-outer-generator` | 11 | 0 | 15.504 |
| `make evaluate-sqlparse-generator` | 11 | 0 | 6.644 |
| `make evaluate-real-v4-reexports` | 11 | 0 | 10.460 |
| `make evaluate-split-registration` | 11 | 0 | 60.241 |
| `make evaluate-package-method` | 11 | 0 | 10.111 |
| `make evaluate-policy-transfer` | 11 | 0 | 213.063 |

All 996 tracked files in `datasets`, `benchmarks` and `corpus`
matched their original Git objects from the merge commit. Historical
labels, eligibility, source captures and first results remain intact.

## Final verification

The 68 focused tests and 1,277 fast tests passed. The full run passed
5,978 tests with one macOS skip, 116 warnings and 92% reported coverage.
The web build and both pilot checks passed. All four cold runs matched
the full, fresh and matrix SHA-256 values above.

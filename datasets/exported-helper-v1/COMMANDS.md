# Reproduction and checks

Before editing, local `main` was clean and matched the remote merge
of [PR #172](https://github.com/danielpan01/CodeImpact/pull/172)
at `cf2af9e831b58c755d641607c04dfe2f951f6358`. All six jobs of the
[baseline CI run](https://github.com/danielpan01/CodeImpact/actions/runs/51733974166)
passed. The new changes have local checks only.

```sh
git status --short --branch
git rev-parse HEAD
git ls-remote origin refs/heads/main
PYTHONHASHSEED=11 make evaluate-batch-pipeline
```

The baseline reproduced 397 cases. The report SHA-256 was
`0b80f22199020710032cb492f0698bbca79d653dbafa93c05c8f83cf1df54a46`.
Budget tables `28849f12e3643d1afdee7c13decd4aa5bb2a09ee55e244b48e39254821868600`
and first fresh `e8614635bed98d2915175bada6f8782d6e79a5145ad003dcb3eb5de8f3e0ae21`
matched the prior receipts.

## Before measurement

Regressions for binding, provider entry, factory order and integration
preceded the implementations. Missing interfaces failed first. The
initial binding run missed two positive cases involving cleanup. Later
negative cases exposed extra eager imports and nonportable arguments.
A renamed progress flag also needed a collision check. All were addressed
on development data before sealing. The [guard controls](../../tests/test_helper_guard.py)
include an authored equality input, reordered entries, invalid modes,
missing and empty directories and partial prefix groups.

The source-only screen used a frozen [protocol](screen/PROTOCOL.md)
and [ordered frame](screen/frame.json). It checked the ledger and
selected captures against bare mirrors. Target source remained inert.
The offline verifier uses only data in this repository. With local
bare stores available, the corresponding mirror check is
`.venv/bin/python -m scripts.helper_screen --mirrors /private/tmp/ci173/holdout`.

## First observation

After separate implementation and source seals matched, a fresh
seed-11 process called `scripts.helper_study.fresh(FREEZE, SOURCE)`.
The first observation was written exclusively in 18.404 seconds
including startup. The [replay driver](../../scripts/evaluate_exported_helper.py)
recomputes the fresh and development results, compares the sealed
bytes and verifies the budget export. Generated reports go to
`reports/`. Replays leave original receipts intact.

| Receipt | SHA-256 |
| --- | --- |
| [Protocol](screen/PROTOCOL.md) | `b6da58ddc1c3dcaa8e41badd6be7e1165b9514e5f200c70940f687cd7896a915` |
| [Frame](screen/frame.json) | `6661cb287887a17dcd0daa75a2c6395d61409d1d2f23a80b937dcfcfa442083c` |
| [Screen](screen/freeze.json) | `a867022cbf5b36dac105c810ae648e872ef5d694433f22defdc84355a3345bea` |
| [Implementation](freeze.json) | `91cf47ed8c14a372182bbe52e1e8877813ffb0e2a357861481b302c1ab30336d` |
| [Source and annotations](sources.json) | `57e8d6a49c827772aa880115bfbe259c6dbb2c924bc59b376fe59c774bebd0c7` |
| [First fresh](fresh-first.json) | `15b497c056bbbbdb01a2621c500b133bceb749838184fda5d479ea76aee5fe6c` |
| [First resource trial](resources.json) | `0bf25441f0de320af7221f4ff693e2cad7afd09ed64fbed4d7f90e2d4c66c2da` |
| [Diagnostic profile](profile.json) | `c2f2b1a2e3f8e4640ed5542e08ef9d428d40b0f201caeebbd4a55e06456ad889` |
| [First full result](first-result.json) | `6dbb108efdbe16e7cd555a24612f87edbec8772d679b1ecc482cec34f8ff8e3e` |
| Generated budget tables | `5620d766fd8a8ea03c9f9f489b49e162d063573309adeda90f912e588a8b1837` |

## Platform check

The Linux-only address-space test passed separately in the existing
Colima profile using the [read-only recipe](../http-dispatch-v1/COMMANDS.md#linux-check-and-screen-verification)
with `--pull=never` and the cached image
`python@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76`.
Only CodeImpact source, its two worker test files and
`requirements-dev.lock` were mounted. Python 3.12.16 and pytest 9.2.0
ran one test in 4.16 seconds (0.26 s call). The temporary container
exited and the profile was returned to its initial stopped state.
No dashboard behavior changed.

## Independent checks on the outputs

An independent local pass filtered the sealed order before each cutoff.
It recomputed the pick and miss sets, entrants, removals, displacements,
affected changes, saturation, precision and recall for all 44,110 scores,
96,240 comparisons and 1,430 population totals. It walked the 1,898
selected paths (1,453 conservative, 285 resolved and 160 direct), verified
their endpoints and checked both revisions' hop locations for every
new and inherited addition. All 397 previous cases retained their
labels, direct flags, prior exclusions, batch ledger and selected
witnesses. All full batch orders are unchanged prefixes. There are
no affected substitutions against batch. The 92 capped comparison
cells with substitutions against older references match the totals in
[the budget analysis](METRICS.md).

Text and JSON checks included Split Folders at K = 3, the unbalanced
oversampling proof and the independent Valideer type control. The
detail renderer also covered all 343 definitions in the four latest
sample populations.

## Local checks

Commands ran at repository root with the indicated `PYTHONHASHSEED`.
Elapsed times include startup. Verification jobs overlapped. The
[resource trial](PERFORMANCE.md) ran separately on a quiet host.
Exit 0 for the benchmark and evaluation indicates successful measurement
or reproduction. The decision inside the receipt remains negative.
The two pilot runs checked the existing and rebuilt assets respectively.

All four cold checks matched the normal report, budget export and
fresh observation byte for byte. They used two Python hash seeds
and forward and reverse file insertion order for both revisions.
The full run passed 5,910 tests with 92% coverage and 116 warnings
from historical escape sequences and the test client. The one
macOS skip passed separately on Linux as recorded above.

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make benchmark-helper` | 11 | 0 | 661.414 |
| `make profile-helper` | 11 | 0 | 22.411 |
| `.venv/bin/python -m scripts.helper_screen` | 11 | 0 | 1.828 |
| `.venv/bin/pytest --no-cov tests/test_helper_*.py` | 11 | 0 | 49.755 |
| `make check-fast` | 11 | 0 | 340.071 |
| `make check TEST_WORKERS=6` | 73 | 0 | 936.543 |
| `make verify-pilot` | 11 | 0 | 3.588 |
| `make verify-pilot` | 11 | 0 | 1.553 |
| `make compare-helper BUDGET=3` | 11 | 0 | 11.542 |
| `make compare-helper TEST=tests/test_split.py::test_split_fixed_oversample_unbalanced FORMAT=json` | 11 | 0 | 10.958 |
| `make compare-helper CASE=batch_factory CANDIDATE=factory TEST=valideer/tests/test_validators.py::TestValidator.test_int` | 11 | 0 | 10.980 |
| `make evaluate-exported-helper` | 11 | 0 | 214.300 |
| `make evaluate-exported-helper 'HELPER_FLAGS=--cold --verify-only'` | 11 | 0 | 614.332 |
| `make evaluate-exported-helper 'HELPER_FLAGS=--cold --reverse --verify-only'` | 11 | 0 | 613.998 |
| `make evaluate-exported-helper 'HELPER_FLAGS=--cold --verify-only'` | 73 | 0 | 614.332 |
| `make evaluate-exported-helper 'HELPER_FLAGS=--cold --reverse --verify-only'` | 73 | 0 | 614.037 |

## Prior offline comparisons

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make evaluate-batch-pipeline` | 11 | 0 | 78.966 |
| `make audit-accuracy` | 11 | 0 | 3.552 |
| `make evaluate-package-dispatch` | 11 | 0 | 63.106 |
| `make evaluate-http-dispatch` | 11 | 0 | 73.126 |
| `make evaluate-module-scope` | 11 | 0 | 153.652 |
| `make evaluate-fixture-instances` | 11 | 0 | 6.176 |
| `make evaluate-real-fixture-instances` | 11 | 0 | 1.978 |
| `make evaluate-module-fixture` | 11 | 0 | 21.661 |
| `make evaluate-fixture-marks` | 11 | 0 | 23.815 |
| `make evaluate-fixture-receivers` | 11 | 0 | 22.724 |
| `make evaluate-fixture-stream-budget` | 11 | 0 | 3.760 |
| `make evaluate-real-v6-pytest-registration` | 11 | 0 | 56.967 |
| `make evaluate-evidence-priority` | 11 | 0 | 20.612 |
| `make evaluate-test-package-alias` | 11 | 0 | 7.797 |
| `make evaluate-formatter-exports` | 11 | 0 | 20.605 |
| `make evaluate-guarded-typing` | 11 | 0 | 9.903 |
| `make evaluate-annotation-impact` | 11 | 0 | 28.037 |
| `make evaluate-consumed-generator` | 11 | 0 | 9.827 |
| `make evaluate-inner-generator` | 11 | 0 | 42.789 |
| `make evaluate-outer-generator` | 11 | 0 | 21.817 |
| `make evaluate-sqlparse-generator` | 11 | 0 | 8.926 |
| `make evaluate-real-v4-reexports` | 11 | 0 | 12.664 |
| `make evaluate-split-registration` | 11 | 0 | 62.832 |
| `make evaluate-package-method` | 11 | 0 | 9.890 |
| `make evaluate-policy-transfer` | 11 | 0 | 192.426 |

All 971 tracked files in `datasets`, `benchmarks` and `corpus`
matched their original Git objects from the merge commit. Historical
labels, eligibility, source captures and first results remain intact.

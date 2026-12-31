# Compass v1 · proof provenance, safety and transfer

**Research only.** Reviewers can inspect the proposal without changing any
production analysis. The test labels are agent judgments from source.
Human review is pending. An affected definition need not fail at runtime.

[Engineering and metrics](ENGINEERING.md) · [Contract](CONTRACT.md) ·
[Error inventory](INVENTORY.md) · [Performance](PERFORMANCE.md) ·
[Fresh panel](../compass-fresh-v1/README.md)

## Development result

The combined queue recovers four affected tests under an installation
assumption and removes three unaffected picks. Each gain comes from a
single project. It does not demonstrate replication. No affected, uncertain
or unclassified pick was removed. The 24 Meridian cases are already in
the 560. The only other development set is Vantage.

| Unchanged tests | Picks | TP | FP | FN | TN | Uncertain picked | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| History, shipped | 2,616 | 1,207 | 996 | 321 | 1,125 | 413 | 54.79% | 78.99% | 64.70% |
| History, 100 | 2,634 | 1,471 | 746 | 57 | 1,375 | 417 | 66.35% | 96.27% | 78.56% |
| History, guarded cuts only | 2,631 | 1,471 | 743 | 57 | 1,378 | 417 | 66.44% | 96.27% | 78.62% |
| History, combined | 2,635 | 1,475 | 743 | 53 | 1,378 | 417 | 66.50% | 96.53% | 78.75% |
| Meridian, 100 | 105 | 65 | 38 | 2 | 121 | 2 | 63.11% | 97.01% | 76.47% |
| Meridian, combined | 102 | 65 | 35 | 2 | 124 | 2 | 65.00% | 97.01% | 77.84% |
| Vantage, 100 and combined | 157 | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |

At budgets 1, 3, 5 and 10 the combined method gains 0, 1, 3 and 4
historical affected picks in the unchanged pool. Whole-head gains are
0, 2, 3 and 4. No change loses affected coverage at any cutoff.
Across 197 family clusters the macro precision moves from 76.71% to 76.88%
and macro recall from 91.60% to 91.94%, among clusters with defined rates.
Removing the provider project leaves zero recall gain. The combined
uncapped selection reduction against running all 4,117 unchanged definitions
is 36.00%. See [all orders, denominators and sensitivity](MEASUREMENTS.md).

The [error inventory](INVENTORY.md) groups 814 draft false positives
and 64 misses **before** correction. The first trace barrier mentions a
dynamic namespace for 88 false positives, shared state for 64 and a path
limit for 49. In 105 the trace hits an edit or the revisions disagree.
Revisit the precise source operation and judgment before pursuing any cut
in that group. Thirty misses finish a modeled path without a matching
operation. None of those categories authorizes suppression by itself.

At fixed TP and FN, exceeding 70% historical precision would require
at least 111 more draft false positives removed. Exceeding 80% F1 would
require 59. These are arithmetic gaps, with no evidence that those
withdrawals would be safe. Five retained draft false positives have
conditional or confirmed arrival evidence. Reconcile the marked source
operations with the judgments before treating these as bypasses.

## What changed

* [Milestone 101](../proof-obligations-v1/README.md) examined 1,486
  protected decisions on 176 changes. It kept 1,986 separate reasons.
  Of the six initial opportunities outside the tox group, four pass
  the source and runner checks. Eventure still has an unknown
  `[build-system].dependencies` setting. Dryable computes
  `extras_require` in setup.py. The fourteen tox cases remain ineligible.
* [Milestone 102](../isolation-guard-v1/README.md) refuses an earlier
  exclusion when another owner, registration or saved mutable value could
  affect it. The [27 minimal hazards](../isolation-guard-v1/FAILURES.md)
  distinguish actual historical acceptance from extra defensive controls.
  The generated campaign checks 3,720 development and 3,720 reserved
  pairs. Each phase refused 3,240 hazards and accepted 480 positive controls.
  These are bounded regression results, without a claim of general soundness.
* [Milestone 103](../../scripts/compass_entry_check.py) checks two forms
  of conditional setup and tests an alternative evidence order. The provider
  and factory calls account for separate callers in the same repository.
  They count as one project when evaluating breadth.
* [Milestone 104](PERFORMANCE.md) targets repeated evaluation before
  a test has even been looked up. It cannot reuse a proof of success.

## Which recommendations changed

All the following labels refer to the frozen first drafts. The base and
head test locations coincide.

| Change | Test | Lines | Evidence |
|---|---|---:|---|
| meridian_246 | `tests/test_recognizer.py::test_check_string_group` | 84–85 | Exercises the string classifier only. |
| meridian_246 | `tests/test_recognizer.py::test_retrieve_unmatched` | 62–67 | Sets a mask and retrieves unmatched text. |
| meridian_246 | `tests/test_recognizer.py::test_split_format_components` | 139–140 | Calls the splitter, without executing its changed caller. |
| vantage_339 | `tests/test_analytics.py::AnalyticsTests.test_empty` | 45–49 | Would leave at 101. The extra veto retains it. |
| horizon_189 | `tests/test_pexpect.py::test_pexpect_object` | 15–16 | Requests the yielding fixture directly. |
| horizon_189 | `tests/test_pexpect.py::test_shell_default_parameters` | 20–25 | The shell fixture requests the object fixture. |
| horizon_189 | `tests/test_pexpect.py::test_make_pexpects` | 40–42 | Calls the returned function with 1. |
| horizon_189 | `tests/test_pexpect.py::test_make_multiple_pexpects` | 50–55 | Calls it with 3. |

The strf_hint edit in `source/recognizer.py` changes span forwarding
and mask updates. The isolated helpers in the first three rows need
neither operation. The
[decision ledger](../proof-obligations-v1/INVENTORY.md) and
`reports/proof-obligations.json` retain the original reasons, ranks,
alignment marks and proof identities for both revisions. Moving
`test_recognize_single_codes` into the first three whole-head picks is
a budget gain only.

For InsightNexus the sales conversion changed in
`insightnexus/analytics.py`. The stricter scanner cannot prove the
validity of saved references across suspension in
`insightnexus/quality.py`. This is an additional proof obligation.
Its presence does not establish a call from the empty-input control.

For pytest-pexpect, the literal pytest11 entry in pyproject.toml supplies
the module `pytest_pexpect.pexpect_plugin`. Both routes reach the
logging argument at lines 161–162 of the constructor. The base ends
at column 44, the head at column 30. The object fixture constructs at
line 373. The factory invokes the constructor inside its loop at line 423.
The zero-count caller at lines 45–47 remains out. The original direct
constructor and custom shell callers remain in place. These are
**conditional** on the [documented environment](CONTRACT.md).
No test was executed to infer installation, logging output or failure.

## Rejected priority change

Swapping only conservative positions improves aggregate coverage in the
development run. In `maps_quota` the first ten lose one draft affected
selection in each pool, including unchanged. Two affected incumbents,
`ClientTest.test_experience_id_in_header` and
`ClientTest.test_experience_id_no_in_header`, move out and only one affected
test enters. The primary method preserves inherited relative order and
appends new evidence. The comparison retains the complete rejected orders.

## First prospective result and adoption decision

**Keep Compass offline.** The first [prospective run](../compass-fresh-v1/README.md)
completed all 12 previously unused projects. Both agent drafts agree. On
unchanged definitions the shipped, 98, 100, isolated additions and combined
orders are identical. There are no protected losses against 100 and no
strict affected gain at any cutoff. The 11 directly edited tests were all
selected. See [every error](../compass-fresh-v1/FIRST_ERRORS.md) before
interpreting the high general recall or the concentrated enriched misses.
SQLow's apparent bypass reads a changed companion schema. Its inclusion
needs [adjudication](../compass-fresh-v1/README.md#post-measurement-eligibility-concern).
Excluding it for sensitivity only leaves the same tie over 11 projects.

| Unchanged, fresh | Picks / definitions | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| General | 29 / 37 | 16 | 13 | 0 | 8 | 55.17% | 100.00% | 71.11% |
| Fixtures and constructors | 25 / 59 | 20 | 5 | 13 | 21 | 80.00% | 60.61% | 68.97% |
| Together | 54 / 96 | 36 | 18 | 13 | 29 | 66.67% | 73.47% | 69.90% |

The development gains do not replicate across projects within a mechanism.
In particular the guard restores the only Vantage proposal. Three fewer
false positives on one project do not justify relaxing shared isolation.
Neither installation nor successful pytest startup is observed. A provider
can be a useful conditional explanation, with no automatic delivery claim.
No new rule changes the prospective queues. The older ranking diagnostics
even find one more affected test on SQLow at five slots. Keep the present
ranking. All labels remain drafts.

[Profiling and raw timings](PERFORMANCE.md) show 218 avoided searches of
4,248 with identical operation records. The optimized operation comparison
misses all three time limits against shipped. The full development search
used 3.02% and 0.69% more process CPU across its two diagnostic replays.
These observations show no net speedup. On Riprova the optimized search exceeds
the RSS allowance too. Host load disqualified official timing. This shorter
diagnostic excludes downstream work and cannot qualify the full candidate.

**Smallest future integration.** After explicit approval, compare a bounded
shadow call on the existing inert snapshot pair with the unmodified shipped
order. Start with refusal diagnostics alone. Discard shadow output on
missing settings, incomplete evidence, budget exhaustion or disagreement.
Keep local counts of deltas, vetoes, wall time and peak memory for review.
Use no production score, API, CLI, report or UI changes. Disable the shadow
call for rollback. Any selection change needs a separate approval after
replication, adjudication, independent proof and a quiet resource pass.

**Next study.** Bind each confirmed arrival to a specific change and phase
before reasoning about more removals. Only eight of 13 prospective
confirmations overlap the designated operation in both revisions. Start
with SQLow and TorchCRF. Protect every valid alternative change and audit
the disputed semantics separately. For recall, investigate delivery of a
registered handler on synchronous framework requests. All 13 prospective
misses concentrate in two such projects. This panel is now development
evidence. Freeze the next implementation before a different transfer test.

## Reproduce and inspect

Start at the repository root with the project's Python 3.12 environment.
Run commands sequentially on a machine with adequate memory. When prior
reports are missing the historical targets reconstruct them offline.

```sh
make test-proof-obligations evaluate-proof-obligations
make verify-proof-obligations
make verify-isolation-guard
make test-compass evaluate-compass
make verify-compass
.venv/bin/python -m scripts.compass_tables
make verify-compass-runtime
make check-compass-source verify-compass-fresh
```

The evidence is plain JSON. For example, inspect a retained veto, a
bilateral arrival and the per-change budget ledger after materialization.

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path
r = json.loads(Path("reports/compass/report.json").read_bytes())
print(r["cases"]["vantage_339"]["vetos"])
print(r["cases"]["horizon_189"]["proofs"]["tests/test_pexpect.py::test_make_pexpects"])
for row in r["scores"]["history"]["changes"]["combined"]:
    if row["cut"] == 3 and row["pool"] == "whole":
        print(row)
PY
```

The first comparison is `isolated` (100) to `combined`. Use `source` for
the stricter guarded cuts without entry-point assumptions. Individual
`fixture`, `factory` and `entry` deltas hold the original 100 queue fixed.
`obligations` is 101 alone and `guard` reapplies 102 to the original
removals. `priority` and `ranked` remain diagnostics. `scores` includes
per-population tables, project contributions, sensitivity and paired
movement. The [independent counter](../../scripts/recount_compass.py)
reconstructs confusion matrices and rates from exact ID sets.

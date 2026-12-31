# Compass v1 source review pack

The prospective study is separate from the historical corpora. See the [predeclared protocol](screen/PROTOCOL.md) and [capture audit](screen/TRACE.md) for the frame, review instructions, exact counts and limitations. Primary source judgments are drafts. The study does not make runtime failure claims.

From the CodeImpact root, authenticate the inputs without executing upstream source or obtaining recommendations.

```sh
.venv/bin/python -m scripts.compass_capture_screen
.venv/bin/python -m scripts.compass_capture_screen --blind compass_003
.venv/bin/python -m pytest -q tests/test_compass_capture.py
```

For blind review, use only the protocol, [blind manifest](screen/blind.json) and the per-case blind command. Each response supplies both snapshots, exact operation coordinates and a table of definitions and direct edits. Keep the second draft outside `screen/` and record disagreements separately. Freeze primary labels before prediction. All review evidence is local and the replay needs no GitHub account.

The optional acquisition tool uses the inherited public GitHub metadata query followed by limited Git object reads. A new metadata request may return different repositories. To repeat object acquisition at the original pins, copy only `screen/metadata.json` and `screen/frame.json` to an empty private work directory and use the second command. Keep this directory out of the repository. Screen discarded material for sensitive inputs before publishing any capture. No inference or reviewer uses a checkout.

```sh
.venv/bin/python -m scripts.compass_capture /path/to/private/work metadata
.venv/bin/python -m scripts.compass_capture /path/to/private/work acquire
```

## First observation · December 31, 2026

**No incremental gain.** All twelve pairs completed. No worker timed out,
failed or was replaced. The shipped order, milestones 98 and 100, the
guarded and unguarded proposals, each new delivery route, the two Compass
ranking diagnostics and the combined order were identical on every case.
No new verified entry paths or withdrawal proposals reached the decision
layer. Zero deltas here mean the new mechanisms had no demonstrated reach
in this sample. The enriched stratum covers four fixture and two constructor
projects. It supplies no separately selected metaclass or shared-state group.

[Initial predictions](first/) · [Tables for both drafts](MEASUREMENTS.md) ·
[All errors and arrival locations](FIRST_ERRORS.md) · [Frozen inputs](freeze.json) ·
[First receipt](receipt.json)

| Unchanged | Defined | Picked | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| General | 37 | 29 | 16 | 13 | 0 | 8 | 55.17% | 100.00% | 71.11% |
| Enriched | 59 | 25 | 20 | 5 | 13 | 21 | 80.00% | 60.61% | 68.97% |
| Together | 96 | 54 | 36 | 18 | 13 | 29 | 66.67% | 73.47% | 69.90% |

All 11 directly edited tests were selected and drafted affected. Whole-head
TP/FP/FN/TN were 47/18/13/29. Both [first](screen/annotations.json) and
[second](second.json) source drafts agree on all 107 classifications, with
zero uncertain or unclassified. Both are agent reviews. The second reviewer
received the source pack without the first judgments or recommendations.
Shared selection criteria and source assumptions can correlate their errors.
No human adjudication or upstream test runs occurred.

At 1, 3, 5, 10 and uncapped, unchanged affected counts are 9, 21, 26, 33,
36. Whole-head counts are 12, 27, 32, 43, 47. Four older diagnostic ranking
orders in the baseline and metaclass sections of the raw files get **27**
at unchanged budget five. SQLow accounts for the one extra affected pick.
No strict fresh win against all analyzers exists. The combined order lost
nothing against 100. Relative to selecting everyone, unchanged selection
fell 43.75%. Unchanged specificity is 61.70%, FPR 38.30% and FNR 26.53%.
Project means are 84.35% precision and 84.04% F1 over 11 projects with
defined ratios, and 86.67% recall over 12. The empty unchanged queue counts
against recall even though its precision and the study's F1 are undefined.

### Review first

* **Pyramid Retry** contributes ten misses. The config fixture at
  `tests/conftest.py:4–12` includes the policy. Under the draft Pyramid and
  WebTest contract, app construction commits the registration and GET
  invokes the policy. The target in `src/pyramid_retry/__init__.py` is at
  base 85–92 and head 84–105. The modeled run finishes without delivering
  that call. Dropping this project leaves 36/39 affected picked.
* **Django JWT Auth** contributes the other three. The direct decode calls
  are selected. Following the route at `tests/urls.py:8–9` through the
  mixin at 42–58 and its configured handler to `jwt_auth/utils.py`
  (45–51, 49–55) requires different evidence. The two-part header reaches
  the call before validity is decided. A malformed header can exit earlier.
* **EMA PyTorch** contributes 11 of the 18 extra picks. Reaching the changed
  beta property on a post-hoc update differs from working with another EMA
  wrapper. The search stops at dynamic code in a received function. Dropping
  this project leaves 35/42 classified picks affected. The other seven
  false positives are in SQLow, Giticket and Python LSP Ruff.
* Of 54 unchanged picks, 13 have inherited operation evidence and 13 are
  conservative. Only eight confirmations have bilateral line overlap with
  the review target. The three SQLow paths reach a changed test-module
  binding. Two TorchCRF paths reach different edits. In particular
  `tests/test_create_table.py::test_all` has a real binding witness and a
  draft unaffected judgment for the row conversion. Review isolation of
  the session database before resolving that distinction. No judgment was
  changed to reconcile the two measurements.

The [capture audit](screen/TRACE.md) documents a frame of 240 pins and
7,193 pair decisions, MIT licensing, recorded ancestry checks, unavailable
earlier metadata and assumptions. Unknown aliases or deeper history remain
possible. The sample is small and purposive. It cannot estimate accuracy on
arbitrary Python repositories. Each cold worker measured the full stack
including the compared engines. Median wall time was 34.86 s, median CPU
7.11 s and maximum RSS 128.02 MiB under heavy contention. These are not
individual engine costs or eligible quiet-host trials.

### Post-measurement eligibility concern

The protocol requires a control that bypasses every material edit. The
SQLow drafts treated the production conversion as the material target.
The designated control `tests/test_create_table.py::test_all` skips
conversion on the empty database, but it also reads the changed test
schema. The head adds a Boolean column at line 8. The session fixture
calls `Components` at base 33 and head 35. The lambda at 15 and 16 passes
`**fields`. The test calls it again at 70 and 73. The two other SQLow
controls in `tests/test_sqlow.py` use a decorated class whose schema
also changed at head 13. These are credible dependencies on companion
edits. Neither draft establishes a whole-change bypass. Treat eligibility
and all three judgments as disputed pending human review.

The original result and all labels remain intact. In a separate
leave-one-project-out check, omitting SQLow gives 11 projects, 89 unchanged,
47 selected, 32 TP, 15 FP, 13 FN and 29 TN. Precision is 68.09%, recall
71.11% and F1 69.57%. The primary orders still tie. Under the strict
interpretation the enriched group has only five unchallenged admissions.
No replacement was sought.

### Replay

[PR #188](https://github.com/danielpan01/CodeImpact/pull/188) merged after
the study started. Its fix for inherited builtin slots changed a verifier
dependency. The [compatibility pins](replay-31216.json) identify exactly
three differences for recount and verification on the integrated tree.
They cover the upstream checker, the consequent proof receipt and the
replay code itself. Both modes authenticate the original freeze, compare
the full current manifest with those three substitutions, and still bind
the results to the unchanged first receipt. The first-run path accepts
only the original manifest. Replaying these cases gives development
evidence. It does not create a second prospective sample.

The first command below reads and authenticates the permanent observations.
The second runs new workers in reverse order within each file map, with
seed 73 and the optimized search. Only the separate timing fields may
differ. Table verification does not run the search. Use CPython 3.12.

```sh
.venv/bin/python -m scripts.compass_fresh recount
make verify-compass-fresh
.venv/bin/python -m scripts.compass_tables --fresh
```

* Freeze SHA-256 `18b3d7f3a8755cc9ded4731b579b196148d1fb1e6ab1f4eccf5154ed79b0c87e`
* First receipt SHA-256 `74a42a2374354674fa516d36eae8ff3d9d57757a9e6186aaff613fbd302bbdbd`
* Stable scores SHA-256 `45508bf53df859d53dbe2e3ad35ac688e22b765bf4050e626d92e15494c034da`

# Authored analyzer correctness corpus

This corpus measures agreement with **authored dependency labels** on 25 small
Python changes. It is not externally validated ground truth, production accuracy,
proof of runtime test failures, or evidence that unselected tests can safely be
skipped. The full test suite remains the merge gate.

The labels were written from each fixture's intended dependencies before running
the evaluator, independently of the analyzer's recommendations. Sources and labels
are inspectable in `corpus/cases/*.json`. No fixture source or fixture test is
executed, imported, installed, or checked out. JSON is parsed into bounded snapshot
models, and Python is read only through `ast.parse`.

## Meridian panel and historical coverage

[Meridian](../datasets/meridian-v1/README.md) treats all 537 earlier
observations as development material. One input, `horizon_082`, has
competing canonical module owners. It retains 12 labels outside the
536 scored changes. The [miss inventory](../datasets/meridian-v1/misses.json)
and [extra and uncertainty inventory](../datasets/meridian-v1/extras.json)
cover 49, 38 and seven unchanged Prism definitions respectively.

The [prospective protocol](../datasets/meridian-v1/screen/PROTOCOL.md)
and [ledger](../datasets/meridian-v1/screen/TRACE.md) account for 400
ordered project slots. The final panel has 12 general and 12 enriched
changes, with 258 head definitions including 17 direct edits. The two
prediction-blind agent drafts agreed on 251 classifications. The [source
index](../datasets/meridian-v1/FRESH.md) preserves the seven disagreements,
original primary labels and a separate reconciliation sensitivity.
Human adjudication is pending. Selection required a reaching test and
a control, so these rates cannot estimate prevalence in arbitrary PRs.

```sh
make verify-meridian-source
.venv/bin/python -m scripts.meridian_screen --blind meridian_271
.venv/bin/python -m scripts.meridian_screen --human-worksheet
.venv/bin/python -m scripts.meridian_screen --review meridian_038
```

## Prism prospective validation

[Prism v1](../datasets/prism-v1/README.md) treats the entire Horizon
observation as development data. Layout preflight finds the same collision
in base and head between `sockslib.py` and `sockslib/__init__.py`. Neither
owner can be chosen safely within the shipped identity scheme. Keep those
12 definitions outside scoring. Development coverage is 508/509 changes.

The [frozen source panel](../datasets/prism-v1/FRESH.md) contains 14 general
and 14 enriched projects. The [ledger](../datasets/prism-v1/screen/TRACE.md)
records 450 ordered slots, 13,212 candidate pairs, exclusions and stops.
All 28 selected changes have complete supported snapshots. Two prediction-blind
agent drafts agree on 253/256 head definitions. The initial draft contains
131 affected, 117 unaffected and eight uncertain definitions. Adjudication
retains three further uncertainties. Both reviews await human assessment.
The sample is source-selected and cannot establish general field accuracy.

## Horizon prospective validation

Horizon retains the 483 changes through Atlas as development data.
The [protocol](../datasets/horizon-v1/screen/PROTOCOL.md) fixed the
search frame, eligible operations, cohort caps, stopping rules and
blind review process. Two agents independently reviewed **26** projects,
13 per cohort, one below each quota. They agreed on 290 of 306 definitions
and all 52 designated controls. The 16 disagreements and reconciliation
are preserved in the [review pack](../datasets/horizon-v1/screen/TRACE.md).
All three label sets remain drafts pending human review.

The package screen missed a duplicate module path in
[horizon_082](../datasets/horizon-v1/screen/horizon_082.json).
Production discovery rejects both revisions. Preserve this as one
unavailable project and 12 reviewed definitions. The common supported
sample has **25** projects, 12 general and 13 enriched, 294 definitions
including 12 direct edits. No replacement or source truncation.
Use the [failure record](../datasets/horizon-v1/INTERRUPTION.md)
to interpret denominators. The primary draft has 131 affected,
148 unaffected and 15 uncertain definitions on the supported sample.
The [evaluation](../datasets/horizon-v1/RESULTS.md) distinguishes
whole-head, unchanged, alternate drafts and project-level sensitivity.

## Atlas prospective validation

The [Atlas study](../datasets/atlas-v1/README.md) preserves the original
25 cases and all prior measurements inside 460 development changes.
The new [ordered screen](../datasets/atlas-v1/screen/PROTOCOL.md) is
separate. A source-only reviewer examined 260 Git histories, 7,850
first-parent pairs and 320 leads. The protocol yielded 11 general and
12 enriched changes. The [exclusion ledger](../datasets/atlas-v1/screen/search.json)
records the shortfall. All 198 discovered definitions have draft source
judgments, including 13 direct edits and five uncertainties.
Check the stored sources with `make verify-atlas-source`. Review a case
without running inference with
`.venv/bin/python -m scripts.atlas_screen --review atlas_template`.

The [first observation](../datasets/atlas-v1/FRESH.md) leaves 31 unchanged
misses and 47 unnecessary picks. All engines tie. Treat these projects
as development material in subsequent studies. The new review findings,
including one blank-line direct edit, leave every frozen label intact.

## Separate HTTP dispatch comparison

The [HTTP dispatch study](../datasets/http-dispatch-v1/README.md)
keeps the authored corpus and historical receipts intact. Its 353
inherited cases cover several different populations, including two
former blind HTTP changes now used in development. Count another 24
authored response controls separately. The [54-project screen](../datasets/http-dispatch-v1/screen/README.md)
reserves two distinct samples. Its complete accepted captures, first-parent
exclusions, draft test labels, test definition locations and operation
ranges live under the corresponding stage. Unchanged definitions exclude
direct text edits including decorators even where the analyzer ignores a
format-only change. Source labels describe dependencies. Separate operation
annotations distinguish reaching a statement, taking a bypass and unknown
execution. Use `make audit-accuracy` to verify the historical inventory
and `make evaluate-http-dispatch` to compare the frozen successor.
Never pool projections as independent evidence of transfer.

## Lifecycle flow panels

All 426 previous cases, including the earlier eighteen prospective changes,
are development data. Keep all observations for regression counts. Exclude
synthetic controls and derived projections when counting independent
repositories. Never count a second projection as a second transfer win.

The successor [protocol](../datasets/lifecycle-flow-v1/screen/PROTOCOL.md)
separates general and mechanism-enriched sampling. Repository metadata
and bounded source review determine enrollment. Each complete supported
Python inventory, license, change, auxiliary input and draft review is
pinned before prediction. No target repository runs. The
[results](../datasets/lifecycle-flow-v1/FRESH.md) preserve the exclusions,
selection biases, uncertainty and first observation. Independent human
adjudication is pending. Report both panels separately.


## Prospective semantic flow panel

The [protocol](../datasets/semantic-flow-v1/screen/PROTOCOL.md) and
[selection record](../datasets/semantic-flow-v1/screen/TRACE.md)
separate the previous 408 development cases from 18 unused repositories.
Each fresh project contributes one complete supported change with an
unchanged reaching witness and an independent bypass. The general and
mechanism-enriched groups contain eight and ten projects respectively.
Each snapshot preserves paths, source, object identities, license and
attribution. Supplemental text is authenticated separately. No upstream
code is installed, imported, executed or checked out.

The [ledger](../datasets/semantic-flow-v1/screen/search.json) includes
mechanical exclusions, reviewed exclusions and leads after the cutoff.
The [annotations](../datasets/semantic-flow-v1/screen/annotations.json)
account for all 458 definitions before inference. These source judgments
await independent human review. Preserve the first result even when
later review questions a label. See [review instructions](../datasets/semantic-flow-v1/FRESH.md)
and [remaining errors](../datasets/semantic-flow-v1/FRESH_ERRORS.md).

`make evaluate-semantic-flow` verifies source and implementation seals,
then independently reconstructs all 426 cases offline. `make audit-semantic-flow`
groups the measures by population, repository and mechanism. Tags overlap.
Projections, related controls and authored cases are regression checks.
Only the 18 new projects inform this transfer comparison. They become
development data for the next study.

## Run and inspect

From the repository root, using the existing pinned environment (`make setup` on a
fresh checkout):

```sh
make evaluate
```

This prints every case's selected/missed affected tests, selected/unselected
unaffected tests, unclassified recommendations, ratios and limitation notes. It
writes `reports/corpus-literal-runtime-imports-v1-evaluation.json`. It checks
the exact original, fixture and runtime-import report bytes against the
versioned receipts. Reports are ignored by Git and can be regenerated:

```sh
.venv/bin/python -m codeimpact.evaluate --runtime-imports

# Historical replays retain their recorded discrepancies.
.venv/bin/python -m codeimpact.evaluate --fixtures
.venv/bin/python -m codeimpact.evaluate \
  --corpus corpus/cases --output reports/corpus-evaluation.json

# Inspect one historical example in a separate output.
.venv/bin/python -m codeimpact.evaluate --case module_overselection \
  --output reports/module-overselection.json

.venv/bin/pytest tests/test_corpus.py tests/test_evaluation.py --no-cov
# Scope, ordering and ambiguity regressions for the local-import extension:
.venv/bin/pytest tests/test_local_imports.py --no-cov
.venv/bin/pytest tests/test_module_rebinding.py tests/test_selection_precision.py --no-cov
make check
```

Exit status **0** means every observed discrepancy matches its explicit baseline;
it does **not** mean the analyzer has no mistakes. Status **1** means a false
positive, false negative or unclassified selection changed; the report is still
written for review. Status **2** means invalid input, a broken evidence contract or
an input/output error; the diagnostic goes to stderr. A versioned successor
also uses status 2 for a pinned report or predecessor receipt mismatch. A previous
output can remain after a status-2 error, so check the exit status before using it.
Unknown `--case` IDs fail. Output inside the corpus directory is refused.

To read actual source with physical newlines instead of JSON escape sequences:

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path
case = json.loads(Path("corpus/cases/local_import.json").read_text())
print(case["description"])
for side in ("base", "head"):
    for path, source in sorted(case["request"][side]["files"].items()):
        print(f"\n{side}: {path}\n{source}")
for group in ("expected_affected", "expected_unaffected", "unclassified"):
    print(group, json.dumps(case[group], indent=2))
PY
```

This prints strings only. Do not copy fixture files into an importable package or
run pytest against extracted snapshots. The application tests above test the
analyzer using strings; they do not run the tests inside those strings.

## Case contract and discovery

Each version-1.0 JSON case contains:

| Field | Meaning |
| --- | --- |
| `id`, `description` | Unique stable snake-case ID and plain-English purpose |
| `category` | `supported` or `known_limitation`; both enter overall metrics |
| `features` | Unique nonempty tags describing the language behavior |
| `request` | Complete `base.files` and `head.files`, plus a label; ordinary `AnalysisRequest` input |
| `expected_affected` | Map of head test IDs to independently authored dependency rationales |
| `expected_unaffected` | Map of head test IDs to rationales for independence from this change |
| `unclassified` | Explicit map of head test IDs whose dependency labels are deliberately withheld, with reasons |
| `known_discrepancies.false_positives` | Exact unaffected IDs currently selected, each with an explanation |
| `known_discrepancies.false_negatives` | Exact affected IDs currently missed, each with an explanation |
| `expected_unclassified_recommendations` | Exact selected unclassified IDs; excluded from precision/recall |
| `limitations` | Explanation list, required for `known_limitation`, empty for `supported` |

Every map/list is explicit, including empty ones. The three label maps must be
disjoint and cover **every discoverable head test**. An unlisted test is an error,
never automatically unaffected. Removed tests belong only to the base snapshot
and cannot be head labels or recommendations. All cases include an independent
unchanged control subsystem.

These authored replays keep their original static discovery policy. The file
basename starts with `test_` or ends with `_test.py`; a function or async
function's name starts with `test_`. Direct definitions inside functions/classes
are visited recursively, producing IDs such as `tests/test_x.py::TestGroup.test_x`.
Definitions nested under `if`, loops or `try` are not collected. Class names
themselves are not tests. Unparseable test files contribute no discovered tests.
Duplicate discovered test IDs are rejected as ambiguous. The corpus validator
implements this rule separately from analyzer recommendation generation. The
[discovery guide](TEST_DISCOVERY.md) covers the current application policy.

The loader rejects duplicate JSON keys, duplicate case IDs, unknown fields, blank
descriptions/rationales, overlapping labels, invalid discrepancy membership and
inconsistent categories. Supported cases may not record false positives/negatives
or limitation notes. A limitation case may have no selection mistakes: `reexports`
is rescued by a fallback, yet still lacks precise call resolution.

Bounds: at most 100 case files, 1,000,000 bytes per JSON file and 20,000,000 aggregate
JSON bytes. Directory/case-file symlinks are rejected. Each snapshot also retains
the existing 300 Python files, 200,000 bytes/file and 2,000,000 total source-byte
limits and normalized relative Python paths. This is a local bounded corpus
workflow, not adversarial parsing isolation or a performance benchmark.

## Pytest fixture successor

The [`pytest-fixtures-v1` receipt](../benchmarks/pytest-fixtures-v1-preservation.json)
compares the original authored run to the same configuration with fixture injection
enabled. The 25 cases, source snapshots, labels, and known-discrepancy annotations
in the original files are identical. Only `pytest_fixtures` changes.

| Measurement | TP | FN | FP | TN | Selected unclassified | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original replay | 23 | 2 | 0 | 32 | 2 | 23/23 | 23/25 (92%) |
| `pytest-fixtures-v1` | 24 | 1 | 0 | 32 | 2 | 24/24 | 24/25 (96%) |

The sole added recommendation follows
`tests/test_fixture.py::test_quote → tests/conftest.py::quoted → core.py::price`.
The fixture edge records the parameter on line 1 and the declaration on lines 4–6.
The following call is at `tests/conftest.py:6`, targeting `core.py:1–2`. Both hops
exist in both revisions. The control `tests/test_control.py::test_control` stays
unselected. This historical replay retains the reflective runtime-import miss.
Both unclassified recommendations retain their evidence. The receipt records the resolved discrepancy
separately from the original case annotation.

## Literal runtime import successor

In both snapshots, `tests/test_worker.py:4` calls `worker.read`. Its module's
line 1 directly imports `importlib`, line 4 binds the literal import of
`core` to the local variable `module`, and line 5 immediately invokes builtin
`getattr(module, "price")()`. In both snapshots `core.py:1–2` contains the
uniquely bound ordinary function `price`. Its body changes from `return 1` to
`return 2`. CodeImpact indexes the snapshots as source data.

The added recommendation is
`tests/test_worker.py::test_read → worker.py::read → core.py::price`.
Both edges are `call` and present in both revisions. The runtime edge records
`worker.py:5` and `core.py:1–2`, with the binding line in its explanation.
`tests/test_price.py::test_price` keeps the same edge ID, source evidence and
revision. Its score rises from 81 to 82 under the existing fan-in rule.
`tests/test_control.py::test_control` stays unselected.

| Measurement | TP | FN | FP | TN | Selected unclassified | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `pytest-fixtures-v1` | 24 | 1 | 0 | 32 | 2 | 24/24 | 24/25 |
| `literal-runtime-imports-v1` | 25 | 0 | 0 | 32 | 2 | 25/25 | 25/25 |

The [successor receipt](../benchmarks/literal-runtime-imports-v1-preservation.json)
pins the current report and its fixture predecessor without editing source
snapshots, labels or discrepancy annotations. Only the authored
`runtime_import` case changes. These measurements reflect agreement with
authored labels on bounded examples.

## Historical results and metric definitions

Observed November 11, 2026, after scoped aggregate-fallback selection. All 25
cases match their deliberately updated discrepancy annotations. All source
snapshots and authored affected/unaffected/unclassified labels are unchanged.
The [pre-refinement baseline](../corpus/selection-baseline-v1.json) preserves original
annotations, selected IDs, counts and source/label hashes. Earlier milestone
results also remain in [VALIDATION.md](VALIDATION.md).
Counts are **case/test pairs**, not independent real-world observations.

| Population | Cases | TP | FN | FP | TN | Selected unclassified | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Overall | 25 | 23 | 2 | 0 | 32 | 2 | 23/23 = 100% | 23/25 = 92.0% |
| Supported demonstrations | 18 | 19 | 0 | 0 | 23 | 0 | 19/19 = 100% | 19/19 = 100% |
| Known limitations | 7 | 4 | 2 | 0 | 9 | 2 | 4/4 = 100% | 4/6 = 66.7% |

The initial corpus had TP 22 / FN 3 / FP 6 / TN 26. Local imports fixed one miss;
module rebinding removed a misleading resolved edge without changing selections.
The current refinement removes all six recorded false positives while preserving
TP 23, FN 2 and both uncertain selections. `module_overselection`, `module_rebinding`
and `shadowed_names` become supported demonstrations. Conditional definitions and
inherited dispatch remain limitation cases because their retained evidence is
conservative, not newly resolved calls. This is agreement with these fixtures,
not general language support or a safe test-skipping guarantee.

- **TP:** labeled affected and selected.
- **FN:** labeled affected and missed.
- **FP:** labeled unaffected and selected.
- **TN:** labeled unaffected and unselected.
- **Precision:** TP / (TP + FP), considering only labeled recommendations.
- **Recall:** TP / (TP + FN), considering only labeled affected tests.

Aggregate ratios use summed counts, not an average of per-case ratios. Each ratio
stores its numerator, denominator and value. A zero denominator produces JSON
`null` and readable “not applicable.” All difficult cases remain in overall totals.
There are 57 labeled case/test pairs and two unclassified pairs; both unclassified
tests are currently recommended. Their selections are neither TP nor FP.

`invalid_revisions` withholds a dependency label because both source versions are
unparseable. `mixed_revisions` withholds one because it is a provenance example with
changing dependency topology and equal literal outputs; a path assembled from two
revisions is not by itself a runtime relevance label. Their unchanged independent
controls remain labeled unaffected. These choices are authored upfront, not a way
to move observed false positives or misses out of the denominator.

### Case inventory

All cases are in `corpus/cases/<id>.json`. “No discrepancy” describes selection
against these labels, not complete language support.

| ID | Category | Behavior / observed discrepancy |
| --- | --- | --- |
| `direct_call` | supported | Direct call, absolute import, independent control |
| `transitive_calls` | supported | Test → wrapper → changed function |
| `import_aliases` | supported | Module and function aliases |
| `relative_src` | supported | Relative alias inside a `src/` package |
| `package_initialization` | supported | Package initialization value reached by fallback |
| `module_constant` | supported | Changed global value reached by fallback |
| `module_overselection` | supported | Former sibling-function FP removed |
| `deleted_function` | supported | Before-only call retained; removed test excluded |
| `renamed_module` | supported | Removal plus addition; old importer remains affected |
| `cycles` | supported | Finite recursive cycle; traversal terminates |
| `nested_functions` | supported | Nested call; enclosing fingerprint also changes |
| `shadowed_names` | supported | Both shadowed-call FPs removed; graph suppression preserved |
| `changed_test` | supported | Modified/new tests have singleton paths |
| `empty_comments_movement` | supported | Empty/comment-only and moved code cause no semantic changes |
| `valid_to_invalid` | supported | Broken syntax retains old dependency evidence |
| `invalid_to_valid` | supported | Repaired syntax creates after-only evidence |
| `invalid_revisions` | known_limitation | 1 unclassified selection; unavailable function semantics |
| `reexports` | known_limitation | No selection discrepancy; fallback rescues unresolved alias |
| `local_import` | supported | Previous FN fixed: direct local import resolves `test_read → read → price` |
| `module_rebinding` | supported | Stale call remains suppressed; unrelated fallback selection removed |
| `conditional_definitions` | known_limitation | No selection discrepancy; affected conditional name still uses fallback |
| `pytest_fixtures` | known_limitation | 1 FN: injected fixture has no test-to-fixture edge |
| `inherited_dispatch` | known_limitation | No selection discrepancy; bounded inherited-member references remain conservative |
| `runtime_import` | known_limitation | 1 FN: string import and `getattr` hide a call target |
| `mixed_revisions` | known_limitation | 1 unclassified selection with mixed path provenance |

### Fixed selections and remaining mistakes

In `module_overselection`, only `core.price` changes. The unchanged constant-return
`core.healthy` no longer selects `test_health` through the aggregate module. The
module/class AST change remains visible; graph edges and their revision evidence
are preserved. Filtering changes propagation, not the graph's factual inventory.

In `module_rebinding`, `worker` imports `price` then replaces it with a lambda.
The earlier binding scan removed the false `worker.read → core.price` resolved call,
but still selected `test_read` by fallback (priority 23). The current filter removes
that unrelated recommendation entirely. The affected direct `test_price` remains
resolved with priority 81. Neither the graph nor the scoring formula changed in
this refinement. The historical baseline records both the FP and its explanation.

`shadowed_names` loses two fallback FPs; `conditional_definitions` and
`inherited_dispatch` each lose one. Their affected selections remain. Possible
method/name references justify conservative module paths only: no new precise
dispatch edge is invented. Every resulting recommendation passes typed path and
before/head evidence validation. Tests reject stale baseline annotations rather
than silently accepting improvements.

Two misses remain. In `pytest_fixtures`, `test_quote` receives `quoted` through
pytest injection; the test has no explicit call/import to that fixture. In
`runtime_import`, a string import and reflective call hide the dependency.
Their affected labels and exact FN IDs remain unchanged. Fixture injection and
runtime-import analysis are outside this change. The earlier local-import miss
stays fixed with `test_read → worker.read → price` resolved in both revisions.

Initialization changes still propagate conservatively. The separate real-source
pilot previously recorded four default-digest initialization FPs. Bounded
constructor/factory argument and early-exit tracking now removes those four. Unmodeled special
methods and exhausted reference budgets retain broad fallback with a warning.
See [the implementation boundary](ARCHITECTURE.md#scoped-aggregate-fallback) and
[real-source results](REAL_EVALUATION.md). All limitations remain in reported
totals without skips, xfails or relabeling controls to make results look better.

## Evaluation report 1.0

The evaluation schema is separate from the embedded analyzer reports.

| Field | Meaning |
| --- | --- |
| `schema_version`, `analysis_schema_version` | `"1.0"` evaluator / highest embedded analyzer version (`"2.0"` or `"2.1"`) |
| `interpretation` | Explicit authored-label qualification |
| `corpus_sha256` | SHA-256 of sorted validated cases serialized as canonical JSON; includes snapshots, labels and baseline annotations, not analyzer code |
| `case_count`, `group_case_counts` | Number of cases overall and per category |
| `totals`, `groups` | `counts` (`tp`, `fn`, `fp`, `tn`, `unclassified_recommendations`), `precision`, `recall` |
| `cases[].case` | Full validated case metadata, labels and snapshots for inspection |
| `cases[].results` | Five sorted ID lists and that case's metrics |
| `cases[].analysis` | Analyzer report, retaining nodes, typed edges, revision evidence, sources, changes, warnings and recommendations; only `stats.elapsed_ms` removed |
| `cases[].regressions`, `regressions` | Per-case and flattened exact-baseline differences, including unexpected improvements |

The file sorts JSON object keys and cases by ID. It contains no timestamps, timings
or host paths supplied by the evaluator. Full snapshots and changed source remain
in it. The CLI's displayed output filename is outside stable JSON. Repeated runs
and reordered case/snapshot inputs are checked for identical stable JSON. Reproduce
with the same corpus, analyzer code, Python and pinned dependencies; the corpus
digest alone does not identify the analyzer version.

Every recommendation is checked for a unique valid head test, correct start/end,
distance, matching typed edge IDs and caller-to-dependency direction, cycle-free
path and correct resolved/fallback reason. Before/after edge evidence is compared
with each snapshot index; locations are bounded by that revision's source. Revision
labels must agree with edge evidence and the intersection of all path hops. Node
and edge union, stable edge IDs, removed symbols and ordering are checked too.

Re-indexing is a structural consistency check, not an independent semantic oracle:
an index bug could occur in both runs. Authored labels, independent discovery,
negative tests that corrupt reports, targeted evidence examples and existing engine
regressions provide separate checks. Existing scoring and stable-ID regressions
remain in the full suite. The local-import extension changes resolution and adds
function-to-module import edges, using the existing schema, IDs and evidence types.
The analyzer report and evaluation schema versions remain 2.0 and 1.0.
The subsequent module-rebinding correction suppresses unjustified call edges.
The selection refinement filters propagation while preserving all graph edges,
source/label data and report contracts; only discrepancy metadata is updated.

## Add a case or review a changed baseline

1. Create `corpus/cases/<unique_id>.json` with both complete snapshots and an
   independent control. Keep it small enough to understand by inspection.
2. **Before evaluating**, read the source and write affected/unaffected rationales.
   Explicitly classify every discovered head test; use unclassified only with a
   substantive reason. Never derive labels by copying recommendations.
3. Explain the language behavior with feature tags. Begin with empty discrepancy
   maps and, if needed, a known-limitation explanation. Run the single case.
4. Inspect any difference and its typed evidence. If it is an analyzer limitation,
   preserve the authored labels, record the exact FP/FN IDs with explanations, and
   use `known_limitation`. Do not change labels merely to make the test green.
5. Run the focused tests, `make evaluate`, then `make check`. Add an evidence-specific
   assertion if the example relies on a particular resolution/provenance limitation.
6. Update this guide and `VALIDATION.md` with actual totals. A change to known
   discrepancies in either direction must fail until deliberately reviewed. If a
   fix removes a limitation, update its baseline/category/explanation and related
   evidence assertion in the same review; keep affected/unaffected labels intact
   unless the fixture itself or its independently justified interpretation changes.

Statement coverage measures executed lines, not correctness. Passing regression
tests does not establish general analyzer accuracy. Small authored fixtures are not
representative of every repository. Dependency relevance differs from whether a
test actually fails; even the assertion examples here have not been executed.

## Interview walkthrough and next milestone

1. **Strength:** open `transitive_calls.json`. Predict `test_total → total → price`
   and explain why caller-to-dependency edges are traversed in reverse. Evaluate
   this case and inspect the resolved path and the unselected control.
2. **False positive and fix:** open `module_overselection.json` and the archived
   baseline. `healthy` never calls `price`; the old conservative module hop selected
   its test. The current body-change filter removes that FP while retaining the
   direct affected test and all graph evidence.
3. **Miss and fix:** open `local_import.json`. Its unchanged affected label moved
   from FN to TP after adding scoped aliases. The fixture successor fixes another
   miss through an injection edge. The literal runtime import successor adds the
   final affected test through an ordinary call path.
4. **Evidence, then selection:** `module_rebinding` first lost a false resolved
   edge but retained an FP through fallback. This follow-up removes the unrelated
   selection; the unaffected label and source stay fixed. The affected direct
   caller remains resolved with priority 81.

Next: independently review real-source labels and reserve fresh changes for an
unseen evaluation set. Keep controls, uncertain tests and misses in the reports;
reducing recommendation counts alone does not establish correctness.

## Separate real-repository pilot

`corpus/real` contains six pinned changes across MarkupSafe, ItsDangerous and
Schedule. Run `make evaluate-real` offline. It reuses this evaluator and evidence
checks, adding complete-tree/source/license integrity and label review status.
The two datasets stay separate. All original snapshots and labels are preserved;
the selection refinement deliberately updates discrepancy baselines and archives
the previous annotations in `corpus/selection-baseline-v1.json`.

The real labels were drafted before initial analysis: 45 affected, 123 unaffected,
33 uncertain definitions. All remain agent drafted, with no independent review or
upstream execution. Initial selection was 171/201, with 102 FPs. Current selection
is 56/201: TP 45, FP 0, FN 0, TN 123, plus 11 selected uncertain tests. Precision and
recall are both 45/45, conditional on the drafts. All six cases retain limitation
status. Class/module fixes removed 98 FPs and bounded argument tracking removed the
remaining four, without modifying the source or labels. These cases informed the fix and are regression data,
not an unseen benchmark. Edited tests also make selection easier.

The [protocol](../corpus/real/README.md) explains sampling, exclusions, complete
supported Python scope, limits, provenance trust, label semantics, uncertainties
and deliberate baseline updates. The [review pack](../corpus/real/REVIEW.md)
contains every label/rationale with pinned source links and full Python diffs.
[REAL_EVALUATION.md](REAL_EVALUATION.md) records per-case/aggregate measurements,
selected IDs, concrete false positives and reproducible report hashes.

## Fresh-repository evaluation v2

`corpus/real-v2` adds six changes across three previously unused repositories,
with 581 frozen draft labels and complete supported snapshots. Run
`make evaluate-real-v2`; CI now includes this and the existing two offline gates.
The original v2 analyzer measurement is frozen at `bef99db`; the authored 25 and v1 six retain every original
source, label, annotation, provenance and baseline byte. Their stable reports are
also unchanged, verified by a separate preservation receipt and regression test.

V2 initially measured **65 TP / 284 FP / 44 FN / 166 TN**, plus 13 selected of 22 uncertain
IDs. It retains the first measured results, pre-analysis hashes and source-only
review pack. Matching the baseline is a reproducibility check, not zero errors.
No human review or runtime failures are claimed. Read the separate
[v2 results](REAL_EVALUATION_V2.md) and [protocol](../corpus/real-v2/README.md).
Definition discovery is unchanged: inherited executions are not expanded, and
methods named exactly `test` or defined in `tests/__init__.py` do not enter these
static-ID totals. This particularly limits interpretation of Cachetools results.

The bounded partial-call milestone retains all original v2 bytes and adds
`corpus/real-v2/baselines/module-partial-v1.json`. Its intermediate results were **109 TP /
291 FP / 0 FN / 159 TN**, with 413/581 selected and 13/22 uncertain selected.
All 44 missed Slugify case/test pairs are recovered; seven additional false positives
are recorded without relabeling. That milestone checked the new engine hashes,
original receipts, and current discrepancy/measurement baseline. Fresh extension
2.0 separates current results from the preserved first summary. The original source
review pack still regenerates identically. V2 is now development/regression data.

The argument-guard milestone adds a third receipt,
`corpus/real-v2/baselines/argument-guards-v1.json`. The original first measurement and
`module-partial-v1` remain byte-identical. The existing offline command now checks
both historical receipts and the active eight-file engine/results baseline. Current
results are **109 TP / 284 FP / 0 FN / 166 TN**, with **406/581 selected** and the same
13/22 uncertain selections. Exactly seven recommendations were removed; all affected
labels and selected IDs are retained. Fresh extension 3.0 explicitly separates the
original, partial and current summaries. Existing module/import fallback remains,
including 117 Slugify and 167 Cachetools false positives. No labels were reclassified.

## Milestone 9A measurement extension

The authored 25-case and v1 reports remain byte-identical. The v2 and v3 datasets
add `baselines/lfu-callback-v1.json`; all 109 historical corpus files remain intact.
The former records exactly one LFU false-positive removal, the latter the unchanged
expanded v3 measurement with the new engine hash. No source, label, uncertainty,
provenance, first-run, discovery inventory or old baseline is rewritten.
Normal evaluation commands use the new strict receipts and distinct output names.
See [the source proof and exact results](LFU_CALLBACK_REVIEW.md).

## Milestone 9B descriptor measurement

Both real-source replay gates add `baselines/descriptor-binding-v1.json`.
V2 removes one unchanged, draft-labeled unaffected descriptor recommendation.
The complete authored and v1 reports, the full v3 measurement and all 111
prior corpus files match their historical record. Discovery denominators and
uncertain classifications are preserved. The v2 and v3 commands write separate
versioned output files and enforce the new measurement and engine hashes.
[Per-case and per-repository results](DESCRIPTOR_REFINEMENT_REVIEW.md)

## Milestone 9B Slugify measurement

The v2 `legacy-dispatch-v1` receipt records 66 reviewed false-positive removals
for the Boundary case, using the original draft labels. V3 replays its entire
expanded measurement under the new engine. The two successors verify their
unchanged descriptor predecessors. Authored and v1 stable reports, original
v3 discovery exclusions and all historical corpus data remain preserved.
[Exact IDs, per-case results and evidence comparison](SLUGIFY_FALLBACK_REVIEW.md)

## Milestone 9C literal-table measurement

V2 and v3 add `baselines/literal-tables-v1.json` as successors to the preserved
legacy-dispatch receipts. V2's entire measurement matches. V3 removes exactly
14 Inflection rule-case false positives while retaining its six affected tests.
Four retained paths change to existing production evidence after an unrelated
test-table path is filtered. The original labels and all historical inputs
retain their hashes. [Per-case results and evidence](MODULE_DATA_REVIEW.md)

## Fresh evaluation v4

`corpus/real-v4` contains six newly pinned changes across Humanize, IceCream
and oyaml. The pre-analysis protocol and candidate decisions establish
selection order and explain exclusions. Source, complete tree receipts,
license notices, draft labels, discovery inventories and the source-only
review pack were frozen before the first analysis. The first measurement
and discrepancy baseline are separate files. V4 uses the existing static
discovery policy. Its extended source inventory counts mixed-case unittest
methods outside discovery without including them in metric labels.

Run `make evaluate-real-v4` offline. See the [v4 results](REAL_EVALUATION_V4.md),
[dataset](../corpus/real-v4/README.md), and
[human label review workflow](../corpus/real-v4/REVIEW_WORKFLOW.md).

## Fresh evaluation v5

V5 adds four complete supported source changes from Cached Property and Python
SemVer. The dataset lives in `datasets/real-v5` so the existing corpus
inventories and historical gates retain their original scope. It uses the
current static discovery policy and freezes the complete coverage inventory and
source-based draft labels before analysis. Human label review was skipped.

Run `make evaluate-real-v5` offline. The receipt records exact recommendations
and evidence under the pinned analyzer, and the separate baseline records the
observed discrepancy IDs. Later analyzer changes require an explicit successor
or a replay using the frozen reference. [Protocol](../datasets/real-v5/PROTOCOL.md) ·
[Dataset](../datasets/real-v5/README.md) · [Results](REAL_EVALUATION_V5.md)

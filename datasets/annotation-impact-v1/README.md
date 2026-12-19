# Which tests depend on a Python annotation edit?

**Keep the candidate offline.** On Webcolors, seven ordinary callers
lost their priority as direct readers of changed behavior. The full
change still recommends all 36 tests. The first ten picks now cover
10/24 affected drafts, up from 7/24. Removing the independent changes
isolates five annotation edits and eliminates all 29 unnecessary
recommendations in that projection.

The [four fresh changes](holdout/README.md) produced **zero** differences
in selections, evidence or ranks. All fall outside the proof. The effective
fresh sample for the exclusion is zero, despite meeting the search target.
There is no evidence of transfer to justify changing the shipped analyzer.
All labels are source drafts pending independent review. No upstream program,
test or dependency ran. The measurements concern source dependencies only.

[Webcolors source traces and line mappings](webcolors/README.md) ·
[Python references](SEMANTICS.md) · [Frozen decision table](PROOF.md) ·
[Search protocol](holdout/PROTOCOL.md) · [Budget picks](BUDGETS.md) ·
[All witnesses and misses](first-result.json) · [Resource trials](RESOURCES.md)

## Baseline and freeze

The worktree started clean. Local HEAD, main, origin/main and the remote
main ref all pointed to `98abd786de41f91bbf88666d2a4a4bb03450bc49`,
the merge of PR #156. Before edits the three Make targets reproduced
the following SHA-256 values. The analyzer column hashes the complete
canonical result excluding only `stats.elapsed_ms`, which measures variable
wall time. The file column covers every byte of each saved evaluation.

| Gate | Analyzer | File |
| --- | --- | --- |
| [Evidence priority](../evidence-priority-v1/README.md), Webcolors | `46e668d875ee3b8bb1ccc8430a9f5d5aa06e78ba7a35e01f5e238c17e8d4bf95` | `2f320ead12970d0fc29e86a6564f19ac5a33832de2d94ce56e38b2985a32d091` |
| [Setup properties](../setup-properties-v1/README.md), AnyTree | `29c646329691eef2036b3413525a7716f526298cb5ec416922577edeced3da6c` | `fddb5fe8230e44264d61e1ac95a2a55f101246bdca028328547ba031510a3dbc` |
| [Local class members](../local-class-members-v1/README.md), Traitlets | `339de59177856c3af65924e63b0d644779e545c9d058a1373c42f4d29569f66a` | `513097c8c87b2d49886ea814362e5ee8ac3f8ab5e32f816a80b920ad29a456fe` |

The [published order](../evidence-priority-v1/RANKS.md) has the RGB
test second, HTML fifth and valid/invalid hex normalization eleventh
and 36th. The earlier diagnostic replacing only the RGB priority
put that reader 30th. This experiment starts from the published order.
The original [input](../evidence-priority-v1/case.json) and
[labels](../evidence-priority-v1/labels.json) remain pinned via
[the earlier freeze](../evidence-priority-v1/freeze.json).

* A source audit first paired each definition and checked binding, bodies,
  imports and test uses. The derived snapshots exchange five single-line
  headers. Fourteen other unchanged bodies require newly introduced or
  replaced types. Copying all their annotations onto the base is unsupported.
  Both the real `hex_to_rgb` body edit and the new record type survive in
  the complement.
* The initial [regressions](../../tests/test_annotation_impact.py) ran
  against a pass-through adapter. Seven failed and 33 passed. The failures
  were four ordinary calls, two mixed reader groups and the second
  changed target. A subsequent statement-bound probe failed before
  adding that bound. All 43 behavioral checks passed before freezing.
* The [implementation](../../scripts/annotation_candidate.py) was frozen
  as `9c1d6e2030a097b21a8b9f69433e0f32268be17af219995fbdf57dec05989317`
  using only the authored examples and Webcolors. [Development freeze](freeze.json)
  `edd4fe68ceb912d59e118f830c625a7f2643fa4cb635563e33fe6532f0c09d88`
  also pins all 49 development and regression baseline report hashes,
  the proof, sources and prior receipts.
* The separate source search considered 54 consecutive pairs through
  the two stops. Four leads qualified in declared order, with zero
  replacements or shortages. The other six repositories were never
  reached. The [holdout freeze](holdout/freeze.json)
  `4ac3b4c250d77898ac5a1d8bce06c81220c963e9dadc58532886bda5bc6efc20`
  covers the ledger, attribution, Git receipts, complete supported trees,
  review sources and all 74 labels. Both freezes preceded measurement.
  No fresh test reads function annotations. One change has a class
  annotation consumer. No tuning followed measurement.

## What changed in the evidence?

The analyzer fingerprints the whole AST, including annotations. A change
to a function changes its module too. The initialization outline skips
ordinary function annotations, but the function still seeds traversal
and a reference can still admit an aggregate module path. A precise
call can therefore select a test even when it does not use the new
metadata. Ignoring the call alone can leave the aggregate recommendation.

The candidate checks both revisions after ordinary selection. It admits
a small structural layout and two exact audited Webcolors comparisons.
The larger context uses complete source hashes because a call alone
cannot rule out reflective use by callbacks, initialization or setup.
It does not infer that property from a repository name, a score or a
label. The small layout requires independent binding and call-site
evidence for each ordinary test. Metadata readers keep their actual
witnesses. No introspection edge is fabricated. The [proof](PROOF.md)
lists the assumptions, bounds, refusal cases and restoration check.

* In the isolated view, 22 resolved and seven conservative selections
  disappear. Seven tests were already unselected. None observes the
  edited fields. The seven aggregate witnesses could be removed only
  because the whole change and all uses were audited.
* On the full change the seven replacements are all **call → module**
  paths in both revisions. The function still runs and depends on its
  module's initialization. Its body is no longer treated as the changed
  endpoint. A score of 40 follows from the same 50-point conservative
  start, two hops and ten capped incoming points. The HTML reader moves
  from fifth to 22nd and valid hex normalization from 11th to 34th.
  The invalid-input callback keeps its existing conservative witness.
  The independent RGB operation keeps its specific call, score 85 and
  second place. All recommendations on the full candidate match the
  complementary ranking and witnesses. The original source, graph
  and five visible header edits remain in the full report.
* In [the authored pairs](../../scripts/annotation_controls.py),
  ordinary calls, aliases, qualified calls and the return-only edit lose
  their unnecessary selections. The ordinary caller in each six-test
  reader group also drops. Each group keeps five positives. Direct
  metadata, aliased signature, annotation mapping and type-hint queries
  keep score-32 module/import paths. The caller that also reads metadata
  keeps its call. K=5 improves from 4/5 to 5/5 affected in both groups.
  A second changed function replaces the annotation witness with its
  own score-81 call. An unrelated module assignment replaces one
  witness with a conservative score-32 path, leaving one false positive.
  One-sided aliases, deleted and added targets, the direct test edit,
  decorators, ambiguous execution and import effects retain their
  selections. Unsupported probes are deliberately conservative.
* The two historical controls preserve every witness. AnyTree's root
  readers remain 63rd and 64th unchanged, 88th and 89th whole head.
  Traitlets' config-default readers remain 22nd and 23rd unchanged,
  23rd and 24th whole head. The nine uncertain selections survive.

## Per-case source agreement

Numbers are TP / FP / FN / TN. U counts selected uncertainties over
all uncertainties. All unreviewed counts are zero. Whole head includes
all discovered definitions in the later snapshot. Unchanged excludes
new or textually changed definitions including decorators. Each test
counts once per input, even with multiple parameter rows. Only distinct
populations get a second row. Affected counts at K=10 use that budget
separately in each case. A dash means no affected denominator.

| Input and population | N | Baseline | Candidate | U | Affected at ten, baseline → candidate |
| --- | ---: | --- | --- | --- | --- |
| Webcolors full | 36 | 24 / 12 / 0 / 0 | 24 / 12 / 0 / 0 | 0/0 | 7/24 → 10/24 |
| Five annotation edits | 36 | 0 / 29 / 0 / 7 | 0 / 0 / 0 / 36 | 0/0 | — |
| Complement | 36 | 24 / 12 / 0 / 0 | 24 / 12 / 0 / 0 | 0/0 | 10/24 → 10/24 |
| AnyTree unchanged | 138 | 135 / 2 / 0 / 0 | 135 / 2 / 0 / 0 | 1/1 | 10/135 → 10/135 |
| AnyTree whole | 163 | 160 / 2 / 0 / 0 | 160 / 2 / 0 / 0 | 1/1 | 10/160 → 10/160 |
| Traitlets unchanged | 281 | 40 / 76 / 0 / 157 | 40 / 76 / 0 / 157 | 8/8 | 10/40 → 10/40 |
| Traitlets whole | 282 | 41 / 76 / 0 / 157 | 41 / 76 / 0 / 157 | 8/8 | 10/41 → 10/41 |
| 44 authored pairs, unchanged | 53 | 26 / 7 / 0 / 0 | 26 / 1 / 0 / 6 | 20/20 | 26/26 → 26/26 |
| 44 authored pairs, whole | 54 | 27 / 7 / 0 / 0 | 27 / 1 / 0 / 6 | 20/20 | 27/27 → 27/27 |
| Tomli-W Mapping | 22 | 21 / 1 / 0 / 0 | 21 / 1 / 0 / 0 | 0/0 | 9/21 → 9/21 |
| Tomli-W IO | 22 | 0 / 22 / 0 / 0 | 0 / 22 / 0 / 0 | 0/0 | — |
| Tomli-W future annotations | 20 | 20 / 0 / 0 / 0 | 20 / 0 / 0 / 0 | 0/0 | 10/20 → 10/20 |
| Termcolor RGB unchanged | 8 | 2 / 1 / 0 / 0 | 2 / 1 / 0 / 0 | 5/5 | 2/2 → 2/2 |
| Termcolor RGB whole | 10 | 4 / 1 / 0 / 0 | 4 / 1 / 0 / 0 | 5/5 | 4/4 → 4/4 |

The [first result](first-result.json) records every case separately.
Under `cases.<id>`, read `labels` and `direct` for the populations.
`baseline_witnesses` plus `candidate_replacements`, less `removed`,
gives the candidate by ID. `added` and `changed_witnesses` enumerate
the deltas. Look up typed evidence by ID in `evidence_edges` for exact
revision-specific locations and endpoints. Both `unchanged` and
`whole_head` include ordered IDs, counts, misses and budgets for 1, 3,
5, 10 and the first different prefix. `both` stores identical results
once within a pool. An absent first cutoff is null. Classified precision
excludes uncertainties. Recall uses every eligible affected draft.
Undefined ratios have a null value. [Pick guide](BUDGETS.md)

## Fresh evidence and release decision

The three Tomli-W pairs share tests and cannot be treated as independent
projects. Across all three, the reader of `dump` at
`tests/test_write_file.py:8` gets the same kind of score-30 import
path through its own module, the package and the writer. All 64 Tomli-W
recommendations use such paths. The [source traces](holdout/README.md)
explain why the same evidence has different implications.

* The Mapping pair changes an independent `isinstance` at line 59.
  Only `test_empty_doc` bypasses it. That negative takes slot eight.
* IO changes a typing import used solely by a postponed parameter hint.
  The direct caller ranks 22nd. The other 21 definitions use `dumps`.
  None reads the edited hint. All 22 recommendations remain mistakes.
* Future annotations changes how a `NamedTuple` consumes its field
  metadata during import. All 20 tests use the resulting class. This
  effect survives even though the function bodies agree.
* Termcolor's two edited tests lead. The uncertain `test_attrs` calls
  the changed `assert_cprint` helper and leads among unchanged tests.
  Seven other tests retain score-50 test-module evidence, including
  the unaffected environment check and `test_sanity`. The latter
  reaches the changed formatter through forced color at lines 48–49
  but ranks seventh unchanged and ninth overall. Five uncertainties
  concern terminal and environment conditions.

Across the four changes both engines retain every selected positive
and uncertainty. No change loses an affected pick at any fixed budget.
These are micro totals over case/test pairs with K spent per change.
Precision denominators count classified picks. The remaining picks
are uncertain. There are no uncapped baseline misses.

| Pool | K | Classified precision | Recall | Missed positives | Uncertain picks |
| --- | ---: | --- | --- | ---: | ---: |
| Unchanged | 1 | 2/3 | 2/43 | 41 | 1 |
| Unchanged | 3 | 6/10 | 6/43 | 37 | 2 |
| Unchanged | 5 | 11/17 | 11/43 | 32 | 3 |
| Unchanged | 10 | 21/33 | 21/43 | 22 | 5 |
| Unchanged | Uncapped | 43/67 | 43/43 | 0 | 5 |
| Whole | 1 | 3/4 | 3/45 | 42 | 0 |
| Whole | 3 | 8/11 | 8/45 | 37 | 1 |
| Whole | 5 | 12/18 | 12/45 | 33 | 2 |
| Whole | 10 | 23/35 | 23/45 | 22 | 5 |
| Whole | Uncapped | 45/69 | 45/45 | 0 | 5 |

No unsupported repository benefits from the Webcolors-specific audit.
The [release criteria](PROOF.md) require a fresh unnecessary selection
removed. Zero qualifying fresh exclusions and the measured **108.7%**
extra wall time on full Webcolors argue against promotion. The public
analyzer, API, scoring, stable IDs, schema and dashboard remain unchanged.

**Next accuracy target** is the Tomli-W IO pattern. Prove that a changed
standard typing import is confined to a postponed annotation through
a passive package re-export. Rule out evaluated hints, decorators and
class creation consumers. Keep Mapping and future annotations as
positive controls, including their independent operations. This set
is now regression data. Any refinement needs new validation changes.

## Reproduction

The exact local gates are listed below. The first Make invocation ran
before edits. The optional history check used the local bare object
stores described in the [search record](holdout/README.md).
CI requires only the checked-in data.

```sh
git status --short --branch
git rev-parse HEAD main origin/main
git ls-remote origin refs/heads/main
make evaluate-evidence-priority evaluate-setup-properties evaluate-local-class-members
.venv/bin/pytest --no-cov tests/test_annotation_impact.py --tb=short
.venv/bin/python -c 'from pathlib import Path; from scripts.search_annotation_impact import inputs; print(len(list(inputs(mirrors=Path("/private/tmp/codeimpact-annotation-objects")))))'
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_annotation_impact
.venv/bin/pytest --no-cov tests/test_annotation_impact.py tests/test_evidence_priority.py tests/test_setup_properties.py tests/test_local_class_members.py tests/test_inherited_read_ties.py
make evaluate evaluate-real-v8 evaluate-real-v9 evaluate-data-read-ties evaluate-real-inherited-members evaluate-construction-members evaluate-local-class-members evaluate-inherited-read-ties evaluate-setup-properties evaluate-evidence-priority
make check
make evaluate-annotation-impact
git diff --exit-code HEAD -- corpus benchmarks datasets src web
git ls-tree -rz --name-only 98abd786de41f91bbf88666d2a4a4bb03450bc49 -- benchmarks corpus datasets | LC_ALL=C sort -z | xargs -0 shasum -a 256 | shasum -a 256
git diff --cached --exit-code
git diff --check
```

The [gate](../../scripts/evaluate_annotation_impact.py) verifies both
freezes, the pinned baseline implementation, all inputs and all first
results. It runs the existing source-index validator on both reports
for each case. It also compares the graph and source deltas directly.
The new evaluation report has SHA-256
`a9663dfa818a003c01fa764364841bdf229a47ff39a0a54615f133ad792b54cc`.
No evaluation fields are excluded from the byte comparison. The 682
pre-existing benchmark, corpus and dataset files matched SHA-256 values
computed from the starting Git blobs. The ordered SHA-256 listing above
hashes to `8da6028dc4d9d410cded52874b7d7d73a072fe7f195542e8645ac3d702a194a4`.
Local verification passed 161 focused tests, all ten existing evaluation
targets and the new gate. All 16 seed and file-order runs below matched
the stored files. The optional history replay verified both bare histories.
`make check` passed on Python 3.12.0 and Node 24.2.0. Ruff and mypy passed,
pytest reported 4,290 passed, one Linux-only skip, 89 warnings and 92%
coverage, and the TypeScript and Vite build passed. No dashboard behavior
changed. Browser E2E, hosted CI and cross-version execution were not run.

```sh
set -e
for seed in 11 73; do
  PYTHONHASHSEED="$seed" make evaluate-annotation-impact
  cmp datasets/annotation-impact-v1/first-result.json reports/annotation-impact-v1.json
  PYTHONHASHSEED="$seed" .venv/bin/python -m scripts.evaluate_annotation_impact --reverse
  cmp datasets/annotation-impact-v1/first-result.json reports/annotation-impact-v1.json
done
for seed in 11 73; do
  for mode in forward reverse; do
    for gate in setup_properties local_class_members evidence_priority; do
      if [ "$mode" = reverse ]; then
        PYTHONHASHSEED="$seed" .venv/bin/python -m "scripts.evaluate_$gate" --reverse
      else
        PYTHONHASHSEED="$seed" .venv/bin/python -m "scripts.evaluate_$gate"
      fi
    done
    cmp reports/setup-properties-v1.json datasets/setup-properties-v1/successor.json
    cmp reports/local-class-members-v1.json datasets/local-class-members-v1/successor.json
    cmp reports/evidence-priority-v1.json datasets/evidence-priority-v1/first-result.json
  done
done
```

# Fixed-budget ranking benchmark v1

At ten tests per change, CodeImpact's combined ranking found **19 of 38** draft-affected unchanged tests. It used 22 of the 30 available slots. Resolved-only found nine with ten picks. The twelve additional conservative picks contained ten draft-affected and two draft-unaffected tests. No resolved pick was displaced at any measured budget.

## Sample and source labels

The protocol fixed the search order, cutoff, eligibility, budgets and stopping rule before measurement. The search considered first-parent changes through December 31, 2024. The decision ledger has 113 entries: eight through the selected pyproject-hooks change, 100 for add-trailing-comma, two through the strip-tags change and three through the seed-isort-config change. Mechanical path/count screening read up to the declared 100 commits per repository; eligibility and selection stopped at the first qualifying change. The final two reserve repositories were unnecessary. No selected change was replaced. [Protocol](../datasets/fixed-budget-v1/PROTOCOL.md) · [Cutoff heads and decision ledger](../datasets/fixed-budget-v1/search.json)

| Repository and selected change | Base → head | Supported Python files, base/head | Head tests | Direct edits | Unchanged affected / unaffected / uncertain |
| --- | --- | ---: | ---: | ---: | ---: |
| pypa/pyproject-hooks, remove the child script directory from backend import lookup | `60a72a08` → `7e0dbe47` | 23/23 | 29 | 1 | 21 / 5 / 2 |
| simonw/strip-tags, open CLI input in binary mode | `479d73ac` → `85e2f16d` | 6/6 | 3 | 1 | 1 / 1 / 0 |
| asottile/seed-isort-config, preserve indentation when rewriting config | `8e958de9` → `c3dda8d6` | 4/4 | 26 | 3 | 16 / 7 / 0 |

The inputs contain raw Git commit objects, full recursive tree inventories, all supported Python source, per-file SHA-256 hashes and the root licenses (MIT, Apache-2.0 and MIT respectively). The strip-tags parameter YAML and pyproject-hooks sample backend configuration are included as source-review data. The gate verifies blob identities and complete supported snapshots against the Git trees. Each pair has its exact first parent. [pyproject-hooks capture](../datasets/fixed-budget-v1/hook_search_path.json) · [strip-tags capture](../datasets/fixed-budget-v1/cli_binary_input.json) · [seed-isort-config capture](../datasets/fixed-budget-v1/isort_indentation.json)

Discovery found 56 base definitions and 58 head definitions, including two new tests and three modified tests. The source inventory found zero outside-policy test-shaped definitions, zero unparseable files and zero base-only tests. All 58 head definitions have a source rationale and revision spans. Affected labels refer to the dependency exercised, including a lookup or conversion on which an assertion depends. The 53 unchanged definitions form the common ranking universe. Independent review is pending. No upstream code was run. [Frozen source drafts](../datasets/fixed-budget-v1/labels.json) · [Engine, settings and input hashes](../datasets/fixed-budget-v1/freeze.json)

## Reading the ranking

Each change gets its own K slots. The combined list uses the current score, descending, with ascending stable test ID for ties. The two filtered lists preserve this order. A resolved path must reach a changed definition via calls or fixture injection and calls, with every edge supported in the same revision. A conservative path uses the retained module/import witness. The validator rebuilds the two source indexes and checks edge kinds, direction, revision evidence and ranges. Mixed-revision paths have their own category and can appear only in combined. Direct edits are checked from the source spans and reported separately.

Precision uses affected / classified picks. Recall uses affected picks / **all** draft-affected unchanged definitions, including those without any recommendation. Each fraction in the table shows precision followed by recall. An empty classified list has undefined precision; the JSON stores a null value and the zero denominator. Uncertain picks consume slots and are excluded from classified precision.

| K per change | Combined precision · recall | Resolved precision · recall | Conservative precision · recall | Unused slots, combined / resolved / conservative |
| ---: | --- | --- | --- | ---: |
| 1 | 2/3 · 2/38 | 0/1 · 0/38 | 2/3 · 2/38 | 0 / 2 / 0 |
| 3 | 6/8 · 6/38 | 2/3 · 2/38 | 4/8 · 4/38 | 1 / 6 / 1 |
| 5 | 10/12 · 10/38 | 4/5 · 4/38 | 6/10 · 6/38 | 3 / 10 / 5 |
| 10 | 19/22 · 19/38 | 9/10 · 9/38 | 10/15 · 10/38 | 8 / 20 / 15 |

**Per change at K=10.** pyproject-hooks combined and conservative each picked nine affected tests out of ten, with recall 9/21. strip-tags picked one out of two, with recall 1/1. Both resolved lists were empty. In seed-isort-config the combined and resolved lists each picked nine out of ten, with recall 9/16; the three conservative picks were all unnecessary. With one change per repository, its per-repository result equals its per-change result.

**Fallback contribution.** At K=1, 3, 5 and 10, fallbacks added 2, 5, 7 and 12 picks respectively relative to resolved-only. They filled otherwise unused slots in the two repositories without resolved recommendations. The combined list at K=10 missed 19 draft-affected tests. Eight had no recommendation at any budget, and eleven ranked below the cutoff. Both uncertain definitions were outside every budget. The conservative witness for `test_setup_py` ranked below ten; `test_intree_backend_loaded_from_correct_backend_path` had no recommendation. All five direct edits were selected. The sample yielded zero mixed-revision witnesses and zero resolved fixture-injection witnesses. Several tests use pytest fixtures such as tmpdir or monkeypatch, but this sample does not measure recall for a changed dependency reached only during fixture setup.

## What the picks reveal

- In pyproject-hooks, the first pick, `tests/test_call_hooks.py::test__supported_features`, has evidence ending in its **own changed test module**. The draft labels it affected through the child process's backend lookup. Agreement on the ID gives no evidence that the analyzer resolved the subprocess. Eight affected definitions in unchanged `tests/test_hook_fallbacks.py` have no witness, including `test_get_requires_for_build_wheel`.
- In strip-tags, both candidates have the path through the test module to `strip_tags/cli.py::<module>`. Stable ID order puts the affected CLI test before the unaffected sibling that calls the library directly. K=1 therefore has perfect classified precision for this one change; K=3 already includes both tests.
- In seed-isort-config, score 90 puts `test_exclude` alongside direct callers of the edited `main`. Its temp directory has no settings file, so it creates one without consulting the edited setting expressions. The call edge is valid and the pick is unnecessary against the draft. At K=1 the stable-ID tie breaks in its favor.

## Offline replay and exact picks

Run `make evaluate-fixed-budget` from the CodeImpact root. It checks the source freeze, verifies every recommendation, compares the full result to the pinned measurement and writes `reports/fixed-budget-v1-evaluation.json`. CI runs the same gate. For reverse file and case order, use `PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_fixed_budget --reverse`. Report digests exclude only `stats.elapsed_ms`.

The first-result JSON contains exact ordered IDs, affected, unnecessary and uncertain picks, misses, unused slots and ratio numerators/denominators in every budget. Its `cases` section retains all selected witnesses, ranges and scores, including direct edits. The `repositories` and `pooled` sections qualify IDs by case. The per-budget `delta_from_resolved` lists entering conservative/mixed picks and displaced resolved picks. For example:

```sh
jq '.cases.hook_search_path.budgets["10"]' reports/fixed-budget-v1-evaluation.json
jq '.pooled["5"].delta_from_resolved' reports/fixed-budget-v1-evaluation.json
```

The frozen first measurement is SHA-256 `7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3`. [First measurement with exact IDs](../datasets/fixed-budget-v1/first-result.json)

**Next accuracy step.** Audit one missed pyproject-hooks definition from `tests/test_hook_fallbacks.py` through the default runner and named child hook, with the mocked runner as a bypass control. Count a recovery only with a same-revision witness. These three changes now serve as regression data. A separate fresh fixture-first sample is needed to estimate setup-only recall or fallback displacement where both lists compete for slots.

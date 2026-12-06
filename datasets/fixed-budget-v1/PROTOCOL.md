# Fixed-budget ranking sample, protocol v1

Reference engine: CodeImpact `bcdb6f806cf4d36fed02989f134343e3865efba3`, default current analyzer and settings, full captured tree data. Freeze the inputs and source labels before the first recommendation run. Earlier ranking development and all labeled repositories through v9, Pathvalidate and PDM are excluded.

## Search and stopping rule

Public GitHub repositories, in order: **pypa/pyproject-hooks**, **asottile/add-trailing-comma**, **simonw/strip-tags**, **asottile/seed-isort-config**, **simonw/sqlite-dump**, **pytest-dev/pytest-randomly**. This order seeks pytest setup and backend calls, direct transformation calls and CLI/package dispatch. Evidence type counts in an analyzer report are never an eligibility criterion.

Per repository, start at the newest default-branch first-parent commit on or before 2024-12-31T23:59:59Z. Examine up to 100 first-parent commits newest first. For merges, compare the exact first parent. Take the first eligible change per repository. Stop at three selected repositories or exhaustion of this six-repository list. Keep all selections after measurement. Log cutoff pins, examined revisions (sequential groups may share a reason), first parent for each selection, and exclusions.

Require an identifiable behavioral edit in at most two existing production Python files. Exclude releases/version-only, formatting, annotations-only, moves, wholesale rewrites, changes to dependencies/build/collection configuration, test-only changes, source edits over 100 added plus removed production lines, and changes where captured code cannot identify one unchanged affected and one unchanged unaffected test. Documentation and related test changes are allowed. Require complete supported UTF-8 snapshots within CodeImpact limits and a root MIT, BSD or Apache-2.0 license. For source-review capacity, require 2–35 discovered head definitions. Skip duplicate stable IDs and unparseable test source. A new test alone cannot supply the affected control.

## Labels and measurement

Read both trees, the diff, test bodies, local helpers and fixture/setup routes as text or AST. Label every discovered head definition affected, unaffected or uncertain with a specific source rationale. Directly edited/new tests are listed separately; exclude them from all three primary lists and recall denominators. Preserve discovery gaps and base-only IDs separately. Freeze the case data, Git provenance, source inventory, source-only labels, engine identity and this protocol before viewing recommendations. Record actual review status. Static labels describe dependencies, not observed failures.

At K=1,3,5,10 use descending current score, then ascending stable ID. The combined ranking preserves every unchanged recommendation including mixed-revision paths. A resolved witness must use calls or a fixture followed by calls to a definition, with evidence for every edge coexisting in at least one revision. A conservative witness uses module/import fallback in a single revision. Report mixed-revision witnesses separately and include them only in the combined list. Report direct changed-test picks separately. No reranking, borrowed witnesses, or replacement of short lists.

For each list and budget publish ordered picks, affected, unnecessary and uncertain picks, missed affected IDs, unused slots, classified precision and recall over all unchanged draft-affected tests. Use null when a denominator is zero. Compare combined to resolved-only at the same per-change budget and identify entering fallbacks, mixed picks and displaced resolved tests. Aggregate the independently budgeted case lists by repository and across the sample. Preserve the first measured output, including errors and coverage gaps.

# Milestone 5 · Which recursive helpers can we set aside?

**Five fewer false alarms in two projects.** On the historical development
set, an offline review keeps all 1,475 affected picks and sets aside five
of 743 extras. Four come from one project. The result depends on the exact
sources and the isolated test conditions below. The shipped analyzer,
GitHub advice and required test jobs keep their existing behavior.

## See the difference

From the project root after [setup](../README.md#quick-start), run

```sh
.venv/bin/python -m scripts.evaluate_false_positives
```

Look for `test_append_suffix`. The displayed path ends in the test module.
A different test in that file changed. Does the suffix test also reach the
edited stage? Its two assertions exercise a string helper and a path object.
Both stay inside the path library. Setting aside that test and two other
early path checks moves **`test_pipeline` from unchanged rank 11 to 8**.
That matters when a developer has time to inspect ten recommendations.
The fourth path check was already below that cutoff. The directly edited
`test_stage` still comes first in the complete order.

Use `--json` to inspect the before and after orders, original evidence
paths, dependency edge IDs, source ranges on each side and retained risks.
The small [input record](../datasets/depth-review-v1/orders.json) lets
the demo run without any other checkout or ignored reports.

## The decision

The saved Compass comparison contains 584 changes. We examined every
conservative pick for a top-level test function whose recorded path
analysis stopped at the call depth limit. This gave ten tests in four
changes. Tests on classes, other stop reasons and later projects are
outside the review. This scope was chosen after examining development
errors. The original observations and draft labels stay fixed.

| Archived change | Scoped | Set aside | Why |
| --- | ---: | ---: | --- |
| [olutils](../datasets/lifecycle-flow-v1/screen/life_epoch.json) | 1 | 1 | Importing a timestamp converter binds the function. The dictionary test never calls it. |
| [Memori](../datasets/meridian-v1/screen/meridian_352.json) | 4 | 4 | Neither the path helpers nor the path object enters the stage or the edited sibling test. |
| [astypes](../datasets/lifecycle-flow-v1/screen/life_registry.json) | 4 | 0 | A route to `Handlers.get_type` remains possible. The draft marks three affected and one uncertain. |
| [toml](../datasets/argument-dispatch-v1/screen/arg_timezone.json) | 1 | 0 | A possible route to `_load_date` remains. Keep this draft false alarm. |

A recursion limit says only where a previous analysis stopped. Removing
all ten would lose three affected picks and one uncertain pick.

### Conditions for the five withdrawals

Assume an ordinary isolated invocation with the archived package owning
its imports, standard Python builtins and libraries, working dependencies,
and no prior test mutations, runner plugins, tracing or source inspection.
Assume normal pytest collection of the named test, with no extra setup
or fixtures. These conditions describe an offline comparison. We did
not run the projects or establish these conditions for a live suite.

* **Dictionary case.** In both revisions the test at lines 14–24 builds
  a depth-two mapping with integer leaves, increments them and checks the
  result of `to_dict`. The collection package exports the recursive
  factory at lines 42–48 of `olutils/collection/deepdefaultdict.py`.
  The default factory creates another dictionary, then integers.
  `DefaultDict.to_dict` calls `basedict` in `conversion/dictionary.py`,
  with its default identity conversion. The conversion package also
  exports `float2dt`. Importing the time module constructs a reference
  date and binds the converter. Only the body of `float2dt` changes
  (line 16). The optional plotting import is assumed absent. The
  separate resolved `test_float2dt` stays selected.
* **Path cases.** The four assertion pairs at lines 652–673 in base and
  664–685 in head use literal strings. `get_prefix` peels extensions,
  `get_path_and_prefix` adds the directory, and the two suffix helpers
  operate on the prefix and extension. The `PathManager` methods in
  `memori/pathman.py` call these same functions. Its `path` property
  returns the standard path representation. Package initialization
  imports the stage class without running the edited methods. The
  changed bodies are `Stage.run`, `Stage._check_io_hash` and
  `test_stage`. The head also imports the standard `ast.Break` class
  at test line 1. No code in that module reads the new binding.

## How the checks work

1. The [review](../scripts/depth_review.py) starts with the original
   fallback. It follows names and attributes across files, including
   same-named definitions and every member of a referenced class.
   A visited set handles recursion. It also follows every recorded
   dependency from that region in each revision. A possible path to
   a changed definition keeps the pick. A name match alone never
   establishes a resolved call.
2. The review compares syntax outside the edited bodies, including
   decorators, defaults and initialization. It records the unused import
   above. The [separate checker](../scripts/depth_review_check.py)
   requires the reviewed roots and complete file maps on both sides.
   It inventories every definition in the audited helper files and
   walks the analyzer graph backwards from changes. It checks each
   original evidence edge, the enclosing modules and all source ranges.
   Extra edges from a helper, property or module can defeat a withdrawal
   even when the displayed path is unchanged.
3. The [replay](../scripts/evaluate_false_positives.py) verifies prior
   decisions, preserves survivor order and applies labels only after the
   source checks. Missing evidence or a different source pair blocks the
   comparison. A different program requires its own review. The name
   search cannot rule out arbitrary Python dispatch on its own.

## Measured effect

Filter out direct edits before taking each per-change budget. On the
four cases, the full order keeps eight affected picks, one miss and six
uncertain picks. Extras fall from 30 to 25. The available [second Memori
draft](../datasets/meridian-v1/screen/second.json) agrees on all four
withdrawals. The other three cases have no second draft in this replay.

Across all 560 changes shared with the historical Meridian report,
556 orders are outside the search and two reviewed orders stay intact.
The other 24 Compass development changes are outside this denominator.

| Unchanged budget | Affected before → after | Extras before → after | Uncertain before → after |
| --- | ---: | ---: | ---: |
| 1 | 241 → 241 | 63 → 63 | 222 → 222 |
| 3 | 466 → 466 | 158 → 157 | 363 → 363 |
| 5 | 633 → 633 | 235 → 234 | 375 → 375 |
| 10 | 893 → 894 | 364 → 362 | 391 → 391 |
| All | 1,475 → 1,475 | 743 → 738 | 417 → 417 |

Classified precision rises from **66.50% to 66.65%**. The 53 unchanged
misses remain. Leaving Memori out leaves only one reduction. Leaving
olutils out leaves four. These are retrospective draft judgments.
Human review, generalization and time saved remain unmeasured.

This closes the bounded false-alarm review. [Milestone 4](MISSED_TESTS.md)
concerns different changes. Its additions are excluded from the table.
The [validation record](VALIDATION.md#product-milestone-5) includes a
joint recount and the separate direct-edit omissions. Keep this study
offline under the [release policy](../datasets/meridian-v1/RELEASE.md).
The next product question is [transfer](USAGE.md#product-roadmap-alongside-analyzer-development).

# Milestone 4 · Four tests behind a table join

**A test can reach a memory estimate before a join produces a result.**
For two additional tests the input is visible in source. For two more,
a property-testing framework would have to supply a particular example.
These four paths belong to one previously examined project. They are
offline evidence for review. Keep the full test suite.

## Try the comparison

From the CodeImpact root after [setup](../README.md#quick-start), run

```sh
.venv/bin/python -m scripts.evaluate_missed_tests
```

Find `test_ineq_join_edges`. The test supplies four names and three
prices to `zip`. How many rows enter the join? Three. Both sides
therefore have equal lengths and the code chooses the left table as
the query. Its highest price, 3, is less than the lowest price on the
right, 10. Every pair qualifies, so the first call takes the Cartesian
shortcut. No later assertion or second call is needed.

| Owner | Base | Head | What happens |
| --- | ---: | ---: | --- |
| `test/test_ops.py::test_ineq_join_edges` | 356–359 | 356–359 | Calls the exported inequality join with the two frames |
| `pandance/pandance.py::ineq_join` | 725 | 727 | Calls the Cartesian helper on disjoint ranges |
| `_cartesian_join_with_mem_check` | 519 | 521 | Passes one projected column from each table to the estimator |
| `_estimate_mem_cost_cartesian` | 816 | 816–823 | Begins the old index-cost assignment or the new index guard |

The package alias at test line 11 goes through the wildcard at
`pandance/__init__.py` line 3 and the explicit export list at
`pandance/pandance.py` lines 15–16. The path ends **before** the
available-memory check. The source cannot say whether the test passes.

## What changed

The [four original queues](../datasets/prism-v1/QUEUES.md) contain 51
unchanged definitions. The production analyzer selected no unchanged
test on these four changes. Its separate direct edit, `test_mem_usage`,
keeps its original rank. This study filters direct edits before measuring
each budget. The primary draft has 25 affected, 17 unaffected and nine
uncertain judgments. Human review is pending.

| Project | Draft affected | Prism | Existing Compass | With two literal inputs | With generated examples too |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Pandance](../datasets/horizon-v1/screen/horizon_005.json) | 11 | 5 | 7 | 9 | 11 |
| [dmr.py](../datasets/horizon-v1/screen/horizon_007.json) | 8 | 8 | 8 | 8 | 8 |
| [rustimport](../datasets/horizon-v1/screen/horizon_034.json) | 4 | 4 | 4 | 4 | 4 |
| [pytest-bisect-tests](../datasets/horizon-v1/screen/horizon_297.json) | 2 | 2 | 2 | 2 | 2 |
| **Total selected affected definitions** | **25** | **19** | **21** | **23** | **25** |

Prism already handled the exported class and driven async paths, script
launches and fixture-provided command entry under its [named assumptions](../datasets/prism-v1/QUEUES.md).
The parallel Operation reach study had added `test_ineq_join_temporal`
and `test_theta_join_circle`. Both survived into Compass. The [saved
orders](../datasets/missed-tests-v1/orders.json) preserve those results.
Only the last two columns are new. Each extends the preceding order,
with stable IDs sorted inside each new group. No fallback disappears.

**What a reviewer sees at ten slots per change.** The primary draft
moves from 21 to 23 to 24 affected picks. The fourth addition occupies
unchanged slot 11 on Pandance. At one, three and five slots, all three
orders select the same 4, 11 and 16 affected tests respectively.

**Why the result depends on the draft.** Under the primary draft the
full conditional order has zero extras and misses none of the 25.
The [second draft](../datasets/horizon-v1/screen/second.json) counts
24 hits, one extra and one miss. It treats `test_ineq_join_edges` as
unaffected and `test_fuzzy_join_safe` as affected. The latter still
needs a passing assertion at line 155. It remains unselected. The
[earlier source review](../datasets/horizon-v1/FRESH_ERRORS.md#horizon_005--fburicpandance)
also identifies the three-row correction. Both drafts remain intact.

## How the four paths differ

| Test | Prerequisite verified in both revisions | Evidence ends at |
| --- | --- | --- |
| `test_ineq_join_edges` | The literal prices are disjoint after truncating each zip to its shorter column. Equal frame lengths take the left branch. | First inequality call at 356 reaches the estimate. |
| `test_fuzzy_join_datetime` | Three timestamp pairs lie inside the one-minute windows, including the upper boundary. The prior fuzzy join has the suffixed event columns needed by the sort. | The reference call at 79 uses `theta_join` at 485 to enter the Cartesian helper. |
| `test_ineq_join_overlap` | **If generated**, lengths 1 and 1 with zero overlap satisfy the assumption. The columns contain 0 and 1. | The first call at 404 takes the shortcut before the later reference at 405. |
| `test_fuzzy_join_range_overlap` | **If generated**, both endpoints at midnight on January 1, 2022 satisfy the declared bounds. Both hourly ranges are singletons. Their intervals intersect. | After the earlier result is sorted, the reference at 116 takes the same route through 485. |

The [producer](../scripts/join_reach.py) reads syntax and checks the
complete surrounding package, test imports and function headers against
the two audited environments. It inspects statement order, shadowing,
literal columns, argument bindings and the earlier join. It accepts six
files, at most 150,000 characters, 10,000 test-module syntax nodes and
16 values per literal column. It discards a one-sided path or a changed
test. It sees no draft judgments or earlier selections.

The [separate checker](../scripts/join_reach_check.py) is specific to
these two archived source maps. It locates the calls from the reviewed
sites, rebuilds rows with zip, compares every price pair, uses direct
timestamp differences and verifies each example against the strategy
bounds. It checks every caller, source range, assumption and changed
operation. The [evaluator](../scripts/evaluate_missed_tests.py) stops on
a mismatch, an unreviewed addition or an earlier protected decision.
The [tests](../tests/test_missed_tests.py) include renamed and edited
inputs, rejected arguments, missing data and altered evidence.

### Assumptions and decision

* All four paths assume ordinary module loading, test entry, compatible
  imports and successful standard Pandas construction, column selection,
  sorting and memory measurements. The prices also require NumPy integer
  arrays with ordinary conversion.
* The timestamp paths require compatible datetime conversion and interval
  lookup. They assume the earlier library calls support generator-based
  row selection, preserve timestamp indexes and produce the joined column
  names that are sorted. The additional nanosecond at the upper endpoint
  includes equality at whole-minute resolution.
* A generated example is a possible input admitted by the strategy.
  A seed alone cannot establish delivery. Neither library behavior nor
  generation was observed at runtime.

**Close the four-project investigation and keep the candidate offline.**
The new proof covers only a pinned Pandance implementation. The second
draft disagrees, no independent project replicated this change, and no
fresh transfer or performance claim follows. No production graph, score,
report, dashboard or CI behavior changed. [Validation and reproduction](VALIDATION.md#product-milestones-3-and-4)

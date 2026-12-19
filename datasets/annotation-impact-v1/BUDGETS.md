# Which tests fit the budget?

On the full Webcolors change, the candidate puts **10 affected drafts
in ten slots**, up from seven. It changes no picks on any fresh pair.
The 29 removals occur only on the derived annotation-only input.

Tables give ordered picks, classified precision (P), affected recall (R)
and missed affected count. Ranges include both ends. A dash means the
denominator is zero. Uncertain picks consume slots and stay outside P
and R. No unreviewed definitions occur below. To recover exact misses,
remove the picks from the indicated affected set. These are source
drafts, with independent review pending and runtime outcomes unmeasured.

## Webcolors

Use the [published rank column](../evidence-priority-v1/RANKS.md) as a
stable ID key in **all** three views. Unchanged and whole-head populations
coincide at 36. None are uncertain. Affected IDs in full and remainder
are 1–4, 6–7, 10, 12–13, 16–22, 24–29, 31 and 33. The
[annotations projection](webcolors/README.md) has no affected IDs.

| View and engine | Complete order | First differing K |
| --- | --- | --- |
| Full baseline | 1–36 | 5 |
| Full candidate | 1–4, 6–7, 10, 12–13, 16–22, 24–28, 5, 29, 14–15, 30–31, 8, 32, 9, 33–35, 11, 36, 23 | 5 |
| Remainder, both | Same as full candidate | None |
| Annotations baseline | 5, 8–9, 11, 14–15, 23, 1–4, 19, 16–17, 12, 25–26, 20–21, 6–7, 27, 29–33, 10, 36 | 1 |
| Annotations candidate | Empty | 1 |

| View and engine | K | Picks | P | R | Missed |
| --- | ---: | --- | ---: | ---: | ---: |
| Full and remainder, both | 1 | 1 | 1/1 | 1/24 | 23 |
| Full and remainder, both | 3 | 1–3 | 3/3 | 3/24 | 21 |
| Full baseline | 5 | 1–5 | 4/5 | 4/24 | 20 |
| Full candidate, remainder (both) | 5 | 1–4, 6 | 5/5 | 5/24 | 19 |
| Full baseline | 10 | 1–10 | 7/10 | 7/24 | 17 |
| Full candidate, remainder (both) | 10 | 1–4, 6–7, 10, 12–13, 16 | 10/10 | 10/24 | 14 |
| Annotations baseline | 1 | 5 | 0/1 | — | 0 |
| Annotations baseline | 3 | 5, 8–9 | 0/3 | — | 0 |
| Annotations baseline | 5 | 5, 8–9, 11, 14 | 0/5 | — | 0 |
| Annotations baseline | 10 | 5, 8–9, 11, 14–15, 23, 1–3 | 0/10 | — | 0 |
| Annotations candidate | 1, 3, 5, 10 | Empty | — | — | 0 |

### Seven replacement witnesses on the full change

Each retained path follows the original call, then the function's
conservative `module` edge to `src/webcolors.py::<module>`. Both
hops exist in both revisions. The module retains independent changes
to imports and record construction. All seven tests remain draft false
positives, each at score 40. No other witness changes on this pair.

| ID | Test line | Call target | Target lines, base / head | Old score | New rank |
| ---: | ---: | --- | --- | ---: | ---: |
| 5 | 220 | `name_to_hex` | 374–401 / 376–403 | 84 | 22 |
| 8 | 199 | `name_to_hex` | 374–401 / 376–403 | 84 | 28 |
| 9 | 224 | `name_to_hex` | 374–401 / 376–403 | 84 | 30 |
| 11 | 27 | `normalize_hex` | 313–326 / 315–328 | 84 | 34 |
| 14 | 29 | `hex_to_name` | 426–452 / 428–454 | 83 | 24 |
| 15 | 53 | `hex_to_name` | 426–452 / 428–454 | 83 | 25 |
| 23 | 46 | `_normalize_integer_rgb` | 329–335 / 331–337 | 82 | 36 |

On annotations alone the 29 removed recommendations include 22 resolved
paths and seven conservative paths (IDs 10, 29–33 and 36). On remainder
both engines keep all 36 recommendations with identical evidence.

## Fresh pairs

Both engines select the entire eligible population in each scope with
identical witnesses and order. No first differing cutoff exists.
The [source review](holdout/README.md) explains the companion edits.

### Tomli-W

The local key below expands to `tests/test_<file>.py::test_<name>`.
Each name in a row takes the next ID in order. Both scopes coincide.

| IDs | File | Names |
| --- | --- | --- |
| 1 | for_profiler | for_profiler |
| 2–3 | invalid | invalid_time, invalid_type_nested |
| 4–7 | style | array_of_long_tables, array_of_short_tables, array_of_tables_containing_lists, dont_write_redundant_tables |
| 8–11 | style | empty_doc, example_issue_12, multiline, multiline_in_aot |
| 12–17 | style | nested_keys, newline_before_table, non_trivial_nesting, only_tables, table_with_empty_array, tricky_keys |
| 18–19 | types | decimal, tuple |
| 20–21 | valid | obj_to_str_mapping, valid |
| 22 | write_file | dump |

Mapping and IO rank 1–22. Mapping affects all except 8. IO affects
none. Future ranks 1–10, 12–19, 21–22, all affected. IDs 11 and 20
are absent there. No uncertain drafts. Every witness is a three-hop
conservative path to the writer module. In IO even the sole `dump`
caller, 22, falls outside ten slots.

| K | Picks in all three | Mapping P · R · missed | IO P · R · missed | Future P · R · missed |
| ---: | --- | --- | --- | --- |
| 1 | 1 | 1/1 · 1/21 · 20 | 0/1 · — · 0 | 1/1 · 1/20 · 19 |
| 3 | 1–3 | 3/3 · 3/21 · 18 | 0/3 · — · 0 | 3/3 · 3/20 · 17 |
| 5 | 1–5 | 5/5 · 5/21 · 16 | 0/5 · — · 0 | 5/5 · 5/20 · 15 |
| 10 | 1–10 | 9/10 · 9/21 · 12 | 0/10 · — · 0 | 10/10 · 10/20 · 10 |

### Termcolor RGB

Expand each local name as `tests/test_termcolor.py::test_<name>`.
IDs 3, 6, 8 and 9 are affected. Direct edits 3 and 8 take the first two
whole-head slots. ID 1 calls the changed `assert_cprint` helper. The
remaining seven unchanged tests have test-module fallback evidence.

| ID | Name | ID | Name |
| ---: | --- | ---: | --- |
| 1 | attrs | 6 | environment_variables_force_color |
| 2 | basic | 7 | environment_variables_force_color_empty_string |
| 3 | color | 8 | on_color |
| 4 | environment_variables | 9 | sanity |
| 5 | environment_variables_disable_color | 10 | tty |

| Scope | K | Picks | Uncertain picks | P | R | Missed IDs (count) |
| --- | ---: | --- | --- | ---: | ---: | --- |
| Unchanged | 1 | 1 | 1 | — | 0/2 | 6, 9 (2) |
| Unchanged | 3 | 1–2, 4 | 1–2 | 0/1 | 0/2 | 6, 9 (2) |
| Unchanged | 5 | 1–2, 4–6 | 1–2, 5 | 1/2 | 1/2 | 9 (1) |
| Unchanged | 10 | 1–2, 4–7, 9–10 | 1–2, 5, 7, 10 | 2/3 | 2/2 | None (0) |
| Whole head | 1 | 3 | None | 1/1 | 1/4 | 6, 8–9 (3) |
| Whole head | 3 | 3, 8, 1 | 1 | 2/2 | 2/4 | 6, 9 (2) |
| Whole head | 5 | 3, 8, 1–2, 4 | 1–2 | 2/3 | 2/4 | 6, 9 (2) |
| Whole head | 10 | 3, 8, 1–2, 4–7, 9–10 | 1–2, 5, 7, 10 | 4/5 | 4/4 | None (0) |

The [first result](first-result.json) also records AnyTree, Traitlets
and every authored control. For each case, `unchanged` and `whole_head`
contain complete `ranked_ids` and per-cutoff `budgets` including
`missed_affected`. A single `both` entry denotes equal results.

## Authored controls

Use the suffix after `control-` to find each pair in the
[fixtures](../../scripts/annotation_controls.py) and the [report](first-result.json).
Both populations coincide except for `direct`, whose unchanged pool
is empty. Each of the 42 single-test pairs has just
`test_use.py::test_call`. If retained, this test is the sole pick at
all four budgets. An affected singleton has P=R=1, an unaffected pick
has P=0 and undefined R, and an uncertain pick has both undefined.
Empty rankings have undefined precision. No singleton misses a positive.

| Cases | Draft | Outcome in each case |
| --- | --- | --- |
| ordinary, alias, qualified, return | Unaffected | The call uses no edited hint. Each loses one score-81 pick at K=1 and goes from one FP to one TN. |
| companion | Unaffected | An independent assignment retains the test. The call to `f` now continues to the module, changing 81 to 32. One FP remains. |
| two_targets | Affected | The score-81 witness changes from `f` to an independently edited `g`. |
| fallback | Affected | The test reads the changed flag as well as calling `f`. The extra statement exceeds the ordinary caller proof, so the previous call remains. |
| body, default, keyword, rename | Affected | Changed operations or argument binding retain the original call. |
| direct | Affected | Zero hops and score 90 for the changed test. |
| added, deleted | Affected | After-only call to `g` or before-only call to `gone`. |
| before, after | Affected | The alias reaches the independent edit in `g` on the named side. Selection still uses the existing call to `f` on the opposite side. These are limitations of the retained witness. |
| consumer, reflect, metadata_body | Affected | An aliased signature lookup, reflective read or the function body reads metadata. Keep the call. |
| validator, dispatch | Affected | Decorator reads or registration consume the annotations during definition. Keep the existing call. |
| forward | Affected | An explicit hint lookup encounters a new forward reference. The module path stays conservative. |
| attribute, effect, import_effect, raising, unresolved | Uncertain | Evaluation timing, effects or nonstandard bindings are unproved. All five remain selected. |
| shadow, shadow_alias, shadow_builtin, shadow_import, rebound, before_shadow, after_shadow | Uncertain | Competing bindings before, after or on both sides. No suppression. |
| import_swap, import_swap_back | Uncertain | A competing import invalidates one side. The other side's call is preserved. |
| dynamic, method, nested, type_parameter, cap, over_limit | Uncertain | Unproved use, scope or work bound. The method keeps module evidence, the nested case reaches the outer function, and the others retain calls. These include deliberate boundary probes with no independent negative label. |

The other two pairs, `readers` and `postponed`, change the same parameter
hint with ordinary and postponed annotation semantics respectively. In
each, the stable IDs start with `test_use.py::test_`. Use 1 = both,
2 = call, 3 = hints, 4 = mapping, 5 = read, 6 = signature. All except
2 read metadata. The baseline has five TP and one FP. The candidate
has five TP and one TN. Both have zero FN and no uncertainties.

| K | Baseline picks · P · R · missed IDs | Candidate picks · P · R · missed IDs |
| ---: | --- | --- |
| 1 | 1 · 1/1 · 1/5 · 3–6 | 1 · 1/1 · 1/5 · 3–6 |
| 2, first difference | 1–2 · 1/2 · 1/5 · 3–6 | 1, 3 · 2/2 · 2/5 · 4–6 |
| 3 | 1–3 · 2/3 · 2/5 · 4–6 | 1, 3–4 · 3/3 · 3/5 · 5–6 |
| 5 | 1–5 · 4/5 · 4/5 · 6 | 1, 3–6 · 5/5 · 5/5 · none |
| 10 | 1–6 · 5/6 · 5/5 · none | 1, 3–6 · 5/5 · 5/5 · none |

# Compare one test at a time

Run from the project root with CodeImpact's Python 3.12 environment.
The compare command checks release seals and reads the pinned report.
It works without a network or a saved report in `reports/`.

```sh
make compare-arguments CASE=helper_partial
make compare-arguments CASE=helper_partial TEST=tests/test_examples.py::test_fix
make compare-arguments CASE=helper_partial TEST=tests/test_examples.py::test_fix_fast
make compare-arguments CASE=helper_partial TEST=tests/test_performance.py::test_complete_json_faster FORMAT=json
make compare-arguments CASE=helper_readsql CANDIDATE=readsql TEST=tests/test_files.py::test_read_python_multifile_wrap
make compare-arguments CASE=helper_readsql TEST=tests/test_files.py::test_read_file_wrap
make compare-arguments CASE=helper_poyo TEST=tests/test_parser.py::test_parse_string_lists
make compare-arguments CASE=helper_poyo TEST=tests/test_parser.py::test_parse_string
make compare-arguments CASE=arg_config REFERENCE=shipped POOL=whole_head BUDGET=3
```

Start without `TEST` to list every eligible ID, both ranks and picked
status. An asterisk denotes a selection at this budget. A dash means
absent from the full order. Use `FORMAT=json` for exact lists, edge
ranges, decisions and per-side traces. The default is the last frozen
reference against combined, unchanged, uncapped. Use `POOL=whole_head`
to include directly edited definitions.

| Variable | Allowed values |
| --- | --- |
| `REFERENCE` | `shipped`, `async`, `policy`, `transfer`, `http`, `scope`, `package`, `batch`, `exported` |
| `CANDIDATE` | `parser`, `readsql`, `poyo`, `combined` |
| `BUDGET` | `1`, `3`, `5`, `10`, `all` |
| `POOL` | `whole_head`, `unchanged` |

A witness describes membership in the full candidate order, independent
of the cutoff. `withheld` is the previous exported-helper evidence for a
filtered recommendation. The selected reference controls the score
comparison. It need not have supplied that witness. `arguments` is the
new diagnostic even when a different slice is selected. `proof` holds
bilateral call and target spans for additions, including inherited ones.
`before` refers to base, `after` to head. All spans are one-based and
inclusive. A draft operation in `source_judgment` is a reviewer annotation.
The analyzer has no access to these labels or operations.

For the entire matrix run `make evaluate-argument-dispatch`. In
`reports/argument-dispatch-picks-v1.json` follow
`cases → case ID → pool → budget`. Read `scores` for picks, misses,
ratios, first affected ranks and saturation. Read `comparisons` for all
36 reference and slice pairs. `displaced` counts IDs leaving a cutoff,
including removals. `removed` requires absence from the complete
candidate order. A replacement at K can change rank coverage without
recovering a missed test. See [aggregate results](METRICS.md).

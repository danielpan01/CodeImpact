# Inspect a selection or miss

Run `make compare-helper` at the repository root. It reads the first
report and verifies its code, source and receipt hashes offline. The
default case is `batch_split`, comparing `batch` with `combined` for
all unchanged definitions. Each row shows both ranks, a star for
selection within budget and a dash for absence from the order.

## From ranks to the edited operation

```sh
make compare-helper BUDGET=3
make compare-helper BUDGET=10 CANDIDATE=helper
make compare-helper TEST=tests/test_split.py::test_split_fixed_oversample_unbalanced
make compare-helper TEST=tests/test_split.py::test_split_fixed_oversample_prefix FORMAT=json
make compare-helper TEST=tests/test_split.py::test_wrong_input
make compare-helper TEST=tests/test_split.py::test_split_ratio
```

At three picks, look for the first three new IDs. Raising the cutoff
to ten exposes all eight. A test outside the cutoff can still have an
operation proof. For the unbalanced input, observe that one possible
first class fails the comparison in both revisions. For prefix grouping,
inspect `test.helper.before.classes` and `test.helper.after.classes` in
JSON. The order displayed is only for comparison. Each side gives the
commit, tree, public binding sites, arguments, validation, loop and
guard. The [source walkthrough](GUARD.md) explains how counts were
established. `test.proof` gives the two call hops in each revision.
`test.witness` is the selected graph explanation, with its edge
locations under `test.edges`. A missing proof leaves any earlier
recommendation intact.

## Separate first acceptance from collection

```sh
make compare-helper CASE=batch_factory CANDIDATE=factory TEST=valideer/tests/test_validators.py::TestValidator.test_int
make compare-helper CASE=batch_factory TEST=valideer/tests/test_validators.py::TestValidator.test_condition FORMAT=json
make compare-helper CASE=batch_factory POOL=whole_head TEST=valideer/tests/test_validators.py::TestValidator.test_condition_partial
```

The [factory traces](FACTORY.md) under `test.factory` show each attempted
guard up to acceptance. Compare the constructor for a builtin class
with the constructor for a local predicate. The separate witness still
points to the companion module for both unchanged methods. A direct
edit appears only in the whole-head pool.

## Fresh and historical controls

```sh
make compare-helper CASE=helper_partial TEST=tests/test_examples.py::test_fix FORMAT=json
make compare-helper CASE=helper_poyo REFERENCE=shipped BUDGET=3
make compare-helper CASE=helper_readsql
make compare-helper CASE=helper_lexer POOL=whole_head
make compare-helper CASE=pkg_cucco TEST=tests/test_batch.py::TestConfig.test_watch
make compare-helper CASE=scope_persian REFERENCE=scope BUDGET=5
make compare-helper CASE=scope_image TEST=tests/test_types.py::TestFileType.test_guess_jxl
```

The draft operation judgment is separate from the computed proof.
See [the fresh case notes](FRESH.md) for missing edges. For earlier
experiments, `test.batch`, `test.public`, `test.registry` and
`test.formatter` carry forward the corresponding diagnostics.

`REFERENCE` accepts `shipped`, `async`, `policy`, `transfer`, `http`,
`scope`, `package` or `batch`. Select `helper`, `factory` or `combined`
as `CANDIDATE`. Choose `POOL=whole_head` or `POOL=unchanged`. The latter
removes direct edits before applying `BUDGET=1`, `3`, `5`, `10` or `all`.
Use `FORMAT=json` for every score component and exact IDs.

## Compare all cells

`make evaluate-exported-helper` reproduces [first-result.json](first-result.json)
under `reports/exported-helper-v1.json`. Its companion file expands
all orders and differences. For example, this prints every entrant and
remaining affected miss for Split Folders in the unchanged pool.

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path

matrix = json.loads(Path("reports/exported-helper-picks-v1.json").read_bytes())
for k in ("1", "3", "5", "10", "all"):
    cell = matrix["cases"]["batch_split"]["unchanged"][k]
    print(k, cell["comparisons"]["batch-combined"]["entered"])
    print(k, cell["scores"]["combined"]["missed_affected"])
PY
```

`displaced` lists former picks outside the current selection. `removed`
requires absence from the entire candidate order. `affected_lost` includes
any affected displacement even if a different affected ID takes its
place. See [the aggregate tables](METRICS.md) for denominators, saturated
budgets and unclassified or uncertain counts.

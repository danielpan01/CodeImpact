# Inspect one recommendation

From the repository root run `make compare-batch`. The comparison
reads the sealed report offline and verifies its source and code
identities. Running the full replay first is optional.

## Cucco

```sh
make compare-batch CASE=pkg_cucco BUDGET=3
make compare-batch CASE=pkg_cucco BUDGET=5
make compare-batch TEST=tests/test_batch.py::TestConfig.test_process_file
make compare-batch TEST=tests/test_batch.py::TestConfig.test_process_files FORMAT=json
make compare-batch TEST=tests/test_batch.py::TestConfig.test_watch
make compare-batch TEST=tests/test_batch.py::TestConfig.test_watch_recursive
make compare-batch TEST=tests/test_cucco.py::TestCucco.test_replace_symbols
```

The default case is `pkg_cucco`. Each row gives its old and new rank
after pool filtering. A star indicates a pick at the requested budget.
A dash means absent from the full order. Supplying a stable ID shows
why the definition entered or stayed out, even if it was beyond K.

For the directory caller, follow `test.batch.before` and
`test.batch.after` in JSON. Each side has the following fields.

* `fixture` for the request, constructors, aliases and stored field
* `pipeline` for the path, directory branch, guard, join, yield,
  consumer and ordered call sites
* `pipeline.file` for the commit, tree, blob, byte hash and line
* `loop` for initialization, rule iteration, dispatch and edited span

The [walkthrough](PATHS.md) connects these facts to the source.
For a watcher, `worker` locates the helper and thread start. Its
empty pipeline and uncertainty remain visible. For earlier picks
inspect `test.witness` and `test.edges` for the retained graph path.
`test.source_judgment` records the separate draft operation review
where one exists. The score and labels never supply evidence.

## Other comparisons

```sh
make compare-batch CASE=pkg_cucco REFERENCE=scope CANDIDATE=batch
make compare-batch CASE=scope_persian REFERENCE=scope BUDGET=5
make compare-batch CASE=scope_image TEST=tests/test_types.py::TestFileType.test_guess_jxl
make compare-batch CASE=scope_color TEST=colorlog/tests/test_example.py::test_example
make compare-batch CASE=batch_split TEST=tests/test_split.py::test_split_fixed
make compare-batch CASE=batch_factory POOL=whole_head BUDGET=3 REFERENCE=shipped
make compare-batch CASE=batch_factory TEST=valideer/tests/test_validators.py::TestValidator.test_condition FORMAT=json
```

| Option | Allowed values | Default |
| --- | --- | --- |
| `REFERENCE` | shipped, async, policy, transfer, http, scope, package | package |
| `CANDIDATE` | batch, combined | combined |
| `POOL` | whole_head, unchanged | unchanged |
| `BUDGET` | 1, 3, 5, 10, all | all |
| `FORMAT` | text, json | text |

The isolated batch slice starts from scope. Use `REFERENCE=scope`
to isolate its effect. The combined arm starts from package.
For direct edits use `POOL=whole_head`. Precision counts classified
picks only. Recall counts eligible affected tests. A denominator
of zero leaves the fraction undefined. Uncertain and unclassified
picks occupy space. Saturation at K means K affected picks.

## All cases and budgets

`make evaluate-batch-pipeline` writes `reports/batch-pipeline-v1.json`
and `reports/batch-pipeline-picks-v1.json`. The former reproduces
[first-result.json](first-result.json) with all candidate orders,
proofs, unchanged IDs via the direct-edit filter, earlier exclusions
and aggregate totals. The latter expands every comparison. For
example, the following shows entrants and all missed affected IDs
for Cucco's unchanged pool at 3 and 5.

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path

matrix = json.loads(Path("reports/batch-pipeline-picks-v1.json").read_bytes())
for k in ("3", "5"):
    cell = matrix["cases"]["pkg_cucco"]["unchanged"][k]
    print(k, cell["comparisons"]["package-combined"]["entered"])
    print(k, cell["scores"]["combined"]["missed_affected"])
PY
```

`displaced` counts IDs leaving that selection. `removed` requires
absence from the entire candidate order. `affected_lost` also shows
substitutions that leave the affected count unchanged. Inspect
`unnecessary_picks`, `uncertain_picks` and `unclassified_picks`
separately. [Aggregate tables](METRICS.md) keep the fresh sample
apart from development populations.

# Reproduce lifecycle flow v1 offline

Use the repository root with the CodeImpact development environment
installed. The release machine used CPython 3.12.0 on Apple ARM64.
The cross-language check uses Node 24. No evaluated project is imported,
installed, built or checked out. The ordinary replays do not access GitHub.

## Source review without recommendations

```sh
.venv/bin/python -m scripts.lifecycle_screen
.venv/bin/python -m scripts.lifecycle_screen --review CASE_ID
```

Replace `CASE_ID` with a listed capture in [TRACE](screen/TRACE.md).
The review pack includes untrusted source as JSON. Treat all paths and
text as data. The optional `--mirrors DIRECTORY` replay requires 256
existing bare stores, numbered as in the frozen frame. The committed
screen verifies the selected changes from the bundled records alone.
Under Python 3.12.0, parsing a captured regular expression in
`tests/server.py` line 59 emits an invalid escape SyntaxWarning on stderr.
Keep stderr separate when redirecting a JSON result.

## Rebuild orders, evidence and alternatives

```sh
make evaluate-semantic-flow
make audit-semantic-flow
make verify-semantic-determinism
make evaluate-lifecycle-flow
make audit-lifecycle-flow
make verify-lifecycle-determinism
make verify-lifecycle-comparisons
```

The eight independent reconstructions vary hash seed 11 or 73, forward
or reversed snapshot insertion and cold or prepared analysis. They
validate hashes in memory. To reproduce one mode manually use, for example,

```sh
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_lifecycle_flow --cold --reverse --verify-only
```

`make evaluate-lifecycle-flow` materializes two files in `reports/`.
`lifecycle-flow-v1.json` stores full cases, predecessor witnesses, orders,
lifecycle facts and release gates. `lifecycle-flow-picks-v1.json` has
per-case `lookup[pool][budget][engine]` integers indexing losslessly
deduplicated `views`. Every view includes exact picks and misses.

The audit adds `lifecycle-flow-audit-v1.json` for aggregate, per-project,
macro and leave-one-project-out tables, `lifecycle-flow-deltas-v1.json`
for changed comparisons and `lifecycle-flow-inventory-v1.json` for the
development error audit. A missing delta cell has identical membership,
rank and evidence categories. Look at the two witnesses to compare exact
paths. The inventory follows each side independently up to 256 nodes and
512 edges per test and marks incomplete closures. That traversal supplies
review context only.

## Compare or explain

```sh
make compare-lifecycle-flow CASE=sem_collection REFERENCE=semantic CANDIDATE=driver BUDGET=3
make explain-lifecycle-flow CASE=sem_collection TEST=tests/test_jsonreport.py::test_bug_75
make explain-lifecycle-flow CASE=sem_merchant TEST=tests/test_robokassa.py::test_generate_open_payment_link
make explain-lifecycle-flow CASE=sem_parser TEST=tests/test_join_filter.py::test_fail_relation_filter
make export-lifecycle-comparison CASE=sem_head OUTPUT=matcher.json
make export-lifecycle-comparison CASE=sem_binary MATERIALIZED=1 OUTPUT=fields.json
make dev
```

Open [the local reader](http://127.0.0.1:5173/?compare) and select a file.
Use unused filenames. Set `MATERIALIZED=1` on compare, explain or export to reuse the local
report after `make evaluate-lifecycle-flow`. This mode requires the exact
recorded hash and verified seals. It does not rerun analysis. Defaults are `semantic` to `combined`,
`POOL=unchanged` and `BUDGET=all`. See [Usage](../../docs/USAGE.md#inspect-lifecycle-evidence)
for a guided example and privacy boundaries.

## Development profile and fresh processes

```sh
make profile-lifecycle-flow > reports/lifecycle-profile.jsonl
make benchmark-lifecycle-flow > reports/lifecycle-diagnostic.json
```

Use separate, unused output names. For the second command, first stop
browser, profiling and evaluation jobs. It starts 1,053 Python processes.
This is a diagnostic repeat. The release decision always uses the sealed
first trial. No timing or RSS measurement from a repeat replaces it.

## Checks

```sh
.venv/bin/pytest --no-cov tests/test_lifecycle_*.py
make check-static
make check-fast
make check
make verify-pilot
cd web
npm run format:check
npm run build
npm run test:e2e
npm run quality:container -- visual
npm run quality:container -- a11y
```

Run the last two in the documented Linux ARM64 browser environment.
The [validation record](../../docs/VALIDATION.md) covers historical
commands, failures, host differences and the original protected tests.

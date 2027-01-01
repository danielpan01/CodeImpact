# Product transfer · Source and review record

[Decision and demo](../../docs/PRODUCT_TRANSFER.md) · [Original plan](PROTOCOL.md) ·
[Study freeze](freeze.json) · [First observations](first/) · [Receipt](receipt.json)

Each case contains two archived Python snapshots, Git object receipts,
runner files, discovery inventories and the upstream license text for each
side. The upstream authors retain their copyrights. Read these snapshots
as data only. The [review](review.json) names the project, its attribution,
both changed operations, a reaching test and a bypass, plus the judgments,
locations and assumptions for every discovered head definition.

## Selection

1. The [search receipts](metadata.json) contain 208 completed queries and
   1,527 returned pins after the initial metadata filters. Of these, 10
   failed the remaining format checks, 1,112 matched prior identities and
   42 repeated an identity in this search. The [ordered frame](frame.json)
   fixed the remaining 363 before source capture. Its SHA-256 is
   `9651afeb5a4d875a56ece979f7c132a88c7c46271ba492e15d35bf4161343cac`.
2. The prior set contains 203,234 keys. It extends the earlier Relay
   exclusions with that study’s own metadata and bounded histories.
   The filters compare GitHub ID, case-folded name and basename, and commit
   ID. The local replay uses the saved intersection and prior-set digest.
   A separate check in the Relay checkout rebuilt the prior set, including
   187,469 commit IDs, and checked 230 earlier operation pairs.
3. The [source ledger](search.json) covers nine batches of 40 repositories,
   with 10,366 first-parent pairs. 181 searches reached a root, 126 hit the
   history limit and 53 filled their lead quota. Of 430 mechanical leads,
   320 were excluded, 24 admitted and 86 skipped after a project or panel
   filled. The last admission was position 322. The remaining three frame
   entries were never fetched. No recorded history or nominated edit pair
   matched an earlier one.
4. One source reviewer drafted labels without seeing predictions. A direct
   edit counts as affected. An unchanged test can reach a modified operation
   even when its assertions would still pass. Each definition counts once
   across parameter rows. The labels assume isolated invocation with
   compatible dependencies. No upstream repository was checked out, run,
   imported or installed. The labels are pending human review.

| Group | Projects | Head tests | Direct edits | Affected unchanged | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 12 | 83 | 3 | 28 | 49 | 3 |
| Enriched | 12 | 68 | 4 | 26 | 36 | 2 |
| Combined | 24 | 151 | 7 | 54 | 85 | 5 |

**Independence limitation.** The related-project exclusion missed a pair.
The two Dephell packages have separate histories, tests and edits, but the
same account and identical syntax for the unchanged `cached_property`
module. It appears in `dephell_specifier/utils.py` and
`dephell_argparse/_cached_property.py`. The post-freeze
[family check](../../scripts/transfer_families.py) compares owners and the
syntax of nonempty Python modules across both revisions, ignoring paths.
It flags 018 and 204. Both remain in the primary analysis. A separate
sensitivity check omits both, leaving 11 projects per group. There is no
claim of 24 independent families. Shared ancestry, code under different
names, and earlier private searches can escape these checks.

## Inspect a pair

Project links point to the pinned head commit. The local record has the
complete base and head text. The first 12 rows form the general group.
The other 12 require a helper, dispatch or branch in the reviewed path.

| Record | Project | Head operation | Line | Head tests |
| --- | --- | --- | ---: | ---: |
| [018](transfer_018.json) | [dephell/dephell_specifier](https://github.com/dephell/dephell_specifier/commit/1c0124dac4ef7e79e0bd1cf6dd5f2f0a902eeb31) | `RangeSpecifier._parse` | 54 | 11 |
| [023](transfer_023.json) | [AnishWalawalkar/weekdays](https://github.com/AnishWalawalkar/weekdays/commit/907f75b01e5875ce23387645c5c5b5b20e54bcf8) | `date_range` | 33 | 10 |
| [030](transfer_030.json) | [ahmedsaeed1-eng/polish-studio-mcp](https://github.com/ahmedsaeed1-eng/polish-studio-mcp/commit/ea8d2a0b10fc28c039f22039d73404565eb49e3e) | `css` | 188 | 9 |
| [039](transfer_039.json) | [v-morello/iqrm](https://github.com/v-morello/iqrm/commit/609c3ce4378c7c0c905ff9abbc85a455c016bb57) | `iqrm_mask` | 101 | 4 |
| [040](transfer_040.json) | [binaryaffairs/a-la-mode](https://github.com/binaryaffairs/a-la-mode/commit/e378c7103cbd9fd3692f1adf377815989ffc65b8) | `Dag.task` | 24 | 4 |
| [048](transfer_048.json) | [bfontaine/flatkeys](https://github.com/bfontaine/flatkeys/commit/3e13a5eda91dfff7f8efdd071814051ba0cdfe99) | `flatkeys` | 13 | 8 |
| [064](transfer_064.json) | [PMEAL/pytrax](https://github.com/PMEAL/pytrax/commit/6f6416e31ee5aba3e87b0b173998364e64732e99) | `RandomWalk._add_linear_plot` | 331 | 9 |
| [078](transfer_078.json) | [nils-werner/zget](https://github.com/nils-werner/zget/commit/89a40634a79fa2d6502b4d75c5595786c9de3456) | `config` | 105 | 4 |
| [091](transfer_091.json) | [vinid/quica](https://github.com/vinid/quica/commit/892d6a8b05b2c8baab5422c2d6d5b64a05041ae9) | `Quica.get_results` | 29 | 2 |
| [094](transfer_094.json) | [crflynn/pbspark](https://github.com/crflynn/pbspark/commit/97b6e5c14401a381270c6bbb293e2428de373102) | `MessageConverter.get_spark_schema` | 252 | 8 |
| [125](transfer_125.json) | [skatromb/nested-value-extractor](https://github.com/skatromb/nested-value-extractor/commit/324f95ea4d000d70f2bc34b98639faf84cced7ee) | `extract_nested_value` | 34 | 11 |
| [131](transfer_131.json) | [bufferapp/kiner](https://github.com/bufferapp/kiner/commit/b1283cadcc093e90f8c6716001401c5c0d9d1df6) | `KinesisProducer.put_record` | 115 | 3 |
| [185](transfer_185.json) | [cadmiumkitty/rdfpandas](https://github.com/cadmiumkitty/rdfpandas/commit/c844c3e2c9316ac9c5cc70200107a8d8366e6e2c) | `_is_uri` | 324 | 10 |
| [189](transfer_189.json) | [orenovadia/pandas_explode](https://github.com/orenovadia/pandas_explode/commit/c96ee160f79a9b2d23172ad4fe08053bdeeed181) | `explode.explode_columns` | 59 | 4 |
| [204](transfer_204.json) | [dephell/dephell_argparse](https://github.com/dephell/dephell_argparse/commit/6425c899a8d982bdf85067427b6848db7c4ffcdb) | `Command.words` | 25 | 7 |
| [206](transfer_206.json) | [orangain/scrapy-s3pipeline](https://github.com/orangain/scrapy-s3pipeline/commit/e3c56d92c2f6be4acd2ff5c9b538a5de75d7f0bc) | `S3Pipeline.__init__` | 32 | 3 |
| [219](transfer_219.json) | [jbn/nbmerge](https://github.com/jbn/nbmerge/commit/03dcbecbc6c964c902784c6d8e8d1230cd6ed953) | `parse_plan` | 136 | 7 |
| [232](transfer_232.json) | [cyclecycle/spacy-pattern-builder](https://github.com/cyclecycle/spacy-pattern-builder/commit/d2b6f08e4d508b752d03829eb5ed885c88d72e98) | `yield_extended_trees` | 55 | 6 |
| [244](transfer_244.json) | [pimoroni/bh1745-python](https://github.com/pimoroni/bh1745-python/commit/f114b16709e818904c2fcc872919aa1f5d067c98) | `BH1745.setup` | 155 | 12 |
| [255](transfer_255.json) | [jeffsiver/fastapi-route-logger](https://github.com/jeffsiver/fastapi-route-logger/commit/e52b5344e19de3e31cd70aee277fc7bc2355bd9a) | `RouteLoggerMiddleware._generate_success_log` | 50 | 3 |
| [277](transfer_277.json) | [tanaymeh/nadl](https://github.com/tanaymeh/nadl/commit/fe1684059c0de47d40d0e6c9e615e89f40e267d7) | `HiddenOps.matmul` | 12 | 2 |
| [309](transfer_309.json) | [AndreScaffidi/NatPy](https://github.com/AndreScaffidi/NatPy/commit/94224c36f46fcd05eeffab36ebd85158dd17ca5a) | `ConversionDimensionality` | 12 | 2 |
| [320](transfer_320.json) | [aandergr/kspalculator](https://github.com/aandergr/kspalculator/commit/a3493f76dcb538ecc5ddf27178f2a4fff011c6b0) | `Design.__init__` | 41 | 5 |
| [322](transfer_322.json) | [netrack/keras-metrics](https://github.com/netrack/keras-metrics/commit/6ccc5f627d2b01f9bd32405d8c7de17272f026d6) | `sparse_categorical` | 21 | 7 |

## Recount and verify

Run from the CodeImpact root in the locked Python 3.12 environment.
The ordinary recount requires only this checkout. It verifies the frozen
inputs, recomputes the shipped order and product decisions from the saved
upstream observations, then checks the score digest. The family calculation
is a separate descriptive analysis added after the freeze. Python may
warn on stderr about legacy regular expression escapes in the archived
RDF module. The [demo](../../docs/PRODUCT_TRANSFER.md) filters these warnings.

```sh
.venv/bin/python -m scripts.evaluate_product_transfer
.venv/bin/python -m scripts.evaluate_product_transfer --json
.venv/bin/python -m scripts.transfer_families --sensitivity
```

In the JSON, inspect `groups.pooled.scores.unchanged.all.review` for the
final counts and `groups.pooled.projects` for individual contributions.
Replace `pooled` with `general` or `enriched`, `unchanged` with `whole`
or `edited`, and `all` with `1`, `3`, `5` or `10`. The `cases` object
contains ordered test IDs, depth stops, approved withdrawals and the
number of new join claims. No error record is an empty queue.

For a full cold verification, run the command below from the root of
this trusted CodeImpact checkout. It includes the frozen Relay engine.
The worker checks the input hashes before replaying each case. Use
only a trusted CodeImpact checkout for `--engine`.

```sh
.venv/bin/python -m scripts.evaluate_product_transfer verify --engine .
```

The [worker](../../scripts/transfer_worker.py) checks the pinned Relay
manifest and its 678 files. It receives only file maps and capture
evidence. The original run used seed 11. Verification uses seed 73 in
reverse project and file order. Only timing and peak measurements are
removed. Study creation reserves IDs exclusively. A lost reserved response
would remain an interruption. Never clear the journal or promote a replay
to first observation.

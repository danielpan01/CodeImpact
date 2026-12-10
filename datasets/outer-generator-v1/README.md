# Returning and advancing a generator on a fresh receiver

CodeImpact now resolves `sqlparse/__init__.py::parsestream → sqlparse/engine/filter_stack.py::FilterStack.run` at line 42 in both captured revisions. Three unchanged tests advance that generator. None gains a resolved path to the edited splitter. In a separately authored pair where the first yield itself changes, the advancing test takes the first slot.

## Evidence in the two captured revisions

The original capture contains all 35 supported Python sources in each revision. The public initializer binds `engine` at line 13. Its earlier import of `cli` imports the partially initialized package without replacing the engine or constructing a stack. The engine initializer imports grouping at line 8, explicitly imports `FilterStack` from `sqlparse.engine.filter_stack` at 9, and imports the splitter at 10. The defining module imports the lexer, grouping, splitter, and a filter class. Their captured initialization builds token names, regexes, and grouping functions. The reviewed initializers and test setup leave the class binding and method intact. The three tests take no fixtures and bind `StringIO` from `io` and `types` from the standard library. The replay validates the inputs against the preserved source and provenance. [Capture and reviewed source ranges](../sqlparse-generator-v1/README.md)

| Source in base and head | What the caller can establish |
| --- | --- |
| `sqlparse/__init__.py:40` | The zero-argument constructor produces a fresh ordinary `FilterStack`. Its initializer at `filter_stack.py:17–23` creates three empty lists, sets `_grouping=False`, and skips the conditional append under the default `strip_semicolon=False`. |
| `sqlparse/__init__.py:41` | On the same receiver, `enable_grouping` at `filter_stack.py:25–26` only sets `_grouping=True`. No instance store replaces `run`. |
| `sqlparse/__init__.py:42` | `stack.run(stream, encoding)` binds the ordinary method defined at `filter_stack.py:28–47`. It returns a generator. The graph records the call and its source range in each revision. |
| `tests/test_split.py:124–126` | `test_split_stream` obtains the generator at 124, checks its type at 125 and advances it with `list` at 126. The encoding and Unicode tests advance their own returned generators at lines 131 and 137. |

The implementation accepts an explicit re-export and checks the constructor, intervening setter, method, wrapper arguments and advancing test separately. The small package form admits passive source-defined initialization. The larger sqlparse form pins the reviewed surrounding syntax, with the same binding checks on the three separately inspected method bodies. An altered export, extra initializer, replacement receiver or method, shadowed consumer, or close before first advance cannot supply a resolved execution witness. A neighboring test cannot supply another test's missing revision.

## Real selections and budgets

Each scope gains exactly one typed graph edge. All earlier edges, selected IDs, ranks, scores, and recommendation evidence survive. The frozen review covers five unchanged definitions and, where present, the added test. Each scope has 267 unreviewed definitions. The counts below report their selection separately. Precision and recall at each budget use the reviewed labels only. Independent review remains pending.

| Scope | Selected / discovered | Selected unreviewed | `test_split_stream` rank | Score | First whole-head pick |
| --- | ---: | ---: | ---: | ---: | --- |
| Upstream change | 273/273 | 267 | 21 | 50 | `test_split_go` |
| Splitter only | 257/272 | 254 | 238 | 17 | `test_cli_main_empty` |
| Lexer only | 272/272 | 267 | 268 | 1 | `test_2d_array_index` |
| Companion test only | 24/273 | 20 | 21 | 50 | `test_split_go` |

The splitter-only whole-head ranking spends all ten slots on unreviewed tests. Its first three *reviewed unchanged* picks are the encoding, stream, and Unicode tests, all draft-affected. Those are different budget universes. Exact picks, misses, unreviewed picks, unused slots and subset metrics at K=1, 3, 5 and 10 match the archived tables in all four scopes. The successor records both budget universes and their typed witnesses. [Exact per-scope budgets](../sqlparse-generator-v1/BUDGETS.md) · [Successor receipt](successor.json)

The next missing edge is `FilterStack.run → StatementSplitter.process`. The graph records the constructor at line 34. The same line obtains a second generator, and the loop at 37 advances it. Resolving execution of the edited splitting condition would require proving that inner receiver and method binding and tracking advancement on the lexer stream in the same revision. The measured splitter-only recommendation still ends at the production module.

## Authored comparison

The source-authored pair edits only the first literal yield in `flow/engine/steps.py::Layers.rows`. The two tests, inputs and draft labels were fixed before the analyzer change. The predecessor gives each test a score-15 conservative path. The successor records `test_rows.py::test_consume → flow/__init__.py::read → flow/engine/steps.py::Layers.rows` in each revision, with calls at lines 8 and 6 and advancement at test line 9. The consumer scores 71. `test_rows.py::test_close` obtains the generator at 4 and closes it at 5, retaining its score-15 module witness. Both tests are reviewed. [Inputs and labels](authored.json) · [Original picks and evidence](authored-baseline.json)

| K | Predecessor picks | Successor picks | Missed affected tests, before → after | Unused | Classified precision, before → after | Recall, before → after |
| ---: | --- | --- | --- | ---: | --- | --- |
| 1 | close | consume | consume → none | 0 | 0/1 → 1/1 | 0/1 → 1/1 |
| 3 | close, consume | consume, close | none → none | 1 | 1/2 → 1/2 | 1/1 → 1/1 |
| 5 | close, consume | consume, close | none → none | 3 | 1/2 → 1/2 | 1/1 → 1/1 |
| 10 | close, consume | consume, close | none → none | 8 | 1/2 → 1/2 | 1/1 → 1/1 |

The original authored control in the sqlparse benchmark still gives both tests score 33. Run `make evaluate-sqlparse-generator` to reproduce that first measurement with its archived analyzer. Run `make evaluate-outer-generator` for the successor and the separate authored comparison. Both commands run offline.

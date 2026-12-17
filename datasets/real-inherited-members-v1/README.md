# Inherited-member transfer on Traitlets

**No ranking gain on the first qualifying change.** Both engines record the
construction of `MyApp` but miss the subsequent inherited read during instance
setup. Among unchanged tests the reader ranks 35th on an import path. An
unaffected sibling takes the first slot on a test-module fallback. The added
test leads the complete head. This single held-out observation measures
transfer from [Cacheout](../inherited-members-v1/README.md), which informed
the analyzer and remains regression data.

Run `make evaluate-real-inherited-members` offline. The gate checks
[the freeze](freeze.json), both Git trees, byte hashes, discovery, source
ranges and all typed witnesses in the two independently built reports.
It compares the result with [the first measurement](first-result.json)
and writes `reports/real-inherited-members-v1.json`. The receipt stores one
copy of the identical validated reports and references it from both engines.
Only the existing elapsed-time field is excluded from stable report hashes.

## Selection and source freeze

[Protocol](PROTOCOL.md) · [Ordered ledger and exclusions](search.json) ·
[Complete inputs](case.json) · [Drafts](labels.json) · [BSD-3-Clause](COPYING.md)

We used public bare Git objects as data without checking out, importing,
installing or executing Traitlets or the other candidates. The roster,
cutoff, limits and stopping rule preceded screening. Both engines remained
unrun on the candidates through the source and label freeze. The screen
checks top-level declarations and potential inheritance by name, then looks
for enumeration in both trees. This deliberately admits false leads,
including unrelated same-name classes. Manual source inspection determines
actual receiver identity, progress and sibling eligibility.

| Order | Repository | Pairs | Source decision |
| ---: | --- | ---: | --- |
| 1 | google/python-fire | 300 | Two leads concerned a unittest wrapper. CLI enumeration inspected other objects. |
| 2 | Aran-Fey/introspection | 101 | Exhausted history. The surviving inheritance lead lacked a supported enumeration. |
| 3 | testing-cabal/mock | 300 | Changed Python trees lacked two definitions under CodeImpact discovery. |
| 4 | GrahamDumpleton/wrapt | 300 | Python changes exceeded the 400-definition labeling limit. |
| 5 | ipython/traitlets | 216 | Nine leads excluded, then selected the logger-adapter change. |
| 6–9 | plumbum, invoke, cliff, cmd2 | 0 | Stopped at the first eligible pair. |

Of 1,217 pairs, 414 had no Python delta, 337 no qualifying member edit,
212 too few tests, 159 too many, 74 no surviving inheritor, eight no root
license and one no enumeration. The ledger records the remaining 12 leads
and 11 manual exclusions. For example, at Traitlets `dcdec78` the app
children shared the setup walk. Even sibling singletons encounter the
separately edited `_get_log_handler` declaration during enumeration.
We could not establish the required independent bypass.

The normal gate needs no Git repository or network. With the original
bare histories available as `python-fire.git`, `introspection.git`, `mock.git`,
`wrapt.git` and `traitlets.git` in one directory, repeat the first-parent
walk and structural screen as well. Use the recorded tips, including the
unfiltered repository history up to the cutoff. Manual exclusions remain
source judgments.

```sh
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_real_inherited_members --reverse --mirrors /path/to/bare-histories
```

| Traitlets revision | Complete supported Python files | UTF-8 bytes | Discovered |
| --- | ---: | ---: | ---: |
| [First parent e3b26fa31102cdba9ab23553de4f62bc97d352bb](https://github.com/ipython/traitlets/tree/e3b26fa31102cdba9ab23553de4f62bc97d352bb) | 34 | 413,958 | 281 |
| [Head 43f6761f43317c79c5d05a4bfdea0a014d086a36](https://github.com/ipython/traitlets/commit/43f6761f43317c79c5d05a4bfdea0a014d086a36) | 34 | 415,612 | 282 |

The capture includes both raw commit objects, recursive inventories, per-file
SHA-256, license, packaging and pytest metadata. No unparseable files or
out-of-policy test shapes were recorded. All 281 existing definitions have
identical source. The sole added definition is
`traitlets/config/tests/test_configurable.py::TestLogger.test_logger_adapter`
at head 670–680. The unchanged ranking filters out that definition from
the full-pair recommendations. The test-module edit remains present.

## What is actually read?

The source audit assumes ordinary imports, class construction and test
delivery. It makes no claim about runtime outcomes. Paths below are
relative to `traitlets/`. Ranges common to both revisions are listed once.

1. In [test_application.py](https://github.com/ipython/traitlets/blob/43f6761f43317c79c5d05a4bfdea0a014d086a36/traitlets/config/tests/test_application.py#L340-L360),
   `TestApplication.test_aliases` starts with `MyApp()` at 341. There is no
   custom test setup or conftest. The import at 33 binds `Application` and
   `MyApp` at 75 subclasses it without replacing allocation or lookup.
   `config/application.py` binds `SingletonConfigurable` at base 17 and
   head 18. The application class at 118/119 inherits it. In
   [base configurable.py](https://github.com/ipython/traitlets/blob/e3b26fa31102cdba9ab23553de4f62bc97d352bb/traitlets/config/configurable.py#L429-L448)
   and [head configurable.py](https://github.com/ipython/traitlets/blob/43f6761f43317c79c5d05a4bfdea0a014d086a36/traitlets/config/configurable.py#L432-L472)
   the chain continues through `SingletonConfigurable` (445/472),
   `LoggingConfigurable` (429/432) and `Configurable` (39/42) to
   `HasTraits`. Head adds `_get_log_handler` at 458–469, changes the log
   trait and adds validation. The base has no such helper anywhere in this
   chain. The old formatter at 199–203 accesses the handlers directly.
   The new formatter at 200–210 calls the helper at 202.
2. **Eager setup at class creation.** In the identical
   [traitlets.py](https://github.com/ipython/traitlets/blob/43f6761f43317c79c5d05a4bfdea0a014d086a36/traitlets/traitlets.py#L780-L828),
   the metaclasses at 780–828 call local `getmembers(cls)` at 818.
   At 219–236 this completes a sorted-name walk with `getattr` at 229
   before returning a list. Only then does 819 filter for descriptors.
   The metaclasses leave `type` lookup and directory order intact. Class
   accesses to trait and event descriptors return the descriptor itself
   (564–573, 979–982). Ordinary methods remain functions. There is no
   instance initializer or assertion in this eager loop. Base never lists
   the helper. Head reads it before discarding the ordinary function.
   For top-level `MyApp` this is shared collection work, insufficient alone
   for the reader label. In contrast, `TestSingletonConfigurable.test_instance`
   defines its own local child at base 315/head 316 during the test.
3. **The test-specific read.** `HasDescriptors.__new__` (1018–1031)
   allocates the child and calls `setup_instance` at 1030. `HasTraits`
   sets up fresh dictionaries and delegates at 1058–1066. The
   [instance walk](https://github.com/ipython/traitlets/blob/43f6761f43317c79c5d05a4bfdea0a014d086a36/traitlets/traitlets.py#L1033-L1053)
   uses `dir(cls)` at 1043 and reads each value at 1048 **before** its
   descriptor check. Neither builtin is rebound. No custom `__dir__` or
   `__getattribute__` intervenes. Unlike the eager walk, 1053 can run
   per-entry setup, so progress needs a separate check.
4. **Earlier iterations.** Standard class metadata, dunder methods,
   `_add_notifiers`, `_classes_inc_parents`, `_classes_with_config_traits`,
   `_create_loader`, `_defining_class` and `_find_my_config` do not produce
   a `BaseDescriptor`. The earlier `_config_changed` observer at application
   314–318/321–325 shadows the parent observer. Its class lookup yields
   `ObserveHandler`. At 991–992 its initializer registers the literal
   `config` name using 184–206, 1351–1353 and 1266–1277. This appends to
   the fresh notifier list without invoking the callback. Missing attributes
   are caught. There is no preceding assertion, break or return. In head
   the helper is therefore fetched at 1048 as a function and skipped by
   1052. In base there is no iteration for that key. No formatter invocation,
   second construction or later successful assertion is required.
5. **Bypass.** In `config/tests/test_configurable.py`,
   `TestConfigContainers.test_append_extend` at 498–503/499–504 constructs
   `Containers` at 502/503. This direct child of `Configurable` (457/458)
   is a sibling of `LoggingConfigurable`. The same setup walk excludes
   the logging branch. The recognized `lis` trait, its literal default and
   the normal container merge (head configurable.py:150–175) keep it out
   of logger and formatter handling. The package already imports application
   in `config/__init__.py`. The additional named import at head 11 and the
   new independent test do not rebind the child, its setup or the container.
   This control also shares its file with the local singleton reader.

## First measurement

The predecessor `ee4151d163e84115dabd828c34a3a9acea0e5de5` and merged
`bb306a79b796079a492a7f110712f0ece5a868fb` produced the same stable
report SHA-256, `9db583ef4de9e8a4e09cbdae8a57d00d105c7e4a758a6a1ea8d509ff00e5adc6`.
The frozen evidence includes the following sites.

| Test | Base → head sites | Ranking evidence | Unchanged / whole rank |
| --- | --- | --- | ---: |
| `TestApplication.test_aliases` | Both have `call` to `MyApp` at 341, 348, 355. No member edge. | Score 40, `module` at 340 then `import` at 33 to `config/application.py::<module>` in both | 35 / 36 |
| `TestConfigContainers.test_append_extend` | `call` to `Config` at 499 → 500, `Containers` at 502 → 503 | Score 50, `module` at 498 → 499 to the edited test module | 1 / 2 |
| `TestLogger.test_logger_adapter` | Head only | Score 90, direct edit | — / 1 |

The Cacheout rule requires a direct `inspect.getmembers` loop in a plain
test. Here a test method constructs a class. The first missing connection
is dispatch to inherited `HasDescriptors.__new__`, followed by setup on
that exact class. The graph has no changed-member edge in either revision.
A useful next experiment is a controlled constructor and setup walk with
a side-effecting earlier descriptor as a stop control. Keep class-creation
reads separate from per-test reads and test whether any new evidence can
actually outrank the competing module fallback.

| Scope | Selected | TP / FP / FN / TN | Uncertain selected | Classified precision | Draft recall |
| --- | ---: | --- | ---: | ---: | ---: |
| Unchanged | 124/281 | 40 / 76 / 0 / 157 | 8/8 | 40/116 | 40/40 |
| Whole head | 125/282 | 41 / 76 / 0 / 157 | 8/8 | 41/117 | 41/41 |

All 124 unchanged recommendations are conservative. The 76 unnecessary
picks comprise 27 configurable tests and 49 loader tests. The four uncertain
application tests depend on subprocess or singleton state. Four argument
loader tests omit a logger and can consult a cached logger or an existing
application (loader.py:499–503, log.py:10–27). All 282 labels are source
drafts. Independent review is pending. No uncertain test enters the top
ten. The [exact lists](first-result.json) include full IDs, reasons, scores,
revision sites and the complete missed set at every budget.

### Exact picks and misses

For both engines take the first K entries in the requested column. All are
in `traitlets/config/tests/test_configurable.py`. The methods with no class
prefix are on `TestConfigContainers`.

| Slot | Unchanged | Whole head |
| ---: | --- | --- |
| 1 | `test_append_extend` | `TestLogger.test_logger_adapter` |
| 2 | `test_config_default` | `test_append_extend` |
| 3 | `test_config_default_deprecated` | `test_config_default` |
| 4 | `test_dict_update` | `test_config_default_deprecated` |
| 5 | `test_extend` | `test_dict_update` |
| 6 | `test_extend_append` | `test_extend` |
| 7 | `test_insert` | `test_extend_append` |
| 8 | `test_insert_extend` | `test_insert` |
| 9 | `test_kwarg_config_priority` | `test_insert_extend` |
| 10 | `test_prepend` | `test_kwarg_config_priority` |

| K | Unchanged precision | Recall | Misses | Whole precision | Recall | Misses | Engine displacements |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0/1 | 0/40 | 40 | 1/1 | 1/41 | 40 | 0 |
| 3 | 2/3 | 2/40 | 38 | 2/3 | 2/41 | 39 | 0 |
| 5 | 2/5 | 2/40 | 38 | 3/5 | 3/41 | 38 | 0 |
| 10 | 2/10 | 2/40 | 38 | 3/10 | 3/41 | 38 | 0 |

The common 38 misses are the 33 draft-affected application tests plus
`TestLogger.test_warn_match`, both `TestLoggingConfigurable` tests and both
`TestSingletonConfigurable` tests. Both K=1 lists additionally miss
`test_config_default` and `test_config_default_deprecated`. The whole-head
K=3 list still misses the latter. There are zero substitutions between
engines. Including the added test pushes the unchanged Kth pick just
outside each budget.

# What the class fixture supplies

All six methods in `tests/test_batch.py::TestConfig` request the same
fixture in the [Cucco capture](../package-dispatch-v1/screen/pkg_cucco.json).
Only two make a synchronous processing call. Fixture construction by
itself supplies no evidence of a consumed input line.

## Construction in both revisions

All ranges are inclusive. A single range applies to both revisions.
In `tests/test_batch.py`, the import at 7 binds pytest. The class at 60
contains the direct fixture `TestConfig.batch` at 62–67. Its sole formal
is bound to the test instance. The six test methods each request `batch`
as the second formal. None reassign it.

| Requested by | Request line | What happens to the value |
| --- | ---: | --- |
| `test_files_generator` | 77 | Calls a module function at 78 and 82. The batch object is unused. |
| `test_lines_generator` | 86 | Calls a module function at 87 and 91. The batch object is unused. |
| `test_process_file` | 97 | Calls the bound file processor at 98. |
| `test_process_files` | 106 | Calls the directory processor at 107 and 112 with different recursion flags. |
| `test_watch` | 122 | Passes the object to a helper at 126. |
| `test_watch_recursive` | 135 | Passes the object to that helper at 142. |

The watcher helper at 38–57 sets a thread target at 39 and starts
the thread at 40. This leaves event delivery and callback order open.

| Class and import line in the test module | Fixture call | Provider and binding |
| --- | --- | --- |
| `Config`, 22 | 64 | `cucco/config.py::Config.__init__` at 34–50 receives `debug=True, verbose=True`. Line 43 assigns the logger. |
| `Cucco`, 23 | 65 | `cucco/cucco.py::Cucco.__init__` at 26–37 receives no supplied arguments. The default at 28 leads to a separate configuration at 30. |
| `Batch`, 18 | 67 | `cucco/batch.py::Batch.__init__` at 68–74 receives the fixture locals in order. Lines 70–72 copy `config` into `_config`, `cucco` into `_cucco` and `config.logger` into `_logger`. |

Consequently `self._cucco.normalize(line)` at `cucco/batch.py:94`
uses the instance constructed at fixture line 65. The batch flags at
64 do not supply the receiver's normalization defaults. A separate
proof must establish the test call, cleanup, enumeration, iteration,
and the receiver's first lookup. The evidence is conditional on
successful construction, standard pytest injection and ordinary
dependency behavior. The captures contain source and data, with no
runtime observations of logging or thread scheduling.

## Why Colorlog stays unchanged

**All 13 inherited draft false positives remain.** Applying the same
[resolver](../../scripts/batch_fixture.py) to the
[Colorlog sources](../module-scope-v1/screen/scope_color.json) produces
zero stored receiver proofs for those 13 IDs in either revision. Each
is a module-level test. The first structural difference is the lack of
a direct class fixture constructing a returned object. The source also
shows distinct obstacles to proving independence. Paths below start
under `colorlog/`. The [formatter study](../package-dispatch-v1/FORMATTER.md)
records the detailed argument routes and collection effects.

| Group | What the source establishes | First unresolved fact |
| --- | --- | --- |
| Nine defaults in `tests/test_colorlog.py` at 11–87 → 12–88 | The conftest fixture at 64–82 returns a nested **function**. Invocation chooses `ColoredFormatter` at 68 and constructs it at 70. | The edited test module also imports logging and registers two tests. Stable collection and setup are unproved. |
| Two TTY tests in that module at 104–119 → 128–143 | Both supply `TTYColoredFormatter`, an alias of `ColoredFormatter` at `formatter.py:239 → 251`. | In addition to collection, patches at 105 and 114 → 129 and 138 mutate a shared stream whose other observers are unknown. |
| `tests/test_example.py::test_example` | A local import at 3 precedes direct construction at 7 and handler registration at 10. | The package initializer also exports the edited class. Its import-time observers remain open. |
| `tests/test_wrappers.py::test_colorlog_basicConfig` | The call at 17 uses a wrapper. In `wrappers.py:56–69` it configures logging and installs a `ColoredFormatter`. | The existing root handler and the effects of package initialization are unknown. |

In `tests/conftest.py`, the autouse fixture at 31–34 and root reset at
37–40 do not establish the state of the named logger at 76. The handler
receives a formatter at 74 and is registered at 78. The callback at 80
ultimately calls logging methods through 47–51 and 22. This mutable
registry prevents inferring every active formatter from a constructor.

The affected `TestLevelFormatter.test_level_formatter` at 91–101 →
92–102 requests the conftest callable and passes `LevelFormatter`
explicitly at 93 → 94. This route still reaches the changed constructor.
The direct edits at head 104–111 and 113–125 remain direct. Missing
stored receiver evidence never withdraws a recommendation.

## Reproduce the check

Run `.venv/bin/python -m pytest -o addopts= -q tests/test_batch_fixture.py`.
The [tests](../../tests/test_batch_fixture.py) use the inherited order
and draft labels only to enumerate the Colorlog controls. The resolver
reads one snapshot and one stable ID. It shares the existing module
index, scope audit, fixture decorator and argument binding rules. It
accepts a bare class-member fixture, two direct local constructions
and a positional return with distinct field copies. Missing declarations,
conftest overrides, shadowing, unsupported signatures, reflective
mutation or competing stores prevent a route. The shared limits are
32 files, 150,000 characters and 20,000 syntax nodes per revision.

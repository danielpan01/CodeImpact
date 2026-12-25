# Following formatter construction through pytest

**All 13 draft false positives remain.** The unchanged affected setup
and both directly edited tests also remain selected. The formatter
analysis adds source locations for 14 prior conservative witnesses and
leaves their scores, graph edges and ordering intact. No upstream code ran.

This [historical pair](../module-scope-v1/screen/scope_color.json) is
development material. The [previous audit](../module-scope-v1/FRESH.md#why-colorlog-keeps-13-false-positives)
lists every unchanged negative by ID. Locations below are inclusive
base → head, with a single range for a shared location. Paths in the
discussion start under `colorlog/`.

## Why the unchanged test reaches the edit

`colorlog/tests/test_colorlog.py::TestLevelFormatter.test_level_formatter`
at 91–101 → 92–102 passes the class at 93 → 94, along with five
format strings. Both test module and conftest import the package.
The explicit re-export in `__init__.py:6–11` binds `LevelFormatter`
from `formatter.py:201–234 → 201–246`. The prior one-hop path ends
at the test module, just like the eleven other users of the same fixture.
The argument and the returned callable distinguish these routes.

1. `tests/conftest.py:31–34` registers the autouse environment cleanup.
   The requested fixture at 64–82 depends on `test_logger` at 43–61.
   Its dependencies include output capture and the reset at 37–40,
   which replaces the root handlers and sets the root level. The two
   fixtures return nested functions at 82 and 61. Returning either
   function leaves its body deferred.
2. The test invokes the returned function at 92–101 → 93–102.
   In conftest, 67 consumes the validator. Line 68 evaluates the
   default class binding, then pops the supplied class. Line 70
   instantiates the **supplied** class with the remaining arguments.
   The explicit class's constructor at `formatter.py:204–231 → 204–242`
   builds the per-level mapping at 229–231 → 235–237.
3. Head additionally assigns a default at 240–242. Python evaluates
   the constructor call at 241 before the mapping lookup returns,
   even when the mapping contains a default entry. This extra
   construction is relevant before the first log message is sent.
4. Conftest constructs the stream handler at 72, sets its formatter at
   74, looks up a named logger at 76 and adds the handler at 78.
   Line 80 calls the other returned function. Lines 47–51 supply
   debug, info, warning, error and critical bound methods to the helper
   at 20–28. Line 22 invokes the supplied method. Under normal logging
   delivery, record formatting uses `LevelFormatter.format` at
   233–234 → 244–246. Even the listed DEBUG level changes from a
   direct index to a lookup with the stored default. The source
   evidence does not certify delivery by an external logging runtime.

The added methods
`colorlog/tests/test_colorlog.py::TestLevelFormatter.test_unlisted_level_uses_default`
at head 104–111 and
`colorlog/tests/test_colorlog.py::TestLevelFormatter.test_explicit_default_key`
at 113–125 set a custom level and call the edited class directly.
Their original direct-edit evidence takes precedence. Neither passes
through the formatter diagnostic.

## Why a different receiver is insufficient

| Route and count | Source of the selected class | First independent fact still needed |
| --- | --- | --- |
| Default, 9 | `tests/test_colorlog.py` calls at 12, 17–19, 23, 27–32, 37–60, 64–67, 73–75, 79–81, 85–87 move down one line. No class keyword is supplied. Conftest 68–70 selects `ColoredFormatter` at `formatter.py:58–198`. | The shared test module also changes import and registration. Head imports logging at 3 and registers two new methods in the same class as the affected test. An argument trace cannot certify unchanged collection and all setup effects. |
| TTY alias, 2 | Calls at 106–110 → 130–134 and 115–119 → 139–143 pass `TTYColoredFormatter`. `formatter.py:239 → 251` aliases it directly to `ColoredFormatter`. The patches at 105 → 129 and 114 → 138 change the stream's terminal response. | The same collection question remains. The patches also act on the shared stream. The trace does not establish isolation of every existing handler or fixture. |
| Local import, 1 | `tests/test_example.py:3` imports the package. Lines 5–10 construct a handler, supply `ColoredFormatter` at 7 and register the handler. | Package initialization runs before this binding can be used. The initializer re-exports the edited class too. The constructor docstring changes at definition time and the provider loads `escape_codes.py:11–17`, including optional external initialization. The module observer set is open. |
| Wrapper, 1 | `tests/test_wrappers.py:5,16–18` calls `basicConfig` through `__init__.py:12–32`. In `wrappers.py` the nested helper at 58–70 is called at 74 or 78. Its `setFormatter` receives a new `ColoredFormatter` at 61–69. | The import route remains open. Separately, configuring logging at 56 and reading the first root handler at 59 depend on external state. A single constructor choice cannot rule out every active handler. |

All four routes have an independent package path through the conftest
import at 9. The named-logger lookup at 76 uses stack data. Clearing root
handlers does not establish that a reused named logger has no other
handlers. These are limits on a proof of independence. They do not
establish that these tests execute the edited methods.

## Reproduction and boundaries

[The analysis](../../scripts/package_formatter.py) reads syntax in each
revision separately. It follows explicit imports, direct re-exports and
a single prior class alias. It records registration, arguments,
construction, handler installation and callback sites. Receiver IDs come
from the declarations. The analysis never consults repository identity or
draft labels. It requires a changed constructor and format method on one
class and an existing fallback in a directory with a captured conftest.
Missing bindings, expanded arguments or an unsupported fixture body
leave that side unresolved. Limits are 32 files, 150,000 source characters
and 20,000 syntax nodes per revision, with 48 candidate definitions.
These diagnostics alone authorize no exclusion or ranking change.

Run `.venv/bin/python -m pytest -o addopts= -q tests/test_package_formatter.py`.
The [focused tests](../../tests/test_package_formatter.py) cover reordered files,
renamed packages and declarations, one-sided alias changes, unknown
arguments, altered fixture returns, local shadowing and work limits.

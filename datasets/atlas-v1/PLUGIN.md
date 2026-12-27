# One explicitly enabled pytest plugin

This offline study distinguishes a declared plugin, a running plugin, a fixture request,
a returned object and an invoked object. An explicit runner can justify **14 conditional
recoveries in one development project**. The ordinary runner gains none of these paths.
These are draft source judgments. They do not establish how the repository's author ran
pytest or whether any assertion failed.

## Runner contract

[pytest-explicit-v1](plugin/pytest-explicit-v1.json) records the assumptions, exact
upstream commit and file URLs, byte counts, SHA-256 identities, reviewed line ranges and
license metadata for the framework and runtime. Source was inspected as inert text.
The analyzer checks the manifest digest
`ff7fd198335eb09656a200bd710a5bfcfda0aa152a8aef86305511f05961fdb0`
offline. The manifest also reserves names derived from the pinned standard library and
pytest built-ins to rule out shadowed imports. It authenticates the described scenario,
not an installed interpreter or a test run.

The reviewed environment is a single POSIX node, CPython 3.11.9, pytest 7.4.4 and
pytest-asyncio 0.23.8 in strict mode with a fresh default loop. These are fixed choices,
not a floating range. The target metadata allows Python 3.6 or later. The
[async driver metadata](https://github.com/pytest-dev/pytest-asyncio/blob/4be86a5174f864f6098872fc9fdf0a557a1b50f8/setup.cfg#L38-L56)
requires Python 3.8 or later and pytest from 7.0 up to but excluding 9.
The [pytest configuration source](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/config/__init__.py#L686-L793)
and [asyncio driver](https://github.com/pytest-dev/pytest-asyncio/blob/4be86a5174f864f6098872fc9fdf0a557a1b50f8/pytest_asyncio/plugin.py)
define the supported import and execution routes. See also the [pytest plugin guide](https://docs.pytest.org/en/7.4.x/how-to/writing_plugins.html)
and [strict mode documentation](https://pytest-asyncio.readthedocs.io/en/v0.23.8/concepts.html).

The scenario specifies `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `-p pytest_asyncio.plugin`,
`-o addopts=` and one selected node. No external startup hooks, other environment
options or matching external entry points are allowed. The package roots are assumed
importable. The local plugin must either be named by a single literal root
`pytest_plugins` declaration or explicitly selected with `-p` and corroborated by a
unique, matching package and pytest11 module in setup.cfg. In the latter scenario the
entry-point metadata establishes **which module** to request. It cannot establish that
a user requested it. Alternative runner conditions are outside this proof.

The [development capture](../safe-runner-v1/screen/safe_encode.json) contains a pytest.ini
coverage profile which the ordinary analysis cannot accept. In this explicit scenario
the coverage profile is replaced before parsing. The exact shape of that profile is
checked to prevent unrelated settings being silently accepted. No coverage flags are
enabled globally. Duplicate registrations, unexpected hooks, unknown options, ambiguous
providers, competing fixtures, shadowed imports, unverified decorators and configuration
or receipt drift block a positive proof.

## What the analyzer establishes

* [Program](../../scripts/atlas_plugin_scope.py) checks each revision's supported source
  inventory and captured runner configuration, using the existing Safe Runner receipt
  checks. The prefilter only identifies possible obligations. Each import, eager
  header, wildcard export and option registration must be established separately.
* [Fixture delivery](../../scripts/atlas_plugin.py) reuses the bounded Safe Runner
  fixture graph for literal plugin declarations. It distinguishes a requested
  function-scoped fixture, its setup or first yield, the returned function, closure or
  bound method and actual invocation. Only dependencies and provably inert independent
  setup may commute. This general route does not infer asynchronous delivery.
* [Context delivery](../../scripts/atlas_plugin_context.py) checks two session-level
  store-true options and their false defaults, a function-scoped provider, a local
  partial binding a fresh temporary directory and a context-manager generator. Only
  the first target is considered. A class patch requires explicit invocation after
  yield. A recognized built-in can allocate before the first patch. Neither route
  assumes successful teardown or a second iteration.
* [Factory and receiver](../../scripts/atlas_plugin_proxy.py) uses a bounded structural
  grammar with role unification across ASTs. It checks import identities, actual and
  default arguments, eager versus deferred construction, receiver identity, field
  collisions including private-name mangling and a request made through that field.
  This deliberately narrow proxy grammar handles a counter-backed cache with a
  primitive request tuple, an empty keyword mapping and a direct change to the
  compression timestamp. It does not model arbitrary serializers, cache state,
  descriptors, filesystem data or proxy protocols. The analyzer never serializes
  upstream objects.
* Each proof has at most 32 transitions per revision. The lifecycle limits on file,
  character and node counts apply. There are at most four visible conftests, ten
  import levels, 32 wildcard exports per list, eight passive test-prefix statements
  and eight initial positional values. A missing fact preserves the previous decision.
  The verifier relocates the AST sites and independently checks receiver storage,
  call nesting, fixture order, terminal identity and startup inputs before replaying
  the low-level rules on fresh syntax. The only cross-request grammar cache holds
  static analyzer-authored fragments.

## Development trace

The [change](https://github.com/pohmelie/pytest-automock/commit/ce9a4aa574191b7e66d631ae0e0a2d51601e583e)
adds `mtime=0` to the [compression call](https://docs.python.org/3.11/library/gzip.html#gzip.compress).
Each positive reaches `pytest_automock/mock.py::default_encode` with UTF-8
coordinates `[28,11,28,41]` before and `[28,11,28,50]` after. All table rows
use the same test lines in both revisions. The driver explicitly selects
`pytest_automock.plugin` in both.

| Stable ID | First reached call or blocker | Outcome under this driver |
| --- | --- | --- |
| `tests/test_automock.py::test_simple` | 56, marked async | Deferred class invoked |
| `tests/test_automock.py::test_multiple_instance` | 75 then 76 | Saved partial invoked |
| `tests/test_automock.py::test_out_of_sequence` | 95 | Deferred class invoked |
| `tests/test_automock.py::test_function_mock` | 111, marked async | Eager function proxy |
| `tests/test_automock.py::test_exception` | 134, marked async | Deferred class invoked |
| `tests/test_automock.py::test_lock` | 171 | Request precedes lock check |
| `tests/test_automock.py::test_missed_key` | 176 | Request precedes lookup |
| `tests/test_automock.py::test_broken_memory` | 187 | First proxy request |
| `tests/test_automock.py::test_bad_attribute` | 199 | First proxy request |
| `tests/test_automock.py::test_debug` | 216 | First proxy request |
| `tests/test_plugin.py::test_automock_sync` | 16 then 17 | Patched class invoked |
| `tests/test_plugin.py::test_remove` | 41 then 42 | First patched class invoked |
| `tests/test_plugin.py::test_target_variants` | 52 | Built-in proxy during entry |
| `tests/test_plugin.py::test_defaults` | 66 | Built-in proxy during entry |
| `tests/test_plugin.py::test_names_collision` | 36, repeated class key | No new recommendation |

Ten paths use the package wildcard and literal export list, followed by
`mock.py` lines 79–89. The last four positive paths first traverse
`tests/conftest.py` lines 6–8 and `plugin.py` lines 12–80. A new temporary
directory and ordinary file metadata are explicit prerequisites. A duplicate
class key reaches the rejection at lines 56–57 after creating a deferred
partial. It never establishes a proxy allocation or the yield at line 74.
The rule does not turn that observation into a new exclusion.

The common constructor stores the encoder at line 109, builds the initial request
at line 114 and calls the stored encoder at line 124. Cache lookup and lock
handling at lines 115 onward cannot prevent this request. This evidence stops at
the edited operation. It makes no assertion about later exceptions, response
encoding, callback execution, post-yield activity or any external effect.

Run `.venv/bin/python -m pytest -o addopts= tests/test_atlas_plugin.py` from
the repository root. The tests include differently named authored fixtures and a
separate transport example, renamed packages, reversed input order, negative
mutations on one side and corrupted certificates.

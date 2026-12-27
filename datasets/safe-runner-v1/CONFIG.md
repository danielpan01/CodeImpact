# What pytest configuration establishes

The [eligibility check](../../scripts/safeconfig_policy.py) answers one question.
Under a named direct pytest invocation, can ordinary recursive discovery reach
this **file path** on both revisions? An eligible path does not establish that
pytest selected a method, delivered a fixture, passed setup or entered an edited
operation. The check grants no recommendation and authorizes no exclusion.

The [pinned source record](pytest/config-contract-v1.json) covers pytest 7.4.4
at `33f694f4b30c5c502f21f81cb8ab907b12ad2f65` and iniconfig 2.1.0 at
`34793a6417e35e511d0c17ffdd8a02ade0f9568e`. It records the commit URL, full
byte length, SHA-256 and inspected lines for each source plus both MIT license
pins. Sources were read as text. The offline check authenticates this record
against SHA-256 `aa831c6fd63375bb299f08ac98ca8f5491f5deac750f7c95612baf0f63fd67dc`.
It neither downloads nor imports the reviewed framework. These versions
describe a conditional scenario. The projects' installed versions are unknown.

## Invocation and scope

Assume CPython 3.12.0 on POSIX, direct `pytest` from the repository root,
normal built-ins and terminal, and no startup customization, external plugins,
environment or command-line overrides, import shadows, parent configuration or
out-of-tree conftests. No tox commands, CI scripts or project setup run. Input
overrides fail closed. Ambient settings of the machine replaying the study
are irrelevant to this scenario.

* [Discovery](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/config/findpaths.py#L37-L117)
  tries `pytest.ini`, `.pytest.ini`, `pyproject.toml`, `tox.ini`, then `setup.cfg`
  at a search level. The first active file wins. Only `pytest.ini` is active
  even without a `[pytest]` section. A `.cfg` requires `[tool:pytest]`. The
  obsolete plain section can be an error. This model declines competing active
  files, nested configs and pytest TOML settings, even when real pytest might
  resolve them. It accepts inert Black settings in TOML.
* [INI parsing](https://github.com/pytest-dev/iniconfig/blob/34793a6417e35e511d0c17ffdd8a02ade0f9568e/src/iniconfig/_parse.py#L17-L82)
  treats indented non-comment lines as continuations. The subset requires
  ASCII, LF or CRLF, ordinary headers, unique keys and sections, and `=`
  assignments. Active values use unquoted, unescaped tokens. Each accepted
  value retains its inclusive line span. Other syntax or options stop the proof.
* [Option loading](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/config/__init__.py#L1282-L1307)
  prepends environment options to the command line, then configuration options
  to that sequence. The only accepted `addopts` vectors are `--tb native -r sfxX`
  and `--verbose`. These select [terminal reporting](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/terminal.py#L137-L216).
  Options changing activation, import mode, file patterns, plugin loading or
  test selection stay unsupported.
* `log_cli = True` and `log_cli_level = DEBUG` select
  [live logging](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/logging.py#L728-L771).
  The [handler](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/logging.py#L335-L358)
  can lower the root logger threshold. Treat logging effects on application
  behavior as a separate obligation. No harmlessness claim follows.
* Explicit `norecursedirs` replaces the defaults. Check each ancestor of
  a [default-discovery Python filename](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/python.py#L207-L224).
  [Ignore checks](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/main.py#L378-L410)
  use [basename matching](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/pathlib.py#L420-L453)
  for separator-free patterns. Accept at most 16 literal components of 1–64
  ASCII letters, digits, dots, underscores or hyphens with one optional trailing
  star. Reject `__pycache__` and possible virtual environments.
* For verified captures, compare all Python and supported config blobs to each
  revision's full tree and reject missing data, links and truncation. A hidden
  `.pytest.ini` can appear in a Git tree even when an older capture omitted its
  text. The upstream receipt verifier remains responsible for authenticating
  the commit and tree. Authored examples can supply a complete inventory
  directly. No conftest, runner hooks, dynamic plugin bindings, visible runner
  mutation or test-module wildcard imports enter this narrow model.
* Test modules and their package initializers receive an additional veto for
  visible interference. Check eager module and class bodies, function defaults,
  decorators and recognized setup bodies for raises, explicit aborts and
  attribute or subscript writes. Allow receiver-rooted setup fields pending
  the downstream proof. An exception inside an ordinary test body does not
  itself stop collection. This screen cannot rule out arbitrary side effects
  hidden in calls. Bounds per side are 16 review records, 16 KiB per config,
  32 Python files, 150,000 source characters and 30,000 AST nodes.

## The 23 previous stops

All [23 original IDs](../lifecycle-flow-v1/CHANGES.md#L270-L292) pass **path
eligibility** on both revisions. Each file is directly under `tests/`. No
additional test path components or directory enumeration orders are assumed.

| Capture | Paths and settings | What must still be proved |
| --- | --- | --- |
| [life_fields](../lifecycle-flow-v1/screen/life_fields.json) · 17 | `tests/test_serializers.py`. Base `setup.cfg` contains no pytest section. Head `setup.cfg` lines 4–7 select traceback style and summary characters. Black and tox settings are inactive for direct pytest. Both sides use the default directory list. | The class at 65 inherits external Django `SimpleTestCase`. Sixteen local serializers specify `fields = "__all__"` and one uses `exclude` (102). Validation depends on the external DRF serializer and inherited field construction. |
| [life_collector](../lifecycle-flow-v1/screen/life_collector.json) · 3 | `tests/test_collectors.py`. Both `pytest.ini` files set `.git .tox tmp*` at line 2. None matches `tests`. The tox `[testenv]` setting for `PYTHONPATH` applies to a different launcher. | The constructor-only methods at 12, 16 and 20 share `TestElasticSearchCollector.setUp` (8–10). The independent setup proof must enter line 10 after the patch helper at 9. No HTTP parse is needed for this edit. |
| [life_feed](../lifecycle-flow-v1/screen/life_feed.json) · 3 | `tests/test_download.py`. Both `setup.cfg` files select verbose reporting and live DEBUG logging at lines 5–7. Default recursion permits `tests`. | `TestDownload.setUpClass` at 9–12 requests results through a compatibility wildcard. A complete path needs class setup, binding, generator consumption and client initialization. A successful external response cannot be assumed. |

For **fields**, `tests/test_serializers.py` 66–74 is a representative local
subclass and call to `is_valid`. In `rest_dataclasses/serializers.py` 21–37,
initialization delegates to DRF. If its machinery reaches `get_fields` (46),
line 56 requests names. Lines 99–100 normalize the all-fields marker, line 122
requests defaults and line 146 changes a comprehension to a list conversion.
Explicit-field paths can return earlier. Class construction alone cannot
establish this call chain.

For **collector**, [pytest's unittest adapter](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/unittest.py#L44-L119)
checks the subclass, uses `TestLoader`, considers skip and discovery controls
and injects setup fixtures. [Item setup](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/unittest.py#L197-L204)
constructs the case and fills fixtures. [The call phase](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/runner.py#L119-L140)
requires successful pytest setup. [The adapter](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/unittest.py#L304-L335)
then invokes the unittest case. In `tests/__init__.py` 11–19 the helper creates
a mock, registers cleanup and starts the patch. Its misspelled `kwards` branch
requires a `return_value` keyword absent in the call at line 9. The edited
argument at 10 changes text to bytes. Reaching that argument makes no claim
about `elasticmetrics/http.py` 100.

For **feed**, the local compatibility import in `arxiv/arxiv.py` 8 forwards
from `.__init__`. In `arxiv/__init__.py`, `Search.results` (513–525) delegates
to a new client. `Client.results` returns an `islice` at 607. Consuming it would
enter `_results`, then `_parse_feed` at 611 and `__try_parse_feed` at 658.
The first request would evaluate the changed user agent at 692 before any
successful response. Reaching the separate edited PDF-link predicate at 260
requires a parsed entry and links through 625, 113 and 109. Neither the
configuration nor the eventual assertion proves those prerequisites.

Run `.venv/bin/python -m pytest --no-cov tests/test_safeconfig_policy.py` from
the repository root. The checks use authored snapshots and pinned data only.

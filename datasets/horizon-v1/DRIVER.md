# Conditional pytest activation

The Horizon driver adds 16 conditional recommendations on three independent
development projects. The shared mechanism is activation of a declared plugin
under a named scenario, followed by a checked path from an ordinary test or its
first generated run. **There are zero unconditional additions from this slice.**
The three operation grammars below each have support from one project.
They do not establish transfer of each terminal grammar. Every label here is
an existing Atlas draft source judgment. No target ran.

## Scope and provenance

The [scenario manifest](driver/contract-v1.json) binds this study to the
existing source and license receipts for pytest 7.4.4, pluggy 1.3.0 and
CPython 3.11.9. Supplementary source checks covered [dedent](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/_code/source.py#L142-L143),
[file creation](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/pytester.py#L766-L804),
[fixture population](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/fixtures.py#L561-L566)
and [marker lookup](https://github.com/pytest-dev/pytest/blob/33f694f4b30c5c502f21f81cb8ab907b12ad2f65/src/_pytest/nodes.py#L387-L403).
The manifest authenticates the reviewed assumptions and source identities.
It cannot attest a user's local environment.

* `pytest-installed-v1` assumes that exactly the verified pytest11 entry was
  installed and autoloaded from the matching revision. It checks a static
  entry in pyproject.toml or the AST of a supported setup.py declaration.
  Ordinary outer and nested sessions have the same installed provider.
  Empty environment defaults, compatible external imports, fresh temporary
  paths and no additional plugins, flags or collection interference are required.
* `pytest-nested-v1` uses explicit selection with autoload disabled. A sole
  literal conftest declaration selects the plugin directly, or pytester is
  registered and a generated conftest or explicit `-p` selects the plugin.
  The latter mode is also tested on authored examples. It supplies no
  independent evidence of installation.

Both modes require a complete source inventory. When Git receipts are supplied,
the checker verifies raw commit, parent, tree, ordinary files, source and
supplemental blobs on each side. A declaration from installed metadata always
requires those receipts. Authored snapshots without receipts can only take
the explicit route without supplemental files. No network or filesystem
operation in an example is performed.

[Scope facts](../../scripts/horizon_driver_scope.py) audit module startup,
binding conflicts, metadata and declarations. The [launcher](../../scripts/horizon_driver_runner.py)
tracks visible ancestor conftests, testdir or pytester injection, literal
file declarations, invocation and activation. Generated source uses AST
parsing under Python 3.11 syntax. The generated name, content digest and
fixture use are attached to the parent test. A synthetic location never
becomes an additional counted test. [Option and hook checks](../../scripts/horizon_driver_hooks.py)
distinguish option registration from configuration, then collection from a
specific request. [Fixture delivery](../../scripts/horizon_driver_delivery.py)
checks the provider body and the use of a yielded receiver where needed.
A cleanup boundary is recorded without claiming that teardown ran.

The [certificate reader](../../scripts/horizon_driver_check.py) starts at the
claimed operation in fresh revision contexts. It traces each requested fixture
back to the visible name or mark, checks generated ownership, launch and
selection, checks the matching registry slot or constructor, and enforces
exact step order and attachment. It shares the grammar for imports, options,
argument flow, setup and terminal syntax. It does not call the proof
producer. Shared grammar mistakes remain possible. Mutations of source,
receipts, transitions, names and scenario are regression tested.

## Reach and controls

All 16 identified parents use `pytest-installed-v1`. The six generated Copie
parents, four Freezer parents and three Testconfig parents additionally depend
on a synchronous pytester run. The other three Copie parents use a direct
fixture request.

| Development source | Parent test module | Recovered definitions |
| --- | --- | --- |
| [Copie](../atlas-v1/screen/atlas_template.json) | `demo_template/tests/test_custom_template_fixture.py` | `test_copie_custom_project` |
| Copie | `demo_template/tests/test_template.py` | `test_template`, `test_template_with_extra_answers` |
| Copie | `tests/test_copie.py` | `test_copie_copy`, `test_copie_copy_with_extra`, `test_copie_fixture_keeps_directories`, `test_copie_fixture_removes_directories`, `test_copie_result_context`, `test_copie_with_template_kwarg` |
| [Freezer](../atlas-v1/screen/atlas_freezer.json) | `tests/test_plugin.py` | `test_freezer_move_to_method`, `test_frozen_by_default_with_fixture`, `test_mark_decorator`, `test_tick_method` |
| [Testconfig](../atlas-v1/screen/atlas_loaders.json) | `tests/test_testconfig.py` | `test_tc_file_from_json`, `test_tc_file_from_python`, `test_tc_file_from_yaml` |

**Copie.** `pytest_copie/plugin.py::Copie.copy` reaches the call at lines 83–89
and 83–90. Option defaults and overrides feed a yielded dataclass, then
the explicit method call can override its directory. A bounded [file model](../../scripts/horizon_driver_files.py)
tracks literal mappings, the final overwrite, and the single eligible YAML file.
The direct demo path checks the entire pinned tree for competing files. No
directory order is assumed. A present `_subdirectory` passes the guard. The
incomplete input in `test_copie_copy_without_subdirectory` fails that guard.
`test_copie_fixture` only checks the attribute. `test_config` requests a
different fixture and `test_cookies_group` only requests help. No template
execution, output, globals update or later cleanup outcome is claimed.

**Freezer.** `pytest_freezer.py::freezer` reaches the expression at line 18
and line 15 before yielding. Three parents generate explicit requests.
The fourth generates the matching marker, and the examined collection
hook inserts its fixture into the list used at setup. The unmarked
`test_not_frozen_with_no_fixture` requests nothing. No assertion about a clock,
sleep, or successful context cleanup follows.

**Testconfig.** In the outer configuration, the default format is INI and the
only file value is None. The generated request supplies a single verified
temporary filename and the selected format. The configuration hook indexes
the corresponding function after checking registry membership. In
`pytest_testconfig.py`, the JSON opening call is at lines 117 and 119.
The Python and YAML edits introduce a context manager. Evidence covers
entry to the expression containing the open at line 109 and to the new
statement at lines 110–111 for Python, and line 79 and lines 79–81 for
YAML. The later statements within a context manager are outside the proof.
The parser never interprets a generated configuration, including the Python
payload. The default `test_tc_file_from_ini` selects the unchanged loader.
`test_tc_override`, `test_tc_exact_override` and `test_help_message` have no
selected file. These forms get no positive certificate.

All nine controls above retain prior decisions. A failed prerequisite never
authorizes an exclusion. The shared limits are 32 files, 150,000 characters,
30,000 nodes per revision and 32 events per side. A launch admits one
temporary data declaration, one test file and one conftest, each up to
8,192 ASCII characters. Generated Python is limited to 1,024 nodes per
file, at most four generated test definitions and one first-test witness.
Temporary basenames have 1–64 ASCII letters, digits, underscores or hyphens. Plugin paths have at most eight components. There are at most ten runner arguments, four ancestor conftests and eight
fixture requests in a chain. Unknown calls, ambiguous roots, dynamic paths,
unsupported options, multiple viable YAML witnesses or changed activation
on only one side provide no proof.

From the repository root run
`.venv/bin/python -m pytest -o addopts= tests/test_horizon_driver.py -q`.
The focused suite passed 96 tests, including exact parent IDs, controls,
generated aliases, late generator bodies, registry selection, input tampering
and corrupt certificates. Use the full Horizon evaluation for paired
changes and protected budgets. These development tests establish no fresh gain.

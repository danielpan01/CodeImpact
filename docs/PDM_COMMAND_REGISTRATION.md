# PDM command registration during fixture setup

**Decision.** Keep the existing recommendations. Both revisions contain an `add.Command` whose first registration method, given the captured class, is the edited `BaseCommand.register_to`. Neither snapshot establishes that the fixture's running importer yields that class. There are **zero proved CLI recoveries**. The six marked getter misses are a separate endpoint. The audit used source text, Git tree entries and the frozen draft labels. Independent review is pending.

The CodeImpact reference is `a947ebc814e9b76c3b4584e1d4c8e9ad90da0bc7`. Source ranges below apply to **both** PDM revisions unless separate ranges are given. The offline snapshot contains the base `a475abe732f7a2af6d42a4687dfaf3bb1d2332a1` and head `2de4a41450101669d3a7dfece38bb450f8c12f50`. [Snapshot and Git trees](../datasets/fixture-getter-validation/snapshot.json) · [Base source](https://github.com/pdm-project/pdm/tree/a475abe732f7a2af6d42a4687dfaf3bb1d2332a1) · [Head source](https://github.com/pdm-project/pdm/tree/2de4a41450101669d3a7dfece38bb450f8c12f50)

## From the unchanged tests to Core

1. Both test modules import the command package **during collection**. `tests/cli/test_venv.py:9–10` imports `venv.backends` and `venv.utils`. `tests/test_project.py:9` imports `get_venv_python` from `venv.utils`. The Git trees identify eight regular files under `src/pdm/cli/commands/venv/`: `__init__.py`, `activate.py`, `backends.py`, `create.py`, `list.py`, `purge.py`, `remove.py` and `utils.py`. The snapshot's directory exclusion omits all eight bodies. In particular, importing either submodule initializes the uncaptured package. Its effects on the command namespace, import cache or registry cannot be audited. This boundary precedes even the first requested fixture.
2. `tests/conftest.py:9–22` imports pytest and unearth, updates two environment variables and registers `pdm.pytest`. In `tests/cli/test_venv.py:108–125,128–136,206–215` and `tests/test_project.py:188–198,201–210,213–223`, the six existing marks request `venv_backends`. All six also request `project` and `invoke`. The literal plugin fixture at `src/pdm/pytest.py:628–637` parametrizes the backend, requests `project`, and reads `project_config` at 634. These six typed mark edges already exist.
3. `src/pdm/pytest.py:410–428` requests `project_no_init`. Its signature at 369–377 requests **both** `build_env` and `core`. The session-scoped `build_env` at 309–325 constructs a separate `Core()` at 321 before creating an environment and installing the wheels named by the repository override at `tests/conftest.py:65–80`. It can already have been set up by another test. On normal completion that earlier Core runs its own parser **and then its own installed plugins**. In `src/pdm/core.py` (base 220–242, head 222–244), the two installed entry-point groups are `pdm` and `pdm.plugin`. The call `plugin.load()(self)` is at base 236 and head 238. The function-scoped `core` at 358–366 changes the default config item, constructs Core at 363 and yields it. On this second construction the first instance's callbacks may already have run. The snapshot supplies neither their inventory nor their effects on shared classes or imports. Nothing in this audit establishes that a plugin actually modified a binding.
4. `project_no_init` uses the function-scoped core to create a project at 389 and applies its patches afterwards (390–406). `project` initializes that project and clears `_environment` at 418–428. The CLI fixture path is also visible: `tests/conftest.py:128–130` returns the `pdm` fixture, which requests the same core and returns a function that can call `core.main` at `src/pdm/pytest.py:575–625` (call at 610). Neither subsequent project initialization nor command invocation proves an earlier registration. The getter additionally needs the exact factory and cache state described in the [receiver audit](FIXTURE_GETTER_VALIDATION.md#fixture-supplied-receivers).

## From Core to one command

| Step | Source range and what it establishes |
| --- | --- |
| Bind the package path | `src/pdm/core.py:10–35` imports stdlib importlib/pkgutil and binds `COMMANDS_MODULE_PATH` to the imported commands package's `__path__`. The captured `pdm/cli/__init__.py` and `pdm/cli/commands/__init__.py` are empty. The runner's chosen package origin, effective path entries, finders and module cache are absent. The path constant is an object obtained at runtime. |
| Initialization before enumeration | Core imports resolvelib and PDM modules at 19–33. For example `src/pdm/__version__.py:4–11` performs an installed-metadata lookup with a resource fallback. `src/pdm/termui.py:11–35` imports Rich and constructs console/theme objects. The later `UI.__init__` at 152–153 only assigns verbosity. `src/pdm/pytest.py:46–61` also imports external modules before binding Core. |
| Construct the parser | `Core.__init__` at 50–54 calls `init_parser` before `load_plugins` on **that instance**. At 56–83 it constructs `ErrorArgumentParser`, formats help, installs options and creates subparsers. At 80 the independent changed `ignore_python_option` is registered via `Option.add_to_parser` (options.py:26–31). Its base definition at 324–329 uses `store_true`; the head at 324–331 constructs an argparse action whose environment callback is stored for later invocation (37–49). Registration alone does not invoke that callback. |
| Enumerate and import | `core.py:84–85` consumes names from `pkgutil.iter_modules(COMMANDS_MODULE_PATH)`, discards the finder and package flag, and imports the absolute computed name. For a yielded `add`, the requested name is `pdm.cli.commands.add`. No literal manifest selects these names. The import need not return a module loaded from the entry that supplied the name. Enumerating the pinned file list would silently assume this identity. |
| Select the class | At 86–90 a missing `module.Command` raises the caught `AttributeError` and skips registration. Import errors at 85 precede the handler. In the captured `commands/add.py:1–22`, the explicit import binds `BaseCommand`; `Command(BaseCommand)` at 22–73 defines its own arguments, `add_arguments` and `handle`. Its inherited `name` is `None` (`commands/base.py:12–21`), so the name passed to registration would be `add`. |
| Dispatch and edit | `Core.register_command` asserts the subparsers and calls `command.register_to(self.subparsers, name)` at **base 197–208, head 199–210**. For the captured add class, normal lookup binds the classmethod in `commands/base.py:28–47` (head 28–48) to that subclass. After parser creation, `cls(parser)` calls inherited initialization (23–26) and the add override (add.py:38–53). Base line 47 installs `handler=command.handle`; head line 48 installs `__command__=command`. |
| Overrides and other commands | `commands/self_cmd.py:50–63` names its class `self`, overrides the method and calls `super().register_to(..., aliases=["plugin"], **kwargs)`. Its first target is the override. The captured `commands/base.py` defines no module-level `Command`. The new head-only `commands/fix/__init__.py:5–17` cannot supply a both-revision witness. The excluded venv package cannot supply a known class binding in either revision. |

**What the graph actually contains.** The frozen receiver report has 1,769 nodes and 3,094 edges. In both revisions, `Core.init_parser` has call edges to `ErrorArgumentParser` and `termui.style`. `Core.register_command` has only its own module edge. The base and override method nodes both exist, but no edge enters `BaseCommand.register_to`. Each marked test has a typed fixture edge to `venv_backends`; that fixture has only its own module edge. Appending a registration method or a getter to one of these partial paths would change the meaning of the evidence.

**What would close the path.** For each revision, establish the actual package search path and finder, the origin and binding of the imported command at the lookup, and the effects of earlier collection and initialization on those bindings. The earlier session Core matters even though the later Core's plugin call follows parser initialization. Using the session Core itself as a witness would still require the collection imports and enumeration proof. No captured evidence establishes a same-revision path from a missed test through all these boundaries. The PDM scorer, graph, historical receipts and analyzer therefore require no changes.

## Frozen draft outcomes

Across the snapshot 211 of 391 definitions are selected. The 18 labeled definitions give 0 TP, 2 FP, 14 FN and 2 TN for the whole change, with zero uncertain. Getter-only labels give 0 TP, 2 FP, 11 FN, 2 TN and three uncertain, all unselected. The remaining 373 definitions have no slice labels. Each row below uses the module path followed by the exact definition names. The receipt's `pdm.outcomes.whole_snapshot_selected_ids` lists **all 211** selected IDs. [Frozen labels](../datasets/fixture-getter-validation/labels.json) · [Full ID lists and typed witnesses](../datasets/fixture-getter-successors/fixture-receivers-v1.json)

| Outcome | Module | Definitions |
| --- | --- | --- |
| Selected, draft FP | `tests/cli/test_publish.py` | `test_package_call_gpg_sign`, `test_parse_metadata_with_non_ascii_chars` |
| Missed, marked getter | `tests/cli/test_venv.py` | `test_venv_activate`, `test_venv_activate_custom_prompt`, `test_venv_purge_interactive` |
| Missed, marked getter | `tests/test_project.py` | `test_create_venv_first_time`, `test_create_venv_in_project`, `test_find_interpreters_from_venv` |
| Missed, draft getter-affected | `tests/cli/test_venv.py` | `test_venv_activate_error`, `test_venv_auto_create`, `test_venv_create`, `test_venv_create_in_project`, `test_venv_list` |
| Missed for whole change, getter uncertain | `tests/cli/test_venv.py` | `test_conda_backend_create`, `test_venv_activate_project_without_python`, `test_venv_backend_create` |
| Unselected, draft TN | `tests/models/test_specifiers.py` | `test_impossible_pyspec` |
| Unselected, draft TN | `tests/models/test_versions.py` | `test_normalize_non_standard_version` |

Both publishing controls keep their score of 30 and both-revision path from the definition through its test module, `src/pdm/cli/commands/publish/__init__.py::<module>`, and `src/pdm/cli/options.py::<module>`. No recommendation, score or evidence changed. The complete stable PDM report SHA-256 is `23d9befed527925612beca50dabdcd644c16c8de1cc8112f1eca1965a571eedf`.

## Next measurement

Freeze a fresh, repository-disjoint sample and source labels for **every discovered test** before viewing rankings. Include changes with direct calls, fixture setup, and package-level fallback, with both affected and bypass controls. Preserve uncertain labels and report omissions from discovery separately. Freeze a case's test universe and rank by the current score with stable test ID as the tie-breaker.

For each change, compare three lists at the same budgets of 1, 3, 5 and 10 definitions: resolved-only, conservative-only, and the current combined ranking. Classify using the retained typed witness, requiring every edge of a resolved call or fixture path to hold in one revision. Count a path containing a conservative module edge as conservative. Report direct changed-test selections separately and use the same unchanged-test universe for the primary comparison. Record unused slots when a list is short. Use the whole eligible universe for the affected denominator, including misses outside the returned list.

Report TP, FP, FN, uncertain picks, slots filled, classified precision (TP / classified picks), and recall (TP / all draft-affected) at each budget. Show uncertain counts and undefined denominators explicitly. Publish per-change counts, pooled and per-repository results, exact picks and witnesses, and the extra affected and unaffected picks contributed by fallback at each budget. Score fixture-getter and CLI endpoints separately where companion edits coexist. Freeze the first result before changing ranking; keep the full test suite as the merge gate.

## Offline reproduction

Run from the CodeImpact root. The first three commands validate the source freeze and replay receipts. The focused test parses each pinned revision as data and exercises a positive classmethod witness and ambiguous, overridden and uncaptured targets in a synthetic source fixture.

```sh
make evaluate-fixture-getter-validation
make evaluate-fixture-marks
make evaluate-fixture-receivers
.venv/bin/pytest --no-cov tests/test_pdm_command_registration.py
```

Repeat the receipt comparisons with changed hash seed and reversed input maps:

```sh
for module in getters marks receivers; do
  PYTHONHASHSEED=1 .venv/bin/python -m scripts.evaluate_fixture_"$module" || exit 1
  PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_fixture_"$module" --reverse || exit 1
done
```

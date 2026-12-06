# Fresh validation of a cached getter read during fixture setup

Both CodeImpact revisions missed all six PDM tests whose setup reads the edited getter. They produced identical stable graphs and selected the same two bypass controls. This result supplies a real setup-read denominator for a literal pytest `usefixtures` mark. Recall for an otherwise unrelated test that receives a returned, getter-warmed object by direct parameter injection remains unmeasured.

## Selection and freeze

The previous 360-change search found two fixtures patching a class descriptor. This search began at fixture bodies in cutoff trees, resolved possible instance reads, then traced the getter file backwards. The first twelve repositories yielded two wheel reads with the wrong receiver. The second group produced a qualifying change in PDM. Its `Project.pyproject` fixture reads had no functional getter-body edit in the 115 file revisions visited. The next matching property, `Project.project_config`, had two edits. The newest eligible one was selected. Six later cutoff trees were cross-checked while resolving PDM eligibility. None supplied a measured replacement. The search budget, repository order and premeasurement control selection are recorded alongside the source-only review. [Protocol](../datasets/fixture-getter-validation/PROTOCOL.md) · [Search ledger](../datasets/fixture-getter-validation/search.json)

The base is `a475abe732f7a2af6d42a4687dfaf3bb1d2332a1` (176 supported Python files, 822,631 bytes). The head is `2de4a41450101669d3a7dfece38bb450f8c12f50` (179 files, 829,997 bytes). Both MIT licenses, raw commits, recursive Git trees, source hashes and packaging/CI metadata are pinned. Both revisions declare Python >=3.7 and test 3.7–3.11. The discovery inventories contain 388 base and 391 head definitions. The deliberately targeted set comprises 18 unchanged definitions. The other 373 head definitions have no labels in this slice. Single-author draft labels and source ranges were frozen before measuring either analyzer. Independent review is pending. [Frozen inputs and engine hashes](../datasets/fixture-getter-validation/freeze.json) · [Definition labels](../datasets/fixture-getter-validation/labels.json)

## What the six tests establish

The tests request the parametrized `venv_backends` fixture with a literal mark. It receives the same `Project` instance as the test and reads `project.project_config` before storing the backend, prompt and enablement settings. On a cold instance the head getter adds a filesystem check for legacy configuration. Both CPython's descriptor and the source-owned compatibility implementation cache the result on the instance. Subsequent configuration reads reuse that result. The source establishes this path under PDM's default project factory. Arbitrary installed plugins, actual legacy file contents and runtime test outcomes were outside the measurement. [Both-revision setup trace](../datasets/fixture-getter-validation/REVIEW.md)

| Test module | Unchanged consumers missed by both analyzers and one hop |
| --- | --- |
| `tests/cli/test_venv.py` | `test_venv_activate`, `test_venv_activate_custom_prompt`, `test_venv_purge_interactive` |
| `tests/test_project.py` | `test_create_venv_first_time`, `test_create_venv_in_project`, `test_find_interpreters_from_venv` |

The specialized cached-getter fallback looks for a same-module fixture, an undecorated test with a required argument, and an explicit getter read on a locally constructed receiver. Here the fixture comes from the `pdm.pytest` plugin registered by conftest. Its consumer has a mark, its receiver comes from another fixture, and its registration is parametrized. The existing injection resolver also treats a captured module named `pytest.py` as potentially shadowing pytest. The measured graph has 1,769 nodes, 3,041 edges and zero fixture edges. The source-owned backend directory named `venv` falls outside normal import capture. The report retains the ordinary edges it can establish.

## First measurement

| Method | Selected in slice | TP | FP | FN | TN | Classified precision | Recall | Selected in full head |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before registration correction, `d0b5182` | 2/18 | 0 | 2 | 14 | 2 | 0/2 | 0/14 | 211/391 |
| Merged, `a25aab2` | 2/18 | 0 | 2 | 14 | 2 | 0/2 | 0/14 | 211/391 |
| One-hop changed-module baseline | 0/18 | 0 | 0 | 14 | 4 | Undefined | 0/14 | 57/391 |

- **Fixture consumers:** 0/6 selected by each method. Tests separately exercise companion CLI registration or dispatch, so this sample cannot establish fixture-only attribution.
- **Same-module comparisons:** 0/8 selected by each method. All eight have a source-backed path to the complete change. Five also have a demonstrated getter read. Getter-specific reachability remains uncertain for `test_conda_backend_create`, `test_venv_backend_create` and `test_venv_activate_project_without_python`. All three were unselected.
- **Bypass controls:** Both analyzers selected `tests/cli/test_publish.py::test_package_call_gpg_sign` and `tests/cli/test_publish.py::test_parse_metadata_with_non_ascii_chars`. Each has score 30 and both-revision evidence from the test through its module, the publish package initializer and the CLI options module. Neither constructs a project or invokes a parser. Both analyzers omitted the two model-only controls. One hop omitted all four controls.

Across the two analyzers there were zero added or removed IDs, recovered affected tests, newly missed tests, newly unnecessary recommendations or changed witnesses. All 14 whole-change misses and both unnecessary recommendations were already present before the correction. Whole-change labels have zero uncertain outcomes. Under the separate getter-specific labels both analyzers have 0 TP, 2 FP, 11 FN, 2 TN and three uncertain unselected. The one-hop counts under those labels are 0 TP, 0 FP, 11 FN, 4 TN and three uncertain unselected. The first receipt contains every full-head selection ID, the per-definition outcome lists and all typed evidence used by the slice. Replay validates every full-report recommendation before scoring the 18 labels. [First measured result](../datasets/fixture-getter-validation/first-result.json)

Run `make evaluate-fixture-getter-validation` offline to reproduce this first measurement. It identified the missing dependency from a literal `pytest.mark.usefixtures` request to a fixture in a registered plugin.

## Literal plugin fixture marks

`make evaluate-fixture-marks` compares the candidate with the archived registration analyzer on the same complete snapshots and 18 draft labels. This slice now serves as regression data. The original `make evaluate-fixture-getter-validation` still checks the exact bytes of its two engines and reindexes each historical report with its own engine.

In both PDM revisions, `tests/conftest.py:20` registers `pdm.pytest` in a literal list. The more local `tests/cli/conftest.py` defines other fixtures. Neither it nor the two test modules overrides `venv_backends`. The package module `src/pdm/pytest.py` imports pytest and declares the fixture at lines 631–637. Its parameter list at line 628 contains the two literal backend names. CodeImpact preserves one definition-level edge per test and fixture across both backend values.

| Test module | Test | Mark line, base and head | Fixture target |
| --- | --- | ---: | --- |
| `tests/cli/test_venv.py` | `test_venv_activate` | 108 | `venv_backends` |
| `tests/cli/test_venv.py` | `test_venv_activate_custom_prompt` | 128 | `venv_backends` |
| `tests/cli/test_venv.py` | `test_venv_purge_interactive` | 206 | `venv_backends` |
| `tests/test_project.py` | `test_create_venv_first_time` | 188 | `venv_backends` |
| `tests/test_project.py` | `test_create_venv_in_project` | 201 | `venv_backends`, `local_finder` |
| `tests/test_project.py` | `test_find_interpreters_from_venv` | 213 | `venv_backends` |

The full graph gained **53 both-revision fixture edges from 52 tests**. Their targets are `working_set` (21), `local_finder` (19), `repository` (7) and `venv_backends` (6). The graph now has 1,769 nodes and 3,094 edges. The new receipt records each edge ID, both source ranges and its registration context. The candidate uses existing schema 2.1 for typed fixture evidence. The frozen PDM report uses 2.0. [Exact edge and recommendation delta](../datasets/fixture-getter-successors/fixture-marks-v1.json)

**The candidate recovered zero recommendations.** All 211 full-head recommendations keep their IDs, scores and witnesses. The fixture accesses `project.project_config` on the object supplied by the `project` fixture. That attribute read has no resolved path to the edited getter. The marked subset stays at 0/6. On the 18 whole-change labels the candidate has 0 TP, 2 FP, 14 FN and 2 TN (precision 0/2, recall 0/14). The two publishing false positives keep their score-30 import paths. Getter-specific labels still have 11 missed affected tests and three unselected uncertain tests. Review status remains single-author draft.

The marks establish setup requests under normal source-visible collection. Unsupported marks and registration shapes, capture gaps and external plugin behavior remain boundaries. An opaque class decorator can return a nearer fixture, so the resolver declines the plugin edge in that case. Both pinned PDM revisions use a direct standard-library `@dataclass` on plain classes in the participating modules. A renamed synthetic case separately demonstrates a complete marked-test → plugin-fixture → changed-function recommendation, including a registration present in only one revision. PDM’s missing fixture-to-getter path remains the next accuracy question.

## Fixture-supplied receivers

The receiver successor recovers one authored test and zero PDM tests. It distinguishes a fixture request from the first read that invokes a cached getter. A source location on the request alone cannot establish that the getter body runs.

| Measurement | Predecessor | Receiver successor |
| --- | ---: | ---: |
| Authored marked test selected | 0/1 | 1/1 |
| PDM marked tests selected | 0/6 | 0/6 |
| PDM full-head selections | 211/391 | 211/391 |
| PDM labeled slice TP / FP / FN / TN | 0 / 2 / 14 / 2 | 0 / 2 / 14 / 2 |
| Getter-specific uncertain, selected / unselected | 0 / 3 | 0 / 3 |

**Authored control.** The function-scoped provider `brushes.py::tin` returns a newly constructed `pigment.Swatch`. The constructor inherits ordinary object allocation and initialization. The setup's sole parameter requests that provider at line 9. Its first read of `tin.shade` at line 10 finds the standard-library cached descriptor on the class and an empty instance dictionary. The getter body is at lines 3–5 including its decorator. Both revisions establish both new edges. The changed literal return gives `tests/test_palette.py::test_canvas → brushes.py::prepare → pigment.py::Swatch.shade` a score of 70 and distance two. The fixture-to-provider edge explains the receiver's origin. The call edge locates the descriptor invocation. [Source control](../tests/fixtures/fixture-receivers.json) · [Exact edges, ranges, scores and missed IDs](../datasets/fixture-getter-successors/fixture-receivers-v1.json)

**PDM factory and cache.** In both revisions `src/pdm/pytest.py:363` constructs a `Core`. The class default at `src/pdm/core.py:44` is the imported `Project`. Before returning, `Core.__init__` calls `load_plugins()` at line 54. It looks up installed entry points in the `pdm` and `pdm.plugin` groups. The call `plugin.load()(self)` is at base line 236 and head line 238. It passes the same core object that `project_no_init` later uses at line 389. These six tests do not substitute a fixed entry-point inventory. A callback can replace `project_class` before line 128 invokes it, or install a factory that returns a previously accessed object. The factory annotation and class default therefore establish neither the exact returned class nor a cold instance. [Base factory and plugin calls](https://github.com/pdm-project/pdm/blob/a475abe732f7a2af6d42a4687dfaf3bb1d2332a1/src/pdm/core.py#L220-L242) · [Head plugin calls](https://github.com/pdm-project/pdm/blob/2de4a41450101669d3a7dfece38bb450f8c12f50/src/pdm/core.py#L222-L244)

Under the captured default factory, the explicit non-global path sets up global configuration and the saved interpreter. The `project` fixture passes that object through `HookManager` and `do_init`, clears `_environment` and returns it. Clearing that field does not evict `project_config`. Both revisions use `functools.cached_property` on Python 3.8+ and an instance-dictionary implementation on 3.7. On a cold default receiver the first lookup at line 634 invokes the getter. Lines 635–636 can reuse the cached value. The head additionally checks for a legacy file. The fixture creates no such file. The source supports a conditional trace, and the successor retains all six misses. [Frozen source review](../datasets/fixture-getter-validation/REVIEW.md)

**Companion CLI evidence.** Core construction also initializes the parser and registers commands through the edited `BaseCommand.register_to`. CLI invocations may reach the edited `Core.main` and fix-command behavior. None of the six marked definitions has a returned witness to a changed CLI symbol or the getter. The two selected publishing controls retain their score-30, both-revision import witnesses ending in `src/pdm/cli/options.py::<module>`. Getter-specific draft labels still have 11 misses. Labels for the whole change have 14. Independent review is pending.

Run `make evaluate-fixture-receivers` to verify both strata. The real graph still has 1,769 nodes and 3,094 edges. Every edge, selected ID, score and typed witness matches the fixture-marks predecessor. The successor records the full stable digest for each engine and each control. Static reachability on the authored sample provides no estimate of improved real-world recall.

## Fresh search for a source-constructed receiver

**No qualifying real change was found in the predeclared budget.** Sixteen previously unused repositories were screened at two first-parent cutoffs each. Across those 32 trees the screen parsed 2,441 supported Python files and identified 406 fixture definitions, 172 production cached getter definitions and 40 explicit `usefixtures` call sites. These are counts per tree, so a definition can contribute at both cutoffs. Every regular Python blob in the screened path inventory fit the per-file limit and parsed. [Predeclared order and budget](../datasets/fixture-receiver-validation/PROTOCOL.md) · [Pinned search ledger](../datasets/fixture-receiver-validation/search.json)

| Source finding at the cutoff | Trees |
| --- | ---: |
| Fixtures present, no production getter with a screened caching decorator | 16 |
| Production getters present, no screened fixture | 4 |
| Neither present | 6 |
| Both present, no fixture attribute load sharing a getter name | 5 |
| Both present, one shared name on a different receiver | 1 |

The primary search checked attribute reads on fixture parameters and their local aliases. There were zero candidate pairs. A second pass examined **all** ordinary attribute loads in the same fixture bodies, including nested expressions. Its sole spelling match was Hatch’s session fixture `uri_slash_prefix` reading the standard module attribute `os.sep` at line 146. The cached property `EnvironmentInterface.sep` returns that module value. The fixture receives no environment instance. One concrete consumer, `tests/backend/utils/test_context.py::TestRoot.test_uri`, requests the prefix as a parameter and uses it in the expected file URI. This is a bypass on the fixture read, with no qualifying changed getter against which to label the test. A backward check visited all 55 first-parent revisions touching the getter file at that path and found no functional edit to the body of an existing getter. The earliest revision added the file. Both Hatch cutoff trees also exceed the 300-file capture ceiling. No partial tree was admitted. [Fixture and import](https://github.com/pypa/hatch/blob/f16441ff03259a7c8f47eb6d03bd406213694f11/tests/conftest.py#L144-L146) · [Descriptor](https://github.com/pypa/hatch/blob/f16441ff03259a7c8f47eb6d03bd406213694f11/src/hatch/env/plugin/interface.py#L152-L157) · [URI test](https://github.com/pypa/hatch/blob/f16441ff03259a7c8f47eb6d03bd406213694f11/tests/backend/utils/test_context.py#L39-L42)

Two other fixture chains illustrate the eligibility boundary.

- Griffe’s module-scoped provider constructs a loader, loads extensions and resolves aliases before returning it. The downstream fixtures read `loader.modules_collection`, an instance field assigned in the constructor. Other fixture bodies consume a recursive helper. Neither cutoff contained an explicit `usefixtures` call. [Provider and consumers](https://github.com/mkdocstrings/griffe/blob/26e75dfe26b7cf126601d03c36a1329533f4cc50/tests/test_api.py#L19-L93) · [Field initialization](https://github.com/mkdocstrings/griffe/blob/26e75dfe26b7cf126601d03c36a1329533f4cc50/src/griffe/_internal/loader.py#L84-L85)
- Pytest-benchmark’s `benchmark_weave` fixture returns a bound method. Its autouse setup stores the supplied benchmark on the test instance. Neither operation establishes a cached getter invocation. [Fixture read](https://github.com/ionelmc/pytest-benchmark/blob/4fe1bbf1478b534efbfa4bc42cd530825406fa36/src/pytest_benchmark/plugin.py#L483-L485) · [Method definition](https://github.com/ionelmc/pytest-benchmark/blob/4fe1bbf1478b534efbfa4bc42cd530825406fa36/src/pytest_benchmark/fixture.py#L299) · [Autouse setup](https://github.com/ionelmc/pytest-benchmark/blob/4fe1bbf1478b534efbfa4bc42cd530825406fa36/tests/test_with_testcase.py#L8-L19)

**Measurement and review.** The exclusions were made from source before any fresh recommendations. There is no admitted revision pair or bypass control for labeling. The two frozen analyzers and the one-hop selector therefore have no fresh selected IDs, misses, false positives, uncertain outcomes, precision, recall or same-revision witnesses to report. No fresh measurement or accuracy gate was created. Review consisted of a single-author source audit. The existing PDM draft labels and the score-70 authored control retain their separate denominators.

**Reproduction.** The ledger records the requested repository order, canonical upstreams, cutoff commits and parents, Git trees, source manifests, root license blob hashes, source exclusions and the bounded getter history. Three original GitHub locators returned “repository not found”. PyPI’s project metadata identified the canonical repositories for the same three packages. Their positions in the protocol were preserved. The local run kept the bare object databases in ignored `reports/fixture-receiver-validation/`. An existing object store can be replayed offline. On a new machine, the following commands obtain the same objects and reproduce the 2025 Hatch row.

```sh
git clone --bare --single-branch --no-tags https://github.com/pypa/hatch.git /tmp/codeimpact-hatch.git
.venv/bin/python -m scripts.search_fixture_receivers /tmp/codeimpact-hatch.git \
  --tip f16441ff03259a7c8f47eb6d03bd406213694f11
```

The scanner reads Git blobs and Python syntax. It does not collect upstream tests. The recorded source-file SHA-256 manifest covers the sorted JSON mapping of path to raw blob SHA-256 using compact separators. Supplying `--reverse-files` changes traversal order. The complete Git trees remain recoverable from the pinned revisions. The screen does not cover unnamed descriptor implementations, arbitrary helper calls, every historical tree, or an edit before a getter-file rename.

Only the two Hatch trees had all fixtures, a production cached getter and an explicit mark together. For a future fresh sample, start at an actual marked fixture call chain before tracing the getter file’s history. A count of cached attributes in a repository gave little guidance here.

**Next accuracy step.** Audit PDM’s companion CLI registration as its own endpoint. Both pinned revisions execute `Core.init_parser()` before `load_plugins()`. Trace one source-owned command from `pkgutil.iter_modules` and its computed import through `module.Command` to the edited `BaseCommand.register_to`. Require a complete same-revision setup path and retain uncertainty for uncaptured commands or ambiguous overrides. Keep any CLI recovery separate from the six unresolved getter reads. [Base registration loop](https://github.com/pdm-project/pdm/blob/a475abe732f7a2af6d42a4687dfaf3bb1d2332a1/src/pdm/core.py#L50-L90) · [Head registration loop](https://github.com/pdm-project/pdm/blob/2de4a41450101669d3a7dfece38bb450f8c12f50/src/pdm/core.py#L50-L90)

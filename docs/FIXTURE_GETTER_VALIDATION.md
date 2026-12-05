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

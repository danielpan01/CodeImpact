# What the prospective comparison missed

All 34 alternatives returned the same order on each project in
the [first complete measurement](fresh-first.json).
This is a post-measurement source audit of unchanged definitions at full
budget. The controls, labels and measured decisions remain frozen.
[One input](INTERRUPTION.md) lacks a graph and is outside all 25 paired
comparisons. Its absence is a separate coverage failure.

| Primary draft | Projects | Affected picks | Missed | Unnecessary picks | Correct omissions | Unknown in / out | Empty queues |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 12 | 42 | 23 | 13 | 47 | 2 / 9 | 3 |
| Enriched | 13 | 45 | 9 | 32 | 56 | 1 / 3 | 1 |
| Supported total | 25 | 87 | 32 | 45 | 103 | 3 / 12 | 4 |

* **25 of 32 misses** came from four empty queues. General projects
  contributed 23 of those 25. Of the other seven misses, two belong
  to the project with four disputed companion-helper picks, four were
  plugin fixture requests and one depended on context exit. Sorting
  the same picks cannot fix these.
* **34 of 45 draft false positives** had conservative witnesses. Twenty-seven
  ended at production modules, including the masked version change.
  Seven ended at edited test modules.
  The remaining eleven had resolved paths. Reaching a constructor, helper
  or class does not in itself establish entry to the nominated operation.
* Five **unranked clues** on one project offer five extra sites to inspect.
  They point at four affected and one uncertain omission, covering 4/25
  misses in empty queues or 4/32 overall. The measured recall credit is zero.
* The largest FP counts are 11, 6 and a three-way tie at five.
  At 87 TP, reaching 80% classified precision requires removing
  24 of 45 FP with no affected loss. At 119 affected, 80% recall needs
  nine additional TP. Complete recovery of just the largest empty queue
  would cross that recall threshold. It would leave the other six projects
  with misses untouched. These are arithmetic limits, without proof that
  any repair would generalize.

## Source mechanisms and control coverage

Each source tag covers the **project**. The reaching and bypass controls
are the two designated unchanged definitions for that project. A tag may
describe only one of their paths. Each cell gives projects / reaching
controls selected / bypass controls selected. A higher last number means
more unnecessary picks. A dash indicates no sampled project for that tag.

| Source tag | General | Enriched |
| --- | --- | --- |
| plugin | — | 4 / 2 / 2 |
| nested | — | 3 / 1 / 1 |
| decorator | 2 / 2 / 0 | 2 / 2 / 1 |
| returned | — | 3 / 1 / 0 |
| closure | 1 / 1 / 0 | 2 / 1 / 0 |
| rejection | 2 / 1 / 1 | 3 / 3 / 3 |
| export | 5 / 3 / 0 | 8 / 7 / 2 |
| initialization | 5 / 5 / 2 | 5 / 2 / 2 |
| guard | 3 / 3 / 2 | 9 / 7 / 5 |
| shared | 6 / 5 / 1 | 6 / 5 / 1 |

Across distinct projects, 19 of 25 reaching controls and 8 of 25 bypass
controls were selected. Eleven projects selected only the reaching
control, eight selected both and six selected neither.
These overlapping tags test the opportunity for transfer. None produced a
new Horizon decision. All four plugin examples belong to the enriched
cohort. There were no new explicit plugin certificates or unconditional
plugin gains. This panel does not establish transfer of the authored
Atlas child-collision correction. The installer, generated source, returned
value and actual invocation are separate obligations.

## How to read the cases

The headings link to exact Git inputs and both snapshots. The nominated
site and every test range use one-based inclusive **base → head** lines.
One number or range in the prose applies to both unless a side is named.
The site anchors the source review. Another executable edit can also count.
Ranks are one-based among unchanged tests. An em dash indicates no
selection. A dagger marks a disagreement between drafts. All
selected FP and uncertain picks have witnesses on both sides.
See `reference.reference.witnesses` in the case record. A resolved path
uses **R** and a conservative path uses **C**. “Clue” denotes only a
recorded assistance site in head. B denotes the second agent draft.

The notes distinguish recorded limitations from a reviewer’s diagnosis of
the first missing proof. A source trace does not imply that the engine
attempted each step. Assumptions and additional locations are available in
[the bilateral source notes](screen/context.json). No upstream code ran.
Neither draft is independent human review.

## Empty unchanged queues

### [horizon_005](screen/horizon_005.json) · fburic/pandance

The surviving whole-head pick is the direct edit `test_mem_usage`.
The linked graph has module reach but lacks the function binding from
`dance` at `test/test_ops.py` 11 through the wildcard at
`pandance/__init__.py` 3. The source path in the file below goes
through `theta_join` 485 and the estimate call 519 → 521. Index cost
is computed before checking available memory or the new empty-result
return at head 503–504. Four clues concern affected reference calls.
The remaining clue needs a finite generated input and a passing
assertion at test line 155.

For `test_ineq_join_edges` the explicit reference call is unnecessary.
The reconciled draft says three rows versus four. At test lines
348 and 352 the right-hand `zip` pairs four names with three prices,
so **both frames have three rows**. The `<=` test at 688 → 690 still
selects the left frame. For the call at test lines 356–359, 3 < 10
supplies the disjoint shortcut at 713–725 → 715–727.
The mixed-type fuzzy control never takes either
route. B counts the generated safe test as affected and this
edge test as unaffected. The total number of misses stays constant.

Nominated site in `pandance/pandance.py` at 816 → 816–823.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `test/test_ops.py::test_fuzzy_join_datetime` | 51–85 → 51–85 | FN | — · Clue 79–80 |
| `test/test_ops.py::test_fuzzy_join_range_overlap` | 88–121 → 88–121 | FN | — · Clue 116–117 |
| `test/test_ops.py::test_fuzzy_join_safe` | 124–164 → 124–164 | Unknown† | — · Clue 157–158 |
| `test/test_ops.py::test_fuzzy_join_simple` | 14–48 → 14–48 | FN | — · Clue 37–38 |
| `test/test_ops.py::test_ineq_join` | 251–308 → 251–308 | FN | — · Clue 262–266 |
| `test/test_ops.py::test_ineq_join_edges` | 345–383 → 345–383 | FN† | — |
| `test/test_ops.py::test_ineq_join_overlap` | 386–409 → 386–409 | FN | — |
| `test/test_ops.py::test_ineq_join_temporal` | 311–342 → 311–342 | FN | — |
| `test/test_ops.py::test_theta_join_circle` | 429–442 → 429–442 | FN | — |
| `test/test_ops.py::test_theta_join_numeric` | 182–216 → 182–216 | FN | — |
| `test/test_ops.py::test_theta_join_relation` | 219–248 → 219–248 | FN | — |
| `test/test_ops.py::test_theta_join_strings` | 412–426 → 412–426 | FN | — |

### [horizon_007](screen/horizon_007.json) · j4asper/dmr.py

`tests/test_dmr_methods.py` 1 and `tests/helper_methods.py` 3 import
the class from `dmr/__init__.py` 7. The object tests link to the
comparison helper at 7–12 but the classmethod call is missing.
In `dmr/dmr.py` the plate
guard at 25–29 accepts even the literal seven letters. Lines 46–49 or
70–74 select a scraper via `dmr/utils/__init__.py` 1–2. Normal session
creation and a driven event loop on the async path are required.
`dmr/utils/scraper.py` 22 then 9 and `dmr/utils/async_scraper.py` 24 then 10
each construct headers **before** waiting for any network result.
The no-data guard executes even if the returned value is unchanged.
The validator-only control never starts either scraper.

Nominated site in `dmr/utils/headers.py` at 8–12 → 9–10.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_dmr_methods.py::test_invalid_license_plate` | 14–16 → 14–16 | FN | — |
| `tests/test_dmr_methods.py::test_invalid_license_plate_async` | 18–21 → 18–21 | FN | — |
| `tests/test_dmr_object.py::test_dmr_object_electric_car` | 9–11 → 9–11 | FN | — |
| `tests/test_dmr_object.py::test_dmr_object_hydrogen_car` | 19–21 → 19–21 | FN | — |
| `tests/test_dmr_object.py::test_dmr_object_motorcycle` | 29–31 → 29–31 | FN | — |
| `tests/test_dmr_object.py::test_dmr_object_normal_car` | 4–6 → 4–6 | FN | — |
| `tests/test_dmr_object.py::test_dmr_object_plugin_hybrid_car` | 14–16 → 14–16 | FN | — |
| `tests/test_dmr_object.py::test_dmr_object_van` | 24–26 → 24–26 | FN | — |

### [horizon_034](screen/horizon_034.json) · mityax/rustimport

The old lifecycle record stops at dynamic binding or patching.
The graph reaches importable classes but lacks a process-start path from
`tests/test_cli.py` 18 and 144–149. Under normal interpreter and path
resolution, the explicit script at 196–197 invokes argument registration.
The build-help expression is reached even on the first `new` command,
before native compilation. The IPython import-error control invokes
neither process nor parser. The eight example tests copy native modules
at `tests/test_examples.py` 16–24. Their visible imports bypass the CLI,
but their full initialization is unavailable. B counted them unaffected.
The primary and reconciled judgments keep them uncertain.

Nominated site in `rustimport/__main__.py` at 98–101 → 98–101.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_cli.py::CLITestCase.test_build_all` | 56–116 → 56–116 | FN | — |
| `tests/test_cli.py::CLITestCase.test_crate` | 37–54 → 37–54 | FN | — |
| `tests/test_cli.py::CLITestCase.test_debug_and_release_builds` | 118–141 → 118–141 | FN | — |
| `tests/test_cli.py::CLITestCase.test_singlefile` | 20–35 → 20–35 | FN | — |
| `tests/test_examples.py::TestExamples.test_crate` | 36–39 → 36–39 | Unknown† | — |
| `tests/test_examples.py::TestExamples.test_doublecount` | 48–51 → 48–51 | Unknown† | — |
| `tests/test_examples.py::TestExamples.test_minimal` | 53–56 → 53–56 | Unknown† | — |
| `tests/test_examples.py::TestExamples.test_singlefile` | 58–61 → 58–61 | Unknown† | — |
| `tests/test_examples.py::TestExamples.test_singlefile_manifest_only_templating` | 63–69 → 63–69 | Unknown† | — |
| `tests/test_examples.py::TestExamples.test_singlefile_templating` | 71–77 → 71–77 | Unknown† | — |
| `tests/test_examples.py::TestExamples.test_string_sum` | 31–34 → 31–34 | Unknown† | — |
| `tests/test_examples.py::TestExamples.test_workspace` | 41–46 → 41–46 | Unknown† | — |

### [horizon_297](screen/horizon_297.json) · maciej-gol/pytest-bisect-tests

The predecessor records unverified project settings. The missing link
starts with `request.param` at `tests/integration_test.py` 67–71.
Both tests explicitly invoke the returned helper. The standalone row
at 13–31 invokes the console script declared in `pyproject.toml` 26–27.
Assuming that installation and an ordinary POSIX pipe,
`pytest_bisect_tests/cli.py` 32–38 constructs the runner and calls
`collect_tests` at 24–27 in the file below. The edited process call
precedes any grouping result. The failing example by itself never invokes
that collector. A command string alone cannot authenticate the executable.

Nominated site in `pytest_bisect_tests/pytest_runner.py` at 28–40 → 28–40.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/integration_test.py::test_should_detect_faulty_test` | 74–82 → 74–82 | FN | — |
| `tests/integration_test.py::test_should_work_with_items_modifying_plugins` | 85–93 → 85–93 | FN | — |

## Missing paths inside nonempty queues

### [horizon_189](screen/horizon_189.json) · novakmi/pytest-pexpect

The predecessor records unverified project settings. The `django` key
in `pyproject.toml` 43–44 must activate the stated pytest plugin for
the fixture requests. The graph has no corresponding fixture edge
from these four tests. Under that installation assumption,
`pexpect_object` constructs before yield at 373–374, and
`pexpect_shell` requests it at 382. The factory at 410–430 captures
`request` and yields a callable. Calls at `tests/test_pexpect.py` 41
and 51 supply counts one and three, entering the constructor at 423
before any shell result. Zero at 46 bypasses it. The separate nested
test depends on finding and importing the copied example.

Nominated site in `src/pytest_pexpect/pexpect_plugin.py` at 160–163 → 160–163.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_pexpect.py::test_make_multiple_pexpects` | 50–55 → 50–55 | FN | — |
| `tests/test_pexpect.py::test_make_pexpects` | 40–42 → 40–42 | FN | — |
| `tests/test_pexpect.py::test_pexpect_object` | 15–16 → 15–16 | FN | — |
| `tests/test_pexpect.py::test_shell_default_parameters` | 19–25 → 19–25 | FN | — |
| `tests/test_plugin.py::test_pexpect_plugin` | 1–18 → 1–18 | Unknown | — |

### [horizon_234](screen/horizon_234.json) · plasma-umass/pytest-cleanslate

The lifecycle record reports a target limit. The two missing tests
invoke the reducer via subprocess at `tests/test_reduce.py` 156–157
and 173–174. The graph lacks that launch and its outcome delivery.
In the file below, 9–12 and 93–104 register a separate results plugin.
With normal generated-suite ordering and reporting, 128–129 supplies
the first failed ID. The branch at 239–250 → 240–251 can exit before
either solo retry. Collection and call failures select different edits
at 256 → 257 and 262 → 263. The explicit failing case at test lines
147–152 supports the call path. No actual process result was observed.

**Four primary FP are disputed.** Their resolved edges end at
`tests/test_cleanslate.py::make_polluted_suite`. They bypass the
reducer but execute the helper's companion edit at 27–31 → 28–35
before the child run. B and reconciliation count all four affected.
Withdrawing them on a reducer-only argument would discard an
independent changed operation.

Nominated site in `src/pytest_cleanslate/reduce.py` at 262 → 263.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_cleanslate.py::test_check_suite_fails` | 96–106 → 103–113 | FP† | 1 R |
| `tests/test_cleanslate.py::test_isolate_polluted` | 109–117 → 116–124 | FP† | 2 R |
| `tests/test_cleanslate.py::test_pytest_discover_tests` | 120–125 → 127–132 | FP† | 3 R |
| `tests/test_cleanslate.py::test_unconditionally_failing_test` | 128–151 → 135–158 | FP† | 4 R |
| `tests/test_reduce.py::test_reduce` | 167–182 → 167–182 | FN | — |
| `tests/test_reduce.py::test_reduce_test_fails_by_itself` | 147–164 → 147–164 | FN | — |

### [horizon_339](screen/horizon_339.json) · alpsakaci/dino

The predecessor records unverified project settings. The missing caller
reaches construction. The unsupported step is implicit `__exit__` after
the empty `with` at `tests/test_dino.py` 141–145. Exit calls `stop`
at 37–38. Even with no watcher, the lookup at 118 → 118–119 executes.
A true liveness result and a successful join are unnecessary.

The five conservative paths end at the implementation module via
`src/dino/__init__.py`. Registration defaults to zero at 122 → 123,
so the positive interval check at 128 → 129 keeps them from the other
watcher edit at 140 → 143–144. The missing-file caller also encounters
an earlier error. There is no explicit stop or context exit on those
five paths.

Nominated site in `src/dino/dino.py` at 118 → 119.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_dino.py::test_context_manager` | 141–145 → 141–145 | FN | — |
| `tests/test_dino.py::test_duck_typing_default_value` | 97–119 → 97–119 | FP | 2 C |
| `tests/test_dino.py::test_get_config_value` | 62–77 → 62–77 | FP | 4 C |
| `tests/test_dino.py::test_missing_file_raises_error` | 91–95 → 91–95 | FP | 5 C |
| `tests/test_dino.py::test_register_config` | 36–46 → 36–46 | FP | 6 C |
| `tests/test_dino.py::test_register_duplicate_config_raises` | 48–60 → 48–60 | FP | 7 C |

## Other unnecessary selections

### [horizon_295](screen/horizon_295.json) · dsal3389/cdi

All eleven paths run through the test module, `src/cdi/__init__.py`
and `src/cdi/policy/__init__.py` to the edited module. The missing
fact is the active missing-factory policy on **that** scope. The fixture
at `tests/test_scope.py` 34–47 registers ordinary providers.
`src/cdi/_scope.py` 131 and 153–165 install `_LifetimePolicy` in a
new child. Only the lifetime example at test lines 210–220 makes the
specific parent-cache miss after caching a different specialization.
Check 157–162 → 155–159 before the changed construction. Basic, alias,
fork, unique and transient requests use other policies. Neither a
context variable nor a thread is proof of lifetime entry. The last
policy test explicitly installs `EvaluateUnknownTypesPolicy`.

Nominated site in `src/cdi/policy/_scope.py` at 165–167 → 167–170.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_scope.py::test_contextvar` | 139–159 → 139–159 | FP | 1 C |
| `tests/test_scope.py::test_contextvar_refcount` | 162–185 → 162–185 | FP | 2 C |
| `tests/test_scope.py::test_contextvar_refcount_with_threads` | 188–207 → 188–207 | FP | 3 C |
| `tests/test_scope.py::test_scope_basic` | 50–56 → 50–56 | FP | 5 C |
| `tests/test_scope.py::test_scope_evaluation_policy` | 235–265 → 235–265 | FP | 6 C |
| `tests/test_scope.py::test_scope_inheritance` | 93–104 → 93–104 | FP | 7 C |
| `tests/test_scope.py::test_scope_nested_typealiases` | 78–90 → 78–90 | FP | 8 C |
| `tests/test_scope.py::test_scope_typealiases` | 59–75 → 59–75 | FP | 9 C |
| `tests/test_scope.py::test_transient` | 119–128 → 119–128 | FP | 10 C |
| `tests/test_scope.py::test_unique_types` | 107–116 → 107–116 | FP | 11 C |
| `tests/test_scope.py::test_unsupported_edge_cases` | 131–136 → 131–136 | FP | 12 C |

### [horizon_206](screen/horizon_206.json) · sphinx-toolbox/sphinx-pyproject

Each resolved path stops at `SphinxConfig`. It lacks the style,
namespace and author values needed to select a raise. Under the declared
parser and temporary-file assumptions at 140–149, an invalid style
stops at 146, absent namespaces at 221 or 334 and the comma rejection
at 272. A valid project and the override case bypass the key errors
at 156–164. The email-only author case enters the empty
author error at 279 through 308–313. The edit removes f-string syntax.
Executing the changed statement need not change the displayed message.

Nominated site in `sphinx_pyproject/__init__.py` at 279 → 279.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_sphinx_pyproject.py::test_authors_commas` | 124–130 → 126–132 | FP | 1 R |
| `tests/test_sphinx_pyproject.py::test_config_overrides` | 213–222 → 217–226 | FP | 2 R |
| `tests/test_sphinx_pyproject.py::test_empty_config` | 108–112 → 110–114 | FP | 4 R |
| `tests/test_sphinx_pyproject.py::test_invalid_style` | 205–210 → 209–214 | FP | 5 R |
| `tests/test_sphinx_pyproject.py::test_parse_our_config` | 17–35 → 17–35 | FP | 6 R |
| `tests/test_sphinx_pyproject.py::test_poetry_missing_heading` | 192–202 → 196–206 | FP | 7 R |

### [horizon_088](screen/horizon_088.json) · peterk/srt_equalizer

All six paths end at the **test module** with new parameterized cases
at head 89–133. Before clearing that fallback one must separate
registration from body execution. Path checks and readers at 10–34
do not invoke the punctuation routine. In the splitter, 57 and 72–83
choose greedy by default or halving explicitly. The punctuation path
has a second length guard at 179–184 before both regex edits, including
201–202 → 202–203. The conversion test reads opaque binary data at
test lines 115–116 → 160–161. The complete behavior of that input
remains unknown.

Nominated site in `src/srt_equalizer/srt_equalizer.py` at 186 → 187.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_srt_equalizer.py::test_load_srt` | 25–28 → 25–28 | FP | 1 C |
| `tests/test_srt_equalizer.py::test_load_srt_file_not_found` | 31–34 → 31–34 | FP | 2 C |
| `tests/test_srt_equalizer.py::test_path_validation_security` | 9–20 → 9–20 | FP | 3 C |
| `tests/test_srt_equalizer.py::test_split_subtitle` | 37–57 → 37–57 | FP | 4 C |
| `tests/test_srt_equalizer.py::test_split_subtitle_halving` | 89–106 → 134–151 | FP | 5 C |
| `tests/test_srt_equalizer.py::test_whisper_result_to_srt` | 109–123 → 154–168 | Unknown | 8 C |

### [horizon_130](screen/horizon_130.json) · sphinx-extensions2/sphinx-autodoc2

All five witnesses pass through `src/autodoc2/analysis.py::analyse_module`
and end at `src/autodoc2/__init__.py`, whose line 3 is a release
literal masked by the label policy. The old lifecycle record reports a
source limit. The package's 6–10 delegate only when Sphinx invokes
setup. Analysis, database resolution and rendering alone do not
establish that invocation. The two Sphinx tests in
`tests/test_render.py` configure the extension at 74 and 166. Their
applications at 95 and 211 lead to the field check at 37–51 below.

Nominated site in `src/autodoc2/sphinx/extension.py` at 44 → 44.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_analyse_module.py::test_basic` | 70–78 → 70–78 | FP | 1 C |
| `tests/test_analyse_module.py::test_package` | 81–101 → 81–101 | FP | 2 C |
| `tests/test_database.py::test_all_resolution` | 11–72 → 11–72 | FP | 3 C |
| `tests/test_render.py::test_basic` | 19–35 → 19–35 | FP | 4 C |
| `tests/test_render.py::test_config_options` | 38–57 → 38–57 | FP | 5 C |

### [horizon_152](screen/horizon_152.json) · rsanchezgarc/argParseFromDoc

The conservative module endpoint misses exception order inside a
callback supplied to `assertRaises`. Signature conversion at 93 runs
before the edited message and the new key loop at head 102–116. Under
ordinary typing semantics and enabled assertions, Dict fails at 44,
nested List at 50 and StringIO at 71. A supported tuple reaches message
construction before the later comparison. No arbitrary annotation
evaluation is needed for this distinction.

Nominated site in `argParseFromDoc/argParseFromDoc.py` at 103–105 → 118–119.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_argParseFromDoc.py::Test.test_get_parser_nonSupportedType_1` | 241–250 → 241–250 | FP | 15 C |
| `tests/test_argParseFromDoc.py::Test.test_get_parser_nonSupportedType_2` | 252–261 → 252–261 | FP | 16 C |
| `tests/test_argParseFromDoc.py::Test.test_get_parser_nonSupportedType_3` | 263–272 → 263–272 | FP | 17 C |

### [horizon_174](screen/horizon_174.json) · softwareTestingResearch/pytest-ranking

The witnesses end at the **test module** with added examples at head
802–888. The prior runner rejected the unverified binding at
`setup.py` 65. Even with the plugin enabled, `weight_type` and
`level_type` at 100–127 reject malformed options before the collection
hook at 278–281 → 295–298. The outer invocation is unranked. A
valid nested run enters the ordering logic, including the head
partition at 262–276. The worker test at 485–486 needs additional
xdist delivery assumptions. B and reconciliation assume ordinary
worker collection using the dependency at `tox.ini` 8.

Nominated site in `src/pytest_ranking/plugin.py` at 262–266 → 277–281.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_pytest_ranking.py::test_invalid_level` | 723–735 → 723–735 | FP | 8 C |
| `tests/test_pytest_ranking.py::test_invalid_weight` | 396–410 → 396–410 | FP | 9 C |
| `tests/test_pytest_ranking.py::test_xdist` | 479–488 → 479–488 | Unknown† | 16 C |

### [horizon_037](screen/horizon_037.json) · vdmit11/sentinel-value

The path ends at the production module via the package. Ordinary
frame support is overridden by the test. At 239–251 the mock yields
no frame, so 226–227 stops before the subclass factory call at 229.
The cleanup fixture at test lines 10–13 clears state. It never calls
the factory. A cut would need to establish patch scope and the absence
of any second invocation.

Nominated site in `sentinel_value/sentinel_value.py` at 259 → 259.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_sentinel_value.py::test__sentinel__throws_error_if_call_stack_not_available` | 107–112 → 107–112 | FP | 5 C |

### [horizon_048](screen/horizon_048.json) · FriendlyCaptcha/friendly-captcha-python

The witnesses end at the client module. The local fixture at
`tests/conftest.py` 9–27 supplies the client, but the lambda defined at
`tests/test_friendly_client.py` 10 is not a string. Lines 272–278 return
before the SDK header. The default in `pytest.ini` 2 is `tests`. Explicit
integration invocation depends on the server for the skip check at
37–39 and the input at 42 and 52–53. Neither condition is established.

Nominated site in `friendly_captcha_client/client.py` at 285 → 285.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `integration_tests/test_python_sdk.py::test_python_sdk` | 37–67 → 37–67 | Unknown | 1 C |
| `tests/test_friendly_client.py::test_unencodable_captcha_response` | 164–176 → 164–176 | FP | 2 C |

### [horizon_129](screen/horizon_129.json) · xga0/contraction_fix

The module witness does not establish a regex callback. Fresh setup
at test lines 6–7 and the cache at 98 still require a match at
125 → 134. The keys at
`contraction_fix/data/informal_contractions.json` 9–11 and the
boundaries at 79–80 are decisive. In the three examples, spaces
follow trailing apostrophes. No word boundary follows them.
The replacement callback at 101
does not run, including its new head initialization at 108–109.

Nominated site in `contraction_fix/fixer.py` at 123 → 127–132.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_fixer.py::TestContractionFixer.test_informal_contractions` | 23–32 → 23–32 | FP | 7 C |

### [horizon_333](screen/horizon_333.json) · larsvonschaff/Django-mockingbird

The resolved edge reaches `make_mock_in_bulk_dict`. The empty list at
the test site takes lines 27–28 before the changed loop. A nonempty
list in the adjacent control reaches the loop. A general exclusion
would also have to distinguish reusable lists from consumed iterators.

Nominated site in `djangomockingbird/queryset_utils.py` at 30–31 → 30–31.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_queryset_utils.py::TestMakeMockInBulkDict.test_make_mock_in_bulk_dict_empty_args` | 41–44 → 41–44 | FP | 2 R |

## Other uncertain omissions

### [horizon_226](screen/horizon_226.json) · mberr/torch-max-mem

Neither device case has a selected witness. The comparison below requires a
RuntimeError outside the CUDA OOM subclass after 264–267. Base
also rejects empty error arguments at 268–269. A CUDA run depends on device availability
and the actual error type. B and reconciliation identify an
unconditional skip at `tests/test_decorator.py` 171–173 after the MPS
availability check at 166–167. A keeps both uncertain.

Nominated site in `src/torch_max_mem/api.py` at 270 → 269.

| Test ID | Base → head | Draft A | Rank and path |
| --- | --- | --- | --- |
| `tests/test_decorator.py::test_large_on_cuda` | 181–189 → 181–189 | Unknown | — |
| `tests/test_decorator.py::test_large_on_mps` | 161–178 → 161–178 | Unknown† | — |

## Label sensitivity and engineering implications

The inventory above contains all 32 misses, 45 FP and 15 unknowns from
[the primary draft](screen/annotations.json). “B” denotes
[the second agent draft](screen/second.json). They agreed on 290 of
306 reviewed definitions and all designated controls. The 16 differences
in five projects all occur among the 282 supported unchanged definitions.
The per-case notes explain each differing set. [Reconciliation](screen/adjudication.json)
retains explicit assumptions. No judgment supplies a human verdict.

| Unchanged draft | TP | FP | FN | TN | Unknown in / out | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 87 | 45 | 32 | 103 | 3 / 12 | 87/132 | 87/119 |
| B | 92 | 41 | 32 | 113 | 2 / 2 | 92/133 | 92/124 |
| Reconciled | 92 | 41 | 32 | 104 | 2 / 11 | 92/133 | 92/124 |

The four companion changes and the xdist judgment account for the five
additional affected picks. The extra correct omissions mainly concern
the native examples. No engine gains ground against any other under
these alternatives. A prospective human review could first examine
the whole-change versus nominated-operation rule, version masking,
generated examples and worker assumptions.

For a separately frozen successor, prioritize shared package and
class bindings, then fixture-provided callables and explicit process
boundaries. A control-flow proof for empty collections or literal options
must still close every companion edit and registration path. A process
argument or copied example needs independently authenticated delivery.
Keep server state, native side effects, binary deserialization and device
behavior uncertain when those prerequisites are unavailable. Do not reuse
these projects as fresh evidence.

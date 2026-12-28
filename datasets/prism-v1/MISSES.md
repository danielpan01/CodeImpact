# Prism v1 missed tests on the fresh panel

The [first observation](fresh-first.json) omitted **49 of 116 unchanged
affected definitions** across 14 of 28 projects. These are the same 49 IDs
in the shipped analyzer, Horizon and Prism combined. All 28 combined orders
match Horizon. Shipped has the same membership, with a different order in
008 and different evidence categories in 166. No Prism withdrawal caused
a miss. Looking further down these queues cannot recover the omitted IDs.

| Uncapped combined queue | Cases | Misses |
| --- | --- | ---: |
| Empty even with direct edits | 102, 124, 137, 145, 157, 227, 250 | 20 |
| Only direct edits | 072, 159 | 9 |
| Only unaffected unchanged tests | 310, 320 | 9 |
| Some unchanged affected tests found | 068, 242, 257 | 11 |

Removing direct edits leaves **nine empty queues**. Eleven projects have
zero unchanged affected hits. The 28 preselected reaching controls account
for 12 misses. The remaining 37 are other definitions in the same panel.

## How to read the diagnosis

For each case, take [reviewer A's](screen/annotations.json) affected IDs
with `direct_edit` false and subtract `orders.combined`. IDs include
decorators in their line ranges, which are identical in base and head for
these tests. Other line numbers refer to the head unless marked. Links
open the source pairs. The [setup notes](screen/context.json) document
the assumptions. No upstream code ran.

The notes compare the inherited caller-to-dependency edges
(`reference.reference.reference.edges`) with the source path. An import,
constructor or downstream call may be present without a call path from the
test to the edited operation. The [selection rules](../../src/codeimpact/selection.py)
also distinguish edits inside definitions from changes to module initialization.

Prism's [diagnostics](../../scripts/prism_engine.py) distinguish 13 misses at
the package or setup check from 36 without a verified prefix or supported
launch. The latter message does not identify an exact failed instruction.
Reading both revisions against the [prefix rules](../../scripts/prism_reach.py)
shows these sufficient blockers, grouped in check order.

| Source constraint | Cases | Misses |
| --- | --- | ---: |
| No package initializer (068), a conftest (102), or both (250, 310). This gate also precedes process search. | 068, 102, 250, 310 | 13 |
| No eligible first changed statement in the edited production definitions. The prefix rule inspects the outer statement and requires a supported change in its expression. | 124, 137, 145, 157, 159, 227, 242, 257 | 27 |
| A changed expression fits, but the tests are unittest methods. Prefix tracing starts at a plain synchronous function without arguments. | 072, 320 | 9 |

These are post-observation explanations. Additional requirements can fail
on the same path. The [second review and adjudication](screen/adjudication.json)
mark one 072 test and two 257 tests uncertain. All three are misses in the
primary draft, leaving **46 misses among 113** in that sensitivity. Both
reviews are drafts pending human review. Affected means reaching the
operation under stated assumptions. It predicts neither a failure nor a
successful run.

## General group · 26 misses in eight projects

### [068 · sivakov512/python-markdown-full-yaml-metadata](screen/prism_068.json) · 1

The test configures Markdown by extension name and converts text at 61–70.
There is no call edge from this file to the registered preprocessor.
Delivery must connect registration in `full_yaml_metadata.py` 20–27 to
`run` at 41–46 and the delimiter check at 52–53. The four other unchanged
hits came from a conservative edge to the edited test module.

- `tests/test_loaders.py::test_custom_loader` (19–71)

### [072 · HeyFireHQ/llm-tool](screen/prism_072.json) · 8

The import at 6 names `llm_tool`, while the files sit below `python/`
and the initializer uses a star export. The graph lacks the test import
to that package. Three methods call `get_type_name` directly. Five apply
`tool` to local definitions. The graph has `tool.inner` calling
`get_type_name`, but lacks those applications. They require signature
inspection and a parameter reaching `python/llm_tool/tool.py` 88, then 44.
The 103–111 case also requires native docstring parsing at 62–63, whose
success is disputed.

- `tests/test.py::TestTool.test_default_val_in_desc` (82–87)
- `tests/test.py::TestTool.test_param_type_exception` (89–94)
- `tests/test.py::TestTool.test_return_type_required_exception` (103–111)
- `tests/test.py::TestTool.test_return_desc_required_exception` (113–118)
- `tests/test.py::TestDefinedFunction.test_call_method` (172–180)
- `tests/test.py::TestGetTypeName.test_typing_types` (194–198)
- `tests/test.py::TestGetTypeName.test_none` (200–201)
- `tests/test.py::TestGetTypeName.test_type_parsing_exception` (203–205)

### [102 · hammer-space/hstk](screen/prism_102.json) · 2

The graph records the CLI import. Click still has to route the literal
arguments to the two handlers in `hstk/hscli.py` 346–352 and 684–685.
`ShadCmd` stores a callable at 131 and invokes it at 259. The evaluation
function and the generated keyword updater call `_clean_str` in
`hstk/hsscript.py` 386 and 293. Both build the suffix at 187 before
dry-run suppression. Importing the CLI alone skips this dispatch.

- `tests/test_cli.py::test_simple_eval` (10–13)
- `tests/test_cli.py::test_simple_keyword` (15–18)

### [124 · python273/telegraph](screen/prism_124.json) · 1

The graph reaches `html_to_nodes` and parser construction. The missing
callback is from `feed` at `telegraph/utils.py` 178 into `handle_starttag`
for the forbidden tag. The edit is the raise at 64 inside the same outer
condition at 63, so comparing the two conditions misses the changed body.

- `tests/test_html_converter.py::TestHTMLConverter.test_html_to_nodes_not_allowed_tag` (76–78)

### [137 · alikins/color_bucket_logger](screen/prism_137.json) · 8

Seven tests call `setup_logger` (57–75). One wires a handler directly
(129–140). The missing dispatch links a DEBUG record to `BufHandler.emit`
at 84–88, then to the installed formatter and its mapper
(`color_bucket_logger/formatter.py` 147–165). A name group reaches
`term_mapper.py` 196 inside a loop starting at 186. This assumes isolated
logging setup. A main-thread emission suffices even in the thread case.

- `tests/test_color_bucket_logger.py::test_term_formatter_no_args` (129–155)
- `tests/test_color_bucket_logger.py::test_get_name_color` (158–173)
- `tests/test_color_bucket_logger.py::test_default_color_by_just_message` (176–194)
- `tests/test_color_bucket_logger.py::test_get_thread_color` (197–234)
- `tests/test_color_bucket_logger.py::test_exception_formatter` (242–263)
- `tests/test_color_bucket_logger.py::test_created_time` (266–278)
- `tests/test_color_bucket_logger.py::test_extra_attrs` (281–291)
- `tests/test_color_bucket_logger.py::test_stuff` (300–338)

### [145 · dgzlopes/tcp-latency](screen/prism_145.json) · 4

The graph records the package import and the internal call from
`measure_latency` to `latency_point`. Test calls through the star export
in `tcp_latency/__init__.py` 1 are missing. Two tests probe directly and
two enter the loop at `tcp_latency/tcp_latency.py` 73–77. The first unequal
assignments both have call expressions (base 110, head 111). Establishing
the connection attempt (base 118, head 115) also requires the intervening
socket or timing setup, independently of a network response.

- `tests/tcp_latency_test.py::test_latencyPoint_unreachable_host` (5–7)
- `tests/tcp_latency_test.py::test_latencyPoint_return_is_float` (10–12)
- `tests/tcp_latency_test.py::test_tcpLatency_multiple_runs` (20–25)
- `tests/tcp_latency_test.py::test_tcpLatency_valid_list_return` (28–33)

### [157 · Spark-Autonomy/clingwrap](screen/prism_157.json) · 1

Both test helpers are present. The missing link is the file selected
and loaded at `tests/test_static_analysis.py` 33–42. Its
`tests/fixtures/topic_relays.launch.py` 6–13 builds a receiver and calls
`topic_relay`. The graph already links that method to `create_node`.
The edited arguments at `clingwrap/launch_builder.py` 293–297 sit in a
nested function and an expression statement. Reaching them presumes
compatible launch dependencies.

- `tests/test_static_analysis.py::test_topic_relays` (172–205)

### [159 · GeorgesAlkhouri/l3wtransformer](screen/prism_159.json) · 1

The test imports `context` at 3. The graph lacks that link to
`tests/context.py` 1–6, which changes the search path and imports the
package. After fitting at 73, a serial map must invoke the bound converter
for the one empty string (`l3wtransformer/l3wtransformer.py` 173–183).
The changed converter introduces a local function at 149 before the
nominated operation at 155–156.

- `tests/test_basic.py::Testl3wtransformerMethods.test_empty` (70–80)

## Mechanism-enriched group · 23 misses in six projects

### [227 · rednafi/fork-purger](screen/prism_227.json) · 2

The graph imports the package, but lacks the test calls to the async
function re-exported at `purger/__init__.py` 4. A patch supplies a response
to the awaited deletion. Only the enabled branch reaches the status check
at `purger/__main__.py` 70 inside an async context starting at 64. This
depends on the async test runner and patched method.

- `tests/test_purger.py::test_delete_forked_repo_ok` (60–89)
- `tests/test_purger.py::test_delete_forked_repo_error` (92–110)

### [242 · jon-edward/py-telegram-notifier](screen/prism_242.json) · 7

The graph records construction and separately links `Notifier.__enter__`
to `send_message` to `escape_specials`. The missing step is implicit
context entry at `telegram_notifier/__init__.py` 125–127. Setup must write
both options (test_notifier.py 17–29) and the start message must pass
39–46 before escaping at 60. The configuration test reaches this only on
its final entry. Both edited returns use calls. The one selected test has
an independent direct call to the escape helper.

- `tests/test_config.py::ConfigTest.test_should_raise_an_error_when_notifier_is_initialized_with_an_invalid_config` (52–73)
- `tests/test_notifier.py::NotifierTest.test_should_safely_send_message_to_bot_by_escaping_special_characters` (36–46)
- `tests/test_notifier.py::NotifierTest.test_should_raise_error_when_sent_message_is_empty` (48–56)
- `tests/test_notifier.py::NotifierTest.test_should_send_error_type_when_failed` (58–69)
- `tests/test_notifier.py::NotifierTest.test_should_send_error_value_when_failed` (71–82)
- `tests/test_notifier.py::NotifierTest.test_should_pass_exception_outside_of_notifier_block` (98–101)
- `tests/test_notifier.py::NotifierTest.test_should_send_description_when_succeeded` (103–112)

### [250 · and-semakin/flake8-pytestrail](screen/prism_250.json) · 2

The fixture constructs the checker, but the graph lacks delivery of
the yielded receiver to the tests. `tests/conftest.py` 10–22 copies a sample
selected by module. Exhausting `run` drives AST visitor dispatch
(`flake8_pytestrail.py` 31–43, 85–115). Single decorators with an argument
in `tests/samples/tr001.py` 10–17 and `tr003.py` 14–21 enter the changed
predicate. Duplicate decorators stop earlier.

- `tests/test_tr001.py::TestTR001.test_it_checks_file_for_tr001` (7–13)
- `tests/test_tr003.py::TestTR003.test_it_checks_file_for_tr003` (7–21)

### [257 · richard-hartmann/binfootprint](screen/prism_257.json) · 3

The graph links `dump` to `_dump`. It resolves the submodule alias in
`test_getstate` but misses the package-level call at 212 in the partial
loop. Two further paths call decorated functions. They need wrapper
dispatch and serialization of bound arguments in `binfootprint/util.py`
158–178. The state and partial checks in `binfootprint/binfootprint.py`
444–449 occur late in an if/elif chain whose first guard is unchanged.
Both cache labels are disputed because setup creates a directory at
the shelf path (148–156 in util.py) before a backend-dependent open
at `tests/test_shelve_cache.py` 25–31.

- `tests/test_binfootprint.py::test_functools_partial` (197–225)
- `tests/test_shelve_cache.py::test_shelve_cache` (34–61)
- `tests/test_shelve_cache.py::test_cache_integral` (78–95)

### [310 · nicfit/Parcyl](screen/prism_310.json) · 8

The last three tests delegate to earlier tests via recorded calls.
All eight need the fixture receiver, the copied module and a generated
launcher in a temporary directory (`tests/conftest.py` 9–31, 37–56).
The graph lacks delivery into that child process. A compatible shell and
packaging environment must reach `Setup.__call__` at `parcyl.py` 186–188.
All four recommendations are conservative matches in a different file
testing requirements.

- `tests/test_setup.py::test_default_setup_noargs` (16–18)
- `tests/test_setup.py::test_default_setup_build` (21–25)
- `tests/test_setup.py::test_default_setup_install` (28–42)
- `tests/test_setup.py::test_default_setup_sdist` (45–55)
- `tests/test_setup.py::test_default_setup_bdist` (58–71)
- `tests/test_setup.py::test_setup_bdist_name` (74–75)
- `tests/test_setup.py::test_setup_bdist_name_version` (78–80)
- `tests/test_setup.py::test_setup_sdist` (83–85)

### [320 · robhowley/lambda-warmer-py](screen/prism_320.json) · 1

The graph records decorator creation and the downstream wrapper calls.
It misses the link from the stored method call at 52 to the wrapper
created by `setUp` at 8–45. The injected client, warm flag and concurrency
of three must pass the checks at `lambdawarmer/__init__.py` 29–51 and
74–92. Even reaching the first changed assignment at 100 would leave
the loop and fake invocation at 107–114 to establish. The two selected
tests have only conservative module evidence.

- `tests/test_warmer.py::TestWarmerFanOut.test_warmer_fan_out` (47–77)

## Why whole-head has one more miss

The primary and second [source drafts](screen/annotations.json) count
`tests/test_ABC_Parameter.py::test_ABS_Parameter_deprecation` in
[257](screen/prism_257.json) as a direct edit and affected. Inside the
test the only change is a blank line between the warning context and the
nested class. Its executable syntax is identical. The observed change list
contains no edit to that test and even the shipped order omits it. All
projections therefore have 50 whole-head misses under the primary draft.
The predeclared unchanged population excludes this row along with the other
14 direct edits. This discrepancy deserves human review. No label, population
or score was changed after prediction.

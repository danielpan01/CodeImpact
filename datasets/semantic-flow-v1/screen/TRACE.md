# Prospective source review

[Protocol](PROTOCOL.md) · [ordered pins](frame.json) · [decisions](search.json) · [definition labels and operation witnesses](annotations.json)

These are agent drafts. Independent human review is pending. No recommendation
or score entered this review. All source was read as data in bare Git stores.
The witnesses describe source paths under stated assumptions. They predict
neither runtime outcomes nor behavioral differences. No upstream checkout,
dependency install, import or execution took place.

## Selection

The 144 public repository fetches all succeeded. The depth-41 stores have
5,647 first-parent identities and 2,686 additional revisions reachable via
other parents. These 8,333 identities are disjoint across stores and did
not match earlier project data. This check cannot rule out copying or
common history beyond the observed revisions.

The ledger retains all 5,065 consecutive pair decisions. Mechanical screening
excluded 4,862. Of 203 leads, 80 were excluded in review, 105 skipped after
stopping and 18 selected. The pair limit stopped 103 histories, the lead
limit 25 and the root 16. General places filled at project 48 and enriched
places at project 91. Each selected project supplies one change. The reasons
include conflicting licenses, inserted branches without a base counterpart,
absent bypasses and uncontrolled external dependencies.

| Population | Cases | Python files per revision across cases | Head tests | Affected | Direct subset | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 8 | 150 | 212 | 33 | 0 | 173 | 6 | 0 |
| Enriched | 10 | 122 | 246 | 119 | 3 | 127 | 0 | 0 |

## Reading the labels

Count a parametrized definition once if any supported row reaches a change.
Include direct edits in the whole head. For unchanged tests, distinguish an
affected case label from evidence about a particular statement. Each case
names one bilateral changed operation, an unchanged reaching test and an
independent unchanged bypass. Other operation judgments remain unknown.
Ranges are inclusive and one-based. The provider ranges can include a
changed guard or loop without proving execution of every nested branch.

The first listed mechanism is the primary category under the protocol's
priority and quotas. Additional tags overlap. The general group has no
mechanism requirement. All selected changes have at least one listed
mechanism, so the residual ordinary category is empty. The general group
also contains simple comparisons and a syntactic cleanup.

* The stored method in `sem_validator` is a **bypass** through a WTForms
  adapter. No case demonstrates a changed target reached only via a stored
  bound method. Returned receivers include a nested group, a PTY, an
  adapter returning itself and a newly constructed generic reader.
* The two class methods are the bookmark loader and PTY factory. The
  loader is a secondary case path. The primary membership witness uses
  a constructed object. The two broader dispatch paths select a prompt
  implementation and a pytest controller. Do not infer coverage of every
  multi-constructor factory.
* The parser examples concern typed decoder setup, SQL predicate parsing
  and schedule validation. Companion tests cover fixture deduplication,
  report deselection and mixed relations. Async includes a checker fixture
  requested by an async test, where initialization precedes its first await.
  External covers mocks, framework registration and setup contracts. It does
  not certify any specific runtime, installed version or world model.

Assume ordinary isolated setup, supported dependencies, project-relative
paths and expected framework configuration. Tests relying on CLI entry
points or nested runners assume those resolve to the pinned package. The
four cron text inputs, specification Markdown and bookmark XML are unchanged,
authenticated supplemental blobs. The six bookmark CLI add, move and
remove definitions depend on binary contents outside the permitted text
set and remain uncertain. Other CLI paths bypass wrapper equality
regardless of the contents. TypeScript expected output is inspected by
the upstream tests only after conversion, beyond the selected call.

Each linked case preserves the full supported snapshots, raw commits,
recursive Git trees, per-file SHA-256 hashes, discovery, license text and
attribution on both sides. Apache-2.0 package metadata names Marty for
`sem_bookmarks` and Caleb Hattingh for `sem_task`. The snapshots retain
the original upstream notices.

## Replay

Run `python -m scripts.semantic_screen` for offline verification. A mirror
check uses `python -m scripts.semantic_screen --mirrors DIRECTORY` with
`b01.git` through `b144.git` in frame order. Each store must be bare with
only the listed tip fetched at depth 41, without tags, replacement objects
or submodules. The mirror pass reconstructs pair decisions and accepted
captures. Human interpretation of eligibility and labels remains separate.

## [sem_graphql](sem_graphql.json) · general · pin 1

[flavors/django-graphql-extensions change](https://github.com/flavors/django-graphql-extensions/commit/ac829ef8f556a69a20fa69234b0156d982540126)
from `03cbce17b6eed6ec09a26d82a25930bf1d6c730f`, MIT.

`registration`, `external`, `receiver`

* `graphql_extensions/testcases.py` base L13–16, head L13–16
* Reaches in `tests/mixins/test_update.py::UpdateMixinTests.test_syntax_error` at head L51–53
* Bypasses in `tests/test_utils.py::UtilsTests.test_to_camel` at head L8–15

Line 52 calls self.client.execute. Under ordinary Django test setup,
GraphQLTestCase.client_class at 56 supplies GraphQLClient. Lines 45–48 delegate
to the schema call with changed keyword names even for malformed mutation text.
The utility test only converts keys.

## [sem_bookmarks](sem_bookmarks.json) · general · pin 2

[evilmarty/safari-bookmarks-cli change](https://github.com/evilmarty/safari-bookmarks-cli/commit/364eb8cd441ab4338789d15bb8b1fb73a98a3c2f)
from `cacb0d19c54f095bbe4418794a6e9068d14b481d`, Apache-2.0.

`class_factory`, `registration`, `external`, `receiver`

* `src/safaribookmarks/safaribookmarks.py` base L50, head L50
* Reaches in `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_contains` at head L146–158
* Bypasses in `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_hash` at head L110–123

The list_item row resolves the fixture by name. Its leaf at 44–50 and the
wrapper at 70–72 make the membership check at 157 iterate a wrapper. Lines 43–47
compare it through __eq__, changing the type comparison from equality to
identity. Hashing reads the node without comparing wrappers. The witnesses use
constructed objects only.

## [sem_pyyed](sem_pyyed.json) · general · pin 8

[jamesscottbrown/pyyed change](https://github.com/jamesscottbrown/pyyed/commit/fb888cb3cdad8463b0187303d67feed9f4f26653)
from `6ba9a5b7fb741a916bcfd39590cfc85187a6fb71`, BSD-3-Clause.

`returned`, `exception`, `receiver`

* `pyyed/__init__.py` base L122, head L122
* Reaches in `tests/test_pyyed.py::test_nested_graph_edges` at head L179–217
* Bypasses in `tests/test_pyyed.py::test_multiple_edges` at head L109–132

The nested graph test calls add_group on a returned group, then g3.add_edge with
nodes from sibling g2 at 205. The ancestor check at 121 fails, reaching the
changed raise syntax. Removing the f prefix need not change behavior. Root
Graph.add_edge on valid nodes bypasses Group rejection.

## [sem_head](sem_head.json) · general · pin 12

[santinic/pampy change](https://github.com/santinic/pampy/commit/4c8e6e0cabada82a5ed794f935e9a6d249d2833a)
from `47184a28bbd449309a1c37c1be784ac8fbc7f106`, MIT.

`exception`, `argument`

* `pampy/pampy.py` base L118, head L118
* Reaches in `tests/test_iterable.py::IterableTests.test_match_iterable_basic_HEAD` at head L42–44
* Bypasses in `tests/test_iterable.py::IterableTests.test_match_iterable_TAIL` at head L50–57

The [HEAD] versus [1] example reaches position zero in the padded-pair loop. The
identity check at 117 enters the changed comparison guarding MatchError.
TAIL-only patterns bypass that comparison.

## [sem_messages](sem_messages.json) · general · pin 13

[Dineshkarthik/telegram_media_downloader change](https://github.com/Dineshkarthik/telegram_media_downloader/commit/1ae4f14127f58d4b782710d8a1f9bb58758e86e9)
from `76a31e94fcb3d687d1f2cdde853e1b64a3a6b137`, MIT.

`registration`, `async`, `external`

* `media_downloader.py` base L475–477, head L475–477
* Reaches in `tests/test_media_downloader.py::MediaDownloaderTestCase.test_begin_import` at head L856–863
* Bypasses in `tests/test_media_downloader.py::MediaDownloaderTestCase.test_get_media_type` at head L725–823

Lines 856–863 patch TelegramClient with MockClient and drive async_begin_import
using the test loop. The mock start and supplied MOCK_CONF allow the changed
min_id argument at iter_messages. No live service is required. Media type
classification skips the import loop.

## [sem_keys](sem_keys.json) · general · pin 26

[zaihui/hutils change](https://github.com/zaihui/hutils/commit/4a83f74c29195e81671332158d2a46969cd2ab7f)
from `2efd5964b8f4cb4c5ded5ded18eeeb1944826274`, MIT.

`exception`, `argument`

* `hutils/unittest.py` base L276, head L276–279
* Reaches in `tests/test_unittest.py::FuncTestCaseAPITests.test_assert_same` at head L31–56
* Bypasses in `tests/test_unittest.py::FuncTestCaseAPITests.test_assert_increases` at head L16–23

The nested__object___key argument at 53 yields _key. int("key") raises
ValueError. The handler reads HUtils.key with getattr, now inside a try. The
AttributeError fallback itself need not execute. Increment assertions bypass
this lookup.

## [sem_console](sem_console.json) · general · pin 40

[soldatov-ss/thanos change](https://github.com/soldatov-ss/thanos/commit/91e5d33a46d2df066fe73098d7772d2ba5f5706b)
from `0eb00160a62266a59e57cfe0431a77d3fdb02e95`, MIT.

`exception`, `external`, `argument`

* `src/thanos/cli.py` base L119, head L119
* Reaches in `tests/test_thanos.py::TestMain.test_main_with_nonexistent_dir` at head L218–224
* Bypasses in `tests/test_thanos.py::TestGetFiles.test_get_files_empty_directory` at head L58–61

Assume the explicitly designated missing path /fake/directory at 220 is absent
in isolated test setup. main calls snap at 117. get_files in src/thanos/utils.py
at 8–9 raises FileNotFoundError, reaching the changed error output before a file
operation. The empty directory test calls get_files directly.

## [sem_expand](sem_expand.json) · general · pin 48

[CITGuru/PyInquirer change](https://github.com/CITGuru/PyInquirer/commit/bb47cd5d2add61fd9437998f4766de773c7719c7)
from `99e018ed8d366333eee088609ac4f1ad67db5fbf`, MIT.

`returned`, `class_factory`, `factory`, `registration`, `external`, `argument`

* `PyInquirer/prompts/expand.py` base L170, head L170
* Reaches in `tests/test_example_expand.py::test_with_expand` at head L26–45
* Bypasses in `tests/test_example_expand.py::test_without_expand` at head L11–23

Assume a supported PTY, pinned example on the test path and matching
prompt_toolkit event delivery. tests/helpers.py at 245–254 yields the
SimplePty.spawn class method result. examples/expand.py sets type expand,
selecting question via PyInquirer/prompt.py at 71. The d then h writes at 30–31
trigger the eager h binding at 168. The x and Enter control never sends h.

## [sem_task](sem_task.json) · enriched · pin 50

[cjrh/aiorun change](https://github.com/cjrh/aiorun/commit/bebb8b94b46b9e3ebf5c5bac32be79d9d662b8dc)
from `91364f2164b9b6371ffa32ddd2a3b0213fc79e62`, Apache-2.0.

`registration`, `async`, `external`

* `aiorun.py` base L75, head L75
* Reaches in `tests/test_posix.py::test_sigterm_enduring_create_task` at head L197–215
* Bypasses in `tests/test_posix.py::test_mutex_loop_and_use_uvloop` at head L419–424

Assume POSIX, spawn support and ordinary loop startup. The mpproc fixture at
33–57 passes the explicit process target at 204. The target drives main at 192.
All four spawn methods invoke shutdown_waits_for at 184–190, creating the proxy
task before its ok message and subsequent signal. The edit binds the task
locally. Mutually exclusive loop options reject without scheduling that proxy.

## [sem_schema](sem_schema.json) · enriched · pin 57

[hunyadi/pyopenapi change](https://github.com/hunyadi/pyopenapi/commit/5953ee85560601dce0d78fff8d93dd9cfd419334)
from `96b1e19d70d032fab1fee2db269d37289a063149`, MIT.

`registration`, `external`

* `pyopenapi/generator.py` base L639, head L659
* Reaches in `tests/test_openapi.py::TestOpenAPI.test_json` at head L108–119
* Bypasses in `tests/test_proxy.py::TestOpenAPI.test_http` at head L60–68

The setUp at 70–106 reads tests/endpoint.md and constructs Specification with
Endpoint and explicit options. pyopenapi/utility.py at 26–27 calls
Generator.generate, changing the schemas dictionary passed to Components. Assume
compatible strong_typing and writable test output. The proxy class has its own
setup and no path into generation regardless of whether its remote request
succeeds.

## [sem_fixtures](sem_fixtures.json) · enriched · pin 60

[jllorencetti/pytest-deadfixtures change](https://github.com/jllorencetti/pytest-deadfixtures/commit/36a1a0f8dadec72fe40f629752dc84c9f8c905b4)
from `5b56abb1d85344501e6981e3bd102adc28de2199`, MIT.

`external`, `registration`, `companion`

* `src/pytest_deadfixtures/plugin.py` base L176, head L176
* Reaches in `tests/test_plugin.py::test_success_exit_code_on_dead_fixtures_found` at head L31–49
* Bypasses in `tests/test_plugin.py::test_repeated_fixtures_found` at head L350–384

The pytester case creates a small module and passes --dead-fixtures at 47. With
the plugin installed, lines 71–76 wrap the session in show_dead_fixtures. Line
309 invokes get_used_fixturesdefs, changing its initial list to a dict. The
--dup-fixtures run at 381 takes the separate repeated-fixture path.

## [sem_validator](sem_validator.json) · enriched · pin 67

[life4/vaa change](https://github.com/life4/vaa/commit/bef01cd2176e90a27264e69158f0d214daece917)
from `65535c0e47fcb8d3c24716395d8b0e34482acd92`, MIT.

`stored`, `returned`, `registration`, `receiver`, `external`

* `vaa/_internal.py` base L39, head L42
* Reaches in `tests/test_simple.py::test_simple_validator` at head L62–84
* Bypasses in `tests/test_validators.py::test_valid` at head L10–19

vaa.simple is Simple via _aliases.py at 8. Lines 76–79 pass a local validator,
call the adapter on a dictionary and invoke is_valid on its return.
Simple.__call__ returns self at 32. The validator now receives data directly.
tests/validators/pre.py and post.py supply WTForms, Cerberus and PySchemes only.
In the bypass at 17–18, the WTForms row calls is_valid copied from the form’s
bound validate at vaa/_external.py:96. This is stored-method evidence on the
control side only.

## [sem_typescript](sem_typescript.json) · enriched · pin 75

[phillipdupuis/pydantic-to-typescript change](https://github.com/phillipdupuis/pydantic-to-typescript/commit/c2b747355cae2567bb50330d9283521f16ea75fa)
from `65f8aaede9dc277cd79d18cdb91c336d5537de2f`, MIT.

`exception`, `registration`, `external`, `argument`

* `pydantic2ts/cli/script.py` base L213, head L213–215
* Reaches in `tests/test_script.py::test_calling_from_python` at head L89–100
* Bypasses in `tests/test_script.py::test_error_if_json2ts_not_installed` at head L103–112

Assume the documented json2ts is on PATH, a writable temporary directory,
compatible Pydantic and no command named someCommandWhichDefinitelyDoesNotExist.
Line 90 calls run_test with call_from_python=True, forwarding to generation at
36 with the pinned single_module/input.py. The output comparison follows the
changed invocation that stores exit status. The explicit missing command stops
at 189–193. No shell or target command was run in review.

## [sem_binary](sem_binary.json) · enriched · pin 77

[AndrewSpittlemeister/bytechomp change](https://github.com/AndrewSpittlemeister/bytechomp/commit/2e29d6fa7666fe7ae146f09c4a93973c147a8bb3)
from `830dbb154fe1b01f9b27f850ce0d52436763b4b9`, MIT.

`returned`, `parser`, `argument`

* `bytechomp/data_descriptor.py` base L79–85, head L80–86
* Reaches in `tests/reader/test_reader_features.py::test_read_bytes_data` at head L143–167
* Bypasses in `tests/reader/test_reader_features.py::test_read_basic_datatypes` at head L39–103

Reader[BytesMessage]().allocate at 144 passes the dataclass to
build_data_description via bytechomp/reader.py at 55. The annotation at 140
selects the bytes branch, changing the default value expression supplied to
BasicParsingElement. BasicMessage has no annotated bytes field. This is decoder
setup before reading bytes.

## [sem_collection](sem_collection.json) · enriched · pin 84

[numirias/pytest-json-report change](https://github.com/numirias/pytest-json-report/commit/41a345307996db15ac894d9b7f9dbb4387d9ebf1)
from `c739df1abf55aae4dd6489094d10246a6fb283b6`, MIT.

`factory`, `registration`, `external`, `companion`

* `pytest_jsonreport/plugin.py` base L217–218, head L232
* Reaches in `tests/test_jsonreport.py::test_create_report` at head L23–25
* Bypasses in `tests/test_jsonreport.py::test_no_report` at head L18–20

The nested run at 24 requests --json-report. Assume compatible pytest with the
plugin installed. pytest_configure at 393–402 selects the JSONReport controller
for a non-worker run, registers it and reaches the changed make_summary call
during session finish. Without the option the hook returns before registration
at 394–395.

## [sem_parser](sem_parser.json) · enriched · pin 89

[OleksandrZhydyk/FastAPI-SQLAlchemy-Filters change](https://github.com/OleksandrZhydyk/FastAPI-SQLAlchemy-Filters/commit/53224de5d32dbd7e31bca6a9da346dde323b18d0)
from `a69f4b9d2d1c01ccbcf3591b035d0cff938fcae6`, MIT.

`async`, `registration`, `parser`, `external`, `companion`, `argument`

* `fastapi_sa_orm_filter/sa_expression_builder.py` base L30–40, head L28–41
* Reaches in `tests/test_filter.py::test_eq_with_int` at head L36–58
* Bypasses in `tests/test_filter.py::test_empty_query` at head L11–33

Assume pytest async setup with local SQLite and supported ORM versions.
tests/conftest.py at 127–128 supplies FilterCore. salary_from__eq=60 at 37
parses into a nonempty conjunction. main.py at 90–95 calls get_expressions.
Model and table selection move into the inner loop. The empty string at 12
causes an early empty filter return before constructing the expression builder.

## [sem_merchant](sem_merchant.json) · enriched · pin 90

[byBenPuls/robokassa change](https://github.com/byBenPuls/robokassa/commit/14beab318c6cbf23405f877ccd948248a5689d7b)
from `7603fc0a0b5b099c542bd9fe62ae48abfde95b26`, MIT.

`async`, `registration`, `external`

* `robokassa/merchant.py` base L18, head L18
* Reaches in `tests/test_merchant.py::test_get_state_success` at head L54–67
* Bypasses in `tests/test_types.py::test_payment_state_enum` at head L74–75

The async test at 55 uses the checker fixture at 11–15, constructing
OperationStateChecker with local arguments. The namespace assignment precedes
the mocked HTTP and XML paths. The separate payment state test only inspects the
enum. This witness does not establish reach of the separate unexpected-code
exception change.

## [sem_cron](sem_cron.json) · enriched · pin 91

[wachawo/checkcrontab change](https://github.com/wachawo/checkcrontab/commit/607308934f7f968b666ca55e3d233352eb02f4e1)
from `8e1a78d02c5270dc0437b5767db0ee0033377f7f`, MIT.

`parser`, `external`, `argument`

* `checkcrontab/checker.py` base L167–174, head L165–174
* Reaches in `test_main.py::test_valid_system_crontab_line` at head L226–230
* Bypasses in `test_main.py::test_valid_user_crontab_line` at head L176–180

Assume POSIX. The complete system line with root at 228–229 enters check_user
via check_line at 362. Its validation chain now includes the Windows guard that
formerly preceded the chain. No account lookup is required before that guard.
The user line at 179 selects the separate command-only path.

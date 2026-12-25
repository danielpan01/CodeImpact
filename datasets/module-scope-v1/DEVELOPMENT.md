# What the historical module paths leave open

This review starts from the unchanged, draft-unaffected picks in the
[#169 combined order](../http-dispatch-v1/first-result.json), before any
new filtering. Source was read as data. Each unit is a test definition,
even when marks or inheritance can produce multiple runtime invocations.
Line numbers are inclusive, base → head, with a single range where shared.
Paths are relative to the named [source capture](../http-dispatch-v1/INVENTORY.md)
or to its indicated production directory. See the [path index](PATHS.md), [guide](GUIDE.md) and
[first result](first-result.json) for the machine-readable inventory and
measurements. The examples below supply the decisions that a shortest
path alone cannot justify.

| Development population | Production module | Companion test module | Other | Total |
| --- | ---: | ---: | ---: | ---: |
| 11 historical regression pairs | 135 | 23 | 0 | 158 |
| Six former HTTP holdouts | 127 | 2 | 1 | 130 |
| Earlier HTTP development pair with draft negatives, Rtry | 0 | 33 | 0 | 33 |

All 321 selected paths have evidence in both revisions. This describes
the recorded edges. It says nothing about the filter taking effect,
the order of fixture calls, or whether an edited statement executes.
In particular, a companion-module path can coexist with a production
call. Derived Humanize views are repeated observations, excluded from
these counts. These cases are all development data.

## First two HTTP investigations

### [Scrape.do](../http-dispatch-v1/screen/group-b/scrapedo_hooks.json) · 46

All paths end at `src/scrape_do/exceptions.py::<module>`. The edit
changes the docstring of `RotatedSessionError` at 216–248 → 216–238
and removes RID and session parameters and writes from its constructor
at 234–248 → 230–238. Importing the module builds the changed class.
Treating this as a dormant method-body change would miss both the
class namespace and the changed callable interface.

* In `tests/unit/models/`, `test_browser_actions.py:4` (2),
  `test_parameters.py:8` (17), `test_request.py:3` (10) and
  `test_response.py:5` (13) load `src/scrape_do/models/__init__.py:38`.
  Its response re-export loads `models/response.py:32–40`, which imports
  seven **other** exception types. Validation, construction, parsing
  and `raise_for_status` (775–890, including the success exit at 808)
  have no rotation branch. Parameter rows include country sets at
  `test_parameters.py:229,282`. These are collection-time reads.
* The four in `tests/unit/test_exceptions.py` import the changed class
  explicitly at 3–12. The calls at 46 and 74 construct
  `APIResponseError` and `TargetError` (classes at 131–179 and 51–103).
  The routing tests at 100–121 and 124–142 exercise response mapping.
  Marks at 19, 54 and 86 register cases. The sibling
  `tests/unit/test_exceptions.py::test_rotated_session_error_init`
  at 145–169 → 145–164 actually constructs the edited exception at
  153 → 154. Its direct edit is separate.
* Another path into **both** changed modules precedes any test.
  `tests/conftest.py:6,9–10` loads models and registers `make_request`.
  `tests/unit/conftest.py:8–10` imports the client, whose
  `client.py:52 → 53` imports the exception. Head adds the
  `SyncClientEventHooks` class at 68. Unit fixtures at 13, 24, 83
  and 111–129 supply URL, payload, headers or a response factory as
  requested. None of these 46 requests the mocked client, environment
  or sleep fixtures. Client execution could reach the former
  `_enforce_session_state` at 321 → 645–709, raising at 699.
  Head checks the validator at 432 and raises at 433. Registration
  of a fixture does not imply such a call. The edited integration
  conftest lives outside this unit subtree.

### [Politeclient](../http-dispatch-v1/screen/group-b/polite_headers.json) · 36

Under `src/politeclient/`, package imports at `__init__.py:18–28`
reach cache, client, pagination and both edited dependencies.
`ratelimit.py` moves a local math import (60) to module scope (14),
changes validation in `RateLimit` (23–62 → 24–63) and changes
`TokenBucket` (65–131 → 66–147), including acquisition at
118–119 → 129–135. `retry.py` adds a math import at 17, adds
`RetryPolicy.__post_init__` at 57–64, changes delay calculation at
66 → 76–82 and changes seconds parsing at 103–107 → 119–131.
The changed class creation and import surface already prevent a
body-only conclusion. Head adds `tests/test_adversarial.py:1–203`.

* Of 25 cache picks, 23 end at the rate-limit module, including the
  local package import at `tests/test_cache.py:373`. One ends at the
  retry module via a credential helper import. The test file imports
  package and cache at 10–11. Disk operations can call
  `cache.py:327` → `server_freshness` at 129–159. Missing headers,
  no-cache and explicit max-age can avoid the date parser. A concrete
  alternate to the rate-limit fallback is
  `tests/test_cache.py::test_expires_caps_a_longer_local_ttl` at
  252–258. Its `set` call at 256 passes a past date through 327,
  158 and 125 to `retry.py::parse_retry_after` (94–118 → 110–142).
* The **one resolved** pick is
  `tests/test_cache.py::test_server_freshness_reads_max_age_expires_and_age`
  (225–240). Past and future dates at 237 and 240 reach the same
  parser. The digit string at 238 exits in `cache.py:122–124`.
  Dates encounter the changed numeric dispatch before the date arm.
  An unchanged expected lifetime cannot exclude that dependency.
* The remaining 11 rate-limit paths begin in `tests/test_logging.py:12–13`
  (3), `tests/test_pagination.py:7` (6) and `tests/test_package.py:7`
  (2). They exercise logger setup, local page callbacks and export
  metadata. The logger fixture at 22–23 is requested. The mock server
  at `tests/conftest.py:155–156` is opt-in. The package test at
  14–16 directly observes exported names. These paths need separate
  package and fixture analysis even without a limiter invocation.

## Historical regression families

### [Riprova](../retry-cells-v1/riprova_timeout.json) · 47 production

`riprova/__init__.py:2–8` imports the retry builder, sync retrier,
strategies and async retrier. `retry.py:3–10` also imports constants
and conditionally the async retrier. Head adds the executable
`sys.version_info` comparison in `constants.py:7`, imports its result
in `async_retrier.py:9`, changes the class docstring at 50–51 → 52–53
and selects whether to pass an event loop to `asyncio.wait_for` at
269–273 → 271–281. This adds a binding and a dependency during import.
Rejecting one constructor argument cannot erase either. In both
revisions `tests/conftest.py:4–10` installs an autouse session fixture
which tries two providers of `MagicMock`.

* Seven end at constants. `tests/constants_test.py:2,5` inspects
  the error constants. In `tests/async_retrier_test.py:4–15`,
  version-dependent import and coroutine fixture registration precede
  four tests (40, 51, 71, 202). The constructors enter 106–143 →
  108–145. Invalid timeouts at 73,75 fail validation at 116–118 →
  118–120. Valid construction can obtain the loop. The timeout query
  uses inherited `retrier.py:196–209`. None of the four awaits
  `AsyncRetrier.run` (240–273 → 242–281). The two sync tests in
  `tests/retry_test.py:21–39,41–51` do call the wrapped function,
  selecting `Retrier` by `retry.py:112–114`, constructing it at
  122–126 and calling its `run` at 129.
* Forty end at the async module through package initialization.
  The sync retrier tests (13) exercise the separate
  `retrier.py:118–152,196–209,250–303`, context managers and callbacks.
  Backoff (2), error filters (7), exceptions (4) and constant,
  exponential and Fibonacci strategies (5, 4, 5) use their own
  constructors, policy and error helpers. Their common import
  also reaches constants. No async dispatch follows merely from
  exporting `AsyncRetrier`.

### [Cachetools](../formatter-exports-v1/cachetools_locked.json) · 12 production

This is a genuine nested body change. `cachetools/decorators.py`
changes locked writes at 37–42 and 81–86 to prefer an existing
value via `setdefault`. `cachetools/func.py:67–72` makes the same
change in a different wrapper. The common package re-export at
`cachetools/__init__.py:4` loads the two factories from decorators.
The package does not import the second wrapper there. Import-time
equivalence of the factory definitions still leaves the choices of
wrapper, receiver and cache to resolve.

* Eight `tests/test_method.py` picks import the factories at 4.
  Class definition applies decorators at 13, 19 and 36, including
  the locked sibling even during collection of unlocked tests. Seven
  use `Cached` with omitted lock, selecting 53–68. The eighth,
  `tests/test_method.py::CachedMethodTest.test_locked_nocache`
  (152–159), constructs `Locked(None)` and invokes the locked wrapper,
  whose cache check returns at 72–73. Compare the **affected**
  `tests/test_method.py::CachedMethodTest.test_locked_nospace`
  (161–168). A zero-capacity cache is still a cache, so a miss reaches
  the edited write. Its draft-unaffected sibling `test_nospace` uses
  the unlocked decorator.
* Four `tests/test_wrapper.py` picks import the package and keys at
  3–4. `DecoratorTestMixin.test_decorator` and
  `DecoratorTestMixin.test_decorator_typed` call `cached` at 21 and 50.
  `CacheWrapperTest.test_zero_size_cache_decorator` calls it at 110.
  All omit lock, so 12–27 precede the edited branch. Mixin methods
  can dispatch to different cache factories. In
  `tests/test_wrapper.py::NoneWrapperTest.test_decorator` (151–157)
  the literal `None` at 152 selects 12–14 before lock selection.
  The assertions also inspect `__wrapped__` and call the result.
  A filter needs to establish those choices in both revisions,
  including descriptor binding and decorator execution.

### [Humanize](../test-package-alias-v1/humanize_private.json) · 31 production

All five test modules load the package. In `src/humanize/__init__.py:5–26`
the imports run through filesize, i18n, lists, number, time and the version
binding. The edits change which names are bound at initialization.
`i18n.py:7–8` replaces the typing import with a false guard value,
`lists.py:5 → 5–7` guards `Any`, and `number.py:6–23` moves imports
and a type alias under a guard or into formatter bodies. In
`time.py:8–18 → 8–20`, the child still imports the translations and
`intcomma`. It loses runtime typing and collections bindings and
defines a false guard for `Iterable` and `Any`. The missing generated
version provider in the capture and the changed module dictionaries
make a general initialization argument unsafe.

* Eleven end at i18n. Four explicitly reach `activate` at 57.
  Five exercise locale-path selection under altered module metadata.
  One each from `tests/test_filesize.py:8` and
  `tests/test_lists.py:5` reaches the package re-exports.
  Patching a module namespace and observing translation output are
  separate dependencies. Counting only the selected guard would miss
  both.
* Six end at number via `tests/test_number.py:10–11`. These exercise
  number words, clamp, fractions and ordinals. Local regex imports
  at head 168 and 434 are execution-time dependencies of their
  respective formatters. Package exposure alone does not establish
  either call.
* Fourteen end at time, including two locale tests that import the
  package in `tests/test_i18n.py:11` and twelve tests in
  `tests/test_time.py`. Time formatting can enter the annotated
  helpers at 330, 371, 404 and 433, call `_date_and_delta` at 254
  or 521, translate units and, depending on the interval, call
  `intcomma` at 220 or 601. A short interval can skip grouping
  while still requiring translation. Class creation binds the
  comparison method at 40 → 42 and applies the ordering decorator
  at 29 → 31.

#### The inherited evidence loss

`tests/test_time.py::test_date_and_delta` (61–73) has no fixture,
mark or parameter. The module imports `humanize` and its child at
11–12 and freezes constants separately at 28–34. The loop at 68–70
passes integers, dates and durations, followed by a nonnumeric string
at 73. Both sites resolve directly to
`src/humanize/time.py::_date_and_delta` (65–87 → 67–87). Its
annotations change from qualified to unqualified `Any`, postponed
at line 6. The keyword-only default remains `None`. The identical
body at 68–87 calls `_now` at 73 (46–47 → 48–49) and, on success,
`_abs_timedelta` at 87 (50–62 → 52–64). The invalid string exits
at 85–86. No annotation metadata is read by these calls or the
comparison helpers at 49–55. See the [full binding audit](../guarded-typing-v1/TRACE.md).

| #169 draft observation | Shipped | Combined |
| --- | --- | --- |
| `humanize_private`, original pair | Resolved, 1 edge, 83, rank 1 | Conservative, 2 edges, 40, rank 16 |
| `init_companions`, projected pair | Resolved, 1 edge, 83, rank 1 | Conservative, 2 edges, 40, rank 12 |

The [projection](../../scripts/initialization_controls.py) holds
`i18n.py` at base in the head. Both observed losses remain even
though this removes the i18n edit. The original call edge survives
in the longer path, which continues to `time.py::<module>` after
the definition-level annotation edit ceases to be the terminal
change. This distinction matters for a repair. Restoring the precise
target, the score, and the ordering have different consequences.
Both draft judgments are unaffected. Both combined orders put
the draft-affected `tests/test_i18n.py::test_intcomma` first.
Restoring the old first pick would displace it at budget one.
Keep the original observations above when scoring a repair separately
in the [current evaluation](GUIDE.md).

### Backoff · 9 production and 18 companion

* [Limits](../retry-wrappers-v1/backoff_limits.json). The single
  `tests/test_jitter.py:2` pick and eight `tests/test_wait_gen.py:2`
  picks call jitter and wait generators. They import
  `backoff/__init__.py:18–20`. The initializer changes
  `__version__` at 32 and removes the old version-dependent warning
  at 35–40. It imports `_decorator.py`, whose sync import at 15
  becomes an eager async and sync import at 13. This also changes
  the route to `_common.py`. Calling a wait generator alone does
  not reach the changed nonlocal limit calculations in
  `_sync.py:30–33,80–83 → 30–32,79–81`. The import changes are
  sufficient reason to keep the package dependency open.
* [Give-up](../returned-wrappers-v1/backoff_giveup.json). Nine paths
  stop at each of `tests/test_backoff.py` and
  `tests/test_backoff_async.py`. Head parameterizes sibling
  `test_on_exception_giveup` at 263–297 and 238–272, respectively,
  adding both boolean choices. Base has the single tests at
  263–292 and 238–267. Collection runs these marks, including
  the async mark. Import sites 13 and 4 also reach
  `backoff/__init__.py:15` and `_decorator.py::on_exception`
  (123–218 → 123–222). The new argument controls re-raise or
  return at `_sync.py:118 → 118–120` and
  `_async.py:162 → 162–164`. The 18 unchanged tests instead use
  `on_predicate` at 27–120 and predicate wrappers at 23–78
  or 40–113. Even
  `tests/test_backoff_async.py::test_on_exception_coro_cancelling`
  (595–615 → 600–620) requests `event_loop` and actually decorates
  with `on_predicate` at 598 → 603. A companion exclusion still
  needs to account for marks, imported handlers and fixture behavior.

### Tomli and Tomli-W · 36 production

* [Read](../postponed-imports-v1/tomli_load.json) (13).
  `tests/test_data.py:9`, `test_error.py:7` and `test_misc.py:12`
  use `tests/__init__.py:9` → `src/tomli/__init__.py:8–11` →
  `_parser.py`. The package even assigns the exception's module
  name, observed by `tests/test_error.py::TestError.test_module_name`
  at 42. The parser changes the imported typing name at 10 and
  the file argument annotation at 57. Two explicit calls at
  `tests/test_misc.py:24,35` pass binary or text handles to
  `load`. Other tests exercise `loads` at 69, data sets, error
  representation and copying. Postponement at 5 leaves the new
  runtime import binding observable.
* [Write](../annotation-impact-v1/holdout/tomli_io.json) (22).
  `src/tomli_w/__init__.py:4` re-exports both functions. The same
  typing substitution changes `_writer.py:8,30`, with postponement
  at 1. `tests/test_write_file.py::test_dump` (4,8) uses
  `tmp_path` and calls the annotated file writer at 29–34. The
  other 21 cover profiler, invalid input, style, types and valid
  cases through `dumps` at 37–39, including parameter registration
  at `tests/test_valid.py:19,48`. Both functions enter the chunk
  generator. The changed import remains on both routes.
* [Mapping](../annotation-impact-v1/holdout/tomli_mapping.json) (1).
  `tests/test_style.py::test_empty_doc` (24–25) calls
  `tomli_w.dumps({})`. `_writer.py:37–39` advances the generator
  at 48–82. Empty iteration at 58 bypasses the new mapping test at
  59, table formatting at 100 and array classification at
  191 → 191–193. The caller **enters** a definition whose postponed
  annotation changed. Header changes at 30, 37, 115 and 195 → 197
  need their own metadata proof in addition to the empty iteration.

### [Aioretry](../async-dispatch-v1/aioretry_policy.json) · 4 companion

`test/test_aioretry.py:4` loads `aioretry/__init__.py:3–9`.
Head adds helpers and an awaitable class at 13–27, extends the
async test at 14–22 → 31–61 and changes import-time typing aliases
in `aioretry/retry.py:7,69–70,83 → 7,69–72,85`. Three marked
success tests (26–32, 36–45, 69–81 → 65–71, 75–84, 108–120)
drive a wrapper and return through `perform` at 112 → 114 before
the changed exception-handler policy logic at 120 → 122–128.
`test/test_aioretry.py::test_error_usage` (160–169 → 199–208)
provides a string policy without a receiver. Argument binding at
181 → 189 calls `get_method`, raising at 149 → 157 before
`perform`. This leaves the alias and collection changes unresolved.

### [Termcolor](../annotation-impact-v1/holdout/termcolor_rgb.json) · 1 companion

`tests/test_termcolor.py::test_environment_variables` (241–259 →
245–263) uses parameter rows and `monkeypatch` after
`setup_module` clears environment keys at 20–26. It calls
`src/termcolor/termcolor.py::_can_do_colour` (91–123) at 257 → 261.
That helper is upstream of the RGB formatting branch. The import
at 7 reaches package exports at `__init__.py:5`, including changed
`colored` and `cprint` signatures and RGB handling at 158–163 →
163–175. The demonstration entry point also changes. The first
companion obstacle is the changed helper annotation and newly
registered RGB cases at head 82–83 and 117–118. An unchanged helper
call alone does not establish collection independence.

## Remaining former HTTP holdouts

### [Dagflow](../http-dispatch-v1/screen/group-b/dagflow_jitter.json) · 16 production

Under `src/dagflow/`, `__init__.py:19–22` imports executor, graph,
task and workflow. The executor also imports task at 23.
`task.py` adds a random import at 12 and a jitter field at 35
to the dataclass created at 21–22 → 22–23. Head validates at
45–46 and draws randomness in delay at 50–51 (base 44), even for
zero jitter. `Task` registers the policy factory at 57 → 64.
Registration does not call that factory. Workflow options at head
`workflow.py:76,92,106` flow to the policy constructor at
`task.py:145 → 155–160`. Head adds four tests in
`tests/test_workflow.py:167–187`.

Twelve graph definitions import from the package at
`tests/test_graph.py:3`. The diamond fixture at 6–13 supplies a
graph to some of them. Four CLI definitions import at
`tests/test_cli.py:7` → `cli.py:14–19`. Three exercise parameter
or spec parsing (22, 56), including marked invalid inputs.
`tests/test_cli.py::test_errors_exit_with_code_2` (108–110) uses
`tmp_path` and `capsys`. Its missing file goes through
`cli.py:200–207,123,34–40` and fails before loading a workflow.
The decorated workflow at `tests/test_cli.py:9` onward is source
text for the unrequested `wf_file` fixture at 31–32. The edited
dataclass and import still execute during package initialization.

### [DB Retry](../http-dispatch-v1/screen/group-b/db_reason.json) · 17 production

`db_retry/__init__.py:1–4` eagerly exposes connection, DSN, retry
and transaction helpers. `retry.py:8 → 8–9` replaces the predicate
import with metrics and classification imports, creates a new
default recorder at the function boundary (head 40) and replaces
the failure decision at 55 → 51–61. Import executes
`retriable.py:5–9 → 5–10`, replacing the tuple literal with a
reason mapping and derived tuple. It also loads the new
`metrics/__init__.py:1–19`, including logger acquisition at 8.
Optional exporter modules exist separately. The new eager import
and default binding are blockers before any failed transaction.

Five `tests/test_dsn.py` definitions use package imports at 7–8,
`dsn.py:8–34` and `connections.py:39–53`. Twelve in
`tests/test_transaction.py` import at 11, register transaction
fixtures at 23–32 and exercise `transaction.py:8–46`. Engine,
connection-killing and lost-connection fixtures at
`tests/conftest.py:11–17,20–44,47–50` include explicit use via
marks at 71, 87 and 115 in the transaction tests. Those real
failure paths use transaction recovery. They do not imply entry
into the `postgres_retry` decorator or its metrics handler.

### [Google Maps](../http-dispatch-v1/screen/group-b/maps_quota.json) · 13 production

`googlemaps/__init__.py:20` imports `client.py`. The head adds
math and sys at 34–35, changes constructor defaults at 55 → 57,
computes the quota at 172–175 → 179–198 and uses it at 306 → 329.
It also imports a new address-validation endpoint at 428 and
registers it on `Client` by calling `make_api_method` at 472.
Registration is an eager write to an exported class.

Eleven `ConvertTest` methods use conversion helpers imported at
`tests/test_convert.py:24`. Importing the child initializes the
package. Two `ClientTest` methods use the client module imported at
`tests/test_client.py:27–30` and call helpers directly. Line 46
reaches `urlencode_params` at 469 → 493, and 126 reaches
`sign_hmac` at 451 → 475. Neither call constructs a client.
These are unittest cases, with the client suite inheriting
`tests/__init__.py:24`. Calling an unchanged helper does not
exclude import-time registration.

### [ToolOps](../http-dispatch-v1/screen/group-b/toolops_retry.json) · 2 companion

Head `tests/test_backends.py:39` adds an import of
`parse_mysql_dsn`, alongside cache imports at 24–37 → 25–38.
The added backend tests at 606–699 include async marks.
Package exports in `toolops/__init__.py:17–40` load cache, decorators,
middleware and observability. The broad edit includes lazy backend
initialization, copy and JSON helpers in `cache/base.py:63–97`,
semantic flags and a changed retry handler in
`middlewares.py:293–294 → 309–310`. A direct retry invocation is
unnecessary for these dependencies. The autouse fixture
`tests/conftest.py:19–46` imports these globals, clears circuit
breakers, replaces manager state and resets metrics around each test.

* `tests/test_backends.py::test_cache_entry_serialization`
  (259–274 → 261–276) uses `CacheEntry.create`, `payload` and
  `from_payload` in `toolops/cache/base.py:155–189,111–125,192–238`
  → 192–226,148–162,229–275. These paths need separate analysis
  from new persistence checks.
* `tests/test_backends.py::test_semantic_cache_edge_cases`
  (476–501 → 478–503) constructs the semantic cache at
  `cache/semantic.py:107–126 → 111–130`, awaits empty-tag
  invalidation at 290–311 → 304–325 and deliberately changes
  `sys.modules` for optional embedder imports. The new class flag
  at 109, import manipulation and global fixture prevent treating
  this as an isolated test-body edit.

## Earlier HTTP development example

[Rtry](../http-dispatch-v1/screen/group-a/rtry_context.json) adds
33 companion endpoints outside the two main totals. Both revisions
use unittest. The test-package imports and test modules themselves
change. Head imports `TimeoutProxy` at `tests/test_timeout.py:7`
and adds tests at 69–101 and 287–302. The package initializes the
scheduler and partials at `rtry/__init__.py:13–15 → 11–13`.

The 32 `tests/test_retry.py` cases include early validation,
metadata reads and ordinary decorated calls. For example
`tests/test_retry.py::TestRetry.test_single_attempt` (32–35)
uses a mock with no timeout and selects the ordinary branch at
`rtry/_retry.py:68 → 74`. In
`tests/test_timeout.py::TestTimeout.test_wraps` (11–16) the
decorator is constructed, but the test inspects the wrapper
without invoking it. Entry would use `_timeout.py:24–27 → 50–53`
and, for a positive timeout, the scheduler at
`_scheduler.py:26–27 → 28`, now using the remaining-time method
at 24–25. The new proxy class at `_timeout.py:12–22`, public
type exports and changed import bindings make exclusion on the
basis of deferred context entry alone unsafe.

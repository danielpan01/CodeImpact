# Where the earlier recommendations stop

These are **development** findings. All 483 changes had been observed
before Horizon. Counts below use unchanged definitions at full budget
and the original draft judgments. A definition can recur across changes
and projections. No upstream project ran. An affected label concerns
source reach under the stated assumptions. It cannot establish a failure.

Run `make evaluate-horizon-development` for the local records.
`reports/horizon-development-audit.json` lists case IDs, repositories,
individual errors, direct labels, conditional additions and review burden.
In `reports/horizon-development.json`, follow the same ID to `labels`,
`orders`, `categories`, `changes`, `decisions` and `audits`. For the
original path, join `reference.reference.witnesses[test].evidence_edges`
to `reference.reference.edges` in order. All 16 new removals had an
original witness on both sides. The [development replay](../../scripts/horizon_inputs.py)
accepted the per-side source checks and graph reconstruction for each
one before scoring. Shared syntax primitives still allow correlated
errors. This check provides no independent human adjudication.
The source review below explains where a route needs another fact.
A hypothesis about an unmodeled
route carries no authority to add or remove a recommendation.

## Reconstructing the gap

| Earlier stratum | Order | Affected picked | Unnecessary | Missed | Uncertain picked | Empty queues |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 460 | Safe Runner | 1,098 | 627 | 54 | 396 | 31 |
| 460 | Atlas | 1,098 | 618 | 54 | 396 | 31 |
| 460 | Atlas with scenarios | 1,138 | 618 | 14 | 396 | 28 |
| 460 | Horizon source | 1,098 | 604 | 54 | 396 | 33 |
| 460 | Horizon with scenarios | 1,138 | 604 | 14 | 396 | 30 |
| 23 | All 25 earlier alternatives | 43 | 47 | 31 | 5 | 8 |
| 23 | Horizon source | 50 | 45 | 24 | 5 | 6 |
| 23 | Horizon with scenarios | 71 | 45 | 3 | 5 | 2 |

The 23 embedded reference records match the [Atlas first observation](../atlas-v1/fresh-first.json).
Each has 25 identical orders. The eight empty queues account for every
unchanged miss there. Sorting alone could reach none. On the 460,
Atlas removed nine Paprika picks, recovered zero additional affected
definitions without scenarios and added 40 under four contracts.
The [unsafe package exclusion](../atlas-v1/REVIEW.md) was a separate
authored probe. The [rejected ranking](../atlas-v1/RANKING.md) displaced
affected tests in `life_feed` and `humanize_private`. Both findings stand.

The common bottleneck was evidence about execution. An import can
initialize several providers. A registered callback still needs a caller.
A named fixture still needs a selected runner. Even a resolved call may
raise before the edit. The original positive and negative rules depended
on combinations of facts that the new projects rarely shared. A second
walk of a graph that omits a namespace write cannot establish its absence.
The [Horizon contracts](CONTRACTS.md) therefore separate binding, delivery,
expression reach and closure of alternative paths. The source order keeps
inherited assumptions. The scenario union combines separate hypothetical
runs. Each scenario needs its own environment checks.

## The eight earlier empty queues

| Development case | Added by source | Additional under scenarios | Decisive evidence and control |
| --- | ---: | ---: | --- |
| [Diana](../atlas-v1/screen/atlas_inject.json) | 6 | 0 | The fixture returns an injector. A nonempty captured mapping and an actual wrapper call enter `diana/injector.py` 142 in both revisions. The base reads the dependency there, the head tests for a keyword override. Duplicate registration alone stops earlier. |
| [Banking](../atlas-v1/screen/atlas_limits.json) | 1 | 0 | `test_utils.py` 3 imports the password function. The first assertion at 50 supplies a nonempty literal. `utils.py` 9 imports public constants from `consts.py` 18 without binding the module name. The first length check reaches the lookup at 152. The qualified base lookup can fail before comparison. Head reads the bare value 8. No claim extends to the second threshold or the name test. |
| [Crinkle](../atlas-v1/screen/atlas_processor.json) | 0 | 5 | Under `pydantic-v2-construction-v1`, the bound factory creates the inner function at `crinkle/flow.py` 48–52. Its eager return annotation changes from `None` to a union. Mere construction, manual registration and later async processing are separate events. |
| [Copie](DRIVER.md#reach-and-controls) | 0 | 9 | Three direct requests and six generated consumers require installed activation, one eligible YAML file, the required key and an actual copy call at plugin lines 83–89 → 83–90. Missing the key stops first. |
| [Freezer](DRIVER.md#reach-and-controls) | 0 | 4 | The selected nested run supplies three explicit requests and one marker-driven request. The freeze call at 18 → 15 precedes yield. An unmarked control requests no fixture. |
| [Testconfig](DRIVER.md#reach-and-controls) | 0 | 3 | Nested configuration chooses a verified file and loader. JSON 117 → 119, Python 109 → 110–111 and YAML 79 → 79–81 cover opening expressions. Default INI stays separate. |
| [Mimicbot](../atlas-v1/screen/atlas_preprocess.json) | 0 | 0 | Two unresolved CLI deliveries. Both inputs are visible. |
| [Monitus](../atlas-v1/screen/atlas_forbidden.json) | 0 | 0 | One unresolved middleware delivery. The edited guard exists only in head. |

**Mimicbot.** In `tests/test_preprocess.py` 16–42 the fixture initializes
`tmp_path/config.ini` and writes eight messages and one matching member
under `data/test_server/test_session`. Both tests select the same author.
Lines 47–59 set length 6 and an empty window. Lines 70–82 set length 2
and window 6. Both invoke `preprocess` with explicit session and app paths.
The first missing proof is successful startup and command dispatch.
Registration at `mimicbot/cli.py` 419–441 evaluates a session default
even with explicit options. `utils.py` 68–79 and 99–103 consult ambient
configuration. The runner must accept the supplied path objects and
`path_verifier` must find the session without prompting.

Next, CLI lines 444–451 require a successful clean. The string transforms
and reversal in `mimicbot_chat/utils.py` 11–94 contain no row deletion.
With ordinary CSV round trips, `data_preprocessing.py` 18–27 and 32–58
would reload eight rows and locate the member. Both slices start at six,
leaving two candidate comparisons per test at line 58. Base converts the
member ID to an integer, head uses it directly. File writes, parser types,
iteration and success of the first body before the next comparison remain
obligations. The inline data alone cannot discharge them.

**Monitus.** First establish selected Django settings, app initialization
and the test database. `tests/settings.py` 1–19 sets debug false and
installs the response wrapper, sessions and authentication. In
`tests/test_ middleware.py` 7–15 the user factory and forced login must
succeed. `tests/urls.py` 6–7 and 36–41 map the GET to a literal 403.
The other views create ordinary 200 responses. Middleware must return
the 403 unchanged through `get_response`, with the request user present.
Only then can `monitus/middleware.py` 13–15 lead to the **head-only**
authentication guard at 16. An authenticated request can reach that
guard and skip the new anonymous mail branch at 17–22. The direct logout
test is separate. Mail assertions cannot prove startup or dispatch.

## All 47 earlier panel false positives

[Stable IDs and uncertain controls](../atlas-v1/FRESH.md#exact-remaining-false-positives-and-unknowns)
· [Source dossiers](../atlas-v1/TRANSFER.md#all-47-unchanged-false-positives).
The columns count original conservative and resolved witnesses. The last
column gives the maximum supported by the current bilateral checks and
the observed reduction against Atlas. Zero means the complete proof is
missing. It places no limit on future work.

| Case | Conservative | Resolved | Changed operations, competing routes and protected controls | Supported / removed |
| --- | ---: | ---: | --- | ---: |
| [Pybenchmark](../atlas-v1/screen/atlas_profiler.json) | 9 | 0 | Eight imports and one `Node` path end at `gprofiler.py`. Separate nose setup and `profile` decoration from start, stop and context entry/exit at 116–133 → 116–134. Check optional imports and construction before discounting the ID generator. Preserve the explicit smoke run. | 0 / 0 |
| [Django subadmin](../atlas-v1/screen/atlas_admin.json) | 7 | 0 | The shared test module also changed. Prove admin registration, class setup, form action, a successful add and change permission before `subadmin/base.py` 379–380 removes URL quoting. GET, delete and change requests need separate routing, including save-as-new. | 0 / 0 |
| [Thrift](../atlas-v1/screen/atlas_padding.json) | 6 | 0 | Package imports lead to `core.py`. Follow the false option default at 18 through every wrapper, mutation and hook at head 421. Padding at 405 → 404–407 also depends on field kind and right width. Preserve all four explicit alignment callers. | 0 / 0 |
| [Flask SendGrid](../atlas-v1/screen/atlas_send.json) | 6 | 0 | Shared app setup at test 26–27 differs from local receivers at 36 and 42. Missing arguments, sender or content can stop before `flask_sendgrid.py` 70. Check API access, inherited mail construction and version assignment at 80. A client lookup precedes the patched HTTP request. Protect five sending tests. | 0 / 0 |
| [Flask WeasyPrint](../atlas-v1/screen/atlas_document.json) | 0 | 5 | Four fetcher paths and one HTML call include docstring edits. Pair the positional unpack at 134–135 → 133. The wrapper control uses keywords at test 44–45. Resolve every registered URL and redirect, including `/foo.pdf` at `tests/__init__.py` 49–51, before bypassing positional delivery. Keep `test_pdf`. | 0 / 0 |
| [Pydeco](../atlas-v1/screen/atlas_wrapped.json) | 5 | 0 | Package version and class decoration changed. Check the global wrapper registry, instance membership and wrapped marker before the class-name check at `decorator.py` 59 → 59–64. Preserve the class-decoration route and three uncertain copy, process and serialization picks. | 0 / 0 |
| [Confidence intervals](../atlas-v1/screen/atlas_variance.json) | 3 | 0 | Follow each parametrized metric, micro defaults and bootstrap choice through re-exports. Close precision, recall and both F1 edits in `takahashi_methods.py` at 88–95, 271–278, 424–426, 469–478 → 88–96, 272–280, 425–427, 470–483. Protect binary and macro callers. | 0 / 0 |
| [GPS OAuth](../atlas-v1/screen/atlas_adapter.json) | 2 | 0 | Both end at the edited test module. Separate local builders from adapter initialization at package line 100 and context construction at 85. Version reads and key construction run at import. Keep the wrapper request and both uncertain hostname checks. | 0 / 0 |
| [Good Smell](../atlas-v1/screen/atlas_join.json) | 2 | 0 | Package imports register multiple visitors. Establish visitor selection and a single list argument to a literal join before the new starred-element guard at `join_literal.py` 69. Preserve collection transformations. | 0 / 0 |
| [Animal case](../atlas-v1/screen/atlas_keys.json) | 0 | 2 | Both score-71 paths pass through `parse_keys`. The two bilateral rejections below close both comprehensions. | 2 / 2 |

In Animal case the package-relative import at `tests/test_convert_keys.py`
3 resolves to `animal_case/convert.py`. Setup at 7–32 builds literal fields.
`test_convert_dict_keys_to_camel_case` at 66 passes `type=` to a parameter
named `types`, blocking entry. In `test_invalid_option_parse_keys` at 80
the argument call runs before the assertion helper and raises at 55–56.
Neither path can enter either changed comprehension at 25 or 44 in either
revision. Keep the valid call at test 44. Its dispatcher compares the
builtin `type` at 60, a reason to avoid guessing the selected helper from
the test name. This rejection result has one real project.

## Large clusters in the older 460

The [original inventory](../atlas-v1/INVENTORY.md) starts from Safe Runner.
The table uses Atlas as the comparator. It covers every case with at least
nine unchanged false positives there, plus the related writer and
authentication cases. Counts are per change. The proof ceiling uses the
same definition as above. Preserve every unresolved recommendation.

| Case | Atlas FP | Why selection spreads and what must remain protected | Supported / removed |
| --- | ---: | --- | ---: |
| [Valideer](../batch-pipeline-v1/screen/batch_factory.json) | 52 | All end at the modified test module. Setup resets type names and parses a shared schema at 30–41. Resolve inherited setup and factory order at `base.py` 154–155 before separating the callable and class checks in `validators.py` 205–206 and 234–235. Ten affected tests share the fallback. | 0 / 0 |
| [Scrape.do](../http-dispatch-v1/screen/group-b/scrapedo_hooks.json) | 46 | 42 model tests and four exception tests import the exception provider. Account for `RotatedSessionError` 216–248 → 216–238, the deleted session checker, new hook declarations, constructor, request forwarding, retries and session validator in `client.py`. Separate integration logging and mock setup. Keep 20 affected and nine uncertain picks. | 0 / 0 |
| [Politeclient](../http-dispatch-v1/screen/group-b/polite_headers.json) | 36 | 35 conservative imports and one resolved cache expiry path. Trace default `RetryPolicy()` at client 115, its new validation, overflow and digit parsing at retry 57–64, 76–82 and 119–131. Also close rate validation, capacity, bucket construction and acquire at ratelimit 45–63, 83–86 and 119–135. Protect 49 affected calls including client-backed cache use. | 0 / 0 |
| [Rtry](../http-dispatch-v1/screen/group-a/rtry_context.json) | 33 | 32 retry and one timeout witness end at modified test modules. Package 11–13 creates a scheduler and binds two partials. Check the optional timeout factory at `_retry.py` 74, proxy exports, properties and context return in `_timeout.py` 12–53, plus remaining time, queue and cancellation at `_scheduler.py` 24–57. Preserve 50 affected tests. | 0 / 0 |
| [Humanize guard projection](../../scripts/initialization_controls.py) | 39 | `init_guard` isolates the imported typing flag replaced by false in `i18n.py` 7–9. Package imports and locale callers still enter initialization. Prove equivalent guard inputs, no module or import-cache observers, and independent thread-local setup. | 0 / 0 |
| [Humanize original](../test-package-alias-v1/humanize_private.json) and companions | 31 each | `humanize_private`, `humanize_companions` and `init_companions` share one history. The latter two isolate out the date annotation or locale guard respectively. Check list imports, number aliases, local regex imports in `intcomma` and `scientific`, enum comparison and time-helper annotations. Protect the 12 affected formatter routes per case, including locale callers. | 0 / 0 each |
| [Humanize annotation projection](../../scripts/guarded_views.py) | 15 | Only `_date_and_delta` 65–67 changes spelling of three postponed `Any` references. Fourteen module paths and a resolved call need a separate observer audit. The typing import itself is unchanged. | 0 / 0 |
| [Timezone](../argument-dispatch-v1/screen/arg_timezone.json) | 15 | All reach the decoder module. Check both parse sites at 729 and 890. The suffix edit at 547 requires length over 19 and a non-dot at offset 19. Fractional input can go through 543. Preserve three affected tests and three uncertain data-dependent callers. | 0 / 0 |
| [Tomli](../postponed-imports-v1/README.md) | 13 | Relative imports cross `tests/__init__.py` 9 and the public facade to `_parser.py` 10 and 57. Check the typing binding, ten `loads` callers, two file consumers and one exception constructor. | 13 / 13 |
| [Tomli-W](../annotation-impact-v1/holdout/tomli_io.json) | 1 | `tests/test_write_file.py::test_dump` crosses the facade to `_writer.py` 8 and 30. The writer can run without inspecting the changed header. | 1 / 1 |
| [Tomli authored module edit](../../scripts/evaluate_package_alias.py) | 12 | The same package route now changes `TOMLDecodeError.__module__` in the initializer at 11. Preserve `test_module_name`, an actual observer. A typing-only cut cannot establish absence of other observers. | 0 / 0 |
| [Colorlog](../module-scope-v1/screen/scope_color.json) | 13 | Eleven test-module paths plus example and wrapper imports. The fixture at conftest 65–80 defaults to `ColoredFormatter`. A caller at test 94 overrides it with `LevelFormatter`. Preserve that route. The new fallback constructor at 240–242 runs even when the key exists. Format dispatch at 245–246 also depends on logger state. | 0 / 0 |
| [DB Retry](../http-dispatch-v1/screen/group-b/db_reason.json) | 17 | Transaction and DSN tests share package initialization. Isolate retriable exception chains, decorator overloads and defaults, emitted reasons, optional telemetry imports and recorder exceptions. Preserve retry classification and six uncertain transaction paths. | 0 / 0 |
| [Dagflow](../http-dispatch-v1/screen/group-b/dagflow_jitter.json) | 16 | Graph and CLI imports reach task initialization. Jitter changes policy validation, random delay and task/workflow forwarding. Check dataclass defaults, factory at task 64 and decorator application before separating graph calls from constructed tasks. | 0 / 0 |
| [MLGauge](../lifecycle-flow-v1/screen/life_datasets.json) | 15 | Shared test module. Follow fixture data and prechecks through analysis 108–112 to sampling without replacement at 290–299. Protect all three string-selector paths. Explicit lists and earlier validation errors need independent checks. | 0 / 0 |
| [Maps](../http-dispatch-v1/screen/group-b/maps_quota.json) | 13 | Eleven conversions and two helpers reach client initialization. Check quota defaults, validation, queue bounds and throttling, plus new address-validation registration at 428 and 472. Preserve 82 affected and three uncertain constructor paths. | 0 / 0 |
| [Cron](../lifecycle-flow-v1/CRON.md) | 13 | Twelve resolved paths via `check_line` and one via `check_special` reach `check_user`. Establish mode, row shape, validation order and platform guard movement at 165–174. System records can enter before minute rejection. | 0 / 0 |
| [Paprika](../atlas-v1/DIAGNOSTIC.md#development-choices) | 12 | Atlas already removed nine of 21. Six benchmark and six object tests still reach `oo.py`. Separate installing the generated hash at 90 from reading the sorted attributes at 86–87. Preserve `test_hash` and all open wrapper paths. | 0 / 0 |
| [Backoff](../retry-wrappers-v1/backoff_limits.json) | 9 | Wait-generator and jitter tests share the changed initializer. Account for version and compatibility changes, async imports, logger and handler configuration and callable retry limits. Preserve actual decorated invocations. | 0 / 0 |
| [Cachetools](../formatter-exports-v1/cachetools_locked.json) | 9 | Package imports reach decorators. Separate the two locked insertions at 40 and 84 and the function wrapper at 70. The chosen cache, lock, miss and oversized-value paths matter. Retain lock-using callers. | 0 / 0 |
| [Safari bookmarks](../semantic-flow-v1/screen/sem_bookmarks.json) | 9 | CLI and object tests reach the module. Prove which operations trigger equality at 50, including implicit containment, receiver types and missing attributes. Keep collection members and six uncertain CLI picks. | 0 / 0 |
| [Firebase authentication](../atlas-v1/DIAGNOSTIC.md#authentication-paths) | 6 | User-model and class-level field reads precede token patches. Verify fixture delivery, provider and email gates, persisted lookup and missing-user handling. Protect the explicit creation test. | 0 / 0 |

In both real Tomli pairs the eager import changes from `BinaryIO` to
`IO`. The postponed file parameter changes to `IO[bytes]`. The check
accounts for the binding and facade on each side and rejects additional
edits or supported reflective observers. The original scores are 20 for
the parser routes and 30 for the writer. The [checker](../../scripts/horizon_annotations.py)
and [graph replay](../../scripts/horizon_engine.py) retain per-revision
provider and route evidence. Neither project offers an affected control
on this exact edit. Their closely related APIs leave independent transfer
unproven. A useful next partition must separately track
startup effects, exported objects, per-instance writes and subsequent
calls. One unknown decorator, default, class body, registration, dynamic
attribute, fixture or provider can invalidate a proposed withdrawal.

## Earlier misses and review cost

The [40 inherited scenario additions](../atlas-v1/CHANGES.md#added--development)
still need their original prerequisites. Serializer defaults and validation
lead 17 tests to the expression at 146 under `drf-fields-v1`. Explicit
plugin activation and setup lead four fixture and ten factory consumers
to encoding at 28 under `pytest-explicit-v1`. Application and template
initialization lead six tests to registration at 36 under
`flask-registration-v1`. First iteration, session creation and the
request prefix lead three callers to the header at 692 under
`session-first-v1`. Neither registration nor generator creation alone
establishes these routes. None gains unconditional status.

Fourteen older misses remain even with scenarios, in addition to the three
CLI and middleware misses above. [Original IDs](../atlas-v1/CHANGES.md#unchanged-misses--development--conditional)
are preserved.

| Case | Misses | First open fact and subsequent obligations |
| --- | ---: | --- |
| [SQLAlchemy filters](../semantic-flow-v1/FRESH_ERRORS.md#other-enriched-misses) | 4 | Resolve the async query fixture to the actual receiver. Check subclass delegation, joined selection and a nonempty predicate before moving model/table reads from 23–24 to loop 29–30. One erroneous relation enters the loop before rejection. |
| [OpenAPI](../semantic-flow-v1/screen/sem_schema.json) | 4 | Bind `TestOpenAPI.setUp` 70–106. The endpoint text is captured. Prove its read and specification construction, then generator delivery, tag handling at 619 and schema construction at 639 → 637–659 before each output method. |
| [Busybee](../lifecycle-flow-v1/screen/life_workers.json) | 2 | Verify earlier subtraction assertions and callback values. The first loop value 4 feeds `n/2`, and 8 feeds `n/999`. Pair division with the new integer conversion at 65 before clamping. |
| [Pressagio](../lifecycle-flow-v1/screen/life_tokens.json) | 1 | Establish setup's authenticated line read and unigram consumption. At tokenizer 480–481 a call still needs to advance past the final character at 190 before the edited append or guard at 191 → 191–195. |
| [Astypes](../lifecycle-flow-v1/screen/life_registry.json) | 1 | Bind the package directory and sorted glob to the edited handler file. The smoke test reads source at 22 before parsing. This is an input dependency distinct from dispatching any list, tuple, dict or set handler. Preserve the modified-target limit. |
| [PyInquirer](../semantic-flow-v1/FRESH_ERRORS.md#general-misses) | 1 | Bind the generated fixture to the terminal. Establish process startup, prompt selection and delivery of the second write to the help handler before the toggle at 170. |
| [Image diff](../safe-runner-v1/screen/safe_color.json) | 1 | Establish plugin collection with the custom discovery settings, then the returned fixture, equal-size RGB image writes and reload. The RGBA request at 48 must pass the mode guard at 57 before the reordered composition at 62. The matching mode can return early. |

The whole-head denominator retains two further affected omissions.
In [Simple-HOHMM](../atlas-v1/screen/atlas_learn.json) a blank line
appears at head 64 inside `TestHMMBuilder.test_build_uniform`. The
neighboring random-build test gains executable assertions. In
[Pressagio](../lifecycle-flow-v1/FRESH_ERRORS.md) a TODO comment at
base 22 disappears from `TestForwardTokenizer.test_count_characters`. Both textual edits
leave the function syntax unchanged. Four Rtry textual edits also lack a
direct syntax category but remain selected by other paths. Preserve all
six direct labels when removing direct edits before budget scoring.

Across 483 changes, nine have no unchanged definitions. Horizon source
fills two earlier queues and empties two by removing the Tomli picks,
leaving 39 empty. The scenario union leaves 32. The separate assistance
list costs 12 reviews across seven cases. Five have affected drafts
(Mimicbot, Monitus and Busybee), five unaffected and two uncertain.
They contribute zero picks. Empty queues and missing prompts cannot
establish that an omitted test is safe to skip.

## What could close the gap

On the 23, source precision moves from 43/90 to 50/95 and recall from
43/74 to 50/74. Scenarios give 71/116 and 71/74. With 50 affected picks,
80% precision permits 12 false positives, 33 fewer than observed.
Removing all five remaining resolved errors would still leave 40.

Across the mixed 483, source has 1,148 affected picks and 649 false
positives, of which 614 are conservative. At fixed recall, 80% precision
requires at least 362 fewer false positives. Even recovering all 78 misses
would require 343 fewer. Repeated projections and authored controls make
these workload counts unsuitable for forecasting new repositories.

Prioritize an explicit per-revision account of package startup, provider
identity, object use and independent setup. Test it on multiple unrelated
projects with both reaching and bypassing controls before screening a
new panel. Missing binding, branch and iteration support are implementation
gaps. Actual plugin activation, ambient settings, terminal events, database
state and external responses can remain unknown even with complete Python
syntax. Keep those conditional. A future owner-supplied record of selected
runner options and authenticated input files could test whether those
facts help without running upstream projects.

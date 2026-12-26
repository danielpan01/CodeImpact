# When a shared module stops being a dependency

These are development results against the frozen receiver experiment. The
same changes apply to the whole head and unchanged tests. Each number
counts distinct discovered definitions in one population. The seven
rows cover the requested false-positive clusters only. No labels, case
names or saved path decisions enter inference.

| Development case | Prior draft false positives | Removed | Kept | Decisive evidence |
| --- | ---: | ---: | ---: | --- |
| [batch_factory](../exported-helper-v1/FACTORY.md#the-52-retained-controls) | 52 | 0 | 52 | Inherited setup or unresolved shared policy |
| [riprova_timeout](../module-scope-v1/PATHS.md#riprova_timeout) | 47 | 41 | 6 | Passive version flag and transitive exclusion of async builders |
| [scrapedo_hooks](../module-scope-v1/PATHS.md#scrapedo_hooks) | 46 | 42 | 4 | Inactive fixture and disjoint exception bindings |
| [arg_timezone](../receiver-dispatch-v1/DECISIONS.md#arg_timezone) | 15 | 0 | 15 | Input facts without complete parsing |
| [arg_bencode](../receiver-dispatch-v1/DECISIONS.md#arg_bencode) | 6 | 5 | 1 | Companion registration **and** receiver or literal bypass |
| [scope_color](../module-scope-v1/FRESH.md#why-colorlog-keeps-13-false-positives) | 13 | 0 | 13 | Shared logging registration and fixture choice |
| [tomli_io](../module-scope-v1/PATHS.md#tomli_io) | 22 | 21 | 1 | Unobserved typing binding and postponed annotation |
| **Distinct total** | **201** | **109** | **92** | |

The linked ledgers identify the exact earlier decisions, including
every retained control. The last section lists each removal. The three
import and fixture exclusions contribute 104 distinct definitions.
The five decoder decisions need the companion and operation checks
together. Three involve fresh instances and setter use, one a scalar
and one a malformed initial token. No additive credit goes to the
companion check alone, factory diagnostics, timestamp observations
or logging diagnostics. No direct edit or precise path is removed.

## Review contract

[The entry point](../../scripts/semantic_isolation.py) examines ordinary
captured Python source and the incoming report. Source text prefilters
only choose checks. An accepted removal has distinct before and after
sites, the original test ID, a reason and both sets of reachable edge
IDs. Every outgoing dependency is traversed through the existing
[scope closure](../../scripts/scope_engine.py). A changed definition,
fixture edge, missing source, detached witness, unexplained one-sided
edge or limit stops removal. The sole authorized additional edge is
the checked import of the new version flag at its actual source range.
The event-hook analysis admits deletions in inactive clients only.
Changed clients, changed visible fixture modules and paths reaching
deleted methods stay selected.

This model assumes ordinary isolated test execution, standard collection,
normal imports and the declared external libraries behaving according to
their ordinary APIs. It cannot account for arbitrary third-party plugin
effects, unrelated test pollution, out-of-tree instrumentation or
replacement library implementations. It screens for conflicting captured
runner configuration when available. Older snapshots need the ordinary
driver assumption. Reflection, dynamic format field traversal, unknown
hooks, conflicting bindings, eager defaults and implicit class-pattern
reads are reasons to decline the relevant proof. This experiment
establishes neither collection success nor a runtime outcome.

The outer bounds are 48 files with identical path sets, 250,000 source
characters per side, 128 recommendations and 1,024 edges. Normal syntax
walks allow 32,000 nodes per side. The version proof counts changed
modules twice and identical modules once, checking the relevant package
and test roots. Unchanged text can share a parsed tree within the call.
Cold reconstruction parses both sides. No proof uses a process-wide cache.
The graph veto allows depth 12 and 256 distinct edges per traversal.
A missing or unsupported proof leaves the prior recommendation intact.
Run the [controls](../../tests/test_semantic_isolation.py) and
[adversarial regressions](../../tests/test_semantic_adversarial.py) with
`python -m pytest tests/test_semantic_isolation.py tests/test_semantic_adversarial.py`
in the project environment.

## Companion collection and ordered selection

[The collection check](../../scripts/semantic_isolation_collection.py)
admits one new ordinary test. If there is a new imported name, it must
extend an existing import without changing earlier bindings. Removing
only those two syntax nodes must restore the whole old module. Existing
uses, collisions, class construction, setup, registration, decorators,
annotations and test headers have separate checks. A positive standalone
control accepts literal assertions in simple pytest functions or direct
unittest.TestCase methods. Active class bodies, an additional fixture,
inheritance, overrides, discovery hooks or global registration defeat
that narrow standalone proof. The same comparison is reused before
the more specific decoder and factory checks.

In Valideer, `valideer/tests/test_validators.py:3` adds `wraps` to
the existing functools import. The wrapped partial and explicit
condition are inside the new method at head 550–559. The import
extension and passive header can be separated from those calls.
The [new diagnostic](../../scripts/semantic_isolation_factory.py)
reconstructs both revisions using the [ordered factory inspection](../exported-helper-v1/FACTORY.md#from-a-test-argument-to-the-first-successful-factory).
It limits the hierarchy to twelve classes with at most one level of
ordinary direct subclasses and examines up to 96 nested schema nodes
per input. Mapping keys, constructor defaults and adapting callables
are distinct from parser inputs.

* Package stars select `base.parse`, bound by `staticmethod` at
  line 28. The validation helper at 958–975 → 969–986 forwards one
  argument. The named-key lookup precedes the loop at `base.py:154–157`.
  Existing validators can return earlier. Registration inserts at
  position zero. In search order, object, heterogeneous sequence,
  homogeneous sequence, pattern and type precede condition. Required
  and optional prefix handlers follow it.
* `TestValidator.test_condition` first supplies a local function. It
  reaches `validators.py:235–236` and constructor guard 205 in both
  revisions. A callable instance and a wrapped partial require distinct
  treatment under the routine and callable predicates. Builtin classes
  in `test_int` and `test_float` stop at the type factory, lines 318–319.
  Registered names and already constructed validators need separate
  analysis. A nested value can still pass the guard. Source markers
  distinguish the decorator values in `test_adapts`, the lambda in
  `test_allof` and direct construction in `test_chainof`. Markers alone
  do not replace a witnessed call.
* **51 of the 52 controls** are inherited by
  `OptionalPropertiesTestValidator`. Its setup at 985–1000 → 996–1011
  parses `"+number"` as a value at 989 → 1000. The ordered search passes
  the condition guard before a later prefix factory accepts the value.
  This independent route survives the early type bypass. Scoring still
  counts the discovered definition once. The subclass's own
  `test_required_properties_global` also has this setup.
* The exception among the controls is
  `TestValidator.test_required_properties_global`. The subclass
  overrides it. The base and the distinct static parser binding of
  `TestValidatorModuleParse` still need a complete setup proof.
  Base setup at lines 30–45 parses a composite. Its object constructor
  reads class policy at `validators.py:646–651` and parses nested
  values. The context manager at `base.py:175–188` writes class options
  dynamically. A removal would require bounding those writes, restoration
  and named registrations for both receivers, then closing the nested
  parser paths. All ten unchanged positives and the direct addition stay.

## Unobserved bindings and shared fixtures

[Version and annotation checks](../../scripts/semantic_isolation_imports.py)
share a namespace scan. In Riprova, `constants.py:7` adds a comparison
of the ordinary `sys.version_info` tuple. Earlier names and string
templates stay identical. The head import at `async_retrier.py:9`
supplies the changed `run` branch. The constructor checks the optional
timeout at 116–118 → 118–120 and stores it or None at 127 → 129.
The wait call at 269–273 → 271–281 is inside the asynchronous operation.
The analysis propagates use of the changed class or flag through
builders for up to eight rounds. `retry.py:112–129` can select the
asynchronous class. The shared autouse fixture at `tests/conftest.py:4–10`
returns the imported mock binding. A test of the unchanged configuration
templates and forty other independent clients can be separated.
Four controls in `async_retrier_test.py` still share direct async use.
Two in `retry_test.py` still share an async-capable decorator module.
Closing those six needs finer per-invocation argument and receiver
tracking. No timing claim follows from the timeout values.

Tomli-W changes the runtime typing import and the deferred parameter
hint in `src/tomli_w/_writer.py:8,30` from `BinaryIO` to `IO[bytes]`.
The same undecorated function and parameter own the hint on both sides.
The remaining syntax matches. Sibling clients have no observed runtime
read of either typing name or the affected writer. The sole direct
writer test `tests/test_write_file.py::test_dump` stays selected.

[The typed-client check](../../scripts/semantic_isolation_typed.py)
requires an empty package initializer, explicit imports and a restricted
typing surface with the modern typing APIs already in use. In Scrape.do,
`client.py:68` defines a hook dictionary, line 235 accepts it and
line 260 stores it. Request, retry and response use appear separately
at 381, 408 and 445. Importing this module does not instantiate the
client. The visible fixture importing that class in
`tests/unit/conftest.py` is unrequested by the 42 model tests.
Their checked parameters, static methods and directly requested fixtures
are independent. An autouse fixture in the integration subtree has
different visibility. Global runner hooks would defeat that separation.
`models/response.py:32–40` imports siblings of `RotatedSessionError`.
Four controls in the modified `tests/unit/test_exceptions.py` still
share a changed class binding and test module. Their registration and
execution would require a separate proof.

## Decoder and remaining limits

[The decoder check](../../scripts/semantic_isolation_decoder.py)
reuses the stored receiver scanner, follows up to five re-exports,
visits up to 24 imported modules and checks up to 24,000 syntax nodes
per revision. It propagates active member references through getters,
setters and other methods for up to twelve rounds. A receiver escape
to an arbitrary helper invalidates the proof. The exception binding
added to `tests/test_torrent.py:9` extends the existing import.
The new `test_bogus` uses fresh calls under explicit exception checks.
Only the operation under the terminator branch can differ in the
decoder. The scalar `4:spam` finishes without that branch. An invalid
initial `u` fails first. The fresh setter controls have no route to
the reader. File creation in `test_create` still uses directory fixtures.
All six uncertain binary cases, the earlier stored call in
`test_decode_simple` and the added test are preserved.

[Timestamp observations](../../scripts/semantic_isolation_dates.py)
distinguish public encoders and decoders, file inputs, literal width,
quotation, fractions and offsets. The edited operation needs length
greater than 19 and a non-dot at index 19. The offset in
`test_deepcopy_timezone` and authenticated `test.toml` UTC suffix in
`test_paths` and `test_warnings` keep those inputs in scope. Both
calls into the helper at `decoder.py:729,890` need proof, including
earlier splitting, failures, quotation and transformations during a
round trip. Assignment-shaped lines cannot establish the entire
parse. Inspection stops at 96 calls per test, 32,768 characters and
64 observations per input, retaining at most 80 per test. External
trees and optional numeric formatting stay unresolved.

Colorlog adds two registrations of level 25 with the name NOTICE.
The diagnostics retain their sites. Eleven controls also require
closure over the fixture returning a formatter. Two more pass through
local import or a wrapper. The earlier linked review separates each
from the positive explicit formatter choice. Source evidence of
a different choice alone cannot rule out the shared registration.

## Removed stable IDs

The following is a display ledger. Each group links back to the
previous witness above. The decision carries its own per-revision
sites and full traversed dependency IDs.

### `riprova_timeout` (41)

- `tests/backoff_test.py::test_backoff`
- `tests/backoff_test.py::test_backoff_implementation_error`
- `tests/constants_test.py::test_constants`
- `tests/errors_test.py::test_add_whitelist_error`
- `tests/errors_test.py::test_add_whitelist_error_invalid`
- `tests/errors_test.py::test_error_blacklist`
- `tests/errors_test.py::test_error_blacklist_isretry`
- `tests/errors_test.py::test_error_whitelist`
- `tests/errors_test.py::test_error_whitelist_invalid`
- `tests/errors_test.py::test_error_whitelist_isretry`
- `tests/exceptions_test.py::test_max_retries_error`
- `tests/exceptions_test.py::test_not_retriable_error`
- `tests/exceptions_test.py::test_retry_error`
- `tests/exceptions_test.py::test_retry_timeout_error`
- `tests/retrier_test.py::test_retrier_assestion_error`
- `tests/retrier_test.py::test_retrier_context_manager`
- `tests/retrier_test.py::test_retrier_context_manager_forward_error_message`
- `tests/retrier_test.py::test_retrier_custom`
- `tests/retrier_test.py::test_retrier_defaults`
- `tests/retrier_test.py::test_retrier_error_evaluator_custom`
- `tests/retrier_test.py::test_retrier_error_evaluator_default`
- `tests/retrier_test.py::test_retrier_evaluator`
- `tests/retrier_test.py::test_retrier_istimeout`
- `tests/retrier_test.py::test_retrier_run_max_retries_error`
- `tests/retrier_test.py::test_retrier_run_max_timeout`
- `tests/retrier_test.py::test_retrier_run_success`
- `tests/retrier_test.py::test_retrier_run_valid_retries`
- `tests/strategies/constant_test.py::test_constant_backoff`
- `tests/strategies/constant_test.py::test_constant_backoff_defaults`
- `tests/strategies/constant_test.py::test_constant_backoff_max_retries`
- `tests/strategies/constant_test.py::test_constant_backoff_params`
- `tests/strategies/constant_test.py::test_constant_backoff_validation`
- `tests/strategies/exponential_test.py::test_exponential_backoff`
- `tests/strategies/exponential_test.py::test_exponential_backoff_defaults`
- `tests/strategies/exponential_test.py::test_exponential_backoff_params`
- `tests/strategies/exponential_test.py::test_exponential_backoff_validation`
- `tests/strategies/fibonacci_test.py::test_fibonacci_backoff`
- `tests/strategies/fibonacci_test.py::test_fibonacci_backoff_defaults`
- `tests/strategies/fibonacci_test.py::test_fibonacci_backoff_max_retries`
- `tests/strategies/fibonacci_test.py::test_fibonacci_backoff_params`
- `tests/strategies/fibonacci_test.py::test_fibonacci_backoff_validation`

### `scrapedo_hooks` (42)

- `tests/unit/models/test_browser_actions.py::TestBrowserActionSerialization.test_serialize_play_with_browser`
- `tests/unit/models/test_browser_actions.py::TestBrowserActionValidation.test_screenshot_validation`
- `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_header_and_cookies`
- `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_location_parameters`
- `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_minimal_request`
- `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_network_and_output_parameters`
- `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_render_params`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_from_url_invalid_json_raises`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_from_url_play_with_browser_parsing`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_from_url_standard_parameters`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_geo_code_super_proxy_validation`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_invalid_country_codes`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_invalid_postal_code_countries`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_json_dependent_fields`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_mutually_exclusive`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_postal_code_dependencies`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_render_dependent_fields`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_screenshot_dependencies`
- `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_zipcode_regex_validation`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestSerialization.test_serialize_header_to_httpx_kwargs`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_get_body_warning`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_invalid_extra_headers`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_missing_headers_for_flag`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_orphaned_headers`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_payload_routing`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_payload_type_mismatch`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_render_method`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_token_insertion`
- `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_valid_extra_headers`
- `tests/unit/models/test_response.py::TestScrapeDoResponseSerialization.test_lazy_json_parsing_nested_models`
- `tests/unit/models/test_response.py::TestScrapeDoResponseSerialization.test_missing_optional_json_arrays_safe_fallback`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_cookie_parsing_custom_string`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_is_proxy_error_branches`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_raise_for_status_success`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_response_header_telemetry_extraction`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_screenshot_to_bytes_validation`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_screenshot_to_file`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_status_code_passthrough`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_extraction`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_routing_json`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_routing_transparent`
- `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_suppression_on_proxy_error`

### `tomli_io` (21)

- `tests/test_for_profiler.py::test_for_profiler`
- `tests/test_invalid.py::test_invalid_time`
- `tests/test_invalid.py::test_invalid_type_nested`
- `tests/test_style.py::test_array_of_long_tables`
- `tests/test_style.py::test_array_of_short_tables`
- `tests/test_style.py::test_array_of_tables_containing_lists`
- `tests/test_style.py::test_dont_write_redundant_tables`
- `tests/test_style.py::test_empty_doc`
- `tests/test_style.py::test_example_issue_12`
- `tests/test_style.py::test_multiline`
- `tests/test_style.py::test_multiline_in_aot`
- `tests/test_style.py::test_nested_keys`
- `tests/test_style.py::test_newline_before_table`
- `tests/test_style.py::test_non_trivial_nesting`
- `tests/test_style.py::test_only_tables`
- `tests/test_style.py::test_table_with_empty_array`
- `tests/test_style.py::test_tricky_keys`
- `tests/test_types.py::test_decimal`
- `tests/test_types.py::test_tuple`
- `tests/test_valid.py::test_obj_to_str_mapping`
- `tests/test_valid.py::test_valid`

### `arg_bencode` (5)

- `tests/test_bencode.py::test_decode_errors`
- `tests/test_torrent.py::test_from_string`
- `tests/test_torrent.py::test_setters`
- `tests/test_torrent.py::test_setters_httpseed`
- `tests/test_torrent.py::test_setters_webseed`

# Operation reach v1 · remaining affected definitions

Uncapped, against frozen draft judgments. The last column is the first transition that the producer
could not follow, or the answer of the checker. It explains a stop. It does not say that the test
avoids the change. `finished` means that the first branch ended without the change, so nothing was left to
follow. [TRACE.md](TRACE.md) follows the single cases in source.

The tables are written by `python -m scripts.recount_operation_reach --write`.

## Meridian panel · unchanged

<!-- table missed-panel -->

| Case | Stable test ID | Outcome | First open transition |
| --- | --- | --- | --- |
| `meridian_027` | `tests/test_epyjson.py::test_make_single_phased` | unsupported | state carried between repeated iterations |
| `meridian_027` | `tests/test_epyjson.py::test_set_loads` | unsupported | state carried between repeated iterations |

<!-- end missed-panel -->

## Earlier history · unchanged

<!-- table missed-earlier -->

| Case | Stable test ID | Outcome | First open transition |
| --- | --- | --- | --- |
| `atlas_forbidden` | `tests/test_ middleware.py::Error403EmailsMiddleware.test_it_sends_email_to_admins` | unsupported | finished |
| `atlas_preprocess` | `tests/test_preprocess.py::TestPreprocess.test_extrapolated_preprocess` | unsupported | dynamic code in a received function |
| `atlas_preprocess` | `tests/test_preprocess.py::TestPreprocess.test_standard_preprocess` | unsupported | dynamic code in a received function |
| `horizon_005` | `test/test_ops.py::test_fuzzy_join_datetime` | unsupported | dynamic call arguments |
| `horizon_005` | `test/test_ops.py::test_fuzzy_join_range_overlap` | unsupported | dynamic call arguments |
| `horizon_005` | `test/test_ops.py::test_ineq_join_edges` | unsupported | finished |
| `horizon_005` | `test/test_ops.py::test_ineq_join_overlap` | unsupported | untracked callback iteration |
| `horizon_189` | `tests/test_pexpect.py::test_make_multiple_pexpects` | unsupported | fixture without a definition |
| `horizon_189` | `tests/test_pexpect.py::test_make_pexpects` | unsupported | fixture without a definition |
| `horizon_189` | `tests/test_pexpect.py::test_pexpect_object` | unsupported | fixture without a definition |
| `horizon_189` | `tests/test_pexpect.py::test_shell_default_parameters` | unsupported | parameter without an argument |
| `horizon_234` | `tests/test_reduce.py::test_reduce_test_fails_by_itself` | unsupported | finished |
| `life_registry` | `tests/test_ast.py::test_smoke` | unsupported | dynamic parameter rows |
| `life_tokens` | `tests/test_predictor.py::TestSmoothedNgramPredictor.test_predict` | unsupported | dynamic namespace |
| `prism_068` | `tests/test_loaders.py::test_custom_loader` | unsupported | finished |
| `prism_072` | `tests/test.py::TestTool.test_return_type_required_exception` | unsupported | finished |
| `prism_102` | `tests/test_cli.py::test_simple_eval` | unsupported | dynamic code in a received function |
| `prism_102` | `tests/test_cli.py::test_simple_keyword` | unsupported | dynamic code in a received function |
| `prism_124` | `tests/test_html_converter.py::TestHTMLConverter.test_html_to_nodes_not_allowed_tag` | exhausted | step limit |
| `prism_137` | `tests/test_color_bucket_logger.py::test_created_time` | unsupported | finished |
| `prism_137` | `tests/test_color_bucket_logger.py::test_default_color_by_just_message` | unsupported | finished |
| `prism_137` | `tests/test_color_bucket_logger.py::test_exception_formatter` | unsupported | finished |
| `prism_137` | `tests/test_color_bucket_logger.py::test_extra_attrs` | unsupported | finished |
| `prism_137` | `tests/test_color_bucket_logger.py::test_get_name_color` | unsupported | finished |
| `prism_137` | `tests/test_color_bucket_logger.py::test_get_thread_color` | unsupported | finished |
| `prism_137` | `tests/test_color_bucket_logger.py::test_stuff` | exhausted | call depth limit |
| `prism_137` | `tests/test_color_bucket_logger.py::test_term_formatter_no_args` | unsupported | finished |
| `prism_157` | `tests/test_static_analysis.py::test_topic_relays` | unsupported | finished |
| `prism_227` | `tests/test_purger.py::test_delete_forked_repo_error` | unsupported | finished |
| `prism_227` | `tests/test_purger.py::test_delete_forked_repo_ok` | rejected | undecided: outside code can run a function that the program placed there |
| `prism_242` | `tests/test_config.py::ConfigTest.test_should_raise_an_error_when_notifier_is_initialized_with_an_invalid_config` | exhausted | branch limit |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_pass_exception_outside_of_notifier_block` | unsupported | finished |
| `prism_250` | `tests/test_tr001.py::TestTR001.test_it_checks_file_for_tr001` | unsupported | operation on constants that is not evaluated |
| `prism_250` | `tests/test_tr003.py::TestTR003.test_it_checks_file_for_tr003` | unsupported | operation on constants that is not evaluated |
| `prism_257` | `tests/test_binfootprint.py::test_functools_partial` | exhausted | branch limit |
| `prism_257` | `tests/test_shelve_cache.py::test_cache_integral` | exhausted | loop limit |
| `prism_257` | `tests/test_shelve_cache.py::test_shelve_cache` | exhausted | branch limit |
| `prism_310` | `tests/test_setup.py::test_default_setup_bdist` | unsupported | finished |
| `prism_310` | `tests/test_setup.py::test_default_setup_build` | unsupported | finished |
| `prism_310` | `tests/test_setup.py::test_default_setup_install` | unsupported | finished |
| `prism_310` | `tests/test_setup.py::test_default_setup_noargs` | unsupported | finished |
| `prism_310` | `tests/test_setup.py::test_default_setup_sdist` | unsupported | finished |
| `prism_310` | `tests/test_setup.py::test_setup_bdist_name` | unsupported | finished |
| `prism_310` | `tests/test_setup.py::test_setup_bdist_name_version` | unsupported | finished |
| `prism_310` | `tests/test_setup.py::test_setup_sdist` | unsupported | finished |
| `safe_color` | `tests/test_diff.py::test_diff_rgba` | unsupported | fixture without a definition |
| `sem_expand` | `tests/test_example_expand.py::test_with_expand` | unsupported | finished |
| `sem_parser` | `tests/test_join_filter.py::test_fail_relation_filter` | unsupported | finished |
| `sem_parser` | `tests/test_join_filter.py::test_pass_custom_select_into_init` | unsupported | coroutine test without a runner |
| `sem_parser` | `tests/test_join_filter.py::test_relation_search` | unsupported | coroutine test without a runner |
| `sem_parser` | `tests/test_join_filter.py::test_reverse_relation` | unsupported | coroutine test without a runner |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_html` | unsupported | dynamic code |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_json` | unsupported | dynamic code |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_python` | unsupported | dynamic code |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_yaml` | unsupported | dynamic code |

<!-- end missed-earlier -->

## Direct edits outside the parent order

A direct edit is never a candidate here. These stay missed in the whole head.

<!-- table missed-edited -->

| Case | Stable test ID | Outcome | First open transition |
| --- | --- | --- | --- |
| `atlas_learn` | `test/test_builder.py::TestHMMBuilder.test_build_uniform` | edited | A direct edit is not a candidate |
| `life_tokens` | `tests/test_tokenizer.py::TestForwardTokenizer.test_count_characters` | edited | A direct edit is not a candidate |
| `prism_257` | `tests/test_ABC_Parameter.py::test_ABS_Parameter_deprecation` | edited | A direct edit is not a candidate |

<!-- end missed-edited -->

## New picks without an affected label

<!-- table unwanted -->

| Case | Stable test ID | Draft label | Arrives in the head at |
| --- | --- | --- | --- |
| `retry-rebound` | `test_attempt.py::test_attempt` | uncertain | `retrykit/_decorator.py::on_exception.decorate` |
| `transfer-setup-custom` | `tests/test_settings.py::test_policy` | uncertain | `kit/config.py::Fast` |
| `transfer-setup-late` | `tests/test_settings.py::test_policy` | uncertain | `kit/config.py::Fast.__init__` |
| `transfer-setup-missing` | `tests/test_settings.py::test_policy` | uncertain | `kit/config.py::Fast.__init__` |

<!-- end unwanted -->

## Accepted claims against the draft label unaffected

These tests have an accepted proof that they arrive at a changed operation, and a frozen label that
says unaffected. The [Horizon protocol](../horizon-v1/screen/PROTOCOL.md) counts the execution of a
changed operation as affected, even without another result. The
[HTTP dispatch protocol](../http-dispatch-v1/screen/PROTOCOL.md) allows unaffected only when a test
bypasses every relevant edit. By these rules a claim and the label contradict each other. No label was
changed, and every table counts these tests as unaffected. The last column names the changed
definition.

<!-- table disputed -->

| Case | Stable test ID | Tier | Arrives in the head at |
| --- | --- | --- | --- |
| `export-branch_change` | `test_render.py::test_seconds` | confirmed | `display/clock.py::duration` |
| `horizon_234` | `tests/test_cleanslate.py::test_isolate_polluted` | confirmed | `tests/test_cleanslate.py::make_polluted_suite` |
| `horizon_234` | `tests/test_cleanslate.py::test_pytest_discover_tests` | confirmed | `tests/test_cleanslate.py::make_polluted_suite` |
| `horizon_234` | `tests/test_cleanslate.py::test_unconditionally_failing_test` | confirmed | `tests/test_cleanslate.py::make_polluted_suite` |
| `polite_headers` | `tests/test_cache.py::test_server_freshness_reads_max_age_expires_and_age` | conditional | `src/politeclient/retry.py::parse_retry_after` |

<!-- end disputed -->

What the source shows:

* `horizon_234`: all three tests call the test helper `make_polluted_suite`, whose first statements
  changed. The second draft and the [reconciliation](../horizon-v1/screen/adjudication.json) of that
  study say affected for this reason. The history keeps the first draft, which only asked whether a
  test enters the reducer.
* `polite_headers`: line 237 of the test passes a date to `server_freshness`. It arrives in
  `parse_retry_after`, where the changed check for plain seconds runs before the date is read. The
  recorded reason for the label says that no header is parsed.
* `export-branch_change`: `duration(67)` is compared with the changed limit and then takes the branch
  that did not change. Both revisions return `short`. This example is authored.

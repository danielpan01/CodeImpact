# First observation audit

[Source judgments and exact ranges](screen/annotations.json) · [Results](MEASUREMENTS.md) · [Receipt](receipt.json)

All 12 completed. No replacement, timeout or worker failure. Wall seconds and process CPU seconds include the chain of reference analyses and checks for one revision pair in a fresh Python process. Peak RSS is the high water mark of the process in MiB. These times are descriptive and vary with host load. They cannot be attributed to a single engine.

| Case | Project | Stratum | Unchanged | Picked | Arrivals | Wall s | CPU s | Peak MiB |
|---|---|---|---:|---:|---:|---:|---:|---:|
| [compass_003](first/compass_003.json) | milin/giticket | general | 9 | 9 | 0 | 37.418 | 6.932 | 115.42 |
| [compass_013](first/compass_013.json) | rikeda71/TorchCRF | general | 6 | 2 | 2 | 33.882 | 6.209 | 114.56 |
| [compass_025](first/compass_025.json) | slaypni/fastdtw | general | 3 | 2 | 1 | 11.636 | 2.789 | 128.02 |
| [compass_027](first/compass_027.json) | lucidrains/ema-pytorch | general | 13 | 12 | 0 | 99.474 | 21.315 | 120.8 |
| [compass_032](first/compass_032.json) | Pylons/pyramid_retry | enriched | 14 | 0 | 0 | 37.257 | 7.855 | 104.41 |
| [compass_036](first/compass_036.json) | hlop3z/sqlow | enriched | 7 | 7 | 3 | 39.777 | 8.164 | 103.12 |
| [compass_050](first/compass_050.json) | mscroggs/Logic-Bot | enriched | 4 | 2 | 2 | 26.66 | 5.83 | 117.84 |
| [compass_058](first/compass_058.json) | python-lsp/python-lsp-ruff | enriched | 13 | 13 | 0 | 68.009 | 14.56 | 121.06 |
| [compass_059](first/compass_059.json) | mingrammer/sorting | general | 2 | 1 | 1 | 18.604 | 3.054 | 118.62 |
| [compass_064](first/compass_064.json) | EliFinkelshteyn/alphabet-detector | enriched | 11 | 1 | 1 | 14.982 | 2.82 | 121.03 |
| [compass_065](first/compass_065.json) | yashrathi-git/vimeo-dl | general | 4 | 3 | 3 | 34.554 | 7.298 | 111.08 |
| [compass_076](first/compass_076.json) | jpadilla/django-jwt-auth | enriched | 10 | 2 | 0 | 35.174 | 8.603 | 124.41 |

## Every unchanged error

Ranks below refer to the full unfiltered queue. The final column transcribes the inherited operation search. A finished path means the modeled execution ended without demonstrating an arrival. It supplies no proof of a bypass.

| Case | Draft | ID | Rank | Recorded stop or arrival |
|---|---|---|---:|---|
| compass_003 | FP | `tests/test_giticket.py::test_get_branch_name` | 10 | tests/test_giticket.py::#startup runs with an effect |
| compass_003 | FP | `tests/test_giticket.py::test_main` | 9 | tests/test_giticket.py::#startup runs with an effect |
| compass_027 | FP | `tests/test_ema_module_kwargs.py::test_ema_module_wrapper_scenarios` | 8 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_module_kwargs.py::test_forward_only_online_and_only_ema_flags` | 9 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_module_kwargs.py::test_multi_view_ssl` | 10 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_module_kwargs.py::test_next_latent_prediction` | 11 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_module_kwargs.py::test_readme_module_target_injection` | 12 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_module_kwargs.py::test_self_flow_example` | 13 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_pytorch.py::test_ema_tensor_detach_and_device` | 2 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_pytorch.py::test_ema_tensor_pytree` | 3 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_pytorch.py::test_nested_ema_deepcopy` | 4 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_pytorch.py::test_readme_basic_ema` | 5 | dynamic code in a received function |
| compass_027 | FP | `tests/test_ema_pytorch.py::test_readme_switch_ema` | 7 | dynamic code in a received function |
| compass_032 | FN | `tests/test_it.py::test_BeforeRetry_event_is_raised` | — | finished |
| compass_032 | FN | `tests/test_it.py::test_BeforeRetry_event_is_raised_from_squashed_exception` | — | finished |
| compass_032 | FN | `tests/test_it.py::test_activate_hook_falls_back_to_default_attempts` | — | finished |
| compass_032 | FN | `tests/test_it.py::test_activate_hook_overrides_default_attempts` | — | finished |
| compass_032 | FN | `tests/test_it.py::test_handled_error_is_retried` | — | finished |
| compass_032 | FN | `tests/test_it.py::test_raising_IRetryableError_instance_is_caught` | — | finished |
| compass_032 | FN | `tests/test_it.py::test_raising_IRetryableError_type_is_caught` | — | finished |
| compass_032 | FN | `tests/test_it.py::test_raising_RetryableException_is_caught` | — | finished |
| compass_032 | FN | `tests/test_it.py::test_raising_nonretryable_is_not_caught` | — | finished |
| compass_032 | FN | `tests/test_it.py::test_retryable_exception_is_ignored_on_last_attempt` | — | finished |
| compass_036 | FP | `tests/test_create_table.py::test_all` | 8 | A reach proof holds. The tier is confirmed or conditional. |
| compass_036 | FP | `tests/test_sqlow.py::test_all` | 4 | reached tests/test_sqlow.py::Components#namespace |
| compass_036 | FP | `tests/test_sqlow.py::test_rename` | 7 | reached tests/test_sqlow.py::Components#namespace |
| compass_058 | FP | `tests/test_ruff_format.py::test_ruff_format_disabled` | 8 | pylsp_ruff/plugin.py defines runner fixture pylsp_settings |
| compass_058 | FP | `tests/test_ruff_lint.py::test_ruff_executable_param` | 12 | pylsp_ruff/plugin.py defines runner fixture pylsp_settings |
| compass_076 | FN | `tests/test_mixins.py::JSONWebTokenAuthMixinTestCase.test_post_expired_token_failing_jwt_auth` | — | finished |
| compass_076 | FN | `tests/test_mixins.py::JSONWebTokenAuthMixinTestCase.test_post_invalid_token_failing_jwt_auth` | — | finished |
| compass_076 | FN | `tests/test_mixins.py::JSONWebTokenAuthMixinTestCase.test_post_json_passing_jwt_auth` | — | finished |

## Is the confirmed operation the label target?

The inherited arrival field counts evidence to **any** changed operation. For this post-measurement diagnostic a match requires at least one arrival in the labeled file overlapping the annotated line interval in each revision. Overlap is necessary for direct support of that interval and cannot establish identical semantics. This audit changes no labels, orders or receipts.

| Case | ID | Base arrival | Head arrival | Bilateral line overlap |
|---|---|---|---|---|
| compass_013 | `tests/test_crf.py::TestCRF.test_compute_log_likelihood` | TorchCRF/__init__.py::CRF._compute_denominator_log_likelihood L142–142 | TorchCRF/__init__.py::CRF._compute_denominator_log_likelihood L141–141 | no |
| compass_013 | `tests/test_crf.py::TestCRF.test_forward` | TorchCRF/__init__.py::CRF._calc_trans_score_for_num_llh L242–242, TorchCRF/__init__.py::CRF._compute_denominator_log_likelihood L142–142 | TorchCRF/__init__.py::CRF._calc_trans_score_for_num_llh L241–241, TorchCRF/__init__.py::CRF._compute_denominator_log_likelihood L141–141 | no |
| compass_025 | `test.py::FastdtwTest.test_1d_fastdtw` | fastdtw.py::__reduce_by_half L45–45 | fastdtw.py::__reduce_by_half L45–45 | yes |
| compass_036 | `tests/test_create_table.py::test_all` | tests/test_create_table.py::<module> L6–11 | tests/test_create_table.py::<module> L6–12 | no |
| compass_036 | `tests/test_create_table.py::test_delete` | tests/test_create_table.py::<module> L6–11 | tests/test_create_table.py::<module> L6–12 | no |
| compass_036 | `tests/test_create_table.py::test_delete_all` | tests/test_create_table.py::<module> L6–11 | tests/test_create_table.py::<module> L6–12 | no |
| compass_050 | `test/test_sequence.py::test_sequence` | logic/formula_factory.py::FormulaFactory.move_forward L17–17 | logic/formula_factory.py::FormulaFactory.move_forward L17–17 | yes |
| compass_050 | `test/test_twitter.py::test_twitter` | logic/formula_factory.py::FormulaFactory.move_forward L17–17 | logic/formula_factory.py::FormulaFactory.move_forward L17–17 | yes |
| compass_059 | `tests/test_sort.py::TestSort.test_heapsort` | algorithms/heapsort.py::max_heapify L24–24 | algorithms/heapsort.py::max_heapify L24–24 | yes |
| compass_064 | `tests/test_alphabet_detector.py::TestAlphabetDetector.test_is_cjk` | alphabet_detector/alphabet_detector.py::AlphabetDetector.is_cjk L44–44 | alphabet_detector/alphabet_detector.py::AlphabetDetector.is_cjk L44–44 | yes |
| compass_065 | `tests/test_vimeo_downloader.py::test_best_stream` | vimeo_downloader/__init__.py::Vimeo._validate_url L197–202 | vimeo_downloader/__init__.py::Vimeo._validate_url L199–206 | yes |
| compass_065 | `tests/test_vimeo_downloader.py::test_download_video` | vimeo_downloader/__init__.py::Vimeo._validate_url L197–202 | vimeo_downloader/__init__.py::Vimeo._validate_url L199–206 | yes |
| compass_065 | `tests/test_vimeo_downloader.py::test_metadata` | vimeo_downloader/__init__.py::Vimeo._validate_url L197–202 | vimeo_downloader/__init__.py::Vimeo._validate_url L199–206 | yes |

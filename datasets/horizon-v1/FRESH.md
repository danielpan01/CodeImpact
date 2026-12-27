# Prospective cases by change

The 26 reviewed inputs include one [unavailable analysis](INTERRUPTION.md).
These tables use the common 25-project set. Every one of the 34 orders
agrees within each project. [Inspect the errors and competing
judgments](FRESH_ERRORS.md) before interpreting the classification totals.

The [sealed screen](screen/TRACE.md) names the review agents and exclusions. These numbers use the first source draft for each definition. A disagreement does not change the primary label. Follow the link to each pinned snapshot for Git trees and exact revisions. Source license information is preserved in each record.

## horizon-general

Horizon combined, unchanged tests, all ranks.

| Change | Project | Tags | TP | FP | FN | TN | Uncertain in | Precision | Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [horizon_001](screen/horizon_001.json) | luhuadong/mbti-test | guard | 4 | 0 | 0 | 5 | 0 | 100.00% | 100.00% |
| [horizon_005](screen/horizon_005.json) | fburic/pandance | rejection, export, shared, companion | 0 | 0 | 11 | 1 | 0 | — | 0.00% |
| [horizon_007](screen/horizon_007.json) | j4asper/dmr.py | export | 0 | 0 | 8 | 1 | 0 | — | 0.00% |
| [horizon_034](screen/horizon_034.json) | mityax/rustimport | ordinary | 0 | 0 | 4 | 6 | 0 | — | 0.00% |
| [horizon_037](screen/horizon_037.json) | vdmit11/sentinel-value | export, initialization, shared | 4 | 1 | 0 | 7 | 0 | 80.00% | 100.00% |
| [horizon_048](screen/horizon_048.json) | FriendlyCaptcha/friendly-captcha-python | rejection, initialization, guard | 7 | 1 | 0 | 1 | 1 | 87.50% | 100.00% |
| [horizon_088](screen/horizon_088.json) | peterk/srt_equalizer | guard, shared, companion | 2 | 5 | 0 | 0 | 1 | 28.57% | 100.00% |
| [horizon_096](screen/horizon_096.json) | abilian/flask-vite | export, initialization | 2 | 0 | 0 | 10 | 0 | 100.00% | 100.00% |
| [horizon_129](screen/horizon_129.json) | xga0/contraction_fix | decorator, closure, initialization, shared | 10 | 1 | 0 | 1 | 0 | 90.91% | 100.00% |
| [horizon_130](screen/horizon_130.json) | sphinx-extensions2/sphinx-autodoc2 | initialization | 2 | 5 | 0 | 0 | 0 | 28.57% | 100.00% |
| [horizon_133](screen/horizon_133.json) | loopwerk/django-rss-filter | shared, companion | 9 | 0 | 0 | 4 | 0 | 100.00% | 100.00% |
| [horizon_137](screen/horizon_137.json) | JSS95/curvesimilarities | decorator, export, shared | 2 | 0 | 0 | 11 | 0 | 100.00% | 100.00% |

### Remaining draft false positives

| Change | Selected unchanged IDs |
| --- | --- |
| horizon_037 | `tests/test_sentinel_value.py::test__sentinel__throws_error_if_call_stack_not_available` |
| horizon_048 | `tests/test_friendly_client.py::test_unencodable_captcha_response` |
| horizon_088 | `tests/test_srt_equalizer.py::test_load_srt`<br>`tests/test_srt_equalizer.py::test_load_srt_file_not_found`<br>`tests/test_srt_equalizer.py::test_path_validation_security`<br>`tests/test_srt_equalizer.py::test_split_subtitle`<br>`tests/test_srt_equalizer.py::test_split_subtitle_halving` |
| horizon_129 | `tests/test_fixer.py::TestContractionFixer.test_informal_contractions` |
| horizon_130 | `tests/test_analyse_module.py::test_basic`<br>`tests/test_analyse_module.py::test_package`<br>`tests/test_database.py::test_all_resolution`<br>`tests/test_render.py::test_basic`<br>`tests/test_render.py::test_config_options` |

## horizon-enriched

Horizon combined, unchanged tests, all ranks.

| Change | Project | Tags | TP | FP | FN | TN | Uncertain in | Precision | Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [horizon_152](screen/horizon_152.json) | rsanchezgarc/argParseFromDoc | rejection, guard | 14 | 3 | 0 | 0 | 0 | 82.35% | 100.00% |
| [horizon_167](screen/horizon_167.json) | tedotechnologies/util_kit | export, shared | 1 | 0 | 0 | 2 | 0 | 100.00% | 100.00% |
| [horizon_174](screen/horizon_174.json) | softwareTestingResearch/pytest-ranking | plugin, nested, rejection, initialization, guard, companion | 13 | 2 | 0 | 0 | 1 | 86.67% | 100.00% |
| [horizon_189](screen/horizon_189.json) | novakmi/pytest-pexpect | plugin, returned, closure, initialization, guard, export, nested | 2 | 0 | 4 | 1 | 0 | 100.00% | 33.33% |
| [horizon_206](screen/horizon_206.json) | sphinx-toolbox/sphinx-pyproject | plugin, rejection, guard, companion | 1 | 6 | 0 | 0 | 0 | 14.29% | 100.00% |
| [horizon_226](screen/horizon_226.json) | mberr/torch-max-mem | decorator, returned, export, guard, shared | 1 | 0 | 0 | 8 | 0 | 100.00% | 100.00% |
| [horizon_234](screen/horizon_234.json) | plasma-umass/pytest-cleanslate | plugin, nested, initialization, guard, shared, companion | 0 | 4 | 2 | 9 | 0 | 0.00% | 0.00% |
| [horizon_270](screen/horizon_270.json) | alexmolas/suite | closure, export | 2 | 0 | 0 | 6 | 0 | 100.00% | 100.00% |
| [horizon_295](screen/horizon_295.json) | dsal3389/cdi | decorator, export, initialization, guard | 1 | 11 | 0 | 4 | 0 | 8.33% | 100.00% |
| [horizon_297](screen/horizon_297.json) | maciej-gol/pytest-bisect-tests | returned, initialization | 0 | 0 | 2 | 9 | 0 | — | 0.00% |
| [horizon_305](screen/horizon_305.json) | tpgillam/argparcel | export, shared, companion | 6 | 0 | 0 | 1 | 0 | 100.00% | 100.00% |
| [horizon_333](screen/horizon_333.json) | larsvonschaff/Django-mockingbird | export, guard, shared, companion | 1 | 1 | 0 | 12 | 0 | 50.00% | 100.00% |
| [horizon_339](screen/horizon_339.json) | alpsakaci/dino | export, guard, shared | 3 | 5 | 1 | 4 | 0 | 37.50% | 75.00% |

### Remaining draft false positives

| Change | Selected unchanged IDs |
| --- | --- |
| horizon_152 | `tests/test_argParseFromDoc.py::Test.test_get_parser_nonSupportedType_1`<br>`tests/test_argParseFromDoc.py::Test.test_get_parser_nonSupportedType_2`<br>`tests/test_argParseFromDoc.py::Test.test_get_parser_nonSupportedType_3` |
| horizon_174 | `tests/test_pytest_ranking.py::test_invalid_level`<br>`tests/test_pytest_ranking.py::test_invalid_weight` |
| horizon_206 | `tests/test_sphinx_pyproject.py::test_authors_commas`<br>`tests/test_sphinx_pyproject.py::test_config_overrides`<br>`tests/test_sphinx_pyproject.py::test_empty_config`<br>`tests/test_sphinx_pyproject.py::test_invalid_style`<br>`tests/test_sphinx_pyproject.py::test_parse_our_config`<br>`tests/test_sphinx_pyproject.py::test_poetry_missing_heading` |
| horizon_234 | `tests/test_cleanslate.py::test_check_suite_fails`<br>`tests/test_cleanslate.py::test_isolate_polluted`<br>`tests/test_cleanslate.py::test_pytest_discover_tests`<br>`tests/test_cleanslate.py::test_unconditionally_failing_test` |
| horizon_295 | `tests/test_scope.py::test_contextvar`<br>`tests/test_scope.py::test_contextvar_refcount`<br>`tests/test_scope.py::test_contextvar_refcount_with_threads`<br>`tests/test_scope.py::test_scope_basic`<br>`tests/test_scope.py::test_scope_evaluation_policy`<br>`tests/test_scope.py::test_scope_inheritance`<br>`tests/test_scope.py::test_scope_nested_typealiases`<br>`tests/test_scope.py::test_scope_typealiases`<br>`tests/test_scope.py::test_transient`<br>`tests/test_scope.py::test_unique_types`<br>`tests/test_scope.py::test_unsupported_edge_cases` |
| horizon_333 | `tests/test_queryset_utils.py::TestMakeMockInBulkDict.test_make_mock_in_bulk_dict_empty_args` |
| horizon_339 | `tests/test_dino.py::test_duck_typing_default_value`<br>`tests/test_dino.py::test_get_config_value`<br>`tests/test_dino.py::test_missing_file_raises_error`<br>`tests/test_dino.py::test_register_config`<br>`tests/test_dino.py::test_register_duplicate_config_raises` |

See [all changes and missed IDs](CHANGES.md), [the other drafts](RESULTS.md#alternate-prospective-judgments) and [all budgets](BUDGETS.md).

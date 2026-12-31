# Metaclass flow v1 · all budgets and test IDs

Generated tables of [the study](README.md). Both populations are development data with draft source labels. The
parent is the milestone 94 order, and milestone 96 marks an order before this study.

## Tests that are still wrong

Unchanged tests of the changes with a project metaclass, against the combined order and the first label draft.

<!-- table remaining-ids -->

| Change | Test | Label | Names a metaclass | All reasons |
| --- | --- | --- | --- | --- |
| `atlas_wrapped` | `tests/test_decorator.py::test_decoration` | unaffected | no | dynamic namespace; dynamic namespace |
| `atlas_wrapped` | `tests/test_utils.py::test_class_registration` | unaffected | no | dynamic namespace; dynamic namespace |
| `atlas_wrapped` | `tests/test_utils.py::test_is_wrapped` | unaffected | no | dynamic namespace; dynamic namespace |
| `atlas_wrapped` | `tests/test_utils.py::test_python_version` | unaffected | no | dynamic namespace; dynamic namespace |
| `atlas_wrapped` | `tests/test_utils.py::test_wrapped_class` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_accepts` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_by` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_missing_property` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_ordered_dict_mapping` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_ordered_dict_object` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_to` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapts_kwargs` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapts_varargs` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapts_varargs_kwargs` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_additional_properties_parse_parameter` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_additional_properties_schema` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_anyof` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_boolean` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_complex_adaptation` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_complex_validation` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_enum` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_enum_class` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_error_message` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_error_message_custom_repr_value` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_error_properties` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_float` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_fraction` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_heterogeneous_sequence` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_homogeneous_sequence` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_humanized_names` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_ignore_optional_property_errors_parse_parameter` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_int` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_integer` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_mapping` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_nested_parsing` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_no_additional_properties` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_none` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_not_implemented_validation` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_nullable_with_default` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_number` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_object` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_parsing_additional_properties` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_parsing_ignore_optional_property_errors` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_parsing_required_properties` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_pattern` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_range` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_register` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_reject_types` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_remove_additional_properties` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_required_properties_global` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_required_properties_parse_parameter` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_returns` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_sequence_max_length` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_sequence_min_length` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_string` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_string_max_length` | unaffected | no | dynamic namespace; dynamic namespace |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_string_min_length` | unaffected | no | dynamic namespace; dynamic namespace |
| `life_representation` | `tests/test_basic.py::test_easyrepr_preserves_relevant_attributes` | unaffected | no | easyrepr/descriptor.py::EasyRepr.__call__#1 through EasyRepr via test discovery; AssertionError at tests/test_basic.py:62 |
| `vantage_061` | `tests/test_abcmd.py::test_CommandFormatter_on_config_change` | unaffected | no | dynamic call arguments; dynamic call arguments |
| `vantage_341` | `tests/test_easy_config.py::test_load_with_default_files` | unaffected | no | dynamic call arguments; dynamic call arguments |

<!-- end remaining-ids -->

## New proofs in other changes

Proofs that the corrected method gives in changes without a project metaclass and the sealed one does not. No order
uses them.

<!-- table departures-added -->

None.

<!-- end departures-added -->

## Vantage, development, unchanged tests

<!-- table vantage-unchanged-full -->

| Order | K | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 1 | 23 | 15 | 8 | 81 | 146 | 0 | 0 | 65.22% | 15.62% | 25.21% |
| `parent` | 3 | 62 | 37 | 25 | 59 | 129 | 0 | 0 | 59.68% | 38.54% | 46.84% |
| `parent` | 5 | 92 | 54 | 38 | 42 | 116 | 0 | 0 | 58.70% | 56.25% | 57.45% |
| `parent` | 10 | 133 | 72 | 61 | 24 | 93 | 0 | 0 | 54.14% | 75.00% | 62.88% |
| `parent` | all | 144 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69% | 76.04% | 60.83% |
| `additions`, milestone 96 | 1 | 23 | 15 | 8 | 81 | 146 | 0 | 0 | 65.22% | 15.62% | 25.21% |
| `additions`, milestone 96 | 3 | 62 | 37 | 25 | 59 | 129 | 0 | 0 | 59.68% | 38.54% | 46.84% |
| `additions`, milestone 96 | 5 | 93 | 55 | 38 | 41 | 116 | 0 | 0 | 59.14% | 57.29% | 58.20% |
| `additions`, milestone 96 | 10 | 134 | 73 | 61 | 23 | 93 | 0 | 0 | 54.48% | 76.04% | 63.48% |
| `additions`, milestone 96 | all | 145 | 74 | 71 | 22 | 83 | 0 | 0 | 51.03% | 77.08% | 61.41% |
| `additions` | 1 | 23 | 15 | 8 | 81 | 146 | 0 | 0 | 65.22% | 15.62% | 25.21% |
| `additions` | 3 | 63 | 38 | 25 | 58 | 129 | 0 | 0 | 60.32% | 39.58% | 47.80% |
| `additions` | 5 | 97 | 59 | 38 | 37 | 116 | 0 | 0 | 60.82% | 61.46% | 61.14% |
| `additions` | 10 | 144 | 83 | 61 | 13 | 93 | 0 | 0 | 57.64% | 86.46% | 69.17% |
| `additions` | all | 160 | 89 | 71 | 7 | 83 | 0 | 0 | 55.62% | 92.71% | 69.53% |
| `cuts`, milestone 96 | 1 | 23 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| `cuts`, milestone 96 | 3 | 60 | 37 | 23 | 59 | 131 | 0 | 0 | 61.67% | 38.54% | 47.44% |
| `cuts`, milestone 96 | 5 | 89 | 54 | 35 | 42 | 119 | 0 | 0 | 60.67% | 56.25% | 58.38% |
| `cuts`, milestone 96 | 10 | 130 | 72 | 58 | 24 | 96 | 0 | 0 | 55.38% | 75.00% | 63.72% |
| `cuts`, milestone 96 | all | 141 | 73 | 68 | 23 | 86 | 0 | 0 | 51.77% | 76.04% | 61.60% |
| `cuts` | 1 | 23 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| `cuts` | 3 | 60 | 37 | 23 | 59 | 131 | 0 | 0 | 61.67% | 38.54% | 47.44% |
| `cuts` | 5 | 89 | 54 | 35 | 42 | 119 | 0 | 0 | 60.67% | 56.25% | 58.38% |
| `cuts` | 10 | 130 | 72 | 58 | 24 | 96 | 0 | 0 | 55.38% | 75.00% | 63.72% |
| `cuts` | all | 141 | 73 | 68 | 23 | 86 | 0 | 0 | 51.77% | 76.04% | 61.60% |
| `combined`, milestone 96 | 1 | 23 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| `combined`, milestone 96 | 3 | 60 | 37 | 23 | 59 | 131 | 0 | 0 | 61.67% | 38.54% | 47.44% |
| `combined`, milestone 96 | 5 | 90 | 55 | 35 | 41 | 119 | 0 | 0 | 61.11% | 57.29% | 59.14% |
| `combined`, milestone 96 | 10 | 131 | 73 | 58 | 23 | 96 | 0 | 0 | 55.73% | 76.04% | 64.32% |
| `combined`, milestone 96 | all | 142 | 74 | 68 | 22 | 86 | 0 | 0 | 52.11% | 77.08% | 62.18% |
| `combined` | 1 | 23 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| `combined` | 3 | 61 | 38 | 23 | 58 | 131 | 0 | 0 | 62.30% | 39.58% | 48.41% |
| `combined` | 5 | 94 | 59 | 35 | 37 | 119 | 0 | 0 | 62.77% | 61.46% | 62.11% |
| `combined` | 10 | 141 | 83 | 58 | 13 | 96 | 0 | 0 | 58.87% | 86.46% | 70.04% |
| `combined` | all | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69% | 92.71% | 70.36% |
| `ranking`, milestone 96 | 1 | 23 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| `ranking`, milestone 96 | 3 | 62 | 37 | 25 | 59 | 129 | 0 | 0 | 59.68% | 38.54% | 46.84% |
| `ranking`, milestone 96 | 5 | 92 | 54 | 38 | 42 | 116 | 0 | 0 | 58.70% | 56.25% | 57.45% |
| `ranking`, milestone 96 | 10 | 133 | 72 | 61 | 24 | 93 | 0 | 0 | 54.14% | 75.00% | 62.88% |
| `ranking`, milestone 96 | all | 144 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69% | 76.04% | 60.83% |
| `ranking` | 1 | 23 | 17 | 6 | 79 | 148 | 0 | 0 | 73.91% | 17.71% | 28.57% |
| `ranking` | 3 | 62 | 37 | 25 | 59 | 129 | 0 | 0 | 59.68% | 38.54% | 46.84% |
| `ranking` | 5 | 92 | 54 | 38 | 42 | 116 | 0 | 0 | 58.70% | 56.25% | 57.45% |
| `ranking` | 10 | 133 | 72 | 61 | 24 | 93 | 0 | 0 | 54.14% | 75.00% | 62.88% |
| `ranking` | all | 144 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69% | 76.04% | 60.83% |
| `combined-ranking`, milestone 96 | 1 | 23 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| `combined-ranking`, milestone 96 | 3 | 60 | 38 | 22 | 58 | 132 | 0 | 0 | 63.33% | 39.58% | 48.72% |
| `combined-ranking`, milestone 96 | 5 | 90 | 55 | 35 | 41 | 119 | 0 | 0 | 61.11% | 57.29% | 59.14% |
| `combined-ranking`, milestone 96 | 10 | 131 | 73 | 58 | 23 | 96 | 0 | 0 | 55.73% | 76.04% | 64.32% |
| `combined-ranking`, milestone 96 | all | 142 | 74 | 68 | 22 | 86 | 0 | 0 | 52.11% | 77.08% | 62.18% |
| `combined-ranking` | 1 | 23 | 17 | 6 | 79 | 148 | 0 | 0 | 73.91% | 17.71% | 28.57% |
| `combined-ranking` | 3 | 61 | 40 | 21 | 56 | 133 | 0 | 0 | 65.57% | 41.67% | 50.96% |
| `combined-ranking` | 5 | 94 | 60 | 34 | 36 | 120 | 0 | 0 | 63.83% | 62.50% | 63.16% |
| `combined-ranking` | 10 | 141 | 84 | 57 | 12 | 97 | 0 | 0 | 59.57% | 87.50% | 70.89% |
| `combined-ranking` | all | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69% | 92.71% | 70.36% |
| `unconditional`, milestone 96 | 1 | 23 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| `unconditional`, milestone 96 | 3 | 60 | 37 | 23 | 59 | 131 | 0 | 0 | 61.67% | 38.54% | 47.44% |
| `unconditional`, milestone 96 | 5 | 89 | 54 | 35 | 42 | 119 | 0 | 0 | 60.67% | 56.25% | 58.38% |
| `unconditional`, milestone 96 | 10 | 130 | 72 | 58 | 24 | 96 | 0 | 0 | 55.38% | 75.00% | 63.72% |
| `unconditional`, milestone 96 | all | 141 | 73 | 68 | 23 | 86 | 0 | 0 | 51.77% | 76.04% | 61.60% |
| `unconditional` | 1 | 23 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| `unconditional` | 3 | 61 | 38 | 23 | 58 | 131 | 0 | 0 | 62.30% | 39.58% | 48.41% |
| `unconditional` | 5 | 93 | 58 | 35 | 38 | 119 | 0 | 0 | 62.37% | 60.42% | 61.38% |
| `unconditional` | 10 | 140 | 82 | 58 | 14 | 96 | 0 | 0 | 58.57% | 85.42% | 69.49% |
| `unconditional` | all | 156 | 88 | 68 | 8 | 86 | 0 | 0 | 56.41% | 91.67% | 69.84% |

<!-- end vantage-unchanged-full -->

## Vantage, development, whole head

<!-- table vantage-whole-head-full -->

| Order | K | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 1 | 23 | 20 | 3 | 100 | 151 | 0 | 0 | 86.96% | 16.67% | 27.97% |
| `parent` | 3 | 64 | 46 | 18 | 74 | 136 | 0 | 0 | 71.88% | 38.33% | 50.00% |
| `parent` | 5 | 95 | 66 | 29 | 54 | 125 | 0 | 0 | 69.47% | 55.00% | 61.40% |
| `parent` | 10 | 149 | 91 | 58 | 29 | 96 | 0 | 0 | 61.07% | 75.83% | 67.66% |
| `parent` | all | 168 | 97 | 71 | 23 | 83 | 0 | 0 | 57.74% | 80.83% | 67.36% |
| `additions`, milestone 96 | 1 | 23 | 20 | 3 | 100 | 151 | 0 | 0 | 86.96% | 16.67% | 27.97% |
| `additions`, milestone 96 | 3 | 64 | 46 | 18 | 74 | 136 | 0 | 0 | 71.88% | 38.33% | 50.00% |
| `additions`, milestone 96 | 5 | 96 | 67 | 29 | 53 | 125 | 0 | 0 | 69.79% | 55.83% | 62.04% |
| `additions`, milestone 96 | 10 | 150 | 92 | 58 | 28 | 96 | 0 | 0 | 61.33% | 76.67% | 68.15% |
| `additions`, milestone 96 | all | 169 | 98 | 71 | 22 | 83 | 0 | 0 | 57.99% | 81.67% | 67.82% |
| `additions` | 1 | 23 | 20 | 3 | 100 | 151 | 0 | 0 | 86.96% | 16.67% | 27.97% |
| `additions` | 3 | 64 | 46 | 18 | 74 | 136 | 0 | 0 | 71.88% | 38.33% | 50.00% |
| `additions` | 5 | 99 | 70 | 29 | 50 | 125 | 0 | 0 | 70.71% | 58.33% | 63.93% |
| `additions` | 10 | 159 | 101 | 58 | 19 | 96 | 0 | 0 | 63.52% | 84.17% | 72.40% |
| `additions` | all | 184 | 113 | 71 | 7 | 83 | 0 | 0 | 61.41% | 94.17% | 74.34% |
| `cuts`, milestone 96 | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `cuts`, milestone 96 | 3 | 62 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| `cuts`, milestone 96 | 5 | 92 | 66 | 26 | 54 | 128 | 0 | 0 | 71.74% | 55.00% | 62.26% |
| `cuts`, milestone 96 | 10 | 146 | 91 | 55 | 29 | 99 | 0 | 0 | 62.33% | 75.83% | 68.42% |
| `cuts`, milestone 96 | all | 165 | 97 | 68 | 23 | 86 | 0 | 0 | 58.79% | 80.83% | 68.07% |
| `cuts` | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `cuts` | 3 | 62 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| `cuts` | 5 | 92 | 66 | 26 | 54 | 128 | 0 | 0 | 71.74% | 55.00% | 62.26% |
| `cuts` | 10 | 146 | 91 | 55 | 29 | 99 | 0 | 0 | 62.33% | 75.83% | 68.42% |
| `cuts` | all | 165 | 97 | 68 | 23 | 86 | 0 | 0 | 58.79% | 80.83% | 68.07% |
| `combined`, milestone 96 | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `combined`, milestone 96 | 3 | 62 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| `combined`, milestone 96 | 5 | 93 | 67 | 26 | 53 | 128 | 0 | 0 | 72.04% | 55.83% | 62.91% |
| `combined`, milestone 96 | 10 | 147 | 92 | 55 | 28 | 99 | 0 | 0 | 62.59% | 76.67% | 68.91% |
| `combined`, milestone 96 | all | 166 | 98 | 68 | 22 | 86 | 0 | 0 | 59.04% | 81.67% | 68.53% |
| `combined` | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `combined` | 3 | 62 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| `combined` | 5 | 96 | 70 | 26 | 50 | 128 | 0 | 0 | 72.92% | 58.33% | 64.81% |
| `combined` | 10 | 156 | 101 | 55 | 19 | 99 | 0 | 0 | 64.74% | 84.17% | 73.19% |
| `combined` | all | 181 | 113 | 68 | 7 | 86 | 0 | 0 | 62.43% | 94.17% | 75.08% |
| `ranking`, milestone 96 | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `ranking`, milestone 96 | 3 | 64 | 48 | 16 | 72 | 138 | 0 | 0 | 75.00% | 40.00% | 52.17% |
| `ranking`, milestone 96 | 5 | 95 | 67 | 28 | 53 | 126 | 0 | 0 | 70.53% | 55.83% | 62.33% |
| `ranking`, milestone 96 | 10 | 149 | 91 | 58 | 29 | 96 | 0 | 0 | 61.07% | 75.83% | 67.66% |
| `ranking`, milestone 96 | all | 168 | 97 | 71 | 23 | 83 | 0 | 0 | 57.74% | 80.83% | 67.36% |
| `ranking` | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `ranking` | 3 | 64 | 48 | 16 | 72 | 138 | 0 | 0 | 75.00% | 40.00% | 52.17% |
| `ranking` | 5 | 95 | 67 | 28 | 53 | 126 | 0 | 0 | 70.53% | 55.83% | 62.33% |
| `ranking` | 10 | 149 | 91 | 58 | 29 | 96 | 0 | 0 | 61.07% | 75.83% | 67.66% |
| `ranking` | all | 168 | 97 | 71 | 23 | 83 | 0 | 0 | 57.74% | 80.83% | 67.36% |
| `combined-ranking`, milestone 96 | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `combined-ranking`, milestone 96 | 3 | 62 | 49 | 13 | 71 | 141 | 0 | 0 | 79.03% | 40.83% | 53.85% |
| `combined-ranking`, milestone 96 | 5 | 93 | 68 | 25 | 52 | 129 | 0 | 0 | 73.12% | 56.67% | 63.85% |
| `combined-ranking`, milestone 96 | 10 | 147 | 92 | 55 | 28 | 99 | 0 | 0 | 62.59% | 76.67% | 68.91% |
| `combined-ranking`, milestone 96 | all | 166 | 98 | 68 | 22 | 86 | 0 | 0 | 59.04% | 81.67% | 68.53% |
| `combined-ranking` | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `combined-ranking` | 3 | 62 | 50 | 12 | 70 | 142 | 0 | 0 | 80.65% | 41.67% | 54.95% |
| `combined-ranking` | 5 | 96 | 72 | 24 | 48 | 130 | 0 | 0 | 75.00% | 60.00% | 66.67% |
| `combined-ranking` | 10 | 156 | 102 | 54 | 18 | 100 | 0 | 0 | 65.38% | 85.00% | 73.91% |
| `combined-ranking` | all | 181 | 113 | 68 | 7 | 86 | 0 | 0 | 62.43% | 94.17% | 75.08% |
| `unconditional`, milestone 96 | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `unconditional`, milestone 96 | 3 | 62 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| `unconditional`, milestone 96 | 5 | 92 | 66 | 26 | 54 | 128 | 0 | 0 | 71.74% | 55.00% | 62.26% |
| `unconditional`, milestone 96 | 10 | 146 | 91 | 55 | 29 | 99 | 0 | 0 | 62.33% | 75.83% | 68.42% |
| `unconditional`, milestone 96 | all | 165 | 97 | 68 | 23 | 86 | 0 | 0 | 58.79% | 80.83% | 68.07% |
| `unconditional` | 1 | 23 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| `unconditional` | 3 | 62 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| `unconditional` | 5 | 95 | 69 | 26 | 51 | 128 | 0 | 0 | 72.63% | 57.50% | 64.19% |
| `unconditional` | 10 | 155 | 100 | 55 | 20 | 99 | 0 | 0 | 64.52% | 83.33% | 72.73% |
| `unconditional` | all | 180 | 112 | 68 | 8 | 86 | 0 | 0 | 62.22% | 93.33% | 74.67% |

<!-- end vantage-whole-head-full -->

## Vantage, second label draft, unchanged tests

<!-- table second-unchanged-full -->

| Order | K | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 1 | 23 | 16 | 7 | 86 | 141 | 0 | 0 | 69.57% | 15.69% | 25.60% |
| `parent` | 3 | 62 | 41 | 21 | 61 | 127 | 0 | 0 | 66.13% | 40.20% | 50.00% |
| `parent` | 5 | 92 | 58 | 34 | 44 | 114 | 0 | 0 | 63.04% | 56.86% | 59.79% |
| `parent` | 10 | 133 | 78 | 55 | 24 | 93 | 0 | 0 | 58.65% | 76.47% | 66.38% |
| `parent` | all | 144 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86% | 77.45% | 64.23% |
| `additions`, milestone 96 | 1 | 23 | 16 | 7 | 86 | 141 | 0 | 0 | 69.57% | 15.69% | 25.60% |
| `additions`, milestone 96 | 3 | 62 | 41 | 21 | 61 | 127 | 0 | 0 | 66.13% | 40.20% | 50.00% |
| `additions`, milestone 96 | 5 | 93 | 59 | 34 | 43 | 114 | 0 | 0 | 63.44% | 57.84% | 60.51% |
| `additions`, milestone 96 | 10 | 134 | 79 | 55 | 23 | 93 | 0 | 0 | 58.96% | 77.45% | 66.95% |
| `additions`, milestone 96 | all | 145 | 80 | 65 | 22 | 83 | 0 | 0 | 55.17% | 78.43% | 64.78% |
| `additions` | 1 | 23 | 16 | 7 | 86 | 141 | 0 | 0 | 69.57% | 15.69% | 25.60% |
| `additions` | 3 | 63 | 42 | 21 | 60 | 127 | 0 | 0 | 66.67% | 41.18% | 50.91% |
| `additions` | 5 | 97 | 63 | 34 | 39 | 114 | 0 | 0 | 64.95% | 61.76% | 63.32% |
| `additions` | 10 | 144 | 89 | 55 | 13 | 93 | 0 | 0 | 61.81% | 87.25% | 72.36% |
| `additions` | all | 160 | 95 | 65 | 7 | 83 | 0 | 0 | 59.38% | 93.14% | 72.52% |
| `cuts`, milestone 96 | 1 | 23 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| `cuts`, milestone 96 | 3 | 60 | 41 | 19 | 61 | 129 | 0 | 0 | 68.33% | 40.20% | 50.62% |
| `cuts`, milestone 96 | 5 | 89 | 58 | 31 | 44 | 117 | 0 | 0 | 65.17% | 56.86% | 60.73% |
| `cuts`, milestone 96 | 10 | 130 | 78 | 52 | 24 | 96 | 0 | 0 | 60.00% | 76.47% | 67.24% |
| `cuts`, milestone 96 | all | 141 | 79 | 62 | 23 | 86 | 0 | 0 | 56.03% | 77.45% | 65.02% |
| `cuts` | 1 | 23 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| `cuts` | 3 | 60 | 41 | 19 | 61 | 129 | 0 | 0 | 68.33% | 40.20% | 50.62% |
| `cuts` | 5 | 89 | 58 | 31 | 44 | 117 | 0 | 0 | 65.17% | 56.86% | 60.73% |
| `cuts` | 10 | 130 | 78 | 52 | 24 | 96 | 0 | 0 | 60.00% | 76.47% | 67.24% |
| `cuts` | all | 141 | 79 | 62 | 23 | 86 | 0 | 0 | 56.03% | 77.45% | 65.02% |
| `combined`, milestone 96 | 1 | 23 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| `combined`, milestone 96 | 3 | 60 | 41 | 19 | 61 | 129 | 0 | 0 | 68.33% | 40.20% | 50.62% |
| `combined`, milestone 96 | 5 | 90 | 59 | 31 | 43 | 117 | 0 | 0 | 65.56% | 57.84% | 61.46% |
| `combined`, milestone 96 | 10 | 131 | 79 | 52 | 23 | 96 | 0 | 0 | 60.31% | 77.45% | 67.81% |
| `combined`, milestone 96 | all | 142 | 80 | 62 | 22 | 86 | 0 | 0 | 56.34% | 78.43% | 65.57% |
| `combined` | 1 | 23 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| `combined` | 3 | 61 | 42 | 19 | 60 | 129 | 0 | 0 | 68.85% | 41.18% | 51.53% |
| `combined` | 5 | 94 | 63 | 31 | 39 | 117 | 0 | 0 | 67.02% | 61.76% | 64.29% |
| `combined` | 10 | 141 | 89 | 52 | 13 | 96 | 0 | 0 | 63.12% | 87.25% | 73.25% |
| `combined` | all | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51% | 93.14% | 73.36% |
| `ranking`, milestone 96 | 1 | 23 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| `ranking`, milestone 96 | 3 | 62 | 41 | 21 | 61 | 127 | 0 | 0 | 66.13% | 40.20% | 50.00% |
| `ranking`, milestone 96 | 5 | 92 | 58 | 34 | 44 | 114 | 0 | 0 | 63.04% | 56.86% | 59.79% |
| `ranking`, milestone 96 | 10 | 133 | 78 | 55 | 24 | 93 | 0 | 0 | 58.65% | 76.47% | 66.38% |
| `ranking`, milestone 96 | all | 144 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86% | 77.45% | 64.23% |
| `ranking` | 1 | 23 | 18 | 5 | 84 | 143 | 0 | 0 | 78.26% | 17.65% | 28.80% |
| `ranking` | 3 | 62 | 41 | 21 | 61 | 127 | 0 | 0 | 66.13% | 40.20% | 50.00% |
| `ranking` | 5 | 92 | 58 | 34 | 44 | 114 | 0 | 0 | 63.04% | 56.86% | 59.79% |
| `ranking` | 10 | 133 | 78 | 55 | 24 | 93 | 0 | 0 | 58.65% | 76.47% | 66.38% |
| `ranking` | all | 144 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86% | 77.45% | 64.23% |
| `combined-ranking`, milestone 96 | 1 | 23 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| `combined-ranking`, milestone 96 | 3 | 60 | 42 | 18 | 60 | 130 | 0 | 0 | 70.00% | 41.18% | 51.85% |
| `combined-ranking`, milestone 96 | 5 | 90 | 59 | 31 | 43 | 117 | 0 | 0 | 65.56% | 57.84% | 61.46% |
| `combined-ranking`, milestone 96 | 10 | 131 | 79 | 52 | 23 | 96 | 0 | 0 | 60.31% | 77.45% | 67.81% |
| `combined-ranking`, milestone 96 | all | 142 | 80 | 62 | 22 | 86 | 0 | 0 | 56.34% | 78.43% | 65.57% |
| `combined-ranking` | 1 | 23 | 18 | 5 | 84 | 143 | 0 | 0 | 78.26% | 17.65% | 28.80% |
| `combined-ranking` | 3 | 61 | 44 | 17 | 58 | 131 | 0 | 0 | 72.13% | 43.14% | 53.99% |
| `combined-ranking` | 5 | 94 | 64 | 30 | 38 | 118 | 0 | 0 | 68.09% | 62.75% | 65.31% |
| `combined-ranking` | 10 | 141 | 90 | 51 | 12 | 97 | 0 | 0 | 63.83% | 88.24% | 74.07% |
| `combined-ranking` | all | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51% | 93.14% | 73.36% |
| `unconditional`, milestone 96 | 1 | 23 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| `unconditional`, milestone 96 | 3 | 60 | 41 | 19 | 61 | 129 | 0 | 0 | 68.33% | 40.20% | 50.62% |
| `unconditional`, milestone 96 | 5 | 89 | 58 | 31 | 44 | 117 | 0 | 0 | 65.17% | 56.86% | 60.73% |
| `unconditional`, milestone 96 | 10 | 130 | 78 | 52 | 24 | 96 | 0 | 0 | 60.00% | 76.47% | 67.24% |
| `unconditional`, milestone 96 | all | 141 | 79 | 62 | 23 | 86 | 0 | 0 | 56.03% | 77.45% | 65.02% |
| `unconditional` | 1 | 23 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| `unconditional` | 3 | 61 | 42 | 19 | 60 | 129 | 0 | 0 | 68.85% | 41.18% | 51.53% |
| `unconditional` | 5 | 93 | 62 | 31 | 40 | 117 | 0 | 0 | 66.67% | 60.78% | 63.59% |
| `unconditional` | 10 | 140 | 88 | 52 | 14 | 96 | 0 | 0 | 62.86% | 86.27% | 72.73% |
| `unconditional` | all | 156 | 94 | 62 | 8 | 86 | 0 | 0 | 60.26% | 92.16% | 72.87% |

<!-- end second-unchanged-full -->

## Vantage, second label draft, whole head

<!-- table second-whole-head-full -->

| Order | K | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 1 | 23 | 21 | 2 | 105 | 146 | 0 | 0 | 91.30% | 16.67% | 28.19% |
| `parent` | 3 | 64 | 50 | 14 | 76 | 134 | 0 | 0 | 78.12% | 39.68% | 52.63% |
| `parent` | 5 | 95 | 70 | 25 | 56 | 123 | 0 | 0 | 73.68% | 55.56% | 63.35% |
| `parent` | 10 | 149 | 97 | 52 | 29 | 96 | 0 | 0 | 65.10% | 76.98% | 70.55% |
| `parent` | all | 168 | 103 | 65 | 23 | 83 | 0 | 0 | 61.31% | 81.75% | 70.07% |
| `additions`, milestone 96 | 1 | 23 | 21 | 2 | 105 | 146 | 0 | 0 | 91.30% | 16.67% | 28.19% |
| `additions`, milestone 96 | 3 | 64 | 50 | 14 | 76 | 134 | 0 | 0 | 78.12% | 39.68% | 52.63% |
| `additions`, milestone 96 | 5 | 96 | 71 | 25 | 55 | 123 | 0 | 0 | 73.96% | 56.35% | 63.96% |
| `additions`, milestone 96 | 10 | 150 | 98 | 52 | 28 | 96 | 0 | 0 | 65.33% | 77.78% | 71.01% |
| `additions`, milestone 96 | all | 169 | 104 | 65 | 22 | 83 | 0 | 0 | 61.54% | 82.54% | 70.51% |
| `additions` | 1 | 23 | 21 | 2 | 105 | 146 | 0 | 0 | 91.30% | 16.67% | 28.19% |
| `additions` | 3 | 64 | 50 | 14 | 76 | 134 | 0 | 0 | 78.12% | 39.68% | 52.63% |
| `additions` | 5 | 99 | 74 | 25 | 52 | 123 | 0 | 0 | 74.75% | 58.73% | 65.78% |
| `additions` | 10 | 159 | 107 | 52 | 19 | 96 | 0 | 0 | 67.30% | 84.92% | 75.09% |
| `additions` | all | 184 | 119 | 65 | 7 | 83 | 0 | 0 | 64.67% | 94.44% | 76.77% |
| `cuts`, milestone 96 | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `cuts`, milestone 96 | 3 | 62 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| `cuts`, milestone 96 | 5 | 92 | 70 | 22 | 56 | 126 | 0 | 0 | 76.09% | 55.56% | 64.22% |
| `cuts`, milestone 96 | 10 | 146 | 97 | 49 | 29 | 99 | 0 | 0 | 66.44% | 76.98% | 71.32% |
| `cuts`, milestone 96 | all | 165 | 103 | 62 | 23 | 86 | 0 | 0 | 62.42% | 81.75% | 70.79% |
| `cuts` | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `cuts` | 3 | 62 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| `cuts` | 5 | 92 | 70 | 22 | 56 | 126 | 0 | 0 | 76.09% | 55.56% | 64.22% |
| `cuts` | 10 | 146 | 97 | 49 | 29 | 99 | 0 | 0 | 66.44% | 76.98% | 71.32% |
| `cuts` | all | 165 | 103 | 62 | 23 | 86 | 0 | 0 | 62.42% | 81.75% | 70.79% |
| `combined`, milestone 96 | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `combined`, milestone 96 | 3 | 62 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| `combined`, milestone 96 | 5 | 93 | 71 | 22 | 55 | 126 | 0 | 0 | 76.34% | 56.35% | 64.84% |
| `combined`, milestone 96 | 10 | 147 | 98 | 49 | 28 | 99 | 0 | 0 | 66.67% | 77.78% | 71.79% |
| `combined`, milestone 96 | all | 166 | 104 | 62 | 22 | 86 | 0 | 0 | 62.65% | 82.54% | 71.23% |
| `combined` | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `combined` | 3 | 62 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| `combined` | 5 | 96 | 74 | 22 | 52 | 126 | 0 | 0 | 77.08% | 58.73% | 66.67% |
| `combined` | 10 | 156 | 107 | 49 | 19 | 99 | 0 | 0 | 68.59% | 84.92% | 75.89% |
| `combined` | all | 181 | 119 | 62 | 7 | 86 | 0 | 0 | 65.75% | 94.44% | 77.52% |
| `ranking`, milestone 96 | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `ranking`, milestone 96 | 3 | 64 | 51 | 13 | 75 | 135 | 0 | 0 | 79.69% | 40.48% | 53.68% |
| `ranking`, milestone 96 | 5 | 95 | 71 | 24 | 55 | 124 | 0 | 0 | 74.74% | 56.35% | 64.25% |
| `ranking`, milestone 96 | 10 | 149 | 97 | 52 | 29 | 96 | 0 | 0 | 65.10% | 76.98% | 70.55% |
| `ranking`, milestone 96 | all | 168 | 103 | 65 | 23 | 83 | 0 | 0 | 61.31% | 81.75% | 70.07% |
| `ranking` | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `ranking` | 3 | 64 | 51 | 13 | 75 | 135 | 0 | 0 | 79.69% | 40.48% | 53.68% |
| `ranking` | 5 | 95 | 71 | 24 | 55 | 124 | 0 | 0 | 74.74% | 56.35% | 64.25% |
| `ranking` | 10 | 149 | 97 | 52 | 29 | 96 | 0 | 0 | 65.10% | 76.98% | 70.55% |
| `ranking` | all | 168 | 103 | 65 | 23 | 83 | 0 | 0 | 61.31% | 81.75% | 70.07% |
| `combined-ranking`, milestone 96 | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `combined-ranking`, milestone 96 | 3 | 62 | 52 | 10 | 74 | 138 | 0 | 0 | 83.87% | 41.27% | 55.32% |
| `combined-ranking`, milestone 96 | 5 | 93 | 72 | 21 | 54 | 127 | 0 | 0 | 77.42% | 57.14% | 65.75% |
| `combined-ranking`, milestone 96 | 10 | 147 | 98 | 49 | 28 | 99 | 0 | 0 | 66.67% | 77.78% | 71.79% |
| `combined-ranking`, milestone 96 | all | 166 | 104 | 62 | 22 | 86 | 0 | 0 | 62.65% | 82.54% | 71.23% |
| `combined-ranking` | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `combined-ranking` | 3 | 62 | 53 | 9 | 73 | 139 | 0 | 0 | 85.48% | 42.06% | 56.38% |
| `combined-ranking` | 5 | 96 | 76 | 20 | 50 | 128 | 0 | 0 | 79.17% | 60.32% | 68.47% |
| `combined-ranking` | 10 | 156 | 108 | 48 | 18 | 100 | 0 | 0 | 69.23% | 85.71% | 76.60% |
| `combined-ranking` | all | 181 | 119 | 62 | 7 | 86 | 0 | 0 | 65.75% | 94.44% | 77.52% |
| `unconditional`, milestone 96 | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `unconditional`, milestone 96 | 3 | 62 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| `unconditional`, milestone 96 | 5 | 92 | 70 | 22 | 56 | 126 | 0 | 0 | 76.09% | 55.56% | 64.22% |
| `unconditional`, milestone 96 | 10 | 146 | 97 | 49 | 29 | 99 | 0 | 0 | 66.44% | 76.98% | 71.32% |
| `unconditional`, milestone 96 | all | 165 | 103 | 62 | 23 | 86 | 0 | 0 | 62.42% | 81.75% | 70.79% |
| `unconditional` | 1 | 23 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| `unconditional` | 3 | 62 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| `unconditional` | 5 | 95 | 73 | 22 | 53 | 126 | 0 | 0 | 76.84% | 57.94% | 66.06% |
| `unconditional` | 10 | 155 | 106 | 49 | 20 | 99 | 0 | 0 | 68.39% | 84.13% | 75.44% |
| `unconditional` | all | 180 | 118 | 62 | 8 | 86 | 0 | 0 | 65.56% | 93.65% | 77.12% |

<!-- end second-whole-head-full -->

## Meridian panel, unchanged tests

<!-- table panel-unchanged-full -->

| Order | K | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 1 | 19 | 16 | 3 | 51 | 156 | 0 | 0 | 84.21% | 23.88% | 37.21% |
| `parent` | 3 | 44 | 33 | 11 | 34 | 148 | 0 | 0 | 75.00% | 49.25% | 59.46% |
| `parent` | 5 | 65 | 44 | 21 | 23 | 138 | 0 | 0 | 67.69% | 65.67% | 66.67% |
| `parent` | 10 | 88 | 51 | 35 | 16 | 124 | 2 | 0 | 59.30% | 76.12% | 66.67% |
| `parent` | all | 103 | 54 | 47 | 13 | 112 | 2 | 0 | 53.47% | 80.60% | 64.29% |
| `additions`, milestone 96 | 1 | 23 | 20 | 3 | 47 | 156 | 0 | 0 | 86.96% | 29.85% | 44.44% |
| `additions`, milestone 96 | 3 | 54 | 43 | 11 | 24 | 148 | 0 | 0 | 79.63% | 64.18% | 71.07% |
| `additions`, milestone 96 | 5 | 76 | 55 | 21 | 12 | 138 | 0 | 0 | 72.37% | 82.09% | 76.92% |
| `additions`, milestone 96 | 10 | 99 | 62 | 35 | 5 | 124 | 2 | 0 | 63.92% | 92.54% | 75.61% |
| `additions`, milestone 96 | all | 114 | 65 | 47 | 2 | 112 | 2 | 0 | 58.04% | 97.01% | 72.63% |
| `additions` | 1 | 23 | 20 | 3 | 47 | 156 | 0 | 0 | 86.96% | 29.85% | 44.44% |
| `additions` | 3 | 54 | 43 | 11 | 24 | 148 | 0 | 0 | 79.63% | 64.18% | 71.07% |
| `additions` | 5 | 76 | 55 | 21 | 12 | 138 | 0 | 0 | 72.37% | 82.09% | 76.92% |
| `additions` | 10 | 99 | 62 | 35 | 5 | 124 | 2 | 0 | 63.92% | 92.54% | 75.61% |
| `additions` | all | 114 | 65 | 47 | 2 | 112 | 2 | 0 | 58.04% | 97.01% | 72.63% |
| `cuts`, milestone 96 | 1 | 19 | 16 | 3 | 51 | 156 | 0 | 0 | 84.21% | 23.88% | 37.21% |
| `cuts`, milestone 96 | 3 | 44 | 33 | 11 | 34 | 148 | 0 | 0 | 75.00% | 49.25% | 59.46% |
| `cuts`, milestone 96 | 5 | 63 | 44 | 19 | 23 | 140 | 0 | 0 | 69.84% | 65.67% | 67.69% |
| `cuts`, milestone 96 | 10 | 84 | 51 | 31 | 16 | 128 | 2 | 0 | 62.20% | 76.12% | 68.46% |
| `cuts`, milestone 96 | all | 99 | 54 | 43 | 13 | 116 | 2 | 0 | 55.67% | 80.60% | 65.85% |
| `cuts` | 1 | 19 | 16 | 3 | 51 | 156 | 0 | 0 | 84.21% | 23.88% | 37.21% |
| `cuts` | 3 | 44 | 33 | 11 | 34 | 148 | 0 | 0 | 75.00% | 49.25% | 59.46% |
| `cuts` | 5 | 63 | 44 | 19 | 23 | 140 | 0 | 0 | 69.84% | 65.67% | 67.69% |
| `cuts` | 10 | 84 | 51 | 31 | 16 | 128 | 2 | 0 | 62.20% | 76.12% | 68.46% |
| `cuts` | all | 99 | 54 | 43 | 13 | 116 | 2 | 0 | 55.67% | 80.60% | 65.85% |
| `combined`, milestone 96 | 1 | 23 | 20 | 3 | 47 | 156 | 0 | 0 | 86.96% | 29.85% | 44.44% |
| `combined`, milestone 96 | 3 | 54 | 43 | 11 | 24 | 148 | 0 | 0 | 79.63% | 64.18% | 71.07% |
| `combined`, milestone 96 | 5 | 74 | 55 | 19 | 12 | 140 | 0 | 0 | 74.32% | 82.09% | 78.01% |
| `combined`, milestone 96 | 10 | 95 | 62 | 31 | 5 | 128 | 2 | 0 | 66.67% | 92.54% | 77.50% |
| `combined`, milestone 96 | all | 110 | 65 | 43 | 2 | 116 | 2 | 0 | 60.19% | 97.01% | 74.29% |
| `combined` | 1 | 23 | 20 | 3 | 47 | 156 | 0 | 0 | 86.96% | 29.85% | 44.44% |
| `combined` | 3 | 54 | 43 | 11 | 24 | 148 | 0 | 0 | 79.63% | 64.18% | 71.07% |
| `combined` | 5 | 74 | 55 | 19 | 12 | 140 | 0 | 0 | 74.32% | 82.09% | 78.01% |
| `combined` | 10 | 95 | 62 | 31 | 5 | 128 | 2 | 0 | 66.67% | 92.54% | 77.50% |
| `combined` | all | 110 | 65 | 43 | 2 | 116 | 2 | 0 | 60.19% | 97.01% | 74.29% |
| `ranking`, milestone 96 | 1 | 19 | 17 | 2 | 50 | 157 | 0 | 0 | 89.47% | 25.37% | 39.53% |
| `ranking`, milestone 96 | 3 | 44 | 34 | 10 | 33 | 149 | 0 | 0 | 77.27% | 50.75% | 61.26% |
| `ranking`, milestone 96 | 5 | 65 | 46 | 19 | 21 | 140 | 0 | 0 | 70.77% | 68.66% | 69.70% |
| `ranking`, milestone 96 | 10 | 88 | 53 | 33 | 14 | 126 | 2 | 0 | 61.63% | 79.10% | 69.28% |
| `ranking`, milestone 96 | all | 103 | 54 | 47 | 13 | 112 | 2 | 0 | 53.47% | 80.60% | 64.29% |
| `ranking` | 1 | 19 | 17 | 2 | 50 | 157 | 0 | 0 | 89.47% | 25.37% | 39.53% |
| `ranking` | 3 | 44 | 34 | 10 | 33 | 149 | 0 | 0 | 77.27% | 50.75% | 61.26% |
| `ranking` | 5 | 65 | 46 | 19 | 21 | 140 | 0 | 0 | 70.77% | 68.66% | 69.70% |
| `ranking` | 10 | 88 | 53 | 33 | 14 | 126 | 2 | 0 | 61.63% | 79.10% | 69.28% |
| `ranking` | all | 103 | 54 | 47 | 13 | 112 | 2 | 0 | 53.47% | 80.60% | 64.29% |
| `combined-ranking`, milestone 96 | 1 | 23 | 21 | 2 | 46 | 157 | 0 | 0 | 91.30% | 31.34% | 46.67% |
| `combined-ranking`, milestone 96 | 3 | 54 | 44 | 10 | 23 | 149 | 0 | 0 | 81.48% | 65.67% | 72.73% |
| `combined-ranking`, milestone 96 | 5 | 74 | 57 | 17 | 10 | 142 | 0 | 0 | 77.03% | 85.07% | 80.85% |
| `combined-ranking`, milestone 96 | 10 | 95 | 64 | 29 | 3 | 130 | 2 | 0 | 68.82% | 95.52% | 80.00% |
| `combined-ranking`, milestone 96 | all | 110 | 65 | 43 | 2 | 116 | 2 | 0 | 60.19% | 97.01% | 74.29% |
| `combined-ranking` | 1 | 23 | 21 | 2 | 46 | 157 | 0 | 0 | 91.30% | 31.34% | 46.67% |
| `combined-ranking` | 3 | 54 | 44 | 10 | 23 | 149 | 0 | 0 | 81.48% | 65.67% | 72.73% |
| `combined-ranking` | 5 | 74 | 57 | 17 | 10 | 142 | 0 | 0 | 77.03% | 85.07% | 80.85% |
| `combined-ranking` | 10 | 95 | 64 | 29 | 3 | 130 | 2 | 0 | 68.82% | 95.52% | 80.00% |
| `combined-ranking` | all | 110 | 65 | 43 | 2 | 116 | 2 | 0 | 60.19% | 97.01% | 74.29% |
| `unconditional`, milestone 96 | 1 | 23 | 20 | 3 | 47 | 156 | 0 | 0 | 86.96% | 29.85% | 44.44% |
| `unconditional`, milestone 96 | 3 | 54 | 43 | 11 | 24 | 148 | 0 | 0 | 79.63% | 64.18% | 71.07% |
| `unconditional`, milestone 96 | 5 | 76 | 55 | 21 | 12 | 138 | 0 | 0 | 72.37% | 82.09% | 76.92% |
| `unconditional`, milestone 96 | 10 | 99 | 62 | 35 | 5 | 124 | 2 | 0 | 63.92% | 92.54% | 75.61% |
| `unconditional`, milestone 96 | all | 114 | 65 | 47 | 2 | 112 | 2 | 0 | 58.04% | 97.01% | 72.63% |
| `unconditional` | 1 | 23 | 20 | 3 | 47 | 156 | 0 | 0 | 86.96% | 29.85% | 44.44% |
| `unconditional` | 3 | 54 | 43 | 11 | 24 | 148 | 0 | 0 | 79.63% | 64.18% | 71.07% |
| `unconditional` | 5 | 76 | 55 | 21 | 12 | 138 | 0 | 0 | 72.37% | 82.09% | 76.92% |
| `unconditional` | 10 | 99 | 62 | 35 | 5 | 124 | 2 | 0 | 63.92% | 92.54% | 75.61% |
| `unconditional` | all | 114 | 65 | 47 | 2 | 112 | 2 | 0 | 58.04% | 97.01% | 72.63% |

<!-- end panel-unchanged-full -->

## Meridian panel, whole head

<!-- table panel-whole-head-full -->

| Order | K | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 1 | 20 | 20 | 0 | 64 | 159 | 0 | 0 | 100.00% | 23.81% | 38.46% |
| `parent` | 3 | 48 | 41 | 7 | 43 | 152 | 0 | 0 | 85.42% | 48.81% | 62.12% |
| `parent` | 5 | 69 | 55 | 14 | 29 | 145 | 0 | 0 | 79.71% | 65.48% | 71.90% |
| `parent` | 10 | 98 | 67 | 30 | 17 | 129 | 1 | 0 | 69.07% | 79.76% | 74.03% |
| `parent` | all | 120 | 71 | 47 | 13 | 112 | 2 | 0 | 60.17% | 84.52% | 70.30% |
| `additions`, milestone 96 | 1 | 24 | 24 | 0 | 60 | 159 | 0 | 0 | 100.00% | 28.57% | 44.44% |
| `additions`, milestone 96 | 3 | 58 | 51 | 7 | 33 | 152 | 0 | 0 | 87.93% | 60.71% | 71.83% |
| `additions`, milestone 96 | 5 | 80 | 66 | 14 | 18 | 145 | 0 | 0 | 82.50% | 78.57% | 80.49% |
| `additions`, milestone 96 | 10 | 109 | 78 | 30 | 6 | 129 | 1 | 0 | 72.22% | 92.86% | 81.25% |
| `additions`, milestone 96 | all | 131 | 82 | 47 | 2 | 112 | 2 | 0 | 63.57% | 97.62% | 77.00% |
| `additions` | 1 | 24 | 24 | 0 | 60 | 159 | 0 | 0 | 100.00% | 28.57% | 44.44% |
| `additions` | 3 | 58 | 51 | 7 | 33 | 152 | 0 | 0 | 87.93% | 60.71% | 71.83% |
| `additions` | 5 | 80 | 66 | 14 | 18 | 145 | 0 | 0 | 82.50% | 78.57% | 80.49% |
| `additions` | 10 | 109 | 78 | 30 | 6 | 129 | 1 | 0 | 72.22% | 92.86% | 81.25% |
| `additions` | all | 131 | 82 | 47 | 2 | 112 | 2 | 0 | 63.57% | 97.62% | 77.00% |
| `cuts`, milestone 96 | 1 | 20 | 20 | 0 | 64 | 159 | 0 | 0 | 100.00% | 23.81% | 38.46% |
| `cuts`, milestone 96 | 3 | 48 | 41 | 7 | 43 | 152 | 0 | 0 | 85.42% | 48.81% | 62.12% |
| `cuts`, milestone 96 | 5 | 67 | 55 | 12 | 29 | 147 | 0 | 0 | 82.09% | 65.48% | 72.85% |
| `cuts`, milestone 96 | 10 | 94 | 67 | 26 | 17 | 133 | 1 | 0 | 72.04% | 79.76% | 75.71% |
| `cuts`, milestone 96 | all | 116 | 71 | 43 | 13 | 116 | 2 | 0 | 62.28% | 84.52% | 71.72% |
| `cuts` | 1 | 20 | 20 | 0 | 64 | 159 | 0 | 0 | 100.00% | 23.81% | 38.46% |
| `cuts` | 3 | 48 | 41 | 7 | 43 | 152 | 0 | 0 | 85.42% | 48.81% | 62.12% |
| `cuts` | 5 | 67 | 55 | 12 | 29 | 147 | 0 | 0 | 82.09% | 65.48% | 72.85% |
| `cuts` | 10 | 94 | 67 | 26 | 17 | 133 | 1 | 0 | 72.04% | 79.76% | 75.71% |
| `cuts` | all | 116 | 71 | 43 | 13 | 116 | 2 | 0 | 62.28% | 84.52% | 71.72% |
| `combined`, milestone 96 | 1 | 24 | 24 | 0 | 60 | 159 | 0 | 0 | 100.00% | 28.57% | 44.44% |
| `combined`, milestone 96 | 3 | 58 | 51 | 7 | 33 | 152 | 0 | 0 | 87.93% | 60.71% | 71.83% |
| `combined`, milestone 96 | 5 | 78 | 66 | 12 | 18 | 147 | 0 | 0 | 84.62% | 78.57% | 81.48% |
| `combined`, milestone 96 | 10 | 105 | 78 | 26 | 6 | 133 | 1 | 0 | 75.00% | 92.86% | 82.98% |
| `combined`, milestone 96 | all | 127 | 82 | 43 | 2 | 116 | 2 | 0 | 65.60% | 97.62% | 78.47% |
| `combined` | 1 | 24 | 24 | 0 | 60 | 159 | 0 | 0 | 100.00% | 28.57% | 44.44% |
| `combined` | 3 | 58 | 51 | 7 | 33 | 152 | 0 | 0 | 87.93% | 60.71% | 71.83% |
| `combined` | 5 | 78 | 66 | 12 | 18 | 147 | 0 | 0 | 84.62% | 78.57% | 81.48% |
| `combined` | 10 | 105 | 78 | 26 | 6 | 133 | 1 | 0 | 75.00% | 92.86% | 82.98% |
| `combined` | all | 127 | 82 | 43 | 2 | 116 | 2 | 0 | 65.60% | 97.62% | 78.47% |
| `ranking`, milestone 96 | 1 | 20 | 20 | 0 | 64 | 159 | 0 | 0 | 100.00% | 23.81% | 38.46% |
| `ranking`, milestone 96 | 3 | 48 | 43 | 5 | 41 | 154 | 0 | 0 | 89.58% | 51.19% | 65.15% |
| `ranking`, milestone 96 | 5 | 69 | 57 | 12 | 27 | 147 | 0 | 0 | 82.61% | 67.86% | 74.51% |
| `ranking`, milestone 96 | 10 | 98 | 69 | 28 | 15 | 131 | 1 | 0 | 71.13% | 82.14% | 76.24% |
| `ranking`, milestone 96 | all | 120 | 71 | 47 | 13 | 112 | 2 | 0 | 60.17% | 84.52% | 70.30% |
| `ranking` | 1 | 20 | 20 | 0 | 64 | 159 | 0 | 0 | 100.00% | 23.81% | 38.46% |
| `ranking` | 3 | 48 | 43 | 5 | 41 | 154 | 0 | 0 | 89.58% | 51.19% | 65.15% |
| `ranking` | 5 | 69 | 57 | 12 | 27 | 147 | 0 | 0 | 82.61% | 67.86% | 74.51% |
| `ranking` | 10 | 98 | 69 | 28 | 15 | 131 | 1 | 0 | 71.13% | 82.14% | 76.24% |
| `ranking` | all | 120 | 71 | 47 | 13 | 112 | 2 | 0 | 60.17% | 84.52% | 70.30% |
| `combined-ranking`, milestone 96 | 1 | 24 | 24 | 0 | 60 | 159 | 0 | 0 | 100.00% | 28.57% | 44.44% |
| `combined-ranking`, milestone 96 | 3 | 58 | 53 | 5 | 31 | 154 | 0 | 0 | 91.38% | 63.10% | 74.65% |
| `combined-ranking`, milestone 96 | 5 | 78 | 68 | 10 | 16 | 149 | 0 | 0 | 87.18% | 80.95% | 83.95% |
| `combined-ranking`, milestone 96 | 10 | 105 | 80 | 24 | 4 | 135 | 1 | 0 | 76.92% | 95.24% | 85.11% |
| `combined-ranking`, milestone 96 | all | 127 | 82 | 43 | 2 | 116 | 2 | 0 | 65.60% | 97.62% | 78.47% |
| `combined-ranking` | 1 | 24 | 24 | 0 | 60 | 159 | 0 | 0 | 100.00% | 28.57% | 44.44% |
| `combined-ranking` | 3 | 58 | 53 | 5 | 31 | 154 | 0 | 0 | 91.38% | 63.10% | 74.65% |
| `combined-ranking` | 5 | 78 | 68 | 10 | 16 | 149 | 0 | 0 | 87.18% | 80.95% | 83.95% |
| `combined-ranking` | 10 | 105 | 80 | 24 | 4 | 135 | 1 | 0 | 76.92% | 95.24% | 85.11% |
| `combined-ranking` | all | 127 | 82 | 43 | 2 | 116 | 2 | 0 | 65.60% | 97.62% | 78.47% |
| `unconditional`, milestone 96 | 1 | 24 | 24 | 0 | 60 | 159 | 0 | 0 | 100.00% | 28.57% | 44.44% |
| `unconditional`, milestone 96 | 3 | 58 | 51 | 7 | 33 | 152 | 0 | 0 | 87.93% | 60.71% | 71.83% |
| `unconditional`, milestone 96 | 5 | 80 | 66 | 14 | 18 | 145 | 0 | 0 | 82.50% | 78.57% | 80.49% |
| `unconditional`, milestone 96 | 10 | 109 | 78 | 30 | 6 | 129 | 1 | 0 | 72.22% | 92.86% | 81.25% |
| `unconditional`, milestone 96 | all | 131 | 82 | 47 | 2 | 112 | 2 | 0 | 63.57% | 97.62% | 77.00% |
| `unconditional` | 1 | 24 | 24 | 0 | 60 | 159 | 0 | 0 | 100.00% | 28.57% | 44.44% |
| `unconditional` | 3 | 58 | 51 | 7 | 33 | 152 | 0 | 0 | 87.93% | 60.71% | 71.83% |
| `unconditional` | 5 | 80 | 66 | 14 | 18 | 145 | 0 | 0 | 82.50% | 78.57% | 80.49% |
| `unconditional` | 10 | 109 | 78 | 30 | 6 | 129 | 1 | 0 | 72.22% | 92.86% | 81.25% |
| `unconditional` | all | 131 | 82 | 47 | 2 | 112 | 2 | 0 | 63.57% | 97.62% | 77.00% |

<!-- end panel-whole-head-full -->

## All 560 changes, unchanged tests

<!-- table history-unchanged-full -->

| Order | K | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 1 | 516 | 234 | 64 | 1,294 | 2,057 | 218 | 0 | 78.52% | 15.31% | 25.63% |
| `parent` | 3 | 967 | 447 | 161 | 1,081 | 1,960 | 359 | 0 | 73.52% | 29.25% | 41.85% |
| `parent` | 5 | 1,222 | 607 | 244 | 921 | 1,877 | 371 | 0 | 71.33% | 39.73% | 51.03% |
| `parent` | 10 | 1,630 | 860 | 383 | 668 | 1,738 | 387 | 0 | 69.19% | 56.28% | 62.07% |
| `parent` | all | 2,630 | 1,447 | 770 | 81 | 1,351 | 413 | 0 | 65.27% | 94.70% | 77.28% |
| `additions`, milestone 96 | 1 | 526 | 240 | 64 | 1,288 | 2,057 | 222 | 0 | 78.95% | 15.71% | 26.20% |
| `additions`, milestone 96 | 3 | 987 | 463 | 161 | 1,065 | 1,960 | 363 | 0 | 74.20% | 30.30% | 43.03% |
| `additions`, milestone 96 | 5 | 1,246 | 627 | 244 | 901 | 1,877 | 375 | 0 | 71.99% | 41.03% | 52.27% |
| `additions`, milestone 96 | 10 | 1,658 | 884 | 383 | 644 | 1,738 | 391 | 0 | 69.77% | 57.85% | 63.26% |
| `additions`, milestone 96 | all | 2,658 | 1,471 | 770 | 57 | 1,351 | 417 | 0 | 65.64% | 96.27% | 78.06% |
| `additions` | 1 | 526 | 240 | 64 | 1,288 | 2,057 | 222 | 0 | 78.95% | 15.71% | 26.20% |
| `additions` | 3 | 987 | 463 | 161 | 1,065 | 1,960 | 363 | 0 | 74.20% | 30.30% | 43.03% |
| `additions` | 5 | 1,246 | 627 | 244 | 901 | 1,877 | 375 | 0 | 71.99% | 41.03% | 52.27% |
| `additions` | 10 | 1,658 | 884 | 383 | 644 | 1,738 | 391 | 0 | 69.77% | 57.85% | 63.26% |
| `additions` | all | 2,658 | 1,471 | 770 | 57 | 1,351 | 417 | 0 | 65.64% | 96.27% | 78.06% |
| `cuts`, milestone 96 | 1 | 516 | 235 | 63 | 1,293 | 2,058 | 218 | 0 | 78.86% | 15.38% | 25.74% |
| `cuts`, milestone 96 | 3 | 967 | 449 | 159 | 1,079 | 1,962 | 359 | 0 | 73.85% | 29.38% | 42.04% |
| `cuts`, milestone 96 | 5 | 1,219 | 610 | 238 | 918 | 1,883 | 371 | 0 | 71.93% | 39.92% | 51.35% |
| `cuts`, milestone 96 | 10 | 1,619 | 863 | 369 | 665 | 1,752 | 387 | 0 | 70.05% | 56.48% | 62.54% |
| `cuts`, milestone 96 | all | 2,610 | 1,447 | 750 | 81 | 1,371 | 413 | 0 | 65.86% | 94.70% | 77.69% |
| `cuts` | 1 | 516 | 235 | 63 | 1,293 | 2,058 | 218 | 0 | 78.86% | 15.38% | 25.74% |
| `cuts` | 3 | 967 | 449 | 159 | 1,079 | 1,962 | 359 | 0 | 73.85% | 29.38% | 42.04% |
| `cuts` | 5 | 1,219 | 610 | 238 | 918 | 1,883 | 371 | 0 | 71.93% | 39.92% | 51.35% |
| `cuts` | 10 | 1,619 | 863 | 369 | 665 | 1,752 | 387 | 0 | 70.05% | 56.48% | 62.54% |
| `cuts` | all | 2,610 | 1,447 | 750 | 81 | 1,371 | 413 | 0 | 65.86% | 94.70% | 77.69% |
| `combined`, milestone 96 | 1 | 526 | 241 | 63 | 1,287 | 2,058 | 222 | 0 | 79.28% | 15.77% | 26.31% |
| `combined`, milestone 96 | 3 | 987 | 465 | 159 | 1,063 | 1,962 | 363 | 0 | 74.52% | 30.43% | 43.22% |
| `combined`, milestone 96 | 5 | 1,243 | 630 | 238 | 898 | 1,883 | 375 | 0 | 72.58% | 41.23% | 52.59% |
| `combined`, milestone 96 | 10 | 1,647 | 887 | 369 | 641 | 1,752 | 391 | 0 | 70.62% | 58.05% | 63.72% |
| `combined`, milestone 96 | all | 2,638 | 1,471 | 750 | 57 | 1,371 | 417 | 0 | 66.23% | 96.27% | 78.47% |
| `combined` | 1 | 526 | 241 | 63 | 1,287 | 2,058 | 222 | 0 | 79.28% | 15.77% | 26.31% |
| `combined` | 3 | 987 | 465 | 159 | 1,063 | 1,962 | 363 | 0 | 74.52% | 30.43% | 43.22% |
| `combined` | 5 | 1,243 | 630 | 238 | 898 | 1,883 | 375 | 0 | 72.58% | 41.23% | 52.59% |
| `combined` | 10 | 1,647 | 887 | 369 | 641 | 1,752 | 391 | 0 | 70.62% | 58.05% | 63.72% |
| `combined` | all | 2,638 | 1,471 | 750 | 57 | 1,371 | 417 | 0 | 66.23% | 96.27% | 78.47% |
| `ranking`, milestone 96 | 1 | 516 | 247 | 56 | 1,281 | 2,065 | 213 | 0 | 81.52% | 16.16% | 26.98% |
| `ranking`, milestone 96 | 3 | 967 | 474 | 138 | 1,054 | 1,983 | 355 | 0 | 77.45% | 31.02% | 44.30% |
| `ranking`, milestone 96 | 5 | 1,222 | 646 | 209 | 882 | 1,912 | 367 | 0 | 75.56% | 42.28% | 54.22% |
| `ranking`, milestone 96 | 10 | 1,630 | 902 | 341 | 626 | 1,780 | 387 | 0 | 72.57% | 59.03% | 65.10% |
| `ranking`, milestone 96 | all | 2,630 | 1,447 | 770 | 81 | 1,351 | 413 | 0 | 65.27% | 94.70% | 77.28% |
| `ranking` | 1 | 516 | 247 | 56 | 1,281 | 2,065 | 213 | 0 | 81.52% | 16.16% | 26.98% |
| `ranking` | 3 | 967 | 474 | 138 | 1,054 | 1,983 | 355 | 0 | 77.45% | 31.02% | 44.30% |
| `ranking` | 5 | 1,222 | 646 | 209 | 882 | 1,912 | 367 | 0 | 75.56% | 42.28% | 54.22% |
| `ranking` | 10 | 1,630 | 902 | 341 | 626 | 1,780 | 387 | 0 | 72.57% | 59.03% | 65.10% |
| `ranking` | all | 2,630 | 1,447 | 770 | 81 | 1,351 | 413 | 0 | 65.27% | 94.70% | 77.28% |
| `combined-ranking`, milestone 96 | 1 | 526 | 255 | 54 | 1,273 | 2,067 | 217 | 0 | 82.52% | 16.69% | 27.76% |
| `combined-ranking`, milestone 96 | 3 | 987 | 492 | 136 | 1,036 | 1,985 | 359 | 0 | 78.34% | 32.20% | 45.64% |
| `combined-ranking`, milestone 96 | 5 | 1,243 | 669 | 203 | 859 | 1,918 | 371 | 0 | 76.72% | 43.78% | 55.75% |
| `combined-ranking`, milestone 96 | 10 | 1,647 | 926 | 330 | 602 | 1,791 | 391 | 0 | 73.73% | 60.60% | 66.52% |
| `combined-ranking`, milestone 96 | all | 2,638 | 1,471 | 750 | 57 | 1,371 | 417 | 0 | 66.23% | 96.27% | 78.47% |
| `combined-ranking` | 1 | 526 | 255 | 54 | 1,273 | 2,067 | 217 | 0 | 82.52% | 16.69% | 27.76% |
| `combined-ranking` | 3 | 987 | 492 | 136 | 1,036 | 1,985 | 359 | 0 | 78.34% | 32.20% | 45.64% |
| `combined-ranking` | 5 | 1,243 | 669 | 203 | 859 | 1,918 | 371 | 0 | 76.72% | 43.78% | 55.75% |
| `combined-ranking` | 10 | 1,647 | 926 | 330 | 602 | 1,791 | 391 | 0 | 73.73% | 60.60% | 66.52% |
| `combined-ranking` | all | 2,638 | 1,471 | 750 | 57 | 1,371 | 417 | 0 | 66.23% | 96.27% | 78.47% |
| `unconditional`, milestone 96 | 1 | 526 | 240 | 64 | 1,288 | 2,057 | 222 | 0 | 78.95% | 15.71% | 26.20% |
| `unconditional`, milestone 96 | 3 | 985 | 461 | 161 | 1,067 | 1,960 | 363 | 0 | 74.12% | 30.17% | 42.88% |
| `unconditional`, milestone 96 | 5 | 1,242 | 623 | 244 | 905 | 1,877 | 375 | 0 | 71.86% | 40.77% | 52.03% |
| `unconditional`, milestone 96 | 10 | 1,653 | 879 | 383 | 649 | 1,738 | 391 | 0 | 69.65% | 57.53% | 63.01% |
| `unconditional`, milestone 96 | all | 2,653 | 1,466 | 770 | 62 | 1,351 | 417 | 0 | 65.56% | 95.94% | 77.90% |
| `unconditional` | 1 | 526 | 240 | 64 | 1,288 | 2,057 | 222 | 0 | 78.95% | 15.71% | 26.20% |
| `unconditional` | 3 | 985 | 461 | 161 | 1,067 | 1,960 | 363 | 0 | 74.12% | 30.17% | 42.88% |
| `unconditional` | 5 | 1,242 | 623 | 244 | 905 | 1,877 | 375 | 0 | 71.86% | 40.77% | 52.03% |
| `unconditional` | 10 | 1,653 | 879 | 383 | 649 | 1,738 | 391 | 0 | 69.65% | 57.53% | 63.01% |
| `unconditional` | all | 2,653 | 1,466 | 770 | 62 | 1,351 | 417 | 0 | 65.56% | 95.94% | 77.90% |

<!-- end history-unchanged-full -->

## All 560 changes, whole head

<!-- table history-whole-head-full -->

| Order | K | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 1 | 529 | 260 | 52 | 1,515 | 2,069 | 217 | 0 | 83.33% | 14.65% | 24.92% |
| `parent` | 3 | 995 | 503 | 137 | 1,272 | 1,984 | 355 | 0 | 78.59% | 28.34% | 41.66% |
| `parent` | 5 | 1,257 | 673 | 217 | 1,102 | 1,904 | 367 | 0 | 75.62% | 37.92% | 50.51% |
| `parent` | 10 | 1,699 | 963 | 352 | 812 | 1,769 | 384 | 0 | 73.23% | 54.25% | 62.33% |
| `parent` | all | 2,875 | 1,691 | 770 | 84 | 1,351 | 414 | 0 | 68.71% | 95.27% | 79.84% |
| `additions`, milestone 96 | 1 | 537 | 264 | 52 | 1,511 | 2,069 | 221 | 0 | 83.54% | 14.87% | 25.25% |
| `additions`, milestone 96 | 3 | 1,015 | 519 | 137 | 1,256 | 1,984 | 359 | 0 | 79.12% | 29.24% | 42.70% |
| `additions`, milestone 96 | 5 | 1,280 | 692 | 217 | 1,083 | 1,904 | 371 | 0 | 76.13% | 38.99% | 51.56% |
| `additions`, milestone 96 | 10 | 1,727 | 987 | 352 | 788 | 1,769 | 388 | 0 | 73.71% | 55.61% | 63.39% |
| `additions`, milestone 96 | all | 2,903 | 1,715 | 770 | 60 | 1,351 | 418 | 0 | 69.01% | 96.62% | 80.52% |
| `additions` | 1 | 537 | 264 | 52 | 1,511 | 2,069 | 221 | 0 | 83.54% | 14.87% | 25.25% |
| `additions` | 3 | 1,015 | 519 | 137 | 1,256 | 1,984 | 359 | 0 | 79.12% | 29.24% | 42.70% |
| `additions` | 5 | 1,280 | 692 | 217 | 1,083 | 1,904 | 371 | 0 | 76.13% | 38.99% | 51.56% |
| `additions` | 10 | 1,727 | 987 | 352 | 788 | 1,769 | 388 | 0 | 73.71% | 55.61% | 63.39% |
| `additions` | all | 2,903 | 1,715 | 770 | 60 | 1,351 | 418 | 0 | 69.01% | 96.62% | 80.52% |
| `cuts`, milestone 96 | 1 | 529 | 261 | 51 | 1,514 | 2,070 | 217 | 0 | 83.65% | 14.70% | 25.01% |
| `cuts`, milestone 96 | 3 | 995 | 505 | 135 | 1,270 | 1,986 | 355 | 0 | 78.91% | 28.45% | 41.82% |
| `cuts`, milestone 96 | 5 | 1,254 | 676 | 211 | 1,099 | 1,910 | 367 | 0 | 76.21% | 38.08% | 50.79% |
| `cuts`, milestone 96 | 10 | 1,688 | 966 | 338 | 809 | 1,783 | 384 | 0 | 74.08% | 54.42% | 62.75% |
| `cuts`, milestone 96 | all | 2,855 | 1,691 | 750 | 84 | 1,371 | 414 | 0 | 69.27% | 95.27% | 80.22% |
| `cuts` | 1 | 529 | 261 | 51 | 1,514 | 2,070 | 217 | 0 | 83.65% | 14.70% | 25.01% |
| `cuts` | 3 | 995 | 505 | 135 | 1,270 | 1,986 | 355 | 0 | 78.91% | 28.45% | 41.82% |
| `cuts` | 5 | 1,254 | 676 | 211 | 1,099 | 1,910 | 367 | 0 | 76.21% | 38.08% | 50.79% |
| `cuts` | 10 | 1,688 | 966 | 338 | 809 | 1,783 | 384 | 0 | 74.08% | 54.42% | 62.75% |
| `cuts` | all | 2,855 | 1,691 | 750 | 84 | 1,371 | 414 | 0 | 69.27% | 95.27% | 80.22% |
| `combined`, milestone 96 | 1 | 537 | 265 | 51 | 1,510 | 2,070 | 221 | 0 | 83.86% | 14.93% | 25.35% |
| `combined`, milestone 96 | 3 | 1,015 | 521 | 135 | 1,254 | 1,986 | 359 | 0 | 79.42% | 29.35% | 42.86% |
| `combined`, milestone 96 | 5 | 1,277 | 695 | 211 | 1,080 | 1,910 | 371 | 0 | 76.71% | 39.15% | 51.85% |
| `combined`, milestone 96 | 10 | 1,716 | 990 | 338 | 785 | 1,783 | 388 | 0 | 74.55% | 55.77% | 63.81% |
| `combined`, milestone 96 | all | 2,883 | 1,715 | 750 | 60 | 1,371 | 418 | 0 | 69.57% | 96.62% | 80.90% |
| `combined` | 1 | 537 | 265 | 51 | 1,510 | 2,070 | 221 | 0 | 83.86% | 14.93% | 25.35% |
| `combined` | 3 | 1,015 | 521 | 135 | 1,254 | 1,986 | 359 | 0 | 79.42% | 29.35% | 42.86% |
| `combined` | 5 | 1,277 | 695 | 211 | 1,080 | 1,910 | 371 | 0 | 76.71% | 39.15% | 51.85% |
| `combined` | 10 | 1,716 | 990 | 338 | 785 | 1,783 | 388 | 0 | 74.55% | 55.77% | 63.81% |
| `combined` | all | 2,883 | 1,715 | 750 | 60 | 1,371 | 418 | 0 | 69.57% | 96.62% | 80.90% |
| `ranking`, milestone 96 | 1 | 529 | 270 | 46 | 1,505 | 2,075 | 213 | 0 | 85.44% | 15.21% | 25.82% |
| `ranking`, milestone 96 | 3 | 995 | 525 | 119 | 1,250 | 2,002 | 351 | 0 | 81.52% | 29.58% | 43.41% |
| `ranking`, milestone 96 | 5 | 1,257 | 705 | 189 | 1,070 | 1,932 | 363 | 0 | 78.86% | 39.72% | 52.83% |
| `ranking`, milestone 96 | 10 | 1,699 | 987 | 326 | 788 | 1,795 | 386 | 0 | 75.17% | 55.61% | 63.92% |
| `ranking`, milestone 96 | all | 2,875 | 1,691 | 770 | 84 | 1,351 | 414 | 0 | 68.71% | 95.27% | 79.84% |
| `ranking` | 1 | 529 | 270 | 46 | 1,505 | 2,075 | 213 | 0 | 85.44% | 15.21% | 25.82% |
| `ranking` | 3 | 995 | 525 | 119 | 1,250 | 2,002 | 351 | 0 | 81.52% | 29.58% | 43.41% |
| `ranking` | 5 | 1,257 | 705 | 189 | 1,070 | 1,932 | 363 | 0 | 78.86% | 39.72% | 52.83% |
| `ranking` | 10 | 1,699 | 987 | 326 | 788 | 1,795 | 386 | 0 | 75.17% | 55.61% | 63.92% |
| `ranking` | all | 2,875 | 1,691 | 770 | 84 | 1,351 | 414 | 0 | 68.71% | 95.27% | 79.84% |
| `combined-ranking`, milestone 96 | 1 | 537 | 276 | 44 | 1,499 | 2,077 | 217 | 0 | 86.25% | 15.55% | 26.35% |
| `combined-ranking`, milestone 96 | 3 | 1,015 | 543 | 117 | 1,232 | 2,004 | 355 | 0 | 82.27% | 30.59% | 44.60% |
| `combined-ranking`, milestone 96 | 5 | 1,277 | 728 | 182 | 1,047 | 1,939 | 367 | 0 | 80.00% | 41.01% | 54.23% |
| `combined-ranking`, milestone 96 | 10 | 1,716 | 1,011 | 315 | 764 | 1,806 | 390 | 0 | 76.24% | 56.96% | 65.20% |
| `combined-ranking`, milestone 96 | all | 2,883 | 1,715 | 750 | 60 | 1,371 | 418 | 0 | 69.57% | 96.62% | 80.90% |
| `combined-ranking` | 1 | 537 | 276 | 44 | 1,499 | 2,077 | 217 | 0 | 86.25% | 15.55% | 26.35% |
| `combined-ranking` | 3 | 1,015 | 543 | 117 | 1,232 | 2,004 | 355 | 0 | 82.27% | 30.59% | 44.60% |
| `combined-ranking` | 5 | 1,277 | 728 | 182 | 1,047 | 1,939 | 367 | 0 | 80.00% | 41.01% | 54.23% |
| `combined-ranking` | 10 | 1,716 | 1,011 | 315 | 764 | 1,806 | 390 | 0 | 76.24% | 56.96% | 65.20% |
| `combined-ranking` | all | 2,883 | 1,715 | 750 | 60 | 1,371 | 418 | 0 | 69.57% | 96.62% | 80.90% |
| `unconditional`, milestone 96 | 1 | 537 | 264 | 52 | 1,511 | 2,069 | 221 | 0 | 83.54% | 14.87% | 25.25% |
| `unconditional`, milestone 96 | 3 | 1,013 | 517 | 137 | 1,258 | 1,984 | 359 | 0 | 79.05% | 29.13% | 42.57% |
| `unconditional`, milestone 96 | 5 | 1,276 | 688 | 217 | 1,087 | 1,904 | 371 | 0 | 76.02% | 38.76% | 51.34% |
| `unconditional`, milestone 96 | 10 | 1,722 | 982 | 352 | 793 | 1,769 | 388 | 0 | 73.61% | 55.32% | 63.17% |
| `unconditional`, milestone 96 | all | 2,898 | 1,710 | 770 | 65 | 1,351 | 418 | 0 | 68.95% | 96.34% | 80.38% |
| `unconditional` | 1 | 537 | 264 | 52 | 1,511 | 2,069 | 221 | 0 | 83.54% | 14.87% | 25.25% |
| `unconditional` | 3 | 1,013 | 517 | 137 | 1,258 | 1,984 | 359 | 0 | 79.05% | 29.13% | 42.57% |
| `unconditional` | 5 | 1,276 | 688 | 217 | 1,087 | 1,904 | 371 | 0 | 76.02% | 38.76% | 51.34% |
| `unconditional` | 10 | 1,722 | 982 | 352 | 793 | 1,769 | 388 | 0 | 73.61% | 55.32% | 63.17% |
| `unconditional` | all | 2,898 | 1,710 | 770 | 65 | 1,351 | 418 | 0 | 68.95% | 96.34% | 80.38% |

<!-- end history-whole-head-full -->

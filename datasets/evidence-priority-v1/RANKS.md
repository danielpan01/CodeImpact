# Webcolors ranking and exact misses

The two scopes coincide. Read down either rank column to the desired
cutoff for its picks. All affected rows below that cutoff are its misses.
The score shown is the published score. Only row 2 uses 40 in the diagnostic.
Every path has both-revision evidence. The module rows reach the production
module via the local test module and its import.

| Published | Diagnostic | Score | Draft | Stable ID | Target in src/webcolors.py |
| ---: | ---: | ---: | --- | --- | --- |
| 1 | 1 | 85 | affected | `tests/test_conformance.py::ConformanceTests.test_svg_definition_conformance` | `name_to_rgb` |
| 2 | 30 | 85 | affected | `tests/test_conversion.py::HexConversionTests.test_hex_to_rgb` | `hex_to_rgb` |
| 3 | 2 | 85 | affected | `tests/test_conversion.py::NameConversionTests.test_name_to_rgb` | `name_to_rgb` |
| 4 | 3 | 85 | affected | `tests/test_html5.py::HTML5Tests.test_parse_legacy_color_hex` | `hex_to_rgb` |
| 5 | 4 | 84 | unaffected | `tests/test_conformance.py::ConformanceTests.test_html_definition_conformance` | `name_to_hex` |
| 6 | 5 | 84 | affected | `tests/test_conversion.py::IntegerRGBConversionTests.test_rgb_to_hex` | `rgb_to_hex` |
| 7 | 6 | 84 | affected | `tests/test_conversion.py::IntegerRGBConversionTests.test_rgb_to_rgb_percent` | `rgb_to_rgb_percent` |
| 8 | 7 | 84 | unaffected | `tests/test_conversion.py::NameConversionTests.test_name_to_hex` | `name_to_hex` |
| 9 | 8 | 84 | unaffected | `tests/test_conversion.py::NameConversionTests.test_name_to_hex_specs` | `name_to_hex` |
| 10 | 9 | 84 | affected | `tests/test_conversion.py::PercentRGBConversionTests.test_rgb_percent_to_rgb` | `rgb_percent_to_rgb` |
| 11 | 10 | 84 | unaffected | `tests/test_normalization.py::NormalizationTests.test_normalize_hex` | `normalize_hex` |
| 12 | 11 | 84 | affected | `tests/test_normalization.py::NormalizationTests.test_normalize_integer_triplet` | `normalize_integer_triplet` |
| 13 | 12 | 84 | affected | `tests/test_normalization.py::NormalizationTests.test_normalize_percent_triplet` | `normalize_percent_triplet` |
| 14 | 13 | 83 | unaffected | `tests/test_conversion.py::HexConversionTests.test_hex_to_name` | `hex_to_name` |
| 15 | 14 | 83 | unaffected | `tests/test_conversion.py::HexConversionTests.test_hex_to_name_specs` | `hex_to_name` |
| 16 | 15 | 83 | affected | `tests/test_conversion.py::IntegerRGBConversionTests.test_rgb_to_name` | `rgb_to_name` |
| 17 | 16 | 83 | affected | `tests/test_conversion.py::IntegerRGBConversionTests.test_rgb_to_name_specs` | `rgb_to_name` |
| 18 | 17 | 83 | affected | `tests/test_html5.py::HTML5Tests.test_parse_legacy_color` | `html5_parse_legacy_color` |
| 19 | 18 | 83 | affected | `tests/test_html5.py::HTML5Tests.test_parse_legacy_color_names` | `html5_parse_legacy_color` |
| 20 | 19 | 82 | affected | `tests/test_conversion.py::PercentRGBConversionTests.test_rgb_percent_to_name` | `rgb_percent_to_name` |
| 21 | 20 | 82 | affected | `tests/test_conversion.py::PercentRGBConversionTests.test_rgb_percent_to_name_specs` | `rgb_percent_to_name` |
| 22 | 21 | 82 | affected | `tests/test_html5.py::HTML5Tests.test_parse_simple_color` | `html5_parse_simple_color` |
| 23 | 22 | 82 | unaffected | `tests/test_normalization.py::NormalizationTests.test_normalize_integer_rgb` | `_normalize_integer_rgb` |
| 24 | 23 | 82 | affected | `tests/test_normalization.py::NormalizationTests.test_normalize_percent_rgb` | `_normalize_percent_rgb` |
| 25 | 24 | 81 | affected | `tests/test_conversion.py::HexConversionTests.test_hex_to_rgb_percent` | `hex_to_rgb_percent` |
| 26 | 25 | 81 | affected | `tests/test_conversion.py::NameConversionTests.test_name_to_rgb_percent` | `name_to_rgb_percent` |
| 27 | 26 | 81 | affected | `tests/test_conversion.py::PercentRGBConversionTests.test_rgb_percent_to_hex` | `rgb_percent_to_hex` |
| 28 | 27 | 81 | affected | `tests/test_html5.py::HTML5Tests.test_serialize_simple_color` | `html5_serialize_simple_color` |
| 29 | 28 | 40 | affected | `tests/test_conversion.py::ConversionTests.test_spelling_variants` | `<module>` |
| 30 | 29 | 40 | unaffected | `tests/test_conversion.py::HexConversionTests.test_hex_to_name_unnamed` | `<module>` |
| 31 | 31 | 40 | affected | `tests/test_conversion.py::IntegerRGBConversionTests.test_rgb_to_name_unnamed` | `<module>` |
| 32 | 32 | 40 | unaffected | `tests/test_conversion.py::NameConversionTests.test_name_to_hex_bad_name` | `<module>` |
| 33 | 33 | 40 | affected | `tests/test_conversion.py::PercentRGBConversionTests.test_rgb_percent_to_name_unnamed` | `<module>` |
| 34 | 34 | 40 | unaffected | `tests/test_html5.py::HTML5Tests.test_parse_legacy_color_error` | `<module>` |
| 35 | 35 | 40 | unaffected | `tests/test_html5.py::HTML5Tests.test_parse_simple_color_error` | `<module>` |
| 36 | 36 | 40 | unaffected | `tests/test_normalization.py::NormalizationTests.test_normalize_hex_format` | `<module>` |

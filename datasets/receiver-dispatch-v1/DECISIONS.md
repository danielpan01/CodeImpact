# Development decision ledger

Every pick in the union of the prior and combined orders for the four former holdout cases is listed here. The first two ranks are whole-head positions. A dash means absent. Original witnesses for filtered recommendations are preserved. Use [the inspector](GUIDE.md) for full dependency chains.

## `arg_bencode`

| Test | Prior | Combined | Draft | Evidence or first limit |
| --- | ---: | ---: | --- | --- |
| `tests/test_torrent.py::test_bogus` | 1 | 1 | affected | Direct edit. |
| `tests/test_torrent.py::test_create` | 2 | 2 | unaffected | No bilateral closure for independent Torrent construction and companion-module paths. |
| `tests/test_torrent.py::test_from_string` | 3 | 3 | unaffected | 4:spam is a scalar. No exclusion proof for Torrent initialization or companion registration. |
| `tests/test_torrent.py::test_getters_dir` | 4 | 4 | uncertain | The binary fixture content is outside the pinned text contract. |
| `tests/test_torrent.py::test_getters_simple` | 5 | 5 | uncertain | The binary fixture content is outside the pinned text contract. |
| `tests/test_torrent.py::test_setters` | 6 | 6 | unaffected | No bilateral closure for independent Torrent construction and companion-module paths. |
| `tests/test_torrent.py::test_setters_httpseed` | 7 | 7 | unaffected | No bilateral closure for independent Torrent construction and companion-module paths. |
| `tests/test_torrent.py::test_setters_webseed` | 8 | 8 | unaffected | No bilateral closure for independent Torrent construction and companion-module paths. |
| `tests/test_torrent.py::test_str` | 9 | 9 | uncertain | The binary fixture content is outside the pinned text contract. |
| `tests/test_torrent.py::test_to_file` | 10 | 10 | uncertain | The binary fixture content is outside the pinned text contract. |
| `tests/test_bencode.py::test_decode_errors` | 11 | 11 | unaffected | The initial u bypasses compression. The raises block and independent module paths lack a closed negative proof. |
| `tests/test_bencode.py::test_read_file` | 12 | 12 | uncertain | The binary fixture content is outside the pinned text contract. |
| `tests/test_bencode.py::test_read_file_dir` | 13 | 13 | uncertain | The binary fixture content is outside the pinned text contract. |
| `tests/test_bencode.py::test_decode_simple` | – | 14 | affected | The stored class receiver reaches the changed operation on both sides. Calls (base → head) 44, 189 → 44, 196. |

## `arg_tokens`

| Test | Prior | Combined | Draft | Evidence or first limit |
| --- | ---: | ---: | --- | --- |
| `tests/test_invalid_tokens.py::test_invalid_tokens` | 1 | 1 | affected | Directly edited test. `InvalidTokens` constructed at 36 → 39. Calls (base → head) 37 → 40. |
| `tests/test_base_calls.py::test_base_call` | 2 | 2 | affected | Registry selects InvalidTokens.execute through its base class. Calls (base → head) 14 → 14. |
| `tests/test_comment_linebreaks.py::test_comment_linebreaks` | 3 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `CommentLinebreaks` constructed at 35–37, 44–46 → 35–37, 44–46. Calls (base → head) 38, 47 → 38, 47. |
| `tests/test_comment_similarity.py::test_comment_similarity` | 4 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `CheckCommentSimilarity` constructed at 15–17 → 15–17. Calls (base → head) 18 → 18. |
| `tests/test_duplicate_keys.py::test_duplicate_keys` | 5 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `DuplicateKeys` constructed at 36, 42 → 36, 42. Calls (base → head) 37, 43 → 37, 43. |
| `tests/test_has_comments.py::test_has_comments` | 6 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `HasComments` constructed at 23, 30 → 23, 30. Calls (base → head) 24, 31 → 24, 31. |
| `tests/test_has_value.py::test_has_value` | 7 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `HasValue` constructed at 19, 27 → 19, 27. Calls (base → head) 20, 28 → 20, 28. |
| `tests/test_key_length.py::test_key_length` | 8 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `KeyLength` constructed at 29, 35 → 29, 35. Calls (base → head) 30, 36 → 30, 36. |
| `tests/test_objectivec_alternative_tokens.py::test_alternative_tokens` | 9 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `ObjectivecAlternativeTokens` constructed at 20–22, 29–31 → 20–22, 29–31. Calls (base → head) 23, 32 → 23, 32. |
| `tests/test_placeholder_token_explanation.py::test_placeholder_token_explanation` | 10 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `PlaceholderTokenExplanation` constructed at 65–67 → 65–67. Calls (base → head) 68 → 68. |
| `tests/test_position_identifiers.py::test_token_position_identifiers` | 11 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `TokenPositionIdentifiers` constructed at 50–52 → 50–52. Calls (base → head) 53 → 53. |
| `tests/test_swift_interpolation.py::test_alternative_tokens` | 12 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `SwiftInterpolation` constructed at 29–31, 38–40 → 29–31, 38–40. Calls (base → head) 32, 41 → 32, 41. |
| `tests/test_token_adjacency.py::test_token_adjacency` | 13 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `TokenAdjacency` constructed at 39–41, 48–50 → 39–41, 48–50. Calls (base → head) 42, 51 → 42, 51. |
| `tests/test_token_matching.py::test_token_matching` | 14 | – | unaffected | Dedicated validator dispatch bypasses InvalidTokens. `TokenMatching` constructed at 73 → 73. Calls (base → head) 74 → 74. |

## `arg_config`

| Test | Prior | Combined | Draft | Evidence or first limit |
| --- | ---: | ---: | --- | --- |
| `tests/test_argparse.py::TestArgparse.test_cmdl_with_args` | 1 | – | unaffected | Superclass argument extraction bypasses the loading override. Namespace default, config `config.toml`. Calls (base → head) 26 → 26. |
| `tests/test_argparse.py::TestArgparse.test_cmdl_with_args_as_param` | 2 | – | unaffected | Superclass argument extraction bypasses the loading override. Namespace default, config `config.toml`. Calls (base → head) 38 → 38. |
| `tests/test_argparse.py::TestArgparse.test_cmdl_with_namespace` | 3 | – | unaffected | Superclass argument extraction bypasses the loading override. Namespace namespace, config `config.toml`. Calls (base → head) 55 → 55. |
| `tests/test_argparse.py::TestArgparse.test_cmdl_without_args` | 4 | – | unaffected | Superclass argument extraction bypasses the loading override. Namespace default, config absent. Calls (base → head) 13 → 13. |
| `tests/test_argparse.py::TestArgparse.test_combined_section` | 5 | 1 | affected | Nonempty configuration reaches the load attempt. Namespace default, config `./tests/config.toml`. Calls (base → head) 173 → 173. |
| `tests/test_argparse.py::TestArgparse.test_missing_section` | 6 | 2 | affected | Nonempty configuration reaches the load attempt. Namespace default, config `./tests/config.toml`. Calls (base → head) 154 → 154. |
| `tests/test_argparse.py::TestArgparse.test_missing_toml` | 7 | 3 | affected | Nonempty configuration reaches the load attempt. Namespace default, config `./tests/missing.toml`. Calls (base → head) 137 → 137. |
| `tests/test_argparse.py::TestArgparse.test_parse_args` | 8 | 4 | affected | Nonempty configuration reaches the load attempt. Namespace default, config `./tests/config.toml`. Calls (base → head) 98 → 98. |
| `tests/test_argparse.py::TestArgparse.test_parse_args_with_namespace` | 9 | 5 | affected | Nonempty configuration reaches the load attempt. Namespace namespace, config `./tests/config.toml`. Calls (base → head) 124–127 → 124–127. |
| `tests/test_argparse.py::TestArgparse.test_remove_nested_keys` | 10 | 6 | affected | Nonempty configuration reaches the load attempt. Namespace direct, config `./tests/config.toml`. Calls (base → head) 77 → 77. |

## `arg_timezone`

| Test | Prior | Combined | Draft | Evidence or first limit |
| --- | ---: | ---: | --- | --- |
| `tests/test_api.py::test__dict` | 1 | 1 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_array_sep` | 2 | 2 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_bug_144` | 3 | 3 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_bug_196` | 4 | 4 | unaffected | No contract for decoder and date helper selection. Naive now has no offset. Either short or a dot at 19. |
| `tests/test_api.py::test_bug_430` | 5 | 5 | unaffected | No contract for decoder and date helper selection. Invalid input exits before long timestamp handling. |
| `tests/test_api.py::test_comment_preserve_decoder_encoder` | 6 | 6 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_commutativity` | 7 | 7 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_decimal` | 8 | 8 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_deepcopy_timezone` | 9 | 9 | affected | No contract for decoder and date helper selection. Both sides parse the offset literal at test_api:289 via loads → load_line → load_value:890 → _load_date. Length 25 and a minus at index 19 select the timezone call. TEST_STR only supplies short integers. |
| `tests/test_api.py::test_dict_decoder` | 10 | 10 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_dump` | 11 | 11 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_exceptions` | 12 | 12 | unaffected | No contract for decoder and date helper selection. Invalid input exits before long timestamp handling. |
| `tests/test_api.py::test_inline_dict` | 13 | 13 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_invalid_tests` | 14 | 14 | uncertain | No contract for decoder and date helper selection. External toml-test tree absent. No claim about separately provisioned examples. |
| `tests/test_api.py::test_numpy_floats` | 15 | 15 | uncertain | No contract for decoder and date helper selection. The optional external numeric formatter controls length. No fixed width assumed. |
| `tests/test_api.py::test_numpy_ints` | 16 | 16 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_ordered` | 17 | 17 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_paths` | 18 | 18 | affected | No contract for decoder and date helper selection. Loading test.toml reaches the owner date. Its Z at index 19 selects the edited constructor. |
| `tests/test_api.py::test_tuple` | 19 | 19 | unaffected | No contract for decoder and date helper selection. No long unquoted timestamp-like value. This example only encodes, exits early, or decodes quoted data and short scalar values. |
| `tests/test_api.py::test_valid_tests` | 20 | 20 | uncertain | No contract for decoder and date helper selection. External toml-test tree absent. No claim about separately provisioned examples. |
| `tests/test_api.py::test_warnings` | 21 | 21 | affected | No contract for decoder and date helper selection. Loading test.toml reaches the owner date. Its Z at index 19 selects the edited constructor. |

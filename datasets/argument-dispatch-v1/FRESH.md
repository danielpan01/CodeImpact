# First fresh comparison

**No strict gain on a fresh change.** All 13 arms returned the same
ordered IDs in all four cases. The [first receipt](fresh-first.json)
has no new argument decision, call proof or removal. This is a tie
in membership and ranking at each budget and in both pools. There
is no new explanation or uncapped precision win. Keep the candidate
offline. The following are draft judgments, pending independent review.

| Pool | K | Classified precision | Recall | Missed | Uncertain picks | Unclassified picks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole head | 1 | 2/4 | 2/13 | 11 | 0 | 0 |
| Whole head | 3 | 3/12 | 3/13 | 10 | 0 | 0 |
| Whole head | 5 | 4/18 | 4/13 | 9 | 2 | 0 |
| Whole head | 10 | 10/36 | 10/13 | 3 | 4 | 0 |
| Whole head | all | 12/49 | 12/13 | 1 | 9 | 0 |
| Unchanged | 1 | 1/4 | 1/11 | 10 | 0 | 0 |
| Unchanged | 3 | 1/11 | 1/11 | 10 | 1 | 0 |
| Unchanged | 5 | 2/18 | 2/11 | 9 | 2 | 0 |
| Unchanged | 10 | 8/36 | 8/11 | 3 | 4 | 0 |
| Unchanged | all | 10/47 | 10/11 | 1 | 9 | 0 |

The [source-only protocol](screen/PROTOCOL.md) selected two cases in each
group. The [screen](screen/TRACE.md) records the overlaps. In total
three changes have a fixture path and three have a literal path.
No group was empty. This small purposive sample tests the mechanisms
broadly. None repeats the specialized scanner, preview or block grammar.
The general guard also requires a simpler import and return shape than
these programs supply. This limits what the tie can establish.

## Where the proof stops

* **tomlparse** returns all six affected and four unaffected definitions.
  The unchanged configuration loader example ranks ninth. Its control
  ranks first and only extracts arguments. Both witnesses end at the same
  module. Resolving superclass option parsing and the namespace passed
  to the bound method is outside the new rule.
* **LocalizationKit** returns two affected and twelve unaffected IDs.
  The base caller ranks second behind the direct test. Its graph reaches
  `run_tests` and then follows imports to the validator module.
  The fixture blacklist and discovered validator class would have to
  determine which `execute` receiver runs. The control ranks eighth.
* **toml** returns three affected, fifteen unaffected and three uncertain.
  Both the literal offset example (rank nine) and integer table control
  (first) have a decoder module endpoint. The helper path requires the
  decoder instance, parsed value and date substring through several methods.
* **torrentool** returns the directly added test, six unaffected and six
  uncertain definitions. It misses `tests/test_bencode.py::test_decode_simple`
  in both pools. At line 8 the module stores `Bencode.read_string` in
  `decode`. The test's only outgoing edge is module membership. No
  call resolves that stored class method or the inner `cls.decode`.
  The loop must also distinguish the final list terminator at test
  line 44 from an e consumed inside a length-prefixed string or integer.
  The invalid-prefix control ranks eleventh. Its module path cannot
  prove compression. This finding was recorded after sealing. No rule,
  input or judgment was changed in response.

The exact picks below give all 37 draft false positives and all nine
uncertain selections. There were no unclassified IDs. The only directly
edited definitions are `tests/test_invalid_tokens.py::test_invalid_tokens`
and `tests/test_torrent.py::test_bogus`. [Budget tables](METRICS.md)
keep the development observations separate.

## First whole-head orders and misses

Ranks are one-based. Filter out the direct edits before cutting to obtain
the unchanged order. A path is the recorded explanation. Its endpoint may
stop short of the operation in the source judgment. The per-revision
site tuples and complete source are in the linked receipts.

### [florianmahner/tomlparse](screen/arg_config.json) · `arg_config`

MIT. `a50b217df95646a1ffac4b9cb35d03383938bff0` → `714280524f7c00340b83ccb9efc0f9b65d494cde`.

In both snapshots explicit arguments at 124–127 pass through extract_args (67–75). A nonempty config skips the early return and selects load_toml (127 / 126). The control uses only superclass parsing.

All 13 arms. Missed affected IDs — None.

| Rank | Pick | Draft label | Combined witness |
| ---: | --- | --- | --- |
| 1 | `tests/test_argparse.py::TestArgparse.test_cmdl_with_args` | unaffected | conservative (both) → `tomlparse/argparse.py::<module>` |
| 2 | `tests/test_argparse.py::TestArgparse.test_cmdl_with_args_as_param` | unaffected | conservative (both) → `tomlparse/argparse.py::<module>` |
| 3 | `tests/test_argparse.py::TestArgparse.test_cmdl_with_namespace` | unaffected | conservative (both) → `tomlparse/argparse.py::<module>` |
| 4 | `tests/test_argparse.py::TestArgparse.test_cmdl_without_args` | unaffected | conservative (both) → `tomlparse/argparse.py::<module>` |
| 5 | `tests/test_argparse.py::TestArgparse.test_combined_section` | affected | conservative (both) → `tomlparse/argparse.py::<module>` |
| 6 | `tests/test_argparse.py::TestArgparse.test_missing_section` | affected | conservative (both) → `tomlparse/argparse.py::<module>` |
| 7 | `tests/test_argparse.py::TestArgparse.test_missing_toml` | affected | conservative (both) → `tomlparse/argparse.py::<module>` |
| 8 | `tests/test_argparse.py::TestArgparse.test_parse_args` | affected | conservative (both) → `tomlparse/argparse.py::<module>` |
| 9 | `tests/test_argparse.py::TestArgparse.test_parse_args_with_namespace` | affected | conservative (both) → `tomlparse/argparse.py::<module>` |
| 10 | `tests/test_argparse.py::TestArgparse.test_remove_nested_keys` | affected | conservative (both) → `tomlparse/argparse.py::<module>` |


### [microsoft/localizationkit](screen/arg_tokens.json) · `arg_tokens`

MIT. `675b08241b039b7569ce495064f596dbc5d8888c` → `7773efc36a4f6b33522d18291d327dc5bf96adbb`.

Both revisions load tests/config.toml via conftest:12–18. The tests initializer imports invalid_tokens. The empty blacklist and default non-opt-in class allow run_tests:60–68 to call execute → run_test on InvalidTokens, compiling the regex before iteration. The control constructs only KeyLength.

All 13 arms. Missed affected IDs — None.

| Rank | Pick | Draft label | Combined witness |
| ---: | --- | --- | --- |
| 1 | `tests/test_invalid_tokens.py::test_invalid_tokens` | affected (direct) | direct (both) → `tests/test_invalid_tokens.py::test_invalid_tokens` |
| 2 | `tests/test_base_calls.py::test_base_call` | affected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 3 | `tests/test_comment_linebreaks.py::test_comment_linebreaks` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 4 | `tests/test_comment_similarity.py::test_comment_similarity` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 5 | `tests/test_duplicate_keys.py::test_duplicate_keys` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 6 | `tests/test_has_comments.py::test_has_comments` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 7 | `tests/test_has_value.py::test_has_value` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 8 | `tests/test_key_length.py::test_key_length` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 9 | `tests/test_objectivec_alternative_tokens.py::test_alternative_tokens` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 10 | `tests/test_placeholder_token_explanation.py::test_placeholder_token_explanation` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 11 | `tests/test_position_identifiers.py::test_token_position_identifiers` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 12 | `tests/test_swift_interpolation.py::test_alternative_tokens` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 13 | `tests/test_token_adjacency.py::test_token_adjacency` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |
| 14 | `tests/test_token_matching.py::test_token_matching` | unaffected | conservative (both) → `localizationkit/tests/invalid_tokens.py::<module>` |


### [uiri/toml](screen/arg_timezone.json) · `arg_timezone`

MIT. `6d51c0ac52d55da4d0509a4006648d66cacab454` → `65bab7582ce14c55cdeec2244c65ea23039c9e6f`.

Both sides parse the offset literal at test_api:289 via loads → load_line → load_value:890 → _load_date. Length 25 and a minus at index 19 select the timezone call. TEST_STR only supplies short integers.

All 13 arms. Missed affected IDs — None.

| Rank | Pick | Draft label | Combined witness |
| ---: | --- | --- | --- |
| 1 | `tests/test_api.py::test__dict` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 2 | `tests/test_api.py::test_array_sep` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 3 | `tests/test_api.py::test_bug_144` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 4 | `tests/test_api.py::test_bug_196` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 5 | `tests/test_api.py::test_bug_430` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 6 | `tests/test_api.py::test_comment_preserve_decoder_encoder` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 7 | `tests/test_api.py::test_commutativity` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 8 | `tests/test_api.py::test_decimal` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 9 | `tests/test_api.py::test_deepcopy_timezone` | affected | conservative (both) → `toml/decoder.py::<module>` |
| 10 | `tests/test_api.py::test_dict_decoder` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 11 | `tests/test_api.py::test_dump` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 12 | `tests/test_api.py::test_exceptions` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 13 | `tests/test_api.py::test_inline_dict` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 14 | `tests/test_api.py::test_invalid_tests` | uncertain | conservative (both) → `toml/decoder.py::<module>` |
| 15 | `tests/test_api.py::test_numpy_floats` | uncertain | conservative (both) → `toml/decoder.py::<module>` |
| 16 | `tests/test_api.py::test_numpy_ints` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 17 | `tests/test_api.py::test_ordered` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 18 | `tests/test_api.py::test_paths` | affected | conservative (both) → `toml/decoder.py::<module>` |
| 19 | `tests/test_api.py::test_tuple` | unaffected | conservative (both) → `toml/decoder.py::<module>` |
| 20 | `tests/test_api.py::test_valid_tests` | uncertain | conservative (both) → `toml/decoder.py::<module>` |
| 21 | `tests/test_api.py::test_warnings` | affected | conservative (both) → `toml/decoder.py::<module>` |


### [idlesign/torrentool](screen/arg_bencode.json) · `arg_bencode`

BSD-3-Clause. `48c5e480900714803035f74528bb18ca8d2cbb57` → `9079c1ddd436af5b969685e5a4cfda02a2ee8d0c`.

Both sides bind decode to Bencode.read_string, which encodes and forwards to decode. At line 44 the leading l pushes a list. After two four-byte values e selects compression. The u prefix in the control exits as invalid before any e.

All 13 arms. Missed affected IDs — `tests/test_bencode.py::test_decode_simple`.

| Rank | Pick | Draft label | Combined witness |
| ---: | --- | --- | --- |
| 1 | `tests/test_torrent.py::test_bogus` | affected (direct) | direct (after) → `tests/test_torrent.py::test_bogus` |
| 2 | `tests/test_torrent.py::test_create` | unaffected | conservative (both) → `tests/test_torrent.py::<module>` |
| 3 | `tests/test_torrent.py::test_from_string` | unaffected | conservative (both) → `tests/test_torrent.py::<module>` |
| 4 | `tests/test_torrent.py::test_getters_dir` | uncertain | conservative (both) → `tests/test_torrent.py::<module>` |
| 5 | `tests/test_torrent.py::test_getters_simple` | uncertain | conservative (both) → `tests/test_torrent.py::<module>` |
| 6 | `tests/test_torrent.py::test_setters` | unaffected | conservative (both) → `tests/test_torrent.py::<module>` |
| 7 | `tests/test_torrent.py::test_setters_httpseed` | unaffected | conservative (both) → `tests/test_torrent.py::<module>` |
| 8 | `tests/test_torrent.py::test_setters_webseed` | unaffected | conservative (both) → `tests/test_torrent.py::<module>` |
| 9 | `tests/test_torrent.py::test_str` | uncertain | conservative (both) → `tests/test_torrent.py::<module>` |
| 10 | `tests/test_torrent.py::test_to_file` | uncertain | conservative (both) → `tests/test_torrent.py::<module>` |
| 11 | `tests/test_bencode.py::test_decode_errors` | unaffected | conservative (both) → `torrentool/bencode.py::<module>` |
| 12 | `tests/test_bencode.py::test_read_file` | uncertain | conservative (both) → `torrentool/bencode.py::<module>` |
| 13 | `tests/test_bencode.py::test_read_file_dir` | uncertain | conservative (both) → `torrentool/bencode.py::<module>` |

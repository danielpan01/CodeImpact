# First fresh comparison

The [first observation](fresh-first.json) has SHA-256
`b03ab54038d5fd5f104d98c3b06495b98361f5ddc72bd3a87f36e1cd898a6438`.
The [prior declaration](screen/PROTOCOL.md), [source review](screen/TRACE.md)
and [exclusions](screen/search.json) cover 56 new repositories.
Three changes qualified. The one stored call also exercises receiver
selection. Neither category is empty. These are draft source judgments
awaiting independent review.

**All 14 orders tied on each case.** Zero entrants, removals, displacements,
affected gains or losses, precision wins or stronger explanations.
All references already cover every affected definition uncapped.
Even at smaller budgets no candidate beat every reference. No rule
was retuned and no case was replaced.

| Pool | K | Classified precision | Recall | Missed | Unaffected picks |
| --- | --- | ---: | ---: | ---: | ---: |
| Whole head | 1 | 3/3 | 3/22 | 19 | 0 |
| Whole head | 3 | 7/8 | 7/22 | 15 | 1 |
| Whole head | 5 | 8/10 | 8/22 | 14 | 2 |
| Whole head | 10 | 13/15 | 13/22 | 9 | 2 |
| Whole head | all | 22/24 | 22/22 | 0 | 2 |
| Unchanged | 1 | 2/3 | 2/18 | 16 | 1 |
| Unchanged | 3 | 4/6 | 4/18 | 14 | 2 |
| Unchanged | 5 | 6/8 | 6/18 | 12 | 2 |
| Unchanged | 10 | 11/13 | 11/18 | 7 | 2 |
| Unchanged | all | 18/20 | 18/18 | 0 | 2 |

Every row has zero uncertain and zero unclassified picks. See
[the budget tables](METRICS.md) for saturation and [the guide](GUIDE.md)
for exact per-case cutoffs and edge ranges.

## Limits of transfer

- `recv_number` retains `tests/json5kit_test.py::test_json5_to_json`.
  The changed companion module supplies the conservative path.
  Closing it would require proving unchanged parametrization and
  selection across the full object grammar, including nested scalar
  handling, under a shared parser.
- `recv_document` already selects the encoding test through a module
  path. The stored class method constructs and returns an instance.
  The write occurs on that returned object after a second alias and
  multiple file operations. The new positive rule requires an absent ID
  and immediate class delegation. No upgrade occurs here.
- `recv_nested` retains `tests/test_parser.py::TestParser.test_is_valid_wrong`.
  A parser-module fallback survives. The malformed key fails a regular
  expression split and length check before setting any key. Neither
  negative rule proves such an exceptional path. The validation-property
  bypass is absent from every order.

## First whole-head orders and misses

Ranks are one-based. Filter out the direct edits before cutting to obtain
the unchanged order. A path is the recorded explanation. Its endpoint may
stop short of the operation in the source judgment. The per-revision
site tuples and complete source are in the linked receipts.

### [tusharsadhwani/json5kit](screen/recv_number.json) · `recv_number`

MIT. `697278125e527f20f7937d752d741d69c3edcf5a` → `7e592968ba0dec8a7131e822c653fe669a319ee9`.

The integer list reaches the digit check and selects parse_number on the parser, including the new sign check. The conversion control handles identifiers, strings, arrays and null without evaluating the digit guard.

All 14 arms. Missed affected IDs — None.

| Rank | Pick | Draft label | Combined witness |
| ---: | --- | --- | --- |
| 1 | `tests/json5kit_test.py::test_json5_roundtrip` | affected (direct) | direct (both) → `tests/json5kit_test.py::test_json5_roundtrip` |
| 2 | `tests/json5kit_test.py::test_json5_to_json` | unaffected | conservative (both) → `tests/json5kit_test.py::<module>` |
| 3 | `tests/json5kit_test.py::test_json5_visitor_transformer` | affected | conservative (both) → `tests/json5kit_test.py::<module>` |


### [chireiden/python-ass](screen/recv_document.json) · `recv_document`

MIT. `8243bd515531fa8e7180941bfc0fbac7fb24702f` → `5ce5f12f8814aa557e449d1dbcd1f1e7215ab666`.

The stored parse alias consumes the BOM-aware pinned text and returns a Document. Its dump_file method reaches the section loop on a temporary UTF-8 stream. Default construction reads section properties only.

All 14 arms. Missed affected IDs — None.

| Rank | Pick | Draft label | Combined witness |
| ---: | --- | --- | --- |
| 1 | `tests/test_ass.py::TestDocument.test_parse_dump` | affected (direct) | direct (both) → `tests/test_ass.py::TestDocument.test_parse_dump` |
| 2 | `tests/test_ass.py::TestDocument.test_dump_encoding` | affected | conservative (both) → `ass/document.py::<module>` |


### [remigermain/nested-multipart-parser](screen/recv_nested.json) · `recv_nested`

MIT. `e521caec6b52ecfafb5998e2d5dd83c5de8dc307` → `506ddb5eb9e6329900b97c8735438904baca7002`.

title[id][length] enters set_type through is_valid and construct. Accessing the validation property before is_valid raises without constructing the mapping.

All 14 arms. Missed affected IDs — None.

| Rank | Pick | Draft label | Combined witness |
| ---: | --- | --- | --- |
| 1 | `tests/test_parser.py::TestParser.test_parser_rewrite_key_boject` | affected (direct) | direct (after) → `tests/test_parser.py::TestParser.test_parser_rewrite_key_boject` |
| 2 | `tests/test_parser.py::TestParser.test_parser_rewrite_key_list` | affected (direct) | direct (after) → `tests/test_parser.py::TestParser.test_parser_rewrite_key_list` |
| 3 | `tests/test_drf.py::TestDrfParser.test_querydict_mutable` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 4 | `tests/test_parser.py::TestParser.test_is_valid_wrong` | unaffected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 5 | `tests/test_parser.py::TestParser.test_parser_classic` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 6 | `tests/test_parser.py::TestParser.test_parser_classic_double_assign` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 7 | `tests/test_parser.py::TestParser.test_parser_empty_list_out_index` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 8 | `tests/test_parser.py::TestParser.test_parser_list` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 9 | `tests/test_parser.py::TestParser.test_parser_list_double_assign` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 10 | `tests/test_parser.py::TestParser.test_parser_list_index_out_of_range` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 11 | `tests/test_parser.py::TestParser.test_parser_list_object_index` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 12 | `tests/test_parser.py::TestParser.test_parser_list_out_index` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 13 | `tests/test_parser.py::TestParser.test_parser_object` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 14 | `tests/test_parser.py::TestParser.test_parser_object2` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 15 | `tests/test_parser.py::TestParser.test_parser_object3` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 16 | `tests/test_parser.py::TestParser.test_parser_object4` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 17 | `tests/test_parser.py::TestParser.test_parser_object_reasing` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 18 | `tests/test_parser.py::TestParser.test_parser_object_reasing2` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |
| 19 | `tests/test_parser.py::TestParser.test_real` | affected | conservative (both) → `nested_multipart_parser/parser.py::<module>` |

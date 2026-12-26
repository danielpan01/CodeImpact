# Frozen source review

[Protocol](PROTOCOL.md) · [frame](frame.json) · [pair decisions](search.json) · [draft labels](annotations.json)

The 56 bare captures at the declared tips yielded 2,087 first-parent
revision IDs. All fetches succeeded. A separate union over fetched
ancestry found 3,035 distinct revisions, disjoint across repositories
and absent from the earlier project data. No worktree, dependency
installation, execution or analyzer selection entered this screen.
Keep the first 1,730 mechanical pair decisions including 1,650
exclusions. Of 80 leads, two were already represented, 75 were excluded
and three entered. Thirty histories hit the pair limit, fourteen hit
the lead limit and twelve ended at a root.

In frame order, inspect method-body edits and attribute RHS assignments
and their uses in both trees. Apply the test cap before tracing.
One stored slot remains unused. The receiver quota filled at project 17.
Later receiver-only edits cannot fill a stored slot. No backfill.
The captures include 44 supported Python files counting both sides.
The 34 draft head definitions include 22 affected (four direct), 12
unaffected and zero uncertain or unclassified. Independent review is
pending. These judgments concern source reach under ordinary library
contracts, without inferring any failure or changed return value.

## [recv_number](recv_number.json) · receiver

[json5kit change](https://github.com/tusharsadhwani/json5kit/commit/7e592968ba0dec8a7131e822c653fe669a319ee9)
from `697278125e527f20f7937d752d741d69c3edcf5a`, MIT.
The unchanged visitor in `tests/json5kit_test.py` parses the integer
array under `items`. The public parser creates a `Json5Parser`.
The first digit evaluates the changed guard at
`src/json5kit/__init__.py` L207 on each side and selects the separately
edited `self.parse_number()` at L208. The added sign test runs there.
The conversion control instead invokes identifier and string readers
on that parser. Its sole parameter has only quoted strings and null
as scalars, which stop before L207. This is a different method
selection within a parser, with no subclass override. The added
signed parameters belong to the directly edited roundtrip definition.

## [recv_document](recv_document.json) · stored and receiver

[python-ass change](https://github.com/chireiden/python-ass/commit/5ce5f12f8814aa557e449d1dbcd1f1e7215ab666)
from `8243bd515531fa8e7180941bfc0fbac7fb24702f`, MIT.
`ass/__init__.py` L15–17 stores `document.Document.parse_file`
then copies it to `parse`. In `tests/test_ass.py` L37–48, both
UTF-8 signature spellings and their uppercase forms strip the BOM.
`ass/document.py` L77–125 binds the class, constructs the document,
parses the sections and returns it. The test calls `doc.dump_file`
on that result. The ordinary UTF-8 output warning precedes entry to
the populated section loop at base L150–152 and head L151–157.
The control constructs a fresh document and inspects default section
properties. A section's own `dump` is also a different method.
Only the roundtrip assertion changed. This pattern includes a second
alias and returned instance between the stored call and the edit.

Both sides use ordinary blob `c52fa19142921bb4af2d40484648d94ee67dc14a`,
`tests/test.ass`, 1,614 bytes. SHA-256 is
`771a353a1fbed766dca08557186315bc1d7568a20fe5379e60034aed8558ff88`.
The capture preserves the BOM. File operations are analyzed from source.

## [recv_nested](recv_nested.json) · receiver

[nested-multipart-parser change](https://github.com/remigermain/nested-multipart-parser/commit/506ddb5eb9e6329900b97c8735438904baca7002)
from `e521caec6b52ecfafb5998e2d5dd83c5de8dc307`, MIT.
In `tests/test_parser.py` L23–36 the first key `title[id][length]`
survives splitting. `NestedParser.is_valid` delegates to `construct`
and then `self.set_type` in `nested_multipart_parser/parser.py`.
The first dictionary key reaches the changed guard L30 on each side.
All other unchanged positive examples also have a valid first key.
The DRF subclass inherits that chain before projecting to a QueryDict.
The no-call control selects the validation property on the same
receiver family, which raises before construction. The malformed key
control fails the length check in `split_key`. Both newly added
rewrite cases count as direct edits.

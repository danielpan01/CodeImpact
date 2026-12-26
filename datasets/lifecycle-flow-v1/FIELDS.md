# Generic allocation and declared fields

[Inference](../../scripts/lifecycle_fields.py) follows an allocation from
an unchanged, undecorated function to a unique generic reader. The first
assignment in its allocator recovers the original generic argument from
`self.__orig_class__.__args__[0]`. A recognized class/dataclass guard may
reject that type. A call to a different helper, a replacement of the field
or any other guard stops this proof.

## Exclusion criterion

Keep the original bilateral module/import evidence. A separate
[closed-path check](../../scripts/lifecycle_bypass.py) rejects an independent
dependency, other edits, additional pytest configuration, visible conftests,
missing imports and active module statements. The only allowed external
read of the changed helper calls it with the recovered argument. Recursive
reads must use a declared field type or a list element derived from the
same annotation. The test gets one generic allocation, with no aliases or
other helper dispatch. The proof assumes the ordinary standard library's
Generic, NewType, Annotated and dataclass semantics.

Resolve direct imports and finite re-exports. Accept one unambiguous scalar
declaration surface behind a wildcard. Check an eager class's ordinary fields
recursively, including nested dataclasses and supported annotated lists.
Unknown or deferred record annotations, custom allocation, field mutation,
shadowed builtins, competing imports, active headers, recursive models and
unresolved forward references veto removal. No annotations are evaluated.
The grammar limits each record to 32 fields, six levels of nesting and 64
field visits. The supported metadata length is a positive integer up to
4,096. Decoding, successful allocation and data validity are outside the claim.

Both revisions must match the same descriptor structure through the
`dataclasses.fields` loop, `typing.get_origin` guard and
`typing.get_args` extraction. Only a direct bytes comparison against the
first extracted argument qualifies. The revised expression must be inside
the guarded arm. The evidence cites the assignment that changed.

## Development replay

In [sem_binary](../semantic-flow-v1/screen/sem_binary.json), the earlier
module path goes through the package re-export and reader into
`bytechomp/data_descriptor.py`. In both revisions
`bytechomp/reader.py` 45–55 reaches the descriptor with the allocated record
type. The edited assignment is at 79–85 before and 80–86 after. The new
intermediate default assignment at 79 shares that guard. The 17 withdrawn
recommendations all had inherited draft unaffected judgments.

| Stable path prefix | Withdrawn IDs after the prefix |
| --- | --- |
| `tests/reader/test_reader_api.py::` | `test_bitshift_api`, `test_byte_order_big_big`, `test_byte_order_big_little`, `test_byte_order_little_big`, `test_byte_order_little_little`, `test_byte_order_native_native`, `test_iterator_api`, `test_reader_clear`, `test_reader_export`, `test_reader_len` |
| `tests/reader/test_reader_features.py::` | `test_read_basic_datatypes`, `test_read_float_list_data`, `test_read_int_list_data`, `test_read_nested_data`, `test_read_nested_list_data`, `test_read_nested_structured_list_data`, `test_read_structured_list_data` |

The affected `tests/reader/test_reader_features.py::test_read_bytes_data`
allocates `BytesMessage` at 144. Its annotation at 140 is
`Annotated[bytes, 8]`. Preserve this caller and the two independent
integration dependencies. The nested-list control can fail later with an
unsupported list type. This exclusion only concerns the guarded bytes
operation.

Replay with `.venv/bin/pytest --no-cov tests/test_lifecycle_fields*.py`.
The tests include renamed receivers and records, a second allocation, hidden
setter effects, an impure prerequisite, field mutation, unbound eager
annotations and an unchanged statement following the edit. These are draft
source judgments. No upstream code was run or independently human-reviewed.

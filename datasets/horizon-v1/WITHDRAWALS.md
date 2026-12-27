# Source review of the 16 development withdrawals

**All 16 appear supportable on the pinned pairs under the focused-test
assumptions.** Two calls stop before either edited body. Fourteen tests
import the changed module, but their visible observations do not depend on
the changed typing binding or annotation. The two post-freeze counterexamples
still invalidate a general safety claim. Keep the exclusion rules offline.

This retrospective AI review used the withdrawal list to select paths,
then compared source, callers, setup and competing observations in both
revisions. No analyzer, upstream code or test ran for this review. It
provides neither human adjudication nor a fresh evaluation. The scope
is ordinary isolated collection with the captured package roots, normal
builtins, standard typing available, regular files and no outside hooks,
patches, source transformations or prior-test interference.

## Revision and operation inventory

Commit prefixes come from the linked receipts. Locations are one-based
and identical on base and head. Each pair has one changed file among
the recorded tree leaves. I checked the Python paths against the tree
and recomputed each captured Python file's SHA-256 and Git blob ID on
both sides. All recorded leaves have ordinary mode `100644`.

| Case | Base → head | Changed file | Complete changed sites |
| --- | --- | --- | --- |
| [atlas_keys](../atlas-v1/screen/atlas_keys.json) | `f140c403b06e` → `37415d482896` | `animal_case/convert.py` | Iteration sources in `keys_to_snake_case` at 25 and `keys_to_camel_case` at 44 change from `content.items()` to `_unpack(content)`. |
| [tomli_load](../postponed-imports-v1/tomli_load.json) | `3dd938e0bf12` → `5646e6923d89` | `src/tomli/_parser.py` | Typing import at 10 and the file parameter of `load` at 57. |
| [tomli_io](../annotation-impact-v1/holdout/tomli_io.json) | `867b1836b5e2` → `2d097810d5bc` | `src/tomli_w/_writer.py` | Typing import at 8 and the file parameter of `dump` at 30. |

## Animal case · two resolved paths

Under package-aware unittest discovery, the relative import at
`tests/test_convert_keys.py` 3 binds `parse_keys` from the local converter.
The three package initializers are empty. The converter imports `re` and
defines functions with no immediate conversion calls. The test class
inherits directly from `unittest.TestCase`. Its setup at 7–32 writes
literal dictionaries to `_snake_case_dict` and `_camel_case_dict`.
Each has a single leading underscore. Neither is mangled and there
is no competing write or descriptor. The original resolved route through
`parse_keys` to the camel converter overlooks two earlier stops.

| Full test ID | Test lines | Reason both revisions avoid `animal_case/convert.py` 25 and 44 |
| --- | --- | --- |
| `tests/test_convert_keys.py::ConvertKeysTest.test_convert_dict_keys_to_camel_case` | 65–75 | At 66 the field and keyword value are evaluated. The dispatcher at 47 accepts `types` and has no catch-all keyword parameter. Passing `type=` fails binding before entry. |
| `tests/test_convert_keys.py::ConvertKeysTest.test_invalid_option_parse_keys` | 78–80 | At 80 the empty dictionary and positional string bind. Evaluating the argument to `assertRaises` calls the dispatcher immediately. The invalid value triggers the explicit raise at 55–56 before the helper can be called or the loop entered. |

Neither stop says the test passes. A neighboring call at test line 44
binds successfully and can reach the dispatch at converter line 60. That
expression compares the builtin `type` with a string, making the camel
branch relevant even for a test named for snake case.

## Tomli and Tomli-W · fourteen conservative paths

Both providers replace an eager `BinaryIO` import with `IO`. Future
annotations at parser line 5 and writer line 1 postpone the file
annotation, which changes from `BinaryIO` to `IO[bytes]`. Module attributes
and stored annotation text **do change**. A private-module consumer,
signature inspection, type-hint evaluation or direct source read could
distinguish the revisions. Ordinary invocation does not evaluate that
annotation. Neither name has another use in the captured Python source
on its respective side. The separate `NamedTuple` classes at parser 227
and writer 42 process their own fields. The double-underscore parameters
`__fp`, `__s` and `__obj` belong to module-level functions, outside class
name mangling.

**Parser.** All 13 paths pass through `tests/__init__.py` 9, which binds
`tomli` as `tomllib`. The package exports and imports at
`src/tomli/__init__.py` 5–8 expose `load`, `loads` and `TOMLDecodeError`.
The alias, sibling modules, default float parser, exception and assignment
to the exception's module at 11 are unchanged. The common edited sites
for every row are `src/tomli/_parser.py` 10 and 57.

| Full test ID | Test lines | Observation in both revisions |
| --- | --- | --- |
| `tests/test_data.py::TestData.test_invalid` | 37–47 | Reads invalid TOML bytes and passes decoded text to `loads` at 47. |
| `tests/test_data.py::TestData.test_valid` | 49–64 | Calls `loads` at 61 and compares converted data with normalized JSON fixtures. |
| `tests/test_error.py::TestError.test_invalid_char_quotes` | 37–40 | Inspects the parse-error text from `loads` at 39. |
| `tests/test_error.py::TestError.test_invalid_parse_float` | 45–57 | Passes two local callbacks to `loads` at 54 and checks rejection of their return values. |
| `tests/test_error.py::TestError.test_line_and_col` | 11–30 | Checks positions in error strings for four literal inputs to `loads`. |
| `tests/test_error.py::TestError.test_missing_value` | 32–35 | Checks the error message for incomplete text at 34. |
| `tests/test_error.py::TestError.test_module_name` | 42–43 | Reflects on the exception's `__module__` and package's `__name__`. Both operands come from unchanged setup. |
| `tests/test_misc.py::TestMiscellaneous.test_deepcopy` | 65–91 | Copies the result of `loads` at 70, a nested data structure. |
| `tests/test_misc.py::TestMiscellaneous.test_incorrect_load` | 27–35 | Reads its own temporary text file via `load` at 35. The unchanged decode path at 59–65 raises a type error. |
| `tests/test_misc.py::TestMiscellaneous.test_inline_array_recursion_limit` | 93–96 | Sends generated array text to `loads` at 96. |
| `tests/test_misc.py::TestMiscellaneous.test_inline_table_recursion_limit` | 98–101 | Sends generated table text to `loads` at 101. |
| `tests/test_misc.py::TestMiscellaneous.test_load` | 16–25 | Reads its own temporary binary file via `load` at 24. Parser lines 59–66 decode and delegate to `loads`. |
| `tests/test_misc.py::TestMiscellaneous.test_parse_float` | 37–63 | Passes `Decimal` to `loads` at 47 and examines returned numbers. |

The closest source-read case is `tests/test_data.py` 17–33. It derives
`tests/data` from `__file__`, enumerates TOML files below two subfolders
and reads sibling JSON files. Both receipt trees show 311 invalid and
246 valid TOML paths and 244 matching JSON files. The two missing
companions match the explicit exceptions at 55–58. The paths and blob
IDs are unchanged. These reads cannot name the edited parser on the
recorded tree. This comparison used tree metadata and does not establish
fixture readability, content semantics or the absence of local overlays.

**Writer.** The package facade at `src/tomli_w/__init__.py` 1–4 exports
`dump` and `dumps`. The test uses the former.

| Full test ID | Test lines | Observation in both revisions |
| --- | --- | --- |
| `tests/test_write_file.py::test_dump` | 4–9 | The ordinary pytest `tmp_path` fixture supplies a temporary directory. The test opens `test.toml` for binary writing, calls `dump` at 8 and compares bytes read back from that same path. The edited sites are `src/tomli_w/_writer.py` 8 and 30. Lines 32–34 use the object, context, chunk generator and stream without consulting the header. |

Other collection-time file references at `tests/test_for_profiler.py`
16–18 and `tests/test_valid.py` 11–16 concern benchmark and compliance
data. No captured conftest replaces the temporary directory fixture.

## Remaining risk

The authored source-read probe observes the file itself. The class probe
aliases `__role` with `_T__role` inside class `T`. Neither route appears
in these 16 paths. A general rule still needs to account for both or
decline when they remain possible. The two typing changes use closely
related APIs, and the two argument failures occur in one test class.
These cases offer limited evidence of transfer. External plugins,
instrumentation, altered import roots and filesystem aliases remain
outside the review. Preserve the frozen results and the safety veto.

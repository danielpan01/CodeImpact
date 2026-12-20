# Why 22 tests reach the changed writer

[Original snapshots](../annotation-impact-v1/holdout/tomli_io.json) ·
[Original draft labels](../annotation-impact-v1/holdout/labels.json) ·
[Candidate](../../scripts/postponed_imports.py) ·
[Regression sources](../../scripts/postponed_controls.py)

## Two revision checks

Compare base [867b1836](https://github.com/hukkin/tomli-w/blob/867b1836b5e28d410d7ffad0c7c017b2933e80a5/src/tomli_w/_writer.py)
and head [2d097810](https://github.com/hukkin/tomli-w/blob/2d097810d5bc41d0fbea7686f385a80b2702f5d9/src/tomli_w/_writer.py).
Only `src/tomli_w/_writer.py` differs among the ten Python files.

| Source site | Base | Head |
| --- | --- | --- |
| Writer 1 | `from __future__ import annotations` | Same mode |
| Writer 3–7 | `Generator`, `Mapping`, `date`, `datetime`, `time`, `Decimal`, `string`, `MappingProxyType` | Same origins and bindings |
| Writer 8 | `from typing import Any, BinaryIO, NamedTuple` | `from typing import IO, Any, NamedTuple` |
| Writer 29–34 | `__fp: BinaryIO` at 30 | `__fp: IO[bytes]` at 30, ordinary builtin `bytes` |
| Package 1–4 | Literal exports `dumps`, `dump`, version 1.0.0, then `from tomli_w._writer import dump, dumps` | Byte-identical |

Neither tree supplies a local typing module, alias, wildcard or second
binding. The unmatched typing name occurs only in the parameter field
on its own side. Both standard imports must succeed. The future applies
to hints, **not** to the import at 8. The writer module exposes a
different name on each revision. A consumer of the child namespace,
a forwarded name, a signature or the evaluated hints could observe it.
The package's literal export list alone cannot rule those out.

Initialization at 10–26 builds frozen character sets, tuples, constants
and a read-only escape table. The comprehension uses `chr` and `range`.
No initializer observes the altered names. Class creation at 42–45
still supplies `bool` and `dict[int, str]` to `Context(NamedTuple)`.
The unchanged `Any` and `NamedTuple` imports keep their origins.
There are no decorators on `dump`. The object parameter, file parameter,
keyword-only `multiline_strings=False`, return hint and argument binding
stay fixed. Lines 32–34 build the context, iterate the same table chunks,
encode and write. At 37–39 `dumps` joins those chunks directly. It
does not call `dump`.

## The actual evidence

The import edit changes the writer's module outline. The annotation
also changes the `dump` symbol. The existing
[re-export resolver](../../src/codeimpact/explicit_reexports.py)
requires proved initializers and literal annotations. The external
imports, nonliteral annotations and class in this child fall outside
its grammar. The analyzer reports the package calls as unresolved.
All 22 selected paths terminate at the **module**, even for the caller
of `dump`. The direct source call is not a resolved graph edge.

```text
test definition
  → its own <module>                       module, test definition span
  → src/tomli_w/__init__.py::<module>    import, test import line below
  → src/tomli_w/_writer.py::<module>     import, package line 4
```

Each edge has before and after evidence in that direction. The writer
module has 13 incoming sources. The fallback score is
`50 − 10 × 3 + min(10, 13) = 30`. Stable-ID order breaks the tie.
A test with two invocations still occupies one slot. The [first
result](first-result.json) records the exact edge IDs and locations.

**Direct caller, rank 22.** `tests/test_write_file.py::test_dump`
imports at 1. In the unchanged definition at 4–9, `tmp_path` supplies
the directory, line 7 opens the file in binary write mode, line 8
calls `tomli_w.dump(toml_obj, f)` and line 9 compares decoded output.
The test observes the write. It never reads the file parameter's hint.

**Sibling callers, ranks 1–21.** All 24 sites below call
`tomli_w.dumps`. Ranges apply to both snapshots. The additional
`benchmark/run.py` import at 15 and lambda call at 58 lie outside
test discovery.

| Rank | Removed ID | Import | Calls |
| ---: | --- | ---: | --- |
| 1 | `tests/test_for_profiler.py::test_for_profiler` | 14 | 28 |
| 2 | `tests/test_invalid.py::test_invalid_time` | 5 | 16 |
| 3 | `tests/test_invalid.py::test_invalid_type_nested` | 5 | 10 |
| 4 | `tests/test_style.py::test_array_of_long_tables` | 3 | 141 |
| 5 | `tests/test_style.py::test_array_of_short_tables` | 3 | 157 |
| 6 | `tests/test_style.py::test_array_of_tables_containing_lists` | 3 | 107, 121 |
| 7 | `tests/test_style.py::test_dont_write_redundant_tables` | 3 | 29 |
| 8 | `tests/test_style.py::test_empty_doc` | 3 | 25 |
| 9 | `tests/test_style.py::test_example_issue_12` | 3 | 188 |
| 10 | `tests/test_style.py::test_multiline` | 3 | 39 |
| 11 | `tests/test_style.py::test_multiline_in_aot` | 3 | 259, 268 |
| 12 | `tests/test_style.py::test_nested_keys` | 3 | 77–82 |
| 13 | `tests/test_style.py::test_newline_before_table` | 3 | 7, 11 |
| 14 | `tests/test_style.py::test_non_trivial_nesting` | 3 | 251 |
| 15 | `tests/test_style.py::test_only_tables` | 3 | 49 |
| 16 | `tests/test_style.py::test_table_with_empty_array` | 3 | 200 |
| 17 | `tests/test_style.py::test_tricky_keys` | 3 | 59 |
| 18 | `tests/test_types.py::test_decimal` | 3 | 15 |
| 19 | `tests/test_types.py::test_tuple` | 3 | 29 |
| 20 | `tests/test_valid.py::test_obj_to_str_mapping` | 9 | 56 |
| 21 | `tests/test_valid.py::test_valid` | 9 | 29 |

## What can an exclusion prove?

Use the [annotation semantics and assumptions](../annotation-impact-v1/SEMANTICS.md)
from the audit. Assume ordinary eager imports from the captured layout,
successful standard-library imports and isolated delivery of each
test. External plugins, unrecorded import hooks, arbitrary runtime
patches and cross-test mutation are outside the model. External code
is opaque. The proof does not establish the absence of invisible side
effects in dependencies. Labels describe a source dependency, without
predicting the outcome of running a test.

| Check | Required for exclusion | Examples that keep the recommendation |
| --- | --- | --- |
| Scope | At most 16 files and 65,536 UTF-8 bytes per side. Same paths. One edited immediate package child, two modified symbols, all other sources byte-identical. | Another changed definition, deletion, edited caller, sibling module in package, extra setup or ambiguous layout |
| Bindings | Exact absolute `from typing` origin on each side, one binding per name, small known set of typing and builtin names. Unchanged postponed mode. | Shadowing, rebinding, aliases of the typing import, wildcard or runtime use |
| Delta | Compare outer fields by argument position and return slot. Each unmatched import must be used in a changed field. Mask those exact slots and unmatched names in private parses. Require equal remaining ASTs. | Unchanged use on the same line, changed default, decorator, changed class field, effectful expression or any body difference |
| Initialization | Restricted imports, simple assignments with limited named construction calls, undecorated synchronous definitions with constant defaults, or field-only NamedTuple. Check the rest of the provider for other references. | Class body that inspects the function, dynamic namespace read or self-inspection |
| Re-export | Unique explicit target in the unchanged initializer. Optional literal version and matching export list. Resolve import and export aliases. Inspect every other captured file. | Child imports, forwarding a typing name, ambiguous public name, computed exports, shared helper or setup inspecting metadata |
| Test use | A top-level test uses an unambiguous package member or imported alias only as a call target. Track the actual member and span. Reject escapes and possible readers locally. | `__annotations__`, `inspect.signature`, `inspect.get_annotations`, `typing.get_type_hints`, aliases and opaque callbacks |
| Evidence | Exact three-hop fallback. Each typed edge must have evidence for both revisions and both import spans must agree with the source. | A one-sided witness, a broken hop, another incoming edge to the changed function or independent edits |

The wrapper runs one ordinary analysis, then applies this bounded
source proof. It shares only byte-identical input files across sides.
It removes the proved test IDs from recommendations and impact and
adjusts their counts. It leaves all other paths, reasons, scores,
graph data and removed symbols intact. Baseline comparison and index
reconstruction are offline validation work.

In the mixed control, the ordinary call disappears while all six
readers of the same function retain their own conservative evidence.
An independent reader imports both the function and `inspect.signature`
under aliases. A separate companion edit changes a second called
function's return value. Neither control loses a selection. Regressions
also remove each of three evidence hops on just one side and swap
direct-child and package imports across revisions.

The [other development pairs](../annotation-impact-v1/holdout/README.md)
protect real effects. Mapping changes the reached `isinstance` at 59
and later checks. All 21 affected and the empty-document fallback
survive. The future-mode pair changes what `Opts(NamedTuple)` consumes
at base 47–48 and head 40–41. All 20 affected survive. Termcolor
keeps two direct edits, one resolved witness and seven conservative
paths, including all four affected and five uncertain tests across the
ten selections. No unsupported path is relabeled.

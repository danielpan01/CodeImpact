# Why Tomli has 13 recommendations

[Original pair](../postponed-imports-v1/tomli_load.json) ·
[Original draft labels](../postponed-imports-v1/labels.json) ·
[First successor result](first-result.json)

Base [3dd938e0](https://github.com/hukkin/tomli/blob/3dd938e0bf1287630cd18fb1fb09833f02d4ccfa/src/tomli/_parser.py)
and head [5646e692](https://github.com/hukkin/tomli/blob/5646e6923d895725aad7ecfa32be19861812d1fc/src/tomli/_parser.py)
contain 12 supported Python files each. Only `src/tomli/_parser.py`
differs. The definition of `load` and its enclosing module both change.
The modified import reaches the module initialization outline. The
shipped analyzer chooses the following conservative path for every
test, including the two source callers of `load`.

```text
test method
  → its test file::<module>               module, method span
  → tests/__init__.py::<module>           import, relative site
  → src/tomli/__init__.py::<module>       import, alias at 9
  → src/tomli/_parser.py::<module>        import, re-export at 8
```

Each typed edge is present in both revisions. Distance four and 41
incoming sources at the parser give the heuristic score
`50 − 4 × 10 + min(10, 41) = 20`. Stable IDs order the tie. The
source calls below explain what is observed. These paths remain
module/import fallbacks in the baseline graph.

## Check each revision in initialization order

1. The three clients import `tomllib` from their own test package.
   The relative sites are `test_data.py:9`, `test_error.py:7` and
   `test_misc.py:12`. The first also imports `burntsushi`, whose
   conversion and normalization helpers have no import of the parser.
   Both `tests/__init__.py` files declare only `tomllib` in `__all__`
   at 5 and bind it with `import tomli as tomllib` at 9. There is no
   conflicting module or rebinding of that alias.
2. In `src/tomli/__init__.py`, the literal public names at 5 and
   version at 6 precede the explicit import from `._parser` at 8.
   The import must complete before any exported object can be used.
3. In the parser, both revisions postpone at 5. Lines 7–9 import
   `Iterable`, `string` and `MappingProxyType`. Line 10 imports
   `Any, BinaryIO, NamedTuple` in base and `IO, Any, NamedTuple`
   in head. The only references to the unmatched typing names are
   `__fp: BinaryIO` and `__fp: IO[bytes]` respectively at 57.
   The two names do change the child namespace. Neither test setup
   nor any method imports them or inspects the changed hints.
4. Parser lines 12–19 import three compiled expressions and three
   converters from `._re`. That module postpones at 5 and imports
   `ParseFloat` from `._types` at 12. `_types.py:5–10` imports
   `Any, Callable, Tuple` and constructs `ParseFloat = Callable[[str], Any]`,
   `Key = Tuple[str, ...]` and `Pos = int`. These eager aliases use
   none of the changed bindings. Back in `_re.py`, lines 17–49 build
   constant patterns with `re.compile`. The decorator at 87 wraps
   `cached_tz` with the imported `lru_cache(maxsize=None)`. The converter
   bodies at 52–84, 98–101 and 104–107 run only on a call. Parser
   line 20 imports the already initialized `Key, ParseFloat, Pos`.
   No cycle reads a partially initialized provider.
5. Parser lines 22–50 build unchanged character sets and an escape
   table. Lines 53–54 define an undecorated `TOMLDecodeError(ValueError)`
   with only a docstring. The default `parse_float=float` still binds
   the builtin. `load` reads, decodes and delegates at 59–66. `loads`
   at 69–132 parses a string directly. `Flags` and `NestedDict` at
   135–224 and the `Output(NamedTuple)` fields at 227–229 are identical.
   The fields consume `NestedDict` and `Flags` under the same mode.
6. Only now does package line 8 bind `TOMLDecodeError`, `load` and
   `loads`. Line 11 writes the imported exception's `__module__` from
   the package's unshadowed `__name__`. This write is observable. Its
   target, value and order are equal on both sides. The class metadata
   reader at rank 7 is therefore unaffected by the typing change.

The benchmark, profiler and fuzzer are disconnected programs. In
particular the fuzzer modifies `_re.cached_tz` at line 14. The inspected
test and package import graph cannot reach this program. The original
discovery record excludes `fuzzer/fuzz.py::test_one_input`.

## Every removed definition

Ranks and sites apply to both snapshots. Parser references below
are relative to `src/tomli/_parser.py` unless marked otherwise.

| Rank | Exact stable ID | Test span and API line | Observed operation |
| ---: | --- | --- | --- |
| 1 | `tests/test_data.py::TestData.test_invalid` | 37–47, `loads` 47 | Decodable invalid files must raise the same exported error type. The test skips undecodable data. |
| 2 | `tests/test_data.py::TestData.test_valid` | 49–64, `loads` 61 | Compares converted parser output and normalized expected data at 62–64. |
| 3 | `tests/test_error.py::TestError.test_invalid_char_quotes` | 37–40, `loads` 39 | A literal containing a newline reaches the invalid character check at 512–517 and 259. The assertion checks the escaped newline. |
| 4 | `tests/test_error.py::TestError.test_invalid_parse_float` | 45–57, `loads` 54 | The number match at 639 passes a callback through `_re.py:104–107`. The wrapper rejects dict and list results at 685–688. |
| 5 | `tests/test_error.py::TestError.test_line_and_col` | 11–30, `loads` 13, 17, 23, 27 | Invalid values and statements reach 649 or 116. Lines 652–666 construct the coordinates. |
| 6 | `tests/test_error.py::TestError.test_missing_value` | 32–35, `loads` 34 | An absent value after the equals sign reaches 369, 649 and the end-of-document branch at 657–658. |
| 7 | `tests/test_error.py::TestError.test_module_name` | 42–43, exception constructor 43 | Compares the instance's inherited `__module__` with `tomllib.__name__`. It observes the write in the package at 11. |
| 8 | `tests/test_misc.py::TestMiscellaneous.test_deepcopy` | 65–91, `loads` 70 | The offset datetime reaches 626 and `_re.py:52–84`. The test copies and compares the resulting nested values. |
| 9 | `tests/test_misc.py::TestMiscellaneous.test_incorrect_load` | 27–35, `load` 35 | Text-mode read returns a string. Missing decode leads to the explicit TypeError at 62–65. |
| 10 | `tests/test_misc.py::TestMiscellaneous.test_inline_array_recursion_limit` | 93–96, `loads` 96 | Exercises nested array parsing through 616 and 412–433 at depth 470. |
| 11 | `tests/test_misc.py::TestMiscellaneous.test_inline_table_recursion_limit` | 98–101, `loads` 101 | Exercises nested table parsing through 620 and 436–465 at depth 310. |
| 12 | `tests/test_misc.py::TestMiscellaneous.test_load` | 16–25, `load` 24 | The binary handle yields bytes, followed by decode and delegation at 59–66. Compares the resulting dictionary. |
| 13 | `tests/test_misc.py::TestMiscellaneous.test_parse_float` | 37–63, `loads` 47 | Tests Decimal conversion of ordinary numbers via 639 and special values via 644 and 647, including NaN. |

## Proof boundary and counterexample

The [candidate](../../scripts/package_alias.py) calls the analyzer once.
The existing bounds of 16 files and 65,536 bytes per snapshot remain.
Require one changed immediate child and exactly two modified symbols.
Other files must be byte-identical. The candidate checks one test
package, explicit relative imports, an imported module alias, direct
unittest methods and one explicit production re-export. Calls must
use the proven member. An escaped function, annotation read or
unresolved expression retains the original recommendation. Ambiguous
shared setup prevents exclusion across the pair.

The [initializer check](../../scripts/alias_initialization.py) walks
a closed graph of direct sibling imports in statement order. Each
revision gets its own binding tables and in-progress module set.
The proof admits a small vocabulary of standard imports, literal
construction, builtin defaults, simple classes, field-only NamedTuple
and the specific standard cache decorator form. Every production
sibling must be reached and every named import resolved. Each import
span must agree with source evidence on both sides, including the
sibling dependencies beyond the ranked path.

Only the differing outer annotation slots and corresponding typing
names are masked in private parses. Any other use of those names,
changed executable AST, altered future mode, class creation effect
or extra changed source fails the proof. Unknown effects keep the
selection. The [authored controls](../../scripts/test_alias_controls.py)
exercise aliases, cycles, rebinding, sibling initialization, default
calls, decorators, metadata escapes, quoted hints and independent edits.

For the separate `tomli_module` control, both inputs use the original
head parser. Only package line 11 changes to a literal module name.
The reader remains seventh with score 23 and both-side evidence
terminating at `src/tomli/__init__.py::<module>`. A combined assignment
and typing edit likewise keeps the reader. An unchanged successful
parse says nothing about an assertion on class metadata.

The analysis assumes normal builtin and standard-library behavior,
successful declared imports, ordinary isolated test delivery and the
captured source layout. External plugins, import hooks, runtime
patching, hostile data and cross-test mutation are outside this proof.
See the prior [annotation semantics](../annotation-impact-v1/SEMANTICS.md).
All observations are source judgments. No upstream source ran.

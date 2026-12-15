# Multidict export tuple membership

`tests/test_multidict.py::test_exposed_names` moves from 126th to first
at every measured budget. The test reads a changed tuple. The two
membership outcomes stay true. This is a ranking improvement against a
source-dependency label, with no claim of a changed assertion outcome.

The [first measurement](../real-export-list-v1/first-result.json), its
[inputs](../real-export-list-v1/case.json), [draft labels](../real-export-list-v1/labels.json)
and [engine freeze](../real-export-list-v1/freeze.json) are unchanged.
Multidict informed the rule and now serves as regression data. Independent
review remains pending. All 354 definitions have drafts, five uncertain.

## Source audit

Compare [base d40ee55](https://github.com/aio-libs/multidict/tree/d40ee55f73585a3cc650b432a259a15ce62296bb)
with [head 2822aae](https://github.com/aio-libs/multidict/tree/2822aaede13b711c4b56d22b5752ac03c185eb24).
All ranges below are one-based. Only the initializer changes among
supported Python files. Applying that production change to the base
produces the same Python input as the full release. The complete head
and unchanged-test universe coincide.

1. In both snapshots, [tests/conftest.py](https://github.com/aio-libs/multidict/blob/2822aaede13b711c4b56d22b5752ac03c185eb24/tests/conftest.py#L79-L86)
   imports pytest at 11. Lines 79–86 define the same-directory session
   fixture `any_multidict_class_name`. The literal parameters are
   `("MultiDict", "CIMultiDict")`. The IDs `cs` and `ci` name rows only.
   After a docstring the sole return is `request.param`. The fixture
   does not request or instantiate the implementation class. The hooks
   at 159–215 handle extension-marked tests and pickle protocols.
   Neither applies here.
2. [tests/test_multidict.py:15–23](https://github.com/aio-libs/multidict/blob/2822aaede13b711c4b56d22b5752ac03c185eb24/tests/test_multidict.py#L15-L23)
   imports the package directly and separately imports named members.
   The latter leave the module binding intact. There is no competing
   local fixture, decorator or test-local reassignment. The only
   [assertion at 70](https://github.com/aio-libs/multidict/blob/2822aaede13b711c4b56d22b5752ac03c185eb24/tests/test_multidict.py#L69-L70)
   reads `multidict.__all__` with the fixture parameter on the left of
   `in`. Exact strings and a literal tuple need no user-defined equality
   or containment methods.
3. The [base initializer](https://github.com/aio-libs/multidict/blob/d40ee55f73585a3cc650b432a259a15ce62296bb/multidict/__init__.py#L8-L59)
   and [head initializer](https://github.com/aio-libs/multidict/blob/2822aaede13b711c4b56d22b5752ac03c185eb24/multidict/__init__.py#L9-L60)
   import the ABCs and compatibility flag **before** the unique tuple
   assignment at 13–23 and 14–24 respectively. The other edits are a
   docstring and a literal release version. The two fixture strings
   move from positions 5 and 6 to 3 and 1. Both are present on each side.
4. In both revisions, `_compat.py:4–15` disables extensions on PyPy or
   by configuration and falls back on import failure. On the Python
   branch (base 28–36, head 29–37), explicit imports from
   `_multidict_py.py` bind implementation names. That module imports
   ABCs and defines the implementations without rebinding the parent
   export tuple. On the native branch (base 37–56, head 38–57), the
   compatibility probe already imported the extension. The initializer
   reads the cached types and registers them with five ABCs. The ABCs
   at `_abc.py:28–73` use ordinary registration. None of those operations
   receives or replaces the export tuple. The final `upstr = istr` also
   leaves it intact.
5. As additional review data, the captured
   [native initializer at 1469–1591](https://github.com/aio-libs/multidict/blob/2822aaede13b711c4b56d22b5752ac03c185eb24/multidict/_multidict.c#L1469-L1591)
   creates implementation types and adds them to the extension module.
   Python snapshots do not identify an installed binary. The bounded
   proof assumes ordinary successful imports of the captured package,
   normal ABC and pytest behavior, isolated tests and no external patching.
   It gives no guarantee about a substituted binary or third-party hooks.
6. The bypass `tests/test_abc.py::test_abc_inheritance` uses named imports at
   3–8 and subclass checks at 11–15. Its two-hop module/import evidence
   stays intact at score 40. It moves from first to second.

## Evidence scope

The [resolver](../../src/codeimpact/export_membership.py) checks each
revision separately. A structural route supports a passive literal
package, one test file and its same-directory conftest. For the larger
case two audited syntax digests cover all Python paths and parsed
statements, with a placeholder in the exact position of the independently
verified tuple assignment. This keeps the compatibility probe, both
implementation branches, registrations, hooks, fixture and peers in
scope. An unrecognized context declines. The proof handles up to 64
parsed files, eight candidate assertions, two literal string fixture
values and up to 256 distinct identifier strings in the tuple.

The edge goes from the test to `multidict/__init__.py::<module>` with
kind `module`, read location 70 in both revisions and module ranges
1–59 and 1–60. The evidence text cites the declaration line and fixture
definition. No call or fixture invocation is inferred from the data
read. All 811 existing edges remain. Only this reader changes witness.
A one-sided proof records only that revision's edge and retains the
longer fallback. Direct edits and independent resolved paths keep
precedence. The scoring formula is unchanged.

The authored controls separate a reorder, a removal that changes one
membership answer, and an indexed assertion that depends on order.
Both membership checks get read evidence. Indexing stays outside scope.
Dynamic rows, shadowed bindings, unsupported setup or initialization
and tuple rebinding also retain fallback.

## Exact budgets

Numbered IDs below apply to both projections. Each row in the budget
table lists all picks in order. All slots are used. IDs 6 and 7 are
uncertain. ID 1 is the only affected draft. All other listed IDs are
unaffected drafts.

1. `tests/test_multidict.py::test_exposed_names`
2. `tests/test_abc.py::test_abc_inheritance`
3. `tests/test_abc.py::test_generic_type_in_runtime`
4. `tests/test_abc.py::test_multidict_inheritance`
5. `tests/test_abc.py::test_proxy_inheritance`
6. `tests/test_circular_imports.py::test_c_extension_preferred_by_default`
7. `tests/test_circular_imports.py::test_no_warnings`
8. `tests/test_copy.py::test_ci_multidict_clone`
9. `tests/test_copy.py::test_copy`
10. `tests/test_copy.py::test_copy_proxy`
11. `tests/test_copy.py::test_copy_std_copy`

| K | Prior picks | New picks | Displaced ID | Classified precision | Recall |
| ---: | --- | --- | ---: | --- | --- |
| 1 | 2 | 1 | 2 | 0/1 → 1/1 | 0/1 → 1/1 |
| 3 | 2–4 | 1–3 | 4 | 0/3 → 1/3 | 0/1 → 1/1 |
| 5 | 2–6 | 1–5 | 6 | 0/4 → 1/5 | 0/1 → 1/1 |
| 10 | 2–11 | 1–10 | 11 | 0/8 → 1/8 | 0/1 → 1/1 |

Every prior budget missed ID 1. No affected draft is missed now. At ten
slots seven unnecessary and two uncertain picks remain. Uncapped, both
engines select 332/354 with 1 TP, 327 FP, 0 FN, 21 TN and four of five
uncertain selected. Precision stays 1/328 and recall 1/1. The reader
moves from score 40 to 50. All 331 other recommendations keep their exact
paths and scores.

## Offline replay

```sh
make evaluate-real-export-list
make evaluate-export-membership
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_export_membership --reverse
cmp reports/export-membership-v1.json datasets/export-membership-v1/successor.json
```

The [successor](successor.json) pins the [engine transition](../../benchmarks/export-membership-v1-preservation.json),
the original freeze and result, both stable reports, exact budget rows
and evidence changes. The historical replays use the byte-identical
archived entry. The active engine also reproduces both previous ULID
report digests. Only `stats.elapsed_ms` is excluded from stable hashes.

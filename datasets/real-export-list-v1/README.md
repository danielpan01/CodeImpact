# Fresh export-list ranking on Multidict

**The reader stayed 126th.** Both frozen engines selected the bypass first
and missed the only draft-affected test at every budget through ten. The
ULID evidence gain did not transfer to this use of package exports.

## Selection and provenance

We recorded the [protocol](PROTOCOL.md) before fetching candidates. The
[ledger](search.json) covers 2,303 first-parent pairs in 11 previously
unused repositories. Of these, 2,155 had no initializer edit, 35 lacked
an existing export declaration on both sides and 110 had no common
supported test file referencing `__all__`. One HTTPcore and one Multidict
pair left the ordered names unchanged. We stopped at pair 16 of
`aio-libs/multidict`, the first qualifying pair. The remaining repositories
were never screened. The lexical screen targets explicit references in
supported test files and can miss indirect readers in shared helpers.

| Revision | Git tree | Complete supported Python |
| --- | --- | --- |
| [Base d40ee55f73585a3cc650b432a259a15ce62296bb](https://github.com/aio-libs/multidict/tree/d40ee55f73585a3cc650b432a259a15ce62296bb) | `8c5407cd6b6f3c52b7165ca2dd7c08449ae04264` | 32 files, 240,758 bytes |
| [Head 2822aaede13b711c4b56d22b5752ac03c185eb24](https://github.com/aio-libs/multidict/commit/2822aaede13b711c4b56d22b5752ac03c185eb24) | `0e25f9ba699dcbf5292e15af2b4c9d6d63176883` | 32 files, 240,759 bytes |

[Captured data](case.json) includes raw commits, recursive Git inventories,
Git blob IDs, SHA-256 hashes for supported Python, discovery inventories
and review metadata. The [upstream notice](LICENSE) credits Andrew Svetlov
and aio-libs contributors, copyright 2016, under [Apache 2.0](Apache-2.0.txt).
The source was read as data. No upstream checkout, imports, dependency
installation, collection or test execution occurred.

The full release also changes `CHANGES.rst` and removes
`CHANGES/1235.contrib.rst`. Only `multidict/__init__.py` changes among
supported files. The production-only projection replaces that one file in
the base and keeps all base tests and fixtures. Both requests therefore
contain identical Python. This is one observation, with no companion test
edit to separate. The initializer also changes its docstring and
`__version__` from 6.6.4 to 6.7.0. Neither projection isolates those
assignments from the tuple reorder.

## Source review before measurement

The [draft labels](labels.json) and [input freeze](freeze.json) cover
354 unchanged definitions on both sides. Discovery found no additional
test-shaped definitions outside policy and no parse failures. There were
no unreviewed IDs. These are source drafts from this evaluation, with
independent review pending. The unit is a test definition under ordinary
imports and normal fixture delivery. Package initialization alone is
common context. A read counts as a dependency even if its outcome stays
the same.

* **One affected.** [The unchanged reader](https://github.com/aio-libs/multidict/blob/2822aaede13b711c4b56d22b5752ac03c185eb24/tests/test_multidict.py#L69-L70)
  uses the package imported at line 15. The [session fixture](https://github.com/aio-libs/multidict/blob/2822aaede13b711c4b56d22b5752ac03c185eb24/tests/conftest.py#L79-L86)
  returns `request.param` from `MultiDict` and `CIMultiDict`. Neither
  requires constructing an implementation. The collection hooks at
  lines 159–215 filter extension-marked items and parameterize pickle
  protocols. They leave these rows alone. Line 70 checks membership in
  the [base tuple at 13–23](https://github.com/aio-libs/multidict/blob/d40ee55f73585a3cc650b432a259a15ce62296bb/multidict/__init__.py#L13-L23)
  and [head tuple at 14–24](https://github.com/aio-libs/multidict/blob/2822aaede13b711c4b56d22b5752ac03c185eb24/multidict/__init__.py#L14-L24).
  Both names remain among the same nine strings. Their positions change
  from 5 and 6 to 3 and 1 respectively. Membership remains true for both.
  The label describes a read of changed data. No runtime failure is claimed.
* **348 unaffected.** [The bypass](https://github.com/aio-libs/multidict/blob/2822aaede13b711c4b56d22b5752ac03c185eb24/tests/test_abc.py#L3-L15)
  imports named classes and checks ABC relationships. The initializer
  binds the ABCs from `_abc.py` at base 10 and head 11. Their definitions
  at 28–73 do not consult package metadata. Both the Python and native
  implementation branches bind explicit symbols and leave the export
  tuple alone. The other bypasses exercise mappings, views, proxies and
  string objects through those bindings. In particular the `getversion`
  fixture at `tests/conftest.py:151–156` observes a mapping mutation
  counter, independent of the release version.
* **Five uncertain.** The two circular-import tests and `test_leak` launch
  child interpreters whose package origin is not established. The two
  file-backed deserialization tests depend on opaque payloads. The first
  two and both file-backed tests were selected uncapped. Only
  `tests/test_leaks.py::test_leak` was unselected among these five.
  The labels assume ordinary execution of the visible benchmark workloads.

## Results and evidence

The predecessor `0c5045d9a5655894cba40378b3581dbb8cf7117a` and merged
`2c7f5de9e337e497c67bca4971d7038f8bbe4b8a` each ran on both projections.
All four stable reports match. There are no direct edits, so the unchanged
and whole-head rankings coincide. All 332 recommendations have two-hop
conservative evidence, score 40 and support in both revisions. Stable ID
order breaks the tie. No pick was gained, displaced or rerouted.

Each budget takes the first K IDs in this exact order.

| Rank | Stable test ID | Draft |
| ---: | --- | --- |
| 1 | `tests/test_abc.py::test_abc_inheritance` | unaffected |
| 2 | `tests/test_abc.py::test_generic_type_in_runtime` | unaffected |
| 3 | `tests/test_abc.py::test_multidict_inheritance` | unaffected |
| 4 | `tests/test_abc.py::test_proxy_inheritance` | unaffected |
| 5 | `tests/test_circular_imports.py::test_c_extension_preferred_by_default` | uncertain |
| 6 | `tests/test_circular_imports.py::test_no_warnings` | uncertain |
| 7 | `tests/test_copy.py::test_ci_multidict_clone` | unaffected |
| 8 | `tests/test_copy.py::test_copy` | unaffected |
| 9 | `tests/test_copy.py::test_copy_proxy` | unaffected |
| 10 | `tests/test_copy.py::test_copy_std_copy` | unaffected |

| K | Affected picked | Unnecessary | Uncertain | Unused | Classified precision | Recall |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 1 | 0 | 0 | 0/1 | 0/1 |
| 3 | 0 | 3 | 0 | 0 | 0/3 | 0/1 |
| 5 | 0 | 4 | 1 | 0 | 0/4 | 0/1 |
| 10 | 0 | 8 | 2 | 0 | 0/8 | 0/1 |

Every budget misses exactly `tests/test_multidict.py::test_exposed_names`.
Uncapped, both select 332/354 with 1 TP, 327 FP, 0 FN, 21 TN, four
uncertain selected and one uncertain unselected. Classified precision
is 1/328 (0.305%) and recall is 1/1. Uncertain picks consume slots and
stay outside classified precision and the confusion matrix.

| Witness | Before and after source | Package target before | Package target after |
| --- | --- | --- | --- |
| Reader at rank 126 | `test_multidict.py:69–70` → own module (`module`) → package (`import` at 15 and 16–23) | `multidict/__init__.py:1–59` | `multidict/__init__.py:1–60` |
| Bypass at rank 1 | `test_abc.py:11–15` → own module (`module`) → package (`import` at 3–8) | `multidict/__init__.py:1–59` | `multidict/__init__.py:1–60` |

The first unsupported link is the membership assertion. The current
[export-read proof](../../src/codeimpact/export_list.py) starts with a
zero-argument test using `hasattr` and an `isinstance(..., list)` guard.
Here a fixture supplies the left operand, a direct package import supplies
the right operand and a nonterminal tuple assignment precedes the
implementation imports. A future refinement should verify the fixture,
package identity and stability through initialization before adding a
read-site module witness. Test order-sensitive and membership-only
assertions separately. This one reorder cannot establish how often an
export change alters test outcomes.

## Offline replay

Run from the CodeImpact root with the project environment already installed.

```sh
make evaluate-real-export-list
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_real_export_list --reverse
cmp reports/real-export-list-v1.json datasets/real-export-list-v1/first-result.json
```

The [first result](first-result.json) maps both engines and projections
to the same stable digest. It stores identical validated results once.
Follow `ranking.budgets` and `ranking.uncapped` for exact sets and
`witnesses` → `evidence_edges` for all typed before/after locations.
Only `stats.elapsed_ms` is excluded from the application report digest.
The gate verifies both Git trees and raw commits, all input and engine
hashes, source spans, each evidence path and the full pinned comparison.
Pass `--mirrors DIR` to the Python command to additionally verify the
screened history and changed initializer paths using local bare mirrors
named `outcome.git`, `sniffio.git` and so on in protocol order. Ordinary
replay needs neither Git history nor network access.

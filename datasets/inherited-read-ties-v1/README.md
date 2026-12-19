# Do tied fallbacks cost an inherited reader a slot?

On AnyTree, **the first loss for a source-confirmed reader is at K=39
among unchanged tests and K=64 on the whole head**. Both earlier bypasses
and the reader have score 50 from their respective test modules. CodeImpact
has no edge for the inherited read itself. There is **no observed cutoff
loss for an analyzer-witnessed read**. At the four fixed budgets higher
scores alone fill every slot.

[Complete picks, affected misses and paths](BUDGETS.md) ·
[First report with both revisions' evidence](first-result.json) ·
[Source drafts](labels.json) · [Reader sites](trace.json)

## Selection and attribution

The [protocol](PROTOCOL.md) preceded source screening. The
[ledger](search.json) records the five-repository order, first-parent
cutoff and 300-pair cap per repository. The newest eligible-date pair
on c0fec0de/anytree's recorded main tip lacked a qualifying member edit.
The next pair qualified. Screening stopped there after two pairs in the
first repository. The four other repositories were never screened.
The mechanical screen finds leads. The manual exclusions in the ledger
resolve which ones actually execute the edited line. For example, the
earlier child read returns its parent's path. The root read reaches the edit.
No ranking or analyzer-support requirement was used to replace this broad
cleanup change with a narrower example.

AnyTree by c0fec0de, [upstream change #273](https://github.com/c0fec0de/anytree/commit/b8c1d254f058f02cfd5e4e9dcd1f736930b79e13),
[Apache-2.0 license](LICENSE). Both revisions identify the author, license
and Python requirement `>=3.9.2,<4.0` in `pyproject.toml`. The supported
files are preserved verbatim as UTF-8 text in JSON. There is no upstream
NOTICE file in either tree. The [capture](case.json) includes the raw
commit objects, complete tree inventories, Python file hashes, license
and project metadata. No checkout, dependency installation, upstream
import or execution was used.

| Revision | Git commit | Git tree | Python files | Bytes | Discovered |
| --- | --- | --- | ---: | ---: | ---: |
| First parent | `9f5c783345dfece04b4dc3498df8eb6333381622` | `dcd46c7edc48e67c7ab4e83ec11561ee010925ec` | 61 | 231,945 | 163 |
| Head | `b8c1d254f058f02cfd5e4e9dcd1f736930b79e13` | `2b5e83e577ece8d99761d40c731632b1f52b0402` | 61 | 230,272 | 163 |

The [pre-measurement freeze](freeze.json) binds the inputs, search,
labels, trace, settings and 62 analyzer source hashes at CodeImpact
`3c9709a0f12c56f9753a56150d8c63fb632f39c6`. The full pair changes 36
supported files. All 163 IDs survive. There are no parser or discovery
inventory gaps. All labels are source drafts. Independent review is
pending, zero definitions lack a draft, and runtime outcomes are unmeasured.

## Source trace in both revisions

* In `tests/test_special_methods_access.py`, the import at 76 binds
  `NodeMixin` through `src/anytree/__init__.py:11` and
  `node/__init__.py:17` before and `:16` after to
  `node/nodemixin.py:10`. The actual `MyNode` definition is at 190.
  Earlier examples are in a docstring. The assignments in
  `__new__` at 191–196 / 191–195 install traps from 85–183 for special
  methods, including comparison and truth testing. The list and the
  conditional extensions leave attribute access, allocation, initialization,
  parent and both inherited properties intact. The super lookup after
  `NodeMixin` allocates the requested subclass.
* `TestConsistency.setUp` at 209–215 / 208–214 first calls the ordinary
  unittest setup then creates `root1`. The initializer at 198–203 /
  197–202 assigns its name and passes the default `None` to the inherited
  parent setter. At `nodemixin.py:120–132` the uninitialized link and
  supplied value are identical. Attaching child1 and two grandchildren
  checks ancestors by identity (134–141, 321–324), appends to a local
  children list and sets the child's parent (156–167). These operations
  leave the root parent unset. Even with assertions enabled, the check
  uses identity. Neither comparing nodes for equality nor testing a
  node's truth value is required. The separate `other` node is unlinked.
* The assignment at 237 / 236 in `test_ancestors__root1` loads
  `self.root1.ancestors`. The unchanged getter for `parent` (80–118)
  returns `None`. The property at 330–348 takes the root branch at 346
  and executes line 347. The second test `test_siblings__root1` reads
  `self.root1.siblings` at 246 / 245. The property at 402–425 takes the
  corresponding branch at 422–424. Both edits replace `return tuple()`
  with `return ()`. Each produces the same empty tuple if reached.
  The edited setup and the assertion flag read are independent paths.
* The primary sibling `tests/test_node.py::test_parent` imports that
  same base at 1. Lines 437–440 construct the bare mixin and read
  `foo.parent` on a new unlinked object. There is no attach, setter,
  formatting or root-property access. The separate package control
  `tests/test_lightnode.py::test_parent` at 422–425 does the same with
  `LightNodeMixin` (getter 85–123). Neither uses the imported
  `assert_raises` helper. The autouse fixture in `conftest.py` changes
  directories only for doctests. The trace assumes normal import and test
  delivery, including the ordinary external test dependencies.

## Interpreting this change

A draft counts test-specific reachability of edited source, including
setup, or a directly edited definition. Merely importing the package
does not count. `config.py:6` changes the environment default from
integer zero to string zero before conversion. Although the resulting
flag is equivalent, attaching a child reads that binding at
`nodemixin.py:161` or `lightnodemixin.py:163` even with assertions off.
This explains the unusually high affected share. The Graphviz gate
at `tests/test_dotexport.py:56` depends on an external executable probe,
so `test_tree_png` stays uncertain (rank 25 / 50). Shared imports alone
give no information about runtime success. These figures measure source
dependence on the full change and cannot estimate failure rates or
precision on a getter-only change.

| Pool | Selected | TP | FP | FN | TN | Uncertain selected | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Unchanged | 138/138 | 135 | 2 | 0 | 0 | 1 | 135/137 | 135/135 |
| Whole head | 163/163 | 160 | 2 | 0 | 0 | 1 | 160/162 | 160/160 |

Both rankings start with `tests/test_cachedsearch.py::test_find` at
score 90. It calls the edited test support function
`tests/helper.py::assert_raises` at line 55 in both snapshots.
All 23 higher-scoring unchanged score-90 paths end at that helper.
Two other higher paths call `RenderTreeGraph` at score 83. The whole head
adds 25 directly edited tests scoring 90, five in the top ten.
All 160 distinct retained edges have both-revision evidence. Neither
reader has a separate graph edge to its property. The existing
enumeration rules cover different operations from loading a property on
an instance assigned by unittest setup.

| Test | Score | Unchanged rank | Whole rank | Decisive K, unchanged | Decisive K, whole |
| --- | ---: | ---: | ---: | --- | --- |
| LightNodeMixin parent bypass | 50 | 29 | 54 | — | — |
| NodeMixin parent bypass | 50 | 37 | 62 | — | — |
| TestConsistency.test_ancestors__root1 | 50 | 41 | 66 | 39–40 | 64–65 |
| TestConsistency.test_siblings__root1 | 50 | 61 | 86 | 59–60 | 84–85 |

Every row here points to its own test file's `<module>` in both revisions.
The two bypasses sort earlier by stable ID. For a reader at rank R with
N such bypasses ahead, omitting only those bypasses changes inclusion
at R−N through R−1. For example, at 39 slots both earlier bypasses are
decisive together. At 40, omitting just the primary sibling would suffice.
Thirteen other score-50 ties also precede the first reader. This calculation
leaves the published order untouched.

**Decision.** Keep scoring and ID order fixed. This case cannot establish
a benefit from preferring a retained read edge over a fallback. A useful
next experiment would first measure direct property evidence through
unittest setup with controls for rebinding, overridden properties and
earlier setup failures. Even perfect ordering inside score 50 would
leave 25 higher unchanged picks here. Seek a separate fresh case with
competing read and fallback witnesses before changing ranking.

## Replay

Run `make evaluate-inherited-read-ties` offline. The output is
`reports/inherited-read-ties-v1.json`. The gate validates the frozen
sources, discovery and labels, recomputes the analyzer report, validates
the typed paths and compares the measurement to the pinned first result.
Only elapsed time is excluded from the analyzer digest. To repeat the
search screen as well, supply an existing local bare AnyTree object
database containing the recorded tip and its ancestors.

```sh
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_inherited_read_ties --reverse
.venv/bin/python -m scripts.evaluate_inherited_read_ties --mirror /path/to/anytree.git
```

The optional history check reads Git objects offline. The regular gate
needs only the captured data.

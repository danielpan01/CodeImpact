# Inherited property reads on unittest setup receivers

The two unchanged AnyTree root readers now have an edge to the exact getter
in **both** revisions. Their scores fall from 50 to 41. Neither reader
enters the top ten. The first ten picks, the picks at the first decisive
tie cutoff and the uncapped selections all stay the same.

Run `make evaluate-setup-properties` offline. The output is
`reports/setup-properties-v1.json`. The [successor](successor.json)
records the exact old and new witnesses, edge sites, ranks for every
selection, picks and affected misses at the fixed and historical tie
budgets, and entrants and displacements at every changed cutoff.
`make evaluate-inherited-read-ties` still runs the
[original benchmark](../inherited-read-ties-v1/README.md). The
[engine transition](../../benchmarks/setup-properties-v1-preservation.json)
preserves the exact prior analyzer entry point.

## What the source establishes

The original [source capture](../inherited-read-ties-v1/case.json),
[reader sites](../inherited-read-ties-v1/trace.json) and
[draft labels](../inherited-read-ties-v1/labels.json) stay fixed. This pair
is now regression data. All 163 tests have source drafts, independent
review is pending, and runtime outcomes are unmeasured. The trace assumes
normal import and unittest delivery. All source was read as data.

The engine checks each revision separately. It follows the explicit
`NodeMixin` import at `tests/test_special_methods_access.py:76` through
`src/anytree/__init__.py:11`, `node/__init__.py:17` before and `:16`
after, and `node/nodemixin.py:10`. The class at 190 directly inherits
that base. It defines no overriding property.

* **Dispatch and progress.** The undecorated test case directly extends
  `unittest.TestCase`. Its setup at 209–215 / 208–214 delegates to
  `super(TestConsistency, self).setUp()` / `super().setUp()` before the
  root assignment at 211 / 210. Each subsequent constructor receives
  a literal string. The child takes the earlier root as parent, the
  grandchildren take the child and the last instance has no parent.
  The proof validates the whole sequence before crediting a test read.
* **Allocation.** The static allocator at 191–196 / 191–195 installs
  partials of `prevent_access` for the names at 85–183. The guard on
  optional names can only add the listed strings. None replaces attribute
  access, allocation, initialization, parent access, attachment hooks or
  either property. Lookup after `NodeMixin` in the single inheritance
  chain reaches `object.__new__(cls)`. The base version stores the fresh
  instance in a local first. Both return it. The initializer at 198–203 /
  197–202 calls the ordinary superclass initializer, stores the name,
  delegates parent assignment and tests the default `children=None`.
* **Special methods.** Truth testing a node, comparing nodes with `==`,
  taking their length or iterating them could raise. Setup uses identity
  checks instead. At `nodemixin.py:120–132` an unset parent and the
  default argument are both `None`, so root creation skips attachment.
  A new child passes the type check. Loop checking at 134–141 uses
  `any` over boolean identity results from the parent chain at 321–324.
  This iterates a generator. Each parent is older than the child and
  the chain terminates. Detachment sees no previous parent. Attachment
  at 156–167 uses ordinary hooks and a fresh or existing builtin list
  (169–173). The optional assertion also uses identity. Appending a child
  to this list leaves the root's own parent absent.
* **Reads.** The getter at 80–118 uses ordinary attribute lookup and
  returns `None` for the unlinked root. The first property checks it
  directly. The second stores it in a local then checks identity with
  `None`. Both take the edited return. The non-root paths remain outside
  the proof. Both `tuple()` and `()` produce the empty tuple if reached.
  The benchmark measures dependencies even for equivalent results.

| Test in TestConsistency | Load before / after | Target in node/nodemixin.py | Executed return |
| --- | --- | --- | ---: |
| `test_ancestors__root1` | `self.root1.ancestors` at 237 / 236 | `NodeMixin.ancestors` 330–348 | 347 |
| `test_siblings__root1` | `self.root1.siblings` at 246 / 245 | `NodeMixin.siblings` 402–425 | 424 |

The bounded rule accepts a small single-module layout with an empty
subclass inheriting a literal-valued property. For the larger layout,
two audited syntax fingerprints cover the package, constructors, traps,
hooks and other test code. Setup bodies and single direct loads in
the candidate test class are masked before fingerprinting. Those
operations are checked structurally. Changes outside the audited
context, unknown initializers, duplicate or forward references and
unproved delivery leave the ordinary analysis in place.

## Evidence and ranking

Two `module` edges go from the reads to the two getter definitions.
All 725 prior edges survive, including both own-module witnesses. The
other 161 recommendations retain their exact evidence and scores. There
are no additions or removals. Test-specific data reads use the existing
conservative score, 50 minus ten for one hop plus capped incoming
dependency count. The module reached the cap of ten. Each getter has
one incoming reader. This explains the nine-point drop without a
scoring change.

| Test | Score | Unchanged rank | Whole-head rank |
| --- | ---: | ---: | ---: |
| `test_ancestors__root1` | 50 → 41 | 41 → 63 | 66 → 88 |
| `test_siblings__root1` | 50 → 41 | 61 → 64 | 86 → 89 |
| `tests/test_lightnode.py::test_parent` | 50 → 50 | 29 → 29 | 54 → 54 |
| `tests/test_node.py::test_parent` | 50 → 50 | 37 → 37 | 62 → 62 |

The two parent-only controls now outrank the readers by score. No
equal-score bypass is decisive in the successor. Among unchanged tests
61 scores exceed 41. Including direct edits raises that number to 86.
`tests/test_cachedsearch.py::test_find_by_attr` wins the first slot at
score 41 by ID. The first overall pick remains
`tests/test_cachedsearch.py::test_find` at 90.

| Pool | K | Picks changed | Precision | Recall | Affected misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unchanged | 1 | 0 | 1/1 | 1/135 | 134 |
| Unchanged | 3 | 0 | 3/3 | 3/135 | 132 |
| Unchanged | 5 | 0 | 5/5 | 5/135 | 130 |
| Unchanged | 10 | 0 | 10/10 | 10/135 | 125 |
| Unchanged, first prior tie | 39 | 0 | 36/38 | 36/135 | 99 |
| Whole head | 1 | 0 | 1/1 | 1/160 | 159 |
| Whole head | 3 | 0 | 3/3 | 3/160 | 157 |
| Whole head | 5 | 0 | 5/5 | 5/160 | 155 |
| Whole head | 10 | 0 | 10/10 | 10/160 | 150 |
| Whole head, first prior tie | 64 | 0 | 61/63 | 61/160 | 99 |

The one uncertain Graphviz pick is outside the top ten and inside
both first prior tie budgets. The uncapped counts stay at 135 TP, 2 FP,
0 FN, 0 TN and one uncertain selection out of 138 unchanged tests.
Including the 25 directly edited tests raises TP to 160 out of 163
definitions. No other count changes.

Membership changes at 23 larger cutoffs per pool, K=41–63 unchanged
and K=66–88 on the whole head. At 41 / 66,
`TestConsistency.test_children__child2b` replaces the ancestors reader.
At the second reader's previous tie cutoffs of 59 and 60 / 84 and 85,
`TestConsistency.test_siblings__child2b` and `TestMyMapping.test_iter`
respectively take the ancestors reader's slot. At 61 / 86 both readers
lose slots to `TestMyMapping.test_iter` and `TestMyMapping.test_len`.
All substitutions exchange draft positives. The broad change includes
a shared test helper and a configuration binding used during attachment.
These labels cannot establish a change in failure detection.

The next ranking question is whether keeping a stronger independent
priority when displaying a precise witness would help on other changes.
Reordering equal scores alone cannot undo this score drop. Keep this
pair as a regression and verify the pattern independently before
changing ranking.

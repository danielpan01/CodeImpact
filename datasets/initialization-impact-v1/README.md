# Humanize initialization dependencies

**Keep the rule offline.** Against both references the successor
recovers one additional affected Humanize test at each of K=3, 5
and 10. The first pick is still draft-unaffected. All 43 original
recommendations survive. The search found no qualifying fresh change.
A fresh source-confirmed removal remains unmeasured.

[Caller, state and displacement audit](TRACE.md) ·
[Exact precision and recall](BUDGETS.md) ·
[First result, IDs and evidence](first-result.json) ·
[Protocol](PROTOCOL.md) · [Search record](search.json) ·
[Draft labels](labels.json) · [Timing and memory](resources.json)

## Three engines and two comparisons

Start from merged main at `b1742f1a1e2214594fd57b46b1caf2902bd204d9`.
The three historical gates reproduced their saved bytes before edits.
The successor applies the new proof after the frozen guarded-typing
candidate. It performs one analyzer run. For evaluation only, run
the shipped analyzer and the preceding candidate separately.
Verify both report digests, all baseline witnesses, the preceding
replacements and its retained order for each of the 108 earlier cases.
Add two binding-preserving Humanize projections and 24 authored controls.

| Humanize metric | Shipped | Guarded typing | Successor |
| --- | ---: | ---: | ---: |
| Rank of the English locale test | 2 | 1 | 38 |
| Rank of the French then None test | 3 | 2 | 39 |
| Rank of the i18n grouped integer test | 5 | 4 | 2 |
| Rank of the i18n years test | 8 | 7 | 5 |
| Affected picks at 1 / 3 / 5 / 10 | 0 / 0 / 1 / 2 | 0 / 0 / 1 / 2 | 0 / 1 / 2 / 3 |
| Uncapped precision | 12/43 | 12/43 | 12/43 |
| Uncapped recall | 12/12 | 12/12 | 12/12 |

The only incremental witness replacements on any input are
`tests/test_i18n.py::TestActivate.test_en_locale` and
`tests/test_i18n.py::TestActivate.test_none_locale` on the full pair.
The conservative endpoint changes from i18n to time. The score falls
from 40 to 30. The two i18n formatter tests retain their original
paths because the graph cannot connect their public calls to the
edited operations with complete evidence.

The guard-only projection removes those two locale IDs and
`tests/test_i18n.py::test_intcomma` and
`tests/test_i18n.py::test_naturaldelta`. In that projection the
formatter bodies and imports have no edit. The companion-only
projection has no incremental change. Four authored cases
(`init-inert`, `init-reverse`, `init-namespace`, `init-import_cache`)
remove `test_display.py::test_message`. Both namespace observers
remain. The control with an independent formatting change keeps its
resolved call to `labels.py::render` at 81. The two real state edits
retain the module dependency through `labels.py::read` at 32.

Compared with shipped there are also the [previous rule's changes](../guarded-typing-v1/README.md).
These include the private helper witness on both the full pair and
the new companion projection. No gains from the previous rule,
projections or authored inputs count toward promotion. No comparison
loses a protected selection or an affected budget slot in either
population. No IDs are added.

## Scope of the proof

The [implementation](../../scripts/initialization_impact.py) starts
with a conservative two-hop call and module path. It requires matching
file sets, no deleted symbols, at most 16 files and 110,000 source
characters per revision, and one candidate provider with at most 16
matching paths. An inexpensive textual check only rejects cases.
No path is narrowed on text equality alone. The proof uses no project
name, review label, measured rank or snapshot hash.

* Parse the provider independently in each revision. Require an
  unshadowed import of the standard typing flag on one side and a
  single literal false binding on the other. Require the binding
  before the same import-only branch, postponed annotations and no
  other flag use. Compare all remaining syntax, including initializers,
  in order. Allow literals, the standard null translation cache and
  thread-local initialization within this small grammar. Unsupported
  writes, rebinding or opaque setup leave the recommendation alone.
* Require unchanged client source, a unique import and calls through
  that binding. Reject dynamic namespace reads and escapes. Match
  all direct provider calls and target spans against each revision.
  Flat inputs are restricted to simple return definitions. A package
  client must also call exactly one public sibling function through
  an explicit export. Check the initializer, sibling statements and
  shared test setup in the supported subset.
* Only a sole equivalent guard edit can remove a selection. With
  companions, require a bilateral existing import route to a changed
  sibling module. Its public function must be unchanged and have a
  changed direct dependency in that same file with an identical
  executable AST under postponement. A changed formatter or a
  directly reached body change cannot justify this substitution.
  Keep the existing distance and incoming-source scoring formula,
  stable IDs, typed edge union, direction, warning list and public
  schema. The evaluator independently re-indexes both revisions for
  every engine and checks each surviving evidence path.

The proof has the ordinary standard-library, test isolation, package
build and clock assumptions in the [trace](TRACE.md). It cannot
certify arbitrary external setup, runtime import interception or
fixture effects. The short-interval and year-branch arguments are
source judgments. The filter neither simulates the clock nor invents
a resolved graph edge. Parameterized, multi-export and dynamic callers
can retain incidental fallback evidence.

## Search and release

The initial adapter failed eight regressions and passed the conservative
controls. Additional probes check imports, state, setup, incomplete
evidence and a renamed package. The [candidate freeze](freeze.json)
pins the rule, settings, controls, historical inputs, search code and
benchmark before source review. The [validation freeze](validation-freeze.json)
pins that receipt, the exhausted search, costs and draft judgments
before the first successor comparison. Independent review is pending.

The 44 pinned histories yielded 8,136 first-parent pairs. Of these,
6,523 lacked a single surviving non-test Python file edit, 515 failed
the single-statement condition, 1,087 had a different statement delta,
one example fragment could not be parsed, and ten literal edits had
no module function reading the changed value. All ten were in
documentation configuration. Neither the inert-guard nor observable
state stratum produced a lead for caller review. No unrelated
replacement case was added. This bounded result says nothing about
changes outside the protocol.

| Local input | Median ms shipped / guarded / successor | Extra vs shipped / cap | Extra vs guarded / cap | Maximum RSS bytes shipped / guarded / successor |
| --- | --- | --- | --- | --- |
| Humanize, 12 files | 282.963 / 324.769 / 357.879 | 26.475% / 35% | 10.195% / 20% | 69,992,448 / 69,828,608 / 72,138,752 |
| Traitlets, 34 files | 1,426.400 / 1,431.092 / 1,435.141 | 0.613% / 10% | 0.283% / 10% | 139,231,232 / 138,362,880 / 139,280,384 |

All four time comparisons and the 12 MiB additional peak RSS limits
pass. Each arm has one warmup followed by six fresh-process trials in
all permutations on this Mac, Python 3.12.0, seed 11. The large
nonqualifying case has identical report digests. Replay recomputes
the decision from the frozen measurements.

## Reproduction

```sh
make evaluate-initialization-impact
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_initialization_impact --reverse
.venv/bin/python -m scripts.initialization_validation
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_initialization
```

The first two commands reproduce `reports/initialization-impact-v1.json`.
This two-reference receipt exceeds the older metadata size limit. Its
reader checks the original 4,984,939 bytes and SHA-256 before replay.
No existing limit changed. The third command checks the windows and
review. Optional `--mirrors` directories containing `<project>.git`
bare histories allow a source rescan. The last command reports new
timings without overwriting measurements.

Each case stores the successor's `witnesses`, `removed_witnesses`,
proofs and the used `evidence_edges`. Each `vs_shipped` and
`vs_previous` section lists exact removals, retained IDs, paired
replacements, labels and both pools. Identical ranked results share a
`both` entry. Displacements identify every ID entering or leaving a
fixed budget. Keep the [first result](first-result.json) unchanged.

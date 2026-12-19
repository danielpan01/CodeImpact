# Does more specific evidence cost an affected test a slot?

**No loss to an unaffected test occurred on the fresh change.** Webcolors'
`HexConversionTests.test_hex_to_rgb` is second on its call evidence.
Giving it the independent import path's score puts it 30th. At ten slots
the published ranking covers **7/24** draft positives and the diagnostic
covers **6/24**. The scoring comparison runs offline. Production code,
the recommendation set, the evidence shown for each test, and stable-ID
tie order stay fixed.

## Source selection and review

The [protocol](PROTOCOL.md) predates candidate inspection. A first-parent
AST pass batched 300 pairs from the pinned Webcolors tip. Source eligibility
review stopped at the first qualifying change, pair 154. Of the first 154,
91 had no supported Python change, 36 lacked a surviving function edit and
22 lacked a parallel assignment. The [ledger](search.json) records that
prefix and the four earlier manual exclusions. No subsequent pair or
other project was ranked.

* Upstream [ubernostrum/webcolors](https://github.com/ubernostrum/webcolors)
  changed from [00a25ab738a7c0f1c1fec6b12e68a0f833afe123](https://github.com/ubernostrum/webcolors/tree/00a25ab738a7c0f1c1fec6b12e68a0f833afe123)
  to [7881a2f9df95f1c45dd0e48902022777add7f67b](https://github.com/ubernostrum/webcolors/commit/7881a2f9df95f1c45dd0e48902022777add7f67b).
  Copyright 2008–2019 James Bennett. [BSD-3-Clause terms and attribution](LICENSE).
* [Capture](case.json) includes raw commit records, complete Git trees,
  SHA-256 per source, both license records and `tox.ini`. Each side has
  ten supported Python files (62,280 and 62,863 bytes). Only
  `src/webcolors.py` changed. No test or companion edit. Git objects
  were read strictly as data. No upstream code ran.
* [Frozen inputs](freeze.json) pin the protocol, source, search, [trace](trace.json),
  [drafts](labels.json), settings and analyzer closure at
  `a813844e7dafc0b29b32806e880b0e237a2b8994`. All 36 discovered definitions
  on each side have unchanged spans and draft labels. Zero uncertain and
  zero unreviewed. Five additional methods in `tests/definitions.py` and
  `tests/full_colors.py` fall outside filename discovery and both ranking
  pools. They remain visible in the inventory.
* Source review counts execution of a changed operation or use of changed
  data, even where the result is equivalent. An annotation-only edit
  does not count for a caller that neither reads the annotation nor
  executes a changed operation. This assumes successful import, normal
  unittest delivery and standard-library bindings. No independent review
  or runtime measurement has occurred.

## Two paths in the same pair

In both revisions `tests/test_conversion.py:7` imports the only
`webcolors` module. The undecorated test at 61–75 has no custom setup.
The tuple at 66–70 supplies the following three iterations.

| Input | Normalized | Integer channels |
| --- | --- | --- |
| `#fff` | `#ffffff` | 255, 255, 255 |
| `#ffffff` | `#ffffff` | 255, 255, 255 |
| `#000080` | `#000080` | 0, 0, 128 |

Line 73 calls `webcolors.hex_to_rgb`. The base at 455–463 normalizes,
strips the hash and converts in two assignments. The head at 457–464
nests those operations, then shifts and masks the integer. The first
row already exercises the edit. Both versions return an `IntegerRGB`
with three fields. Line 75 checks the tuple values. These are source
expectations, with no assumption that CI passed.

Line 74 independently loads `webcolors.IntegerRGB` as the second operand
of `isinstance`. The module binds that name with `collections.namedtuple`
at base 44 and `typing.NamedTuple` at head 43. Even with the arithmetic
held fixed this operand reads the replacement binding. The graph's
fallback is the reader's own module edge at 61–75 followed by the import
at 7 to the changed production module. The load at 74 is the source
justification for using this path. No new edge is ascribed to that line.

The bypass, `ConformanceTests.test_html_definition_conformance`, imports
the module at `tests/test_conformance.py:15`. Lines 218–220 compare
normalized HTML colors to `name_to_hex`. Both bodies and tables are
unchanged. The test never constructs a record or inspects annotations.
The analyzer sees the changed signature of `name_to_hex` and selects
its line-220 call at score 84 (target 374–401 / 376–403). It moves from
fifth to fourth under the diagnostic. This illustrates how a valid call
can still overstate dependence on a particular edit.

## Offline diagnostic

Run `make evaluate-evidence-priority` from the root. The gate checks
the source and runtime hashes, first-parent relation, full file coverage,
license, discovery, labels and cited spans. It validates the analyzer
graph against both indexes before checking path continuity, evidence
kind, revision intersection and changed endpoints. For the alternate
Webcolors path it also checks the exact import hop in an existing
module-only recommendation. Use an optional local bare Git object store
to reproduce the history screen. Neither invocation needs the network.

```sh
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_evidence_priority --reverse
.venv/bin/python -m scripts.evaluate_evidence_priority --mirror /path/to/webcolors.git
```

Each score uses the existing starting value less ten per hop plus up to
ten distinct incoming sources, clamped to 1–100. The initial reverse
graph counts distinct callers across both revisions, including functions
outside test discovery. Data witnesses also count the initiating readers.
The [first result](first-result.json) stores the exact inputs to the two
scores, validated edge IDs, before/after locations and all retained paths.

| Fresh reader path | Revisions | Formula | Score | Rank |
| --- | --- | --- | ---: | ---: |
| Published call to `hex_to_rgb` | Both | 90 − 10 + 5 | 85 | 2 |
| Module then import | Both | 50 − 20 + min(10, 28) | 40 | 30 |

Only the focal score used for sorting changes. The fallback **replaces**
the published priority in the diagnostic. Taking the higher score
instead produces exactly the published ranking here. The unchanged and
whole-head lists coincide. Each selects 36/36 uncapped, with 24 TP,
12 FP, zero FN and zero TN. Uncapped precision is 24/36, recall 24/24.

## Fresh picks and misses

The table uses the published rank as a key into the [exact test roster](RANKS.md).
The two orders and full stable IDs for each pick and missed positive are
in `webcolors.unchanged.budgets` and `webcolors.whole_head.budgets` in the
[first result](first-result.json). An identical list appears once as
`both`. Each cell below gives the ordered picks, precision, recall and
number of missed positives. No uncertain picks or unused slots.

| K | Published | Fallback score |
| ---: | --- | --- |
| 1 | 1 · 1/1 · 1/24 · 23 | 1 · 1/1 · 1/24 · 23 |
| 2 | 1, 2 · 2/2 · 2/24 · 22 | 1, 3 · 2/2 · 2/24 · 22 |
| 3 | 1–3 · 3/3 · 3/24 · 21 | 1, 3–4 · 3/3 · 3/24 · 21 |
| 5 | 1–5 · 4/5 · 4/24 · 20 | 1, 3–6 · 4/5 · 4/24 · 20 |
| 10 | 1–10 · 7/10 · 7/24 · 17 | 1, 3–11 · 6/10 · 6/24 · 18 |

The first swap at K=2 replaces the reader with the affected
`NameConversionTests.test_name_to_rgb`. Across K=2–29, 20 cutoffs
exchange positives. At K=4, 7, 8, 10, 13, 14, 22 and 29 the fallback
score **loses** an affected slot to an unaffected test. The first such
entrant is the predeclared HTML bypass. At K=10 it is
`NormalizationTests.test_normalize_hex`. No cutoff has the opposite loss.
These nested cutoffs are observations on one change, not independent samples.

## Regression controls and decision

* [AnyTree](../setup-properties-v1/README.md) has two both-revision
  property witnesses scoring 41 each. Restoring the prior aggregate
  module's 50 moves them from 63/64 to 41/61 unchanged and from 88/89
  to 66/86 on the whole head. At K=41 and K=66 respectively,
  `test_ancestors__root1` replaces `test_children__child2b`. All 23
  changed cutoffs per pool swap positives. One uncertainty stays selected.
* [Traitlets](../local-class-members-v1/README.md) has head-only class
  reads and both-revision module paths, each scoring 50. Both paths
  reach the fan-in cap. The config-default readers stay 22nd/23rd
  unchanged and 23rd/24th on the whole head. Eight uncertainties stay
  selected. No cutoff changes. Neither control has unreviewed tests.

Keep scoring fixed. The fresh result concerns a one-hop resolved call,
whose starting score already protects it against this shorter-range
risk. It cannot estimate how often a low-fan-in data edge loses to a
module fallback. A useful next check would isolate annotation-only
changes and compare ordinary callers against actual annotation readers.
Shared import-time evaluation, decorators and explicit introspection
must be considered before filtering any path.

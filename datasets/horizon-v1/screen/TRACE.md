# Horizon v1 source record and review guide

Two Codex agents classified the same source snapshots independently,
without candidate predictions or each other's judgments. **Both reviews
and the reconciliation are drafts. Human review is pending.** A judgment
describes potential execution of changed code under the stated source
assumptions. It cannot predict test failure or certify a safe omission.

## Frozen search

The [protocol](PROTOCOL.md) and [queries](queries.json) were fixed before
metadata acquisition. The first 122 metadata requests supplied 119
general, 44 runner, 48 callable and 52 guards slots. This triggered the
declared 2024–2025 panel. All 244 GitHub metadata requests succeeded on
the first attempt. Of 9,929 returned records, 3,715 missed the license
filter, 2,953 the filename filter, 2,146 the history floor and 35 the size
bounds. These counts include repeated hits. [Metadata](metadata.json)
records each query, attempt, first rejection counts and all 1,080 passing
pins. From these, 439 prior hits, 90 within-theme repeats, 20 repeated
identities and 191 over the fixed allocations were removed.

[The frame](frame.json) was sealed before reading Git objects. The
additional historical check found a match at position 304,
pydanny/refry, already present in [the retry cells
search](../../retry-cells-v1/search.json). It was excluded before
fetching that project. Its slot remains in the frame and its receipt
records zero attempts. The other 339 exact tips succeeded on the first
attempt, without interruption. There were no retries or substitutions.
Private depth-41 bare stores used object integrity checks and no checkout,
hooks, recursive submodules, prompts or redirects. All source was read as
data. No upstream code, configuration, dependency or generated test was
imported, installed, built or run.

[The ledger](search.json) records ordered first-parent and other visible
commit IDs, each pair, its mechanical disposition and all review decisions
with reasons. Of 339 histories, 159 reached the root, 127 the pair limit
and 53 the four-lead limit. The 11,303 first-parent revisions include the
available tail after the lead limit. Side ancestry brings the total to
15,498 distinct commits.

| Cohort | Slots | Fetched | Pairs | Mechanical exclusions | Review cap | Source exclusions | Already represented | Eligible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 140 | 140 | 4,347 | 4,184 | 43 | 85 | 22 | 13 |
| Enriched | 200 | 199 | 5,873 | 5,654 | 73 | 126 | 7 | 13 |
| Total | 340 | 339 | 10,220 | 9,838 | 116 | 211 | 29 | 26 |

The mechanical exclusions comprise 5,640 without a module change, 1,301
other edit shapes, 891 multiple-module edits, 857 missing licenses, 841
layout issues, 229 over the mechanical review size, 37 parse errors, 20
ambiguous cases, 12 resource limits and 10 with too few unchanged
definitions. Of the 382 leads, 116 exceeded the separate 18-definition
limit on at least one side and 29 followed a selection in that project.
Source inspection of the other 237 leads yielded 26 eligible projects.
**Each cohort exhausted its frame one project below its target of 14.**
The additional metadata strategy applies to the repository frame, which
was full before source inspection. There was no further expansion.

## Identity and source provenance

Earlier metadata exclusions covered 43,127 distinct name, basename, ID
and tip keys in 670 locally available prior search files, including Safe
Runner probes. The file digests, inventory digest and 954 intersecting
keys remain in the metadata receipt. This supports replay of the
selection on the returned pins. The earlier private search files and
live API responses cannot be reconstructed from those digests alone.
The verifier also rebuilds the public frame exclusions, a chained index
of 53,102 earlier commit IDs and an additional legacy receipt index of
30,724 object IDs. The indexes can overlap.

During screening a wider local check covered 604 historical dataset JSON
files, 130,948 hexadecimal object IDs and 1,650 repository names. All 104
selected commit and tree IDs and all selected repository slugs were
absent. The inspected histories had no observed commit overlap with an
earlier project or one another. Homepage and origin checks included the
older chrisjsewell/sphinx-autodoc2 name, the flask-tailwind reference and
the utilkit placeholder. No remaining identity concern was identified.
The 26 ordered pairs of operation ASTs were distinct from one another
and the 96 earlier bilateral operations. Bounded ancestry and syntactic
comparison cannot rule out undisclosed forks, rewrites or unseen history.

Each numbered case retains repository and commit URLs, raw commit
receipts, parents, tree identities, file hashes, full supported Python
snapshots and discovery inventories. Both sides have 268 Python files
(882,975 base and 894,757 head UTF-8 bytes) and 41 configuration texts.
The four additional inputs per side total 9,485 bytes. They supply a
language file for case 001 and three contraction dictionaries for case
129. Their paths, bytes and Git blob IDs are authenticated. The verifier
recomputes the inventories, selected screen, operation ranges, controls,
test ranges and direct definition edits. Replaying rejected pairs
requires access to the corresponding bare stores.

The captured root license distribution is 22 MIT, two BSD-3-Clause and
two Apache-2.0. Preserve the notices in each revision and the case
[attributions](annotations.json). In case 005 the Sphinx configuration
also credits Filip Buric and identifies CC BY-SA 4.0 for documentation.
Case 034 retains the MIT notice crediting T. Ben Thompson. The separate
documentation notice in case 206 follows the project MIT terms.

## Source coverage

| Source condition, including secondary tags | General | Enriched |
| --- | ---: | ---: |
| Package export or parent-child binding | 6 | 8 |
| Explicit plugin delivery | 0 | 4 |
| Generated tests in a nested runner | 0 | 3 |
| Decorator or wrapped callable | 2 | 2 |
| Returned callable | 0 | 3 |
| Captured receiver | 1 | 2 |
| Argument rejection or validation | 2 | 3 |
| Value guard | 3 | 9 |
| Common setup or initialization | 6 | 5 |
| Shared edited module with multiple entry points | 7 | 6 |

Enriched primary allocations were four plugin, four export, two decorator,
one returned callable, one closure and one rejection. Nested execution,
guards, initialization and shared modules appear only as secondary tags
there. Tags overlap. In particular a shared import only identifies a
source condition relevant to fallback analysis. It cannot establish that
any analyzer used, needed or correctly narrowed a fallback. Small counts,
specific activation assumptions and selection for a bilateral reach and
bypass limit transfer. No conclusion about a finer mechanism follows from
its broad tag alone.

## Draft judgments and disagreement

The [blind manifest](blind.json) binds the 26 snapshots and operation
ranges to the protocol and frame. The reviewer who screened the projects
kept the selection reasons and first draft private. The other reviewer
had a separate context and the source-only pack. Each draft was sealed
with its own digest before either reviewer saw the other draft. They
share a model family, assumptions and task framing. This limits the
independence of their errors.

| Draft | Cohort | Head definitions | Direct edits | Affected | Unaffected | Uncertain | Unclassified |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | General | 151 | 4 | 78 | 62 | 11 | 0 |
| A | Enriched | 155 | 9 | 63 | 88 | 4 | 0 |
| A | Both | 306 | 13 | 141 | 150 | 15 | 0 |
| B | Both | 306 | 13 | 146 | 156 | 4 | 0 |
| Reconciled | Both | 306 | 13 | 146 | 147 | 13 | 0 |

All 300 base definitions and 306 head definitions remain in their
discovery inventories. Every head definition has a judgment, rationale,
head range and base range where present. Direct edits count as affected.
Each case has distinct unchanged reaching and bypass controls with
bilateral operation evidence. [Supporting ranges](context.json) give
imports, setup, fixtures, guards and calls in base and head order.
Coordinates are one-based and inclusive.

[Draft A](annotations.json) remains the primary assessment.
[Draft B](second.json) agreed on 290 of 306 definitions and all 52
controls. The [reconciliation](adjudication.json) binds both original
digests, records every pre-adjudication difference and preserves separate
source-based decisions by reviewer A. The 16 disputes span five projects.

- 005 has conditional generated input and a concrete disjoint-range
  shortcut through the Cartesian estimator.
- 034 has eight tests importing native examples outside the Python
  snapshot. Their complete paths remain uncertain.
- 174 assumes installed xdist workers collecting before scheduling.
- 226 skips MPS execution unconditionally even on available hardware.
- 234 has four calls to a changed test helper before a nested run.
  The reconciled labels count those companion edits.

## Offline human review

Run these commands from the repository root using the project environment.
They need no network, candidate predictions or upstream execution.

```sh
python -m scripts.horizon_screen --human-worksheet
python -m scripts.horizon_screen --blind horizon_005
python -m scripts.horizon_screen --read horizon_005
python -m scripts.horizon_screen --review horizon_005
python -m scripts.horizon_screen
```

Save the blank worksheet outside the frozen directory. Review the blind
case first and fill in each stable test ID, classification, rationale and
any assumptions. Record your own identity and review date in a separate
review record bound to the blind digest. Repeat for every case you
review. The readable view shows numbered supporting lines and both draft
rationales. The JSON review view also carries full snapshots and receipts.
The final command verifies the inventory and reports the source counts.
Use `--mirrors PATH` only with previously acquired private bare stores
named `p001.git` through `p340.git` for an additional mechanical replay.
Keep human decisions separate from the frozen drafts and mark any
unreviewed cases pending.

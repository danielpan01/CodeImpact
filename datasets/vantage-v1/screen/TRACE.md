# Vantage v1 prospective selection ledger

The [source protocol](PROTOCOL.md) preceded every query. The [frame](frame.json) was locked
before any Git object was fetched. Neither source reviewer saw a recommendation, a rank or a
score. This file and the ledgers describe tests and sources, so the implementation context may
open them only after the prediction freeze.

## Reconstruct the frame

The [topic lists](../../prism-v1/screen/queries.json) gave 227 searches per step. Two of the
seven steps filled every allocation. The [metadata receipts](metadata.json) keep all 454 queries.
Five of them failed once and returned on the next attempt.

| Stage | Hits |
| --- | ---: |
| Returned, repeats included | 15,277 |
| Too little history | 8,374 |
| Test layout | 4,802 |
| Size | 49 |
| Invalid record | 5 |
| Known from an earlier study | 856 |
| Repeated in a theme or between themes | 296 |
| Allocation already full | 375 |
| Slots in the frame | 520 |

The frame holds 260 general and 260 enriched projects. The enriched order interleaves 70 runner,
90 callable and 100 guard pins. The [capture module](../../../scripts/vantage_capture.py) rebuilds
this order offline.

The exclusions cover every frame, metadata pin and observed history of the earlier studies. They
also cover the first captures, which the inherited history index does not read. That was decided
before the first query. Two observed pins are excluded for this reason alone, and one slot differs.

The private filename inventory of Horizon is not available here. The protocol names the published
intersections as its substitute. They add nothing beyond pins that are already published, so the
gap stays as it was. The inventory had matched 125 of 765 unique pins for Horizon, 173 of 1,783
for Prism and 10 of 1,096 for Meridian. A project known only to that file could be in this panel.
Unseen remotes, detached forks and history past the cutoffs cannot be ruled out either.

## Source acquisition

All 520 pinned tips arrived in one attempt each. No observed history overlaps an earlier study or
an earlier slot, among 22,740 revisions of which 16,993 are first parents. The mechanical screen
stopped 269 times at a root, 198 times at 40 pairs and 53 times at four leads. The ledgers for the
[general](search-general.json) and [enriched](search-enriched.json) half keep each pair, each
reason and each stop.

| Stage | General | Enriched | Total |
| --- | ---: | ---: | ---: |
| Projects | 260 | 260 | 520 |
| First-parent pairs | 7,982 | 7,630 | 15,612 |
| Mechanical exclusions | 7,746 | 7,368 | 15,114 |
| Mechanical leads | 236 | 262 | 498 |
| Over 18 definitions before the stop | 42 | 47 | 89 |
| Competing module owners before the stop | 0 | 4 | 4 |
| Excluded after reading | 62 | 41 | 103 |
| Project taken or half full | 120 | 158 | 278 |
| Admitted projects | 12 | 12 | 24 |

The mechanical exclusions are 9,296 pairs without a module edit, 1,699 with another edit, 1,599
without a license, 1,101 with an unsuitable layout, 927 with several edited modules, 329 outside
the review size, 136 with a parse error, 20 ambiguous ones and seven with too few unchanged tests.
The [layout record](layout.json) keeps the paths of all 319 leads within the size limit. Seven of
them have two files that compete for one module name. None is admitted.

| Reason after reading | General | Enriched |
| --- | ---: | ---: |
| No unchanged test reaches the operation | 24 | 22 |
| Live service, credentials or guessed state | 15 | 0 |
| The operation exists on one side only | 8 | 2 |
| Every unchanged test reaches it | 3 | 10 |
| Only prose differs | 5 | 3 |
| Reach runs through uncaptured commands | 4 | 0 |
| Incomplete or incompatible attribution | 3 | 3 |
| Related to a project of an earlier study | 0 | 1 |

## Rules for admission

The general half was read by one reviewer. Three further readers took turns through the enriched
leads. The first reviewer resolved the order, read every admitted lead completely and overruled
two readings. Both became exclusions, one for attribution and one for a related project. A lead
that stayed unsure would have been excluded with that reason. None before the stop did.

* The operation is the smallest complete statement or expression that exists on both sides and
  differs. An inserted statement counts through the compound statement around it. An insertion that
  stands alone in the function body has no counterpart and is excluded.
* A changed expression in a branch that does not run is not reached.
* A route may pass a package that the project declares or a test imports, as far as its documented
  behavior delivers the call.
* A captured setup, requirement or CI file declares the environment. A literal relative path in a
  test fixes the working directory. An undeclared variable or setting is guessed state.
* One synchronous child process that runs captured code with a literal argument list is allowed, as
  in earlier panels. A chain of shell commands is not. One enriched project (slot 290) reaches its
  operation only through such a child process.
* An edit outside the nominated module is allowed in tests, version files and helpers. The witness
  that bypasses the operation has to avoid every one of them.
* Waiting for a timer inside the test's own task is ordinary scheduling. Reach has to hold in every
  order of threads.

No edited production module of the 24 cases has a changed statement that runs at import. Two
general cases change a version text in the package file, which no test reads.

## Attribution and identity

All 24 projects are MIT and keep the complete notice in both revisions. One general project with
three leads was rejected only because its notice still held placeholders. One enriched project was
rejected because a whole module was adapted from another work without naming it. Two admitted
general cases contain smaller borrowed parts. In slot 109 a comment names the library that a short
snippet comes from. In slot 150 one file was copied from another project of the same owner. Both
stay in the panel, because the origin is stated or the owner is the same.

A check of names, commits and root trees against 951 older dataset files found no match of a name
or a commit. Five root trees match, and all of them are empty or hold a single entry.

## Rules for labels

* A definition is judged by a run of its own body with its fixtures. A marker that deselects or
  skips it elsewhere does not change its path. Tests that need a platform are judged on the one
  that the project declares.
* A compound statement counts as changed only through the part that differs. A run reaches an added
  or removed branch, handler or statement when it arrives where that part is or would be evaluated.
* A loop that visits nothing does not reach a check that was inserted into its body.
* An inserted statement that runs in the head revision is reached.
* The confidence is medium when a label rests on one of these rules, on a platform or on the usual
  order of a timer.

Each judgment names the head lines that decide it. The [context file](context.json) adds supporting
ranges for both revisions, the setup and what stays open.

## Source review before the first prediction

The [blind manifest](blind.json) pins the protocol, the frame, the 24 captures and the nominated
operations. Reviewer A selected the sample and wrote the [primary draft](annotations.json).
Reviewer B is a separate agent context. It worked from a folder with the same sources, spans and
edit flags, without ledgers, reasons or labels, and wrote the [second draft](second.json).
Reviewer A froze its judgments for all 24 cases before it opened the second draft.

Both drafts judge the same 274 head definitions, of which 24 are edited. They agree on 268
(97.8%, Cohen's kappa 0.956). On the 250 unchanged definitions they agree on 244 (97.6%, kappa
0.950). Neither draft uses `uncertain`.

| Primary draft | Second draft | All | Unchanged |
| --- | --- | ---: | ---: |
| affected | affected | 120 | 96 |
| unaffected | unaffected | 148 | 148 |
| unaffected | affected | 6 | 6 |

The six differences lie in slots 022 and 272 and have one cause. Both readers describe the same
path. The second draft counts a run of the nominated statement as reach, even when the run does not
evaluate what differs inside it. Five runs pass a `try` statement that lost one handler, and they
raise nothing. One run passes a loop that gained a check, and it visits nothing.

The [reconciliation](adjudication.json) settles all six as unaffected, because a compound
statement counts only through the part that differs. Both drafts already follow this rule in slot
377, where the edited block sits in a loop over an empty argument list. Horizon case 226 also
treats a call that returns normally as a bypass of an edited exception classifier. Nothing stays
open, so the reconciled labels are equal to the primary ones. Reviewer A wrote the reconciliation
and is not a neutral judge of its own draft. The second draft keeps the other reading for the
sensitivity result.

## Departures and open points

* The search and the acquisition were complete before a pause of the reviewing agent from 14:45 to
  14:50 on 29 December 2026. No query and no fetch was repeated.
* The general half went to the second reviewer while the enriched half was still being read. Its
  captures and operation spans are identical in the sealed pack.
* A replay of ten sampled slots on the private stores gave the same mechanical ledger. The replay of
  all 520 slots was still running when this pack was sealed, so its result is not part of it.
* Human review is pending. Both drafts and the reconciliation are static judgments by agents.

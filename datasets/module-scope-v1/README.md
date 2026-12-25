# Module scope v1

**Keep this candidate offline.** It removes 16 draft false positives
from the 11 historical changes, with no new misses. On the five
previously unused changes, all five requested arms make identical
selections. The first resource trial passes. The predeclared fresh
affected-count requirement fails. The historical cases guided development
and the judgments remain source-based drafts.

[Inspect a test](GUIDE.md) · [Historical path index](PATHS.md) ·
[Every removal](REMOVALS.md) ·
[All populations and budgets](METRICS.md) · [Fresh misses](FRESH.md) ·
[Cost](PERFORMANCE.md) · [Command log](COMMANDS.md)

## What changed

The [development review](DEVELOPMENT.md) separates the edit from the
chosen explanation, including the other routes in each source tree.
Starting from the exact [HTTP order](../http-dispatch-v1/first-result.json),
the [body proof](PROOF.md) can establish that a caller never selects the
edited closure. The [registration proof](COMPANION.md) checks that a
literal row change affects a different test, then checks production
execution separately. Both require bounded source proofs and every
reachable graph edge in both revisions. Missing information retains
the fallback. Precise calls, fixtures and direct edits cannot be removed.

| Historical regression arm | Unchanged precision | Unchanged recall | Whole-head precision | Whole-head recall | Draft FP |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shipped | 161/319 | 161/161 | 166/324 | 166/166 | 158 |
| HTTP combined | 161/319 | 161/161 | 166/324 | 166/166 | 158 |
| Body only | 161/316 | 161/161 | 166/321 | 166/166 | 155 |
| Companion only | 161/306 | 161/161 | 166/311 | 166/166 | 145 |
| Combined | 161/303 | 161/161 | 166/308 | 166/166 | 142 |

All five uncertain selections remain in each pool. There are no
unclassified picks on this population. Each numerator counts selected
draft-affected definitions. Uncertain and unclassified definitions use
slots and stay outside both classified ratios. Samples repeat projects,
and the units are source definitions, including a single ID for a
parametrized function or inherited test.

Two real changes win on uncapped precision against **both** baselines
in **both** pools, preserving the actual affected IDs.

* **Cachetools** goes from 10/22 to 10/19 in both pools. The three
  tests pass no cache, a zero-capacity cache without a lock, or a
  normal mapping without a lock. Nine draft negatives remain, including
  a typed key and eight cases with method decorators applied in class
  bodies. The zero-capacity **locked** sibling can reach the changed
  write and stays selected.
* **Backoff** goes from 30/48 to 30/35 unchanged and from 32/50 to
  32/37 whole head. Six sync and seven async predicate callers bypass
  the exception factories. Five negatives remain because of local
  classes, unverified patches or the event-loop fixture.

The two additional exclusions are authored controls. The first real
removal ranks 19 in Cachetools and 21 in Backoff among unchanged tests.
At K = 1, 3, 5 and 10 these slices change no real pick relative to
HTTP. There is no new fixed-budget affected gain anywhere. Earlier
ranking differences against shipped remain visible. Across both pools
they displace 8, 22, 30 and 37 affected **pick occurrences** at those
four cutoffs, respectively, with no drop in affected counts. These
overlapping occurrences are neither distinct tests nor uncapped losses.

All 392 cases together have 1,771 incoming HTTP recommendations. The
overlay retains 1,751 unchanged, repairs two witnesses and removes
18 conservative fallbacks. No affected, uncertain or unclassified ID
disappears at any cutoff relative to HTTP. Against every frozen reference
there is no protected uncapped loss and no affected-count regression at
any measured point. Existing precise exclusions made by earlier arms
are [reported separately](REMOVALS.md#prior-exclusions).

## Why the other cases remain

The historical 135 production-module negatives fall to 132, and 23
companion negatives fall to ten. Conservative reasons include changes to
runtime imports and typing bindings, eager package or class setup,
unresolved drivers, fixture shadowing, and file or graph limits. In
Riprova the version flag is new, and autouse setup precedes every test.
The source review documents the specific blocker for each family.

The six former HTTP holdouts retain all 130 draft false positives,
including 129 module endpoints. Scrape.do changes class initialization
and a constructor signature. Politeclient changes eager imports,
post-initialization checks and file inventory. Its one precise negative
also survives. The unchanged pool remains at 243/373 classified precision,
243/243 recall and 18 uncertain picks. A module endpoint alone never
justifies exclusion.

## Humanize witness repair

In both `humanize_private` and the derived `init_companions` observation,
the shipped witness for `tests/test_time.py::test_date_and_delta` had
one call, score 83 and rank 1. The HTTP witness extended the call to
the enclosing module, score 40 at ranks 16 and 12 respectively. Both
observations remain in their original receipts. The repaired path reuses
the bilateral call at test lines 70 and 73 to
`src/humanize/time.py::_date_and_delta` at 65–87 → 67–87. The annotation
is postponed. Reaching this definition does not imply a changed result.

The combined arm restores score 83 and resolved evidence, holding HTTP
review positions fixed. The stored `repair_diagnostic.resorted` would
move the test to second in both cases. At K = 10, that would displace
`tests/test_number.py::test_intcomma` and reduce affected picks from
three to two on the original, in both pools. The projection stays at four.
The isolated arms keep HTTP evidence. No ranking change ships.

## First fresh result

The [source-only protocol](screen/PROTOCOL.md) fixed 14 repository tips
and a bounded first-parent search. Of 495 pairs, 22 leads and 11 manual
source inspections, three body cases with unaffected controls and two
eager setup cases qualified. The [ledger](screen/search.json) preserves
failures and skipped leads. Both complete supported Python trees,
commit and tree receipts, source hashes and licenses are in the
[case records](screen/TRACE.md). The [99 draft labels](screen/annotations.json)
include 27 affected, 68 unaffected, four uncertain and zero unclassified.
Two affected definitions are direct edits. No analyzed project was
checked out, installed, imported or executed.

| Change | Edit | Affected picks / eligible unchanged | FP | First limiting fact |
| --- | --- | ---: | ---: | --- |
| Persian | Converter bodies | 0/5 | 0 | Wildcard package binding loses the converter call |
| Case Converter | Logger setup | 9/9 | 0 | Import configures the logger |
| Colorlog | Formatter methods | 1/1 | 13 | Fixture setup and companion registrations remain |
| Currency Symbols | Registry | 7/7 | 0 | Import and parameter registration read the changed registry |
| Filetype | Image matcher | 0/3 | 0 | Wildcard export and runtime matcher loop |

All arms tie at **17/30 precision and 17/25 recall** unchanged, and
**19/32 precision and 19/27 recall** whole head. The four uncertain
definitions remain unselected. All eight misses predate the candidate.
The two initialization controls retain 16/16 affected picks. None of
the three body controls produces a new exclusion. Unchanged K = 1, 3,
5 and 10 saturate in 3, 2, 2 and 0 cases. Whole head saturates in 3,
3, 2 and 0. See [exact IDs and graph gaps](FRESH.md).

## Integrity and decision

The starting main revision was `349c2e7e1c8756c44fe0d5026544d511b19c37f3`.
The [source plan](screen/frame.json) and [screen seal](screen/freeze.json)
are separate from the [candidate freeze](freeze.json) and
[decision rules](RELEASE.md). The first fresh result was saved separately
before assembly. Its SHA-256 is
`2f1657e655d1b38bc6265f7603ec4d2cda64ee8266397207fa56b0b0a020c48a`.
The [full result](first-result.json) is
`3396021037e5614d68ffb2af9bac4d699a8b9f095c12f5c6d8f69a37fe830e82`.
Replay compares exact bytes with both records. No threshold, candidate,
draft label or exclusion was changed using the fresh observations.

[Adversarial checks](SAFETY.md) after measurement found failure modes
outside the recorded pairs. A separate veto layer rejects those
proposals and is mandatory during replay. It passed all 18 recorded
exclusions. It has no independent transfer result. Timings in the
first receipt apply to the frozen experiment. Do not infer general
safety from this sample. Keep the full suite as the merge gate.

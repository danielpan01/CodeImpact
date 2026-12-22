# Retry decorator setup and later decisions

**Keep the proof offline.** The original Backoff change gains six
specific witnesses. Both max-tries tests enter the top ten. All ten
slots were already affected, and the number stays ten. On the fresh
change the three engines give identical reports. There is no new
affected selection or fixed-budget coverage gain against either
reference. All preservation and resource checks pass.

[Source trace](TRACE.md) · [Picks and displacements](PICKS.md) ·
[Per-case precision and recall](BUDGETS.md) · [First result](first-result.json) ·
[Protocol](PROTOCOL.md) · [Search](search.json) · [Drafts](labels.json) ·
[Raw trials](resources.json)

## Measured outcome

Started from merged main `6cf3101ce24371d3db205c5ac59f1accdc8da7a2`.
Before edits, the returned wrapper, public formatter and initialization
gates reproduced their original bytes. Shipped means the starting
application. Previous means the [returned wrapper candidate](../returned-wrappers-v1/README.md).
The new replay covers its 192 cases, 25 authored pairs and one previously
unmeasured change. Earlier labels and receipts remain intact.

| Full change | Shipped | Previous | Retry proof |
| --- | ---: | ---: | ---: |
| Give-up sync max-tries rank | 14 | 14 | 7 |
| Give-up async max-tries rank | 36 | 36 | 8 |
| Give-up affected at 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 |
| Give-up uncapped precision · recall | 32/50 · 32/32 | 32/50 · 32/32 | 32/50 · 32/32 |
| Cachetools affected at 1 / 3 / 5 / 10 | 1 / 3 / 5 / 8 | 1 / 3 / 5 / 9 | 1 / 3 / 5 / 9 |
| Humanize affected at 1 / 3 / 5 / 10 | 0 / 0 / 1 / 2 | 1 / 2 / 2 / 3 | 1 / 2 / 2 / 3 |
| Fresh limits affected at 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 |
| Fresh limits uncapped precision · recall | 50/59 · 50/50 | 50/59 · 50/50 | 50/59 · 50/50 |

The unchanged give-up pool excludes the two directly edited tests.
The two max-tries callers move from 12 and 34 to 5 and 6 in that
pool. Uncapped precision remains 30/48 and recall 30/30. At each
budget both populations exchange affected tests only. No affected
slot count falls on any case against either reference.

Compared with previous, **12** existing witnesses change and one
selection is added. Six replacements are on the give-up change, with
two later decisions and four setup dependencies. The other six belong
to authored clients. An authored test that only decorates a function
gains a recommendation at its factory application. That is the only
new affected selection. It cannot establish transfer. The independent
companion call and changed-test controls keep their own evidence.

Relative to shipped, twelve earlier removals are inherited from
guarded typing and initialization. No affected or uncertain selection
is lost. Across all cases the references each select 228 affected
and 280 uncertain case/test pairs. The candidate selects 229 and
280. The cases overlap and include derived views. Cachetools and
Humanize match the previous complete reports, retaining all ten
and twelve positives respectively. Termcolor keeps four positives
and five uncertain tests.

## Scope of the proof

* The [candidate](../../scripts/retry_wrappers.py) calls the previous
  experiment once. It exits on deletions, different file sets, more
  than 20 files or 120,000 characters per side, multiple candidate
  roots, or more than 80 eligible test IDs. It looks for a changed
  retry factory or nested retry function. Existing resolved calls
  and direct test edits take precedence.
* [Bindings](../../scripts/retry_bindings.py) check a single top-level
  package, explicit imports, the selected synchronous and coroutine
  builders, generator and helper provenance, initialization, passive
  client declarations and allowed pytest markers. Package and client
  names can vary. The [contracts](../../scripts/retry_contracts.py)
  deliberately constrain the internal module names, argument layout,
  handlers, method of dispatch, wait functions and retry loop to a
  small Backoff family. Changes to the package name and line numbers
  are covered. Arbitrary retry libraries remain outside this proof.
  Neither labels nor snapshot identities determine eligibility.
* The [bounded interpreter](../../scripts/retry_steps.py) follows one
  local decorated target with a literal threshold and fresh failure
  log, or a checked constant-interval always-raising target. A literal
  limit must be between one and eight. Without a limit the interpreter
  still requires termination within eight attempts. On failure it
  checks the retry limit before consuming another wait value. A
  successful return exits immediately. An unconsumed coroutine, unknown
  threshold, time limit, dynamic handler, wrapper replacement, opaque
  decorator, unsupported jitter or missing revision evidence keeps
  the prior report for that test. The proof assumes ordinary Python,
  standard library and pytest behavior, enabled assertions and no
  interference by external hooks, logging failures or cancellation.
* Resolve each side independently. Compare the route, inputs and
  attempt sequence. Verify the package and sibling import hops,
  existing call to the local definition when invoked, and helper
  sites. A later decision requires a reached change between an
  unconditional raise and a flag-dependent raise or return. Record
  the complete decision span and the statements actually taken.
  Fall back to setup proof only when the builder forwarding itself
  changes and the application is established. The decision-only
  control that succeeds early gets no precision upgrade.
* The extra call edge points from the test to the indexed wrapper
  at the actual invocation, or to the public factory at the decorator
  expression for setup. Keep existing edges, including independent
  module paths. Only the matching unresolved factory warnings leave.
  Reuse the normal edge IDs, graph direction, one-hop score of 80
  plus distinct incoming sources capped at ten, and stable tie order.
  The [replay](../../scripts/evaluate_retry_wrappers.py) rebuilds the
  revision indexes outside the measured path, validates all witnesses
  and checks the new edge sites, scores, impact and preserved graph.
  The public schema is unchanged.

## Search and release

The protocol used the twelve unreviewed leads from the preceding
six-project, 859-pair search, excluding the four prior reviews. The
[candidate freeze](freeze.json) preceded review. The first three
leads change configuration calls, builder signatures or annotations
without changing an operation on a later retry. The fourth, the
[limit assignment change](backoff_limits.json), qualified. Eight
were left unreviewed. The [validation freeze](validation-freeze.json)
pins both snapshots, Git objects and [MIT receipt](backoff.LICENSE),
search decisions, 59 source-based labels and resource trials before
ranking. All inputs were read as data. Independent review is pending.

The fresh change is from the same project and contains related tests.
It changes synchronous wrapper state and both decorator setups.
The async wrapper bypasses the synchronous writes. The original
raise-on-give-up change is absent. All three stable report digests are
`49967d1889ff84406cd758bf947473c4a4657691e9b059d9ee47983478084a73`.
The baseline already selects every draft positive and fills every
measured slot with positives. The declared release criterion has no
room to improve here. The result is preserved without replacing the
holdout or tuning the proof.

## Cost

| Input | Shipped median | Previous median | Candidate median | Over shipped / previous | Peak RSS bytes, shipped / previous / candidate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Backoff, 14 files | 479.788 ms | 466.094 ms | 492.763 ms | +2.704% / +5.722% | 76,873,728 / 72,679,424 / 73,416,704 |
| Cachetools, 23 files | 322.303 ms | 353.858 ms | 354.118 ms | +9.871% / +0.073% | 68,222,976 / 69,500,928 / 70,385,664 |
| Traitlets, 34 files | 1,590.376 ms | 1,500.115 ms | 1,563.611 ms | −1.683% / +4.233% | 143,802,368 / 141,131,776 / 145,440,768 |

Six fresh processes per arm in all orders followed discarded warm-ups
on macOS arm64, Python 3.12.0 and seed 11. Timing covers analysis.
Validation and hashing take place outside the interval. RSS is the
process maximum sampled after analysis. Caps over shipped / previous
were 25% / 25% on Backoff, 30% / 10% on Cachetools and 10% / 10%
on Traitlets, with at most 12 MiB additional peak RSS in each
comparison. Small timing differences can reflect local variability.

## Offline replay

```sh
make evaluate-retry-wrappers
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_retry_wrappers --reverse
.venv/bin/python -m scripts.retry_validation
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_retry_wrappers
```

Normal replay uses local data. It verifies the 7,682,920-byte first
result with SHA-256
`3784cbb648d100ea1c3ab603fdc66eae26b736965688a36483811038f352c39f`
and writes `reports/retry-wrappers-v1.json`. The optional validation
argument `--mirrors DIR [DIR ...]` repeats the original source screen
against the pinned bare histories and checks the review order. The
benchmark prints new local measurements without replacing the receipt.

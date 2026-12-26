# Lifecycle flow v1 · engineering report

**Decision — keep the candidate offline.** New dependency proofs helped on
the development set. The frozen challenger made no incremental gains on
28 new projects. There is no evidence for integrating it into production.
Two [post-freeze challenges](SAFETY.md) also reproduced unsafe assumptions
about cross-class private fields and autouse fixture order.
A separate, read-only comparison workspace makes the data and the limits
of the experiment inspectable.

[Results](RESULTS.md) · [Exact IDs](CHANGES.md) · [First prospective observation](FRESH.md) · [Unseen errors](FRESH_ERRORS.md) · [Runtime](PERFORMANCE.md) · [Commands](COMMANDS.md) · [Validation](../../docs/VALIDATION.md)

## What changed

The baseline was merged PR #176 at `4dc7b45b66a23b34038825b17d8e2267433e8625`.
It correctly identified most historical dependencies. Its first prospective
panel nevertheless missed 58 unchanged affected tests and selected 106
draft false positives. This effort separated three questions.

- **What gets bound?** Resolve source imports, fixture providers, constructor
  results and method ownership. Maintain distinct receiver and closure identities.
- **What actually gets called?** Trace setup, captured values, ordinary calls
  and a separately authenticated nested pytest scenario. Keep registration
  distinct from delivery and an unconsumed callable distinct from a call.
- **Which operation does the input reach?** Verify the edited branch, loop or
  allocation and any earlier exit. Withhold a fallback only with an independent
  proof of non-reach across the supported alternatives in both revisions.

The [implementation plan](PLAN.md), [triage](DECISIONS.md),
[proof boundaries](CONTRACTS.md), [architecture](../../docs/ARCHITECTURE.md#lifecycle-analysis-and-review)
and [adversarial findings](EVIDENCE.md) describe the design. The experimental
scripts form a separate overlay. The production Python package, API, public
report schemas, default ranking and historical analysis implementations
remain untouched.

## Results at a glance

These are **uncapped unchanged tests**. Each draft label means a source
judgment about affectedness. None is a runtime failure observation.
The 426 development cases include authored controls and related projections.
The new 28 are distinct prospective changes. Do not pool them to claim transfer.

| Panel | Engine | TP | FP | FN | Selected uncertain |
| --- | --- | ---: | ---: | ---: | ---: |
| Development, 426 | Shipped | 879 | 741 | 122 | 382 |
| Development, 426 | Receivers | 941 | 679 | 60 | 382 |
| Development, 426 | Semantic | 943 | 568 | 58 | 382 |
| Development, 426 | Source only | 952 | 549 | 49 | 382 |
| Development, 426 | Combined | 992 | 549 | 9 | 382 |
| Earlier 18 | Semantic | 91 | 106 | 58 | 6 |
| Earlier 18 | Source only | 102 | 45 | 47 | 6 |
| Earlier 18 | Combined | 140 | 45 | 9 | 6 |
| Earlier 17 excluding plugin | Semantic | 89 | 106 | 20 | 6 |
| Earlier 17 excluding plugin | Combined | 100 | 45 | 9 | 6 |
| New 28 | Each primary engine | 99 | 72 | 27 | 14 |

Source-only drops the **two inherited HTTP prerequisites** as well as the
38 new controller additions. This explains why the full development
difference between source-only and combined is 40. Use the driver-only
arm relative to the safety-adjusted baseline, or compare combined
with `without_driver` to isolate the 38. The primary comparison keeps inherited protections.

### Development gains

| Development group | Affected recovered | Draft FP withheld | What the evidence establishes |
| --- | ---: | ---: | --- |
| [Matcher](DECISIONS.md) | 4 | 31 | A setup alias receives the sentinel at a supported position. Other closed calls cannot supply its identity. |
| [Merchant](EVIDENCE.md) | 4 | 0 | The fixture triggers explicit superclass delegation and nested construction. Three additional retained callers gain stronger evidence. |
| [Inherited assertion](EVIDENCE.md) | 1 | 0 | Failed integer conversion enters the handler before attribute lookup. |
| [System file validator](CRON.md) | 2 | 0 | Both recorded rows reach the edited user check before minute validation. |
| [Nested pytest](driver/README.md) | 38 conditional | 0 | Twenty-five returned-function consumers, five setup consumers and eight direct requests reach controller construction only under the documented scenario. |
| [Wrapper operations](MEMBERSHIP.md) | 0 | 13 | Hashing the underlying node, scalar use and early rejection need not compare wrappers. |
| [Declared fields](FIELDS.md) | 0 | 17 | Generic allocation lacks the specific annotated bytes field. |

The 61 removals were spread across three development projects. The 49
recoveries included 38 from **one** plugin. Eleven came from four other
projects. Neither pattern was replicated over the parent on the new panel.
The stricter header check also [restored 42 draft false positives](EVIDENCE.md#restored-fallbacks)
from the earlier 408. The net development reduction is **19** (568 → 549).
A project with many tests can dominate micro totals. Use the
[project macro and omission tables](RESULTS.md) alongside aggregate counts.

### What remains open

- The nine previous omissions are four schema-generation callers,
  four asynchronous query callers and one terminal-interaction case.
  The source cannot certify filesystem and generator prerequisites,
  database setup or prompt delivery. The [diagnostic traces](DECISIONS.md)
  stop at those boundaries. They never turn an unknown into a bypass.
- The disputed tuple adapter remains recommended with its original
  unaffected judgment. Its dynamic enumeration can call other tests.
  Changing that one judgment is reported only as a sensitivity calculation.
- Keep six uncertain CLI picks in the bookmarks project, the 52 shared
  parser controls in Valideer and 13 logging controls in Colorlog.
  Registration, initialization, fixture state or external command paths
  remain open. The earlier subtitle writer remains diagnostic.
- The [new error audit](FRESH_ERRORS.md) separates runner configuration
  barriers, inherited serializer fields, literal callbacks, text fixtures,
  content dependencies and the stored-method example. The fresh gate
  failed even though some mechanism labels resembled the development set.

### Performance and release

Two of the 36 reference comparisons failed their timing limit. Relative
to shipped, median overhead reached 25.151% on python-aioretry (25% allowed)
and 20.303% on Riprova (20% allowed). Traitlets passed every comparison.
Additional peak memory stayed within 3.313 MiB of every reference, under
the 12 MiB limit. The [first trial](PERFORMANCE.md) includes the noise and
host timing limitations. The release decision remains negative on both
empirical transfer and resources. The [checks](CHECKS.md) and [sealed hashes](pins.json)
support replay without changing the product.

## How the decision was made

Compare all twelve historical references, including the full semantic
engine. Replay 44 orders covering isolated certificates, feature omissions,
the separate scenario and competing rankings. A single path can use
more than one feature. These are projections of verified dependencies,
not independent causal estimates. The challenger preserves the previous
relative order and appends recovered tests by stable ID. Competing
rankings displaced affected tests at small cutoffs. Their negative results
remain in [the decision ledger](CHANGES.md).

Use both head populations and budgets 1, 3, 5, 10 and uncapped. Count
unknown selections against the review budget. Omit them from classified
ratios. Require no affected-count loss in any protected cell and no
loss of affected, uncertain or unclassified uncapped picks. Verify every
original exclusion, new bilateral proof and retained precise path.
The [release policy](RELEASE.md) separately requires a strict fresh
affected-count improvement over **every** reference at the same comparison
point. A precision change, an improved explanation or a development gain
cannot meet that condition.

## Inspect the evidence locally

```sh
make compare-lifecycle-flow CASE=sem_head
make explain-lifecycle-flow CASE=sem_head TEST=tests/test_iterable.py::IterableTests.test_match_iterable_HEAD
make export-lifecycle-comparison CASE=sem_head OUTPUT=matcher.json
make export-lifecycle-comparison CASE=sem_collection REFERENCE=source OUTPUT=controller.json
make dev
```

Open [the comparison workspace](http://127.0.0.1:5173/?compare).
Choose the authored example or import an unused export. Compare a recovered
caller with a bypass and a retained fallback. Switch revisions and budget.
The [five-minute walkthrough](../../docs/WALKTHROUGH.md) shows the local demo,
real UI captures and the differences between illustrative and measured
evidence. Exported metadata can be checked for internal consistency.
Authenticating the study requires replay from the pinned source and code.

![Review a lifecycle proof in the authored demo](../../docs/images/lifecycle-flow/lifecycle.png)

## Verification

All eight replays with the two seeds, both snapshot orders and both
preparation modes matched the [stable hashes](CHECKS.md#materialized-hashes).
The review check passed 14,708 Python exports through the TypeScript
reader. The [local test record](../../docs/VALIDATION.md) covers the
6,749 passing Python tests, Linux-only limit check, browser profiles,
26 visual matches and 88 accessibility scans. Independent manual
accessibility review is still needed. A reproducible selection can
still be wrong. See the [two safety blockers](SAFETY.md) before using
the analysis outside the study.

## Review record and next step

Agent reviews covered proof safety, evaluation integrity and the local
reader. They do not constitute independent human label review.
All 454 cases now inform development. Preserve these receipts. Prioritize
safe handling of runner options across multiple projects, then verify
inherited field policies, bound-method registries and data-specific
bypasses. Test the next implementation against newly frozen projects.
See the [roadmap](../../docs/BUILD_PLAN.md#next-decisions-after-lifecycle-flow).

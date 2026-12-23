# Async dispatch through a retrier instance

**Keep the candidate offline.** In Riprova the constructor-only test
moves from rank 1 to 10, the decorated caller from 15 to 8, and the
top ten cover all nine draft positives. The fresh python-aioretry
change yields identical reports in all three arms. The required fresh
selection or coverage gain is absent.

[Revision trace](TRACE.md) · [Picks, exits and changed misses](PICKS.md) ·
[Per-case precision and recall](BUDGETS.md) · [First result](first-result.json) ·
[Search protocol](PROTOCOL.md) · [Ledger](search.json) ·
[Drafts](labels.json) · [Raw measurements](resources.json)

## Results

Started on merged main `2e017a49ad2ea8400378ad9af2d04424a65e0ee0`
and reproduced the [242-case receipt](../retry-cells-v1/first-result.json)
before editing. Shipped is the starting application. Previous is the
[retry-cell candidate](../retry-cells-v1/README.md). The 261-case
successor includes all 242 previous cases, 18 authored controls and
one new project. The source labels are drafts pending independent review.

| Case and population | Shipped affected at 1 / 3 / 5 / 10 | Previous | Candidate | Candidate misses |
| --- | --- | --- | --- | --- |
| Riprova, both | 0 / 2 / 2 / 6 | 0 / 2 / 2 / 6 | 1 / 3 / 5 / 9 | 8 / 6 / 4 / 0 |
| python-aioretry, whole head | 1 / 3 / 5 / 8 | 1 / 3 / 5 / 8 | 1 / 3 / 5 / 8 | 7 / 5 / 3 / 0 |
| python-aioretry, unchanged | 1 / 3 / 4 / 7 | 1 / 3 / 4 / 7 | 1 / 3 / 4 / 7 | 6 / 4 / 3 / 0 |
| Backoff limits, both | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 49 / 47 / 45 / 40 |
| Backoff give-up, whole head | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 31 / 29 / 27 / 22 |
| Cachetools, both | 1 / 3 / 5 / 8 | 1 / 3 / 5 / 9 | 1 / 3 / 5 / 9 | 9 / 7 / 5 / 1 |
| Humanize, both | 0 / 0 / 1 / 2 | 1 / 2 / 2 / 3 | 1 / 2 / 2 / 3 | 11 / 10 / 10 / 9 |

Riprova's nine replacement witnesses change the order. They do not
add any uncapped coverage. All 56 selections survive, including 47
draft false positives. The context helper goes from third to ninth,
so it becomes a miss at 3 and 5. Aggregate affected counts increase
at both budgets. On the fresh pair all twelve tests are selected,
eight affected and four unaffected. The unchanged pool excludes the
only edited test, `test/test_aioretry.py::test_simple`. At five slots,
the unchanged `test_error_usage` bypass still ranks ahead of three
affected callers.

Relative to previous, the only other replacements are
`tests/test_client.py::test_use` in `dispatch-direct` and
`dispatch-marked`. No uncapped IDs are added or removed. Relative
to shipped there are 59 replacements, twelve inherited removals and
one inherited addition. The earlier Backoff, Humanize and Cachetools
reports match previous. Across the overlapping whole-head case/test
pairs, shipped selects 258 affected and 303 uncertain. The predecessor
and successor each select 259 affected and 303 uncertain. Neither
comparison loses any affected or uncertain selection or reduces
affected slot counts on any case, pool or fixed budget.

## Scope

The [experiment](../../scripts/async_dispatch.py) calls the previous
analysis once. It exits early without a unique edited instance method
in the supported layout. It requires matching file sets, no removals,
at most 64 files and 200,000 characters per side and 1–100 unchanged
top-level tests with existing two-revision module fallbacks.
It never changes a separately resolved recommendation.

The [library proof](../../scripts/dispatch_library.py) recognizes a
narrow family with explicit package exports, a bounded wildcard
with a checked export list, known constructors, a constant backoff
reset and an exact version branch around the timeout call. The
[client proof](../../scripts/dispatch_calls.py) follows direct runs,
an explicitly marked partial, a fixture and one context helper.
Package names and local bindings can vary within these forms. It
requires a recognized driver and checks both paths independently.
A version must be supplied explicitly. The offline gate chooses
3.10 and records the 3.9 no-change branch in `bypasses`. Ambiguous
versions, receivers, partials, clocks or control flow provide no
new evidence. The normal library environment, fixture setup and
event loop are assumptions. No inference covers arbitrary aliases,
remote state, arbitrary hooks or scheduling after the timeout call.

The overlay preserves prior edges, identifiers and direction. It
removes unresolved-call diagnostics only for the newly resolved call
sites. The original scoring formula applies to the new caller counts
and path lengths. Index reconstruction and receipt validation occur
outside the timed analysis. No production code or public report
schema changes.

## Search and first measurement

The [predeclared search](PROTOCOL.md) used twelve repository slugs
absent from the starting datasets, corpus, benchmarks, scripts and
docs. Git transport failed DNS resolution. GitHub's Git data API
supplied the branch tips, first-parent links, recursive trees and
ordinary Python blobs. The screen verified each Python blob's size
and Git object ID. A separate reconstruction matched 496 distinct
tree objects, including 236 root trees, and 283 distinct Python
blobs across the histories. No upstream checkout, import, install
or execution was used. There are 266 pair observations and **228 distinct pairs**
because some histories overlap. In particular, `hellysmile/async_retrying`
and `laur89/async-retry-deco` have the same tip. Two single-commit
histories have no pairs.

Of 266 observations, 96 had no changed shared non-test source,
145 had no screened async edit, eight were outside the test-count
range and 17 were leads. The [implementation freeze](freeze.json)
preceded review. Every unchanged caller on the first lead still
resolves a policy through the edited wrapper, so there is no separate
unchanged bypass. The second lead qualifies. The remaining 15 were
left unreviewed under the stop rule. The [pinned pair](aioretry_policy.json)
includes both complete five-file Python snapshots, full tree receipts,
raw commit bytes, source digests, discovery and the [MIT license](aioretry.LICENSE).
Both unsigned commit bodies were reconstructed from Git data and
accepted only on an exact Git object ID match. The [second freeze](validation-freeze.json)
pins sources, ledger, costs and labels before ranking.

The fresh edit changes how a returned retry wrapper handles a policy
result after a failed await. It does not use the instance timeout
shape. All three fresh reports have SHA-256
`03387c128ae45832f36aa0dfbc530db720eefae61bbbd9035e934bda5237730d`.
No fresh result was used for tuning.

## Review after the first result

Two additional [synthetic controls](../../tests/test_dispatch_replay.py)
exposed a missing precondition in the first candidate. A direct client
used a `pytest.raises` block with no `pytest` binding. A decorated
client named `MaxRetriesExceeded` without importing it. In both cases
lookup fails before the driver can run. The original proof incorrectly
accepted both calls. The reviewed proof accepts these blocks only in
the fixture form, where the header establishes every required name.
This deliberately declines some valid contexts outside that form.

The [validator](../../scripts/dispatch_validation.py) pins the reviewed
client separately. It removes the single added check in memory and
verifies the resulting bytes against the original implementation
freeze. Both controls are outside the measured population. The gate
still requires the complete original first result byte for byte.

## Resources

Python 3.12.0 on macOS arm64, seed 11. Each input used one discarded
warm-up per engine then six fresh processes per engine in all orders.
The timer covers analysis. Peak RSS is the highest process high-water
mark across measured trials. The gate verifies recorded trials and
report hashes independently of current machine speed.

| Input | Median ms shipped / previous / candidate | Overhead vs shipped / previous | Time cap | Peak MiB shipped / previous / candidate |
| --- | --- | --- | ---: | --- |
| Riprova | 172.192 / 173.321 / 188.321 | +9.367% / +8.655% | 25% | 62.03 / 61.52 / 63.98 |
| Backoff limits | 230.797 / 252.543 / 251.613 | +9.019% / −0.368% | 20% | 64.42 / 66.38 / 67.09 |
| Traitlets | 1447.455 / 1440.485 / 1447.433 | −0.002% / +0.482% | 10% | 138.61 / 137.70 / 138.69 |

All time budgets and the 12 MiB additional peak cap against each
reference passed. Small negative differences are within run variation.

The [reviewed run](resources-after-review.json) repeated the same
protocol while the full test suite was running. All report digests
matched the first trials and all caps passed again. These separate
measurements leave the first trials and release decision intact.

| Input | Reviewed median ms | Overhead vs shipped / previous | Reviewed peak MiB |
| --- | ---: | --- | ---: |
| Riprova | 198.777 | +4.132% / +5.762% | 64.23 |
| Backoff limits | 268.365 | +11.790% / −0.918% | 71.56 |
| Traitlets | 1456.223 | +0.288% / +0.441% | 138.80 |

## Offline replay

Run `make evaluate-async-dispatch` or
`.venv/bin/python -m scripts.evaluate_async_dispatch --reverse`.
The ignored report is `reports/async-dispatch-v1.json`. The first
result is 8,879,182 bytes with SHA-256
`612e6ad789b579d7af498605e0544239db0fb81bb599c10b13ebc150bed7bb5c`.

Each case records `proof`, `bypasses`, `witnesses`, `evidence_edges`,
`vs_shipped` and `vs_previous`. The two comparisons record full
membership, replacements, ordered picks, exact affected misses,
uncertainty and displacements under `whole_head` and `unchanged`.
Identical rankings share a `both` record.

Optional remeasurement uses
`PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_async_dispatch`.
The optional `.venv/bin/python -m scripts.dispatch_validation --mirrors DIRECTORY`
can repeat the source screen from bare histories named by repository
basename plus `.git`. The local verification used API objects and the
pinned offline ledger.

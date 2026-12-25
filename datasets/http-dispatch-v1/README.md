# HTTP dispatch v1

**Keep the candidate offline.** It recovers 25 of 27 development misses
and removes seven unnecessary recommendations on a second development
change. On six untouched changes, it adds no affected picks over the
four references. It also misses two runtime limits. The local dashboard
can inspect both ordinary recommendations and these experiments without
changing the shipped analyzer.

[Run the comparison](GUIDE.md) · [Decision](DECISION.md) ·
[Evidence and limits](PROOF.md) · [HTTPX trace](RESPONSE.md) ·
[All setup and removal paths](PATHS.md) · [Budget tables](METRICS.md) ·
[Displaced affected IDs](EXCHANGES.md) · [Performance](PERFORMANCE.md) ·
[Commands](COMMANDS.md) · [First result](first-result.json)

## What changed on the two original projects

The previous [transfer result](../policy-transfer-v1/first-result.json)
already established the limitations. This study treats both former
blind cases as development data. Counts are against static source drafts,
with independent review pending. No upstream suite ran.

| Original project, unchanged tests | Shipped | Async | Policy | Transfer | Combined |
| --- | ---: | ---: | ---: | ---: | ---: |
| aiohttp-retry affected hits / affected | 0/33 | 0/33 | 0/33 | 6/33 | 31/33 |
| aiohttp-retry classified precision | — | — | — | 6/6 | 31/31 |
| HTTPX Retries affected hits / affected | 50/50 | 50/50 | 50/50 | 50/50 | 50/50 |
| HTTPX Retries classified precision | 50/57 | 50/57 | 50/57 | 50/57 | 50/50 |
| HTTPX async 429 caller rank | 47 | 47 | 47 | 47 | 1 |
| HTTPX async 200 caller rank | 49 | 49 | 49 | 49 | 5 |

On aiohttp-retry, explicit argument binding, passive prefixes, cooperative
constructors and helper-owned defaults establish entry to the methods
write. Sixteen of the new paths depend on the assumed aiohttp 3.9.5
scenario because the project does not pin it. Both remaining misses
are earlier external constructors. The new result establishes no later
request outcome and no additional proof of method membership.

On HTTPX, classified unchanged precision rises from 87.72% to 100%
without losing an affected pick. The seven validation tests raise before
the new assignment and have no other surviving relevant path within the
checked environment. The failed request reaches the changed delay input.
The successful request bypasses that input while constructing a policy
with changed setup. Their whole-head ranks move from 53 and 55 to 7
and 11. At K of 1, 3, 5 and 10 all reference and combined picks were
already affected in both pools. Better evidence and different ordering
produce **zero extra affected picks** there.

## Development ablations

Each slice sees the same reconstructed transfer parent. Invocation
order and feature enablement are fixed before measurement. Rows use
unchanged definitions. HTTPX ranks list the failed then successful
async caller. The top-ten column is affected count on aiohttp-retry.

| Arm | aiohttp-retry at 10 | aiohttp-retry all | HTTPX unnecessary | HTTPX ranks |
| --- | ---: | ---: | ---: | --- |
| Shipped, async or policy | 0 | 0 | 7 | 47, 49 |
| Transfer | 6 | 6 | 7 | 47, 49 |
| Constructor | 10 | 31 | 7 | 47, 49 |
| Response | 6 | 6 | 7 | 50, 47 |
| Exits | 6 | 6 | 0 | 40, 42 |
| All new dependencies, ordinary order | 10 | 31 | 0 | 43, 40 |
| New order, transfer evidence | 6 | 6 | 7 | 47, 49 |
| Combined | 10 | 31 | 0 | 1, 5 |

Under the ordinary scoring rule the failed caller's newly resolved
three-hop path still trails shorter calls. The semantic tier helps
only with the accompanying operation proof. The first three aiohttp
budget counts stay 1, 3 and 5 from transfer to combined. At ten, the
whole-head count rises from 7 to 10 and the unchanged count from 6
to 10. The other unchanged callers recovered at full depth remain
outside that budget.

## Population accounting

The [baseline inventory](inventory.json) reconstructs 353 inherited
cases. Add 24 authored response controls, four new development pairs
and six validation pairs to obtain 387. Each entry is **affected hits /
affected labels, unnecessary picks**, uncapped. Whole head includes
direct edits. The [full table](METRICS.md) gives each implementation,
both pools and all budgets, including precision, uncertainty, unused
slots, saturation, first-hit ranking metrics and case comparisons.
Do not interpret overlapping projections or repeated tests as
independent evidence.

| Population | Shipped whole | Transfer whole | Combined whole | Shipped unchanged | Transfer unchanged | Combined unchanged |
| --- | --- | --- | --- | --- | --- | --- |
| 266 historical authored | 75/76, 57 | 76/76, 49 | 76/76, 49 | 72/73, 57 | 73/73, 49 | 73/73, 49 |
| 70 inherited controls | 25/26, 6 | 26/26, 3 | 26/26, 3 | 20/21, 6 | 21/21, 3 | 21/21, 3 |
| 4 derived projections | 24/24, 120 | 24/24, 116 | 24/24, 116 | 24/24, 120 | 24/24, 116 | 24/24, 116 |
| 11 real regressions | 166/166, 158 | 166/166, 158 | 166/166, 158 | 161/161, 158 | 161/161, 158 | 161/161, 158 |
| Former Group A | 1/34, 0 | 7/34, 0 | 32/34, 0 | 0/33, 0 | 6/33, 0 | 31/33, 0 |
| Former Group B | 56/56, 7 | 56/56, 7 | 56/56, 0 | 50/50, 7 | 50/50, 7 | 50/50, 0 |
| 24 response controls | 13/13, 9 | 13/13, 9 | 13/13, 9 | 13/13, 9 | 13/13, 9 | 13/13, 9 |
| Stage A | 165/165, 33 | 165/165, 33 | 165/165, 33 | 98/98, 33 | 98/98, 33 | 98/98, 33 |
| Stage B | 315/315, 130 | 315/315, 130 | 315/315, 130 | 243/243, 130 | 243/243, 130 | 243/243, 130 |

All 13 affected authored response examples gain bilateral operation
evidence. Nine unaffected controls and two uncertain controls retain
their selections. Unsupported response inference leaves ordinary
dependencies intact. The inherited real false positives break down
into 135 production-module endpoints and 23 companion test edits.
[Project-level causes and competing paths](INVENTORY.md) explain why
the validation exclusion cannot remove these. The two aiohttp misses
are the only combined affected misses without a cap.

## Independent source samples

The [screen protocol](screen/PROTOCOL.md) interleaves HTTP, SDK and
worker projects. The [ordered frame](screen/frame.json) preceded source
review. A separate agent made source judgments without access to
recommendations. These are purposive static samples and remain drafts.
They provide no estimate of production prevalence or runtime failure.

| Stage | Pins | Pairs | Mechanical leads | Reviewed | Accepted | Direct edits | Unchanged affected | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 18 | 722 | 34 | 11 | 4 | 67 | 98 | 33 | 0 |
| B | 36 | 1,867 | 45 | 17 | 6 | 72 | 243 | 147 | 18 |

[Stage A exclusions](screen/group-a/search.json) and [traces](screen/group-a/TRACE.md)
preceded the [first four-reference result](stage-a-first.json).
The [candidate manifest](freeze.json) binds the algorithms, thresholds,
ranker, contracts and operation policy before opening B.
[Stage B exclusions](screen/group-b/search.json), [source traces](screen/group-b/TRACE.md)
and [labels](screen/group-b/labels.json) were locked before the
[original blind result](stage-b-first.json). Only the four references
and combined ran on B. See the [duplicate-name exclusion](screen/README.md)
for three oversized pairs after capacity. No accepted case was replaced.

| Stage B case | Unchanged affected hits | Unnecessary | Uncertain picked | Operation caller rank | Bypass rank |
| --- | ---: | ---: | ---: | ---: | ---: |
| Google Maps quota | 82/82 | 13 | 3 | 18 | 11 |
| Scrape.do retry hooks | 20/20 | 46 | 9 | 24 | 25 |
| DAGFlow jitter | 46/46 | 16 | 0 | 19 | 20 |
| DB Retry reason | 12/12 | 17 | 6 | 9 | 17 |
| Toolops retry | 34/34 | 2 | 0 | 8 | 9 |
| Politeclient headers | 49/49 | 36 | 0 | 49 | 50 |

All five engines agree on the unchanged orders. On Scrape.do alone,
the whole-head ten-slot view swaps four affected tests for four other
affected tests. The combined unchanged affected totals at K of 1, 3,
5 and 10 are 5, 16, 26 and 48 across six cases. Five, five, five and
three cases respectively saturate those budgets. The whole-head counts
are 6, 18, 30 and 59. At ten unchanged slots, classified precision is
48/58, recall 48/243 and two selections are uncertain. Uncapped precision
is 243/373. Mean reciprocal rank is 0.9167 over six cases and mean
average precision is 0.7874 over the three fully classified cases.
Each reference ties these counts. Stage A has 25 affected picks
in 33 used unchanged slots at ten, and 98/131 precision uncapped.

The 33 Stage A negatives all point to changed test modules in rtry.
In B, 46 point to Scrape.do exceptions, 34 to Politeclient rate limiting,
17 to DB Retry, 16 to DAGFlow task setup, 13 to the Maps client and
two to a Toolops test module. The other two point to the Politeclient
retry module and its header parser respectively. Scoping module
initialization and independent test registration is the largest
remaining opportunity in this sample.

## Operation evidence

The [historical operation layer](operations.json) includes 18 judgments.
The candidate establishes five set writes, one async delay, two exception
policy assignments, one delay bypass and seven validation bypasses.
Two later method membership judgments stay unknown. Across the original
HTTPX project, seven callers have response traces including four delay
paths and three setup paths that bypass delay. This is a different
denominator from the reviewed operation pairs.

The four Stage A and six Stage B pairs each have one reaching test and
one bypass. There were **zero exact matches out of eight** in A and
**zero out of twelve** in B. The external contracts require specific
driver versions and scope. The newer projects include quota setup,
custom SDK loops, task scheduling, database exception handling, service
clients and header parsing. Their module paths can reach a definition
in the graph without establishing the edited statement. No candidate
or label adjustments followed inspection of the blind result.

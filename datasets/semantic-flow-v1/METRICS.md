# Semantic flow scorecard

The 408 historical cases are a **development inventory**, including
overlapping projections and synthetic controls. The [first fresh results](FRESH.md)
cover 18 new repositories separately. No score is a runtime failure
estimate. All affected and unaffected judgments are drafts.

## Reading the audit

After the [offline commands](COMMANDS.md), use these local outputs.

* `reports/semantic-flow-v1.json` has orders, labels, operation
  observations, source identities, graphs and earlier withheld evidence.
  For the two most recent engines, start at `receiver_witnesses` and
  `witnesses`. `semantic` includes both positive proofs and specific
  reasons for abstention. Absence means no new decision recorded.
  Archived evidence for an older comparison can be missing. The exporter
  exposes that explicitly.
* `reports/semantic-flow-picks-v1.json` holds 93,720 scored views.
  For one case `c`, read `c.views[c.lookup[pool][budget][arm]]`.
  Equal views share a slot in that case. The lookup includes
  `whole_head` and `unchanged`, budgets `1`, `3`, `5`, `10` and `all`,
  and all 22 engines. It records discovered, eligible and direct tests,
  exact orders, misses, evidence kinds and nulls for unavailable metrics.
* `reports/semantic-flow-audit-v1.json` groups results by population,
  project and source tag. It resolves historical capture aliases by
  checking complete input hashes. `errors.by_case` gives the endpoints
  of every draft unnecessary pick and all missed IDs for the last two
  candidates in the unchanged pool. `changes` compares the combined
  successor to every reference and individual arms against #175.
  It stores differences only. A missing cell retains all picks with the
  same ranks and evidence categories. The command
  `make compare-semantic-flow CASE=arg_bencode BUDGET=3` also supports
  arbitrary pairs. The audit records all paired fresh differences and
  leave-one-project-out totals under `fresh_sensitivity`.

Remove direct edits **before** taking the unchanged prefix. Count one
test definition regardless of parameter rows. Precision uses TP /
(TP + FP), recall uses TP / (TP + FN). Compute F1 from both when
defined. Empty denominators are null. Uncertain and unclassified picks
occupy slots but never enter classified counts. Average precision sums
precision at each hit over all eligible positives, including misses in
the denominator. Leave it undefined with any unknown eligible labels.
Reciprocal rank uses the first affected pick, zero for a miss when a
positive exists, undefined when there are no positives. Preserve an
absent first rank as null. Saturation means every slot up to a finite
cap is affected.

## Development inventory

The 408 cases contain 2,286 test observations, 170 direct edits and
2,116 unchanged definitions. There are 391 uncertain definitions overall,
390 unchanged, and no unclassified definitions. The independent count
for the #175 unchanged arm reproduces 850 affected picks, 573 draft
false positives, two misses and 376 uncertain picks.

### Whole head

| Engine | Picks | TP | FP | TN | FN | Uncertain | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 1969 | 957 | 635 | 239 | 64 | 377 | 957/1592 (60.11%) | 957/1021 (93.73%) | 73.25% |
| receivers | 1969 | 1019 | 573 | 301 | 2 | 377 | 1019/1592 (64.01%) | 1019/1021 (99.80%) | 77.99% |
| combined | 1860 | 1021 | 462 | 412 | 0 | 377 | 1021/1483 (68.85%) | 1021/1021 (100.00%) | 81.55% |

### Unchanged

| Engine | Picks | TP | FP | TN | FN | Uncertain | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 1799 | 788 | 635 | 239 | 64 | 376 | 788/1423 (55.38%) | 788/852 (92.49%) | 69.27% |
| receivers | 1799 | 850 | 573 | 301 | 2 | 376 | 850/1423 (59.73%) | 850/852 (99.77%) | 74.73% |
| combined | 1690 | 852 | 462 | 412 | 0 | 376 | 852/1314 (64.84%) | 852/852 (100.00%) | 78.67% |

### Unchanged, by source population

The three engine columns give affected picks / draft false positives. Uncertain picks are shown for the successor. See the audit for per-population denominators and the other pools.

| Development group | Cases | Eligible | Affected | shipped | receivers | combined | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| argument-sample | 4 | 68 | 11 | 10/37 | 11/21 | 11/16 | 9 |
| authored | 266 | 439 | 73 | 72/57 | 73/47 | 73/47 | 307 |
| batch-sample | 2 | 80 | 18 | 10/52 | 18/52 | 18/52 | 0 |
| control | 70 | 65 | 21 | 20/6 | 21/3 | 21/3 | 35 |
| derived | 4 | 172 | 24 | 24/120 | 24/116 | 24/116 | 0 |
| exported-sample | 4 | 99 | 48 | 38/6 | 48/0 | 48/0 | 0 |
| group-a | 1 | 33 | 33 | 0/0 | 31/0 | 33/0 | 0 |
| group-b | 1 | 57 | 50 | 50/7 | 50/0 | 50/0 | 0 |
| package-sample | 3 | 63 | 16 | 14/5 | 16/5 | 16/5 | 0 |
| receiver-sample | 3 | 30 | 18 | 18/2 | 18/2 | 18/0 | 0 |
| regression | 11 | 350 | 161 | 161/158 | 161/142 | 161/80 | 5 |
| response-control | 24 | 24 | 13 | 13/9 | 13/9 | 13/9 | 2 |
| scope-sample | 5 | 97 | 25 | 17/13 | 25/13 | 25/13 | 0 |
| stage-a | 4 | 131 | 98 | 98/33 | 98/33 | 98/33 | 0 |
| stage-b | 6 | 408 | 243 | 243/130 | 243/130 | 243/88 | 18 |

## Limited budgets

Each cell gives TP / FP / uncertain picks. The last column counts cases filled entirely with affected tests at 1, 3, 5 and 10. Each case has a separate budget. No unclassified picks. The historical panels are development data. All fresh arms tie.

### Whole head picks

| Arm or new sample | 1 | 3 | 5 | 10 | all | Saturated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 130/55/212 | 196/98/346 | 245/130/349 | 361/196/354 | 957/635/377 | 130, 25, 20, 13 |
| async | 135/44/214 | 205/83/346 | 253/116/349 | 368/182/354 | 958/623/377 | 135, 27, 22, 13 |
| policy | 135/44/214 | 205/83/346 | 253/116/349 | 368/182/354 | 958/623/377 | 135, 27, 22, 13 |
| transfer | 136/41/214 | 208/80/346 | 258/113/349 | 375/179/354 | 965/620/377 | 136, 28, 23, 13 |
| http | 136/41/214 | 208/80/346 | 258/113/349 | 378/179/354 | 990/613/377 | 136, 28, 23, 14 |
| scope | 136/39/214 | 208/78/346 | 258/111/349 | 378/177/354 | 990/595/377 | 136, 28, 23, 14 |
| package | 138/39/214 | 214/78/346 | 266/111/349 | 386/177/354 | 998/595/377 | 138, 30, 24, 14 |
| batch | 138/39/214 | 214/78/346 | 268/111/349 | 388/177/354 | 1000/595/377 | 138, 30, 24, 14 |
| exported | 139/39/214 | 217/78/346 | 273/111/349 | 396/177/354 | 1008/595/377 | 139, 31, 25, 14 |
| arguments | 141/38/214 | 220/76/346 | 278/106/349 | 406/171/354 | 1018/589/377 | 141, 32, 26, 15 |
| receivers | 142/37/214 | 223/72/346 | 282/99/349 | 406/159/354 | 1019/573/377 | 142, 33, 27, 15 |
| safety | 142/37/214 | 223/72/346 | 282/99/349 | 406/159/354 | 1019/573/377 | 142, 33, 27, 15 |
| receiver | 142/37/214 | 223/72/346 | 282/99/349 | 406/159/354 | 1019/573/377 | 142, 33, 27, 15 |
| parser | 142/37/214 | 223/71/346 | 282/98/349 | 406/158/354 | 1019/572/377 | 142, 33, 27, 15 |
| exception | 142/37/214 | 223/72/346 | 283/98/349 | 407/158/354 | 1019/572/377 | 142, 33, 28, 16 |
| prerequisite | 142/37/214 | 223/72/346 | 282/99/349 | 406/159/354 | 1021/573/377 | 142, 33, 27, 15 |
| isolation | 142/37/214 | 223/70/346 | 282/95/349 | 406/150/354 | 1019/469/377 | 142, 33, 27, 15 |
| factory | 142/37/214 | 223/72/346 | 282/99/349 | 406/159/354 | 1019/573/377 | 142, 33, 27, 15 |
| bypass | 142/37/214 | 223/71/347 | 282/98/350 | 407/155/356 | 1019/568/377 | 142, 33, 27, 15 |
| dependencies | 142/37/214 | 223/68/347 | 283/92/350 | 408/144/356 | 1021/462/377 | 142, 33, 28, 16 |
| ranking | 142/37/214 | 226/69/346 | 283/99/348 | 407/159/353 | 1019/573/377 | 142, 34, 27, 15 |
| combined | 142/37/214 | 226/66/346 | 284/92/349 | 408/144/356 | 1021/462/377 | 142, 34, 28, 16 |
| general | 4/2/0 | 11/5/0 | 16/9/0 | 22/18/0 | 27/60/6 | 4, 3, 2, 0 |
| enriched | 9/0/0 | 19/7/0 | 25/13/0 | 37/26/0 | 67/46/0 | 9, 3, 1, 0 |
| fresh | 13/2/0 | 30/12/0 | 41/22/0 | 59/44/0 | 94/106/6 | 13, 6, 3, 0 |

### Unchanged picks

| Arm or new sample | 1 | 3 | 5 | 10 | all | Saturated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 117/58/212 | 173/108/347 | 219/144/349 | 323/219/355 | 788/635/376 | 117, 21, 17, 10 |
| async | 122/47/214 | 182/93/347 | 227/130/349 | 330/205/355 | 789/623/376 | 122, 23, 19, 10 |
| policy | 122/47/214 | 182/93/347 | 228/129/349 | 330/205/355 | 789/623/376 | 122, 23, 20, 10 |
| transfer | 124/44/214 | 186/90/347 | 234/126/349 | 337/202/355 | 796/620/376 | 124, 24, 21, 10 |
| http | 124/44/214 | 186/90/347 | 234/126/349 | 341/202/355 | 821/613/376 | 124, 24, 21, 11 |
| scope | 124/42/214 | 186/88/347 | 234/124/349 | 341/200/355 | 821/595/376 | 124, 24, 21, 11 |
| package | 126/42/214 | 192/88/347 | 242/124/349 | 349/200/355 | 829/595/376 | 126, 26, 22, 11 |
| batch | 126/42/214 | 192/88/347 | 244/124/349 | 351/200/355 | 831/595/376 | 126, 26, 22, 11 |
| exported | 127/42/214 | 195/88/347 | 249/124/349 | 359/200/355 | 839/595/376 | 127, 27, 23, 11 |
| arguments | 129/41/214 | 198/86/347 | 254/119/349 | 369/194/355 | 849/589/376 | 129, 28, 24, 12 |
| receivers | 130/40/214 | 201/81/347 | 258/111/349 | 369/181/355 | 850/573/376 | 130, 29, 25, 12 |
| safety | 130/40/214 | 201/81/347 | 258/111/349 | 369/181/355 | 850/573/376 | 130, 29, 25, 12 |
| receiver | 130/40/214 | 201/81/347 | 258/111/349 | 369/181/355 | 850/573/376 | 130, 29, 25, 12 |
| parser | 131/39/214 | 201/80/347 | 258/110/349 | 369/180/355 | 850/572/376 | 131, 29, 25, 12 |
| exception | 130/40/214 | 202/80/347 | 259/110/349 | 370/180/355 | 850/572/376 | 130, 30, 26, 13 |
| prerequisite | 130/40/214 | 201/81/347 | 258/111/349 | 369/181/355 | 852/573/376 | 130, 29, 25, 12 |
| isolation | 130/40/214 | 201/79/347 | 258/107/349 | 369/172/355 | 850/469/376 | 130, 29, 25, 12 |
| factory | 130/40/214 | 201/81/347 | 258/111/349 | 369/181/355 | 850/573/376 | 130, 29, 25, 12 |
| bypass | 130/40/214 | 201/80/348 | 258/109/351 | 370/176/357 | 850/568/376 | 130, 29, 25, 12 |
| dependencies | 131/39/214 | 202/76/348 | 259/103/351 | 371/165/357 | 852/462/376 | 131, 30, 26, 13 |
| ranking | 131/39/214 | 204/79/346 | 259/110/349 | 370/180/355 | 850/573/376 | 131, 30, 25, 12 |
| combined | 132/38/214 | 205/74/347 | 260/103/350 | 371/165/357 | 852/462/376 | 132, 31, 26, 13 |
| general | 4/2/0 | 11/5/0 | 16/9/0 | 22/18/0 | 27/60/6 | 4, 3, 2, 0 |
| enriched | 8/1/0 | 18/7/0 | 24/13/0 | 35/27/0 | 64/46/0 | 8, 2, 1, 0 |
| fresh | 12/3/0 | 29/12/0 | 40/22/0 | 57/45/0 | 91/106/6 | 12, 5, 3, 0 |

## Case and project averages

Each cell gives a mean and number of defined observations. P, R, F1, average precision and reciprocal rank average case values. Project P and R first pool tests within a project, then weight each project equally. The project columns exclude authored examples, controls and derived projections. The same project can supply several historical changes. Each new project has one change.

| Uncapped | P | R | F1 | AP | RR | Project P | Project R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| development, whole_head, shipped | 66.34% (187) | 94.46% (147) | 90.22% (141) | 90.65% (134) | 90.89% (147) | 63.06% (37) | 84.66% (40) |
| development, whole_head, receivers | 73.72% (181) | 99.96% (147) | 93.13% (147) | 96.31% (134) | 97.79% (147) | 74.18% (41) | 99.85% (40) |
| development, whole_head, combined | 74.67% (181) | 100.00% (147) | 94.15% (147) | 96.54% (134) | 97.79% (147) | 79.15% (41) | 100.00% (40) |
| development, unchanged, shipped | 64.03% (178) | 93.76% (139) | 89.41% (132) | 89.26% (126) | 87.63% (139) | 59.05% (36) | 83.33% (40) |
| development, unchanged, receivers | 71.95% (173) | 99.96% (139) | 92.06% (139) | 95.32% (126) | 95.71% (139) | 71.84% (41) | 99.85% (40) |
| development, unchanged, combined | 73.04% (173) | 100.00% (139) | 93.31% (139) | 95.86% (126) | 96.73% (139) | 77.21% (41) | 100.00% (40) |
| fresh, whole_head, combined | 62.21% (15) | 68.25% (18) | 60.50% (15) | 54.69% (17) | 74.87% (18) | 62.21% (15) | 68.25% (18) |
| fresh, unchanged, combined | 62.12% (15) | 68.08% (18) | 60.16% (15) | 54.29% (17) | 72.09% (18) | 62.12% (15) | 68.08% (18) |

## Affected tests displaced by the successor

Relative to #175 each row is an equal-count exchange at that cutoff. Every listed test remains selected uncapped. None of the other cases lost a previously selected affected ID against #175 at a measured cutoff. The separate dependency arm displaced none.

| Case, pool, cutoff | Below cutoff | Entered |
| --- | ---: | ---: |
| aiohttp_methods unchanged 1 | `tests/test_client.py::test_change_client_retry_options` | `tests/test_client.py::test_change_urls_as_tuple_in_request` |
| aiohttp_methods unchanged 3 | `tests/test_client.py::test_change_client_retry_options`<br>`tests/test_client.py::test_change_headers` | `tests/test_client.py::test_change_urls_in_request`<br>`tests/test_client.py::test_evaluate_response_callback` |
| aiohttp_methods unchanged 5 | `tests/test_client.py::test_change_client_retry_options`<br>`tests/test_client.py::test_change_headers` | `tests/test_client.py::test_list_retry_all_failed`<br>`tests/test_client.py::test_list_retry_works_for_multiple_attempts` |
| aiohttp_methods unchanged 10 | `tests/test_client.py::test_change_client_retry_options`<br>`tests/test_client.py::test_change_headers`<br>`tests/test_client.py::test_multiply_methods_by_requests`<br>`tests/test_client.py::test_not_retry_server_errors` | `tests/test_client.py::test_hello_with_context`<br>`tests/test_client.py::test_implicit_client`<br>`tests/test_retry_options.py::test_list_retry`<br>`tests/test_retry_options.py::test_random_retry` |
| aiohttp_methods whole_head 3 | `tests/test_client.py::test_change_client_retry_options`<br>`tests/test_client.py::test_change_headers` | `tests/test_client.py::test_change_urls_as_tuple_in_request`<br>`tests/test_client.py::test_change_urls_in_request` |
| aiohttp_methods whole_head 5 | `tests/test_client.py::test_change_client_retry_options`<br>`tests/test_client.py::test_change_headers` | `tests/test_client.py::test_evaluate_response_callback`<br>`tests/test_client.py::test_list_retry_all_failed` |
| aiohttp_methods whole_head 10 | `tests/test_client.py::test_change_client_retry_options`<br>`tests/test_client.py::test_change_headers`<br>`tests/test_client.py::test_multiply_methods_by_requests`<br>`tests/test_client.py::test_not_retry_server_errors` | `tests/test_client.py::test_hello_with_context`<br>`tests/test_client.py::test_override_options`<br>`tests/test_retry_options.py::test_list_retry`<br>`tests/test_retry_options.py::test_random_retry` |
| pkg_cucco unchanged 1 | `tests/test_cucco.py::TestCucco.test_normalize` | `tests/test_batch.py::TestConfig.test_process_file` |
| pkg_cucco whole_head 1 | `tests/test_cucco.py::TestCucco.test_normalize` | `tests/test_batch.py::TestConfig.test_process_file` |

## What changed against #175

Six cases have fewer uncapped draft false positives and preserve every
affected pick in **each** pool. The [isolation ledger](ISOLATION.md)
accounts for 104 removals (42 Scrape.do, 41 Riprova, 21 Tomli) and the
decoder bypass for five torrentool callers. The [other two](PATHS.md)
are one numeric parser control and one invalid-key exception. This
is 111 of 573 unnecessary picks (19.37%). The same IDs appear
in both pools. Two repositories supply 83/111 (74.77%).
No direct, affected, uncertain or unclassified selection was lost
uncapped. No earlier protected exclusion was restored.

The two [conditional HTTP recoveries](PATHS.md#aiohttp_methods)
increase uncapped affected coverage. The net change is 109 fewer picks.
Neither was previously a conservative recommendation. There are zero
successor upgrades to retained paths. The document diagnostic adds
information only. On unchanged tests the combined evidence is 1,394
conservative, 222 resolved without a separately identified prior
operation, 72 inherited operations and two conditional additions.

At unchanged cutoffs 1/3/5/10 the ranking-only differences in affected
counts are +1/+3/+1/+1. Dependencies alone give +1/+1/+1/+2.
The combination gives +2/+4/+2/+2. At ten, the decoder benefits from
both ordering and membership. Counting both effects twice would
inflate the gain. Whole-head combined gains are 0/+3/+2/+2.
The two HTTP additions rank beyond ten. The final ranking alone
moves 49 uncapped unchanged ranks, the combination 61 surviving
ranks. The [rejected ordering](development-ranking.json) promoted
ordinary resolved calls too and cost an affected pick at ten in
Humanize. It is separate from the older [Humanize downgrade and
projection](../module-scope-v1/DEVELOPMENT.md) and the historical
scope repair. The final arm preserves the repaired explanation.

## Remaining development errors

Endpoints describe one selected explanation. A root cause can overlap
multiple paths. Never subtract all module endpoints as avoidable.

| Unchanged unnecessary picks | Production module | Test module | Resolved definition |
| --- | ---: | ---: | ---: |
| #175 | 452 | 114 | 7 |
| Combined | 346 | 109 | 7 |
| Fresh, either candidate | 82 | 5 | 19 |

* [Valideer, timezone, Colorlog and four more groups](ISOLATION.md)
  retain 92 of their original 201. Valideer accounts for 52 of the
  462 remaining historical false positives. Ordered selection with
  `int` stops early but cannot rule out inherited setup.
* The four Humanize projections alone account for 116. They overlap
  the original change. [Initialization and guard changes](../module-scope-v1/DEVELOPMENT.md)
  move bindings, alter typing aliases and expose a missing generated
  version provider. Keep the 31 original picks separate from those
  projections. One resolved `_date_and_delta` pick recurs in the
  original and two projections.
* [Politeclient](../module-scope-v1/PATHS.md#polite_headers) retains 36.
  The class surface, new default and imports change before timeout
  handling. One resolved endpoint is `parse_retry_after`.
  [Rtry](../module-scope-v1/PATHS.md#rtry_context) retains 33 with
  changed test-package imports, new tests and scheduler setup.
  [DB Retry](../module-scope-v1/PATHS.md#db_reason) retains 17 after
  eager metrics imports and recorder construction. [Dagflow](../module-scope-v1/PATHS.md#dagflow_jitter)
  retains 16 with an imported random provider, new dataclass field
  and policy factory. Three more resolved endpoints in `pkg_normality`
  reach `_ascii_text`. Reaching a function does not settle execution
  of its edited branch.
* On new projects 19 resolved draft false positives reach the enclosing
  function in `sem_cron` (13), `sem_console` (3) or `sem_messages` (3).
  The remaining 87 end at modules. See [all 58 misses and the three
  largest false-positive clusters](FRESH_ERRORS.md), including the
  outstanding label question. No fresh orders or successor explanation
  categories changed against #175.

# Policy transfer v1

**Keep the successor offline.** The [untouched Group B report](group-b-first.json)
has one eligible HTTPX Retries change. All four engines return the same
report. The failed request ranks 47th among unchanged tests. Each engine
already selects all 50 unchanged draft positives uncapped and fills
every measured slot with a positive. The successor supplies no path
through the transport loop and adds no coverage. This is a transfer
failure with a saturated comparison. Both searches found eligible source.

[First complete receipt](first-result.json) · [Draft precision and recall](BUDGETS.md) ·
[Picks and displacements](PICKS.md) · [Proof boundaries](PROOF.md) ·
[Release criteria](RELEASE.md) · [Verification](../../docs/VALIDATION.md#policy-transfer-v1) · [Command log](COMMANDS.md)

## Review a change locally

Run from the project root after the usual setup. The first three
commands show the regression, development and blind cases respectively.

```sh
make compare-policy CASE=aioretry_policy BUDGET=5 POOL=unchanged
make compare-policy CASE=aiohttp_methods BUDGET=3 REFERENCE=shipped
make compare-policy CASE=httpx_retry_sleep BUDGET=10 POOL=whole_head FORMAT=json
make compare-policy CASE=riprova_timeout BUDGET=10 REFERENCE=shipped
make evaluate-policy-transfer
```

The comparison reads the checked local receipt. The last command
rebuilds it from the captures without network access. Equivalent CLI
options are available with `.venv/bin/python -m scripts.compare_policy --help`.
Use `REFERENCE` and `CANDIDATE` to pick arms. Defaults are `policy` and
`successor`. The other references are `shipped` and `async`. Outside the
blind group, isolated arms are `a`, `b`, `c-record` and `c-withhold`.
Use 1, 3, 5, 10 or `all` for the budget. Each pool is ranked separately.

* On python-aioretry, `test_recursive` moves 7 → 3 and
  `test_retry_policy_on_exceptions` 8 → 4. They replace
  `test_error_async_before_retry` and `test_error_normal_before_retry`.
  Both of those displaced tests still reach the policy. Coverage stays
  at 5/7 with five classified picks. Whole-head first place remains
  `test_simple`, an edited test.
* For aiohttp-retry, the three entrants at K=3 are
  `test_change_client_retry_options`, `test_change_headers` and
  `test_multiply_methods_by_requests`. Each calls the concrete
  constructor, then the base initializer. The write at
  `aiohttp_retry/retry_options.py:35` changes from assignment to set
  normalization. The separate HTTP decision remains unproved.
* The JSON includes both scorecards, exact missed affected IDs,
  uncertainty, ranks, source locations and the separate manual trace
  when available. A dash in text means no recommendation. Unknown
  marks an operation with no established range on that side. For
  example the head alone inspects the returned policy value. An
  absent label is unclassified. Review labels remain drafts.

## What transferred

The [inventory](INVENTORY.md) reconstructs the prior 281 cases and
the separate fixed-budget archive. Its unresolved receiver cases
motivated A. The helper calls motivated B. Competing edits in real
bypasses motivated C. [The reference manifest](references.json) records
324 engine and script hashes, reference commits, settings, receipts
and the initial five successful commands. Original inputs remain intact.

The [protocol](PROTOCOL.md) bounded source review at 12 ordered projects
per group, 80 first-parent pairs and four leads per project, one case per
implementation and four cases per group. Both groups exhausted the
project list. No overlap with prior search or measured repository slugs
was found. A retryable HTTP response qualifies as a failed attempt.
Selection and drafts preceded ranking. No upstream code ran.

| Stage | Projects | Pairs | Leads | Reviewed | Eligible | Decision path proved | Other new setup |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [A blind](group-a-first.json) | 12 | 298 | 11 | 9 | 1 | 0 | 0 |
| A development replay | same | same | same | same | 1 | 0 | 1 |
| [B blind](group-b-first.json) | 12 | 377 | 7 | 5 | 1 | 0 | 0 |

The [A ledger](group-a/search.json) and [B ledger](group-b/search.json)
retain exclusions, including four later leads skipped after a project
qualified. The complete supported Python files, Git receipts, licenses,
discovery inventories and per-test reasons are in the respective groups.
[A drafts](group-a/labels.json) cover 34 definitions. [B drafts](group-b/labels.json)
cover 63. None of those 97 are uncertain or unclassified. Independent
human review is pending. Reaching a changed operation does not imply a
different assertion result. The source-reviewed bypass in each pair
still constructs changed options. The providers implement distinct loops.

The [first A report](group-a-first.json) was saved before implementing
the slices. The [successor freeze](freeze.json) binds the engines,
controls, settings, label protocol, Group A development inputs, Group B
order and decision rule before opening any B lead. The source freezes
for [A](group-a/freeze.json) and [B](group-b/freeze.json) precede their
respective measurements. No B case contributed to implementation.
Both blind callers fail the provider-layout check before policy lookup.
[The A trace](group-a/TRACE.md) follows a context manager and an HTTP 500.
[The B trace](group-b/TRACE.md) follows a partial, a mocked 429 and
a retry loop. Neither provider defines the required perform coroutine.

## Accuracy and evidence

The following counts spend K within each change. The final column is
uncapped affected picks over all classified picks, then over all draft
affected. The references agree on each HTTP pair.

| Unchanged tests | K=1 | K=3 | K=5 | K=10 | Precision · recall |
| --- | ---: | ---: | ---: | ---: | --- |
| python-aioretry shipped / async | 1 | 3 | 4 | 7 | 7/11 · 7/7 |
| python-aioretry policy / successor | 1 | 3 | 5 | 7 | 7/11 · 7/7 |
| A references | 0 | 0 | 0 | 0 | undefined · 0/33 |
| A successor | 1 | 3 | 5 | 6 | 6/6 · 6/33 |
| B all four engines | 1 | 3 | 5 | 10 | 50/57 · 50/50 |

Across the 11 historical real changes the unchanged successor counts
are 8/23/38/69 at K=1/3/5/10, equal to frozen policy. The isolated
contributions below compare with that policy on 352 development cases.
This includes the old 281, 70 new authored controls and Group A.

| Arm | Stronger existing paths, real + authored | Added, real + authored | Exits recorded | Withheld |
| --- | ---: | ---: | ---: | ---: |
| A identity and construction | 2 + 5 | 6 + 1 | 0 | 0 |
| B delegated dispatch | 3 + 7 | 0 | 0 | 0 |
| C record | 0 | 0 | 9 | 0 |
| C withhold | 0 | 0 | 9 | 3 authored |
| Combined | 5 + 13 | 6 + 1 | 12 | 3 authored |

The extra combined path requires both a helper and an alias. The exit
column counts C records. A and B can separately log successful bypasses.
[Invocation evidence](DISPATCH.md) covers the five real upgrades.
All six new real picks arise from the independent policy binding in
Group A. The largest remaining coverage gap is its 27 unselected
unchanged positives. The blind case has 40 affected misses at ten and
seven uncapped unaffected recommendations. The failed async GET at
`tests/test_transport.py:184 → 257` reaches `retry.py:208 → 223` on the
second loop entry. The 200 bypass returns at `transport.py:131–132 →
147–148`. Both retain score 50 to the test module. Verify that dispatch
and the distinct constructor and validation paths on regression data
before a new blind comparison.

No case loses a protected selection or an affected slot against any
reference in either pool. The current 353 cases include projections
and many authored examples. Pooling them would overstate independent
support. [All denominators](BUDGETS.md) separate those populations.
The receipt stores each distinct arm once per case. Follow `arms` to
`results`, then `pools` for ordered picks or `witnesses` and `edges`
for paths. Identical arms share a digest. The sparse `comparisons`
list cutoffs where order or membership changed. The uncapped list
is keyed by `all`. Sorted object keys never determine rank.

## Cost and reproduction

```sh
.venv/bin/python -m scripts.transfer_inventory
.venv/bin/python -m scripts.transfer_sources a
.venv/bin/python -m scripts.transfer_sources b
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_policy_transfer
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_policy_transfer --reuse
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_policy_transfer --reverse
```

The timed commands print new observations and leave the [original
trials](resources.json) and [reuse measurement](reuse.json) intact.
Each analysis runs in a new process. One warm-up per engine precedes
eight measured rotations, balanced in both directions. All hashes
must match independent captures. Analysis time excludes validation and
serialization. Peak process RSS includes interpreter and input.

| Case | Median ms, shipped / async / policy / successor | Successor overhead in that reference order | Limit | Peak MiB, same four engines |
| --- | --- | --- | --- | --- |
| python-aioretry | 71.061 / 71.761 / 76.432 / 82.651 | +16.311% / +15.176% / +8.137% | 25% | 59.812 / 60.484 / 60.391 / 60.109 |
| Riprova | 175.549 / 192.818 / 192.531 / 190.678 | +8.618% / −1.110% / −0.963% | 20% | 64.328 / 67.203 / 66.375 / 67.078 |
| Traitlets | 1440.228 / 1453.248 / 1454.569 / 1475.332 | +2.437% / +1.520% / +1.427% | 10% | 139.500 / 143.609 / 144.109 / 144.750 |

All time limits and the 12 MiB extra peak limit passed. The largest
observed increase was 5.25 MiB. These are local observations.

A separate paired benchmark requested each of three validated references
twice for python-aioretry, Riprova, both Backoff pairs, Cachetools and
Humanize. Two fresh runs per mode in ABBA order averaged 21.209 s
without reuse and 9.246 s with reuse. Maximum RSS was 130.047 and
124.672 MiB respectively. This is a repeated-comparison workload.
The full replay includes five separate successor arms on development
cases. Only reference captures are shared within each case. Engine,
implementation digest, source pair including label, metadata, settings
and model version form the key. Changing one invalidates the entry.
Stable report bytes omit only elapsed time. No disk cache participates
in the replay, resource trials or comparison across file orders.

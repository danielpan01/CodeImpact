# Runtime and memory

The [first trial](resources.json) is the release observation. The [instrumented profile](profile.jsonl) is a separate development diagnostic. No sample was discarded or substituted.

## Trial conditions

The host was macOS on Apple ARM64. The official run used Python 3.12.0, hash seed 11 and 15 logical CPUs. The 13 engines each ran a validating warm-up, 13 cyclic rotations and the 13 reversed rotations in new Python processes on each workload. Every engine appeared twice at every position. The raw receipt includes process IDs, rotation, position, nanoseconds, maximum RSS in bytes, exact input hashes and output signatures. All predecessor signatures and workload identities must match the [semantic study](../semantic-flow-v1/resources.json).

Timing starts immediately before analysis with an already decoded request. It includes indexing, proof construction, graph changes and ranking. Maximum process RSS is sampled after analysis, before validation. Imports and input decoding contribute to peak RSS but fall outside the timing interval. Signature generation, serialization and external verification are outside the interval. The p95 is the nearest-rank statistic. The variance column is population variance in ms². Reported display values are rounded. Each gate uses the original units and unrounded values.

The host was initially quiet (93.6% idle over three seconds), with no active browser or evaluation suite. The laptop clock subsequently jumped during the first workload. A separate short parser-only Node check ran for 1.5 seconds during that workload, with no browser or server. These are timing limitations. No repeated measurements replace the first observations. This was a personal laptop, without CPU isolation. Do not read a narrow margin as evidence of a stable speedup. The benchmark harness recorded 1,057.88 seconds of elapsed time.

## python-aioretry

Input digest `1f8aa5d49bf2afdd7cb88089dd4bb35fc013f27fb7a29a31da97c92ef0571227`. Median overhead limit 25%. Maximum additional peak RSS 12 MiB. Fail. Differences compare combined with the named reference.

| Engine | Median ms | p95 ms | Variance | Peak MiB | Time difference | RSS difference MiB | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 65.883 | 97.060 | 158.120 | 62.406 | +25.151% | -0.359 | fail time |
| async | 66.627 | 90.074 | 432.607 | 62.141 | +23.755% | -0.094 | pass |
| policy | 74.522 | 194.208 | 2561.729 | 63.766 | +10.643% | -1.719 | pass |
| transfer | 80.878 | 108.062 | 227.644 | 63.547 | +1.948% | -1.500 | pass |
| http | 80.937 | 107.580 | 155.359 | 64.531 | +1.873% | -2.484 | pass |
| scope | 81.626 | 110.202 | 187.364 | 62.625 | +1.014% | -0.578 | pass |
| package | 82.218 | 110.484 | 150.077 | 64.375 | +0.286% | -2.328 | pass |
| batch | 81.523 | 106.814 | 163.745 | 62.750 | +1.141% | -0.703 | pass |
| exported | 82.011 | 119.166 | 207.498 | 62.516 | +0.540% | -0.469 | pass |
| arguments | 82.231 | 128.559 | 314.590 | 62.547 | +0.270% | -0.500 | pass |
| receivers | 81.726 | 135.927 | 350.546 | 63.141 | +0.890% | -1.094 | pass |
| semantic | 83.028 | 159.176 | 627.491 | 63.891 | -0.692% | -1.844 | pass |
| combined | 82.454 | 121.877 | 284.779 | 62.047 | – | – | challenger |

## Riprova

Input digest `228bd8160b1d46b563701330464a832f415e25803a87a5124ed2dff3a42daf84`. Median overhead limit 20%. Maximum additional peak RSS 12 MiB. Fail. Differences compare combined with the named reference.

| Engine | Median ms | p95 ms | Variance | Peak MiB | Time difference | RSS difference MiB | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 175.229 | 209.239 | 547.380 | 71.516 | +20.303% | +2.641 | fail time |
| async | 190.100 | 272.365 | 998.549 | 72.062 | +10.892% | +2.094 | pass |
| policy | 192.784 | 321.951 | 1760.761 | 73.562 | +9.348% | +0.594 | pass |
| transfer | 191.155 | 314.688 | 5060.319 | 73.031 | +10.280% | +1.125 | pass |
| http | 191.875 | 293.382 | 4260.234 | 72.984 | +9.866% | +1.172 | pass |
| scope | 192.007 | 272.572 | 9083.416 | 72.781 | +9.790% | +1.375 | pass |
| package | 193.059 | 371.520 | 7762.363 | 72.422 | +9.192% | +1.734 | pass |
| batch | 190.938 | 341.396 | 12679.614 | 72.266 | +10.405% | +1.891 | pass |
| exported | 192.126 | 325.567 | 11209.946 | 72.969 | +9.723% | +1.188 | pass |
| arguments | 192.080 | 327.823 | 1459.307 | 70.844 | +9.749% | +3.312 | pass |
| receivers | 192.286 | 313.716 | 1916.690 | 73.156 | +9.631% | +1.000 | pass |
| semantic | 227.210 | 378.827 | 42235.598 | 75.375 | -7.220% | -1.219 | pass |
| combined | 210.806 | 293.547 | 1727.350 | 74.156 | – | – | challenger |

## Traitlets

Input digest `614b8775da99cdbd5693daa15b5084f49659d6654cd1a7269a39b200123d69cc`. Median overhead limit 10%. Maximum additional peak RSS 12 MiB. Pass. Differences compare combined with the named reference.

| Engine | Median ms | p95 ms | Variance | Peak MiB | Time difference | RSS difference MiB | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 1469.048 | 1534.235 | 1599.439 | 147.156 | -0.347% | -0.453 | pass |
| async | 1461.799 | 1526.156 | 842.786 | 145.328 | +0.147% | +1.375 | pass |
| policy | 1475.558 | 1535.393 | 862.654 | 150.312 | -0.786% | -3.609 | pass |
| transfer | 1471.170 | 1631.071 | 195896.455 | 146.641 | -0.490% | +0.062 | pass |
| http | 1472.262 | 1875.823 | 25645.443 | 147.734 | -0.564% | -1.031 | pass |
| scope | 1492.707 | 2034.422 | 64219.375 | 155.391 | -1.926% | -8.688 | pass |
| package | 1478.508 | 1674.509 | 4150.346 | 157.141 | -0.984% | -10.438 | pass |
| batch | 1471.410 | 1635.456 | 37674.247 | 153.719 | -0.507% | -7.016 | pass |
| exported | 1478.986 | 2010.290 | 32480.838 | 152.531 | -1.016% | -5.828 | pass |
| arguments | 1468.001 | 1616.331 | 8244.004 | 151.766 | -0.276% | -5.062 | pass |
| receivers | 1472.420 | 1595.078 | 7477.159 | 155.141 | -0.575% | -8.438 | pass |
| semantic | 1468.558 | 1568.424 | 1474.557 | 147.906 | -0.314% | -1.203 | pass |
| combined | 1463.954 | 1539.753 | 880.826 | 146.703 | – | – | challenger |

## Why Riprova cost more

The first semantic trial measured 165.374 ms shipped and 210.526 ms combined (+27.303% against a 20% limit). The new profiler separates the unchanged version inventory from the new lifecycle proofs. An unchanged file was parsed and walked again even when the request already contained the same path and exact same text. The successor reuses the immutable syntax scan only for that request and the verified version-isolation shape. Changed paths still have separate syntax. The decision and graph remain separate, and validation reconstructs both inventories cold. No final decision or upstream source is cached across requests.

Counts below are instrumented. Inclusive times contain nested calls and must never be summed. The two engines here refer to the current profile, independent of release medians.

| Engine | Function | Calls | Inclusive ms | Own ms |
| --- | --- | --- | --- | --- |
| semantic | `analyzer.py:166 scan` | 3518 | 12.387 | 5.191 |
| semantic | `analyzer.py:254 scan` | 14156 | 47.293 | 19.313 |
| semantic | `analyzer.py:373 build_index` | 2 | 372.758 | 4.372 |
| semantic | `analyzer.py:787 analyze` | 1 | 617.481 | 0.843 |
| semantic | `analyzer.py:971 walk` | 2 | 0.34 | 0.229 |
| semantic | `ast.py:34 parse` | 212 | 56.986 | 25.126 |
| semantic | `ast.py:369 walk` | 77357 | 151.467 | 25.294 |
| semantic | `semantic_isolation.py:153 inspect` | 1 | 94.823 | 1.038 |
| semantic | `semantic_isolation_imports.py:228 scan` | 50 | 59.631 | 15.696 |
| semantic | `semantic_isolation_imports.py:483 version` | 1 | 87.652 | 0.613 |
| combined | `analyzer.py:166 scan` | 3518 | 15.848 | 6.514 |
| combined | `analyzer.py:254 scan` | 14156 | 62.406 | 25.916 |
| combined | `analyzer.py:373 build_index` | 2 | 521.788 | 7.084 |
| combined | `analyzer.py:787 analyze` | 1 | 819.394 | 1.204 |
| combined | `analyzer.py:971 walk` | 2 | 0.391 | 0.255 |
| combined | `ast.py:34 parse` | 147 | 46.689 | 8.481 |
| combined | `ast.py:369 walk` | 70253 | 174.811 | 29.84 |
| combined | `lifecycle_engine.py:282 analyze` | 1 | 950.368 | 0.033 |
| combined | `lifecycle_engine.py:307 analyze` | 1 | 950.809 | 0.014 |
| combined | `lifecycle_engine.py:82 proposals` | 1 | 0.211 | 0.051 |
| combined | `semantic_isolation.py:153 inspect` | 1 | 83.991 | 0.852 |
| combined | `semantic_isolation_imports.py:228 scan` | 27 | 44.922 | 11.956 |
| combined | `semantic_isolation_imports.py:483 version` | 1 | 76.348 | 0.782 |

## Active paths

Median over three diagnostic samples per mode, using a new analysis instance each time within one instrumented process. These workloads actually change a certificate, unlike the release workloads. Validation includes reconstruction. Serialization covers the decision ledger only. The exact sample values and signatures are in the diagnostic profile. These measurements cannot replace the release gates.

| Case | Mode | Analysis ms | Validation ms | Serialization ms |
| --- | --- | --- | --- | --- |
| sem_bookmarks | cold | 1003.071 | 1106.229 | 0.618 |
| sem_bookmarks | prepared | 1049.730 | 1265.974 | 0.770 |
| sem_head | cold | 907.348 | 1008.604 | 0.867 |
| sem_head | prepared | 947.852 | 1069.645 | 0.832 |
| sem_keys | cold | 1430.393 | 1113.761 | 0.083 |
| sem_keys | prepared | 833.773 | 1268.023 | 0.110 |
| sem_binary | cold | 2001.480 | 1952.270 | 0.509 |
| sem_binary | prepared | 1546.071 | 1656.242 | 0.499 |
| sem_collection | cold | 1463.932 | 1391.693 | 2.429 |
| sem_collection | prepared | 1871.135 | 1152.409 | 2.273 |
| sem_merchant | cold | 1958.705 | 1779.496 | 1.106 |
| sem_merchant | prepared | 1708.444 | 1958.258 | 1.735 |
| sem_cron | cold | 1155.969 | 1169.666 | 0.223 |
| sem_cron | prepared | 1061.491 | 980.053 | 0.144 |

See [comparison verification](../../docs/DASHBOARD_REVIEW.md#lifecycle-comparison) for browser and export measurements. Reproduce the boundary using [these commands](COMMANDS.md).

## Interpretation

For Riprova the syntax inventory fell from 50 to 27 import scans and
212 to 147 calls to `ast.parse`. Index construction still ran twice,
and the inherited receiver pipeline still runs before the additional
proofs. In this profile the successor proposals cost 0.211 ms inclusive.
The active cost here is dominated by the predecessor, including the
version and import checks, even though no lifecycle certificate is added.
Compared within the trial, the successor saved 16.404 ms at the median
against semantic. It still exceeded 120% of shipped by about 0.531 ms.
The python-aioretry excess over its limit was about 0.100 ms. Neither
margin passes. Avoid attributing changes between trials to an optimization
without accounting for the changing shipped times and substantial tail
variance.

The instrumented diagnostics overlapped other local checks. Call counts
are more informative here than absolute times. Preparation was sometimes
slower. The independent reconstruction of active proofs can be as costly
as selection. Reusing a final certificate as its own validator would
invalidate this comparison. The next performance experiments should
separate immutable per-revision binding inventories from independent
execution and proof validation.

# Cost of evidence

[Release policy](RELEASE.md) · [Cold workers](../../scripts/benchmark_meridian.py) · [Optimized adapter](../../scripts/meridian_runtime.py) · [Development diagnostic](profile.json) · [First trial](resources.json) · [Host log](host-load.json)

## Baseline and hypothesis

The [Prism trial](../prism-v1/resources.json) remains a release veto.
Riprova's 217.747 ms median exceeded shipped by 20.155516%, or about
0.282 ms over the allowed median. That case did not exercise the new
Prism proof search. Profiling before optimization found repeated syntax
indexing, client scope construction, provider resolution and evidence
reconstruction in the inherited ladder. Counts in a full run including
validation differ from those in the inference-only diagnostic below.

For an eligible edit, one request can carry the same client code in both
revisions. Check all file names, all client, helper and fixture bytes,
the version, size and the allowed provider and constants boundary.
Prepare that local syntax once, serialize the client trace and rehydrate
separate argument structures. Validate each library, branch direction
and revision's edge identity independently. A change outside the boundary
falls back to the original path. No final decision is a validation oracle.
The original validator reconstructs the proof. A validating warm-up also
compares the resulting orders and signatures with an unoptimized parent.

## Development profile

Run `make profile-meridian`. The profiled CPU costs below overlap.
The two rows per workload are single observations in the same process
with different import warmth, interpreter state and load. Counts and
timings include initial imports. They do not establish a release pass.
Memory here is a cumulative high-water reading.

| Input | Parent path | CPU ms | Parses | Index builds | Client scopes | Traces | Library checks | Peak MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| aioretry_policy | inherited | 354.30 | 41 | 2 | 0 | 0 | 0 | 104.09 |
| aioretry_policy | prepared_clients | 342.07 | 18 | 2 | 0 | 0 | 0 | 106.70 |
| riprova_timeout | inherited | 919.32 | 179 | 2 | 4 | 24 | 2 | 119.98 |
| riprova_timeout | prepared_clients | 1010.65 | 132 | 2 | 2 | 15 | 2 | 120.12 |
| traitlets | inherited | 5973.09 | 68 | 2 | 0 | 0 | 0 | 206.27 |
| traitlets | prepared_clients | 6125.76 | 68 | 2 | 0 | 0 | 0 | 214.34 |

The active slice starts with an authenticated parent. Values are CPU
milliseconds for search, independent check plus completeness replay and
signature construction. Zero-claim cases measure bounded unsuccessful
search. These are distinct from end-to-end cold timings.

| Case | Changes | Cold search | Check | Signature | Prepared search | Check | Signature |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| prism_008 | 2 | 54.955 | 106.023 | 0.130 | 23.225 | 189.186 | 0.145 |
| prism_072 | 7 | 218.400 | 570.456 | 0.545 | 35.813 | 470.704 | 0.374 |
| prism_145 | 4 | 69.636 | 146.767 | 0.231 | 18.043 | 130.237 | 0.237 |
| prism_242 | 0 | 49.102 | 49.719 | 0.026 | 48.148 | 48.362 | 0.044 |
| prism_277 | 1 | 40.496 | 78.843 | 0.072 | 24.482 | 80.615 | 0.075 |
| prism_310 | 0 | 18.060 | 18.890 | 0.035 | 18.541 | 19.375 | 0.034 |
| prism_320 | 0 | 3.575 | 3.213 | 0.025 | 2.622 | 3.448 | 0.027 |

## First official cold trial

CPython 3.12.0, macOS-26.6.2-arm64-arm-64bit, seed 11. Each
workload uses 18 warm-ups then 36 complete rotations including reversals.
This gives 36 measured fresh processes per engine per workload and
1,998 child processes overall. No sample trimming.
Total elapsed time was 40.88 minutes. Host CPU
utilization was 15.1% on the launch check.
The interval median was 28.3%.
No other CodeImpact evaluation or browser run was scheduled concurrently.
This is a shared, non-isolated computer. Other processes, clock changes,
disk caches and warm-up effects can influence small differences.

The timed interval ends after the candidate decisions and before the
independent replay and signature. Peak is the process high-water mark at
that boundary. The separate validation and end-to-end samples remain in
the raw receipt. All comparisons use unrounded medians against **each**
reference. Table values are rounded for display. A positive delta is
additional Meridian cost. Variance is in ms².

### aioretry_policy

**Fail** at +25% time and +12 MiB.
Worst overhead was +26.2322% against shipped.
The earlier Prism trial's combined median was 79.717 ms.
Input digest `1f8aa5d49bf2afdd7cb88089dd4bb35fc013f27fb7a29a31da97c92ef0571227`.

| Engine | Median ms | p95 ms | Variance | Peak MiB | Δ time % | Δ MiB | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| shipped | 64.250 | 75.799 | 24.28 | 63.547 | +26.232 | +3.531 | FAIL |
| async | 65.137 | 76.240 | 23.33 | 64.094 | +24.513 | +2.984 | pass |
| policy | 73.415 | 111.577 | 148.15 | 65.031 | +10.474 | +2.047 | pass |
| transfer | 80.156 | 93.718 | 40.81 | 64.875 | +1.182 | +2.203 | pass |
| http | 80.260 | 102.459 | 51.69 | 65.062 | +1.051 | +2.016 | pass |
| scope | 79.529 | 105.486 | 245.11 | 66.172 | +1.980 | +0.906 | pass |
| package | 79.661 | 126.519 | 572.80 | 65.672 | +1.811 | +1.406 | pass |
| batch | 79.876 | 109.695 | 286.71 | 65.969 | +1.538 | +1.109 | pass |
| exported | 79.661 | 114.359 | 222.63 | 65.688 | +1.811 | +1.391 | pass |
| arguments | 79.593 | 88.436 | 63.63 | 65.219 | +1.898 | +1.859 | pass |
| receivers | 79.256 | 105.134 | 175.04 | 66.547 | +2.331 | +0.531 | pass |
| semantic | 81.054 | 115.963 | 101.48 | 65.750 | +0.061 | +1.328 | pass |
| lifecycle | 81.976 | 86.918 | 25.18 | 64.500 | -1.064 | +2.578 | pass |
| safe_runner | 79.078 | 92.965 | 106.56 | 65.875 | +2.562 | +1.203 | pass |
| atlas | 79.172 | 86.728 | 17.42 | 65.422 | +2.440 | +1.656 | pass |
| horizon | 79.003 | 89.413 | 172.26 | 66.172 | +2.658 | +0.906 | pass |
| prism | 80.124 | 108.975 | 123.61 | 67.219 | +1.223 | -0.141 | pass |
| combined | 81.104 | 107.441 | 107.63 | 67.078 | +0.000 | +0.000 | candidate |

Median verification 64.441 ms. Median signature 8.341 ms. Median end-to-end 153.907 ms. Maximum verified peak 69.344 MiB.

### riprova_timeout

**Pass** at +20% time and +12 MiB.
Worst overhead was +18.2431% against shipped.
The earlier Prism trial's combined median was 217.747 ms.
Input digest `228bd8160b1d46b563701330464a832f415e25803a87a5124ed2dff3a42daf84`.

| Engine | Median ms | p95 ms | Variance | Peak MiB | Δ time % | Δ MiB | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| shipped | 171.606 | 207.962 | 97.40 | 71.141 | +18.243 | +4.703 | pass |
| async | 186.830 | 232.671 | 253.12 | 72.844 | +8.608 | +3.000 | pass |
| policy | 186.379 | 274.453 | 8074.53 | 73.734 | +8.871 | +2.109 | pass |
| transfer | 187.890 | 235.443 | 39959.00 | 73.266 | +7.995 | +2.578 | pass |
| http | 188.716 | 248.962 | 309.96 | 73.359 | +7.522 | +2.484 | pass |
| scope | 187.414 | 231.208 | 198.51 | 72.312 | +8.269 | +3.531 | pass |
| package | 186.399 | 258.162 | 323.32 | 73.688 | +8.859 | +2.156 | pass |
| batch | 186.518 | 201.612 | 65.33 | 72.484 | +8.790 | +3.359 | pass |
| exported | 186.660 | 203.238 | 56.00 | 73.188 | +8.707 | +2.656 | pass |
| arguments | 186.188 | 213.519 | 68.85 | 72.516 | +8.982 | +3.328 | pass |
| receivers | 188.036 | 223.490 | 109.13 | 72.219 | +7.911 | +3.625 | pass |
| semantic | 234.968 | 305.277 | 336.17 | 76.281 | -13.643 | -0.438 | pass |
| lifecycle | 207.334 | 218.661 | 194.20 | 73.734 | -2.133 | +2.109 | pass |
| safe_runner | 204.177 | 283.278 | 402.68 | 75.625 | -0.620 | +0.219 | pass |
| atlas | 203.882 | 241.701 | 1352.98 | 75.859 | -0.476 | -0.016 | pass |
| horizon | 204.164 | 268.648 | 511.44 | 75.422 | -0.613 | +0.422 | pass |
| prism | 203.760 | 255.646 | 185.20 | 75.531 | -0.416 | +0.312 | pass |
| combined | 202.912 | 247.690 | 135.88 | 75.844 | +0.000 | +0.000 | candidate |

Median verification 419.832 ms. Median signature 21.613 ms. Median end-to-end 644.692 ms. Maximum verified peak 82.359 MiB.

### traitlets

**Pass** at +10% time and +12 MiB.
Worst overhead was +3.3995% against shipped.
The earlier Prism trial's combined median was 1574.793 ms.
Input digest `614b8775da99cdbd5693daa15b5084f49659d6654cd1a7269a39b200123d69cc`.

| Engine | Median ms | p95 ms | Variance | Peak MiB | Δ time % | Δ MiB | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| shipped | 1461.124 | 1932.724 | 85336.71 | 150.297 | +3.399 | +7.500 | pass |
| async | 1488.127 | 2001.966 | 19558.09 | 154.891 | +1.523 | +2.906 | pass |
| policy | 1479.354 | 2420.613 | 112376.95 | 159.422 | +2.125 | -1.625 | pass |
| transfer | 1484.110 | 1799.738 | 28006.82 | 156.469 | +1.798 | +1.328 | pass |
| http | 1498.122 | 1922.225 | 34088.54 | 153.859 | +0.846 | +3.938 | pass |
| scope | 1474.958 | 2220.827 | 52902.40 | 151.078 | +2.430 | +6.719 | pass |
| package | 1477.417 | 1930.993 | 15705.28 | 146.844 | +2.259 | +10.953 | pass |
| batch | 1486.000 | 2030.490 | 27110.32 | 157.047 | +1.668 | +0.750 | pass |
| exported | 1465.502 | 1571.833 | 147432.53 | 154.547 | +3.091 | +3.250 | pass |
| arguments | 1483.189 | 1932.981 | 74734.52 | 156.500 | +1.861 | +1.297 | pass |
| receivers | 1485.237 | 1687.667 | 39651.04 | 156.516 | +1.721 | +1.281 | pass |
| semantic | 1485.356 | 1612.076 | 241192.11 | 153.766 | +1.713 | +4.031 | pass |
| lifecycle | 1488.645 | 1736.540 | 218000.72 | 155.422 | +1.488 | +2.375 | pass |
| safe_runner | 1484.321 | 2276.993 | 123319.98 | 151.688 | +1.784 | +6.109 | pass |
| atlas | 1486.678 | 2423.773 | 56658.94 | 152.156 | +1.622 | +5.641 | pass |
| horizon | 1500.781 | 1779.832 | 35464.59 | 154.516 | +0.667 | +3.281 | pass |
| prism | 1488.301 | 2553.957 | 68004.55 | 158.031 | +1.511 | -0.234 | pass |
| combined | 1510.794 | 2524.948 | 144561.90 | 157.797 | +0.000 | +0.000 | candidate |

Median verification 2439.884 ms. Median signature 168.532 ms. Median end-to-end 4134.272 ms. Maximum verified peak 194.875 MiB.

## Interpretation and release decision

**Timing veto on python-aioretry.** The candidate median was 81.104 ms.
At the measured shipped median, the ceiling was 80.312 ms. The excess
was 0.792 ms (1.232 percentage points of shipped time). All other
50 timing comparisons and all 51 memory comparisons passed. The largest
additional peak RSS was 10.953 MiB on Traitlets against the package
reference. The first observation stands. No later trial was substituted.

The [initial Prism profile](prism-profile.txt) contains the leading
cumulative costs before optimization. In the final Riprova diagnostic,
client scope construction fell from four to two and client tracing from
24 to 15. The two library checks remained independent. Parse calls fell
from 179 to 132. Both paths still built two indexes and computed 414
digests. The instrumented CPU time itself rose on this one pair of runs.
The controlled median was 202.912 ms against Prism's 203.760 ms in this
trial, a difference of 0.848 ms. The shipped reference was also different
from the earlier trial. The measured +18.243% against shipped clears
Riprova's +20% limit by 3.015 ms. The data do not isolate how much of the
difference across trials came from immutable reuse.

The new client preparation path performed no scope or trace work on
python-aioretry. Both passes walked the same number of syntax nodes
and built two indexes. The first profile includes cold imports. Its
41 versus 18 parses cannot be attributed to that optimization. In the
cold trial Meridian cost 0.980 ms more than Prism on this workload.
That small difference and shared-host variance preclude attributing the
whole regression to a single function. Profile initialization, syntax
and proof construction in separate fresh workers on this path before
attempting another optimization. Keep the unchanged limits.

The largest successful proof group in the active diagnostic was
`prism_072`. Reconstructing seven proofs and checking completeness took
570.456 ms of CPU in the cold diagnostic versus 470.704 ms prepared.
Even on this small case, verification dominates signature construction.
No proof-active diagnostic replaces one of the three release workloads.

Host activity increased during the last two sampling intervals to 40.9%
and 55.7% respectively. These samples overlap the end of Traitlets.
This limits the interpretation of its tail latency. All 36 rotations
remain included, with no exclusions for host activity. Preliminary busy
host checks during development launched no timed worker. The recorded
run is the first official invocation.

# First uncached Horizon trial

[Raw measurements](resources.json) · [Host load](host-load.json) ·
[Active-path profile](PROFILE.md) · [Protocol](RELEASE.md) ·
[Atlas baseline](../atlas-v1/PERFORMANCE.md)

The schedule uses 16 arms per workload. Each has one validating warm-up
and 32 timed fresh processes, with all 16 rotations of the arm list and
their reverses. Across three workloads that is 48 warm-ups and 1,536
timed processes. Cold analysis includes the previous graph and evidence
layers, Atlas and all 18 new projections. Every reference runs its own
engine. Worker startup, imports and request decoding precede the analysis
timer. Peak is the process high-water mark through analysis, including
imports. Validation and signatures are measured separately where available.
Inclusive cost ends after hashing. The cold gate uses exact integer
median comparisons, against each predecessor separately. It also checks
that peak RSS exceeds no predecessor's peak by more than 12 MiB.
Warm-ups contribute no timing observations.

## Overall gate


| Workload | Shipped ms | Atlas ms | Horizon ms | Worst overhead | Limit | Max additional MiB | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| aioretry_policy | 63.438 | 77.908 | 77.557 | +22.257% vs shipped | 25% | 2.625 vs async | Pass |
| riprova_timeout | 174.684 | 209.805 | 209.365 | +19.853% vs shipped | 20% | 3.016 vs arguments | Pass |
| traitlets | 1,539.209 | 1,535.716 | 1,550.865 | +1.153% vs async | 10% | 4.234 vs exported | Pass |

CPython 3.12.0, macOS-26.6.2-arm64-arm-64bit, 15 logical CPUs, seed 11.
Full schedule wall time 1773.6 seconds. The prior Atlas Riprova result was +19.614% against a +20% limit. Comparisons within this run use its own timings for Atlas and every other engine.

### Host conditions

Last pre-launch sample 18.7% busy. Across 30 one-minute host intervals including the trial, CPU utilization ranged from 15.4% to 31.4% with median 19.55%. No other project benchmark, browser suite or evaluator ran alongside the schedule. This is a shared development laptop. Background OS and interactive work, thermal changes, core assignment and timer variance can affect overhead, especially near a limit. The first trial remains authoritative. No diagnostic repeat substitutes for it.

### Inclusive costs


| Workload | Arm | Analysis ms | Verify ms | Hash ms | Inclusive ms | Inclusive p95 ms | Verified max MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| aioretry_policy | atlas | 77.908 | 60.629 | 7.656 | 146.527 | 152.766 | 66.969 |
| aioretry_policy | horizon | 77.557 | 60.778 | 7.959 | 145.819 | 155.332 | 67.188 |
| riprova_timeout | atlas | 209.805 | 425.291 | 21.694 | 656.722 | 673.951 | 79.578 |
| riprova_timeout | horizon | 209.365 | 426.313 | 21.642 | 658.365 | 677.547 | 79.828 |
| traitlets | atlas | 1,535.716 | 2,465.150 | 178.129 | 4,195.769 | 4,399.229 | 178.750 |
| traitlets | horizon | 1,550.865 | 2,506.007 | 176.126 | 4,230.175 | 4,624.960 | 179.172 |

Each median is computed independently. Their sums need not equal the median of the total.

## aioretry_policy

Input SHA-256 `1f8aa5d49bf2afdd7cb88089dd4bb35fc013f27fb7a29a31da97c92ef0571227`. Delta compares Horizon with that row. Timings in milliseconds and population variance in squared milliseconds. RSS in MiB. Percentiles use the nearest rank.

| Engine | Median | p90 | p95 | Max | Variance | Peak | Δ ms | Δ time | Δ peak | Time | RSS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 63.438 | 64.382 | 64.794 | 66.178 | 1.749 | 63.062 | 14.120 | +22.257% | 2.312 | Pass | Pass |
| async | 64.801 | 66.291 | 66.607 | 68.280 | 3.409 | 62.750 | 12.757 | +19.686% | 2.625 | Pass | Pass |
| policy | 71.186 | 74.488 | 76.473 | 76.851 | 4.445 | 63.281 | 6.371 | +8.950% | 2.094 | Pass | Pass |
| transfer | 78.455 | 81.500 | 81.959 | 86.060 | 6.010 | 64.188 | -0.898 | -1.144% | 1.188 | Pass | Pass |
| http | 78.700 | 81.510 | 82.602 | 84.088 | 5.223 | 64.016 | -1.142 | -1.452% | 1.359 | Pass | Pass |
| scope | 78.333 | 80.367 | 81.438 | 82.094 | 5.097 | 63.547 | -0.776 | -0.990% | 1.828 | Pass | Pass |
| package | 77.919 | 80.426 | 81.131 | 81.912 | 5.448 | 64.094 | -0.362 | -0.464% | 1.281 | Pass | Pass |
| batch | 78.884 | 80.552 | 80.952 | 81.635 | 3.062 | 63.438 | -1.327 | -1.682% | 1.938 | Pass | Pass |
| exported | 78.320 | 79.998 | 80.725 | 81.776 | 3.585 | 63.469 | -0.763 | -0.974% | 1.906 | Pass | Pass |
| arguments | 78.686 | 80.916 | 84.236 | 86.519 | 6.564 | 63.391 | -1.129 | -1.435% | 1.984 | Pass | Pass |
| receivers | 78.640 | 80.419 | 80.538 | 85.433 | 3.581 | 63.375 | -1.082 | -1.376% | 2.000 | Pass | Pass |
| semantic | 79.580 | 82.427 | 83.873 | 84.714 | 5.010 | 63.875 | -2.022 | -2.541% | 1.500 | Pass | Pass |
| lifecycle | 80.196 | 83.215 | 86.349 | 87.697 | 7.398 | 64.016 | -2.639 | -3.291% | 1.359 | Pass | Pass |
| safe_runner | 79.073 | 81.171 | 81.947 | 88.207 | 8.162 | 63.266 | -1.515 | -1.917% | 2.109 | Pass | Pass |
| atlas | 77.908 | 79.339 | 80.263 | 80.806 | 4.193 | 65.469 | -0.350 | -0.450% | -0.094 | Pass | Pass |
| Horizon | 77.557 | 79.460 | 83.655 | 93.577 | 12.105 | 65.375 | — | — | — | — | — |


## riprova_timeout

Input SHA-256 `228bd8160b1d46b563701330464a832f415e25803a87a5124ed2dff3a42daf84`. Delta compares Horizon with that row. Timings in milliseconds and population variance in squared milliseconds. RSS in MiB. Percentiles use the nearest rank.

| Engine | Median | p90 | p95 | Max | Variance | Peak | Δ ms | Δ time | Δ peak | Time | RSS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 174.684 | 177.799 | 178.542 | 178.898 | 7.814 | 71.547 | 34.681 | +19.853% | 2.203 | Pass | Pass |
| async | 192.013 | 194.267 | 197.393 | 199.300 | 13.693 | 71.406 | 17.352 | +9.037% | 2.344 | Pass | Pass |
| policy | 191.753 | 197.324 | 199.708 | 199.741 | 21.511 | 70.984 | 17.612 | +9.185% | 2.766 | Pass | Pass |
| transfer | 192.097 | 195.723 | 197.795 | 208.407 | 18.786 | 71.500 | 17.268 | +8.989% | 2.250 | Pass | Pass |
| http | 191.671 | 195.988 | 199.972 | 203.520 | 26.310 | 71.297 | 17.694 | +9.232% | 2.453 | Pass | Pass |
| scope | 190.411 | 194.569 | 197.128 | 219.885 | 43.111 | 71.703 | 18.954 | +9.954% | 2.047 | Pass | Pass |
| package | 191.888 | 198.255 | 198.444 | 198.479 | 23.024 | 70.969 | 17.477 | +9.108% | 2.781 | Pass | Pass |
| batch | 191.626 | 195.277 | 200.256 | 201.394 | 24.185 | 70.922 | 17.739 | +9.257% | 2.828 | Pass | Pass |
| exported | 191.512 | 197.111 | 198.817 | 200.067 | 30.319 | 71.188 | 17.854 | +9.322% | 2.562 | Pass | Pass |
| arguments | 189.951 | 195.213 | 203.625 | 204.956 | 31.729 | 70.734 | 19.415 | +10.221% | 3.016 | Pass | Pass |
| receivers | 190.457 | 193.986 | 198.532 | 226.304 | 59.370 | 72.438 | 18.909 | +9.928% | 1.312 | Pass | Pass |
| semantic | 242.895 | 247.986 | 252.101 | 263.286 | 55.137 | 75.266 | -33.530 | -13.804% | -1.516 | Pass | Pass |
| lifecycle | 212.212 | 218.014 | 222.084 | 228.236 | 37.135 | 72.625 | -2.847 | -1.342% | 1.125 | Pass | Pass |
| safe_runner | 208.484 | 213.654 | 216.660 | 220.414 | 24.544 | 74.078 | 0.881 | +0.423% | -0.328 | Pass | Pass |
| atlas | 209.805 | 212.788 | 214.535 | 219.471 | 23.713 | 73.203 | -0.440 | -0.210% | 0.547 | Pass | Pass |
| Horizon | 209.365 | 212.299 | 223.140 | 272.627 | 154.724 | 73.750 | — | — | — | — | — |


## traitlets

Input SHA-256 `614b8775da99cdbd5693daa15b5084f49659d6654cd1a7269a39b200123d69cc`. Delta compares Horizon with that row. Timings in milliseconds and population variance in squared milliseconds. RSS in MiB. Percentiles use the nearest rank.

| Engine | Median | p90 | p95 | Max | Variance | Peak | Δ ms | Δ time | Δ peak | Time | RSS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 1,539.209 | 1,618.800 | 1,754.656 | 1,775.721 | 7,191.718 | 150.469 | 11.656 | +0.757% | 0.000 | Pass | Pass |
| async | 1,533.191 | 1,652.365 | 1,707.469 | 1,770.529 | 6,631.406 | 149.297 | 17.674 | +1.153% | 1.172 | Pass | Pass |
| policy | 1,536.579 | 1,660.890 | 1,665.512 | 1,762.484 | 5,776.681 | 151.125 | 14.287 | +0.930% | -0.656 | Pass | Pass |
| transfer | 1,553.846 | 1,639.079 | 1,640.966 | 1,803.418 | 5,222.964 | 146.938 | -2.980 | -0.192% | 3.531 | Pass | Pass |
| http | 1,538.222 | 1,707.144 | 2,224.074 | 2,963.381 | 78,682.472 | 157.750 | 12.643 | +0.822% | -7.281 | Pass | Pass |
| scope | 1,559.042 | 1,648.000 | 1,670.410 | 1,685.394 | 4,698.334 | 154.812 | -8.176 | -0.524% | -4.344 | Pass | Pass |
| package | 1,545.531 | 1,685.944 | 1,719.011 | 3,025.486 | 72,688.709 | 154.594 | 5.334 | +0.345% | -4.125 | Pass | Pass |
| batch | 1,554.440 | 1,649.529 | 1,703.160 | 1,878.828 | 8,049.020 | 154.125 | -3.574 | -0.230% | -3.656 | Pass | Pass |
| exported | 1,536.182 | 1,645.626 | 1,670.721 | 1,670.970 | 5,596.970 | 146.234 | 14.683 | +0.956% | 4.234 | Pass | Pass |
| arguments | 1,548.486 | 1,643.683 | 1,715.017 | 1,735.011 | 5,546.708 | 150.219 | 2.379 | +0.154% | 0.250 | Pass | Pass |
| receivers | 1,547.513 | 1,690.107 | 1,724.770 | 2,893.132 | 59,872.421 | 149.453 | 3.353 | +0.217% | 1.016 | Pass | Pass |
| semantic | 1,560.137 | 1,692.723 | 2,025.260 | 2,399.668 | 33,522.326 | 152.797 | -9.272 | -0.594% | -2.328 | Pass | Pass |
| lifecycle | 1,551.959 | 1,738.905 | 1,825.158 | 1,919.615 | 11,807.699 | 147.875 | -1.093 | -0.070% | 2.594 | Pass | Pass |
| safe_runner | 1,545.218 | 1,699.495 | 1,743.273 | 1,844.418 | 7,918.994 | 148.609 | 5.647 | +0.365% | 1.859 | Pass | Pass |
| atlas | 1,535.716 | 1,628.073 | 1,650.287 | 1,657.851 | 4,183.818 | 147.703 | 15.149 | +0.986% | 2.766 | Pass | Pass |
| Horizon | 1,550.865 | 1,674.589 | 1,732.405 | 1,913.506 | 8,703.336 | 150.469 | — | — | — | — | — |

Use `make verify-horizon-resources` for sample and signature reconstruction. Use `make audit-horizon` as well for the raw receipt hash, case signatures and release decision. `make benchmark-horizon` with a new OUTPUT path runs a separate, non-authoritative schedule. The measured workloads do not exercise every new proof. See the separate diagnostic profile for expensive active paths.
## Interpretation

The tightest bound is **Riprova**. Its 209.365 ms median leaves
0.256 ms before the 20% ceiling. The same-run Atlas median was
209.805 ms, 20.105% over the current shipped median. That differs
from Atlas's original 19.614% observation, which remains unchanged.
Horizon was 0.210% faster than Atlas on this workload. This single
difference is smaller than ordinary variability in the sample.
The 223.140 ms p95 and 272.627 ms maximum make a claim of durable
headroom especially inappropriate.

Median slack was 1.740 ms for python-aioretry and 135.645 ms for
Traitlets. Horizon used at most 4.234 MiB more peak memory than any
comparator. The worst time comparator was shipped for both smaller
inputs and the async projection for Traitlets. The largest incremental
analysis RSS was against the exported-helper projection on Traitlets.
The separate verification pass takes substantial time on all three
workloads. On Riprova it adds a median 426.313 ms beyond the analysis
boundary. On Traitlets it adds 2,506.007 ms. The shared proof pipeline
remains a practical limitation even though the formal gates pass.

An independent agent recomputed all 45 time and 45 memory checks from
the raw samples, found 1,584 distinct worker PIDs, checked every previous
output signature and matched the two applicable development projections.
Traitlets has no development-record counterpart. Its Horizon signature
is checked by direct replay. No new timing observation replaces the first.

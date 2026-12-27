# First official uncached Atlas trial

[Raw process records](resources.json) · [Host context](host-load.json) · [Active path costs](PROFILE.md) · [Previous trial](../safe-runner-v1/PERFORMANCE.md)

The resource gate passed. Every workload must meet its median time and maximum RSS bounds against all 14 references. The 12 MiB allowance compares the maximum peak in each arm. The worst memory and time comparators can differ. Timing decisions compare integer sums of the middle two samples before rounding.

| Workload | Shipped ms | Safe Runner ms | Atlas ms | Worst increase | Limit | Max extra MiB | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| python-aioretry | 64.219 | 78.451 | 77.649 | +20.913% vs shipped | 25% | 2.375 | Pass |
| Riprova | 176.845 | 211.947 | 211.532 | +19.614% vs shipped | 20% | 2.938 | Pass |
| Traitlets | 1541.920 | 1578.882 | 1552.902 | +1.294% vs async | 10% | 3.688 | Pass |

## Method

The [benchmark](../../scripts/benchmark_atlas.py) uses independent
processes. Each workload starts with one validating warm-up per arm,
then all 15 rotations and their reverses. The 30 timed observations per
engine per workload exclude warm-ups. The 1,395 child processes receive
the same frozen inputs as the parent trial. Workload and output signatures,
unique per-workload child PIDs, positions and exact summary calculations
are checked. Replay additionally verifies the Atlas signature on all
three original inputs. Replaying the trial does not replace the timings.

Analysis starts after request decoding and engine creation, and ends
before validation and hashing. Peak RSS is the process high-water mark
through analysis, including imports. The combined timer includes all
Atlas alternative orders and independent inherited analysis. Individual
counterfactual projections are not separate engines in this trial.
Elapsed verification and signatures are recorded separately for Atlas.
The end-to-end interval includes all three stages including timer
boundaries. It excludes startup, transport and UI work. Only analysis
time and its peak are directly comparable across engines. A percentile
uses nearest rank. Variance is population variance across the timed
analysis observations in squared milliseconds.

CPython 3.12.0, seed 11, macOS-26.6.2-arm64-arm-64bit, 15 logical CPUs.
The collection took 1515.7 seconds. No CodeImpact
evaluation, browser or profiling workloads were run concurrently.
The last three-second preflight sample recorded 17.8% busy at
2026-12-27T12:00:27+00:00. The 26 one-minute intervals overlapping
collection averaged 23.8% busy (range 17.8–33.0%).
The final interval can extend past the last worker. Whole-machine CPU
utilization includes background applications. The load averages in
the raw receipt measure runnable demand. These are shared laptop
observations and cannot predict latency on a dedicated host.
No sample was removed or replaced.

## Interpretation

Riprova's analysis median was only about 0.68 ms below 1.2 times the
shipped median. That margin is too small to predict a repeat pass on
another host. Relative to Safe Runner in this trial, Atlas took about
0.80 ms less on python-aioretry and 0.42 ms less on Riprova. Treat these
small differences as observations. The new rules are mostly inactive on
the gate workloads. A faster projection on an active case cannot explain
small fluctuations in inherited work here.

The larger practical cost on Riprova is verification. Its 432.867 ms
median exceeds twice the combined analysis median. Traitlets analysis
also has substantial dispersion, and the verified median exceeds four
seconds. These are separate from the preserved historical gate.
The [active profiles](PROFILE.md) show where request-local reuse paid
off and where repeated validation continues to dominate. Future work
should budget total latency as an additional metric, preserving this
clock for historical comparisons.

## Atlas verification and full cost

| Case | Stage | Median ms | p90 ms | p95 ms | Max ms | Variance ms² | Verified peak MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| python-aioretry | verification | 61.547 | 62.975 | 63.708 | 66.857 | 2.680 | — |
| python-aioretry | signature | 7.906 | 8.404 | 8.515 | 8.540 | 0.145 | — |
| python-aioretry | end_to_end | 147.151 | 149.827 | 150.771 | 160.950 | 13.083 | 67.797 |
| Riprova | verification | 432.867 | 439.395 | 439.691 | 447.179 | 31.978 | — |
| Riprova | signature | 21.969 | 22.978 | 23.071 | 23.479 | 0.447 | — |
| Riprova | end_to_end | 666.576 | 673.911 | 676.411 | 688.261 | 66.400 | 79.422 |
| Traitlets | verification | 2478.696 | 2714.587 | 3218.017 | 3737.546 | 70554.472 | — |
| Traitlets | signature | 179.527 | 203.446 | 213.707 | 275.060 | 390.475 | — |
| Traitlets | end_to_end | 4204.800 | 4724.747 | 5441.854 | 5806.330 | 153357.916 | 188.031 |

## Reference-by-reference measurements

Time and memory deltas use Atlas minus each named reference. A positive value means Atlas costs more. Maximum and peak use timed samples only.

### python-aioretry

Input SHA-256 `1f8aa5d49bf2afdd7cb88089dd4bb35fc013f27fb7a29a31da97c92ef0571227`

| Engine | Median ms | p90 ms | p95 ms | Max ms | Variance ms² | Peak MiB | Δ ms | Δ time | Δ MiB | Δ RSS | Failed bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 64.219 | 65.424 | 65.931 | 67.501 | 1.105 | 63.438 | +13.430 | +20.913% | +2.078 | +3.276% | None |
| async | 65.001 | 66.042 | 66.612 | 74.284 | 3.271 | 63.141 | +12.648 | +19.459% | +2.375 | +3.761% | None |
| policy | 72.018 | 75.080 | 77.058 | 87.138 | 9.515 | 64.438 | +5.631 | +7.819% | +1.078 | +1.673% | None |
| transfer | 79.469 | 81.195 | 82.406 | 86.076 | 2.721 | 64.281 | -1.820 | -2.290% | +1.234 | +1.920% | None |
| http | 79.781 | 80.790 | 81.203 | 86.117 | 2.305 | 64.000 | -2.132 | -2.673% | +1.516 | +2.368% | None |
| scope | 79.625 | 81.468 | 82.495 | 82.669 | 1.809 | 64.531 | -1.976 | -2.482% | +0.984 | +1.525% | None |
| package | 79.217 | 81.944 | 83.197 | 85.372 | 3.104 | 64.719 | -1.568 | -1.979% | +0.797 | +1.231% | None |
| batch | 80.360 | 83.391 | 84.261 | 85.531 | 3.596 | 63.844 | -2.711 | -3.373% | +1.672 | +2.619% | None |
| exported | 79.750 | 81.149 | 83.974 | 87.193 | 4.265 | 64.578 | -2.101 | -2.634% | +0.938 | +1.452% | None |
| arguments | 79.247 | 80.320 | 80.610 | 80.812 | 0.951 | 65.031 | -1.598 | -2.016% | +0.484 | +0.745% | None |
| receivers | 79.529 | 80.778 | 81.403 | 84.171 | 2.412 | 63.531 | -1.880 | -2.364% | +1.984 | +3.123% | None |
| semantic | 80.302 | 81.677 | 85.994 | 89.954 | 6.164 | 64.047 | -2.653 | -3.304% | +1.469 | +2.293% | None |
| lifecycle | 80.769 | 83.181 | 84.881 | 86.309 | 3.599 | 65.531 | -3.120 | -3.863% | -0.016 | -0.024% | None |
| safe_runner | 78.451 | 81.401 | 82.252 | 82.364 | 3.053 | 64.328 | -0.802 | -1.022% | +1.188 | +1.846% | None |
| combined | 77.649 | 79.224 | 79.795 | 85.912 | 4.035 | 65.516 | — | — | — | — | — |

### Riprova

Input SHA-256 `228bd8160b1d46b563701330464a832f415e25803a87a5124ed2dff3a42daf84`

| Engine | Median ms | p90 ms | p95 ms | Max ms | Variance ms² | Peak MiB | Δ ms | Δ time | Δ MiB | Δ RSS | Failed bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 176.845 | 180.667 | 185.789 | 191.232 | 13.756 | 71.344 | +34.687 | +19.614% | +2.250 | +3.154% | None |
| async | 192.691 | 195.470 | 198.469 | 201.225 | 7.191 | 70.656 | +18.841 | +9.778% | +2.938 | +4.157% | None |
| policy | 192.997 | 196.746 | 198.326 | 199.413 | 7.488 | 71.344 | +18.535 | +9.604% | +2.250 | +3.154% | None |
| transfer | 193.333 | 206.585 | 210.213 | 211.809 | 42.073 | 72.203 | +18.199 | +9.413% | +1.391 | +1.926% | None |
| http | 193.763 | 197.187 | 198.253 | 205.556 | 11.205 | 70.656 | +17.769 | +9.171% | +2.938 | +4.157% | None |
| scope | 193.137 | 195.966 | 196.874 | 205.343 | 8.498 | 70.734 | +18.395 | +9.525% | +2.859 | +4.042% | None |
| package | 193.238 | 198.023 | 200.008 | 203.843 | 10.646 | 71.594 | +18.294 | +9.467% | +2.000 | +2.794% | None |
| batch | 193.316 | 196.978 | 199.475 | 213.260 | 18.526 | 71.438 | +18.216 | +9.423% | +2.156 | +3.018% | None |
| exported | 194.248 | 197.909 | 207.559 | 217.255 | 30.284 | 71.469 | +17.284 | +8.898% | +2.125 | +2.973% | None |
| arguments | 192.758 | 197.190 | 204.162 | 233.886 | 63.196 | 73.500 | +18.775 | +9.740% | +0.094 | +0.128% | None |
| receivers | 193.589 | 196.093 | 201.738 | 213.419 | 23.074 | 70.953 | +17.943 | +9.269% | +2.641 | +3.722% | None |
| semantic | 244.806 | 249.348 | 251.189 | 258.457 | 16.935 | 75.750 | -33.274 | -13.592% | -2.156 | -2.847% | None |
| lifecycle | 214.656 | 220.867 | 235.044 | 249.128 | 57.270 | 75.031 | -3.124 | -1.455% | -1.438 | -1.916% | None |
| safe_runner | 211.947 | 217.382 | 220.015 | 220.431 | 7.997 | 73.469 | -0.415 | -0.196% | +0.125 | +0.170% | None |
| combined | 211.532 | 214.599 | 218.688 | 218.990 | 10.070 | 73.594 | — | — | — | — | — |

### Traitlets

Input SHA-256 `614b8775da99cdbd5693daa15b5084f49659d6654cd1a7269a39b200123d69cc`

| Engine | Median ms | p90 ms | p95 ms | Max ms | Variance ms² | Peak MiB | Δ ms | Δ time | Δ MiB | Δ RSS | Failed bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 1541.920 | 1740.156 | 1811.760 | 1813.116 | 10443.329 | 150.062 | +10.982 | +0.712% | +1.047 | +0.698% | None |
| async | 1533.069 | 1677.919 | 1859.319 | 2079.199 | 14582.741 | 158.422 | +19.833 | +1.294% | -7.312 | -4.616% | None |
| policy | 1541.907 | 1737.432 | 1771.506 | 1943.109 | 10242.800 | 158.609 | +10.995 | +0.713% | -7.500 | -4.729% | None |
| transfer | 1545.867 | 1669.757 | 3113.037 | 4419.018 | 339566.548 | 159.359 | +7.035 | +0.455% | -8.250 | -5.177% | None |
| http | 1540.810 | 1683.684 | 1865.256 | 2247.227 | 21109.717 | 156.266 | +12.092 | +0.785% | -5.156 | -3.300% | None |
| scope | 1547.197 | 1769.999 | 1825.626 | 3010.852 | 74591.735 | 150.531 | +5.705 | +0.369% | +0.578 | +0.384% | None |
| package | 1554.437 | 1691.336 | 1807.675 | 2469.327 | 30610.092 | 147.422 | -1.535 | -0.099% | +3.688 | +2.501% | None |
| batch | 1548.689 | 1618.410 | 1746.800 | 1773.762 | 4870.079 | 148.531 | +4.214 | +0.272% | +2.578 | +1.736% | None |
| exported | 1546.873 | 1768.304 | 1918.549 | 1987.858 | 15331.085 | 154.844 | +6.029 | +0.390% | -3.734 | -2.412% | None |
| arguments | 1570.882 | 1854.104 | 2163.294 | 4229.691 | 242222.547 | 158.594 | -17.980 | -1.145% | -7.484 | -4.719% | None |
| receivers | 1547.641 | 1796.644 | 2032.271 | 2081.727 | 21780.340 | 156.094 | +5.261 | +0.340% | -4.984 | -3.193% | None |
| semantic | 1548.605 | 1700.508 | 1800.151 | 2395.670 | 27313.288 | 149.406 | +4.298 | +0.278% | +1.703 | +1.140% | None |
| lifecycle | 1550.682 | 1716.186 | 1870.951 | 2059.461 | 15611.964 | 154.234 | +2.220 | +0.143% | -3.125 | -2.026% | None |
| safe_runner | 1578.882 | 1752.498 | 1767.630 | 1786.971 | 7014.492 | 151.375 | -25.979 | -1.645% | -0.266 | -0.175% | None |
| combined | 1552.902 | 1837.126 | 1971.700 | 2010.119 | 20637.810 | 151.109 | — | — | — | — | — |

## Reproduce

Run `make verify-atlas-resources` for signature and arithmetic verification. For a distinct diagnostic use `make benchmark-atlas OUTPUT=reports/separate-trial.json` with a new output path. The first trial remains the release observation.

SHA-256 `e0d3d956a32a5f28ad879894cfba29586208c203e9e90e8fc116b21e4bfe6d53`

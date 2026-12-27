# First uncached trial

[Raw observations](resources.json) · [Host activity](host-load.json) · [Development profile](OPTIMIZATION.md) · [Rules](RELEASE.md)

The resource gate **passed**. Each workload must meet the median time limit against each of 13 references and use at most 12 MiB more maximum peak RSS than each. Comparisons use full precision. The worst timing and memory deltas can have different comparators.

| Workload | Shipped ms | Lifecycle ms | Combined ms | Worst overhead | Limit | Max extra MiB | Result |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| python-aioretry | 64.587 | 79.819 | 78.364 | +21.332% vs shipped | 25% | +1.219 | Pass |
| Riprova | 273.015 | 338.364 | 320.459 | +17.378% vs shipped | 20% | +2.516 | Pass |
| Traitlets | 1515.391 | 1543.087 | 1500.699 | +0.474% vs batch | 10% | +8.250 | Pass |

The [previous trial](../lifecycle-flow-v1/PERFORMANCE.md) recorded +25.151% on python-aioretry and +20.303% on Riprova relative to shipped. The lifecycle column above measures that frozen engine again in this trial. Compare implementations within the same run. Preparation avoids some repeated caller checks. Independent reconstruction adds work outside the analysis clock. The [profile](OPTIMIZATION.md) quantifies both costs.

## Design and limitations

* Python 3.12.0, hash seed 11, macOS-26.6.2-arm64-arm-64bit, 15 logical CPUs. Elapsed time 1700.2 seconds. The [trial](../../scripts/benchmark_safe_runner.py) launches 1,218 independent processes. Each workload starts with a validating warm-up for every arm. The 14 cyclic rotations and their reverses then give 28 timed samples per arm. No warm-up enters the timing or memory summaries.
* The timer covers analysis after request decoding and engine creation. It ends before validation and signatures. RSS is the high-water mark through analysis, including imports. Each process must match its warm-up signature. Replay checks the parent signatures, workload identities, positions and per-workload process identities. The established workloads measure overhead. They do not time the active collector setup proof.
* No concurrent CodeImpact evaluation or browser jobs. Initial ten-second CPU samples were busy enough to defer launch. The launch monitor waited for at most 20% CPU busy over three seconds. The last such sample had 81.7% idle, ending at 08:49:18 UTC on 27 December 2026. The laptop was shared with background applications and was not isolated. The 29 one-minute intervals including the benchmark averaged 38.5% busy and ranged from 25.2% to 57.8%. The last interval can extend past the final process. These auxiliary samples use whole-host CPU utilization and available memory. They are descriptive and do not filter samples. The measurements cannot establish performance on a dedicated quiet host.
* The first recording is retained regardless of the outcome. Its SHA-256 is `bda63063c89738eda15eb5cfad6d7dc85b668176963faf33099dbfddc9821917`. To collect a separate diagnostic, run `make benchmark-safe-runner OUTPUT=reports/another-uncached-run.json` from the root with an existing reports directory. It requires a new filename. Use `make profile-safe-runner` for CPU profiling separately.

## All comparisons

Time and RSS deltas compare combined with the named row. Positive means more expensive. The p95 is the 27th ordered measurement. Variance is population variance of the 28 analysis times, in squared milliseconds.

### python-aioretry

Request SHA-256 `1f8aa5d49bf2afdd7cb88089dd4bb35fc013f27fb7a29a31da97c92ef0571227`

| Engine | Median ms | p95 ms | Variance ms² | Peak MiB | Time delta | RSS delta MiB | Failed bounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| shipped | 64.587 | 149.356 | 705.031 | 64.875 | +21.332% | +1.156 | None |
| async | 64.936 | 161.746 | 1205.971 | 64.891 | +20.679% | +1.141 | None |
| policy | 72.280 | 121.921 | 509.843 | 64.812 | +8.417% | +1.219 | None |
| transfer | 79.475 | 163.845 | 1461.702 | 65.938 | -1.398% | +0.094 | None |
| http | 80.172 | 111.257 | 286.147 | 66.656 | -2.255% | -0.625 | None |
| scope | 79.097 | 153.058 | 793.776 | 66.172 | -0.927% | -0.141 | None |
| package | 79.768 | 152.934 | 753.719 | 66.250 | -1.760% | -0.219 | None |
| batch | 79.375 | 185.486 | 1028.556 | 66.172 | -1.273% | -0.141 | None |
| exported | 79.463 | 133.258 | 392.893 | 66.391 | -1.382% | -0.359 | None |
| arguments | 81.014 | 184.389 | 796.012 | 66.234 | -3.271% | -0.203 | None |
| receivers | 79.498 | 180.017 | 917.413 | 65.766 | -1.426% | +0.266 | None |
| semantic | 81.168 | 137.426 | 494.881 | 66.688 | -3.454% | -0.656 | None |
| lifecycle | 79.819 | 176.729 | 1082.220 | 66.641 | -1.823% | -0.609 | None |
| combined | 78.364 | 260.185 | 2512.335 | 66.031 | — | — | — |

### Riprova

Request SHA-256 `228bd8160b1d46b563701330464a832f415e25803a87a5124ed2dff3a42daf84`

| Engine | Median ms | p95 ms | Variance ms² | Peak MiB | Time delta | RSS delta MiB | Failed bounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| shipped | 273.015 | 678.089 | 22474.825 | 73.031 | +17.378% | +2.516 | None |
| async | 314.191 | 626.201 | 52085.996 | 74.594 | +1.995% | +0.953 | None |
| policy | 301.365 | 1071.064 | 81290.067 | 74.422 | +6.336% | +1.125 | None |
| transfer | 300.019 | 1182.318 | 150985.406 | 73.609 | +6.813% | +1.938 | None |
| http | 297.574 | 1188.714 | 475305.582 | 73.938 | +7.691% | +1.609 | None |
| scope | 296.713 | 722.422 | 31230.414 | 74.266 | +8.003% | +1.281 | None |
| package | 282.388 | 714.275 | 26212.766 | 73.766 | +13.482% | +1.781 | None |
| batch | 326.497 | 1293.877 | 167670.813 | 74.484 | -1.849% | +1.062 | None |
| exported | 314.303 | 722.531 | 26080.510 | 74.172 | +1.959% | +1.375 | None |
| arguments | 323.729 | 871.034 | 277347.525 | 74.891 | -1.010% | +0.656 | None |
| receivers | 281.081 | 935.916 | 65984.679 | 74.094 | +14.010% | +1.453 | None |
| semantic | 344.827 | 1017.348 | 62939.683 | 78.406 | -7.067% | -2.859 | None |
| lifecycle | 338.364 | 703.474 | 52433.896 | 76.172 | -5.292% | -0.625 | None |
| combined | 320.459 | 719.862 | 48962.989 | 75.547 | — | — | — |

### Traitlets

Request SHA-256 `614b8775da99cdbd5693daa15b5084f49659d6654cd1a7269a39b200123d69cc`

| Engine | Median ms | p95 ms | Variance ms² | Peak MiB | Time delta | RSS delta MiB | Failed bounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| shipped | 1515.391 | 2742.274 | 284164.931 | 159.328 | -0.969% | +0.469 | None |
| async | 1517.128 | 2772.594 | 266376.972 | 159.375 | -1.083% | +0.422 | None |
| policy | 1537.825 | 2644.288 | 238571.129 | 157.469 | -2.414% | +2.328 | None |
| transfer | 1514.753 | 2607.713 | 113893.565 | 160.531 | -0.928% | -0.734 | None |
| http | 1524.540 | 3037.784 | 361034.697 | 154.516 | -1.564% | +5.281 | None |
| scope | 1525.590 | 3217.268 | 287905.636 | 156.547 | -1.632% | +3.250 | None |
| package | 1543.240 | 2947.697 | 312792.827 | 157.984 | -2.757% | +1.812 | None |
| batch | 1493.614 | 6211.171 | 2308963.428 | 153.375 | +0.474% | +6.422 | None |
| exported | 1525.481 | 4794.078 | 1492185.912 | 154.953 | -1.625% | +4.844 | None |
| arguments | 1527.006 | 4137.638 | 671065.069 | 153.750 | -1.723% | +6.047 | None |
| receivers | 1557.794 | 4268.447 | 560532.579 | 151.547 | -3.665% | +8.250 | None |
| semantic | 1546.413 | 3066.469 | 24380685.605 | 159.688 | -2.956% | +0.109 | None |
| lifecycle | 1543.087 | 3606.720 | 450244.694 | 157.766 | -2.747% | +2.031 | None |
| combined | 1500.699 | 3251.878 | 314031.917 | 159.797 | — | — | — |

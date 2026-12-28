# Prism performance and resource limits

[Protocol](RELEASE.md) · [Cold observations](resources.json) · [Host context](host-load.json) · [Inherited trial](../horizon-v1/PERFORMANCE.md)

## Diagnostic profiles

The previous schedule put Horizon at 209.365 ms against 174.684 ms for
shipped Riprova. The 19.853% increase left about 0.256 ms before the
20% limit. Compare engines within a schedule. Changing machine activity
can easily consume that margin.

Before changing the proof layer, `make profile-horizon` recorded
[the inherited analysis](profile-horizon.json). The Riprova profile
attributed 183.72 ms self time to syntax traversal, 37.15 ms to graph work,
11.93 ms to parsing and 11.20 ms to imports in the earlier path. Many
small visits accumulate across repeated walks and isolation checks.
Profiling instruments these functions. These are diagnostic costs and
cannot be added to an uninstrumented benchmark median.

The [early profile](profile-early.json) and [later profile](profile-prepared.json)
use the same eight active or near-miss inputs. The implementation changed
between development profiles, including diagnostics. The cross-profile
signatures differ. Within each run, cold and prepared signatures must
agree. `make profile-prism` reruns the current profile. A prepared pass
reuses parsed syntax and binding facts within its own request, revision,
entry and source identity. Inference and verification hold separate state.
The reference order is already available to this diagnostic. This is
incremental work, outside the timed full-engine gate.

CPU milliseconds for one observation each. The first two columns give
the early prepared measurements. The last four give final cold and
prepared costs. Values below 1 ms are particularly sensitive to noise.

| Case | Early infer | Early verify | Cold infer | Cold verify | Prepared infer | Prepared verify | Decisions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| horizon_005 | 267.789 | 1,165.606 | 1,072.418 | 1,373.241 | 299.947 | 1,191.443 | 5 |
| horizon_007 | 135.614 | 823.978 | 568.783 | 857.901 | 153.770 | 652.281 | 8 |
| horizon_034 | 104.959 | 179.743 | 123.260 | 212.493 | 110.326 | 195.122 | 4 |
| horizon_088 | 173.424 | 609.146 | 272.623 | 667.404 | 177.812 | 638.722 | 5 |
| horizon_206 | 0.055 | 0.248 | 0.121 | 0.374 | 0.056 | 0.342 | 0 |
| horizon_295 | 2.855 | 3.094 | 3.701 | 3.880 | 3.242 | 4.256 | 0 |
| horizon_297 | 34.394 | 57.564 | 41.324 | 65.769 | 36.279 | 64.506 | 2 |
| horizon_333 | 41.137 | 74.823 | 54.291 | 85.372 | 44.550 | 80.940 | 1 |

The largest active path was pandance. A check of the same syntax for
multiple callers remains expensive, even when the verifier holds a private
index. For instance, prepared DMR verification fell from 824.0 to 652.3 ms
in these observations, while prepared pandance verification increased from
1,165.6 to 1,191.4 ms. There is no general speedup claim. In the later cold
profile `ast.iter_child_nodes` received about 4.47 million visits and the
parser called the compiler 2,748 times. Loading the authenticated reference
alone cost 3.47 CPU seconds in this diagnostic. The diagnostic process peaked
at 374.0 MiB, including the complete reference. Avoid loading the corpus
inside a single-request worker. No persistent analysis cache was added.

### Earlier worker smoke test

One development warm-up per workload under concurrent load verified the
three parent and candidate signatures against the then-current development
projection. Analysis times were 398.118, 987.367 and 4,588.760 ms respectively.
These were incomplete development measurements, with no balanced reference
schedule. They do not contribute to the official statistics.

## First balanced trial

Run `make verify-prism-resources` for the recorded trial. To collect a
distinct diagnostic trial on a quiet host, use a new destination with
`make benchmark-prism OUTPUT=reports/another-trial.json`. Every arm gets
one warm-up and 34 observations across 17 rotations and the reverse of
each. There are 51 warm-ups and 1,734 timed fresh processes. No observations
are discarded. The 16 historical arms use the inherited workers, with
Horizon combined as the immediate reference. Timing starts after imports
and request decoding. It includes graph construction and selection through
the full candidate. RSS is the process high-water mark through selection.
Verification and output signatures follow. They are separately recorded
where supported. The analysis gate uses exact integer comparisons on the
two middle timings, and limits the maximum additional peak to 12 MiB.

CPython 3.12.0, macOS-26.6.2-arm64-arm-64bit, 15 logical CPUs, seed 11.
Total schedule time 2228.5 seconds. The sampler recorded
38 intervals with 20.5–33.8% system CPU
utilization and a median of 28.5%. No other CodeImpact test,
evaluation or browser suite ran during the schedule. This shared host has
background work, variable thermal and core scheduling and no CPU isolation.
Interpret small changes cautiously. This is the original trial.

| Workload | Shipped ms | Horizon ms | Prism ms | Worst time increase | Limit | Max additional MiB | Gate |
| --- | ---: | ---: | ---: | --- | ---: | --- | --- |
| aioretry_policy | 64.752 | 78.921 | 79.717 | +23.111% vs shipped | 25% | +2.797 vs exported | Pass |
| riprova_timeout | 181.221 | 217.691 | 217.747 | +20.156% vs shipped | 20% | +5.703 vs shipped | Fail |
| traitlets | 1,558.483 | 1,569.296 | 1,574.793 | +1.132% vs policy | 10% | +3.578 vs safe_runner | Pass |

### Why Riprova failed

**Only the Riprova time check against shipped failed.** Its exact limit
was 217.4655252 ms. The observed 217.747354 ms exceeded that by
0.2818288 ms. The earlier Horizon receipt had passed at +19.853%. In
this same new trial, Horizon cost 217.690729 ms (+20.124% over shipped).
The incremental Prism difference was 0.056625 ms (+0.026% over Horizon).
This is much smaller than the within-arm variation. The data do not
isolate a causal cost of that size.

Riprova has 38 Python paths on each side, beyond the 32-file search
limit. It received no new proof or inherited safety recheck. It still
constructs the earlier graph, runs Horizon, checks its layout and builds
the new projections. Earlier AST walks and isolation analysis remain a
better optimization target here than expanding the positive proof rules.
Traitlets also exceeds the file bound with 34 files. On python-aioretry,
11 runner prerequisites were absent and no claim was accepted. The active
development profiles above cover costs hidden by these mostly ineligible
inputs. The 442.711 ms median for independent Riprova validation is a
separate cost. Increasing the limit or replacing the trial would conceal
a real release failure.

### aioretry_policy

Input SHA-256 `1f8aa5d49bf2afdd7cb88089dd4bb35fc013f27fb7a29a31da97c92ef0571227`. Differences are Prism minus the row reference. P95 uses nearest rank. Variance uses all timed observations.

| Arm | Median ms | P95 ms | Variance ms² | Peak MiB | Time delta | RSS delta MiB | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| shipped | 64.752 | 71.109 | 16,113.237 | 64.828 | +23.111% | +2.250 | Pass |
| async | 65.728 | 77.063 | 17.770 | 64.703 | +21.283% | +2.375 | Pass |
| policy | 74.344 | 84.371 | 14.784 | 64.953 | +7.227% | +2.125 | Pass |
| transfer | 81.928 | 88.152 | 9.484 | 64.703 | -2.699% | +2.375 | Pass |
| http | 82.072 | 105.882 | 32,024.126 | 65.938 | -2.870% | +1.141 | Pass |
| scope | 81.539 | 100.135 | 34.300 | 65.500 | -2.235% | +1.578 | Pass |
| package | 80.587 | 99.323 | 254.523 | 66.031 | -1.080% | +1.047 | Pass |
| batch | 82.023 | 89.213 | 12.697 | 65.344 | -2.812% | +1.734 | Pass |
| exported | 80.846 | 90.131 | 1,796.893 | 64.281 | -1.397% | +2.797 | Pass |
| arguments | 80.892 | 166.550 | 39,563.073 | 64.891 | -1.454% | +2.188 | Pass |
| receivers | 80.571 | 89.231 | 7.697 | 65.812 | -1.061% | +1.266 | Pass |
| semantic | 81.445 | 101.912 | 54.017 | 64.719 | -2.122% | +2.359 | Pass |
| lifecycle | 82.037 | 92.297 | 14.912 | 66.156 | -2.828% | +0.922 | Pass |
| safe_runner | 80.326 | 85.165 | 9.820 | 64.766 | -0.758% | +2.312 | Pass |
| atlas | 79.347 | 92.117 | 270.343 | 65.219 | +0.466% | +1.859 | Pass |
| horizon | 78.921 | 88.063 | 11.741 | 65.844 | +1.008% | +1.234 | Pass |
| combined | 79.717 | 93.896 | 25.895 | 67.078 | — | — | — |

| Arm | Verify median ms | Sign median ms | Inclusive median ms | Inclusive p95 ms | Verified max MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| atlas | 62.270 | 7.839 | 149.606 | 167.582 | 66.859 |
| horizon | 62.150 | 8.075 | 149.863 | 158.802 | 68.734 |
| prism | 64.690 | 8.219 | 152.935 | 171.398 | 69.156 |

### riprova_timeout

Input SHA-256 `228bd8160b1d46b563701330464a832f415e25803a87a5124ed2dff3a42daf84`. Differences are Prism minus the row reference. P95 uses nearest rank. Variance uses all timed observations.

| Arm | Median ms | P95 ms | Variance ms² | Peak MiB | Time delta | RSS delta MiB | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| shipped | 181.221 | 212.596 | 177.295 | 71.688 | +20.156% | +5.703 | Fail |
| async | 197.842 | 295.992 | 838.177 | 74.016 | +10.062% | +3.375 | Pass |
| policy | 197.786 | 214.646 | 121.367 | 72.531 | +10.092% | +4.859 | Pass |
| transfer | 198.169 | 272.399 | 454.026 | 73.391 | +9.880% | +4.000 | Pass |
| http | 196.568 | 237.356 | 263.601 | 73.234 | +10.775% | +4.156 | Pass |
| scope | 195.224 | 228.664 | 168.877 | 73.047 | +11.537% | +4.344 | Pass |
| package | 195.721 | 216.319 | 232.526 | 73.125 | +11.254% | +4.266 | Pass |
| batch | 195.383 | 206.043 | 45.460 | 72.344 | +11.446% | +5.047 | Pass |
| exported | 193.915 | 205.172 | 52.557 | 73.766 | +12.290% | +3.625 | Pass |
| arguments | 195.648 | 215.035 | 85.368 | 73.297 | +11.296% | +4.094 | Pass |
| receivers | 195.874 | 218.564 | 150.657 | 73.234 | +11.167% | +4.156 | Pass |
| semantic | 248.540 | 284.694 | 682.732 | 78.125 | -12.389% | -0.734 | Pass |
| lifecycle | 218.121 | 238.444 | 171.604 | 74.391 | -0.171% | +3.000 | Pass |
| safe_runner | 214.632 | 228.467 | 89.161 | 73.672 | +1.451% | +3.719 | Pass |
| atlas | 216.052 | 231.226 | 411.248 | 75.391 | +0.785% | +2.000 | Pass |
| horizon | 217.691 | 254.089 | 506.036 | 77.547 | +0.026% | -0.156 | Pass |
| combined | 217.747 | 297.169 | 552.535 | 77.391 | — | — | — |

| Arm | Verify median ms | Sign median ms | Inclusive median ms | Inclusive p95 ms | Verified max MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| atlas | 439.004 | 22.345 | 676.175 | 721.744 | 81.984 |
| horizon | 446.098 | 22.751 | 688.009 | 999.680 | 84.406 |
| prism | 442.711 | 22.742 | 686.994 | 897.384 | 82.953 |

### traitlets

Input SHA-256 `614b8775da99cdbd5693daa15b5084f49659d6654cd1a7269a39b200123d69cc`. Differences are Prism minus the row reference. P95 uses nearest rank. Variance uses all timed observations.

| Arm | Median ms | P95 ms | Variance ms² | Peak MiB | Time delta | RSS delta MiB | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| shipped | 1,558.483 | 1,873.690 | 31,401.215 | 157.047 | +1.046% | +1.094 | Pass |
| async | 1,557.377 | 2,161.443 | 89,784.661 | 158.094 | +1.118% | +0.047 | Pass |
| policy | 1,557.164 | 1,819.837 | 18,933.639 | 156.984 | +1.132% | +1.156 | Pass |
| transfer | 1,569.437 | 2,684.809 | 90,566.658 | 161.203 | +0.341% | -3.062 | Pass |
| http | 1,584.766 | 2,782.906 | 234,925.651 | 164.828 | -0.629% | -6.688 | Pass |
| scope | 1,574.197 | 2,389.413 | 66,746.627 | 159.312 | +0.038% | -1.172 | Pass |
| package | 1,560.595 | 2,046.097 | 139,280.452 | 160.984 | +0.910% | -2.844 | Pass |
| batch | 1,583.947 | 2,276.859 | 75,881.606 | 161.453 | -0.578% | -3.312 | Pass |
| exported | 1,561.639 | 2,119.813 | 64,949.091 | 155.250 | +0.842% | +2.891 | Pass |
| arguments | 1,569.087 | 2,694.096 | 120,337.208 | 156.406 | +0.364% | +1.734 | Pass |
| receivers | 1,571.695 | 2,010.641 | 40,180.060 | 160.922 | +0.197% | -2.781 | Pass |
| semantic | 1,572.319 | 2,219.146 | 108,025.683 | 158.625 | +0.157% | -0.484 | Pass |
| lifecycle | 1,557.356 | 2,058.445 | 54,946.050 | 156.812 | +1.120% | +1.328 | Pass |
| safe_runner | 1,570.900 | 2,052.778 | 124,905.634 | 154.562 | +0.248% | +3.578 | Pass |
| atlas | 1,569.562 | 1,976.994 | 35,432.001 | 157.547 | +0.333% | +0.594 | Pass |
| horizon | 1,569.296 | 2,239.525 | 65,270.199 | 156.047 | +0.350% | +2.094 | Pass |
| combined | 1,574.793 | 2,183.456 | 38,681.922 | 158.141 | — | — | — |

| Arm | Verify median ms | Sign median ms | Inclusive median ms | Inclusive p95 ms | Verified max MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| atlas | 2,505.179 | 181.196 | 4,250.264 | 5,707.147 | 189.203 |
| horizon | 2,520.342 | 179.441 | 4,269.261 | 5,723.877 | 201.062 |
| prism | 2,554.388 | 180.017 | 4,361.211 | 5,856.490 | 203.641 |

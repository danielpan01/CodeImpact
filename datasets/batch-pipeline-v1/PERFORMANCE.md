# First uncached trial

`make benchmark-batch` ran with seed 11 on macOS-26.6.2-arm64-arm-64bit, Python
3.12.0. The last host sample before launch was 78.80% idle.
Other CodeImpact analysis, builds and tests waited until this run
finished. Ordinary desktop activity continued. Wall time including
startup was 680.558 s. The [raw receipt](resources.json) preserves
the first trial. No repeat replaced it.

The [harness](../../scripts/benchmark_batch.py) uses the three existing
workloads. Each observation uses a fresh Python process. One validating
warm-up per arm and workload is discarded before eight cyclic
rotations and their reverses. The gate sees 384 measured observations,
16 per arm and workload, plus 24 excluded warm-ups. Every process
checks the same report and proof digests for its arm. The replay
also checks all seven reference signatures against the prior trial.
Timing includes analysis, proofs and ordering, with request loading,
external validation and serialization outside the timer. Peak RSS is
a process measurement.

These workloads have no supplemental batch capture. They measure the
cost of preserving earlier analysis with the new candidate enabled.
The active Cucco processing proof is covered by functional checks
and replay. This trial cannot estimate its incremental cost on other
fixture-heavy repositories.

## Median milliseconds / maximum MiB

| Arm | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | 86.278 / 61.672 | 243.319 / 68.594 | 2586.985 / 160.438 |
| async | 102.192 / 61.297 | 284.509 / 69.484 | 2606.603 / 158.344 |
| policy | 110.210 / 61.891 | 285.478 / 70.062 | 2682.741 / 157.609 |
| transfer | 114.743 / 62.703 | 294.385 / 70.000 | 2650.555 / 156.109 |
| http | 116.597 / 63.359 | 287.817 / 70.625 | 2586.624 / 158.219 |
| scope | 117.303 / 62.953 | 300.883 / 70.781 | 2373.974 / 159.516 |
| package | 110.889 / 62.781 | 290.850 / 70.188 | 2541.656 / 158.531 |
| combined | 104.422 / 62.734 | 310.669 / 70.312 | 2502.774 / 159.266 |

## Combined versus every reference

Each cell is relative median time in percent and change in maximum
RSS in MiB. Negative values mean lower cost. The limits apply to
each unrounded comparison.

| Reference | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | +21.030% / +1.062 | +27.679% / +1.719 | -3.255% / -1.172 |
| async | +2.182% / +1.438 | +9.195% / +0.828 | -3.983% / +0.922 |
| policy | -5.252% / +0.844 | +8.824% / +0.250 | -6.708% / +1.656 |
| transfer | -8.995% / +0.031 | +5.531% / +0.312 | -5.576% / +3.156 |
| http | -10.442% / -0.625 | +7.939% / -0.312 | -3.242% / +1.047 |
| scope | -10.981% / -0.219 | +3.252% / -0.469 | +5.425% / -0.250 |
| package | -5.832% / -0.047 | +6.814% / +0.125 | -1.530% / +0.734 |

* **aioretry_policy** pass. Worst median overhead +21.030% (limit 25%). Largest peak RSS difference +1.438 MiB (limit +12 MiB).
* **riprova_timeout** fail. Worst median overhead +27.679% (limit 20%). Largest peak RSS difference +1.719 MiB (limit +12 MiB).
* **traitlets** pass. Worst median overhead +5.425% (limit 10%). Largest peak RSS difference +3.156 MiB (limit +12 MiB).

## Why the release gate failed

Riprova's combined median was 310.669 ms. The shipped median was
243.319 ms. Comparing only with the package arm at 290.850 ms would
give +6.814%, but the contract applies to all seven references.
Only the comparison with shipped breached the cap. The host showed
variation across rotations. Across the first eight and last eight
samples respectively, the shipped medians were 273.525 and 221.072 ms,
package 316.023 and 243.122 ms, and combined 319.155 and 288.057 ms.
Those subdivisions describe the recorded trial. They do not change
the gate or identify a cause. No diagnostic repeat was run.

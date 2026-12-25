# First uncached trial

`make benchmark-arguments` ran with seed 11 on macOS-26.6.2-arm64-arm-64bit, Python
3.12.0. The last host sample before launch was 78.78% idle.
Other inference, builds and tests waited. Source review and small
capture validation checks continued. Ordinary desktop activity continued. Wall time including
startup was 764.329 s. The [raw receipt](resources.json) preserves
the first trial. No repeat replaced it.

The [harness](../../scripts/benchmark_arguments.py) uses the three existing
workloads. Each observation uses a fresh Python process. One validating
warm-up per arm and workload is discarded before ten cyclic
rotations and their reverses. The gate sees 600 measured observations,
20 per arm and workload, plus 30 excluded warm-ups. Every process
checks the same report and proof digests for its arm. The replay
also checks all nine reference signatures against the prior trial.
Timing includes analysis, proofs and ordering, with request loading,
external validation and serialization outside the timer. Peak RSS is
a process measurement.

These workloads have no supplemental batch capture. They measure the
cost of preserving earlier analysis with the new candidate enabled.
A separate Cucco trial measures the active batch proof.

## Median milliseconds / maximum MiB

| Arm | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | 64.451 / 61.203 | 187.975 / 69.906 | 1520.555 / 159.672 |
| async | 63.695 / 60.625 | 206.262 / 70.797 | 1511.882 / 154.562 |
| policy | 70.269 / 61.969 | 204.502 / 71.094 | 1535.351 / 157.281 |
| transfer | 78.701 / 61.391 | 205.777 / 70.328 | 1512.232 / 160.234 |
| http | 78.862 / 61.875 | 203.620 / 70.234 | 1506.956 / 155.422 |
| scope | 78.732 / 61.312 | 204.282 / 70.500 | 1536.488 / 158.766 |
| package | 79.321 / 61.828 | 204.840 / 71.797 | 1630.218 / 157.234 |
| batch | 78.306 / 62.156 | 206.898 / 71.734 | 1565.109 / 158.688 |
| exported | 78.585 / 63.141 | 205.344 / 70.875 | 1586.249 / 158.812 |
| combined | 78.268 / 61.641 | 204.276 / 70.969 | 1565.352 / 154.734 |

## Combined versus every reference

Each cell is relative median time in percent and change in maximum
RSS in MiB. Negative values mean lower cost. The limits apply to
each unrounded comparison.

| Reference | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | +21.438% / +0.438 | +8.672% / +1.062 | +2.946% / -4.938 |
| async | +22.879% / +1.016 | -0.963% / +0.172 | +3.537% / +0.172 |
| policy | +11.383% / -0.328 | -0.111% / -0.125 | +1.954% / -2.547 |
| transfer | -0.550% / +0.250 | -0.730% / +0.641 | +3.513% / -5.500 |
| http | -0.754% / -0.234 | +0.322% / +0.734 | +3.875% / -0.688 |
| scope | -0.590% / +0.328 | -0.003% / +0.469 | +1.879% / -4.031 |
| package | -1.327% / -0.188 | -0.276% / -0.828 | -3.979% / -2.500 |
| batch | -0.048% / -0.516 | -1.267% / -0.766 | +0.015% / -3.953 |
| exported | -0.403% / -1.500 | -0.521% / +0.094 | -1.317% / -4.078 |

* **aioretry_policy** pass. Worst median overhead +22.879% (limit 25%). Largest peak RSS difference +1.016 MiB (limit +12 MiB).
* **riprova_timeout** pass. Worst median overhead +8.672% (limit 20%). Largest peak RSS difference +1.062 MiB (limit +12 MiB).
* **traitlets** pass. Worst median overhead +3.875% (limit 10%). Largest peak RSS difference +0.172 MiB (limit +12 MiB).

## Separating inherited work from the new rules

The [prior trial](../exported-helper-v1/PERFORMANCE.md) failed on
python-aioretry (+25.631% against async, +25.423% against shipped) and
Riprova (+24.635% against HTTP, +16.175% against shipped). Its Traitlets
worst was +1.568%. The [earlier batch result](../batch-pipeline-v1/resources.json)
of +27.679% against shipped on Riprova remains separate.

The [profile](profile.json) separates analysis from independent validation.
For each workload and arm the table gives analysis / validation calls.
Pattern is `retry_contracts.pattern`. Library and client are
`dispatch_library.library` and `dispatch_calls.scope`. AST milliseconds
are cumulative cProfile analysis times. Instrumentation adds overhead.
Nested costs overlap. Validation can repeat a proof without adding any
time to the release timer.

| Workload | Arm | Index | AST parses | Pattern | Library | Client | AST ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| aioretry_policy | shipped | 2 / 2 | 10 / 11 | 0 / 0 | 0 / 0 | 0 / 0 | 2.481 |
| aioretry_policy | async | 2 / 2 | 10 / 11 | 0 / 0 | 0 / 0 | 0 / 0 | 2.278 |
| aioretry_policy | policy | 2 / 2 | 28 / 17 | 12 / 0 | 0 / 0 | 0 / 0 | 5.609 |
| aioretry_policy | transfer | 2 / 2 | 43 / 25 | 23 / 0 | 0 / 0 | 0 / 0 | 6.751 |
| aioretry_policy | http | 2 / 2 | 43 / 25 | 23 / 0 | 0 / 0 | 0 / 0 | 6.681 |
| aioretry_policy | scope | 2 / 2 | 43 / 25 | 23 / 0 | 0 / 0 | 0 / 0 | 6.700 |
| aioretry_policy | package | 2 / 2 | 43 / 25 | 23 / 0 | 0 / 0 | 0 / 0 | 7.218 |
| aioretry_policy | batch | 2 / 2 | 43 / 25 | 23 / 0 | 0 / 0 | 0 / 0 | 7.161 |
| aioretry_policy | exported | 2 / 2 | 43 / 25 | 23 / 0 | 0 / 0 | 0 / 0 | 7.239 |
| aioretry_policy | combined | 2 / 2 | 43 / 25 | 23 / 0 | 0 / 0 | 0 / 0 | 6.506 |
| riprova_timeout | shipped | 2 / 2 | 76 / 86 | 0 / 0 | 0 / 0 | 0 / 0 | 13.231 |
| riprova_timeout | async | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 21.659 |
| riprova_timeout | policy | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 22.286 |
| riprova_timeout | transfer | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 22.016 |
| riprova_timeout | http | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 21.888 |
| riprova_timeout | scope | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 22.520 |
| riprova_timeout | package | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 22.675 |
| riprova_timeout | batch | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 21.833 |
| riprova_timeout | exported | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 23.629 |
| riprova_timeout | combined | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 22.485 |

A separate [input count](parse-counts.json) hashes the text at AST parse
entry. Identical bytes may be used at different paths, in different
revisions or with different parser options. These counts measure repetition,
without establishing that two trees are interchangeable. No source is
memoized by this diagnostic. Counts and stable report digests agree with
the per-arm profile and trial.

| Workload | Arm | Analysis calls / distinct texts | Validation calls / distinct texts |
| --- | --- | ---: | ---: |
| aioretry_policy | shipped | 10 / 7 | 11 / 7 |
| aioretry_policy | exported | 43 / 32 | 25 / 9 |
| aioretry_policy | combined | 43 / 32 | 25 / 9 |
| riprova_timeout | shipped | 76 / 40 | 86 / 40 |
| riprova_timeout | exported | 162 / 81 | 120 / 40 |
| riprova_timeout | combined | 162 / 81 | 120 / 40 |

### Incremental cost on the two retry workloads

Measured in isolation, after constructing and verifying the exported
parent. Median process CPU per projection over nine groups of 500.
Both workloads retain the inherited report. The independent medians
below include host variation. Their differences cannot be attributed
directly to one rule.

| Workload | Projection µs | Prior trial combined ms | Current exported ms | Current combined ms | Combined first / reverse half ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| aioretry_policy | 5.058 | 81.351 | 78.585 | 78.268 | 78.783 / 78.013 |
| riprova_timeout | 14.682 | 293.991 | 205.344 | 204.276 | 191.021 / 207.393 |

## Active parser proof

The parser projection checks ten chains sharing the same modules.
One invocation can prepare each module's function map once per revision.
The maps are read only inside the projection and discarded on return.
Cold mode uses a new map per witness. Independent validation always
reconstructs cold. The two proof digests agree. CPU times are the medians
of six alternating calls after warm-up. This isolated diagnostic has
no release threshold.

| Mode | Function map builds | AST parses | Median CPU ms |
| --- | ---: | ---: | ---: |
| cold | 64 | 90 | 212.415 |
| local | 10 | 36 | 134.990 |

## Active batch control

Cucco uses the existing verified capture. Each arm had one validating
warm-up and ten retained observations. Uncaptured means batch without
the supplemental data. This separate diagnostic has no release threshold.

| Arm | Median ms | Maximum MiB |
| --- | ---: | ---: |
| package | 174.442 | 62.891 |
| uncaptured | 173.070 | 63.172 |
| batch | 626.467 | 64.672 |
| exported | 628.968 | 65.547 |
| combined | 626.115 | 63.812 |

## Interpretation

The two retry workloads show different sources of repetition.

* **python-aioretry** first rises from 10 parses at async to 28 at
  policy and 43 at transfer. Of the 43, 23 are calls to the retry
  pattern parser. In the instrumented combined analysis the policy
  and transfer bilateral routines take 14.079 and 16.699 ms cumulatively.
  Independent validation parses 25 inputs, including repeated source,
  with zero additional pattern misses.
* **Riprova** rises from 76 to 162 parses already at async.
  Pattern preparation accounts for 42 calls. The async bilateral pass
  takes 28.676 ms under instrumentation, including 13.439 ms in the
  library resolver and 9.263 ms across 12 client scope builds. Validation
  separately repeats two library resolutions and four client scopes.
  It has 120 parses, with 40 distinct texts.

The new projection introduces **zero additional parse calls** on either
retry workload relative to exported. Both still build two indexes and
independently rebuild two for validation. The isolated rejection cost is
in microseconds. On Riprova even the same frozen parent moves from
293.991 to 205.344 ms across trials. The change in overhead is sensitive
to baseline and host variation. It would be inaccurate to credit the
new parser optimization for clearing the retry limits. Prior failures
remain evidence of limited margin, particularly on python-aioretry.

The active parser is where repeated resolution is demonstrated. Local
preparation removes 54 of 64 function-map builds and reduces the measured
median projection from 212.415 to 134.990 ms (36.5%). This does not
change the cold resource decision. The frozen retry implementations
are intact. Sharing analysis products across revisions or reusing
validation's inputs without reconstructing evidence would require
separate equivalence and invalidation checks.

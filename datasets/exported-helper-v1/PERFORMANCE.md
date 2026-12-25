# First uncached trial

**Two time limits failed.** On python-aioretry the candidate exceeded
the limit against shipped and async. On Riprova it passed against
shipped (+16.175%) but missed the limit against HTTP (+24.635%).
Traitlets and all peak-memory comparisons passed. The original
Riprova trial remains a separate failed observation.

`make benchmark-helper` ran with seed 11 on macOS-26.6.2-arm64-arm-64bit, Python
3.12.0. The last host sample before launch was 81.58% idle.
Other CodeImpact analysis, builds and tests waited until this run
finished. Ordinary desktop activity continued. Wall time including
startup was 661.414 s. The [raw receipt](resources.json) preserves
the first trial. No repeat replaced it. A local logging wrapper
merged stderr and stdout. The initial JSON read therefore failed.
The 268 leading Python invalid-escape warnings were separated and
the remaining bytes checked against the harness's JSON serialization.
Run `make benchmark-helper > /tmp/codeimpact-helper-trial.json`
to keep the streams separate.

The [harness](../../scripts/benchmark_helper.py) uses the three existing
workloads. Each observation uses a fresh Python process. One validating
warm-up per arm and workload is discarded before nine cyclic
rotations and their reverses. The gate sees 486 measured observations,
18 per arm and workload, plus 27 excluded warm-ups. Every process
checks the same report and proof digests for its arm. The replay
also checks all eight reference signatures against the prior trial.
Timing includes analysis, proofs and ordering, with request loading,
external validation and serialization outside the timer. Peak RSS is
a process measurement.

These workloads have no supplemental batch capture. They measure the
cost of preserving earlier analysis with the new candidate enabled.
A separate Cucco trial measures the active batch proof.

## Median milliseconds / maximum MiB

| Arm | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | 64.861 / 62.328 | 253.058 / 69.406 | 1561.001 / 155.594 |
| async | 64.754 / 61.703 | 296.266 / 70.938 | 1552.422 / 156.984 |
| policy | 73.176 / 61.203 | 297.982 / 71.469 | 1545.952 / 154.250 |
| transfer | 80.868 / 61.594 | 262.190 / 71.078 | 1514.757 / 156.781 |
| http | 79.566 / 62.500 | 235.881 / 71.359 | 1527.090 / 155.422 |
| scope | 84.384 / 63.188 | 256.227 / 70.797 | 1560.974 / 152.625 |
| package | 80.733 / 62.328 | 250.460 / 71.688 | 1563.788 / 155.016 |
| batch | 79.691 / 62.688 | 273.608 / 70.203 | 1555.646 / 158.266 |
| combined | 81.351 / 61.625 | 293.991 / 71.953 | 1538.507 / 157.188 |

## Combined versus every reference

Each cell is relative median time in percent and change in maximum
RSS in MiB. Negative values mean lower cost. The limits apply to
each unrounded comparison.

| Reference | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | +25.423% / -0.703 | +16.175% / +2.547 | -1.441% / +1.594 |
| async | +25.631% / -0.078 | -0.768% / +1.016 | -0.896% / +0.203 |
| policy | +11.172% / +0.422 | -1.340% / +0.484 | -0.482% / +2.938 |
| transfer | +0.597% / +0.031 | +12.129% / +0.875 | +1.568% / +0.406 |
| http | +2.243% / -0.875 | +24.635% / +0.594 | +0.748% / +1.766 |
| scope | -3.595% / -1.562 | +14.738% / +1.156 | -1.439% / +4.562 |
| package | +0.765% / -0.703 | +17.380% / +0.266 | -1.617% / +2.172 |
| batch | +2.082% / -1.062 | +7.449% / +1.750 | -1.102% / -1.078 |

* **aioretry_policy** fail. Worst median overhead +25.631% (limit 25%). Largest peak RSS difference +0.422 MiB (limit +12 MiB).
* **riprova_timeout** fail. Worst median overhead +24.635% (limit 20%). Largest peak RSS difference +2.547 MiB (limit +12 MiB).
* **traitlets** pass. Worst median overhead +1.568% (limit 10%). Largest peak RSS difference +4.562 MiB (limit +12 MiB).

## Riprova attribution

The [original first trial](../batch-pipeline-v1/resources.json) still
fails at +27.679% against shipped (243.319 to 310.669 ms). Its package
median was 290.850 ms. Thus 47.531 ms of the 67.350 ms difference
was already present at package, with a further 19.819 ms difference
between package and batch. These are contrasts of independent medians.
They do not measure the CPU time spent in each stage.

### Sensitivity to when the samples ran

Milliseconds, shown in collection order. Each half is a balanced
rotation. Their medians expose variation within a trial. The release
gate always uses all samples.

| Trial | Arm | First half | Reverse half | Min | Median | Max |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| parent | shipped | 273.525 | 221.072 | 196.856 | 243.319 | 363.021 |
| parent | async | 311.323 | 245.869 | 224.807 | 284.509 | 367.272 |
| parent | policy | 311.116 | 247.907 | 209.141 | 285.478 | 380.354 |
| parent | transfer | 308.278 | 233.509 | 207.812 | 294.385 | 384.721 |
| parent | http | 315.960 | 237.237 | 221.344 | 287.817 | 369.726 |
| parent | scope | 306.105 | 254.802 | 218.204 | 300.883 | 333.624 |
| parent | package | 316.023 | 243.122 | 202.908 | 290.850 | 374.994 |
| parent | batch | 319.155 | 288.057 | 232.342 | 310.669 | 333.445 |
| current | shipped | 264.555 | 238.591 | 174.915 | 253.058 | 351.418 |
| current | async | 265.358 | 307.660 | 196.696 | 296.266 | 397.478 |
| current | policy | 265.349 | 312.665 | 193.830 | 297.982 | 376.794 |
| current | transfer | 254.857 | 279.956 | 190.284 | 262.190 | 437.438 |
| current | http | 249.427 | 203.727 | 185.678 | 235.881 | 376.283 |
| current | scope | 262.758 | 194.854 | 188.801 | 256.227 | 513.885 |
| current | package | 248.362 | 255.331 | 195.251 | 250.460 | 335.041 |
| current | batch | 241.514 | 282.784 | 189.632 | 273.608 | 376.027 |
| current | combined | 313.108 | 281.689 | 192.459 | 293.991 | 342.347 |

### Inherited work

`make profile-helper` ran separately after timing. Each Riprova arm
starts in a fresh interpreter. [The profile](profile.json) separates
analysis from independent validation. Cells give analysis / validation
call counts. Library and client columns count `dispatch_library.library`
and `dispatch_calls.scope`. The rightmost column is cumulative analysis
time inside the bilateral async proof under cProfile. Nested costs
overlap and instrumentation adds overhead. These times cannot be
subtracted from the release medians.

| Arm | Index | AST parse | Pattern | Library | Client scope | Async proof ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 2 / 2 | 76 / 86 | 0 / 0 | 0 / 0 | 0 / 0 | 0 |
| async | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 29.3453 |
| policy | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 31.3759 |
| transfer | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 28.5692 |
| http | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 29.0676 |
| scope | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 29.3558 |
| package | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 28.0057 |
| batch | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 56.9487 |
| combined | 2 / 2 | 162 / 120 | 42 / 0 | 2 / 2 | 12 / 4 | 30.3992 |

Each of the nine profiled report digests matched the corresponding
trial digest. The eight post-shipped arms produce the same Riprova
report. Their time differences therefore include no change in picks.

The original batch medians differed by 31.098 ms between halves.
The package reference shifted by 72.901 ms. The earlier async
proof already adds parsing, matching and client inspection. Its
validation repeats work, but that validation runs **outside** the
release timer. Both package and batch retain the inherited work.

For combined, the two index builds took 354.324 ms under instrumentation.
The async proof visited each revision and spent 14.342 ms in the
library resolver and 9.820 ms building client scopes. Validation
rebuilt both indexes and repeated the library resolution and four
client scopes. All arms after shipped have the same counts here.
There is no extra reindexing caused by batch ineligibility.

Riprova has no supplemental capture. In both analysis and validation,
batch authentication and batch decisions have zero calls. The
candidate also skips the directory proof. Nine groups of 500
projections on a fixed parent measured a median **14.310 µs** of
process CPU per batch decline and **7.640 µs** per new projection,
including the diagnostic eligibility check. These are separate
incremental measurements. They are far below the old 19.819 ms
package-to-batch gap. The data show inherited work and substantial
run variation. They cannot establish a specific cause for the remaining
difference in the first trial. The frozen references and the independent
validation passes were left intact.

## Active Cucco path

A separate four-arm run used one discarded validating warm-up per
arm and eight measured fresh processes each. All report identities
are checked. The uncaptured batch report matches package. The two
captured arms retain the two bilateral batch proofs. This supplemental
measurement has no independent release threshold.

| Arm | Median ms | Max MiB |
| --- | ---: | ---: |
| package | 183.675 | 64.359 |
| uncaptured | 183.393 | 68.016 |
| batch | 654.141 | 67.781 |
| combined | 663.646 | 66.328 |

On this input batch with capture differed from uncaptured batch by
+470.748 ms.
The difference includes authenticating the capture, constructing
proofs and updating the graph.

## Bounded reuse on Split Folders

Initial development profiling found repeated provider syntax work
for each invocation. The final instrumented comparison isolated
helper inspection on the same verified parent and measured six
alternating runs per mode. Preparing once per provider and revision
reduced preparations from 18 to 2 and median process CPU from
427.943 to 194.251 ms (-54.61%). Both returned
the same diagnostics and eight proofs, SHA-256
`952c46266e9e7f699fe881e94cc31d9ab4713380910389e30758965540858800`. The local map lasts for just one inspection of one
pair and one target. Directory facts and argument checks remain
caller-specific. Validation and all release trials use the full
uncached path. No cross-request cache is used.

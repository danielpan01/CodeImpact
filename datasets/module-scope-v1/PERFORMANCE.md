# Analysis and verification cost

## Where time went

`make profile-scope` runs cProfile separately for analysis and
independent validation on three historical changes. Timings include
callees, so the columns overlap. The command took 9.549 seconds on
an ARM64 Mac with Python 3.12.0. Peak process RSS across these
profiles was 149.75 MiB. Profile instrumentation and retained inputs
make this unsuitable for the fresh-process resource decision.

| Change | Phase | Full phase s | Index calls / s | Parse calls / s | New ledger s |
| --- | --- | ---: | ---: | ---: | ---: |
| Cachetools | Analyze | 1.425 | 2 / 0.678 | 226 / 0.115 | 0.171 |
| Cachetools | Reconstruct | 1.477 | 2 / 0.654 | 576 / 0.174 | 0.688 |
| Backoff | Analyze | 2.201 | 2 / 0.422 | 143 / 0.063 | 0.343 |
| Backoff | Reconstruct | 0.928 | 2 / 0.504 | 88 / 0.049 | 0.330 |
| Riprova | Analyze | 0.617 | 2 / 0.349 | 162 / 0.027 | 0.0005 |
| Riprova | Reconstruct | 0.475 | 2 / 0.435 | 120 / 0.032 | 0.0004 |

The earlier Cachetools probe counted 23 repeated package/closure
proofs taking 0.563 s during analysis, with 506 total parse calls.
Grouping callers by exact snapshot and provider reduced the number
of proof calls to three, taking 0.153 s. The separate validator still
ran 23 proof calls taking 0.673 s. These are individual observations,
with no claim about speed on arbitrary projects. Full validation of
the report, including index reconstruction, took 0.789 s, 0.598 s and
0.475 s on Cachetools, Backoff and Riprova respectively.

## Reuse boundary

Within one revision, the closure checker processes callers of the
same provider during a single ownership audit. Mutable ASTs stay
private to the pass. Only the normalized syntax string and source
facts leave it. The companion checker also computes possible reads
once per definition per side. No mutable graph or analysis state
is shared between cases, revisions, reference engines or reconstruction.
There is no persistent cache.

The routine replay reads pinned immutable historical reference data.
It still reruns HTTP and the candidate on every case, checks the
request, settings, implementations, historical labels, recorded
witnesses and report digests, and reconstructs the new proofs separately.
A different input cannot reuse a cached candidate or bypass a failed
source check. Cold mode also runs each historical reference again and
repeats closure analysis per test. All arms on the fresh sample always
run from source. The [full command log](COMMANDS.md) records both modes.

## Fresh-process gate

The [protocol](RELEASE.md) fixes six engines and three workloads, one
discarded validating warm-up per engine and workload, six forward and
six reverse rotations. This gives 216 measured processes plus 18
warm-ups. The resource job ran after earlier replays and focused
checks ended. No test, profiling or analysis workload was scheduled
alongside it. A pre-run host sample showed 84.72% CPU idle. This
was a shared personal Mac with ordinary background activity.

The first run of `make benchmark-scope` took 230.339 s. The
[raw measurements](resources.json) preserve every timed sample,
report and proof digest. Each cell below reports median milliseconds
and maximum process RSS in MiB. Time includes ordinary selection,
ordering and the original proof. Loading, serialization and the
independent validation pass are outside the timed region.

| Engine | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| Shipped | 74.201 / 59.875 | 191.581 / 67.438 | 1478.174 / 149.125 |
| Async | 73.837 / 59.828 | 206.428 / 67.219 | 1474.428 / 146.672 |
| Retry policy | 82.837 / 59.844 | 210.408 / 66.953 | 1487.279 / 147.500 |
| Transfer | 87.061 / 59.656 | 205.235 / 67.625 | 1510.188 / 144.219 |
| HTTP | 86.870 / 59.922 | 205.641 / 67.422 | 1496.840 / 146.781 |
| Combined | 90.892 / 59.859 | 205.046 / 67.844 | 1475.684 / 142.312 |

| Workload | Worst median overhead | Limit | Largest RSS difference | Limit | First verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| python-aioretry | +23.097% | 25% | +0.203 MiB | 12 MiB | Pass |
| Riprova | +7.028% | 20% | +0.891 MiB | 12 MiB | Pass |
| Traitlets | +0.085% | 10% | −1.906 MiB | 12 MiB | Pass |

Time and memory are each compared to every reference. The most
restrictive reference may differ between columns. The first trial is
binding. No diagnostic repeat replaced it. These workloads contain
no successful exclusions, so the time gate says little about a
repository with many proved removals. The additional [adversarial
vetoes](SAFETY.md) were introduced after this measurement. The first
trial provides no timing claim for that separate verification work.

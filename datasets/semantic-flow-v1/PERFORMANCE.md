# First trial and cost attribution

**Resource gate failed.** The first [uncached trial](resources.json)
measured Riprova at **+27.303%** against shipped, over the +20% limit.
This is the only failing comparison. Its overhead against the immediate
receiver parent was +17.044%. Python-aioretry's worst median difference
was +23.189% (limit +25%) and Traitlets' was +2.383% (limit +10%).
Largest increases in maximum RSS were 3.828, 5.219 and 3.781 MiB for
python-aioretry, Riprova and Traitlets. The limit is 12 MiB per comparison.

Use a quiet host and an unused output path. Run from the project root.
Keep subsequent observations separate from these receipts.

```sh
make benchmark-semantic-flow > /tmp/semantic-process-trial.json
make benchmark-semantic-active > /tmp/semantic-active-trial.json
make profile-semantic-flow > /tmp/semantic-profile.jsonl
```

The quiet sample before launch was 85.1% idle over three seconds.
No competing evaluations, builds or tests ran. Desktop activity and
documentation continued. macOS 26.6.2 arm64, 15 logical CPUs, Python
3.12.0, hash seed 11. Total wall time including startup was 836.759 s.
[The harness](../../scripts/benchmark_semantic_flow.py) verified
one warm-up per arm per workload, then twelve cyclic rotations and
their reverses. This gives 864 observations plus 36 excluded warm-ups,
900 distinct processes. Each sample has its PID, position, time in
nanoseconds and maximum resident bytes. The receipt also preserves
request hashes, per-arm signatures and unrounded comparisons. Its
SHA-256 is `b7945b68003aac2ffded25fa056648c3cae2e6b1f065db0eeabcd7e2417f81cf`.

The analysis clock includes order construction. It excludes request
loading, external validation, hashing by the benchmark and output
serialization. Peak RSS is a process high-water mark measured before
external validation. Timing checks apply separately to each reference.
The evaluator replays the recorded measurements and verifies parent
signatures. A pass reproduces the recorded gate decision. No second
trial replaced the first.

## Uncached process measurements

Each cell gives median milliseconds / nearest-rank p95 milliseconds / maximum MiB of RSS.

| Engine | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | 59.924 / 63.079 / 60.750 | 165.374 / 175.189 / 71.109 | 1452.204 / 1559.942 / 152.703 |
| async | 60.396 / 62.555 / 61.438 | 180.872 / 195.917 / 71.141 | 1472.860 / 1547.912 / 149.609 |
| policy | 66.556 / 69.926 / 60.516 | 182.334 / 208.855 / 72.359 | 1466.466 / 1541.764 / 146.578 |
| transfer | 72.969 / 76.307 / 61.172 | 180.981 / 189.003 / 68.781 | 1475.334 / 1807.970 / 147.234 |
| http | 73.654 / 77.132 / 63.500 | 181.030 / 191.212 / 70.891 | 1472.408 / 1732.823 / 154.156 |
| scope | 73.223 / 77.785 / 62.406 | 180.460 / 186.735 / 68.562 | 1468.732 / 1551.896 / 148.344 |
| package | 73.736 / 84.909 / 62.719 | 181.003 / 190.808 / 68.734 | 1471.424 / 1605.934 / 145.844 |
| batch | 73.348 / 79.053 / 63.656 | 179.275 / 191.907 / 69.234 | 1463.817 / 1564.129 / 147.875 |
| exported | 73.249 / 106.044 / 63.656 | 180.265 / 197.351 / 69.375 | 1471.248 / 1540.494 / 151.750 |
| arguments | 73.560 / 87.879 / 62.641 | 180.068 / 189.118 / 70.797 | 1458.841 / 1564.285 / 147.656 |
| receivers | 73.344 / 78.849 / 61.406 | 179.869 / 186.492 / 68.734 | 1485.538 / 1541.584 / 145.516 |
| combined | 73.819 / 84.462 / 64.344 | 210.526 / 228.361 / 73.781 | 1486.809 / 1529.119 / 149.297 |

Combined relative median change / difference in maximum RSS in MiB against each reference. Gates use unrounded comparisons.

| Engine | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | +23.189% / +3.594 | +27.303% / +2.672 | +2.383% / -3.406 |
| async | +22.226% / +2.906 | +16.395% / +2.641 | +0.947% / -0.312 |
| policy | +10.913% / +3.828 | +15.462% / +1.422 | +1.387% / +2.719 |
| transfer | +1.166% / +3.172 | +16.325% / +5.000 | +0.778% / +2.062 |
| http | +0.225% / +0.844 | +16.293% / +2.891 | +0.978% / -4.859 |
| scope | +0.815% / +1.938 | +16.661% / +5.219 | +1.231% / +0.953 |
| package | +0.113% / +1.625 | +16.311% / +5.047 | +1.046% / +3.453 |
| batch | +0.642% / +0.688 | +17.432% / +4.547 | +1.571% / +1.422 |
| exported | +0.779% / +0.688 | +16.787% / +4.406 | +1.058% / -2.453 |
| arguments | +0.353% / +1.703 | +16.915% / +2.984 | +1.917% / +1.641 |
| receivers | +0.648% / +2.938 | +17.044% / +5.047 | +0.086% / +3.781 |
## Active paths

| Case | Analysis | Validation | Comparison |
| --- | ---: | ---: | ---: |
| aiohttp_methods | 1879.070 / 1900.494 | 1989.470 / 2030.812 | 4.149 / 4.573 |
| batch_factory | 1771.476 / 1785.557 | 1353.530 / 1272.581 | 8.916 / 8.419 |
| recv_document | 290.238 / 290.961 | 189.978 / 237.074 | 1.238 / 1.248 |
| recv_nested | 191.427 / 202.419 | 164.702 / 196.586 | 1.794 / 1.757 |
| recv_number | 219.115 / 262.761 | 228.342 / 227.594 | 0.771 / 0.891 |
| riprova_timeout | 251.732 / 257.548 | 428.002 / 412.603 | 6.732 / 6.185 |

Values are median **prepared / cold** milliseconds. The [active
diagnostic](active.json) ran after the trial, with no competing build,
test or evaluation. Three observations per mode per case alternated in
one process. It separates analysis, external evidence validation and
comparison construction including JSON encoding. Each case checked
the pinned candidate signature and identical export digests in both
modes. Its SHA-256 is
`59deecb594e21da2b6c2ce3911ba9d17ed59df5213511a294825ac29f75263e6`.
Three observations in one process cannot support a useful tail
estimate or an independent process gate.

The two parser cases show lower prepared analysis medians on this run.
The writer diagnostic, ordered factory and constructor paths do not
show a consistent gain across phases. Riprova is an active path here
and in the process trial. It explicitly examines the changed version
flag and async dependencies before excluding synchronous clients.
The 30.657 ms median difference between #175 and the successor in the
process trial includes that work and the other new checks. External
validation of the changed graph is a separate cost. Do not attribute
the gate failure to that validation or to export generation.

## Why reconstruction still costs time

A development profile of the receiver reference preceded the successor.
`make profile-semantic-flow` repeated attribution under cProfile with
the successor enabled. Calls below are from that development profile.
Rows give `ast.parse` calls / production index builds during analysis,
then during external validation. Single-process profiling warms shared
authored syntax templates. Counts include parsing authored syntax.
Fewer parses alone do not demonstrate lower wall time.

| Workload | Receiver analysis | Prepared | Cold | Receiver validation | Successor validation, either mode |
| --- | ---: | ---: | ---: | ---: | ---: |
| python-aioretry | 43 / 2 | 20 / 2 | 20 / 2 | 25 / 2 | 25 / 2 |
| Riprova | 162 / 2 | 147 / 2 | 170 / 2 | 120 / 2 | 312 / 4 |
| Numeric dispatch | 15 / 2 | 60 / 2 | 30 / 2 | 16 / 2 | 46 / 4 |
| Document | 96 / 2 | 110 / 2 | 115 / 2 | 98 / 2 | 117 / 2 |
| First-key failure | 30 / 2 | 55 / 2 | 96 / 2 | 30 / 2 | 118 / 4 |

The cold Riprova projection spent 141.638 profiled ms in isolation,
including 132.763 in the version/import check. On python-aioretry
isolation took 1.147 ms. The production index pair took 708.528
and 124.613 profiled ms respectively. Both made two analyzer graph
walks. The three edge merges cost 4.181 and 1.684 profiled ms.
Riprova's two independent report validations include four index
builds (1,415.440 profiled ms) and 424 lexical audits (254.739 ms).
The two canonical hash calls in that validation accounted for
0.038 ms. These cumulative profile times overlap, include heavy
instrumentation and cannot be added to process medians.

A changed recommendation triggers validation of both the parent and
the modified graph. Reusing its decision as proof would conceal drift.
The unchanged graph in the document case avoids the extra pair of
index builds. During analysis, request-local definition and binding
tables avoid repeated discovery. Identical file content can share
syntax in the isolation pass, with a separate node budget per side.
Cold mode rechecks those files. Only fixed authored templates have
a bounded cross-request cache. The input snapshots are never used as
persistent cache keys. A prepared evaluation reuses already validated
witnesses only for the same case and digest. Other reference engines
and the cold comparison still reconstruct their results. Output
serialization is outside the process clock. A delta against #175 and
interning equal matrix cells avoid repeating full report payloads.

The earlier [#175 trial](../receiver-dispatch-v1/PERFORMANCE.md)
remains unchanged. Compare references **within** each rotation study.
The machine, interpreter, memory allocator and other desktop work
can move a close result across a threshold. Small differences are
insufficient evidence of a speedup.

# Uncached resource gate

The first [raw trial](resources.json) used macOS 26.6.2 ARM64 and
CPython 3.12.0. `make benchmark-package` fixed the hash seed to 11.
The last host CPU sample before launch was 81.56% idle. No other
project tests, analysis, profiling or builds ran concurrently. The
host had normal desktop background activity. Total elapsed time was
335.356 seconds. No timing repeat replaced this trial.

The [harness](../../scripts/benchmark_package.py) starts a new Python
process for each observation on the [existing workloads](../../scripts/benchmark_scope.py).
Each arm gets a discarded validating warm-up and 14 measurements per
workload, one for each cyclic starting position in both directions.
That is 21 warm-ups and 294 measured processes. Inference, proofs and
ordering are timed. Parsing the request, independent validation and
serialization are outside the timer. Peak RSS is for the process.
The harness verifies the report and proof digests on every trial.
The release replay cross-checks the six reference signatures against
the earlier resource receipt and reconstructs the candidate signatures.

The scope reference uses the original frozen grouped scope analysis.
Combined includes the additional veto pass and runs scope closure
checks per caller in cold mode. The two matching parent signatures
check equivalent outputs on these workloads. There is no separately
timed veto-only arm.

Each entry shows median elapsed milliseconds / maximum RSS in MiB.

| Engine | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| Shipped | 89.857 / 61.562 | 198.009 / 68.344 | 1555.022 / 144.594 |
| Async | 88.967 / 61.344 | 203.357 / 70.047 | 1552.017 / 142.438 |
| Policy | 96.466 / 61.969 | 208.286 / 69.453 | 1530.143 / 143.203 |
| Transfer | 88.633 / 63.016 | 202.398 / 69.281 | 1537.871 / 147.641 |
| HTTP | 110.687 / 61.938 | 209.223 / 68.609 | 1536.069 / 144.453 |
| Scope | 107.125 / 62.047 | 204.749 / 69.641 | 1571.862 / 144.141 |
| Combined | 106.551 / 62.578 | 215.048 / 69.484 | 1539.522 / 143.984 |

| Workload | Highest median overhead | Limit | Largest extra peak RSS | Limit | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| python-aioretry | 20.216% | 25% | 1.234 MiB | 12 MiB | Pass |
| Riprova | 8.605% | 20% | 1.141 MiB | 12 MiB | Pass |
| Traitlets | 0.613% | 10% | 1.547 MiB | 12 MiB | Pass |

The gate compares each dimension against every reference on that
workload. It measures the ordinary cost on the three pinned regressions.
All aioretry and Riprova tests were already selected by scope. Traitlets
exceeds the export walk's source bounds. These observations do not
estimate worst-case work for a registry that reaches every matcher.
The engines share no cross-process index. A separate review of release
eligibility still requires fresh accuracy transfer.

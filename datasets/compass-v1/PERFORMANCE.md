# Request-local collection failures

## Profile before optimization

The [profile](profile.jsonl) comes from the inherited instrumented operation
search with CPython 3.12 and hash seed 11. Profile instrumentation is outside
the trial. Values in the last four columns are CPU seconds, rounded to three
places. A start includes module evaluation before the runner looks up the
test. The search columns exclude the separately attributed startup costs.

| Workload | Definitions | Steps | Repeated startup steps | Startup | Reach | Avoidance | Checking |
|---|---:|---:|---:|---:|---:|---:|---:|
| aioretry_policy | 11 | 11,901 | 7,465 | 0.074 | 0.037 | 0.022 | 0.250 |
| riprova_timeout | 56 | 438,546 | 67,772 | 0.867 | 0.403 | 1.772 | 4.015 |
| traitlets | 281 | 116,764 | 113,593 | 1.200 | 0.026 | 0.662 | 0.000 |
| init_guard | 43 | 3,971,117 | 3,222,310 | 15.195 | 1.535 | 22.852 | 9.130 |
| scrapedo_hooks | 75 | 3,674,470 | 3,317,958 | 15.663 | 0.988 | 1.096 | 7.750 |

Across these profiles, 6,729,098 of 8,212,798 steps repeated startup.
The profile attributed 32.999 CPU seconds to startup, 26.405 to
avoidance, 21.144 to independent checking, 8.165 to loading, 2.990 to
reach search, 1.147 to ownership, 0.360 to alignment, 0.319 to parsing
and 0.002 to serialization. These include different source and archive
sizes. Optimizing parsing alone would miss the main costs. Traitlets
repeated 394 starts in 405 scripts, usually stopping at a project
metaclass. Large successful setups such as Scrape.do have a different
problem. Sharing their objects across tests could make an unsafe cut.

## Optimization and protection

[Runtime](../../scripts/compass_runtime.py) ·
[Comparison](../../scripts/compass_equivalence.py) ·
[Trial](../../scripts/benchmark_compass.py)

The reuse key consists of the local invocation, the first revision only,
the source path and the collection mode. Each call gets new worlds. The
memo holds at most one pair of reasons per path and lasts until the call
returns. No global cache, object address, partial heap, arrival, witness
or accepted decision is used. Paths with fewer than three requests stay
on the ordinary engine. A completed setup, branch, pending exposure, extra
row, unknown effect or speculative error returns to ordinary search.
The engine still checks takeover and runner hooks per eligible test. The
independent checker never reads the memo. Both revisions are parsed and
aligned exactly as before. A first-side unconditional refusal can end both
searches without speculating about the second side.

The comparison gives both searches the same unlabelled inputs including
the inherited queue, retains the raw pre-check claims and decisions in
memory and compares canonical bytes. A difference aborts. A digest and
the number of short-circuited searches per case can be regenerated in
`reports/compass/equivalence.json`. This isolates the producer. An identical
record still requires a real checker for any decision. The prospective
replay independently compares the entire chain and all checked outcomes.

## Timing protocol

Use `make profile-compass` for a new profile and `make verify-compass-runtime`
to exercise both orderings. For the cold operation comparison, maintain
the inherited [clock boundaries](../operation-reach-v1/PERFORMANCE.md).
Use the same three workload identities, shipped, Meridian, inherited
through 94, ordinary operation search and accelerated operation search.
Each arm is a new process. Compare the inherited queue and complete
decision signatures as well as checking outcomes. Decision time and peak
RSS stop before rechecking. Verification and signatures stay separately
visible. These measurements isolate the optimization, excluding downstream
isolation, cross-file and provenance work. Treat them as a lower bound on
the engineering work needed to qualify the entire chain.

```sh
# Quiet machine only. A new, nonexistent output file is required.
make benchmark-compass OUTPUT=reports/compass/quiet-trial.jsonl
# Short diagnostic, one forward and one reverse observation after warm-up.
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_compass --diagnostic \
  --output reports/compass/diagnostic.jsonl
```

The long schedule uses the previous 18 rotations and their reverses.
A one-minute host load over half the processor count disqualifies the
run. The thresholds stay at 25%, 20% and 10% respectively and 12 MiB
extra maximum peak relative to each reference. The diagnostic can never
pass the release check. A two-observation p95 is the larger observation.

## Observed cost · December 31, 2026

The release preflight refused the crowded 15-processor host. This separate diagnostic keeps every [raw measurement](diagnostic.jsonl) and the [computed summary](diagnostic.json), including p95, variance, validation time and per-reference margins. All 45 fresh processes completed with matching signatures. Each of the 15 workload and engine pairs had one warm-up and two observations. No official performance gate passed.

Median decision and CPU times, p95 and median independent verification are in milliseconds. CPU or verification clocks absent in the original references are marked with a dash. Peak is maximum decision RSS in MiB. The last two columns compare optimized against the named row. A cross marks a missed numeric limit, even before host eligibility.

| Workload | Order | Median | CPU | p95 | Verify | Peak | Time delta | RSS delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| aioretry_policy | shipped | 959.5 | — | 1023.9 | — | 61.3 | +161.463% × | +11.062 |
| aioretry_policy | meridian | 984.5 | — | 1172.1 | 755.8 | 64.1 | +154.813% × | +8.234 |
| aioretry_policy | inherited | 1221.8 | 145.5 | 1288.2 | 823.8 | 66.8 | +105.316% × | +5.531 |
| aioretry_policy | combined | 3095.9 | 364.6 | 3427.9 | 3488.4 | 71.7 | -18.968% | +0.656 |
| aioretry_policy | optimized | 2508.6 | 337.6 | 2827.1 | 2793.0 | 72.4 | — | — |
| riprova_timeout | shipped | 2794.7 | — | 3596.7 | — | 66.6 | +700.101% × | +16.953 × |
| riprova_timeout | meridian | 3555.6 | — | 4982.0 | 6276.4 | 65.4 | +528.885% × | +18.203 × |
| riprova_timeout | inherited | 3244.8 | 485.4 | 4065.2 | 5947.1 | 74.8 | +589.111% × | +8.766 |
| riprova_timeout | combined | 26519.4 | 3787.5 | 38639.3 | 40213.7 | 87.2 | -15.682% | -3.641 |
| riprova_timeout | optimized | 22360.6 | 3792.5 | 23054.3 | 28688.2 | 83.6 | — | — |
| traitlets | shipped | 12301.1 | — | 17443.6 | — | 139.9 | +27.438% × | +7.688 |
| traitlets | meridian | 12302.2 | — | 14989.1 | 18306.2 | 147.3 | +27.427% × | +0.328 |
| traitlets | inherited | 15000.3 | 2897.4 | 15026.2 | 19129.7 | 132.1 | +4.507% | +15.484 × |
| traitlets | combined | 25245.7 | 5864.4 | 28341.5 | 20430.6 | 152.4 | -37.905% | -4.797 |
| traitlets | optimized | 15676.3 | 4433.3 | 16907.4 | 15899.9 | 147.6 | — | — |

The largest CPU change is on Traitlets, from 5,864 to 4,433 ms.
The search can stop at the repeatedly unsupported startup on this workload.
Riprova CPU rose slightly from 3,788 to 3,793 ms. Its apparently better wall
time cannot be assigned to the optimization, and the costly avoidance and
checking phases remain. On aioretry even the lower median and modest peak
increase miss the wall-time limit against three references. The observed
time limits failed against shipped and Meridian on all three workloads.
Riprova exceeded the RSS allowance against both. Traitlets exceeded it
against the inherited arm. The short schedule and contention preclude
claims about reliable speedup. A strict quiet-host trial of the full stack
is still needed.

The [equivalence inventory](equivalence.json) covers 4,248 unchanged
definitions on 584 changes. Both operation searches returned identical
bytes, including refusals and proposed ranks. The shortcut applied to 218
searches in 15 changes. It helped none of the other 569. The largest
observed count was 62 for `batch_factory`. No decision was accepted using
that shortcut as evidence. The canonical value digest is
`e1d1eeb4ee3e06d54742b2ab36051f76c9b3fc9a1cc23352051b9471b23806a2`.
The SHA-256 of the serialized file with its newline is
`1bede1174949efd875a2f11cf31afb73dd7237aae2c51cd673c1b22754c8fc80`.

Verify the diagnostic from its original rows, SHA-256
`48e91e8bbb6e7bf476338d81518907620056f62d4b0e12d14c4802efd9ac319e`.

```sh
.venv/bin/python -m scripts.benchmark_compass --diagnostic --verify \
  --output datasets/compass-v1/diagnostic.jsonl
cmp datasets/compass-v1/equivalence.json reports/compass/equivalence.json
```

## Where reuse helped and where it cost more

The [per-change clocks](equivalence-times.csv) preserve all 584 pairs from
both equivalence passes. Values are process CPU seconds to four decimals,
including proposal, settlement and comparison serialization. They exclude
independent verification. The ordinary search runs first in each worker.
This fixed order, warm imports, contention and different worker counts
limit causal interpretation. Volatile clocks stay outside the receipt.

| Changes or example | Ordinary 11 | Optimized 11 | Ordinary 73 | Optimized 73 |
|---|---:|---:|---:|---:|
| All 584 | 555.8113 | 572.5740 | 492.6912 | 496.0721 |
| 15 with a shortcut | 3.3008 | 2.7036 | 3.0570 | 2.3151 |
| Other 569 | 552.5105 | 569.8704 | 489.6342 | 493.7570 |
| init_guard | 55.7690 | 42.3403 | 38.0764 | 38.1677 |
| scrapedo_hooks | 16.4193 | 20.3469 | 16.8329 | 16.4732 |
| batch_factory | 0.6955 | 0.7794 | 0.5724 | 0.4093 |
| pkg_normality | 0.3243 | 0.1354 | 0.2754 | 0.1344 |

Time on the 15 eligible changes fell 18.09% and 24.27%. They account
for under 1% of ordinary CPU. Total CPU **rose 3.02% and 0.69%**.
Neither expensive profile example reused a refusal. Speculatively probing
collection can repeat work before deferring to the original engine.
Keep this optimization disabled. A follow-up should measure capturing
an actual refusal during the original first pass, eliminating speculative
starts without sharing any interpreter state or accepting evidence.

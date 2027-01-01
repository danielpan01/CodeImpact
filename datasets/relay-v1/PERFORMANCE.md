# Relay operation performance · 108

## Scope and method

The [diagnostic](../../scripts/benchmark_relay.py) compares the ordinary
[operation search](../../scripts/operation_arms.py) with the
[request-local implementation](../../scripts/relay_runtime.py). Both receive
the same pair of source dictionaries, inherited order and runner facts.
The five workload hashes cover those complete inputs. They exclude the
labels. The reader accepts an existing input only at its exact hash and
otherwise reconstructs missing inputs with the inherited
[study loader](../../scripts/benchmark_operation.py). A cached mismatch
aborts. The source and fixture-runner report pins must be available for
reconstruction. No analyzed project is installed or run.

For each workload, start a new worker per implementation. Alternate
which runs first between workloads. In each worker measure one request
and repeat the same request once in the same process. The first request
is cold after import and decoding. The second can benefit from warm
Python internals. It receives a new analysis context. The process high
water mark for the second includes memory retained from the first.
Workers run sequentially with the inherited 1,200 second timeout.
The journal is created exclusively, with a row flushed per completed
worker. Reuse a path only for verification.

| Interval | Included work |
| --- | --- |
| Study | Parse, align, propose operation claims and record open obligations. Independent checks are deferred. |
| Verification | Sample peak RSS, then run real reach and avoidance checkers on every proposed proof. Retain refusals. |
| Settlement | Apply holds, create outcome records and build all operation orders from checked evidence. |
| Serialization | Encode one canonical report with proposals, audited claims and settled outcomes. |

Each interval has a process CPU and a monotonic wall clock in nanoseconds.
Their sums measure one operation request through serialization. Imports,
worker launch, loading the pinned inputs and the final signature hash
are outside the clocks. Peak RSS is in bytes at the proposal boundary and
after serialization. The SHA-256 signature covers the entire report,
including assumptions, order, refusal details, evidence and limits.
The separate comparison checks the input and program pins, schedule,
cold worker PIDs, host readings, positive durations, RSS monotonicity,
byte count, verdict counts, all four decision signatures for each workload
and the repeatability of the request-local counters. A mismatch invalidates
the comparison. Matching signatures establish equality of these records,
without independently validating every assumption in the shared method.

The diagnostic times the operation stage only. Generating the inherited
queues, subsequent protection and isolation passes, the Relay overlays,
and the production service are outside this comparison. Only one cold
and one warm observation per method and case are available. A load over
half of logical processor count disqualifies a release run. **This short
schedule always reports `passed=false`**, including on a quiet machine.
The [existing protocol](../operation-reach-v1/PERFORMANCE.md) retains its
validating warm-up, 18 rotations and their reversals, median overhead
caps of 25%, 20% and 10% on the three release workloads and maximum 12 MiB
extra RSS against each reference. The two additional workloads are
diagnostic only.

## Reproduce

Run at the checkout root under CPython 3.12. Use a new filename for every
new observation. Verification reads the raw journal without running workers.
The optional first command rebuilds the pinned inputs even if locally
cached.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay --check-inputs
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay --diagnostic --output reports/relay/timing.jsonl
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay --diagnostic --verify --output reports/relay/timing.jsonl
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay --diagnostic --profile --workload aioretry_policy
.venv/bin/pytest --no-cov tests/test_benchmark_relay.py
```

The last diagnostic also accepts `riprova_timeout`, `traitlets`,
`init_guard` and `scrapedo_hooks`. It profiles separately and requires
the same output as an uninstrumented run. The inherited exclusive CPU
clock separates parsing, operation alignment, ownership, collection,
reach and avoidance. Additional hooks count symbol discovery,
module initialization, import resolution, fixture lookup, argument
binding and receiver method lookup. Lookup and argument binding are
components of the larger dispatch operations. Generator execution
remains in the enclosing stage. Nested hook time is subtracted from the
surrounding stage. Repeated startup counters are inclusive. In particular,
charged logical steps on a reused refusal are distinct from work physically
executed. Use the reuse counters alongside CPU observations.

A focused instrumented check on `aioretry_policy` found identical outcomes
and 11,901 charged nodes in both implementations. Each saw 301 module
lookups or initializations, 430 import resolutions, 298 argument bindings,
266 receiver lookups and 43 collection passes. Of those passes 40 repeated
a startup key, accounting for 7,465 charged nodes. Repetition alone
does not make a successful collection reusable. Each arm also reproduced
its own uninstrumented signature
`5b91e74513f5757ee6581723f819bca0c44913a96045af3b0b4f9f43e19b340b`.
Host load was above 41 on 15 processors. The ten benchmark regressions
cover malformed and missing observations, altered decisions and a real
small paired request.

## Measurements from this checkout

[Raw schedule](diagnostic.jsonl) · [Instrumented pair](profile.jsonl) ·
[Equivalence by change](equivalence.json)

CPython 3.12.0, 15 logical processors. Sampled loads ranged from 29.70
to 34.49, above the threshold of 7.5. These are single paired **diagnostic**
observations under contention. No official trial was attempted. The table
uses CPU and elapsed seconds through the four stages, then peak MiB after
verification and serialization. Totals sum time and take the maximum peak.
The two columns in each pair are ordinary and Relay, in that order.

| State | Workload | CPU ordinary | CPU Relay | CPU change | Wall ordinary | Wall Relay | MiB ordinary | MiB Relay |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Cold | aioretry_policy | 0.392 | 0.387 | −1.36% | 1.245 | 1.172 | 80.438 | 80.984 |
| Cold | riprova_timeout | 8.141 | 8.547 | +4.99% | 34.238 | 47.500 | 90.016 | 91.312 |
| Cold | traitlets | 2.884 | 1.181 | −59.04% | 10.797 | 3.949 | 116.984 | 133.953 |
| Cold | init_guard | 55.189 | 55.154 | −0.06% | 220.773 | 260.262 | 229.656 | 227.750 |
| Cold | scrapedo_hooks | 25.232 | 23.333 | −7.53% | 97.002 | 86.865 | 104.609 | 109.625 |
| Cold | **All five** | **91.838** | **88.603** | **−3.52%** | **364.055** | **399.748** | **229.656** | **227.750** |
| Warm | aioretry_policy | 0.322 | 0.286 | −11.22% | 1.170 | 0.797 | 80.438 | 82.094 |
| Warm | riprova_timeout | 4.728 | 4.755 | +0.57% | 23.537 | 19.525 | 103.078 | 103.234 |
| Warm | traitlets | 3.297 | 1.087 | −67.04% | 15.724 | 4.489 | 125.766 | 142.719 |
| Warm | init_guard | 49.726 | 47.405 | −4.67% | 229.715 | 199.391 | 230.891 | 231.656 |
| Warm | scrapedo_hooks | 25.748 | 24.543 | −4.68% | 106.244 | 88.337 | 106.734 | 109.625 |
| Warm | **All five** | **83.820** | **78.076** | **−6.85%** | **376.389** | **312.539** | **230.891** | **231.656** |

Elapsed time rose 9.80% cold and fell 16.96% warm. Study CPU fell
from 66.450 to 63.349 s cold and 73.292 to 66.558 s warm. Independent
verification cost 25.374 versus 25.244 s cold and 10.516 versus 11.505 s
warm. Settlement and serialization used less than 15 ms combined per
five-workload arm. Individual paired signatures, counters and verified
sizes matched across states. Timings do not establish a speedup in the
shipped service. The release references include cheaper approaches and
require a separate full trial. Even against ordinary alone, Traitlets
uses 16.969 MiB more cold and 16.953 MiB more warm. Taking the largest
peak across workloads obscures this failure.

## Alternatives and work avoided

The [Compass profile](../compass-v1/PERFORMANCE.md) found that about
6.7 million of 8.2 million steps repeated startup. Its speculative
pass could repeat work even on a successful collection. The new worker
instead records an eligible refusal inside the original traversal.
The first test pays no speculative collection. Across the development
inputs, 8,167 real eligible collections and 341 hits avoided 124,593
physical steps. Only 18 of 596 changes benefited from a refusal hit.
A separate index avoided 2,455 scans of the immutable runner predicate.
The large Traitlets case accounts for a disproportionate amount of the
measured saving. The direct class dispatch table also avoids repeated
string construction on every AST visit.

Considered alternatives include reusing successful module state, caching
a parsed tree across requests and skipping imports unrelated to the
edited function. A successful startup can mutate a descriptor, register
a callback or consume a generator. It may observe settings or a sibling
module outside a local slice. Sharing it would require replaying those
effects, preserving allocation identity and charging the same branch and
step limits. No such equivalence is assumed. The request-local identity
catalog instead indexes only nominated locations per source file. The
receiver experiment tests a backward dependency slice without using
that slice as a proof of avoidance. All cross-request reuse is disabled.

The [comparison](../../scripts/relay_equivalence.py) covers 4,344 test
definitions on 596 changes. For 584, compare canonical proposals plus
settled outcomes to the stored ordinary signatures. For the other twelve,
rerun both producers and compare the canonical bytes before settlement
and digests afterward. This phase defers independent checking. It tests
equality of operation inputs to later scoring and ordering, including
unknowns and resource refusals. The separate development replay audits
the proofs and checks the resulting complete report. The new prospective
worker compares both searches with checking enabled on each project.

## Supplementary rotation protocol

The five-workload diagnostic is separate from the inherited cold-process
budget. After the prospective panel closed, a [timing adapter](../../scripts/benchmark_relay_rotation.py)
connected the frozen Relay operation worker to the original
[Compass rotation and gate reader](../../scripts/benchmark_compass.py).
This additional check reads only the three established release workloads.
It changes no prospective code, inputs, judgments, selection or scores.

Run `make benchmark-relay-rotation OUTPUT=reports/relay/local-rotation` on
a quiet host. Use the same `OUTPUT` for `make verify-relay-rotation`.
The adapter checks the one-minute load before setup, before freezing
and before reservation. It refuses to start above half of the logical
processor count. The phase pins the source inputs, transitive program,
interpreter, workload settings, reference queues and limits. An exclusive
reservation precedes the first sample. Each completed row is appended
to the hash-chained journal. Never discard or retry a recorded result
because a later load reading invalidated it.

The five entries, in the initial order, are shipped, Meridian, the
inherited fixture-runner method, ordinary combined operation search and
Relay operation search. Only the last entry replaces the Compass
implementation under test. For each workload, one validating row precedes
18 cyclic orderings and their reversals. Each row starts five fresh
processes. That gives 555 processes with 36 counted observations per
workload and arm. The inherited gate reads the decision clock and process
peak before independent verification. It also records verification and
end-to-end time separately. The post-checker clock and peak differ from
the primary measurements in the five-workload diagnostic.

For every workload, verify ordinary and optimized evidence and settled
signature equality, cold process IDs, the complete schedule, source
identity and recorded load. Compare the median elapsed time and maximum
RSS to each reference. A single crowded sample disqualifies a workload
even if other samples were quiet. This comparison covers the inherited
stack through the operation worker. It cannot qualify the subsequent
protection, identity or delivery layers, or the full service.

### Supplementary rotation results

[Manifest](rotation/manifest.json) · [Reservation](rotation/attempt-1.json) ·
[111 raw rows](rotation/attempt-1.jsonl) · [Recomputed summary](rotation-result.json).

The first preflight failed before freezing or reserving a trial. After
all other local jobs ended, load was 6.32 at launch on 15 processors
and all three preflight checks passed. One attempt completed. The
ordinary and optimized signatures agreed in every row. Verification
of the copy in this checkout produced the same summary bytes.
Use `make verify-relay-rotation OUTPUT=datasets/relay-v1/rotation` to read
the saved phase. `make verify-relay-resources` additionally compares
those bytes to the archived summary.

| Workload | Shipped median ms | Ordinary ms | Relay ms | Relay vs ordinary | Relay vs shipped | Allowance vs each reference | Relay minus shipped peak MiB | Crowded rows |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| aioretry_policy | 68.143 | 190.658 | 184.975 | −2.98% | +171.45% | +25% | +13.625 | 0 / 37 |
| riprova_timeout | 177.743 | 1,809.677 | 1,750.680 | −3.26% | +884.95% | +20% | +24.172 | 0 / 37 |
| traitlets | 1,714.675 | 3,239.794 | 2,369.120 | −26.87% | +38.17% | +10% | +13.469 | 16 / 37 |

| Workload | Decision CPU ms, ordinary → Relay | Including verification and signature ms, ordinary → Relay | Maximum decision peak MiB, ordinary → Relay |
|---|---:|---:|---:|
| aioretry_policy | 186.769 → 180.952 | 411.322 → 401.262 | 76.594 → 78.719 |
| riprova_timeout | 1,781.709 → 1,730.867 | 4,637.410 → 4,539.051 | 93.203 → 96.125 |
| traitlets | 3,148.198 → 2,306.899 | 5,937.337 → 5,140.293 | 172.625 → 167.141 |

The maximum sampled loads were 5.95, 6.27 and 13.17. The last exceeds
7.5. In the summary, `diagnostic=false` identifies the requested full
schedule. The actual verdicts are **qualified=false** and **passed=false**.
The two uncrowded workloads independently fail both elapsed and peak
limits versus shipped. The timing improvements against ordinary operation
search are insufficient. The different Traitlets peak in the short
diagnostic uses a different baseline, process lifetime and sampling
boundary. Do not combine the two peak series. No release qualification
is claimed for this worker or the entire Relay system.

# Performance and verification cost

Measurements use a local ARM64 Mac, macOS 26.6.2 and CPython 3.12.0.
Wall times include background load. Heavy commands ran in bounded
groups and did not share output reports. The [command record](COMMANDS.md)
lists individual runs. CI elapsed time for these local changes is unknown.

## Profile before changing the gate

`make profile-impact` instruments the six reference analyses and
validations on the two original HTTP pairs. Times below are inclusive
cProfile measurements from the initial run and overlap. For example
the verifier rebuilds source indexes. Adding those rows would double
count its cost. This is distinct from the fresh-process resource gate.

| Operation | Calls | Seconds |
| --- | ---: | ---: |
| Pins, pair loading and provenance | 1 | 3.624 |
| Validation of captured inputs | 2 | 2.005 |
| AST parsing | 632 | 2.157 |
| Symbol collection | 2,454 | 1.846 |
| AST indexes including reconstruction | 24 | 9.103 |
| Connecting calls | 2,274 | 2.577 |
| Adding graph edges | 3,714 | 0.185 |
| Argument model initialization | 6 | 3.520 |
| Call argument initialization | 6 | 2.570 |
| Selection propagation changes | 6 | 3.574 |
| Reachability queries | 2,262 | 0.957 |
| Production analysis | 6 | 20.605 |
| Report validation including evidence reconstruction | 6 | 4.439 |
| JSON encoder | 1,925 | 0.048 |
| Complete reference captures | 6 | 25.115 |

Peak RSS was 106.109 MiB. Three validated captures took 16.687 seconds
on aiohttp-retry and 8.434 on HTTPX Retries. A second in-process lookup
with the existing case-local key took 0.00286 and 0.00119 seconds
respectively. These are warm lookups of already computed references.
They cannot estimate analysis speed. The full lookup key covers engine,
implementation digest, request, settings, driver metadata and target
version. The existing per-case scope does not cross host processes.

Reusing ASTs or indexes across candidate runs risks sharing mutable
nodes, invalidating deleted-symbol paths and losing the independent
reconstruction check. Serialization is a small fraction of this profile.
This milestone retains separate interpreter state, indexes and replay
of every candidate. It avoids repeatedly constructing four reference
analyses across all 353 historical cases plus the four development
cases by consuming their pinned receipts and still checking the new
run's parent digest and exact witnesses. Source and implementation pins
are revalidated. Cold replay reanalyzes those references as well. No
pickle, response memoization or global runtime cache was added.

## Developer feedback

The six format-directive cases in
`test_unchanged_route_bypasses_fractional_entry` and
`test_unproved_initialization_keeps_fallback` took 43.502 seconds under
C tracing and 16.711 seconds under sys.monitoring in a concurrent
paired probe. The same 6,445 source line and file pairs were recorded
under those two collectors and under a three-worker probe. A release
run uses the supported Python 3.12 collector, four pytest processes and
work stealing for uneven fixtures. The original test set, coverage
configuration, Ruff, mypy and frontend build stay in the release gate.
Use `make check TEST_WORKERS=0 COVERAGE_CORE=ctrace` for serial tracing.
The version-pinned runner dependencies live in requirements-check.lock
to preserve the historical engine identities.

The expanded `make check-fast` passed 281 focused tests, lint, formatting,
type checks and the authored and fixed-budget smoke gates in 49.655 s.
An earlier run passed 277 tests in 83.180 s under heavier contention.
It includes source provenance, exact operation proofs, negative controls,
malformed receipts, ranking, resource limits and revision-specific
evidence. It is a development subset. For release, run `make check`,
the evaluation gates, pilot and browser checks.

## Uncached resource decision

[Raw trials](resources.json) use seed 11, separate processes, a discarded
warm-up per arm and workload, five cyclic rotations and five reverse
rotations. There were 165 process runs including 15 warm-ups. Timing
covers analysis and, for combined, the extra proof and ordering work.
Preloading and serialization are excluded. Warm-ups validate the paths.
Every measured report and the extra combined evidence hash must agree.
Maxima use raw resident memory including interpreter startup, medians
use nanoseconds. The parent command took 474.990 s.

| Workload | Shipped ms | Async ms | Policy ms | Transfer ms | Combined ms | Largest overhead | Time ceiling | Largest extra peak MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| python-aioretry | 224.389 | 242.204 | 245.025 | 280.580 | 352.909 | +57.276% | 25% | 1.125 |
| Riprova | 500.869 | 530.403 | 636.436 | 579.961 | 610.973 | +21.983% | 20% | 1.281 |
| Traitlets | 3280.120 | 3298.219 | 3114.989 | 3405.729 | 3105.559 | −0.303% | 10% | 4.172 |

The first two time limits failed. All three additional peak limits
of 12 MiB passed. Combined maximum RSS was 61.516, 69.672 and
159.109 MiB respectively. The negative difference on Traitlets is
within noisy process variation. Other local release and browser tasks
overlapped these balanced trials. The first gate is final. A single
follow-up under lighter load is diagnostic and cannot replace it.

## Diagnostic follow-up

After the full check and browser suite ended, the same five engines
ran again with the original seed, process isolation, workloads, warm-ups
and rotations. This [separate measurement](resources-followup.json)
took 169.958 s. Every engine and workload produced the same stable
report hash as before, including the combined evidence digest. A second
calculation from the raw samples reproduced both result tables.

| Workload | Shipped ms | Async ms | Policy ms | Transfer ms | Combined ms | Largest overhead | Time ceiling | Largest extra peak MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| python-aioretry | 75.274 | 71.315 | 80.160 | 84.005 | 87.148 | +22.202% | 25% | 0.781 |
| Riprova | 180.858 | 201.093 | 202.729 | 196.039 | 197.119 | +8.991% | 20% | 0.641 |
| Traitlets | 1586.853 | 1573.124 | 1596.279 | 1593.744 | 1535.462 | −2.394% | 10% | 5.281 |

All three workloads met their time and peak ceilings in this repeat.
Combined maximum RSS was 59.875, 67.391 and 146.797 MiB. The differences
between runs warrant a quiet host for future predeclared measurements.
Two runs cannot isolate the effect of contention. The original resource
failure still governs promotion. No tuning followed either result.

| Raw artifact | SHA-256 |
| --- | --- |
| First gate | `052e6978d8f87bf3af92b226ab6232e1ff2c902722a8e9406b77f591dc878a77` |
| Diagnostic only | `a11f22959827b0f7c070607547cd0926d761722ed422b23abbde748987ffa450` |

## Repeated evaluation and CI

The new seed 11 report took 138.104 s forward and 161.863 s reversed.
Seed 73 took 322.040 s forward with substantial concurrent browser
load. The reversed cold check took 377.885 s. This check omits the
final disk write only. It recomputes the historical reference reports,
all candidates and the complete serialized output. All four produced
the same SHA-256. The old standalone transfer evaluator took 501.791 s
on its first run. The older and new studies have different scopes.
These elapsed times are not a controlled claim of engine acceleration.

The original workflow ran 90 standalone evaluation targets in its
main check job. A local comparison of old and new target lists found
all 90 intact. The workflow now separates corpus, evidence and retry
evaluation from full pytest, pilot, frontend and browser verification.
It retains the separate pinned Linux visual and accessibility job.
No remote speedup is claimed. Each ordinary runner obtains the locked
project dependencies. The new gate uses local captures without a clone
or a live mirror. Per-command isolation preserves failure visibility.
The full gate still measures analysis, including repeated validation.
We did not consolidate standalone evaluators with differing source
settings or pin policies.

## Release suite and browser scheduling

The prior recorded serial run took 7,789.888 s, with 4,785 passes and
one Linux-only skip. The first four-worker `make check` under concurrent
load took 2,086.871 s. Pytest finished in 2,080.25 s with 4,998 passes,
one Linux-only skip, 136 warnings and 92% coverage. That is 73.21%
less wall time than the earlier recorded full run. This is a historical
comparison across changing test sets and load, not a matched experiment.
The most expensive individual tests in that run were cell replay
(274.96 s), lexer-rule budget replay (230.92 s), eager SQL evidence
(226.94 s), async dispatch (223.10 s) and policy receipt (209.56 s).
These times overlap across workers. The resulting gate also built the
web app.

After adding the remaining failure-mode tests, the final
`PYTHONHASHSEED=73 make check TEST_WORKERS=6` took **1,064.662 s**
including the web build. That is 86.33% less elapsed time than the
7,789.888 s historical run. This measurement uses two more workers
than the default. Other local tasks overlapped, and the load changed
during the run. It does not isolate the effect of worker count.
Pytest took 1,061.30 s with 5,038 passes, one Linux-only skip, 116
warnings and 92% coverage. Warnings concerned the Starlette test
client and invalid escape sequences in captured Schema source.
The [separate Linux run](COMMANDS.md#linux-check-and-screen-verification)
passed the address-space check. The slowest calls were eager SQL
evidence (242.74 s), registration replay (206.55 s), policy replay
(168.57 s) and CDATA callback replay (158.62 s). These remain good
targets for profiling independent reconstruction work.

For the browser suite, seven parallel workers alongside release jobs
caused three large analyses to exceed the normal service time budget.
The default now caps workers at three without relaxing timeouts.
The [browser runs](../../docs/DASHBOARD_REVIEW.md) include the failed
attempts, a complete 333-test success with an explicit worker count
and a 382.03 s success using the project's default command.

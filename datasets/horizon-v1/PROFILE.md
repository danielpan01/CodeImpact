# Engineering profile

The [first diagnostic](profile-before.json) and the [optimized diagnostic](profile-optimized.json)
precede the final freeze. Profiling used the six real development inputs
below and two inherited workloads. Each active input used the authenticated
parent projection and separate prepared and cold observations. The final
[profile](profile-final.json) includes the later verification hardening
and additional ablations. All were diagnostic runs under shared host load.
Use `make profile-horizon` to produce a new local diagnostic. Do not
compare these observations to release thresholds.

## What changed

The largest avoidable cost was repeated syntax work during whole-module
observation checks for tests sharing the same annotation edit. On the Tomli
input, the intermediate prepared implementation reduced `ast.parse`
calls from 704 to 54, annotation scans from 702 to 162, startup checks
from 14 to two and annotation deltas from 26 to two. In the plain pass,
inference CPU dropped from 4,171 to 862 ms and verification from
2,387 to 486 ms. This is one pair of observations. All six decision
signatures matched before and after that optimization in both modes.

The cache is confined to one revision and proof context. It indexes
syntax and masked deltas, plus immutable use records keyed by consumer,
import origin, provider and local bindings. Hits still incur the work
charge. Verification reconstructs the relevant facts with a different
context. No persisted upstream syntax or shared candidate decisions.

The sealed implementation then added a **cold completeness replay**
inside validation, in addition to separate certificate and graph checks.
This costs real time even on the prepared path. The final prepared Tomli
profile has 522 parses and 630 scans including validation, versus 1,170
of each in cold mode. These numbers supersede the intermediate timing
for decisions about practical cost. Do not remove validation to make
verification look cheaper.

## Active path observations

CPU milliseconds in a single uninstrumented pass after loading the parent.
Total covers inference, independent checks, signature and serialization.
Peak is process-wide high water, including earlier inputs. Each pair had
identical final decision hashes. The raw records contain wall times, output
bytes, function call counts, self and inclusive time for each instrumented
pass. Profiling overhead makes the latter unsuitable for release timing.

| Case | Mode | Infer | Verify | Hash | Serialize | Total | Wall total | Peak MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| atlas_inject | prepared | 143.247 | 336.576 | 0.449 | 0.657 | 480.929 | 1246.151 | 184.016 |
| atlas_inject | cold | 219.146 | 358.837 | 0.431 | 0.387 | 578.801 | 1093.925 | 184.016 |
| atlas_keys | prepared | 59.288 | 92.297 | 0.119 | 0.105 | 151.809 | 335.068 | 183.828 |
| atlas_keys | cold | 114.713 | 86.880 | 0.116 | 0.109 | 201.818 | 385.294 | 183.172 |
| atlas_processor | prepared | 110.830 | 288.413 | 0.165 | 0.143 | 399.551 | 941.034 | 184.016 |
| atlas_processor | cold | 168.315 | 415.206 | 0.179 | 0.145 | 583.845 | 1244.260 | 184.016 |
| atlas_template | prepared | 463.566 | 934.649 | 0.807 | 0.916 | 1399.938 | 2702.793 | 184.016 |
| atlas_template | cold | 685.439 | 966.323 | 0.692 | 0.596 | 1653.050 | 3603.313 | 184.016 |
| life_hashing | prepared | 490.273 | 617.786 | 3.440 | 3.188 | 1114.687 | 2131.997 | 184.016 |
| life_hashing | cold | 550.352 | 612.437 | 3.515 | 3.748 | 1170.052 | 2171.672 | 184.016 |
| tomli_load | prepared | 967.561 | 5924.356 | 0.856 | 1.281 | 6894.054 | 16233.455 | 184.016 |
| tomli_load | cold | 5476.982 | 8376.584 | 1.004 | 0.795 | 13855.365 | 35013.831 | 184.016 |

## Established workloads

Inherited work includes the production analyzer and prior evidence layers.
The following table gives self time under instrumentation in milliseconds
for functions matched by the [profile](../../scripts/profile_horizon.py).
These categories overlap in purpose. No matching call does not imply
that a concept has no cost. A dash indicates no instrumented calls.

| Area | python-aioretry | Riprova |
| --- | ---: | ---: |
| ast_traversal | 199.48 | 387.02 |
| configuration | — | — |
| evidence | 0.33 | 0.31 |
| fixtures | — | — |
| graph | 26.65 | 93.66 |
| imports | 5.26 | 18.81 |
| parse_and_build_ast | 2.95 | 18.98 |
| receivers | — | — |
| recommendations | 0.60 | 0.59 |
| scopes | 0.85 | 1.96 |
| serialization | — | — |
| symbols | — | — |
| verification | — | — |

The incremental instrumented cold inference on these two workloads
cost 0.427 and 0.361 ms of CPU respectively. Validation added 0.902
and 1.024 ms. The large active Tomli proof is absent here. The
[official trial](PERFORMANCE.md) includes every predecessor, all 18
Horizon projections and an independent Traitlets workload. It measures
inclusive and verification cost separately.

The next optimization to test is a separately checkable completeness
index. Reuse immutable syntax locations in each pass while walking
the obligations independently. Validate that a deleted record is still
detected, then compare signatures to the cold path and repeat the full
schedule on a new version.

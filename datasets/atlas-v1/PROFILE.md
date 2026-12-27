# How much work do active proofs require?

[Raw developmental profile](profile.json) · [Gate measurements](PERFORMANCE.md)

The initial cProfile run used the preceding cold engine, CPython 3.12 and
the process CPU clock. On Riprova it counted 3,362,144 calls in analysis
and 5,289,960 in validation. The cumulative stacks passed through the
inherited analysis chain. Optimizing an ineligible projection cannot
remove the earlier work. The new code checks for eligible changes before
expanding test obligations.

Each request has a private syntax index per revision. It holds parsed
modules and startup checks keyed by the module tree. Source and supplemental
mappings are read-only views over copies. Cache hits pay the same node
budget. Trees evicted for capacity lose the associated startup checks.
A new verification context reconstructs the decision. Parsing and traversal
are counted separately. The trial preserves all earlier engine behavior.

## Development samples

Run `make profile-atlas` after materializing Safe Runner. One fresh
process per workload and mode ran a plain trial then a cProfile trial.
All cold/prepared signatures and instrumented/plain signatures agreed,
including the authenticated parent signatures. Stage times use CPU
milliseconds from the plain pass. Elapsed milliseconds are the sum of
wall intervals on a busy host. Peak MiB includes imports. Parse counts
come from the separate instrumented pass and include verification.

| Case | Mode | Parent | Atlas | Verify | Encode | Total CPU | Elapsed | Peak MiB | Parses |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| aioretry_policy | cold | 137.09 | 0.28 | 115.54 | 13.28 | 266.19 | 920.06 | 68.66 | 57 |
| aioretry_policy | prepared | 136.82 | 0.25 | 111.06 | 12.31 | 260.44 | 905.90 | 68.34 | 57 |
| life_feed | cold | 2211.93 | 526.08 | 2472.58 | 27.75 | 5238.33 | 24642.69 | 74.84 | 1280 |
| life_feed | prepared | 727.55 | 141.73 | 2465.11 | 30.96 | 3365.34 | 13269.24 | 74.89 | 778 |
| life_fields | cold | 1591.86 | 1349.89 | 2860.18 | 27.06 | 5829.00 | 25046.35 | 74.73 | 1466 |
| life_fields | prepared | 444.09 | 295.60 | 2569.43 | 25.52 | 3334.64 | 7411.32 | 78.66 | 811 |
| riprova_timeout | cold | 386.20 | 0.41 | 885.41 | 39.87 | 1311.89 | 5858.21 | 79.33 | 493 |
| riprova_timeout | prepared | 395.79 | 0.42 | 888.64 | 38.17 | 1323.01 | 6487.62 | 80.42 | 493 |
| safe_encode | cold | 254.19 | 680.25 | 2039.26 | 13.72 | 2987.42 | 6894.85 | 71.81 | 1034 |
| safe_encode | prepared | 266.28 | 683.60 | 2047.53 | 14.31 | 3011.72 | 7458.39 | 75.27 | 1034 |
| safe_register | cold | 441.89 | 425.33 | 791.52 | 22.67 | 1681.40 | 3384.59 | 81.06 | 430 |
| safe_register | prepared | 424.27 | 159.08 | 771.22 | 21.40 | 1375.97 | 2979.71 | 81.42 | 319 |

Preparation includes predecessor optimizations as well as Atlas syntax
reuse. The field route shows the largest projection saving. The explicit
plugin still reconstructs fixture and receiver data, and the measured
parse count there is unchanged. Cold validation remains a large cost,
especially on Riprova where the incremental projection is tiny.

## Instrumented breakdown

The profile stores per-function self time and overlapping cumulative
time. The following sums include only named self time from the
instrumented pass, in CPU ms. A zero can mean a named function was never
entered. See [the category definitions](../../scripts/profile_atlas.py)
before interpreting differences. These observations carry profiling
overhead and cannot be substituted for the official release clock.

| Named sites | aioretry_policy | life_feed | life_fields | riprova_timeout | safe_encode | safe_register |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ast_traversal | 256.63 | 10383.83 | 9720.56 | 2032.01 | 4685.02 | 2736.43 |
| configuration | 0.00 | 169.22 | 124.08 | 0.00 | 53.32 | 19.37 |
| evidence | 0.17 | 86.06 | 242.14 | 0.97 | 3.06 | 21.27 |
| fixtures | 0.00 | 0.00 | 0.00 | 0.00 | 6.96 | 0.00 |
| graph | 62.40 | 253.71 | 150.77 | 436.35 | 52.37 | 265.56 |
| imports | 6.38 | 37.65 | 50.84 | 179.48 | 179.90 | 37.39 |
| parse_and_build_ast | 57.64 | 1669.71 | 1003.79 | 575.68 | 681.88 | 311.64 |
| receivers | 0.00 | 1.11 | 40.37 | 0.00 | 20.02 | 2.54 |
| recommendations | 0.15 | 0.92 | 1.57 | 0.70 | 0.47 | 0.48 |
| scopes | 2.62 | 3.45 | 4.25 | 7.75 | 15.05 | 1.37 |
| serialization | 0.33 | 0.51 | 0.29 | 0.58 | 1.68 | 0.31 |
| symbols | 0.00 | 3165.07 | 957.96 | 0.00 | 746.39 | 96.12 |
| verification | 0.07 | 42.25 | 143.53 | 0.07 | 235.12 | 84.28 |

AST traversal is the largest named self-time category on these workloads.
One run per mode supports a diagnosis of repeated work. It cannot
establish the distribution of end-user latency or memory consumption.
Future optimization should keep the independent verifier and measure
proof reconstruction separately from decision generation.

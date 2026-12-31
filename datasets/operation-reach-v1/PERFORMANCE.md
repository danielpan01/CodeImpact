# Operation reach v1 · cost

**The new proofs fail the inherited limits on all three official workloads.** Median time is 97% to 975% above the
shipped method, where 10% to 25% are allowed. This page covers additions and cuts together.

[Release rules](../meridian-v1/RELEASE.md) · [Earlier costs](../meridian-v1/PERFORMANCE.md) ·
[Benchmark](../../scripts/benchmark_operation.py) · [Benchmark tests](../../tests/test_benchmark_operation.py) ·
[Limit tests](../../tests/test_operation_limits.py) · [Contract](CONTRACT.md)

## Where the time goes

A trial of December 30, 2026 on a shared machine with load 24 to 25: one new process per change and one sample each,
with the final engine and checkers. The first three changes are the official workloads. The other two are the ones with
the most steps in the history. The inherited method is not part of these times.

| Processor seconds | aioretry_policy | riprova_timeout | traitlets | init_guard | scrapedo_hooks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Loading the stored change | 0.060 | 0.120 | 4.375 | 0.003 | 0.002 |
| Parsing | 0.003 | 0.020 | 0.111 | 0.021 | 0.035 |
| Alignment of both revisions | 0.017 | 0.019 | 0.128 | 0.016 | 0.072 |
| Names and owners | 0.013 | 0.141 | 0.416 | 0.158 | 0.154 |
| Reach search | 0.026 | 0.282 | 0.011 | 0.844 | 0.700 |
| Avoidance search | 0.016 | 1.333 | 0.459 | 11.441 | 0.752 |
| Module starts within both searches | 0.055 | 0.635 | 0.637 | 8.210 | 11.554 |
| Independent checking | 0.155 | 3.406 | 0.000 | 7.954 | 5.337 |
| Records, decisions, serialization | 0.002 | 0.004 | 0.012 | 0.003 | 0.009 |
| Scoring | 0.001 | 0.001 | — | 0.001 | 0.002 |
| Sum | 0.35 | 5.96 | 6.15 | 28.65 | 18.62 |
| Tests asked | 11 | 56 | 281 | 43 | 75 |
| Proofs | 7 | 9 | 0 | 6 | 20 |
| Proofs that the checker accepts | 7 | 9 | 0 | 5 | 20 |
| Branch scripts | 43 | 236 | 405 | 1,923 | 657 |
| Steps | 11,901 | 438,546 | 116,764 | 3,971,117 | 3,674,470 |
| Steps in repeated module starts | 63% | 15% | 97% | 81% | 90% |
| Steps in repeated branch beginnings | 0% | 51% | 0% | 11% | 2% |

Loading is this harness, which reads and authenticates a stored change. For Traitlets that is a large capture (4.4 s),
and a review does not pay for it. Of the remaining time in all five changes, the two searches take 67%, independent
checking 31% and everything else 2%. Traitlets has no labels to score. The checker refuses one of the six proofs of
init_guard, so that one is not used.

## The largest avoidable cost

Every branch script starts over. It loads the modules of its test file again and walks to its own branch again. In all
560 changes, 56% of 48.6 million steps load modules that an earlier script of the same revision, file and mode had
loaded with the same choices. Each of these 27,448 repetitions took exactly the steps of the first one. **This cost
remains.** Most of these starts succeed, so a script would have to continue from a state that others use as well. That
needs a proof that no script can see what another one wrote. Only 2% belong to starts that end in a refusal, which
could be remembered without any state. On Traitlets these are 97% of all steps.

## The one optimization

A reach search follows at most 48 branch scripts per test row and an avoidance search 192 per test and revision. A look
at what another test leaves behind follows 48. Each of them used to notice its limit only after the last allowed
script. Now it stops as soon as finished and waiting scripts together exceed the limit. A finished script stays
finished, and every waiting script has to run, so this sum never shrinks and the refusal is already certain. Nothing is
stored for this, so nothing can become stale.

The frozen engine was compared with a copy that lacks only these three checks. 49 of the 560 changes ever meet such a
limit. These and python-aioretry were decided twice by both versions, with new and with used worlds. All 415 proofs are
identical, and 33 refusals name another reason. 47 of the 50 changes need fewer steps and none needs more. On
python-aioretry and Traitlets no search meets a limit, so nothing is saved there. Steps depend neither on the machine
nor on the hash seed: seeds 11 and 4242 gave the same steps, proofs and reasons for all 560 changes. The seconds are a
trial with load 6 to 10, taken before the last small edits of the engine: processor time of inherited method and
proofs, median of 5 new processes.

| Change | Steps before | Steps after | Difference | Proofs | Seconds before | Seconds after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| aioretry_policy (no search meets a limit) | 11,901 | 11,901 | +0.0% | 7 | 0.18 | 0.18 |
| riprova_timeout | 973,148 | 438,546 | -54.9% | 9 | 3.09 | 1.76 |
| prism_242 | 187,728 | 60,379 | -67.8% | 6 | 0.95 | 0.51 |
| meridian_051 | 88,632 | 56,192 | -36.6% | 2 | 0.46 | 0.42 |
| scope_image | 5,047,327 | 1,773,348 | -64.9% | 0 | — | — |
| life_hub | 1,246,637 | 724,046 | -41.9% | 1 | — | — |
| dagflow_jitter | 908,808 | 645,298 | -29.0% | 40 | — | — |
| init_guard | 4,211,708 | 3,971,117 | -5.7% | 6 | — | — |
| All 50 compared changes | 46,752,969 | 37,340,819 | -20.1% | 415 | — | — |
| All 560 changes | 58,039,784 | 48,627,634 | -16.2% | 1,250 | — | — |

## What outlives one change

What the engine learns about a project belongs to a `World`, which lives for one revision during one call of
`operation_arms.study`. Only these stores live longer. A number is the size of a bounded store.

| Store | Key | Content |
| --- | --- | --- |
| `reach_check`: `parsed` (4), `aligned` (8) | every path and text of both revisions, sorted. `aligned` adds how ties are paired | parsed files, the places that differ |
| `reach_check_source.load` (512) | path and text of one file | its syntax tree and scopes, written only while it is made |
| `reach_check_compare`: `statements`, `spots` (256). `reach_check_stmt._stored`, `reach_check_escape.footprint` (4,096) | a syntax node or file object by identity. The store keeps it alive, so no identity is used twice | facts about that node |
| `avoid_check.KEPT` (1) | SHA-256 of both revisions, compared with the files first | both worlds of the latest record |
| Engine: `sought`, `NATIVE`, `BUILTINS`, `RULES`. Reach checker: `signature_of`, `named_signature` (4,096), `parameters` (512), `submodule`, `Native.known`. Avoidance checker: `signature`, `below`, `depends`, `settings`, `owners`, `inside` | a name, class or function of the running Python | facts about Python, nothing from a project |

| Situation | Why no old entry can answer |
| --- | --- |
| Changed bytes | The keys hold the full text, its digest, or a node that was parsed from it |
| Changed configuration | Runner settings are no input of a proof or a checker. `operation_arms.settle` reads them on every call |
| Reordered inputs | The keys sort the paths, so it is the same entry with the same answer |
| New package root | One more file is another key. The entry of a single file knows only its own text. Module names are resolved per revision |
| Moved span | A line above changes the text, and with it the key and all nodes |
| Another case | The same file names with another text are another key |
| Cold start | A store only saves work. First and repeated answers were equal in every comparison on this page |

**One store broke this rule until December 30, 2026.** `NATIVE` holds one object per builtin class. A project that
wrote to such a class, as in `ValueError.__str__ = ...`, changed it for every later change in the same process, and a
later proof could be wrong. The reach checker refused the example that was tried. The tables of these classes are
read-only now. Such a write raises `TypeError` as in Python, and a patch of such a class ends the proof. No result was
affected: none of the 560 changes left a mark, and the same scan finds all six authored programs that do.

Three comparisons support the table:

* Ten authored changes with the same file names get the same answers in new processes and in one process, in both
  orders. They cover each situation above, and two of them write to a builtin class. The test fails on the engine
  before the repair.
* Both checkers judged the 1,250 proofs of the history in one process, forward and backward. All answers were the same.
  No other table of a module or class had changed after any project, apart from a counter that starts again for every
  state.
* Some facts about Python come from the library modules that the process has loaded. With all evaluators loaded, the
  avoidance checker knows more names in 3 of 116 modules, which can only add refusals. It gave the same answer to all
  241 avoidance proofs there as on its own with the engine.

For replays: the key of `KEPT` sorts the paths too, so a replay with reversed files right after the first check reuses
the kept worlds and shows nothing. It needs a new process or another change in between.

## Official benchmark

All nine time comparisons fail, and six of nine memory comparisons. This is the first complete run, and it counts.

<!-- table official -->
| Workload | Against | Reference ms | Combined ms | Change | Limit | Time | Extra MiB | Limit MiB | Memory |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| aioretry_policy | shipped | 59.8 | 161.8 | +170.8% | +25% | **FAIL** | 13.2 | 12 | **FAIL** |
| aioretry_policy | meridian | 74.5 | 161.8 | +117.2% | +25% | **FAIL** | 8.8 | 12 | pass |
| aioretry_policy | inherited | 74.2 | 161.8 | +118.1% | +25% | **FAIL** | 5.8 | 12 | pass |
| riprova_timeout | shipped | 166.5 | 1,789.6 | +974.8% | +20% | **FAIL** | 24.0 | 12 | **FAIL** |
| riprova_timeout | meridian | 202.6 | 1,789.6 | +783.4% | +20% | **FAIL** | 20.0 | 12 | **FAIL** |
| riprova_timeout | inherited | 213.2 | 1,789.6 | +739.5% | +20% | **FAIL** | 16.7 | 12 | **FAIL** |
| traitlets | shipped | 1,424.7 | 2,805.7 | +96.9% | +10% | **FAIL** | 16.7 | 12 | **FAIL** |
| traitlets | meridian | 1,454.4 | 2,805.7 | +92.9% | +10% | **FAIL** | 13.9 | 12 | **FAIL** |
| traitlets | inherited | 1,449.8 | 2,805.7 | +93.5% | +10% | **FAIL** | 9.0 | 12 | pass |

| Workload | Median ms | p90 | p95 | Maximum | Peak MiB | Checks ms | Report KB | Parses | Scripts | Steps | Abstentions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| aioretry_policy | 161.8 | 167.1 | 170.4 | 172.3 | 75.4 | 180.0 | 20.3 | 18 + 10 | 43 | 11,901 | 4 of 11 |
| riprova_timeout | 1,789.6 | 2,370.6 | 3,048.2 | 3,270.8 | 93.6 | 2,811.3 | 28.9 | 132 + 76 | 236 | 438,546 | 47 of 56 |
| traitlets | 2,805.7 | 3,400.8 | 3,745.8 | 3,929.7 | 161.6 | 2,482.7 | 161.3 | 68 + 68 | 405 | 116,764 | 281 of 281 |
<!-- end official -->

The [limits](../meridian-v1/RELEASE.md) are inherited and unchanged. Against each of the three references, both changes
together may add at most 12 MiB of peak memory, and at most 25% of median time on python-aioretry, 20% on Riprova and
10% on Traitlets. Each arm got one validating warm-up and 36 timed new processes: 18 cyclic rotations and their
reversals, hash seed 11, no sample removed. The clock stops after the decisions. The second table shows additions and
cuts together. An abstention is a test for which the search found no proof.

The three workloads are inherited from the Meridian release, and none has captured runner settings. The checkers
accepted all 16 proofs. The proofs change no recommendation in these workloads. On Traitlets there is no proof at all,
because every search ends at a project metaclass.

**The Mac slept during this run.** It ran on December 30, 2026 from 03:47 to 10:18. The lid was closed at 03:50 and
opened at 10:09. python-aioretry was finished before that. 32 of 36 timed rows on Riprova and 15 of 36 on Traitlets
touch this time. The clock does not count sleep, but samples right after a wake can be slower. All of them count. The
other rows alone miss every time limit too: +877% on Riprova (4 rows) and +97% on Traitlets (21 rows), both against the
shipped method. Without the rows from this time one memory result would pass: Traitlets against Meridian needs 13.9 MiB
more with all rows and 11.5 MiB with the others. The table keeps all rows. 12 of 222 load readings were above 7.5, the
limit for a start. The highest was 9.4.

The raw samples stay in `reports/operation-benchmark/run`, which Git ignores. SHA-256 of `attempt-1.jsonl`:
`0405432c01b4e8cb0619b8462e831206f3e365662e8710d59957766288792833`.

```sh
make benchmark-operation          # needs reports/fixture-runner-v1.json and an idle machine
make verify-operation-resources   # recomputes the result from the raw samples
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_operation profile
```

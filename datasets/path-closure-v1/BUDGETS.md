# Path closure v1 · development comparison

Fixture runner → each arm. A single figure means that both orders agree. A budget applies to each
change after the pool is filtered. U and X are uncertain and unclassified picks. They use slots and
stay outside classified precision. The dash is an undefined ratio. A withdrawal frees its slot for
the next inherited test. An addition enters behind all inherited picks.

The [README](README.md) explains the arms. The tables are written by
`python -m scripts.recount_path_closure --write`.

## Meridian panel · 24 development projects

### Unchanged · cuts

<!-- table panel-unchanged-cuts -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 16 | 3 | 51 | 156 | 0 | 0 | 84.21% | 23.88% | 37.21% |
| 3 | 33 | 11 | 34 | 148 | 0 | 0 | 75.00% | 49.25% | 59.46% |
| 5 | 44 | 21 → 19 | 23 | 138 → 140 | 0 | 0 | 67.69% → 69.84% | 65.67% | 66.67% → 67.69% |
| 10 | 51 | 35 → 31 | 16 | 124 → 128 | 2 | 0 | 59.30% → 62.20% | 76.12% | 66.67% → 68.46% |
| all | 54 | 47 → 43 | 13 | 112 → 116 | 2 | 0 | 53.47% → 55.67% | 80.60% | 64.29% → 65.85% |

<!-- end panel-unchanged-cuts -->

### Unchanged · combined

<!-- table panel-unchanged-combined -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 16 → 20 | 3 | 51 → 47 | 156 | 0 | 0 | 84.21% → 86.96% | 23.88% → 29.85% | 37.21% → 44.44% |
| 3 | 33 → 43 | 11 | 34 → 24 | 148 | 0 | 0 | 75.00% → 79.63% | 49.25% → 64.18% | 59.46% → 71.07% |
| 5 | 44 → 55 | 21 → 19 | 23 → 12 | 138 → 140 | 0 | 0 | 67.69% → 74.32% | 65.67% → 82.09% | 66.67% → 78.01% |
| 10 | 51 → 62 | 35 → 31 | 16 → 5 | 124 → 128 | 2 | 0 | 59.30% → 66.67% | 76.12% → 92.54% | 66.67% → 77.50% |
| all | 54 → 65 | 47 → 43 | 13 → 2 | 112 → 116 | 2 | 0 | 53.47% → 60.19% | 80.60% → 97.01% | 64.29% → 74.29% |

<!-- end panel-unchanged-combined -->

### Unchanged · ranking

<!-- table panel-unchanged-ranking -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 16 → 17 | 3 → 2 | 51 → 50 | 156 → 157 | 0 | 0 | 84.21% → 89.47% | 23.88% → 25.37% | 37.21% → 39.53% |
| 3 | 33 → 34 | 11 → 10 | 34 → 33 | 148 → 149 | 0 | 0 | 75.00% → 77.27% | 49.25% → 50.75% | 59.46% → 61.26% |
| 5 | 44 → 46 | 21 → 19 | 23 → 21 | 138 → 140 | 0 | 0 | 67.69% → 70.77% | 65.67% → 68.66% | 66.67% → 69.70% |
| 10 | 51 → 53 | 35 → 33 | 16 → 14 | 124 → 126 | 2 | 0 | 59.30% → 61.63% | 76.12% → 79.10% | 66.67% → 69.28% |
| all | 54 | 47 | 13 | 112 | 2 | 0 | 53.47% | 80.60% | 64.29% |

<!-- end panel-unchanged-ranking -->

### Whole head · cuts

<!-- table panel-whole-head-cuts -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 0 | 64 | 159 | 0 | 0 | 100.00% | 23.81% | 38.46% |
| 3 | 41 | 7 | 43 | 152 | 0 | 0 | 85.42% | 48.81% | 62.12% |
| 5 | 55 | 14 → 12 | 29 | 145 → 147 | 0 | 0 | 79.71% → 82.09% | 65.48% | 71.90% → 72.85% |
| 10 | 67 | 30 → 26 | 17 | 129 → 133 | 1 | 0 | 69.07% → 72.04% | 79.76% | 74.03% → 75.71% |
| all | 71 | 47 → 43 | 13 | 112 → 116 | 2 | 0 | 60.17% → 62.28% | 84.52% | 70.30% → 71.72% |

<!-- end panel-whole-head-cuts -->

### Whole head · combined

<!-- table panel-whole-head-combined -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 → 24 | 0 | 64 → 60 | 159 | 0 | 0 | 100.00% | 23.81% → 28.57% | 38.46% → 44.44% |
| 3 | 41 → 51 | 7 | 43 → 33 | 152 | 0 | 0 | 85.42% → 87.93% | 48.81% → 60.71% | 62.12% → 71.83% |
| 5 | 55 → 66 | 14 → 12 | 29 → 18 | 145 → 147 | 0 | 0 | 79.71% → 84.62% | 65.48% → 78.57% | 71.90% → 81.48% |
| 10 | 67 → 78 | 30 → 26 | 17 → 6 | 129 → 133 | 1 | 0 | 69.07% → 75.00% | 79.76% → 92.86% | 74.03% → 82.98% |
| all | 71 → 82 | 47 → 43 | 13 → 2 | 112 → 116 | 2 | 0 | 60.17% → 65.60% | 84.52% → 97.62% | 70.30% → 78.47% |

<!-- end panel-whole-head-combined -->

### Whole head · ranking

<!-- table panel-whole-head-ranking -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 0 | 64 | 159 | 0 | 0 | 100.00% | 23.81% | 38.46% |
| 3 | 41 → 43 | 7 → 5 | 43 → 41 | 152 → 154 | 0 | 0 | 85.42% → 89.58% | 48.81% → 51.19% | 62.12% → 65.15% |
| 5 | 55 → 57 | 14 → 12 | 29 → 27 | 145 → 147 | 0 | 0 | 79.71% → 82.61% | 65.48% → 67.86% | 71.90% → 74.51% |
| 10 | 67 → 69 | 30 → 28 | 17 → 15 | 129 → 131 | 1 | 0 | 69.07% → 71.13% | 79.76% → 82.14% | 74.03% → 76.24% |
| all | 71 | 47 | 13 | 112 | 2 | 0 | 60.17% | 84.52% | 70.30% |

<!-- end panel-whole-head-ranking -->

## All 560 supported changes

### Unchanged · cuts

<!-- table history-unchanged-cuts -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 234 → 235 | 64 → 63 | 1,294 → 1,293 | 2,057 → 2,058 | 218 | 0 | 78.52% → 78.86% | 15.31% → 15.38% | 25.63% → 25.74% |
| 3 | 447 → 449 | 161 → 159 | 1,081 → 1,079 | 1,960 → 1,962 | 359 | 0 | 73.52% → 73.85% | 29.25% → 29.38% | 41.85% → 42.04% |
| 5 | 607 → 610 | 244 → 238 | 921 → 918 | 1,877 → 1,883 | 371 | 0 | 71.33% → 71.93% | 39.73% → 39.92% | 51.03% → 51.35% |
| 10 | 860 → 863 | 383 → 369 | 668 → 665 | 1,738 → 1,752 | 387 | 0 | 69.19% → 70.05% | 56.28% → 56.48% | 62.07% → 62.54% |
| all | 1,447 | 770 → 750 | 81 | 1,351 → 1,371 | 413 | 0 | 65.27% → 65.86% | 94.70% | 77.28% → 77.69% |

<!-- end history-unchanged-cuts -->

### Unchanged · combined

<!-- table history-unchanged-combined -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 234 → 241 | 64 → 63 | 1,294 → 1,287 | 2,057 → 2,058 | 218 → 222 | 0 | 78.52% → 79.28% | 15.31% → 15.77% | 25.63% → 26.31% |
| 3 | 447 → 465 | 161 → 159 | 1,081 → 1,063 | 1,960 → 1,962 | 359 → 363 | 0 | 73.52% → 74.52% | 29.25% → 30.43% | 41.85% → 43.22% |
| 5 | 607 → 630 | 244 → 238 | 921 → 898 | 1,877 → 1,883 | 371 → 375 | 0 | 71.33% → 72.58% | 39.73% → 41.23% | 51.03% → 52.59% |
| 10 | 860 → 887 | 383 → 369 | 668 → 641 | 1,738 → 1,752 | 387 → 391 | 0 | 69.19% → 70.62% | 56.28% → 58.05% | 62.07% → 63.72% |
| all | 1,447 → 1,471 | 770 → 750 | 81 → 57 | 1,351 → 1,371 | 413 → 417 | 0 | 65.27% → 66.23% | 94.70% → 96.27% | 77.28% → 78.47% |

<!-- end history-unchanged-combined -->

### Unchanged · ranking

<!-- table history-unchanged-ranking -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 234 → 247 | 64 → 56 | 1,294 → 1,281 | 2,057 → 2,065 | 218 → 213 | 0 | 78.52% → 81.52% | 15.31% → 16.16% | 25.63% → 26.98% |
| 3 | 447 → 474 | 161 → 138 | 1,081 → 1,054 | 1,960 → 1,983 | 359 → 355 | 0 | 73.52% → 77.45% | 29.25% → 31.02% | 41.85% → 44.30% |
| 5 | 607 → 646 | 244 → 209 | 921 → 882 | 1,877 → 1,912 | 371 → 367 | 0 | 71.33% → 75.56% | 39.73% → 42.28% | 51.03% → 54.22% |
| 10 | 860 → 902 | 383 → 341 | 668 → 626 | 1,738 → 1,780 | 387 | 0 | 69.19% → 72.57% | 56.28% → 59.03% | 62.07% → 65.10% |
| all | 1,447 | 770 | 81 | 1,351 | 413 | 0 | 65.27% | 94.70% | 77.28% |

<!-- end history-unchanged-ranking -->

### Whole head · cuts

<!-- table history-whole-head-cuts -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 260 → 261 | 52 → 51 | 1,515 → 1,514 | 2,069 → 2,070 | 217 | 0 | 83.33% → 83.65% | 14.65% → 14.70% | 24.92% → 25.01% |
| 3 | 503 → 505 | 137 → 135 | 1,272 → 1,270 | 1,984 → 1,986 | 355 | 0 | 78.59% → 78.91% | 28.34% → 28.45% | 41.66% → 41.82% |
| 5 | 673 → 676 | 217 → 211 | 1,102 → 1,099 | 1,904 → 1,910 | 367 | 0 | 75.62% → 76.21% | 37.92% → 38.08% | 50.51% → 50.79% |
| 10 | 963 → 966 | 352 → 338 | 812 → 809 | 1,769 → 1,783 | 384 | 0 | 73.23% → 74.08% | 54.25% → 54.42% | 62.33% → 62.75% |
| all | 1,691 | 770 → 750 | 84 | 1,351 → 1,371 | 414 | 0 | 68.71% → 69.27% | 95.27% | 79.84% → 80.22% |

<!-- end history-whole-head-cuts -->

### Whole head · combined

<!-- table history-whole-head-combined -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 260 → 265 | 52 → 51 | 1,515 → 1,510 | 2,069 → 2,070 | 217 → 221 | 0 | 83.33% → 83.86% | 14.65% → 14.93% | 24.92% → 25.35% |
| 3 | 503 → 521 | 137 → 135 | 1,272 → 1,254 | 1,984 → 1,986 | 355 → 359 | 0 | 78.59% → 79.42% | 28.34% → 29.35% | 41.66% → 42.86% |
| 5 | 673 → 695 | 217 → 211 | 1,102 → 1,080 | 1,904 → 1,910 | 367 → 371 | 0 | 75.62% → 76.71% | 37.92% → 39.15% | 50.51% → 51.85% |
| 10 | 963 → 990 | 352 → 338 | 812 → 785 | 1,769 → 1,783 | 384 → 388 | 0 | 73.23% → 74.55% | 54.25% → 55.77% | 62.33% → 63.81% |
| all | 1,691 → 1,715 | 770 → 750 | 84 → 60 | 1,351 → 1,371 | 414 → 418 | 0 | 68.71% → 69.57% | 95.27% → 96.62% | 79.84% → 80.90% |

<!-- end history-whole-head-combined -->

### Whole head · ranking

<!-- table history-whole-head-ranking -->

| Budget | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 260 → 270 | 52 → 46 | 1,515 → 1,505 | 2,069 → 2,075 | 217 → 213 | 0 | 83.33% → 85.44% | 14.65% → 15.21% | 24.92% → 25.82% |
| 3 | 503 → 525 | 137 → 119 | 1,272 → 1,250 | 1,984 → 2,002 | 355 → 351 | 0 | 78.59% → 81.52% | 28.34% → 29.58% | 41.66% → 43.41% |
| 5 | 673 → 705 | 217 → 189 | 1,102 → 1,070 | 1,904 → 1,932 | 367 → 363 | 0 | 75.62% → 78.86% | 37.92% → 39.72% | 50.51% → 52.83% |
| 10 | 963 → 987 | 352 → 326 | 812 → 788 | 1,769 → 1,795 | 384 → 386 | 0 | 73.23% → 75.17% | 54.25% → 55.61% | 62.33% → 63.92% |
| all | 1,691 | 770 | 84 | 1,351 | 414 | 0 | 68.71% | 95.27% | 79.84% |

<!-- end history-whole-head-ranking -->

## The three panel queues whose first affected test stands late

In the milestone 94 order the first affected unchanged test stands at slot 3 in `meridian_246`, 8 in
`meridian_273` and 11 in `meridian_352`.

* **246 moves.** The parametrized caller `test_recognize_single_codes` runs the changed loop, and both
  implementations prove it. `ranking` puts it first. Both also prove that three neighbours never run
  the loop. The lifecycle study decided to keep all three, so `cuts` leaves the queue as it is, and
  only the diagnostic `protected-cuts` moves the caller up.
* **273 stays.** `test_invalid_path` sends a request, and Flask's router enters the changed function.
  The router is outside the captured source, so no reach proof is possible. The program also starts
  itself in a child process, which leaves the avoidance of its neighbours open.
* **352 stays.** `test_pipeline` runs a stage that the program finds by name in a module namespace at
  run time. The proofs support no such lookup. An earlier decision protects the other picks too.

[SENSITIVITY.md](SENSITIVITY.md) has the first affected slot of every arm.

## Projects with a withdrawn test

<!-- table projects -->

| Project | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| wachawo/checkcrontab | 8 | 0 | 8 | 0 | 0 |
| zhangt58/pyrpn | 6 | 0 | 6 | 0 | 0 |
| farfarfun/funapi | 4 | 0 | 4 | 0 | 0 |
| harrison-broadbent/libgen-api | 1 | 0 | 1 | 0 | 0 |
| richard-hartmann/binfootprint | 1 | 0 | 1 | 0 | 0 |

<!-- end projects -->

The local report has the real history and the authored examples apart, at `totals["real history"]` and
`totals["authored"]`. Every withdrawn, added and moved ID and the tests that enter or leave each
budget are at `moves`. The first affected rank of every arm is at `first`.

# Meridian v1 · measured outcomes

[Study](README.md) · [Release policy](RELEASE.md) · [Source review](FRESH.md) · [Reproduction](CHECKS.md)

All labels are draft source judgments. Counts refer to test definitions.
The primary draft is unchanged. The two independent agent worksheets
were sealed before prediction. Human review is pending.

N counts eligible definitions. U counts uncertain selections and ? counts
unclassified selections. Both occupy budget slots and stay outside
classified denominators. P, R, F1, classification accuracy and selection
reduction are percentages. An em dash marks an undefined ratio or an
empty list. Empty counts cases with no picks, including populations with
no eligible rows. Filter the population first and cut the review order
separately per change. All figures below are micro unless labeled macro.

The full offline report preserves all 36 orders, including the 29 earlier
references. The matrix stores identical views once. Resolve an order with
`views[lookup[pool][budget][arm]]` in each case. For example, use
`make compare-meridian CASE=prism_145 BUDGET=3` to read a single comparison.

## Development · 536 supported changes

Unchanged tests, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 3876 | 1179 | 949 | 282 | 1013 | 411 | 0 | 50 | 55.40 | 80.70 | 65.70 | 64.04 | 34.49 |
| horizon | 3876 | 1363 | 732 | 98 | 1230 | 411 | 0 | 45 | 65.06 | 93.29 | 76.66 | 75.75 | 35.35 |
| prism_source | 3876 | 1302 | 726 | 159 | 1236 | 411 | 0 | 52 | 64.20 | 89.12 | 74.63 | 74.15 | 37.07 |
| prism | 3876 | 1382 | 726 | 79 | 1236 | 411 | 0 | 41 | 65.56 | 94.59 | 77.44 | 76.48 | 35.01 |
| safe | 3876 | 1382 | 726 | 79 | 1236 | 411 | 0 | 41 | 65.56 | 94.59 | 77.44 | 76.48 | 35.01 |
| ordinary | 3876 | 1382 | 726 | 79 | 1236 | 411 | 0 | 41 | 65.56 | 94.59 | 77.44 | 76.48 | 35.01 |
| assumptions | 3876 | 1393 | 726 | 68 | 1236 | 411 | 0 | 39 | 65.74 | 95.35 | 77.82 | 76.80 | 34.73 |
| cuts | 3876 | 1382 | 723 | 79 | 1239 | 411 | 0 | 41 | 65.65 | 94.59 | 77.51 | 76.57 | 35.09 |
| source | 3876 | 1302 | 723 | 159 | 1239 | 411 | 0 | 52 | 64.30 | 89.12 | 74.70 | 74.23 | 37.15 |
| combined | 3876 | 1393 | 723 | 68 | 1239 | 411 | 0 | 39 | 65.83 | 95.35 | 77.89 | 76.89 | 34.80 |
| ranking | 3876 | 1393 | 723 | 68 | 1239 | 411 | 0 | 39 | 65.83 | 95.35 | 77.89 | 76.89 | 34.80 |

Whole head, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 4107 | 1406 | 949 | 285 | 1013 | 412 | 0 | 35 | 59.70 | 83.15 | 69.50 | 66.22 | 32.63 |
| horizon | 4107 | 1590 | 732 | 101 | 1230 | 412 | 0 | 31 | 68.48 | 94.03 | 79.24 | 77.20 | 33.43 |
| prism | 4107 | 1609 | 726 | 82 | 1236 | 412 | 0 | 28 | 68.91 | 95.15 | 79.93 | 77.88 | 33.11 |
| source | 4107 | 1529 | 723 | 162 | 1239 | 412 | 0 | 38 | 67.90 | 90.42 | 77.56 | 75.77 | 35.14 |
| combined | 4107 | 1620 | 723 | 71 | 1239 | 412 | 0 | 27 | 69.14 | 95.80 | 80.32 | 78.26 | 32.92 |

Combined review budgets and matching Prism affected count. Saturation counts queues already fully visible.

| Pool | Slots | Prism TP | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction | Saturated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 238 | 4107 | 240 | 52 | 1451 | 1910 | 217 | 0 | 27 | 82.19 | 14.19 | 24.21 | 58.86 | 87.61 | 240 |
| whole_head | 3 | 459 | 4107 | 462 | 130 | 1229 | 1832 | 355 | 0 | 27 | 78.04 | 27.32 | 40.47 | 62.80 | 76.94 | 87 |
| whole_head | 5 | 612 | 4107 | 618 | 203 | 1073 | 1759 | 367 | 0 | 27 | 75.27 | 36.55 | 49.20 | 65.07 | 71.07 | 61 |
| whole_head | 10 | 885 | 4107 | 896 | 322 | 795 | 1640 | 383 | 0 | 27 | 73.56 | 52.99 | 61.60 | 69.42 | 61.02 | 25 |
| whole_head | all | 1609 | 4107 | 1620 | 723 | 71 | 1239 | 412 | 0 | 27 | 69.14 | 95.80 | 80.32 | 78.26 | 32.92 | 0 |
| unchanged | 1 | 215 | 3876 | 218 | 61 | 1243 | 1901 | 218 | 0 | 39 | 78.14 | 14.92 | 25.06 | 61.90 | 87.18 | 218 |
| unchanged | 3 | 408 | 3876 | 414 | 150 | 1047 | 1812 | 359 | 0 | 39 | 73.40 | 28.34 | 40.89 | 65.03 | 76.19 | 73 |
| unchanged | 5 | 554 | 3876 | 563 | 223 | 898 | 1739 | 371 | 0 | 39 | 71.63 | 38.54 | 50.11 | 67.25 | 70.15 | 57 |
| unchanged | 10 | 798 | 3876 | 809 | 348 | 652 | 1614 | 385 | 0 | 39 | 69.92 | 55.37 | 61.80 | 70.79 | 60.22 | 20 |
| unchanged | all | 1382 | 3876 | 1393 | 723 | 68 | 1239 | 411 | 0 | 39 | 65.83 | 95.35 | 77.89 | 76.89 | 34.80 | 0 |

Unchanged project macro, uncapped. Parentheses count projects with a defined ratio. The inherited project filter excludes authored and derived populations.

| Arm | P | R | F1 | Acc |
| --- | --- | --- | --- | --- |
| shipped | 63.80 (135) | 73.12 (168) | 69.09 (134) | 66.83 (169) |
| horizon | 72.92 (149) | 84.91 (168) | 77.83 (149) | 77.35 (169) |
| prism | 74.43 (153) | 86.97 (168) | 78.74 (153) | 78.93 (169) |
| source | 72.89 (142) | 80.66 (168) | 77.59 (142) | 75.20 (169) |
| combined | 75.16 (155) | 88.08 (168) | 79.23 (155) | 79.98 (169) |

Paired project bootstrap, combined minus Prism. Intervals show percentage points over 2,000 resamples with seed 438. Leave-one-project-out bounds are the minimum and maximum resulting micro differences among included projects.

| Metric | Defined draws | Low | High | Omit one min | Omit one max |
| --- | --- | --- | --- | --- | --- |
| f1 | 2000 | 0.02 | 1.26 | 0.23 | 0.53 |
| precision | 2000 | 0.04 | 0.69 | 0.18 | 0.32 |
| recall | 2000 | 0.00 | 2.25 | 0.30 | 0.88 |

## Earlier Prism panel · subset of development

Unchanged tests, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 241 | 67 | 38 | 49 | 79 | 7 | 0 | 9 | 63.81 | 57.76 | 60.63 | 62.66 | 53.53 |
| horizon | 241 | 67 | 38 | 49 | 79 | 7 | 0 | 9 | 63.81 | 57.76 | 60.63 | 62.66 | 53.53 |
| prism_source | 241 | 67 | 38 | 49 | 79 | 7 | 0 | 9 | 63.81 | 57.76 | 60.63 | 62.66 | 53.53 |
| prism | 241 | 67 | 38 | 49 | 79 | 7 | 0 | 9 | 63.81 | 57.76 | 60.63 | 62.66 | 53.53 |
| safe | 241 | 67 | 38 | 49 | 79 | 7 | 0 | 9 | 63.81 | 57.76 | 60.63 | 62.66 | 53.53 |
| ordinary | 241 | 67 | 38 | 49 | 79 | 7 | 0 | 9 | 63.81 | 57.76 | 60.63 | 62.66 | 53.53 |
| assumptions | 241 | 78 | 38 | 38 | 79 | 7 | 0 | 7 | 67.24 | 67.24 | 67.24 | 67.38 | 48.96 |
| cuts | 241 | 67 | 35 | 49 | 82 | 7 | 0 | 9 | 65.69 | 57.76 | 61.47 | 63.95 | 54.77 |
| source | 241 | 67 | 35 | 49 | 82 | 7 | 0 | 9 | 65.69 | 57.76 | 61.47 | 63.95 | 54.77 |
| combined | 241 | 78 | 35 | 38 | 82 | 7 | 0 | 7 | 69.03 | 67.24 | 68.12 | 68.67 | 50.21 |
| ranking | 241 | 78 | 35 | 38 | 82 | 7 | 0 | 7 | 69.03 | 67.24 | 68.12 | 68.67 | 50.21 |

Whole head, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 256 | 81 | 38 | 50 | 79 | 7 | 0 | 7 | 68.07 | 61.83 | 64.80 | 64.52 | 50.78 |
| horizon | 256 | 81 | 38 | 50 | 79 | 7 | 0 | 7 | 68.07 | 61.83 | 64.80 | 64.52 | 50.78 |
| prism | 256 | 81 | 38 | 50 | 79 | 7 | 0 | 7 | 68.07 | 61.83 | 64.80 | 64.52 | 50.78 |
| source | 256 | 81 | 35 | 50 | 82 | 7 | 0 | 7 | 69.83 | 61.83 | 65.59 | 65.73 | 51.95 |
| combined | 256 | 92 | 35 | 39 | 82 | 7 | 0 | 6 | 72.44 | 70.23 | 71.32 | 70.16 | 47.66 |

Combined review budgets and matching Prism affected count. Saturation counts queues already fully visible.

| Pool | Slots | Prism TP | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction | Saturated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 16 | 256 | 18 | 4 | 113 | 113 | 0 | 0 | 6 | 81.82 | 13.74 | 23.53 | 52.82 | 91.41 | 18 |
| whole_head | 3 | 40 | 256 | 43 | 12 | 88 | 105 | 2 | 0 | 6 | 78.18 | 32.82 | 46.24 | 59.68 | 77.73 | 10 |
| whole_head | 5 | 53 | 256 | 59 | 20 | 72 | 97 | 3 | 0 | 6 | 74.68 | 45.04 | 56.19 | 62.90 | 67.97 | 4 |
| whole_head | 10 | 75 | 256 | 86 | 34 | 45 | 83 | 6 | 0 | 6 | 71.67 | 65.65 | 68.53 | 68.15 | 50.78 | 1 |
| whole_head | all | 81 | 256 | 92 | 35 | 39 | 82 | 7 | 0 | 6 | 72.44 | 70.23 | 71.32 | 70.16 | 47.66 | 0 |
| unchanged | 1 | 13 | 241 | 16 | 5 | 100 | 112 | 0 | 0 | 7 | 76.19 | 13.79 | 23.36 | 54.94 | 91.29 | 16 |
| unchanged | 3 | 31 | 241 | 37 | 14 | 79 | 103 | 3 | 0 | 7 | 72.55 | 31.90 | 44.31 | 60.09 | 77.59 | 6 |
| unchanged | 5 | 44 | 241 | 53 | 22 | 63 | 95 | 4 | 0 | 7 | 70.67 | 45.69 | 55.50 | 63.52 | 67.22 | 4 |
| unchanged | 10 | 63 | 241 | 74 | 34 | 42 | 83 | 7 | 0 | 7 | 68.52 | 63.79 | 66.07 | 67.38 | 52.28 | 0 |
| unchanged | all | 67 | 241 | 78 | 35 | 38 | 82 | 7 | 0 | 7 | 69.03 | 67.24 | 68.12 | 68.67 | 50.21 | 0 |

Unchanged project macro, uncapped. Parentheses count projects with a defined ratio. The inherited project filter excludes authored and derived populations.

| Arm | P | R | F1 | Acc |
| --- | --- | --- | --- | --- |
| shipped | 69.23 (19) | 54.73 (28) | 70.16 (19) | 64.29 (28) |
| horizon | 69.23 (19) | 54.73 (28) | 70.16 (19) | 64.29 (28) |
| prism | 69.23 (19) | 54.73 (28) | 70.16 (19) | 64.29 (28) |
| source | 72.57 (19) | 54.73 (28) | 72.29 (19) | 65.48 (28) |
| combined | 75.18 (21) | 61.43 (28) | 74.61 (21) | 70.61 (28) |

Paired project bootstrap, combined minus Prism. Intervals show percentage points over 2,000 resamples with seed 438. Leave-one-project-out bounds are the minimum and maximum resulting micro differences among included projects.

| Metric | Defined draws | Low | High | Omit one min | Omit one max |
| --- | --- | --- | --- | --- | --- |
| f1 | 2000 | 0.41 | 19.96 | 3.44 | 8.19 |
| precision | 2000 | 0.84 | 12.00 | 3.17 | 5.85 |
| recall | 2000 | 0.00 | 25.00 | 3.70 | 10.68 |

## Prospective · all 24 projects

Unchanged tests, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| horizon | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| prism_source | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| prism | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| safe | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| ordinary | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| assumptions | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| cuts | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| source | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| combined | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| ranking | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |

Whole head, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 258 | 45 | 47 | 39 | 112 | 2 | 0 | 7 | 48.91 | 53.57 | 51.14 | 64.61 | 63.57 |
| horizon | 258 | 45 | 47 | 39 | 112 | 2 | 0 | 7 | 48.91 | 53.57 | 51.14 | 64.61 | 63.57 |
| prism | 258 | 45 | 47 | 39 | 112 | 2 | 0 | 7 | 48.91 | 53.57 | 51.14 | 64.61 | 63.57 |
| source | 258 | 45 | 47 | 39 | 112 | 2 | 0 | 7 | 48.91 | 53.57 | 51.14 | 64.61 | 63.57 |
| combined | 258 | 45 | 47 | 39 | 112 | 2 | 0 | 7 | 48.91 | 53.57 | 51.14 | 64.61 | 63.57 |

Combined review budgets and matching Prism affected count. Saturation counts queues already fully visible.

| Pool | Slots | Prism TP | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction | Saturated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 17 | 258 | 17 | 0 | 67 | 159 | 0 | 0 | 7 | 100.00 | 20.24 | 33.66 | 72.43 | 93.41 | 17 |
| whole_head | 3 | 32 | 258 | 32 | 7 | 52 | 152 | 0 | 0 | 7 | 82.05 | 38.10 | 52.03 | 75.72 | 84.88 | 5 |
| whole_head | 5 | 38 | 258 | 38 | 14 | 46 | 145 | 0 | 0 | 7 | 73.08 | 45.24 | 55.88 | 75.31 | 79.84 | 2 |
| whole_head | 10 | 41 | 258 | 41 | 30 | 43 | 129 | 1 | 0 | 7 | 57.75 | 48.81 | 52.90 | 69.96 | 72.09 | 0 |
| whole_head | all | 45 | 258 | 45 | 47 | 39 | 112 | 2 | 0 | 7 | 48.91 | 53.57 | 51.14 | 64.61 | 63.57 | 0 |
| unchanged | 1 | 12 | 241 | 12 | 3 | 55 | 156 | 0 | 0 | 9 | 80.00 | 17.91 | 29.27 | 74.34 | 93.78 | 12 |
| unchanged | 3 | 21 | 241 | 21 | 11 | 46 | 148 | 0 | 0 | 9 | 65.62 | 31.34 | 42.42 | 74.78 | 86.72 | 2 |
| unchanged | 5 | 24 | 241 | 24 | 21 | 43 | 138 | 0 | 0 | 9 | 53.33 | 35.82 | 42.86 | 71.68 | 81.33 | 1 |
| unchanged | 10 | 25 | 241 | 25 | 35 | 42 | 124 | 2 | 0 | 9 | 41.67 | 37.31 | 39.37 | 65.93 | 74.27 | 0 |
| unchanged | all | 28 | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 | 0 |

Unchanged project macro, uncapped. Parentheses count projects with a defined ratio. The inherited project filter excludes authored and derived populations.

| Arm | P | R | F1 | Acc |
| --- | --- | --- | --- | --- |
| shipped | 69.24 (15) | 61.11 (24) | 73.17 (15) | 66.34 (24) |
| horizon | 69.24 (15) | 61.11 (24) | 73.17 (15) | 66.34 (24) |
| prism | 69.24 (15) | 61.11 (24) | 73.17 (15) | 66.34 (24) |
| source | 69.24 (15) | 61.11 (24) | 73.17 (15) | 66.34 (24) |
| combined | 69.24 (15) | 61.11 (24) | 73.17 (15) | 66.34 (24) |

Paired project bootstrap, combined minus Prism. Intervals show percentage points over 2,000 resamples with seed 438. Leave-one-project-out bounds are the minimum and maximum resulting micro differences among included projects.

| Metric | Defined draws | Low | High | Omit one min | Omit one max |
| --- | --- | --- | --- | --- | --- |
| f1 | 2000 | 0.00 | 0.00 | 0.00 | 0.00 |
| precision | 2000 | 0.00 | 0.00 | 0.00 | 0.00 |
| recall | 2000 | 0.00 | 0.00 | 0.00 | 0.00 |

## General · 12 projects

Unchanged tests, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| horizon | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| prism_source | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| prism | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| safe | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| ordinary | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| assumptions | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| cuts | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| source | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| combined | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |
| ranking | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 |

Whole head, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 134 | 24 | 20 | 6 | 80 | 0 | 0 | 2 | 54.55 | 80.00 | 64.86 | 80.00 | 67.16 |
| horizon | 134 | 24 | 20 | 6 | 80 | 0 | 0 | 2 | 54.55 | 80.00 | 64.86 | 80.00 | 67.16 |
| prism | 134 | 24 | 20 | 6 | 80 | 0 | 0 | 2 | 54.55 | 80.00 | 64.86 | 80.00 | 67.16 |
| source | 134 | 24 | 20 | 6 | 80 | 0 | 0 | 2 | 54.55 | 80.00 | 64.86 | 80.00 | 67.16 |
| combined | 134 | 24 | 20 | 6 | 80 | 0 | 0 | 2 | 54.55 | 80.00 | 64.86 | 80.00 | 67.16 |

Combined review budgets and matching Prism affected count. Saturation counts queues already fully visible.

| Pool | Slots | Prism TP | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction | Saturated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 10 | 134 | 10 | 0 | 20 | 100 | 0 | 0 | 2 | 100.00 | 33.33 | 50.00 | 84.62 | 92.54 | 10 |
| whole_head | 3 | 18 | 134 | 18 | 2 | 12 | 98 | 0 | 0 | 2 | 90.00 | 60.00 | 72.00 | 89.23 | 85.07 | 2 |
| whole_head | 5 | 21 | 134 | 21 | 6 | 9 | 94 | 0 | 0 | 2 | 77.78 | 70.00 | 73.68 | 88.46 | 79.85 | 1 |
| whole_head | 10 | 22 | 134 | 22 | 14 | 8 | 86 | 0 | 0 | 2 | 61.11 | 73.33 | 66.67 | 83.08 | 73.13 | 0 |
| whole_head | all | 24 | 134 | 24 | 20 | 6 | 80 | 0 | 0 | 2 | 54.55 | 80.00 | 64.86 | 80.00 | 67.16 | 0 |
| unchanged | 1 | 9 | 131 | 9 | 0 | 18 | 100 | 0 | 0 | 3 | 100.00 | 33.33 | 50.00 | 85.83 | 93.13 | 9 |
| unchanged | 3 | 16 | 131 | 16 | 2 | 11 | 98 | 0 | 0 | 3 | 88.89 | 59.26 | 71.11 | 89.76 | 86.26 | 2 |
| unchanged | 5 | 19 | 131 | 19 | 6 | 8 | 94 | 0 | 0 | 3 | 76.00 | 70.37 | 73.08 | 88.98 | 80.92 | 1 |
| unchanged | 10 | 19 | 131 | 19 | 14 | 8 | 86 | 0 | 0 | 3 | 57.58 | 70.37 | 63.33 | 82.68 | 74.81 | 0 |
| unchanged | all | 21 | 131 | 21 | 20 | 6 | 80 | 0 | 0 | 3 | 51.22 | 77.78 | 61.76 | 79.53 | 68.70 | 0 |

Unchanged project macro, uncapped. Parentheses count projects with a defined ratio. The inherited project filter excludes authored and derived populations.

| Arm | P | R | F1 | Acc |
| --- | --- | --- | --- | --- |
| shipped | 81.57 (9) | 72.22 (12) | 83.52 (9) | 86.56 (12) |
| horizon | 81.57 (9) | 72.22 (12) | 83.52 (9) | 86.56 (12) |
| prism | 81.57 (9) | 72.22 (12) | 83.52 (9) | 86.56 (12) |
| source | 81.57 (9) | 72.22 (12) | 83.52 (9) | 86.56 (12) |
| combined | 81.57 (9) | 72.22 (12) | 83.52 (9) | 86.56 (12) |

Paired project bootstrap, combined minus Prism. Intervals show percentage points over 2,000 resamples with seed 438. Leave-one-project-out bounds are the minimum and maximum resulting micro differences among included projects.

| Metric | Defined draws | Low | High | Omit one min | Omit one max |
| --- | --- | --- | --- | --- | --- |
| f1 | 2000 | 0.00 | 0.00 | 0.00 | 0.00 |
| precision | 2000 | 0.00 | 0.00 | 0.00 | 0.00 |
| recall | 2000 | 0.00 | 0.00 | 0.00 | 0.00 |

## Enriched · 12 projects

Unchanged tests, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| horizon | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| prism_source | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| prism | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| safe | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| ordinary | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| assumptions | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| cuts | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| source | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| combined | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |
| ranking | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 |

Whole head, uncapped.

| Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 124 | 21 | 27 | 33 | 32 | 2 | 0 | 5 | 43.75 | 38.89 | 41.18 | 46.90 | 59.68 |
| horizon | 124 | 21 | 27 | 33 | 32 | 2 | 0 | 5 | 43.75 | 38.89 | 41.18 | 46.90 | 59.68 |
| prism | 124 | 21 | 27 | 33 | 32 | 2 | 0 | 5 | 43.75 | 38.89 | 41.18 | 46.90 | 59.68 |
| source | 124 | 21 | 27 | 33 | 32 | 2 | 0 | 5 | 43.75 | 38.89 | 41.18 | 46.90 | 59.68 |
| combined | 124 | 21 | 27 | 33 | 32 | 2 | 0 | 5 | 43.75 | 38.89 | 41.18 | 46.90 | 59.68 |

Combined review budgets and matching Prism affected count. Saturation counts queues already fully visible.

| Pool | Slots | Prism TP | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction | Saturated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 7 | 124 | 7 | 0 | 47 | 59 | 0 | 0 | 5 | 100.00 | 12.96 | 22.95 | 58.41 | 94.35 | 7 |
| whole_head | 3 | 14 | 124 | 14 | 5 | 40 | 54 | 0 | 0 | 5 | 73.68 | 25.93 | 38.36 | 60.18 | 84.68 | 3 |
| whole_head | 5 | 17 | 124 | 17 | 8 | 37 | 51 | 0 | 0 | 5 | 68.00 | 31.48 | 43.04 | 60.18 | 79.84 | 1 |
| whole_head | 10 | 19 | 124 | 19 | 16 | 35 | 43 | 1 | 0 | 5 | 54.29 | 35.19 | 42.70 | 54.87 | 70.97 | 0 |
| whole_head | all | 21 | 124 | 21 | 27 | 33 | 32 | 2 | 0 | 5 | 43.75 | 38.89 | 41.18 | 46.90 | 59.68 | 0 |
| unchanged | 1 | 3 | 110 | 3 | 3 | 37 | 56 | 0 | 0 | 6 | 50.00 | 7.50 | 13.04 | 59.60 | 94.55 | 3 |
| unchanged | 3 | 5 | 110 | 5 | 9 | 35 | 50 | 0 | 0 | 6 | 35.71 | 12.50 | 18.52 | 55.56 | 87.27 | 0 |
| unchanged | 5 | 5 | 110 | 5 | 15 | 35 | 44 | 0 | 0 | 6 | 25.00 | 12.50 | 16.67 | 49.49 | 81.82 | 0 |
| unchanged | 10 | 6 | 110 | 6 | 21 | 34 | 38 | 2 | 0 | 6 | 22.22 | 15.00 | 17.91 | 44.44 | 73.64 | 0 |
| unchanged | all | 7 | 110 | 7 | 27 | 33 | 32 | 2 | 0 | 6 | 20.59 | 17.50 | 18.92 | 39.39 | 67.27 | 0 |

Unchanged project macro, uncapped. Parentheses count projects with a defined ratio. The inherited project filter excludes authored and derived populations.

| Arm | P | R | F1 | Acc |
| --- | --- | --- | --- | --- |
| shipped | 50.74 (6) | 50.00 (12) | 57.64 (6) | 46.13 (12) |
| horizon | 50.74 (6) | 50.00 (12) | 57.64 (6) | 46.13 (12) |
| prism | 50.74 (6) | 50.00 (12) | 57.64 (6) | 46.13 (12) |
| source | 50.74 (6) | 50.00 (12) | 57.64 (6) | 46.13 (12) |
| combined | 50.74 (6) | 50.00 (12) | 57.64 (6) | 46.13 (12) |

Paired project bootstrap, combined minus Prism. Intervals show percentage points over 2,000 resamples with seed 438. Leave-one-project-out bounds are the minimum and maximum resulting micro differences among included projects.

| Metric | Defined draws | Low | High | Omit one min | Omit one max |
| --- | --- | --- | --- | --- | --- |
| f1 | 2000 | 0.00 | 0.00 | 0.00 | 0.00 |
| precision | 2000 | 0.00 | 0.00 | 0.00 | 0.00 |
| recall | 2000 | 0.00 | 0.00 | 0.00 | 0.00 |

## Every change to the uncapped development queue

| Case | ID | Prism | Combined | Draft | Rule | Conditional | Target | Base / head lines |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prism_008 | `tests/test_setctime.py::test_timestamp_exceeds_lower_bound` | 11 | — | unaffected | guard-dominance | — | win32_setctime.py::setctime | 58–58 / 58–58 |
| prism_008 | `tests/test_setctime.py::test_timestamp_exceeds_upper_bound` | 12 | — | unaffected | guard-dominance | — | win32_setctime.py::setctime | 58–58 / 58–58 |
| prism_072 | `tests/test.py::TestDefinedFunction.test_call_method` | — | 1 | affected | scoped-call | native-package-v1 | python/llm_tool/tool.py::get_type_name | 44–44 / 44–44 |
| prism_072 | `tests/test.py::TestGetTypeName.test_none` | — | 2 | affected | scoped-call | native-package-v1 | python/llm_tool/tool.py::get_type_name | 44–44 / 44–44 |
| prism_072 | `tests/test.py::TestGetTypeName.test_type_parsing_exception` | — | 3 | affected | scoped-call | native-package-v1 | python/llm_tool/tool.py::get_type_name | 44–44 / 44–44 |
| prism_072 | `tests/test.py::TestGetTypeName.test_typing_types` | — | 4 | affected | scoped-call | native-package-v1 | python/llm_tool/tool.py::get_type_name | 44–44 / 44–44 |
| prism_072 | `tests/test.py::TestTool.test_default_val_in_desc` | — | 5 | affected | scoped-call | native-package-v1 | python/llm_tool/tool.py::get_type_name | 44–44 / 44–44 |
| prism_072 | `tests/test.py::TestTool.test_param_type_exception` | — | 6 | affected | scoped-call | native-package-v1 | python/llm_tool/tool.py::get_type_name | 44–44 / 44–44 |
| prism_072 | `tests/test.py::TestTool.test_return_desc_required_exception` | — | 7 | affected | scoped-call | native-package-v1 | python/llm_tool/tool.py::get_type_name | 44–44 / 44–44 |
| prism_145 | `tests/tcp_latency_test.py::test_latencyPoint_return_is_float` | — | 1 | affected | scoped-call | socket-setup-v1 | tcp_latency/tcp_latency.py::latency_point | 118–118 / 115–115 |
| prism_145 | `tests/tcp_latency_test.py::test_latencyPoint_unreachable_host` | — | 2 | affected | scoped-call | socket-setup-v1 | tcp_latency/tcp_latency.py::latency_point | 118–118 / 115–115 |
| prism_145 | `tests/tcp_latency_test.py::test_tcpLatency_multiple_runs` | — | 3 | affected | scoped-call | socket-setup-v1 | tcp_latency/tcp_latency.py::latency_point | 118–118 / 115–115 |
| prism_145 | `tests/tcp_latency_test.py::test_tcpLatency_valid_list_return` | — | 4 | affected | scoped-call | socket-setup-v1 | tcp_latency/tcp_latency.py::latency_point | 118–118 / 115–115 |
| prism_277 | `tests/test_jsoncli.py::test_set_value` | 1 | — | unaffected | guard-dominance | — | jsoncli/__init__.py::convert_to_data_type | 89–89 / 89–96 |

The [call ledger](MISSES.md) and [withdrawal ledger](EXTRAS.md) give
per-definition reasons. The [rejected write policy](rejected-writes.json)
records an earlier development regression on two projects. The result above
uses the two-sided holder proof. The historical observation is untouched.

## Label sensitivity

Prospective unchanged, uncapped. The reconciled version is a secondary agent interpretation.

| Draft | Arm | N | TP | FP | FN | TN | U | ? | Empty | P | R | F1 | Acc | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| adjudicated | prism | 241 | 28 | 48 | 39 | 115 | 1 | 0 | 9 | 36.84 | 41.79 | 39.16 | 62.17 | 68.05 |
| adjudicated | combined | 241 | 28 | 48 | 39 | 115 | 1 | 0 | 9 | 36.84 | 41.79 | 39.16 | 62.17 | 68.05 |
| first | prism | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| first | combined | 241 | 28 | 47 | 39 | 112 | 2 | 0 | 9 | 37.33 | 41.79 | 39.44 | 61.95 | 68.05 |
| second | prism | 241 | 29 | 48 | 41 | 115 | 0 | 0 | 9 | 37.66 | 41.43 | 39.46 | 61.80 | 68.05 |
| second | combined | 241 | 29 | 48 | 41 | 115 | 0 | 0 | 9 | 37.66 | 41.43 | 39.46 | 61.80 | 68.05 |

## Per-project prospective results

Unchanged tests, uncapped. First is the rank of the first draft affected pick. Δ counts additions and withdrawals relative to Prism.

| Case | Repository | Cohort | N | TP | FP | FN | TN | U | ? | First | Δ | P | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meridian_025 | anarkiwi/vesselasid | general | 8 | 4 | 0 | 0 | 4 | 0 | 0 | 1 | 0 | 100.00 | 100.00 |
| meridian_026 | datakortet/dkjason | general | 14 | 2 | 0 | 1 | 10 | 0 | 0 | 1 | 0 | 100.00 | 66.67 |
| meridian_027 | bsgip/epyjson | general | 15 | 0 | 0 | 2 | 13 | 0 | 0 | — | 0 | — | 0.00 |
| meridian_037 | danionella/daio | general | 4 | 1 | 0 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00 | 100.00 |
| meridian_038 | mosparo/django-integration | general | 16 | 5 | 1 | 0 | 7 | 0 | 0 | 1 | 0 | 83.33 | 100.00 |
| meridian_046 | DhaniAAA/panen-tweet | general | 18 | 4 | 14 | 0 | 0 | 0 | 0 | 1 | 0 | 22.22 | 100.00 |
| meridian_051 | ozan2003/dfa | general | 14 | 0 | 0 | 2 | 12 | 0 | 0 | — | 0 | — | 0.00 |
| meridian_104 | priimak/sprats | general | 2 | 1 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 100.00 | 100.00 |
| meridian_132 | python-formate/astatine | general | 9 | 0 | 0 | 1 | 8 | 0 | 0 | — | 0 | — | 0.00 |
| meridian_133 | Lars147/pykitty | general | 10 | 1 | 0 | 0 | 9 | 0 | 0 | 1 | 0 | 100.00 | 100.00 |
| meridian_159 | farfarfun/funapi | general | 17 | 2 | 5 | 0 | 10 | 0 | 0 | 1 | 0 | 28.57 | 100.00 |
| meridian_162 | ahojukka5/Dijkstra | general | 4 | 1 | 0 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00 | 100.00 |
| meridian_232 | MeGaNeKoS/logveil | enriched | 15 | 0 | 0 | 4 | 11 | 0 | 0 | — | 0 | — | 0.00 |
| meridian_246 | marataj/strf_hint | enriched | 10 | 1 | 4 | 0 | 5 | 0 | 0 | 3 | 0 | 20.00 | 100.00 |
| meridian_271 | egormkn/run-in-subdirectory | enriched | 8 | 0 | 0 | 7 | 1 | 0 | 0 | — | 0 | — | 0.00 |
| meridian_273 | mghorbani2357/Mockend | enriched | 9 | 1 | 8 | 0 | 0 | 0 | 0 | 8 | 0 | 11.11 | 100.00 |
| meridian_276 | jessebrennan/cutest | enriched | 5 | 2 | 1 | 0 | 2 | 0 | 0 | 1 | 0 | 66.67 | 100.00 |
| meridian_279 | risqcapital/pyagnostics | enriched | 2 | 1 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 100.00 | 100.00 |
| meridian_300 | pykit3/k3ut | enriched | 10 | 0 | 0 | 5 | 3 | 0 | 0 | — | 0 | — | 0.00 |
| meridian_306 | liskin/arbtt-chart | enriched | 4 | 1 | 0 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00 | 100.00 |
| meridian_346 | fpcorso/light-cache | enriched | 13 | 0 | 0 | 9 | 4 | 0 | 0 | — | 0 | — | 0.00 |
| meridian_351 | lifeomic/logging-py | enriched | 13 | 0 | 0 | 5 | 1 | 0 | 0 | — | 0 | — | 0.00 |
| meridian_352 | vanandrew/memori | enriched | 17 | 1 | 14 | 0 | 0 | 2 | 0 | 11 | 0 | 6.67 | 100.00 |
| meridian_356 | szikszail/yamltopy | enriched | 4 | 0 | 0 | 3 | 1 | 0 | 0 | — | 0 | — | 0.00 |

## First observation by stable ID

Picks are ordered. The other lists classify the same unchanged population. Recorded search stops are limits of a proof search. They do not establish a bypass.

### meridian_025 · anarkiwi/vesselasid

**Ordered picks**  `tests/test_asid.py::TestBitOps.test_encodebits`, `tests/test_asid.py::TestAsid.test_loaddiffs`, `tests/test_asid.py::TestAsid.test_update`, `tests/test_asid.py::TestAsidSid.test_asid_sid`

### meridian_026 · datakortet/dkjason

**Ordered picks**  `tests/test_jason.py::test_jsonp`, `tests/test_jason.py::test_response`

**Affected misses**  `tests/test_jason.py::test_dumps`

**Uncertain omissions**  `tests/test_jason.py::test_set_dumps`

**Miss diagnostics**  1 × No supported bilateral operation prefix

### meridian_027 · bsgip/epyjson

**Ordered picks**  —

**Affected misses**  `tests/test_epyjson.py::test_make_single_phased`, `tests/test_epyjson.py::test_set_loads`

**Miss diagnostics**  2 × No supported bilateral operation prefix

### meridian_037 · danionella/daio

**Ordered picks**  `tests/test_all.py::test_video`

### meridian_038 · mosparo/django-integration

**Ordered picks**  `tests/test_MosparoField.py::test_mosparo_field_verify_data`, `tests/test_MosparoField.py::test_mosparo_field_verify_data_validation_error`, `tests/test_MosparoField.py::test_mosparo_field_verify_data_with_after_data_callback`, `tests/test_MosparoField.py::test_mosparo_field_verify_data_with_ignored_callback`, `tests/test_MosparoField.py::test_mosparo_field_verify_data_with_verifiable_callback`, `tests/test_MosparoField.py::test_mosparo_field_verify_data_without_mosparo_tokens`

**Draft extras**  `tests/test_MosparoField.py::test_mosparo_field_verify_data_without_mosparo_tokens`

**Uncertain omissions**  `tests/test_MosparoField.py::test_mosparo_field_verify_data_with_after_data_callback.test_callback`, `tests/test_MosparoField.py::test_mosparo_field_verify_data_with_ignored_callback.test_callback`, `tests/test_MosparoField.py::test_mosparo_field_verify_data_with_verifiable_callback.test_callback`

### meridian_046 · DhaniAAA/panen-tweet

**Ordered picks**  `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_lang_query`, `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver`, `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_success`, `tests/test_basic.py::TestTwitterScraper.test_init_custom_values`, `tests/test_basic.py::TestTwitterScraper.test_init_default_values`, `tests/test_basic.py::TestTwitterScraper.test_login_with_token`, `tests/test_basic.py::TestTwitterScraper.test_login_without_token`, `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver`, `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver`, `tests/test_basic.py::TestTwitterScraper.test_save_to_csv`, `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list`, `tests/test_basic.py::TestTwitterScraper.test_setup_driver_failure`, `tests/test_basic.py::TestTwitterScraper.test_setup_driver_success`, `tests/test_basic.py::TestUtilities.test_date_format`, `tests/test_basic.py::TestUtilities.test_url_encoding`, `tests/test_new_features.py::TestNewFeatures.test_auto_resume`, `tests/test_new_features.py::TestNewFeatures.test_download_media_success`, `tests/test_new_features.py::TestNewFeatures.test_scrape_with_media_download`

**Draft extras**  `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver`, `tests/test_basic.py::TestTwitterScraper.test_init_custom_values`, `tests/test_basic.py::TestTwitterScraper.test_init_default_values`, `tests/test_basic.py::TestTwitterScraper.test_login_with_token`, `tests/test_basic.py::TestTwitterScraper.test_login_without_token`, `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver`, `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver`, `tests/test_basic.py::TestTwitterScraper.test_save_to_csv`, `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list`, `tests/test_basic.py::TestUtilities.test_date_format`, `tests/test_basic.py::TestUtilities.test_url_encoding`, `tests/test_new_features.py::TestNewFeatures.test_auto_resume`, `tests/test_new_features.py::TestNewFeatures.test_download_media_success`, `tests/test_new_features.py::TestNewFeatures.test_scrape_with_media_download`

### meridian_051 · ozan2003/dfa

**Ordered picks**  —

**Affected misses**  `tests/test_dfa.py::TestDFA.test_minimize`, `tests/test_dfa.py::TestDFA.test_minimize_2`

**Miss diagnostics**  2 × No supported bilateral operation prefix

### meridian_104 · priimak/sprats

**Ordered picks**  `tests/test_variable.py::test_variable`

### meridian_132 · python-formate/astatine

**Ordered picks**  —

**Affected misses**  `tests/test_astatine.py::test_is_type_checking`

**Miss diagnostics**  1 × No supported bilateral operation prefix

### meridian_133 · Lars147/pykitty

**Ordered picks**  `tests/test_parser.py::TestParseExpenses.test_parse_expenses`

### meridian_159 · farfarfun/funapi

**Ordered picks**  `tests/test_smoke.py::test_generate_api_builds_config_and_delegates_without_network`, `tests/test_smoke.py::test_generate_api_passes_url_and_custom_template_through`, `tests/test_smoke.py::test_generate_api_rejects_unknown_encoding`, `tests/test_smoke.py::test_generate_api_rejects_url_and_path_together`, `tests/test_smoke.py::test_generate_api_requires_url_or_path`, `tests/test_smoke.py::test_generate_api_wraps_config_load_error`, `tests/test_smoke.py::test_import_generate_submodule`

**Draft extras**  `tests/test_smoke.py::test_generate_api_rejects_unknown_encoding`, `tests/test_smoke.py::test_generate_api_rejects_url_and_path_together`, `tests/test_smoke.py::test_generate_api_requires_url_or_path`, `tests/test_smoke.py::test_generate_api_wraps_config_load_error`, `tests/test_smoke.py::test_import_generate_submodule`

### meridian_162 · ahojukka5/Dijkstra

**Ordered picks**  `tests/test_dijkstra.py::test_dijkstra`

### meridian_232 · MeGaNeKoS/logveil

**Ordered picks**  —

**Affected misses**  `tests/test_generic.py::TestDecorators.test_log_on_error`, `tests/test_generic.py::TestDecorators.test_log_on_error_w_parentheses`, `tests/test_generic.py::TestDecorators.test_log_on_error_w_trace_stack`, `tests/test_generic.py::TestDecorators.test_log_on_error_wo_parentheses`

**Miss diagnostics**  4 × No supported bilateral operation prefix

### meridian_246 · marataj/strf_hint

**Ordered picks**  `tests/test_recognizer.py::test_check_string_group`, `tests/test_recognizer.py::test_match_patterns`, `tests/test_recognizer.py::test_recognize_single_codes`, `tests/test_recognizer.py::test_retrieve_unmatched`, `tests/test_recognizer.py::test_split_format_components`

**Draft extras**  `tests/test_recognizer.py::test_check_string_group`, `tests/test_recognizer.py::test_match_patterns`, `tests/test_recognizer.py::test_retrieve_unmatched`, `tests/test_recognizer.py::test_split_format_components`

### meridian_271 · egormkn/run-in-subdirectory

**Ordered picks**  —

**Affected misses**  `tests/test_run_in_subdirectory.py::test_allows_passing_command_as_the_first_positional_argument`, `tests/test_run_in_subdirectory.py::test_executable_is_searched_in_path`, `tests/test_run_in_subdirectory.py::test_propagates_return_code_from_subprocess`, `tests/test_run_in_subdirectory.py::test_runs_command_in_current_directory`, `tests/test_run_in_subdirectory.py::test_runs_command_in_directory_at_specified_level`, `tests/test_run_in_subdirectory.py::test_runs_command_in_specified_directory`, `tests/test_run_in_subdirectory.py::test_uses_arguments_from_sys_argv_by_default`

**Miss diagnostics**  7 × No supported bilateral operation prefix

### meridian_273 · mghorbani2357/Mockend

**Ordered picks**  `tests/test_mockend.py::TestPathValidator.test_interactive_mode_path_validation`, `tests/test_mockend.py::TestPathValidator.test_nested_path_validation`, `tests/test_mockend.py::TestPathValidator.test_simple_path_validation`, `tests/test_mockend.py::TestEndPoints.test_abortion`, `tests/test_mockend.py::TestEndPoints.test_delay_endpoint`, `tests/test_mockend.py::TestEndPoints.test_dummy_mode`, `tests/test_mockend.py::TestEndPoints.test_invalid_method`, `tests/test_mockend.py::TestEndPoints.test_invalid_path`, `tests/test_mockend.py::TestEndPoints.test_simple_endpoint`

**Draft extras**  `tests/test_mockend.py::TestPathValidator.test_interactive_mode_path_validation`, `tests/test_mockend.py::TestPathValidator.test_nested_path_validation`, `tests/test_mockend.py::TestPathValidator.test_simple_path_validation`, `tests/test_mockend.py::TestEndPoints.test_abortion`, `tests/test_mockend.py::TestEndPoints.test_delay_endpoint`, `tests/test_mockend.py::TestEndPoints.test_dummy_mode`, `tests/test_mockend.py::TestEndPoints.test_invalid_method`, `tests/test_mockend.py::TestEndPoints.test_simple_endpoint`

### meridian_276 · jessebrennan/cutest

**Ordered picks**  `test/test_smoke.py::SmokeTest.test_sample_module`, `test/test_smoke.py::SmokeTest.test_sample_suite`, `test/test_smoke.py::SmokeTest.test_sample_tests`

**Draft extras**  `test/test_smoke.py::SmokeTest.test_sample_tests`

### meridian_279 · risqcapital/pyagnostics

**Ordered picks**  `tests/test_report.py::test_labeled_source_block_preserves_whitespace`

### meridian_300 · pykit3/k3ut

**Ordered picks**  —

**Affected misses**  `test/test_ut.py::TestDd.test_dd_reports_its_caller`, `test/test_ut.py::TestWaitListening.test_wait_listening_bounds_each_wait_by_timeout`, `test/test_ut.py::TestWaitListening.test_wait_listening_closes_the_socket_when_setsockopt_fails`, `test/test_ut.py::TestWaitListening.test_wait_listening_connects_after_a_refusal`, `test/test_ut.py::TestWaitListening.test_wait_listening_retries_a_failed_socket`

**Uncertain omissions**  `test/test_ut.py::TestWaitListening.test_wait_listening_gives_up_after_timeout`, `test/test_ut.py::TestWaitListening.test_wait_listening_gives_up_on_a_hanging_connect`

**Miss diagnostics**  5 × No supported bilateral operation prefix

### meridian_306 · liskin/arbtt-chart

**Ordered picks**  `tests/test_prepare.py::test_prepare`

### meridian_346 · fpcorso/light-cache

**Ordered picks**  —

**Affected misses**  `tests/test_cacher.py::test_get_cache_path_with_directory`, `tests/test_cacher.py::test_get_cache_path_with_dot_directory`, `tests/test_cacher.py::test_get_cache_path_with_empty_directory`, `tests/test_cacher.py::test_get_cache_path_with_nested_directory`, `tests/test_cacher.py::test_get_cache_path_without_directory`, `tests/test_cacher.py::test_is_cache_directory_needed_with_dot_directory`, `tests/test_cacher.py::test_is_cache_directory_needed_with_empty_directory`, `tests/test_cacher.py::test_is_cache_directory_needed_with_none_directory`, `tests/test_cacher.py::test_is_cache_directory_needed_with_valid_directory`

**Miss diagnostics**  9 × No supported bilateral operation prefix

### meridian_351 · lifeomic/logging-py

**Ordered picks**  —

**Affected misses**  `tests/logger_test.py::LoggerTest.test_error_context`, `tests/logger_test.py::LoggerTest.test_extra`, `tests/logger_test.py::LoggerTest.test_json_logger_exception_includes_error`, `tests/logger_test.py::LoggerTest.test_json_logger_will_log_additional_context_using_child`, `tests/logger_test.py::LoggerTest.test_normal_context`

**Uncertain omissions**  `tests/logger_test.py::LoggerTest.test_dict`, `tests/logger_test.py::LoggerTest.test_error`, `tests/logger_test.py::LoggerTest.test_exception`, `tests/logger_test.py::LoggerTest.test_info`, `tests/logger_test.py::LoggerTest.test_info_with_args`, `tests/logger_test.py::LoggerTest.test_info_with_no_args`, `tests/logger_test.py::LoggerTest.test_warn`

**Miss diagnostics**  5 × No supported bilateral operation prefix

### meridian_352 · vanandrew/memori

**Ordered picks**  `tests/memori_test.py::test_append_suffix`, `tests/memori_test.py::test_create_output_path`, `tests/memori_test.py::test_create_symlink_to_folder`, `tests/memori_test.py::test_create_symlink_to_path`, `tests/memori_test.py::test_create_symlinks_to_input_files`, `tests/memori_test.py::test_get_path_and_prefix`, `tests/memori_test.py::test_get_prefix`, `tests/memori_test.py::test_get_wrapped_callable`, `tests/memori_test.py::test_get_wrapped_callable.test_function_with_decorator`, `tests/memori_test.py::test_hashable`, `tests/memori_test.py::test_pipeline`, `tests/memori_test.py::test_redefine_result_key`, `tests/memori_test.py::test_repath`, `tests/memori_test.py::test_replace_suffix`, `tests/memori_test.py::test_use_abspaths`, `tests/memori_test.py::test_use_output_path_working_directory`, `tests/memori_test.py::test_working_directory`

**Draft extras**  `tests/memori_test.py::test_append_suffix`, `tests/memori_test.py::test_create_output_path`, `tests/memori_test.py::test_create_symlink_to_folder`, `tests/memori_test.py::test_create_symlink_to_path`, `tests/memori_test.py::test_create_symlinks_to_input_files`, `tests/memori_test.py::test_get_path_and_prefix`, `tests/memori_test.py::test_get_prefix`, `tests/memori_test.py::test_get_wrapped_callable`, `tests/memori_test.py::test_redefine_result_key`, `tests/memori_test.py::test_repath`, `tests/memori_test.py::test_replace_suffix`, `tests/memori_test.py::test_use_abspaths`, `tests/memori_test.py::test_use_output_path_working_directory`, `tests/memori_test.py::test_working_directory`

**Uncertain picks**  `tests/memori_test.py::test_get_wrapped_callable.test_function_with_decorator`, `tests/memori_test.py::test_hashable`

### meridian_356 · szikszail/yamltopy

**Ordered picks**  —

**Affected misses**  `tests/test_yamltopy.py::test_should_handle_custom_name`, `tests/test_yamltopy.py::test_should_handle_json`, `tests/test_yamltopy.py::test_should_handle_yaml`

**Miss diagnostics**  3 × No supported bilateral operation prefix

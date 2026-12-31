# Development comparison tables

Both the numerator and denominator of each classified rate exclude uncertain (?) and unclassified (U) tests. These tests still consume the budget. Undefined ratios display as —. Human adjudication is pending. The final two ranking arms are diagnostics. See [metric definitions](../compass-v1/ENGINEERING.md).

Meridian is a subset of history. The second Vantage draft measures label sensitivity on the same orders. No project is fresh in these tables.

## history

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 4117 | 1528 | 2121 | 0 | 0 | 468 | 0 | 41.87 | 100.00 | 59.03 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 1528 | 2121 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 2616 | 1207 | 996 | 321 | 1125 | 413 | 0 | 54.79 | 78.99 | 64.70 | 36.46 | 2286 | 0 |
| metaclass | 2638 | 1471 | 750 | 57 | 1371 | 417 | 0 | 66.23 | 96.27 | 78.47 | 35.92 | 1376 | 60 |
| isolated | 2634 | 1471 | 746 | 57 | 1375 | 417 | 0 | 66.35 | 96.27 | 78.56 | 36.02 | 1371 | 60 |
| obligations | 2631 | 1471 | 743 | 57 | 1378 | 417 | 0 | 66.44 | 96.27 | 78.62 | 36.09 | 1368 | 60 |
| guard | 2634 | 1471 | 746 | 57 | 1375 | 417 | 0 | 66.35 | 96.27 | 78.56 | 36.02 | 1371 | 60 |
| fixture | 2636 | 1473 | 746 | 55 | 1375 | 417 | 0 | 66.38 | 96.40 | 78.62 | 35.97 | 1371 | 62 |
| factory | 2636 | 1473 | 746 | 55 | 1375 | 417 | 0 | 66.38 | 96.40 | 78.62 | 35.97 | 1371 | 62 |
| entry | 2638 | 1475 | 746 | 53 | 1375 | 417 | 0 | 66.41 | 96.53 | 78.69 | 35.92 | 1371 | 64 |
| source | 2631 | 1471 | 743 | 57 | 1378 | 417 | 0 | 66.44 | 96.27 | 78.62 | 36.09 | 1368 | 60 |
| combined | 2635 | 1475 | 743 | 53 | 1378 | 417 | 0 | 66.50 | 96.53 | 78.75 | 36.00 | 1368 | 64 |
| priority | 2634 | 1471 | 746 | 57 | 1375 | 417 | 0 | 66.35 | 96.27 | 78.56 | 36.02 | 1371 | 60 |
| ranked | 2635 | 1475 | 743 | 53 | 1378 | 417 | 0 | 66.50 | 96.53 | 78.75 | 36.00 | 1368 | 64 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 64.03 | 154 | 72.17 | 196 | 69.38 | 153 | 63.79 | 191 |
| metaclass | 76.68 | 184 | 91.60 | 196 | 81.23 | 184 | 72.56 | 191 |
| isolated | 76.71 | 184 | 91.60 | 196 | 81.28 | 184 | 72.69 | 191 |
| source | 76.88 | 184 | 91.60 | 196 | 81.47 | 184 | 72.86 | 191 |
| combined | 76.88 | 184 | 91.94 | 196 | 81.74 | 184 | 72.86 | 191 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 176 | 354 | 509 | 864 | 1775 | 165 | 326 | 476 | 796 | 1528 |
| edited | 76 | 124 | 142 | 172 | 247 | 0 | 0 | 0 | 0 | 0 |
| shipped | 228 | 420 | 544 | 781 | 1451 | 195 | 354 | 468 | 676 | 1207 |
| metaclass | 265 | 521 | 695 | 990 | 1715 | 241 | 465 | 630 | 887 | 1471 |
| isolated | 265 | 521 | 695 | 992 | 1715 | 241 | 465 | 630 | 889 | 1471 |
| obligations | 265 | 522 | 695 | 992 | 1715 | 241 | 465 | 630 | 889 | 1471 |
| guard | 265 | 521 | 695 | 992 | 1715 | 241 | 465 | 630 | 889 | 1471 |
| fixture | 265 | 522 | 697 | 994 | 1717 | 241 | 466 | 632 | 891 | 1473 |
| factory | 265 | 522 | 697 | 994 | 1717 | 241 | 466 | 632 | 891 | 1473 |
| entry | 265 | 522 | 698 | 996 | 1719 | 241 | 466 | 633 | 893 | 1475 |
| source | 265 | 522 | 695 | 992 | 1715 | 241 | 465 | 630 | 889 | 1471 |
| combined | 265 | 523 | 698 | 996 | 1719 | 241 | 466 | 633 | 893 | 1475 |
| priority | 272 | 536 | 720 | 1011 | 1715 | 250 | 487 | 663 | 924 | 1471 |
| ranked | 272 | 537 | 723 | 1015 | 1719 | 250 | 488 | 666 | 928 | 1475 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0605 to +0.1590 across 197 exclusions.
* Recall ranges from +0.0000 to +0.2766 across 197 exclusions.
* F1 ranges from +0.0632 to +0.2030 across 197 exclusions.

## panel

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 241 | 67 | 159 | 0 | 0 | 15 | 0 | 29.65 | 100.00 | 45.73 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 67 | 159 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 77 | 28 | 47 | 39 | 112 | 2 | 0 | 37.33 | 41.79 | 39.44 | 68.05 | 62 | 0 |
| metaclass | 110 | 65 | 43 | 2 | 116 | 2 | 0 | 60.19 | 97.01 | 74.29 | 54.36 | 51 | 2 |
| isolated | 105 | 65 | 38 | 2 | 121 | 2 | 0 | 63.11 | 97.01 | 76.47 | 56.43 | 46 | 2 |
| obligations | 102 | 65 | 35 | 2 | 124 | 2 | 0 | 65.00 | 97.01 | 77.84 | 57.68 | 43 | 2 |
| guard | 105 | 65 | 38 | 2 | 121 | 2 | 0 | 63.11 | 97.01 | 76.47 | 56.43 | 46 | 2 |
| fixture | 105 | 65 | 38 | 2 | 121 | 2 | 0 | 63.11 | 97.01 | 76.47 | 56.43 | 46 | 2 |
| factory | 105 | 65 | 38 | 2 | 121 | 2 | 0 | 63.11 | 97.01 | 76.47 | 56.43 | 46 | 2 |
| entry | 105 | 65 | 38 | 2 | 121 | 2 | 0 | 63.11 | 97.01 | 76.47 | 56.43 | 46 | 2 |
| source | 102 | 65 | 35 | 2 | 124 | 2 | 0 | 65.00 | 97.01 | 77.84 | 57.68 | 43 | 2 |
| combined | 102 | 65 | 35 | 2 | 124 | 2 | 0 | 65.00 | 97.01 | 77.84 | 57.68 | 43 | 2 |
| priority | 105 | 65 | 38 | 2 | 121 | 2 | 0 | 63.11 | 97.01 | 76.47 | 56.43 | 46 | 2 |
| ranked | 102 | 65 | 35 | 2 | 124 | 2 | 0 | 65.00 | 97.01 | 77.84 | 57.68 | 43 | 2 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 69.24 | 15 | 61.11 | 24 | 73.17 | 15 | 82.35 | 24 |
| metaclass | 81.59 | 23 | 95.83 | 24 | 84.92 | 23 | 83.46 | 24 |
| isolated | 81.97 | 23 | 95.83 | 24 | 85.38 | 23 | 84.95 | 24 |
| source | 83.27 | 23 | 95.83 | 24 | 86.83 | 23 | 86.34 | 24 |
| combined | 83.27 | 23 | 95.83 | 24 | 86.83 | 23 | 86.34 | 24 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 5 | 22 | 38 | 69 | 84 | 5 | 18 | 33 | 59 | 67 |
| edited | 7 | 13 | 15 | 17 | 17 | 0 | 0 | 0 | 0 | 0 |
| shipped | 17 | 32 | 38 | 41 | 45 | 12 | 21 | 24 | 25 | 28 |
| metaclass | 24 | 51 | 66 | 78 | 82 | 20 | 43 | 55 | 62 | 65 |
| isolated | 24 | 51 | 66 | 80 | 82 | 20 | 43 | 55 | 64 | 65 |
| obligations | 24 | 52 | 66 | 80 | 82 | 20 | 43 | 55 | 64 | 65 |
| guard | 24 | 51 | 66 | 80 | 82 | 20 | 43 | 55 | 64 | 65 |
| fixture | 24 | 51 | 66 | 80 | 82 | 20 | 43 | 55 | 64 | 65 |
| factory | 24 | 51 | 66 | 80 | 82 | 20 | 43 | 55 | 64 | 65 |
| entry | 24 | 51 | 66 | 80 | 82 | 20 | 43 | 55 | 64 | 65 |
| source | 24 | 52 | 66 | 80 | 82 | 20 | 43 | 55 | 64 | 65 |
| combined | 24 | 52 | 66 | 80 | 82 | 20 | 43 | 55 | 64 | 65 |
| priority | 24 | 53 | 68 | 80 | 82 | 21 | 44 | 57 | 64 | 65 |
| ranked | 24 | 53 | 68 | 80 | 82 | 21 | 44 | 57 | 64 | 65 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0000 to +2.5668 across 24 exclusions.
* Recall ranges from +0.0000 to +0.0000 across 24 exclusions.
* F1 ranges from +0.0000 to +1.6513 across 24 exclusions.

## vantage

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 250 | 96 | 154 | 0 | 0 | 0 | 0 | 38.40 | 100.00 | 55.49 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 96 | 154 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 144 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69 | 76.04 | 60.83 | 42.40 | 76 | 0 |
| metaclass | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |
| isolated | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |
| obligations | 156 | 89 | 67 | 7 | 87 | 0 | 0 | 57.05 | 92.71 | 70.63 | 37.60 | 64 | 1 |
| guard | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |
| fixture | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |
| factory | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |
| entry | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |
| source | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |
| combined | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |
| priority | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |
| ranked | 157 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69 | 92.71 | 70.36 | 37.20 | 65 | 1 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 54.17 | 23 | 80.16 | 24 | 58.57 | 23 | 54.55 | 24 |
| metaclass | 60.04 | 23 | 87.50 | 24 | 66.86 | 23 | 58.71 | 24 |
| isolated | 60.04 | 23 | 87.50 | 24 | 66.86 | 23 | 58.71 | 24 |
| source | 60.04 | 23 | 87.50 | 24 | 66.86 | 23 | 58.71 | 24 |
| combined | 60.04 | 23 | 87.50 | 24 | 66.86 | 23 | 58.71 | 24 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 9 | 22 | 43 | 91 | 120 | 9 | 20 | 39 | 80 | 96 |
| edited | 12 | 19 | 21 | 24 | 24 | 0 | 0 | 0 | 0 | 0 |
| shipped | 20 | 46 | 66 | 91 | 97 | 15 | 37 | 54 | 72 | 73 |
| metaclass | 21 | 46 | 70 | 101 | 113 | 16 | 38 | 59 | 83 | 89 |
| isolated | 21 | 46 | 70 | 101 | 113 | 16 | 38 | 59 | 83 | 89 |
| obligations | 21 | 46 | 70 | 101 | 113 | 16 | 38 | 59 | 83 | 89 |
| guard | 21 | 46 | 70 | 101 | 113 | 16 | 38 | 59 | 83 | 89 |
| fixture | 21 | 46 | 70 | 101 | 113 | 16 | 38 | 59 | 83 | 89 |
| factory | 21 | 46 | 70 | 101 | 113 | 16 | 38 | 59 | 83 | 89 |
| entry | 21 | 46 | 70 | 101 | 113 | 16 | 38 | 59 | 83 | 89 |
| source | 21 | 46 | 70 | 101 | 113 | 16 | 38 | 59 | 83 | 89 |
| combined | 21 | 46 | 70 | 101 | 113 | 16 | 38 | 59 | 83 | 89 |
| priority | 21 | 46 | 70 | 101 | 113 | 17 | 38 | 59 | 83 | 89 |
| ranked | 21 | 46 | 70 | 101 | 113 | 17 | 38 | 59 | 83 | 89 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0000 to +0.0000 across 24 exclusions.
* Recall ranges from +0.0000 to +0.0000 across 24 exclusions.
* F1 ranges from +0.0000 to +0.0000 across 24 exclusions.

## vantage-second

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 250 | 102 | 148 | 0 | 0 | 0 | 0 | 40.80 | 100.00 | 57.95 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 102 | 148 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 144 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86 | 77.45 | 64.23 | 42.40 | 76 | 0 |
| metaclass | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |
| isolated | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |
| obligations | 156 | 95 | 61 | 7 | 87 | 0 | 0 | 60.90 | 93.14 | 73.64 | 37.60 | 64 | 1 |
| guard | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |
| fixture | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |
| factory | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |
| entry | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |
| source | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |
| combined | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |
| priority | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |
| ranked | 157 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51 | 93.14 | 73.36 | 37.20 | 65 | 1 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 57.71 | 23 | 80.16 | 24 | 61.78 | 23 | 56.17 | 24 |
| metaclass | 63.58 | 23 | 87.50 | 24 | 70.07 | 23 | 60.34 | 24 |
| isolated | 63.58 | 23 | 87.50 | 24 | 70.07 | 23 | 60.34 | 24 |
| source | 63.58 | 23 | 87.50 | 24 | 70.07 | 23 | 60.34 | 24 |
| combined | 63.58 | 23 | 87.50 | 24 | 70.07 | 23 | 60.34 | 24 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 9 | 22 | 43 | 94 | 126 | 9 | 20 | 39 | 83 | 102 |
| edited | 12 | 19 | 21 | 24 | 24 | 0 | 0 | 0 | 0 | 0 |
| shipped | 21 | 50 | 70 | 97 | 103 | 16 | 41 | 58 | 78 | 79 |
| metaclass | 22 | 50 | 74 | 107 | 119 | 17 | 42 | 63 | 89 | 95 |
| isolated | 22 | 50 | 74 | 107 | 119 | 17 | 42 | 63 | 89 | 95 |
| obligations | 22 | 50 | 74 | 107 | 119 | 17 | 42 | 63 | 89 | 95 |
| guard | 22 | 50 | 74 | 107 | 119 | 17 | 42 | 63 | 89 | 95 |
| fixture | 22 | 50 | 74 | 107 | 119 | 17 | 42 | 63 | 89 | 95 |
| factory | 22 | 50 | 74 | 107 | 119 | 17 | 42 | 63 | 89 | 95 |
| entry | 22 | 50 | 74 | 107 | 119 | 17 | 42 | 63 | 89 | 95 |
| source | 22 | 50 | 74 | 107 | 119 | 17 | 42 | 63 | 89 | 95 |
| combined | 22 | 50 | 74 | 107 | 119 | 17 | 42 | 63 | 89 | 95 |
| priority | 22 | 50 | 74 | 107 | 119 | 18 | 42 | 63 | 89 | 95 |
| ranked | 22 | 50 | 74 | 107 | 119 | 18 | 42 | 63 | 89 | 95 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0000 to +0.0000 across 24 exclusions.
* Recall ranges from +0.0000 to +0.0000 across 24 exclusions.
* F1 ranges from +0.0000 to +0.0000 across 24 exclusions.

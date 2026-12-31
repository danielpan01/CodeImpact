# Prospective comparison tables

Both the numerator and denominator of each classified rate exclude uncertain (?) and unclassified (U) tests. These tests still consume the budget. Undefined ratios display as —. Human adjudication is pending. The final two ranking arms are diagnostics. See [metric definitions](../compass-v1/ENGINEERING.md).

## both · first draft

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 96 | 49 | 47 | 0 | 0 | 0 | 0 | 51.04 | 100.00 | 67.59 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 49 | 47 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 24 | 0 |
| metaclass | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| isolated | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| obligations | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| guard | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| fixture | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| factory | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| entry | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| source | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| combined | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| priority | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| ranked | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |
| metaclass | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |
| isolated | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |
| source | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |
| combined | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 7 | 20 | 32 | 49 | 60 | 7 | 20 | 30 | 42 | 49 |
| edited | 6 | 11 | 11 | 11 | 11 | 0 | 0 | 0 | 0 | 0 |
| shipped | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| metaclass | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| isolated | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| obligations | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| guard | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| fixture | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| factory | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| entry | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| source | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| combined | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| priority | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| ranked | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0000 to +0.0000 across 12 exclusions.
* Recall ranges from +0.0000 to +0.0000 across 12 exclusions.
* F1 ranges from +0.0000 to +0.0000 across 12 exclusions.

## both · second draft

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 96 | 49 | 47 | 0 | 0 | 0 | 0 | 51.04 | 100.00 | 67.59 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 49 | 47 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 24 | 0 |
| metaclass | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| isolated | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| obligations | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| guard | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| fixture | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| factory | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| entry | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| source | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| combined | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| priority | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |
| ranked | 54 | 36 | 18 | 13 | 29 | 0 | 0 | 66.67 | 73.47 | 69.90 | 43.75 | 13 | 0 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |
| metaclass | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |
| isolated | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |
| source | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |
| combined | 84.35 | 11 | 86.67 | 12 | 84.04 | 11 | 67.36 | 12 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 7 | 20 | 32 | 49 | 60 | 7 | 20 | 30 | 42 | 49 |
| edited | 6 | 11 | 11 | 11 | 11 | 0 | 0 | 0 | 0 | 0 |
| shipped | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| metaclass | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| isolated | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| obligations | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| guard | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| fixture | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| factory | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| entry | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| source | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| combined | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| priority | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |
| ranked | 12 | 27 | 32 | 43 | 47 | 9 | 21 | 26 | 33 | 36 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0000 to +0.0000 across 12 exclusions.
* Recall ranges from +0.0000 to +0.0000 across 12 exclusions.
* F1 ranges from +0.0000 to +0.0000 across 12 exclusions.

## compass-general · first draft

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 37 | 16 | 21 | 0 | 0 | 0 | 0 | 43.24 | 100.00 | 60.38 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 16 | 21 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 18 | 0 |
| metaclass | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| isolated | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| obligations | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| guard | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| fixture | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| factory | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| entry | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| source | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| combined | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| priority | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| ranked | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |
| metaclass | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |
| isolated | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |
| source | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |
| combined | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 4 | 8 | 11 | 17 | 18 | 4 | 8 | 11 | 15 | 16 |
| edited | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| shipped | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| metaclass | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| isolated | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| obligations | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| guard | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| fixture | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| factory | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| entry | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| source | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| combined | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| priority | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| ranked | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0000 to +0.0000 across 6 exclusions.
* Recall ranges from +0.0000 to +0.0000 across 6 exclusions.
* F1 ranges from +0.0000 to +0.0000 across 6 exclusions.

## compass-general · second draft

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 37 | 16 | 21 | 0 | 0 | 0 | 0 | 43.24 | 100.00 | 60.38 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 16 | 21 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 18 | 0 |
| metaclass | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| isolated | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| obligations | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| guard | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| fixture | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| factory | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| entry | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| source | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| combined | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| priority | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |
| ranked | 29 | 16 | 13 | 0 | 8 | 0 | 0 | 55.17 | 100.00 | 71.11 | 21.62 | 13 | 0 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |
| metaclass | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |
| isolated | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |
| source | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |
| combined | 81.02 | 6 | 100.00 | 6 | 83.81 | 6 | 68.06 | 6 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 4 | 8 | 11 | 17 | 18 | 4 | 8 | 11 | 15 | 16 |
| edited | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| shipped | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| metaclass | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| isolated | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| obligations | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| guard | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| fixture | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| factory | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| entry | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| source | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| combined | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| priority | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |
| ranked | 6 | 12 | 14 | 18 | 18 | 5 | 11 | 14 | 16 | 16 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0000 to +0.0000 across 6 exclusions.
* Recall ranges from +0.0000 to +0.0000 across 6 exclusions.
* F1 ranges from +0.0000 to +0.0000 across 6 exclusions.

## compass-enriched · first draft

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 59 | 33 | 26 | 0 | 0 | 0 | 0 | 55.93 | 100.00 | 71.74 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 33 | 26 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 6 | 0 |
| metaclass | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| isolated | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| obligations | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| guard | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| fixture | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| factory | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| entry | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| source | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| combined | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| priority | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| ranked | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |
| metaclass | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |
| isolated | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |
| source | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |
| combined | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 3 | 12 | 21 | 32 | 42 | 3 | 12 | 19 | 27 | 33 |
| edited | 4 | 9 | 9 | 9 | 9 | 0 | 0 | 0 | 0 | 0 |
| shipped | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| metaclass | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| isolated | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| obligations | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| guard | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| fixture | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| factory | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| entry | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| source | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| combined | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| priority | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| ranked | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0000 to +0.0000 across 6 exclusions.
* Recall ranges from +0.0000 to +0.0000 across 6 exclusions.
* F1 ranges from +0.0000 to +0.0000 across 6 exclusions.

## compass-enriched · second draft

### Unchanged definitions, uncapped

| Order | Picks | TP | FP | FN | TN | ? | U | P % | R % | F1 % | Reduction % | Fallback | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 59 | 33 | 26 | 0 | 0 | 0 | 0 | 55.93 | 100.00 | 71.74 | 0.00 | 0 | 0 |
| edited | 0 | 0 | 0 | 33 | 26 | 0 | 0 | — | 0.00 | — | 100.00 | 0 | 0 |
| shipped | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 6 | 0 |
| metaclass | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| isolated | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| obligations | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| guard | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| fixture | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| factory | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| entry | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| source | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| combined | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| priority | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |
| ranked | 25 | 20 | 5 | 13 | 21 | 0 | 0 | 80.00 | 60.61 | 68.97 | 57.63 | 0 | 0 |

### Project means, uncapped

A denominator counts projects with a defined rate.

| Order | Precision % | n | Recall % | n | F1 % | n | Specificity % | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shipped | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |
| metaclass | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |
| isolated | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |
| source | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |
| combined | 88.35 | 5 | 73.33 | 6 | 84.31 | 5 | 66.67 | 6 |

### Affected picks at each per-change budget

Whole and unchanged counts include one slot per selected unknown. The numbers shown count affected picks only.

| Order | Whole 1 | 3 | 5 | 10 | All | Unchanged 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| all | 3 | 12 | 21 | 32 | 42 | 3 | 12 | 19 | 27 | 33 |
| edited | 4 | 9 | 9 | 9 | 9 | 0 | 0 | 0 | 0 | 0 |
| shipped | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| metaclass | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| isolated | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| obligations | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| guard | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| fixture | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| factory | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| entry | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| source | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| combined | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| priority | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |
| ranked | 6 | 15 | 18 | 25 | 29 | 4 | 10 | 12 | 17 | 20 |

### Project sensitivity

Unchanged, uncapped. Drop one project cluster at a time and subtract the milestone 100 rate from the combined rate. Ranges are in percentage points.

* Precision ranges from +0.0000 to +0.0000 across 6 exclusions.
* Recall ranges from +0.0000 to +0.0000 across 6 exclusions.
* F1 ranges from +0.0000 to +0.0000 across 6 exclusions.

## Project detail · first draft

Unchanged definitions. Each entry gives TP / FP / FN.

| Repository | Shipped | 98 | 100 | Combined |
| --- | --- | --- | --- | --- |
| EliFinkelshteyn/alphabet-detector | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 |
| Pylons/pyramid_retry | 0 / 0 / 10 | 0 / 0 / 10 | 0 / 0 / 10 | 0 / 0 / 10 |
| hlop3z/sqlow | 4 / 3 / 0 | 4 / 3 / 0 | 4 / 3 / 0 | 4 / 3 / 0 |
| jpadilla/django-jwt-auth | 2 / 0 / 3 | 2 / 0 / 3 | 2 / 0 / 3 | 2 / 0 / 3 |
| lucidrains/ema-pytorch | 1 / 11 / 0 | 1 / 11 / 0 | 1 / 11 / 0 | 1 / 11 / 0 |
| milin/giticket | 7 / 2 / 0 | 7 / 2 / 0 | 7 / 2 / 0 | 7 / 2 / 0 |
| mingrammer/sorting | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 |
| mscroggs/Logic-Bot | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 |
| python-lsp/python-lsp-ruff | 11 / 2 / 0 | 11 / 2 / 0 | 11 / 2 / 0 | 11 / 2 / 0 |
| rikeda71/TorchCRF | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 |
| slaypni/fastdtw | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 |
| yashrathi-git/vimeo-dl | 3 / 0 / 0 | 3 / 0 / 0 | 3 / 0 / 0 | 3 / 0 / 0 |

## Project detail · second draft

Unchanged definitions. Each entry gives TP / FP / FN.

| Repository | Shipped | 98 | 100 | Combined |
| --- | --- | --- | --- | --- |
| EliFinkelshteyn/alphabet-detector | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 |
| Pylons/pyramid_retry | 0 / 0 / 10 | 0 / 0 / 10 | 0 / 0 / 10 | 0 / 0 / 10 |
| hlop3z/sqlow | 4 / 3 / 0 | 4 / 3 / 0 | 4 / 3 / 0 | 4 / 3 / 0 |
| jpadilla/django-jwt-auth | 2 / 0 / 3 | 2 / 0 / 3 | 2 / 0 / 3 | 2 / 0 / 3 |
| lucidrains/ema-pytorch | 1 / 11 / 0 | 1 / 11 / 0 | 1 / 11 / 0 | 1 / 11 / 0 |
| milin/giticket | 7 / 2 / 0 | 7 / 2 / 0 | 7 / 2 / 0 | 7 / 2 / 0 |
| mingrammer/sorting | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 |
| mscroggs/Logic-Bot | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 |
| python-lsp/python-lsp-ruff | 11 / 2 / 0 | 11 / 2 / 0 | 11 / 2 / 0 | 11 / 2 / 0 |
| rikeda71/TorchCRF | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 |
| slaypni/fastdtw | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 | 2 / 0 / 0 |
| yashrathi-git/vimeo-dl | 3 / 0 / 0 | 3 / 0 / 0 | 3 / 0 / 0 | 3 / 0 / 0 |

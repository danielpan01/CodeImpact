# Measured results

Read [the decision policy](RELEASE.md) first. Counts use unchanged tests at the uncapped budget unless noted. The [full tables](BUDGETS.md), [bilateral locations and exact misses](CHANGES.md) and [prospective project breakdown](FRESH.md) let reviewers follow each movement. All affected and unaffected assessments are draft source judgments. Unclassified and uncertain selections consume budget but stay outside precision and recall.

**Keep Atlas offline.** There was no prospective gain against any
reference. The primary saved nine reviews on one development project.
The conditional arm preserved that reduction and added 40 affected
definitions under explicit assumptions. No new evidence upgrades were
recorded on retained selections. The [colliding package name](REVIEW.md)
is an independent safety blocker. See [the evidence mix](ABLATIONS.md),
[transfer limits](TRANSFER.md), [ranking losses](RANKING.md) and
[first resource trial](PERFORMANCE.md).

## development · 460 changes

| Engine | Budget | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Uncertain | Unclassified | Selected | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `shipped` | all | 982 | 819 | 170 | 772 | 54.53% | 85.24% | 66.51% | 63.94% | 396 | 0 | 2197 | 30.65% |
| `receivers` | all | 1044 | 757 | 108 | 834 | 57.97% | 90.62% | 70.71% | 68.47% | 396 | 0 | 2197 | 30.65% |
| `semantic` | all | 1046 | 646 | 106 | 945 | 61.82% | 90.80% | 73.56% | 72.58% | 396 | 0 | 2088 | 34.09% |
| `lifecycle` | all | 1095 | 627 | 57 | 964 | 63.59% | 95.05% | 76.20% | 75.06% | 396 | 0 | 2118 | 33.14% |
| `safe_runner` | all | 1098 | 627 | 54 | 964 | 63.65% | 95.31% | 76.33% | 75.17% | 396 | 0 | 2121 | 33.05% |
| `positive` | all | 1098 | 627 | 54 | 964 | 63.65% | 95.31% | 76.33% | 75.17% | 396 | 0 | 2121 | 33.05% |
| `exclusion` | all | 1098 | 618 | 54 | 973 | 63.99% | 95.31% | 76.57% | 75.50% | 396 | 0 | 2112 | 33.33% |
| `ranking` | all | 1098 | 618 | 54 | 973 | 63.99% | 95.31% | 76.57% | 75.50% | 396 | 0 | 2112 | 33.33% |
| `combined` | all | 1098 | 618 | 54 | 973 | 63.99% | 95.31% | 76.57% | 75.50% | 396 | 0 | 2112 | 33.33% |
| `conditional` | all | 1138 | 618 | 14 | 973 | 64.81% | 98.78% | 78.27% | 76.96% | 396 | 0 | 2152 | 32.07% |

### Ranking and affected coverage

| Engine | Budget | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Uncertain | Unclassified | Selected | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `safe_runner` | 1 | 166 | 48 | 986 | 1543 | 77.57% | 14.41% | 24.30% | 62.30% | 215 | 0 | 429 | 86.46% |
| `safe_runner` | 3 | 283 | 111 | 869 | 1480 | 71.83% | 24.57% | 36.61% | 64.27% | 351 | 0 | 745 | 76.48% |
| `safe_runner` | 5 | 373 | 160 | 779 | 1431 | 69.98% | 32.38% | 44.27% | 65.77% | 360 | 0 | 893 | 71.81% |
| `safe_runner` | 10 | 542 | 249 | 610 | 1342 | 68.52% | 47.05% | 55.79% | 68.68% | 371 | 0 | 1162 | 63.32% |
| `safe_runner` | all | 1098 | 627 | 54 | 964 | 63.65% | 95.31% | 76.33% | 75.17% | 396 | 0 | 2121 | 33.05% |
| `combined` | 1 | 166 | 48 | 986 | 1543 | 77.57% | 14.41% | 24.30% | 62.30% | 215 | 0 | 429 | 86.46% |
| `combined` | 3 | 283 | 111 | 869 | 1480 | 71.83% | 24.57% | 36.61% | 64.27% | 351 | 0 | 745 | 76.48% |
| `combined` | 5 | 373 | 160 | 779 | 1431 | 69.98% | 32.38% | 44.27% | 65.77% | 360 | 0 | 893 | 71.81% |
| `combined` | 10 | 543 | 248 | 609 | 1343 | 68.65% | 47.14% | 55.89% | 68.76% | 371 | 0 | 1162 | 63.32% |
| `combined` | all | 1098 | 618 | 54 | 973 | 63.99% | 95.31% | 76.57% | 75.50% | 396 | 0 | 2112 | 33.33% |
| `ranking` | 1 | 166 | 48 | 986 | 1543 | 77.57% | 14.41% | 24.30% | 62.30% | 215 | 0 | 429 | 86.46% |
| `ranking` | 3 | 284 | 110 | 868 | 1481 | 72.08% | 24.65% | 36.74% | 64.35% | 351 | 0 | 745 | 76.48% |
| `ranking` | 5 | 375 | 158 | 777 | 1433 | 70.36% | 32.55% | 44.51% | 65.91% | 360 | 0 | 893 | 71.81% |
| `ranking` | 10 | 542 | 249 | 610 | 1342 | 68.52% | 47.05% | 55.79% | 68.68% | 371 | 0 | 1162 | 63.32% |
| `ranking` | all | 1098 | 618 | 54 | 973 | 63.99% | 95.31% | 76.57% | 75.50% | 396 | 0 | 2112 | 33.33% |
| `conditional` | 1 | 169 | 48 | 983 | 1543 | 77.88% | 14.67% | 24.69% | 62.41% | 215 | 0 | 432 | 86.36% |
| `conditional` | 3 | 292 | 111 | 860 | 1480 | 72.46% | 25.35% | 37.56% | 64.60% | 351 | 0 | 754 | 76.20% |
| `conditional` | 5 | 388 | 160 | 764 | 1431 | 70.80% | 33.68% | 45.65% | 66.31% | 360 | 0 | 908 | 71.34% |
| `conditional` | 10 | 569 | 248 | 583 | 1343 | 69.65% | 49.39% | 57.80% | 69.70% | 371 | 0 | 1188 | 62.50% |
| `conditional` | all | 1138 | 618 | 14 | 973 | 64.81% | 98.78% | 78.27% | 76.96% | 396 | 0 | 2152 | 32.07% |

## fresh · 23 changes

| Engine | Budget | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Uncertain | Unclassified | Selected | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `shipped` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `receivers` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `semantic` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `lifecycle` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `safe_runner` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `positive` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `exclusion` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `ranking` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `combined` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `conditional` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |

### Ranking and affected coverage

| Engine | Budget | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Uncertain | Unclassified | Selected | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `safe_runner` | 1 | 6 | 7 | 68 | 99 | 46.15% | 8.11% | 13.79% | 58.33% | 2 | 0 | 15 | 91.89% |
| `safe_runner` | 3 | 20 | 18 | 54 | 88 | 52.63% | 27.03% | 35.71% | 60.00% | 3 | 0 | 41 | 77.84% |
| `safe_runner` | 5 | 30 | 27 | 44 | 79 | 52.63% | 40.54% | 45.80% | 60.56% | 5 | 0 | 62 | 66.49% |
| `safe_runner` | 10 | 42 | 45 | 32 | 61 | 48.28% | 56.76% | 52.17% | 57.22% | 5 | 0 | 92 | 50.27% |
| `safe_runner` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `combined` | 1 | 6 | 7 | 68 | 99 | 46.15% | 8.11% | 13.79% | 58.33% | 2 | 0 | 15 | 91.89% |
| `combined` | 3 | 20 | 18 | 54 | 88 | 52.63% | 27.03% | 35.71% | 60.00% | 3 | 0 | 41 | 77.84% |
| `combined` | 5 | 30 | 27 | 44 | 79 | 52.63% | 40.54% | 45.80% | 60.56% | 5 | 0 | 62 | 66.49% |
| `combined` | 10 | 42 | 45 | 32 | 61 | 48.28% | 56.76% | 52.17% | 57.22% | 5 | 0 | 92 | 50.27% |
| `combined` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `ranking` | 1 | 6 | 7 | 68 | 99 | 46.15% | 8.11% | 13.79% | 58.33% | 2 | 0 | 15 | 91.89% |
| `ranking` | 3 | 20 | 18 | 54 | 88 | 52.63% | 27.03% | 35.71% | 60.00% | 3 | 0 | 41 | 77.84% |
| `ranking` | 5 | 30 | 27 | 44 | 79 | 52.63% | 40.54% | 45.80% | 60.56% | 5 | 0 | 62 | 66.49% |
| `ranking` | 10 | 42 | 45 | 32 | 61 | 48.28% | 56.76% | 52.17% | 57.22% | 5 | 0 | 92 | 50.27% |
| `ranking` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |
| `conditional` | 1 | 6 | 7 | 68 | 99 | 46.15% | 8.11% | 13.79% | 58.33% | 2 | 0 | 15 | 91.89% |
| `conditional` | 3 | 20 | 18 | 54 | 88 | 52.63% | 27.03% | 35.71% | 60.00% | 3 | 0 | 41 | 77.84% |
| `conditional` | 5 | 30 | 27 | 44 | 79 | 52.63% | 40.54% | 45.80% | 60.56% | 5 | 0 | 62 | 66.49% |
| `conditional` | 10 | 42 | 45 | 32 | 61 | 48.28% | 56.76% | 52.17% | 57.22% | 5 | 0 | 92 | 50.27% |
| `conditional` | all | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 5 | 0 | 95 | 48.65% |

## atlas-general · 11 changes

| Engine | Budget | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Uncertain | Unclassified | Selected | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `shipped` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |
| `receivers` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |
| `semantic` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |
| `lifecycle` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |
| `safe_runner` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |
| `positive` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |
| `exclusion` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |
| `ranking` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |
| `combined` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |
| `conditional` | all | 29 | 25 | 7 | 29 | 53.70% | 80.56% | 64.44% | 64.44% | 2 | 0 | 56 | 39.13% |

## atlas-enriched · 12 changes

| Engine | Budget | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Uncertain | Unclassified | Selected | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `shipped` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |
| `receivers` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |
| `semantic` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |
| `lifecycle` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |
| `safe_runner` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |
| `positive` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |
| `exclusion` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |
| `ranking` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |
| `combined` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |
| `conditional` | all | 14 | 22 | 24 | 30 | 38.89% | 36.84% | 37.84% | 48.89% | 3 | 0 | 39 | 58.06% |

## Concentration

Remove the nested pytest cluster, explicit plugin, both together, or largest observed mover. An unchanged panel has no largest mover. Remaining rows include the original authored and derived strata.

| Subset | Changes | Arm | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Uncertain | Unclassified | Selected | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development_without_largest_combined | 459 | safe_runner | 1097 | 606 | 54 | 964 | 64.42% | 95.31% | 76.87% | 75.74% | 396 | 0 | 2099 | 33.28% |
| development_without_largest_combined | 459 | combined | 1097 | 606 | 54 | 964 | 64.42% | 95.31% | 76.87% | 75.74% | 396 | 0 | 2099 | 33.28% |
| development_without_largest_combined | 459 | conditional | 1137 | 606 | 14 | 964 | 65.23% | 98.78% | 78.58% | 77.21% | 396 | 0 | 2139 | 32.01% |
| development_without_largest_conditional | 459 | safe_runner | 1098 | 627 | 37 | 956 | 63.65% | 96.74% | 76.78% | 75.57% | 396 | 0 | 2121 | 32.52% |
| development_without_largest_conditional | 459 | combined | 1098 | 618 | 37 | 965 | 63.99% | 96.74% | 77.03% | 75.90% | 396 | 0 | 2112 | 32.80% |
| development_without_largest_conditional | 459 | conditional | 1121 | 618 | 14 | 965 | 64.46% | 98.77% | 78.01% | 76.75% | 396 | 0 | 2135 | 32.07% |
| previous_454 | 454 | safe_runner | 1094 | 621 | 33 | 931 | 63.79% | 97.07% | 76.99% | 75.59% | 396 | 0 | 2111 | 31.97% |
| previous_454 | 454 | combined | 1094 | 612 | 33 | 940 | 64.13% | 97.07% | 77.23% | 75.92% | 396 | 0 | 2102 | 32.26% |
| previous_454 | 454 | conditional | 1114 | 612 | 13 | 940 | 64.54% | 98.85% | 78.09% | 76.67% | 396 | 0 | 2122 | 31.61% |
| previous_six | 6 | safe_runner | 4 | 6 | 21 | 33 | 40.00% | 16.00% | 22.86% | 57.81% | 0 | 0 | 10 | 84.62% |
| previous_six | 6 | combined | 4 | 6 | 21 | 33 | 40.00% | 16.00% | 22.86% | 57.81% | 0 | 0 | 10 | 84.62% |
| previous_six | 6 | conditional | 24 | 6 | 1 | 33 | 80.00% | 96.00% | 87.27% | 89.06% | 0 | 0 | 30 | 53.85% |
| without_explicit | 459 | safe_runner | 1098 | 627 | 40 | 963 | 63.65% | 96.49% | 76.70% | 75.55% | 396 | 0 | 2121 | 32.73% |
| without_explicit | 459 | combined | 1098 | 618 | 40 | 972 | 63.99% | 96.49% | 76.94% | 75.88% | 396 | 0 | 2112 | 33.02% |
| without_explicit | 459 | conditional | 1124 | 618 | 14 | 972 | 64.52% | 98.77% | 78.06% | 76.83% | 396 | 0 | 2138 | 32.19% |
| without_nested | 459 | safe_runner | 1058 | 627 | 54 | 961 | 62.79% | 95.14% | 75.65% | 74.78% | 396 | 0 | 2081 | 33.41% |
| without_nested | 459 | combined | 1058 | 618 | 54 | 970 | 63.13% | 95.14% | 75.90% | 75.11% | 396 | 0 | 2072 | 33.70% |
| without_nested | 459 | conditional | 1098 | 618 | 14 | 970 | 63.99% | 98.74% | 77.65% | 76.59% | 396 | 0 | 2112 | 32.42% |
| without_plugins | 458 | safe_runner | 1058 | 627 | 40 | 960 | 62.79% | 96.36% | 76.03% | 75.16% | 396 | 0 | 2081 | 33.09% |
| without_plugins | 458 | combined | 1058 | 618 | 40 | 969 | 63.13% | 96.36% | 76.28% | 75.49% | 396 | 0 | 2072 | 33.38% |
| without_plugins | 458 | conditional | 1084 | 618 | 14 | 969 | 63.69% | 98.72% | 77.43% | 76.46% | 396 | 0 | 2098 | 32.54% |

## Macro results and sensitivity

Macro means use repositories with defined ratios and exclude authored, derived and control strata. The main tables pool individual tests. Bounds place unknowns at metric-specific extremes without changing review status.

| Population | Arm | Macro P | Macro R | Macro F1 | Micro P range | Micro R range |
| --- | --- | --- | --- | --- | --- | --- |
| development | shipped | 61.98% (80) | 79.83% (92) | 68.04% (79) | 44.70% to 62.72% | 83.15% to 89.02% |
| development | safe_runner | 72.54% (86) | 91.42% (92) | 79.40% (85) | 51.77% to 70.44% | 92.97% to 96.51% |
| development | combined | 72.58% (86) | 91.42% (92) | 79.47% (85) | 51.99% to 70.74% | 92.97% to 96.51% |
| development | conditional | 73.51% (89) | 94.83% (92) | 80.25% (88) | 52.88% to 71.28% | 96.36% to 99.10% |
| fresh | shipped | 56.28% (15) | 65.22% (23) | 66.21% (15) | 45.26% to 50.53% | 58.11% to 60.76% |
| fresh | safe_runner | 56.28% (15) | 65.22% (23) | 66.21% (15) | 45.26% to 50.53% | 58.11% to 60.76% |
| fresh | combined | 56.28% (15) | 65.22% (23) | 66.21% (15) | 45.26% to 50.53% | 58.11% to 60.76% |
| fresh | conditional | 56.28% (15) | 65.22% (23) | 66.21% (15) | 45.26% to 50.53% | 58.11% to 60.76% |
| atlas-general | shipped | 60.47% (9) | 81.82% (11) | 71.03% (9) | 51.79% to 55.36% | 80.56% to 81.58% |
| atlas-general | safe_runner | 60.47% (9) | 81.82% (11) | 71.03% (9) | 51.79% to 55.36% | 80.56% to 81.58% |
| atlas-general | combined | 60.47% (9) | 81.82% (11) | 71.03% (9) | 51.79% to 55.36% | 80.56% to 81.58% |
| atlas-general | conditional | 60.47% (9) | 81.82% (11) | 71.03% (9) | 51.79% to 55.36% | 80.56% to 81.58% |
| atlas-enriched | shipped | 50.00% (6) | 50.00% (12) | 58.98% (6) | 35.90% to 43.59% | 36.84% to 41.46% |
| atlas-enriched | safe_runner | 50.00% (6) | 50.00% (12) | 58.98% (6) | 35.90% to 43.59% | 36.84% to 41.46% |
| atlas-enriched | combined | 50.00% (6) | 50.00% (12) | 58.98% (6) | 35.90% to 43.59% | 36.84% to 41.46% |
| atlas-enriched | conditional | 50.00% (6) | 50.00% (12) | 58.98% (6) | 35.90% to 43.59% | 36.84% to 41.46% |

## Fixed-budget regressions

| Arm | Case/pool/cutoff | Cases | Reference comparisons | Protected losses | Weaker | Restored | Strict fresh gains |
| --- | --- | --- | --- | --- | --- | --- | --- |
| combined | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| conditional | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| exclusion | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| positive | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ranking | 10 | 2 | 138 | 0 | 0 | 0 | 0 |

Multiple references can register the same loss. Use the case/pool/cutoff count for distinct review points. See the machine-readable pre-resource decisions in the report and the final audit in reports/atlas-release-v1.json.

## Final release review

The first [trial](PERFORMANCE.md) passed all three workload limits
against all 14 references. The observed comparison had zero protected
uncapped losses, weaker retained precise paths and restored vetoes.
There were no affected count drops outside the experimental ranking.
Every prospective comparison tied. Thus none of the arms meets the
strict common gain or multi-project requirement. The positive-only
arm also has no measurable development gain. Conditional routes require
explicit driver assumptions. No arm qualifies for integration.

The [separate authored counterexample](REVIEW.md) exposes an unsafe
withdrawal outside these measured inputs. It is a blocker in its own
right. The archived gate and the additional safety result remain
distinct. [Validation](../../docs/VALIDATION.md#final-verification-and-decision)
records both digests.

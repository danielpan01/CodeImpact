# Prism measurements

These are draft definition-level source judgments. They do not indicate runtime failures.
`N` is the eligible head pool. U and X mean uncertain and unclassified.
Plus indicates selected and minus omitted. Both occupy slots when selected.
Dashes indicate undefined rates. MRR follows the inherited reciprocal rank
convention. Reduction includes all eligible definitions. [The release policy](RELEASE.md)
fixes denominators and controls. The 25-project previous panel is part of
development. The two new strata make up the prospective sample.

## Uncapped comparisons

`source` uses Horizon source and permits no new scenario. `combined` starts
from Horizon combined and admits named scenarios. Neither erases conditions
attached to earlier evidence. See [the contracts](CONTRACTS.md).

### Unchanged

| Panel | Engine | N | Picks | TP | FP | FN | TN | U+ | U− | X+ | X− | Precision | Recall | F1 | Accuracy | Reduction | Empty | MRR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development | shipped | 3635 | 2427 | 1112 | 911 | 233 | 934 | 404 | 41 | 0 | 0 | 54.97% | 82.68% | 66.03% | 64.14% | 33.23% | 41 | 0.763 |
| development | receivers | 3635 | 2427 | 1174 | 849 | 171 | 996 | 404 | 41 | 0 | 0 | 58.03% | 87.29% | 69.71% | 68.03% | 33.23% | 44 | 0.810 |
| development | atlas | 3635 | 2342 | 1228 | 710 | 117 | 1135 | 404 | 41 | 0 | 0 | 63.36% | 91.30% | 74.81% | 74.08% | 35.57% | 43 | 0.824 |
| development | atlas_conditional | 3635 | 2382 | 1268 | 710 | 77 | 1135 | 404 | 41 | 0 | 0 | 64.11% | 94.28% | 76.32% | 75.33% | 34.47% | 40 | 0.837 |
| development | horizon_source | 3635 | 2333 | 1235 | 694 | 110 | 1151 | 404 | 41 | 0 | 0 | 64.02% | 91.82% | 75.44% | 74.80% | 35.82% | 43 | 0.835 |
| development | horizon | 3635 | 2394 | 1296 | 694 | 49 | 1151 | 404 | 41 | 0 | 0 | 65.13% | 96.36% | 77.72% | 76.71% | 34.14% | 36 | 0.864 |
| development | source | 3635 | 2327 | 1235 | 688 | 110 | 1157 | 404 | 41 | 0 | 0 | 64.22% | 91.82% | 75.58% | 74.98% | 35.98% | 43 | 0.838 |
| development | combined | 3635 | 2407 | 1315 | 688 | 30 | 1157 | 404 | 41 | 0 | 0 | 65.65% | 97.77% | 78.55% | 77.49% | 33.78% | 32 | 0.884 |
| previous_panel | shipped | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| previous_panel | receivers | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| previous_panel | atlas | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| previous_panel | atlas_conditional | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| previous_panel | horizon_source | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| previous_panel | horizon | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| previous_panel | source | 282 | 129 | 87 | 39 | 32 | 109 | 3 | 12 | 0 | 0 | 69.05% | 73.11% | 71.02% | 73.41% | 54.26% | 4 | 0.683 |
| previous_panel | combined | 282 | 148 | 106 | 39 | 13 | 109 | 3 | 12 | 0 | 0 | 73.10% | 89.08% | 80.30% | 80.52% | 47.52% | 0 | 0.843 |
| without_concentrated | shipped | 3472 | 2383 | 1090 | 889 | 139 | 909 | 404 | 41 | 0 | 0 | 55.08% | 88.69% | 67.96% | 66.04% | 31.37% | 35 | 0.784 |
| without_concentrated | receivers | 3472 | 2383 | 1152 | 827 | 77 | 971 | 404 | 41 | 0 | 0 | 58.21% | 93.73% | 71.82% | 70.14% | 31.37% | 38 | 0.833 |
| without_concentrated | atlas | 3472 | 2269 | 1168 | 697 | 61 | 1101 | 404 | 41 | 0 | 0 | 62.63% | 95.04% | 75.50% | 74.96% | 34.65% | 37 | 0.847 |
| without_concentrated | atlas_conditional | 3472 | 2269 | 1168 | 697 | 61 | 1101 | 404 | 41 | 0 | 0 | 62.63% | 95.04% | 75.50% | 74.96% | 34.65% | 37 | 0.847 |
| without_concentrated | horizon_source | 3472 | 2260 | 1175 | 681 | 54 | 1117 | 404 | 41 | 0 | 0 | 63.31% | 95.61% | 76.18% | 75.72% | 34.91% | 37 | 0.858 |
| without_concentrated | horizon | 3472 | 2265 | 1180 | 681 | 49 | 1117 | 404 | 41 | 0 | 0 | 63.41% | 96.01% | 76.38% | 75.88% | 34.76% | 36 | 0.862 |
| without_concentrated | source | 3472 | 2254 | 1175 | 675 | 54 | 1123 | 404 | 41 | 0 | 0 | 63.51% | 95.61% | 76.32% | 75.92% | 35.08% | 37 | 0.862 |
| without_concentrated | combined | 3472 | 2278 | 1199 | 675 | 30 | 1123 | 404 | 41 | 0 | 0 | 63.98% | 97.56% | 77.28% | 76.71% | 34.39% | 32 | 0.883 |
| prism-general | shipped | 128 | 58 | 41 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 71.93% | 61.19% | 66.13% | 66.67% | 54.69% | 7 | 0.429 |
| prism-general | receivers | 128 | 58 | 41 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 71.93% | 61.19% | 66.13% | 66.67% | 54.69% | 7 | 0.429 |
| prism-general | atlas | 128 | 58 | 41 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 71.93% | 61.19% | 66.13% | 66.67% | 54.69% | 7 | 0.429 |
| prism-general | atlas_conditional | 128 | 58 | 41 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 71.93% | 61.19% | 66.13% | 66.67% | 54.69% | 7 | 0.429 |
| prism-general | horizon_source | 128 | 58 | 41 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 71.93% | 61.19% | 66.13% | 66.67% | 54.69% | 7 | 0.429 |
| prism-general | horizon | 128 | 58 | 41 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 71.93% | 61.19% | 66.13% | 66.67% | 54.69% | 7 | 0.429 |
| prism-general | source | 128 | 58 | 41 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 71.93% | 61.19% | 66.13% | 66.67% | 54.69% | 7 | 0.429 |
| prism-general | combined | 128 | 58 | 41 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 71.93% | 61.19% | 66.13% | 66.67% | 54.69% | 7 | 0.429 |
| prism-enriched | shipped | 113 | 54 | 26 | 22 | 23 | 36 | 6 | 0 | 0 | 0 | 54.17% | 53.06% | 53.61% | 57.94% | 52.21% | 2 | 0.621 |
| prism-enriched | receivers | 113 | 54 | 26 | 22 | 23 | 36 | 6 | 0 | 0 | 0 | 54.17% | 53.06% | 53.61% | 57.94% | 52.21% | 2 | 0.621 |
| prism-enriched | atlas | 113 | 54 | 26 | 22 | 23 | 36 | 6 | 0 | 0 | 0 | 54.17% | 53.06% | 53.61% | 57.94% | 52.21% | 2 | 0.621 |
| prism-enriched | atlas_conditional | 113 | 54 | 26 | 22 | 23 | 36 | 6 | 0 | 0 | 0 | 54.17% | 53.06% | 53.61% | 57.94% | 52.21% | 2 | 0.621 |
| prism-enriched | horizon_source | 113 | 54 | 26 | 22 | 23 | 36 | 6 | 0 | 0 | 0 | 54.17% | 53.06% | 53.61% | 57.94% | 52.21% | 2 | 0.621 |
| prism-enriched | horizon | 113 | 54 | 26 | 22 | 23 | 36 | 6 | 0 | 0 | 0 | 54.17% | 53.06% | 53.61% | 57.94% | 52.21% | 2 | 0.621 |
| prism-enriched | source | 113 | 54 | 26 | 22 | 23 | 36 | 6 | 0 | 0 | 0 | 54.17% | 53.06% | 53.61% | 57.94% | 52.21% | 2 | 0.621 |
| prism-enriched | combined | 113 | 54 | 26 | 22 | 23 | 36 | 6 | 0 | 0 | 0 | 54.17% | 53.06% | 53.61% | 57.94% | 52.21% | 2 | 0.621 |
| prospective | shipped | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| prospective | receivers | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| prospective | atlas | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| prospective | atlas_conditional | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| prospective | horizon_source | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| prospective | horizon | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| prospective | source | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| prospective | combined | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |

### Whole head

| Panel | Engine | N | Picks | TP | FP | FN | TN | U+ | U− | X+ | X− | Precision | Recall | F1 | Accuracy | Reduction | Empty | MRR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development | shipped | 3851 | 2641 | 1325 | 911 | 235 | 934 | 405 | 41 | 0 | 0 | 59.26% | 84.94% | 69.81% | 66.34% | 31.42% | 28 | 0.825 |
| development | receivers | 3851 | 2641 | 1387 | 849 | 173 | 996 | 405 | 41 | 0 | 0 | 62.03% | 88.91% | 73.08% | 69.99% | 31.42% | 32 | 0.866 |
| development | atlas | 3851 | 2556 | 1441 | 710 | 119 | 1135 | 405 | 41 | 0 | 0 | 66.99% | 92.37% | 77.66% | 75.65% | 33.63% | 31 | 0.874 |
| development | atlas_conditional | 3851 | 2596 | 1481 | 710 | 79 | 1135 | 405 | 41 | 0 | 0 | 67.59% | 94.94% | 78.97% | 76.83% | 32.59% | 28 | 0.886 |
| development | horizon_source | 3851 | 2547 | 1448 | 694 | 112 | 1151 | 405 | 41 | 0 | 0 | 67.60% | 92.82% | 78.23% | 76.33% | 33.86% | 31 | 0.884 |
| development | horizon | 3851 | 2608 | 1509 | 694 | 51 | 1151 | 405 | 41 | 0 | 0 | 68.50% | 96.73% | 80.20% | 78.12% | 32.28% | 24 | 0.912 |
| development | source | 3851 | 2541 | 1448 | 688 | 112 | 1157 | 405 | 41 | 0 | 0 | 67.79% | 92.82% | 78.35% | 76.51% | 34.02% | 31 | 0.884 |
| development | combined | 3851 | 2621 | 1528 | 688 | 32 | 1157 | 405 | 41 | 0 | 0 | 68.95% | 97.95% | 80.93% | 78.85% | 31.94% | 21 | 0.924 |
| previous_panel | shipped | 294 | 147 | 99 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 68.75% | 75.57% | 72.00% | 72.40% | 50.00% | 3 | 0.763 |
| previous_panel | receivers | 294 | 147 | 99 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 68.75% | 75.57% | 72.00% | 72.40% | 50.00% | 3 | 0.763 |
| previous_panel | atlas | 294 | 147 | 99 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 68.75% | 75.57% | 72.00% | 72.40% | 50.00% | 3 | 0.763 |
| previous_panel | atlas_conditional | 294 | 147 | 99 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 68.75% | 75.57% | 72.00% | 72.40% | 50.00% | 3 | 0.763 |
| previous_panel | horizon_source | 294 | 147 | 99 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 68.75% | 75.57% | 72.00% | 72.40% | 50.00% | 3 | 0.763 |
| previous_panel | horizon | 294 | 147 | 99 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 68.75% | 75.57% | 72.00% | 72.40% | 50.00% | 3 | 0.763 |
| previous_panel | source | 294 | 141 | 99 | 39 | 32 | 109 | 3 | 12 | 0 | 0 | 71.74% | 75.57% | 73.61% | 74.55% | 52.04% | 3 | 0.763 |
| previous_panel | combined | 294 | 160 | 118 | 39 | 13 | 109 | 3 | 12 | 0 | 0 | 75.16% | 90.08% | 81.94% | 81.36% | 45.58% | 0 | 0.883 |
| without_concentrated | shipped | 3687 | 2596 | 1302 | 889 | 141 | 909 | 405 | 41 | 0 | 0 | 59.42% | 90.23% | 71.66% | 68.22% | 29.59% | 22 | 0.847 |
| without_concentrated | receivers | 3687 | 2596 | 1364 | 827 | 79 | 971 | 405 | 41 | 0 | 0 | 62.25% | 94.53% | 75.07% | 72.05% | 29.59% | 26 | 0.890 |
| without_concentrated | atlas | 3687 | 2482 | 1380 | 697 | 63 | 1101 | 405 | 41 | 0 | 0 | 66.44% | 95.63% | 78.41% | 76.55% | 32.68% | 25 | 0.898 |
| without_concentrated | atlas_conditional | 3687 | 2482 | 1380 | 697 | 63 | 1101 | 405 | 41 | 0 | 0 | 66.44% | 95.63% | 78.41% | 76.55% | 32.68% | 25 | 0.898 |
| without_concentrated | horizon_source | 3687 | 2473 | 1387 | 681 | 56 | 1117 | 405 | 41 | 0 | 0 | 67.07% | 96.12% | 79.01% | 77.26% | 32.93% | 25 | 0.908 |
| without_concentrated | horizon | 3687 | 2478 | 1392 | 681 | 51 | 1117 | 405 | 41 | 0 | 0 | 67.15% | 96.47% | 79.18% | 77.41% | 32.79% | 24 | 0.912 |
| without_concentrated | source | 3687 | 2467 | 1387 | 675 | 56 | 1123 | 405 | 41 | 0 | 0 | 67.26% | 96.12% | 79.14% | 77.45% | 33.09% | 25 | 0.908 |
| without_concentrated | combined | 3687 | 2491 | 1411 | 675 | 32 | 1123 | 405 | 41 | 0 | 0 | 67.64% | 97.78% | 79.97% | 78.19% | 32.44% | 21 | 0.925 |
| prism-general | shipped | 137 | 67 | 50 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 75.76% | 65.79% | 70.42% | 68.89% | 51.09% | 5 | 0.607 |
| prism-general | receivers | 137 | 67 | 50 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 75.76% | 65.79% | 70.42% | 68.89% | 51.09% | 5 | 0.607 |
| prism-general | atlas | 137 | 67 | 50 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 75.76% | 65.79% | 70.42% | 68.89% | 51.09% | 5 | 0.607 |
| prism-general | atlas_conditional | 137 | 67 | 50 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 75.76% | 65.79% | 70.42% | 68.89% | 51.09% | 5 | 0.607 |
| prism-general | horizon_source | 137 | 67 | 50 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 75.76% | 65.79% | 70.42% | 68.89% | 51.09% | 5 | 0.607 |
| prism-general | horizon | 137 | 67 | 50 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 75.76% | 65.79% | 70.42% | 68.89% | 51.09% | 5 | 0.607 |
| prism-general | source | 137 | 67 | 50 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 75.76% | 65.79% | 70.42% | 68.89% | 51.09% | 5 | 0.607 |
| prism-general | combined | 137 | 67 | 50 | 16 | 26 | 43 | 1 | 1 | 0 | 0 | 75.76% | 65.79% | 70.42% | 68.89% | 51.09% | 5 | 0.607 |
| prism-enriched | shipped | 119 | 59 | 31 | 22 | 24 | 36 | 6 | 0 | 0 | 0 | 58.49% | 56.36% | 57.41% | 59.29% | 50.42% | 2 | 0.621 |
| prism-enriched | receivers | 119 | 59 | 31 | 22 | 24 | 36 | 6 | 0 | 0 | 0 | 58.49% | 56.36% | 57.41% | 59.29% | 50.42% | 2 | 0.621 |
| prism-enriched | atlas | 119 | 59 | 31 | 22 | 24 | 36 | 6 | 0 | 0 | 0 | 58.49% | 56.36% | 57.41% | 59.29% | 50.42% | 2 | 0.621 |
| prism-enriched | atlas_conditional | 119 | 59 | 31 | 22 | 24 | 36 | 6 | 0 | 0 | 0 | 58.49% | 56.36% | 57.41% | 59.29% | 50.42% | 2 | 0.621 |
| prism-enriched | horizon_source | 119 | 59 | 31 | 22 | 24 | 36 | 6 | 0 | 0 | 0 | 58.49% | 56.36% | 57.41% | 59.29% | 50.42% | 2 | 0.621 |
| prism-enriched | horizon | 119 | 59 | 31 | 22 | 24 | 36 | 6 | 0 | 0 | 0 | 58.49% | 56.36% | 57.41% | 59.29% | 50.42% | 2 | 0.621 |
| prism-enriched | source | 119 | 59 | 31 | 22 | 24 | 36 | 6 | 0 | 0 | 0 | 58.49% | 56.36% | 57.41% | 59.29% | 50.42% | 2 | 0.621 |
| prism-enriched | combined | 119 | 59 | 31 | 22 | 24 | 36 | 6 | 0 | 0 | 0 | 58.49% | 56.36% | 57.41% | 59.29% | 50.42% | 2 | 0.621 |
| prospective | shipped | 256 | 126 | 81 | 38 | 50 | 79 | 7 | 1 | 0 | 0 | 68.07% | 61.83% | 64.80% | 64.52% | 50.78% | 7 | 0.614 |
| prospective | receivers | 256 | 126 | 81 | 38 | 50 | 79 | 7 | 1 | 0 | 0 | 68.07% | 61.83% | 64.80% | 64.52% | 50.78% | 7 | 0.614 |
| prospective | atlas | 256 | 126 | 81 | 38 | 50 | 79 | 7 | 1 | 0 | 0 | 68.07% | 61.83% | 64.80% | 64.52% | 50.78% | 7 | 0.614 |
| prospective | atlas_conditional | 256 | 126 | 81 | 38 | 50 | 79 | 7 | 1 | 0 | 0 | 68.07% | 61.83% | 64.80% | 64.52% | 50.78% | 7 | 0.614 |
| prospective | horizon_source | 256 | 126 | 81 | 38 | 50 | 79 | 7 | 1 | 0 | 0 | 68.07% | 61.83% | 64.80% | 64.52% | 50.78% | 7 | 0.614 |
| prospective | horizon | 256 | 126 | 81 | 38 | 50 | 79 | 7 | 1 | 0 | 0 | 68.07% | 61.83% | 64.80% | 64.52% | 50.78% | 7 | 0.614 |
| prospective | source | 256 | 126 | 81 | 38 | 50 | 79 | 7 | 1 | 0 | 0 | 68.07% | 61.83% | 64.80% | 64.52% | 50.78% | 7 | 0.614 |
| prospective | combined | 256 | 126 | 81 | 38 | 50 | 79 | 7 | 1 | 0 | 0 | 68.07% | 61.83% | 64.80% | 64.52% | 50.78% | 7 | 0.614 |


## Individual contributions

Unchanged uncapped. Every alternative and every historical order is retained.
Several alternatives are equivalent on this panel. The shared baseline and
mechanism interactions preclude summing arm totals.

### Previous panel

| Arm | N | Picks | TP | FP | FN | TN | U+ | U− | X+ | X− | Precision | Recall | F1 | Accuracy | Reduction | Empty | MRR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| arguments | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| async | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| batch | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| exported | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| http | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| lifecycle | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| package | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| policy | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| safe_runner | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| scope | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| semantic | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| transfer | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| shipped | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| receivers | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| atlas | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| atlas_conditional | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| horizon_source | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| horizon | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| safe | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| prefix | 282 | 135 | 87 | 45 | 32 | 103 | 3 | 12 | 0 | 0 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 4 | 0.650 |
| session | 282 | 143 | 95 | 45 | 24 | 103 | 3 | 12 | 0 | 0 | 67.86% | 79.83% | 73.36% | 74.16% | 49.29% | 3 | 0.690 |
| table | 282 | 140 | 92 | 45 | 27 | 103 | 3 | 12 | 0 | 0 | 67.15% | 77.31% | 71.88% | 73.03% | 50.35% | 3 | 0.690 |
| script | 282 | 139 | 91 | 45 | 28 | 103 | 3 | 12 | 0 | 0 | 66.91% | 76.47% | 71.37% | 72.66% | 50.71% | 3 | 0.690 |
| console | 282 | 137 | 89 | 45 | 30 | 103 | 3 | 12 | 0 | 0 | 66.42% | 74.79% | 70.36% | 71.91% | 51.42% | 3 | 0.690 |
| closed-call | 282 | 129 | 87 | 39 | 32 | 109 | 3 | 12 | 0 | 0 | 69.05% | 73.11% | 71.02% | 73.41% | 54.26% | 4 | 0.683 |
| reach | 282 | 154 | 106 | 45 | 13 | 103 | 3 | 12 | 0 | 0 | 70.20% | 89.08% | 78.52% | 78.28% | 45.39% | 0 | 0.810 |
| cuts | 282 | 129 | 87 | 39 | 32 | 109 | 3 | 12 | 0 | 0 | 69.05% | 73.11% | 71.02% | 73.41% | 54.26% | 4 | 0.683 |
| source | 282 | 129 | 87 | 39 | 32 | 109 | 3 | 12 | 0 | 0 | 69.05% | 73.11% | 71.02% | 73.41% | 54.26% | 4 | 0.683 |
| combined | 282 | 148 | 106 | 39 | 13 | 109 | 3 | 12 | 0 | 0 | 73.10% | 89.08% | 80.30% | 80.52% | 47.52% | 0 | 0.843 |

### Prospective

| Arm | N | Picks | TP | FP | FN | TN | U+ | U− | X+ | X− | Precision | Recall | F1 | Accuracy | Reduction | Empty | MRR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| arguments | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| async | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| batch | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| exported | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| http | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| lifecycle | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| package | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| policy | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| safe_runner | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| scope | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| semantic | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| transfer | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| shipped | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| receivers | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| atlas | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| atlas_conditional | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| horizon_source | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| horizon | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| safe | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| prefix | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| session | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| table | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| script | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| console | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| closed-call | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| reach | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| cuts | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| source | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| combined | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |


## Fixed-budget affected coverage

Cells count affected picks after filtering at 1, 3, 5, 10 and uncapped.
The denominator is all draft affected definitions in that pool. Saturation
counts cases in which affected selections fill every slot at that cutoff.

| Panel | Pool | Arm | 1 | 3 | 5 | 10 | All | Affected | Saturation at 1 / 3 / 5 / 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development | unchanged | shipped | 170 | 302 | 400 | 588 | 1112 | 1345 | 170 / 44 / 32 / 13 |
| development | unchanged | horizon | 197 | 364 | 492 | 716 | 1296 | 1345 | 197 / 64 / 51 / 20 |
| development | unchanged | source | 191 | 345 | 462 | 669 | 1235 | 1345 | 191 / 57 / 46 / 18 |
| development | unchanged | combined | 202 | 377 | 510 | 735 | 1315 | 1345 | 202 / 67 / 53 / 20 |
| development | whole_head | shipped | 195 | 348 | 453 | 665 | 1325 | 1560 | 195 / 55 / 37 / 17 |
| development | whole_head | horizon | 219 | 407 | 542 | 791 | 1509 | 1560 | 219 / 73 / 55 / 24 |
| development | whole_head | source | 212 | 388 | 512 | 744 | 1448 | 1560 | 212 / 67 / 50 / 22 |
| development | whole_head | combined | 222 | 419 | 559 | 810 | 1528 | 1560 | 222 / 77 / 57 / 24 |
| previous_panel | unchanged | shipped | 15 | 36 | 51 | 77 | 87 | 119 | 15 / 7 / 5 / 1 |
| previous_panel | unchanged | horizon | 15 | 36 | 51 | 77 | 87 | 119 | 15 / 7 / 5 / 1 |
| previous_panel | unchanged | source | 16 | 38 | 53 | 77 | 87 | 119 | 16 / 7 / 5 / 1 |
| previous_panel | unchanged | combined | 20 | 49 | 69 | 96 | 106 | 119 | 20 / 10 / 7 / 1 |
| previous_panel | whole_head | shipped | 18 | 40 | 55 | 88 | 99 | 131 | 18 / 7 / 5 / 2 |
| previous_panel | whole_head | horizon | 18 | 40 | 55 | 88 | 99 | 131 | 18 / 7 / 5 / 2 |
| previous_panel | whole_head | source | 18 | 42 | 57 | 88 | 99 | 131 | 18 / 8 / 5 / 2 |
| previous_panel | whole_head | combined | 21 | 52 | 72 | 107 | 118 | 131 | 21 / 11 / 7 / 2 |
| without_concentrated | unchanged | shipped | 168 | 297 | 393 | 576 | 1090 | 1229 | 168 / 43 / 31 / 12 |
| without_concentrated | unchanged | horizon | 189 | 340 | 455 | 653 | 1180 | 1229 | 189 / 56 / 45 / 16 |
| without_concentrated | unchanged | source | 189 | 339 | 452 | 648 | 1175 | 1229 | 189 / 55 / 44 / 16 |
| without_concentrated | unchanged | combined | 194 | 353 | 473 | 672 | 1199 | 1229 | 194 / 59 / 47 / 16 |
| without_concentrated | whole_head | shipped | 193 | 342 | 445 | 652 | 1302 | 1443 | 193 / 53 / 36 / 16 |
| without_concentrated | whole_head | horizon | 211 | 383 | 505 | 728 | 1392 | 1443 | 211 / 65 / 49 / 20 |
| without_concentrated | whole_head | source | 210 | 382 | 502 | 723 | 1387 | 1443 | 210 / 65 / 48 / 20 |
| without_concentrated | whole_head | combined | 214 | 395 | 522 | 747 | 1411 | 1443 | 214 / 69 / 51 / 20 |
| prism-general | unchanged | shipped | 5 | 16 | 25 | 37 | 41 | 67 | 5 / 3 / 3 / 0 |
| prism-general | unchanged | horizon | 5 | 16 | 25 | 37 | 41 | 67 | 5 / 3 / 3 / 0 |
| prism-general | unchanged | source | 5 | 16 | 25 | 37 | 41 | 67 | 5 / 3 / 3 / 0 |
| prism-general | unchanged | combined | 5 | 16 | 25 | 37 | 41 | 67 | 5 / 3 / 3 / 0 |
| prism-general | whole_head | shipped | 8 | 22 | 31 | 45 | 50 | 76 | 8 / 5 / 3 / 0 |
| prism-general | whole_head | horizon | 8 | 22 | 31 | 45 | 50 | 76 | 8 / 5 / 3 / 0 |
| prism-general | whole_head | source | 8 | 22 | 31 | 45 | 50 | 76 | 8 / 5 / 3 / 0 |
| prism-general | whole_head | combined | 8 | 22 | 31 | 45 | 50 | 76 | 8 / 5 / 3 / 0 |
| prism-enriched | unchanged | shipped | 8 | 15 | 19 | 26 | 26 | 49 | 8 / 1 / 0 / 0 |
| prism-enriched | unchanged | horizon | 8 | 15 | 19 | 26 | 26 | 49 | 8 / 1 / 0 / 0 |
| prism-enriched | unchanged | source | 8 | 15 | 19 | 26 | 26 | 49 | 8 / 1 / 0 / 0 |
| prism-enriched | unchanged | combined | 8 | 15 | 19 | 26 | 26 | 49 | 8 / 1 / 0 / 0 |
| prism-enriched | whole_head | shipped | 8 | 18 | 22 | 30 | 31 | 55 | 8 / 4 / 0 / 0 |
| prism-enriched | whole_head | horizon | 8 | 18 | 22 | 30 | 31 | 55 | 8 / 4 / 0 / 0 |
| prism-enriched | whole_head | source | 8 | 18 | 22 | 30 | 31 | 55 | 8 / 4 / 0 / 0 |
| prism-enriched | whole_head | combined | 8 | 18 | 22 | 30 | 31 | 55 | 8 / 4 / 0 / 0 |
| prospective | unchanged | shipped | 13 | 31 | 44 | 63 | 67 | 116 | 13 / 4 / 3 / 0 |
| prospective | unchanged | horizon | 13 | 31 | 44 | 63 | 67 | 116 | 13 / 4 / 3 / 0 |
| prospective | unchanged | source | 13 | 31 | 44 | 63 | 67 | 116 | 13 / 4 / 3 / 0 |
| prospective | unchanged | combined | 13 | 31 | 44 | 63 | 67 | 116 | 13 / 4 / 3 / 0 |
| prospective | whole_head | shipped | 16 | 40 | 53 | 75 | 81 | 131 | 16 / 9 / 3 / 0 |
| prospective | whole_head | horizon | 16 | 40 | 53 | 75 | 81 | 131 | 16 / 9 / 3 / 0 |
| prospective | whole_head | source | 16 | 40 | 53 | 75 | 81 | 131 | 16 / 9 / 3 / 0 |
| prospective | whole_head | combined | 16 | 40 | 53 | 75 | 81 | 131 | 16 / 9 / 3 / 0 |


## Project effects

Macro means use defined repository values only. Parentheses show the number
of defined values. The original project exclusions apply to clustered
analysis. Intervals are paired changes in percentage points for combined
minus Horizon on unchanged uncapped tests. Sampling uses 2,000 project
draws with replacement, seed 438. Resampling the same supported projects
cannot establish population-wide generalization.

| Panel | Arm | Precision | Recall | F1 | Accuracy | MRR |
| --- | --- | --- | --- | --- | --- | --- |
| development | horizon | 73.46% (130) | 90.95% (140) | 78.95% (130) | 79.95% (141) | 78.08% (140) |
| development | source | 72.93% (123) | 85.85% (140) | 78.41% (123) | 77.13% (141) | 73.67% (140) |
| development | combined | 75.16% (134) | 93.41% (140) | 79.96% (134) | 81.84% (141) | 81.53% (140) |
| previous_panel | horizon | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) |
| previous_panel | source | 76.96% (21) | 76.33% (25) | 78.36% (21) | 73.33% (25) | 68.33% (25) |
| previous_panel | combined | 80.64% (25) | 90.15% (25) | 80.32% (25) | 80.88% (25) | 84.33% (25) |
| without_concentrated | horizon | 72.29% (121) | 90.33% (131) | 78.11% (121) | 79.02% (132) | 77.24% (131) |
| without_concentrated | source | 73.07% (120) | 89.56% (131) | 78.67% (120) | 79.35% (132) | 77.11% (131) |
| without_concentrated | combined | 74.15% (125) | 92.96% (131) | 79.22% (125) | 81.05% (132) | 80.93% (131) |
| prism-general | horizon | 74.37% (7) | 48.57% (14) | 80.59% (7) | 62.76% (14) | 42.86% (14) |
| prism-general | source | 74.37% (7) | 48.57% (14) | 80.59% (7) | 62.76% (14) | 42.86% (14) |
| prism-general | combined | 74.37% (7) | 48.57% (14) | 80.59% (7) | 62.76% (14) | 42.86% (14) |
| prism-enriched | horizon | 66.24% (12) | 60.89% (14) | 64.07% (12) | 65.82% (14) | 62.14% (14) |
| prism-enriched | source | 66.24% (12) | 60.89% (14) | 64.07% (12) | 65.82% (14) | 62.14% (14) |
| prism-enriched | combined | 66.24% (12) | 60.89% (14) | 64.07% (12) | 65.82% (14) | 62.14% (14) |
| prospective | horizon | 69.23% (19) | 54.73% (28) | 70.16% (19) | 64.29% (28) | 52.50% (28) |
| prospective | source | 69.23% (19) | 54.73% (28) | 70.16% (19) | 64.29% (28) | 52.50% (28) |
| prospective | combined | 69.23% (19) | 54.73% (28) | 70.16% (19) | 64.29% (28) | 52.50% (28) |

| Panel | Clusters | Precision | Recall | F1 | Largest absolute change | Cases after removing project | TP / FP / FN without project |
| --- | --- | --- | --- | --- | --- | --- | --- |
| development | 141 | +0.13 to +1.30 (2000) | +0.16 to +3.69 (2000) | +0.20 to +2.11 (2000) | j4asper/dmr.py | 143 | 1176 / 513 / 30 |
| previous_panel | 25 | +1.60 to +16.67 (2000) | +2.22 to +33.33 (2000) | +2.50 to +23.64 (2000) | j4asper/dmr.py | 24 | 98 / 39 / 13 |
| without_concentrated | 132 | +0.13 to +1.51 (2000) | +0.18 to +4.20 (2000) | +0.21 to +2.38 (2000) | j4asper/dmr.py | 134 | 1060 / 500 / 30 |
| prism-general | 14 | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | All tied | 13 | 28 / 14 / 26 |
| prism-enriched | 14 | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | All tied | 13 | 25 / 22 / 23 |
| prospective | 28 | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | All tied | 27 | 54 / 36 / 49 |


Ties for the leave-one-out example use the first project in the frozen
repository order. All project omissions are in `reports/prism-summary-v1.json`.

## Prospective projects

Primary draft, unchanged and uncapped, combined. Each project had the same
uncapped membership with Horizon. No new Prism decision was admitted.

| Case | Project | N | Picks | TP | FP | FN | TN | U+ | U− | X+ | X− | Precision | Recall | F1 | Accuracy | Reduction | Empty | MRR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prism_008 | Delgan/win32-setctime | 16 | 16 | 13 | 2 | 0 | 0 | 1 | 0 | 0 | 0 | 86.67% | 100.00% | 92.86% | 86.67% | 0.00% | 0 | 1.000 |
| prism_027 | zxibizz/django-raw-sugar | 14 | 2 | 2 | 0 | 0 | 12 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% | 85.71% | 0 | 1.000 |
| prism_054 | marius92mc/github-stargazers | 9 | 8 | 8 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% | 11.11% | 0 | 1.000 |
| prism_068 | sivakov512/python-markdown-full-yaml-metadata | 6 | 5 | 4 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 80.00% | 80.00% | 80.00% | 66.67% | 16.67% | 0 | 0.500 |
| prism_071 | harrison-broadbent/libgen-api | 9 | 9 | 8 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 88.89% | 100.00% | 94.12% | 88.89% | 0.00% | 0 | 1.000 |
| prism_072 | HeyFireHQ/llm-tool | 11 | 0 | 0 | 0 | 8 | 3 | 0 | 0 | 0 | 0 | — | 0.00% | — | 27.27% | 100.00% | 1 | 0.000 |
| prism_102 | hammer-space/hstk | 3 | 0 | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 0 | — | 0.00% | — | 33.33% | 100.00% | 1 | 0.000 |
| prism_124 | python273/telegraph | 12 | 0 | 0 | 0 | 1 | 11 | 0 | 0 | 0 | 0 | — | 0.00% | — | 91.67% | 100.00% | 1 | 0.000 |
| prism_137 | alikins/color_bucket_logger | 13 | 0 | 0 | 0 | 8 | 5 | 0 | 0 | 0 | 0 | — | 0.00% | — | 38.46% | 100.00% | 1 | 0.000 |
| prism_145 | dgzlopes/tcp-latency | 5 | 0 | 0 | 0 | 4 | 1 | 0 | 0 | 0 | 0 | — | 0.00% | — | 20.00% | 100.00% | 1 | 0.000 |
| prism_157 | Spark-Autonomy/clingwrap | 7 | 0 | 0 | 0 | 1 | 6 | 0 | 0 | 0 | 0 | — | 0.00% | — | 85.71% | 100.00% | 1 | 0.000 |
| prism_159 | GeorgesAlkhouri/l3wtransformer | 5 | 0 | 0 | 0 | 1 | 3 | 0 | 1 | 0 | 0 | — | 0.00% | — | 75.00% | 100.00% | 1 | 0.000 |
| prism_165 | theno/utlz | 8 | 8 | 2 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 25.00% | 100.00% | 40.00% | 25.00% | 0.00% | 0 | 1.000 |
| prism_166 | zhangt58/pyrpn | 10 | 10 | 4 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 40.00% | 100.00% | 57.14% | 40.00% | 0.00% | 0 | 0.500 |
| prism_227 | rednafi/fork-purger | 9 | 0 | 0 | 0 | 2 | 7 | 0 | 0 | 0 | 0 | — | 0.00% | — | 77.78% | 100.00% | 1 | 0.000 |
| prism_238 | roadsideseb/python-panopticon | 6 | 2 | 2 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% | 66.67% | 0 | 1.000 |
| prism_239 | Yelp/named_decorator | 7 | 4 | 4 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% | 42.86% | 0 | 1.000 |
| prism_242 | jon-edward/py-telegram-notifier | 12 | 1 | 1 | 0 | 7 | 4 | 0 | 0 | 0 | 0 | 100.00% | 12.50% | 22.22% | 41.67% | 91.67% | 0 | 1.000 |
| prism_250 | and-semakin/flake8-pytestrail | 3 | 0 | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 0 | — | 0.00% | — | 33.33% | 100.00% | 1 | 0.000 |
| prism_257 | richard-hartmann/binfootprint | 14 | 11 | 2 | 9 | 3 | 0 | 0 | 0 | 0 | 0 | 18.18% | 40.00% | 25.00% | 14.29% | 21.43% | 0 | 0.200 |
| prism_270 | temmyzeus/text_explore | 7 | 3 | 1 | 0 | 0 | 4 | 2 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% | 57.14% | 0 | 1.000 |
| prism_277 | amhsirak/jsonwiz | 5 | 2 | 1 | 1 | 0 | 3 | 0 | 0 | 0 | 0 | 50.00% | 100.00% | 66.67% | 80.00% | 60.00% | 0 | 0.500 |
| prism_278 | alexk307/cache_deco | 13 | 8 | 4 | 0 | 0 | 5 | 4 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% | 38.46% | 0 | 1.000 |
| prism_299 | haarcuba/dryable | 6 | 6 | 4 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 66.67% | 100.00% | 80.00% | 66.67% | 0.00% | 0 | 1.000 |
| prism_306 | monomonedula/nvelope | 10 | 10 | 6 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 60.00% | 100.00% | 75.00% | 60.00% | 0.00% | 0 | 1.000 |
| prism_310 | nicfit/Parcyl | 13 | 4 | 0 | 4 | 8 | 1 | 0 | 0 | 0 | 0 | 0.00% | 0.00% | 0.00% | 7.69% | 69.23% | 0 | 0.000 |
| prism_318 | Rudra-K/feedunify | 3 | 1 | 1 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% | 100.00% | 66.67% | 0 | 1.000 |
| prism_320 | robhowley/lambda-warmer-py | 5 | 2 | 0 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 0.00% | 0.00% | 0.00% | 40.00% | 60.00% | 0 | 0.000 |


## Draft sensitivity

Reclassifications change the analysis of the first prediction only. The
primary draft alone supplies the release labels.

| Draft | Pool | N | Picks | TP | FP | FN | TN | U+ | U− | X+ | X− | Precision | Recall | F1 | Accuracy | Reduction | Empty | MRR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| adjudicated | unchanged | 241 | 112 | 67 | 38 | 46 | 79 | 7 | 4 | 0 | 0 | 63.81% | 59.29% | 61.47% | 63.48% | 53.53% | 9 | 0.525 |
| adjudicated | whole_head | 256 | 126 | 81 | 38 | 47 | 79 | 7 | 4 | 0 | 0 | 68.07% | 63.28% | 65.59% | 65.31% | 50.78% | 7 | 0.614 |
| first | unchanged | 241 | 112 | 67 | 38 | 49 | 79 | 7 | 1 | 0 | 0 | 63.81% | 57.76% | 60.63% | 62.66% | 53.53% | 9 | 0.525 |
| first | whole_head | 256 | 126 | 81 | 38 | 50 | 79 | 7 | 1 | 0 | 0 | 68.07% | 61.83% | 64.80% | 64.52% | 50.78% | 7 | 0.614 |
| second | unchanged | 241 | 112 | 67 | 38 | 46 | 79 | 7 | 4 | 0 | 0 | 63.81% | 59.29% | 61.47% | 63.48% | 53.53% | 9 | 0.525 |
| second | whole_head | 256 | 126 | 81 | 38 | 47 | 79 | 7 | 4 | 0 | 0 | 68.07% | 63.28% | 65.59% | 65.31% | 50.78% | 7 | 0.614 |


## Decision ledger

All additions and withdrawals relative to Horizon combined. IDs below are
from the audited report. The full graph, bound arguments, guards, claims,
original paths and their revisions are available through `make explain-prism`.
The 19 conditional additions occur in four projects. The six removals occur
in two other projects.

| Case | Test ID | Label | Horizon rank | Prism rank | Rule | Additional assumptions |
| --- | --- | --- | --- | --- | --- | --- |
| horizon_005 | `test/test_ops.py::test_fuzzy_join_simple` | affected | — | 2 | table | pandas-columns-v1 |
| horizon_005 | `test/test_ops.py::test_ineq_join` | affected | — | 3 | table | numpy-range-v1, pandas-columns-v1 |
| horizon_005 | `test/test_ops.py::test_theta_join_numeric` | affected | — | 4 | table | pandas-columns-v1 |
| horizon_005 | `test/test_ops.py::test_theta_join_relation` | affected | — | 5 | table | pandas-columns-v1 |
| horizon_005 | `test/test_ops.py::test_theta_join_strings` | affected | — | 6 | table | pandas-columns-v1 |
| horizon_007 | `tests/test_dmr_methods.py::test_invalid_license_plate` | affected | — | 1 | session | http-session-v1 |
| horizon_007 | `tests/test_dmr_methods.py::test_invalid_license_plate_async` | affected | — | 2 | session | async-loop-v1, http-session-v1 |
| horizon_007 | `tests/test_dmr_object.py::test_dmr_object_electric_car` | affected | — | 3 | session | http-session-v1 |
| horizon_007 | `tests/test_dmr_object.py::test_dmr_object_hydrogen_car` | affected | — | 4 | session | async-loop-v1, http-session-v1 |
| horizon_007 | `tests/test_dmr_object.py::test_dmr_object_motorcycle` | affected | — | 5 | session | async-loop-v1, http-session-v1 |
| horizon_007 | `tests/test_dmr_object.py::test_dmr_object_normal_car` | affected | — | 6 | session | http-session-v1 |
| horizon_007 | `tests/test_dmr_object.py::test_dmr_object_plugin_hybrid_car` | affected | — | 7 | session | http-session-v1 |
| horizon_007 | `tests/test_dmr_object.py::test_dmr_object_van` | affected | — | 8 | session | async-loop-v1, http-session-v1 |
| horizon_034 | `tests/test_cli.py::CLITestCase.test_build_all` | affected | — | 1 | script | python-script-v1 |
| horizon_034 | `tests/test_cli.py::CLITestCase.test_crate` | affected | — | 2 | script | python-script-v1 |
| horizon_034 | `tests/test_cli.py::CLITestCase.test_debug_and_release_builds` | affected | — | 3 | script | python-script-v1 |
| horizon_034 | `tests/test_cli.py::CLITestCase.test_singlefile` | affected | — | 4 | script | python-script-v1 |
| horizon_088 | `tests/test_srt_equalizer.py::test_load_srt` | unaffected | 2 | — | closed-call | None |
| horizon_088 | `tests/test_srt_equalizer.py::test_load_srt_file_not_found` | unaffected | 3 | — | closed-call | None |
| horizon_088 | `tests/test_srt_equalizer.py::test_path_validation_security` | unaffected | 4 | — | closed-call | None |
| horizon_088 | `tests/test_srt_equalizer.py::test_split_subtitle` | unaffected | 5 | — | closed-call | None |
| horizon_088 | `tests/test_srt_equalizer.py::test_split_subtitle_halving` | unaffected | 6 | — | closed-call | None |
| horizon_297 | `tests/integration_test.py::test_should_detect_faulty_test` | affected | — | 1 | console | posix-pipe-v1, project-script-v1, pytest-param-v1 |
| horizon_297 | `tests/integration_test.py::test_should_work_with_items_modifying_plugins` | affected | — | 2 | console | posix-pipe-v1, project-script-v1, pytest-param-v1 |
| horizon_333 | `tests/test_queryset_utils.py::TestMakeMockInBulkDict.test_make_mock_in_bulk_dict_empty_args` | unaffected | 3 | — | closed-call | None |


## Abstentions

These are eligibility stops, not proofs of a bypass. A single case-level
limit is counted once. Other counts are per eligible searched definition.
Previously protected rows need not appear here. The manuscript diagnoses
positive and negative decisions separately.

### Development search

Case limit stops — 13

| Reason | Definitions |
| --- | --- |
| No runner inventory | 1090 |
| No bilateral statement prefix or supported process launch | 875 |
| Outside the verified provider and companion edit grammar | 369 |
| Requires bounded packages without unmodeled conftest setup | 143 |
| Bypass not established: Companion kind | 8 |
| Bypass not established: Missing or competing binding | 5 |
| Bypass not established: unsupported input | 5 |
| Bypass not established: Another change | 3 |
| Bypass not established: Active fixture | 1 |
| Bypass not established: Unrecognized attribute | 1 |
| Bypass not established: Not an empty list | 1 |

### Prospective search

Case limit stops — 0

| Reason | Definitions |
| --- | --- |
| No bilateral statement prefix or supported process launch | 114 |
| Outside the verified provider and companion edit grammar | 73 |
| Bypass not established: Structural change | 16 |
| Requires bounded packages without unmodeled conftest setup | 16 |
| Bypass not established: Missing or competing binding | 5 |

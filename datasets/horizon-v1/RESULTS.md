# Horizon v1 measured results

Project means, paired resampling and leave-one-project-out omit the four
historical non-project populations (authored, derived, control and
response-control). The aggregate micro tables retain them. This is
why an omission range can exclude the full development estimate.
The prospective comparison has 25 supported projects and one
[unavailable analysis](INTERRUPTION.md). The paired intervals use
2,000 repository draws with seed 438. A zero-width difference on the
prospective sample reflects identical rankings at the measured points.

Numbers describe draft assessments of potential execution. Human review remains pending.
All ratios exclude uncertain and unclassified definitions from classification.
They occupy review slots. The last three fractions show selected over eligible.
Empty counts cases with no selections including cases without eligible tests.
A dash means undefined. See [the decision rules](RELEASE.md).

## 483 development changes

483 changes, 116 project clusters for macro statistics. Uncapped unchanged tests.

| Projection | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Reduction | Uncertain | Unclassified | Queue | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 1025 | 866 | 201 | 831 | 54.20% | 83.61% | 65.77% | 63.50% | 31.64% | 401/430 | 0/0 | 2292/3353 | 37 |
| receivers | 1087 | 804 | 139 | 893 | 57.48% | 88.66% | 69.75% | 67.74% | 31.64% | 401/430 | 0/0 | 2292/3353 | 40 |
| semantic | 1089 | 693 | 137 | 1004 | 61.11% | 88.83% | 72.41% | 71.60% | 34.89% | 401/430 | 0/0 | 2183/3353 | 40 |
| lifecycle | 1138 | 674 | 88 | 1023 | 62.80% | 92.82% | 74.92% | 73.93% | 34.00% | 401/430 | 0/0 | 2213/3353 | 39 |
| safe_runner | 1141 | 674 | 85 | 1023 | 62.87% | 93.07% | 75.04% | 74.03% | 33.91% | 401/430 | 0/0 | 2216/3353 | 39 |
| atlas | 1141 | 665 | 85 | 1032 | 63.18% | 93.07% | 75.26% | 74.34% | 34.18% | 401/430 | 0/0 | 2207/3353 | 39 |
| atlas_conditional | 1181 | 665 | 45 | 1032 | 63.98% | 96.33% | 76.89% | 75.71% | 32.99% | 401/430 | 0/0 | 2247/3353 | 36 |
| source | 1148 | 649 | 78 | 1048 | 63.88% | 93.64% | 75.95% | 75.13% | 34.45% | 401/430 | 0/0 | 2198/3353 | 39 |
| combined | 1209 | 649 | 17 | 1048 | 65.07% | 98.61% | 78.40% | 77.22% | 32.63% | 401/430 | 0/0 | 2259/3353 | 32 |
| ranking | 1209 | 649 | 17 | 1048 | 65.07% | 98.61% | 78.40% | 77.22% | 32.63% | 401/430 | 0/0 | 2259/3353 | 32 |

### Per-project means and first relevant result

Parentheses give the number of defined units. MRR is mean reciprocal rank of the first affected pick, counting a miss as zero when an affected definition exists. Op cases counts cases with operation-level evidence including inherited categories. Sites counts distinct head owner/expression certificates within each case for Atlas and Horizon claims only. A previous precise category can lack a comparable terminal certificate.

| Arm | Precision | Recall | F1 | Accuracy | MRR | Case MRR | Op cases | Sites |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 61.08% (95) | 76.90% (115) | 67.75% (94) | 66.72% (116) | 63.08% (115) | 77.63% (214) | 0 | 0 |
| receivers | 66.23% (100) | 82.65% (115) | 72.18% (99) | 71.17% (116) | 69.76% (115) | 82.88% (214) | 19 | 0 |
| semantic | 68.42% (100) | 82.70% (115) | 74.12% (99) | 73.45% (116) | 71.00% (115) | 83.55% (214) | 19 | 0 |
| lifecycle | 70.13% (101) | 85.81% (115) | 77.15% (100) | 75.16% (116) | 72.61% (115) | 84.41% (214) | 23 | 0 |
| safe_runner | 70.13% (101) | 86.18% (115) | 77.42% (100) | 75.29% (116) | 72.61% (115) | 84.41% (214) | 24 | 0 |
| atlas | 70.16% (101) | 86.18% (115) | 77.48% (100) | 75.65% (116) | 72.66% (115) | 84.44% (214) | 24 | 0 |
| atlas_conditional | 71.02% (104) | 88.91% (115) | 78.21% (103) | 77.79% (116) | 75.27% (115) | 85.84% (214) | 28 | 4 |
| source | 72.11% (102) | 87.92% (115) | 78.42% (102) | 77.94% (116) | 74.83% (115) | 85.61% (214) | 26 | 2 |
| combined | 73.90% (109) | 94.12% (115) | 79.88% (109) | 82.05% (116) | 80.92% (115) | 88.88% (214) | 34 | 12 |
| ranking | 73.90% (109) | 94.12% (115) | 79.88% (109) | 82.05% (116) | 80.92% (115) | 88.88% (214) | 34 | 12 |

### Paired project sensitivity

Percentile intervals for differences in percentage points. Parentheses count undefined draws out of 2,000.

| Reference / candidate | Precision | Recall | F1 |
| --- | --- | --- | --- |
| atlas/combined | +0.77 to +4.21 (0) | +2.18 to +11.96 (0) | +1.43 to +6.89 (0) |
| atlas/source | +0.06 to +2.44 (0) | +0.00 to +1.99 (0) | +0.06 to +2.00 (0) |
| atlas_conditional/combined | +0.29 to +2.88 (0) | +0.51 to +5.64 (0) | +0.52 to +3.57 (0) |
| shipped/combined | +7.24 to +18.97 (0) | +7.87 to +28.34 (0) | +8.53 to +21.99 (0) |

### Sensitivity to omission and unknown judgments

| Projection | Precision omitting one | Recall omitting one | Precision unknown bounds | Recall unknown bounds |
| --- | --- | --- | --- | --- |
| atlas | 66.05% – 69.54% | 91.61% – 93.69% | 51.70% – 69.87% | 90.92% – 94.78% |
| combined | 68.36% – 71.68% | 98.32% – 98.81% | 53.52% – 71.27% | 96.33% – 98.96% |
| ranking | 68.36% – 71.68% | 98.32% – 98.81% | 53.52% – 71.27% | 96.33% – 98.96% |
| shipped | 55.19% – 58.75% | 80.36% – 84.74% | 44.72% – 62.22% | 81.67% – 87.65% |
| source | 66.98% – 70.47% | 92.30% – 94.34% | 52.23% – 70.47% | 91.47% – 95.21% |

## Previous Atlas panel

23 changes, 23 project clusters for macro statistics. Uncapped unchanged tests.

| Projection | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Reduction | Uncertain | Unclassified | Queue | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 48.65% | 5/5 | 0/0 | 95/185 | 8 |
| receivers | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 48.65% | 5/5 | 0/0 | 95/185 | 8 |
| semantic | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 48.65% | 5/5 | 0/0 | 95/185 | 8 |
| lifecycle | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 48.65% | 5/5 | 0/0 | 95/185 | 8 |
| safe_runner | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 48.65% | 5/5 | 0/0 | 95/185 | 8 |
| atlas | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 48.65% | 5/5 | 0/0 | 95/185 | 8 |
| atlas_conditional | 43 | 47 | 31 | 59 | 47.78% | 58.11% | 52.44% | 56.67% | 48.65% | 5/5 | 0/0 | 95/185 | 8 |
| source | 50 | 45 | 24 | 61 | 52.63% | 67.57% | 59.17% | 61.67% | 45.95% | 5/5 | 0/0 | 100/185 | 6 |
| combined | 71 | 45 | 3 | 61 | 61.21% | 95.95% | 74.74% | 73.33% | 34.59% | 5/5 | 0/0 | 121/185 | 2 |
| ranking | 71 | 45 | 3 | 61 | 61.21% | 95.95% | 74.74% | 73.33% | 34.59% | 5/5 | 0/0 | 121/185 | 2 |

### Per-project means and first relevant result

Parentheses give the number of defined units. MRR is mean reciprocal rank of the first affected pick, counting a miss as zero when an affected definition exists. Op cases counts cases with operation-level evidence including inherited categories. Sites counts distinct head owner/expression certificates within each case for Atlas and Horizon claims only. A previous precise category can lack a comparable terminal certificate.

| Arm | Precision | Recall | F1 | Accuracy | MRR | Case MRR | Op cases | Sites |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 56.28% (15) | 65.22% (23) | 66.21% (15) | 58.00% (23) | 39.68% (23) | 39.68% (23) | 0 | 0 |
| receivers | 56.28% (15) | 65.22% (23) | 66.21% (15) | 58.00% (23) | 39.68% (23) | 39.68% (23) | 0 | 0 |
| semantic | 56.28% (15) | 65.22% (23) | 66.21% (15) | 58.00% (23) | 39.68% (23) | 39.68% (23) | 0 | 0 |
| lifecycle | 56.28% (15) | 65.22% (23) | 66.21% (15) | 58.00% (23) | 39.68% (23) | 39.68% (23) | 0 | 0 |
| safe_runner | 56.28% (15) | 65.22% (23) | 66.21% (15) | 58.00% (23) | 39.68% (23) | 39.68% (23) | 0 | 0 |
| atlas | 56.28% (15) | 65.22% (23) | 66.21% (15) | 58.00% (23) | 39.68% (23) | 39.68% (23) | 0 | 0 |
| atlas_conditional | 56.28% (15) | 65.22% (23) | 66.21% (15) | 58.00% (23) | 39.68% (23) | 39.68% (23) | 0 | 0 |
| source | 65.35% (17) | 73.91% (23) | 73.13% (17) | 65.18% (23) | 50.55% (23) | 50.55% (23) | 2 | 2 |
| combined | 71.95% (21) | 91.30% (23) | 78.25% (21) | 75.08% (23) | 67.94% (23) | 67.94% (23) | 6 | 8 |
| ranking | 71.95% (21) | 91.30% (23) | 78.25% (21) | 75.08% (23) | 67.94% (23) | 67.94% (23) | 6 | 8 |

### Paired project sensitivity

Percentile intervals for differences in percentage points. Parentheses count undefined draws out of 2,000.

| Reference / candidate | Precision | Recall | F1 |
| --- | --- | --- | --- |
| atlas/combined | +4.20 to +26.40 (0) | +12.79 to +62.50 (0) | +6.91 to +43.02 (0) |
| atlas/source | +0.00 to +13.66 (0) | +0.00 to +27.69 (0) | +0.00 to +19.36 (0) |
| atlas_conditional/combined | +4.20 to +26.40 (0) | +12.79 to +62.50 (0) | +6.91 to +43.02 (0) |
| shipped/combined | +4.20 to +26.40 (0) | +12.79 to +62.50 (0) | +6.91 to +43.02 (0) |

### Sensitivity to omission and unknown judgments

| Projection | Precision omitting one | Recall omitting one | Precision unknown bounds | Recall unknown bounds |
| --- | --- | --- | --- | --- |
| atlas | 43.37% – 52.50% | 53.73% – 66.15% | 45.26% – 50.53% | 58.11% – 60.76% |
| combined | 57.94% – 66.04% | 95.38% – 98.61% | 58.68% – 62.81% | 95.95% – 96.20% |
| ranking | 57.94% – 66.04% | 95.38% – 98.61% | 58.68% – 62.81% | 95.95% – 96.20% |
| shipped | 43.37% – 52.50% | 53.73% – 66.15% | 45.26% – 50.53% | 58.11% – 60.76% |
| source | 48.86% – 57.65% | 64.18% – 76.92% | 50.00% – 55.00% | 67.57% – 69.62% |

## Prospective study

25 changes, 25 project clusters for macro statistics. Uncapped unchanged tests.

| Projection | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Reduction | Uncertain | Unclassified | Queue | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| receivers | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| semantic | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| lifecycle | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| safe_runner | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| atlas | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| atlas_conditional | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| source | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| combined | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| ranking | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |

### Per-project means and first relevant result

Parentheses give the number of defined units. MRR is mean reciprocal rank of the first affected pick, counting a miss as zero when an affected definition exists. Op cases counts cases with operation-level evidence including inherited categories. Sites counts distinct head owner/expression certificates within each case for Atlas and Horizon claims only. A previous precise category can lack a comparable terminal certificate.

| Arm | Precision | Recall | F1 | Accuracy | MRR | Case MRR | Op cases | Sites |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |
| receivers | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |
| semantic | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |
| lifecycle | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |
| safe_runner | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |
| atlas | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |
| atlas_conditional | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |
| source | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |
| combined | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |
| ranking | 71.18% (21) | 76.33% (25) | 74.12% (21) | 70.19% (25) | 65.00% (25) | 65.00% (25) | 0 | 0 |

### Paired project sensitivity

Percentile intervals for differences in percentage points. Parentheses count undefined draws out of 2,000.

| Reference / candidate | Precision | Recall | F1 |
| --- | --- | --- | --- |
| atlas/combined | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |
| atlas/source | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |
| atlas_conditional/combined | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |
| shipped/combined | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |

### Sensitivity to omission and unknown judgments

| Projection | Precision omitting one | Recall omitting one | Precision unknown bounds | Recall unknown bounds |
| --- | --- | --- | --- | --- |
| atlas | 63.25% – 71.67% | 69.52% – 80.56% | 64.44% – 66.67% | 66.41% – 73.77% |
| combined | 63.25% – 71.67% | 69.52% – 80.56% | 64.44% – 66.67% | 66.41% – 73.77% |
| ranking | 63.25% – 71.67% | 69.52% – 80.56% | 64.44% – 66.67% | 66.41% – 73.77% |
| shipped | 63.25% – 71.67% | 69.52% – 80.56% | 64.44% – 66.67% | 66.41% – 73.77% |
| source | 63.25% – 71.67% | 69.52% – 80.56% | 64.44% – 66.67% | 66.41% – 73.77% |

## General cohort

12 changes, 12 project clusters for macro statistics. Uncapped unchanged tests.

| Projection | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Reduction | Uncertain | Unclassified | Queue | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |
| receivers | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |
| semantic | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |
| lifecycle | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |
| safe_runner | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |
| atlas | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |
| atlas_conditional | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |
| source | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |
| combined | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |
| ranking | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 70.00% | 71.20% | 58.09% | 2/11 | 0/0 | 57/136 | 3 |

### Per-project means and first relevant result

Parentheses give the number of defined units. MRR is mean reciprocal rank of the first affected pick, counting a miss as zero when an affected definition exists. Op cases counts cases with operation-level evidence including inherited categories. Sites counts distinct head owner/expression certificates within each case for Atlas and Horizon claims only. A previous precise category can lack a comparable terminal certificate.

| Arm | Precision | Recall | F1 | Accuracy | MRR | Case MRR | Op cases | Sites |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |
| receivers | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |
| semantic | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |
| lifecycle | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |
| safe_runner | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |
| atlas | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |
| atlas_conditional | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |
| source | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |
| combined | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |
| ranking | 79.51% (9) | 75.00% (12) | 85.15% (9) | 67.40% (12) | 55.56% (12) | 55.56% (12) | 0 | 0 |

### Paired project sensitivity

Percentile intervals for differences in percentage points. Parentheses count undefined draws out of 2,000.

| Reference / candidate | Precision | Recall | F1 |
| --- | --- | --- | --- |
| atlas/combined | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |
| atlas/source | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |
| atlas_conditional/combined | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |
| shipped/combined | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |

### Sensitivity to omission and unknown judgments

| Projection | Precision omitting one | Recall omitting one | Precision unknown bounds | Recall unknown bounds |
| --- | --- | --- | --- | --- |
| atlas | 71.74% – 83.33% | 58.18% – 77.78% | 73.68% – 77.19% | 56.76% – 65.67% |
| combined | 71.74% – 83.33% | 58.18% – 77.78% | 73.68% – 77.19% | 56.76% – 65.67% |
| ranking | 71.74% – 83.33% | 58.18% – 77.78% | 73.68% – 77.19% | 56.76% – 65.67% |
| shipped | 71.74% – 83.33% | 58.18% – 77.78% | 73.68% – 77.19% | 56.76% – 65.67% |
| source | 71.74% – 83.33% | 58.18% – 77.78% | 73.68% – 77.19% | 56.76% – 65.67% |

## Mechanism-enriched cohort

13 changes, 13 project clusters for macro statistics. Uncapped unchanged tests.

| Projection | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Reduction | Uncertain | Unclassified | Queue | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |
| receivers | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |
| semantic | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |
| lifecycle | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |
| safe_runner | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |
| atlas | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |
| atlas_conditional | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |
| source | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |
| combined | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |
| ranking | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 68.70% | 71.13% | 46.58% | 1/4 | 0/0 | 78/146 | 1 |

### Per-project means and first relevant result

Parentheses give the number of defined units. MRR is mean reciprocal rank of the first affected pick, counting a miss as zero when an affected definition exists. Op cases counts cases with operation-level evidence including inherited categories. Sites counts distinct head owner/expression certificates within each case for Atlas and Horizon claims only. A previous precise category can lack a comparable terminal certificate.

| Arm | Precision | Recall | F1 | Accuracy | MRR | Case MRR | Op cases | Sites |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |
| receivers | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |
| semantic | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |
| lifecycle | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |
| safe_runner | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |
| atlas | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |
| atlas_conditional | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |
| source | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |
| combined | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |
| ranking | 64.93% (12) | 77.56% (13) | 65.85% (12) | 72.76% (13) | 73.72% (13) | 73.72% (13) | 0 | 0 |

### Paired project sensitivity

Percentile intervals for differences in percentage points. Parentheses count undefined draws out of 2,000.

| Reference / candidate | Precision | Recall | F1 |
| --- | --- | --- | --- |
| atlas/combined | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |
| atlas/source | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |
| atlas_conditional/combined | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |
| shipped/combined | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) | +0.00 to +0.00 (0) |

### Sensitivity to omission and unknown judgments

| Projection | Precision omitting one | Recall omitting one | Precision unknown bounds | Recall unknown bounds |
| --- | --- | --- | --- | --- |
| atlas | 51.61% – 67.69% | 77.50% – 89.58% | 57.69% – 58.97% | 78.95% – 83.64% |
| combined | 51.61% – 67.69% | 77.50% – 89.58% | 57.69% – 58.97% | 78.95% – 83.64% |
| ranking | 51.61% – 67.69% | 77.50% – 89.58% | 57.69% – 58.97% | 78.95% – 83.64% |
| shipped | 51.61% – 67.69% | 77.50% – 89.58% | 57.69% – 58.97% | 78.95% – 83.64% |
| source | 51.61% – 67.69% | 77.50% – 89.58% | 57.69% – 58.97% | 78.95% – 83.64% |

## Concentration checks

Remove the nine predeclared clusters or the single largest contributor by total absolute uncapped unchanged TP and FP movement. A zero-movement tie uses the first project by name.

### fresh_without/FriendlyCaptcha/friendly-captcha-python

| Projection | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Reduction | Uncertain | Unclassified | Queue | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| atlas | 80 | 44 | 32 | 102 | 64.52% | 71.43% | 67.80% | 70.54% | 53.68% | 2/14 | 0/0 | 126/272 | 4 |
| atlas_conditional | 80 | 44 | 32 | 102 | 64.52% | 71.43% | 67.80% | 70.54% | 53.68% | 2/14 | 0/0 | 126/272 | 4 |
| source | 80 | 44 | 32 | 102 | 64.52% | 71.43% | 67.80% | 70.54% | 53.68% | 2/14 | 0/0 | 126/272 | 4 |
| combined | 80 | 44 | 32 | 102 | 64.52% | 71.43% | 67.80% | 70.54% | 53.68% | 2/14 | 0/0 | 126/272 | 4 |

### without/shosca/django-rest-dataclasses

| Projection | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Reduction | Uncertain | Unclassified | Queue | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| atlas | 1141 | 665 | 68 | 1024 | 63.18% | 94.38% | 75.69% | 74.71% | 33.68% | 401/430 | 0/0 | 2207/3328 | 38 |
| atlas_conditional | 1164 | 665 | 45 | 1024 | 63.64% | 96.28% | 76.63% | 75.50% | 32.99% | 401/430 | 0/0 | 2230/3328 | 36 |
| source | 1148 | 649 | 61 | 1040 | 63.88% | 94.95% | 76.38% | 75.50% | 33.95% | 401/430 | 0/0 | 2198/3328 | 38 |
| combined | 1192 | 649 | 17 | 1040 | 64.75% | 98.59% | 78.16% | 77.02% | 32.63% | 401/430 | 0/0 | 2242/3328 | 32 |

### without_concentrated

| Projection | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Reduction | Uncertain | Unclassified | Queue | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| atlas | 1081 | 652 | 29 | 998 | 62.38% | 97.39% | 76.05% | 75.33% | 33.10% | 401/430 | 0/0 | 2134/3190 | 33 |
| atlas_conditional | 1081 | 652 | 29 | 998 | 62.38% | 97.39% | 76.05% | 75.33% | 33.10% | 401/430 | 0/0 | 2134/3190 | 33 |
| source | 1088 | 636 | 22 | 1014 | 63.11% | 98.02% | 76.78% | 76.16% | 33.39% | 401/430 | 0/0 | 2125/3190 | 33 |
| combined | 1093 | 636 | 17 | 1014 | 63.22% | 98.47% | 77.00% | 76.34% | 33.23% | 401/430 | 0/0 | 2130/3190 | 32 |

## Alternate prospective judgments

Keep exactly the same test orders. This table uses the uncapped unchanged pool. All ten points can be inspected in the sensitivity materialization.

| Draft | Arm | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Reduction | Uncertain | Unclassified | Queue | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| adjudicated | shipped | 92 | 41 | 32 | 104 | 69.17% | 74.19% | 71.60% | 72.86% | 52.13% | 2/13 | 0/0 | 135/282 | 4 |
| adjudicated | atlas | 92 | 41 | 32 | 104 | 69.17% | 74.19% | 71.60% | 72.86% | 52.13% | 2/13 | 0/0 | 135/282 | 4 |
| adjudicated | source | 92 | 41 | 32 | 104 | 69.17% | 74.19% | 71.60% | 72.86% | 52.13% | 2/13 | 0/0 | 135/282 | 4 |
| adjudicated | combined | 92 | 41 | 32 | 104 | 69.17% | 74.19% | 71.60% | 72.86% | 52.13% | 2/13 | 0/0 | 135/282 | 4 |
| first | shipped | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| first | atlas | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| first | source | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| first | combined | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 69.32% | 71.16% | 52.13% | 3/15 | 0/0 | 135/282 | 4 |
| second | shipped | 92 | 41 | 32 | 113 | 69.17% | 74.19% | 71.60% | 73.74% | 52.13% | 2/4 | 0/0 | 135/282 | 4 |
| second | atlas | 92 | 41 | 32 | 113 | 69.17% | 74.19% | 71.60% | 73.74% | 52.13% | 2/4 | 0/0 | 135/282 | 4 |
| second | source | 92 | 41 | 32 | 113 | 69.17% | 74.19% | 71.60% | 73.74% | 52.13% | 2/4 | 0/0 | 135/282 | 4 |
| second | combined | 92 | 41 | 32 | 113 | 69.17% | 74.19% | 71.60% | 73.74% | 52.13% | 2/4 | 0/0 | 135/282 | 4 |

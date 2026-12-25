# Classified precision, recall and review budgets

[Outcome](README.md) · [Individual exclusions](REMOVALS.md) · [Inspection guide](GUIDE.md)

The [first result](first-result.json) stores exact orders, direct edits,
labels and exchanges. Run `make evaluate-module-scope` to materialize
all 19,600 case, arm, pool and cutoff views in
`reports/module-scope-picks-v1.json`. Its 23,520 paired comparisons
include entries, displacements, removals within budget and affected IDs
lost from that budget. Use the uncapped view for complete removals.
The [CLI](GUIDE.md) can query those same orders with no export step.

Each table sums counts after applying the cutoff separately to each
case. Equal lines within a population and pool share one row.
Precision counts affected picks over affected plus unaffected picks.
Recall counts affected picks over all eligible draft-affected definitions.
An undefined ratio has a zero denominator. Uncertain (U) and unclassified
(?) picks use slots and stay outside both ratios. FP means selected
draft-unaffected definitions. FN means missed draft-affected definitions.
Saturated counts cases filling every one of the K slots with affected
tests. Uncapped selections have no saturation criterion.

The five requested arms use their own orders. The original receipt also
stores the three older safety baselines. In its aggregate counters only,
`improved`, `regressed` and `tied` compare against policy transfer.
Use the named comparisons below or the exact export for shipped and HTTP.
Derived projections overlap real captures. The table populations must
not be pooled as independent projects.

## regression · 11 cases

### Whole head

Eligible definitions include 166 affected, 184 unaffected, 5 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | shipped | 11 | 7/11 | 7/166 | 4 | 159 | 0 | 0 | 7/11 |
| 1 | http, body, companion, combined | 11 | 9/11 | 9/166 | 2 | 157 | 0 | 0 | 9/11 |
| 3 | shipped | 33 | 22/32 | 22/166 | 10 | 144 | 1 | 0 | 6/11 |
| 3 | http, body, companion, combined | 33 | 25/32 | 25/166 | 7 | 141 | 1 | 0 | 7/11 |
| 5 | shipped | 55 | 35/53 | 35/166 | 18 | 131 | 2 | 0 | 6/11 |
| 5 | http, body, companion, combined | 55 | 39/53 | 39/166 | 14 | 127 | 2 | 0 | 7/11 |
| 10 | shipped | 110 | 67/105 | 67/166 | 38 | 99 | 5 | 0 | 3/11 |
| 10 | http, body, companion, combined | 110 | 72/105 | 72/166 | 33 | 94 | 5 | 0 | 3/11 |
| all | shipped, http | 329 | 166/324 | 166/166 | 158 | 0 | 5 | 0 | — |
| all | body | 326 | 166/321 | 166/166 | 155 | 0 | 5 | 0 | — |
| all | companion | 316 | 166/311 | 166/166 | 145 | 0 | 5 | 0 | — |
| all | combined | 313 | 166/308 | 166/166 | 142 | 0 | 5 | 0 | — |

### Unchanged

Eligible definitions include 161 affected, 184 unaffected, 5 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | shipped | 11 | 6/10 | 6/161 | 4 | 155 | 1 | 0 | 6/11 |
| 1 | http, body, companion, combined | 11 | 8/10 | 8/161 | 2 | 153 | 1 | 0 | 8/11 |
| 3 | shipped | 33 | 20/31 | 20/161 | 11 | 141 | 2 | 0 | 6/11 |
| 3 | http, body, companion, combined | 33 | 23/31 | 23/161 | 8 | 138 | 2 | 0 | 7/11 |
| 5 | shipped | 55 | 33/52 | 33/161 | 19 | 128 | 3 | 0 | 5/11 |
| 5 | http, body, companion, combined | 55 | 38/52 | 38/161 | 14 | 123 | 3 | 0 | 7/11 |
| 10 | shipped | 108 | 64/103 | 64/161 | 39 | 97 | 5 | 0 | 3/11 |
| 10 | http, body, companion, combined | 108 | 69/103 | 69/161 | 34 | 92 | 5 | 0 | 3/11 |
| all | shipped, http | 324 | 161/319 | 161/161 | 158 | 0 | 5 | 0 | — |
| all | body | 321 | 161/316 | 161/161 | 155 | 0 | 5 | 0 | — |
| all | companion | 311 | 161/306 | 161/161 | 145 | 0 | 5 | 0 | — |
| all | combined | 308 | 161/303 | 161/161 | 142 | 0 | 5 | 0 | — |

## stage-b · 6 cases

### Whole head

Eligible definitions include 315 affected, 147 unaffected, 18 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 6 | 6/6 | 6/315 | 0 | 309 | 0 | 0 | 6/6 |
| 3 | all five | 18 | 18/18 | 18/315 | 0 | 297 | 0 | 0 | 6/6 |
| 5 | all five | 30 | 30/30 | 30/315 | 0 | 285 | 0 | 0 | 6/6 |
| 10 | all five | 60 | 59/60 | 59/315 | 1 | 256 | 0 | 0 | 5/6 |
| all | all five | 463 | 315/445 | 315/315 | 130 | 0 | 18 | 0 | — |

### Unchanged

Eligible definitions include 243 affected, 147 unaffected, 18 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 6 | 5/6 | 5/243 | 1 | 238 | 0 | 0 | 5/6 |
| 3 | all five | 18 | 16/18 | 16/243 | 2 | 227 | 0 | 0 | 5/6 |
| 5 | all five | 30 | 26/30 | 26/243 | 4 | 217 | 0 | 0 | 5/6 |
| 10 | all five | 60 | 48/58 | 48/243 | 10 | 195 | 2 | 0 | 3/6 |
| all | all five | 391 | 243/373 | 243/243 | 130 | 0 | 18 | 0 | — |

## fresh · 5 cases

### Whole head

Eligible definitions include 27 affected, 68 unaffected, 4 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 3 | 3/3 | 3/27 | 0 | 24 | 0 | 0 | 3/5 |
| 3 | all five | 9 | 9/9 | 9/27 | 0 | 18 | 0 | 0 | 3/5 |
| 5 | all five | 15 | 13/15 | 13/27 | 2 | 14 | 0 | 0 | 2/5 |
| 10 | all five | 26 | 19/26 | 19/27 | 7 | 8 | 0 | 0 | 0/5 |
| all | all five | 32 | 19/32 | 19/27 | 13 | 8 | 0 | 0 | — |

### Unchanged

Eligible definitions include 25 affected, 68 unaffected, 4 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 3 | 3/3 | 3/25 | 0 | 22 | 0 | 0 | 3/5 |
| 3 | all five | 9 | 7/9 | 7/25 | 2 | 18 | 0 | 0 | 2/5 |
| 5 | all five | 15 | 11/15 | 11/25 | 4 | 14 | 0 | 0 | 2/5 |
| 10 | all five | 26 | 17/26 | 17/25 | 9 | 8 | 0 | 0 | 0/5 |
| all | all five | 30 | 17/30 | 17/25 | 13 | 8 | 0 | 0 | — |

## authored · 266 cases

### Whole head

Eligible definitions include 76 affected, 57 unaffected, 310 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | shipped | 263 | 60/88 | 60/76 | 28 | 16 | 175 | 0 | 60/266 |
| 1 | http, companion | 259 | 61/82 | 61/76 | 21 | 15 | 177 | 0 | 61/266 |
| 1 | body, combined | 257 | 61/80 | 61/76 | 19 | 15 | 177 | 0 | 61/266 |
| 3 | shipped | 421 | 69/113 | 69/76 | 44 | 7 | 308 | 0 | 2/266 |
| 3 | http, companion | 415 | 71/107 | 71/76 | 36 | 5 | 308 | 0 | 3/266 |
| 3 | body, combined | 413 | 71/105 | 71/76 | 34 | 5 | 308 | 0 | 3/266 |
| 5 | shipped | 428 | 72/120 | 72/76 | 48 | 4 | 308 | 0 | 0/266 |
| 5 | http, companion | 422 | 74/114 | 74/76 | 40 | 2 | 308 | 0 | 1/266 |
| 5 | body, combined | 420 | 74/112 | 74/76 | 38 | 2 | 308 | 0 | 1/266 |
| 10 | shipped | 437 | 75/129 | 75/76 | 54 | 1 | 308 | 0 | 0/266 |
| 10 | http, companion | 430 | 76/122 | 76/76 | 46 | 0 | 308 | 0 | 0/266 |
| 10 | body, combined | 428 | 76/120 | 76/76 | 44 | 0 | 308 | 0 | 0/266 |
| all | shipped | 440 | 75/132 | 75/76 | 57 | 1 | 308 | 0 | — |
| all | http, companion | 433 | 76/125 | 76/76 | 49 | 0 | 308 | 0 | — |
| all | body, combined | 431 | 76/123 | 76/76 | 47 | 0 | 308 | 0 | — |

### Unchanged

Eligible definitions include 73 affected, 57 unaffected, 309 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | shipped | 259 | 57/85 | 57/73 | 28 | 16 | 174 | 0 | 57/266 |
| 1 | http, companion | 255 | 58/79 | 58/73 | 21 | 15 | 176 | 0 | 58/266 |
| 1 | body, combined | 253 | 58/77 | 58/73 | 19 | 15 | 176 | 0 | 58/266 |
| 3 | shipped | 417 | 66/110 | 66/73 | 44 | 7 | 307 | 0 | 2/266 |
| 3 | http, companion | 411 | 68/104 | 68/73 | 36 | 5 | 307 | 0 | 3/266 |
| 3 | body, combined | 409 | 68/102 | 68/73 | 34 | 5 | 307 | 0 | 3/266 |
| 5 | shipped | 424 | 69/117 | 69/73 | 48 | 4 | 307 | 0 | 0/266 |
| 5 | http, companion | 418 | 71/111 | 71/73 | 40 | 2 | 307 | 0 | 1/266 |
| 5 | body, combined | 416 | 71/109 | 71/73 | 38 | 2 | 307 | 0 | 1/266 |
| 10 | shipped | 433 | 72/126 | 72/73 | 54 | 1 | 307 | 0 | 0/266 |
| 10 | http, companion | 426 | 73/119 | 73/73 | 46 | 0 | 307 | 0 | 0/266 |
| 10 | body, combined | 424 | 73/117 | 73/73 | 44 | 0 | 307 | 0 | 0/266 |
| all | shipped | 436 | 72/129 | 72/73 | 57 | 1 | 307 | 0 | — |
| all | http, companion | 429 | 73/122 | 73/73 | 49 | 0 | 307 | 0 | — |
| all | body, combined | 427 | 73/120 | 73/73 | 47 | 0 | 307 | 0 | — |

## derived · 4 cases

### Whole head

Eligible definitions include 24 affected, 148 unaffected, 0 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | shipped | 4 | 0/4 | 0/24 | 4 | 24 | 0 | 0 | 0/4 |
| 1 | http, body, companion, combined | 4 | 2/4 | 2/24 | 2 | 22 | 0 | 0 | 2/4 |
| 3 | shipped | 12 | 0/12 | 0/24 | 12 | 24 | 0 | 0 | 0/4 |
| 3 | http, body, companion, combined | 12 | 4/12 | 4/24 | 8 | 20 | 0 | 0 | 0/4 |
| 5 | shipped | 20 | 2/20 | 2/24 | 18 | 22 | 0 | 0 | 0/4 |
| 5 | http, body, companion, combined | 20 | 4/20 | 4/24 | 16 | 20 | 0 | 0 | 0/4 |
| 10 | shipped | 40 | 5/40 | 5/24 | 35 | 19 | 0 | 0 | 0/4 |
| 10 | http, body, companion, combined | 40 | 6/40 | 6/24 | 34 | 18 | 0 | 0 | 0/4 |
| all | shipped | 144 | 24/144 | 24/24 | 120 | 0 | 0 | 0 | — |
| all | http, body, companion, combined | 140 | 24/140 | 24/24 | 116 | 0 | 0 | 0 | — |

### Unchanged

Eligible definitions include 24 affected, 148 unaffected, 0 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | shipped | 4 | 0/4 | 0/24 | 4 | 24 | 0 | 0 | 0/4 |
| 1 | http, body, companion, combined | 4 | 2/4 | 2/24 | 2 | 22 | 0 | 0 | 2/4 |
| 3 | shipped | 12 | 0/12 | 0/24 | 12 | 24 | 0 | 0 | 0/4 |
| 3 | http, body, companion, combined | 12 | 4/12 | 4/24 | 8 | 20 | 0 | 0 | 0/4 |
| 5 | shipped | 20 | 2/20 | 2/24 | 18 | 22 | 0 | 0 | 0/4 |
| 5 | http, body, companion, combined | 20 | 4/20 | 4/24 | 16 | 20 | 0 | 0 | 0/4 |
| 10 | shipped | 40 | 5/40 | 5/24 | 35 | 19 | 0 | 0 | 0/4 |
| 10 | http, body, companion, combined | 40 | 6/40 | 6/24 | 34 | 18 | 0 | 0 | 0/4 |
| all | shipped | 144 | 24/144 | 24/24 | 120 | 0 | 0 | 0 | — |
| all | http, body, companion, combined | 140 | 24/140 | 24/24 | 116 | 0 | 0 | 0 | — |

## control · 70 cases

### Whole head

Eligible definitions include 26 affected, 6 unaffected, 38 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | shipped | 66 | 25/31 | 25/26 | 6 | 1 | 35 | 0 | 25/70 |
| 1 | http, body, companion, combined | 64 | 26/29 | 26/26 | 3 | 0 | 35 | 0 | 26/70 |
| 3 | shipped | 66 | 25/31 | 25/26 | 6 | 1 | 35 | 0 | 0/70 |
| 3 | http, body, companion, combined | 64 | 26/29 | 26/26 | 3 | 0 | 35 | 0 | 0/70 |
| 5 | shipped | 66 | 25/31 | 25/26 | 6 | 1 | 35 | 0 | 0/70 |
| 5 | http, body, companion, combined | 64 | 26/29 | 26/26 | 3 | 0 | 35 | 0 | 0/70 |
| 10 | shipped | 66 | 25/31 | 25/26 | 6 | 1 | 35 | 0 | 0/70 |
| 10 | http, body, companion, combined | 64 | 26/29 | 26/26 | 3 | 0 | 35 | 0 | 0/70 |
| all | shipped | 66 | 25/31 | 25/26 | 6 | 1 | 35 | 0 | — |
| all | http, body, companion, combined | 64 | 26/29 | 26/26 | 3 | 0 | 35 | 0 | — |

### Unchanged

Eligible definitions include 21 affected, 6 unaffected, 38 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | shipped | 61 | 20/26 | 20/21 | 6 | 1 | 35 | 0 | 20/70 |
| 1 | http, body, companion, combined | 59 | 21/24 | 21/21 | 3 | 0 | 35 | 0 | 21/70 |
| 3 | shipped | 61 | 20/26 | 20/21 | 6 | 1 | 35 | 0 | 0/70 |
| 3 | http, body, companion, combined | 59 | 21/24 | 21/21 | 3 | 0 | 35 | 0 | 0/70 |
| 5 | shipped | 61 | 20/26 | 20/21 | 6 | 1 | 35 | 0 | 0/70 |
| 5 | http, body, companion, combined | 59 | 21/24 | 21/21 | 3 | 0 | 35 | 0 | 0/70 |
| 10 | shipped | 61 | 20/26 | 20/21 | 6 | 1 | 35 | 0 | 0/70 |
| 10 | http, body, companion, combined | 59 | 21/24 | 21/21 | 3 | 0 | 35 | 0 | 0/70 |
| all | shipped | 61 | 20/26 | 20/21 | 6 | 1 | 35 | 0 | — |
| all | http, body, companion, combined | 59 | 21/24 | 21/21 | 3 | 0 | 35 | 0 | — |

## group-a · 1 case

### Whole head

Eligible definitions include 34 affected, 0 unaffected, 0 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 1 | 1/1 | 1/34 | 0 | 33 | 0 | 0 | 1/1 |
| 3 | shipped | 1 | 1/1 | 1/34 | 0 | 33 | 0 | 0 | 0/1 |
| 3 | http, body, companion, combined | 3 | 3/3 | 3/34 | 0 | 31 | 0 | 0 | 1/1 |
| 5 | shipped | 1 | 1/1 | 1/34 | 0 | 33 | 0 | 0 | 0/1 |
| 5 | http, body, companion, combined | 5 | 5/5 | 5/34 | 0 | 29 | 0 | 0 | 1/1 |
| 10 | shipped | 1 | 1/1 | 1/34 | 0 | 33 | 0 | 0 | 0/1 |
| 10 | http, body, companion, combined | 10 | 10/10 | 10/34 | 0 | 24 | 0 | 0 | 1/1 |
| all | shipped | 1 | 1/1 | 1/34 | 0 | 33 | 0 | 0 | — |
| all | http, body, companion, combined | 32 | 32/32 | 32/34 | 0 | 2 | 0 | 0 | — |

### Unchanged

Eligible definitions include 33 affected, 0 unaffected, 0 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | shipped | 0 | — (0/0) | 0/33 | 0 | 33 | 0 | 0 | 0/1 |
| 1 | http, body, companion, combined | 1 | 1/1 | 1/33 | 0 | 32 | 0 | 0 | 1/1 |
| 3 | shipped | 0 | — (0/0) | 0/33 | 0 | 33 | 0 | 0 | 0/1 |
| 3 | http, body, companion, combined | 3 | 3/3 | 3/33 | 0 | 30 | 0 | 0 | 1/1 |
| 5 | shipped | 0 | — (0/0) | 0/33 | 0 | 33 | 0 | 0 | 0/1 |
| 5 | http, body, companion, combined | 5 | 5/5 | 5/33 | 0 | 28 | 0 | 0 | 1/1 |
| 10 | shipped | 0 | — (0/0) | 0/33 | 0 | 33 | 0 | 0 | 0/1 |
| 10 | http, body, companion, combined | 10 | 10/10 | 10/33 | 0 | 23 | 0 | 0 | 1/1 |
| all | shipped | 0 | — (0/0) | 0/33 | 0 | 33 | 0 | 0 | — |
| all | http, body, companion, combined | 31 | 31/31 | 31/33 | 0 | 2 | 0 | 0 | — |

## group-b · 1 case

### Whole head

Eligible definitions include 56 affected, 7 unaffected, 0 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 1 | 1/1 | 1/56 | 0 | 55 | 0 | 0 | 1/1 |
| 3 | all five | 3 | 3/3 | 3/56 | 0 | 53 | 0 | 0 | 1/1 |
| 5 | all five | 5 | 5/5 | 5/56 | 0 | 51 | 0 | 0 | 1/1 |
| 10 | all five | 10 | 10/10 | 10/56 | 0 | 46 | 0 | 0 | 1/1 |
| all | shipped | 63 | 56/63 | 56/56 | 7 | 0 | 0 | 0 | — |
| all | http, body, companion, combined | 56 | 56/56 | 56/56 | 0 | 0 | 0 | 0 | — |

### Unchanged

Eligible definitions include 50 affected, 7 unaffected, 0 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 1 | 1/1 | 1/50 | 0 | 49 | 0 | 0 | 1/1 |
| 3 | all five | 3 | 3/3 | 3/50 | 0 | 47 | 0 | 0 | 1/1 |
| 5 | all five | 5 | 5/5 | 5/50 | 0 | 45 | 0 | 0 | 1/1 |
| 10 | all five | 10 | 10/10 | 10/50 | 0 | 40 | 0 | 0 | 1/1 |
| all | shipped | 57 | 50/57 | 50/50 | 7 | 0 | 0 | 0 | — |
| all | http, body, companion, combined | 50 | 50/50 | 50/50 | 0 | 0 | 0 | 0 | — |

## stage-a · 4 cases

### Whole head

Eligible definitions include 165 affected, 33 unaffected, 0 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 4 | 4/4 | 4/165 | 0 | 161 | 0 | 0 | 4/4 |
| 3 | all five | 12 | 12/12 | 12/165 | 0 | 153 | 0 | 0 | 4/4 |
| 5 | all five | 18 | 18/18 | 18/165 | 0 | 147 | 0 | 0 | 3/4 |
| 10 | all five | 33 | 33/33 | 33/165 | 0 | 132 | 0 | 0 | 3/4 |
| all | all five | 198 | 165/198 | 165/165 | 33 | 0 | 0 | 0 | — |

### Unchanged

Eligible definitions include 98 affected, 33 unaffected, 0 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 4 | 4/4 | 4/98 | 0 | 94 | 0 | 0 | 4/4 |
| 3 | all five | 12 | 10/12 | 10/98 | 2 | 88 | 0 | 0 | 3/4 |
| 5 | all five | 18 | 14/18 | 14/98 | 4 | 84 | 0 | 0 | 2/4 |
| 10 | all five | 33 | 25/33 | 25/98 | 8 | 73 | 0 | 0 | 2/4 |
| all | all five | 131 | 98/131 | 98/98 | 33 | 0 | 0 | 0 | — |

## response-control · 24 cases

### Whole head

Eligible definitions include 13 affected, 9 unaffected, 2 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | 13/24 |
| 3 | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | 0/24 |
| 5 | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | 0/24 |
| 10 | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | 0/24 |
| all | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | — |

### Unchanged

Eligible definitions include 13 affected, 9 unaffected, 2 uncertain and 0 unclassified.

| K | Arms | Picks | Precision | Recall | FP | FN | U | ? | Saturated |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | 13/24 |
| 3 | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | 0/24 |
| 5 | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | 0/24 |
| 10 | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | 0/24 |
| all | all five | 24 | 13/22 | 13/13 | 9 | 0 | 2 | 0 | — |

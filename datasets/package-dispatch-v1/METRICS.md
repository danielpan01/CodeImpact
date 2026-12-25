# Budget results by population

The [first report](first-result.json) retains every order. The
[comparison guide](GUIDE.md) shows how to retrieve individual IDs,
first affected rank, precision, recall, picks, misses and all six
reference comparisons for each slice at every cutoff. There are
39,500 scored views and 94,800 comparisons across 395 cases.
All labels are drafts. Only the three cases in **fresh** were held out.

## What changed against scope

Only Persian and Filetype gained selections. Both previously returned
empty lists. At K = 1, 3, 5, 10 and all, Persian adds 1, 3, 5, 5, 5
affected picks. Filetype adds 1, 3, 3, 3, 3. The [Persian table](EXPORTS.md)
and [Filetype table](REGISTRY.md) give all eight IDs in append order.
These statements hold in both pools. No existing ID changed rank,
no draft false positive was removed or added, and no protected pick
was displaced. The improved precision fraction comes from the added
affected picks. There was no case-level precision win over scope.
Formatter diagnostics explain 14 paths without changing membership,
order or witness kind. All eight new selections have resolved bilateral
call evidence. No existing evidence was upgraded by these slices.

## Comparison with earlier orders

Each row compares combined to one reference across all populations.
Gain and loss counts are case × pool × cutoff cells. Affected substitutions
count capped cells where at least one earlier affected ID leaves the
budget, even if the total affected count stays level or increases.
These are inherited differences. The machine-readable tables expose
the IDs under `affected_lost` for each cell. Precision wins here count
case × pool observations at all, with all prior affected picks preserved.
Uncapped protected losses include uncertain and unclassified picks.

| Reference | Gains | Count losses | Substitutions | Precision wins | Protected losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| shipped | 86 | 0 | 45 | 34 | 0 |
| async | 40 | 0 | 14 | 16 | 0 |
| policy | 39 | 0 | 14 | 16 | 0 |
| transfer | 24 | 0 | 19 | 10 | 0 |
| http | 20 | 0 | 0 | 8 | 0 |
| scope | 20 | 0 | 0 | 0 | 0 |

## How to read the tables

Each cell gives **precision · recall · saturated cases**. Ratios use
micro counts. The numerator is affected picks. The two denominators
are classified picks and all eligible affected definitions. A dash
means undefined. A cutoff saturates when all K picks are affected.
Uncapped results have no saturation condition. Whole head includes
direct edits. Unchanged removes them before applying K. The last
column gives uncertain and unclassified picks for each cutoff in
order. These use slots and enter neither denominator. Arms grouped
in a row have identical orders in every case of the population.

Historical projects can occur more than once. Keep regression,
authored controls, earlier validation rounds and the new sample
separate. The aggregate `improved`, `tied` and `regressed` counters
in the raw receipt use transfer as their baseline. The release gate
uses all six references simultaneously.

### scope-sample · 5 cases

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | shipped, async, policy, transfer, http, scope, formatter | 3/3 · 3/27 · 3 | 9/9 · 9/27 · 3 | 13/15 · 13/27 · 2 | 19/26 · 19/27 · 0 | 19/32 · 19/27 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| whole head | exports | 4/4 · 4/27 · 4 | 12/12 · 12/27 · 4 | 18/20 · 18/27 · 3 | 24/31 · 24/27 · 0 | 24/37 · 24/27 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| whole head | registry | 4/4 · 4/27 · 4 | 12/12 · 12/27 · 4 | 16/18 · 16/27 · 2 | 22/29 · 22/27 · 0 | 22/35 · 22/27 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| whole head | combined | 5/5 · 5/27 · 5 | 15/15 · 15/27 · 5 | 21/23 · 21/27 · 3 | 27/34 · 27/27 · 0 | 27/40 · 27/27 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | shipped, async, policy, transfer, http, scope, formatter | 3/3 · 3/25 · 3 | 7/9 · 7/25 · 2 | 11/15 · 11/25 · 2 | 17/26 · 17/25 · 0 | 17/30 · 17/25 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | exports | 4/4 · 4/25 · 4 | 10/12 · 10/25 · 3 | 16/20 · 16/25 · 3 | 22/31 · 22/25 · 0 | 22/35 · 22/25 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | registry | 4/4 · 4/25 · 4 | 10/12 · 10/25 · 3 | 14/18 · 14/25 · 2 | 20/29 · 20/25 · 0 | 20/33 · 20/25 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | combined | 5/5 · 5/25 · 5 | 13/15 · 13/25 · 4 | 19/23 · 19/25 · 3 | 25/34 · 25/25 · 0 | 25/38 · 25/25 | 0/0, 0/0, 0/0, 0/0, 0/0 |

### fresh · 3 cases

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | all ten | 2/3 · 2/16 · 2 | 5/9 · 5/16 · 1 | 8/13 · 8/16 · 1 | 14/19 · 14/16 · 0 | 14/19 · 14/16 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | all ten | 2/3 · 2/16 · 2 | 5/9 · 5/16 · 1 | 8/13 · 8/16 · 1 | 14/19 · 14/16 · 0 | 14/19 · 14/16 | 0/0, 0/0, 0/0, 0/0, 0/0 |

### regression · 11 cases

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | shipped | 7/11 · 7/166 · 7 | 22/32 · 22/166 · 6 | 35/53 · 35/166 · 6 | 67/105 · 67/166 · 3 | 166/324 · 166/166 | 0/0, 1/0, 2/0, 5/0, 5/0 |
| whole head | async | 9/11 · 9/166 · 9 | 25/32 · 25/166 · 7 | 39/53 · 39/166 · 7 | 72/105 · 72/166 · 3 | 166/324 · 166/166 | 0/0, 1/0, 2/0, 5/0, 5/0 |
| whole head | policy | 9/11 · 9/166 · 9 | 25/32 · 25/166 · 7 | 39/53 · 39/166 · 7 | 72/105 · 72/166 · 3 | 166/324 · 166/166 | 0/0, 1/0, 2/0, 5/0, 5/0 |
| whole head | transfer | 9/11 · 9/166 · 9 | 25/32 · 25/166 · 7 | 39/53 · 39/166 · 7 | 72/105 · 72/166 · 3 | 166/324 · 166/166 | 0/0, 1/0, 2/0, 5/0, 5/0 |
| whole head | http | 9/11 · 9/166 · 9 | 25/32 · 25/166 · 7 | 39/53 · 39/166 · 7 | 72/105 · 72/166 · 3 | 166/324 · 166/166 | 0/0, 1/0, 2/0, 5/0, 5/0 |
| whole head | scope, exports, registry, formatter, combined | 9/11 · 9/166 · 9 | 25/32 · 25/166 · 7 | 39/53 · 39/166 · 7 | 72/105 · 72/166 · 3 | 166/308 · 166/166 | 0/0, 1/0, 2/0, 5/0, 5/0 |
| unchanged | shipped | 6/10 · 6/161 · 6 | 20/31 · 20/161 · 6 | 33/52 · 33/161 · 5 | 64/103 · 64/161 · 3 | 161/319 · 161/161 | 1/0, 2/0, 3/0, 5/0, 5/0 |
| unchanged | async | 8/10 · 8/161 · 8 | 23/31 · 23/161 · 7 | 37/52 · 37/161 · 6 | 69/103 · 69/161 · 3 | 161/319 · 161/161 | 1/0, 2/0, 3/0, 5/0, 5/0 |
| unchanged | policy | 8/10 · 8/161 · 8 | 23/31 · 23/161 · 7 | 38/52 · 38/161 · 7 | 69/103 · 69/161 · 3 | 161/319 · 161/161 | 1/0, 2/0, 3/0, 5/0, 5/0 |
| unchanged | transfer | 8/10 · 8/161 · 8 | 23/31 · 23/161 · 7 | 38/52 · 38/161 · 7 | 69/103 · 69/161 · 3 | 161/319 · 161/161 | 1/0, 2/0, 3/0, 5/0, 5/0 |
| unchanged | http | 8/10 · 8/161 · 8 | 23/31 · 23/161 · 7 | 38/52 · 38/161 · 7 | 69/103 · 69/161 · 3 | 161/319 · 161/161 | 1/0, 2/0, 3/0, 5/0, 5/0 |
| unchanged | scope, exports, registry, formatter, combined | 8/10 · 8/161 · 8 | 23/31 · 23/161 · 7 | 38/52 · 38/161 · 7 | 69/103 · 69/161 · 3 | 161/303 · 161/161 | 1/0, 2/0, 3/0, 5/0, 5/0 |

### derived · 4 cases

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | shipped | 0/4 · 0/24 · 0 | 0/12 · 0/24 · 0 | 2/20 · 2/24 · 0 | 5/40 · 5/24 · 0 | 24/144 · 24/24 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| whole head | async, policy, transfer, http, scope, exports, registry, formatter, combined | 2/4 · 2/24 · 2 | 4/12 · 4/24 · 0 | 4/20 · 4/24 · 0 | 6/40 · 6/24 · 0 | 24/140 · 24/24 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | shipped | 0/4 · 0/24 · 0 | 0/12 · 0/24 · 0 | 2/20 · 2/24 · 0 | 5/40 · 5/24 · 0 | 24/144 · 24/24 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | async, policy, transfer, http, scope, exports, registry, formatter, combined | 2/4 · 2/24 · 2 | 4/12 · 4/24 · 0 | 4/20 · 4/24 · 0 | 6/40 · 6/24 · 0 | 24/140 · 24/24 | 0/0, 0/0, 0/0, 0/0, 0/0 |

### stage-b · 6 cases

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | shipped, async, policy, transfer | 6/6 · 6/315 · 6 | 18/18 · 18/315 · 6 | 30/30 · 30/315 · 6 | 59/60 · 59/315 · 5 | 315/445 · 315/315 | 0/0, 0/0, 0/0, 0/0, 18/0 |
| whole head | http, scope, exports, registry, formatter, combined | 6/6 · 6/315 · 6 | 18/18 · 18/315 · 6 | 30/30 · 30/315 · 6 | 59/60 · 59/315 · 5 | 315/445 · 315/315 | 0/0, 0/0, 0/0, 0/0, 18/0 |
| unchanged | shipped, async, policy, transfer | 5/6 · 5/243 · 5 | 16/18 · 16/243 · 5 | 26/30 · 26/243 · 5 | 48/58 · 48/243 · 3 | 243/373 · 243/243 | 0/0, 0/0, 0/0, 2/0, 18/0 |
| unchanged | http, scope, exports, registry, formatter, combined | 5/6 · 5/243 · 5 | 16/18 · 16/243 · 5 | 26/30 · 26/243 · 5 | 48/58 · 48/243 · 3 | 243/373 · 243/243 | 0/0, 0/0, 0/0, 2/0, 18/0 |

### stage-a · 4 cases

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | all ten | 4/4 · 4/165 · 4 | 12/12 · 12/165 · 4 | 18/18 · 18/165 · 3 | 33/33 · 33/165 · 3 | 165/198 · 165/165 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | all ten | 4/4 · 4/98 · 4 | 10/12 · 10/98 · 3 | 14/18 · 14/98 · 2 | 25/33 · 25/98 · 2 | 98/131 · 98/98 | 0/0, 0/0, 0/0, 0/0, 0/0 |

### group-a · 1 case

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | shipped, async, policy | 1/1 · 1/34 · 1 | 1/1 · 1/34 · 0 | 1/1 · 1/34 · 0 | 1/1 · 1/34 · 0 | 1/1 · 1/34 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| whole head | transfer | 1/1 · 1/34 · 1 | 3/3 · 3/34 · 1 | 5/5 · 5/34 · 1 | 7/7 · 7/34 · 0 | 7/7 · 7/34 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| whole head | http, scope, exports, registry, formatter, combined | 1/1 · 1/34 · 1 | 3/3 · 3/34 · 1 | 5/5 · 5/34 · 1 | 10/10 · 10/34 · 1 | 32/32 · 32/34 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | shipped, async, policy | — · 0/33 · 0 | — · 0/33 · 0 | — · 0/33 · 0 | — · 0/33 · 0 | — · 0/33 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | transfer | 1/1 · 1/33 · 1 | 3/3 · 3/33 · 1 | 5/5 · 5/33 · 1 | 6/6 · 6/33 · 0 | 6/6 · 6/33 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | http, scope, exports, registry, formatter, combined | 1/1 · 1/33 · 1 | 3/3 · 3/33 · 1 | 5/5 · 5/33 · 1 | 10/10 · 10/33 · 1 | 31/31 · 31/33 | 0/0, 0/0, 0/0, 0/0, 0/0 |

### group-b · 1 case

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | shipped, async, policy, transfer | 1/1 · 1/56 · 1 | 3/3 · 3/56 · 1 | 5/5 · 5/56 · 1 | 10/10 · 10/56 · 1 | 56/63 · 56/56 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| whole head | http, scope, exports, registry, formatter, combined | 1/1 · 1/56 · 1 | 3/3 · 3/56 · 1 | 5/5 · 5/56 · 1 | 10/10 · 10/56 · 1 | 56/56 · 56/56 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | shipped, async, policy, transfer | 1/1 · 1/50 · 1 | 3/3 · 3/50 · 1 | 5/5 · 5/50 · 1 | 10/10 · 10/50 · 1 | 50/57 · 50/50 | 0/0, 0/0, 0/0, 0/0, 0/0 |
| unchanged | http, scope, exports, registry, formatter, combined | 1/1 · 1/50 · 1 | 3/3 · 3/50 · 1 | 5/5 · 5/50 · 1 | 10/10 · 10/50 · 1 | 50/50 · 50/50 | 0/0, 0/0, 0/0, 0/0, 0/0 |

### response-control · 24 cases

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | all ten | 13/22 · 13/13 · 13 | 13/22 · 13/13 · 0 | 13/22 · 13/13 · 0 | 13/22 · 13/13 · 0 | 13/22 · 13/13 | 2/0, 2/0, 2/0, 2/0, 2/0 |
| unchanged | all ten | 13/22 · 13/13 · 13 | 13/22 · 13/13 · 0 | 13/22 · 13/13 · 0 | 13/22 · 13/13 · 0 | 13/22 · 13/13 | 2/0, 2/0, 2/0, 2/0, 2/0 |

### control · 70 cases

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | shipped, async, policy | 25/31 · 25/26 · 25 | 25/31 · 25/26 · 0 | 25/31 · 25/26 · 0 | 25/31 · 25/26 · 0 | 25/31 · 25/26 | 35/0, 35/0, 35/0, 35/0, 35/0 |
| whole head | transfer, http, scope, exports, registry, formatter, combined | 26/29 · 26/26 · 26 | 26/29 · 26/26 · 0 | 26/29 · 26/26 · 0 | 26/29 · 26/26 · 0 | 26/29 · 26/26 | 35/0, 35/0, 35/0, 35/0, 35/0 |
| unchanged | shipped, async, policy | 20/26 · 20/21 · 20 | 20/26 · 20/21 · 0 | 20/26 · 20/21 · 0 | 20/26 · 20/21 · 0 | 20/26 · 20/21 | 35/0, 35/0, 35/0, 35/0, 35/0 |
| unchanged | transfer, http, scope, exports, registry, formatter, combined | 21/24 · 21/21 · 21 | 21/24 · 21/21 · 0 | 21/24 · 21/21 · 0 | 21/24 · 21/21 · 0 | 21/24 · 21/21 | 35/0, 35/0, 35/0, 35/0, 35/0 |

### authored · 266 cases

| Pool | Arms | 1 | 3 | 5 | 10 | All | Uncertain/unclassified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whole head | shipped | 60/88 · 60/76 · 60 | 69/113 · 69/76 · 2 | 72/120 · 72/76 · 0 | 75/129 · 75/76 · 0 | 75/132 · 75/76 | 175/0, 308/0, 308/0, 308/0, 308/0 |
| whole head | async, policy, transfer, http | 61/82 · 61/76 · 61 | 71/107 · 71/76 · 3 | 74/114 · 74/76 · 1 | 76/122 · 76/76 · 0 | 76/125 · 76/76 | 177/0, 308/0, 308/0, 308/0, 308/0 |
| whole head | scope, exports, registry, formatter, combined | 61/80 · 61/76 · 61 | 71/105 · 71/76 · 3 | 74/112 · 74/76 · 1 | 76/120 · 76/76 · 0 | 76/123 · 76/76 | 177/0, 308/0, 308/0, 308/0, 308/0 |
| unchanged | shipped | 57/85 · 57/73 · 57 | 66/110 · 66/73 · 2 | 69/117 · 69/73 · 0 | 72/126 · 72/73 · 0 | 72/129 · 72/73 | 174/0, 307/0, 307/0, 307/0, 307/0 |
| unchanged | async, policy, transfer, http | 58/79 · 58/73 · 58 | 68/104 · 68/73 · 3 | 71/111 · 71/73 · 1 | 73/119 · 73/73 · 0 | 73/122 · 73/73 | 176/0, 307/0, 307/0, 307/0, 307/0 |
| unchanged | scope, exports, registry, formatter, combined | 58/77 · 58/73 · 58 | 68/102 · 68/73 · 3 | 71/109 · 71/73 · 1 | 73/117 · 73/73 · 0 | 73/120 · 73/73 | 176/0, 307/0, 307/0, 307/0, 307/0 |

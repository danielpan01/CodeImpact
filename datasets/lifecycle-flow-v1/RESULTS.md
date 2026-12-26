# Recorded comparisons

Each row sums counts across changes after applying the population and per-case budget. P, R, F1 and reduction are percentages. An en dash means undefined. U counts selected uncertain definitions and ? counts selected unclassified definitions. Both consume slots. The classified denominators are TP + FP for precision and TP + FN for recall. Reduction compares all selected with all eligible tests. Source judgments are drafts.

The [ID ledger](CHANGES.md) distinguishes a recovered affected caller, a change in review order and a proven bypass. [Commands](COMMANDS.md) reproduce the exact orders, paths, rank changes and denominators.

## All development

426 changes. Uncapped results follow.

| Pool | Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 2175 | 1051 | 741 | 122 | 433 | 383 | 0 | 58.65 | 89.60 | 70.89 | 20.74 |
| whole_head | receivers | 2175 | 1113 | 679 | 60 | 495 | 383 | 0 | 62.11 | 94.88 | 75.08 | 20.74 |
| whole_head | semantic | 2066 | 1115 | 568 | 58 | 606 | 383 | 0 | 66.25 | 95.06 | 78.08 | 24.71 |
| whole_head | source | 2056 | 1124 | 549 | 49 | 625 | 383 | 0 | 67.18 | 95.82 | 78.99 | 25.07 |
| whole_head | combined | 2096 | 1164 | 549 | 9 | 625 | 383 | 0 | 67.95 | 99.23 | 80.67 | 23.62 |
| unchanged | shipped | 2002 | 879 | 741 | 122 | 433 | 382 | 0 | 54.26 | 87.81 | 67.07 | 22.13 |
| unchanged | receivers | 2002 | 941 | 679 | 60 | 495 | 382 | 0 | 58.09 | 94.01 | 71.80 | 22.13 |
| unchanged | semantic | 1893 | 943 | 568 | 58 | 606 | 382 | 0 | 62.41 | 94.21 | 75.08 | 26.37 |
| unchanged | source | 1883 | 952 | 549 | 49 | 625 | 382 | 0 | 63.42 | 95.10 | 76.10 | 26.76 |
| unchanged | combined | 1923 | 992 | 549 | 9 | 625 | 382 | 0 | 64.37 | 99.10 | 78.05 | 25.20 |

The fixed-budget cells show affected picks / eligible affected, followed by the number of saturated case budgets in parentheses. A saturated budget has an affected pick in every slot.

| Pool | K | shipped | receivers | semantic | source | combined |
| --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 143/1173 (143) | 155/1173 (155) | 155/1173 (155) | 157/1173 (157) | 157/1173 (157) |
| whole_head | 3 | 226/1173 (31) | 253/1173 (39) | 256/1173 (40) | 260/1173 (41) | 260/1173 (41) |
| whole_head | 5 | 286/1173 (23) | 323/1173 (30) | 325/1173 (31) | 334/1173 (33) | 336/1173 (34) |
| whole_head | 10 | 420/1173 (13) | 465/1173 (15) | 467/1173 (16) | 481/1173 (17) | 488/1173 (18) |
| unchanged | 1 | 129/1001 (129) | 142/1001 (142) | 144/1001 (144) | 146/1001 (146) | 146/1001 (146) |
| unchanged | 3 | 202/1001 (26) | 230/1001 (34) | 234/1001 (36) | 238/1001 (37) | 239/1001 (38) |
| unchanged | 5 | 259/1001 (20) | 298/1001 (28) | 300/1001 (29) | 309/1001 (31) | 312/1001 (32) |
| unchanged | 10 | 380/1001 (10) | 426/1001 (12) | 428/1001 (13) | 442/1001 (14) | 450/1001 (15) |

### Project sensitivity

One vote per project with a defined ratio. Each macro entry gives percent and the number of contributing projects. The final columns show minimum and maximum micro ratios after dropping each project in turn. Synthetic controls and derived observations participate only in the full case-micro comparison.

| Pool | Engine | Macro P | Macro R | Macro F1 | P range | R range |
| --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 62.81 (52) | 79.57 (58) | 67.75 (51) | 60.19–64.50 | 87.37–91.74 |
| whole_head | receivers | 70.97 (56) | 90.05 (58) | 76.51 (55) | 63.85–68.06 | 93.68–97.78 |
| whole_head | semantic | 74.61 (56) | 90.15 (58) | 79.58 (55) | 69.42–73.89 | 93.89–97.99 |
| whole_head | source | 77.61 (57) | 94.56 (58) | 83.37 (56) | 70.67–75.15 | 94.84–98.89 |
| whole_head | combined | 77.61 (57) | 96.26 (58) | 84.97 (56) | 71.56–75.90 | 99.05–99.51 |
| unchanged | shipped | 59.96 (51) | 78.60 (58) | 66.64 (50) | 55.48–59.82 | 84.77–90.12 |
| unchanged | receivers | 69.24 (56) | 89.99 (58) | 74.71 (55) | 59.72–63.90 | 92.39–97.35 |
| unchanged | semantic | 73.17 (56) | 90.09 (58) | 78.21 (55) | 65.77–70.17 | 92.64–97.59 |
| unchanged | source | 76.10 (57) | 94.51 (58) | 81.88 (56) | 67.18–71.58 | 93.78–98.67 |
| unchanged | combined | 76.10 (57) | 96.25 (58) | 83.55 (56) | 68.33–72.55 | 98.86–99.42 |

### Unchanged, uncapped by project

Cells give TP / FP / FN / TN. The JSON audit includes the other cutoffs and whole-head tables.

| Project | shipped | receivers | semantic | source | combined |
| --- | --- | --- | --- | --- | --- |
| Akshay-Sonare/dagflow | 46 / 16 / 0 / 0 | 46 / 16 / 0 / 0 | 46 / 16 / 0 / 0 | 46 / 16 / 0 / 0 | 46 / 16 / 0 / 0 |
| AndrewSpittlemeister/bytechomp | 3 / 17 / 0 / 28 | 3 / 17 / 0 / 28 | 3 / 17 / 0 / 28 | 3 / 0 / 0 / 45 | 3 / 0 / 0 / 45 |
| AzisK/readsql | 2 / 2 / 0 / 13 | 2 / 0 / 0 / 15 | 2 / 0 / 0 / 15 | 2 / 0 / 0 / 15 | 2 / 0 / 0 / 15 |
| CITGuru/PyInquirer | 0 / 0 / 1 / 22 | 0 / 0 / 1 / 22 | 0 / 0 / 1 / 22 | 0 / 0 / 1 / 22 | 0 / 0 / 1 / 22 |
| Dineshkarthik/telegram_media_downloader | 8 / 3 / 0 / 20 | 8 / 3 / 0 / 20 | 8 / 3 / 0 / 20 | 8 / 3 / 0 / 20 | 8 / 3 / 0 / 20 |
| OleksandrZhydyk/FastAPI-SQLAlchemy-Filters | 19 / 3 / 4 / 0 | 19 / 3 / 4 / 0 | 19 / 3 / 4 / 0 | 19 / 3 / 4 / 0 | 19 / 3 / 4 / 0 |
| arshadkazmi42/currency-symbols | 7 / 0 / 0 / 0 | 7 / 0 / 0 / 0 | 7 / 0 / 0 / 0 | 7 / 0 / 0 / 0 | 7 / 0 / 0 / 0 |
| borntyping/python-colorlog | 1 / 13 / 0 / 17 | 1 / 13 / 0 / 17 | 1 / 13 / 0 / 17 | 1 / 13 / 0 / 17 | 1 / 13 / 0 / 17 |
| byBenPuls/robokassa | 3 / 0 / 4 / 23 | 3 / 0 / 4 / 23 | 3 / 0 / 4 / 23 | 7 / 0 / 0 / 23 | 7 / 0 / 0 / 23 |
| chireiden/python-ass | 1 / 0 / 0 / 9 | 1 / 0 / 0 / 9 | 1 / 0 / 0 / 9 | 1 / 0 / 0 / 9 | 1 / 0 / 0 / 9 |
| chrisdoherty4/python-case-converter | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 |
| cjrh/aiorun | 2 / 0 / 0 / 12 | 2 / 0 / 0 / 12 | 2 / 0 / 0 / 12 | 2 / 0 / 0 / 12 | 2 / 0 / 0 / 12 |
| davidmogar/cucco | 1 / 2 / 2 / 16 | 3 / 2 / 0 / 16 | 3 / 2 / 0 / 16 | 3 / 2 / 0 / 16 | 3 / 2 / 0 / 16 |
| davisd/python-scriptures | 7 / 0 / 0 / 7 | 7 / 0 / 0 / 7 | 7 / 0 / 0 / 7 | 7 / 0 / 0 / 7 | 7 / 0 / 0 / 7 |
| evilmarty/safari-bookmarks-cli | 11 / 22 / 0 / 5 | 11 / 22 / 0 / 5 | 11 / 22 / 0 / 5 | 11 / 9 / 0 / 18 | 11 / 9 / 0 / 18 |
| ferinazumaDEV/politeclient | 49 / 36 / 0 / 0 | 49 / 36 / 0 / 0 | 49 / 36 / 0 / 0 | 49 / 36 / 0 / 0 | 49 / 36 / 0 / 0 |
| flavors/django-graphql-extensions | 5 / 0 / 0 / 17 | 5 / 0 / 0 / 17 | 5 / 0 / 0 / 17 | 5 / 0 / 0 / 17 | 5 / 0 / 0 / 17 |
| florianmahner/tomlparse | 6 / 4 / 0 / 0 | 6 / 0 / 0 / 4 | 6 / 0 / 0 / 4 | 6 / 0 / 0 / 4 | 6 / 0 / 0 / 4 |
| googlemaps/google-maps-services-python | 82 / 13 / 0 / 0 | 82 / 13 / 0 / 0 | 82 / 13 / 0 / 0 | 82 / 13 / 0 / 0 | 82 / 13 / 0 / 0 |
| h2non/filetype.py | 0 / 0 / 3 / 36 | 3 / 0 / 0 / 36 | 3 / 0 / 0 / 36 | 3 / 0 / 0 / 36 | 3 / 0 / 0 / 36 |
| h2non/riprova | 9 / 47 / 0 / 0 | 9 / 47 / 0 / 0 | 9 / 6 / 0 / 41 | 9 / 6 / 0 / 41 | 9 / 6 / 0 / 41 |
| hackebrot/poyo | 2 / 4 / 0 / 18 | 2 / 0 / 0 / 22 | 2 / 0 / 0 / 22 | 2 / 0 / 0 / 22 | 2 / 0 / 0 / 22 |
| hedimanai-pro/toolops | 34 / 2 / 0 / 4 | 34 / 2 / 0 / 4 | 34 / 2 / 0 / 4 | 34 / 2 / 0 / 4 | 34 / 2 / 0 / 4 |
| hukkin/tomli | 0 / 13 / 0 / 0 | 0 / 13 / 0 / 0 | 0 / 13 / 0 / 0 | 0 / 13 / 0 / 0 | 0 / 13 / 0 / 0 |
| hukkin/tomli-w | 41 / 23 / 0 / 0 | 41 / 23 / 0 / 0 | 41 / 2 / 0 / 21 | 41 / 2 / 0 / 21 | 41 / 2 / 0 / 21 |
| hunyadi/pyopenapi | 0 / 0 / 4 / 1 | 0 / 0 / 4 / 1 | 0 / 0 / 4 / 1 | 0 / 0 / 4 / 1 | 0 / 0 / 4 / 1 |
| idlesign/torrentool | 0 / 6 / 1 / 8 | 1 / 6 / 0 / 8 | 1 / 1 / 0 / 13 | 1 / 1 / 0 / 13 | 1 / 1 / 0 / 13 |
| inyutin/aiohttp_retry | 0 / 0 / 33 / 0 | 31 / 0 / 2 / 0 | 33 / 0 / 0 / 0 | 31 / 0 / 2 / 0 | 33 / 0 / 0 / 0 |
| jamesscottbrown/pyyed | 1 / 0 / 0 / 8 | 1 / 0 / 0 / 8 | 1 / 0 / 0 / 8 | 1 / 0 / 0 / 8 | 1 / 0 / 0 / 8 |
| jfilter/split-folders | 0 / 0 / 8 / 10 | 8 / 0 / 0 / 10 | 8 / 0 / 0 / 10 | 8 / 0 / 0 / 10 | 8 / 0 / 0 / 10 |
| jllorencetti/pytest-deadfixtures | 22 / 5 / 0 / 0 | 22 / 5 / 0 / 0 | 22 / 5 / 0 / 0 | 22 / 5 / 0 / 0 | 22 / 5 / 0 / 0 |
| kaelzhang/python-aioretry | 7 / 4 / 0 / 0 | 7 / 4 / 0 / 0 | 7 / 4 / 0 / 0 | 7 / 4 / 0 / 0 | 7 / 4 / 0 / 0 |
| life4/vaa | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 |
| litl/backoff | 80 / 27 / 0 / 9 | 80 / 14 / 0 / 22 | 80 / 14 / 0 / 22 | 80 / 14 / 0 / 22 | 80 / 14 / 0 / 22 |
| melihcolpan/reqstorm | 34 / 0 / 0 / 0 | 34 / 0 / 0 / 0 | 34 / 0 / 0 / 0 | 34 / 0 / 0 / 0 | 34 / 0 / 0 / 0 |
| microsoft/localizationkit | 1 / 12 / 0 / 0 | 1 / 0 / 0 / 12 | 1 / 0 / 0 / 12 | 1 / 0 / 0 / 12 | 1 / 0 / 0 / 12 |
| modern-python/db-retry | 12 / 17 / 0 / 13 | 12 / 17 / 0 / 13 | 12 / 17 / 0 / 13 | 12 / 17 / 0 / 13 | 12 / 17 / 0 / 13 |
| nginxinc/crossplane | 34 / 0 / 0 / 10 | 34 / 0 / 0 / 10 | 34 / 0 / 0 / 10 | 34 / 0 / 0 / 10 | 34 / 0 / 0 / 10 |
| numirias/pytest-json-report | 2 / 0 / 38 / 3 | 2 / 0 / 38 / 3 | 2 / 0 / 38 / 3 | 2 / 0 / 38 / 3 | 40 / 0 / 0 / 3 |
| pgnikolov/resilient-http | 3 / 0 / 0 / 0 | 3 / 0 / 0 / 0 | 3 / 0 / 0 / 0 | 3 / 0 / 0 / 0 | 3 / 0 / 0 / 0 |
| phillipdupuis/pydantic-to-typescript | 6 / 3 / 0 / 0 | 6 / 3 / 0 / 0 | 6 / 3 / 0 / 0 | 6 / 3 / 0 / 0 | 6 / 3 / 0 / 0 |
| podio/valideer | 10 / 52 / 0 / 0 | 10 / 52 / 0 / 0 | 10 / 52 / 0 / 0 | 10 / 52 / 0 / 0 | 10 / 52 / 0 / 0 |
| promplate/partial-json-parser | 0 / 0 / 10 / 1 | 10 / 0 / 0 / 1 | 10 / 0 / 0 / 1 | 10 / 0 / 0 / 1 | 10 / 0 / 0 / 1 |
| pudo/normality | 6 / 3 / 0 / 17 | 6 / 3 / 0 / 17 | 6 / 3 / 0 / 17 | 6 / 3 / 0 / 17 | 6 / 3 / 0 / 17 |
| python-humanize/humanize | 12 / 31 / 0 / 0 | 12 / 31 / 0 / 0 | 12 / 31 / 0 / 0 | 12 / 31 / 0 / 0 | 12 / 31 / 0 / 0 |
| remigermain/nested-multipart-parser | 16 / 1 / 0 / 1 | 16 / 1 / 0 / 1 | 16 / 0 / 0 / 2 | 16 / 0 / 0 / 2 | 16 / 0 / 0 / 2 |
| rezkam/persian | 0 / 0 / 5 / 2 | 5 / 0 / 0 / 2 | 5 / 0 / 0 / 2 | 5 / 0 / 0 / 2 | 5 / 0 / 0 / 2 |
| santinic/pampy | 1 / 32 / 4 / 7 | 1 / 32 / 4 / 7 | 1 / 32 / 4 / 7 | 5 / 1 / 0 / 38 | 5 / 1 / 0 / 38 |
| soldatov-ss/thanos | 1 / 3 / 0 / 17 | 1 / 3 / 0 / 17 | 1 / 3 / 0 / 17 | 1 / 3 / 0 / 17 | 1 / 3 / 0 / 17 |
| svdC1/scrape-do-python | 20 / 46 / 0 / 0 | 20 / 46 / 0 / 0 | 20 / 4 / 0 / 42 | 20 / 46 / 0 / 0 | 20 / 46 / 0 / 0 |
| termcolor/termcolor | 2 / 1 / 0 / 0 | 2 / 1 / 0 / 0 | 2 / 1 / 0 / 0 | 2 / 1 / 0 / 0 | 2 / 1 / 0 / 0 |
| tkem/cachetools | 10 / 12 / 0 / 17 | 10 / 9 / 0 / 20 | 10 / 9 / 0 / 20 | 10 / 9 / 0 / 20 | 10 / 9 / 0 / 20 |
| tsv1/rtry | 50 / 33 / 0 / 0 | 50 / 33 / 0 / 0 | 50 / 33 / 0 / 0 | 50 / 33 / 0 / 0 | 50 / 33 / 0 / 0 |
| tusharsadhwani/json5kit | 1 / 1 / 0 / 0 | 1 / 1 / 0 / 0 | 1 / 0 / 0 / 1 | 1 / 0 / 0 / 1 | 1 / 0 / 0 / 1 |
| uiri/toml | 3 / 15 / 0 / 3 | 3 / 15 / 0 / 3 | 3 / 15 / 0 / 3 | 3 / 15 / 0 / 3 | 3 / 15 / 0 / 3 |
| wachawo/checkcrontab | 6 / 13 / 2 / 14 | 6 / 13 / 2 / 14 | 6 / 13 / 2 / 14 | 8 / 13 / 0 / 14 | 8 / 13 / 0 / 14 |
| will-ockmore/httpx-retries | 50 / 7 / 0 / 0 | 50 / 0 / 0 / 7 | 50 / 0 / 0 / 7 | 50 / 0 / 0 / 7 | 50 / 0 / 0 / 7 |
| wpjunior/tornado-retry-client | 11 / 0 / 0 / 0 | 11 / 0 / 0 / 0 | 11 / 0 / 0 / 0 | 11 / 0 / 0 / 0 | 11 / 0 / 0 / 0 |
| zaihui/hutils | 0 / 0 / 1 / 17 | 0 / 0 / 1 / 17 | 0 / 0 / 1 / 17 | 1 / 0 / 0 / 17 | 1 / 0 / 0 / 17 |

## Earlier 408

408 changes. Uncapped results follow.

| Pool | Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 1969 | 957 | 635 | 64 | 239 | 377 | 0 | 60.11 | 93.73 | 73.25 | 13.87 |
| whole_head | receivers | 1969 | 1019 | 573 | 2 | 301 | 377 | 0 | 64.01 | 99.80 | 77.99 | 13.87 |
| whole_head | semantic | 1860 | 1021 | 462 | 0 | 412 | 377 | 0 | 68.85 | 100.00 | 81.55 | 18.64 |
| whole_head | source | 1900 | 1019 | 504 | 2 | 370 | 377 | 0 | 66.91 | 99.80 | 80.11 | 16.89 |
| whole_head | combined | 1902 | 1021 | 504 | 0 | 370 | 377 | 0 | 66.95 | 100.00 | 80.20 | 16.80 |
| unchanged | shipped | 1799 | 788 | 635 | 64 | 239 | 376 | 0 | 55.38 | 92.49 | 69.27 | 14.98 |
| unchanged | receivers | 1799 | 850 | 573 | 2 | 301 | 376 | 0 | 59.73 | 99.77 | 74.73 | 14.98 |
| unchanged | semantic | 1690 | 852 | 462 | 0 | 412 | 376 | 0 | 64.84 | 100.00 | 78.67 | 20.13 |
| unchanged | source | 1730 | 850 | 504 | 2 | 370 | 376 | 0 | 62.78 | 99.77 | 77.06 | 18.24 |
| unchanged | combined | 1732 | 852 | 504 | 0 | 370 | 376 | 0 | 62.83 | 100.00 | 77.17 | 18.15 |

## Previous prospective panel

18 changes. Uncapped results follow.

| Pool | Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 206 | 94 | 106 | 58 | 194 | 6 | 0 | 47.00 | 61.84 | 53.41 | 55.02 |
| whole_head | receivers | 206 | 94 | 106 | 58 | 194 | 6 | 0 | 47.00 | 61.84 | 53.41 | 55.02 |
| whole_head | semantic | 206 | 94 | 106 | 58 | 194 | 6 | 0 | 47.00 | 61.84 | 53.41 | 55.02 |
| whole_head | source | 156 | 105 | 45 | 47 | 255 | 6 | 0 | 70.00 | 69.08 | 69.54 | 65.94 |
| whole_head | combined | 194 | 143 | 45 | 9 | 255 | 6 | 0 | 76.06 | 94.08 | 84.12 | 57.64 |
| unchanged | shipped | 203 | 91 | 106 | 58 | 194 | 6 | 0 | 46.19 | 61.07 | 52.60 | 55.38 |
| unchanged | receivers | 203 | 91 | 106 | 58 | 194 | 6 | 0 | 46.19 | 61.07 | 52.60 | 55.38 |
| unchanged | semantic | 203 | 91 | 106 | 58 | 194 | 6 | 0 | 46.19 | 61.07 | 52.60 | 55.38 |
| unchanged | source | 153 | 102 | 45 | 47 | 255 | 6 | 0 | 69.39 | 68.46 | 68.92 | 66.37 |
| unchanged | combined | 191 | 140 | 45 | 9 | 255 | 6 | 0 | 75.68 | 93.96 | 83.83 | 58.02 |

## Development without the plugin project

425 changes. Uncapped results follow.

| Pool | Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 2172 | 1048 | 741 | 84 | 430 | 383 | 0 | 58.58 | 92.58 | 71.76 | 19.56 |
| whole_head | receivers | 2172 | 1110 | 679 | 22 | 492 | 383 | 0 | 62.05 | 98.06 | 76.00 | 19.56 |
| whole_head | semantic | 2063 | 1112 | 568 | 20 | 603 | 383 | 0 | 66.19 | 98.23 | 79.09 | 23.59 |
| whole_head | source | 2053 | 1121 | 549 | 11 | 622 | 383 | 0 | 67.13 | 99.03 | 80.01 | 23.96 |
| whole_head | combined | 2055 | 1123 | 549 | 9 | 622 | 383 | 0 | 67.17 | 99.20 | 80.10 | 23.89 |
| unchanged | shipped | 2000 | 877 | 741 | 84 | 430 | 382 | 0 | 54.20 | 91.26 | 68.01 | 20.89 |
| unchanged | receivers | 2000 | 939 | 679 | 22 | 492 | 382 | 0 | 58.03 | 97.71 | 72.82 | 20.89 |
| unchanged | semantic | 1891 | 941 | 568 | 20 | 603 | 382 | 0 | 62.36 | 97.92 | 76.19 | 25.20 |
| unchanged | source | 1881 | 950 | 549 | 11 | 622 | 382 | 0 | 63.38 | 98.86 | 77.24 | 25.59 |
| unchanged | combined | 1883 | 952 | 549 | 9 | 622 | 382 | 0 | 63.42 | 99.06 | 77.34 | 25.51 |

The fixed-budget cells show affected picks / eligible affected, followed by the number of saturated case budgets in parentheses. A saturated budget has an affected pick in every slot.

| Pool | K | shipped | receivers | semantic | source | combined |
| --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 142/1132 (142) | 154/1132 (154) | 154/1132 (154) | 156/1132 (156) | 156/1132 (156) |
| whole_head | 3 | 223/1132 (30) | 250/1132 (38) | 253/1132 (39) | 257/1132 (40) | 257/1132 (40) |
| whole_head | 5 | 283/1132 (23) | 320/1132 (30) | 322/1132 (31) | 331/1132 (33) | 331/1132 (33) |
| whole_head | 10 | 417/1132 (13) | 462/1132 (15) | 464/1132 (16) | 478/1132 (17) | 478/1132 (17) |
| unchanged | 1 | 128/961 (128) | 141/961 (141) | 143/961 (143) | 145/961 (145) | 145/961 (145) |
| unchanged | 3 | 200/961 (26) | 228/961 (34) | 232/961 (36) | 236/961 (37) | 236/961 (37) |
| unchanged | 5 | 257/961 (20) | 296/961 (28) | 298/961 (29) | 307/961 (31) | 307/961 (31) |
| unchanged | 10 | 378/961 (10) | 424/961 (12) | 426/961 (13) | 440/961 (14) | 440/961 (14) |

## Previous prospective panel without the plugin project

17 changes. Uncapped results follow.

| Pool | Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 203 | 91 | 106 | 20 | 191 | 6 | 0 | 46.19 | 81.98 | 59.09 | 50.97 |
| whole_head | receivers | 203 | 91 | 106 | 20 | 191 | 6 | 0 | 46.19 | 81.98 | 59.09 | 50.97 |
| whole_head | semantic | 203 | 91 | 106 | 20 | 191 | 6 | 0 | 46.19 | 81.98 | 59.09 | 50.97 |
| whole_head | source | 153 | 102 | 45 | 9 | 252 | 6 | 0 | 69.39 | 91.89 | 79.07 | 63.04 |
| whole_head | combined | 153 | 102 | 45 | 9 | 252 | 6 | 0 | 69.39 | 91.89 | 79.07 | 63.04 |
| unchanged | shipped | 201 | 89 | 106 | 20 | 191 | 6 | 0 | 45.64 | 81.65 | 58.55 | 51.21 |
| unchanged | receivers | 201 | 89 | 106 | 20 | 191 | 6 | 0 | 45.64 | 81.65 | 58.55 | 51.21 |
| unchanged | semantic | 201 | 89 | 106 | 20 | 191 | 6 | 0 | 45.64 | 81.65 | 58.55 | 51.21 |
| unchanged | source | 151 | 100 | 45 | 9 | 252 | 6 | 0 | 68.97 | 91.74 | 78.74 | 63.35 |
| unchanged | combined | 151 | 100 | 45 | 9 | 252 | 6 | 0 | 68.97 | 91.74 | 78.74 | 63.35 |

## New prospective panel

28 changes. Uncapped results follow.

| Pool | Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 202 | 116 | 72 | 28 | 306 | 14 | 0 | 61.70 | 80.56 | 69.88 | 63.27 |
| whole_head | receivers | 202 | 116 | 72 | 28 | 306 | 14 | 0 | 61.70 | 80.56 | 69.88 | 63.27 |
| whole_head | semantic | 202 | 116 | 72 | 28 | 306 | 14 | 0 | 61.70 | 80.56 | 69.88 | 63.27 |
| whole_head | source | 202 | 116 | 72 | 28 | 306 | 14 | 0 | 61.70 | 80.56 | 69.88 | 63.27 |
| whole_head | combined | 202 | 116 | 72 | 28 | 306 | 14 | 0 | 61.70 | 80.56 | 69.88 | 63.27 |
| unchanged | shipped | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 |
| unchanged | receivers | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 |
| unchanged | semantic | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 |
| unchanged | source | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 |
| unchanged | combined | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 |

The fixed-budget cells show affected picks / eligible affected, followed by the number of saturated case budgets in parentheses. A saturated budget has an affected pick in every slot.

| Pool | K | shipped | receivers | semantic | source | combined |
| --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 22/144 (22) | 22/144 (22) | 22/144 (22) | 22/144 (22) | 22/144 (22) |
| whole_head | 3 | 52/144 (12) | 52/144 (12) | 52/144 (12) | 52/144 (12) | 52/144 (12) |
| whole_head | 5 | 70/144 (6) | 70/144 (6) | 70/144 (6) | 70/144 (6) | 70/144 (6) |
| whole_head | 10 | 100/144 (2) | 100/144 (2) | 100/144 (2) | 100/144 (2) | 100/144 (2) |
| unchanged | 1 | 18/126 (18) | 18/126 (18) | 18/126 (18) | 18/126 (18) | 18/126 (18) |
| unchanged | 3 | 41/126 (7) | 41/126 (7) | 41/126 (7) | 41/126 (7) | 41/126 (7) |
| unchanged | 5 | 57/126 (5) | 57/126 (5) | 57/126 (5) | 57/126 (5) | 57/126 (5) |
| unchanged | 10 | 85/126 (2) | 85/126 (2) | 85/126 (2) | 85/126 (2) | 85/126 (2) |

### Project sensitivity

One vote per project with a defined ratio. Each macro entry gives percent and the number of contributing projects. The final columns show minimum and maximum micro ratios after dropping each project in turn. Synthetic controls and derived observations participate only in the full case-micro comparison.

| Pool | Engine | Macro P | Macro R | Macro F1 | P range | R range |
| --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 68.34 (27) | 89.89 (28) | 71.51 (27) | 57.74–69.28 | 78.63–91.34 |
| whole_head | receivers | 68.34 (27) | 89.89 (28) | 71.51 (27) | 57.74–69.28 | 78.63–91.34 |
| whole_head | semantic | 68.34 (27) | 89.89 (28) | 71.51 (27) | 57.74–69.28 | 78.63–91.34 |
| whole_head | source | 68.34 (27) | 89.89 (28) | 71.51 (27) | 57.74–69.28 | 78.63–91.34 |
| whole_head | combined | 68.34 (27) | 89.89 (28) | 71.51 (27) | 57.74–69.28 | 78.63–91.34 |
| unchanged | shipped | 64.86 (26) | 88.76 (28) | 69.93 (26) | 52.98–65.77 | 76.52–90.83 |
| unchanged | receivers | 64.86 (26) | 88.76 (28) | 69.93 (26) | 52.98–65.77 | 76.52–90.83 |
| unchanged | semantic | 64.86 (26) | 88.76 (28) | 69.93 (26) | 52.98–65.77 | 76.52–90.83 |
| unchanged | source | 64.86 (26) | 88.76 (28) | 69.93 (26) | 52.98–65.77 | 76.52–90.83 |
| unchanged | combined | 64.86 (26) | 88.76 (28) | 69.93 (26) | 52.98–65.77 | 76.52–90.83 |

### Unchanged, uncapped by project

Cells give TP / FP / FN / TN. The JSON audit includes the other cutoffs and whole-head tables.

| Project | shipped | receivers | semantic | source | combined |
| --- | --- | --- | --- | --- | --- |
| ByteInternet/elasticmetrics | 4 / 0 / 3 / 13 | 4 / 0 / 3 / 13 | 4 / 0 / 3 / 13 | 4 / 0 / 3 / 13 | 4 / 0 / 3 / 13 |
| Hackathonners/vania | 3 / 1 / 0 / 2 | 3 / 1 / 0 / 2 | 3 / 1 / 0 / 2 | 3 / 1 / 0 / 2 | 3 / 1 / 0 / 2 |
| JeroenDelcour/tplot | 11 / 0 / 0 / 19 | 11 / 0 / 0 / 19 | 11 / 0 / 0 / 19 | 11 / 0 / 0 / 19 | 11 / 0 / 0 / 19 |
| MarcoGorelli/auto-walrus | 7 / 1 / 0 / 0 | 7 / 1 / 0 / 0 | 7 / 1 / 0 / 0 | 7 / 1 / 0 / 0 | 7 / 1 / 0 / 0 |
| OctaveLauby/olutils | 1 / 1 / 0 / 30 | 1 / 1 / 0 / 30 | 1 / 1 / 0 / 30 | 1 / 1 / 0 / 30 | 1 / 1 / 0 / 30 |
| Poio-NLP/pressagio | 2 / 2 / 1 / 27 | 2 / 2 / 1 / 27 | 2 / 2 / 1 / 27 | 2 / 2 / 1 / 27 | 2 / 2 / 1 / 27 |
| SeraphicCorp/py-switchbot-api | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 |
| SuryaThiru/mlgauge | 3 / 15 / 0 / 4 | 3 / 15 / 0 / 4 | 3 / 15 / 0 / 4 | 3 / 15 / 0 / 4 | 3 / 15 / 0 / 4 |
| Undertone0809/cushy-storage | 2 / 0 / 0 / 10 | 2 / 0 / 0 / 10 | 2 / 0 / 0 / 10 | 2 / 0 / 0 / 10 | 2 / 0 / 0 / 10 |
| almarklein/itemdb | 1 / 0 / 0 / 19 | 1 / 0 / 0 / 19 | 1 / 0 / 0 / 19 | 1 / 0 / 0 / 19 | 1 / 0 / 0 / 19 |
| anka-afk/astrbot_sowing_discord | 1 / 4 / 0 / 17 | 1 / 4 / 0 / 17 | 1 / 4 / 0 / 17 | 1 / 4 / 0 / 17 | 1 / 4 / 0 / 17 |
| azaghal/pydenticon | 1 / 4 / 0 / 8 | 1 / 4 / 0 / 8 | 1 / 4 / 0 / 8 | 1 / 4 / 0 / 8 | 1 / 4 / 0 / 8 |
| chrisbouchard/easyrepr | 8 / 1 / 0 / 0 | 8 / 1 / 0 / 0 | 8 / 1 / 0 / 0 | 8 / 1 / 0 / 0 | 8 / 1 / 0 / 0 |
| danpaquin/coinbasepro-python | 2 / 3 / 0 / 8 | 2 / 3 / 0 / 8 | 2 / 3 / 0 / 8 | 2 / 3 / 0 / 8 | 2 / 3 / 0 / 8 |
| devolo/adaptavist | 1 / 5 / 0 / 30 | 1 / 5 / 0 / 30 | 1 / 5 / 0 / 30 | 1 / 5 / 0 / 30 | 1 / 5 / 0 / 30 |
| enricostara/eventure | 2 / 1 / 0 / 23 | 2 / 1 / 0 / 23 | 2 / 1 / 0 / 23 | 2 / 1 / 0 / 23 | 2 / 1 / 0 / 23 |
| kieran-ryan/pyprojectsort | 8 / 1 / 0 / 8 | 8 / 1 / 0 / 8 | 8 / 1 / 0 / 8 | 8 / 1 / 0 / 8 | 8 / 1 / 0 / 8 |
| lambdapioneer/busybee | 0 / 0 / 2 / 28 | 0 / 0 / 2 / 28 | 0 / 0 / 2 / 28 | 0 / 0 / 2 / 28 | 0 / 0 / 2 / 28 |
| lukasschwab/arxiv.py | 19 / 1 / 3 / 2 | 19 / 1 / 3 / 2 | 19 / 1 / 3 / 2 | 19 / 1 / 3 / 2 | 19 / 1 / 3 / 2 |
| micmurawski/poetry-plugin-lambda-build | 1 / 0 / 0 / 2 | 1 / 0 / 0 / 2 | 1 / 0 / 0 / 2 | 1 / 0 / 0 / 2 | 1 / 0 / 0 / 2 |
| night-crawler/async-fetcher | 7 / 0 / 0 / 11 | 7 / 0 / 0 / 11 | 7 / 0 / 0 / 11 | 7 / 0 / 0 / 11 | 7 / 0 / 0 / 11 |
| orsinium-labs/astypes | 3 / 0 / 1 / 4 | 3 / 0 / 1 / 4 | 3 / 0 / 1 / 4 | 3 / 0 / 1 / 4 | 3 / 0 / 1 / 4 |
| paquiteau/hydra-callbacks | 1 / 0 / 0 / 10 | 1 / 0 / 0 / 10 | 1 / 0 / 0 / 10 | 1 / 0 / 0 / 10 | 1 / 0 / 0 / 10 |
| pckroon/hypothesis-networkx | 1 / 3 / 0 / 0 | 1 / 3 / 0 / 0 | 1 / 3 / 0 / 0 | 1 / 3 / 0 / 0 | 1 / 3 / 0 / 0 |
| rayanht/paprika | 1 / 21 / 0 / 0 | 1 / 21 / 0 / 0 | 1 / 21 / 0 / 0 | 1 / 21 / 0 / 0 | 1 / 21 / 0 / 0 |
| shosca/django-rest-dataclasses | 0 / 0 / 17 / 8 | 0 / 0 / 17 / 8 | 0 / 0 / 17 / 8 | 0 / 0 / 17 / 8 | 0 / 0 / 17 / 8 |
| syenchuk/smspdudecoder | 1 / 3 / 0 / 11 | 1 / 3 / 0 / 11 | 1 / 3 / 0 / 11 | 1 / 3 / 0 / 11 | 1 / 3 / 0 / 11 |
| tdegeus/conda_envfile | 7 / 0 / 0 / 12 | 7 / 0 / 0 / 12 | 7 / 0 / 0 / 12 | 7 / 0 / 0 / 12 | 7 / 0 / 0 / 12 |

## General projects

12 changes. Uncapped results follow.

| Pool | Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 110 | 52 | 52 | 8 | 142 | 6 | 0 | 50.00 | 86.67 | 63.41 | 59.85 |
| whole_head | receivers | 110 | 52 | 52 | 8 | 142 | 6 | 0 | 50.00 | 86.67 | 63.41 | 59.85 |
| whole_head | semantic | 110 | 52 | 52 | 8 | 142 | 6 | 0 | 50.00 | 86.67 | 63.41 | 59.85 |
| whole_head | source | 110 | 52 | 52 | 8 | 142 | 6 | 0 | 50.00 | 86.67 | 63.41 | 59.85 |
| whole_head | combined | 110 | 52 | 52 | 8 | 142 | 6 | 0 | 50.00 | 86.67 | 63.41 | 59.85 |
| unchanged | shipped | 103 | 45 | 52 | 8 | 142 | 6 | 0 | 46.39 | 84.91 | 60.00 | 61.42 |
| unchanged | receivers | 103 | 45 | 52 | 8 | 142 | 6 | 0 | 46.39 | 84.91 | 60.00 | 61.42 |
| unchanged | semantic | 103 | 45 | 52 | 8 | 142 | 6 | 0 | 46.39 | 84.91 | 60.00 | 61.42 |
| unchanged | source | 103 | 45 | 52 | 8 | 142 | 6 | 0 | 46.39 | 84.91 | 60.00 | 61.42 |
| unchanged | combined | 103 | 45 | 52 | 8 | 142 | 6 | 0 | 46.39 | 84.91 | 60.00 | 61.42 |

The fixed-budget cells show affected picks / eligible affected, followed by the number of saturated case budgets in parentheses. A saturated budget has an affected pick in every slot.

| Pool | K | shipped | receivers | semantic | source | combined |
| --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 9/60 (9) | 9/60 (9) | 9/60 (9) | 9/60 (9) | 9/60 (9) |
| whole_head | 3 | 18/60 (3) | 18/60 (3) | 18/60 (3) | 18/60 (3) | 18/60 (3) |
| whole_head | 5 | 24/60 (2) | 24/60 (2) | 24/60 (2) | 24/60 (2) | 24/60 (2) |
| whole_head | 10 | 37/60 (2) | 37/60 (2) | 37/60 (2) | 37/60 (2) | 37/60 (2) |
| unchanged | 1 | 6/53 (6) | 6/53 (6) | 6/53 (6) | 6/53 (6) | 6/53 (6) |
| unchanged | 3 | 14/53 (3) | 14/53 (3) | 14/53 (3) | 14/53 (3) | 14/53 (3) |
| unchanged | 5 | 19/53 (2) | 19/53 (2) | 19/53 (2) | 19/53 (2) | 19/53 (2) |
| unchanged | 10 | 32/53 (2) | 32/53 (2) | 32/53 (2) | 32/53 (2) | 32/53 (2) |

## Mechanism-enriched projects

16 changes. Uncapped results follow.

| Pool | Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whole_head | shipped | 92 | 64 | 20 | 20 | 164 | 8 | 0 | 76.19 | 76.19 | 76.19 | 66.67 |
| whole_head | receivers | 92 | 64 | 20 | 20 | 164 | 8 | 0 | 76.19 | 76.19 | 76.19 | 66.67 |
| whole_head | semantic | 92 | 64 | 20 | 20 | 164 | 8 | 0 | 76.19 | 76.19 | 76.19 | 66.67 |
| whole_head | source | 92 | 64 | 20 | 20 | 164 | 8 | 0 | 76.19 | 76.19 | 76.19 | 66.67 |
| whole_head | combined | 92 | 64 | 20 | 20 | 164 | 8 | 0 | 76.19 | 76.19 | 76.19 | 66.67 |
| unchanged | shipped | 82 | 54 | 20 | 19 | 164 | 8 | 0 | 72.97 | 73.97 | 73.47 | 69.06 |
| unchanged | receivers | 82 | 54 | 20 | 19 | 164 | 8 | 0 | 72.97 | 73.97 | 73.47 | 69.06 |
| unchanged | semantic | 82 | 54 | 20 | 19 | 164 | 8 | 0 | 72.97 | 73.97 | 73.47 | 69.06 |
| unchanged | source | 82 | 54 | 20 | 19 | 164 | 8 | 0 | 72.97 | 73.97 | 73.47 | 69.06 |
| unchanged | combined | 82 | 54 | 20 | 19 | 164 | 8 | 0 | 72.97 | 73.97 | 73.47 | 69.06 |

The fixed-budget cells show affected picks / eligible affected, followed by the number of saturated case budgets in parentheses. A saturated budget has an affected pick in every slot.

| Pool | K | shipped | receivers | semantic | source | combined |
| --- | --- | --- | --- | --- | --- | --- |
| whole_head | 1 | 13/84 (13) | 13/84 (13) | 13/84 (13) | 13/84 (13) | 13/84 (13) |
| whole_head | 3 | 34/84 (9) | 34/84 (9) | 34/84 (9) | 34/84 (9) | 34/84 (9) |
| whole_head | 5 | 46/84 (4) | 46/84 (4) | 46/84 (4) | 46/84 (4) | 46/84 (4) |
| whole_head | 10 | 63/84 (0) | 63/84 (0) | 63/84 (0) | 63/84 (0) | 63/84 (0) |
| unchanged | 1 | 12/73 (12) | 12/73 (12) | 12/73 (12) | 12/73 (12) | 12/73 (12) |
| unchanged | 3 | 27/73 (4) | 27/73 (4) | 27/73 (4) | 27/73 (4) | 27/73 (4) |
| unchanged | 5 | 38/73 (3) | 38/73 (3) | 38/73 (3) | 38/73 (3) | 38/73 (3) |
| unchanged | 10 | 53/73 (0) | 53/73 (0) | 53/73 (0) | 53/73 (0) | 53/73 (0) |

## What kind of path was selected?

Unchanged, uncapped, over 426 development cases. These rows use the
original recorded categories. The [review note](EVIDENCE.md#restored-fallbacks)
accounts for the source-only category gaps. All 42 have verified conservative
witnesses in the successor. A conditional path requires the external
controller scenario. The prerequisite column tracks the two inherited
HTTP cases separately. [Fresh evidence](FRESH.md#evidence-is-a-different-comparison)
distinguishes explanations inherited from prior engines.

| Engine | Conservative | Resolved | Earlier operation | HTTP prerequisite | Lifecycle | Conditional | Unavailable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped | 1,819 | 183 | 0 | 0 | 0 | 0 | 0 |
| Receivers | 1,668 | 262 | 72 | 0 | 0 | 0 | 0 |
| Semantic | 1,557 | 262 | 72 | 2 | 0 | 0 | 0 |
| Source | 1,493 | 262 | 72 | 0 | 14 | 0 | 42 |
| Combined | 1,535 | 262 | 72 | 2 | 14 | 38 | 0 |


## Isolations and rejected rankings

Each feature arm projects the certificates tagged with that dependency. A certificate can require several features. Leave-one-out removes every certificate requiring the named feature. These comparisons overlap. The rankings use no label information. A loss cell means fewer affected picks than the semantic order on a single change, pool and cutoff, including uncapped.

### All development

| Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction | Gain cells | Loss cells | Displaced slots |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 2002 | 879 | 741 | 122 | 433 | 382 | 0 | 54.26 | 87.81 | 67.07 | 22.13 | 0 | 137 | 219 |
| async | 1991 | 880 | 729 | 121 | 445 | 382 | 0 | 54.69 | 87.91 | 67.43 | 22.56 | 0 | 91 | 84 |
| policy | 1991 | 880 | 729 | 121 | 445 | 382 | 0 | 54.69 | 87.91 | 67.43 | 22.56 | 0 | 90 | 85 |
| transfer | 1995 | 887 | 726 | 114 | 448 | 382 | 0 | 54.99 | 88.61 | 67.87 | 22.40 | 0 | 75 | 82 |
| http | 2013 | 912 | 719 | 89 | 455 | 382 | 0 | 55.92 | 91.11 | 69.30 | 21.70 | 0 | 73 | 54 |
| scope | 1995 | 912 | 701 | 89 | 473 | 382 | 0 | 56.54 | 91.11 | 69.78 | 22.40 | 0 | 73 | 54 |
| package | 2003 | 920 | 701 | 81 | 473 | 382 | 0 | 56.76 | 91.91 | 70.18 | 22.09 | 0 | 53 | 54 |
| batch | 2005 | 922 | 701 | 79 | 473 | 382 | 0 | 56.81 | 92.11 | 70.27 | 22.01 | 0 | 47 | 60 |
| exported | 2013 | 930 | 701 | 71 | 473 | 382 | 0 | 57.02 | 92.91 | 70.67 | 21.70 | 0 | 37 | 60 |
| arguments | 2017 | 940 | 695 | 61 | 479 | 382 | 0 | 57.49 | 93.91 | 71.32 | 21.55 | 0 | 25 | 58 |
| receivers | 2002 | 941 | 679 | 60 | 495 | 382 | 0 | 58.09 | 94.01 | 71.80 | 22.13 | 0 | 17 | 49 |
| semantic | 1893 | 943 | 568 | 58 | 606 | 382 | 0 | 62.41 | 94.21 | 75.08 | 26.37 | 0 | 0 | 0 |
| fixtures | 1939 | 947 | 610 | 54 | 564 | 382 | 0 | 60.82 | 94.61 | 74.04 | 24.58 | 6 | 0 | 0 |
| closures | 1935 | 943 | 610 | 58 | 564 | 382 | 0 | 60.72 | 94.21 | 73.84 | 24.74 | 0 | 0 | 0 |
| setup | 1935 | 943 | 610 | 58 | 564 | 382 | 0 | 60.72 | 94.21 | 73.84 | 24.74 | 0 | 0 | 0 |
| receiver | 1940 | 948 | 610 | 53 | 564 | 382 | 0 | 60.85 | 94.71 | 74.09 | 24.54 | 16 | 0 | 0 |
| inherited | 1940 | 948 | 610 | 53 | 564 | 382 | 0 | 60.85 | 94.71 | 74.09 | 24.54 | 16 | 0 | 0 |
| constructor | 1939 | 947 | 610 | 54 | 564 | 382 | 0 | 60.82 | 94.61 | 74.04 | 24.58 | 6 | 0 | 0 |
| driver | 1973 | 981 | 610 | 20 | 564 | 382 | 0 | 61.66 | 98.00 | 75.69 | 23.26 | 7 | 0 | 0 |
| inputs | 1938 | 946 | 610 | 55 | 564 | 382 | 0 | 60.80 | 94.51 | 73.99 | 24.62 | 12 | 0 | 0 |
| sentinel | 1908 | 947 | 579 | 54 | 595 | 382 | 0 | 62.06 | 94.61 | 74.95 | 25.79 | 10 | 0 | 0 |
| membership | 1922 | 943 | 597 | 58 | 577 | 382 | 0 | 61.23 | 94.21 | 74.22 | 25.24 | 4 | 0 | 0 |
| fields | 1918 | 943 | 593 | 58 | 581 | 382 | 0 | 61.39 | 94.21 | 74.34 | 25.40 | 6 | 0 | 0 |
| bypass | 1874 | 943 | 549 | 58 | 625 | 382 | 0 | 63.20 | 94.21 | 75.65 | 27.11 | 16 | 0 | 0 |
| strengthening | 1935 | 943 | 610 | 58 | 564 | 382 | 0 | 60.72 | 94.21 | 73.84 | 24.74 | 0 | 0 | 0 |
| source | 1883 | 952 | 549 | 49 | 625 | 382 | 0 | 63.42 | 95.10 | 76.10 | 26.76 | 38 | 2 | 0 |
| dependencies | 1923 | 992 | 549 | 9 | 625 | 382 | 0 | 64.37 | 99.10 | 78.05 | 25.20 | 45 | 0 | 0 |
| ranking | 1935 | 943 | 610 | 58 | 564 | 382 | 0 | 60.72 | 94.21 | 73.84 | 24.74 | 2 | 2 | 69 |
| priority | 1923 | 992 | 549 | 9 | 625 | 382 | 0 | 64.37 | 99.10 | 78.05 | 25.20 | 51 | 2 | 92 |
| evidence | 1923 | 992 | 549 | 9 | 625 | 382 | 0 | 64.37 | 99.10 | 78.05 | 25.20 | 51 | 2 | 90 |
| combined | 1923 | 992 | 549 | 9 | 625 | 382 | 0 | 64.37 | 99.10 | 78.05 | 25.20 | 45 | 0 | 0 |
| without_fixtures | 1919 | 988 | 549 | 13 | 625 | 382 | 0 | 64.28 | 98.70 | 77.86 | 25.36 | 39 | 0 | 0 |
| without_closures | 1923 | 992 | 549 | 9 | 625 | 382 | 0 | 64.37 | 99.10 | 78.05 | 25.20 | 45 | 0 | 0 |
| without_setup | 1923 | 992 | 549 | 9 | 625 | 382 | 0 | 64.37 | 99.10 | 78.05 | 25.20 | 45 | 0 | 0 |
| without_receiver | 1918 | 987 | 549 | 14 | 625 | 382 | 0 | 64.26 | 98.60 | 77.81 | 25.40 | 29 | 0 | 0 |
| without_inherited | 1918 | 987 | 549 | 14 | 625 | 382 | 0 | 64.26 | 98.60 | 77.81 | 25.40 | 29 | 0 | 0 |
| without_constructor | 1919 | 988 | 549 | 13 | 625 | 382 | 0 | 64.28 | 98.70 | 77.86 | 25.36 | 39 | 0 | 0 |
| without_driver | 1885 | 954 | 549 | 47 | 625 | 382 | 0 | 63.47 | 95.30 | 76.20 | 26.68 | 38 | 0 | 0 |
| without_inputs | 1920 | 989 | 549 | 12 | 625 | 382 | 0 | 64.30 | 98.80 | 77.90 | 25.32 | 33 | 0 | 0 |
| without_sentinel | 1950 | 988 | 580 | 13 | 594 | 382 | 0 | 63.01 | 98.70 | 76.92 | 24.15 | 35 | 0 | 0 |
| without_membership | 1936 | 992 | 562 | 9 | 612 | 382 | 0 | 63.84 | 99.10 | 77.65 | 24.70 | 41 | 0 | 0 |
| without_fields | 1940 | 992 | 566 | 9 | 608 | 382 | 0 | 63.67 | 99.10 | 77.53 | 24.54 | 39 | 0 | 0 |
| without_bypass | 1984 | 992 | 610 | 9 | 564 | 382 | 0 | 61.92 | 99.10 | 76.22 | 22.83 | 27 | 0 | 0 |
| without_strengthening | 1923 | 992 | 549 | 9 | 625 | 382 | 0 | 64.37 | 99.10 | 78.05 | 25.20 | 45 | 0 | 0 |

### New prospective panel

| Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction | Gain cells | Loss cells | Displaced slots |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| async | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| policy | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| transfer | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| http | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| scope | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| package | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| batch | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| exported | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| arguments | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| receivers | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| semantic | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| fixtures | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| closures | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| setup | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| receiver | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| inherited | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| constructor | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| driver | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| inputs | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| sentinel | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| membership | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| fields | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| bypass | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| strengthening | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| source | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| dependencies | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| ranking | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 2 | 8 | 12 |
| priority | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 2 | 8 | 12 |
| evidence | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 2 | 8 | 12 |
| combined | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_fixtures | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_closures | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_setup | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_receiver | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_inherited | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_constructor | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_driver | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_inputs | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_sentinel | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_membership | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_fields | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_bypass | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |
| without_strengthening | 185 | 99 | 72 | 27 | 306 | 14 | 0 | 57.89 | 78.57 | 66.67 | 65.23 | 0 | 0 | 0 |

## Audit topics

The same case can expose multiple problems. Never add the rows. Distinct tests are unique project and stable test ID pairs. Occurrences are unique case and test ID pairs. The inventory contains 1313 distinct occurrences, including review-budget errors.

| Topic | Occurrences | Distinct tests | Cases | Projects |
| --- | --- | --- | --- | --- |
| argument branch | 86 | 86 | 4 | 4 |
| binding | 51 | 51 | 2 | 2 |
| callback | 38 | 38 | 1 | 1 |
| constructor | 8 | 8 | 2 | 2 |
| driver/closure | 25 | 25 | 1 | 1 |
| driver/direct | 8 | 8 | 1 | 1 |
| driver/setup | 5 | 5 | 1 | 1 |
| dynamic operation | 18 | 18 | 2 | 2 |
| exception | 1 | 1 | 1 | 1 |
| external prerequisite | 1 | 1 | 1 | 1 |
| fixture discovery | 4 | 4 | 1 | 1 |
| fixture return | 45 | 45 | 2 | 2 |
| framework delivery | 38 | 38 | 1 | 1 |
| incomplete evidence | 26 | 25 | 8 | 7 |
| inheritance | 12 | 12 | 3 | 3 |
| initialization | 65 | 65 | 2 | 2 |
| input | 19 | 19 | 2 | 2 |
| label ambiguity | 384 | 54 | 225 | 11 |
| lifecycle | 40 | 40 | 2 | 2 |
| missing dependency | 58 | 58 | 8 | 8 |
| module fallback | 1206 | 748 | 271 | 32 |
| ranking | 410 | 395 | 25 | 21 |
| receiver | 58 | 58 | 3 | 3 |
| registration | 65 | 65 | 2 | 2 |
| resource limit | 464 | 400 | 40 | 13 |

## Disputed iterable adapter

Only this sensitivity calculation varies the one frozen judgment. Both orders keep the caller. The comparison never takes credit for dropping it.

| Judgment | Engine | Picked | TP | FP | FN | TN | U | ? | P | R | F1 | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| affected | combined | 6 | 6 | 0 | 0 | 38 | 0 | 0 | 100.00 | 100.00 | 100.00 | 86.36 |
| affected | semantic | 33 | 2 | 31 | 4 | 7 | 0 | 0 | 6.06 | 33.33 | 10.26 | 25.00 |
| unaffected | combined | 6 | 5 | 1 | 0 | 38 | 0 | 0 | 83.33 | 100.00 | 90.91 | 86.36 |
| unaffected | semantic | 33 | 1 | 32 | 4 | 7 | 0 | 0 | 3.03 | 20.00 | 5.26 | 25.00 |
| uncertain | combined | 6 | 5 | 0 | 0 | 38 | 1 | 0 | 100.00 | 100.00 | 100.00 | 86.36 |
| uncertain | semantic | 33 | 1 | 31 | 4 | 7 | 1 | 0 | 3.12 | 20.00 | 5.41 | 25.00 |

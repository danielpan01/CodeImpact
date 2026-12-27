# Results by budget and repository

[Study](README.md) · [Exact test IDs](CHANGES.md) · [First prediction](FRESH.md) · [Release gates](RELEASE.md)

All labels are source-based drafts. These tables read the [pinned](pins.json)
summary and picks. They compare lifecycle v1 with the combined successor.
Safety alone and configuration under the mandatory safety checks match
the lifecycle selections. Both refine seven merchant expression sites.

Each case has its own budget. Direct edits are filtered before cutting
the unchanged pool. An uncertain or unclassified test takes a review
slot but does not enter classified precision. A dash means undefined.
Arrows give lifecycle → combined. Single counts apply to both.
The precision, recall, F1 and reduction columns are for combined.
Reduction counts all unselected eligible definitions, including omissions.
The rows sum test definitions across cases, without averaging case rates.

## All development changes (454)

| Pool | Budget | TP | FP | FN | TN | Uncertain picked / total | Precision | Recall | F1 | Reduction |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | ---: | ---: | ---: |
| whole head | 1 | 179 | 42 | 1138 | 1510 | 215 / 425 | 81.00% | 13.59% | 23.28% | 86.76% |
| whole head | 3 | 312 | 94 | 1005 | 1458 | 349 / 425 | 76.85% | 23.69% | 36.22% | 77.08% |
| whole head | 5 | 406 → 407 | 140 | 911 → 910 | 1412 | 358 / 425 | 74.41% | 30.90% | 43.67% | 72.53% |
| whole head | 10 | 588 → 591 | 219 | 729 → 726 | 1333 | 370 / 425 | 72.96% | 44.87% | 55.57% | 64.18% |
| whole head | all | 1280 → 1283 | 621 | 37 → 34 | 931 | 397 / 425 | 67.38% | 97.42% | 79.66% | 30.15% |
| unchanged | 1 | 164 | 47 | 963 | 1505 | 215 / 424 | 77.73% | 14.55% | 24.51% | 86.27% |
| unchanged | 3 | 280 | 108 | 847 | 1444 | 351 / 424 | 72.16% | 24.84% | 36.96% | 76.18% |
| unchanged | 5 | 369 → 370 | 155 | 758 → 757 | 1397 | 360 / 424 | 70.48% | 32.83% | 44.79% | 71.48% |
| unchanged | 10 | 535 → 538 | 243 | 592 → 589 | 1309 | 371 / 424 | 68.89% | 47.74% | 56.39% | 62.87% |
| unchanged | all | 1091 → 1094 | 621 | 36 → 33 | 931 | 396 / 424 | 63.79% | 97.07% | 76.99% | 31.97% |

## Development excluding the nested pytest change (453)

| Pool | Budget | TP | FP | FN | TN | Uncertain picked / total | Precision | Recall | F1 | Reduction |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | ---: | ---: | ---: |
| whole head | 1 | 178 | 42 | 1098 | 1507 | 215 / 425 | 80.91% | 13.95% | 23.80% | 86.62% |
| whole head | 3 | 309 | 94 | 967 | 1455 | 349 / 425 | 76.67% | 24.22% | 36.81% | 76.86% |
| whole head | 5 | 401 → 402 | 140 | 875 → 874 | 1409 | 358 / 425 | 74.17% | 31.50% | 44.22% | 72.31% |
| whole head | 10 | 578 → 581 | 219 | 698 → 695 | 1330 | 370 / 425 | 72.62% | 45.53% | 55.97% | 64.00% |
| whole head | all | 1239 → 1242 | 621 | 37 → 34 | 928 | 397 / 425 | 66.67% | 97.34% | 79.13% | 30.46% |
| unchanged | 1 | 163 | 47 | 924 | 1502 | 215 / 424 | 77.62% | 15.00% | 25.13% | 86.11% |
| unchanged | 3 | 277 | 108 | 810 | 1441 | 351 / 424 | 71.95% | 25.48% | 37.64% | 75.95% |
| unchanged | 5 | 364 → 365 | 155 | 723 → 722 | 1394 | 360 / 424 | 70.19% | 33.58% | 45.43% | 71.24% |
| unchanged | 10 | 525 → 528 | 243 | 562 → 559 | 1306 | 371 / 424 | 68.48% | 48.57% | 56.84% | 62.68% |
| unchanged | all | 1051 → 1054 | 621 | 36 → 33 | 928 | 396 / 424 | 62.93% | 96.96% | 76.32% | 32.32% |

## Prospective changes (6)

| Pool | Budget | TP | FP | FN | TN | Uncertain picked / total | Precision | Recall | F1 | Reduction |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | ---: | ---: | ---: |
| whole head | 1 | 2 | 1 | 23 | 38 | 0 / 1 | 66.67% | 8.00% | 14.29% | 95.38% |
| whole head | 3 | 3 | 3 | 22 | 36 | 0 / 1 | 50.00% | 12.00% | 19.35% | 90.77% |
| whole head | 5 | 3 | 5 | 22 | 34 | 0 / 1 | 37.50% | 12.00% | 18.18% | 87.69% |
| whole head | 10 | 4 | 6 | 21 | 33 | 0 / 1 | 40.00% | 16.00% | 22.86% | 84.62% |
| whole head | all | 4 | 6 | 21 | 33 | 0 / 1 | 40.00% | 16.00% | 22.86% | 84.62% |
| unchanged | 1 | 2 | 1 | 23 | 38 | 0 / 1 | 66.67% | 8.00% | 14.29% | 95.38% |
| unchanged | 3 | 3 | 3 | 22 | 36 | 0 / 1 | 50.00% | 12.00% | 19.35% | 90.77% |
| unchanged | 5 | 3 | 5 | 22 | 34 | 0 / 1 | 37.50% | 12.00% | 18.18% | 87.69% |
| unchanged | 10 | 4 | 6 | 21 | 33 | 0 / 1 | 40.00% | 16.00% | 22.86% | 84.62% |
| unchanged | all | 4 | 6 | 21 | 33 | 0 / 1 | 40.00% | 16.00% | 22.86% | 84.62% |

## By repository

The counts below use uncapped unchanged tests. Each project row includes
every enrolled case from that project on that panel. Authored examples,
controls and derived projections remain in the development totals above.
They are excluded here. For every other cutoff, pool or comparison, see
the [replay outputs](README.md#reproduce). Uncertainty is shown as picked
over total. Unclassified picks are zero throughout.

### Development (87 repositories, 90 changes)

| Repository | Cases | Lifecycle TP / FP / FN / TN | Combined TP / FP / FN / TN | Uncertain | Precision | Recall |
| --- | ---: | --- | --- | --- | ---: | ---: |
| Akshay-Sonare/dagflow | 1 | 46 / 16 / 0 / 0 | 46 / 16 / 0 / 0 | 0 / 0 | 74.19% | 100.00% |
| almarklein/itemdb | 1 | 1 / 0 / 0 / 19 | 1 / 0 / 0 / 19 | 0 / 0 | 100.00% | 100.00% |
| AndrewSpittlemeister/bytechomp | 1 | 3 / 0 / 0 / 45 | 3 / 0 / 0 / 45 | 0 / 0 | 100.00% | 100.00% |
| anka-afk/astrbot_sowing_discord | 1 | 1 / 4 / 0 / 17 | 1 / 4 / 0 / 17 | 0 / 0 | 20.00% | 100.00% |
| arshadkazmi42/currency-symbols | 1 | 7 / 0 / 0 / 0 | 7 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% |
| azaghal/pydenticon | 1 | 1 / 4 / 0 / 8 | 1 / 4 / 0 / 8 | 0 / 0 | 20.00% | 100.00% |
| AzisK/readsql | 1 | 2 / 0 / 0 / 15 | 2 / 0 / 0 / 15 | 0 / 0 | 100.00% | 100.00% |
| borntyping/python-colorlog | 1 | 1 / 13 / 0 / 17 | 1 / 13 / 0 / 17 | 0 / 0 | 7.14% | 100.00% |
| byBenPuls/robokassa | 1 | 7 / 0 / 0 / 23 | 7 / 0 / 0 / 23 | 0 / 0 | 100.00% | 100.00% |
| ByteInternet/elasticmetrics | 1 | 4 / 0 / 3 / 13 | 7 / 0 / 0 / 13 | 0 / 0 | 100.00% | 100.00% |
| chireiden/python-ass | 1 | 1 / 0 / 0 / 9 | 1 / 0 / 0 / 9 | 0 / 0 | 100.00% | 100.00% |
| chrisbouchard/easyrepr | 1 | 8 / 1 / 0 / 0 | 8 / 1 / 0 / 0 | 0 / 0 | 88.89% | 100.00% |
| chrisdoherty4/python-case-converter | 1 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% |
| CITGuru/PyInquirer | 1 | 0 / 0 / 1 / 22 | 0 / 0 / 1 / 22 | 0 / 0 | — | 0.00% |
| cjrh/aiorun | 1 | 2 / 0 / 0 / 12 | 2 / 0 / 0 / 12 | 0 / 0 | 100.00% | 100.00% |
| danpaquin/coinbasepro-python | 1 | 2 / 3 / 0 / 8 | 2 / 3 / 0 / 8 | 6 / 18 | 40.00% | 100.00% |
| davidmogar/cucco | 1 | 3 / 2 / 0 / 16 | 3 / 2 / 0 / 16 | 0 / 2 | 60.00% | 100.00% |
| davisd/python-scriptures | 1 | 7 / 0 / 0 / 7 | 7 / 0 / 0 / 7 | 0 / 0 | 100.00% | 100.00% |
| devolo/adaptavist | 1 | 1 / 5 / 0 / 30 | 1 / 5 / 0 / 30 | 0 / 0 | 16.67% | 100.00% |
| Dineshkarthik/telegram_media_downloader | 1 | 8 / 3 / 0 / 20 | 8 / 3 / 0 / 20 | 0 / 0 | 72.73% | 100.00% |
| enricostara/eventure | 1 | 2 / 1 / 0 / 23 | 2 / 1 / 0 / 23 | 0 / 0 | 66.67% | 100.00% |
| evilmarty/safari-bookmarks-cli | 1 | 11 / 9 / 0 / 18 | 11 / 9 / 0 / 18 | 6 / 6 | 55.00% | 100.00% |
| ferinazumaDEV/politeclient | 1 | 49 / 36 / 0 / 0 | 49 / 36 / 0 / 0 | 0 / 0 | 57.65% | 100.00% |
| flavors/django-graphql-extensions | 1 | 5 / 0 / 0 / 17 | 5 / 0 / 0 / 17 | 0 / 0 | 100.00% | 100.00% |
| florianmahner/tomlparse | 1 | 6 / 0 / 0 / 4 | 6 / 0 / 0 / 4 | 0 / 0 | 100.00% | 100.00% |
| googlemaps/google-maps-services-python | 1 | 82 / 13 / 0 / 0 | 82 / 13 / 0 / 0 | 3 / 3 | 86.32% | 100.00% |
| h2non/filetype.py | 1 | 3 / 0 / 0 / 36 | 3 / 0 / 0 / 36 | 0 / 4 | 100.00% | 100.00% |
| h2non/riprova | 1 | 9 / 6 / 0 / 41 | 9 / 6 / 0 / 41 | 0 / 0 | 60.00% | 100.00% |
| Hackathonners/vania | 1 | 3 / 1 / 0 / 2 | 3 / 1 / 0 / 2 | 0 / 0 | 75.00% | 100.00% |
| hackebrot/poyo | 1 | 2 / 0 / 0 / 22 | 2 / 0 / 0 / 22 | 0 / 0 | 100.00% | 100.00% |
| hedimanai-pro/toolops | 1 | 34 / 2 / 0 / 4 | 34 / 2 / 0 / 4 | 0 / 0 | 94.44% | 100.00% |
| hukkin/tomli | 1 | 0 / 13 / 0 / 0 | 0 / 13 / 0 / 0 | 0 / 0 | 0.00% | — |
| hukkin/tomli-w | 3 | 41 / 2 / 0 / 21 | 41 / 2 / 0 / 21 | 0 / 0 | 95.35% | 100.00% |
| hunyadi/pyopenapi | 1 | 0 / 0 / 4 / 1 | 0 / 0 / 4 / 1 | 0 / 0 | — | 0.00% |
| idlesign/torrentool | 1 | 1 / 1 / 0 / 13 | 1 / 1 / 0 / 13 | 6 / 6 | 50.00% | 100.00% |
| inyutin/aiohttp_retry | 1 | 33 / 0 / 0 / 0 | 33 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% |
| jamesscottbrown/pyyed | 1 | 1 / 0 / 0 / 8 | 1 / 0 / 0 / 8 | 0 / 0 | 100.00% | 100.00% |
| JeroenDelcour/tplot | 1 | 11 / 0 / 0 / 19 | 11 / 0 / 0 / 19 | 0 / 0 | 100.00% | 100.00% |
| jfilter/split-folders | 1 | 8 / 0 / 0 / 10 | 8 / 0 / 0 / 10 | 0 / 0 | 100.00% | 100.00% |
| jllorencetti/pytest-deadfixtures | 1 | 22 / 5 / 0 / 0 | 22 / 5 / 0 / 0 | 0 / 0 | 81.48% | 100.00% |
| kaelzhang/python-aioretry | 1 | 7 / 4 / 0 / 0 | 7 / 4 / 0 / 0 | 0 / 0 | 63.64% | 100.00% |
| kieran-ryan/pyprojectsort | 1 | 8 / 1 / 0 / 8 | 8 / 1 / 0 / 8 | 0 / 0 | 88.89% | 100.00% |
| lambdapioneer/busybee | 1 | 0 / 0 / 2 / 28 | 0 / 0 / 2 / 28 | 0 / 0 | — | 0.00% |
| life4/vaa | 1 | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 | 0 / 0 | 16.67% | 100.00% |
| litl/backoff | 2 | 80 / 14 / 0 / 22 | 80 / 14 / 0 / 22 | 0 / 0 | 85.11% | 100.00% |
| lukasschwab/arxiv.py | 1 | 19 / 1 / 3 / 2 | 19 / 1 / 3 / 2 | 0 / 0 | 95.00% | 86.36% |
| MarcoGorelli/auto-walrus | 1 | 7 / 1 / 0 / 0 | 7 / 1 / 0 / 0 | 0 / 0 | 87.50% | 100.00% |
| melihcolpan/reqstorm | 1 | 34 / 0 / 0 / 0 | 34 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% |
| micmurawski/poetry-plugin-lambda-build | 1 | 1 / 0 / 0 / 2 | 1 / 0 / 0 / 2 | 0 / 2 | 100.00% | 100.00% |
| microsoft/localizationkit | 1 | 1 / 0 / 0 / 12 | 1 / 0 / 0 / 12 | 0 / 0 | 100.00% | 100.00% |
| modern-python/db-retry | 1 | 12 / 17 / 0 / 13 | 12 / 17 / 0 / 13 | 6 / 6 | 41.38% | 100.00% |
| nginxinc/crossplane | 1 | 34 / 0 / 0 / 10 | 34 / 0 / 0 / 10 | 0 / 0 | 100.00% | 100.00% |
| night-crawler/async-fetcher | 1 | 7 / 0 / 0 / 11 | 7 / 0 / 0 / 11 | 4 / 4 | 100.00% | 100.00% |
| numirias/pytest-json-report | 1 | 40 / 0 / 0 / 3 | 40 / 0 / 0 / 3 | 0 / 0 | 100.00% | 100.00% |
| OctaveLauby/olutils | 1 | 1 / 1 / 0 / 30 | 1 / 1 / 0 / 30 | 0 / 0 | 50.00% | 100.00% |
| OleksandrZhydyk/FastAPI-SQLAlchemy-Filters | 1 | 19 / 3 / 4 / 0 | 19 / 3 / 4 / 0 | 0 / 0 | 86.36% | 82.61% |
| orsinium-labs/astypes | 1 | 3 / 0 / 1 / 4 | 3 / 0 / 1 / 4 | 1 / 1 | 100.00% | 75.00% |
| paquiteau/hydra-callbacks | 1 | 1 / 0 / 0 / 10 | 1 / 0 / 0 / 10 | 0 / 0 | 100.00% | 100.00% |
| pckroon/hypothesis-networkx | 1 | 1 / 3 / 0 / 0 | 1 / 3 / 0 / 0 | 3 / 3 | 25.00% | 100.00% |
| pgnikolov/resilient-http | 1 | 3 / 0 / 0 / 0 | 3 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% |
| phillipdupuis/pydantic-to-typescript | 1 | 6 / 3 / 0 / 0 | 6 / 3 / 0 / 0 | 0 / 0 | 66.67% | 100.00% |
| podio/valideer | 1 | 10 / 52 / 0 / 0 | 10 / 52 / 0 / 0 | 0 / 0 | 16.13% | 100.00% |
| Poio-NLP/pressagio | 1 | 2 / 2 / 1 / 27 | 2 / 2 / 1 / 27 | 0 / 0 | 50.00% | 66.67% |
| promplate/partial-json-parser | 1 | 10 / 0 / 0 / 1 | 10 / 0 / 0 / 1 | 0 / 3 | 100.00% | 100.00% |
| pudo/normality | 1 | 6 / 3 / 0 / 17 | 6 / 3 / 0 / 17 | 0 / 0 | 66.67% | 100.00% |
| python-humanize/humanize | 1 | 12 / 31 / 0 / 0 | 12 / 31 / 0 / 0 | 0 / 0 | 27.91% | 100.00% |
| rayanht/paprika | 1 | 1 / 21 / 0 / 0 | 1 / 21 / 0 / 0 | 0 / 0 | 4.55% | 100.00% |
| remigermain/nested-multipart-parser | 1 | 16 / 0 / 0 / 2 | 16 / 0 / 0 / 2 | 0 / 0 | 100.00% | 100.00% |
| rezkam/persian | 1 | 5 / 0 / 0 / 2 | 5 / 0 / 0 / 2 | 0 / 0 | 100.00% | 100.00% |
| santinic/pampy | 1 | 5 / 1 / 0 / 38 | 5 / 1 / 0 / 38 | 0 / 0 | 83.33% | 100.00% |
| SeraphicCorp/py-switchbot-api | 1 | 1 / 5 / 0 / 0 | 1 / 5 / 0 / 0 | 0 / 0 | 16.67% | 100.00% |
| shosca/django-rest-dataclasses | 1 | 0 / 0 / 17 / 8 | 0 / 0 / 17 / 8 | 0 / 0 | — | 0.00% |
| soldatov-ss/thanos | 1 | 1 / 3 / 0 / 17 | 1 / 3 / 0 / 17 | 0 / 0 | 25.00% | 100.00% |
| SuryaThiru/mlgauge | 1 | 3 / 15 / 0 / 4 | 3 / 15 / 0 / 4 | 0 / 0 | 16.67% | 100.00% |
| svdC1/scrape-do-python | 1 | 20 / 46 / 0 / 0 | 20 / 46 / 0 / 0 | 9 / 9 | 30.30% | 100.00% |
| syenchuk/smspdudecoder | 1 | 1 / 3 / 0 / 11 | 1 / 3 / 0 / 11 | 0 / 0 | 25.00% | 100.00% |
| tdegeus/conda_envfile | 1 | 7 / 0 / 0 / 12 | 7 / 0 / 0 / 12 | 0 / 0 | 100.00% | 100.00% |
| termcolor/termcolor | 1 | 2 / 1 / 0 / 0 | 2 / 1 / 0 / 0 | 5 / 5 | 66.67% | 100.00% |
| tkem/cachetools | 1 | 10 / 9 / 0 / 20 | 10 / 9 / 0 / 20 | 0 / 0 | 52.63% | 100.00% |
| tsv1/rtry | 1 | 50 / 33 / 0 / 0 | 50 / 33 / 0 / 0 | 0 / 0 | 60.24% | 100.00% |
| tusharsadhwani/json5kit | 1 | 1 / 0 / 0 / 1 | 1 / 0 / 0 / 1 | 0 / 0 | 100.00% | 100.00% |
| uiri/toml | 1 | 3 / 15 / 0 / 3 | 3 / 15 / 0 / 3 | 3 / 3 | 16.67% | 100.00% |
| Undertone0809/cushy-storage | 1 | 2 / 0 / 0 / 10 | 2 / 0 / 0 / 10 | 0 / 0 | 100.00% | 100.00% |
| wachawo/checkcrontab | 1 | 8 / 13 / 0 / 14 | 8 / 13 / 0 / 14 | 0 / 0 | 38.10% | 100.00% |
| will-ockmore/httpx-retries | 1 | 50 / 0 / 0 / 7 | 50 / 0 / 0 / 7 | 0 / 0 | 100.00% | 100.00% |
| wpjunior/tornado-retry-client | 1 | 11 / 0 / 0 / 0 | 11 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% |
| zaihui/hutils | 1 | 1 / 0 / 0 / 17 | 1 / 0 / 0 / 17 | 0 / 0 | 100.00% | 100.00% |

### Prospective (6 repositories, 6 changes)

| Repository | Cases | Lifecycle TP / FP / FN / TN | Combined TP / FP / FN / TN | Uncertain | Precision | Recall |
| --- | ---: | --- | --- | --- | ---: | ---: |
| Apkawa/pytest-image-diff | 1 | 0 / 0 / 1 / 16 | 0 / 0 / 1 / 16 | 0 / 0 | — | 0.00% |
| coala/git-url-parse | 1 | 2 / 0 / 0 / 3 | 2 / 0 / 0 / 3 | 0 / 0 | 100.00% | 100.00% |
| mpyatishev/aioevents | 1 | 1 / 0 / 0 / 5 | 1 / 0 / 0 / 5 | 0 / 1 | 100.00% | 100.00% |
| pohmelie/pytest-automock | 1 | 0 / 0 / 14 / 1 | 0 / 0 / 14 / 1 | 0 / 0 | — | 0.00% |
| strongbugman/apiman | 1 | 0 / 0 / 6 / 2 | 0 / 0 / 6 / 2 | 0 / 0 | — | 0.00% |
| walison17/django-rest-firebase-auth | 1 | 1 / 6 / 0 / 6 | 1 / 6 / 0 / 6 | 0 / 0 | 14.29% | 100.00% |

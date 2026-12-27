# Project-level comparisons

Uncapped unchanged pool with draft source judgments. Improvement means weakly more TP and weakly fewer FP with at least one strict change. Worsening is the inverse. Mixed movements improve one and worsen the other. Compare counts and check the ID-level protected losses separately. Macro clusters follow the [release protocol](RELEASE.md).

## 483 development changes

| Reference | Candidate | Improved | Worsened | Mixed | Tied |
| --- | --- | --- | --- | --- | --- |
| shipped | atlas | 27 | 0 | 0 | 89 |
| atlas | source | 5 | 0 | 0 | 111 |
| atlas_conditional | combined | 9 | 0 | 0 | 107 |
| atlas | combined | 13 | 0 | 0 | 103 |

### TP / FP / FN by project

| Project | Cases | Production | Atlas | Atlas conditional | Source | Combined |
| --- | --- | --- | --- | --- | --- | --- |
| 12rambau/pytest-copie | 1 | 0/0/9 | 0/0/9 | 0/0/9 | 0/0/9 | 9/0/0 |
| Akshay-Sonare/dagflow | 1 | 46/16/0 | 46/16/0 | 46/16/0 | 46/16/0 | 46/16/0 |
| AndrewSpittlemeister/bytechomp | 1 | 3/17/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 |
| Apkawa/pytest-image-diff | 1 | 0/0/1 | 0/0/1 | 0/0/1 | 0/0/1 | 0/0/1 |
| AzisK/readsql | 1 | 2/2/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| ByteInternet/elasticmetrics | 1 | 4/0/3 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 |
| CITGuru/PyInquirer | 1 | 0/0/1 | 0/0/1 | 0/0/1 | 0/0/1 | 0/0/1 |
| CakeCrusher/mimicbot | 1 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 |
| Dineshkarthik/telegram_media_downloader | 1 | 8/3/0 | 8/3/0 | 8/3/0 | 8/3/0 | 8/3/0 |
| DreamLab/AsyncOpenStackClient | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| GeoStat-Framework/pentapy | 1 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 |
| Hackathonners/vania | 1 | 3/1/0 | 3/1/0 | 3/1/0 | 3/1/0 | 3/1/0 |
| JeroenDelcour/tplot | 1 | 11/0/0 | 11/0/0 | 11/0/0 | 11/0/0 | 11/0/0 |
| Kozea/Flask-WeasyPrint | 1 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 |
| MarcoGorelli/auto-walrus | 1 | 7/1/0 | 7/1/0 | 7/1/0 | 7/1/0 | 7/1/0 |
| OctaveLauby/olutils | 1 | 1/1/0 | 1/1/0 | 1/1/0 | 1/1/0 | 1/1/0 |
| OleksandrZhydyk/FastAPI-SQLAlchemy-Filters | 1 | 19/3/4 | 19/3/4 | 19/3/4 | 19/3/4 | 19/3/4 |
| Poio-NLP/pressagio | 1 | 2/2/1 | 2/2/1 | 2/2/1 | 2/2/1 | 2/2/1 |
| SeraphicCorp/py-switchbot-api | 1 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 |
| SuryaThiru/mlgauge | 1 | 3/15/0 | 3/15/0 | 3/15/0 | 3/15/0 | 3/15/0 |
| Tadaboody/good_smell | 1 | 2/2/0 | 2/2/0 | 2/2/0 | 2/2/0 | 2/2/0 |
| Undertone0809/cushy-storage | 1 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| almarklein/itemdb | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| anka-afk/astrbot_sowing_discord | 1 | 1/4/0 | 1/4/0 | 1/4/0 | 1/4/0 | 1/4/0 |
| arshadkazmi42/currency-symbols | 1 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 |
| azaghal/pydenticon | 1 | 1/4/0 | 1/4/0 | 1/4/0 | 1/4/0 | 1/4/0 |
| borntyping/python-colorlog | 1 | 1/13/0 | 1/13/0 | 1/13/0 | 1/13/0 | 1/13/0 |
| byBenPuls/robokassa | 1 | 3/0/4 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 |
| chireiden/python-ass | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| chrisbouchard/easyrepr | 1 | 8/1/0 | 8/1/0 | 8/1/0 | 8/1/0 | 8/1/0 |
| chrisdoherty4/python-case-converter | 1 | 9/0/0 | 9/0/0 | 9/0/0 | 9/0/0 | 9/0/0 |
| cjrh/aiorun | 1 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| coala/git-url-parse | 1 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| danpaquin/coinbasepro-python | 1 | 2/3/0 | 2/3/0 | 2/3/0 | 2/3/0 | 2/3/0 |
| davidmogar/cucco | 1 | 1/2/2 | 3/2/0 | 3/2/0 | 3/2/0 | 3/2/0 |
| davisd/python-scriptures | 1 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 |
| devolo/adaptavist | 1 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 |
| dolong2110/long-banking-system | 1 | 0/0/1 | 0/0/1 | 0/0/1 | 1/0/0 | 1/0/0 |
| duboviy/pybenchmark | 1 | 1/9/0 | 1/9/0 | 1/9/0 | 1/9/0 | 1/9/0 |
| enricostara/eventure | 1 | 2/1/0 | 2/1/0 | 2/1/0 | 2/1/0 | 2/1/0 |
| evilmarty/safari-bookmarks-cli | 1 | 11/22/0 | 11/9/0 | 11/9/0 | 11/9/0 | 11/9/0 |
| ferinazumaDEV/politeclient | 1 | 49/36/0 | 49/36/0 | 49/36/0 | 49/36/0 | 49/36/0 |
| flavors/django-graphql-extensions | 1 | 5/0/0 | 5/0/0 | 5/0/0 | 5/0/0 | 5/0/0 |
| florianmahner/tomlparse | 1 | 6/4/0 | 6/0/0 | 6/0/0 | 6/0/0 | 6/0/0 |
| frankV/flask-sendgrid | 1 | 5/6/0 | 5/6/0 | 5/6/0 | 5/6/0 | 5/6/0 |
| googlemaps/google-maps-services-python | 1 | 82/13/0 | 82/13/0 | 82/13/0 | 82/13/0 | 82/13/0 |
| h2non/filetype.py | 1 | 0/0/3 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 |
| h2non/riprova | 1 | 9/47/0 | 9/6/0 | 9/6/0 | 9/6/0 | 9/6/0 |
| hackebrot/poyo | 1 | 2/4/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| hedimanai-pro/toolops | 1 | 34/2/0 | 34/2/0 | 34/2/0 | 34/2/0 | 34/2/0 |
| hukkin/tomli | 1 | 0/13/0 | 0/13/0 | 0/13/0 | 0/0/0 | 0/0/0 |
| hukkin/tomli-w | 3 | 41/23/0 | 41/2/0 | 41/2/0 | 41/1/0 | 41/1/0 |
| hunyadi/pyopenapi | 1 | 0/0/4 | 0/0/4 | 0/0/4 | 0/0/4 | 0/0/4 |
| idlesign/torrentool | 1 | 0/6/1 | 1/1/0 | 1/1/0 | 1/1/0 | 1/1/0 |
| inueni/django-subadmin | 1 | 5/7/0 | 5/7/0 | 5/7/0 | 5/7/0 | 5/7/0 |
| inyutin/aiohttp_retry | 1 | 0/0/33 | 33/0/0 | 33/0/0 | 33/0/0 | 33/0/0 |
| jacobgil/confidenceinterval | 1 | 4/3/0 | 4/3/0 | 4/3/0 | 4/3/0 | 4/3/0 |
| jacobkrantz/Simple-HOHMM | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| jamesscottbrown/pyyed | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| jfilter/split-folders | 1 | 0/0/8 | 8/0/0 | 8/0/0 | 8/0/0 | 8/0/0 |
| jllorencetti/pytest-deadfixtures | 1 | 22/5/0 | 22/5/0 | 22/5/0 | 22/5/0 | 22/5/0 |
| kaelzhang/python-aioretry | 1 | 7/4/0 | 7/4/0 | 7/4/0 | 7/4/0 | 7/4/0 |
| kichik/email-scraper | 1 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 |
| kieran-ryan/pyprojectsort | 1 | 8/1/0 | 8/1/0 | 8/1/0 | 8/1/0 | 8/1/0 |
| lambdapioneer/busybee | 1 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 |
| life4/vaa | 1 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 |
| litl/backoff | 2 | 80/27/0 | 80/14/0 | 80/14/0 | 80/14/0 | 80/14/0 |
| lleites/topyn | 1 | 6/0/0 | 6/0/0 | 6/0/0 | 6/0/0 | 6/0/0 |
| lukasschwab/arxiv.py | 1 | 19/1/3 | 19/1/3 | 22/1/0 | 19/1/3 | 22/1/0 |
| melihcolpan/reqstorm | 1 | 34/0/0 | 34/0/0 | 34/0/0 | 34/0/0 | 34/0/0 |
| micmurawski/poetry-plugin-lambda-build | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| microsoft/localizationkit | 1 | 1/12/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| miguelteixeiraa/crinkle | 1 | 0/0/5 | 0/0/5 | 0/0/5 | 0/0/5 | 5/0/0 |
| modern-python/db-retry | 1 | 12/17/0 | 12/17/0 | 12/17/0 | 12/17/0 | 12/17/0 |
| mpyatishev/aioevents | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| nginxinc/crossplane | 1 | 34/0/0 | 34/0/0 | 34/0/0 | 34/0/0 | 34/0/0 |
| night-crawler/async-fetcher | 1 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 |
| numirias/pytest-json-report | 1 | 2/0/38 | 40/0/0 | 40/0/0 | 40/0/0 | 40/0/0 |
| orsinium-labs/astypes | 1 | 3/0/1 | 3/0/1 | 3/0/1 | 3/0/1 | 3/0/1 |
| paquiteau/hydra-callbacks | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| paulroujansky/pydeco | 1 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 |
| pckroon/hypothesis-networkx | 1 | 1/3/0 | 1/3/0 | 1/3/0 | 1/3/0 | 1/3/0 |
| pgnikolov/resilient-http | 1 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 |
| phillipdupuis/pydantic-to-typescript | 1 | 6/3/0 | 6/3/0 | 6/3/0 | 6/3/0 | 6/3/0 |
| podio/valideer | 1 | 10/52/0 | 10/52/0 | 10/52/0 | 10/52/0 | 10/52/0 |
| pohmelie/pytest-automock | 1 | 0/0/14 | 0/0/14 | 14/0/0 | 0/0/14 | 14/0/0 |
| promplate/partial-json-parser | 1 | 0/0/10 | 10/0/0 | 10/0/0 | 10/0/0 | 10/0/0 |
| pudo/normality | 1 | 6/3/0 | 6/3/0 | 6/3/0 | 6/3/0 | 6/3/0 |
| pytest-dev/pytest-freezer | 1 | 0/0/4 | 0/0/4 | 0/0/4 | 0/0/4 | 4/0/0 |
| python-humanize/humanize | 1 | 12/31/0 | 12/31/0 | 12/31/0 | 12/31/0 | 12/31/0 |
| rafa-acioly/animal_case | 1 | 1/2/0 | 1/2/0 | 1/2/0 | 1/0/0 | 1/0/0 |
| rayanht/paprika | 1 | 1/21/0 | 1/12/0 | 1/12/0 | 1/12/0 | 1/12/0 |
| remigermain/nested-multipart-parser | 1 | 16/1/0 | 16/0/0 | 16/0/0 | 16/0/0 | 16/0/0 |
| rezkam/persian | 1 | 0/0/5 | 5/0/0 | 5/0/0 | 5/0/0 | 5/0/0 |
| santinic/pampy | 1 | 1/32/4 | 5/1/0 | 5/1/0 | 5/1/0 | 5/1/0 |
| shosca/django-rest-dataclasses | 1 | 0/0/17 | 0/0/17 | 17/0/0 | 0/0/17 | 17/0/0 |
| simon-weber/gpsoauth | 1 | 1/2/0 | 1/2/0 | 1/2/0 | 1/2/0 | 1/2/0 |
| soldatov-ss/thanos | 1 | 1/3/0 | 1/3/0 | 1/3/0 | 1/3/0 | 1/3/0 |
| strongbugman/apiman | 1 | 0/0/6 | 0/0/6 | 6/0/0 | 0/0/6 | 6/0/0 |
| svdC1/scrape-do-python | 1 | 20/46/0 | 20/46/0 | 20/46/0 | 20/46/0 | 20/46/0 |
| syenchuk/smspdudecoder | 1 | 1/3/0 | 1/3/0 | 1/3/0 | 1/3/0 | 1/3/0 |
| tdegeus/conda_envfile | 1 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 |
| termcolor/termcolor | 1 | 2/1/0 | 2/1/0 | 2/1/0 | 2/1/0 | 2/1/0 |
| thrift-labs/thrift-fmt | 1 | 4/6/0 | 4/6/0 | 4/6/0 | 4/6/0 | 4/6/0 |
| tkem/cachetools | 1 | 10/12/0 | 10/9/0 | 10/9/0 | 10/9/0 | 10/9/0 |
| tsv1/rtry | 1 | 50/33/0 | 50/33/0 | 50/33/0 | 50/33/0 | 50/33/0 |
| tusharsadhwani/json5kit | 1 | 1/1/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| uiri/toml | 1 | 3/15/0 | 3/15/0 | 3/15/0 | 3/15/0 | 3/15/0 |
| valentinogagliardi/django-monitus | 1 | 0/0/1 | 0/0/1 | 0/0/1 | 0/0/1 | 0/0/1 |
| wachawo/checkcrontab | 1 | 6/13/2 | 8/13/0 | 8/13/0 | 8/13/0 | 8/13/0 |
| walison17/django-rest-firebase-auth | 1 | 1/6/0 | 1/6/0 | 1/6/0 | 1/6/0 | 1/6/0 |
| will-ockmore/httpx-retries | 1 | 50/7/0 | 50/0/0 | 50/0/0 | 50/0/0 | 50/0/0 |
| wojole/pytest-testconfig | 1 | 0/0/3 | 0/0/3 | 0/0/3 | 0/0/3 | 3/0/0 |
| wpjunior/tornado-retry-client | 1 | 11/0/0 | 11/0/0 | 11/0/0 | 11/0/0 | 11/0/0 |
| xlevus/python-diana | 1 | 0/0/6 | 0/0/6 | 0/0/6 | 6/0/0 | 6/0/0 |
| zaihui/hutils | 1 | 0/0/1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |

### Empty queues

**atlas** has 39 empty queues including 9 without eligible tests. Cases with eligible tests and no selections follow.

`atlas_forbidden`, `atlas_freezer`, `atlas_inject`, `atlas_limits`, `atlas_loaders`, `atlas_preprocess`, `atlas_processor`, `atlas_template`, `guard-direct`, `guard-ordinary`, `guard-standard`, `init-inert`, `init-reverse`, `life_fields`, `life_workers`, `retry-rebound`, `safe_color`, `safe_encode`, `safe_register`, `sem_expand`, `sem_schema`, `transfer-exit-closed`, `transfer-exit-lookup`, `transfer-exit-success`, `transfer-setup-custom`, `transfer-setup-late`, `transfer-setup-missing`, `wrapper-disabled`, `wrapper-factory_rebound`, `wrapper-unlocked`

**source** has 39 empty queues including 9 without eligible tests. Cases with eligible tests and no selections follow.

`atlas_forbidden`, `atlas_freezer`, `atlas_loaders`, `atlas_preprocess`, `atlas_processor`, `atlas_template`, `guard-direct`, `guard-ordinary`, `guard-standard`, `init-inert`, `init-reverse`, `life_fields`, `life_workers`, `retry-rebound`, `safe_color`, `safe_encode`, `safe_register`, `sem_expand`, `sem_schema`, `tomli_io`, `tomli_load`, `transfer-exit-closed`, `transfer-exit-lookup`, `transfer-exit-success`, `transfer-setup-custom`, `transfer-setup-late`, `transfer-setup-missing`, `wrapper-disabled`, `wrapper-factory_rebound`, `wrapper-unlocked`

**combined** has 32 empty queues including 9 without eligible tests. Cases with eligible tests and no selections follow.

`atlas_forbidden`, `atlas_preprocess`, `guard-direct`, `guard-ordinary`, `guard-standard`, `init-inert`, `init-reverse`, `life_workers`, `retry-rebound`, `safe_color`, `sem_expand`, `sem_schema`, `tomli_io`, `tomli_load`, `transfer-exit-closed`, `transfer-exit-lookup`, `transfer-exit-success`, `transfer-setup-custom`, `transfer-setup-late`, `transfer-setup-missing`, `wrapper-disabled`, `wrapper-factory_rebound`, `wrapper-unlocked`

## Previous Atlas panel

| Reference | Candidate | Improved | Worsened | Mixed | Tied |
| --- | --- | --- | --- | --- | --- |
| shipped | atlas | 0 | 0 | 0 | 23 |
| atlas | source | 3 | 0 | 0 | 20 |
| atlas_conditional | combined | 7 | 0 | 0 | 16 |
| atlas | combined | 7 | 0 | 0 | 16 |

### TP / FP / FN by project

| Project | Cases | Production | Atlas | Atlas conditional | Source | Combined |
| --- | --- | --- | --- | --- | --- | --- |
| 12rambau/pytest-copie | 1 | 0/0/9 | 0/0/9 | 0/0/9 | 0/0/9 | 9/0/0 |
| CakeCrusher/mimicbot | 1 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 |
| DreamLab/AsyncOpenStackClient | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| GeoStat-Framework/pentapy | 1 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 |
| Kozea/Flask-WeasyPrint | 1 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 |
| Tadaboody/good_smell | 1 | 2/2/0 | 2/2/0 | 2/2/0 | 2/2/0 | 2/2/0 |
| dolong2110/long-banking-system | 1 | 0/0/1 | 0/0/1 | 0/0/1 | 1/0/0 | 1/0/0 |
| duboviy/pybenchmark | 1 | 1/9/0 | 1/9/0 | 1/9/0 | 1/9/0 | 1/9/0 |
| frankV/flask-sendgrid | 1 | 5/6/0 | 5/6/0 | 5/6/0 | 5/6/0 | 5/6/0 |
| inueni/django-subadmin | 1 | 5/7/0 | 5/7/0 | 5/7/0 | 5/7/0 | 5/7/0 |
| jacobgil/confidenceinterval | 1 | 4/3/0 | 4/3/0 | 4/3/0 | 4/3/0 | 4/3/0 |
| jacobkrantz/Simple-HOHMM | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| kichik/email-scraper | 1 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 | 7/0/0 |
| lleites/topyn | 1 | 6/0/0 | 6/0/0 | 6/0/0 | 6/0/0 | 6/0/0 |
| miguelteixeiraa/crinkle | 1 | 0/0/5 | 0/0/5 | 0/0/5 | 0/0/5 | 5/0/0 |
| paulroujansky/pydeco | 1 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 | 1/5/0 |
| pytest-dev/pytest-freezer | 1 | 0/0/4 | 0/0/4 | 0/0/4 | 0/0/4 | 4/0/0 |
| rafa-acioly/animal_case | 1 | 1/2/0 | 1/2/0 | 1/2/0 | 1/0/0 | 1/0/0 |
| simon-weber/gpsoauth | 1 | 1/2/0 | 1/2/0 | 1/2/0 | 1/2/0 | 1/2/0 |
| thrift-labs/thrift-fmt | 1 | 4/6/0 | 4/6/0 | 4/6/0 | 4/6/0 | 4/6/0 |
| valentinogagliardi/django-monitus | 1 | 0/0/1 | 0/0/1 | 0/0/1 | 0/0/1 | 0/0/1 |
| wojole/pytest-testconfig | 1 | 0/0/3 | 0/0/3 | 0/0/3 | 0/0/3 | 3/0/0 |
| xlevus/python-diana | 1 | 0/0/6 | 0/0/6 | 0/0/6 | 6/0/0 | 6/0/0 |

### Empty queues

**atlas** has 8 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`atlas_forbidden`, `atlas_freezer`, `atlas_inject`, `atlas_limits`, `atlas_loaders`, `atlas_preprocess`, `atlas_processor`, `atlas_template`

**source** has 6 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`atlas_forbidden`, `atlas_freezer`, `atlas_loaders`, `atlas_preprocess`, `atlas_processor`, `atlas_template`

**combined** has 2 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`atlas_forbidden`, `atlas_preprocess`

## Prospective study

| Reference | Candidate | Improved | Worsened | Mixed | Tied |
| --- | --- | --- | --- | --- | --- |
| shipped | atlas | 0 | 0 | 0 | 25 |
| atlas | source | 0 | 0 | 0 | 25 |
| atlas_conditional | combined | 0 | 0 | 0 | 25 |
| atlas | combined | 0 | 0 | 0 | 25 |

### TP / FP / FN by project

| Project | Cases | Production | Atlas | Atlas conditional | Source | Combined |
| --- | --- | --- | --- | --- | --- | --- |
| FriendlyCaptcha/friendly-captcha-python | 1 | 7/1/0 | 7/1/0 | 7/1/0 | 7/1/0 | 7/1/0 |
| JSS95/curvesimilarities | 1 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| abilian/flask-vite | 1 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| alexmolas/suite | 1 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| alpsakaci/dino | 1 | 3/5/1 | 3/5/1 | 3/5/1 | 3/5/1 | 3/5/1 |
| dsal3389/cdi | 1 | 1/11/0 | 1/11/0 | 1/11/0 | 1/11/0 | 1/11/0 |
| fburic/pandance | 1 | 0/0/11 | 0/0/11 | 0/0/11 | 0/0/11 | 0/0/11 |
| j4asper/dmr.py | 1 | 0/0/8 | 0/0/8 | 0/0/8 | 0/0/8 | 0/0/8 |
| larsvonschaff/Django-mockingbird | 1 | 1/1/0 | 1/1/0 | 1/1/0 | 1/1/0 | 1/1/0 |
| loopwerk/django-rss-filter | 1 | 9/0/0 | 9/0/0 | 9/0/0 | 9/0/0 | 9/0/0 |
| luhuadong/mbti-test | 1 | 4/0/0 | 4/0/0 | 4/0/0 | 4/0/0 | 4/0/0 |
| maciej-gol/pytest-bisect-tests | 1 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 |
| mberr/torch-max-mem | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| mityax/rustimport | 1 | 0/0/4 | 0/0/4 | 0/0/4 | 0/0/4 | 0/0/4 |
| novakmi/pytest-pexpect | 1 | 2/0/4 | 2/0/4 | 2/0/4 | 2/0/4 | 2/0/4 |
| peterk/srt_equalizer | 1 | 2/5/0 | 2/5/0 | 2/5/0 | 2/5/0 | 2/5/0 |
| plasma-umass/pytest-cleanslate | 1 | 0/4/2 | 0/4/2 | 0/4/2 | 0/4/2 | 0/4/2 |
| rsanchezgarc/argParseFromDoc | 1 | 14/3/0 | 14/3/0 | 14/3/0 | 14/3/0 | 14/3/0 |
| softwareTestingResearch/pytest-ranking | 1 | 13/2/0 | 13/2/0 | 13/2/0 | 13/2/0 | 13/2/0 |
| sphinx-extensions2/sphinx-autodoc2 | 1 | 2/5/0 | 2/5/0 | 2/5/0 | 2/5/0 | 2/5/0 |
| sphinx-toolbox/sphinx-pyproject | 1 | 1/6/0 | 1/6/0 | 1/6/0 | 1/6/0 | 1/6/0 |
| tedotechnologies/util_kit | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| tpgillam/argparcel | 1 | 6/0/0 | 6/0/0 | 6/0/0 | 6/0/0 | 6/0/0 |
| vdmit11/sentinel-value | 1 | 4/1/0 | 4/1/0 | 4/1/0 | 4/1/0 | 4/1/0 |
| xga0/contraction_fix | 1 | 10/1/0 | 10/1/0 | 10/1/0 | 10/1/0 | 10/1/0 |

### Empty queues

**atlas** has 4 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`horizon_005`, `horizon_007`, `horizon_034`, `horizon_297`

**source** has 4 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`horizon_005`, `horizon_007`, `horizon_034`, `horizon_297`

**combined** has 4 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`horizon_005`, `horizon_007`, `horizon_034`, `horizon_297`

## General cohort

| Reference | Candidate | Improved | Worsened | Mixed | Tied |
| --- | --- | --- | --- | --- | --- |
| shipped | atlas | 0 | 0 | 0 | 12 |
| atlas | source | 0 | 0 | 0 | 12 |
| atlas_conditional | combined | 0 | 0 | 0 | 12 |
| atlas | combined | 0 | 0 | 0 | 12 |

### TP / FP / FN by project

| Project | Cases | Production | Atlas | Atlas conditional | Source | Combined |
| --- | --- | --- | --- | --- | --- | --- |
| FriendlyCaptcha/friendly-captcha-python | 1 | 7/1/0 | 7/1/0 | 7/1/0 | 7/1/0 | 7/1/0 |
| JSS95/curvesimilarities | 1 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| abilian/flask-vite | 1 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| fburic/pandance | 1 | 0/0/11 | 0/0/11 | 0/0/11 | 0/0/11 | 0/0/11 |
| j4asper/dmr.py | 1 | 0/0/8 | 0/0/8 | 0/0/8 | 0/0/8 | 0/0/8 |
| loopwerk/django-rss-filter | 1 | 9/0/0 | 9/0/0 | 9/0/0 | 9/0/0 | 9/0/0 |
| luhuadong/mbti-test | 1 | 4/0/0 | 4/0/0 | 4/0/0 | 4/0/0 | 4/0/0 |
| mityax/rustimport | 1 | 0/0/4 | 0/0/4 | 0/0/4 | 0/0/4 | 0/0/4 |
| peterk/srt_equalizer | 1 | 2/5/0 | 2/5/0 | 2/5/0 | 2/5/0 | 2/5/0 |
| sphinx-extensions2/sphinx-autodoc2 | 1 | 2/5/0 | 2/5/0 | 2/5/0 | 2/5/0 | 2/5/0 |
| vdmit11/sentinel-value | 1 | 4/1/0 | 4/1/0 | 4/1/0 | 4/1/0 | 4/1/0 |
| xga0/contraction_fix | 1 | 10/1/0 | 10/1/0 | 10/1/0 | 10/1/0 | 10/1/0 |

### Empty queues

**atlas** has 3 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`horizon_005`, `horizon_007`, `horizon_034`

**source** has 3 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`horizon_005`, `horizon_007`, `horizon_034`

**combined** has 3 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`horizon_005`, `horizon_007`, `horizon_034`

## Mechanism-enriched cohort

| Reference | Candidate | Improved | Worsened | Mixed | Tied |
| --- | --- | --- | --- | --- | --- |
| shipped | atlas | 0 | 0 | 0 | 13 |
| atlas | source | 0 | 0 | 0 | 13 |
| atlas_conditional | combined | 0 | 0 | 0 | 13 |
| atlas | combined | 0 | 0 | 0 | 13 |

### TP / FP / FN by project

| Project | Cases | Production | Atlas | Atlas conditional | Source | Combined |
| --- | --- | --- | --- | --- | --- | --- |
| alexmolas/suite | 1 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 |
| alpsakaci/dino | 1 | 3/5/1 | 3/5/1 | 3/5/1 | 3/5/1 | 3/5/1 |
| dsal3389/cdi | 1 | 1/11/0 | 1/11/0 | 1/11/0 | 1/11/0 | 1/11/0 |
| larsvonschaff/Django-mockingbird | 1 | 1/1/0 | 1/1/0 | 1/1/0 | 1/1/0 | 1/1/0 |
| maciej-gol/pytest-bisect-tests | 1 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 | 0/0/2 |
| mberr/torch-max-mem | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| novakmi/pytest-pexpect | 1 | 2/0/4 | 2/0/4 | 2/0/4 | 2/0/4 | 2/0/4 |
| plasma-umass/pytest-cleanslate | 1 | 0/4/2 | 0/4/2 | 0/4/2 | 0/4/2 | 0/4/2 |
| rsanchezgarc/argParseFromDoc | 1 | 14/3/0 | 14/3/0 | 14/3/0 | 14/3/0 | 14/3/0 |
| softwareTestingResearch/pytest-ranking | 1 | 13/2/0 | 13/2/0 | 13/2/0 | 13/2/0 | 13/2/0 |
| sphinx-toolbox/sphinx-pyproject | 1 | 1/6/0 | 1/6/0 | 1/6/0 | 1/6/0 | 1/6/0 |
| tedotechnologies/util_kit | 1 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| tpgillam/argparcel | 1 | 6/0/0 | 6/0/0 | 6/0/0 | 6/0/0 | 6/0/0 |

### Empty queues

**atlas** has 1 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`horizon_297`

**source** has 1 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`horizon_297`

**combined** has 1 empty queues including 0 without eligible tests. Cases with eligible tests and no selections follow.

`horizon_297`

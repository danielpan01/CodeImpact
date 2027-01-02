# Development comparison · milestone 112

[Method and limits](README.md) · [Machine result pin](receipt.json) · [Original measurements](../relay-fresh-v1/receipt.json)

The primary draft applies unless marked alternate. Each budget is per change after filtering. U denotes uncertain. Reduction is relative to the full population. A dash indicates an undefined rate. Evidence columns count confirmed operation, conditional operation, resolved dependency, conservative fallback, direct edit and remaining historical tags in that order. The disabled arm always matches WSGI. The machine report includes all projects, both drafts on the panel, edited-only populations, budget cuts, original orders, evidence categories, refusals and full new certificates.

## Primary panel by project

| Case | Project | Tests | 111 TP / FP / FN / TN | 112 Picks | 112 TP / FP / FN / TN | 112 U picked / total | 112 Precision | 112 Recall | 112 F1 | 112 Reduction | 112 Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [relay_008](../relay-fresh-v1/screen/relay_008.json) | pudo/typecast | 16 | 1 / 13 / 0 / 2 | 14 | 1 / 13 / 0 / 2 | 0 / 0 | 7.14% | 100.00% | 13.33% | 12.50% | 1 / 0 / 0 / 13 / 0 / 0 |
| [relay_011](../relay-fresh-v1/screen/relay_011.json) | iamseth/saltstack-vulcan | 7 | 1 / 0 / 0 / 6 | 1 | 1 / 0 / 0 / 6 | 0 / 0 | 100.00% | 100.00% | 100.00% | 85.71% | 1 / 0 / 0 / 0 / 0 / 0 |
| [relay_023](../relay-fresh-v1/screen/relay_023.json) | commoncrawl/cc-pyspark | 12 | 8 / 2 / 0 / 0 | 10 | 8 / 2 / 0 / 0 | 0 / 2 | 80.00% | 100.00% | 88.89% | 16.67% | 0 / 0 / 0 / 10 / 0 / 0 |
| [relay_040](../relay-fresh-v1/screen/relay_040.json) | pudo/prefixdate | 7 | 1 / 4 / 0 / 2 | 5 | 1 / 4 / 0 / 2 | 0 / 0 | 20.00% | 100.00% | 33.33% | 28.57% | 0 / 0 / 0 / 5 / 0 / 0 |
| [relay_050](../relay-fresh-v1/screen/relay_050.json) | hippiiee/osgint | 10 | 1 / 6 / 0 / 3 | 7 | 1 / 6 / 0 / 3 | 0 / 0 | 14.29% | 100.00% | 25.00% | 30.00% | 1 / 0 / 0 / 6 / 0 / 0 |
| [relay_054](../relay-fresh-v1/screen/relay_054.json) | CamDavidsonPilon/tdigest | 12 | 5 / 3 / 0 / 4 | 8 | 5 / 3 / 0 / 4 | 0 / 0 | 62.50% | 100.00% | 76.92% | 33.33% | 0 / 0 / 0 / 8 / 0 / 0 |
| [relay_061](../relay-fresh-v1/screen/relay_061.json) | mmerickel/pyramid_services | 15 | 0 / 0 / 9 / 6 | 9 | 9 / 0 / 0 / 6 | 0 / 0 | 100.00% | 100.00% | 100.00% | 40.00% | 0 / 9 / 0 / 0 / 0 / 0 |
| [relay_063](../relay-fresh-v1/screen/relay_063.json) | josuebrunel/spewe | 15 | 10 / 4 / 0 / 0 | 14 | 10 / 4 / 0 / 0 | 0 / 1 | 71.43% | 100.00% | 83.33% | 6.67% | 0 / 10 / 0 / 4 / 0 / 0 |
| [relay_067](../relay-fresh-v1/screen/relay_067.json) | piotrmaslanka/falcon-ratelimit | 2 | 0 / 0 / 1 / 1 | 0 | 0 / 0 / 1 / 1 | 0 / 0 | — | 0.00% | — | 100.00% | 0 / 0 / 0 / 0 / 0 / 0 |
| [relay_101](../relay-fresh-v1/screen/relay_101.json) | sheppard/offline-website-logger | 11 | 0 / 0 / 9 / 2 | 0 | 0 / 0 / 9 / 2 | 0 / 0 | — | 0.00% | — | 100.00% | 0 / 0 / 0 / 0 / 0 / 0 |
| [relay_105](../relay-fresh-v1/screen/relay_105.json) | PostHog/drf-exceptions-hog | 14 | 2 / 6 / 0 / 6 | 8 | 2 / 6 / 0 / 6 | 0 / 0 | 25.00% | 100.00% | 40.00% | 42.86% | 2 / 0 / 6 / 0 / 0 / 0 |
| [relay_110](../relay-fresh-v1/screen/relay_110.json) | bohea/sanic-limiter | 11 | 8 / 2 / 1 / 0 | 10 | 8 / 2 / 1 / 0 | 0 / 0 | 80.00% | 88.89% | 84.21% | 9.09% | 0 / 0 / 0 / 10 / 0 / 0 |
| [relay_177](../relay-fresh-v1/screen/relay_177.json) | best-doctor/flake8-class-attributes-order | 12 | 0 / 0 / 7 / 5 | 0 | 0 / 0 / 7 / 5 | 0 / 0 | — | 0.00% | — | 100.00% | 0 / 0 / 0 / 0 / 0 / 0 |
| [relay_178](../relay-fresh-v1/screen/relay_178.json) | aljp/drf_model_pusher | 18 | 3 / 1 / 0 / 14 | 4 | 3 / 1 / 0 / 14 | 0 / 0 | 75.00% | 100.00% | 85.71% | 77.78% | 0 / 0 / 0 / 4 / 0 / 0 |
| [relay_184](../relay-fresh-v1/screen/relay_184.json) | chrisseto/django-include | 10 | 4 / 6 / 0 / 0 | 10 | 4 / 6 / 0 / 0 | 0 / 0 | 40.00% | 100.00% | 57.14% | 0.00% | 0 / 0 / 0 / 10 / 0 / 0 |
| [relay_186](../relay-fresh-v1/screen/relay_186.json) | kiwicom/structlog-sentry | 18 | 0 / 0 / 4 / 14 | 0 | 0 / 0 / 4 / 14 | 0 / 0 | — | 0.00% | — | 100.00% | 0 / 0 / 0 / 0 / 0 / 0 |
| [relay_205](../relay-fresh-v1/screen/relay_205.json) | seung-lab/torchfields | 4 | 2 / 1 / 0 / 1 | 3 | 2 / 1 / 0 / 1 | 0 / 0 | 66.67% | 100.00% | 80.00% | 25.00% | 0 / 0 / 0 / 3 / 0 / 0 |
| [relay_221](../relay-fresh-v1/screen/relay_221.json) | ruotianluo/lmdbdict | 11 | 8 / 0 / 0 / 3 | 8 | 8 / 0 / 0 / 3 | 0 / 0 | 100.00% | 100.00% | 100.00% | 27.27% | 5 / 0 / 0 / 3 / 0 / 0 |
| [relay_256](../relay-fresh-v1/screen/relay_256.json) | amyangfei/GorMW | 16 | 1 / 0 / 0 / 15 | 1 | 1 / 0 / 0 / 15 | 0 / 0 | 100.00% | 100.00% | 100.00% | 93.75% | 0 / 0 / 0 / 1 / 0 / 0 |
| [relay_258](../relay-fresh-v1/screen/relay_258.json) | CleitonDeLima/django-login-required-middleware | 13 | 0 / 1 / 4 / 8 | 1 | 0 / 1 / 4 / 8 | 0 / 0 | 0.00% | 0.00% | 0.00% | 92.31% | 0 / 0 / 0 / 1 / 0 / 0 |

## Panel · unchanged

| Budget | Engine | Picks | TP / FP / FN / TN | U picked / total | Precision | Recall | F1 | Reduction | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | shipped | 15 | 8 / 7 / 82 / 134 | 0 / 3 | 53.33% | 8.89% | 15.24% | 93.59% | 0 / 0 / 3 / 12 / 0 / 0 |
| 1 | compass | 15 | 8 / 7 / 82 / 134 | 0 / 3 | 53.33% | 8.89% | 15.24% | 93.59% | 3 / 0 / 1 / 11 / 0 / 0 |
| 1 | relay | 15 | 8 / 7 / 82 / 134 | 0 / 3 | 53.33% | 8.89% | 15.24% | 93.59% | 3 / 0 / 1 / 11 / 0 / 0 |
| 1 | wsgi | 15 | 8 / 7 / 82 / 134 | 0 / 3 | 53.33% | 8.89% | 15.24% | 93.59% | 3 / 0 / 1 / 11 / 0 / 0 |
| 1 | disabled | 15 | 8 / 7 / 82 / 134 | 0 / 3 | 53.33% | 8.89% | 15.24% | 93.59% | 3 / 0 / 1 / 11 / 0 / 0 |
| 1 | enabled | 16 | 9 / 7 / 81 / 134 | 0 / 3 | 56.25% | 10.00% | 16.98% | 93.16% | 3 / 1 / 1 / 11 / 0 / 0 |
| 3 | shipped | 39 | 20 / 19 / 70 / 122 | 0 / 3 | 51.28% | 22.22% | 31.01% | 83.33% | 0 / 0 / 5 / 34 / 0 / 0 |
| 3 | compass | 39 | 20 / 19 / 70 / 122 | 0 / 3 | 51.28% | 22.22% | 31.01% | 83.33% | 4 / 0 / 3 / 32 / 0 / 0 |
| 3 | relay | 39 | 20 / 19 / 70 / 122 | 0 / 3 | 51.28% | 22.22% | 31.01% | 83.33% | 4 / 0 / 3 / 32 / 0 / 0 |
| 3 | wsgi | 39 | 20 / 19 / 70 / 122 | 0 / 3 | 51.28% | 22.22% | 31.01% | 83.33% | 4 / 0 / 3 / 32 / 0 / 0 |
| 3 | disabled | 39 | 20 / 19 / 70 / 122 | 0 / 3 | 51.28% | 22.22% | 31.01% | 83.33% | 4 / 0 / 3 / 32 / 0 / 0 |
| 3 | enabled | 42 | 23 / 19 / 67 / 122 | 0 / 3 | 54.76% | 25.56% | 34.85% | 82.05% | 4 / 3 / 3 / 32 / 0 / 0 |
| 5 | shipped | 59 | 26 / 33 / 64 / 108 | 0 / 3 | 44.07% | 28.89% | 34.90% | 74.79% | 0 / 0 / 7 / 52 / 0 / 0 |
| 5 | compass | 59 | 26 / 33 / 64 / 108 | 0 / 3 | 44.07% | 28.89% | 34.90% | 74.79% | 7 / 0 / 4 / 48 / 0 / 0 |
| 5 | relay | 59 | 26 / 33 / 64 / 108 | 0 / 3 | 44.07% | 28.89% | 34.90% | 74.79% | 7 / 0 / 4 / 48 / 0 / 0 |
| 5 | wsgi | 60 | 27 / 33 / 63 / 108 | 0 / 3 | 45.00% | 30.00% | 36.00% | 74.36% | 7 / 1 / 4 / 48 / 0 / 0 |
| 5 | disabled | 60 | 27 / 33 / 63 / 108 | 0 / 3 | 45.00% | 30.00% | 36.00% | 74.36% | 7 / 1 / 4 / 48 / 0 / 0 |
| 5 | enabled | 65 | 32 / 33 / 58 / 108 | 0 / 3 | 49.23% | 35.56% | 41.29% | 72.22% | 7 / 6 / 4 / 48 / 0 / 0 |
| 10 | shipped | 89 | 44 / 45 / 46 / 96 | 0 / 3 | 49.44% | 48.89% | 49.16% | 61.97% | 0 / 0 / 9 / 80 / 0 / 0 |
| 10 | compass | 90 | 45 / 45 / 45 / 96 | 0 / 3 | 50.00% | 50.00% | 50.00% | 61.54% | 10 / 0 / 6 / 74 / 0 / 0 |
| 10 | relay | 90 | 45 / 45 / 45 / 96 | 0 / 3 | 50.00% | 50.00% | 50.00% | 61.54% | 10 / 0 / 6 / 74 / 0 / 0 |
| 10 | wsgi | 96 | 51 / 45 / 39 / 96 | 0 / 3 | 53.12% | 56.67% | 54.84% | 58.97% | 10 / 6 / 6 / 74 / 0 / 0 |
| 10 | disabled | 96 | 51 / 45 / 39 / 96 | 0 / 3 | 53.12% | 56.67% | 54.84% | 58.97% | 10 / 6 / 6 / 74 / 0 / 0 |
| 10 | enabled | 105 | 60 / 45 / 30 / 96 | 0 / 3 | 57.14% | 66.67% | 61.54% | 55.13% | 10 / 15 / 6 / 74 / 0 / 0 |
| all | shipped | 93 | 44 / 49 / 46 / 92 | 0 / 3 | 47.31% | 48.89% | 48.09% | 60.26% | 0 / 0 / 9 / 84 / 0 / 0 |
| all | compass | 94 | 45 / 49 / 45 / 92 | 0 / 3 | 47.87% | 50.00% | 48.91% | 59.83% | 10 / 0 / 6 / 78 / 0 / 0 |
| all | relay | 94 | 45 / 49 / 45 / 92 | 0 / 3 | 47.87% | 50.00% | 48.91% | 59.83% | 10 / 0 / 6 / 78 / 0 / 0 |
| all | wsgi | 104 | 55 / 49 / 35 / 92 | 0 / 3 | 52.88% | 61.11% | 56.70% | 55.56% | 10 / 10 / 6 / 78 / 0 / 0 |
| all | disabled | 104 | 55 / 49 / 35 / 92 | 0 / 3 | 52.88% | 61.11% | 56.70% | 55.56% | 10 / 10 / 6 / 78 / 0 / 0 |
| all | enabled | 113 | 64 / 49 / 26 / 92 | 0 / 3 | 56.64% | 71.11% | 63.05% | 51.71% | 10 / 19 / 6 / 78 / 0 / 0 |

## Panel · whole

| Budget | Engine | Picks | TP / FP / FN / TN | U picked / total | Precision | Recall | F1 | Reduction | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | shipped | 16 | 12 / 4 / 84 / 137 | 0 / 3 | 75.00% | 12.50% | 21.43% | 93.33% | 0 / 0 / 1 / 10 / 5 / 0 |
| 1 | compass | 16 | 12 / 4 / 84 / 137 | 0 / 3 | 75.00% | 12.50% | 21.43% | 93.33% | 2 / 0 / 0 / 9 / 5 / 0 |
| 1 | relay | 16 | 12 / 4 / 84 / 137 | 0 / 3 | 75.00% | 12.50% | 21.43% | 93.33% | 2 / 0 / 0 / 9 / 5 / 0 |
| 1 | wsgi | 16 | 12 / 4 / 84 / 137 | 0 / 3 | 75.00% | 12.50% | 21.43% | 93.33% | 2 / 0 / 0 / 9 / 5 / 0 |
| 1 | disabled | 16 | 12 / 4 / 84 / 137 | 0 / 3 | 75.00% | 12.50% | 21.43% | 93.33% | 2 / 0 / 0 / 9 / 5 / 0 |
| 1 | enabled | 16 | 12 / 4 / 84 / 137 | 0 / 3 | 75.00% | 12.50% | 21.43% | 93.33% | 2 / 0 / 0 / 9 / 5 / 0 |
| 3 | shipped | 40 | 26 / 14 / 70 / 127 | 0 / 3 | 65.00% | 27.08% | 38.24% | 83.33% | 0 / 0 / 4 / 30 / 6 / 0 |
| 3 | compass | 40 | 26 / 14 / 70 / 127 | 0 / 3 | 65.00% | 27.08% | 38.24% | 83.33% | 4 / 0 / 2 / 28 / 6 / 0 |
| 3 | relay | 40 | 26 / 14 / 70 / 127 | 0 / 3 | 65.00% | 27.08% | 38.24% | 83.33% | 4 / 0 / 2 / 28 / 6 / 0 |
| 3 | wsgi | 40 | 26 / 14 / 70 / 127 | 0 / 3 | 65.00% | 27.08% | 38.24% | 83.33% | 4 / 0 / 2 / 28 / 6 / 0 |
| 3 | disabled | 40 | 26 / 14 / 70 / 127 | 0 / 3 | 65.00% | 27.08% | 38.24% | 83.33% | 4 / 0 / 2 / 28 / 6 / 0 |
| 3 | enabled | 42 | 28 / 14 / 68 / 127 | 0 / 3 | 66.67% | 29.17% | 40.58% | 82.50% | 4 / 2 / 2 / 28 / 6 / 0 |
| 5 | shipped | 60 | 31 / 29 / 65 / 112 | 0 / 3 | 51.67% | 32.29% | 39.74% | 75.00% | 0 / 0 / 6 / 48 / 6 / 0 |
| 5 | compass | 60 | 31 / 29 / 65 / 112 | 0 / 3 | 51.67% | 32.29% | 39.74% | 75.00% | 6 / 0 / 4 / 44 / 6 / 0 |
| 5 | relay | 60 | 31 / 29 / 65 / 112 | 0 / 3 | 51.67% | 32.29% | 39.74% | 75.00% | 6 / 0 / 4 / 44 / 6 / 0 |
| 5 | wsgi | 61 | 32 / 29 / 64 / 112 | 0 / 3 | 52.46% | 33.33% | 40.76% | 74.58% | 6 / 1 / 4 / 44 / 6 / 0 |
| 5 | disabled | 61 | 32 / 29 / 64 / 112 | 0 / 3 | 52.46% | 33.33% | 40.76% | 74.58% | 6 / 1 / 4 / 44 / 6 / 0 |
| 5 | enabled | 65 | 36 / 29 / 60 / 112 | 0 / 3 | 55.38% | 37.50% | 44.72% | 72.92% | 6 / 5 / 4 / 44 / 6 / 0 |
| 10 | shipped | 93 | 49 / 44 / 47 / 97 | 0 / 3 | 52.69% | 51.04% | 51.85% | 61.25% | 0 / 0 / 9 / 78 / 6 / 0 |
| 10 | compass | 94 | 50 / 44 / 46 / 97 | 0 / 3 | 53.19% | 52.08% | 52.63% | 60.83% | 10 / 0 / 6 / 72 / 6 / 0 |
| 10 | relay | 94 | 50 / 44 / 46 / 97 | 0 / 3 | 53.19% | 52.08% | 52.63% | 60.83% | 10 / 0 / 6 / 72 / 6 / 0 |
| 10 | wsgi | 100 | 56 / 44 / 40 / 97 | 0 / 3 | 56.00% | 58.33% | 57.14% | 58.33% | 10 / 6 / 6 / 72 / 6 / 0 |
| 10 | disabled | 100 | 56 / 44 / 40 / 97 | 0 / 3 | 56.00% | 58.33% | 57.14% | 58.33% | 10 / 6 / 6 / 72 / 6 / 0 |
| 10 | enabled | 109 | 65 / 44 / 31 / 97 | 0 / 3 | 59.63% | 67.71% | 63.41% | 54.58% | 10 / 15 / 6 / 72 / 6 / 0 |
| all | shipped | 99 | 50 / 49 / 46 / 92 | 0 / 3 | 50.51% | 52.08% | 51.28% | 58.75% | 0 / 0 / 9 / 84 / 6 / 0 |
| all | compass | 100 | 51 / 49 / 45 / 92 | 0 / 3 | 51.00% | 53.12% | 52.04% | 58.33% | 10 / 0 / 6 / 78 / 6 / 0 |
| all | relay | 100 | 51 / 49 / 45 / 92 | 0 / 3 | 51.00% | 53.12% | 52.04% | 58.33% | 10 / 0 / 6 / 78 / 6 / 0 |
| all | wsgi | 110 | 61 / 49 / 35 / 92 | 0 / 3 | 55.45% | 63.54% | 59.22% | 54.17% | 10 / 10 / 6 / 78 / 6 / 0 |
| all | disabled | 110 | 61 / 49 / 35 / 92 | 0 / 3 | 55.45% | 63.54% | 59.22% | 54.17% | 10 / 10 / 6 / 78 / 6 / 0 |
| all | enabled | 119 | 70 / 49 / 26 / 92 | 0 / 3 | 58.82% | 72.92% | 65.12% | 50.42% | 10 / 19 / 6 / 78 / 6 / 0 |

## Panel · edited

| Budget | Engine | Picks | TP / FP / FN / TN | U picked / total | Precision | Recall | F1 | Reduction | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | shipped | 5 | 5 / 0 / 1 / 0 | 0 / 0 | 100.00% | 83.33% | 90.91% | 16.67% | 0 / 0 / 0 / 0 / 5 / 0 |
| 1 | compass | 5 | 5 / 0 / 1 / 0 | 0 / 0 | 100.00% | 83.33% | 90.91% | 16.67% | 0 / 0 / 0 / 0 / 5 / 0 |
| 1 | relay | 5 | 5 / 0 / 1 / 0 | 0 / 0 | 100.00% | 83.33% | 90.91% | 16.67% | 0 / 0 / 0 / 0 / 5 / 0 |
| 1 | wsgi | 5 | 5 / 0 / 1 / 0 | 0 / 0 | 100.00% | 83.33% | 90.91% | 16.67% | 0 / 0 / 0 / 0 / 5 / 0 |
| 1 | disabled | 5 | 5 / 0 / 1 / 0 | 0 / 0 | 100.00% | 83.33% | 90.91% | 16.67% | 0 / 0 / 0 / 0 / 5 / 0 |
| 1 | enabled | 5 | 5 / 0 / 1 / 0 | 0 / 0 | 100.00% | 83.33% | 90.91% | 16.67% | 0 / 0 / 0 / 0 / 5 / 0 |
| 3 | shipped | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 3 | compass | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 3 | relay | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 3 | wsgi | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 3 | disabled | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 3 | enabled | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 5 | shipped | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 5 | compass | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 5 | relay | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 5 | wsgi | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 5 | disabled | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 5 | enabled | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 10 | shipped | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 10 | compass | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 10 | relay | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 10 | wsgi | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 10 | disabled | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| 10 | enabled | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| all | shipped | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| all | compass | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| all | relay | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| all | wsgi | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| all | disabled | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |
| all | enabled | 6 | 6 / 0 / 0 / 0 | 0 / 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0 / 0 / 0 / 0 / 6 / 0 |

## Alternate · unchanged

| Budget | Engine | Picks | TP / FP / FN / TN | U picked / total | Precision | Recall | F1 | Reduction | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | shipped | 15 | 8 / 7 / 82 / 135 | 0 / 2 | 53.33% | 8.89% | 15.24% | 93.59% | 0 / 0 / 3 / 12 / 0 / 0 |
| 1 | compass | 15 | 8 / 7 / 82 / 135 | 0 / 2 | 53.33% | 8.89% | 15.24% | 93.59% | 3 / 0 / 1 / 11 / 0 / 0 |
| 1 | relay | 15 | 8 / 7 / 82 / 135 | 0 / 2 | 53.33% | 8.89% | 15.24% | 93.59% | 3 / 0 / 1 / 11 / 0 / 0 |
| 1 | wsgi | 15 | 8 / 7 / 82 / 135 | 0 / 2 | 53.33% | 8.89% | 15.24% | 93.59% | 3 / 0 / 1 / 11 / 0 / 0 |
| 1 | disabled | 15 | 8 / 7 / 82 / 135 | 0 / 2 | 53.33% | 8.89% | 15.24% | 93.59% | 3 / 0 / 1 / 11 / 0 / 0 |
| 1 | enabled | 16 | 9 / 7 / 81 / 135 | 0 / 2 | 56.25% | 10.00% | 16.98% | 93.16% | 3 / 1 / 1 / 11 / 0 / 0 |
| 3 | shipped | 39 | 20 / 19 / 70 / 123 | 0 / 2 | 51.28% | 22.22% | 31.01% | 83.33% | 0 / 0 / 5 / 34 / 0 / 0 |
| 3 | compass | 39 | 20 / 19 / 70 / 123 | 0 / 2 | 51.28% | 22.22% | 31.01% | 83.33% | 4 / 0 / 3 / 32 / 0 / 0 |
| 3 | relay | 39 | 20 / 19 / 70 / 123 | 0 / 2 | 51.28% | 22.22% | 31.01% | 83.33% | 4 / 0 / 3 / 32 / 0 / 0 |
| 3 | wsgi | 39 | 20 / 19 / 70 / 123 | 0 / 2 | 51.28% | 22.22% | 31.01% | 83.33% | 4 / 0 / 3 / 32 / 0 / 0 |
| 3 | disabled | 39 | 20 / 19 / 70 / 123 | 0 / 2 | 51.28% | 22.22% | 31.01% | 83.33% | 4 / 0 / 3 / 32 / 0 / 0 |
| 3 | enabled | 42 | 23 / 19 / 67 / 123 | 0 / 2 | 54.76% | 25.56% | 34.85% | 82.05% | 4 / 3 / 3 / 32 / 0 / 0 |
| 5 | shipped | 59 | 24 / 34 / 66 / 108 | 1 / 2 | 41.38% | 26.67% | 32.43% | 74.79% | 0 / 0 / 7 / 52 / 0 / 0 |
| 5 | compass | 59 | 24 / 34 / 66 / 108 | 1 / 2 | 41.38% | 26.67% | 32.43% | 74.79% | 7 / 0 / 4 / 48 / 0 / 0 |
| 5 | relay | 59 | 24 / 34 / 66 / 108 | 1 / 2 | 41.38% | 26.67% | 32.43% | 74.79% | 7 / 0 / 4 / 48 / 0 / 0 |
| 5 | wsgi | 60 | 25 / 34 / 65 / 108 | 1 / 2 | 42.37% | 27.78% | 33.56% | 74.36% | 7 / 1 / 4 / 48 / 0 / 0 |
| 5 | disabled | 60 | 25 / 34 / 65 / 108 | 1 / 2 | 42.37% | 27.78% | 33.56% | 74.36% | 7 / 1 / 4 / 48 / 0 / 0 |
| 5 | enabled | 65 | 30 / 34 / 60 / 108 | 1 / 2 | 46.88% | 33.33% | 38.96% | 72.22% | 7 / 6 / 4 / 48 / 0 / 0 |
| 10 | shipped | 89 | 42 / 46 / 48 / 96 | 1 / 2 | 47.73% | 46.67% | 47.19% | 61.97% | 0 / 0 / 9 / 80 / 0 / 0 |
| 10 | compass | 90 | 43 / 46 / 47 / 96 | 1 / 2 | 48.31% | 47.78% | 48.04% | 61.54% | 10 / 0 / 6 / 74 / 0 / 0 |
| 10 | relay | 90 | 43 / 46 / 47 / 96 | 1 / 2 | 48.31% | 47.78% | 48.04% | 61.54% | 10 / 0 / 6 / 74 / 0 / 0 |
| 10 | wsgi | 96 | 49 / 46 / 41 / 96 | 1 / 2 | 51.58% | 54.44% | 52.97% | 58.97% | 10 / 6 / 6 / 74 / 0 / 0 |
| 10 | disabled | 96 | 49 / 46 / 41 / 96 | 1 / 2 | 51.58% | 54.44% | 52.97% | 58.97% | 10 / 6 / 6 / 74 / 0 / 0 |
| 10 | enabled | 105 | 58 / 46 / 32 / 96 | 1 / 2 | 55.77% | 64.44% | 59.79% | 55.13% | 10 / 15 / 6 / 74 / 0 / 0 |
| all | shipped | 93 | 42 / 50 / 48 / 92 | 1 / 2 | 45.65% | 46.67% | 46.15% | 60.26% | 0 / 0 / 9 / 84 / 0 / 0 |
| all | compass | 94 | 43 / 50 / 47 / 92 | 1 / 2 | 46.24% | 47.78% | 46.99% | 59.83% | 10 / 0 / 6 / 78 / 0 / 0 |
| all | relay | 94 | 43 / 50 / 47 / 92 | 1 / 2 | 46.24% | 47.78% | 46.99% | 59.83% | 10 / 0 / 6 / 78 / 0 / 0 |
| all | wsgi | 104 | 53 / 50 / 37 / 92 | 1 / 2 | 51.46% | 58.89% | 54.92% | 55.56% | 10 / 10 / 6 / 78 / 0 / 0 |
| all | disabled | 104 | 53 / 50 / 37 / 92 | 1 / 2 | 51.46% | 58.89% | 54.92% | 55.56% | 10 / 10 / 6 / 78 / 0 / 0 |
| all | enabled | 113 | 62 / 50 / 28 / 92 | 1 / 2 | 55.36% | 68.89% | 61.39% | 51.71% | 10 / 19 / 6 / 78 / 0 / 0 |

## Historical · unchanged

| Budget | Engine | Picks | TP / FP / FN / TN | U picked / total | Precision | Recall | F1 | Reduction | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | shipped | 535 | 219 / 100 / 1454 / 2222 | 216 / 468 | 68.65% | 13.09% | 21.99% | 88.01% | 0 / 0 / 108 / 427 / 0 / 0 |
| 1 | compass | 560 | 266 / 72 / 1407 / 2250 | 222 / 468 | 78.70% | 15.90% | 26.45% | 87.45% | 202 / 16 / 56 / 261 / 0 / 25 |
| 1 | relay | 561 | 267 / 72 / 1406 / 2250 | 222 / 468 | 78.76% | 15.96% | 26.54% | 87.43% | 202 / 17 / 56 / 261 / 0 / 25 |
| 1 | wsgi | 561 | 267 / 72 / 1406 / 2250 | 222 / 468 | 78.76% | 15.96% | 26.54% | 87.43% | 202 / 17 / 56 / 261 / 0 / 25 |
| 1 | disabled | 561 | 267 / 72 / 1406 / 2250 | 222 / 468 | 78.76% | 15.96% | 26.54% | 87.43% | 202 / 17 / 56 / 261 / 0 / 25 |
| 1 | enabled | 561 | 267 / 72 / 1406 / 2250 | 222 / 468 | 78.76% | 15.96% | 26.54% | 87.43% | 202 / 17 / 56 / 261 / 0 / 25 |
| 3 | shipped | 1008 | 412 / 238 / 1261 / 2084 | 358 / 468 | 63.38% | 24.63% | 35.47% | 77.41% | 0 / 0 / 203 / 805 / 0 / 0 |
| 3 | compass | 1073 | 525 / 185 / 1148 / 2137 | 363 / 468 | 73.94% | 31.38% | 44.06% | 75.96% | 331 / 29 / 107 / 555 / 0 / 51 |
| 3 | relay | 1077 | 529 / 185 / 1144 / 2137 | 363 / 468 | 74.09% | 31.62% | 44.32% | 75.87% | 331 / 33 / 107 / 555 / 0 / 51 |
| 3 | wsgi | 1077 | 529 / 185 / 1144 / 2137 | 363 / 468 | 74.09% | 31.62% | 44.32% | 75.87% | 331 / 33 / 107 / 555 / 0 / 51 |
| 3 | disabled | 1077 | 529 / 185 / 1144 / 2137 | 363 / 468 | 74.09% | 31.62% | 44.32% | 75.87% | 331 / 33 / 107 / 555 / 0 / 51 |
| 3 | enabled | 1077 | 529 / 185 / 1144 / 2137 | 363 / 468 | 74.09% | 31.62% | 44.32% | 75.87% | 331 / 33 / 107 / 555 / 0 / 51 |
| 5 | shipped | 1270 | 548 / 353 / 1125 / 1969 | 369 / 468 | 60.82% | 32.76% | 42.58% | 71.54% | 0 / 0 / 270 / 1000 / 0 / 0 |
| 5 | compass | 1370 | 718 / 277 / 955 / 2045 | 375 / 468 | 72.16% | 42.92% | 53.82% | 69.30% | 423 / 40 / 145 / 692 / 0 / 70 |
| 5 | relay | 1378 | 726 / 277 / 947 / 2045 | 375 / 468 | 72.38% | 43.40% | 54.26% | 69.12% | 423 / 48 / 145 / 692 / 0 / 70 |
| 5 | wsgi | 1378 | 726 / 277 / 947 / 2045 | 375 / 468 | 72.38% | 43.40% | 54.26% | 69.12% | 423 / 48 / 145 / 692 / 0 / 70 |
| 5 | disabled | 1378 | 726 / 277 / 947 / 2045 | 375 / 468 | 72.38% | 43.40% | 54.26% | 69.12% | 423 / 48 / 145 / 692 / 0 / 70 |
| 5 | enabled | 1378 | 726 / 277 / 947 / 2045 | 375 / 468 | 72.38% | 43.40% | 54.26% | 69.12% | 423 / 48 / 145 / 692 / 0 / 70 |
| 10 | shipped | 1721 | 781 / 555 / 892 / 1767 | 385 / 468 | 58.46% | 46.68% | 51.91% | 61.44% | 0 / 0 / 366 / 1355 / 0 / 0 |
| 10 | compass | 1838 | 1009 / 438 / 664 / 1884 | 391 / 468 | 69.73% | 60.31% | 64.68% | 58.82% | 567 / 53 / 202 / 922 / 0 / 94 |
| 10 | relay | 1851 | 1022 / 438 / 651 / 1884 | 391 / 468 | 70.00% | 61.09% | 65.24% | 58.53% | 567 / 66 / 202 / 922 / 0 / 94 |
| 10 | wsgi | 1851 | 1022 / 438 / 651 / 1884 | 391 / 468 | 70.00% | 61.09% | 65.24% | 58.53% | 567 / 66 / 202 / 922 / 0 / 94 |
| 10 | disabled | 1851 | 1022 / 438 / 651 / 1884 | 391 / 468 | 70.00% | 61.09% | 65.24% | 58.53% | 567 / 66 / 202 / 922 / 0 / 94 |
| 10 | enabled | 1851 | 1022 / 438 / 651 / 1884 | 391 / 468 | 70.00% | 61.09% | 65.24% | 58.53% | 567 / 66 / 202 / 922 / 0 / 94 |
| all | shipped | 2814 | 1316 / 1085 / 357 / 1237 | 413 / 468 | 54.81% | 78.66% | 64.60% | 36.95% | 0 / 0 / 428 / 2386 / 0 / 0 |
| all | compass | 2846 | 1600 / 829 / 73 / 1493 | 417 / 468 | 65.87% | 95.64% | 78.01% | 36.23% | 979 / 65 / 216 / 1446 / 0 / 140 |
| all | relay | 2859 | 1613 / 829 / 60 / 1493 | 417 / 468 | 66.05% | 96.41% | 78.40% | 35.94% | 979 / 78 / 216 / 1446 / 0 / 140 |
| all | wsgi | 2859 | 1613 / 829 / 60 / 1493 | 417 / 468 | 66.05% | 96.41% | 78.40% | 35.94% | 979 / 78 / 216 / 1446 / 0 / 140 |
| all | disabled | 2859 | 1613 / 829 / 60 / 1493 | 417 / 468 | 66.05% | 96.41% | 78.40% | 35.94% | 979 / 78 / 216 / 1446 / 0 / 140 |
| all | enabled | 2859 | 1613 / 829 / 60 / 1493 | 417 / 468 | 66.05% | 96.41% | 78.40% | 35.94% | 979 / 78 / 216 / 1446 / 0 / 140 |

## Historical · whole

| Budget | Engine | Picks | TP / FP / FN / TN | U picked / total | Precision | Recall | F1 | Reduction | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | shipped | 553 | 260 / 78 / 1695 / 2244 | 215 / 469 | 76.92% | 13.30% | 22.68% | 88.35% | 0 / 0 / 80 / 382 / 91 / 0 |
| 1 | compass | 572 | 298 / 53 / 1657 / 2269 | 221 / 469 | 84.90% | 15.24% | 25.85% | 87.95% | 174 / 12 / 40 / 230 / 93 / 23 |
| 1 | relay | 572 | 298 / 53 / 1657 / 2269 | 221 / 469 | 84.90% | 15.24% | 25.85% | 87.95% | 174 / 12 / 40 / 230 / 93 / 23 |
| 1 | wsgi | 572 | 298 / 53 / 1657 / 2269 | 221 / 469 | 84.90% | 15.24% | 25.85% | 87.95% | 174 / 12 / 40 / 230 / 93 / 23 |
| 1 | disabled | 572 | 298 / 53 / 1657 / 2269 | 221 / 469 | 84.90% | 15.24% | 25.85% | 87.95% | 174 / 12 / 40 / 230 / 93 / 23 |
| 1 | enabled | 572 | 298 / 53 / 1657 / 2269 | 221 / 469 | 84.90% | 15.24% | 25.85% | 87.95% | 174 / 12 / 40 / 230 / 93 / 23 |
| 3 | shipped | 1050 | 493 / 202 / 1462 / 2120 | 355 / 469 | 70.94% | 25.22% | 37.21% | 77.88% | 0 / 0 / 164 / 741 / 145 / 0 |
| 3 | compass | 1107 | 596 / 152 / 1359 / 2170 | 359 / 469 | 79.68% | 30.49% | 44.10% | 76.68% | 296 / 25 / 83 / 509 / 148 / 46 |
| 3 | relay | 1108 | 597 / 152 / 1358 / 2170 | 359 / 469 | 79.71% | 30.54% | 44.16% | 76.65% | 296 / 26 / 83 / 509 / 148 / 46 |
| 3 | wsgi | 1108 | 597 / 152 / 1358 / 2170 | 359 / 469 | 79.71% | 30.54% | 44.16% | 76.65% | 296 / 26 / 83 / 509 / 148 / 46 |
| 3 | disabled | 1108 | 597 / 152 / 1358 / 2170 | 359 / 469 | 79.71% | 30.54% | 44.16% | 76.65% | 296 / 26 / 83 / 509 / 148 / 46 |
| 3 | enabled | 1108 | 597 / 152 / 1358 / 2170 | 359 / 469 | 79.71% | 30.54% | 44.16% | 76.65% | 296 / 26 / 83 / 509 / 148 / 46 |
| 5 | shipped | 1319 | 642 / 311 / 1313 / 2011 | 366 / 469 | 67.37% | 32.84% | 44.15% | 72.21% | 0 / 0 / 226 / 930 / 163 / 0 |
| 5 | compass | 1411 | 800 / 240 / 1155 / 2082 | 371 / 469 | 76.92% | 40.92% | 53.42% | 70.27% | 380 / 35 / 121 / 642 / 168 / 65 |
| 5 | relay | 1416 | 805 / 240 / 1150 / 2082 | 371 / 469 | 77.03% | 41.18% | 53.67% | 70.16% | 380 / 40 / 121 / 642 / 168 / 65 |
| 5 | wsgi | 1416 | 805 / 240 / 1150 / 2082 | 371 / 469 | 77.03% | 41.18% | 53.67% | 70.16% | 380 / 40 / 121 / 642 / 168 / 65 |
| 5 | disabled | 1416 | 805 / 240 / 1150 / 2082 | 371 / 469 | 77.03% | 41.18% | 53.67% | 70.16% | 380 / 40 / 121 / 642 / 168 / 65 |
| 5 | enabled | 1416 | 805 / 240 / 1150 / 2082 | 371 / 469 | 77.03% | 41.18% | 53.67% | 70.16% | 380 / 40 / 121 / 642 / 168 / 65 |
| 10 | shipped | 1814 | 915 / 517 / 1040 / 1805 | 382 / 469 | 63.90% | 46.80% | 54.03% | 61.78% | 0 / 0 / 333 / 1286 / 195 / 0 |
| 10 | compass | 1930 | 1140 / 402 / 815 / 1920 | 388 / 469 | 73.93% | 58.31% | 65.20% | 59.33% | 529 / 49 / 187 / 867 / 205 / 93 |
| 10 | relay | 1940 | 1150 / 402 / 805 / 1920 | 388 / 469 | 74.10% | 58.82% | 65.58% | 59.12% | 529 / 59 / 187 / 867 / 205 / 93 |
| 10 | wsgi | 1940 | 1150 / 402 / 805 / 1920 | 388 / 469 | 74.10% | 58.82% | 65.58% | 59.12% | 529 / 59 / 187 / 867 / 205 / 93 |
| 10 | disabled | 1940 | 1150 / 402 / 805 / 1920 | 388 / 469 | 74.10% | 58.82% | 65.58% | 59.12% | 529 / 59 / 187 / 867 / 205 / 93 |
| 10 | enabled | 1940 | 1150 / 402 / 805 / 1920 | 388 / 469 | 74.10% | 58.82% | 65.58% | 59.12% | 529 / 59 / 187 / 867 / 205 / 93 |
| all | shipped | 3094 | 1595 / 1085 / 360 / 1237 | 414 / 469 | 59.51% | 81.59% | 68.82% | 34.81% | 0 / 0 / 428 / 2386 / 280 / 0 |
| all | compass | 3126 | 1879 / 829 / 76 / 1493 | 418 / 469 | 69.39% | 96.11% | 80.59% | 34.13% | 979 / 65 / 216 / 1446 / 280 / 140 |
| all | relay | 3139 | 1892 / 829 / 63 / 1493 | 418 / 469 | 69.53% | 96.78% | 80.92% | 33.86% | 979 / 78 / 216 / 1446 / 280 / 140 |
| all | wsgi | 3139 | 1892 / 829 / 63 / 1493 | 418 / 469 | 69.53% | 96.78% | 80.92% | 33.86% | 979 / 78 / 216 / 1446 / 280 / 140 |
| all | disabled | 3139 | 1892 / 829 / 63 / 1493 | 418 / 469 | 69.53% | 96.78% | 80.92% | 33.86% | 979 / 78 / 216 / 1446 / 280 / 140 |
| all | enabled | 3139 | 1892 / 829 / 63 / 1493 | 418 / 469 | 69.53% | 96.78% | 80.92% | 33.86% | 979 / 78 / 216 / 1446 / 280 / 140 |

## Exact project queues

Orders below include direct edits. Filter out direct edits before counting the unchanged budget. Identical orders share one list. The labels beside each ID are the original draft. Differences on second reading are listed separately. All new IDs are conditional. No 111 pick was withdrawn or displaced.

### relay_008 · pudo/typecast

**shipped, compass, relay, wsgi, disabled, enabled**

1. `test/test_converters.py::ConvertersUnitTest.test_datetime_formats` · affected, direct
2. `test/test_converters.py::ConvertersUnitTest.test_boolean` · unaffected
3. `test/test_converters.py::ConvertersUnitTest.test_cast_test` · affected
4. `test/test_converters.py::ConvertersUnitTest.test_date` · unaffected
5. `test/test_converters.py::ConvertersUnitTest.test_date_utils` · unaffected
6. `test/test_converters.py::ConvertersUnitTest.test_datetime` · unaffected
7. `test/test_converters.py::ConvertersUnitTest.test_decimal` · unaffected
8. `test/test_converters.py::ConvertersUnitTest.test_float` · unaffected
9. `test/test_converters.py::ConvertersUnitTest.test_formats_regex` · unaffected
10. `test/test_converters.py::ConvertersUnitTest.test_integer` · unaffected
11. `test/test_converters.py::ConvertersUnitTest.test_integer_null` · unaffected
12. `test/test_converters.py::ConvertersUnitTest.test_jts_spec` · unaffected
13. `test/test_converters.py::ConvertersUnitTest.test_none` · unaffected
14. `test/test_converters.py::ConvertersUnitTest.test_string` · unaffected
15. `test/test_converters.py::ConvertersUnitTest.test_utils` · unaffected

### relay_011 · iamseth/saltstack-vulcan

**shipped, compass, relay, wsgi, disabled, enabled**

1. `tests/test_config.py::TestConfig.test_newconfig` · affected

### relay_023 · commoncrawl/cc-pyspark

**shipped, compass, relay, wsgi, disabled, enabled**

1. `test/test_sitemaps_from_robotstxt.py::test_50_sitemap_urls` · affected
2. `test/test_sitemaps_from_robotstxt.py::test_different_host_record` · affected
3. `test/test_sitemaps_from_robotstxt.py::test_robots_txt_invalid_punycode_url` · affected
4. `test/test_sitemaps_from_robotstxt.py::test_robots_txt_invalid_url_unparseable_netloc` · affected
5. `test/test_sitemaps_from_robotstxt.py::test_sitemap_url_invalid_encoding_latin1` · unaffected
6. `test/test_sitemaps_from_robotstxt.py::test_sitemap_url_invalid_encoding_mixed_bytes` · affected
7. `test/test_sitemaps_from_robotstxt.py::test_sitemap_url_invalid_malformed_url` · affected
8. `test/test_sitemaps_from_robotstxt.py::test_sitemap_url_invalid_malformed_url_multi` · affected
9. `test/test_sitemaps_from_robotstxt.py::test_well_formed_record` · affected
10. `test/test_sitemaps_from_robotstxt.py::test_wrong_encoding_utf16_record` · unaffected

**Unselected uncertain**

- `test/test_sitemaps_from_robotstxt.py::test_host_accumulation_multi`
- `test/test_sitemaps_from_robotstxt.py::test_host_accumulation_same_host`

**Alternate draft differences**

- `test/test_sitemaps_from_robotstxt.py::test_host_accumulation_multi` · uncertain → affected
- `test/test_sitemaps_from_robotstxt.py::test_host_accumulation_same_host` · uncertain → affected
- `test/test_sitemaps_from_robotstxt.py::test_robots_txt_invalid_url_unparseable_netloc` · affected → unaffected

### relay_040 · pudo/prefixdate

**shipped, compass, relay, wsgi, disabled, enabled**

1. `tests/test_parse.py::test_normalize` · affected
2. `tests/test_parse.py::test_parse_parts` · unaffected
3. `tests/test_formats.py::test_parse_format` · unaffected
4. `tests/test_formats.py::test_parse_formats` · unaffected
5. `tests/test_formats.py::test_two_digit_year_base` · unaffected

### relay_050 · hippiiee/osgint

**shipped, compass, relay, wsgi, disabled, enabled**

1. `tests/test_osgint.py::OsgintTests.test_empty_search_returns_not_found` · affected, direct
2. `tests/test_osgint.py::OsgintTests.test_rate_limit_is_not_a_negative_result` · affected, direct
3. `tests/test_osgint.py::OsgintTests.test_email_lookup_uses_encoded_query_parameters` · affected
4. `tests/test_osgint.py::OsgintTests.test_api_error_is_recorded_in_batch_output` · unaffected
5. `tests/test_osgint.py::OsgintTests.test_batch_profile_keeps_repository_count` · unaffected
6. `tests/test_osgint.py::OsgintTests.test_cli_inputs_are_mutually_exclusive` · unaffected
7. `tests/test_osgint.py::OsgintTests.test_full_scan_does_not_depend_on_global_args` · unaffected
8. `tests/test_osgint.py::OsgintTests.test_input_file_ignores_empty_lines_and_whitespace` · unaffected
9. `tests/test_osgint.py::OsgintTests.test_repository_lookup_uses_api_data` · unaffected

### relay_054 · CamDavidsonPilon/tdigest

**shipped, compass, relay, wsgi, disabled, enabled**

1. `tests/test_tdigest.py::TestStatisticalTests.test_ints` · affected
2. `tests/test_tdigest.py::TestStatisticalTests.test_uniform` · affected
3. `tests/test_tdigest.py::TestTDigest.test_add_centroid` · unaffected
4. `tests/test_tdigest.py::TestTDigest.test_add_centroid_if_key_already_present` · unaffected
5. `tests/test_tdigest.py::TestTDigest.test_adding_centroid_with_exisiting_key_does_not_break_synchronicity` · unaffected
6. `tests/test_tdigest.py::TestTDigest.test_compress` · affected
7. `tests/test_tdigest.py::TestTDigest.test_data_comes_in_sorted_does_not_blow_up` · affected
8. `tests/test_tdigest.py::TestTDigest.test_extreme_percentiles_return_min_and_max` · affected

### relay_061 · mmerickel/pyramid_services

**shipped, compass, relay, wsgi, disabled**

1. `tests/test_it.py::TestIntegration_register_service_factory.test_new_container_event` · affected, direct

**enabled**

1. `tests/test_it.py::TestIntegration_register_service_factory.test_new_container_event` · affected, direct
2. `tests/test_it.py::TestIntegration_register_service.test_context_sensitive` · affected, recovered
3. `tests/test_it.py::TestIntegration_register_service.test_iface` · affected, recovered
4. `tests/test_it.py::TestIntegration_register_service.test_name` · affected, recovered
5. `tests/test_it.py::TestIntegration_register_service_factory.test_context_does_not_affect_cache` · affected, recovered
6. `tests/test_it.py::TestIntegration_register_service_factory.test_context_sensitive` · affected, recovered
7. `tests/test_it.py::TestIntegration_register_service_factory.test_iface` · affected, recovered
8. `tests/test_it.py::TestIntegration_register_service_factory.test_iface_as_class` · affected, recovered
9. `tests/test_it.py::TestIntegration_register_service_factory.test_name` · affected, recovered
10. `tests/test_it.py::TestIntegration_register_service_factory.test_with_no_context` · affected, recovered

### relay_063 · josuebrunel/spewe

**shipped, compass, relay**

1. `tests/test_app.py::test_response_redirect` · unaffected
2. `tests/test_template.py::test_condition` · unaffected
3. `tests/test_template.py::test_iteration` · unaffected
4. `tests/test_template.py::test_variables` · unaffected

**wsgi, disabled, enabled**

1. `tests/test_app.py::test_response_redirect` · unaffected
2. `tests/test_template.py::test_condition` · unaffected
3. `tests/test_template.py::test_iteration` · unaffected
4. `tests/test_template.py::test_variables` · unaffected
5. `tests/test_app.py::test_404` · affected
6. `tests/test_app.py::test_app_absent_template` · affected
7. `tests/test_app.py::test_form_submission` · affected
8. `tests/test_app.py::test_form_submission_with_file` · affected
9. `tests/test_app.py::test_json_payload` · affected
10. `tests/test_app.py::test_none_response` · affected
11. `tests/test_app.py::test_response_as_str` · affected
12. `tests/test_app.py::test_response_default_headers` · affected
13. `tests/test_app.py::test_url_argument_parsing` · affected
14. `tests/test_app.py::test_url_qs_parsing` · affected

**Unselected uncertain**

- `tests/test_app.py::test_405_method_not_allowed`

**Alternate draft differences**

- `tests/test_app.py::test_405_method_not_allowed` · uncertain → affected

### relay_067 · piotrmaslanka/falcon-ratelimit

**shipped, compass, relay, wsgi, disabled, enabled**

No picks.

**Remaining misses**

- `tests/test_ratelimit.py::TestRatelimit.test_limit_ok`

### relay_101 · sheppard/offline-website-logger

**shipped, compass, relay, wsgi, disabled, enabled**

No picks.

**Remaining misses**

- `tests/test_owl.py::AnonymousTestCase.test_custom_action`
- `tests/test_owl.py::AnonymousTestCase.test_lag`
- `tests/test_owl.py::AnonymousTestCase.test_log_invalid_url`
- `tests/test_owl.py::AnonymousTestCase.test_log_model`
- `tests/test_owl.py::AnonymousTestCase.test_log_notexist`
- `tests/test_owl.py::AnonymousTestCase.test_referer`
- `tests/test_owl.py::AnonymousTestCase.test_server_view`
- `tests/test_owl.py::LoggedInTestCase.test_log`
- `tests/test_owl.py::LoggedInTestCase.test_session`

### relay_105 · PostHog/drf-exceptions-hog

**shipped**

1. `tests/test_handler.py::test_validation_error` · affected, direct
2. `tests/test_handler.py::test_not_acceptable_exception` · unaffected
3. `tests/test_handler.py::test_not_found_exception` · unaffected
4. `tests/test_handler.py::test_permission_denied_exception` · unaffected
5. `tests/test_handler.py::test_protected_error` · unaffected
6. `tests/test_handler.py::test_python_exceptions` · affected
7. `tests/test_handler.py::test_throttled_exception` · unaffected
8. `tests/test_handler.py::test_unsupported_media_type_exception` · unaffected

**compass, relay, wsgi, disabled, enabled**

1. `tests/test_handler.py::test_validation_error` · affected, direct
2. `tests/test_handler.py::test_not_acceptable_exception` · unaffected
3. `tests/test_handler.py::test_not_found_exception` · unaffected
4. `tests/test_handler.py::test_permission_denied_exception` · unaffected
5. `tests/test_handler.py::test_protected_error` · unaffected
6. `tests/test_handler.py::test_python_exceptions` · affected
7. `tests/test_handler.py::test_throttled_exception` · unaffected
8. `tests/test_handler.py::test_unsupported_media_type_exception` · unaffected
9. `tests/test_api.py::TestAPI.test_unhandled_server_error` · affected

### relay_110 · bohea/sanic-limiter

**shipped, compass, relay, wsgi, disabled, enabled**

1. `test/test_extension.py::SanicLimiterTest.test_bp_combined_limit` · affected
2. `test/test_extension.py::SanicLimiterTest.test_bp_limit` · affected
3. `test/test_extension.py::SanicLimiterTest.test_combined_rate_limits` · affected
4. `test/test_extension.py::SanicLimiterTest.test_config_limiter` · unaffected
5. `test/test_extension.py::SanicLimiterTest.test_dynamic_route` · affected
6. `test/test_extension.py::SanicLimiterTest.test_exempt_routes` · affected
7. `test/test_extension.py::SanicLimiterTest.test_explicit_method_limits` · affected
8. `test/test_extension.py::SanicLimiterTest.test_limiter_response` · affected
9. `test/test_extension.py::SanicLimiterTest.test_limiter_response_init` · affected
10. `test/test_extension.py::SanicLimiterTest.test_multiple_decorators` · unaffected

**Remaining misses**

- `test/test_demo.py::DemoTest.test_demo`

**Alternate draft differences**

- `test/test_demo.py::DemoTest.test_demo` · affected → uncertain

### relay_177 · best-doctor/flake8-class-attributes-order

**shipped, compass, relay, wsgi, disabled, enabled**

No picks.

**Remaining misses**

- `tests/test_class_attributes_order.py::test_always_require_fixed_attributes`
- `tests/test_class_attributes_order.py::test_child_attributes_fallback_to_parent_if_not_configured`
- `tests/test_class_attributes_order.py::test_configurable_order_wrong_order`
- `tests/test_class_attributes_order.py::test_file_with_improper_default_order`
- `tests/test_class_attributes_order.py::test_ignore_base_attribute_and_subattributes_if_not_configured`
- `tests/test_class_attributes_order.py::test_save_delete`
- `tests/test_class_attributes_order.py::test_strict_mode_improper_order`

### relay_178 · aljp/drf_model_pusher

**shipped, compass, relay, wsgi, disabled, enabled**

1. `tests/test_providers.py::TestPusherProvider.test_trigger_calls_pusher_trigger` · unaffected
2. `tests/test_providers.py::TestPusherProvider.test_trigger_calls_pusher_trigger_when_channel_occupied` · affected
3. `tests/test_providers.py::TestPusherProvider.test_trigger_does_not_call_pusher_trigger_when_channel_vacated` · affected
4. `tests/test_providers.py::TestPusherProvider.test_trigger_syncs_cache_if_channel_does_not_exist_in_cache` · affected

### relay_184 · chrisseto/django-include

**shipped, compass, relay, wsgi, disabled, enabled**

1. `tests/test_include.py::TestGenericForeignKey.test_reverse_gfk` · affected, direct
2. `tests/test_include.py::TestManyToOne.test_many_to_one` · unaffected
3. `tests/test_include.py::TestManyToOne.test_mixed` · unaffected
4. `tests/test_include.py::TestManyToOne.test_multiple_nested` · unaffected
5. `tests/test_include.py::TestManyToOne.test_nullable` · unaffected
6. `tests/test_include.py::TestManyToOne.test_one_query` · unaffected
7. `tests/test_include.py::TestOneToMany.test_many_to_one` · affected
8. `tests/test_include.py::TestOneToMany.test_nested` · affected
9. `tests/test_include.py::TestOneToMany.test_nested_same` · affected
10. `tests/test_include.py::TestQuerySet.test_empty` · unaffected
11. `tests/issues/test_2.py::TestIssue2.test_related_filter_requeries` · affected

### relay_186 · kiwicom/structlog-sentry

**shipped, compass, relay, wsgi, disabled, enabled**

No picks.

**Remaining misses**

- `test/test_sentry_processor.py::test_sentry_json_respects_global_with_locals_option_no_locals`
- `test/test_sentry_processor.py::test_sentry_json_respects_global_with_locals_option_with_locals`
- `test/test_sentry_processor.py::test_sentry_log_failure_exc_info_true`
- `test/test_sentry_processor.py::test_sentry_log_leave_exc_info_untouched`

### relay_205 · seung-lab/torchfields

**shipped, compass, relay, wsgi, disabled, enabled**

1. `test/test_voting.py::test_priority_vote` · unaffected
2. `test/test_voting.py::test_vote_with_distances` · affected
3. `test/test_voting.py::test_vote_with_variances` · affected

### relay_221 · ruotianluo/lmdbdict

**shipped, compass, relay, wsgi, disabled, enabled**

1. `tests/test_lmdbdict.py::test_dumps_loads` · affected
2. `tests/test_lmdbdict.py::test_dumpsloads_from_nonempty_error` · affected
3. `tests/test_lmdbdict.py::test_error` · affected
4. `tests/test_lmdbdict.py::test_lambda_funcs_as_dumps_loads_input` · affected
5. `tests/test_lmdbdict.py::test_method` · affected
6. `tests/test_lmdbdict.py::test_method_dumps_loads_conflict` · affected
7. `tests/test_lmdbdict.py::test_basic_functions` · affected
8. `tests/test_lmdbdict.py::test_unsafe` · affected

**Alternate draft differences**

- `tests/test_lmdbdict.py::test_lambda_funcs_as_dumps_loads_input` · affected → uncertain

### relay_256 · amyangfei/GorMW

**shipped, compass, relay, wsgi, disabled, enabled**

1. `tests/test_asyncio_gor.py::TestAsyncioGor.test_run` · affected

### relay_258 · CleitonDeLima/django-login-required-middleware

**shipped, compass, relay, wsgi, disabled, enabled**

1. `tests/test_middleware.py::TestMiddleware.test_user_required` · unaffected

**Remaining misses**

- `tests/test_middleware.py::TestIgnoreViewByName.test_ignore_url_names_another_name_config`
- `tests/test_middleware.py::TestIgnoreViewByName.test_ignore_url_names_invalid_path_call_config`
- `tests/test_middleware.py::TestMiddleware.test_redirect_404`
- `tests/test_middleware.py::TestMiddleware.test_redirect_to_login`

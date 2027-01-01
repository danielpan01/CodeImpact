# Relay prospective measurements

[Methods and interpretation](README.md) · [General](GENERAL.md) · [Web](WEB.md) · [Objects and delivery](OBJECTS.md)

All 20 cold observations completed. Unless otherwise marked, these are
uncapped unchanged definitions under the primary agent draft. N is the
eligible count, S the selected count, U the uncertain count. P, R, F1 and
selection reduction are percentages. A dash indicates an undefined ratio.
Every project has zero unclassified definitions, zero unavailable analyses
and zero new conditional request recommendations. The simulated source
collection succeeded under the recorded assumptions. No external test
runner was observed.

## Progression and alternate draft

| Method | N | S | TP | FP | FN | TN | U picked | U | Indexed | Fallback | P | R | F1 | Reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Shipped | 234 | 93 | 44 | 49 | 46 | 92 | 0 | 3 | 0 | 84 | 47.31 | 48.89 | 48.09 | 60.26 |
| 100 | 234 | 94 | 45 | 49 | 45 | 92 | 0 | 3 | 0 | 78 | 47.87 | 50.00 | 48.91 | 59.83 |
| 104 | 234 | 94 | 45 | 49 | 45 | 92 | 0 | 3 | 0 | 78 | 47.87 | 50.00 | 48.91 | 59.83 |
| Relay | 234 | 94 | 45 | 49 | 45 | 92 | 0 | 3 | 10 | 78 | 47.87 | 50.00 | 48.91 | 59.83 |
| Relay, alternate | 234 | 94 | 43 | 50 | 47 | 92 | 1 | 2 | 10 | 78 | 46.24 | 47.78 | 46.99 | 59.83 |
| Relay, whole | 240 | 100 | 51 | 49 | 45 | 92 | 0 | 3 | 10 | 78 | 51.00 | 53.12 | 52.04 | 58.33 |
| Relay, direct | 6 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 100.00 | 100.00 | 100.00 | 0.00 |

## Strata

| Group | N | S | TP | FP | FN | TN | U picked | U | Indexed | Fallback | P | R | F1 | Reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| general | 64 | 45 | 17 | 28 | 0 | 17 | 0 | 2 | 3 | 42 | 37.78 | 100.00 | 54.84 | 29.69 |
| web | 68 | 22 | 10 | 12 | 30 | 15 | 0 | 1 | 2 | 14 | 45.45 | 25.00 | 32.26 | 67.65 |
| object | 73 | 25 | 17 | 8 | 11 | 37 | 0 | 0 | 5 | 20 | 68.00 | 60.71 | 64.15 | 65.75 |
| fixture | 29 | 2 | 1 | 1 | 4 | 23 | 0 | 0 | 0 | 2 | 50.00 | 20.00 | 28.57 | 93.10 |
| pooled | 234 | 94 | 45 | 49 | 45 | 92 | 0 | 3 | 10 | 78 | 47.87 | 50.00 | 48.91 | 59.83 |

## By primary mechanism

| Mechanism | N | S | TP | FP | FN | TN | U picked | U | Indexed | Fallback | P | R | F1 | Reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| callback | 29 | 2 | 1 | 1 | 4 | 23 | 0 | 0 | 0 | 2 | 50.00 | 20.00 | 28.57 | 93.10 |
| constructor | 7 | 1 | 1 | 0 | 0 | 6 | 0 | 0 | 1 | 0 | 100.00 | 100.00 | 100.00 | 85.71 |
| exception | 23 | 19 | 2 | 17 | 0 | 4 | 0 | 0 | 1 | 18 | 10.53 | 100.00 | 19.05 | 17.39 |
| generator | 12 | 10 | 8 | 2 | 0 | 0 | 0 | 2 | 0 | 10 | 80.00 | 100.00 | 88.89 | 16.67 |
| guard | 10 | 7 | 1 | 6 | 0 | 3 | 0 | 0 | 1 | 6 | 14.29 | 100.00 | 25.00 | 30.00 |
| receiver | 85 | 33 | 22 | 11 | 11 | 41 | 0 | 0 | 5 | 28 | 66.67 | 66.67 | 66.67 | 61.18 |
| web | 68 | 22 | 10 | 12 | 30 | 15 | 0 | 1 | 2 | 14 | 45.45 | 25.00 | 32.26 | 67.65 |

## By project

| Case and project | N | S | TP | FP | FN | TN | U picked | U | Indexed | Fallback | P | R | F1 | Reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [008](first/relay_008.json) pudo/typecast | 16 | 14 | 1 | 13 | 0 | 2 | 0 | 0 | 1 | 13 | 7.14 | 100.00 | 13.33 | 12.50 |
| [011](first/relay_011.json) iamseth/saltstack-vulcan | 7 | 1 | 1 | 0 | 0 | 6 | 0 | 0 | 1 | 0 | 100.00 | 100.00 | 100.00 | 85.71 |
| [023](first/relay_023.json) commoncrawl/cc-pyspark | 12 | 10 | 8 | 2 | 0 | 0 | 0 | 2 | 0 | 10 | 80.00 | 100.00 | 88.89 | 16.67 |
| [040](first/relay_040.json) pudo/prefixdate | 7 | 5 | 1 | 4 | 0 | 2 | 0 | 0 | 0 | 5 | 20.00 | 100.00 | 33.33 | 28.57 |
| [050](first/relay_050.json) hippiiee/osgint | 10 | 7 | 1 | 6 | 0 | 3 | 0 | 0 | 1 | 6 | 14.29 | 100.00 | 25.00 | 30.00 |
| [054](first/relay_054.json) CamDavidsonPilon/tdigest | 12 | 8 | 5 | 3 | 0 | 4 | 0 | 0 | 0 | 8 | 62.50 | 100.00 | 76.92 | 33.33 |
| [061](first/relay_061.json) mmerickel/pyramid_services | 15 | 0 | 0 | 0 | 9 | 6 | 0 | 0 | 0 | 0 | — | 0.00 | — | 100.00 |
| [063](first/relay_063.json) josuebrunel/spewe | 15 | 4 | 0 | 4 | 10 | 0 | 0 | 1 | 0 | 4 | 0.00 | 0.00 | 0.00 | 73.33 |
| [067](first/relay_067.json) piotrmaslanka/falcon-ratelimit | 2 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | — | 0.00 | — | 100.00 |
| [101](first/relay_101.json) sheppard/offline-website-logger | 11 | 0 | 0 | 0 | 9 | 2 | 0 | 0 | 0 | 0 | — | 0.00 | — | 100.00 |
| [105](first/relay_105.json) PostHog/drf-exceptions-hog | 14 | 8 | 2 | 6 | 0 | 6 | 0 | 0 | 2 | 0 | 25.00 | 100.00 | 40.00 | 42.86 |
| [110](first/relay_110.json) bohea/sanic-limiter | 11 | 10 | 8 | 2 | 1 | 0 | 0 | 0 | 0 | 10 | 80.00 | 88.89 | 84.21 | 9.09 |
| [177](first/relay_177.json) best-doctor/flake8-class-attributes-order | 12 | 0 | 0 | 0 | 7 | 5 | 0 | 0 | 0 | 0 | — | 0.00 | — | 100.00 |
| [178](first/relay_178.json) aljp/drf_model_pusher | 18 | 4 | 3 | 1 | 0 | 14 | 0 | 0 | 0 | 4 | 75.00 | 100.00 | 85.71 | 77.78 |
| [184](first/relay_184.json) chrisseto/django-include | 10 | 10 | 4 | 6 | 0 | 0 | 0 | 0 | 0 | 10 | 40.00 | 100.00 | 57.14 | 0.00 |
| [186](first/relay_186.json) kiwicom/structlog-sentry | 18 | 0 | 0 | 0 | 4 | 14 | 0 | 0 | 0 | 0 | — | 0.00 | — | 100.00 |
| [205](first/relay_205.json) seung-lab/torchfields | 4 | 3 | 2 | 1 | 0 | 1 | 0 | 0 | 0 | 3 | 66.67 | 100.00 | 80.00 | 25.00 |
| [221](first/relay_221.json) ruotianluo/lmdbdict | 11 | 8 | 8 | 0 | 0 | 3 | 0 | 0 | 5 | 3 | 100.00 | 100.00 | 100.00 | 27.27 |
| [256](first/relay_256.json) amyangfei/GorMW | 16 | 1 | 1 | 0 | 0 | 15 | 0 | 0 | 0 | 1 | 100.00 | 100.00 | 100.00 | 93.75 |
| [258](first/relay_258.json) CleitonDeLima/django-login-required-middleware | 13 | 1 | 0 | 1 | 4 | 8 | 0 | 0 | 0 | 1 | 0.00 | 0.00 | 0.00 | 92.31 |

## Fixed budgets on unchanged definitions

| Per change | N | S | TP | FP | FN | TN | U picked | U | Indexed | Fallback | P | R | F1 | Reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1, shipped | 234 | 15 | 8 | 7 | 82 | 134 | 0 | 3 | 0 | 12 | 53.33 | 8.89 | 15.24 | 93.59 |
| 1, Relay | 234 | 15 | 8 | 7 | 82 | 134 | 0 | 3 | 3 | 11 | 53.33 | 8.89 | 15.24 | 93.59 |
| 3, shipped | 234 | 39 | 20 | 19 | 70 | 122 | 0 | 3 | 0 | 34 | 51.28 | 22.22 | 31.01 | 83.33 |
| 3, Relay | 234 | 39 | 20 | 19 | 70 | 122 | 0 | 3 | 4 | 32 | 51.28 | 22.22 | 31.01 | 83.33 |
| 5, shipped | 234 | 59 | 26 | 33 | 64 | 108 | 0 | 3 | 0 | 52 | 44.07 | 28.89 | 34.90 | 74.79 |
| 5, Relay | 234 | 59 | 26 | 33 | 64 | 108 | 0 | 3 | 7 | 48 | 44.07 | 28.89 | 34.90 | 74.79 |
| 10, shipped | 234 | 89 | 44 | 45 | 46 | 96 | 0 | 3 | 0 | 80 | 49.44 | 48.89 | 49.16 | 61.97 |
| 10, Relay | 234 | 90 | 45 | 45 | 45 | 96 | 0 | 3 | 10 | 74 | 50.00 | 50.00 | 50.00 | 61.54 |
| all, shipped | 234 | 93 | 44 | 49 | 46 | 92 | 0 | 3 | 0 | 84 | 47.31 | 48.89 | 48.09 | 60.26 |
| all, Relay | 234 | 94 | 45 | 49 | 45 | 92 | 0 | 3 | 10 | 78 | 47.87 | 50.00 | 48.91 | 59.83 |

All primary experimental orders, including each removal, agree for
each project. Only one shipped order differs. In PostHog's case, 100
already added `tests/test_api.py::TestAPI.test_unhandled_server_error`.
Compared with 104 there is no selection gain or loss at any cutoff.
Neither draft shows a protected loss at any cutoff against any reference.
The first ten indexed confirmations occur on five projects. Eight point
to related edits and two point to different edits. None matches the
precise outer nomination. A relation describes a particular proof, even
when the draft says another path reaches the target.

## Project means with contributing projects

| Stratum | P | R | F1 | Reduction |
|---|---:|---:|---:|---:|
| general | 47.32 (6) | 100.00 (6) | 56.25 (6) | 34.46 (6) |
| web | 35.00 (3) | 31.48 (6) | 41.40 (3) | 70.88 (6) |
| object | 70.42 (4) | 66.67 (6) | 80.71 (4) | 55.01 (6) |
| fixture | 50.00 (2) | 50.00 (2) | 50.00 (2) | 93.03 (2) |
| pooled | 51.37 (15) | 64.44 (20) | 58.97 (15) | 57.41 (20) |

## Paired project bootstrap, 95% descriptive intervals and defined draws

| Group | P | R | F1 | Reduction |
|---|---:|---:|---:|---:|
| general | 12.00 to 68.57 (2000) | 100.00 to 100.00 (2000) | 21.43 to 81.36 (2000) | 17.72 to 50.00 (2000) |
| web | 0.00 to 80.00 (1968) | 0.00 to 66.67 (2000) | 0.00 to 65.12 (1968) | 39.13 to 93.86 (2000) |
| object | 43.48 to 96.30 (1996) | 19.35 to 100.00 (2000) | 29.27 to 89.19 (1996) | 28.56 to 90.79 (2000) |
| fixture | — | — | — | — |
| pooled | 27.59 to 68.97 (2000) | 24.72 to 78.65 (2000) | 27.88 to 68.32 (2000) | 42.92 to 75.00 (2000) |
| pooled minus shipped | 0.00 to 2.07 (2000) | 0.00 to 4.17 (2000) | 0.00 to 2.89 (2000) | -1.35 to 0.00 (2000) |
| pooled minus isolated | 0.00 to 0.00 (2000) | 0.00 to 0.00 (2000) | 0.00 to 0.00 (2000) | 0.00 to 0.00 (2000) |
| pooled minus compass | 0.00 to 0.00 (2000) | 0.00 to 0.00 (2000) | 0.00 to 0.00 (2000) | 0.00 to 0.00 (2000) |

The pooled F1 change against Compass and 100 is exactly zero for
every project omission. Omitting PostHog also eliminates the entire
improvement over shipped. Project heterogeneity remains large. The
fixture group has two observations and no interval.

## First paired source-worker totals

| Case or group | CPU s | Elapsed s | Peak MiB |
|---|---:|---:|---:|
| pudo/typecast | 31.081 | 125.260 | 113.70 |
| iamseth/saltstack-vulcan | 3.697 | 21.612 | 111.59 |
| commoncrawl/cc-pyspark | 24.875 | 97.500 | 138.05 |
| pudo/prefixdate | 7.737 | 34.055 | 123.38 |
| hippiiee/osgint | 9.670 | 34.979 | 120.86 |
| CamDavidsonPilon/tdigest | 79.558 | 354.504 | 109.97 |
| mmerickel/pyramid_services | 12.541 | 45.749 | 119.86 |
| josuebrunel/spewe | 9.634 | 35.755 | 114.69 |
| piotrmaslanka/falcon-ratelimit | 2.619 | 8.481 | 119.61 |
| sheppard/offline-website-logger | 4.885 | 18.043 | 119.98 |
| PostHog/drf-exceptions-hog | 7.873 | 28.641 | 120.42 |
| bohea/sanic-limiter | 6.635 | 20.619 | 118.67 |
| best-doctor/flake8-class-attributes-order | 10.296 | 40.563 | 114.77 |
| aljp/drf_model_pusher | 7.932 | 25.639 | 129.47 |
| chrisseto/django-include | 9.176 | 55.249 | 115.28 |
| kiwicom/structlog-sentry | 9.131 | 36.183 | 113.88 |
| seung-lab/torchfields | 19.857 | 83.485 | 139.92 |
| ruotianluo/lmdbdict | 10.642 | 41.090 | 115.69 |
| amyangfei/GorMW | 7.518 | 30.523 | 117.08 |
| CleitonDeLima/django-login-required-middleware | 2.778 | 10.120 | 119.86 |
| general | 156.617 | 667.909 | 138.05 |
| web | 44.188 | 157.288 | 120.42 |
| object | 67.034 | 282.209 | 139.92 |
| fixture | 10.296 | 40.643 | 119.86 |
| pooled | 278.136 | 1148.049 | 139.92 |

The sum includes both operation implementations in the same process.
Ordinary ran first and so these nested timers cannot isolate cache effects.
Use [the separate diagnostic](../relay-v1/PERFORMANCE.md) for fresh
processes and the release constraints. No timing qualification follows
from this panel.

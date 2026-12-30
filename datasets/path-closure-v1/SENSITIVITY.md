# Path closure v1 · sensitivity

Secondary tables for milestones 95 and 96. They read the finished orders of the seven
[policies](POLICIES.md) and explain their numbers. No arm uses anything from this page.

* The panel has 24 changes and the history 560. The history contains the panel. All of them are
  development data with draft source labels.
* An affected or extra pick is a recommended test with the draft label affected or unaffected.
* Unless a table says otherwise, it covers unchanged tests without a budget.

`python -m scripts.development_audit` compares these tables with the sealed reports and fails when
one is stale. `--write` fills them. `--projections` does the same for the last table of the general
checks in [ROUTES.md](ROUTES.md). The full study is in the local report `reports/policy_study.md`.

## Distance to 80%

The target is a diagnostic. It decides no label and no release. `Must find` is the smallest number of
affected tests that gives 80% recall. `May keep` is the largest number of extras that gives 80%
precision at the affected tests that the arm finds now.

<!-- table distance -->

| Changes | Tests | Arm | Recall | Must find | Still missing | Precision | May keep | Extras too many |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Panel | unchanged | `parent` | 80.60% (54/67) | 54 | 0 | 53.47% (54/101) | 13 | 34 |
| Panel | unchanged | `combined` | 97.01% (65/67) | 54 | 0 | 60.19% (65/108) | 16 | 27 |
| Panel | whole head | `parent` | 84.52% (71/84) | 68 | 0 | 60.17% (71/118) | 17 | 30 |
| Panel | whole head | `combined` | 97.62% (82/84) | 68 | 0 | 65.60% (82/125) | 20 | 23 |
| History | unchanged | `parent` | 94.70% (1447/1528) | 1223 | 0 | 65.27% (1447/2217) | 361 | 409 |
| History | unchanged | `combined` | 96.27% (1471/1528) | 1223 | 0 | 66.23% (1471/2221) | 367 | 383 |
| History | whole head | `parent` | 95.27% (1691/1775) | 1420 | 0 | 68.71% (1691/2461) | 422 | 348 |
| History | whole head | `combined` | 96.62% (1715/1775) | 1420 | 0 | 69.57% (1715/2465) | 428 | 322 |

<!-- end distance -->

## Better order or new connection

Take ten slots for each change of the history. The parent then misses 668 affected unchanged tests.
For 73 of them a better order is enough, because the queue already has enough affected tests below
slot ten. Another 76 would fit, but the queue does not have them. No order helps there. Only a new
connection from a test to the change can add them. The other 519 do not fit, because their changes
have more than ten affected tests. So ordering and finding a missing connection are different
problems. The first ranks tests that are known, the second needs a new proof.

The columns use labels, so they are upper limits and no forecast.

<!-- table capacity -->

| Changes | Arm | Found | Missed | Better order | New connection | No room |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Panel | `parent` | 51 | 16 | 3 | 13 | 0 |
| Panel | `combined` | 62 | 5 | 3 | 2 | 0 |
| Panel | `combined-ranking` | 64 | 3 | 1 | 2 | 0 |
| History | `parent` | 860 | 668 | 73 | 76 | 519 |
| History | `combined` | 887 | 641 | 70 | 52 | 519 |
| History | `combined-ranking` | 926 | 602 | 31 | 52 | 519 |

<!-- end capacity -->

## Other label drafts

The panels Meridian, Prism and Horizon have two source reviews each. The study uses the first one.
Here the same orders are scored with the second review and with the reconciled labels. `Differ` counts
the labels that are not the ones of the first review. The other cells are affected picks / extras /
missed affected tests, and in brackets the change against the parent. Horizon has 25 changes here,
because `horizon_082` has two files for one module and no order.

<!-- table drafts -->

| Panel, changes | Labels | Differ | `parent` | `additions` | `cuts` | `combined` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Meridian, 24 | first review, used | 0 | 54 / 47 / 13 | 65 / 47 / 2 (+11 / 0 / −11) | 54 / 43 / 13 (0 / −4 / 0) | 65 / 43 / 2 (+11 / −4 / −11) |
| Meridian, 24 | second review | 7 | 55 / 48 / 15 | 66 / 48 / 4 (+11 / 0 / −11) | 55 / 44 / 15 (0 / −4 / 0) | 66 / 44 / 4 (+11 / −4 / −11) |
| Meridian, 24 | reconciled | 4 | 54 / 48 / 13 | 65 / 48 / 2 (+11 / 0 / −11) | 54 / 44 / 13 (0 / −4 / 0) | 65 / 44 / 2 (+11 / −4 / −11) |
| Prism, 28 | first review, used | 0 | 78 / 35 / 38 | 85 / 35 / 31 (+7 / 0 / −7) | 78 / 27 / 38 (0 / −8 / 0) | 85 / 27 / 31 (+7 / −8 / −7) |
| Prism, 28 | second review | 3 | 78 / 35 / 35 | 85 / 35 / 28 (+7 / 0 / −7) | 78 / 27 / 35 (0 / −8 / 0) | 85 / 27 / 28 (+7 / −8 / −7) |
| Prism, 28 | reconciled | 3 | 78 / 35 / 35 | 85 / 35 / 28 (+7 / 0 / −7) | 78 / 27 / 35 (0 / −8 / 0) | 85 / 27 / 28 (+7 / −8 / −7) |
| Horizon, 25 | first review, used | 0 | 106 / 39 / 13 | 110 / 39 / 9 (+4 / 0 / −4) | 106 / 39 / 13 (0 / 0 / 0) | 110 / 39 / 9 (+4 / 0 / −4) |
| Horizon, 25 | second review | 16 | 111 / 35 / 13 | 115 / 35 / 9 (+4 / 0 / −4) | 111 / 35 / 13 (0 / 0 / 0) | 115 / 35 / 9 (+4 / 0 / −4) |
| Horizon, 25 | reconciled | 6 | 111 / 35 / 13 | 115 / 35 / 9 (+4 / 0 / −4) | 111 / 35 / 13 (0 / 0 / 0) | 115 / 35 / 9 (+4 / 0 / −4) |

<!-- end drafts -->

Both reviews are drafts by an assistant that read the source. The review by a person is pending.

## Import paths of the parent

Most extras are there because the test imports something that leads to the change. That alone is no
reason to drop them, since affected tests are found over the same imports.

<!-- table constraints -->

| Extras of the parent on the panel | Tests |
| --- | ---: |
| end at the same symbol as an affected pick | 43/47 |
| end at their own test module | 23/47 |
| of these, have another route into production code in both revisions | 23/23 |

<!-- end constraints -->

The next table counts the picks whose only evidence is such an import path. An arm that adds or ranks
tests counts a pick with a reach proof as proved. The parent and `cuts` do not use these proofs.

<!-- table fallback -->

| Changes | Arm | Affected | Extras | Uncertain |
| --- | --- | ---: | ---: | ---: |
| Panel | `parent` | 20/54 | 40/47 | 2/2 |
| Panel | `additions` | 10/65 | 40/47 | 2/2 |
| Panel | `cuts` | 20/54 | 39/43 | 2/2 |
| Panel | `combined` | 10/65 | 39/43 | 2/2 |
| Panel | `ranking` | 10/54 | 40/47 | 2/2 |
| Panel | `combined-ranking` | 10/65 | 39/43 | 2/2 |
| Panel | `unconditional` | 10/65 | 40/47 | 2/2 |
| History | `parent` | 860/1447 | 704/770 | 394/413 |
| History | `additions` | 336/1471 | 703/770 | 341/417 |
| History | `cuts` | 860/1447 | 701/750 | 394/413 |
| History | `combined` | 336/1471 | 700/750 | 341/417 |
| History | `ranking` | 336/1447 | 703/770 | 341/413 |
| History | `combined-ranking` | 336/1471 | 700/750 | 341/417 |
| History | `unconditional` | 358/1466 | 703/770 | 344/417 |

<!-- end fallback -->

## First affected test

The slot of the first affected test in each queue. `none` counts the changes with an affected test
where the queue has none, also when it is empty. The last two columns count queues with at least one
pick. Many changes of the history have no affected unchanged test at all, so their queues cannot have
one either.

<!-- table order -->

| Changes | Arm | With an affected test | 1 | 2-3 | 4-5 | 6-10 | 11 or later | none | Uncertain first | No affected pick |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Panel | `parent` | 24 | 16 | 1 | 0 | 1 | 1 | 5 | 0/19 | 0/19 |
| Panel | `additions` | 24 | 20 | 1 | 0 | 1 | 1 | 1 | 0/23 | 0/23 |
| Panel | `cuts` | 24 | 16 | 1 | 0 | 1 | 1 | 5 | 0/19 | 0/19 |
| Panel | `combined` | 24 | 20 | 1 | 0 | 1 | 1 | 1 | 0/23 | 0/23 |
| Panel | `ranking` | 24 | 17 | 0 | 0 | 1 | 1 | 5 | 0/19 | 0/19 |
| Panel | `combined-ranking` | 24 | 21 | 0 | 0 | 1 | 1 | 1 | 0/23 | 0/23 |
| Panel | `unconditional` | 24 | 20 | 1 | 0 | 1 | 1 | 1 | 0/23 | 0/23 |
| History | `parent` | 291 | 234 | 18 | 7 | 10 | 1 | 21 | 218/516 | 246/516 |
| History | `additions` | 291 | 240 | 19 | 8 | 10 | 1 | 13 | 222/526 | 248/526 |
| History | `cuts` | 291 | 235 | 17 | 7 | 10 | 1 | 21 | 218/516 | 246/516 |
| History | `combined` | 291 | 241 | 18 | 8 | 10 | 1 | 13 | 222/526 | 248/526 |
| History | `ranking` | 291 | 247 | 11 | 4 | 7 | 1 | 21 | 213/516 | 246/516 |
| History | `combined-ranking` | 291 | 255 | 10 | 5 | 7 | 1 | 13 | 217/526 | 248/526 |
| History | `unconditional` | 291 | 240 | 19 | 8 | 10 | 1 | 13 | 222/526 | 248/526 |

<!-- end order -->

These are the panel changes where the parent does not start with an affected test.

<!-- table late -->

| Change | Project | `parent` | `additions` | `cuts` | `combined` | `ranking` | `combined-ranking` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| meridian_246 | marataj/strf_hint | 3 | 3 | 3 | 3 | 1 | 1 |
| meridian_273 | mghorbani2357/Mockend | 8 | 8 | 8 | 8 | 8 | 8 |
| meridian_352 | vanandrew/memori | 11 | 11 | 11 | 11 | 11 | 11 |
| meridian_027 | bsgip/epyjson | none | none | none | none | none | none |
| meridian_051 | ozan2003/dfa | none | 1 | none | 1 | none | 1 |
| meridian_132 | python-formate/astatine | none | 1 | none | 1 | none | 1 |
| meridian_232 | MeGaNeKoS/logveil | none | 1 | none | 1 | none | 1 |
| meridian_356 | szikszail/yamltopy | none | 1 | none | 1 | none | 1 |

<!-- end late -->

## First harm of each policy

The search goes through unchanged tests at 1, 3, 5, 10 and all slots, then through the whole head. In
each budget it takes the changes in the order of their IDs. It reports the first affected test that
leaves a budget. Another affected test can take its place, so the search also reports the first change
with fewer affected tests in a budget. The causes:

* *Ordering*: a test that the parent also selects moved ahead.
* *Admission*: a new test took a place ahead of it.
* *Removal*: the arm withdraws it.
* *Evidence degradation*: its own evidence is weaker than in the parent.
* *Limit*: the search for its own proof stopped at a limit.

Each row has one cause. If several apply, removal comes first, then weaker evidence, the limit,
admission and ordering.

<!-- table harm -->

| Arm | First time that | Pool and K | Change | Test | Lines, base / head | Slot | Cause | Passed by |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `additions` | never | — | — | — | — | — | — | — |
| `cuts` | never | — | — | — | — | — | — | — |
| `combined` | never | — | — | — | — | — | — | — |
| `ranking` | one affected test leaves | unchanged, K=1 | atlas_format | `tests/test_topyn.py::test_fix` | 66–84 / 66–84 | 1 → 2 | ordering | 1 affected |
| `ranking` | fewer affected tests | unchanged, K=10 | maps_quota | `tests/test_client.py::ClientTest.test_experience_id_in_header` | 407–411 / 407–411 | 4 → 84 | ordering | 77 affected, 3 uncertain |
| `combined-ranking` | one affected test leaves | unchanged, K=1 | atlas_format | `tests/test_topyn.py::test_fix` | 66–84 / 66–84 | 1 → 2 | ordering | 1 affected |
| `combined-ranking` | fewer affected tests | unchanged, K=10 | maps_quota | `tests/test_client.py::ClientTest.test_experience_id_in_header` | 407–411 / 407–411 | 4 → 84 | ordering | 77 affected, 3 uncertain |
| `unconditional` | never | — | — | — | — | — | — | — |

<!-- end harm -->

## One project left out

Differences to the parent over the whole history in percentage points, and in brackets the lowest and
the highest value when one project is left out. Earlier studies derived four changes from
`python-humanize/humanize`. The study counts them as a project of their own. The second line of each
arm merges them with that project. The last column leaves out the derived changes, or the merged
project.

<!-- table families -->

| Arm | Projection of humanize | Projects | Precision, points | Recall, points | Precision without it |
| --- | --- | ---: | ---: | ---: | ---: |
| `additions` | as recorded | 197 | +0.37 (+0.30 to +0.40) | +1.57 (+1.25 to +1.66) | 68.51% (1423/2077) → 68.87% (1447/2101) |
| `additions` | merged | 196 | +0.37 (+0.30 to +0.40) | +1.57 (+1.25 to +1.66) | 69.37% (1411/2034) → 69.73% (1435/2058) |
| `cuts` | as recorded | 197 | +0.59 (+0.36 to +0.67) | +0.00 (+0.00 to +0.00) | 68.51% (1423/2077) → 69.18% (1423/2057) |
| `cuts` | merged | 196 | +0.59 (+0.36 to +0.69) | +0.00 (+0.00 to +0.00) | 69.37% (1411/2034) → 70.06% (1411/2014) |
| `combined` | as recorded | 197 | +0.96 (+0.73 to +1.02) | +1.57 (+1.25 to +1.66) | 68.51% (1423/2077) → 69.53% (1447/2081) |
| `combined` | merged | 196 | +0.96 (+0.73 to +1.04) | +1.57 (+1.25 to +1.66) | 69.37% (1411/2034) → 70.41% (1435/2038) |

<!-- end families -->

## First slot by project

Affected picks / extras / picks without a clear label in the first slots of a project. The arms show
the difference to the parent. Projects without a difference in any arm are left out. The last line
counts the projects where the first test changes and the counts do not.

<!-- table slots -->

| Project | Group | Changes | `parent` | `additions` | `cuts` | `combined` | `ranking` | `combined-ranking` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MeGaNeKoS/logveil | panel | 1 | 0 / 0 / 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 |
| marataj/strf_hint | panel | 1 | 0 / 1 / 0 | 0 | 0 | 0 | +1 / −1 / 0 | +1 / −1 / 0 |
| ozan2003/dfa | panel | 1 | 0 / 0 / 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 |
| python-formate/astatine | panel | 1 | 0 / 0 / 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 |
| szikszail/yamltopy | panel | 1 | 0 / 0 / 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 |
| FriendlyCaptcha/friendly-captcha-python | history | 1 | 0 / 0 / 1 | 0 | 0 | 0 | +1 / 0 / −1 | +1 / 0 / −1 |
| GeorgesAlkhouri/l3wtransformer | history | 1 | 0 / 0 / 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 |
| Hackathonners/vania | history | 1 | 0 / 1 / 0 | 0 | 0 | 0 | +1 / −1 / 0 | +1 / −1 / 0 |
| SuryaThiru/mlgauge | history | 1 | 0 / 1 / 0 | 0 | 0 | 0 | +1 / −1 / 0 | +1 / −1 / 0 |
| anka-afk/astrbot_sowing_discord | history | 1 | 0 / 1 / 0 | 0 | 0 | 0 | +1 / −1 / 0 | +1 / −1 / 0 |
| danpaquin/coinbasepro-python | history | 1 | 0 / 0 / 1 | 0 | 0 | 0 | +1 / 0 / −1 | +1 / 0 / −1 |
| devolo/adaptavist | history | 1 | 0 / 1 / 0 | 0 | 0 | 0 | +1 / −1 / 0 | +1 / −1 / 0 |
| ferinazumaDEV/politeclient | history | 1 | 0 / 1 / 0 | 0 | 0 | 0 | +1 / −1 / 0 | +1 / −1 / 0 |
| historical examples | authored | 266 | 58 / 19 / 176 | 0 / 0 / +1 | 0 | 0 / 0 / +1 | +2 / 0 / −2 | +2 / 0 / −1 |
| lambdapioneer/busybee | history | 1 | 0 / 0 / 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 | 0 | +1 / 0 / 0 |
| new examples | authored | 70 | 21 / 3 / 35 | 0 / 0 / +3 | 0 | 0 / 0 / +3 | 0 | 0 / 0 / +3 |
| richard-hartmann/binfootprint | history | 1 | 0 / 1 / 0 | 0 | 0 | 0 | +1 / −1 / 0 | +1 / −1 / 0 |
| robhowley/lambda-warmer-py | history | 1 | 0 / 1 / 0 | 0 | 0 | 0 | 0 | +1 / −1 / 0 |
| termcolor/termcolor | history | 1 | 0 / 0 / 1 | 0 | 0 | 0 | +1 / 0 / −1 | +1 / 0 / −1 |
| uiri/toml | history | 1 | 0 / 1 / 0 | 0 | 0 | 0 | +1 / −1 / 0 | +1 / −1 / 0 |
| zhangt58/pyrpn | history | 1 | 0 / 1 / 0 | 0 | +1 / −1 / 0 | +1 / −1 / 0 | 0 | +1 / −1 / 0 |
| Projects with another first pick and equal counts |  |  |  | 0 | 0 | 0 | 15 | 15 |

<!-- end slots -->

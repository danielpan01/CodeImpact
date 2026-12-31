# Cross-file state v1 · milestone 100

**Offline development replay.** An avoidance proof shows that a test finishes without the change. It assumes that the
other files of the run leave the state that the test reads as they found it. This study checks that assumption file by
file. An older withdrawal without this evidence goes back into the queue. A test that milestone 99 kept only because of
other files can leave when the evidence exists.

**Result.** Of 23 older withdrawals 22 keep their evidence and one returns to the queue. Of the ten tests that milestone
99 kept for other files alone, five may leave. All six moved tests are labeled unaffected. The Meridian panel then has
65 affected and 38 unaffected picks instead of 65 and 43. Vantage does not change. All five gains come from one project,
and the [contract](CONTRACT.md) asks for two, so **the method is not recommended for adoption**.

<!-- table headline -->

| Population | Order | Selected | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vantage, 24 projects | Milestone 98 | 157 | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Vantage, 24 projects | Milestone 99 | 157 | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Vantage, 24 projects | Milestone 100 | 157 | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Meridian panel, 24 projects | Milestone 98 | 110 | 65 | 43 | 2 | 116 | 2 | 60.19% | 97.01% | 74.29% |
| Meridian panel, 24 projects | Milestone 99 | 110 | 65 | 43 | 2 | 116 | 2 | 60.19% | 97.01% | 74.29% |
| Meridian panel, 24 projects | Milestone 100 | 105 | 65 | 38 | 2 | 121 | 2 | 63.11% | 97.01% | 76.47% |
| Full history, 560 changes | Milestone 98 | 2,638 | 1,471 | 750 | 57 | 1,371 | 417 | 66.23% | 96.27% | 78.47% |
| Full history, 560 changes | Milestone 99 | 2,638 | 1,471 | 750 | 57 | 1,371 | 417 | 66.23% | 96.27% | 78.47% |
| Full history, 560 changes | Milestone 100 | 2,634 | 1,471 | 746 | 57 | 1,375 | 417 | 66.35% | 96.27% | 78.56% |

<!-- end headline -->

Unchanged tests without a budget. The label is the first draft. Milestone 100 has both parts: older withdrawals without
evidence return, and blocked tests with evidence leave.

<!-- table decisions -->

| Population | Older withdrawals | Stay out | Return | Blocked by milestone 99 | Of these leave |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vantage, 24 projects | 3 | 3 | 0 | 0 | 0 |
| Meridian panel, 24 projects | 4 | 4 | 0 | 10 | 5 |
| Full history, 560 changes | 20 | 19 | 1 | 10 | 5 |

<!-- end decisions -->

The panel is a part of the history, so the rows do not add up.

**What these numbers cannot show.**

* Nothing here measures new projects. The history and the Vantage projects were open before this method was written.
  Both are development data.
* All labels are source judgments drafted by agents. No human has reviewed them.
* The older withdrawals, the blocked tests and the source of their neighbors were known before the contract was fixed.
  So a harm count of zero is no independent evidence.
* A returned test is no error of the proof. It means that nobody could show that the other files leave its state alone.
* Production selection is unchanged. Keep the full test suite as the gate. A proof says that no followed path starts
  an edited operation. It does not say that a test passes.

[Contract](CONTRACT.md) · [All budgets, changes and test IDs](DETAILS.md) · [Inventory](inventory.jsonl) ·
[Evaluator](../../scripts/evaluate_cross_file_state.py) · [Recount](../../scripts/recount_cross_file_state.py) ·
[Tests of the recount](../../tests/test_recount_cross_file_state.py)

## The question

pytest imports every test module before the first test, and all tests share one process. A test in one file can change a
module attribute, a class, a registry or a cache that a test in another file reads. Then a proof that starts from fresh
modules describes another run.

Milestones 95 to 98 stated this as an assumption. Milestone 99 did not accept it and kept every test with a second test
module. This study asks when the assumption can be shown from the source:

* Which state does the test read, in any row and on any path?
* Which state can each other collected file write, while it is imported or while its tests run?
* If both meet in one place, does the old value come back on every path, also when a statement fails?

A proof with this evidence in both revisions is called **isolated**. The checker derives the answer again and has to
confirm it.

| Class | Meaning | Enough |
| --- | --- | --- |
| A none | The file writes no shared state | yes |
| B unrelated | It writes shared state that the test does not read | yes |
| C restored | It writes state that the test reads, and the old value comes back on every path | yes |
| D changed | Such state can stay changed | no |
| E unknown | The source does not settle it | no |

The word "no neighbor" in a table means that the proof already runs every collected file.

## The rule

* Two methods can prove an avoidance: the sealed one of milestones 95 to 97 and the corrected one of milestone 98. The
  corrected method has to give a proof, and every proof of the test has to be isolated.
* A withdrawal of milestones 96 to 98 stays only with this evidence. Otherwise the test returns to its old place with
  its old evidence.
* A protected test leaves only when milestone 99 has nothing against it except the other files, and when both methods
  give an isolated proof.
* No other test moves, and none is added. An edited test is never asked.
* No order of the files or tests is assumed. Every neighbor has to be good in both revisions.
* A refusal, a limit or an internal error counts as no evidence.

The [contract](CONTRACT.md) has the exact text. The older studies stay sealed as they are.

## The older withdrawals

Milestones 96 to 98 withdrew these tests because of an avoidance proof.

<!-- table audit -->

| The file of the test is | Withdrawn | Stay out | Return |
| --- | ---: | ---: | ---: |
| beside a second test module | 1 | 0 | 1 |
| the only test module | 22 | 22 | 0 |
| in a run that is not settled | 0 | 0 | 0 |

<!-- end audit -->

### Beside a second test module

These withdrawals lean on the assumption about other test files. A run that the study could not settle is listed here
too. Base and head give the worst class in that revision over all neighbors and both methods. A second label is the
second draft where it differs.

<!-- table withdrawals -->

| Change | Test | Neighbor files | Base | Head | Checker | Outcome | Label |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `prism_257` | `tests/test_binfootprint.py::test_version_tag` | `tests/test_ABC_Parameter.py`, `tests/test_shelve_cache.py` | E unknown | E unknown | no record | returns | unaffected |

<!-- end withdrawals -->

### In the only test module

Here a `conftest.py` or an `__init__.py` can still be a neighbor.

<!-- table withdrawals-alone -->

| Change | Test | Neighbor files | Base | Head | Checker | Outcome | Label |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `vantage_058` | `tests/test_fallback.py::TestRapidApiFallback.test_fallback_inference_and_wrappers` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `vantage_058` | `tests/test_fallback.py::TestRapidApiFallback.test_healthy_response_omits_remediation` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `vantage_058` | `tests/test_fallback.py::TestRapidApiFallback.test_mcp_rpc` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `meridian_159` | `tests/test_smoke.py::test_generate_api_rejects_unknown_encoding` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `meridian_159` | `tests/test_smoke.py::test_generate_api_rejects_url_and_path_together` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `meridian_159` | `tests/test_smoke.py::test_generate_api_requires_url_or_path` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `meridian_159` | `tests/test_smoke.py::test_import_generate_submodule` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `prism_071` | `test/test_pytest.py::TestBasicSearching.test_raise_error_on_short_search` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `prism_166` | `tests/test_main.py::TestRpn.test_repr` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_const_pi` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_func1` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_simple1` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_simple2` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_solve_str` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `sem_cron` | `test_main.py::test_environment_variable_skipped` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `sem_cron` | `test_main.py::test_invalid_special_keyword_line_insufficient_fields` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `sem_cron` | `test_main.py::test_invalid_special_keyword_line_missing_command` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `sem_cron` | `test_main.py::test_invalid_system_crontab_line_insufficient_fields` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `sem_cron` | `test_main.py::test_invalid_system_crontab_line_missing_command` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `sem_cron` | `test_main.py::test_invalid_user_crontab_line_insufficient_fields` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `sem_cron` | `test_main.py::test_invalid_user_crontab_line_invalid_minute` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |
| `sem_cron` | `test_main.py::test_invalid_user_crontab_line_missing_command` | none | no neighbor | no neighbor | confirmed | stays out | unaffected |

<!-- end withdrawals-alone -->

## The tests that milestone 99 blocked

Milestone 99 had settled every doubt about these protected tests apart from the other files. They leave only with a
confirmed record for both proofs.

<!-- table blocked -->

| Change | Test | Neighbor files | Base | Head | Checker | Outcome | Label |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `meridian_046` | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` | `tests/test_new_features.py` | E unknown | E unknown | no record | stays | unaffected |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` | `tests/test_new_features.py` | B unrelated | B unrelated | confirmed | leaves | unaffected |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` | `tests/test_new_features.py` | B unrelated | B unrelated | confirmed | leaves | unaffected |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` | `tests/test_new_features.py` | E unknown | E unknown | no record | stays | unaffected |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` | `tests/test_new_features.py` | E unknown | E unknown | no record | stays | unaffected |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver` | `tests/test_new_features.py` | E unknown | E unknown | no record | stays | unaffected |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver` | `tests/test_new_features.py` | E unknown | E unknown | no record | stays | unaffected |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` | `tests/test_new_features.py` | B unrelated | B unrelated | confirmed | leaves | unaffected |
| `meridian_046` | `tests/test_basic.py::TestUtilities.test_date_format` | `tests/test_new_features.py` | B unrelated | B unrelated | confirmed | leaves | unaffected |
| `meridian_046` | `tests/test_basic.py::TestUtilities.test_url_encoding` | `tests/test_new_features.py` | B unrelated | B unrelated | confirmed | leaves | unaffected |

<!-- end blocked -->

## All other proofs

The question was also asked about every other accepted avoidance proof. That is a diagnosis and moves no test. The table
counts the tests with a proof in changes with a second test module. A test counts once, under the worst class of both
revisions and both proof methods. It is isolated when it meets the rule above and the checker confirmed
every one of its proofs.

<!-- table proofs -->

| Role | Tests | Isolated | No neighbor | A none | B unrelated | C restored | D changed | E unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Withdrawn by milestones 96 to 98 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| Selected and protected | 29 | 13 | 0 | 3 | 10 | 0 | 0 | 16 |
| Selected and not protected | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Never selected | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| All | 30 | 13 | 0 | 3 | 10 | 0 | 0 | 17 |

<!-- end proofs -->

By project, with the number of files in base and head. Collection is the number of captured modules that are initialized
once all collected files are imported.

<!-- table projects -->

| Change | Repository | Test modules | Collected files | Collection | Tests | Isolated | No neighbor | A none | B unrelated | C restored | D changed | E unknown |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `arg_timezone` | uiri/toml | 3 | 4 | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| `life_cascade` | enricostara/eventure | 4 | 5 | 10 | 1 | 1 | 0 | 0 | 1 | 0 | 0 | 0 |
| `life_number` | syenchuk/smspdudecoder | 3 | 4 | 7 | 3 | 3 | 0 | 0 | 3 | 0 | 0 | 0 |
| `meridian_046` | DhaniAAA/panen-tweet | 2 | 4 | 6 | 10 | 5 | 0 | 0 | 5 | 0 | 0 | 5 |
| `meridian_246` | marataj/strf_hint | 2 | 2 | 5 | 3 | 3 | 0 | 3 | 0 | 0 | 0 | 0 |
| `prism_257` | richard-hartmann/binfootprint | 3 | 4 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| `prism_299` | haarcuba/dryable | 2 | 2 | 3 | 1 | 1 | 0 | 0 | 1 | 0 | 0 | 0 |

<!-- end projects -->

The same count for changes whose tests stand in one test module:

<!-- table proofs-alone -->

| Role | Tests | Isolated | No neighbor | A none | B unrelated | C restored | D changed | E unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Withdrawn by milestones 96 to 98 | 22 | 22 | 22 | 0 | 0 | 0 | 0 | 0 |
| Selected and protected | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| Selected and not protected | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Never selected | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| All | 23 | 23 | 23 | 0 | 0 | 0 | 0 | 0 |

<!-- end proofs-alone -->

## Why a proof is not isolated

A test counts in every row that applies to it, so the rows do not add up. Files counts each file once per change. A row
of the checker is a record that it did not confirm. The study can stop at the first open file of a revision, so more
files can be open than the table names. [DETAILS.md](DETAILS.md#open-obligations) has the full reasons.

<!-- table refusals -->

| Class | Mechanism | Tests | Files | Repositories |
| --- | --- | ---: | ---: | ---: |
| E unknown | a test that may write such a place is not followed to its end | 5 | 0 | 1 |
| E unknown | the import of a file is not followed to its end | 12 | 2 | 2 |
| E unknown | the runner settings are missing or not supported | 163 | 0 | 10 |

<!-- end refusals -->

## What the contract requires

The recount can decide these conditions from saved IDs, records and labels. A withdrawal here is an older one that stays
out or a new one. The contract also asks for equal results with other hash seeds, input orders and numbers of workers.
The verification run compares those.

<!-- table conditions -->

| Population | Measured | Value | Required | Holds |
| --- | --- | ---: | ---: | ---: |
| Full history, 560 changes | Withdrawn tests that a draft labels affected | 0 | 0 | yes |
| Full history, 560 changes | Withdrawn tests that a draft labels uncertain | 0 | 0 | yes |
| Full history, 560 changes | Budgets of a change with fewer affected picks | 0 | 0 | yes |
| Full history, 560 changes | Withdrawn tests without a confirmed record | 0 | 0 | yes |
| Vantage, 24 projects | Withdrawn tests that a draft labels affected | 0 | 0 | yes |
| Vantage, 24 projects | Withdrawn tests that a draft labels uncertain | 0 | 0 | yes |
| Vantage, 24 projects | Budgets of a change with fewer affected picks | 0 | 0 | yes |
| Vantage, 24 projects | Withdrawn tests without a confirmed record | 0 | 0 | yes |
| Both together | Independent repositories that lose an unaffected pick of milestone 98 | 1 | at least 2 | no |

<!-- end conditions -->

Every row has to hold before the method can be recommended. A gain in one project is a lead and no result.

## What changes in each repository

Unchanged tests without a budget, milestone 98 and then this study. One value means no difference.

<!-- table gains -->

| Population | Repository | Returns | Leaves | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Meridian panel, 24 projects | DhaniAAA/panen-tweet | 0 | 5 | 4 | 14 → 9 | 0 | 0 → 5 | 0 | 22.22% → 30.77% | 100.00% | 36.36% → 47.06% |
| Full history, 560 changes | DhaniAAA/panen-tweet | 0 | 5 | 4 | 14 → 9 | 0 | 0 → 5 | 0 | 22.22% → 30.77% | 100.00% | 36.36% → 47.06% |
| Full history, 560 changes | richard-hartmann/binfootprint | 1 | 0 | 2 | 8 → 9 | 3 | 1 → 0 | 0 | 20.00% → 18.18% | 40.00% | 26.67% → 25.00% |

<!-- end gains -->

The same totals without the repository that loses the most picks. A difference that is gone in that row comes from this
repository alone.

<!-- table largest -->

| Population | Repositories | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vantage, 24 projects | all | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Meridian panel, 24 projects | all | 65 | 43 → 38 | 2 | 116 → 121 | 2 | 60.19% → 63.11% | 97.01% | 74.29% → 76.47% |
| Meridian panel, 24 projects | without DhaniAAA/panen-tweet | 61 | 29 | 2 | 116 | 2 | 67.78% | 96.83% | 79.74% |
| Full history, 560 changes | all | 1471 | 750 → 746 | 57 | 1371 → 1375 | 417 | 66.23% → 66.35% | 96.27% | 78.47% → 78.56% |
| Full history, 560 changes | without DhaniAAA/panen-tweet | 1467 | 736 → 737 | 57 | 1371 → 1370 | 417 | 66.59% → 66.56% | 96.26% | 78.72% → 78.70% |

<!-- end largest -->

## Budgets

Each cell has affected / unaffected / uncertain picks among the first K unchanged tests of every change.

### Vantage

<!-- table vantage-unchanged-budgets -->

| Order | 1 | 3 | 5 | 10 | No budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 15 / 8 / 0 | 37 / 25 / 0 | 54 / 38 / 0 | 72 / 61 / 0 | 73 / 71 / 0 |
| Milestones 95 to 97 | 16 / 7 / 0 | 37 / 23 / 0 | 55 / 35 / 0 | 73 / 58 / 0 | 74 / 68 / 0 |
| Milestone 98 | 16 / 7 / 0 | 38 / 23 / 0 | 59 / 35 / 0 | 83 / 58 / 0 | 89 / 68 / 0 |
| Milestone 99 | 16 / 7 / 0 | 38 / 23 / 0 | 59 / 35 / 0 | 83 / 58 / 0 | 89 / 68 / 0 |
| Milestone 100, audit only | 16 / 7 / 0 | 38 / 23 / 0 | 59 / 35 / 0 | 83 / 58 / 0 | 89 / 68 / 0 |
| Milestone 100 | 16 / 7 / 0 | 38 / 23 / 0 | 59 / 35 / 0 | 83 / 58 / 0 | 89 / 68 / 0 |

<!-- end vantage-unchanged-budgets -->

### Meridian panel

<!-- table panel-unchanged-budgets -->

| Order | 1 | 3 | 5 | 10 | No budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 12 / 3 / 0 | 21 / 11 / 0 | 24 / 21 / 0 | 25 / 35 / 2 | 28 / 47 / 2 |
| Milestones 95 to 97 | 20 / 3 / 0 | 43 / 11 / 0 | 55 / 19 / 0 | 62 / 31 / 2 | 65 / 43 / 2 |
| Milestone 98 | 20 / 3 / 0 | 43 / 11 / 0 | 55 / 19 / 0 | 62 / 31 / 2 | 65 / 43 / 2 |
| Milestone 99 | 20 / 3 / 0 | 43 / 11 / 0 | 55 / 19 / 0 | 62 / 31 / 2 | 65 / 43 / 2 |
| Milestone 100, audit only | 20 / 3 / 0 | 43 / 11 / 0 | 55 / 19 / 0 | 62 / 31 / 2 | 65 / 43 / 2 |
| Milestone 100 | 20 / 3 / 0 | 43 / 11 / 0 | 55 / 19 / 0 | 64 / 29 / 2 | 65 / 38 / 2 |

<!-- end panel-unchanged-budgets -->

### Full history

<!-- table history-unchanged-budgets -->

| Order | 1 | 3 | 5 | 10 | No budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 195 / 90 / 216 | 354 / 209 / 358 | 468 / 308 / 369 | 676 / 478 / 385 | 1207 / 996 / 413 |
| Milestones 95 to 97 | 241 / 63 / 222 | 465 / 159 / 363 | 630 / 238 / 375 | 887 / 369 / 391 | 1471 / 750 / 417 |
| Milestone 98 | 241 / 63 / 222 | 465 / 159 / 363 | 630 / 238 / 375 | 887 / 369 / 391 | 1471 / 750 / 417 |
| Milestone 99 | 241 / 63 / 222 | 465 / 159 / 363 | 630 / 238 / 375 | 887 / 369 / 391 | 1471 / 750 / 417 |
| Milestone 100, audit only | 241 / 63 / 222 | 465 / 159 / 363 | 630 / 238 / 375 | 887 / 369 / 391 | 1471 / 751 / 417 |
| Milestone 100 | 241 / 63 / 222 | 465 / 159 / 363 | 630 / 238 / 375 | 889 / 367 / 391 | 1471 / 746 / 417 |

<!-- end history-unchanged-budgets -->

[DETAILS.md](DETAILS.md#all-budgets) has every amount and rate, also for the whole head and the second label draft.

## Effort

Counts of the saved run. They repeat exactly on every machine.

<!-- table effort -->

| Counted | Number |
| --- | ---: |
| changes | 86 |
| checks | 36 |
| confirmed | 36 |
| crashes | 0 |
| disagreements | 0 |
| effects, changed | 0 |
| effects, none | 36 |
| effects, restored | 0 |
| effects, unknown | 24 |
| effects, unrelated | 34 |
| faults | 0 |
| hits | 0 |
| isolated | 36 |
| limits | 16 |
| multi | 7 |
| neighbors | 94 |
| proofs | 216 |
| records | 36 |
| refused | 0 |
| restorations | 0 |
| restored | 1 |
| roles, protected | 59 |
| roles, selected | 134 |
| roles, unselected | 0 |
| roles, withdrawn | 23 |
| steps | 30,462 |
| summaries | 10 |
| tests | 216 |
| undecided | 0 |
| withdrawn | 5 |
| writes_relevant | 10 |
| writes_unrelated | 446 |

<!-- end effort -->

## Cost

The sealed run took 294 s with eight workers and at most 507 MiB in one process. The Mac has 15 cores and was busy with
other work all the time. A draft took 143 s with ten workers. The slowest question is the one test of `life_cascade`: 46
s in the checker and 1 s in the producer. Nothing is cached on disk. Within a run, an answer is kept per project,
revision, file and proof. No proof reused an answer of another one in this run.

## Checks

* **Two sides.** The checker was written from the contract without sight of the producer. It confirms all
  36 records of real projects.
* **Attack.** 885 authored programs. 771 of them are unsafe, and the older method has a proof to ask about for 765. None
  of these passes both sides, none passes the producer alone, one passes the checker alone. Both sides accept 102 of the
  114 harmless ones. In earlier rounds at least 13 unsafe programs had passed both sides, and each became a rule. In the
  last round, with frozen code, none of 32 new unsafe programs did.
* **Forgeries.** The checker refused all 1,322 damaged records and inputs.
* **Repeats.** Seeds 11 and 73, both file orders, one and eight workers: the same report byte for byte. A copy with the
  evaluators and receipts of the pending release gives it as well.

The recount uses neither the evaluator nor its scorer. It reads the older orders and the sealed avoidance proofs from
authenticated parents. It compares the digest of each isolation record with its proof, derives the neighbors from the
collected and the loaded files, derives both orders from the single decisions, and counts again. It does not ask the
producer or the checker again. That is the part of the verification run. A stale table or inventory fails.

## Limits

* The answer holds for the plain command `pytest` in the root folder with one process. Options, plugins of the project
  and another import mode are outside of the claim.
* The method judges source text. What installed packages keep for themselves stays an assumption, as in all proofs of
  this line.
* A class E says that the source did not settle the question. It does not say that a file disturbs the test.
* A neighbor may be judged by names alone. Then code counts that may never run, so some refusals are too strict.
* The extended method has no sealed records. The recount can compare its records only with the digest that the report
  names and with the snapshots of the sealed proofs.
* The history and the panel guided the earlier milestones, and Vantage has been development data since its first run.
  Only projects that nobody has opened can show transfer.
* The producer, the checker, both label drafts and the recount come from the same kind of author and can share an error.
* The proofs have the [known limits](../operation-reach-v1/LIMITS.md) of the older studies.
* The sealed method of milestone 98 judges the tests of a proof's own file. Both of its sides miss four forms there: a
  test class with only `runTest`, a module-level `__getattr__`, a module-level `setup()`, and `*=` on a filled shared
  list through a local name. No withdrawal has one of them. With another collected file the new rules see all four.
* All 22 confirmed older withdrawals are in runs without another collected file. Only 13 confirmed tests, in five
  projects, have one.

## Reproduce

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_cross_file_state
.venv/bin/python -m scripts.recount_cross_file_state
```

The [original receipt](pre-31216-receipt.json) predates the inherited descriptor repair.
Only `program.method` changes in the [compatibility receipt](receipt.json).

The first command compares the run with the receipt and writes `reports/cross-file-state.json`. The second one checks
the report, the receipt, the tables and the inventory. `--write` fills the tables and the inventory from a report that
passed every check.

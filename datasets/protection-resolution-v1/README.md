# Protection resolution v1 · milestone 99

**Offline development replay. This milestone lifts no protection.** An older study kept some tests because it could not
read the runner configuration. Every later study respected that, even when a checked proof shows that the test finishes
without the change. This study asks when the later proof may win. No test meets the final rule, so every order stays as
milestone 98 left it.

<!-- table headline -->

| Population | Withdrawn | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vantage, 24 projects | 0 | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Meridian panel, 24 projects | 0 | 65 | 43 | 2 | 116 | 2 | 60.19% | 97.01% | 74.29% |
| Full history, 560 changes | 0 | 1471 | 750 | 57 | 1371 | 417 | 66.23% | 96.27% | 78.47% |

<!-- end headline -->

Unchanged tests without a budget, milestone 98 and then this study. One value means no difference.

**Why every test stays.** The proofs of milestones 95 to 98 assume that other test files leave the captured modules as
they found them. The older study never made this assumption, so a withdrawal may not lean on it. pytest imports every
test module before the first test, and all tests share one process. The tests that meet all other conditions stand
beside a second test module. For them the obligation `other test modules` is open.

**Diagnosis, if other test files changed nothing.** This table shows what would leave if that assumption held. It is no
result of this milestone, and no order adopts it.

<!-- table diagnosis -->

| Population | Would leave | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vantage, 24 projects | 0 | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Meridian panel, 24 projects | 10 | 65 | 43 → 33 | 2 | 116 → 126 | 2 | 60.19% → 66.33% | 97.01% | 74.29% → 78.79% |
| Full history, 560 changes | 10 | 1471 | 750 → 740 | 57 | 1371 → 1381 | 417 | 66.23% → 66.53% | 96.27% | 78.47% → 78.68% |

<!-- end diagnosis -->

The first version of the rule did not ask about other test files, and a first draft run withdrew the tests of this
diagnosis. An adversary then wrote programs in which that version withdraws a test that reaches the change. The rule
became stricter after that. The additions can only keep more tests.

**What these numbers cannot show.**

* Nothing here measures new projects. The older changes and the Vantage projects were open before this method was
  written. Both are development data.
* All labels are source judgments drafted by agents. No human has reviewed them.
* Milestone 96 had already measured what happens when a proof overrides every protection. The 29 tests that its
  diagnostic order withdrew were known, and none of them is labeled affected. So no harm count here is independent
  evidence, neither for the rule nor for the diagnosis.
* Production selection is unchanged. Keep the full test suite as the gate. A proof says that no followed path starts
  an edited operation. It does not say that a test passes.

[Contract](CONTRACT.md) · [All budgets, changes and test IDs](DETAILS.md) · [Inventory](inventory.jsonl) ·
[Evaluator](../../scripts/evaluate_protection_resolution.py) ·
[Recount](../../scripts/recount_protection_resolution.py) ·
[Tests of the recount](../../tests/test_recount_protection_resolution.py)

## The rule

* A test can be reconsidered when every reason to protect it is a runner configuration. One reason of any other kind
  keeps it.
* The settings of both revisions must be captured, understood and equal. Supported settings alone never withdraw a
  test.
* Every stop of the older configuration policy is derived again from the source, not only the first one that it
  saved. Each one needs a rule that settles it.
* The sealed method of milestones 95 to 97 and the corrected method of milestone 98 must both have an accepted
  avoidance proof.
* The file of the test must be the only test module of both revisions, and both proofs must have run every package file
  above it and every `conftest.py`. These are the obligations `other test modules` and `collected files`.
* The checker starts again from the source and has to confirm the withdrawal. A refusal, a limit or an internal error
  keeps the test.

The [contract](CONTRACT.md) has the exact text and marks what was added after the first draft run.

## What the contract requires

The recount can decide these conditions from saved IDs and labels. Any label of the first draft counts here. The
contract also asks for equal results with other hash seeds, file orders and numbers of workers. The verification run
compares those.

<!-- table conditions -->

| Population | Measured | Value | Required | Holds |
| --- | --- | ---: | ---: | ---: |
| Full history, 560 changes | Affected tests withdrawn | 0 | 0 | yes |
| Full history, 560 changes | Uncertain tests withdrawn | 0 | 0 | yes |
| Full history, 560 changes | Budgets of a change with fewer affected picks | 0 | 0 | yes |
| Full history, 560 changes | Repositories that lose an unaffected pick | 0 | no bound |  |
| Vantage, 24 projects | Affected tests withdrawn | 0 | 0 | yes |
| Vantage, 24 projects | Uncertain tests withdrawn | 0 | 0 | yes |
| Vantage, 24 projects | Budgets of a change with fewer affected picks | 0 | 0 | yes |
| Vantage, 24 projects | Repositories that lose an unaffected pick | 0 | no bound |  |
| Both together | Repositories that lose an unaffected pick | 0 | at least 2 | no |

<!-- end conditions -->

A rule that withdraws nothing meets the conditions about harm in any case. It shows no gain, so the method cannot be
recommended.

## Protected tests by category

The rows count unchanged tests that milestone 98 selects and an older study protects. A test with protections of
several categories counts once in each of them, so the rows do not add up. The last two rows count every test once.

* Affected, unaffected and uncertain are the first label draft.
* Avoidance proof means that at least one of the two methods has an accepted proof.
* Supported settings means that the settings of the change are understood and equal in both revisions.
* Reconsidered means that all protections of the test are runner configurations.
* Diagnosis only means that the test would leave if other test files changed nothing.

### Vantage

<!-- table categories-vantage -->

| Category | Tests | Changes | Repositories | Affected | Unaffected | Uncertain | Avoidance proof | Supported settings | Reconsidered | Withdrawn | Diagnosis only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| runner configuration | 39 | 6 | 6 | 30 | 9 | 0 | 0 | 30 | 39 | 0 | 0 |
| resource exhaustion | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| collection | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fixtures | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| callbacks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| imports | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ambiguous binding | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| dynamic behavior | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| unmatched change | 19 | 4 | 4 | 15 | 4 | 0 | 1 | 3 | 0 | 0 | 0 |
| withdrawal refused | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| unclassified | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| only runner configuration | 39 | 6 | 6 | 30 | 9 | 0 | 0 | 30 | 39 | 0 | 0 |
| any category | 58 | 10 | 10 | 45 | 13 | 0 | 1 | 33 | 39 | 0 | 0 |

<!-- end categories-vantage -->

### Meridian panel

<!-- table categories-panel -->

| Category | Tests | Changes | Repositories | Affected | Unaffected | Uncertain | Avoidance proof | Supported settings | Reconsidered | Withdrawn | Diagnosis only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| runner configuration | 47 | 6 | 6 | 16 | 29 | 2 | 10 | 18 | 47 | 0 | 10 |
| resource exhaustion | 3 | 1 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| collection | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fixtures | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| callbacks | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| imports | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ambiguous binding | 3 | 1 | 1 | 3 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| dynamic behavior | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| unmatched change | 25 | 6 | 6 | 21 | 4 | 0 | 3 | 24 | 0 | 0 | 0 |
| withdrawal refused | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| unclassified | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| only runner configuration | 47 | 6 | 6 | 16 | 29 | 2 | 10 | 18 | 47 | 0 | 10 |
| any category | 78 | 14 | 14 | 43 | 33 | 2 | 13 | 45 | 47 | 0 | 10 |

<!-- end categories-panel -->

### Full history

<!-- table categories-history -->

| Category | Tests | Changes | Repositories | Affected | Unaffected | Uncertain | Avoidance proof | Supported settings | Reconsidered | Withdrawn | Diagnosis only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| runner configuration | 365 | 49 | 49 | 241 | 101 | 23 | 24 | 137 | 283 | 0 | 10 |
| resource exhaustion | 685 | 57 | 27 | 411 | 239 | 35 | 25 | 28 | 0 | 0 | 0 |
| collection | 3 | 1 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fixtures | 13 | 1 | 1 | 0 | 7 | 6 | 0 | 13 | 0 | 0 | 0 |
| callbacks | 26 | 5 | 4 | 24 | 0 | 2 | 0 | 2 | 0 | 0 | 0 |
| imports | 31 | 2 | 2 | 19 | 12 | 0 | 0 | 13 | 0 | 0 | 0 |
| ambiguous binding | 25 | 7 | 7 | 16 | 8 | 1 | 0 | 20 | 0 | 0 | 0 |
| dynamic behavior | 45 | 3 | 3 | 1 | 44 | 0 | 0 | 3 | 0 | 0 | 0 |
| unmatched change | 327 | 54 | 37 | 144 | 157 | 26 | 24 | 216 | 0 | 0 | 0 |
| withdrawal refused | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| unclassified | 15 | 4 | 4 | 15 | 0 | 0 | 0 | 15 | 0 | 0 | 0 |
| only runner configuration | 283 | 41 | 41 | 189 | 74 | 20 | 10 | 87 | 283 | 0 | 10 |
| any category | 1428 | 166 | 115 | 803 | 535 | 90 | 58 | 397 | 283 | 0 | 10 |

<!-- end categories-history -->

[inventory.jsonl](inventory.jsonl) has one row for each of these tests: its protections with study, kind, reason,
revision and category, its rank in each order, the inherited evidence, the settings, both claims, the obligations
that are not settled, the answers of the checker and the decision. The field `assumed` is the answer for the diagnosis
and no decision. The field `label` was joined after the decision.

## From protected to withdrawn

Each row keeps the tests of the row above that also meet its condition. The method of milestone 98 is asked only when
everything else is settled. The row of the diagnosis is no withdrawal. The two rows of the rule come after it.

### Vantage

<!-- table funnel-vantage -->

| Left after | Tests | Changes | Repositories | Affected | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Protected and selected by milestone 98 | 58 | 10 | 10 | 45 | 13 | 0 |
| Every protection is a runner configuration | 39 | 6 | 6 | 30 | 9 | 0 |
| The runner settings are supported and equal | 30 | 4 | 4 | 23 | 7 | 0 |
| Milestones 95 to 97 have an avoidance proof | 0 | 0 | 0 | 0 | 0 | 0 |
| Every other obligation is settled | 0 | 0 | 0 | 0 | 0 | 0 |
| The method of milestone 98 has a proof too | 0 | 0 | 0 | 0 | 0 | 0 |
| Diagnosis: the checker agrees, if other test files changed nothing | 0 | 0 | 0 | 0 | 0 | 0 |
| Rule: no other test module, and the proofs ran all collected files | 0 | 0 | 0 | 0 | 0 | 0 |
| Rule: the checker confirms, so the test is withdrawn | 0 | 0 | 0 | 0 | 0 | 0 |

<!-- end funnel-vantage -->

### Meridian panel

<!-- table funnel-panel -->

| Left after | Tests | Changes | Repositories | Affected | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Protected and selected by milestone 98 | 78 | 14 | 14 | 43 | 33 | 2 |
| Every protection is a runner configuration | 47 | 6 | 6 | 16 | 29 | 2 |
| The runner settings are supported and equal | 18 | 1 | 1 | 4 | 14 | 0 |
| Milestones 95 to 97 have an avoidance proof | 10 | 1 | 1 | 0 | 10 | 0 |
| Every other obligation is settled | 10 | 1 | 1 | 0 | 10 | 0 |
| The method of milestone 98 has a proof too | 10 | 1 | 1 | 0 | 10 | 0 |
| Diagnosis: the checker agrees, if other test files changed nothing | 10 | 1 | 1 | 0 | 10 | 0 |
| Rule: no other test module, and the proofs ran all collected files | 0 | 0 | 0 | 0 | 0 | 0 |
| Rule: the checker confirms, so the test is withdrawn | 0 | 0 | 0 | 0 | 0 | 0 |

<!-- end funnel-panel -->

### Full history

<!-- table funnel-history -->

| Left after | Tests | Changes | Repositories | Affected | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Protected and selected by milestone 98 | 1428 | 166 | 115 | 803 | 535 | 90 |
| Every protection is a runner configuration | 283 | 41 | 41 | 189 | 74 | 20 |
| The runner settings are supported and equal | 87 | 11 | 11 | 56 | 25 | 6 |
| Milestones 95 to 97 have an avoidance proof | 10 | 1 | 1 | 0 | 10 | 0 |
| Every other obligation is settled | 10 | 1 | 1 | 0 | 10 | 0 |
| The method of milestone 98 has a proof too | 10 | 1 | 1 | 0 | 10 | 0 |
| Diagnosis: the checker agrees, if other test files changed nothing | 10 | 1 | 1 | 0 | 10 | 0 |
| Rule: no other test module, and the proofs ran all collected files | 0 | 0 | 0 | 0 | 0 | 0 |
| Rule: the checker confirms, so the test is withdrawn | 0 | 0 | 0 | 0 | 0 | 0 |

<!-- end funnel-history -->

## Withdrawn tests

<!-- table withdrawn -->

None.

<!-- end withdrawn -->

## The diagnosis in detail

Tests that would leave if other test files changed nothing. They all stay. The rank is the place in the order of
milestone 98. A second label is the second draft where it differs.

<!-- table diagnosis-tests -->

| Change | Test | Label | Rank | Open obligation | Answer of the checker |
| --- | --- | --- | --- | --- | --- |
| `meridian_046` | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` | unaffected | 2 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` | unaffected | 4 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` | unaffected | 5 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` | unaffected | 6 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` | unaffected | 7 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver` | unaffected | 8 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver` | unaffected | 9 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` | unaffected | 10 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |
| `meridian_046` | `tests/test_basic.py::TestUtilities.test_date_format` | unaffected | 14 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |
| `meridian_046` | `tests/test_basic.py::TestUtilities.test_url_encoding` | unaffected | 15 | other test modules: tests/test_new_features.py in base and head | undecided: tests/test_new_features.py is another test module |

<!-- end diagnosis-tests -->

Repositories behind the diagnosis, with the rates of all their unchanged tests before and after:

<!-- table diagnosis-gains -->

| Population | Repository | Changes | Would leave | Affected | Unaffected | Uncertain | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Meridian panel, 24 projects | DhaniAAA/panen-tweet | 1 | 10 | 0 | 10 | 0 | 22.22% → 50.00% | 100.00% | 36.36% → 66.67% |
| Full history, 560 changes | DhaniAAA/panen-tweet | 1 | 10 | 0 | 10 | 0 | 22.22% → 50.00% | 100.00% | 36.36% → 66.67% |

<!-- end diagnosis-gains -->

The same diagnosis without the repository that would lose the most unaffected picks. A difference that is gone in that
row comes from this repository alone.

<!-- table diagnosis-largest -->

| Population | Repositories | Would leave | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vantage, 24 projects | all | 0 | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Meridian panel, 24 projects | all | 10 | 65 | 43 → 33 | 2 | 116 → 126 | 2 | 60.19% → 66.33% | 97.01% | 74.29% → 78.79% |
| Meridian panel, 24 projects | without DhaniAAA/panen-tweet | 0 | 61 | 29 | 2 | 116 | 2 | 67.78% | 96.83% | 79.74% |
| Full history, 560 changes | all | 10 | 1471 | 750 → 740 | 57 | 1371 → 1381 | 417 | 66.23% → 66.53% | 96.27% | 78.47% → 78.68% |
| Full history, 560 changes | without DhaniAAA/panen-tweet | 0 | 1467 | 736 | 57 | 1371 | 417 | 66.59% | 96.26% | 78.72% |

<!-- end diagnosis-largest -->

[DETAILS.md](DETAILS.md#diagnosis-if-other-test-files-changed-nothing) has the diagnosis for every budget.

## Tests with a proof that stay

These protected tests have an avoidance proof of at least one method. The reason is the first obligation that is not
settled, or the answer of the checker. [DETAILS.md](DETAILS.md#tests-with-a-proof-that-stay) names each test with
everything that is open.

<!-- table kept-reasons -->

| Change | Label | Reason | Tests |
| --- | --- | --- | ---: |
| `arg_timezone` | unaffected | protection reasons: also kept for: unmatched change | 11 |
| `cachetools_locked` | unaffected | protection reasons: also kept for: resource exhaustion | 2 |
| `control-plugin` | uncertain | protection reasons: also kept for: unmatched change | 3 |
| `dagflow_jitter` | unaffected | protection reasons: also kept for: resource exhaustion | 4 |
| `dispatch-constructor` | unaffected | protection reasons: also kept for: unmatched change | 1 |
| `humanize_companions` | unaffected | protection reasons: also kept for: resource exhaustion | 3 |
| `humanize_private` | unaffected | protection reasons: also kept for: resource exhaustion | 3 |
| `init_companions` | unaffected | protection reasons: also kept for: resource exhaustion | 3 |
| `life_cascade` | unaffected | protection reasons: also kept for: resource exhaustion | 1 |
| `life_number` | unaffected | protection reasons: also kept for: unmatched change | 3 |
| `meridian_046` | unaffected | other test modules: tests/test_new_features.py in base and head | 10 |
| `meridian_246` | unaffected | protection reasons: also kept for: unmatched change | 3 |
| `polite_headers` | unaffected | protection reasons: also kept for: resource exhaustion | 6 |
| `prism_299` | unaffected | protection reasons: also kept for: unmatched change | 1 |
| `riprova_timeout` | unaffected | protection reasons: also kept for: resource exhaustion, unmatched change | 1 |
| `tomli_mapping` | unaffected | protection reasons: also kept for: resource exhaustion | 1 |
| `transfer-exit-conftest` | uncertain | protection reasons: also kept for: unmatched change | 1 |
| `transfer-exit-over_limit` | uncertain | protection reasons: also kept for: resource exhaustion | 1 |
| `vantage_339` | unaffected | protection reasons: also kept for: unmatched change | 1 |

<!-- end kept-reasons -->

## Results

Discovered tests are all test definitions of the head. Uncertain tests have no clear label and count in neither
precision nor recall. A rate with the denominator zero is undefined. F1 is undefined when precision or recall is.
The Meridian panel is a part of the full history. Vantage is not, and the two are never added up.

### Vantage, unchanged tests

<!-- table vantage-unchanged -->

| Order | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 250 | 144 | 106 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69% | 76.04% | 60.83% |
| Milestone 94 | 250 | 144 | 106 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69% | 76.04% | 60.83% |
| Milestones 95 to 97 | 250 | 142 | 108 | 74 | 68 | 22 | 86 | 0 | 0 | 52.11% | 77.08% | 62.18% |
| Milestone 98 | 250 | 157 | 93 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69% | 92.71% | 70.36% |
| Milestone 99 | 250 | 157 | 93 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69% | 92.71% | 70.36% |

<!-- end vantage-unchanged -->

### Vantage, whole head

<!-- table vantage-whole-head -->

| Order | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 274 | 168 | 106 | 97 | 71 | 23 | 83 | 0 | 0 | 57.74% | 80.83% | 67.36% |
| Milestone 94 | 274 | 168 | 106 | 97 | 71 | 23 | 83 | 0 | 0 | 57.74% | 80.83% | 67.36% |
| Milestones 95 to 97 | 274 | 166 | 108 | 98 | 68 | 22 | 86 | 0 | 0 | 59.04% | 81.67% | 68.53% |
| Milestone 98 | 274 | 181 | 93 | 113 | 68 | 7 | 86 | 0 | 0 | 62.43% | 94.17% | 75.08% |
| Milestone 99 | 274 | 181 | 93 | 113 | 68 | 7 | 86 | 0 | 0 | 62.43% | 94.17% | 75.08% |

<!-- end vantage-whole-head -->

### Meridian panel, unchanged tests

<!-- table panel-unchanged -->

| Order | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 241 | 77 | 164 | 28 | 47 | 39 | 112 | 2 | 13 | 37.33% | 41.79% | 39.44% |
| Milestone 94 | 241 | 103 | 138 | 54 | 47 | 13 | 112 | 2 | 13 | 53.47% | 80.60% | 64.29% |
| Milestones 95 to 97 | 241 | 110 | 131 | 65 | 43 | 2 | 116 | 2 | 13 | 60.19% | 97.01% | 74.29% |
| Milestone 98 | 241 | 110 | 131 | 65 | 43 | 2 | 116 | 2 | 13 | 60.19% | 97.01% | 74.29% |
| Milestone 99 | 241 | 110 | 131 | 65 | 43 | 2 | 116 | 2 | 13 | 60.19% | 97.01% | 74.29% |

<!-- end panel-unchanged -->

### Meridian panel, whole head

<!-- table panel-whole-head -->

| Order | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 258 | 94 | 164 | 45 | 47 | 39 | 112 | 2 | 13 | 48.91% | 53.57% | 51.14% |
| Milestone 94 | 258 | 120 | 138 | 71 | 47 | 13 | 112 | 2 | 13 | 60.17% | 84.52% | 70.30% |
| Milestones 95 to 97 | 258 | 127 | 131 | 82 | 43 | 2 | 116 | 2 | 13 | 65.60% | 97.62% | 78.47% |
| Milestone 98 | 258 | 127 | 131 | 82 | 43 | 2 | 116 | 2 | 13 | 65.60% | 97.62% | 78.47% |
| Milestone 99 | 258 | 127 | 131 | 82 | 43 | 2 | 116 | 2 | 13 | 65.60% | 97.62% | 78.47% |

<!-- end panel-whole-head -->

### Full history, unchanged tests

<!-- table history-unchanged -->

| Order | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 4,117 | 2,616 | 1,501 | 1,207 | 996 | 321 | 1,125 | 413 | 55 | 54.79% | 78.99% | 64.70% |
| Milestone 94 | 4,117 | 2,630 | 1,487 | 1,447 | 770 | 81 | 1,351 | 413 | 55 | 65.27% | 94.70% | 77.28% |
| Milestones 95 to 97 | 4,117 | 2,638 | 1,479 | 1,471 | 750 | 57 | 1,371 | 417 | 51 | 66.23% | 96.27% | 78.47% |
| Milestone 98 | 4,117 | 2,638 | 1,479 | 1,471 | 750 | 57 | 1,371 | 417 | 51 | 66.23% | 96.27% | 78.47% |
| Milestone 99 | 4,117 | 2,638 | 1,479 | 1,471 | 750 | 57 | 1,371 | 417 | 51 | 66.23% | 96.27% | 78.47% |

<!-- end history-unchanged -->

### Full history, whole head

<!-- table history-whole-head -->

| Order | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 4,365 | 2,861 | 1,504 | 1,451 | 996 | 324 | 1,125 | 414 | 55 | 59.30% | 81.75% | 68.74% |
| Milestone 94 | 4,365 | 2,875 | 1,490 | 1,691 | 770 | 84 | 1,351 | 414 | 55 | 68.71% | 95.27% | 79.84% |
| Milestones 95 to 97 | 4,365 | 2,883 | 1,482 | 1,715 | 750 | 60 | 1,371 | 418 | 51 | 69.57% | 96.62% | 80.90% |
| Milestone 98 | 4,365 | 2,883 | 1,482 | 1,715 | 750 | 60 | 1,371 | 418 | 51 | 69.57% | 96.62% | 80.90% |
| Milestone 99 | 4,365 | 2,883 | 1,482 | 1,715 | 750 | 60 | 1,371 | 418 | 51 | 69.57% | 96.62% | 80.90% |

<!-- end history-whole-head -->

### Vantage with the second label draft, unchanged tests

A second agent labeled the same tests again. No order depends on either draft.

<!-- table second-unchanged -->

| Order | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 250 | 144 | 106 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86% | 77.45% | 64.23% |
| Milestone 94 | 250 | 144 | 106 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86% | 77.45% | 64.23% |
| Milestones 95 to 97 | 250 | 142 | 108 | 80 | 62 | 22 | 86 | 0 | 0 | 56.34% | 78.43% | 65.57% |
| Milestone 98 | 250 | 157 | 93 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51% | 93.14% | 73.36% |
| Milestone 99 | 250 | 157 | 93 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51% | 93.14% | 73.36% |

<!-- end second-unchanged -->

### Vantage with the second label draft, whole head

<!-- table second-whole-head -->

| Order | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 274 | 168 | 106 | 103 | 65 | 23 | 83 | 0 | 0 | 61.31% | 81.75% | 70.07% |
| Milestone 94 | 274 | 168 | 106 | 103 | 65 | 23 | 83 | 0 | 0 | 61.31% | 81.75% | 70.07% |
| Milestones 95 to 97 | 274 | 166 | 108 | 104 | 62 | 22 | 86 | 0 | 0 | 62.65% | 82.54% | 71.23% |
| Milestone 98 | 274 | 181 | 93 | 119 | 62 | 7 | 86 | 0 | 0 | 65.75% | 94.44% | 77.52% |
| Milestone 99 | 274 | 181 | 93 | 119 | 62 | 7 | 86 | 0 | 0 | 65.75% | 94.44% | 77.52% |

<!-- end second-whole-head -->

## Budgets

Unchanged tests. Each cell counts affected, unaffected and uncertain picks among the first K of every change.
[DETAILS.md](DETAILS.md#all-budgets) has all amounts and the whole head.

### Vantage

<!-- table vantage-unchanged-budgets -->

| Order | 1 | 3 | 5 | 10 | No budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 15 / 8 / 0 | 37 / 25 / 0 | 54 / 38 / 0 | 72 / 61 / 0 | 73 / 71 / 0 |
| Milestone 94 | 15 / 8 / 0 | 37 / 25 / 0 | 54 / 38 / 0 | 72 / 61 / 0 | 73 / 71 / 0 |
| Milestones 95 to 97 | 16 / 7 / 0 | 37 / 23 / 0 | 55 / 35 / 0 | 73 / 58 / 0 | 74 / 68 / 0 |
| Milestone 98 | 16 / 7 / 0 | 38 / 23 / 0 | 59 / 35 / 0 | 83 / 58 / 0 | 89 / 68 / 0 |
| Milestone 99 | 16 / 7 / 0 | 38 / 23 / 0 | 59 / 35 / 0 | 83 / 58 / 0 | 89 / 68 / 0 |

<!-- end vantage-unchanged-budgets -->

### Meridian panel

<!-- table panel-unchanged-budgets -->

| Order | 1 | 3 | 5 | 10 | No budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 12 / 3 / 0 | 21 / 11 / 0 | 24 / 21 / 0 | 25 / 35 / 2 | 28 / 47 / 2 |
| Milestone 94 | 16 / 3 / 0 | 33 / 11 / 0 | 44 / 21 / 0 | 51 / 35 / 2 | 54 / 47 / 2 |
| Milestones 95 to 97 | 20 / 3 / 0 | 43 / 11 / 0 | 55 / 19 / 0 | 62 / 31 / 2 | 65 / 43 / 2 |
| Milestone 98 | 20 / 3 / 0 | 43 / 11 / 0 | 55 / 19 / 0 | 62 / 31 / 2 | 65 / 43 / 2 |
| Milestone 99 | 20 / 3 / 0 | 43 / 11 / 0 | 55 / 19 / 0 | 62 / 31 / 2 | 65 / 43 / 2 |

<!-- end panel-unchanged-budgets -->

### Full history

<!-- table history-unchanged-budgets -->

| Order | 1 | 3 | 5 | 10 | No budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 195 / 90 / 216 | 354 / 209 / 358 | 468 / 308 / 369 | 676 / 478 / 385 | 1207 / 996 / 413 |
| Milestone 94 | 234 / 64 / 218 | 447 / 161 / 359 | 607 / 244 / 371 | 860 / 383 / 387 | 1447 / 770 / 413 |
| Milestones 95 to 97 | 241 / 63 / 222 | 465 / 159 / 363 | 630 / 238 / 375 | 887 / 369 / 391 | 1471 / 750 / 417 |
| Milestone 98 | 241 / 63 / 222 | 465 / 159 / 363 | 630 / 238 / 375 | 887 / 369 / 391 | 1471 / 750 / 417 |
| Milestone 99 | 241 / 63 / 222 | 465 / 159 / 363 | 630 / 238 / 375 | 887 / 369 / 391 | 1471 / 750 / 417 |

<!-- end history-unchanged-budgets -->

## Micro and macro averages

Unchanged tests without a budget. The first row of each order counts all tests together, so a large change weighs
more. The other rows are plain means, once over changes and once over repositories. A change or repository whose rate
is undefined is left out of that mean, and the column beside it shows how many values were defined. All authored
examples of one kind share one repository name.

### Vantage

<!-- table vantage-unchanged-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 50.69% |  | 76.04% |  | 60.83% |  |
| Shipped analyzer | mean over changes | 54.17% | 23 of 24 | 80.16% | 24 of 24 | 58.57% | 23 of 24 |
| Shipped analyzer | mean over repositories | 54.17% | 23 of 24 | 80.16% | 24 of 24 | 58.57% | 23 of 24 |
| Milestone 94 | all tests together | 50.69% |  | 76.04% |  | 60.83% |  |
| Milestone 94 | mean over changes | 54.17% | 23 of 24 | 80.16% | 24 of 24 | 58.57% | 23 of 24 |
| Milestone 94 | mean over repositories | 54.17% | 23 of 24 | 80.16% | 24 of 24 | 58.57% | 23 of 24 |
| Milestones 95 to 97 | all tests together | 52.11% |  | 77.08% |  | 62.18% |  |
| Milestones 95 to 97 | mean over changes | 58.16% | 23 of 24 | 82.24% | 24 of 24 | 62.34% | 23 of 24 |
| Milestones 95 to 97 | mean over repositories | 58.16% | 23 of 24 | 82.24% | 24 of 24 | 62.34% | 23 of 24 |
| Milestone 98 | all tests together | 56.69% |  | 92.71% |  | 70.36% |  |
| Milestone 98 | mean over changes | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 98 | mean over repositories | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 99 | all tests together | 56.69% |  | 92.71% |  | 70.36% |  |
| Milestone 99 | mean over changes | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 99 | mean over repositories | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |

<!-- end vantage-unchanged-averages -->

### Meridian panel

<!-- table panel-unchanged-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 37.33% |  | 41.79% |  | 39.44% |  |
| Shipped analyzer | mean over changes | 69.24% | 15 of 24 | 61.11% | 24 of 24 | 73.17% | 15 of 24 |
| Shipped analyzer | mean over repositories | 69.24% | 15 of 24 | 61.11% | 24 of 24 | 73.17% | 15 of 24 |
| Milestone 94 | all tests together | 53.47% |  | 80.60% |  | 64.29% |  |
| Milestone 94 | mean over changes | 75.71% | 19 of 24 | 77.78% | 24 of 24 | 78.82% | 19 of 24 |
| Milestone 94 | mean over repositories | 75.71% | 19 of 24 | 77.78% | 24 of 24 | 78.82% | 19 of 24 |
| Milestones 95 to 97 | all tests together | 60.19% |  | 97.01% |  | 74.29% |  |
| Milestones 95 to 97 | mean over changes | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestones 95 to 97 | mean over repositories | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 98 | all tests together | 60.19% |  | 97.01% |  | 74.29% |  |
| Milestone 98 | mean over changes | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 98 | mean over repositories | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 99 | all tests together | 60.19% |  | 97.01% |  | 74.29% |  |
| Milestone 99 | mean over changes | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 99 | mean over repositories | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |

<!-- end panel-unchanged-averages -->

### Full history

<!-- table history-unchanged-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 54.79% |  | 78.99% |  | 64.70% |  |
| Shipped analyzer | mean over changes | 64.80% | 292 of 560 | 80.59% | 291 of 560 | 80.19% | 246 of 560 |
| Shipped analyzer | mean over repositories | 64.03% | 154 of 197 | 72.17% | 196 of 197 | 69.38% | 153 of 197 |
| Milestone 94 | all tests together | 65.27% |  | 94.70% |  | 77.28% |  |
| Milestone 94 | mean over changes | 73.96% | 305 of 560 | 91.29% | 291 of 560 | 85.52% | 273 of 560 |
| Milestone 94 | mean over repositories | 74.80% | 178 of 197 | 87.06% | 196 of 197 | 78.94% | 178 of 197 |
| Milestones 95 to 97 | all tests together | 66.23% |  | 96.27% |  | 78.47% |  |
| Milestones 95 to 97 | mean over changes | 75.08% | 311 of 560 | 94.34% | 291 of 560 | 86.90% | 279 of 560 |
| Milestones 95 to 97 | mean over repositories | 76.68% | 184 of 197 | 91.60% | 196 of 197 | 81.23% | 184 of 197 |
| Milestone 98 | all tests together | 66.23% |  | 96.27% |  | 78.47% |  |
| Milestone 98 | mean over changes | 75.08% | 311 of 560 | 94.34% | 291 of 560 | 86.90% | 279 of 560 |
| Milestone 98 | mean over repositories | 76.68% | 184 of 197 | 91.60% | 196 of 197 | 81.23% | 184 of 197 |
| Milestone 99 | all tests together | 66.23% |  | 96.27% |  | 78.47% |  |
| Milestone 99 | mean over changes | 75.08% | 311 of 560 | 94.34% | 291 of 560 | 86.90% | 279 of 560 |
| Milestone 99 | mean over repositories | 76.68% | 184 of 197 | 91.60% | 196 of 197 | 81.23% | 184 of 197 |

<!-- end history-unchanged-averages -->

## Effort

Counts of the saved run. An attempt asks both proof methods again from the source. `checks`, `confirmed` and `refused`
belong to the rule. The two diagnostic counts belong to the diagnosis.

<!-- table effort -->

| Counted | Number |
| --- | ---: |
| attempts | 10 |
| changes | 176 |
| checks | 10 |
| confirmed | 0 |
| crashes | 0 |
| diagnostic_checks | 10 |
| diagnostic_confirmed | 10 |
| eligible | 0 |
| limits | 0 |
| refused | 10 |
| tests | 1,486 |
| withdrawn | 0 |

<!-- end effort -->

## Cost

Measured once on an Apple M5 Pro with CPython 3.12.0 while nothing else ran. These values change from run to
run, so no report or receipt contains them.

| Step | Work | Time |
| --- | --- | ---: |
| Whole evaluation, 6 workers | 584 changes, 176 of them with a protected test | 60 s |
| Whole evaluation, 1 worker | the same, while three other runs were active | 72 s |
| All decisions in one process, sources loaded | 1,486 tests | 29 s |
| Settings, protections and stops of one change | `meridian_046`, median of 30 | 58 ms |
| Sealed proof method, asked again | one test, median of 30 | 929 ms |
| Method of milestone 98 | one test, median of 30 | 959 ms |
| Independent checker, final rule | one test, median of 30 | 43 ms |
| Independent checker, diagnosis | one test, median of 30 | 109 ms |

* The decisions of this study add 29 s to the loading of the older studies, and 19 s of that are the 20 proof searches.
* The peak was 722 MiB in the main process and 577 MiB in a worker. Loading the older reports needs 696 MiB, and the
  decisions add 8 MiB.
* No cache is read from disk or written. Tests of one change share the parsed settings and stops in memory. The key is
  the change itself, so nothing can become stale.
* The final rule stops before the avoidance checkers run. That is why its check is faster than the diagnosis.

## Checks

* `make verify-protection-resolution` gives the same report with hash seeds 11 and 73, in both file orders, with one
  worker each. Single runs with three and six workers agree. The digest starts with `3ea1b588`.
* The [adversarial file](../../tests/test_protection_counterexamples.py) has 342 authored programs. 37 are safe and
  settled, 267 have an open doubt and 38 can reach the change. The two sides withdraw 36 together, all of them safe.
* The checker refuses all 224 forged inputs: wrong digests, swapped revisions, records of other tests or projects,
  shortened file lists, removed protections, invented reasons and added verdicts.
* On its own the producer is wrong about 11 programs. The checker keeps all 11. It also declines one safe program.
* An exception in the producer, in a proof search or in a checker keeps the test and is counted. The run had none.
* The integrated parent includes the crash handling fix from [PR #187](https://github.com/danielpan01/CodeImpact/pull/187).
  The [first receipt](first-receipt.json) preserves the original run. The [PR #187 integration receipt](pre-31216-receipt.json)
  updates only the evaluator source digest. An invalid checker response or a failed diagnostic check now keeps
  the test. The recount rejects any withdrawal paired with an internal stop.
* The [Python compatibility receipt](receipt.json) changes only `program.method`
  for the inherited mutation descriptors in the metaclass checker.

These programs were written in the same session as the rule and shaped it. They are no independent sample of real
projects, and no interpreter confirmed their expected answers.

The recount uses neither the evaluator nor its scorer. It rebuilds the older orders, the protections and their
categories from authenticated parents, derives the new order from the decisions, and counts again. It compares the
sealed avoidance proofs with their saved records. It does not ask a proof method or the checker again. That is the
part of the verification run. A stale table or inventory fails.

## Limits

* Many projects have more than one test module. Until a proof covers what the other modules do, this rule can lift
  hardly any protection.
* The rules answer one kind of doubt. A test that an older study kept for any other reason stays, also when a proof
  exists.
* The history had guided every earlier milestone, and the panel guided the last ones. Only projects that nobody has
  opened can show transfer.
* Both label drafts and all code come from the same kind of author and can share an error.
* The two proof methods share their contract and parts of their code. Their agreement is weaker than two independent
  proofs. The [known limits](../operation-reach-v1/LIMITS.md) apply here too.
* The programs showed three more forms that both proof methods miss: a module-level `setup()` that older versions of
  pytest call, a coverage plugin named in a file, and a package setting that moves the import root. The rule of this
  study refuses these forms. None of the 23 withdrawals of milestones 96 to 98 has one of them.
* Seven of those 23 withdrawals are in changes with a second test module (`prism_166` and `prism_257`). They lean on the
  assumption that this study does not accept. All seven are labeled unaffected, and their sealed results stay.
* The proofs follow pytest without options, plugins of the project or a changed import mode. A project that starts its
  tests in another way is outside of the claim.

## Reproduce

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_protection_resolution
.venv/bin/python -m scripts.recount_protection_resolution
```

The first command compares the run with the receipt and writes `reports/protection-resolution.json`. The second one
checks the report, the receipt, the tables and the inventory. `--write` fills the tables and the inventory from a
report that passed every check.

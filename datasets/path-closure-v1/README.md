# Path closure v1 · milestone 96

**Offline development replay.** A selected test leaves the review queue only when three things hold. A
bounded trace shows that it finishes without a changed operation in both revisions. A second
implementation confirms this from the raw source. The captured runner settings are supported and
equal. Every other test stays, in its place and with its category. Only the arms that use the reach
proofs of milestone 95 show new evidence, and only `ranking` moves tests.

<!-- table headline -->

Withdrawn tests: 20 in 5 changes of 5 projects. Draft labels: 0 affected, 20 unaffected, 0 uncertain, 0 unclassified.
Meridian panel: 4. Authored examples: 0.

<!-- end headline -->

**On 24 new projects the cuts removed three unaffected tests of one project and no affected one**, out
of 71 extras. See [Vantage v1](../vantage-v1/README.md).

[Contract](../operation-reach-v1/CONTRACT.md) · [Routes behind the panel extras](ROUTES.md) ·
[Runner settings](SETTINGS.md) · [Policies and metrics](POLICIES.md) ·
[Sensitivity](SENSITIVITY.md) · [Budgets](BUDGETS.md) ·
[Remaining extras](REMAINING.md) · [Corrupted records](CORRUPTION.md) ·
[Tests](../../tests/test_evaluate_path_closure.py)

## Measurement

The baseline is the pinned [Fixture runner v1](../fixture-runner-v1/README.md) order. The second base
is the [Operation reach v1](../operation-reach-v1/README.md) order, which only adds tests. The panel of
24 projects is part of the 560 changes. Its projects were known when this method was written, so
nothing here shows transfer.

The labels are agent-drafted source judgments. Human review is pending. A withdrawn test may still
fail for a reason that no source shows, so the full test suite stays the gate. The duplicate layout
`horizon_082` stays outside every arm. U and X are uncertain and unclassified picks.

### Meridian panel, unchanged tests, no budget

<!-- table arms-panel-unchanged -->

| Arm | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 103 | 54 | 47 | 13 | 112 | 2 | 0 | 53.47% | 80.60% | 64.29% |
| `additions` | 114 | 65 | 47 | 2 | 112 | 2 | 0 | 58.04% | 97.01% | 72.63% |
| `cuts` | 99 | 54 | 43 | 13 | 116 | 2 | 0 | 55.67% | 80.60% | 65.85% |
| `combined` | 110 | 65 | 43 | 2 | 116 | 2 | 0 | 60.19% | 97.01% | 74.29% |
| `closed-cuts` | 103 | 54 | 47 | 13 | 112 | 2 | 0 | 53.47% | 80.60% | 64.29% |
| `ranking` | 103 | 54 | 47 | 13 | 112 | 2 | 0 | 53.47% | 80.60% | 64.29% |

<!-- end arms-panel-unchanged -->

### Meridian panel, whole head, no budget

<!-- table arms-panel-whole-head -->

| Arm | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 120 | 71 | 47 | 13 | 112 | 2 | 0 | 60.17% | 84.52% | 70.30% |
| `additions` | 131 | 82 | 47 | 2 | 112 | 2 | 0 | 63.57% | 97.62% | 77.00% |
| `cuts` | 116 | 71 | 43 | 13 | 116 | 2 | 0 | 62.28% | 84.52% | 71.72% |
| `combined` | 127 | 82 | 43 | 2 | 116 | 2 | 0 | 65.60% | 97.62% | 78.47% |
| `closed-cuts` | 120 | 71 | 47 | 13 | 112 | 2 | 0 | 60.17% | 84.52% | 70.30% |
| `ranking` | 120 | 71 | 47 | 13 | 112 | 2 | 0 | 60.17% | 84.52% | 70.30% |

<!-- end arms-panel-whole-head -->

### All 560 changes, unchanged tests, no budget

<!-- table arms-history-unchanged -->

| Arm | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 2,630 | 1,447 | 770 | 81 | 1,351 | 413 | 0 | 65.27% | 94.70% | 77.28% |
| `additions` | 2,658 | 1,471 | 770 | 57 | 1,351 | 417 | 0 | 65.64% | 96.27% | 78.06% |
| `cuts` | 2,610 | 1,447 | 750 | 81 | 1,371 | 413 | 0 | 65.86% | 94.70% | 77.69% |
| `combined` | 2,638 | 1,471 | 750 | 57 | 1,371 | 417 | 0 | 66.23% | 96.27% | 78.47% |
| `closed-cuts` | 2,630 | 1,447 | 770 | 81 | 1,351 | 413 | 0 | 65.27% | 94.70% | 77.28% |
| `ranking` | 2,630 | 1,447 | 770 | 81 | 1,351 | 413 | 0 | 65.27% | 94.70% | 77.28% |

<!-- end arms-history-unchanged -->

### All 560 changes, whole head, no budget

<!-- table arms-history-whole-head -->

| Arm | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `parent` | 2,875 | 1,691 | 770 | 84 | 1,351 | 414 | 0 | 68.71% | 95.27% | 79.84% |
| `additions` | 2,903 | 1,715 | 770 | 60 | 1,351 | 418 | 0 | 69.01% | 96.62% | 80.52% |
| `cuts` | 2,855 | 1,691 | 750 | 84 | 1,371 | 414 | 0 | 69.27% | 95.27% | 80.22% |
| `combined` | 2,883 | 1,715 | 750 | 60 | 1,371 | 418 | 0 | 69.57% | 96.62% | 80.90% |
| `closed-cuts` | 2,875 | 1,691 | 770 | 84 | 1,351 | 414 | 0 | 68.71% | 95.27% | 79.84% |
| `ranking` | 2,875 | 1,691 | 770 | 84 | 1,351 | 414 | 0 | 68.71% | 95.27% | 79.84% |

<!-- end arms-history-whole-head -->

## Arms

One run builds every arm for every change. No arm is chosen per change, project or budget.

| Arm | Members | Order |
| --- | --- | --- |
| `parent` | milestone 94 selection | unchanged |
| `additions` | parent and the tests that milestone 95 adds | parent, then additions by stable ID |
| `cuts` | parent without withdrawn tests | parent |
| `combined` | both changes | surviving parent, then additions by stable ID |
| `closed-cuts` | as `cuts`, from proofs that lean on nothing outside the snapshot | parent |
| `ranking` | parent | edits, confirmed reach, conditional reach, resolved, conservative |
| `uncaptured-cuts` | diagnostic: as `cuts`, also where no settings were captured | parent |
| `protected-cuts` | diagnostic: as `cuts`, also for tests that an earlier study decided to keep | parent |

The two diagnostic arms show what a single condition holds back. They are never applied. Five of these
arms, `parent`, `additions`, `cuts`, `combined` and `ranking`, are also in the
[policy study](POLICIES.md#arms), which has no `closed-cuts` and no diagnostic arm but adds
`combined-ranking` and `unconditional`, the closed cuts together with the confirmed additions.

### Diagnostic arms, Meridian panel, unchanged tests

<!-- table diagnostic-panel-unchanged -->

| Arm | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cuts` | 99 | 54 | 43 | 13 | 116 | 2 | 0 | 55.67% | 80.60% | 65.85% |
| `uncaptured-cuts` | 99 | 54 | 43 | 13 | 116 | 2 | 0 | 55.67% | 80.60% | 65.85% |
| `protected-cuts` | 86 | 54 | 30 | 13 | 129 | 2 | 0 | 64.29% | 80.60% | 71.52% |

<!-- end diagnostic-panel-unchanged -->

### Diagnostic arms, all 560 changes, unchanged tests

<!-- table diagnostic-history-unchanged -->

| Arm | Selected | TP | FP | FN | TN | U | X | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cuts` | 2,610 | 1,447 | 750 | 81 | 1,371 | 413 | 0 | 65.86% | 94.70% | 77.69% |
| `uncaptured-cuts` | 2,476 | 1,447 | 718 | 81 | 1,403 | 311 | 0 | 66.84% | 94.70% | 78.36% |
| `protected-cuts` | 2,581 | 1,447 | 721 | 81 | 1,400 | 413 | 0 | 66.74% | 94.70% | 78.30% |

<!-- end diagnostic-history-unchanged -->

## Where a gain comes from

Each cell is the change of affected, unaffected and uncertain picks against the parent, in this
order. Finding tests is `additions`, dropping extras is `cuts` and reordering is `ranking`. The first
two and their joint effect add up to `combined`. A joint effect exists only at a budget, where an
added test can take a slot that a withdrawal freed. Reordering never withdraws an extra. It can only
move one behind the budget. Precision can also rise in `additions`, where no extra leaves the queue. An
added affected test only lowers the share of the extras. Their number falls in `cuts` alone.

### Meridian panel, unchanged tests

<!-- table gains-panel-unchanged -->

| Budget | Finding tests | Dropping extras | Joint | Combined | Reordering |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | +4 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | +4 / 0 / 0 | +1 / -1 / 0 |
| 3 | +10 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | +10 / 0 / 0 | +1 / -1 / 0 |
| 5 | +11 / 0 / 0 | 0 / -2 / 0 | 0 / 0 / 0 | +11 / -2 / 0 | +2 / -2 / 0 |
| 10 | +11 / 0 / 0 | 0 / -4 / 0 | 0 / 0 / 0 | +11 / -4 / 0 | +2 / -2 / 0 |
| all | +11 / 0 / 0 | 0 / -4 / 0 | 0 / 0 / 0 | +11 / -4 / 0 | 0 / 0 / 0 |

<!-- end gains-panel-unchanged -->

### All 560 changes, unchanged tests

<!-- table gains-history-unchanged -->

| Budget | Finding tests | Dropping extras | Joint | Combined | Reordering |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | +6 / 0 / +4 | +1 / -1 / 0 | 0 / 0 / 0 | +7 / -1 / +4 | +13 / -8 / -5 |
| 3 | +16 / 0 / +4 | +2 / -2 / 0 | 0 / 0 / 0 | +18 / -2 / +4 | +27 / -23 / -4 |
| 5 | +20 / 0 / +4 | +3 / -6 / 0 | 0 / 0 / 0 | +23 / -6 / +4 | +39 / -35 / -4 |
| 10 | +24 / 0 / +4 | +3 / -14 / 0 | 0 / 0 / 0 | +27 / -14 / +4 | +42 / -42 / 0 |
| all | +24 / 0 / +4 | 0 / -20 / 0 | 0 / 0 / 0 | +24 / -20 / +4 | 0 / 0 / 0 |

<!-- end gains-history-unchanged -->

## Outcomes

Every selected test ends in exactly one outcome, edited tests included.

| Outcome | Meaning |
| --- | --- |
| edited | the test itself was edited, so nothing was asked |
| reached | milestone 95 has an accepted reach proof |
| avoided | the avoidance proof holds and nothing keeps the test, so it is withdrawn |
| protected | the proof holds, and an earlier study decided to keep the test |
| settings | the proof holds, and the runner settings are missing, unsupported or changed |
| rejected | the producer has a proof and the checker does not confirm it |
| unavailable | a snapshot does not parse or lacks the test file |
| exhausted | a limit ended the first open obligation |
| unproved | the first open obligation has no proof |

### Meridian panel

<!-- table outcomes-panel -->

| Outcome | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| avoided | 4 | 0 | 4 | 0 | 0 |
| edited | 17 | 17 | 0 | 0 | 0 |
| exhausted | 5 | 0 | 5 | 0 | 0 |
| protected | 13 | 0 | 13 | 0 | 0 |
| reached | 24 | 24 | 0 | 0 | 0 |
| rejected | 6 | 0 | 6 | 0 | 0 |
| settings | 0 | 0 | 0 | 0 | 0 |
| unavailable | 0 | 0 | 0 | 0 | 0 |
| unproved | 51 | 30 | 19 | 2 | 0 |
| All | 120 | 71 | 47 | 2 | 0 |

<!-- end outcomes-panel -->

### All 560 changes

<!-- table outcomes-history -->

| Outcome | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| avoided | 20 | 0 | 20 | 0 | 0 |
| edited | 245 | 244 | 0 | 1 | 0 |
| exhausted | 61 | 11 | 48 | 2 | 0 |
| protected | 58 | 0 | 53 | 5 | 0 |
| reached | 964 | 904 | 5 | 55 | 0 |
| rejected | 29 | 0 | 29 | 0 | 0 |
| settings | 134 | 0 | 32 | 102 | 0 |
| unavailable | 3 | 0 | 0 | 3 | 0 |
| unproved | 1,361 | 532 | 583 | 246 | 0 |
| All | 2,875 | 1,691 | 770 | 414 | 0 |

<!-- end outcomes-history -->

## How often each route was used

A complete avoidance proof shows one of three routes past the change. `early-exit` means that the test
enters an edited function and leaves it before the edit. `uncalled` means that a file with an edit is
loaded and its edited functions are never entered. `unloaded` means that no file with an edit is loaded
outside the tests. The route comes from the record, also when the checker refuses it.

The table covers the selected tests of all 560 changes. *Proposed* counts the producer's complete
proofs. Each one is accepted, refused or cancelled. A proof is *cancelled* when the producer also has a
reach proof of the same test, or when the reach search crashed. Then the answer of the checker does not
count. An accepted proof is *kept* from acting by an earlier decision or by the runner settings, or the
test is *withdrawn*. The last two columns count real projects and authored examples with an accepted
proof.

<!-- table rules -->

| Route | Proposed | Accepted | Refused | Cancelled | Kept | Withdrawn | Projects | Authored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `early-exit` | 86 | 79 | 7 | 0 | 70 | 9 | 7 | 57 |
| `uncalled` | 155 | 133 | 22 | 0 | 122 | 11 | 13 | 49 |
| `unloaded` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

<!-- end rules -->

A question without a complete proof has no route. It is counted under [Outcomes](#outcomes), and
[REMAINING.md](REMAINING.md#first-open-obligation) counts its first open obligation. The reasons of the
refused proofs stand under [Answers of the checker](#answers-of-the-checker).

For each route, [test_evaluate_path_closure.py](../../tests/test_evaluate_path_closure.py) has one
authored program that misses the edit and two near misses of the same change that arrive at it. The
producer and the checker agree on the first one. The producer finds no proof for the other two.
[test_operation_bypass.py](../../tests/test_operation_bypass.py) has more programs that stop before an
edit, each beside variants that touch it.

## Withdrawn tests

<!-- table routes -->

| Tier | early-exit | uncalled | unloaded |
| --- | ---: | ---: | ---: |
| closed | 0 | 0 | 0 |
| dependency | 3 | 2 | 0 |
| isolated | 6 | 9 | 0 |

<!-- end routes -->

The tier `closed` leans on documented standard library rules only. `dependency` means that outside
packages are imported and none of their operations runs. `isolated` means that some do. The table
counts the withdrawn tests by the kinds of assumption that their records list. One test can appear in
several rows.

<!-- table leans -->

| Assumption | Withdrawn tests |
| --- | ---: |
| assertion | 6 |
| dependency | 6 |
| external | 15 |
| isolation | 15 |
| opaque | 1 |

<!-- end leans -->

The rank is the position among unchanged tests and in the whole head before the withdrawal.

### Meridian panel

<!-- table withdrawn-panel -->

| Case | Stable test ID | Draft label | Tier | Route | Rank |
| --- | --- | --- | --- | --- | --- |
| `meridian_159` | `tests/test_smoke.py::test_generate_api_rejects_unknown_encoding` | unaffected | dependency | early-exit | 3 / 3 |
| `meridian_159` | `tests/test_smoke.py::test_generate_api_rejects_url_and_path_together` | unaffected | dependency | early-exit | 4 / 4 |
| `meridian_159` | `tests/test_smoke.py::test_generate_api_requires_url_or_path` | unaffected | dependency | early-exit | 5 / 5 |
| `meridian_159` | `tests/test_smoke.py::test_import_generate_submodule` | unaffected | dependency | uncalled | 7 / 7 |

<!-- end withdrawn-panel -->

### Earlier history

<!-- table withdrawn-earlier -->

| Case | Stable test ID | Draft label | Tier | Route | Rank |
| --- | --- | --- | --- | --- | --- |
| `prism_071` | `test/test_pytest.py::TestBasicSearching.test_raise_error_on_short_search` | unaffected | dependency | uncalled | 7 / 8 |
| `prism_166` | `tests/test_main.py::TestRpn.test_repr` | unaffected | isolated | uncalled | 1 / 1 |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_const_pi` | unaffected | isolated | early-exit | 3 / 3 |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_func1` | unaffected | isolated | early-exit | 4 / 4 |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_simple1` | unaffected | isolated | early-exit | 7 / 7 |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_simple2` | unaffected | isolated | early-exit | 8 / 8 |
| `prism_166` | `tests/test_main.py::TestRpn.test_rpn_solve_str` | unaffected | isolated | early-exit | 9 / 9 |
| `prism_257` | `tests/test_binfootprint.py::test_version_tag` | unaffected | isolated | early-exit | 11 / 11 |
| `sem_cron` | `test_main.py::test_environment_variable_skipped` | unaffected | isolated | uncalled | 4 / 4 |
| `sem_cron` | `test_main.py::test_invalid_special_keyword_line_insufficient_fields` | unaffected | isolated | uncalled | 5 / 5 |
| `sem_cron` | `test_main.py::test_invalid_special_keyword_line_missing_command` | unaffected | isolated | uncalled | 7 / 7 |
| `sem_cron` | `test_main.py::test_invalid_system_crontab_line_insufficient_fields` | unaffected | isolated | uncalled | 8 / 8 |
| `sem_cron` | `test_main.py::test_invalid_system_crontab_line_missing_command` | unaffected | isolated | uncalled | 10 / 10 |
| `sem_cron` | `test_main.py::test_invalid_user_crontab_line_insufficient_fields` | unaffected | isolated | uncalled | 11 / 11 |
| `sem_cron` | `test_main.py::test_invalid_user_crontab_line_invalid_minute` | unaffected | isolated | uncalled | 12 / 12 |
| `sem_cron` | `test_main.py::test_invalid_user_crontab_line_missing_command` | unaffected | isolated | uncalled | 13 / 13 |

<!-- end withdrawn-earlier -->

## Complete proofs on tests with another draft label

This is the most important list of the study. Each row is a test that the draft label calls affected,
uncertain or unclassified and that the producer cleared all the same. The outcome says what happened
to it. Either the proof or the label is wrong, or the test depends on the change without running it.
No label was changed.

### Real projects

<!-- table disputed -->

None.

<!-- end disputed -->

### Authored examples

These come in families that repeat the same few tests, so the table only counts them. The local report
has each one, as a test in `rows` with an entry in `records`.

<!-- table disputed-authored -->

| Outcome | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| settings | 102 | 0 | 0 | 102 | 0 |
| protected | 5 | 0 | 0 | 5 | 0 |

<!-- end disputed-authored -->

## Extras that an earlier decision keeps

One line for each reason of an earlier study to keep unchanged tests. `Proved` counts the extras with
a confirmed avoidance proof that nothing but an earlier decision keeps in the queue. Some tests have
two reasons and appear in two lines. The cuts respect every line.

<!-- table protections -->

| Study | Kind | Reason | Changes | Extras | Proved | Uncertain | Affected |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| lifecycle | dependencies | Target limit reached. | 44 | 143 | 1 | 30 | 197 |
| lifecycle | dependencies | Unmatched executable change | 35 | 105 | 4 | 16 | 93 |
| lifecycle | dependencies | Unverified test runner configuration | 47 | 101 | 24 | 23 | 235 |
| lifecycle | dependencies | Change or path limit reached. | 3 | 81 | 0 | 3 | 181 |
| atlas | isolation | Independent source change | 20 | 66 | 0 | 12 | 17 |
| safe-runner | configuration | base: Unverified pyproject settings; head: Unverified pyproject settings | 21 | 47 | 10 | 3 | 89 |
| lifecycle | fields | Unverified eager annotation. Keep original fallback. | 1 | 42 | 0 | 0 | 0 |
| safe-runner | dependencies | pair — Unmatched executable change | 4 | 27 | 14 | 3 | 8 |
| lifecycle | dependencies | Changed signature or unmatched operation | 5 | 15 | 0 | 6 | 8 |
| lifecycle | dependencies | Source limit | 8 | 15 | 0 | 1 | 32 |
| lifecycle | dependencies | Dynamic binding or patch | 3 | 7 | 0 | 1 | 6 |
| atlas | isolation | Competing provider or edited namespace | 1 | 6 | 0 | 0 | 0 |
| atlas | isolation | External test dependency | 1 | 6 | 0 | 0 | 1 |
| lifecycle | membership | Monkeypatch fixture and command delivery remain unresolved | 1 | 6 | 0 | 6 | 0 |
| safe-runner | configuration | base: Unsupported DJANGO_SETTINGS_MODULE at line 2; head: Unsupported DJANGO_SETTINGS_MODULE at line 2 | 1 | 6 | 0 | 0 | 1 |
| safe-runner | configuration | base: Unsupported section [pytest] in setup.cfg; head: Unsupported section [pytest] in setup.cfg | 1 | 6 | 0 | 0 | 5 |
| safe-runner | configuration | base: Unsupported text or size in pyproject.toml; head: Unsupported text or size in pyproject.toml | 2 | 5 | 0 | 0 | 31 |
| safe-runner | configuration | base: Unverified runner binding at parcyl.py:544; head: Unverified runner binding at parcyl.py:543 | 1 | 4 | 0 | 0 | 0 |
| safe-runner | configuration | base: Unsupported addopts at line 2; head: Unsupported addopts at line 2 | 3 | 3 | 0 | 6 | 4 |
| safe-runner | configuration | base: Unverified runner binding at setup.py:65; head: Unverified runner binding at setup.py:65 | 1 | 2 | 0 | 1 | 13 |
| lifecycle | membership | Independent or one-sided dependency | 1 | 1 | 0 | 0 | 3 |
| lifecycle | membership | Serialization through an external stream is outside scalar projections | 1 | 1 | 0 | 0 | 0 |
| lifecycle | membership | tmp_path fixture and file mode need an external filesystem contract | 1 | 1 | 0 | 0 | 0 |
| lifecycle | sentinel | Dynamic field or independent call | 1 | 1 | 0 | 0 | 0 |
| safe-runner | configuration | base: Unverified runner binding at setup.py:8; head: Unverified runner binding at setup.py:8 | 1 | 1 | 0 | 6 | 0 |
| atlas | generator | Missing or competing binding | 1 | 0 | 0 | 0 | 1 |
| atlas | generator | Unavailable import or shadowed identity | 1 | 0 | 0 | 0 | 18 |
| atlas | isolation | Unverified enclosure | 2 | 0 | 0 | 2 | 0 |
| lifecycle | dependencies | Active class statement | 1 | 0 | 0 | 0 | 8 |
| lifecycle | driver | Missing tox section | 1 | 0 | 0 | 0 | 3 |
| lifecycle | fields | Annotated bytes field can reach the edit | 1 | 0 | 0 | 0 | 1 |
| lifecycle | fields | Independent or one-sided dependency | 1 | 0 | 0 | 0 | 2 |
| lifecycle | membership | Nonliteral parameter or comparison object | 1 | 0 | 0 | 0 | 1 |
| lifecycle | membership | Unsupported test operation | 1 | 0 | 0 | 0 | 1 |
| lifecycle | membership | Unverified syntax or binding | 1 | 0 | 0 | 0 | 1 |
| lifecycle | membership | Wrapper membership may compare each yielded child | 1 | 0 | 0 | 0 | 1 |
| lifecycle | sentinel | Indirect singleton delivery is unresolved | 1 | 0 | 0 | 0 | 1 |
| safe-runner | configuration | base: Unsupported addopts at line 41; head: Unsupported addopts at line 41 | 1 | 0 | 0 | 0 | 1 |
| safe-runner | configuration | base: Unsupported or repeated option at line 9; head: Unsupported or repeated option at line 9 | 1 | 0 | 0 | 0 | 2 |
| safe-runner | configuration | base: Unsupported python_files at line 17; head: Unsupported python_files at line 17 | 1 | 0 | 0 | 0 | 1 |
| safe-runner | configuration | base: Unsupported section [options.entry_points] in setup.cfg; head: Unsupported section [options.entry_points] in setup.cfg | 1 | 0 | 0 | 0 | 14 |
| safe-runner | configuration | base: Unsupported testpaths at line 14; head: Unsupported testpaths at line 14 | 1 | 0 | 0 | 0 | 1 |
| safe-runner | configuration | base: Unsupported testpaths at line 2; head: Unsupported testpaths at line 2 | 2 | 0 | 0 | 4 | 9 |
| safe-runner | configuration | base: Unverified runner extension at tests/conftest.py; head: Unverified runner extension at tests/conftest.py | 1 | 0 | 0 | 0 | 6 |
| safe-runner | dependencies | pair — Changed signature or unmatched operation | 1 | 0 | 0 | 0 | 4 |
| safe-runner | dependencies | pair — Unknown evaluation order or deferred expression | 1 | 0 | 0 | 0 | 22 |
| safe-runner | dependencies | pair — Unmatched expression | 1 | 0 | 0 | 0 | 17 |

<!-- end protections -->

## How a proof becomes a withdrawal

1. The evaluator reads both bases through their pinned receipts. Milestone 95 has to extend the exact
   order of milestone 94.
2. It collects every retain decision, veto and prior exclusion from all six earlier studies. A test
   with one of them is protected. The oldest of the six, the lifecycle study, saved its decisions
   under a name of its own, and the milestone 91 report holds them for 106 changes only. The other 454
   come from the [sealed results](../lifecycle-flow-v1/README.md) of that study. Drafts of this study
   missed all of them and withdrew 25 tests. The complete rule protects 944 more selected tests, and
   five of the 25 stay: three in `meridian_246`, one in `prism_299` and one in `life_cascade`.
3. It authenticates both snapshots and the captured runner files. A Python file in the root folder,
   such as `setup.py`, comes from the snapshot of the same revision.
4. A worker process gets two snapshots and a list of test names. It gets no case name, project, label,
   earlier decision or evidence category.
5. The [producer](../../scripts/operation_bypass.py) follows every parameter row and every open
   condition of a test. A complete proof becomes a plain JSON record. The
   [checker](../../scripts/avoid_check.py) reads the raw snapshots and that record. It shares the
   constants of the contract with the producer and no other code.
6. The [arm builder](../../scripts/operation_arms.py) turns the answers into outcomes and orders. A
   rejected proof changes nothing. The test keeps its category and its rank.
7. A reach proof cancels an avoidance proof of the same test, even when a checker refused the reach
   proof. One of the two is wrong, so neither is used. The test also stays when the reach search of
   milestone 95 stopped with an internal error.
   An internal error of the avoidance search does not show here when the test has an accepted reach
   claim, and the claim stays. The arms for new projects drop the claim in that case.
8. The labels join after every order is finished. The run stops when the parent arm differs from the
   totals that milestone 94 published.

### Answers of the checker

`disagrees` means that the checker followed the test to another result, or that the test needs an
assumption that the record does not list. `undecided` means that the checker met something it does not
model. Both restore the test.

<!-- table answers -->

| Answer of the checker | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| undecided | 29 | 0 | 29 | 0 | 0 |

<!-- end answers -->

The most frequent refusals follow. An ellipsis stands for the names, places and numbers of a project.
The last row sums the rarer ones.

<!-- table refusals -->

| Refusal | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| undecided: … may change …, which is not captured | 6 | 0 | 6 | 0 | 0 |
| undecided: … can leave another state of … | 4 | 0 | 4 | 0 | 0 |
| undecided: … may change any state: …, which uses modules | 4 | 0 | 4 | 0 | 0 |
| undecided: … may change any state: …, which uses … | 3 | 0 | 3 | 0 | 0 |
| undecided: mock that outside code may have changed | 2 | 0 | 2 | 0 | 0 |
| undecided: call of an undecided value that may be captured code | 1 | 0 | 1 | 0 | 0 |
| undecided: coroutine test that nothing drives | 1 | 0 | 1 | 0 | 0 |
| undecided: depth limit | 1 | 0 | 1 | 0 | 0 |
| undecided: pattern with nested repetition | 1 | 0 | 1 | 0 | 0 |
| undecided: script limit | 1 | 0 | 1 | 0 | 0 |
| undecided: takewhile | 1 | 0 | 1 | 0 | 0 |
| undecided: uncaught exception … 'list' object has no attribute 'get' | 1 | 0 | 1 | 0 | 0 |
| undecided: uncaught exception … missing an argument | 1 | 0 | 1 | 0 | 0 |
| undecided: undecided side effect | 1 | 0 | 1 | 0 | 0 |
| undecided: … can leave another state of loop | 1 | 0 | 1 | 0 | 0 |

<!-- end refusals -->

## Release conditions

[POLICIES.md](POLICIES.md#release-conditions) defines the inherited conditions. Two more belong to
withdrawals. `obligations` fails when a withdrawn test lacks supported settings. `checked` fails when
a withdrawn test lacks an accepted record. The number in brackets counts the counterexamples, and for
`benefit` and `breadth` the projects that gain.

<!-- table gate -->

| Condition | `additions` | `cuts` | `combined` | `closed-cuts` | `ranking` | `uncaptured-cuts` | `protected-cuts` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| losses | pass | pass | pass | pass | pass | fail (102) | pass |
| budgets | pass | pass | pass | pass | fail (2) | pass | pass |
| evidence | pass | pass | pass | pass | pass | pass | pass |
| vetoes | pass | pass | pass | pass | pass | pass | pass |
| protected | pass | pass | pass | pass | pass | pass | fail (29) |
| obligations | pass | pass | pass | pass | pass | fail (134) | pass |
| checked | pass | pass | pass | pass | pass | pass | pass |
| consistent | pass | pass | pass | pass | pass | pass | pass |
| benefit | pass (12) | pass (5) | pass (17) | fail | fail | pass (5) | pass (11) |
| breadth | pass (12) | pass (5) | pass (17) | fail | fail | pass (5) | pass (11) |
| assumptions | fail | fail | fail | fail | fail | fail | fail |
| strict gain | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| replication | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| determinism | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| resources | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| audits | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |

<!-- end gate -->

A lost uncertain pick fails `losses` like a lost affected one. `assumptions` fails for every arm,
because the parent already holds evidence that needs a scenario. A failed or unavailable condition
blocks promotion, so nothing here changes the shipped selection.

### Budgets with fewer affected tests

The condition `budgets` compares each change with every earlier order, not only with the parent. A
better total does not outweigh a single loss. Each row is one loss. The two diagnostic arms are left
out.

<!-- table regressions -->

| Arm | Change | Pool | Budget | Earlier order | Affected there | Affected here |
| --- | --- | --- | --- | --- | ---: | ---: |
| `ranking` | `maps_quota` | whole_head | 10 | `parent` | 9 | 8 |
| `ranking` | `maps_quota` | unchanged | 10 | `parent` | 9 | 8 |

<!-- end regressions -->

## Reproduce and inspect

```sh
make test-path-closure
make evaluate-path-closure
make verify-path-closure
```

The evaluation compares its result with the [receipt](receipt.json) before it writes
`reports/path-closure.json` and the shared facts in `reports/operation_facts.json`. The
[recount](../../scripts/recount_path_closure.py) shares no decision, order or count with the evaluator,
the scorers or the arm builder. Both use the same reader for hashed files and the same rule for the
names of test files. The recount rebuilds the lineage, the protection, the only possible outcome of
every selected test, all arms, all totals, every moved ID and every condition. It takes three inputs
from the saved report without a check of its own: the verdict on the runner settings of each change,
the remark that a project may provide an assumed dependency itself, and the names of the older orders.
The [settings reader](SETTINGS.md) has its own tests. The recount fails when the receipt or a table in
these documents says something else. Verification uses hash seeds 11 and 73 with forward and reversed
order. The avoidance search is never saved, so each of these runs starts cold.

A quick look at single changes writes a draft and no receipt:

```sh
.venv/bin/python -m scripts.evaluate_path_closure --cases meridian_246 meridian_159
```

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path

data = json.loads(Path("reports/path-closure.json").read_bytes())
case = data["cases"]["meridian_246"]
for sid, row in case["rows"].items():
    print(row["rank"], row["outcome"], sid, row["open"][:1])
print(data["moves"]["meridian_246"]["cuts"]["slots"]["unchanged"])
PY
```

## Limits of this evidence

* The panel guided the method. A separate panel has to measure transfer.
* [Known limits](../operation-reach-v1/LIMITS.md) lists every wrong claim that is known and was left in the
  frozen method.
* Producer and checker share the constants of the contract, such as limits and names of assumptions,
  and no other code. Both use the parser of Python. An error in the contract can pass both.
* A withdrawal holds under the assumptions that its record lists and under the
  [assumptions about the runner](SETTINGS.md#what-is-supported).
* 390 of the 560 changes have no captured runner settings, 364 authored examples and 26 real changes.
  Nothing is withdrawn from them, so the history says little about how often a proof would hold.
* Inputs contain Python files and root runner files. Data files, native code and the real environment
  stay unknown.

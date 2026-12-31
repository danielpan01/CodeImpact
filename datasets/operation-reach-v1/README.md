# Operation reach v1 · milestone 95

**Offline development replay.** A test is added to the review queue when a bounded trace shows that it
arrives at a changed operation in both revisions, and a second implementation derives the same claim
from the raw source. All inherited selections keep their order, category and evidence.

<!-- table headline -->

Added tests: 28 in 16 changes. Draft labels: 24 affected, 0 unaffected, 4 uncertain, 0 unclassified.
Meridian panel: 11. Authored examples: 4.

<!-- end headline -->

**On 24 new projects the additions found one more affected test and no unaffected one**, against 73 of
96 before. See [Vantage v1](../vantage-v1/README.md).

[Contract](CONTRACT.md) · [Caller traces](TRACE.md) · [Budgets and projects](BUDGETS.md) ·
[Remaining misses](MISSES.md) · [Known limits](LIMITS.md) · [Cost](PERFORMANCE.md) ·
[Generated scenarios](SCENARIOS.md) · [Rewritten programs](REWRITES.md) ·
[Tests](../../tests/test_evaluate_operation_reach.py)

## Measurement

The baseline is the pinned [Fixture runner v1](../fixture-runner-v1/README.md) report. The panel is
part of the 560 changes. Its projects were known when this method was written, so nothing here shows
transfer. The authored examples were written for CodeImpact and count as no project.

<!-- table totals -->

| Uncapped population | TP | FP | FN | TN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Meridian 24, unchanged | 54 → 65 | 47 | 13 → 2 | 112 | 53.47% → 58.04% | 80.60% → 97.01% | 64.29% → 72.63% |
| Meridian 24, whole head | 71 → 82 | 47 | 13 → 2 | 112 | 60.17% → 63.57% | 84.52% → 97.62% | 70.30% → 77.00% |
| All 560, unchanged | 1447 → 1471 | 770 | 81 → 57 | 1351 | 65.27% → 65.64% | 94.70% → 96.27% | 77.28% → 78.06% |
| All 560, whole head | 1691 → 1715 | 770 | 84 → 60 | 1351 | 68.71% → 69.01% | 95.27% → 96.62% | 79.84% → 80.52% |
| Authored examples, unchanged | 131 | 175 | 0 | 45 | 42.81% | 100.00% | 59.95% |
| Authored examples, whole head | 139 | 175 | 0 | 45 | 44.27% | 100.00% | 61.37% |

<!-- end totals -->

A single figure means that both arms agree. The labels are agent-drafted source judgments. Human
review is pending. A reach proof says that a changed operation starts to evaluate. It does not say
that an assertion observes the change or that a test fails. The duplicate layout `horizon_082` stays
outside both arms.

## What was asked

Every eligible test definition that is not a direct edit gets the same question, whether the parent
selects it or not. A candidate has to pass the filter of the parent study, which excludes every test
that an earlier study vetoed, audited or decided. A test that a study of any age withdrew with a saved
decision is no candidate either. The oldest studies changed their orders without saving a reason, so
120 of the 226 tests that any earlier order held and the parent lacks have no such decision and are
asked like new ones. None of them is among the additions.

<!-- table asked -->

| Tests asked | Confirmed | Conditional | Rejected | Unsupported | Exhausted | Unavailable | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Meridian 24, not in the parent order | 11 | 0 | 1 | 122 | 4 | 0 | 138 |
| Meridian 24, already selected | 22 | 2 | 0 | 68 | 11 | 0 | 103 |
| All 560, not in the parent order | 23 | 5 | 2 | 1249 | 89 | 0 | 1368 |
| All 560, already selected | 909 | 55 | 15 | 1550 | 98 | 3 | 2630 |
| Authored examples, not in the parent order | 4 | 0 | 0 | 38 | 4 | 0 | 46 |
| Authored examples, already selected | 130 | 8 | 1 | 495 | 13 | 3 | 650 |

<!-- end asked -->

| Outcome | Meaning |
| --- | --- |
| Confirmed | producer and checker agree that every followed branch arrives |
| Conditional | the same, but some branch ends in an uncaught exception and is set aside |
| Rejected | the producer has a proof and the checker does not support it |
| Unsupported | the producer stopped at a transition that it cannot follow, or the test ended first |
| Exhausted | a limit of the producer was reached |
| Unavailable | a snapshot does not parse or lacks the test file, so nothing was asked |

Only confirmed and conditional claims are used. The other outcomes leave the parent decision alone.
None of them says that a test avoids the change.

## Additions

<!-- table added -->

| Case | Stable test ID | Draft label | Tier | Mechanism | Rank |
| --- | --- | --- | --- | --- | ---: |
| `horizon_005` | `test/test_ops.py::test_ineq_join_temporal` | affected | confirmed | entry | 6 / 7 |
| `horizon_005` | `test/test_ops.py::test_theta_join_circle` | affected | confirmed | entry | 7 / 8 |
| `horizon_234` | `tests/test_reduce.py::test_reduce` | affected | confirmed | entry | 5 / 6 |
| `horizon_339` | `tests/test_dino.py::test_context_manager` | affected | confirmed | entry | 9 / 9 |
| `life_workers` | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_THEN_calculated_processes_returned` | affected | confirmed | entry | 1 / 2 |
| `life_workers` | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_goes_too_low_THEN_calculated_processes_always_positive` | affected | confirmed | entry | 2 / 3 |
| `meridian_026` | `tests/test_jason.py::test_dumps` | affected | confirmed | entry | 3 / 3 |
| `meridian_051` | `tests/test_dfa.py::TestDFA.test_minimize` | affected | confirmed | entry | 1 / 1 |
| `meridian_051` | `tests/test_dfa.py::TestDFA.test_minimize_2` | affected | confirmed | entry | 2 / 2 |
| `meridian_132` | `tests/test_astatine.py::test_is_type_checking` | affected | confirmed | application | 1 / 1 |
| `meridian_232` | `tests/test_generic.py::TestDecorators.test_log_on_error` | affected | confirmed | application | 1 / 1 |
| `meridian_232` | `tests/test_generic.py::TestDecorators.test_log_on_error_w_parentheses` | affected | confirmed | application | 2 / 2 |
| `meridian_232` | `tests/test_generic.py::TestDecorators.test_log_on_error_w_trace_stack` | affected | confirmed | application | 3 / 3 |
| `meridian_232` | `tests/test_generic.py::TestDecorators.test_log_on_error_wo_parentheses` | affected | confirmed | application | 4 / 4 |
| `meridian_356` | `tests/test_yamltopy.py::test_should_handle_custom_name` | affected | confirmed | entry | 1 / 1 |
| `meridian_356` | `tests/test_yamltopy.py::test_should_handle_json` | affected | confirmed | entry | 2 / 2 |
| `meridian_356` | `tests/test_yamltopy.py::test_should_handle_yaml` | affected | confirmed | entry | 3 / 3 |
| `prism_159` | `tests/test_basic.py::Testl3wtransformerMethods.test_empty` | affected | confirmed | application | 1 / 3 |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_raise_error_when_sent_message_is_empty` | affected | conditional | entry | 2 / 2 |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_safely_send_message_to_bot_by_escaping_special_characters` | affected | conditional | entry | 3 / 3 |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_send_description_when_succeeded` | affected | conditional | entry | 4 / 4 |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_send_error_type_when_failed` | affected | conditional | entry | 5 / 5 |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_send_error_value_when_failed` | affected | conditional | entry | 6 / 6 |
| `prism_320` | `tests/test_warmer.py::TestWarmerFanOut.test_warmer_fan_out` | affected | confirmed | application | 3 / 3 |
| `retry-rebound` | `test_attempt.py::test_attempt` | uncertain | confirmed | application | 1 / 1 |
| `transfer-setup-custom` | `tests/test_settings.py::test_policy` | uncertain | confirmed | entry | 1 / 1 |
| `transfer-setup-late` | `tests/test_settings.py::test_policy` | uncertain | confirmed | entry | 1 / 1 |
| `transfer-setup-missing` | `tests/test_settings.py::test_policy` | uncertain | confirmed | entry | 1 / 1 |

<!-- end added -->

Mechanism `application` means that the trace enters a nested function or a `__call__` method, as a
decorator does. `entry` means that plain calls are enough. The rank is the position among unchanged
tests and in the whole head, before any budget cut.

## Claims on tests that were already selected

These claims change no membership and no order in this study. They are saved for the ranking study
and for the decision ledger. An upgrade never replaces the inherited evidence.

<!-- table upgrades -->

| Draft label of the selected test | Confirmed | Conditional |
| --- | ---: | ---: |
| affected | 855 | 49 |
| unaffected | 4 | 1 |
| uncertain | 50 | 5 |

<!-- end upgrades -->

Accepted claims on tests with the draft label unaffected are listed in [MISSES.md](MISSES.md). A
disagreement is recorded there. No label was changed.

## How often each form of proof was used

Every proof has one mechanism and one or more kinds of arrival. A record counts once in each row that
it uses, so the rows for arrivals overlap. The table covers every asked test of all 560 changes.
*Proposed* counts the producer's records and *Refused* those that the checker did not support. The
last two columns count real projects and authored examples with an accepted claim.

<!-- table forms -->

| Form | Proposed | Confirmed | Conditional | Refused | Projects | Authored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mechanism `entry` | 721 | 657 | 53 | 11 | 89 | 36 |
| Mechanism `application` | 288 | 275 | 7 | 6 | 23 | 87 |
| Arrival `operation` | 843 | 770 | 57 | 16 | 103 | 117 |
| Arrival `gap` | 279 | 256 | 13 | 10 | 31 | 46 |
| Arrival `binding` | 83 | 79 | 3 | 1 | 7 | 5 |
| Arrival `absent` | 42 | 41 | 0 | 1 | 1 | 2 |
| Arrival `default` | 83 | 83 | 0 | 0 | 1 | 1 |

<!-- end forms -->

The [contract](CONTRACT.md) defines the kinds of arrival. A question without a proof has no form. Its
reason is counted under [Where the trace stopped](#where-the-trace-stopped).

For each form, [test_evaluate_operation_reach.py](../../tests/test_evaluate_operation_reach.py) has one
authored program that arrives and two near misses of the same change that do not. Both implementations
accept the first one. The producer follows the other two to their end.

## What the accepted claims lean on

A claim lists every assumption that it needs. The table counts claims by kind. One claim can appear
in several rows. The [contract](CONTRACT.md) and `scripts/operation_contract.py` define the kinds.

<!-- table assumptions -->

| Assumption | Added tests | Already selected |
| --- | ---: | ---: |
| assertion | 0 | 11 |
| baseline | 5 | 55 |
| collection | 0 | 3 |
| decorator | 1 | 94 |
| dependency | 21 | 831 |
| external | 23 | 797 |
| none | 5 | 75 |
| opaque | 19 | 533 |
| plugin | 0 | 151 |

<!-- end assumptions -->

## Where the trace stopped

The most frequent open transitions of all asked tests without a claim. `finished` means that the
followed branch ended without a changed operation.

<!-- table reasons -->

| Outcome | First open transition | Not selected before | Already selected |
| --- | --- | ---: | ---: |
| unsupported | finished | 969 | 1013 |
| unsupported | dynamic namespace | 31 | 85 |
| exhausted | branch limit | 55 | 55 |
| unsupported | coroutine test without a runner | 12 | 62 |
| unsupported | dynamic call arguments | 32 | 32 |
| unsupported | fixture without a definition | 27 | 24 |
| unsupported | dynamic attribute name | 24 | 20 |
| unsupported | module loaded under two names | 12 | 26 |
| unsupported | state carried between repeated iterations | 26 | 2 |
| exhausted | container limit | 17 | 9 |
| unsupported | test class is not collected | 4 | 22 |
| unsupported | operation on constants that is not evaluated | 15 | 10 |
| unsupported | skipped test | 11 | 13 |
| exhausted | call depth limit | 5 | 14 |
| unsupported | project metaclass | 9 | 10 |

<!-- end reasons -->

## How a claim becomes a recommendation

1. The evaluator reads the parent through its pinned receipt, and the two older reports through
   theirs. It rebuilds the parent order as `retained` followed by the sorted claims.
2. It authenticates both snapshots of a change and applies the parent's candidate filter to a copy of
   the saved record without judgments.
3. A worker process receives two snapshots and a list of test names. It does not receive a case name,
   a project, a label or whether a test is already selected.
4. The [adapter](../../scripts/operation_arms.py) runs the
   [producer](../../scripts/operation_harness.py). A proof becomes a plain JSON record. The checker,
   `scripts/reach_check.py`, gets the raw snapshots and that record.
5. The same adapter turns the answers into outcomes and appends the accepted new tests to the parent
   order in stable ID order. The decisions are hashed before the labels are read. The hash is
   `predictions` in the receipt.
6. The label join scores both arms at every budget. The run stops when the parent arm differs from
   the totals that the parent study saved, or when a prior pick loses its place.

An unexpected error in the producer or in the checker supports nothing. It counts as unsupported or
as rejected, and every such test is named here.

<!-- table defects -->

None.

<!-- end defects -->

## Reproduce and inspect

```sh
make test-operation-reach
make evaluate-operation-reach
make verify-operation-reach
```

The evaluation compares its result with the [receipt](receipt.json) before it writes
`reports/operation-reach.json`. The [recount](../../scripts/recount_operation_reach.py) shares no code
with the evaluator, the older scorers, the producer or the checker. It rebuilds the parent order, the
candidate filter, all budgets, all totals and every record digest from saved IDs, and it fails when a
table in these documents is stale. Verification uses hash seeds 11 and 73 with forward and reversed
file order.

The search can be saved. `--prove` writes the producer's records without asking the checker, bound to
the producer's code, the Python version, the parent report, both snapshots and the list of tests.
`--proofs` then asks only the checker and refuses records of anything else. A verification always
searches again. The sealed report was made with saved records and the four verification runs were not,
so prepared and cold runs give the same bytes.

This report was sealed twice on December 30, 2026, before any prediction on new projects. Between the
two seals the wording of some refusals stopped depending on the hash seed, and 61 tests that the
lifecycle study had withdrawn stopped being candidates. None of them had a proof. All claims, additions
and scores are equal in both seals.

```sh
.venv/bin/python -m scripts.evaluate_operation_reach --prove
.venv/bin/python -m scripts.evaluate_operation_reach --cases --proofs
```

A quick look at single changes writes a draft and no receipt:

```sh
.venv/bin/python -m scripts.evaluate_operation_reach --cases meridian_232 meridian_026
```

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path

data = json.loads(Path("reports/operation-reach.json").read_bytes())
case = data["cases"]["meridian_232"]
for sid in case["added"]:
    claim = case["claims"][sid]
    for side in ("base", "head"):
        for arrival in claim[side]["arrivals"]:
            print(sid, side, arrival["kind"], arrival["symbol"], arrival["span"])
    print(claim["tier"], claim["assumptions"])
PY
```

## Limits of this evidence

* The examples in the history guided the method. A separate panel has to measure transfer.
* [LIMITS.md](LIMITS.md) lists every wrong claim that is known and was left in the frozen method.
* Producer and checker share the constants of the contract, such as limits and names of assumptions,
  and no other code. Both use the parser of Python. An error in the contract can pass both.
* A claim is about one parameter row in a run of its own. What other tests leave behind is not part of it.
* A claim holds only under the assumptions that its record lists.
* Inputs contain Python files only. Data files, native code and the real environment stay unknown.

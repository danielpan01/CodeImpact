# Reconstructing inherited decisions

Milestone 101 is an offline filter on the [milestone 100 order](../cross-file-state-v1/README.md).
The unit is one protected recommendation in a particular change. A text
match on a reason is never a certificate. These are agent-drafted development
judgments. A removed pick is a source judgment about relevance, with no claim
that anyone ran the tests or supplied independent human review.

## How a decision is checked

1. Rebuild six levels of historical decisions. Keep all reasons, including
   reasons at different levels for the same test. The older history stores
   its lifecycle decisions under safe-runner's lifecycle key. This describes
   where data live and gives no permission to override a runner decision.
2. Admit just the two stops in the [contract](CONTRACT.md). Require the
   original unchanged fallback, all changed production targets and both
   revision-specific source locations. Replay the first ordered unmatched
   substitution or prove that the four-target ceiling applied. Recheck the
   earlier orchestration separately in the evaluation harness.
3. Ask both operation proof engines again and compare the sealed one to its
   original. Check each proof from source. Verify runner inventory and
   startup, including every imported test module and cross-file isolation.
   A veto or an independent protection always survives this rule.
4. Recompute the fallback and the ordered target list independently. Parse
   the original statements again, reconstruct the earlier stop and compare
   two alignments. One alignment may place a gap at the following sibling
   when the other charges the change to the preceding statement. For that
   case the latter has to start at that sibling and stay within it in the
   same statement list. A correspondence is not proof that a test avoids it.
   A checker must also reproduce the complete avoidance and isolation.
5. Only a complete confirmation changes the order. All retained picks keep
   their relative ordering. The recount reconstructs the filtered order,
   checks the identity of the supporting records against their parent and
   recomputes both pools and all budgets from the old drafts. It does not
   replace the independent source check in the evaluator.

The new producer and checker have no access to case names or labels. They
share the shipped graph builder and the historical file formats. They do not
constitute independent ground truth. The method closure is pinned separately
from the harness. The old orchestrator imports earlier evaluators transitively
and is therefore called only in the historical harness, outside the method.

## Inspect a decision

Start with [the inventory](INVENTORY.md). A caller's test ID names its file.
For a verified withdrawal, inspect the same case and ID in the local
`reports/proof-obligations.json`. The row's `record.origin` names the old
stop, first target, old path, edges, and base and head locations. The
`proof` digest identifies the avoidance in milestone 100's
`tests[ID].answers.sealed.proof`. The `isolation` digest covers that entire
milestone 100 test row. Non-admitted rows keep their earlier obligations.
The inventory lists source marks for orientation even when no proof exists.
An unlocated reason stays unlocated. A bare resource stop or unavailable
source does not mean the test is unaffected.

The following examples motivated the rule.

- [Eventure](https://github.com/enricostara/eventure/commit/398586ed15a6862b6e74701ab3f7c72faa5da038)
  exceeded the earlier target ceiling. The empty log reaches grouping and
  the public printing routine but cannot enter the edited nonempty work.
- [strf_hint](https://github.com/marataj/strf_hint/commit/8b87ec9464b74eb5a5ecce85df673cc05bf5dbd2)
  changes the single-code matching call and adds a guard in its callee.
  Creating the recognizer and calling the independent string, split or
  unmatched helpers does not enter those edits. Parametrization elsewhere
  in the companion test file also has to be accounted for.
- [InsightNexus](https://github.com/brajesh31-dev/InsightNexus/commit/21eb77e22a1ea776e6844c3f8c0e0ab79521a915)
  changes row validation. Calling `retail([])` enters the edited function
  but supplies no iteration for the changed statements.
- [dryable](https://github.com/haarcuba/dryable/commit/4711df90b121032d6551cfc43727ed97ea7936f7)
  changes a nested decorator body. Inspecting a docstring does not establish
  invocation. The separate runner checker also examines the dependency
  lists passed by name in `setup.py`.

## Which obligations survive

Across 176 changes there are 1,486 protected decisions. Of those, 1,006
have one reason, 460 have two and 20 have three. The 1,986 individual
reasons are **not** 1,986 distinct recommendations. The original taxonomy
contains 720 runner, 685 resource, 423 unmatched, 45 dynamic, 31 import,
26 callback, 25 binding, 13 fixture, three collection and 15 uncategorized
entries. The generic “unmatched” group includes 95 Atlas isolation and 59
safe-runner dependency reasons. Neither group qualifies as the lifecycle
substitution failure.

| Question | What keeps the recommendation |
|---|---|
| Which edit was unmatched? | Missing source, differing owner, first target, operation, or revision |
| Which resource bound stopped the search? | Any bound other than the four-target limit, or missing evidence for even one target |
| Is the identity unique? | Competing definitions, ambiguous binding or an unverified loaded binding |
| Can the invocation be ruled out? | Missing proof, partial invocation, callback, fixture, branch or input obligation |
| Is the runner understood? | Missing configuration, settings disagreement, an independent runner decision or any tox environment |
| What happens during startup? | Missing package initialization, collection or hidden setup evidence |
| Are import and state effects covered? | Unverified loaded files, initialization or cross-file writes |
| Does an earlier claim take precedence? | Direct edits, positive evidence, safety vetoes, prior exclusions or restorations |
| Is there a contradiction? | Competing reach evidence, different records, rejected or malformed confirmations |

Of 59 protected avoidance candidates, 29 lack settings and 30 have supported
settings at the producer. Among those 30, ten have runner-only protections.
Five of the ten already left in milestone 100. Of the other 20, 11 lack
cross-file isolation. Three more have independent runner protections despite
isolation. These two groups are the 14 tox-dependent cases. No tox decision
is overridden. The six residual source inspections cover four repositories.
A supported settings summary alone does not guarantee blind checker approval.

## Reproduce offline

The [receipt](receipt.json) pins the report, pre-label predictions, method
imports, evaluator, contract and parents. The canonical report belongs in
ignored `reports/`. Keep the sealed datasets unchanged.

```sh
make test-proof-obligations
make evaluate-proof-obligations
make verify-proof-obligations
```

With the milestone 100 report and its parent reports already materialized,
the corresponding single-run commands from the clone root are

```sh
.venv/bin/pytest --no-cov tests/test_proof_obligations.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_proof_obligations --workers 2
.venv/bin/python -m scripts.recount_proof_obligations
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_proof_obligations --reverse --verify --workers 1
```

A normal replay verifies the first receipt before writing the materialized
report. Verification mode writes nothing. The recount checks both the
computed order and the full decision inventory. The tests use authored
source strings, including deliberate provenance forgery and malformed
confirmations. No upstream package, dependency or test runs.

## First complete development result

This is the isolated milestone 101 filter before any later safety veto.
There are 584 changes. History includes the Meridian panel. Vantage is
separate. Denominators exclude uncertain and unclassified picks. The
published receipt includes both pools and the second Vantage draft.

| Unchanged tests, uncapped | Selected | TP | FP before → after | FN | TN | Uncertain selected | Precision before → after | Recall | F1 after |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| History, 560 changes | 2,631 | 1,471 | 746 → 743 | 57 | 1,378 | 417 | 66.35% → 66.44% | 96.27% | 78.62% |
| Meridian subset | 102 | 65 | 38 → 35 | 2 | 124 | 2 | 63.11% → 65.00% | 97.01% | 77.84% |
| Vantage, 24 changes | 156 | 89 | 68 → 67 | 7 | 87 | 0 | 56.69% → 57.05% | 92.71% | 70.63% |

The only differences are four earlier conservative picks with draft
unaffected labels. There are no new picks, recovered misses, or uncapped
losses among affected, uncertain or unclassified recommendations.

| Change | Test ID | Caller lines on both sides | Old whole-head rank |
|---|---|---:|---:|
| meridian_246 | `tests/test_recognizer.py::test_check_string_group` | 84–85 | 2 |
| meridian_246 | `tests/test_recognizer.py::test_retrieve_unmatched` | 62–67 | 5 |
| meridian_246 | `tests/test_recognizer.py::test_split_format_components` | 139–140 | 6 |
| vantage_339 | `tests/test_analytics.py::AnalyticsTests.test_empty` | 45–49 | 5 |

In the two pools, no affected count falls at budgets 1, 3, 5, 10 or all.
At whole-head budget three, `test_recognize_single_codes` moves from fourth
to third in meridian_246. That is one budget gain and no uncapped recovery.
The second Vantage draft also marks the withdrawn test unaffected.
The first run returned all 2,972 caller locations. Alignment supplied body
or gap locations on 174 of 176 changed pairs with protections. Neither
`control-plugin` nor `control-test_hook` has such marks. Both stay protected.

### Two independent stops among the six

- `life_cascade` keeps `tests/test_event_query.py::test_print_event_cascade_empty_log`.
  In both snapshots, `pyproject.toml` lines 16–20 put `dependencies = []`
  inside `[build-system]`. The independent settings grammar does not know
  that key. The literal empty list does not justify changing the contract.
  A version-specific account of backend handling is missing.
- `prism_299` keeps `test/test_dryable.py::test_decorator_leaves_docstring_intact_issue_2`.
  Both `setup.py` snapshots assign lists at lines 5–6 and pass aliases in
  `extras_require` and `install_requires` at lines 19–22. There is no proof
  of setup binding order, single assignment and freedom from mutation in
  the independent settings checker.

### Release decision

Keep this method offline. The isolated arm clears the minimum count of
two development repositories. [Milestone 102](../isolation-guard-v1/README.md)
restores the Vantage recommendation because generator resumption in
`quality.py` at line 45 needs an additional delivery proof. Only the three
strf_hint withdrawals survive in the [combined arm](../compass-v1/README.md).
That leaves one project with observed precision benefit, below the required
breadth. No development result substitutes for fresh transfer, human review,
or a release resource trial.

## Verification record

The first complete development replay used seed 11 and two workers. Its
canonical draft bytes were preserved unchanged as the first materialized
report. A separate seed 73 process rebuilt it with reversed file insertion
and one worker. Both produced SHA-256
`2c7d79d08b59b474b0f52e861b9486db67a71fed6b88bd474f003190990894f2`.
The independent recount reproduced all orders, changes and totals. The
focused suite passed 46 tests. Ruff checking and formatting passed.

Forward and reversed replays took 1,305.6 and 1,438.1 seconds on a loaded
development host. Those times include authenticating prior reports and
rebuilding source evidence. They are unsuitable for release benchmarking.
The reversed log includes 336 repeated syntax warnings for invalid escape
sequences in archived `source/strf_codes.py`. Parsing proceeded without
changing the source bytes.

## Compatibility with the merged checker

The original run used the checker at `ae6751d`. The [first receipt](pre-31216-receipt.json)
is preserved byte for byte. Only the method digest in the [current receipt](receipt.json)
changes for the inherited builtin slot fix merged in PR #188. The analysis
report hash, decisions, source judgments and parent report hashes stay fixed.

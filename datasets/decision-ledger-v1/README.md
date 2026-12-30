# Decision ledger v1 · why each test is in the queue or out of it

One row for every test definition of the 560 supported changes, 4,365 in all. A row holds the rank
at every stage of the offline order, each recorded decision, every recorded route to a changed
symbol in both revisions, and the earliest fact that is still unproved. It reads the milestone 94
order and changes nothing in it. Nothing here is part of the shipped system.

[Builder and commands](../../scripts/decision_ledger.py) · [Second derivation](../../scripts/decision_routes.py) · [Regressions](../../tests/test_decision_ledger.py) · [Receipt](receipt.json)

## Commands

```sh
.venv/bin/python -m scripts.decision_ledger build            # derive, check, save reports/decision_ledger.json
.venv/bin/python -m scripts.decision_ledger build --verify   # derive again, compare the saved file, write nothing
.venv/bin/python -m scripts.decision_ledger build --receipt  # derive and seal, only without a receipt
.venv/bin/python -m scripts.decision_ledger query CASE TEST_ID --budget 5
.venv/bin/python -m scripts.decision_ledger summary          # counts without labels
.venv/bin/python -m scripts.decision_ledger errors           # joins the draft labels
.venv/bin/python -m pytest --no-cov -q tests/test_decision_ledger.py
```

A build takes about 70 seconds of processor time in two worker processes. It needs the parent
reports, which `make evaluate-fixture-runner` writes. `query`, `summary` and `errors` fall back to
the captures when the saved file is missing or damaged.

`query` prints the rank before and after, the decisive fact, why the test stays or is out, each
obligation, the inherited path, the accepted records, independent alternatives and the changed
code. With the sealed report of [Path closure v1](../path-closure-v1/README.md) it also prints the rank
in the orders `additions`, `cuts`, `combined` and `ranking`. Ranges are `line:column-line:column` with
one-based lines, zero-based UTF-8 byte columns and an exclusive end. Quoted source starts with `|`, and
`-|` or `+|` in a difference. Details from a record start with `=`. Control and direction characters
appear as escapes.

## What the inherited order contains

| | Changes | Tests | Selected, unchanged | Selected, whole head |
| --- | ---: | ---: | ---: | ---: |
| History | 560 | 4,365 | 2,630 | 2,875 |
| Panel of 24, part of the history | 24 | 258 | 103 | 120 |

The orders of twelve studies, from the shipped one to the semantic one, came without decisions. Each
later study saved its decisions, and `ranks` shows every change of place under both. From the shipped
order to the current one, 2,593 tests were retained and 233 added. Another 49 were dropped by one
study and selected again by a later one, 226 ended up withdrawn and 1,264 were never selected.
`horizon_082` has two owners for one module name. It is a separate unavailable row, and its 12 labels
are in no total.

`errors` splits the draft judgments by traits that every row already has. It stops when TP, FP, FN
or uncertain picks differ from the parent report. In the panel, the 47 extra picks end at a test
module (23), a production module (17) or a resolved call (7). A configuration veto is recorded for
29 of them and for both uncertain picks. These are draft source labels.

## Row

| Field | Content |
| --- | --- |
| `decision` | `retained`, `added`, `restored`, `withdrawn` or `omitted`, relative to the shipped order |
| `ranks` | change points as stage, rank in the whole head, rank among unchanged tests |
| `category` | evidence category in the shipped and in the current order |
| `events` | saved decisions with study, action, reason, assumptions and, for a proof, all steps in both revisions |
| `witness` | the inherited path as edge numbers |
| `routes` | for each revision, changed symbol and kind: evidence class, state, cap and the routes as edge numbers |
| `obligations`, `unmet`, `state` | typed state, study and reason for each obligation, the earliest open one and its state |
| `vetoes`, `stops` | retain decisions with their reason, then rejected proposals and withdrawals without a saved record |
| `keep`, `assumptions` | why a selected test stays, and what that rests on |

A case also holds file counts, commit and tree identities where the capture has them (170 changes),
changed symbols, and every dependency with exact ranges in both revisions.

## Obligations and states

| Obligation, in order | It holds when |
| --- | --- |
| `settings` | the runner configuration is captured and supported in both revisions |
| `plugins` | no unverified runner extension or start command takes part |
| `modules` | every imported name has one verified owner |
| `startup` | no changed statement that runs during import or collection reaches the test |
| `paths` | calls and fixtures reach, or provably miss, the changed operation |

| State | Given when |
| --- | --- |
| `reached` | an accepted addition or upgrade proves it, or Safe Runner allowed the configuration |
| `bypass proved` | an accepted withdrawal proves it for both revisions |
| `unsupported` | a study looked at it and stopped outside its grammar, also when it kept the test for that reason |
| `exhausted` | the study ended at a limit |
| `unavailable` | a configuration, inventory or decision record is missing |
| `unknown` | nothing recorded decides it |

`startup` appears when a module route exists, `paths` when a call route exists or no route does. A
row that is settled by a proof has no unmet obligation. An open state is never read as absence.

Routes are simple paths in the parent graph, shortest first. The caps are 64 routes for each test,
changed symbol, revision and kind, 24 hops, and 4,000 search steps. A group that hit a cap says so.
115 of 16,734 groups hit the route cap, none hit another.

## How it is checked

1. The parent reports, the analytical inputs behind them and the captures are checked against their
   pinned hashes before use.
2. A second implementation reads the raw snapshots and the parent data again. It derives the test
   inventory, ranks, decisions, routes, states and reasons that ought to exist, in another way:
   syntax from the leaves up instead of from the module down, and routes by deepening instead of by
   a queue. The build stops at a missing, extra, repeated or changed record.
3. Every range must be inside its file and its own caller, and a call or import range must parse as
   one. A proof must keep its test, target, revision and positions on both sides. Bytes are compared
   with the input hash and, where captured, with the Git blobs of the recorded tree. The parents hold
   the lifecycle decisions of 106 changes. For the other 454, builder and check each read the two
   sealed results of [that study](../lifecycle-flow-v1/README.md), and both readings must agree.
4. A saved ledger is used only if it matches the tracked receipt. `query` then derives the case a
   second time from the pinned parents, so a changed row with a matching receipt is refused too.
5. No label reaches the rows. The projection of the parents leaves them out, and a test replaces or
   removes all of them and compares the bytes.

## Second input

`--facts PATH` names a file of operation proofs, by default `reports/operation_facts.json`. Its reach
proofs, avoidance proofs, open obligations and protected tests are shown beside the inherited
decision, never in place of it. Unknown tests, tiers and obligations or contradictory entries stop
the command. Besides the five obligations above, an open entry can name `callbacks`, `loaders` or
`reach`. The last one says why no reach proof exists where avoidance was not examined.

The ledger works without this file. The receipt pins the inherited part and, separately, the facts
that were present when it was written. A build with other facts says so and still passes. After new
facts, a plain `build` renews the saved file. The receipt is never replaced.

## Limits

* The studies before the lifecycle one left only their orders, so their additions have no event. Of
  the 226 withdrawn tests, 131 left in these studies and carry the reason `Withdrawn without a saved
  record`. Safe Runner later noted the withdrawal of 11 of them as a prior exclusion. The other 120
  have no saved record at all. The remaining 95 have a saved proof: 61 from the lifecycle study,
  which no later parent level repeats, and 34 from the studies after it.
* The lifecycle study named a proof step by whole lines. Its operation range is that of the last step.
* Routes come from the static parent graph. A missing route does not show independence, and a
  recorded one does not show execution. When a file defines one name twice, the graph lists the
  calls of both definitions under that name. One change has such edges, and no route uses them.
* The ledger checks identity, order and positions of a saved proof. Its meaning was checked by the
  study that made it. Constructor-flow proofs carry no assumption list in the parent report.
* The parent evaluators do not run the package safety, private name, field ownership and call
  binding checks, so no veto of theirs can appear.
* Both derivations use the Python parser and one small vocabulary. A mistake there is common to both.

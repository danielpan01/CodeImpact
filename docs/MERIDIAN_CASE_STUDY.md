# Which tests reach the line that changed?

[Run the local demo](USAGE.md#inspect-a-meridian-decision) · [Exact results](../datasets/meridian-v1/RESULTS.md) · [Verification](../datasets/meridian-v1/CHECKS.md)

A reviewer has time to investigate five tests. A test that imports the
edited module might matter at startup. A test that calls the edited
function might always return before the edit. And a test hidden behind
a package export might be the one worth running first.

**Meridian v1 is an offline study of those three situations.** It found
11 more draft affected definitions under explicit assumptions and removed
three draft extras in development. On 24 previously unseen projects every
engine still recommended exactly the same tests in the same order.
A later review also found a framework lookup the checker accepted
incorrectly. The production tool keeps its original recommendations.

## Follow a recovery

Start with `make dev` after [setup](USAGE.md). In
[Compare experiments](http://127.0.0.1:5173/?compare), choose **Trace socket
call** and **Recovered**. A test about an unreachable host looks like
a negative case. It still attempts the edited connection.

![Four conditional recoveries and the two socket operations](screenshots/meridian/recovery.png)

The public name resolves through the package to the provider. Two tests
call the probe directly and two request a positive number of runs.
The first iteration reaches the operation at base line 118 and head line
115 if local socket and timing setup succeed. Connection success remains
unknown. A negative run count cannot establish that first iteration.
Open each revision and press Escape to return. Pick **1** to see how
a small budget hides three recommendations. Return to **All** and clear
the filters to inspect the fifth test.

## Follow a withdrawal

Choose **All examples**, **Check default argument** and **Removed**.
Open `test_set_value`. Its previous first-place recommendation has a real
path to the converter. Each of its four calls leaves the type at the
default `None`. Both setter branches forward that value. The changed
Boolean conversion is unreachable on those paths. The typed sibling
supplies the matching discriminator and stays selected.

![The guarded converter with the prior rank and the edited expression](screenshots/meridian/guard.png)

Open **Compare engine records** to keep the original call visible.
Withdrawal also requires evidence that imports, setup, registration,
other calls and the runner cannot observe the edit independently in
either revision. The [guard analysis](../datasets/meridian-v1/EXTRAS.md)
admits a deliberately small layout. Most real repositories exceed it.

## How the evidence is checked

1. Authenticate the two Git snapshots and the earlier experiment's
   recommendation order. Preserve a separate identity for each revision.
   Treat all upstream source as inert data.
2. Track who owns each binding and what could change it. Distinguish a
   value being returned, a callable being invoked and the caller reaching
   the changed expression. Save source ranges, arguments and assumptions.
3. Rebuild the proof from the input in a second pass. Check the order
   of prerequisites, graph direction, branch and receiver. Keep earlier
   witnesses if the new rule lacks sufficient information.
4. Measure the resulting queues with labels kept outside both passes.
   At each budget, uncertain picks consume slots. They stay outside
   classified precision and recall denominators.

The **Why a claim was rejected** panel shows five authored problems fixed
since Prism. A sixth lesson came after the freeze. In a separate
[adversarial review](../datasets/meridian-v1/REVIEW.md), a framework wrote
over a static method when creating its test class. Both passes missed
that step. Replaying two implementations cannot expose every shared
assumption.

## What the larger test taught us

All figures below use uncapped unchanged tests and the primary source
draft. The first two rows describe the same development projects. The
last two describe distinct prospective cohorts.

| Projects | Engine | Affected found | Extras | Uncertain picks | Precision | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Previous 28 | Prism | 67/116 | 38 | 7 | 63.81% | 57.76% |
| Previous 28 | Meridian combined | 78/116 | 35 | 7 | 69.03% | 67.24% |
| 12 new general | All orders | 21/27 | 20 | 0 | 51.22% | 77.78% |
| 12 new enriched | All orders | 7/40 | 27 | 2 | 20.59% | 17.50% |

Nine of the 24 new queues were empty. The ordinary call search starts
by locating an edited operation it can reason about. Every one of the
39 missed definitions belonged to a project where that step returned
no candidates. Method bodies alone account for 24 misses in five projects.
Better sorting cannot place an absent test in a queue. On the precision
side, 43 of 47 draft extras shared an evidence endpoint with affected
tests. A blanket rule removing those endpoints would also remove useful
recommendations.

The [new panel](../datasets/meridian-v1/FRESH.md) deliberately includes
a reaching example and a bypass in every project. Its results describe
that sample. Two prediction-blind agent drafts agree on 251 of 258 head
definitions. Human adjudication remains open. No upstream tests were run.

## Five-minute interview walkthrough

| Time | Show | Engineering question |
| --- | --- | --- |
| 0–1 min | A shipped recommendation in Tests, then its source path | How strong is the evidence, and what remains uncertain? |
| 1–2 min | The socket recovery above, both revisions and the one-slot budget | What has to succeed before the edit is reached? |
| 2–3 min | The default argument and the retained typed sibling | Why can a valid call still be a poor recommendation? |
| 3–4 min | The cached path in the ownership panel and the TestCase counterexample | How can a verified-looking path be wrong? |
| 4–5 min | The two fresh rows, [cost](../datasets/meridian-v1/PERFORMANCE.md) and [release gates](../datasets/meridian-v1/RELEASE.md) | What evidence would justify changing the default? |

The next step is to prove member ownership through class construction,
then test method-body admission across unrelated projects. The new
panel is now development material. Any new claim about transfer needs
another prospectively selected sample.

The comparison workspace is read-only. Closing it returns to ordinary
analysis. Omitting every Meridian report leaves the production analyzer,
public schema, scores and saved reports intact. Activation requires a
separate owner decision. Keep the full test suite.

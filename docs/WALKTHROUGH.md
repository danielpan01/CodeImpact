# Walk through a change in five minutes

A reviewer has ten minutes before a merge and several hundred tests. Which
tests would they open first, and what would make them question the list?
This demo uses two local, authored examples. It requires no network after
setup and sends no real project data.

From the repository root, run `make setup` once with Python 3.12 and Node
24. Then run `make dev`. Open the [app](http://127.0.0.1:5173) and the
[comparison](http://127.0.0.1:5173/?compare) in separate tabs. Ctrl-C
stops both servers. See [Usage](USAGE.md) for port overrides.

## 0:00–0:45 · Choose the change

Select **Load demo**. Identify the changed pricing helper. Explain the
input boundary. The Python service reads two file maps as text, parses
syntax without importing the project, and indexes each revision separately.

![Starting a local analysis](images/lifecycle-flow/entry.png)

## 0:45–1:45 · Explain a pick

Open **Tests**. Filter by evidence, check that the original ranks remain
visible and select `test_create_order`. Show how an unchanged definition can
be worth reviewing. Contrast a resolved call with an import fallback.
A score orders work. It gives no probability of failure.

![Tests overview](images/lifecycle-flow/tests.png)

Follow `test_create_order → create_order → checkout → discount`. The graph
stores calls from caller to dependency. The analysis looks in the reverse
direction to find callers. The inspector presents the forward explanation.

![A selected test and the dependency trace](images/lifecycle-flow/evidence.png)

## 1:45–2:30 · Check the source and graph

Choose **Open changed code**. Compare the exact before and after locations.
A deleted definition can still supply evidence from the base snapshot.
Open **Focus path in Map** from the evidence inspector to illustrate the
difference between one explanation and the surrounding graph.

![Changed code](images/lifecycle-flow/changes.png)
![The focused dependency path](images/lifecycle-flow/map.png)

## 2:30–3:45 · Find the missing call

In the comparison tab, choose **Explore example** and **All**. This opens a
read-only example of an experimental report. Expand `test_details`. The
fixture returns a function. The test explicitly calls that function. Only
the second step justifies crossing into the constructor. Switch **Base**
and **Head**, open a source range, then press Escape to close the preview.
Explain why one revision alone would be insufficient for this certificate.

![Fixture request, returned function and explicit invocation](images/lifecycle-flow/lifecycle.png)

## 3:45–4:30 · Challenge both decisions

Inspect `test_preview` and its bypass. Then inspect `test_nested` and the
external assumptions. A registered plugin may be disabled. Even the
conditional proof ends at controller construction. Find the unresolved
`test_custom`. A dynamic lookup is an honest stopping point. Change the
budget to **1** and compare rank movements with actual removals.

![Selection changes and preserved ranks](images/lifecycle-flow/decisions.png)

## 4:30–5:00 · State the boundary

Return to the ordinary analysis. Its ranking has never changed. The
research comparison is a separate local reader. Mention the
[measured study](../datasets/lifecycle-flow-v1/README.md), including the
outcome outside the large plugin group, the unseen sample and the slowest
resource comparison. Keep the full suite as the merge gate.

| Production inspector | Experimental source preview |
| --- | --- |
| <img width="320" src="images/lifecycle-flow/mobile.png" alt="Test details on a phone"> | <img width="320" src="images/lifecycle-flow/operation.png" alt="Reading a lifecycle operation on a phone"> |

## Go beyond the example

Export real draft judgments with the commands in [Usage](USAGE.md#inspect-lifecycle-evidence).
The reader checks internal consistency. Reconstruct the study offline to
authenticate the inputs. A supplied JSON file cannot authenticate itself.

## Possible résumé bullets

Use these only for work you can explain and demonstrate.

- Built a Python change-impact analyzer and a React/TypeScript reviewer
  that connect ranked tests to revision-specific dependency paths and
  source ranges without executing target repositories.
- Developed an offline static-analysis experiment for fixture results,
  stored callbacks and inherited receivers, with bounded proof reconstruction
  and conservative handling of unknown control flow.
- Built reproducible budget comparisons and cross-language import validation
  for historical and lifecycle evidence, including keyboard-accessible
  source inspection and mobile review.

Keep draft source judgments separate from measured runtime failures.
Avoid quoting a production coverage gain or developer time savings. Neither
has been established here.

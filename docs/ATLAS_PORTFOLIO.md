# CodeImpact in five minutes

CodeImpact compares two Python revisions and recommends tests for a code reviewer.
Each recommendation links the test to a changed definition and keeps the source
evidence needed to question the recommendation.

## Before the interview

Use Python 3.12 and Node 24. From the project root, run `make setup` once,
then `make dev`. Keep [Tests](http://127.0.0.1:5173/) and
[Compare experiments](http://127.0.0.1:5173/?compare) in separate tabs.
The demos need no remote repository. Stop the dev processes with Ctrl-C.

## Five-minute sequence

| Time | Show | Explain |
| --- | --- | --- |
| 0:00–0:45 | Choose **Load demo**. Select `test_create_order`. | An unchanged test depends on a changed discount helper. The queue is a review aid. |
| 0:45–1:35 | Follow `create_order`, `checkout` and `discount`. Inspect the changed lines. | Source is parsed in each revision. A resolved call is stronger than a module fallback. |
| 1:35–2:15 | Open **Map**. Return to **Tests**, choose **Trace view**, then **Review assumptions**. | Arrows point from callers to dependencies. Reverse traversal finds possible callers. Scores express priority. |
| 2:15–3:10 | In the comparison tab choose **Investigate rates** and **Recovered**. Switch between **Base** and **Head** and open the changed expression. | This authored example separates requesting a fixture, receiving a callable and invoking it. A conditional path lists what the external runner has to do. |
| 3:10–4:10 | Press Escape. Inspect **Removed**, then **Unaffected picks**. Choose **Top 1**, **Show tests**, then **Displaced by budget**. | A bypass requires both revisions. A test outside the budget can still be recommended. |
| 4:10–5:00 | Show [measured outcomes](../datasets/atlas-v1/RESULTS.md) and the [project table](../datasets/atlas-v1/FRESH.md). | Discuss the size of the held-out sample, the primary comparison without new driver assumptions, and why the release decision protects the shipped tool. |

On phones, select a row after filtering and use **Back to tests** before changing filters.

For a recorded example, generate a local file with the [review commands](DASHBOARD_REVIEW.md#atlas-file-contract)
and inspect `safe_register`. A test named for a different framework can still
depend on a Flask registration at import time. That dependency says nothing
about whether an HTTP request was sent.

Prepare this file before the interview. The first export on a clean
checkout runs the offline evaluation. Use an unused filename.

```sh
make export-atlas-comparison CASE=safe_register CANDIDATE=conditional OUTPUT=registration.json
```

## Architecture talking points

Sketch the two revision indexes and one directed dependency graph.
Point out how a deleted helper remains visible from base. Draw a second
boundary around the offline experiment and its verifier. Show where an
external driver assumption enters. Finish at the local comparison file,
which the dashboard validates before replacing an open review.

## Ten interview questions

**Why build a static graph?** It can inspect public source without executing
a fork or installing its dependencies. It can retain deleted edges from the
base revision. Runtime dispatch can remain unknown.

**Why require two witnesses?** The same name can point somewhere else after a
rebind. One precise edge in each revision does not necessarily form a complete
path in either. The offline validator reconstructs each side independently.

**Why keep a noisy recommendation?** A mocked exception can bypass a creation
helper in the body while Django user-model selection, fixtures and module
initialization are still open. Withholding it would imply more certainty
than the available evidence supports.

**What is the biggest evaluation risk?** A single project can supply many
similar tests. Hold out repositories, inspect code before measurements,
show project-level differences and report results without large clusters.

**What did Atlas improve?** On development cases nine fewer unnecessary
recommendations raised precision from 63.65% to 63.99%. All nine came
from one project. On the new 23-project panel the orders tied.

**How do assumptions affect recall?** Four explicit scenarios add 40
affected definitions in development. Pinning framework source does not
prove which runner configuration a developer used.

**How can a successful verifier still miss an error?** Both traversals
can share a binding assumption. In the [collision probe](../datasets/atlas-v1/REVIEW.md),
importing a child module overwrote a parent attribute. The graph omitted
that route and the separate source check vetoed the withdrawal.

**Why reject an order with more hits at five?** It displaced affected
callers in two projects at protected budgets. A better aggregate can hide
local regressions. The comparison keeps full ranks and budget positions.

**How expensive is verification?** On the [Riprova trial](../datasets/atlas-v1/PERFORMANCE.md)
Atlas analysis took a median 211.532 ms. Verification alone took
432.867 ms. Comparison with historical thresholds uses the original
analysis clock.

**Can a comparison file authenticate itself?** No. The dashboard checks
a shipped index of case and arm digests, bounded records and source
coordinates. Independent review of the upstream source requires the
provenance pack. A passing import cannot prove the judgment correct.

## Resume options

* Built a Python change-impact analyzer and React review workspace linking ranked tests to revision-specific call, fixture and import evidence.
* Designed an offline comparison study over 460 historical changes and 23 new public repositories, separating source judgments, runner assumptions and fixed-budget review costs.
* Implemented bilateral AST evidence checks and a local TypeScript comparison reader with bounded imports, source navigation and regression tests for malformed proofs.

Use only statements that describe your own contribution. Explain the role of
coding assistance, distinguish personal design decisions from generated work
and be prepared to walk through the tests. Avoid claims of deployed traffic,
production failure prediction, time saved or independently validated accuracy.

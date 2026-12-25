# CodeImpact engineering report · HTTP dispatch and test review

**Recommendation — retain the analyzer changes offline.** The two
original HTTP projects show substantial gains under explicit contracts.
Six new validation projects show no incremental affected coverage. Two
runtime limits failed. The developer tools and dashboard are usable
independently of the experimental engine.

[Evaluation and population counts](../datasets/http-dispatch-v1/README.md) ·
[Decision](../datasets/http-dispatch-v1/DECISION.md) ·
[Performance](../datasets/http-dispatch-v1/PERFORMANCE.md) ·
[Verification log](../datasets/http-dispatch-v1/COMMANDS.md) ·
[Proposed PR title and description](../datasets/http-dispatch-v1/PULL_REQUEST.md)

## Scope and starting point

Started on clean `main` at
`7b656830b1af6f3c6fbd2420b9611c36b2686a36`, the merge of
[PR #168](https://github.com/danielpan01/CodeImpact/pull/168). The local
tracking ref and remote main agreed. [Daily health](https://github.com/danielpan01/CodeImpact/actions/runs/51686049270)
had succeeded. [Quality checks](https://github.com/danielpan01/CodeImpact/actions/runs/51681220224)
were in progress. Those runs concern the starting commit only. This
work remains local, unstaged and uncommitted. No release, remote change
or pull request was made.

At the final repository check, HEAD, origin/main and the live remote
main still matched that commit. The index was clean. The working tree
contained 19 modified files and 106 new files, including source captures,
results and reviewed images. All 849 historical files under `datasets`,
`corpus` and `benchmarks` matched their starting Git blobs. The remote
UI job for the starting commit had passed and its full check was still
running. Hosted CI has not evaluated this work.

The new experiment interprets exact values and arguments, checked
constructor prefixes, passive aliases and helpers, verified exports,
bounded cooperative initialization, explicit response providers,
sync and awaited transport dispatch, partial binding, first responses,
eligibility, second loop entry, header input and counter updates.
It distinguishes an earlier guaranteed exit from an unproved operation.
It ranks each recommendation by its strongest verified signal, then
the ordinary score and ID. No production analyzer code, public report
version or historical source receipt changed.

## What a developer can see

| Development change | Transfer | Combined | Meaning |
| --- | ---: | ---: | --- |
| aiohttp-retry unchanged recall | 6/33 | 31/33 | Recovered 25 of 27 misses. Sixteen of those depend on the assumed aiohttp 3.9.5 behavior, which the project does not pin. |
| HTTPX unchanged precision | 50/57 | 50/50 | Seven validation tests raise before the edited write. |
| HTTPX failed async rank | 47 | 1 | A 429 and remaining attempts reach the changed delay input. |
| HTTPX successful async rank | 49 | 5 | A 200 bypasses delay and reaches changed setup. |
| HTTPX affected picks at five | 5 | 5 | Stronger explanations and different tests within the same saturated budget. |

The two remaining affected misses are
`tests/test_client.py::test_add_trace_request_ctx` and
`tests/test_client.py::test_additional_params`. Earlier TraceConfig
and BasicAuth calls lack completion proofs. The contracts and source
limits are in [Setup and exclusions](../datasets/http-dispatch-v1/PROOF.md).
The [bilateral paths](../datasets/http-dispatch-v1/PATHS.md) enumerate
every recovered caller, the seven removed path IDs, keyword values,
guard lines and raises. The [HTTPX trace](../datasets/http-dispatch-v1/RESPONSE.md)
follows the explicit mock to the second loop entry and increment.

For example, `test_internal_error` calls the client helper on line 80,
which constructs the client at 37. The default at client.py:210 enters
ExponentialRetry and forwards at retry_options.py:58–65 to the methods
write at 35. The HTTPX failed async caller sends at test_transport.py:184
in base and 257 in head. The partial at transport.py:94 enters the retry
loop. The second iteration calls the delay at 127 and 135 respectively,
reaching retry.py:208 and 223. The successful caller returns at
transport.py:132 and 148. These are static paths under specific version
contracts. They do not predict test failures.

## Evaluation and correctness

The [387-case receipt](../datasets/http-dispatch-v1/first-result.json)
contains 1,839 case and test observations. Draft labels have no independent
human approval. See the [complete ablations, denominators, MRR and MAP](../datasets/http-dispatch-v1/METRICS.md)
for every population and measured engine. There were no lost protected
uncapped selections and no affected-count decrease for any case, pool
or budget. [Individual affected displacements](../datasets/http-dispatch-v1/EXCHANGES.md)
include every swap below K. The stricter evidence gate flags a weaker
Humanize path for `tests/test_time.py::test_date_and_delta` in two
inherited views relative to shipped.

The [independent screen](../datasets/http-dispatch-v1/screen/README.md)
considered 2,589 first-parent pairs across 54 projects. Stage A supplied
four development changes. Its reference-only result was saved before
using those changes. The candidate, ranking, thresholds and operation
rules were frozen before the separate reviewer opened Stage B. Six
blind projects yielded 480 definitions with 72 direct edits. In the
unchanged pool, the combined arm recommended 243 affected, 130
unaffected and 18 uncertain tests. Classified precision was 243/373,
recall 243/243. The four references matched. At ten slots per case,
48/58 classified picks were affected, two picks were uncertain, and
recall was 48/243. There was no gain at any measured budget.

Operation evidence tells a different story. The combined engine
establishes 16 of 18 historical reach or bypass judgments and none
of 8 development or 12 blind judgments on the new projects. Broad
module evidence still dominates. The next [roadmap milestone](BUILD_PLAN.md)
should separate registration and initialization from actual use,
starting with 129 of 130 blind unnecessary recommendations at module
endpoints and the [158 inherited regression negatives](../datasets/http-dispatch-v1/INVENTORY.md).
Do not retune the current holdout.

## Verification and performance

| Local gate | Result |
| --- | --- |
| Full check recorded at PR #168 | 7,789.888 s, 4,785 passed and one Linux-only skip |
| Default four-worker `make check` during development | 2,086.871 s, 4,998 passed and one Linux-only skip |
| Expanded `make check TEST_WORKERS=6` | 1,064.662 s, 5,038 passed and one Linux-only skip, 116 warnings, 92% coverage. The skipped test passed separately on Linux. |
| `make check-fast` | 49.655 s including static checks, 281 focused tests and two smoke evaluations |
| Evaluations and pilot | All 90 historical targets, new evaluation, accuracy audit and pilot passed locally |
| Browser behavior | 333 passed in 382.03 s across Chromium, Firefox and WebKit including phone profiles |
| Canonical UI | 23 visual matches and 72 axe scans with zero reported violations. Thirty scans flagged contrast for manual review. |

The expanded run took 86.33% less elapsed time than the recorded
serial baseline. Test sets, concurrency and background load differed.
The default browser worker cap is now three after timeouts at seven.
The service time limit and all test assertions remain in force.
No human assistive technology study was performed.

The [eight stable digests](../datasets/http-dispatch-v1/COMMANDS.md#deterministic-results)
matched under seeds 11 and 73 and both input orders. The new report
is 4,118,638 bytes, SHA-256
`86287ad00c7bd81b5b1ef3bd5934604dc9134625d365adb9c2f2d25e5999905a`.
The cold reversed check rebuilt all references. Passing replay confirms
the recorded result, including the failed promotion criteria. In fresh
processes the largest median time overheads were 57.276% on python-aioretry
and 21.983% on Riprova, above the 25% and 20% ceilings. Traitlets and
all three additional peak memory checks passed. A [lighter-load repeat](../datasets/http-dispatch-v1/PERFORMANCE.md#diagnostic-follow-up)
met all three time and memory ceilings with identical output hashes.
It leaves the first decision in force.

### What the review caught

An independent pass over the comparison boundary found that seemingly
valid inputs could disagree about the same test, revision or edge.
Three [CLI regression cases](../tests/test_impact_cli.py) initially
accepted a changed test ID, a false mixed-revision label or a substituted
edge ID. They now reject each mutation. [Browser checks](../web/tests/comparison-validation.spec.ts)
also reject conflicting direct edits and inconsistent comparisons of
an engine with itself. The final import check covered 7,740 single-case
exports. Only the offline Python verifier can check these paths against
the captured source.

The [combined engine tests](../tests/test_impact_engine.py) alter source
locations, reverse inputs, add an unrelated file, remove a provider from
one revision and reuse the engine with an unknown response. The
[exclusion controls](../tests/test_http_exits.py) preserve picks in
the presence of competing initialization or registration. The
[ranking tests](../tests/test_impact_metrics.py) separate proof priority
from labels and require the same case, pool and cutoff for any gain.
These checks address specific failure modes. They leave open the
external setup assumptions, the weak inherited witness and the lack
of transfer to the new operation labels.

## Run the demo

Use two terminals at the repository root. On a prepared machine skip
the first command.

```sh
make setup
make dev
```

Open [the dashboard](http://127.0.0.1:5173/), load the demo, change
**Review limit** and open a path. Use **Open changed code** and
**Back to test**. Hidden recommendations remain in the report. In
the second terminal run the following.

```sh
mkdir -p reports
make compare-impact CASE=httpx_retry_sleep REFERENCE=transfer CANDIDATE=combined BUDGET=5 POOL=unchanged FORMAT=json > reports/httpx-comparison.json
make explain-impact CASE=httpx_retry_sleep TEST=tests/test_transport.py::test_async_failed_request ENGINE=combined
make explain-impact CASE=aiohttp_methods TEST=tests/test_client.py::test_additional_params ENGINE=combined
```

Open [the comparison viewer](http://127.0.0.1:5173/?compare), choose
the exported file, and search for `test_async_failed_request`. Compare
ranks, open **Source locations**, then compare the two revisions.
The file stays local. [Full command guide](../datasets/http-dispatch-v1/GUIDE.md)

## Screenshots from the working UI

[Desktop rank limit](../web/tests/quality/baselines/impact-review-limit-desktop-light.png) ·
[Tablet top five](images/http-dispatch/cachetools-tablet.png) ·
[Phone evidence](../web/tests/quality/baselines/impact-evidence-phone-dark.png) ·
[Changed code and return](../web/tests/quality/baselines/impact-changes-desktop-light.png) ·
[Phone mixed revisions](../web/tests/quality/baselines/impact-mixed-phone-dark.png) ·
[Phone comparison](../web/tests/quality/baselines/impact-comparison-phone-light.png)

![Desktop comparison of the synchronous HTTPX failure](images/http-dispatch/httpx-failed-request.png)

The screenshot shows the synchronous counterpart at rank 51 → 2.
The async control above is a different test. The [dashboard walkthrough](DASHBOARD_REVIEW.md)
covers reviewed differences, file limits, canonical environments, mobile
and keyboard behavior. It also explains the authored phone example.

## Suggested review order

1. **Agreement and receipts.** Review `datasets/http-dispatch-v1/RELEASE.md`,
   the screen, driver, source inventory, operation labels, manifest,
   first results and resource trials. These are new files throughout.
2. **Proof boundaries.** Read `scripts/http_flow.py`, `http_contracts.py`,
   `http_setup.py`, the `http_response*.py` files and `http_exits.py`.
   Then inspect the report overlay in `http_dispatch.py`.
3. **Evaluation.** Read `scripts/impact_*.py`, `http_screen.py`,
   `replay_screen_mirrors.py`, `evaluate_http_dispatch.py`,
   `compare_impact.py`, `benchmark_impact.py` and `profile_impact.py`
   alongside the `tests/test_http_*.py` and `tests/test_impact_*.py` controls.
4. **Workspace and import boundary.** Review `web/src/TestsView.tsx`,
   evidence and navigation changes, `ComparisonView.tsx`,
   `comparison.ts`, styles, saved report validation and browser tests.
   Earlier baselines were preserved. New renders use separate names.
5. **Release checks.** Inspect the Makefile, requirements-check.lock
   and CI job split, then the README, architecture, validation, corpus
   and roadmap updates. The historical evaluators remain available
   standalone. All remote release choices remain with the owner.

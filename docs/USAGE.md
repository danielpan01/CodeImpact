# Usage guide

Detailed local setup, demo walkthroughs, GitHub PR analysis, and CLI examples.

[Back to the project overview](../README.md)

## Preview the recorded walkthrough

[Open the interactive demo](https://danielpan01.github.io/CodeImpact/) to explore the three saved reports.
The public site has no analysis backend or upload form. Review choices
stay in your browser.

For a local preview after [setup](../README.md#quick-start), run `make preview-demo` from the
repository root. Open [the walkthrough](http://127.0.0.1:4173/CodeImpact/).
Ctrl-C stops the loopback server. Each example opens a report from the
shipped analyzer. Use `make dev` for live analysis, uploads and PRs.

1. **[Checkout](https://danielpan01.github.io/CodeImpact/?case=checkout)** is the
   authored [checkout service](../src/codeimpact/demo.py). Select
   `test_create_order` in the path. Its original rank is 3. Choose
   **Open changed code** to compare the discount, then **Back to test**
   and **Map this path**. Follow the arrows from the test to `create_order`,
   `checkout` and `discount`. No path was detected for `test_health`.
2. **[RSS filter](https://danielpan01.github.io/CodeImpact/?case=feed)** uses a
   [pinned source pair](../datasets/horizon-v1/screen/horizon_133.json)
   from [loopwerk/django-rss-filter](https://github.com/loopwerk/django-rss-filter/commit/e57fbb7a47815c474c393624d8f67f0951efd137).
   The new `test_entry_without_link` ranks first. The unchanged
   `UtilsTest.test_filter_categories` ranks second. It calls `filter_feed`
   in both revisions. Compare the guard around `fe.link` at lines 94–95
   with the earlier call at line 92. A call alone cannot establish branch
   coverage. **Revisions & MIT notice** lists both commits and the full
   Loopwerk notice.
3. **[Static limit](https://danielpan01.github.io/CodeImpact/?case=lookup)** is an
   [illustrative fixture](../scripts/static_demo.py). Discovery found one
   unchanged test. The analyzer could not resolve the function loaded via
   `import_module` and `getattr`. Check the name and selected attribute in
   `test_standard_rate` manually. A filter can also hide rows, in which
   case the viewer offers **Clear filters**. A missing or invalid recording
   produces **Recording unavailable**. Keep running the full test suite.
4. Return to **Checkout**. In **Review plan** (**Plan** on phones), choose
   the API test, **Flag follow-up** and **Download Markdown**. Review
   decisions stay in this browser when storage is available. **Copy example
   link** shares just the case. The JSON export contains changed source.
   A loopback link works only on a machine serving the same build.

### Build and verify independently

```sh
make demo-static
make verify-demo-static
```

Verification needs the project's Playwright browsers. If absent, run
`(cd web && npm run install:browsers)` once. The second command replays
the existing files without replacing them, then tests the built site
under `/CodeImpact/` on port 4175. The generator reads the pinned capture
as data. The [replay comparison](../scripts/review_report.py) ignores only
finite, nonnegative elapsed time. The browser validates the saved report
and checks the [catalog](../web/walkthrough/catalog.ts) fingerprint before
showing the explanation. If a report changes, review the inputs, evidence,
excerpt lines and copy together before updating a fingerprint.

### Update the public demo

GitHub Pages serves the root of the [dedicated branch](https://github.com/danielpan01/CodeImpact/tree/gh-pages).
The site is a snapshot. A change to the analyzer on `main` does not
update the published examples automatically.

For a new release, build and verify as above. Review the files in
`web/demo-dist/CodeImpact/` and publish only that directory's contents
to the site branch, keeping `.nojekyll` at the root. Include the three
reports, `NOTICE.txt`, `index.html` and the referenced assets. Remove
obsolete build assets when the filenames change. Keep participant files,
local reports and service configuration out of the site. After deployment,
check all three example links on reload and compare the served files
with the verified build.

### One-minute demo

[Play or download the MP4](media/codeimpact/demo.mp4) · [Text version](SHOWCASE.md) · [Captions](media/codeimpact/demo.vtt) · [Project brief](media/codeimpact/CodeImpact.pdf)

The video needs no setup. If your repository viewer shows a file instead
of a player, download it and open it locally. The silent recording uses
cropped views of the static walkthrough with captions and pointer cues.

| Time | Question | Evidence to check |
| --- | --- | --- |
| 0:00–0:18 | Why inspect an unchanged API test? | Rank 3 and a call path in both revisions |
| 0:18–0:30 | Should the order still total 90? | The map and the 10% to 15% source diff |
| 0:30–0:41 | Does the existing RSS test reach the new guard? | Compare the test inputs with the [pinned edit](media/codeimpact/NOTICE.txt) |
| 0:41–0:49 | What can an empty queue hide? | One discovered test uses a dynamic lookup |
| 0:49–1:00 | What does the reviewer hand off? | [One flagged test and two pending tests](media/codeimpact/review-plan.md) |

The minute measures video duration. Developer review time remains unmeasured.

### Product roadmap alongside analyzer development

| Review step | Next decision |
| --- | --- |
| 1. Recorded walkthrough | Inspect the three cases above and the [local checks](VALIDATION.md#recorded-walkthrough). |
| 2. Pull request review | Review the [advisory summary and offline previews](#optional-ci-step). A live fork trial requires an owner-reviewed tool commit. Keep required test jobs intact. |
| 3. Safety | [Review closed](MILESTONE_3_REVIEW.md). Keep the ownership checks, original fallbacks and release vetoes in place. |
| 4. Missed tests | [Four-project review complete](MISSED_TESTS.md). Run `.venv/bin/python -m scripts.evaluate_missed_tests` to compare the two drafts and inspect all four new conditional paths. |
| 5. False alarms | [Review complete](FALSE_POSITIVES.md). Run `.venv/bin/python -m scripts.evaluate_false_positives` to see five historical extras set aside and five possible paths retained. Shipped selection stays unchanged. |
| 6. Transfer | [Review the 24-project comparison](PRODUCT_TRANSFER.md) or run `.venv/bin/python -m scripts.evaluate_product_transfer`. Two repositories share a helper. Keep the [first Meridian result](../datasets/meridian-v1/FRESH.md) separate. A second panel, [Vantage](../datasets/vantage-v1/README.md), has 24 projects. Their labels were sealed before any prediction, and they are development data since [milestone 98](../datasets/metaclass-flow-v1/README.md). Have people review these labels before another panel is drawn. The [release gates](../datasets/meridian-v1/RELEASE.md) still apply. |
| 7. Developer benefit | The [offline study](DEVELOPER_BENEFIT.md) is ready for eight developers. Four timed decisions per person compare source alone with CodeImpact assistance. No participant results or time savings have been measured. |
| 8. Presentation | [Watch the demo and inspect the evidence](SHOWCASE.md). See the [recording checks](VALIDATION.md#product-milestone-8) and [integrated release checks](VALIDATION.md#release-checks-for-product-milestones-7-and-8). [Open the interactive demo](https://danielpan01.github.io/CodeImpact/). |

## Inspect a Meridian decision

Run `make dev` and open [Compare experiments](http://127.0.0.1:5173/?compare).
The [walkthrough](DASHBOARD_REVIEW.md#meridian-comparisons) needs no
study build. Choose **Trace socket call** to inspect a conditional recovery
or **Check default argument** to see a resolved call bypass the edit.
The examples use earlier development changes. Ordinary analyses keep the
shipped engine and contain no draft judgments.

For full local reproduction, use the repository root after `make setup`.
A clean checkout may need time to materialize the earlier offline ladder.

```sh
make evaluate-meridian
make audit-meridian
make review-meridian
make compare-meridian CASE=prism_145 POOL=unchanged BUDGET=3
make explain-meridian CASE=prism_277 TEST=tests/test_jsoncli.py::test_set_value
make compare-meridian CASE=prism_145 BINDINGS=tcp_latency/__init__.py
make inventory-meridian > reports/meridian-inventory.json
make export-meridian-comparison CASE=prism_145 OUTPUT=reports/socket-review.json
```

Choose a new output path on each export. Open that JSON with **Open
comparison**. The viewer accepts the installed study's source and combined
arms against the matching Prism variant. Use `CANDIDATE=source` to omit
conditional paths. The CLI can compare any measured order using
`REFERENCE` and `CANDIDATE`. Choose `POOL=whole_head` or `POOL=unchanged`
and `BUDGET=1`, `3`, `5`, `10` or `all`. The CLI retains out-of-pool
definitions with an explicit status so their exclusion is inspectable.
A search stop identifies missing proof, never a permission to skip.

## Inspect the operation studies

These offline studies explain why a test is added to the review queue,
removed from it or kept. They read captured source as text and start no
project code. Run the first four commands in this order.

```sh
make evaluate-operation-reach
make evaluate-path-closure
make decision-ledger
make explain-decision CASE=meridian_159 TEST=tests/test_smoke.py::test_generate_api_requires_url_or_path BUDGET=5
make why-vantage CASE=vantage_110 TEST=tests/test_api.py::test_iterformats
```

For a recovered call, ask for `CASE=meridian_232` and
`TEST=tests/test_generic.py::TestDecorators.test_log_on_error_w_trace_stack`.
The answer names the reach proof and the rank in each new order.

The test in the `explain-decision` example calls a code generator without
a URL and without a path. The function raises on its argument check,
before the edited call. The command prints the rank before and after, the
first open obligation, the inherited path, any new proof and the changed
code of both revisions. An open obligation is never a permission to skip
a test. `BUDGET` is optional and defaults to 5.

`make decision-ledger` builds the rows, derives them a second time with
another hash seed and stops at the first difference.

| Command | What it does |
| --- | --- |
| `make evaluate-operation-reach` | Adds tests with an accepted reach proof to the milestone 94 order, compares the receipt and recounts every total. |
| `make evaluate-path-closure` | Builds every arm with withdrawals and orderings, recounts it and writes the proofs to `reports/operation_facts.json`. |
| `make verify-operation-reach`, `make verify-path-closure` | Run the focused tests, then repeat the evaluation with two hash seeds and both file orders. |
| `make decision-ledger` | Builds one row per test and change, derives all of them again, compares them with the receipt and prints a summary. |
| `make explain-decision CASE= TEST= BUDGET=` | Explains one row of the ledger, with source from both revisions. |
| `make policy-study` | Compares seven fixed policies at every budget and writes `reports/policy_study.md`. |
| `make development-audit` | Checks the sensitivity tables: related projects, uncertain labels, each kind of evidence alone. |
| `make scenarios-smoke` | Checks a small set of rewritten changes, then about 1,000 authored scenarios. |
| `make scenarios-full` | Runs both campaigns within a time limit. The scenarios resume where a stopped run ended, and end with an error while the producer still makes a [known wrong claim](../datasets/operation-reach-v1/LIMITS.md). |
| `make corruption-audit` | Changes one thing in valid proof records or their programs and lists what the checkers accept. |
| `make check-vantage-source` | Checks the sealed captures of the new projects without opening a label. |
| `make label-pack-vantage` | Prints a blank sheet for a human reviewer. With `CASE=` it prints the source of one change. Neither shows a label. |
| `make replay-vantage` | Repeats the sealed prediction in eight process states and compares the bytes. |
| `make compare-vantage` | Joins the labels and writes tables to `reports/vantage-v1/result`. It never replaces a result. |
| `make why-vantage CASE= TEST=` | Explains one test of the new projects from the journal and pinned source. |
| `make evaluate-metaclass-flow` | Follows classes that a project metaclass builds, on the history and the opened Vantage panel, compares the receipt and recounts every total. |
| `make verify-metaclass-flow` | Runs the focused tests, then repeats that evaluation with two hash seeds and both file orders. |
| `make metaclass-scenarios`, `make metaclass-scenarios-smoke` | Ask producer and checkers about 8,050 or 200 generated programs with a metaclass and compare the answers with a model. |
| `make evaluate-protection-resolution` | Asks which tests nothing but an old doubt about the runner configuration keeps, withdraws those with a proof that two implementations confirm, and recounts every total. Offline, in a separate order. |
| `make verify-protection-resolution` | Runs the focused tests, then repeats that evaluation with two hash seeds and both file orders. |
| `make evaluate-cross-file-state` | Asks for every avoidance proof whether the other files of a pytest run leave the state alone that the proof reads, returns older withdrawals without that evidence, and recounts every total. Offline, in a separate order. |
| `make verify-cross-file-state` | Runs the focused tests, then repeats that evaluation with two hash seeds and both file orders. |
| `make evaluate-proof-obligations` | Materializes the protected-decision inventory and recounts changes independently. |
| `make verify-proof-obligations` | Reconstructs earlier decisions before releasing any code protection. |
| `make verify-isolation-guard` | Repeats the two sealed generated campaigns. |
| `make evaluate-compass` | Builds the development comparison in `reports/compass/report.json` and checks the counts independently. |
| `make verify-compass` | Checks the reverse order and alternative seed against the frozen report hash. |
| `make check-compass-source` | Checks the prospective selection, sources and admitting draft without running inference. |
| `make verify-compass-fresh` | Replays the optimized method on the frozen first sample and compares every decision and proof. |
| `make verify-compass-runtime` | Compares all cold and prepared operation claims, including refusals, over 584 development changes. |
| `make profile-compass` | Profiles five prior workloads. See the [study](../datasets/compass-v1/README.md) for limits and timing boundaries. |
| `make benchmark-operation` | Times the method on the inherited workloads and keeps every sample in the folder `OUTPUT`. Use a quiet machine. |
| `make verify-operation-resources` | Computes the times again from that folder and repeats one process for each arm. |
| `make verify-relay-compatibility test-relay` | Check predecessor pins including the 3.12.16 repairs and run focused Relay tests. |
| `make evaluate-relay verify-relay recount-relay` | Materialize 596 development cases, compare a reverse replay, recheck claims and recount every arm. |
| `make check-relay-source` | Authenticate the source panel and admitting draft without inference. |
| `make verify-relay-fresh recount-relay-fresh` | Replay successful first observations and independently recount both drafts. Recorded failures remain in the inventory. |
| `make verify-relay-regressions verify-relay-runtime` | Rebuild the generated campaigns and compare operation responses across workers, file orders and seeds. |
| `make verify-relay-resources` | Authenticate the saved diagnostic workload journal. Use `make benchmark-relay OUTPUT=reports/relay/local.jsonl` for a new exclusive diagnostic journal and `make profile-relay` for a detailed profile. |
| `make benchmark-relay-rotation`, `make verify-relay-rotation` | On a qualifying quiet host, run the inherited full three-workload schedule and verify its journal. Supply a new `OUTPUT` directory for measurement, then the same directory for verification. |
| `make compare-relay` | Compare authenticated development and prospective reports without changing production. |
| `make verify-relay-release` | Run the combined [offline workflow](../datasets/relay-v1/README.md) sequentially, including the expensive replays. |

Each study has focused tests: `make test-operation-reach`,
`make test-path-closure`, `make test-decision-ledger`,
`make test-scenarios`, `make test-vantage`, `make test-metaclass-flow`,
`make test-protection-resolution`, `make test-cross-file-state` and
`make test-benchmark-operation`. Reports go to the ignored `reports/`
folder and are not meant for publication. `make check` runs the tests but
none of the evaluations.

## Follow a Prism proof

With `make dev` running, open [Compare experiments](http://127.0.0.1:5173/?compare).
Use **Open comparison** with `web/tests/prism-call.json` or
`web/tests/prism-cut.json`. Both are small, real offline exports. No study
reconstruction is needed for these two examples. Keep the full test suite
as the merge gate.

To reproduce locally from pinned sources, use a new destination each time.
The first run may take several minutes as it verifies previous studies.

```sh
make evaluate-prism
make export-prism-comparison CASE=horizon_297 OUTPUT=reports/console.json
make export-prism-comparison CASE=horizon_088 CANDIDATE=source BUDGET=5 OUTPUT=reports/bypass.json
make explain-prism CASE=horizon_007 TEST=tests/test_dmr_methods.py::test_invalid_license_plate BINDINGS=tests/test_dmr_methods.py
make compare-prism CASE=horizon_082
```

The first export follows a pytest parameter through a returned helper and
a conditional console launch. The second shows why an original route was
withdrawn. The explanation includes ordered import writes and their source
owners. The final command reports a duplicate identity with no predictions.
For exact research commands see [Prism](../datasets/prism-v1/README.md).

## Investigate an offline recommendation

Run `make dev` and open [Compare experiments](http://127.0.0.1:5173/?compare).
Choose **Investigate rates** for the seven-test authored example. Under
**Recovered** select the express rate, follow the returned callable and
switch between revisions. Open the changed expression and press Escape
to return. Compare **Removed** and **Unaffected picks** to see why a
fallback can survive. The experiment viewer processes the file locally.

For a recorded offline comparison, run these commands from the root.
Use a new export filename each time.

```sh
make evaluate-atlas
make explain-atlas CASE=safe_register CANDIDATE=conditional TEST='tests/test_examples.py::test_bottle'
make export-atlas-comparison CASE=safe_register CANDIDATE=conditional OUTPUT=reports/registration.json
```

Import that file in the comparison tab. The test module also imports
a Flask example. Inspect the driver assumptions and the registration
lookup on line 36. This trace supplies no proof of request delivery.
See [replay and review commands](../datasets/atlas-v1/README.md) for a
withdrawal, an unresolved test, and the release vetoes. Offline engines
do not run on ordinary PR analyses.

## Start the application

Prerequisites: Python 3.12+, Node 24, npm, Git. After installing dependencies with `make setup`, start from the repository root:

```sh
make dev
```

Open **http://127.0.0.1:5173**. API documentation: **http://127.0.0.1:8000/docs**.
Keep the terminal open; Ctrl-C stops both services. Ports 5173 and 8000 must be free.
This local server is not a phone-accessible deployment.

If another app uses port 8000, run `CODEIMPACT_API_PORT=8001 make dev` instead.
`CODEIMPACT_WEB_PORT` changes the website port. The website's API reference link and
proxy follow these settings. Restart `make dev` after backend changes. If refreshed
pages still show old controls, restart the frontend too; a running Vite process can
retain old compiled modules in this local environment. Browser tests
start their own servers on ports 8002, 8003 and 5174; those ports must be free.

For a fresh checkout, install the pinned dependencies first:

```sh
make setup
make check
cd web
npm run install:browsers
npm run test:e2e
cd ..
make dev
```

Ensure `python3` selects Python 3.12 or newer before running `make setup`. The checked-in baseline uses Python 3.12 and Node 24.

## Inspect lifecycle evidence

Run `make dev`, then visit [the comparison workspace](http://127.0.0.1:5173/?compare)
and choose **Explore example**. The example is local, authored and read-only.
[Follow the walkthrough](WALKTHROUGH.md) or use an actual sealed research
comparison. The following commands need the local Python environment and
an unused output name. They do not need credentials or network access.

```sh
make compare-lifecycle-flow CASE=sem_head BUDGET=5
make explain-lifecycle-flow CASE=sem_head TEST=tests/test_iterable.py::IterableTests.test_match_iterable_HEAD
make explain-lifecycle-flow CASE=sem_head TEST=tests/test_basic.py::PampyBasicTests.test_match
make export-lifecycle-comparison CASE=sem_head OUTPUT=matcher.json
make export-lifecycle-comparison CASE=sem_collection REFERENCE=source CANDIDATE=combined OUTPUT=controller.json
```

Choose **Open comparison** and select `matcher.json`. With the budget at
**All**, inspect the first added sentinel caller, then a removed basic test.
Expand the original dependency, compare **Base** and **Head** and open a
linked location. Check `test_match_iterable_with_tuples` separately. The
source review disputes the frozen judgment because the test can invoke
other methods dynamically. Open `controller.json` to inspect the external
driver requirement. Check the worker options on `test_bug_75`. A skipped
zero-worker row supplies no witness.

The default comparison is `semantic` against `combined` in the `unchanged`
pool, uncapped. Set `POOL=whole_head` to include direct edits. Set `BUDGET`
to `1`, `3`, `5`, `10` or `all`. Choose the head population first.
Changing the visible budget preserves the complete imported orders.
A displacement can still be selected at a larger budget.

After `make evaluate-lifecycle-flow`, add `MATERIALIZED=1` to the export,
compare or explain command to require the pinned local report. Otherwise
the command checks the full receipt chain. Comparison files can contain draft labels, source
locations and short excerpts. Treat them as project data. The browser
validates internal consistency locally and cannot prove authentic provenance
from uploaded metadata. Use the [offline checks](../datasets/lifecycle-flow-v1/README.md)
to reproduce the measurements. See the
[comparison guide](DASHBOARD_REVIEW.md#lifecycle-comparison) for navigation.


## Compare two offline recommendations

From the repository root with dependencies installed, choose unused
output names. The exporter verifies the receipts without a full rerun.

```sh
make export-semantic-comparison CASE=aiohttp_methods REFERENCE=receivers CANDIDATE=combined OUTPUT=retry.json
make export-semantic-comparison CASE=recv_nested OUTPUT=nested.json
make dev
```

Open [the local comparison](http://127.0.0.1:5173/?compare). Choose
**Open comparison** and select `retry.json`. Choose **All**, then
**Recovered**. Expand `test_add_trace_request_ctx` to follow the
client constructor to line 35 and read the dependency assumption.
Try budget **10**. Both new callers rank later. Open `nested.json`,
choose **All**, then **Removed**. The old path is preserved beside
the caught exception. Use **Back to test** to return to the row.
The files stay in the browser. They contain paths and draft judgments.

```sh
make compare-semantic-flow CASE=recv_nested POOL=unchanged BUDGET=3
make explain-semantic-flow CASE=recv_nested TEST=tests/test_parser.py::TestParser.test_is_valid_wrong
make audit-semantic-flow
```

[Review guide and screenshots](DASHBOARD_REVIEW.md#semantic-review-screenshots)
· [What the numbers mean](../datasets/semantic-flow-v1/METRICS.md).
This workspace does not enable the experimental rules in ordinary analysis.

## Run the built local pilot

Follow [DEPLOYMENT.md](DEPLOYMENT.md) to set `CODEIMPACT_ACCESS_KEY` and run
`make serve` on port 8080. It serves the production dashboard and API together.
Enter the shared **Pilot access key** before uploading snapshots or analyzing a
public PR. **Load demo** remains public. The key stays only in this page's memory;
**Clear key** removes it and a reload asks for it again. It is separate from the
optional server-side GitHub token. After an access error, enter the correct key and
retry the same input. Browser exports never include the key.

Busy/rate-limited requests should be retried after the server's delay. A time or
memory limit needs a smaller snapshot. Interrupted analyses are cancelled; there
is no saved job or report URL. The default service allows two active analyses and
30 requests per minute, with explicit worker budgets. `make verify-pilot` checks
the built service on loopback. This service is separate from the
[public walkthrough](#preview-the-recorded-walkthrough).

## Try the demo

1. Choose **Load demo** on the initial input screen. The checkout demo changes
   `discount(total)` from 10% to 15%. Successful analyses open **Tests** and collapse
   the input form; **New analysis** offers PR analysis, snapshot upload, saved reports and the demo.
2. Select `test_create_order`. Its reason and dependency trail appear in the evidence
   inspector: `test_create_order → create_order → checkout → discount`.
   Priorities (82, 72 and 62 for this demo) are heuristics, not failure probabilities.
3. On phones and tablets, selecting a test opens a full-width evidence pane. Use
   **Back to results** or Escape to return, or **View evidence** to reopen the current
   selection. Map, Tests and Changes remain accessible above the pane.
4. Choose **Open changed code**. **Changes** shows `discount` before and after with
   source line numbers, side by side on wider screens and stacked on phones. The test
   explanation is retained; reopen **View evidence** on small screens to see it.
   Dependencies visibly distinguish **Before only**, **After only**, **Both revisions**
   and **Mixed revisions**. Expand **Before**/**After** evidence for source locations.
5. Switch between **Tests**, **Map**, and **Changes** without losing the selected test
   or expanded evidence. Selecting a changed symbol directly replaces the inspector
   with that symbol's own details. **Changed files & symbols** expands/collapses file
   navigation; added, modified and removed symbols have text labels.
6. Choose **Focus path in Map** in the evidence inspector (or **Focus path** in Map).
   Focus shows only the exact recorded path, including any module fallback. Use
   **Jump to path symbol** to center a step at readable scale, **Inspect test** to
   return to its explanation, and **Fit view** to see the entire path. Pan/zoom
   persists across view switches. **Reset map** clears graph search/module/focus
   settings and fits the overview; it retains the selected symbol.
   In the overview, use symbol search, **Module dependencies**, pan and zoom to
   inspect the broader graph. Arrows point from caller to dependency; solid edges
   are resolved calls and dashed edges are conservative fallback. The initial zoom
   favors readable nodes; Fit view provides an overview, which can be dense on large
   reports. Nodes can be selected using Enter or Space as well as a pointer.
7. Export the report. The disclosure beside **Export report** reminds you that it
   contains source. If no tests are recommended, **Review changed code** opens Changes;
   an empty list does not establish that omitted tests are safe.
8. Switch light/dark appearance with the sun/moon header control. It follows your
   device until you choose a theme, then saves that preference locally and synchronizes
   it across open tabs. If storage is unavailable, switching still works for the
   current page. Reports, filters, expanded evidence and graph position stay intact.

**Tests** initially retains the analyzer's order and scores. **Review limit** cuts
the original order before search, filtering or sorting. **Search tests** matches
test and file names, ignoring case and surrounding spaces. All words must match.
The evidence filters include **Resolved calls**, **Fixture dependencies**,
**Conservative fallback**, **Test changed** and **Other explanation**.
Counts describe the selected review limit. Use **All ranks** to expand it.
**Sort tests** offers analysis order, test name, file name or ascending priority.
Name and file sorts use deterministic code-point ordering and full-symbol tie breakers.
Row numbers retain the original analysis rank. **Reset tests** restores the full list
and original order. A hidden selection keeps its evidence; **Show selected test**
resets the controls and focuses that row. Controls persist across views and reset
when a new analysis loads. Exports always contain every original recommendation.

Changed code uses lightweight Python syntax coloring over the bounded, escaped
preview; malformed source stays visible. It does not execute or parse source in the
browser. Both themes use local system fonts, labeled revision colors and visible
keyboard focus. Reduced-motion preferences disable transitions. On phones/tablets,
primary review controls have at least 44-pixel touch targets. Escape dismisses a
reopened analysis form or evidence pane and restores focus to the relevant control.
The browser can retain appearance and report-specific Review plan decisions.
Keep the exported JSON to reopen the report later. Choose **New analysis → Open
saved report** for a local schema 2.0 or 2.1 file up to 96 MiB. Matching saved
decisions resume in the same browser. An unsupported or damaged file leaves
the current report available. The JSON includes captured source.

Loading announces the active operation without estimating completion. A failure
clears stale results and focuses a message with recovery actions. **Edit PR URL** or
**Choose a snapshot** returns focus to the input. **Retry GitHub PR** repeats the
submitted URL; **Retry snapshots** resends the same parsed input held in memory;
**Retry demo** reloads the demo. Invalid JSON requires choosing a valid snapshot
pair. Rate-limit responses retain the API's explanation; follow that guidance before
retrying. No automatic retry or browser persistence of uploaded source is added.

Current captures: [light Tests](media/milestone3-light-tests.png),
[dark Tests](media/milestone3-dark-tests.png), [focused Map](media/milestone3-dark-map.png),
[changed code](media/milestone3-dark-changes.png),
[phone evidence](media/milestone3-mobile-evidence.png).

To inspect a deleted function and a mixed path, choose **New analysis → Analyze snapshots** to upload
[`tests/fixtures/mixed-revisions.json`](../tests/fixtures/mixed-revisions.json). Select
**Tests → test_g → Open changed code**. The before panel shows `a.py::f`; the after
panel identifies the present but empty file. The explanation says **Mixed revisions**:
`test_g → g` exists only after, while `g → f` exists only before. Neither revision
contains that entire shown path. This is a conservative estimate, not an executable
call sequence from one revision. **New analysis → Load demo** restores the original example.

**Report schema 2.0 and 2.1 exports contain complete before/after source for files with
semantic changes**, including content beyond the displayed preview. Source is stored
once per file per revision, never once per symbol. Previews show at most 120 lines,
12,000 characters and 500 characters per line, with visible truncation notices.
Only the exact analyzed snapshots are used. Definitions include decorators; absent
files, empty files and parse failures have distinct displays. Source renders as text.
Old 1.0 reports require re-analysis from snapshots; update API and dashboard together.
Snapshot upload input is unchanged. See [the report contract](ARCHITECTURE.md#report-20-and-21-contracts).

The displayed timing is measured for that request. It is not a benchmark claim.

## Analyze a public GitHub PR

1. Open **New analysis** if a report is loaded. Paste an exact `https://github.com/owner/repo/pull/number` URL into **Analyze a
   GitHub pull request**, then press Enter or **Analyze PR**.
2. Try [MarkupSafe PR #469](https://github.com/pallets/markupsafe/pull/469), the small
   public PR checked for this milestone. It changes `escape` in Python source.
3. Expand **Exact analyzed revisions**. The before snapshot is the merge base;
   the after snapshot is the pinned PR head. The target branch SHA is also recorded.
4. Use **Tests → Open changed code** to inspect a recommendation's changed endpoint
   and its before/after source. **Changes** also lists changed symbols by file.
   Use search to find `escape` in the map. The graph may be large; zoom or filter it.
5. Export the JSON report to retain the revision metadata, source and typed evidence.
   A later submission reads
   the PR's current revisions again, so it may legitimately produce a different report.

The server downloads complete Python snapshots within the supported scope, including
unchanged callers and tests. It never executes, imports, checks out or installs the
downloaded code. Public fork PRs are supported. Private repositories are rejected.

No token is required. Anonymous GitHub limits can be exhausted by repeated analyses;
the app displays a retry message instead of returning a partial report. An optional
`CODEIMPACT_GITHUB_TOKEN` may be supplied through the **server's environment** before
starting it. Keep it out of browser settings, URLs, source control and chat. Do not
prefix it with `VITE_`. The launcher does not automatically load `.env` files.

Limits per revision: 300 Python files, 200,000 bytes per file, 2,000,000 source bytes.
Truncated or oversized listings fail explicitly. Symlinks, submodules and Python
files in `.venv`, `venv`, `node_modules`, `vendor` or `.git` are skipped with warnings.
Non-UTF-8 Python files are rejected. Other languages are outside the analysis scope.
See [network bounds and failure behavior](ARCHITECTURE.md#public-github-ingestion).

The equivalent API request, through the running website proxy:

```sh
mkdir -p reports
curl --fail-with-body http://127.0.0.1:5173/api/github/pr \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://github.com/pallets/markupsafe/pull/469"}' \
  > reports/github-pr.json
```

## Analyze a real local pull-request branch

CodeImpact reads committed Git objects without switching branches or executing code.
It compares the merge base of `base` and `head` with `head`, matching PR-style scope.
Uncommitted working-tree changes are not included.

```sh
mkdir -p reports
.venv/bin/codeimpact --repo /absolute/path/to/python-repo \
  --base main --head feature-branch > reports/impact.json

# Export input for the dashboard's Analyze snapshots button:
.venv/bin/codeimpact --repo /absolute/path/to/python-repo \
  --base main --head feature-branch --snapshots > reports/snapshots.json

# A self-contained example without a Git history:
.venv/bin/codeimpact --demo --snapshots > reports/demo-snapshots.json
```

Snapshot input:

```json
{
  "label": "My change",
  "base": {"files": {"app.py": "def price(): return 10\n"}},
  "head": {"files": {"app.py": "def price(): return 15\n"}}
}
```


## Verify a saved local report

A report contains the changed files. It can omit unchanged source needed to
reconstruct a call. Save the corresponding inputs too if you expect to
verify the entire queue later. These commands use the production engine.
Use new paths for shell redirection to avoid replacing earlier reviews.

```sh
mkdir -p reports
.venv/bin/codeimpact --demo --snapshots > reports/checkout-pair.json
.venv/bin/codeimpact --demo > reports/checkout-report.json
.venv/bin/python -m scripts.review_report --snapshots reports/checkout-pair.json \
  --report reports/checkout-report.json --test tests/test_api.py::test_create_order
.venv/bin/python -m scripts.review_report --demo --json
make review-demo
```

For local history replace `--demo` in the first two commands with
`--repo /path/to/project --base MAIN_SHA --head FEATURE_SHA`. Keep both
commit identities stable. With just `--snapshots`, review the supplied pair.
With `--report`, verify that the saved local CLI result matches a fresh
bounded worker reconstruction. A report alone only suffices when every
file is present. The comparison ignores elapsed time after checking
that it is finite and nonnegative. No other difference is accepted.
A snapshot pair cannot establish repository identity or Git tree-specific
vendor evidence. A PR envelope or a mismatch requires returning to the
original source and analysis settings.

Markdown shows original ranks, reasons, paths and diagnostics. JSON
`codeimpact-review-v1` also includes each selected edge's full evidence.
The browser's [selection export](DASHBOARD_REVIEW.md#horizon-review-guide)
captures a separate filtered review task. Neither command runs tests.

The local file reader accepts regular UTF-8 JSON files up to 8 MiB,
32 levels and 250,000 container starts and separators. It refuses duplicate
keys and final symlinks. Snapshot, worker, CPU and memory limits still
apply. Exit status 0 denotes success, 2 invalid or unsupported inputs
or an unknown recommendation, 3 an unavailable file, worker or exhausted
worker budget, and 4 a completed replay that differs from the report.
Keep files containing source private.

## Investigate a Horizon decision

Use the [read-only guide](DASHBOARD_REVIEW.md#horizon-review-guide) for the
bundled demonstrations. These need neither new measurements nor GitHub
access. For a local study replay and detailed inspection run

```sh
make evaluate-horizon
make explain-horizon CASE=atlas_inject TEST=tests/test_injector.py::test_context
make compare-horizon CASE=atlas_freezer REFERENCE=atlas CANDIDATE=combined BUDGET=3
make withdrawals-horizon > reports/withdrawals.json
make inventory-horizon > reports/review-inventory.json
make export-horizon-comparison CASE=atlas_keys OUTPUT=reports/keys-comparison.json
```

The first reconstruction can be long on a clean checkout. Open the
comparison file at [Compare experiments](http://127.0.0.1:5173/?compare).
Select **Removed** and inspect **All bypassed operations**. The JSON
inventory retains every test, all original ranks, labels, earlier
witnesses where available, Horizon claims and bounded alternatives.
Each decision layer is named independently of which two orders you
choose to compare. The previous witness belongs to Safe Runner.
The labels are source drafts. Set `POOL=whole_head` to include direct
edits, or use the default `unchanged`. Cutoffs are 1, 3, 5, 10 or
`all`. An ID removed by a cutoff still has a full rank.

## Review a sample without predictions

The Horizon source pack can be read independently of the analyzer.
The first command shows the operation, source ranges and draft judgments.
Use the blind pack when you want to make your own assessment before
reading the existing labels.

```sh
.venv/bin/python -m scripts.horizon_screen --read horizon_005
.venv/bin/python -m scripts.horizon_screen --blind horizon_005 > reports/blind.json
.venv/bin/python -m scripts.horizon_screen --human-worksheet > reports/worksheet.json
```

Keep completed notes separate from the original records. No human
adjudication is recorded in this sample. To view the experimental
rejection separately from the successful analytical replay, run
`make review-horizon`. The stricter
`.venv/bin/python -m scripts.review_horizon --require-safe` exits
1 because the authored examples contradict the frozen claims.

### Optional CI step

The [GitHub Actions template](examples/pr-summary/advisory.yml) lives outside
`.github/workflows`. It is inactive and has only been tested locally.
It proposes tests to **review**. Run the full suite on every change.

#### Preview the review offline

After [setup](../README.md#quick-start), run these commands from CodeImpact.
They need no GitHub access. The previews have no real commit IDs, so they
omit source links.

```sh
.venv/bin/python -m scripts.pr_summary --preview normal
.venv/bin/python -m scripts.pr_summary --preview empty
.venv/bin/python -m scripts.pr_summary --preview adversarial
.venv/bin/pytest --no-cov tests/test_pr_summary.py
```

Inspect the [checkout paths](examples/pr-summary/normal.md), the
[empty queue](examples/pr-summary/empty.md) and a
[filename with Markdown and hidden characters](examples/pr-summary/adversarial.md).
The tests also use temporary runner files and a simulated GitHub API.

#### What appears on a PR

In the example job, `python -I -B -m scripts.pr_summary --github` appends
Markdown to the runner's [step summary](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#adding-a-job-summary).
The [adapter](../scripts/pr_summary.py) checks the event name, action, public
repository, PR number, target and actual head against the runner and the
GitHub API. It checks the PR again after downloading the inputs. It ignores
branch names, event URLs and the [synthetic merge SHA](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request).

The two [commit comparisons](https://docs.github.com/en/rest/commits/commits#compare-two-commits)
must agree on a merge base and confirm each endpoint as the base of its own
comparison. The reader fetches complete supported Python snapshots at that
merge base and the event head, including a public fork's head. It verifies
commit, tree and blob identities. No local target checkout or history is
needed. An inaccessible fork, missing history or disagreement yields an
unavailable review. A later push needs its own review.

The isolated worker uses the shipped analyzer. The summary counts direct
test edits separately and shows at most three unchanged head tests in
production order. A first row at rank 2 means an earlier recommendation
was filtered out. Follow **Head test** and the **target** link to inspect
the exact lines. Removed targets link to the merge base. A conservative
import path needs manual inspection. A mixed path spans revisions and may
never have executed. Empty results distinguish missing tests, no detected
edit and no supported dependency.

To reproduce from an existing local object store, use the CLI command in
the summary with both commits and complete history. A shallow clone may
give an incorrect or missing merge base. Compare `git -C /path/to/repo
merge-base --all BASE_SHA HEAD_SHA` with the recorded merge base first.
The CLI JSON includes source. Keep it local.

| Exit | Meaning |
| --- | --- |
| 0 | Review completed, including a valid empty queue. |
| 2 | Invalid event, changed PR, incomplete tree or unsupported inputs. Inspect manually. |
| 3 | Public access denied, throttling, network failure, inconsistent API data, worker failure or summary write failure. Check the optional job before retrying. |

Failed analysis writes **Review unavailable** with a bounded reason when
the summary file is writable. The tool never prints raw errors, source or
PR descriptions. The summary can reveal symbol names, paths and public
commit IDs. It is limited to 32 KiB. Long labels and paths may be shortened.
The [existing GitHub limits](ARCHITECTURE.md#public-github-ingestion)
apply, including 300 Python files per side and a 60-second import deadline.
No authentication is used. Anonymous API quotas can run out sooner.

#### Owner-only fork trial

1. Review the [workflow security guidance](https://docs.github.com/en/actions/reference/security/secure-use)
   and the tool code. Once a reviewed public CodeImpact commit contains
   the adapter, replace `REPLACE_WITH_REVIEWED_CODEIMPACT_COMMIT` in your
   copy with its verified 40-character SHA. The template rejects the
   placeholder. Verify the commit belongs to the trusted project.
2. Inspect the [hash-locked wheels](examples/pr-summary/linux.lock) for
   CPython 3.12 on Linux x86-64. The example uses a fresh GitHub-hosted
   Ubuntu runner, fetches only trusted tool files and installs binary
   dependencies into a fresh environment. It uses no third-party actions,
   tokens, secrets, caches or artifacts. Keep `permissions: {}`.
3. Only if you choose to run a trial, copy the reviewed template to a
   separate workflow in a small public test project. Keep it optional.
   Leave all required jobs and branch protections unchanged. Review any
   proposed workflow changes before approving a fork run. Never switch to
   `pull_request_target` or run a contributor's installer.
4. From a public fork, change a Python helper with an unchanged test.
   Advance the base separately. Compare the summary's three SHAs and
   test paths to the local CLI. Then delete the helper and verify that
   the removed symbol links to the earlier file. Push another revision
   and confirm the new run uses the new head. Check that no PR comment,
   upload or test selection occurred. Record failures and remove the
   optional trial workflow when finished.

#### Existing snapshot-only step

In an existing trusted CodeImpact checkout with its pinned tooling
already set up, this job step checks a pair of explicitly supplied local
snapshots. `inputs/change.json` must already exist in that checkout.
Use the example only with the trusted analysis tool and workflow. Never
run a pull request's setup scripts to obtain the inputs.

```yaml
- name: Build a local review for the supplied snapshots
  run: |
    mkdir -p reports
    .venv/bin/python -m scripts.review_report --snapshots inputs/change.json > reports/review.md
```

This writes only to the runner filesystem. Preserve the ordinary test
steps and review sensitive material before sharing any report.


# Usage guide

Detailed local setup, demo walkthroughs, GitHub PR analysis, and CLI examples.

[Back to the project overview](../README.md)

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
the built service on loopback. Live hosting is deferred; these instructions do not
create a phone-accessible website.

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


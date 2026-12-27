# CodeImpact

**Review a Python change. See which tests depend on it and why.**

When a helper changes, an unchanged test may still rely on it through a fixture,
an alias or a deleted function. CodeImpact compares two Python snapshots and
ranks tests for a developer reviewing a pull request. Select any test to see
the dependency path and the exact source locations behind it.

[Quick start](#quick-start) · [Usage](docs/USAGE.md) · [Architecture](docs/ARCHITECTURE.md) · [Validation](docs/VALIDATION.md) · [Five-minute demo](docs/ATLAS_PORTFOLIO.md) · [Case study](docs/ATLAS_CASE_STUDY.md)

![Tests and dependency evidence in CodeImpact](docs/screenshots/atlas/02-tests.png)

## Quick start

Use Python 3.12, Node.js 24, npm, Git and Make. Run these from a clean local clone.

```sh
make setup
make dev
```

Open [the dashboard](http://127.0.0.1:5173), choose **Load demo** and select
`test_create_order`. Follow the calls through `create_order` and `checkout`
to `discount`. Open the changed code, then return to the test. Use **Map**
to inspect the same path in context. [API docs](http://127.0.0.1:8000/docs)
are available while the server runs. Ctrl-C stops both processes.

For an offline comparison, open [Compare experiments](http://127.0.0.1:5173/?compare)
and choose **Investigate rates**. Compare a recovered recommendation
with a guarded bypass, switch the review budget and open the exact
expression on each side. This local illustration needs no GitHub access.

### Review a change

- **Public GitHub PR** — Paste a URL such as [MarkupSafe #469](https://github.com/pallets/markupsafe/pull/469)
  in **New analysis**. The server reads the merge base and head at pinned
  revisions. GitHub rate limits apply.
- **Local commits** — Run the CLI below from the CodeImpact root, replacing
  the repository and refs. Open the resulting JSON as a saved report.
  The comparison uses the merge base and committed head. It excludes
  uncommitted changes.
- **Two snapshots** — Upload the supported JSON pair. The [usage guide](docs/USAGE.md)
  shows how to produce one and explains what leaves the browser.

```sh
mkdir -p reports
.venv/bin/codeimpact --repo /path/to/python-project \
  --base main --head feature-branch > reports/impact.json
```

## How to read a recommendation

A direct edit identifies a changed test. A resolved path links source calls
or fixture requests. A conservative path records a possible module or import
dependency. The inspector shows which edges exist before and after the change.
A path using edges from different revisions may never have existed in a single
revision. Scores order the review queue. **An omitted test is never guaranteed
safe to skip.** Keep the full test suite as a merge gate.

Switch to **Trace view** for the assumptions behind a path. Filtering
keeps the original rank. A test outside the budget can still be recommended.

<details>
<summary>See the desktop and mobile workspaces</summary>

| Production review | Read-only research comparison |
| --- | --- |
| ![Load a change](docs/screenshots/atlas/01-entry.png) | ![Compare the two engine orders](docs/screenshots/atlas/08-comparison.png) |
| ![Review the evidence](docs/screenshots/atlas/04-evidence.png) | ![Follow each transition](docs/screenshots/atlas/09-timeline.png) |
| ![Inspect the changed source](docs/screenshots/atlas/06-source.png) | ![Read the bypass](docs/screenshots/atlas/10-bypass.png) |
| ![Focus a graph path](docs/screenshots/atlas/05-map.png) | ![Investigate a remaining miss](docs/screenshots/atlas/11-missed.png) |

<img alt="Phone review queue" src="docs/screenshots/atlas/15-mobile-queue.png" width="260">
<img alt="Phone investigation" src="docs/screenshots/atlas/16-mobile-investigation.png" width="260">

[Full gallery and keyboard walkthrough](docs/DASHBOARD_REVIEW.md#atlas-gallery)

</details>

## Engineering and validation

The Python analyzer indexes syntax and scoped bindings in each revision,
then combines caller-to-dependency edges with stable IDs. Deleted definitions
remain available as evidence. FastAPI serves the stateless API. A React and
TypeScript dashboard displays the graph, source, diagnostics and ranked tests.

```mermaid
flowchart LR
    A[PR or snapshot pair] --> B[Base syntax and bindings]
    A --> C[Head syntax and bindings]
    B --> D[Changed definitions and directed edges]
    C --> D
    D --> E[Reverse search for affected tests]
    E --> F[Ranked review with source evidence]
    F -. frozen comparison only .-> G[Offline research workspace]
```

Analysis treats target code as data. It never checks out, imports, installs
or runs the analyzed project. The local app supports public GitHub input
and bounded snapshots. Private-repository authorization and live hosting
are outside the current release. Dynamic dispatch, third-party callbacks
and external state can lead to misses or extra recommendations.

The [original 25 cases](docs/CORPUS.md) and [historical evaluations](docs/RESEARCH_HISTORY.md)
are reproducible offline. [Validation](docs/VALIDATION.md) records measured
results and limitations, including browser checks.

```sh
make check-static
make check-fast
make check
make evaluate
cd web && npm run test:e2e
```

### Offline research

[Atlas v1](datasets/atlas-v1/README.md) investigates why an import can
overselect tests and why registering a function may never run its body.
It measures 460 development changes and a separately screened panel of
23 public projects, with [draft judgments and complete exclusions](datasets/atlas-v1/screen/TRACE.md).
The primary experiment removed nine draft false positives in one
development project. All 25 approaches tied on the new panel, finding
43 of 74 unchanged affected definitions with 47 unnecessary picks.
An [unsafe withdrawal](datasets/atlas-v1/REVIEW.md) in a separate
authored example also blocks release. See [results and limitations](datasets/atlas-v1/RESULTS.md).
The research engines have no effect on ordinary analyses.

[Lifecycle study](datasets/lifecycle-flow-v1/README.md) · [Safe Runner](datasets/safe-runner-v1/README.md) · [Dashboard guide](docs/DASHBOARD_REVIEW.md) · [Roadmap](docs/BUILD_PLAN.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

# CodeImpact

**Find Python tests worth reviewing after a change. Follow each recommendation back to the code.**

When a helper changes, an unchanged test may still rely on it through a fixture,
an alias or a deleted function. CodeImpact compares two Python snapshots and
ranks tests for a developer reviewing a pull request. Select any test to see
the dependency path and the exact source locations behind it.

[Quick start](#quick-start) · [Usage](docs/USAGE.md) · [Architecture](docs/ARCHITECTURE.md) · [Validation](docs/VALIDATION.md) · [Five-minute demo](docs/WALKTHROUGH.md)

![Tests and dependency evidence in CodeImpact](docs/images/lifecycle-flow/tests.png)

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

<details>
<summary>Explore the workspace in eight screenshots</summary>

| Start an analysis | Review the original ranks |
| --- | --- |
| ![Entry](docs/images/lifecycle-flow/entry.png) | ![Tests](docs/images/lifecycle-flow/tests.png) |
| **Explain one test** | **Compare the changed source** |
| ![Explanation](docs/images/lifecycle-flow/evidence.png) | ![Source](docs/images/lifecycle-flow/changes.png) |
| **Focus the graph** | **Examine a lifecycle trace** |
| ![Map](docs/images/lifecycle-flow/map.png) | ![Lifecycle](docs/images/lifecycle-flow/lifecycle.png) |
| **Compare decisions** | **Review on a phone** |
| ![Changes in selection](docs/images/lifecycle-flow/decisions.png) | <img alt="Mobile review" src="docs/images/lifecycle-flow/mobile.png" width="280"> |

</details>

## Engineering and validation

The Python analyzer indexes syntax and scoped bindings in each revision,
then combines caller-to-dependency edges with stable IDs. Deleted definitions
remain available as evidence. FastAPI serves the stateless API. A React and
TypeScript dashboard displays the graph, source, diagnostics and ranked tests.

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

Open the [local comparison workspace](http://127.0.0.1:5173/?compare) and
choose **Explore example**. It uses an authored, read-only example. Switch
budgets to see which tests enter the queue, inspect an operation or a bypass,
and check the assumptions behind a conditional recommendation.

The [lifecycle study](datasets/lifecycle-flow-v1/README.md) compares frozen
engines on 426 development changes and 28 new projects. The new candidate
improved the development results but tied production on the new panel.
It remains offline. The [first observation](datasets/lifecycle-flow-v1/FRESH.md)
uses draft source judgments and reports missed tests alongside noisy picks.
The [safe runner successor](datasets/safe-runner-v1/README.md) checks
fixture order, private fields and whether an edited expression actually
runs under a bounded setup contract. It recovered three development tests.
[Six new projects](datasets/safe-runner-v1/FRESH.md) tied all references,
so it also stays offline. The research engines have no effect on ordinary analyses.
See the [review guide](docs/DASHBOARD_REVIEW.md), [roadmap](docs/BUILD_PLAN.md),
[contributing guide](CONTRIBUTING.md) and [security policy](SECURITY.md).

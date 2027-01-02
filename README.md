# CodeImpact

**Find the Python tests worth reviewing after a change.** CodeImpact compares
two revisions, ranks tests and shows how each recommendation connects to
the edit. It runs locally without importing or executing the project.

**[Try the interactive demo](https://danielpan01.github.io/CodeImpact/)** · [Watch the 60-second demo](docs/media/codeimpact/demo.mp4) · [Read the walkthrough](docs/SHOWCASE.md) · [One-page brief](docs/media/codeimpact/CodeImpact.pdf) · [Try it locally](#quick-start)

[![Watch the one-minute demo. The API test calls create_order, then checkout, then the edited discount function.](docs/media/codeimpact/poster.png)](docs/media/codeimpact/demo.mp4)

In the [checkout example](src/codeimpact/demo.py), a discount rises from
10% to 15%. The API test still expects a total of 90 on an order of 100.
Follow the three calls, compare the source and [see the exported follow-up](docs/media/codeimpact/review-plan.md).

**Keep the full suite.** In a [24-project evaluation](docs/PRODUCT_TRANSFER.md#what-transferred),
the shipped analyzer recommended 37 of 54 unchanged tests labeled affected
and missed 17. The labels are draft source judgments. No upstream tests ran.

## Quick start

Open [Checkout](https://danielpan01.github.io/CodeImpact/?case=checkout), [RSS filter](https://danielpan01.github.io/CodeImpact/?case=feed)
or [Static limit](https://danielpan01.github.io/CodeImpact/?case=lookup) in your browser. The walkthrough
uses three saved reports. No setup or GitHub account is required.
To analyze your own code, [run the full app locally](#analyze-your-own-change).

Use Python 3.12, Node.js 24, npm, Git and Make. Check that
`python3 --version` reports 3.12 in this shell before running
`make setup` once from the CodeImpact root. Then run

```sh
make preview-demo
```

Open [Checkout](http://127.0.0.1:4173/CodeImpact/?case=checkout) and
choose **Map this path**. [Examples and verification](docs/USAGE.md#preview-the-recorded-walkthrough)

### Analyze your own change

After setup, start the full local app with

```sh
make dev
```

Open [the dashboard](http://127.0.0.1:5173). The [API reference](http://127.0.0.1:8000/docs)
is local too. Ctrl-C stops both processes.

### Five-minute demo

[Open the illustrated walkthrough](docs/HORIZON_PORTFOLIO.md) or use these steps in the full local app.

1. **Load demo**. A discount changes from 10% to 15%. Three of four tests
   appear in the review queue.
2. Choose **Refine** and search dependencies for `checkout`. Apply the
   filters. The two remaining tests keep ranks 2 and 3.
3. Inspect `test_create_order`. Follow the calls from `create_order`
   through `checkout` to `discount`. Choose **Open changed code** and
   **Focus path in Map**.
4. Flag a follow-up in **Review plan**. Download the review as Markdown.
5. Open [Compare experiments](http://127.0.0.1:5173/?compare) and choose
   **Trace socket call**. Compare the base and head evidence. Try **Check
   default argument** to see why an explicit call can still miss an edit.
   These read-only research examples run offline.

### Review a change

* **Public GitHub PR** — Paste a URL such as [MarkupSafe #469](https://github.com/pallets/markupsafe/pull/469).
  The local service reads pinned GitHub data. Rate limits apply.
* **GitHub Actions summary** — [Preview the opt-in example](docs/USAGE.md#optional-ci-step)
  locally with `.venv/bin/python -m scripts.pr_summary --preview normal`.
  It shows up to three unchanged tests with their original ranks and paths.
  The template is inactive. Keep every required test job.
* **Local commits** — Generate a report from the merge base and committed
  head. Open it under **Resume a review**. This excludes uncommitted edits.
* **Two snapshots** — Supply Python sources as JSON. The [usage guide](docs/USAGE.md)
  explains how to produce the pair, what leaves the browser and how to
  check a saved report against its inputs.

```sh
mkdir -p reports
.venv/bin/codeimpact --repo /path/to/python-project \
  --base main --head feature-branch > reports/impact.json
make review-demo
```

## How to read a recommendation

A direct edit identifies a changed test. Resolved calls and fixture
requests show specific dependencies. Conservative module or import paths
identify possible connections. Inspect each revision separately. A mixed
path may never have existed in a single revision. Scores prioritize review.
**Keep the full suite as a merge gate.** An omitted test can still fail.

<details>
<summary>Explore the interface on desktop and mobile</summary>

![A Python change, its recommended tests and the supporting dependency path](docs/screenshots/horizon/03-demo.png)

| Production review | Offline research |
| --- | --- |
| ![Start an analysis](docs/screenshots/horizon/01-entry.png) | ![Investigate package collisions](docs/screenshots/horizon/13-collision.png) |
| ![Review a test](docs/screenshots/horizon/06-evidence.png) | ![Follow a recovered callable](docs/screenshots/horizon/17-recovered.png) |
| ![Inspect source](docs/screenshots/horizon/07-source.png) | ![Check two bypasses](docs/screenshots/horizon/19-withdrawals.png) |
| ![Follow a dependency](docs/screenshots/horizon/08-impact-map.png) | ![Read a plugin assumption](docs/screenshots/horizon/14-conditional.png) |

<img alt="Mobile test queue" src="docs/screenshots/horizon/15-mobile-queue.png" width="260">
<img alt="Mobile evidence" src="docs/screenshots/horizon/16-mobile-investigation.png" width="260">

[Horizon gallery and keyboard walkthrough](docs/DASHBOARD_REVIEW.md#horizon-review-guide) · [Atlas gallery](docs/DASHBOARD_REVIEW.md#atlas-gallery)

</details>

## Engineering and validation

[Architecture](docs/ARCHITECTURE.md) · [Usage](docs/USAGE.md) · [Validation record](docs/VALIDATION.md) · [Technical case study](docs/MERIDIAN_CASE_STUDY.md)

```mermaid
flowchart LR
    A[Two Python snapshots] --> B[Bounded static analyzer]
    B --> C[Base and head dependency graphs]
    C --> D[Changed definitions and test paths]
    D --> E[JSON report]
    E --> F[React review workspace]
    E --> G[CLI evidence review]
```

Python ASTs, scoped bindings and caller-to-dependency edges connect test
definitions to changed operations. A FastAPI service and a local CLI share
the analyzer. The TypeScript workspace links each path to the available
source. Dynamic dispatch, framework callbacks and external state can
produce misses and extra recommendations. GitHub Pages serves the recorded
examples. The analysis service runs locally and supports public GitHub PRs.

The [original 25 authored cases](docs/CORPUS.md) and
[historical evaluations](docs/RESEARCH_HISTORY.md) are reproducible offline.
[Validation](docs/VALIDATION.md) records the actual checks and limitations.

```sh
make check-static
make check-fast
make check
make evaluate
cd web && npm run test:e2e
```

### Does the ranking help?

In a [simulated review of 24 changes](docs/DEVELOPER_BENEFIT.md#what-we-can-measure-now),
both strategies inspected 69 unchanged tests, up to three per change.
Reading in file order reached 22 of 54 tests labeled affected. Starting with
CodeImpact and filling unused slots in file order reached 36. The
[four-task study](docs/DEVELOPER_BENEFIT.md#run-the-local-study) will
measure how developers decide and how long they take. No one has
participated yet.

### Offline research

**An explicit call can reach the right function and still miss the changed
line.** The [Meridian case study](docs/MERIDIAN_CASE_STUDY.md) shows
how CodeImpact checks arguments, receiver identity and startup effects
in each revision. It also explains why the candidate stays offline.

On 28 development projects, the Meridian candidate recovered 11 draft
affected tests under explicit environment assumptions and removed three
extra picks. On **24 projects that were new at the time** it produced the
same orders as the earlier engines. Among unchanged tests it selected 28
of 67 draft affected definitions, 47 unaffected ones and two uncertain
ones. All labels come from source inspection by agents. Human review is
pending. The studies measure recommendations. They cannot establish
runtime failures.

Those 24 projects now count as development data. The
[logging delivery](datasets/logging-delivery-v1/README.md) and
[fixture runner](datasets/fixture-runner-v1/README.md) studies traced
missed tests in three of them to an edited filter, formatter and path
operation.

Two newer studies look for proof in both directions.
[Operation reach](datasets/operation-reach-v1/README.md) adds a test when
every branch that lets one of its parameter rows pass starts a changed
operation, in both revisions. [Path closure](datasets/path-closure-v1/README.md)
removes a test when every branch finishes without one, nothing handed to
outside code can start one, and the captured pytest settings are
supported and equal. A second implementation, written from the
[contract](datasets/operation-reach-v1/CONTRACT.md) without sight of the
producer's code, has to reach the same answer from the raw source.

On the 24 development projects, the combined order selects 65 of 67 draft
affected unchanged tests and 43 unaffected ones, against 54 and 47 before.
On [24 new projects](datasets/vantage-v1/README.md) whose labels were sealed
first, it selects 74 of 96 and 68, against 73 and 71 for the previous
method. All of this stays offline. Production selection is unchanged.

The [metaclass study](datasets/metaclass-flow-v1/README.md) used the
misses on those 24 projects to guide development. Following how metaclasses
build classes recovered 15 draft affected tests in two projects, bringing
the total to 89 of 96. The 68 unaffected picks stayed selected. The next
independent sample is recorded in the [Compass study](datasets/compass-v1/README.md).

[Milestone 99](datasets/protection-resolution-v1/README.md) revisited
1,486 recommendations that earlier studies kept as a precaution. Ten
tests in one project came close to removal. A second test file could
change state they depend on, so the study kept all ten. Precision and
recall stayed the same.

An avoidance proof also assumed that other test files leave its state alone.
[Cross-file state](datasets/cross-file-state-v1/README.md) checks that for
every file pytest would collect. 22 of 23 earlier withdrawals keep their
evidence, and one returns. Five of the ten closest tests may leave, all in
one project: 38 instead of 43 unaffected picks with the same 65 affected
ones. One project is not enough to recommend it.

[Compass](datasets/compass-v1/README.md) traces which older decisions a
new proof can supersede and checks for unsafe assumptions shared by
two analyzers. It also distinguishes requesting a fixture from invoking
a callable it returns. The [fresh study](datasets/compass-fresh-v1/README.md)
uses separate source-only drafts on twelve previously unused projects.
On that sample the shipped and experimental orders agreed, finding 36 of
49 draft affected unchanged tests with 18 extra picks. All four milestones
remain offline.

[Relay, milestones 105–110](datasets/relay-v1/README.md), distinguishes
arrivals at the intended edit from other edits and checks synchronous
request delivery. On Compass, now development data, it conditionally
recovers all thirteen misses and keeps all eighteen extra picks. Historical
precision, recall and F1 remain 66.50%, 96.53% and 78.75%.

The [Relay source-only study](datasets/relay-fresh-v1/MEASUREMENTS.md)
qualified 20 projects from 261 candidates. On 234 unchanged definitions,
Relay and Compass both selected 45 of 90 draft affected tests and 49
unaffected tests. The general group found all 17 draft positives. The
web group found 10 of 40. No new mechanism demonstrated transfer, and
the [resource study](datasets/relay-v1/PERFORMANCE.md) remains diagnostic.
Human review is pending. Production recommendations are unchanged.

[Milestone 111](datasets/wsgi-delivery-v1/README.md) revisits those 20
projects as development data. Tracing a specific WebTest application to
request construction adds ten draft affected callers in Spewe and keeps
all prior picks. Recall reaches 55/90 with 49 extra picks. This remains
an offline experiment with evidence of improvement in just one project.

The [separate 24-project study](docs/PRODUCT_TRANSFER.md) found that the
missed-test and false-positive rules left every Relay order unchanged.
An earlier rule removed nine extra picks compared with shipped, all in
one project. The experimental order still missed 17 of 54 draft affected
unchanged tests. Keep running the full suite.

[Try the comparison](docs/DASHBOARD_REVIEW.md#meridian-comparisons) · [Reproduce the study](datasets/meridian-v1/README.md) · [Prism](docs/PRISM_CASE_STUDY.md) · [Earlier research](docs/RESEARCH_HISTORY.md)

[Operation reach](datasets/operation-reach-v1/README.md) · [Path closure](datasets/path-closure-v1/README.md) · [Decision ledger](datasets/decision-ledger-v1/README.md) · [Vantage](datasets/vantage-v1/README.md) · [Metaclass flow](datasets/metaclass-flow-v1/README.md) · [Protection resolution](datasets/protection-resolution-v1/README.md) · [Cross-file state](datasets/cross-file-state-v1/README.md) · [Horizon study](docs/HORIZON_CASE_STUDY.md) · [Lifecycle study](datasets/lifecycle-flow-v1/README.md) · [Safe Runner](datasets/safe-runner-v1/README.md) · [Atlas](datasets/atlas-v1/README.md) · [Dashboard guide](docs/DASHBOARD_REVIEW.md) · [Roadmap](docs/BUILD_PLAN.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

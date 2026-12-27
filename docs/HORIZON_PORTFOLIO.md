# Walk through CodeImpact

CodeImpact helps a Python reviewer decide which tests to inspect first.
It pairs a small, inspectable production analyzer with a separate research
environment for measuring which new dependencies are worth trusting.
A useful interview question is **what would make you keep a test even
when a better-looking explanation seems to rule it out?**

![A test, its original rank and its path to a changed dependency](screenshots/horizon/06-evidence.png)

## Five minutes with the product

Run `make setup` once with Python 3.12 and Node 24. Run `make dev` from
the root and open [the local app](http://127.0.0.1:5173). All examples
below work without a GitHub request.

| Time | Action | What to point out |
| --- | --- | --- |
| 0:00–0:40 | **Load demo** | Changing a discount affects more than the calculation's own test. Three of four definitions get review evidence. Keep the full suite. |
| 0:40–1:30 | **Refine** → dependency path `checkout` | The two matching recommendations keep ranks 2 and 3. A review limit of one leaves neither visible. Reset the limit. |
| 1:30–2:25 | Select `test_create_order`, choose **Open changed code**, then **Focus path in Map** | Follow the dependency arrow through checkout to the discount. Compare the old and new expressions. **Path details** provides the same inspection without a graph. |
| 2:25–3:05 | **Review plan** → flag a follow-up → copy Markdown | A human review decision is separate from the underlying recommendation. Exporting a filtered manifest preserves the full-suite requirement. |
| 3:05–4:05 | Open [Compare experiments](http://127.0.0.1:5173/?compare), **Trace callable** → **Recovered** | The fixture provides a receiver. The test still has to invoke the returned wrapper. Select a timeline step in each revision. |
| 4:05–5:00 | **All examples** → **Inspect collision**, then **Investigate misses** | Explain the published child module and why an unresolved CLI path has no rank. End with the [negative safety result](../datasets/horizon-v1/REVIEW.md). |

[Twenty-one views and keyboard guide](DASHBOARD_REVIEW.md#horizon-gallery) ·
[Local analysis commands](USAGE.md) · [Case study](HORIZON_CASE_STUDY.md)

## A longer technical demonstration

1. Trace `make review-demo` from [the review command](../scripts/review_report.py)
   through the bounded worker. Look at the stable test ID and the directed
   edge list. A report can omit unchanged source text. Reconstructing it
   may require both snapshots.
2. Inspect [production indexing](../src/codeimpact/analyzer.py). Build
   separate base and head indexes and identify changed definitions. The
   reverse traversal can find callers, but the explanation always reads
   from caller to dependency. A deleted function can have only base evidence.
3. Compare the [predecessor](ATLAS_CASE_STUDY.md) with the
   [new certificate shapes](../datasets/horizon-v1/CONTRACTS.md).
   Show why importing another module can change an existing package
   attribute without an assignment in the current file.
4. After the [offline replay](../datasets/horizon-v1/README.md), run

   ```sh
   make verify-horizon-binding
   make explain-horizon CASE=atlas_inject TEST=tests/test_injector.py::test_context
   make compare-horizon CASE=atlas_freezer REFERENCE=source CANDIDATE=combined
   make review-horizon
   ```

   Contrast a source call, a conditional installation and a shared verifier
   mistake. To inspect the latter directly, run
   `.venv/bin/python -m scripts.review_horizon --require-safe`. Exit 1
   is the expected rejection. Do not present a successful integrity check
   as a successful release.
5. Review the [development deltas](../datasets/horizon-v1/CHANGES.md)
   and [prospective projects](../datasets/horizon-v1/FRESH.md). The
   source projection recovered seven draft affected definitions and
   removed sixteen draft false positives against Atlas in development.
   The conditional projection added 21 new affected selections over
   that gain when compared with the corresponding conditional reference.
   Show how a high aggregate recall can coexist with projects where
   the analyzer recommends nothing.

## Engineering tradeoffs

* Separate discovery, dependency reach and review policy. A framework
  can request a fixture without invoking a function returned by it.
  Conditional delivery requires a stated environment and an actual
  trigger. That separation makes some cases unresolved by design.
* Require stronger evidence to withdraw a fallback. One route can justify
  review. Ruling out a route leaves all other possible routes to check.
  The authored class-private collision demonstrates the asymmetry.
* Use syntax as data. Avoiding upstream execution enables review of
  unfamiliar projects, while leaving plugin installation, generated
  inputs and dynamic dispatch only partially observable.
* Share syntax within a single revision. A profile of one development
  workload reduced AST parses from 704 calls to 54 and annotation
  client scans from 702 to 162.
  Cold replay checks what happens without that reuse. The separate
  [resource trial](../datasets/horizon-v1/PERFORMANCE.md) determines
  whether the whole design is practical.
* The prospective screen missed a file and package with one module
  identity. Preserve the initial interruption and account for lost
  analytical coverage. Dropping one file would change the program.

## Fifteen interview questions

1. **Why analyze two revisions?** A removed definition can explain a
   surviving caller. A head-only graph loses this information.
2. **What makes an ID stable?** A source path and lexical definition
   name survive line movement. A rename or move can create a different
   identity. Revision-specific coordinates live on the evidence.
3. **Which direction is the graph?** Calls, fixture requests and imports
   point from consumer to provider. Impact search can walk the reverse
   adjacency while retaining that orientation in explanations.
4. **Why retain an import fallback?** Importing code can initialize a
   module or register a hook. An unresolved edge can justify conservative
   review even when a specific operation cannot be proven.
5. **What is difficult about packages?** Loading a child can publish
   an attribute on the parent and replace a class or function. The final
   binding depends on order and indirect imports.
6. **Why separate creation and invocation?** A decorator factory can
   create a wrapper that never runs. Its default expressions may still
   run at definition time.
7. **How do you avoid arbitrary code execution?** Parse source, bound
   the tree and worklists, and reason over a small grammar. Imports are
   syntax. Unsupported dynamic values do not become known constants.
8. **What changes if a plugin is installed?** Installation alone does
   not establish activation. Check configuration, loading, the relevant
   event and the selected operation. Preserve each assumption.
9. **How can two checkers agree and still be wrong?** They can share
   the same mistaken interpretation of private names or object identity.
   An independent adversarial example can falsify both.
10. **Why compare multiple budgets?** A better path may help the complete
    list but displace an affected test at rank three. Compare exact IDs
    after filtering the eligible population.
11. **What does precision measure here?** Draft affected picks divided
    by all classified picks. Unknowns occupy slots and are reported
    separately. Recall uses all draft affected definitions.
12. **Why avoid a random test-level split?** Definitions in one
    repository share conventions, fixtures and code. Separate projects
    and project-level sensitivity analyses reduce leakage and expose
    concentration.
13. **How do you test reproducibility?** Rebuild in new processes,
    crossing two hash seeds, both input orders and both reconstruction
    modes. Compare exact stable artifact hashes.
14. **Which performance number matters?** Compare median cold analysis
    and maximum extra RSS against every reference. Report verification
    and complete cost separately so a fast projection cannot hide an
    expensive checker.
15. **What would you ship?** Review tooling can stand on its own software
    checks. Keep experimental selection offline until independent safety,
    transfer, protection and resource requirements hold and the owner
    authorizes rollout.

## Three possible résumé bullets

Use only wording that reflects your contribution. Keep third-party
project credit and draft review status intact.

* Built a local Python change-impact analyzer and React review workspace
  that trace ranked test recommendations to revision-specific calls,
  fixture dependencies and conservative import paths.
* Implemented an offline static-analysis experiment with separate
  source and conditional framework evidence, replaying 483 historical
  changes and preserving exact selection and displacement records.
* Designed a prospective source-review study across 26 Python projects
  with two blind agent drafts, pinned Git snapshots and explicit reporting
  of unsupported inputs and contradictory safety evidence.

The strongest portfolio demonstration is the live path from a change
to a review decision and the reasoning behind a rejected optimization.
Avoid claims about deployed use, time saved, runtime defect detection,
independent human approval or safe test omission.

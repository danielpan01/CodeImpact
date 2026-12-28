# Project guide through PR #176

This is the repository guide as of the semantic-flow study. The [current
overview](../README.md), [lifecycle report](../datasets/lifecycle-flow-v1/README.md),
[Safe Runner](../datasets/safe-runner-v1/README.md),
[Atlas](../datasets/atlas-v1/README.md),
[Horizon](../datasets/horizon-v1/README.md), [Prism](PRISM_CASE_STUDY.md)
and [Meridian](MERIDIAN_CASE_STUDY.md) cover subsequent work.

The [Meridian study](../datasets/meridian-v1/README.md) adds separate
ownership checks and guarded calls above 29 historical orders. It preserves
the [earlier adverse results](../datasets/prism-v1/REVIEW.md) and reports
a prospective tie on 24 new projects. The [recorded decisions](../datasets/meridian-v1/RESULTS.md)
separate development, fresh observations, label sensitivity and fixed
budgets. A [class-creation counterexample](../datasets/meridian-v1/REVIEW.md)
and a [python-aioretry timing failure](../datasets/meridian-v1/PERFORMANCE.md)
also block promotion. Experimental selection remains offline.
Commands below run from the repository root.
Historical validation numbers, scope and next steps describe their respective studies.

---

![CodeImpact — understand the change, trace what follows](../docs/media/portfolio-banner.svg)

# CodeImpact

**Explainable change-impact analysis for Python.**

CodeImpact turns a code change into an inspectable dependency graph and a prioritized list of tests. Every recommendation includes a path back to a changed symbol, with source locations and evidence from the analyzed revisions.

**Status: actively in development.** The local application supports public GitHub PRs, uploaded snapshots, and committed local Git history. A built pilot server with access controls and bounded analysis workers is verified locally; live hosting is deferred. Private-repository integration is not implemented.

[Quick start](#quick-start) · [Usage guide](../docs/USAGE.md) · [Architecture](../docs/ARCHITECTURE.md) · [Validation](../docs/VALIDATION.md) · [CI](https://github.com/danielpan01/CodeImpact/actions/workflows/ci.yml)

## See the impact

![Review limit and bilateral evidence](../web/tests/quality/baselines/impact-review-limit-desktop-light.png)

Limit the visible ranks for review, inspect each dependency, then return from changed code without losing your place. The complete report stays available. [Dashboard walkthrough](../docs/DASHBOARD_REVIEW.md) · [Offline HTTP comparison](../datasets/http-dispatch-v1/README.md) · [Engineering report](../docs/HTTP_DISPATCH.md)

*The refined workspace opens in Tests, with rounded shared controls, a distinct evidence surface and a saved light/dark preference. [Entry screen](../docs/media/milestone8a/after-desktop-light-entry.png) · [Dark theme](../docs/media/milestone8a/after-desktop-dark-tests.png) · [Focused map](../docs/media/milestone8a/after-desktop-dark-map.png) · [Before/after and verification](../docs/FRONTEND_MILESTONE8A.md). Milestone 8A merged in [PR #13](https://github.com/danielpan01/CodeImpact/pull/13). Milestone 8B adds searchable analysis diagnostics; see [grouping, counts and verification](../docs/FRONTEND_MILESTONE8B.md).*

A change to `discount(total)` can affect an unchanged API test through `test_create_order → create_order → checkout → discount`. CodeImpact makes that relationship visible, then lets you inspect each dependency and the changed code.

## What works today

| Capability | What it provides |
| :--- | :--- |
| **Semantic change detection** | Compares Python ASTs, ignoring comments, whitespace, and source-line movement. |
| **Dependency analysis** | Indexes symbols and supported calls/imports; preserves removed dependencies across revisions. |
| **Function-local imports** | Resolves direct local import aliases after their binding statement; keeps ambiguous bindings unresolved and import fallback scoped to the function. |
| **Literal runtime imports** | Resolves an immediate zero-argument call through a local literal import and builtin `getattr` when both bindings are proved from source. |
| **Module import rebinding** | Suppresses misleading resolved calls when a module import name has competing bindings; preserves conservative import evidence. |
| **Scoped fallback selection** | Separates body edits from initialization changes; uses bounded possible references to avoid unrelated class/module recommendations without inventing resolved calls. |
| **Module-level partial calls** | Resolves bounded `functools.partial` bindings to unambiguous functions, with alias, re-export and lexical-scope guards. |
| **Argument-sensitive call paths** | Filters existing resolved paths when bounded argument guards establish a bypass or early exit; preserves other fallback evidence. |
| **Immediate calls on fresh receivers** | Resolves the outer method call when a local constructor binds an exact class and its fresh instance has an unshadowed, source-defined method. [Authored benchmark and scope](../docs/LITERAL_PARSER_RANKING.md#authored-immediate-receiver-benchmark) |
| **Consumed generator methods** | Traces an audited literal range through a list consumer and an enumerate loop to the freshly constructed receiver’s edited generator method. [Proof and budget picks](../docs/CONSUMED_GENERATOR.md) · [Fresh four-repository search](../datasets/real-consumed-generator-v1/README.md) · [Controlled sqlparse evaluation](../datasets/sqlparse-generator-v1/README.md) |
| **Returned generators** | Follows three sqlparse stream tests through `parsestream` and `FilterStack.run` to the edited `StatementSplitter.process` condition. Those tests now take the first three slots on the splitter-only edit. [Source trace and budget results](../datasets/inner-generator-v1/README.md) · [Outer-generator control](../datasets/outer-generator-v1/README.md) |
| **Ordered lexer rules** | Records when the first advance of a verified sqlparse stream consults a new rule, including a failed match. On the isolated rule edit the four consumers in the original review move into positions 1–4. [Scope and exact rankings](../datasets/lexer-rule-v1/README.md) |
| **Isolated pytest registration** | On sqlparse’s test-only change, only the added test remains selected. On the full change, `test_tokenize_simple` moves from rank 25 to 5, while reviewed recall at ten slots falls from 7/18 to 5/18 on the expanded draft labels. [Evidence and trade-offs](../datasets/split-registration-v1/README.md) · [Exact budget picks](../datasets/split-registration-v1/BUDGETS.md) |
| **Eager sqlparse calls** | On the same full change, tracing the first advance inside `parse` and `split` raises reviewed recall at ten slots from 5/18 to 8/18. The other two picks remain unreviewed. On the lexer edit alone those two take the first two slots. [Source trace and limits](../datasets/eager-sql-v1/README.md) · [All four projections](../datasets/eager-sql-v1/BUDGETS.md) |
| **Joined literal input** | Two local strings joined immediately before parsing lift `test_split_semicolon` from rank 268 to 14 on the full change. The lexer-only tenth slot swaps two draft-affected tests. Both engines cover 8/18 at ten slots on the original full review and 10/20 after the two additional source drafts. [Evidence and separate review](../datasets/joined-sql-v1/README.md) · [Exact picks and misses](../datasets/joined-sql-v1/BUDGETS.md) |
| **Held-out ranking** | On a fresh shortuuid change, both frozen engines give all 19 tests the same conservative score. The two draft-affected tests rank 6 and 16. [Source audit and exact picks](../datasets/heldout-ranking-v1/README.md) |
| **Local receivers across loops** | The shortuuid regression now ranks the local `test_random` first, up from sixth. Both loop sites resolve to the changed method. In this replay the global alias ranks sixteenth. [Source proof and budget comparison](../datasets/local-receiver-v1/README.md) |
| **Imported bound methods** | On the same shortuuid regression, the local test keeps first place and the legacy test moves from 16th to second. Both draft-affected tests fit in three slots. All 17 draft false positives still receive conservative recommendations. [Evidence and budget comparison](../datasets/bound-alias-v1/README.md) |
| **Fresh bound-method comparison** | On a multi-file ULID change, both frozen engines miss all five draft-affected unchanged tests in the first ten picks. The caller ranks 53rd and a bypass ranks 55th. The original single-module search found no qualifying edit. [Source audit](../datasets/real-bound-alias-v1/README.md) · [Exact rankings](../datasets/real-bound-alias-v1/BUDGETS.md) |
| **Package re-exports of bound methods** | On the ULID regression, two fixture-free calls to `api.new()` rise from ranks 107 and 108 to first and second among unchanged tests. The decoder stays at rank 109. Three affected drafts remain outside the top ten. [Source trace](../datasets/package-method-v1/README.md) · [Budget comparison](../datasets/package-method-v1/BUDGETS.md) |
| **Module-valued pytest fixtures** | On the same ULID regression, calls through two fixture rows move from ranks 55 and 65 to first and second among unchanged tests. Top-ten recall rises from 2/5 to 4/5 in both projections. One provider export-list read remains outside ten slots. [Evidence and limits](../datasets/module-fixture-v1/README.md) · [Exact rankings](../datasets/module-fixture-v1/BUDGETS.md) |
| **Guarded export-list reads** | On the ULID regression the provider list reader moves from 151st to fifth among unchanged tests. The first five now cover 5/5 affected drafts. Direct edits still lead on the full head. [Evidence and limits](../datasets/export-list-v1/README.md) · [Exact rankings](../datasets/export-list-v1/BUDGETS.md) |
| **Fresh export-list comparison** | On a Multidict tuple reorder, both frozen engines rank the membership reader 126th and a bypass first. All 332 recommendations tie on conservative evidence. [Exact picks, draft labels and limits](../datasets/real-export-list-v1/README.md) |
| **Fixture-supplied export tuple membership** | On the Multidict regression, line 70 now has direct module evidence in both revisions. The reader moves from 126th to first. Both membership answers and all uncapped selections stay unchanged. [Source trace and displacements](../datasets/export-membership-v1/README.md) |
| **Fresh export membership search** | Across 15,296 revision pairs, 78 changed the set of exported names. No unchanged test queried a name whose membership changed. Fresh ranking remains unmeasured. [Search ledger and exclusions](../datasets/real-export-membership-v1/README.md) |
| **Export reader history** | Five package assertions tested eleven names across three histories. Nine names joined the exports with their readers. Two stayed absent. Ranking on a naturally occurring change in membership remains unmeasured. [Source traces and offline replay](../datasets/export-reader-history-v1/README.md) |
| **Controlled Trendspyg membership** | Holding the release tests and imports fixed, both frozen engines place the only draft-affected reader 55th. The named-import bypass ranks first. Neither engine identifies the loop's membership read directly. [Controlled results and exact picks](../datasets/trendspyg-membership-v1/README.md) |
| **Literal loop membership** | Direct module evidence at line 226 moves the Trendspyg reader from 55th to ninth. The bypass still wins the score tie. Top-ten draft recall rises from 0/1 to 1/1. All 159 uncapped false positives remain. [Successor results and proof limits](../datasets/export-loop-v1/README.md) |
| **Fixed-budget data-read audit** | Of five pinned regression changes, only controlled Trendspyg loses a slot to equal-score incidental imports. Eight precede its reader at rank 9. Scoring stays fixed. [Source checks, exact picks and misses](../datasets/data-read-ties-v1/README.md) |
| **Ordered export-list equality** | On ULID's production-only projection the provider interface assertion moves from rank 153 to 5. Top-ten draft recall rises from 5/8 to 6/8. The full pair keeps the direct test edit at rank 15. [Evidence and budget tradeoffs](../datasets/export-equality-v1/README.md) |
| **ULID fixture receiver audit** | The two remaining production-only misses at ranks 13 and 14 call the real `Api.new` under ordinary fixture delivery. Their provider is a mock. The audit preserves both score-40 fallbacks and measures no runtime outcome. [Source trace and limits](../datasets/ulid-mock-api-v1/README.md) |
| **Fresh instances from local fixtures** | Direct method-entry evidence moves the two ULID production-only callers to ranks 1 and 2. Top-ten draft recall rises from 6/8 to 8/8 and classified precision from 6/9 to 8/9. The full upstream picks stay fixed. [Trace and limits](../datasets/fixture-instances-v1/README.md) · [Exact budget results](../datasets/fixture-instances-v1/BUDGETS.md) |
| **Fixture transfer on Cacheout** | Both frozen engines rank the first-call test third by conservative imports and leave its single-key sibling unselected. Neither resolves the call. Draft precision at ten is 10/10 and recall is 10/11. [Selection and exact results](../datasets/real-fixture-instances-v1/README.md) |
| **Inherited member reads** | An empty subclass exposes two added helpers to an unchanged `inspect.getmembers` reader. The FIFO test moves to rank 1, raising Cacheout's uncapped draft recall to 11/11. Top-ten recall stays 10/11. [Read sites and displacements](../datasets/inherited-members-v1/README.md) |
| **Inherited-member transfer** | On Traitlets both frozen engines rank the unchanged reader 35th and the bypass first. The inherited setup read has no data edge. Ten slots recover 2/40 draft-affected unchanged tests. [Source traces and exact rankings](../datasets/real-inherited-members-v1/README.md) |
| **Inherited reads during construction** | On the same Traitlets regression, proving the ordered instance setup walk moves `test_aliases` from 35th to first among unchanged tests. Ten slots recover 10/40 draft positives. Uncapped selections stay fixed. [Evidence, displaced picks and limits](../datasets/construction-members-v1/README.md) |
| **Test-local class creation** | Five Traitlets tests gain evidence for a new inherited member read during class creation. Both target tests retain score 50 and unchanged-test ranks 22 and 23. [Source audit and budget results](../datasets/local-class-members-v1/README.md) |
| **Fresh inherited-read ranking** | Two AnyTree bypasses precede an inherited property reader at score 50. They first cost it a slot at K=39 among unchanged tests. All three have module fallback evidence. Higher scores fill the top ten. [Source traces and budgets](../datasets/inherited-read-ties-v1/README.md) |
| **Inherited properties after unittest setup** | Both AnyTree root readers gain direct getter evidence. The existing formula scores each getter 41, down from 50 for the shared module. The top ten stay unchanged. [Proof and later displacements](../datasets/setup-properties-v1/README.md) |
| **Evidence priority** | On a fresh Webcolors change, the specific call ranks a reader second. An offline diagnostic using its independent fallback score ranks it 30th and reduces top-ten coverage from 7/24 to 6/24 draft positives. [Source trace and fixed-budget results](../datasets/evidence-priority-v1/README.md) |
| **Annotation impact audit** | An offline candidate removes 29 unnecessary recommendations on five isolated Webcolors annotation edits. On the full change, it keeps all 36 selections and raises top-ten draft coverage from 7/24 to 10/24. Four fresh changes show no improvement, so the shipped analyzer stays unchanged. [Decision and source traces](../datasets/annotation-impact-v1/README.md) · [Exact picks](../datasets/annotation-impact-v1/BUDGETS.md) |
| **Postponed typing imports** | An offline proof removes 22 Tomli-W recommendations for an annotation-only use of a changed import. All 13 false positives on the fresh Tomli change remain. Production behavior stays unchanged. [Caller traces](../datasets/postponed-imports-v1/PROOF.md) · [Release decision](../datasets/postponed-imports-v1/README.md) |
| **Test package aliases** | A separate offline proof removes all 13 Tomli draft false positives and keeps the exception metadata reader when its assignment changes. No eligible fresh case was found. [Test-by-test trace](../datasets/test-package-alias-v1/TRACE.md) · [Results and limits](../datasets/test-package-alias-v1/README.md) |
| **Guarded typing imports** | An offline candidate moves Humanize’s first pick to rank 18 on independent module evidence. All 12 affected tests survive. No eligible fresh change was found. [Trace](../datasets/guarded-typing-v1/TRACE.md) · [Decision and budgets](../datasets/guarded-typing-v1/README.md) |
| **Initialization dependencies** | An offline successor keeps all 12 Humanize draft positives and recovers one additional affected pick at each of K=3, 5 and 10. No eligible fresh change was found. [Source audit](../datasets/initialization-impact-v1/TRACE.md) · [Results](../datasets/initialization-impact-v1/README.md) |
| **Public formatter calls** | An offline successor follows the grouped integer and multi-year tests through explicit Humanize exports to the moved regex import. They rank first and second. The fresh Cachetools callers remain at 18 and 20, so the rule stays offline. [Source trace](../datasets/formatter-exports-v1/TRACE.md) · [Results](../datasets/formatter-exports-v1/README.md) |
| **Returned decorator wrappers** | An offline proof follows two Cachetools callers through locked misses to the edited insertion. They move from 18 and 20 to 1 and 2, raising affected picks in the top ten from eight to nine. The fresh Backoff change shows no gain, so production stays unchanged. [Calls and displacements](../datasets/returned-wrappers-v1/TRACE.md) · [Decision and results](../datasets/returned-wrappers-v1/README.md) |
| **Retry decorator setup and invocation** | The offline proof distinguishes four setup dependencies from two later give-up decisions. Backoff’s max-tries callers move from 14 and 36 to 7 and 8. Coverage stays full at every measured budget. A fresh limit change shows no gain, so the candidate stays offline. [Trace](../datasets/retry-wrappers-v1/TRACE.md) · [Decision](../datasets/retry-wrappers-v1/README.md) |
| **Retry limits across calls** | Two Backoff callers gain evidence at the actual call sites and move from ranks 27 and 36 to 1 and 2. Coverage stays flat. A fresh Riprova timeout change shows no gain against either reference, so the proof stays offline. [Trace](../datasets/retry-cells-v1/TRACE.md) · [Decision](../datasets/retry-cells-v1/README.md) |
| **Async retry dispatch** | Under Python 3.10 the offline proof follows nine Riprova callers to the edited timeout call. Top-ten coverage rises from six to nine affected tests. A fresh python-aioretry change shows no gain, so the candidate stays offline. [Trace](../datasets/async-dispatch-v1/TRACE.md) · [Decision](../datasets/async-dispatch-v1/README.md) |
| **Retry policy results** | Two python-aioretry callers gain precise evidence. Among unchanged tests, five affected callers now fit in five slots, up from four. None of 142 new changes qualified for validation, so the proof stays offline. [Operations](../datasets/retry-policy-v1/TRACE.md) · [Results](../datasets/retry-policy-v1/README.md) |
| **Offline policy comparison** | Inspect entrants, exits, ranks and source ranges with `make compare-policy CASE=aioretry_policy BUDGET=5`. Six unchanged aiohttp-retry callers gained setup paths during development. The blind HTTPX Retries case produced identical reports, so the successor remains offline. [Compare cases](../datasets/policy-transfer-v1/README.md) · [First result](../datasets/policy-transfer-v1/first-result.json) |
| **Constructor and factory arguments** | Tracks bounded default overrides, partial factories, forwarded options and early exits; uncertain cases retain recommendations. |
| **Bounded test discovery** | Recognizes `test_` definitions and direct mixed-case methods of statically identified `unittest.TestCase` classes in `test.py`, `test_*.py` and `*_test.py`. |
| **Explainable test priorities** | Uses cycle-safe reverse traversal and deterministic heuristic scores, with a typed evidence path for each recommendation. |
| **Revision-aware code review** | Shows before/after source and labels dependencies as before-only, after-only, or shared; mixed-revision paths are explicit. |
| **Three input workflows** | Public GitHub PR URLs, JSON snapshot pairs, and a CLI for committed local Git history. |
| **Review workspace** | Light/dark themes, compact report context, searchable/filterable Tests with deterministic sorting, focused evidence paths in Map, syntax-colored before/after Changes, and a coordinated evidence inspector; dedicated evidence navigation on phones and tablets. |
| **Inspectable reports** | Export complete JSON and reopen it offline with its captured source, recorded GitHub revisions and typed evidence. |
| **Readable analysis notes** | Lossless category/file grouping, literal full-text search, filters and explicit paging; every original warning occurrence remains in exports. |
| **Authored correctness corpus** | Evaluates 25 complete snapshot cases against explicit dependency labels, records known mistakes, and validates typed paths and revision evidence. |
| **Real-source evaluation pilot** | Replays six pinned changes across three public repositories offline, with complete supported Python trees, verified provenance, draft-label review packs and explicit mistakes. |
| **Fresh-source regression gates** | Replays v2–v6 pinned changes with preserved first measurements, explicit regression baselines and a test-discovery audit, checking source, label, evidence and result drift in CI. |
| **Local pilot service** | Serves the built dashboard and API together, protects user-submitted analyses with an in-memory access-key flow, and bounds disposable workers, request sizes, deadlines and admission. |

**Stack:** Python · FastAPI · Python AST · React · TypeScript · React Flow · Vite · pytest · Playwright

## Engineering decisions

- **Analyze source as data.** GitHub ingestion pins the merge base and PR head, verifies downloaded blobs, and bounds network requests and source size. It does not execute, import, or install the analyzed repository.
- **Keep deleted code in the analysis.** The dependency graph combines both revisions so removed functions can still explain potential impact.
- **Make uncertainty visible.** Resolved calls are distinguished from conservative module/import estimates. A path assembled across revisions is labeled accordingly.
- **Make results inspectable.** Recommendations retain exact edge IDs, source locations, and revision-specific evidence. Report schemas 2.0 and 2.1 include complete changed-file source. Schema 2.1 adds typed fixture injection evidence.

The [architecture guide](../docs/ARCHITECTURE.md) documents the graph model, scoring formula, report contract, and ingestion limits.

## Quick start

Prerequisites: **Python 3.12+**, **Node.js 24**, npm, Git, and Make. Ensure `python3` selects the required Python version.

```sh
git clone https://github.com/danielpan01/CodeImpact.git
cd CodeImpact
make setup
make dev
```

Open **http://127.0.0.1:5173**. API documentation is at **http://127.0.0.1:8000/docs**. Stop both services with Ctrl-C.

### A one-minute walkthrough

1. Choose **Load demo** on the input screen; it analyzes a discount change from 10% to 15% and opens **Tests**.
2. Select `test_create_order` and follow its dependency path. On phones/tablets, use **Back to results** to return from evidence.
3. Choose **Focus path in Map**, jump to a dependency, or use **Fit view** to see the entire path.
4. Choose **Open changed code** to inspect the before/after implementation. Search or filter **Tests**, then export the complete report. **New analysis** also offers snapshot analysis, the demo and saved reports.
5. Open **Review plan** to inspect the queue, mark evidence reviewed, flag a follow-up, or download a Markdown handoff with test IDs and evidence paths.
6. Use the sun/moon control in the header to switch themes. The initial theme follows your device. A chosen preference is saved locally when browser storage is available. Theme changes preserve your selection and report.

You can also paste a public GitHub PR URL or upload snapshot pairs. See the [usage guide](../docs/USAGE.md) for CLI examples, a deleted-function fixture, API requests, configuration, and troubleshooting.

Review plans hold decisions for up to 12 distinct analysis results in the
current browser. A repeated result restores its plan when browser storage is
available. The Markdown handoff contains test IDs, priorities, and evidence
paths. Use **Export report** for the complete JSON report with captured source.

For the built application, follow the [local deployment guide](../docs/DEPLOYMENT.md):
set a pilot access key and run `make serve`. It serves one origin on port 8080 and
keeps the fixture demo public. Live hosting remains deferred. The
[performance receipt](../docs/PERFORMANCE.md) records ten fresh-worker measurements
per fixed case; it does not claim production capacity.

### Resume a saved report

Choose **New analysis → Open saved report** and select the JSON from **Export report**.
Once the dashboard has loaded, Tests, Map, Changes and Review plan work with the file
entirely on your device. You can disconnect or use an installation that requires a
pilot key for new analyses. The header shows the filename, schema and any recorded
PR provenance. An invalid file leaves your current report open and focuses the picker
so you can try again.

The file limit is **96 MiB** for schema **2.0** and **2.1** exports, allowing for
pretty-printed graph evidence as well as both revisions of changed source. Review
decisions return on the same site in the same browser profile when the report
fingerprint matches. Moving the
JSON to another browser carries the evidence. Use the Review plan’s Markdown download
to share decisions.

[Desktop screenshot](../web/tests/quality/baselines/saved-report-desktop-light.png) ·
[Phone screenshot](../web/tests/quality/baselines/saved-report-phone-dark.png)

## Evaluate the analyzer

The [authored correctness corpus](../docs/CORPUS.md) contains 25 small, complete
base/head examples with explicit affected, unaffected and unclassified test labels.
Run it from the repository root with the pinned environment:

```sh
make evaluate
# Full results, labels, snapshots and typed paths: reports/corpus-literal-runtime-imports-v1-evaluation.json
.venv/bin/python -m codeimpact.evaluate --case local_import \
  --output reports/local-import.json
```

The `literal-runtime-imports-v1` replay records **25 true positives,
0 false negatives, 0 false positives and 32 true negatives** against the authored
dependency labels. Both precision and recall are **25/25**. Two unclassified
recommendations are reported separately. The 15 supported and 10 known-limitation
cases retain their original categories.

The runtime-import case now selects `test_read → worker.read → core.price`.
The directly affected test keeps its evidence, and the independent control
stays unselected. The earlier `test_quote` fixture path also stays intact.
The [versioned replay](../docs/CORPUS.md#literal-runtime-import-successor) preserves
the original corpus, labels and both predecessor measurements.
These are small authored fixtures, not externally validated ground truth,
production accuracy or proof that a test fails. Fixture code is never executed.
Statement coverage measures executed lines, not correctness; passing regression
tests does not establish general accuracy. Keep the full test suite as the merge gate.

### Real-repository evaluation v1

Run the separate pinned dataset without network access:

```sh
make evaluate-real
# reports/real-evaluation.json: selected IDs, labels, counts and complete evidence
```

The six changes cover MarkupSafe, ItsDangerous and Schedule. Sources, licenses,
revision pins and hashes are retained under `corpus/real`, separately from the
25 authored cases. Labels were drafted from source before analysis and are **not
independently reviewed**. No upstream source or tests were executed.

The initial evaluation selected 171/201 test definitions with 102 false positives.
After class/module selection and bounded argument tracking: **56/201 selected;
45 TP, 0 FP, 0 FN, 123 TN**, plus **11 selected out of 33 unclassified tests**.
Draft-label precision is 45/45 (100%) and recall is 45/45 (100%). The first
refinement removed 98 false positives; constructor/factory argument tracking now
removes the final four ItsDangerous recommendations by distinguishing explicit
overrides, forwarded options, early exceptions and unrelated classes. Sources and
labels were not changed. Uncertain tests remain separate in the report.

These cases informed the fix and are now a development/regression sample, **not
an unseen accuracy benchmark**. Zero labeled misses does not show that omitted
tests are safe to skip. Sources, labels, review status and provenance stayed fixed.
Read the [actual results and remaining mistakes](../docs/REAL_EVALUATION.md),
[source/label protocol](../corpus/real/README.md), and
[201-label review pack](../corpus/real/REVIEW.md).

### Fresh-repository evaluation v2

```sh
make evaluate-real-v2
# reports/real-v2-parameter-tables-v1-evaluation.json
```

Six changes from Atomicwrites, Python Slugify and Cachetools were labeled before
running the unchanged `bef99db` analyzer. The original measurement is preserved:
**65 TP, 284 FP, 44 FN, 166 TN; 362/581 definitions selected**.

Bounded module-level `functools.partial` binding repaired **all 44 Slugify misses**,
while initially adding seven false positives. That intermediate baseline remains
preserved: **109 TP, 291 FP, 0 FN, 159 TN; 413/581 selected**.

Bounded argument-sensitive call filtering removed **exactly those seven false
positives**, retaining all affected selections: **109 TP, 284 FP, 0 FN, 166 TN;
406/581 selected**. That baseline remains preserved. Known
`allow_unicode=True` bypasses and early type-validation exits can filter resolved
call paths. Unknown/mutated arguments and other module/import fallback remain
conservative.

Bounded mapping fallback removed **11 unrelated FIFO/LRU/RR recommendations**
from the LFU case. Its preserved results are **109 TP, 273 FP, 0 FN, 177 TN; 395/581
selected**, including **13 of 22 uncertain definitions**. Draft-label precision is
109/382 (28.53%); recall is 109/109 (100%). Unknown receivers, shared mixins,
class-stored callables and initialization effects retain conservative evidence.
The other five v2 cases were unchanged; that stage retained 125 LFU, 31 descriptor
and 117 Slugify false positives. [Review status and exact controls](../docs/MAPPING_FALLBACK_REVIEW.md)
record independent human review as pending.

All original snapshots, labels, provenance, discrepancy annotations and all three prior
v2 baselines are unchanged. The separate
[`mapping-fallback-v1` baseline](../corpus/real-v2/baselines/mapping-fallback-v1.json)
records the mapping milestone’s source hashes, results and remaining mistakes.
The preserved [`test-discovery-v1` replay](../corpus/real-v2/baselines/test-discovery-v1.json)
pins the milestone 7 engine with exactly the same v2 measurement. The offline gate
verifies both historical receipts and the active baseline; it never accepts drift
automatically. V2 is **development/regression data**, not unseen validation. Labels
remain agent drafted, with no upstream tests executed. See
[current and historical v2 results](../docs/REAL_EVALUATION_V2.md) and the
[source-only review pack](../corpus/real-v2/REVIEW.md). Keep the full test suite as the
merge gate; these measurements do not establish that omitted tests are safe.

Milestone **9A** permits one bounded form of local callback: a direct, unrebound
function that only raises a literal builtin exception, passed to a source-known
plain constructor. The existing mapping proof must still exclude the changed
implementation. Exactly one additional LFU false positive is removed:
`tests/test_rr.py::RRCacheTest.test_rr_bad_choice`. LFU is **138/156 selected:
6 TP / 124 FP / 0 FN / 18 TN**, with all eight uncertain selections retained.
At that stage V2 was **394/581: 109 TP / 272 FP / 0 FN / 178 TN**, with 13/22 uncertain selected.
All retained evidence fields and the other five analyses are unchanged. The new
[`lfu-callback-v1` receipt](../corpus/real-v2/baselines/lfu-callback-v1.json) links the
preserved discovery receipt; no labels or old measurements change. See the
[source boundary and exact review](../docs/LFU_CALLBACK_REVIEW.md).

Milestone **9B** traces ordinary zero-argument descriptor binding to a separate
wrapper. It removes one false positive, leaving **35/154 selected** in the descriptor
case, with 0 TP, 30 FP, 0 FN and 116 TN. Five uncertain definitions remain selected
and three remain unselected. At that stage V2 selected **393/581** with **109 TP, 271 FP,
0 FN and 179 TN**, including 13 of 22 uncertain definitions. The other five
analyses and every retained evidence path match their predecessors.
[Descriptor refinement review](../docs/DESCRIPTOR_REFINEMENT_REVIEW.md)

The **9B Slugify slice** verifies a known literal legacy dispatch into an
unchanged source module. Boundary selection drops from **108/133 to 42/133**,
removing 66 false positives and retaining all 28 affected selections.
All three uncertain Boundary tests remain unselected. V2 now selects **327/581**
with **109 TP, 205 FP, 0 FN and 245 TN**, including 13 of 22 uncertain definitions.
The ASCII case and four other v2 analyses match their previous hashes.
[Source proof and exact recommendation changes](../docs/SLUGIFY_FALLBACK_REVIEW.md)

### Fresh-repository evaluation v3

`make evaluate-real-v3` replays six pinned changes from PyISO8601, Inflection and
Ordered Set, frozen before analysis against merged PR #10. First results:
**84/90 discovered definitions selected; 41 TP, 43 FP, 0 FN, 6 TN**. Draft-label
precision is 48.81%; recall is 100% only within that discovered inventory.
Those original metrics excluded 30 definitions in `test.py`; that inventory and all
historical baselines remain frozen. Milestone 7 adds bounded literal `test.py`
discovery with 30 new source-only draft labels established before expanded analysis.
The discovery milestone result is **85/120 selected; 42 TP, 43 FP, 0 FN, 23 TN**,
plus **12 uncertain definitions, none selected**. Only `test_pop` is newly recommended,
with conservative module/import evidence; the other five analyses are unchanged.
Milestone 9B preserves the complete measurement in a versioned engine replay.
The **9C literal rule-table slice** removes 14 Inflection rule-case false positives,
accounting independently for production and test parameter tables. All six affected
definitions remain selected. The **9C validator/export slice** removes four
PyISO8601 false positives while keeping both changed tests and two conservative
Hypothesis recommendations. The **9C parameter-table slice** removes 20
titleize case false positives while retaining its resolved call evidence.
The **set-cleanup follow-up** removes its last draft false positive after
auditing one literal set insertion and its `finally` cleanup in both revisions.
The **empty-string guard** follow-up excludes one Inflection rule-case
recommendation because the literal empty call returns before reading the
edited tables in both revisions. The **finite-set guard** follow-up proves
that all nine collected uncountability parameters return unchanged through
both helpers before either edited rule table is read. `inflection_rules` now
selects 6/22. Current v3 is **44/120 selected**, with **42 TP, 2 FP, 0 FN and 64 TN**.
All 12 uncertain definitions remain unselected.
Current output is `reports/real-v3-finite-string-guards-v1-evaluation.json`.
[Rule-table review](../docs/MODULE_DATA_REVIEW.md) · [Validator/export review](../docs/VALIDATOR_EXPORT_REVIEW.md) · [Parameter-table review](../docs/PARAMETER_TABLE_REVIEW.md) · [Set-cleanup review](../docs/SET_CLEANUP_REVIEW.md).
[Empty-string guard review](../docs/EMPTY_STRING_GUARD_REVIEW.md).
[Finite-set guard review](../docs/UNCOUNTABLE_GUARD_REVIEW.md).

The dashboard explains
static discovery scope and distinguishes zero discovery from zero recommendations.
All labels still await independent review. See [policy and preservation](../docs/TEST_DISCOVERY.md).
See [results and limitations](../docs/REAL_EVALUATION_V3.md).

The owner deferred the human developer pilot. `make pilot` prepares two snapshot
uploads for the [walkthrough](../docs/DEVELOPER_PILOT.md); no participant feedback is
claimed. Evaluation v3 and pilot preparation merged in
[PR #11](https://github.com/danielpan01/CodeImpact/pull/11), with post-merge CI passing.

### Fresh-repository evaluation v4

`make evaluate-real-v4` replays six changes from Humanize, IceCream and oyaml
under the original `test-files-v2` policy. It selects **92/105** discovered definitions
with **19 TP, 57 FP, 0 FN and 13 TN** against source draft labels. All 16
uncertain definitions are selected. A further **64** IceCream methods were
outside that policy.

`make evaluate-real-v4-unittest` replays the same snapshots under the active
`test-files-v3` policy. It discovers **169/169** definitions and selects **156**,
with **27 TP, 105 FP, 0 FN and 13 TN** and all 24 uncertain definitions selected.
All 64 newly discovered IceCream definitions receive conservative module/import
evidence. The additional draft labels were frozen before expanded analysis.
No upstream tests ran. The owner chose to skip the independent human-review
pilot, so the labels remain drafts.
[Results](../docs/REAL_EVALUATION_V4.md) · [Source label review](../docs/V4_REVIEW_PILOT.md)

`make evaluate-real-v4-variadic` checks the guarded variadic fallback proof.
The proof removes a module contribution in the closed-source synthetic controls.
The pinned IceCream timestamp case still selects **32/32** with 22 draft false
positives because initialization and frame-reader effects remain unproved.
[Timestamp replay](../docs/REAL_EVALUATION_V4.md#icecream-timestamp-successor)

`make evaluate-real-v4-parameter-rows` checks the inline pytest row proof.
It removes unrelated module-only recommendations in the closed-source controls.
The pinned Humanize small-delta case still selects **20/33** because its
package initialization and collection dependencies exceed that proof.
[Humanize row replay](../docs/REAL_EVALUATION_V4.md#humanize-inline-parameter-row-successor)

`make evaluate-real-v4-reexports` checks direct qualified calls through
passive source package initializers. Closed-source controls gain resolved
call evidence with the same selected IDs. The pinned Humanize case retains
its original evidence because the initializer uses uncaptured
`pkg_resources` behavior.
[Humanize re-export trace](../docs/REAL_EVALUATION_V4.md#humanize-explicit-re-export-successor)

The oyaml contextual-error audit retains all **18/18** recommendations. The
six dump paths end at the changed test module, and the pinned sources leave
PyYAML import and registration effects unproved.
[oyaml dump-versus-load audit](../docs/OYAML_DUMP_LOAD_AUDIT.md)

### Fresh-repository evaluation v5

`make evaluate-real-v5` replays four source-traceable changes from Cached
Property and Python SemVer. It selects **102 of 239** discovered definitions.
Against the frozen draft labels, it misses **33** affected definitions and
selects **52** unaffected ones. One uncertain definition is selected. Exact
selections, typed evidence and discrepancies are checked offline. Human label
review was skipped. [V5 results and source traces](../docs/REAL_EVALUATION_V5.md)

`make evaluate-real-v5-equality` replays the same drafts with bounded
exact-class equality resolution. It adds two resolved recommendations for
Python SemVer, bringing the v5 successor to **104/239** selected with **31
draft misses** and **52 draft false positives**. The original replay is
still available. [Equality evidence and remaining misses](../docs/REAL_EVALUATION_V5.md#exact-class-equality-successor)

The class-preserving factory replay adds eight Python SemVer tests whose
prerelease or build result reaches the edited equality wrapper. Its
v5 result is **112/239 selected**, with **23 draft misses**, **52 draft false
positives** and **one selected uncertain definition**. Both earlier replays
remain available. [Factory evidence and exact changes](../docs/REAL_EVALUATION_V5.md#class-preserving-prerelease-factories)

The first-assertion replay proves the first equality assertion when a
test continues afterward. Two additional tests reach the edited SemVer
wrapper, bringing v5 to **114/239 selected**, with **21 draft misses**,
**52 draft false positives** and **one selected uncertain definition**.
[Comparison lines and measured changes](../docs/REAL_EVALUATION_V5.md#first-equality-assertion)

The exact-class less-than replay adds two SemVer recommendations by
resolving the first call made by a `<` assertion. Its v5 replay selects
**116/239**, with **19 draft misses**, **52 draft false positives** and
**one selected uncertain definition**.
[Less-than evidence and measurements](../docs/REAL_EVALUATION_V5.md#exact-class-less-than-evidence)

The exact-class inequality replay adds one SemVer recommendation for a
direct `!=` assertion with an explicit `__ne__` binding. Its v5 replay selects
**117/239**, with **18 draft misses**, **52 draft false positives** and
**one selected uncertain definition**.
[Inequality evidence and measurements](../docs/REAL_EVALUATION_V5.md#exact-class-inequality-evidence)

The builtin dictionary replay adds one SemVer recommendation for a
direct `!=` assertion with an exact builtin dictionary on the right.
Its v5 replay selects **118/239**, with **17 draft misses**, **52 draft false
positives** and **one selected uncertain definition**.
[Dictionary inequality evidence](../docs/REAL_EVALUATION_V5.md#inequality-with-a-builtin-dictionary)

The literal pytest parameter replay adds two SemVer recommendations for
`<` assertions whose right operand is a parameter supplied with exact
builtin tuples or lists. That replay selects **120/239**, with **15 draft
misses**, **52 draft false positives** and **one selected uncertain
definition**. [Literal parameter evidence](../docs/REAL_EVALUATION_V5.md#less-than-with-literal-pytest-parameters)

The literal string parameter replay adds one SemVer recommendation for
a direct `<` assertion with an exact builtin string on the right.
That replay selects **121/239**, with **14 draft misses**, **52 draft false
positives** and **one selected uncertain definition**.
[Literal string evidence](../docs/REAL_EVALUATION_V5.md#less-than-with-literal-pytest-string-parameters)

The `pytest.raises` replay adds one SemVer recommendation for the
initial `__lt__` call in a supported `ValueError` context. That replay selects
**122/239**, with **13 draft misses**, **52 draft false positives** and
**one selected uncertain definition**.
[Raises comparison evidence](../docs/REAL_EVALUATION_V5.md#less-than-inside-pytestraises)

The greater-than replay adds one SemVer recommendation for the initial
`__gt__` call when the right operand is an integer literal inside
`pytest.raises(TypeError)`. That replay selects **123/239**, with **12 draft
misses**, **52 draft false positives** and **one selected uncertain
definition**.
[Greater-than evidence](../docs/REAL_EVALUATION_V5.md#greater-than-inside-pytestraises)

The keyed `min` and `max` replay adds four SemVer recommendations. Each
explains how a test reaches the comparison at a two-argument builtin call
through its helper, including when the inputs are equal. That v5
replay selects **127/239**, with **8 draft misses**, **52 draft false
positives** and **one selected uncertain definition**.
[Keyed comparison evidence and results](../docs/REAL_EVALUATION_V5.md#keyed-min-and-max)

The literal pytest table replay adds SemVer's `test_prerelease_order`.
Its seven rows produce one recommendation with both call hops proved in
each revision. That v5 replay selects **128/239**, with **7 draft
misses**, **52 draft false positives** and **one selected uncertain definition**.
[Literal table evidence and results](../docs/REAL_EVALUATION_V5.md#keyed-min-and-max-from-literal-pytest-tables)

The factory and dictionary table replay adds SemVer's
`test_should_parse_version_with_optional_minor_and_patch`. It proves the
initial equality call from the factory's source class to a dictionary
from the table. That v5 replay selects **129/239**, with **6 draft
misses**, **52 draft false positives** and **one selected uncertain definition**.
[Factory and dictionary evidence and results](../docs/REAL_EVALUATION_V5.md#factory-equality-with-literal-pytest-dictionaries)

The replacement replay adds SemVer's
`test_should_return_versioninfo_with_replaced_parts`. It proves that
keyword rows feed a fresh field dictionary and that normal construction
preserves the receiver's exact class. That v5 replay selects
**130/239**, with **5 draft misses**, **52 draft false positives** and
**one selected uncertain definition**.
[Replacement evidence and results](../docs/REAL_EVALUATION_V5.md#replacement-equality-with-literal-pytest-keywords)

The comparison helper replay follows a verified rich-comparison wrapper
past an early return when both exact instances have equal normalized
core fields. It adds two SemVer recommendations and gives one existing
recommendation resolved evidence. That v5 replay selects **132/239**,
with **3 draft misses**, **52 draft false positives** and **one selected
uncertain definition**.
[Comparison helper evidence and results](../docs/REAL_EVALUATION_V5.md#rich-comparison-paths-to-the-changed-helper)

The dictionary comparison helper replay adds a SemVer `!=` assertion
whose literal builtin dictionary binds the same source constructor and
produces equal normalized core fields. That v5 replay selects
**133/239**, with **2 draft misses**, **52 draft false positives** and
**one selected uncertain definition**.
[Dictionary conversion evidence and results](../docs/REAL_EVALUATION_V5.md#rich-comparison-through-literal-dictionary-conversion)

The namespace callback replay adds SemVer's
`test_should_process_parsed_cli_arguments`. The equal-version pytest row
reaches the changed comparison helper through the public CLI callback.
That v5 replay selects **134/239**, with **one draft miss**,
**52 draft false positives** and **one selected uncertain definition**.
[Callback evidence and results](../docs/REAL_EVALUATION_V5.md#literal-namespace-callbacks-through-the-cli)

The warning callback replay adds SemVer's
`test_should_raise_deprecation_warnings`. The two keyed comparison rows
reach the edited wrapper in both revisions. The current frozen v5 replay
selects **135/239**, with **zero draft misses**, **52 draft false positives**
and **one selected uncertain definition**.
[Warning callback evidence and results](../docs/REAL_EVALUATION_V5.md#keyed-callbacks-in-pytestwarns)

### Fresh-repository evaluation v6

`make evaluate-real-v6` replays six changes from XMLtodict, python-dotenv,
and tokenize-rt on the merged `060547c` engine. The first run selected
**239/399**, with **27 draft true positives**, **208 false positives**,
and **zero false negatives**. The separate
`make evaluate-real-v6-xml-declaration` replay removes 12 XMLtodict
recommendations for calls whose inputs bypass the edited behavior. It
selects **227/399** with **196 draft false positives**. The
`make evaluate-real-v6-xml-formatting` successor removes six more
recommendations for ordinary literal XML with proved boolean formatting
options. It selects **221/399** with **190 draft false positives**.
`make evaluate-real-v6-xml-attr-prefix` removes one more recommendation
per XMLtodict case by proving that `attr_prefix='!'` only changes local
attribute keys. It selects **219/399** with **188 draft false positives**.
`make evaluate-real-v6-xml-text-formatting` removes two more per XMLtodict
case by proving the local text key and newline separator paths. It selects
**215/399** with **184 draft false positives**.
`make evaluate-real-v6-xml-selective-cdata` proves literal name tuples
and explicit `False` on the ordinary text route. It removes six more
recommendations per XMLtodict case and selects **203/399** with **172
draft false positives**.
`make evaluate-real-v6-xml-cdata-callback` proves a test-local callback
that checks an ordinary element name against a bounded literal list of
exact strings. It removes one recommendation per XMLtodict case and
selects **201/399** with **170 draft false positives**. All 27 draft true
positives and four uncertain selections retain their evidence.
`make evaluate-real-v6-xml-postprocessor` proves two test-local integer
postprocessor patterns on the ordinary handler route. It removes three
recommendations per XMLtodict case and selects **195/399** with **164
draft false positives** and **zero false negatives**.
The `find_dotenv(usecwd=True)` rule excludes proved fallbacks in
closed source examples. In `make evaluate-real-v6-dotenv-usecwd`, the
frozen dotenv case retains all three candidate recommendations because
its package and test collection are outside the proved initialization
scope. The replay remains at **195/399**, with **164 draft false
positives** and **zero false negatives**.
`make evaluate-real-v6-tokenize-middle` proves that bounded numeric
source literals bypass edited f-string and template-string middle-token
handling. Twelve recommendations switch from resolved call evidence to
independent test-module fallback across the two tokenize-rt cases.
Selection counts stay at **195/399**.
`make evaluate-real-v6-pytest-registration` proves that the added marks
and tests leave the six numeric-input callers' collection unchanged. The
template-string case drops those six selections. The named-escape case
keeps them through its production-module initializer. V6 selects
**189/399**, with **158 draft false positives** and **zero false negatives**.
`make evaluate-real-v6-regex-initializer` also proves that the named-escape
regex and its sole production consumer cannot affect those six numeric-input
tests. V6 selects **183/399**, with **152 draft false positives** and
**zero false negatives**.
`make evaluate-real-v6-token-operations` proves that unchanged `Token`
and `Offset` operations stay outside the edited tokenizer paths. It
removes three recommendations from each tokenizer case. V6 selects
**177/399**, with **146 draft false positives** and **zero false negatives**.
`make evaluate-real-v6-regex-helpers` verifies unchanged literal regex
partition and string-prefix cases. It removes three recommendations
from each tokenizer case. V6 selects **171/399**, with **140 draft false
positives** and **zero false negatives**.
`make evaluate-real-v6-token-pipelines` verifies fresh token lists passed to
unchanged reverse iteration and string-part lookup. It removes three more
recommendations from each tokenizer case. V6 selects **165/399**, with
**134 draft false positives** and **zero false negatives** at that stage.
`make evaluate-real-v6-token-string-parts` verifies eight literal rows for
parenthesized strings and call boundaries. It removes two more recommendations
from each tokenizer case. V6 selects **161/399**, with **130 draft false
positives** and **zero false negatives** at that stage.
`make evaluate-real-v6-token-adjacent-strings` verifies four adjacent-string
searches and an exact multiline token list. It removes two more recommendations
from each tokenizer case. V6 selects **157/399**, with **126 draft false
positives** and **zero false negatives** at that stage.
`make evaluate-real-v6-token-versioned-fstrings` checks both sides of the
Python 3.12 version guard and the exact brace restoration for the two audited
f-strings in the template case. V6 selects **153/399**, with **122 draft false
positives** and **zero false negatives** at that stage.
`make evaluate-real-v6-token-cli` verifies the unchanged tokenizer CLI test
with a symbolic fixture file and seven exact stdout lines. V6 selects
**151/399**, with **120 draft false positives** and **zero false negatives**.
`make evaluate-real-v6-token-curly-escape` verifies the four literal brace
escape rows and removes the isolated test-module recommendation in the
template-string case. V6 selects **150/399**, with **119 draft false positives**
and **zero false negatives**. Both file-based roundtrip tests keep their
resolved converter evidence.
`make evaluate-real-v6-token-roundtrip` checks the frozen runner audit and
requires the full report to match the brace escape replay. Both roundtrip
recommendations remain selected because the historical checkout and test
process working directory could not be verified.
`make evaluate-real-v6-dotenv-values` pins the file and stream audit for
the loading-flag case. Both calls bypass the new guard on the visible
source route. Incomplete proof of collection keeps both test-module
recommendations, and V6 stays at **150/399** with **119 draft false
positives** and **zero false negatives**.
Independent label review is pending.
[V6 results](../docs/REAL_EVALUATION_V6.md) · [Source-only review pack](../datasets/real-v6/REVIEW.md)

`make evaluate-real-v6-suite` verifies all 22 v6 reports in one offline
run. It measures the 20 full profiles once each and preserves the
roundtrip and production-only dotenv audit checks. The standalone
targets and report filenames remain available.
[Suite measurements and usage](../docs/VALIDATION.md#batched-v6-offline-gate)

`make evaluate-real-v7` measures the merged analyzer on six unseen changes
from parse, schema, and zipp. It selects **417/519**, with **22 draft true
positives, 381 false positives, and zero false negatives**. All 14 uncertain
definitions were selected. V6 serves as development and regression data.
[V7 results](../docs/REAL_EVALUATION_V7.md) · [Source-only review pack](../datasets/real-v7/REVIEW.md)

`make evaluate-real-v7-format-directives` pins the first v7 refinement.
It removes two false positives for the isolated `%f` value edit, retaining
all three affected tests in the fractional-seconds case. V7 selects
**415/519**, with **379 draft false positives and zero false negatives**.
[Exact removals and proof boundary](../docs/REAL_EVALUATION_V7.md#fractional-seconds-directive-successor)

`make evaluate-real-v7-format-date-time` extends that proof to numeric date,
ordinal date, and clock literals. Four more draft false positives drop,
bringing v7 to **411/519** with **375 draft false positives and zero false
negatives**. [Literal date and time results](../docs/REAL_EVALUATION_V7.md#literal-date-and-time-successor)

`make evaluate-real-v7-format-timezone` extends the proof to two literal
UTC datetime tests. V7 selects **409/519**, with **373 draft false
positives and zero false negatives**. [UTC datetime results](../docs/REAL_EVALUATION_V7.md#literal-utc-datetime-successor)

`make evaluate-real-v7-format-multi-date` checks all six calls in the
literal date-capture test. V7 selects **408/519**, with **372 draft false
positives and zero false negatives**. [Date capture results](../docs/REAL_EVALUATION_V7.md#literal-date-capture-successor)

`make evaluate-real-v7-format-legacy-datetime` checks the seven legacy
datetime group-count calls. V7 selects **407/519**, with **371 draft
false positives and zero false negatives**. [Legacy datetime results](../docs/REAL_EVALUATION_V7.md#legacy-datetime-successor)

`make evaluate-real-v7-format-plain-captures` checks the exact fixed, named,
and mixed captures from three untyped literal formats. V7 selects **404/519**,
with **368 draft false positives and zero false negatives**.
[Plain capture results](../docs/REAL_EVALUATION_V7.md#plain-capture-successor)

`make evaluate-real-v7-format-repeated-captures` checks matching and
mismatching literal backreferences for untyped and decimal named fields.
V7 selects **400/519**, with **364 draft false positives and zero false
negatives**. [Repeated named capture results](../docs/REAL_EVALUATION_V7.md#repeated-named-capture-successor)

`make evaluate-real-v7-format-typed-captures` checks fixed and named
captures from literal decimal and word formats, including failed matches.
V7 selects **396/519**, with **360 draft false positives and zero false
negatives**. [Literal decimal and word capture results](../docs/REAL_EVALUATION_V7.md#literal-decimal-and-word-capture-successor)

`make evaluate-real-v7-format-aligned-captures` checks literal left-,
right-, and center-aligned captures with default space padding. V7
selects **392/519**, with **356 draft false positives and zero false
negatives**. [Literal aligned capture results](../docs/REAL_EVALUATION_V7.md#literal-aligned-capture-successor)

`make evaluate-real-v7-format-fixed-point` checks literal fixed-point
captures with sign flags, precision, and default width padding. V7
selects **390/519**, with **354 draft false positives and zero false
negatives**. [Literal fixed-point results](../docs/REAL_EVALUATION_V7.md#literal-fixed-point-successor)

`make evaluate-real-v7-format-deferred-match` checks immediate
evaluation of a fresh `Match` from literal `parse` and `search` calls.
V7 selects **388/519**, with **352 draft false positives and zero false
negatives**. [Deferred Match results](../docs/REAL_EVALUATION_V7.md#deferred-parse-match-successor)

`make evaluate-real-v7-format-findall` checks bounded literal iteration
with eager and deferred captures and explicit case sensitivity. V7
selects **385/519**, with **349 draft false positives and zero false
negatives**. [Literal `findall` results](../docs/REAL_EVALUATION_V7.md#literal-parse-findall-successor)

`make evaluate-real-v7-format-eager-search` checks eager search with
literal untyped and decimal captures, plus the audited start-offset miss.
V7 selects **382/519**, with **346 draft false positives and zero false
negatives**. [Eager search results](../docs/REAL_EVALUATION_V7.md#literal-eager-parse-search-successor)

`make evaluate-real-v7-format-literal-escaping` checks anchored literal
brace matches and untyped captures beside escaped punctuation. V7
selects **378/519**, with **342 draft false positives and zero false
negatives**. [Literal escaping results](../docs/REAL_EVALUATION_V7.md#literal-parse-escaping-successor)

`make evaluate-real-v7-format-untyped-flags` checks literal untyped
captures across newlines, Unicode text, and both case-sensitivity calls.
V7 selects **374/519**, with **338 draft false positives and zero false
negatives**. [Untyped capture and flag results](../docs/REAL_EVALUATION_V7.md#untyped-parse-capture-and-flag-successor)

`make evaluate-real-v7-format-hyphenated-fields` verifies that nine
unchanged literal-capture tests bypass the changed field-name handling.
V7 selects **365/519**, with **329 draft false positives and zero false
negatives**. Both added hyphenated-field tests retain direct evidence.
[Hyphenated-field results](../docs/REAL_EVALUATION_V7.md#parse-hyphenated-field-successor)

`make evaluate-real-v7-format-hyphenated-typed-captures` extends the
hyphenated-field proof to bounded decimal and word captures and repeated
named fields. Eight more recommendations drop. V7 selects **357/519**,
with **321 draft false positives and zero false negatives**.
[Typed and repeated capture results](../docs/REAL_EVALUATION_V7.md#parse-typed-captures-across-the-hyphenated-field-edit)

`make evaluate-real-v7-format-hyphenated-alignment` verifies 14 aligned
and fixed-point calls in both revisions. Six module-fallback recommendations
drop. V7 selects **351/519**, with **315 draft false positives**, zero false
negatives, and 14 uncertain selections.
[Per-test results and precision](../docs/REAL_EVALUATION_V7.md#parse-alignment-and-fixed-point-captures-across-the-hyphenated-field-edit)

`make evaluate-real-v7-guarded-writes` removes one array-rendering
recommendation from each pinned Schema change. V7 selects **349/519**, with
22 draft true positives, 313 false positives, zero false negatives and
14 uncertain selections. On the separately frozen Pathvalidate slice,
the candidate, merged main and a changed-module baseline all selected 9/9.
[Schema proof and fresh comparison](../docs/REAL_EVALUATION_V7.md#schema-guarded-dictionary-writes)

`make evaluate-real-v7-suite` verifies all 20 v7 profiles in one offline
run. It writes the same reports as the standalone targets and passes
each verified report to its immediate successor. [Suite measurements and usage](../docs/VALIDATION.md#batched-v7-offline-gate)


## Analyzer evaluation v8

`make evaluate-real-v8` replays four frozen changes from iniconfig,
classify-imports and Identify. It compares the 9064e24 baseline, merged 5d72878
analyzer and one-hop changed-module baseline. The recorded results are 63 TP,
59 FP, zero FN and four TN for both analyzer revisions, plus three uncertain
selected definitions. The one-hop baseline has 63 TP, 56 FP, zero FN and seven
TN, plus two uncertain selected definitions. The fresh labels remain drafts and
independent review is pending. [V8 dataset and protocol](../datasets/real-v8/PROTOCOL.md) ·
[Results and largest error groups](../docs/REAL_EVALUATION_V8.md)

The filename-dispatch successor removes the two explicit filename-only tests in
Identify when the pinned Git trees establish the otherwise omitted package
initializer. V8 now serves as regression data. It selects 123/129, with 63 draft
TP, 57 FP, zero FN, six TN and three uncertain selections. Uploaded snapshots
with the same missing import keep their conservative evidence.
[Proof and replay](../docs/REAL_EVALUATION_V8.md#identify-filename-only-cli-dispatch)

The cached-descriptor audit retains Classify-imports' `repr` recommendation.
The key getter is lazy, but the changed descriptor is installed when the test
module imports the library. The analyzer now retains import evidence for a
bounded fixture-setup dependency found in synthetic controls. All four v8 case
reports match the Identify successor. [Audit and scope](../docs/REAL_EVALUATION_V8.md#classify-imports-cached-descriptor-audit)


## Analyzer evaluation v9

`make evaluate-real-v9` compares two frozen analyzers and one-hop changed-module selection on four fresh cached-descriptor changes. Both analyzers selected the same 26 of 65 definitions, including one draft-affected, 16 draft-unaffected and nine uncertain tests. The sole affected test was directly edited. The registration successor retains PyBotB's eleven module paths. Fixture construction and endpoint calls cross an unpinned transport boundary. A closed synthetic fixture distinguishes peer calls from reads of an edited getter. [V9 results and coverage limits](../docs/REAL_EVALUATION_V9.md)

CodeImpact resolves all six PDM fixture marks. Their provider constructs projects through a factory that installed plugins can replace, so the six getter-dependent tests remain missed. A separate authored control proves a cold cached-property read when the provider directly returns a fresh instance of a known class. The receiver replay records both graph edges and the resulting recommendation separately from PDM’s unchanged 211/391 selections. [Source audit and measurements](../docs/FIXTURE_GETTER_VALIDATION.md#fixture-supplied-receivers)

A fixture-first search across 16 unused repositories and two cutoff trees per repository yielded no qualifying getter-body edit with a cold fixture-supplied receiver and an unchanged marked consumer. Fresh getter-specific recall remains unmeasured. [Search evidence and coverage limits](../docs/FIXTURE_GETTER_VALIDATION.md#fresh-search-for-a-source-constructed-receiver)

The companion PDM CLI audit traced a captured command to the edited registration method. Earlier fixture setup and imports leave the runtime command binding unresolved in both revisions. The follow-up benchmark measures resolved and conservative recommendations at fixed test budgets. [Source trace and proposed benchmark](../docs/PDM_COMMAND_REGISTRATION.md)

At ten slots per change across three fresh repositories, the combined ranking found 19 of 38 draft-affected unchanged definitions in 22 picks. Resolved-only found nine in ten picks. The offline report preserves every pick, miss and revision witness at four budgets. [Fixed-budget results and reproduction](../docs/FIXED_BUDGET_RANKING.md)

In a separate two-test authored case, a fresh dictionary models file presence at the settings lookup. The rewrite test takes the first slot, and both calls remain in the graph. [Controlled settings replay and exact picks](../docs/FIXED_BUDGET_RANKING.md#controlled-settings-file-creation-and-rewrite)

## Quality checks

```sh
make check
make evaluate
make evaluate-real
make evaluate-real-v2
make evaluate-real-v3
make evaluate-real-v4
make evaluate-real-v4-unittest
make evaluate-real-v4-variadic
make evaluate-real-v4-parameter-rows
make evaluate-real-v4-reexports
make evaluate-real-v5
make evaluate-real-v5-equality
make evaluate-real-v5-factories
make evaluate-real-v5-first-assertion
make evaluate-real-v5-less-than
make evaluate-real-v5-inequality
make evaluate-real-v5-dictionary-inequality
make evaluate-real-v5-parameterized-less-than
make evaluate-real-v5-string-parameter-less-than
make evaluate-real-v5-raises-less-than
make evaluate-real-v5-raises-greater-than
make evaluate-real-v5-keyed-extrema
make evaluate-real-v5-keyed-parameters
make evaluate-real-v5-parameter-dictionary-equality
make evaluate-real-v5-parameter-replace-equality
make evaluate-real-v5-comparison-helper
make evaluate-real-v5-dictionary-comparison-helper
make evaluate-real-v5-namespace-callback
make evaluate-real-v5-warning-callback
make evaluate-real-v6-suite
make evaluate-real-v7-suite
make evaluate-schema-validation
make evaluate-real-v8
make evaluate-real-v8-filename-dispatch
make evaluate-real-v8-descriptor-fixtures
make evaluate-real-v9
make evaluate-real-v9-cached-registration
make evaluate-fixture-getter-validation
make evaluate-fixture-marks
make evaluate-fixture-receivers
make evaluate-fixed-budget
make evaluate-fixed-budget-isort-audit
make evaluate-settings-budget
make evaluate-branch-ranking
make evaluate-fixture-stream-budget
make evaluate-literal-parser-ranking
make evaluate-fresh-method-budget
make evaluate-real-fresh-method
make evaluate-consumed-generator
make evaluate-sqlparse-generator
make evaluate-outer-generator
make evaluate-inner-generator
make evaluate-lexer-rule
make evaluate-split-registration
make evaluate-eager-sql
make evaluate-joined-sql
make evaluate-heldout-ranking
make evaluate-local-receiver
make evaluate-bound-alias
make evaluate-real-bound-alias
make evaluate-package-method
make evaluate-module-fixture
make evaluate-export-list
make evaluate-real-export-list
make evaluate-export-membership
make evaluate-real-export-membership
make evaluate-export-reader-history
make evaluate-trendspyg-membership
make evaluate-export-loop
make evaluate-data-read-ties
make evaluate-export-equality
make evaluate-ulid-mock-api
make evaluate-fixture-instances
make evaluate-real-fixture-instances
make evaluate-inherited-members
make evaluate-real-inherited-members
make evaluate-construction-members
make evaluate-local-class-members
make evaluate-inherited-read-ties
make evaluate-setup-properties
make evaluate-evidence-priority
make evaluate-annotation-impact
make evaluate-postponed-imports
make evaluate-test-package-alias
make evaluate-guarded-typing
make evaluate-initialization-impact
make evaluate-formatter-exports
make evaluate-returned-wrappers
make evaluate-retry-wrappers
make evaluate-retry-cells
make evaluate-async-dispatch
make evaluate-retry-policy
make evaluate-policy-transfer
make verify-pilot
cd web
npm run install:browsers
npm run test:e2e
npm run format:check
# Canonical Linux ARM64 visual/accessibility gates (Docker required):
npm run quality:container -- visual
npm run quality:container -- a11y
```

### Review the semantic flow experiment

See [two engines side by side](../docs/DASHBOARD_REVIEW.md#semantic-review-screenshots).
A compact local file preserves ranks, withheld paths, changed operations
and unresolved evidence. Search and change budgets in the browser.
Existing comparison files still open.

```sh
make export-semantic-comparison CASE=recv_nested REFERENCE=receivers CANDIDATE=combined OUTPUT=nested.json
make dev
```

At [the comparison viewer](http://127.0.0.1:5173/?compare), open
`nested.json` and select **Removed**. The first malformed key fails
before the edited setter. Compare the retained old explanation with the
two exception sites. [Step-by-step guide](../docs/USAGE.md#compare-two-offline-recommendations)

In [408 development cases](../datasets/semantic-flow-v1/README.md),
the offline successor withheld 111 draft false positives and recovered
two unchanged tests under a specified aiohttp scenario. On [18 new
repositories](../datasets/semantic-flow-v1/FRESH.md), all engines tied.
Unchanged classified precision was 91/197 and recall was 91/149.
The six uncertain picks occupy budget slots. Independent review
is pending. The candidate remains offline. Ordinary recommendations
and scoring are unchanged.

```sh
make evaluate-semantic-flow
make audit-semantic-flow
make verify-semantic-determinism
```

### Inspect stored calls and receiver dispatch

The [offline receiver study](../datasets/receiver-dispatch-v1/README.md)
recovers torrentool's `test_decode_simple`. It traces a stored class
method through the list terminator to the edited stack operation.
Two separate checks withhold twelve LocalizationKit and four tomlparse
draft false positives. Compare a dedicated validator with the retained
registry caller, or follow the missing-file attempt.

```sh
make evaluate-receiver-dispatch
make compare-receivers CASE=arg_bencode TEST=tests/test_bencode.py::test_decode_simple
make compare-receivers CASE=arg_tokens TEST=tests/test_key_length.py::test_key_length
make compare-receivers CASE=arg_tokens TEST=tests/test_base_calls.py::test_base_call
make compare-receivers CASE=arg_config TEST=tests/test_argparse.py::TestArgparse.test_missing_toml
```

On [three fresh changes](../datasets/receiver-dispatch-v1/FRESH.md), all
14 arms tied at every cutoff. Uncapped classified precision was 22/24
whole-head and 18/20 unchanged. Recall was 22/22 and 18/18. These
draft source judgments await independent review. The required fresh
gain failed. Production behavior is unchanged.
See the [review guide](../datasets/receiver-dispatch-v1/GUIDE.md) and
[resource measurements](../datasets/receiver-dispatch-v1/PERFORMANCE.md).

### Inspect argument-sensitive helper dispatch

The [405-case offline comparison](../datasets/argument-dispatch-v1/README.md)
recovers ten unchanged Partial JSON Parser definitions. A separate
input check removes two Readsql and four Poyo draft false positives.
Inspect the call on each side, the short-circuit control, or the
original witness for a withheld recommendation.

```sh
make evaluate-argument-dispatch
make compare-arguments CASE=helper_partial TEST=tests/test_examples.py::test_fix
make compare-arguments CASE=helper_partial TEST=tests/test_examples.py::test_fix_fast
make compare-arguments CASE=helper_poyo TEST=tests/test_parser.py::test_parse_list_objects
make compare-arguments CASE=helper_poyo TEST=tests/test_parser.py::test_parse_string
```

On [four fresh changes](../datasets/argument-dispatch-v1/FRESH.md) all
13 orders tied. Uncapped classified precision was 12/49 whole-head
and 10/47 unchanged. Recall was 12/13 and 10/11. Nine uncertain picks
were excluded from precision in each pool. These are source judgments
awaiting independent review. All [resource limits](../datasets/argument-dispatch-v1/PERFORMANCE.md)
passed this trial. The required strict fresh gain failed. The candidate
remains offline with no production ranking or schema change.

### Inspect exported calls and loop entry

The [401-case offline study](../datasets/exported-helper-v1/README.md)
recovers eight unchanged Split Folders tests. Pick a test to inspect
its package binding, input validation and counts from both Git trees.
The edited comparison is reached for every possible first directory.
Its result stays the same on these inputs. A separate Valideer trace
shows why a builtin type stops earlier than a predicate, while all
52 draft false positives retain a separate collection path.

```sh
make evaluate-exported-helper
make compare-helper BUDGET=3
make compare-helper TEST=tests/test_split.py::test_split_fixed_oversample_unbalanced
make compare-helper CASE=batch_factory CANDIDATE=factory TEST=valideer/tests/test_validators.py::TestValidator.test_int
make compare-helper CASE=helper_partial TEST=tests/test_examples.py::test_fix FORMAT=json
```

All eleven orders tied on [four fresh changes](../datasets/exported-helper-v1/FRESH.md).
Uncapped whole-head classified precision was 39/45 and recall was 39/49.
For unchanged tests these were 38/44 and 38/48. Ten affected definitions
were missed and six draft false positives remained. Independent review
is pending. There was no fresh gain, and the python-aioretry and
Riprova timing limits failed. Production behavior stays unchanged.
See the [comparison guide](../datasets/exported-helper-v1/GUIDE.md) and
[Riprova measurements](../datasets/exported-helper-v1/PERFORMANCE.md).

### Inspect fixture-backed batch processing

The [offline batch study](../datasets/batch-pipeline-v1/README.md) adds
two Cucco tests at ranks 4 and 5. Both reach the changed normalization
loop with a line from the same pinned file. The directory proof needs
one eligible file, regardless of enumeration order. The two watcher
tests remain uncertain because starting a thread cannot establish
callback delivery.

```sh
make evaluate-batch-pipeline
make compare-batch CASE=pkg_cucco BUDGET=5
make compare-batch TEST=tests/test_batch.py::TestConfig.test_process_files
make compare-batch TEST=tests/test_batch.py::TestConfig.test_watch FORMAT=json
make compare-batch CASE=batch_split REFERENCE=shipped
```

The [first fresh comparison](../datasets/batch-pipeline-v1/FRESH.md)
covered two wildcard changes, including an edited first-match predicate.
No batch change qualified. All nine orders tied at 11/63 classified
precision and 11/19 recall across whole heads, or 10/62 and 10/18
after filtering direct edits. These are draft source judgments.
The candidate also exceeded Riprova’s 20% resource limit (+27.679%
against shipped). It stays offline. Production selection and ranking
are unchanged.

### Inspect package calls and ordered matchers

The [offline package study](../datasets/package-dispatch-v1/README.md)
recovers five Persian converter tests and three Filetype tests on
development data. The Filetype evidence shows when earlier matchers
continue and whether the edited comparison runs. The formatter trace
distinguishes the selected class but leaves 13 Colorlog draft false
positives unresolved.

On three previously unused changes every arm selected the same 14
affected and five unaffected tests, missing two Cucco batch callers.
The draft fresh result falls short of the promotion requirement.
Production selection and ranking stay unchanged.

```sh
make evaluate-package-dispatch
make compare-package CASE=scope_persian CANDIDATE=exports BUDGET=3
make compare-package CASE=scope_image TEST=tests/test_types.py::TestFileType.test_guess_heic
make compare-package CASE=scope_image TEST=tests/test_types.py::TestFileType.test_guess_jxl
make compare-package CASE=pkg_cucco REFERENCE=shipped FORMAT=json
```

[Export paths](../datasets/package-dispatch-v1/EXPORTS.md) ·
[Matcher order](../datasets/package-dispatch-v1/REGISTRY.md) ·
[Formatter setup](../datasets/package-dispatch-v1/FORMATTER.md) ·
[Fresh comparison](../datasets/package-dispatch-v1/FRESH.md)

### Review module fallbacks locally

The [offline module study](../datasets/module-scope-v1/README.md) asks
whether a test depends on initialization, registration or an edited
body. On 11 historical changes it removed 13 Backoff and three
Cachetools draft false positives. Unchanged classified precision rose
from 161/319 to 161/303 with 161/161 affected tests retained. The
five fresh changes tied both baselines at 17/30 precision and 17/25
recall. The candidate stays offline. The production analyzer, ranking,
viewer and report formats are unchanged.

Compare two tests that share a module path. The first bypasses the
edited definitions. The second creates a local class outside the proof.

```sh
make compare-scope CASE=backoff_giveup FILTER=removed
make explain-scope CASE=backoff_giveup TEST=tests/test_backoff.py::test_on_predicate
make explain-scope CASE=backoff_giveup TEST=tests/test_backoff.py::test_on_predicate_max_time
make compare-scope GROUP=fresh POOL=unchanged BUDGET=5
make evaluate-module-scope
```

[Inspection options](../datasets/module-scope-v1/GUIDE.md) ·
[Every exclusion](../datasets/module-scope-v1/REMOVALS.md) ·
[Fresh misses](../datasets/module-scope-v1/FRESH.md) ·
[All measured budgets](../datasets/module-scope-v1/METRICS.md)

### Inspect HTTP evidence locally

The offline [HTTP dispatch study](../datasets/http-dispatch-v1/README.md)
recovers 25 of the previous 27 missed aiohttp-retry definitions under
the documented setup assumptions. It removes seven HTTPX validation
recommendations and moves the failed async request from rank 47 to 1
among unchanged tests. These are development results against draft labels.
The shipped analyzer and report schemas are unchanged.

```sh
make check-fast
make audit-accuracy
make evaluate-http-dispatch
make compare-impact CASE=httpx_retry_sleep REFERENCE=transfer CANDIDATE=combined BUDGET=5 POOL=unchanged
make explain-impact CASE=aiohttp_methods TEST=tests/test_client.py::test_additional_params ENGINE=combined
make compare-impact FORMAT=json > reports/httpx-comparison.json
```

Open [the local comparison](http://127.0.0.1:5173/?compare) with
`make dev` running and choose the exported JSON. The browser reads the file
locally. [More commands and reproducibility](../datasets/http-dispatch-v1/GUIDE.md).
Run `make setup-python` once for an older virtual environment to install
the locked test runners. `make check` remains the full release check.

### Compare a pinned test budget locally

Run from the repository root after setup. Reading the pinned comparison
does not require a checkout of either upstream project or a running service.

```sh
make compare-policy CASE=aioretry_policy BUDGET=5 POOL=unchanged
make compare-policy CASE=aiohttp_methods BUDGET=3 REFERENCE=shipped
make compare-policy CASE=httpx_retry_sleep BUDGET=10 POOL=whole_head FORMAT=json
```

The first command compares the frozen retry rule with the offline successor.
Two receiver calls replace two helper calls. All five are draft affected.
The second shows new setup paths. The last shows the unchanged blind
result. Choose 1, 3, 5, 10 or `all`. The JSON also includes the missed
affected IDs. An unknown operation means the stored path does not
establish its location. [Scope, evidence and limitations](../datasets/policy-transfer-v1/README.md)

The fresh python-decouple benchmark compares branch-sensitive rankings at 1, 3, 5 and 10 slots and isolates production and test edits. [Results and source evidence](../docs/BRANCH_RANKING.md)

The authored direct-stream benchmark recovers the sole quoted-input test at the first slot. The real python-decouple production-only projection still has zero selections. [Fixture evidence and picks at every budget](../docs/BRANCH_RANKING.md#authored-direct-stream-to-constructor-benchmark)

[GitHub Actions](https://github.com/danielpan01/CodeImpact/actions/workflows/ci.yml) is configured to run Python linting and formatting, strict type checks, application tests, the frontend production build, all offline evaluations, and desktop/mobile browser tests. Firefox and WebKit release checks accompany the complete Chromium suite. Milestone 6 adds local production-server verification and built-UI access checks. Milestone 8C adds a separate pinned Linux ARM64 job with a bounded matrix of reviewed screenshot comparisons and rendered WCAG A/AA scans. [Canonical setup, baseline review and failure artifacts](../docs/FRONTEND_MILESTONE8C.md) include the Colima context commands for this Mac and optional native previews. The [validation record](../docs/VALIDATION.md) distinguishes observed local results from remote CI runs. Check Actions for the exact commit being reviewed.

## Scope & next steps

CodeImpact is a developer review tool. Static Python analysis covers bounded patterns for runtime imports and pytest fixtures. Dynamic dispatch, computed imports, inheritance, and re-exports can still hide dependencies. Scores express review priority, not failure probability; a missing path does not establish safety. **Keep the complete test suite as the merge gate.**

[Frontend milestones 1 and 2](../docs/FRONTEND_ROADMAP.md) merged in
[PR #7](https://github.com/danielpan01/CodeImpact/pull/7) and
[PR #8](https://github.com/danielpan01/CodeImpact/pull/8) after CI passed.
Milestone 3 merged in [PR #9](https://github.com/danielpan01/CodeImpact/pull/9) after
CI passed: shared light/dark themes, saved appearance,
touch/focus refinements, clearer error recovery and same-snapshot retry, plus
cross-browser release checks and refreshed screenshots. Filtering and themes change
only the display; exports retain the complete report.
The owner waived the separate developer walkthrough; no independent usability study
or accessibility certification is claimed.

Bounded mapping fallback merged in [PR #10](https://github.com/danielpan01/CodeImpact/pull/10)
with post-merge CI passing. Fresh evaluation v3 and pilot preparation merged in
[PR #11](https://github.com/danielpan01/CodeImpact/pull/11). Milestone 6 adds measured
performance, bounded worker processes, pilot access controls and local deployment
verification, completing its local scope. The owner deferred live hosting and the human developer pilot;
source-label review is still pending. GitHub App authorization, persisted jobs and
cross-request caching are not implemented.
General dynamic dispatch and further fallback precision remain separate work.
The [November 15 repository review](../docs/REPOSITORY_REVIEW.md) confirms the implemented
roadmap and records a phone-layout refinement. Milestone 7 implements bounded `test.py` discovery and explicit scope,
with new labels and measurements that preserve all historical baselines. Visual refinement
8A merged in PR #13, including the phone regression and CI timeout fix. Milestone
8B merged in PR #14 with searchable, grouped diagnostics and unchanged report data.
**8C merged in [PR #15](https://github.com/danielpan01/CodeImpact/pull/15)**,
with [post-merge CI passing](https://github.com/danielpan01/CodeImpact/actions/runs/43808633061).
Its pinned visual/accessibility gates remain active. Milestone 7 merged in
[PR #16](https://github.com/danielpan01/CodeImpact/pull/16).
The **9C literal-table and validator/export slices** merged in PRs #20 and #21.
See the [parameter-table results](../docs/PARAMETER_TABLE_REVIEW.md),
[frontend direction](../docs/FRONTEND_ROADMAP.md#visual-direction), and ordered
[next-step roadmap](../docs/BUILD_PLAN.md) for acceptance criteria and deferred pilot gates.

Direct function-local imports, aliases, relative imports and `src/` layouts are supported within the [documented scope](../docs/ARCHITECTURE.md#bounded-function-local-imports). The [module binding scan](../docs/ARCHITECTURE.md#bounded-module-level-rebinding) requires one direct import and no competing module-scope bindings; bare annotations and separate function/class body bindings do not invalidate it. Conditional imports, competing bindings and closure propagation remain conservative. The bounded selection filter is documented in [Architecture](../docs/ARCHITECTURE.md#scoped-aggregate-fallback). Unsupported initialization and protocol changes retain conservative fallback; the [argument-tracking boundary](../docs/ARCHITECTURE.md#bounded-constructor-and-factory-arguments) documents the exclusions now supported.

Exports contain the full before/after source of changed files, including content outside bounded on-screen previews.

## Project guide

- [Analyzer and API](../src/codeimpact/) · [Dashboard](../web/) · [Tests](../tests/)
- [Usage](../docs/USAGE.md) · [Architecture](../docs/ARCHITECTURE.md) · [Validation](../docs/VALIDATION.md)
- [Local deployment](../docs/DEPLOYMENT.md) · [Measured performance](../docs/PERFORMANCE.md)
- [Corpus guide and measured results](../docs/CORPUS.md) · [Authored cases](../corpus/cases/)
- [Contributing](../CONTRIBUTING.md) · [Security](../SECURITY.md) · [Roadmap](../docs/BUILD_PLAN.md)

Built by [Daniel Pan](https://github.com/danielpan01).

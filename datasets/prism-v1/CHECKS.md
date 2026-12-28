# Local verification · Prism v1

[Protocol](RELEASE.md) · [Observed results](METRICS.md) · [Safety review](REVIEW.md) · [Timings](PERFORMANCE.md)

The starting branch was main at `7a331d45cbd0f3fced9fdbf0d5ce9ba94d75d7e0`
with a clean working tree and the same remote main. [The hosted run](https://github.com/danielpan01/codeimpact/actions/runs/52184709569)
covers the merged Horizon baseline only. This record concerns the subsequent
local changes. No upstream project was imported, installed, checked out or
tested. Snapshot parsing can produce syntax warnings on inert upstream text.

## Artifact integrity

The starting inventory and review anchors are in [baseline.json](baseline.json).
The original 25 examples and each historical study stay in the original dataset.
The audit joins references in memory and checks both revisions independently.
All 1,777 inventoried paths must match their original digests. The unsupported
`horizon_082` pair has competing `sockslib.py` and `sockslib/__init__.py`
in each revision. The 12 labels are preserved outside the scoring population.

| Stable artifact | SHA-256 |
| --- | --- |
| `freeze.json` | `06515e9e3e4ec818fd19b2c81b412be0e81e1efebb19fdfbbb77542e1424bdf2` |
| `fresh-first.json` | `cc5fd3fb145ca7633aa96f4172c472dd51239782fd382a87f377f4ee68001cad` |
| `reports/prism-v1.json` | `a507a196e5c0de50f0b5c8fc75c07a9c56fef499837cb760ea401b965bb0e8c5` |
| `reports/prism-inventory-v1.json` | `e7d95d993ccbbc721ce478672ac39381113a014d5fdca32b68b124b35b053121` |
| `reports/prism-matrix-v1.json` | `52dd36297f98dd9bb56f2b42feed30bebfa515a5def6e69b0ff33abe62684dbc` |
| `reports/prism-summary-v1.json` | `20caac20da34b7f60d2f7287fb1d833a10b0de8853387e6c51f9e2d275187ffe` |
| `reports/prism-sensitivity-v1.json` | `d2674ac6c7c2ac0a61104ba04f34ff1500a05323946ace375dacedc3d51dd968` |
| `pins.json` | `d6ea4f43d3ca89aab493c9c889d991bd11860c6e05b41fd981c7ba58d9372e06` |
| `resources.json` | `1f98eb654ab1b236cc87d18e66f28d75e989aea50efbac1a15d391a839b96475` |
| `reports/prism-release-v1.json` | `831aa5cc173686ff6832daa299020ab33dd73d51d9c181efde637c8dc2132253` |
| `web/src/prism-index.json` | `240a59c03fe08704ee6bb3f5b78f470262fbc331aaa99e548ce6847c4e0c9143` |
| `web/src/prism-stops.json` | `2f9da8371798080b5c53984828824440ecf4748c7e85f342d878e300ef91beac` |

The first observation was reserved with exclusive creation. The prediction
replay regenerates the first, report, matrix, summary, error inventory and
sensitivity products. The standalone release audit combines the stable gate
inputs with the pinned first trial and the separate negative safety review.
Profiling costs, worker durations, process IDs, host context and the browser
reader timer are outside the stable predictions.

## Local gates

### Independent checks

* `make verify-prism-source` and `make verify-prism-safety` passed. The
  source capture emitted 166 syntax warnings from the analyzed text.
  The original six Horizon failures and the Atlas package collision have
  explicit authored controls. Separate pre-freeze tests caught unsafe
  path method replacement, manually invoked parameterized helpers, broken
  import ordering and eager declarations. No target code was executed.
* `make evaluate-prism-development`, `make evaluate-prism` and
  `make verify-prism-first` passed. The fresh reservation preceded
  prediction. No case was replaced, and no measured inference or label
  was changed afterwards. The analytical audit checked 44 preceding
  obligations (16 driver, 16 bypass, 11 callable, one lookup) and 25 new
  claims (19 conditional additions, six withdrawals). None of these
  were rejected by the frozen verifier. There were zero restorations
  on measured cases. Outside that set, the independent authored review
  rejects five decisions accepted by both passes.
* The search recorded 2,501 development and 224 prospective per-test
  abstentions. Thirteen development cases exceeded a case-level bound.
  See [diagnostics](METRICS.md#abstentions). A stop does not justify
  omission. On new projects, 65 of the 112 unchanged selections carry
  conservative evidence and 47 have a resolved path.
* `make verify-prism-determinism` matched every pinned artifact in
  eight independent processes, covering seeds 11 and 73, normal and
  reversed input order, and cold and prepared inference and verification.
  The original gate inputs are part of the summary hash. The later safety
  and timing decision has a separate deterministic digest.
* `make review-prism`, `make review-horizon` and `make review-atlas`
  reproduced the documented vetoes. The following commands each returned
  1 by design. These results prohibit release.

```sh
.venv/bin/python -m scripts.review_atlas --require-safe
.venv/bin/python -m scripts.review_horizon --require-safe
.venv/bin/python -m scripts.review_prism --require-safe
```

### Local comparison checks

The semantic comparison export for `recv_number` passed. The previous
Lifecycle, Atlas and Horizon streams passed respectively 3,632, 2,898
and 3,048 comparisons. The Lifecycle reader counted 32 historical
missing records. These were left explicit. The new reader accepted
2,144 files, 15,966 rows, 674 traces, zero missing records and a maximum
of 154,839 bytes. The last stream took 249.5 seconds with 10.86 seconds
inside the reader, under concurrent load. Separate CLI smoke checks
verified the unavailable pair, DMR bindings, inventory bytes, console
delivery and subtitle withdrawal exports.

```sh
make export-semantic-comparison CASE=recv_number OUTPUT=reports/number-review.json
make verify-lifecycle-comparisons
make verify-atlas-comparisons
make verify-horizon-comparisons
make verify-prism-comparisons
```

The Node runtime warned that TypeScript stripping is experimental.
The new CI job uses Node 24 and checks the preceding job's Horizon
artifact against its sealed digest. Only the verified projection is
reused. Each determinism run builds its own successor analysis.

### Software gates and adverse observations

The first full local Python run started while Prism was being developed.
A worker holding an earlier producer schema loaded a checker requiring
the new `unsupported` field. It reported 16 failures, 8,296 passes, one
skip and 97 warnings. The initial fast run found a different problem.
Adding the two new notices to the old four-entry attribution file failed
the Horizon inventory assertion. The original file is now byte-identical.
The two new notices live in their own verified file. All 11 focused
attribution and export checks passed. The corrected `make check-fast`
passed 3,664 tests with six warnings, then the authored and fixed-budget
evaluations. No historical assertion or timeout was relaxed.

The Linux-only address-space control passed in the Python 3.12.16
Linux ARM64 container. The native pilot check verified readiness, public
demo, static UI, protected analysis and exact report output over localhost.
There was no deployment.

The first focused attribution check launched the wrong global Chromium
location. Using the project's installed browsers with `npm run test:e2e`
reproduced two genuinely missing notices. The final UI exposes the bundled
attribution in both formats. On Linux ARM64 the first accessibility run
timed out on phone-dark Diagnostics after capturing its axe data. A complete
repeat with the original timeouts and one worker passed 144/144 in 807.83
seconds. Both runs collected 144 reports, zero violations and 50 incomplete
contrast checks outside the Prism cases. None of the eight Prism cases
had incomplete results. Automated scans cannot replace manual review.

```sh
make test-prism
make check-static
make check-fast
make check
make verify-pilot
cd web
npm run format:check
npm run build
npm run test:e2e
CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact npm run quality:container -- visual
CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact npm run quality:container -- a11y
```

The separate full object-store replay also passed. It took 65 minutes
19 seconds under load and emitted 738 syntax warnings. It uses the private
local bare stores from the original acquisition and makes no network call.
Those stores are unnecessary for the normal CI and study replay.

```sh
.venv/bin/python -m scripts.prism_screen --mirrors /path/to/original/bare/stores
```

The final Linux visual suite passed all 32 comparisons against the unchanged
baselines in 70.72 seconds. The original run also passed 32. The native
browser run passed 557 of 558 tests, including all 20 Prism checks on
desktop, mobile, Firefox, WebKit and phone WebKit. A review-plan reload
timed out while still loading the demo in the concurrent run. The same
assertion passed in 3.8 seconds on the isolated repeat. The browser tools
logged runtime warnings about color environment flags and a deprecated
Starlette test client dependency. They do not supply a WCAG certification.

```sh
cd web
npm run test:e2e -- --last-failed --workers=1
npm run test:e2e -- --workers=1
```

The complete one-worker browser run then passed all 558 tests with
zero skips in 16.3 minutes. The production type check, build and formatting
passed. All 20 Prism checks ran in both complete browser sessions.

The full native `make check` rerun used four fresh workers. Both Ruff
checks passed (871 files), mypy checked 144 production files, pytest passed
8,365 tests with one macOS skip and 142 warnings in 1,914.84 seconds. The
production package showed 92% statement coverage (18,534 statements,
1,465 missed). The final TypeScript and Vite build completed. The outer
zsh logging wrapper for this run and the final visual run tried to assign
to the read-only shell variable `status` after the checks finished. The
component results above are from the actual pytest, build and Playwright
reports. Neither wrapper exit is used as evidence of success.

The final focused suite passed 362 tests. The historical table below
records 130 successful commands, including the 100 earlier evaluation
and audit targets. The optional and required checks cover the semantic,
lifecycle, Safe Runner, Atlas and Horizon reconstructions. Atlas ran 541
focused tests and Horizon ran 503 with two warnings. All previous resource
receipts were preserved.

### Release audit

`make verify-prism-resources` authenticated the first 17-engine schedule,
checked its signatures and replayed the three cold candidate workloads.
`make audit-prism` passed independently with seeds 11 and 73 and returned
the identical release digest shown above. This verifies a **rejection**.
The combined projection did not achieve a common strict fresh gain or
two-project transfer. It relies on conditional scenarios, exceeded the
Riprova time limit and failed post-freeze safety review. The source
alternative also lacks 61 affected selections carried by the full historical
comparison. See [the first trial](PERFORMANCE.md) and [review](REVIEW.md).

```sh
make verify-prism-resources
PYTHONHASHSEED=11 make audit-prism
PYTHONHASHSEED=73 make audit-prism
```

## Historical replay

The following commands use their original Makefile targets. Times are
elapsed local seconds under mixed verification load. They are **not** the
resource trial. The command can be copied from each table cell. The
separate semantic export and safety rejections are described above.

### Earlier study checks

| Command | Exit | Seconds |
| --- | ---: | ---: |
| `make test-horizon` | 0 | 25.6 |
| `make verify-horizon-source` | 0 | 4.8 |
| `make verify-horizon-binding` | 0 | 0.8 |
| `make evaluate-horizon-development` | 0 | 54.0 |
| `make evaluate-horizon` | 0 | 241.5 |
| `make evaluate-semantic-flow` | 0 | 356.6 |
| `make audit-horizon` | 0 | 61.4 |
| `make audit-semantic-flow` | 0 | 32.1 |
| `make review-horizon` | 0 | 47.0 |
| `make evaluate-lifecycle-flow` | 0 | 585.8 |
| `make audit-lifecycle-flow` | 0 | 59.5 |
| `make verify-horizon-first` | 0 | 295.9 |
| `make verify-horizon-resources` | 0 | 73.1 |
| `make verify-lifecycle-comparisons` | 0 | 369.9 |
| `make verify-horizon-comparisons` | 0 | 222.3 |
| `make evaluate-safe-runner` | 0 | 398.9 |
| `make audit-safe-runner` | 0 | 69.9 |
| `make test-atlas` | 0 | 37.8 |
| `make verify-atlas-source` | 0 | 3.6 |
| `make verify-atlas-first` | 0 | 146.8 |
| `make evaluate-atlas` | 0 | 367.6 |
| `make audit-atlas` | 0 | 45.4 |
| `make review-atlas` | 0 | 8.9 |
| `make verify-atlas-comparisons` | 0 | 147.9 |
| `make verify-atlas-resources` | 0 | 45.8 |
| `make verify-horizon-determinism` | 0 | 1683.8 |
| `make verify-semantic-determinism` | 0 | 2409.0 |
| `make verify-atlas-determinism` | 0 | 1207.4 |
| `make verify-lifecycle-determinism` | 0 | 4365.5 |
| `make verify-safe-runner-determinism` | 0 | 1077.2 |

### Original evaluation and audit commands

| Command | Exit | Seconds |
| --- | ---: | ---: |
| `make evaluate` | 0 | 0.8 |
| `make evaluate-real` | 0 | 5.6 |
| `make evaluate-real-v2` | 0 | 13.1 |
| `make evaluate-real-v3` | 0 | 3.1 |
| `make evaluate-real-v4` | 0 | 3.0 |
| `make evaluate-real-v4-unittest` | 0 | 6.1 |
| `make evaluate-real-v4-variadic` | 0 | 9.2 |
| `make evaluate-real-v4-parameter-rows` | 0 | 13.8 |
| `make evaluate-real-v4-reexports` | 0 | 18.7 |
| `make evaluate-real-v5` | 0 | 3.5 |
| `make evaluate-real-v5-equality` | 0 | 7.0 |
| `make evaluate-real-v5-factories` | 0 | 10.8 |
| `make evaluate-real-v5-first-assertion` | 0 | 18.9 |
| `make evaluate-real-v5-less-than` | 0 | 20.1 |
| `make evaluate-real-v5-inequality` | 0 | 30.8 |
| `make evaluate-real-v5-dictionary-inequality` | 0 | 34.7 |
| `make evaluate-real-v5-parameterized-less-than` | 0 | 40.5 |
| `make evaluate-real-v5-string-parameter-less-than` | 0 | 46.3 |
| `make evaluate-real-v5-raises-less-than` | 0 | 53.6 |
| `make evaluate-real-v5-raises-greater-than` | 0 | 67.3 |
| `make evaluate-real-v5-keyed-extrema` | 0 | 67.6 |
| `make evaluate-real-v5-keyed-parameters` | 0 | 74.5 |
| `make evaluate-real-v5-parameter-dictionary-equality` | 0 | 80.7 |
| `make evaluate-real-v5-parameter-replace-equality` | 0 | 101.0 |
| `make evaluate-real-v5-comparison-helper` | 0 | 86.1 |
| `make evaluate-real-v5-dictionary-comparison-helper` | 0 | 113.4 |
| `make evaluate-real-v5-namespace-callback` | 0 | 337.8 |
| `make evaluate-real-v5-warning-callback` | 0 | 363.3 |
| `make evaluate-real-v6-suite` | 0 | 349.4 |
| `make evaluate-real-v7-suite` | 0 | 437.9 |
| `make evaluate-schema-validation` | 0 | 9.5 |
| `make evaluate-real-v8` | 0 | 8.0 |
| `make evaluate-real-v8-filename-dispatch` | 0 | 3.5 |
| `make evaluate-real-v8-descriptor-fixtures` | 0 | 3.9 |
| `make evaluate-real-v9` | 0 | 29.1 |
| `make evaluate-real-v9-cached-registration` | 0 | 15.0 |
| `make evaluate-fixture-getter-validation` | 0 | 61.3 |
| `make evaluate-fixture-marks` | 0 | 60.9 |
| `make evaluate-fixture-receivers` | 0 | 57.4 |
| `make evaluate-fixed-budget` | 0 | 4.2 |
| `make evaluate-branch-ranking` | 0 | 5.8 |
| `make evaluate-fixture-stream-budget` | 0 | 12.9 |
| `make evaluate-literal-parser-ranking` | 0 | 26.1 |
| `make evaluate-fresh-method-budget` | 0 | 27.1 |
| `make evaluate-real-fresh-method` | 0 | 5.8 |
| `make evaluate-consumed-generator` | 0 | 37.1 |
| `make evaluate-sqlparse-generator` | 0 | 25.3 |
| `make evaluate-outer-generator` | 0 | 43.7 |
| `make evaluate-inner-generator` | 0 | 78.6 |
| `make evaluate-lexer-rule` | 0 | 130.4 |
| `make evaluate-split-registration` | 0 | 146.0 |
| `make evaluate-eager-sql` | 0 | 188.2 |
| `make evaluate-joined-sql` | 0 | 166.7 |
| `make evaluate-heldout-ranking` | 0 | 3.4 |
| `make evaluate-local-receiver` | 0 | 5.0 |
| `make evaluate-bound-alias` | 0 | 7.0 |
| `make evaluate-real-bound-alias` | 0 | 18.5 |
| `make evaluate-package-method` | 0 | 37.3 |
| `make evaluate-module-fixture` | 0 | 49.4 |
| `make evaluate-export-list` | 0 | 114.3 |
| `make evaluate-real-export-list` | 0 | 26.8 |
| `make evaluate-export-membership` | 0 | 61.8 |
| `make evaluate-real-export-membership` | 0 | 0.8 |
| `make evaluate-export-reader-history` | 0 | 0.7 |
| `make evaluate-trendspyg-membership` | 0 | 11.3 |
| `make evaluate-export-loop` | 0 | 20.1 |
| `make evaluate-data-read-ties` | 0 | 35.1 |
| `make evaluate-export-equality` | 0 | 24.7 |
| `make evaluate-ulid-mock-api` | 0 | 11.7 |
| `make evaluate-fixture-instances` | 0 | 17.0 |
| `make evaluate-real-fixture-instances` | 0 | 5.7 |
| `make evaluate-inherited-members` | 0 | 6.2 |
| `make evaluate-real-inherited-members` | 0 | 28.8 |
| `make evaluate-construction-members` | 0 | 23.6 |
| `make evaluate-local-class-members` | 0 | 24.1 |
| `make evaluate-inherited-read-ties` | 0 | 7.8 |
| `make evaluate-setup-properties` | 0 | 10.3 |
| `make evaluate-evidence-priority` | 0 | 24.9 |
| `make evaluate-annotation-impact` | 0 | 49.5 |
| `make evaluate-postponed-imports` | 0 | 6.5 |
| `make evaluate-test-package-alias` | 0 | 15.9 |
| `make evaluate-guarded-typing` | 0 | 20.8 |
| `make evaluate-initialization-impact` | 0 | 34.6 |
| `make evaluate-module-scope` | 0 | 114.6 |
| `make evaluate-package-dispatch` | 0 | 113.6 |
| `make evaluate-batch-pipeline` | 0 | 155.4 |
| `make evaluate-exported-helper` | 0 | 153.8 |
| `make evaluate-argument-dispatch` | 0 | 229.1 |
| `make evaluate-receiver-dispatch` | 0 | 180.2 |
| `make evaluate-formatter-exports` | 0 | 25.9 |
| `make evaluate-returned-wrappers` | 0 | 33.7 |
| `make evaluate-retry-wrappers` | 0 | 61.8 |
| `make evaluate-retry-cells` | 0 | 79.6 |
| `make evaluate-async-dispatch` | 0 | 84.5 |
| `make evaluate-retry-policy` | 0 | 72.4 |
| `make evaluate-policy-transfer` | 0 | 217.3 |
| `make audit-accuracy` | 0 | 4.1 |
| `make evaluate-http-dispatch` | 0 | 74.9 |
| `make evaluate-real-v6` | 0 | 3.4 |
| `make evaluate-real-v7` | 0 | 6.8 |

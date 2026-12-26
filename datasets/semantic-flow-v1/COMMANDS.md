# Reproducing semantic flow v1

## Starting checks

On December 25, 2026 the initial working tree was clean on `main` at
`546d38be3efd01bbb9186440df8de4a9e0485aaa`, merged PR #175.
`origin/main` and the live remote main agreed. Earlier maintenance
was already included. [Hosted quality checks](https://github.com/danielpan01/CodeImpact/actions/runs/51875829412)
had succeeded for that revision. Hosted checks on this local successor
remain pending.

Before edits, `PYTHONHASHSEED=11 make evaluate-receiver-dispatch`
reconstructed all 408 cases in 113.678 s. Independent byte checks
matched the three expected SHA-256 values.

| File | SHA-256 |
| --- | --- |
| `reports/receiver-dispatch-v1.json` | `6263123dbc4642c42f8c61608b898308a7d1fd385a4f69aef64fe53c395781d5` |
| `reports/receiver-dispatch-picks-v1.json` | `36ce32e0092e7f637f91b680c2bc254197394770faab0739bf117a8e7fb9391d` |
| `datasets/receiver-dispatch-v1/fresh-first.json` | `b03ab54038d5fd5f104d98c3b06495b98361f5ddc72bd3a87f36e1cd898a6438` |

## Offline reconstruction

Use the project's pinned development environment with Python 3.12 and
Node 24. Run from the repository root. The historical inventory and
the accepted prospective snapshots are local. No mirrors or upstream
installations are needed to run the evaluation.

```sh
.venv/bin/python -m scripts.semantic_screen
PYTHONHASHSEED=11 make evaluate-semantic-flow
make audit-semantic-flow
make verify-semantic-determinism
shasum -a 256 reports/semantic-flow*.json datasets/semantic-flow-v1/*.json
```

`verify-semantic-determinism` uses new Python processes in all eight
combinations of seeds 11 and 73, forward and reversed file insertion,
and prepared and cold analysis. Each verifies the same source, settings,
graphs, witness ranges, selection and proof signatures, ranking, fresh
observations, resource decisions and materialized bytes. Only the first
mode writes to `reports/`. For a single diagnostic replay, use
`PYTHONHASHSEED=73 make evaluate-semantic-flow SEMANTIC_FLAGS="--cold --reverse --verify-only"`.
The standalone [screen verifier](../../scripts/semantic_screen.py) also
accepts `--mirrors /path/to/stores` to repeat the search using the
original depth-41 bare mirrors numbered `b01.git` through `b144.git`.
Temporary bare object stores are excluded from the repository.

## Individual decisions

```sh
make compare-semantic-flow CASE=recv_nested POOL=unchanged BUDGET=3
make explain-semantic-flow CASE=recv_nested TEST=tests/test_parser.py::TestParser.test_is_valid_wrong
make explain-semantic-flow CASE=aiohttp_methods TEST=tests/test_client.py::test_additional_params
make compare-semantic-flow CASE=sem_collection REFERENCE=shipped CANDIDATE=combined POOL=whole_head BUDGET=all
make export-semantic-comparison CASE=aiohttp_methods REFERENCE=receivers CANDIDATE=combined OUTPUT=retry.json
make dev
```

Open [the local comparison](http://127.0.0.1:5173/?compare), select the
exported file and follow the [review guide](../../docs/DASHBOARD_REVIEW.md#semantic-review-screenshots).
Choose a new name for each export. The CLI refuses to overwrite a file.
Use `POOL=whole_head` for direct edits.

## Local checks

```sh
.venv/bin/pytest --no-cov tests/test_semantic_*.py
make check-static
make check-fast
make check TEST_WORKERS=6
make verify-pilot
cd web
npm run format:check
npm run build
npm run test:e2e
npm run quality:container -- visual
npm run quality:container -- a11y
```

The two container checks use the documented Linux ARM64 environment.
The local Docker context for this verification was `colima-codeimpact`.
Run the [profile and process trials](PERFORMANCE.md) separately
from expensive workloads. The measurements are machine dependent.

## Historical commands

All 98 pre-existing single-target evaluation and audit steps in
[CI](../../.github/workflows/ci.yml) passed, plus the standalone v6 and
v7 targets. Seed 11. The table lists every target and wall seconds
including startup. Concurrent work makes these unsuitable for comparing
engine speed. The v7 suite printed 440 SyntaxWarnings and the separate v7
replay printed 22 for the same historical invalid escape on
`test_schema.py` line 1087. Original snapshots and discrepancies remain.

| Run from root | Seconds | Exit |
| --- | ---: | ---: |
| `make audit-accuracy` | 11.673 | 0 |
| `make evaluate` | 1.501 | 0 |
| `make evaluate-annotation-impact` | 26.861 | 0 |
| `make evaluate-argument-dispatch` | 171.703 | 0 |
| `make evaluate-async-dispatch` | 102.635 | 0 |
| `make evaluate-batch-pipeline` | 144.096 | 0 |
| `make evaluate-bound-alias` | 1.683 | 0 |
| `make evaluate-branch-ranking` | 2.105 | 0 |
| `make evaluate-construction-members` | 12.235 | 0 |
| `make evaluate-consumed-generator` | 11.582 | 0 |
| `make evaluate-data-read-ties` | 11.193 | 0 |
| `make evaluate-eager-sql` | 133.272 | 0 |
| `make evaluate-evidence-priority` | 16.632 | 0 |
| `make evaluate-export-equality` | 7.269 | 0 |
| `make evaluate-export-list` | 23.460 | 0 |
| `make evaluate-export-loop` | 6.343 | 0 |
| `make evaluate-export-membership` | 20.366 | 0 |
| `make evaluate-export-reader-history` | 0.199 | 0 |
| `make evaluate-exported-helper` | 151.577 | 0 |
| `make evaluate-fixed-budget` | 1.443 | 0 |
| `make evaluate-fixture-getter-validation` | 35.892 | 0 |
| `make evaluate-fixture-instances` | 5.080 | 0 |
| `make evaluate-fixture-marks` | 25.686 | 0 |
| `make evaluate-fixture-receivers` | 26.257 | 0 |
| `make evaluate-fixture-stream-budget` | 3.795 | 0 |
| `make evaluate-formatter-exports` | 18.477 | 0 |
| `make evaluate-fresh-method-budget` | 8.153 | 0 |
| `make evaluate-guarded-typing` | 15.758 | 0 |
| `make evaluate-heldout-ranking` | 0.710 | 0 |
| `make evaluate-http-dispatch` | 84.090 | 0 |
| `make evaluate-inherited-members` | 2.049 | 0 |
| `make evaluate-inherited-read-ties` | 3.498 | 0 |
| `make evaluate-initialization-impact` | 22.396 | 0 |
| `make evaluate-inner-generator` | 56.263 | 0 |
| `make evaluate-joined-sql` | 24.032 | 0 |
| `make evaluate-lexer-rule` | 85.878 | 0 |
| `make evaluate-literal-parser-ranking` | 7.989 | 0 |
| `make evaluate-local-class-members` | 12.620 | 0 |
| `make evaluate-local-receiver` | 1.208 | 0 |
| `make evaluate-module-fixture` | 16.532 | 0 |
| `make evaluate-module-scope` | 83.235 | 0 |
| `make evaluate-outer-generator` | 27.131 | 0 |
| `make evaluate-package-dispatch` | 117.027 | 0 |
| `make evaluate-package-method` | 9.931 | 0 |
| `make evaluate-policy-transfer` | 306.097 | 0 |
| `make evaluate-postponed-imports` | 4.195 | 0 |
| `make evaluate-real` | 9.404 | 0 |
| `make evaluate-real-bound-alias` | 5.410 | 0 |
| `make evaluate-real-export-list` | 11.309 | 0 |
| `make evaluate-real-export-membership` | 0.207 | 0 |
| `make evaluate-real-fixture-instances` | 1.645 | 0 |
| `make evaluate-real-fresh-method` | 1.123 | 0 |
| `make evaluate-real-inherited-members` | 11.211 | 0 |
| `make evaluate-real-v2` | 20.299 | 0 |
| `make evaluate-real-v3` | 3.819 | 0 |
| `make evaluate-real-v4` | 3.567 | 0 |
| `make evaluate-real-v4-parameter-rows` | 15.388 | 0 |
| `make evaluate-real-v4-reexports` | 19.368 | 0 |
| `make evaluate-real-v4-unittest` | 7.146 | 0 |
| `make evaluate-real-v4-variadic` | 10.774 | 0 |
| `make evaluate-real-v5` | 3.355 | 0 |
| `make evaluate-real-v5-comparison-helper` | 91.949 | 0 |
| `make evaluate-real-v5-dictionary-comparison-helper` | 101.069 | 0 |
| `make evaluate-real-v5-dictionary-inequality` | 29.485 | 0 |
| `make evaluate-real-v5-equality` | 7.279 | 0 |
| `make evaluate-real-v5-factories` | 11.446 | 0 |
| `make evaluate-real-v5-first-assertion` | 15.398 | 0 |
| `make evaluate-real-v5-inequality` | 23.536 | 0 |
| `make evaluate-real-v5-keyed-extrema` | 41.378 | 0 |
| `make evaluate-real-v5-keyed-parameters` | 49.391 | 0 |
| `make evaluate-real-v5-less-than` | 18.428 | 0 |
| `make evaluate-real-v5-namespace-callback` | 98.370 | 0 |
| `make evaluate-real-v5-parameter-dictionary-equality` | 71.108 | 0 |
| `make evaluate-real-v5-parameter-replace-equality` | 81.467 | 0 |
| `make evaluate-real-v5-parameterized-less-than` | 35.967 | 0 |
| `make evaluate-real-v5-raises-greater-than` | 49.333 | 0 |
| `make evaluate-real-v5-raises-less-than` | 47.973 | 0 |
| `make evaluate-real-v5-string-parameter-less-than` | 39.675 | 0 |
| `make evaluate-real-v5-warning-callback` | 112.743 | 0 |
| `make evaluate-real-v6` | 9.736 | 0 |
| `make evaluate-real-v6-suite` | 145.118 | 0 |
| `make evaluate-real-v7` | 24.597 | 0 |
| `make evaluate-real-v7-suite` | 313.936 | 0 |
| `make evaluate-real-v8` | 5.163 | 0 |
| `make evaluate-real-v8-descriptor-fixtures` | 3.236 | 0 |
| `make evaluate-real-v8-filename-dispatch` | 2.601 | 0 |
| `make evaluate-real-v9` | 17.880 | 0 |
| `make evaluate-real-v9-cached-registration` | 8.089 | 0 |
| `make evaluate-receiver-dispatch` | 113.678 | 0 |
| `make evaluate-retry-cells` | 52.701 | 0 |
| `make evaluate-retry-policy` | 119.522 | 0 |
| `make evaluate-retry-wrappers` | 40.491 | 0 |
| `make evaluate-returned-wrappers` | 23.440 | 0 |
| `make evaluate-schema-validation` | 6.168 | 0 |
| `make evaluate-setup-properties` | 6.872 | 0 |
| `make evaluate-split-registration` | 109.068 | 0 |
| `make evaluate-sqlparse-generator` | 10.788 | 0 |
| `make evaluate-test-package-alias` | 10.857 | 0 |
| `make evaluate-trendspyg-membership` | 3.234 | 0 |
| `make evaluate-ulid-mock-api` | 3.468 | 0 |

## Successor verification

First comparison on the sealed input at seed 11 took 90.109 s.
Development reconstruction and lossless packing took 99.579 s.
The new report and matrix materialized using
`PYTHONHASHSEED=11 make evaluate-semantic-flow` in 299.441 s.
`make audit-semantic-flow` passed with the historical repository
aliases resolved in 35.734 s. The final audit checks the typed client
family for ambiguous keyword forward references. That additional
post-freeze check does not alter predictions. The original frozen
typing recognizer accepts strings satisfying `isidentifier()`, which
can include reserved keywords. Keep it offline and strengthen the
inference check before general use.

| File | SHA-256 |
| --- | --- |
| `datasets/semantic-flow-v1/first-result.json` | `3fc8056d96424bdc26e84cf0cce1e3aab1d37600e73113c3eead1621f25be22e` |
| `datasets/semantic-flow-v1/fresh-first.json` | `200f6d17b058e7ea3249de9952d46d7c747500c9569feac64bf7ee51ab210364` |
| `reports/semantic-flow-v1.json` | `cf3ddc685f696a7d470baddf2c2e47798ed054961f5339068822e00e70d9b885` |
| `reports/semantic-flow-picks-v1.json` | `18ddf078f243a3c66d95d624fefc8df5dcf7a10b120e3efa804c03dcd2d9a5b5` |
| `reports/semantic-flow-audit-v1.json` | `3b1827b0939fdcf67161a2810470253cd51245b5fe08c07b747eebda10bae063` |

The bare-store check replayed 144 projects including side histories,
mechanical decisions and captures. A directory comparison matched the
checked-in candidate screen. Standalone screen verification passed in
2.431 s with 92 repeated historical invalid-escape SyntaxWarnings.
The study suppresses SyntaxWarnings during AST inspection. A separate
calculation at seed 73 used the materialized IDs, orders and judgments
to check all 93,720 views, 89,460 comparisons, 2,175 prior witnesses,
2,066 current witnesses and 111 withheld witnesses. The witness counts
include the fresh projects. The evaluator checks graph direction and
ranges separately.

The example comparisons, single-ID explanations and stdout export all
passed. The [browser compatibility pass](../../docs/DASHBOARD_REVIEW.md#sealed-report-compatibility)
read 5,538 sealed comparisons across 426 cases. Seven exported inputs
for the screenshots matched byte for byte. The large screenshot uses
an authored stress fixture. Production and experiment comparisons
for the new projects include actual evidence on both sides.

`make verify-semantic-determinism` passed in 1,242.125 s. All eight
processes emitted the same three pins and the same negative eligibility
decision. The checks cover the full stable report and every scored
matrix view. Timings and process identities come from the pinned
first trial, and never from new wall-clock samples during replay.

The first release test run expected a modified resource cap to fail at
the successor manifest. The inherited manifest rejects it earlier with
`Candidate freeze drift`. The assertion was corrected to require this
failure. No production or frozen source changed. The first focused
test run with that assertion reported 311 passes and one failure, the
first fast run 1,653 passes and one failure, and the first full run
6,354 passes, one failure, one skip and 94 warnings. A second focused
run of the release file loaded the old assertion during the edit and
also failed. The corrected targeted test passed. The revised tests
include an additional source-identity check for the repository join.

Ruff and format checks passed on 674 files. Mypy accepted all 144
production files. The final focused run passed 313 tests in 87.31 s
and `make check-fast` passed 1,655 tests in 328.08 s before completing
the authored and fixed-budget replays. On Linux ARM64 with Python
3.12.16, the Linux-only address-space test passed separately in 0.50 s.
For the frontend, 362 end-to-end checks, 23 canonical visual states
and 76 accessibility scans passed. The [browser log](../../docs/DASHBOARD_REVIEW.md#sealed-report-compatibility)
records the separate targeted reruns and reviewed visual differences.

The clean `make check TEST_WORKERS=6` rerun completed in 632.682 s.
It passed 6,356 tests with no failures, one macOS skip and 92% reported
production coverage. The 94 warnings comprise six Starlette test-client
deprecations and 88 invalid-escape warnings from historical source.
The TypeScript and Vite production build passed. The local pilot
passed both before the suite and after the final build (1.656 s).

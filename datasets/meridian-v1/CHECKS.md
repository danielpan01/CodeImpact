# Meridian v1 · local verification

[Outcomes](RESULTS.md) · [Safety finding](REVIEW.md) · [Performance](PERFORMANCE.md) · [Inspect a case](../../docs/USAGE.md#inspect-a-meridian-decision)

## Starting state and concurrent release

The working tree was clean on `danielpan01/prism-evidence` at
`9f28e3529930661e4a916cd8e55ef01fcc199ebc`. Remote main was
`7a331d45cbd0f3fced9fdbf0d5ce9ba94d75d7e0`. The [starting ledger](baseline.json)
and [pre-freeze reconciliation](reconciliation.json) record the prior
inputs and the state of the release at that point. The checks used an
isolated copy for historical jobs and separate ports for concurrent
browser work.

During verification the release session moved the workspace to main
after [PR #181](https://github.com/danielpan01/CodeImpact/pull/181).
The merge at `540363411ec7921173dcb7b6186a328f7f011f7b` and the starting
Prism commit both have tree `3be9770a124140170dde55757e12d1b251933dd9`.
A direct Git diff between them was empty. No successor input changed.
[Hosted checks for that merge](https://github.com/danielpan01/codeimpact/actions/runs/52236388381)
cover Prism. All Meridian checks reported here are local.

## Correctness, source and safety

* Before implementing the successor, `make evaluate-prism` reproduced
  [the original hashes](../prism-v1/CHECKS.md), including report
  `a507a196e5c0de50f0b5c8fc75c07a9c56fef499837cb760ea401b965bb0e8c5`.
  Prism's 17-engine resource check reproduced its failed Riprova gate.
  Each earlier strict review below returned 1 as required.
* Regression work began with the five frozen counterexamples. Additional
  failing controls covered aliases, order, one-sided changes, coding
  declarations, compiler-owned writes, holder construction and ambiguous
  receiver binding. An initial focused invocation lacked the repository
  import path. Repeating it from the package root exposed the intended
  failures. The earlier broad [write policy](rejected-writes.json)
  blocked valid results and was rejected before freeze.
* `make verify-meridian-source` checked 1,884 historical files, 49 misses,
  38 extras, seven uncertain picks and the prospective sources.
  The source run produced 246 syntax warnings from inert upstream strings.
  No target code was executed. After an earlier private replay stopped
  during slot 22, a new complete offline run of
  `.venv/bin/python -m scripts.meridian_screen --mirrors "$PRIVATE_MIRRORS"`
  returned zero across all 400 slots, including mechanical exclusions and
  the admitted source captures. The private object stores remain outside
  the release. The public offline recipe needs no network or private stores.
* `make evaluate-meridian-development` ran before the freeze.
  `make evaluate-meridian` and `make verify-meridian-first` reproduced the
  journaled observation. All 24 first records matched the completed file.
  No labels, candidate behavior or selection policy changed after opening.
  The audit checked 536 usable historical pairs, 24 new pairs and 92
  records (78 inherited checks, 11 conditional calls and three guards).
  No inherited decision was vetoed on measured pairs. There were 2,711
  individual development stops and 13 case-level bounds. The prospective
  search recorded 199 stops, zero case-level bounds and no new claims.
* `make verify-meridian-safety` covers five Prism examples and seven
  earlier controls. The separate `make review-meridian` reproduces two
  unsupported conditional additions on authored inputs. As with the
  earlier releases, a strict review must fail. These contradictions are
  a release blocker. The release audit also checks the retrospective
  ledgers against sealed IDs, labels and exact ranks. A deliberate rank
  reversal triggered rejection.

```sh
.venv/bin/python -m scripts.review_atlas --require-safe
.venv/bin/python -m scripts.review_horizon --require-safe
.venv/bin/python -m scripts.review_prism --require-safe
.venv/bin/python -m scripts.review_meridian --require-safe
```

## Local software and review checks

The host used CPython 3.12.0 on macOS ARM64 and Node 24.2.0.
The [usage commands](../../docs/USAGE.md#inspect-a-meridian-decision)
were exercised for the socket example, the default argument, package
bindings, the inventory and the unavailable Horizon case. A separate
socket export passed the installed reader with five rows and four traces.

```sh
make check-static
make test-meridian
make check-fast
make check
make evaluate evaluate-fixed-budget
make verify-meridian-comparisons verify-prism-comparisons
make verify-pilot
cd web
npm run format:check
npm run build
npm run test:e2e -- --workers=1
CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact npm run quality:container -- visual
CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact npm run quality:container -- a11y
```

* Ruff passed and mypy checked 144 production files. The complete
  four-worker `make check` passed **8,660 tests** with 120 warnings
  and one macOS skip in 4,107.26 s. Production statement coverage was
  92% (18,534 statements, 1,462 missed). Its web build passed. The
  separate Linux ARM64 run of `tests/test_execution.py::test_linux_address_space_limit`
  passed with CPython 3.12.16. The bare image first lacked pytest and
  then isolated mode ignored PYTHONPATH. Mounting CodeImpact as a
  read-only package in site-packages fixed the environment. The final
  container used only project-pinned test wheels with networking disabled.
* The final reader accepted 2,240 Meridian files (16,964 rows, 770
  traces) and 2,144 Prism files (15,966 rows, 674 traces). No missing
  evidence archives were recorded. The measured Node reader times were
  16.84 s and 10.77 s, respectively. These timings exclude generating
  the projections. Both pools ran across the complete inventory at
  whole-head uncapped and unchanged budget five. Controls rejected a
  modified terminal even with a recomputed checksum.
* Formatting, TypeScript, Vite and the built pilot server passed. Vite
  warned about the lazy comparison chunk over 500 kB. Node logged type
  stripping and color flag warnings. The pilot verified readiness, a
  public demo, authorization, exact built-in report equivalence and the
  no-store contract. Ordinary inputs keep shipped scoring.
* A preview run in an isolated copy passed 578 tests and lacked a corpus
  link for the fixture test. Restoring that input fixed the harness.
  With the complete index, 580/581 passed. WebKit on a phone retained
  an old scroll position after keyboard activation. The corrected
  implementation explicitly brings an offscreen result heading into view.
  All nine targeted phone checks passed across three repetitions.
  During concurrent verification a later browser run hit a server 504
  on the existing Cachetools LFU workflow. No timeout or assertion changed.
  The same run had a second failure in the existing WebKit theme test.
  The trace locates `The provided value is non-finite` inside Playwright's
  `elementsFromPoint` / `expectHitTarget` listener. This left 579/581
  passing. All 23 Meridian checks passed. Both affected workflows then
  passed six applicable focused repetitions. The complete serial rerun
  from the workspace passed **581/581**, zero skips, in 16.6 minutes.
* On Linux ARM64, all 32 visual comparisons passed against unchanged
  baselines. All 152 accessibility states passed with zero axe violations.
  There were 50 incomplete contrast checks covering 400 nodes. None of
  the eight new states had an incomplete check. This leaves manual
  contrast review outstanding. The two examples also passed horizontal
  overflow checks at 320, 360, 390, 768, 1024, 1280, 1440 and 1920 px
  in the captured light and dark sessions.
* `make test-meridian` passed 295 tests. The final static checks covered
  906 Python files. `make check-fast` passed 3,959 tests with six warnings
  in 949.04 s and completed the authored and fixed-budget replays.
  An earlier run passed 3,947 before the last 12 adversarial tests.
  The full suite and the final fast run both include these controls.
  The full run began before completion of the separate post-freeze review
  command. That command and the independent release audit ran separately.

The following focused browser commands kept the production timeout and
test assertions intact. A temporary workspace used ports 18062, 18063
and 15374 while the release session used the normal ports. The final
full run used the normal workspace and ports.

```sh
cd web
npm run test:e2e -- --project=webkit-phone --workers=1 --repeat-each=3 meridian-review.spec.ts
npm run test:e2e -- --workers=1 --project=desktop --project=webkit --grep 'pinned cachetools_lfu filters|theme switching preserves filters' --repeat-each=2
npm run test:e2e -- --workers=1
```

## Release verification

The [first timing record](resources.json) was created exclusively, after
the other CodeImpact jobs ended. The [host log](host-load.json) records
a late rise in activity. The [timing report](PERFORMANCE.md) includes
raw measurement links, verification costs and all reference comparisons.
The one failed comparison was the python-aioretry median against shipped.
This is a release failure even though the receipt verification succeeded.

```sh
make profile-meridian
make audit-meridian
make verify-meridian-resources
make check-static
```

All four checks passed. The final resource replay verified the 18
engines across all three workloads. The independent audit reproduced
the recorded release rejection with activation disabled. After the
freeze the standalone verifier gained the measured artifact and trial
digests, checks on the two retrospective inventories and the separate
authored safety veto. None of these are inputs to inference or scoring.
No new study files were added to predecessor implementation inventories.
The CI job consumes an authenticated Prism report and reconstructs the
successor locally. The newly added job has not run on hosted CI.

## Stable hashes

The first two files are under `datasets/meridian-v1/`. The five computed
reports and release decision are under `reports/meridian-v1/`. Trial
measurements are pinned once and independently audited. They are not
expected to recur byte for byte on another run.

| Artifact | SHA-256 |
| --- | --- |
| `fresh-first.json` | `521d4c65bba0693006567ec0e62fa71ba3c687540e90bb957270cc2fe421013d` |
| `freeze.json` | `404969b3447634dbf2f46a8fa35c3027b3d8fd801638e838b87bfd6d80d7341c` |
| `inventory.json` | `ab2e7a12f39c461f65c482cd93d473139c3504281b684087e097544856a479fc` |
| `matrix.json` | `bc4565a3db13551cb599138034e81a3aec2f61988170addf4c8ef7245bc01e32` |
| `report.json` | `51b48352877d9e27f31e759970f4d071193ddd782e4e5a03429a65c88f2a5bb0` |
| `sensitivity.json` | `fa262ee7521c1380726658fb946602317021e31169cd007d4a08aba0e255ddd3` |
| `summary.json` | `bcd7372c44ed08a083ca8bde8d8746bff057e6c0b4a972de8dad3bbeb66f4674` |
| `datasets/meridian-v1/pins.json` | `c5a87a43218d016131abaca71f32f5ae2f33a7696f611884c09dcc5fa3a393a8` |
| `datasets/meridian-v1/resources.json` | `d6dfd45508c393f286fb41178f2cb5708e3c97e91095d3767ab45b1696edaa60` |
| `reports/meridian-v1/release.json` | `cc03bd4df5cdbd559ecdbce7103623cceaef0e4459bed82c50e30023835e2786` |
| `reports/meridian-v1/post-freeze.json` | `cb39913797cc5e6aae90de4b1d60f821f2843d2e1aca59d29c79d61caf11a4e3` |
| `web/src/meridian-index.json` | `62922041f06b3acd87d771c2947d6a0873556034788f5e257cca989fc725db5c` |

## Independent processes

All seven analytical hashes matched in every mode. The summary includes
the projection gates before the timing and post-freeze review. Those
later inputs have a separate release digest. Process IDs, host load,
profiling, elapsed times, peak RSS and the browser reader timer are
volatile.

| Seed | Snapshot insertion | Analysis and validation | Hashes matched |
| --- | --- | --- | ---: |
| 11 | Forward | Prepared | 7/7 |
| 11 | Forward | Cold | 7/7 |
| 11 | Reverse | Prepared | 7/7 |
| 11 | Reverse | Cold | 7/7 |
| 73 | Forward | Prepared | 7/7 |
| 73 | Forward | Cold | 7/7 |
| 73 | Reverse | Prepared | 7/7 |
| 73 | Reverse | Cold | 7/7 |

## Historical replay ledger

These are the 130 earlier offline commands listed by
[Prism](../prism-v1/CHECKS.md) and eleven Prism commands, using an
isolated copy of the starting sources and the same CodeImpact environment.
Elapsed wall times overlap between groups and are unsuitable for resource
comparisons. A zero exit for a review or a resource receipt means that
its original outcome reproduced. Earlier safety and timing failures stand.

| Local command | Exit | Seconds |
| --- | ---: | ---: |
| `make audit-accuracy` | 0 | 5.3 |
| `make audit-atlas` | 0 | 27.8 |
| `make audit-horizon` | 0 | 100.0 |
| `make audit-lifecycle-flow` | 0 | 93.7 |
| `make audit-prism` | 0 | 308.4 |
| `make audit-safe-runner` | 0 | 54.3 |
| `make audit-semantic-flow` | 0 | 40.1 |
| `make evaluate` | 0 | 0.7 |
| `make evaluate-annotation-impact` | 0 | 86.2 |
| `make evaluate-argument-dispatch` | 0 | 1085.9 |
| `make evaluate-async-dispatch` | 0 | 231.8 |
| `make evaluate-atlas` | 0 | 483.7 |
| `make evaluate-batch-pipeline` | 0 | 211.8 |
| `make evaluate-bound-alias` | 0 | 4.3 |
| `make evaluate-branch-ranking` | 0 | 6.1 |
| `make evaluate-construction-members` | 0 | 36.2 |
| `make evaluate-consumed-generator` | 0 | 25.6 |
| `make evaluate-data-read-ties` | 0 | 56.8 |
| `make evaluate-eager-sql` | 0 | 181.7 |
| `make evaluate-evidence-priority` | 0 | 62.1 |
| `make evaluate-export-equality` | 0 | 32.5 |
| `make evaluate-export-list` | 0 | 125.4 |
| `make evaluate-export-loop` | 0 | 26.4 |
| `make evaluate-export-membership` | 0 | 105.0 |
| `make evaluate-export-reader-history` | 0 | 1.2 |
| `make evaluate-exported-helper` | 0 | 436.3 |
| `make evaluate-fixed-budget` | 0 | 6.1 |
| `make evaluate-fixture-getter-validation` | 0 | 55.1 |
| `make evaluate-fixture-instances` | 0 | 17.1 |
| `make evaluate-fixture-marks` | 0 | 61.1 |
| `make evaluate-fixture-receivers` | 0 | 71.2 |
| `make evaluate-fixture-stream-budget` | 0 | 9.7 |
| `make evaluate-formatter-exports` | 0 | 75.7 |
| `make evaluate-fresh-method-budget` | 0 | 22.9 |
| `make evaluate-guarded-typing` | 0 | 37.3 |
| `make evaluate-heldout-ranking` | 0 | 1.5 |
| `make evaluate-horizon` | 0 | 646.5 |
| `make evaluate-horizon-development` | 0 | 111.3 |
| `make evaluate-http-dispatch` | 0 | 130.8 |
| `make evaluate-inherited-members` | 0 | 7.3 |
| `make evaluate-inherited-read-ties` | 0 | 9.0 |
| `make evaluate-initialization-impact` | 0 | 60.6 |
| `make evaluate-inner-generator` | 0 | 112.2 |
| `make evaluate-joined-sql` | 0 | 50.5 |
| `make evaluate-lexer-rule` | 0 | 138.2 |
| `make evaluate-lifecycle-flow` | 0 | 854.5 |
| `make evaluate-literal-parser-ranking` | 0 | 24.6 |
| `make evaluate-local-class-members` | 0 | 31.7 |
| `make evaluate-local-receiver` | 0 | 2.4 |
| `make evaluate-module-fixture` | 0 | 56.1 |
| `make evaluate-module-scope` | 0 | 212.7 |
| `make evaluate-outer-generator` | 0 | 61.9 |
| `make evaluate-package-dispatch` | 0 | 199.0 |
| `make evaluate-package-method` | 0 | 26.0 |
| `make evaluate-policy-transfer` | 0 | 386.3 |
| `make evaluate-postponed-imports` | 0 | 9.3 |
| `make evaluate-prism` | 0 | 408.7 |
| `make evaluate-prism-development` | 0 | 91.3 |
| `make evaluate-real` | 0 | 6.8 |
| `make evaluate-real-bound-alias` | 0 | 11.8 |
| `make evaluate-real-export-list` | 0 | 54.6 |
| `make evaluate-real-export-membership` | 0 | 1.1 |
| `make evaluate-real-fixture-instances` | 0 | 5.6 |
| `make evaluate-real-fresh-method` | 0 | 3.5 |
| `make evaluate-real-inherited-members` | 0 | 40.1 |
| `make evaluate-real-v2` | 0 | 30.1 |
| `make evaluate-real-v3` | 0 | 6.9 |
| `make evaluate-real-v4` | 0 | 7.7 |
| `make evaluate-real-v4-parameter-rows` | 0 | 31.2 |
| `make evaluate-real-v4-reexports` | 0 | 37.6 |
| `make evaluate-real-v4-unittest` | 0 | 19.3 |
| `make evaluate-real-v4-variadic` | 0 | 23.2 |
| `make evaluate-real-v5` | 0 | 6.5 |
| `make evaluate-real-v5-comparison-helper` | 0 | 74.8 |
| `make evaluate-real-v5-dictionary-comparison-helper` | 0 | 79.4 |
| `make evaluate-real-v5-dictionary-inequality` | 0 | 44.5 |
| `make evaluate-real-v5-equality` | 0 | 14.7 |
| `make evaluate-real-v5-factories` | 0 | 17.5 |
| `make evaluate-real-v5-first-assertion` | 0 | 24.5 |
| `make evaluate-real-v5-inequality` | 0 | 42.1 |
| `make evaluate-real-v5-keyed-extrema` | 0 | 77.5 |
| `make evaluate-real-v5-keyed-parameters` | 0 | 69.3 |
| `make evaluate-real-v5-less-than` | 0 | 28.9 |
| `make evaluate-real-v5-namespace-callback` | 0 | 108.4 |
| `make evaluate-real-v5-parameter-dictionary-equality` | 0 | 80.8 |
| `make evaluate-real-v5-parameter-replace-equality` | 0 | 73.6 |
| `make evaluate-real-v5-parameterized-less-than` | 0 | 60.9 |
| `make evaluate-real-v5-raises-greater-than` | 0 | 146.8 |
| `make evaluate-real-v5-raises-less-than` | 0 | 199.8 |
| `make evaluate-real-v5-string-parameter-less-than` | 0 | 83.6 |
| `make evaluate-real-v5-warning-callback` | 0 | 126.0 |
| `make evaluate-real-v6` | 0 | 6.2 |
| `make evaluate-real-v6-suite` | 0 | 317.5 |
| `make evaluate-real-v7` | 0 | 12.2 |
| `make evaluate-real-v7-suite` | 0 | 521.1 |
| `make evaluate-real-v8` | 0 | 7.0 |
| `make evaluate-real-v8-descriptor-fixtures` | 0 | 6.2 |
| `make evaluate-real-v8-filename-dispatch` | 0 | 4.7 |
| `make evaluate-real-v9` | 0 | 27.3 |
| `make evaluate-real-v9-cached-registration` | 0 | 13.5 |
| `make evaluate-receiver-dispatch` | 0 | 687.4 |
| `make evaluate-retry-cells` | 0 | 253.2 |
| `make evaluate-retry-policy` | 0 | 188.6 |
| `make evaluate-retry-wrappers` | 0 | 173.2 |
| `make evaluate-returned-wrappers` | 0 | 181.9 |
| `make evaluate-safe-runner` | 0 | 522.4 |
| `make evaluate-schema-validation` | 0 | 8.0 |
| `make evaluate-semantic-flow` | 0 | 895.3 |
| `make evaluate-setup-properties` | 0 | 26.0 |
| `make evaluate-split-registration` | 0 | 242.1 |
| `make evaluate-sqlparse-generator` | 0 | 23.9 |
| `make evaluate-test-package-alias` | 0 | 20.5 |
| `make evaluate-trendspyg-membership` | 0 | 16.3 |
| `make evaluate-ulid-mock-api` | 0 | 12.3 |
| `make review-atlas` | 0 | 5.9 |
| `make review-horizon` | 0 | 50.7 |
| `make review-prism` | 0 | 3.5 |
| `make test-atlas` | 0 | 28.5 |
| `make test-horizon` | 0 | 53.1 |
| `make test-prism` | 0 | 50.1 |
| `make verify-atlas-comparisons` | 0 | 158.7 |
| `make verify-atlas-determinism` | 0 | 1305.7 |
| `make verify-atlas-first` | 0 | 223.6 |
| `make verify-atlas-resources` | 0 | 47.3 |
| `make verify-atlas-source` | 0 | 4.1 |
| `make verify-horizon-binding` | 0 | 4.0 |
| `make verify-horizon-comparisons` | 0 | 203.5 |
| `make verify-horizon-determinism` | 0 | 3195.1 |
| `make verify-horizon-first` | 0 | 358.4 |
| `make verify-horizon-resources` | 0 | 49.7 |
| `make verify-horizon-source` | 0 | 15.5 |
| `make verify-lifecycle-comparisons` | 0 | 311.1 |
| `make verify-lifecycle-determinism` | 0 | 5324.6 |
| `make verify-prism-comparisons` | 0 | 395.7 |
| `make verify-prism-determinism` | 0 | 1946.9 |
| `make verify-prism-first` | 0 | 246.0 |
| `make verify-prism-resources` | 0 | 80.4 |
| `make verify-prism-safety` | 0 | 9.1 |
| `make verify-prism-source` | 0 | 8.1 |
| `make verify-safe-runner-determinism` | 0 | 945.0 |
| `make verify-semantic-determinism` | 0 | 2729.2 |

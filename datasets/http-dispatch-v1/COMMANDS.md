# Local command record

These times are wall seconds on the development Mac. Independent processes
overlapped. Summing this table does not measure the critical path or hosted
CI. The [performance notes](PERFORMANCE.md) separate warm-up, repetitions,
uncached analysis and receipt reuse. [Browser and visual commands](../../docs/DASHBOARD_REVIEW.md)
give the browser environments and screenshot review.

## Deterministic results

For each row, the canonical report bytes matched in four independent
processes with seeds 11 and 73, forward and reversed file insertion order.
The pre-existing evaluation report checks remain active. Analyzer
fingerprints omit only the volatile `stats.elapsed_ms`. The new
measurement serializes rankings, evidence, decision, aggregates and
digests with sorted JSON keys and one trailing newline.

| Report | SHA-256 |
| --- | --- |
| async-dispatch | `612e6ad789b579d7af498605e0544239db0fb81bb599c10b13ebc150bed7bb5c` |
| authored | `95044fc6b43d6c5123c3b4ea33d3fd8d31fdc98b386876a7079d2b2cf3e38270` |
| fixed-budget | `7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3` |
| http-dispatch | `86287ad00c7bd81b5b1ef3bd5934604dc9134625d365adb9c2f2d25e5999905a` |
| policy-transfer | `d27615269fa8716de2e0c152e8dea10d0e9a02409d085cdbee045986a5f91367` |
| retry-cells | `06f6c69cf4023a735e675e6590e0c021a113fdc00ac0910dbeafca5b6c3ea035` |
| retry-policy | `973e8415dc3ddb44991af445b88c0504d9d013e11f729300818b8d152b1fe023` |
| retry-wrappers | `3784cbb648d100ea1c3ab603fdc66eae26b736965688a36483811038f352c39f` |

The older authored evaluator has no reverse flag. The in-process harness
below changes the insertion order after normal corpus loading. The same
main function checks the same locked report. The harness ran from the
repository root in independent Python processes.

```python
from codeimpact import evaluate

load = evaluate.load_corpus

def reverse_files(*args, **kwargs):
    cases = load(*args, **kwargs)
    for case in cases:
        for snapshot in (case.request.base, case.request.head):
            snapshot.files = dict(reversed(snapshot.files.items()))
    return cases

evaluate.load_corpus = reverse_files
raise SystemExit(evaluate.main(["--runtime-imports"]))
```

## Evaluation and release gates

The table includes all original workflow evaluation targets, preserving
their commands and local pins. Twelve initial attempts failed with a
pyproject.toml pin mismatch when adding the test runner. Restoring the
original project and dependency files and using a separate runner lock
fixed those failures. Both attempts are shown. A `dev` run of the
historical audit used an earlier diagnostic category for one projection.
The final audit classifies its ordinary call as enclosing-symbol scope.
No historical measurement changed. During first-result assembly, a temporary writer successfully saved
the 4,118,638 bytes and then failed to hash them with a smaller
metadata-only size limit. Two attempted replays correctly refused
the unset pin. The existing large receipt checker authenticated those
original bytes using SHA-256. No results were regenerated or edited.
The two negative CLI commands intentionally pass an unknown case and
a development-only engine on Stage B. Both return 2 as expected.

The detailed timings below cover
recorded release and benchmark runs. Intermediate red tests, probes and
visual reviews are discussed in the corresponding sections.

| Run | Command | Seed | Exit | Seconds |
| --- | --- | ---: | ---: | ---: |
| baseline-evaluate-retry-cells | `make evaluate-retry-cells` | 11 | 0 | 139.759 |
| baseline-evaluate | `make evaluate` | 11 | 0 | 2.180 |
| baseline-evaluate-fixed-budget | `make evaluate-fixed-budget` | 11 | 0 | 2.658 |
| baseline-evaluate-async-dispatch | `make evaluate-async-dispatch` | 11 | 0 | 174.132 |
| baseline-evaluate-retry-policy | `make evaluate-retry-policy` | 11 | 0 | 179.255 |
| seed-authored-111 | `authored reverse harness` | 11 | 0 | 1.017 |
| seed-fixed-budget-111 | `.venv/bin/python -m scripts.evaluate_fixed_budget --reverse` | 11 | 0 | 1.652 |
| seed-authored-730 | `make evaluate` | 73 | 0 | 0.908 |
| seed-authored-731 | `authored reverse harness` | 73 | 0 | 0.885 |
| seed-fixed-budget-730 | `make evaluate-fixed-budget` | 73 | 0 | 1.543 |
| seed-fixed-budget-731 | `.venv/bin/python -m scripts.evaluate_fixed_budget --reverse` | 73 | 0 | 1.527 |
| historical | `make evaluate-initialization-impact` | 11 | 0 | 32.336 |
| historical | `make evaluate-formatter-exports` | 11 | 0 | 37.366 |
| historical | `make evaluate-returned-wrappers` | 11 | 0 | 48.730 |
| historical | `make evaluate-guarded-typing` | 11 | 0 | 18.655 |
| historical | `make evaluate-test-package-alias` | 11 | 0 | 13.695 |
| historical | `make evaluate-postponed-imports` | 11 | 0 | 7.019 |
| historical | `make evaluate-setup-properties` | 11 | 0 | 18.483 |
| historical | `make evaluate-inherited-read-ties` | 11 | 0 | 7.105 |
| baseline-evaluate-retry-wrappers | `make evaluate-retry-wrappers` | 11 | 0 | 100.971 |
| historical | `make evaluate-evidence-priority` | 11 | 0 | 34.635 |
| historical | `make evaluate-annotation-impact` | 11 | 0 | 59.274 |
| historical | `make evaluate-local-class-members` | 11 | 0 | 31.106 |
| historical | `make evaluate-construction-members` | 11 | 0 | 30.991 |
| historical | `make evaluate-inherited-members` | 11 | 0 | 5.117 |
| historical | `make evaluate-real-fixture-instances` | 11 | 0 | 4.860 |
| historical | `make evaluate-ulid-mock-api` | 11 | 0 | 17.683 |
| historical | `make evaluate-fixture-instances` | 11 | 0 | 22.741 |
| historical | `make evaluate-real-inherited-members` | 11 | 0 | 43.409 |
| historical | `make evaluate-export-equality` | 11 | 0 | 24.505 |
| historical | `make evaluate-export-loop` | 11 | 0 | 16.457 |
| historical | `make evaluate-export-reader-history` | 11 | 0 | 0.534 |
| historical | `make evaluate-real-export-membership` | 11 | 0 | 0.533 |
| historical | `make evaluate-trendspyg-membership` | 11 | 0 | 7.709 |
| historical | `make evaluate-data-read-ties` | 11 | 0 | 33.868 |
| seed-retry-cells-111 | `.venv/bin/python -m scripts.evaluate_retry_cells --reverse` | 11 | 0 | 149.362 |
| historical | `make evaluate-real-export-list` | 11 | 0 | 22.164 |
| seed-async-dispatch-111 | `.venv/bin/python -m scripts.evaluate_async_dispatch --reverse` | 11 | 0 | 172.070 |
| historical | `make evaluate-export-membership` | 11 | 0 | 41.773 |
| historical | `make evaluate-export-list` | 11 | 0 | 51.165 |
| historical | `make evaluate-module-fixture` | 11 | 0 | 33.617 |
| historical | `make evaluate-bound-alias` | 11 | 0 | 3.081 |
| historical | `make evaluate-package-method` | 11 | 0 | 18.175 |
| historical | `make evaluate-local-receiver` | 11 | 0 | 2.095 |
| historical | `make evaluate-heldout-ranking` | 11 | 0 | 1.283 |
| historical | `make evaluate-real-bound-alias` | 11 | 0 | 9.625 |
| historical | `make evaluate-joined-sql` | 11 | 0 | 39.800 |
| seed-retry-cells-730 | `make evaluate-retry-cells` | 73 | 0 | 101.523 |
| seed-async-dispatch-730 | `make evaluate-async-dispatch` | 73 | 0 | 109.225 |
| baseline-evaluate-policy-transfer | `make evaluate-policy-transfer` | 11 | 0 | 501.791 |
| historical | `make evaluate-split-registration` | 11 | 0 | 120.764 |
| historical | `make evaluate-lexer-rule` | 11 | 0 | 118.987 |
| seed-retry-cells-731 | `.venv/bin/python -m scripts.evaluate_retry_cells --reverse` | 73 | 0 | 152.016 |
| historical | `make evaluate-eager-sql` | 11 | 0 | 209.243 |
| historical | `make evaluate-outer-generator` | 11 | 0 | 53.613 |
| historical | `make evaluate-sqlparse-generator` | 11 | 0 | 21.228 |
| historical | `make evaluate-real-fresh-method` | 11 | 0 | 2.945 |
| historical | `make evaluate-inner-generator` | 11 | 0 | 111.306 |
| historical | `make evaluate-consumed-generator` | 11 | 0 | 24.411 |
| historical | `make evaluate-fixture-stream-budget` | 11 | 2 | 0.966 |
| historical | `make evaluate-branch-ranking` | 11 | 2 | 0.861 |
| historical | `make evaluate-fixture-receivers` | 11 | 2 | 0.978 |
| historical | `make evaluate-fixture-marks` | 11 | 2 | 0.776 |
| historical | `make evaluate-fixture-getter-validation` | 11 | 2 | 0.749 |
| historical | `make evaluate-real-v9-cached-registration` | 11 | 2 | 0.836 |
| historical | `make evaluate-real-v9` | 11 | 2 | 0.869 |
| historical | `make evaluate-real-v8-descriptor-fixtures` | 11 | 2 | 0.823 |
| historical | `make evaluate-real-v8-filename-dispatch` | 11 | 2 | 0.838 |
| historical | `make evaluate-real-v8` | 11 | 2 | 0.758 |
| historical | `make evaluate-fresh-method-budget` | 11 | 0 | 19.531 |
| historical | `make evaluate-literal-parser-ranking` | 11 | 0 | 18.486 |
| historical | `make evaluate-real-v7-suite` | 11 | 2 | 0.710 |
| historical | `make evaluate-real-v6-suite` | 11 | 2 | 0.661 |
| historical | `make evaluate-schema-validation` | 11 | 0 | 8.905 |
| rerun | `make evaluate-branch-ranking` | 11 | 0 | 4.059 |
| rerun | `make evaluate-fixture-stream-budget` | 11 | 0 | 7.377 |
| seed-async-dispatch-731 | `.venv/bin/python -m scripts.evaluate_async_dispatch --reverse` | 73 | 0 | 212.884 |
| rerun | `make evaluate-fixture-receivers` | 11 | 0 | 63.319 |
| rerun | `make evaluate-fixture-marks` | 11 | 0 | 66.549 |
| rerun | `make evaluate-real-v9-cached-registration` | 11 | 0 | 16.941 |
| rerun | `make evaluate-real-v9` | 11 | 0 | 26.570 |
| rerun | `make evaluate-real-v8-descriptor-fixtures` | 11 | 0 | 4.425 |
| rerun | `make evaluate-real-v8-filename-dispatch` | 11 | 0 | 3.251 |
| rerun | `make evaluate-fixture-getter-validation` | 11 | 0 | 59.821 |
| historical | `make evaluate-real-v5-dictionary-comparison-helper` | 11 | 0 | 142.236 |
| rerun | `make evaluate-real-v8` | 11 | 0 | 9.400 |
| historical | `make evaluate-real-v5-namespace-callback` | 11 | 0 | 151.032 |
| historical | `make evaluate-real-v5-warning-callback` | 11 | 0 | 159.704 |
| seed-retry-policy-111 | `.venv/bin/python -m scripts.evaluate_retry_policy --reverse` | 11 | 0 | 235.794 |
| seed-retry-wrappers-111 | `.venv/bin/python -m scripts.evaluate_retry_wrappers --reverse` | 11 | 0 | 155.821 |
| historical | `make evaluate-real-v5-parameter-replace-equality` | 11 | 0 | 105.922 |
| historical | `make evaluate-real-v5-comparison-helper` | 11 | 0 | 115.586 |
| historical | `make evaluate-real-v5-parameter-dictionary-equality` | 11 | 0 | 99.768 |
| seed-retry-wrappers-730 | `make evaluate-retry-wrappers` | 73 | 0 | 165.932 |
| historical | `make evaluate-real-v5-raises-greater-than` | 11 | 0 | 103.568 |
| historical | `make evaluate-real-v5-keyed-extrema` | 11 | 0 | 118.320 |
| historical | `make evaluate-real-v5-keyed-parameters` | 11 | 0 | 128.710 |
| rerun | `make evaluate-real-v6-suite` | 11 | 0 | 291.052 |
| historical | `make evaluate-real-v5-parameterized-less-than` | 11 | 0 | 76.448 |
| historical | `make evaluate-real-v5-string-parameter-less-than` | 11 | 0 | 87.770 |
| historical | `make evaluate-real-v5-raises-less-than` | 11 | 0 | 102.052 |
| seed-retry-policy-730 | `make evaluate-retry-policy` | 73 | 0 | 287.217 |
| historical | `make evaluate-real-v5-less-than` | 11 | 0 | 36.634 |
| historical | `make evaluate-real-v5-inequality` | 11 | 0 | 45.053 |
| historical | `make evaluate-real-v5-dictionary-inequality` | 11 | 0 | 53.305 |
| historical | `make evaluate-real-v5-equality` | 11 | 0 | 14.519 |
| historical | `make evaluate-real-v5-factories` | 11 | 0 | 22.371 |
| historical | `make evaluate-real-v5-first-assertion` | 11 | 0 | 30.303 |
| historical | `make evaluate-real-v5` | 11 | 0 | 6.635 |
| seed-retry-wrappers-731 | `.venv/bin/python -m scripts.evaluate_retry_wrappers --reverse` | 73 | 0 | 182.443 |
| historical | `make evaluate-real-v4-variadic` | 11 | 0 | 22.107 |
| historical | `make evaluate-real-v4-parameter-rows` | 11 | 0 | 29.693 |
| historical | `make evaluate-real-v4` | 11 | 0 | 8.760 |
| historical | `make evaluate-real-v4-reexports` | 11 | 0 | 39.162 |
| historical | `make evaluate-real-v4-unittest` | 11 | 0 | 16.879 |
| historical | `make evaluate-real-v3` | 11 | 0 | 7.021 |
| historical | `make evaluate-real` | 11 | 0 | 10.915 |
| historical | `make evaluate-real-v2` | 11 | 0 | 25.231 |
| seed-policy-transfer-111 | `.venv/bin/python -m scripts.evaluate_policy_transfer --reverse` | 11 | 0 | 792.993 |
| rerun | `make evaluate-real-v7-suite` | 11 | 0 | 519.023 |
| seed-retry-policy-731 | `.venv/bin/python -m scripts.evaluate_retry_policy --reverse` | 73 | 0 | 198.296 |
| dev audit | `make audit-accuracy` | 11 | 0 | 6.226 |
| final-audit-accuracy | `make audit-accuracy` | 11 | 0 | 8.925 |
| dev-check-fast | `make check-fast` | 11 | 0 | 83.180 |
| local-verify-pilot | `make verify-pilot` | 11 | 0 | 2.846 |
| stable-verify-pilot | `make verify-pilot` | 11 | 0 | 6.090 |
| runner-profile-impact | `make profile-impact` | 11 | 0 | 29.217 |
| seed-policy-transfer-730 | `make evaluate-policy-transfer` | 73 | 0 | 553.702 |
| measured-benchmark-impact | `make benchmark-impact` | 11 | 0 | 474.990 |
| blind-first | `impact_protocol.blind(freeze, source) then exclusive first write` | 11 | 0 | 70.833 |
| assembled | `assemble(development, b) then metadata hash` | 11 | 1 | 22.673 |
| unset pin rejection | `make evaluate-http-dispatch` | 11 | 2 | 0.839 |
| unset pin rejection | `make evaluate-http-dispatch 'IMPACT_FLAGS=--reverse --cold --verify-only'` | 73 | 2 | 0.652 |
| cli-main | `make compare-impact CASE=httpx_retry_sleep REFERENCE=transfer CANDIDATE=combined BUDGET=5 POOL=unchanged` | 11 | 0 | 1.201 |
| cli-file | `make compare-impact CASE=httpx_retry_sleep REFERENCE=transfer CANDIDATE=combined BUDGET=5 POOL=unchanged FORMAT=json` | 11 | 0 | 0.939 |
| cli-miss | `make explain-impact CASE=aiohttp_methods TEST=tests/test_client.py::test_add_trace_request_ctx ENGINE=combined` | 11 | 0 | 1.389 |
| cli-http | `make explain-impact CASE=httpx_retry_sleep TEST=tests/test_transport.py::test_async_failed_request ENGINE=combined` | 11 | 0 | 1.185 |
| cli-success | `make explain-impact CASE=httpx_retry_sleep TEST=tests/test_transport.py::test_async_successful_request ENGINE=combined` | 11 | 0 | 1.303 |
| cli-removal | `make explain-impact CASE=httpx_retry_sleep TEST=tests/test_retry.py::test_retry_validation_negative_total ENGINE=combined FORMAT=json` | 11 | 0 | 0.977 |
| cli-group | `make compare-impact GROUP=stage-b POOL=whole_head BUDGET=5 FORMAT=json` | 11 | 0 | 0.978 |
| cli-group-regression | `make compare-impact GROUP=regression POOL=unchanged BUDGET=all` | 11 | 0 | 1.159 |
| expected error | `make compare-impact CASE=unknown` | 11 | 2 | 1.607 |
| expected error | `make compare-impact CASE=polite_headers CANDIDATE=ranking` | 11 | 2 | 1.256 |
| complete-check-fast | `make check-fast` | 11 | 0 | 49.655 |
| replay-http-110 | `make evaluate-http-dispatch` | 11 | 0 | 138.104 |
| seed-policy-transfer-731 | `.venv/bin/python -m scripts.evaluate_policy_transfer --reverse` | 73 | 0 | 463.587 |
| replay-http-111 | `make evaluate-http-dispatch IMPACT_FLAGS=--reverse` | 11 | 0 | 161.863 |
| replay-http-731 | `make evaluate-http-dispatch 'IMPACT_FLAGS=--reverse --cold --verify-only'` | 73 | 0 | 377.885 |
| replay-http-730 | `make evaluate-http-dispatch` | 73 | 0 | 322.040 |
| release-check | `make check` | 11 | 0 | 2086.871 |
| final-check | `make check TEST_WORKERS=6` | 73 | 0 | 1064.662 |
| lighter-benchmark-impact | `make benchmark-impact` | 11 | 0 | 169.958 |

## Other captures

The development subsets were independently recorded before assembly using the frozen `impact_replay.annotated` function in order history, controls and A. This is the same measurement used for replay. Their canonical hashes exclude no fields.

- history with 353 cases, `0dbc252c3fbe0cbf3724276463a8a2ebe8e9b4b740a70e788ed4b2037acdd98b` at 123.842 s cumulative.
- controls with 24 cases, `ffdcd075d0de12e592b0da75ed353c0c3695165d5a4d90f1b883f6ebe781f9b0` at 128.783 s cumulative.
- a with 4 cases, `eeb9b63fa121286ba3eab3fa4f19a8b50d3121a54dc206ec2828b36ce7c939f8` at 134.378 s cumulative.

The candidate and source freezes, first result, resource trial records and the new CLI guide live beside this document. The first Stage A baselines were saved by `PYTHONHASHSEED=11 .venv/bin/python -m scripts.impact_sources` with exit 0. Both stage readers and their timing evidence are described in the screen notes. No command stages or publishes code.

## Linux check and screen verification

The address-space check skipped by macOS was also run independently in
a temporary read-only ARM64 container with CPython 3.12.16 and pytest
9.2.0. The source tree and both small test files were mounted read-only.
The targeted test passed in 5.20 s with a 0.69 s test call. Start,
pull, container run including dependencies and stop all returned 0 in
52.488, 8.273, 69.830 and 12.678 seconds respectively. The resolved
official Python image digest was
`sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76`.
The temporary container was removed and Colima was returned to its
previous stopped state. The pulled image remains cached.

```sh
colima start --profile codeimpact --vm-type vz --cpu 4 --memory 6 --disk 24 --activate=false
docker --context colima-codeimpact pull --platform linux/arm64 python:3.12-slim
docker --context colima-codeimpact run --rm --platform linux/arm64 \
  --read-only --tmpfs /tmp:rw,exec,nosuid,nodev,size=192m \
  --cap-drop ALL --security-opt no-new-privileges --user 65534:65534 \
  -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 -w /app \
  --mount "type=bind,src=$PWD/src/codeimpact,dst=/usr/local/lib/python3.12/site-packages/codeimpact,readonly" \
  --mount "type=bind,src=$PWD/tests/test_execution.py,dst=/app/tests/test_execution.py,readonly" \
  --mount "type=bind,src=$PWD/tests/worker_fixture.py,dst=/app/tests/worker_fixture.py,readonly" \
  --mount "type=bind,src=$PWD/requirements-dev.lock,dst=/app/requirements-dev.lock,readonly" \
  --mount "type=bind,src=$PWD/requirements-check.lock,dst=/app/requirements-check.lock,readonly" \
  python:3.12-slim sh -ec '
    python -VV
    uname -sm
    python -m venv --system-site-packages /tmp/env
    grep -Ei "^(pygments|annotated-types|iniconfig|packaging|pluggy|psutil|pydantic|pydantic_core|pytest|typing-inspection|typing_extensions)==" requirements-dev.lock >/tmp/subset.txt
    /tmp/env/bin/python -m pip --disable-pip-version-check install --index-url https://pypi.org/simple --only-binary=:all: --no-cache-dir --no-deps -r /tmp/subset.txt
    /tmp/env/bin/python -m pip check
    /tmp/env/bin/python -m pytest -p no:cacheprovider -vv --durations=1 tests/test_execution.py::test_linux_address_space_limit
  '
colima stop --profile codeimpact
```

The [source verification commands](screen/README.md) passed for both
stages, including the mirror checks. The Stage B bare mirror replay
took 449.96 s. Four duplicate encounters in three post-capacity pairs
each had at least 701 distinct IDs. All were independently excluded
by the original size limit.

## Dashboard and CLI verification

[The dashboard log](../../docs/DASHBOARD_REVIEW.md) gives commands,
browser profiles and exits. A separate compiled TypeScript check accepted
7,740 combined-vs-reference comparisons generated from the final receipt
with exit 0 in 29.069 s. The largest file was 1,029,468 bytes formatted.

## Final repository checks

A Makefile review after the full run caught that introducing
`setup-python` first would change the target selected by bare `make`.
Restoring the declaration order kept `setup` as the default. Only
the order of those two declarations changed. `make -n` and
`make -n setup` both printed the same four setup commands, including
`npm ci`. The output of `make -n check` and
`make -n evaluate-http-dispatch` matched the respective commands
before that change. All four dry runs and comparisons exited 0.
No test, recipe or candidate changed after the final full check.

A local comparison of Git blob IDs against `git ls-tree -r HEAD`
matched all 849 historical files under datasets, corpus and benchmarks.
The 90 distinct evaluation targets in the earlier workflow all appear
in the new workflow and each had an exit 0 in the run log.
`git diff --check` passed and `git diff --cached --stat` was empty.

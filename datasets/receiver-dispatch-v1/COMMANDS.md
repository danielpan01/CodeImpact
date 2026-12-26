# Local replay and receipts

The local starting point was clean `main` at
`460649542f087013ef232fe102a9825b457fa11c`. The tracking branch
and hosted main matched. [Hosted checks](https://github.com/danielpan01/CodeImpact/actions/runs/51854125073)
passed on that merge. That run covers the baseline only.
During verification, hosted main advanced by [one daily report](https://github.com/danielpan01/CodeImpact/commit/4e4610e7892050269d2804a5b2f398ee1473fe13)
affecting only `docs/maintenance/daily-health.md`. No push workflow
run was listed for that maintenance commit at the check. The local
branch and the evaluation parent remained at the requested merge.

Before edits, `PYTHONHASHSEED=11 make evaluate-argument-dispatch` reproduced
405 cases. SHA-256 receipts were
`0c60d83cda1cad9b99ad4ec67e6ee56f6c4e375746cce5b7db76b4358097f12d`
for the report,
`01eb0291671a60ec8ff5dfe50d945eec5a080dc3d37963074c0067ecc0c6f58e`
for its budget tables and
`d2403185c048ace185e3ff5fafd7a9c699930af3df242b7f1b5aaba14dfafb9e`
for its first fresh sample.

## Offline commands

Use the CodeImpact Python 3.12 environment. These commands analyze
pinned source text without loading upstream packages.

```sh
.venv/bin/python -m scripts.receiver_screen
.venv/bin/pytest --no-cov tests/test_receiver_*.py
PYTHONHASHSEED=11 make evaluate-receiver-dispatch
PYTHONHASHSEED=11 make evaluate-receiver-dispatch RECEIVER_FLAGS='--cold --verify-only'
PYTHONHASHSEED=11 make evaluate-receiver-dispatch RECEIVER_FLAGS='--cold --reverse --verify-only'
PYTHONHASHSEED=73 make evaluate-receiver-dispatch RECEIVER_FLAGS='--cold --verify-only'
PYTHONHASHSEED=73 make evaluate-receiver-dispatch RECEIVER_FLAGS='--cold --reverse --verify-only'
make compare-receivers CASE=arg_bencode TEST=tests/test_bencode.py::test_decode_simple
make compare-receivers CASE=arg_tokens TEST=tests/test_key_length.py::test_key_length
make compare-receivers CASE=arg_config TEST=tests/test_argparse.py::TestArgparse.test_missing_toml
make check-fast
make check TEST_WORKERS=6
make verify-pilot
```

Separately, run `make benchmark-receivers` on a quiet host. It emits a
new observation on stdout. Keep it separate from `resources.json`.
The regular evaluator rechecks timing arithmetic and process output
identities against the pinned trial without resampling wall time.

## Source audit

The [frame](screen/frame.json) and [protocol](screen/PROTOCOL.md)
preceded source review. Git objects were obtained as data in temporary
bare directories numbered `b01.git` through `b56.git`. For each entry,
the fetch used its exact tip, depth 41, HTTPS only, no tags, hooks,
redirects, submodules or checkout. The run checked all fetched ancestry
against earlier data in addition to checking the first-parent ledgers.
Optional independent reconstruction with those local objects uses

```sh
.venv/bin/python -W ignore::SyntaxWarning -m scripts.receiver_screen --mirrors /path/to/bare-directories
```

The normal offline audit needs only the committed snapshots and
receipts. It verifies source and fixture hashes, discovery, operation
ranges, Git provenance, labels, selected pairs and mechanical decisions
on selected inputs. Full excluded-pair reconstruction requires the
external bare objects. Eligibility judgments are manual draft
annotations, independent review pending.

## Freeze sequence

1. [Implementation and references](freeze.json) SHA-256
   `3288a0270e1c754bcecaf0b764b79239b65933bef8e2b3b07bd1fa4212facd91`.
2. [Review inventory](screen/freeze.json) SHA-256
   `5a9b43a86bbb933204ca48bcfe575c2235c38312e040adeb5a03809fba7276a7`
   and [source seal](sources.json) SHA-256
   `d8ed9ff7090a9663ca319949935655ac7c49d3b71526efaa5ea47e18828df888`.
3. `receiver_study.fresh` rechecked both seals, replayed the source
   audit and produced the [first fresh result](fresh-first.json) with
   seed 11. The initial run used exclusive file creation. SHA-256
   `b03ab54038d5fd5f104d98c3b06495b98361f5ddc72bd3a87f36e1cd898a6438`.
4. `receiver_study.assemble` joins the development replay, unchanged
   first observation and first timing receipt. `receiver_metrics.views`
   derives the complete budget matrix. Normal replay verifies the
   canonical bytes before writing reports to `reports/`.

## Additional controls

The first dispatch regressions failed before the new modules existed.
The second negative pass exposed acceptance of extra eager setup and
missing edit isolation. The final suite checks both conditions.
An additional 26 mutations in memory checked both sides separately,
including a subclass overriding the decoder, a changed alias, opaque
class selection, invalid prefixes, unmatched ends, early termination
and payload or numeric delimiters. None of the mutations touched a pin.
The [development traces](PATHS.md) describe the precise boundaries.

## Linux-only test

The macOS worker cannot exercise Linux address-space enforcement.
The same CodeImpact test passed in 1.10 s under Linux aarch64,
Python 3.12.16. The local CodeImpact VM was initially stopped.
It was started for this check and stopped again before timing.
Only CodeImpact test dependencies were installed in a temporary
environment inside the existing container image.

```sh
colima start --profile codeimpact --vm-type vz --cpu 4 --memory 6 --disk 24 --activate=false
docker --context colima-codeimpact run --rm --pull=never --platform linux/arm64 \
  --read-only --tmpfs /tmp:rw,exec,nosuid,nodev,size=192m \
  --cap-drop ALL --security-opt no-new-privileges --user 65534:65534 \
  -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 -w /app \
  --mount "type=bind,src=$PWD/src/codeimpact,dst=/usr/local/lib/python3.12/site-packages/codeimpact,readonly" \
  --mount "type=bind,src=$PWD/tests/test_execution.py,dst=/app/tests/test_execution.py,readonly" \
  --mount "type=bind,src=$PWD/tests/worker_fixture.py,dst=/app/tests/worker_fixture.py,readonly" \
  --mount "type=bind,src=$PWD/requirements-dev.lock,dst=/app/requirements-dev.lock,readonly" \
  python@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76 sh -ec '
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

## Local checks

Commands ran at repository root with the indicated `PYTHONHASHSEED`.
Elapsed times include startup. Verification jobs overlapped. The
[resource trial](PERFORMANCE.md) ran separately on a quiet host.
Exit 0 for the benchmark and evaluation indicates successful measurement
or reproduction. The decision inside the receipt remains negative.

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make benchmark-receivers` | 11 | 0 | 966.674 |
| `.venv/bin/python -m scripts.receiver_screen` | 11 | 0 | 1.004 |
| `.venv/bin/pytest --no-cov tests/test_receiver_*.py` | 11 | 0 | 6.082 |
| `make check-fast` | 11 | 0 | 493.761 |
| `make check TEST_WORKERS=6` | 73 | 0 | 1204.646 |
| `make verify-pilot` | 11 | 0 | 8.047 |
| `make verify-pilot` | 11 | 0 | 2.439 |
| `make compare-receivers CASE=arg_bencode` | 11 | 0 | 18.197 |
| `make compare-receivers CASE=arg_bencode TEST=tests/test_bencode.py::test_decode_simple` | 11 | 0 | 22.436 |
| `make compare-receivers CASE=arg_tokens CANDIDATE=validators TEST=tests/test_key_length.py::test_key_length FORMAT=json` | 11 | 0 | 21.350 |
| `make compare-receivers CASE=arg_config TEST=tests/test_argparse.py::TestArgparse.test_missing_toml` | 11 | 0 | 44.815 |
| `make evaluate-receiver-dispatch` | 11 | 0 | 442.492 |
| `make evaluate-receiver-dispatch 'RECEIVER_FLAGS=--cold --verify-only'` | 11 | 0 | 1155.704 |
| `make evaluate-receiver-dispatch 'RECEIVER_FLAGS=--cold --reverse --verify-only'` | 11 | 0 | 1159.049 |
| `make evaluate-receiver-dispatch 'RECEIVER_FLAGS=--cold --verify-only'` | 73 | 0 | 1159.954 |
| `make evaluate-receiver-dispatch 'RECEIVER_FLAGS=--cold --reverse --verify-only'` | 73 | 0 | 1157.531 |

## Prior offline comparisons

| Command | Seed | Exit | Elapsed s |
| --- | ---: | ---: | ---: |
| `make evaluate-argument-dispatch` | 11 | 0 | 115.673 |
| `make audit-accuracy` | 11 | 0 | 4.167 |
| `make evaluate-exported-helper` | 11 | 0 | 120.647 |
| `make evaluate-batch-pipeline` | 11 | 0 | 80.870 |
| `make evaluate-package-dispatch` | 11 | 0 | 63.897 |
| `make evaluate-http-dispatch` | 11 | 0 | 72.979 |
| `make evaluate-module-scope` | 11 | 0 | 68.011 |
| `make evaluate-fixture-instances` | 11 | 0 | 4.909 |
| `make evaluate-real-fixture-instances` | 11 | 0 | 1.581 |
| `make evaluate-module-fixture` | 11 | 0 | 18.945 |
| `make evaluate-fixture-marks` | 11 | 0 | 21.975 |
| `make evaluate-fixture-receivers` | 11 | 0 | 22.650 |
| `make evaluate-fixture-stream-budget` | 11 | 0 | 4.365 |
| `make evaluate-real-v6-pytest-registration` | 11 | 0 | 48.406 |
| `make evaluate-evidence-priority` | 11 | 0 | 17.648 |
| `make evaluate-test-package-alias` | 11 | 0 | 10.146 |
| `make evaluate-formatter-exports` | 11 | 0 | 31.227 |
| `make evaluate-guarded-typing` | 11 | 0 | 11.691 |
| `make evaluate-annotation-impact` | 11 | 0 | 31.472 |
| `make evaluate-consumed-generator` | 11 | 0 | 8.939 |
| `make evaluate-inner-generator` | 11 | 0 | 37.900 |
| `make evaluate-outer-generator` | 11 | 0 | 27.599 |
| `make evaluate-sqlparse-generator` | 11 | 0 | 9.927 |
| `make evaluate-real-v4-reexports` | 11 | 0 | 18.127 |
| `make evaluate-split-registration` | 11 | 0 | 125.716 |
| `make evaluate-package-method` | 11 | 0 | 13.912 |
| `make evaluate-policy-transfer` | 11 | 0 | 437.293 |

All 1,021 tracked files in `datasets`, `benchmarks` and `corpus`
matched their original Git objects from the merge commit. Historical
labels, eligibility, source captures and first results remain intact.

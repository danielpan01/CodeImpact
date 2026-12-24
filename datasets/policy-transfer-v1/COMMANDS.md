# Local command record

Elapsed wall time in seconds on macOS arm64 and Python 3.12.0. Independent
jobs with distinct output files ran concurrently. Timings include contention
and are separate from the fresh-process resource gate. Commands are from the
repository root with an existing development environment.

## Before editing

| Command | Exit | Seconds |
| --- | ---: | ---: |
| `make evaluate-async-dispatch` | 0 | 64.413 |
| `make evaluate-fixed-budget` | 0 | 1.201 |
| `make evaluate-retry-cells` | 0 | 55.989 |
| `make evaluate-retry-policy` | 0 | 67.085 |
| `make evaluate` | 0 | 0.700 |

## Seed and order checks

Each cell gives exit code / seconds. F uses the original order and R
reverses the file mapping in both snapshots before analysis. Run the
listed command with `PYTHONHASHSEED=11` or `PYTHONHASHSEED=73`.
All four outputs for each row had identical bytes. Each dataset report
also matched the original pinned result. The authored gate compares its
historical and successor hashes internally.

| Command F | Command R | 11 F | 11 R | 73 F | 73 R |
| --- | --- | --- | --- | --- | --- |
| `make evaluate` | see below | 0 / 0.949 | 0 / 1.107 | 0 / 1.102 | 0 / 0.858 |
| `make evaluate-fixed-budget` | `.venv/bin/python -m scripts.evaluate_fixed_budget --reverse` | 0 / 1.459 | 0 / 1.418 | 0 / 1.574 | 0 / 1.855 |
| `make evaluate-retry-cells` | `.venv/bin/python -m scripts.evaluate_retry_cells --reverse` | 0 / 67.406 | 0 / 68.681 | 0 / 68.692 | 0 / 78.958 |
| `make evaluate-async-dispatch` | `.venv/bin/python -m scripts.evaluate_async_dispatch --reverse` | 0 / 77.457 | 0 / 77.145 | 0 / 88.761 | 0 / 84.503 |
| `make evaluate-retry-policy` | `.venv/bin/python -m scripts.evaluate_retry_policy --reverse` | 0 / 82.143 | 0 / 80.389 | 0 / 96.059 | 0 / 83.334 |
| `make evaluate-policy-transfer` | `.venv/bin/python -m scripts.evaluate_policy_transfer --reverse` | 0 / 205.221 | 0 / 218.476 | 0 / 221.266 | 0 / 223.063 |

| Gate | SHA-256 |
| --- | --- |
| authored | `95044fc6b43d6c5123c3b4ea33d3fd8d31fdc98b386876a7079d2b2cf3e38270` |
| fixed-budget | `7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3` |
| retry-cells | `06f6c69cf4023a735e675e6590e0c021a113fdc00ac0910dbeafca5b6c3ea035` |
| async-dispatch | `612e6ad789b579d7af498605e0544239db0fb81bb599c10b13ebc150bed7bb5c` |
| retry-policy | `973e8415dc3ddb44991af445b88c0504d9d013e11f729300818b8d152b1fe023` |
| policy-transfer | `d27615269fa8716de2e0c152e8dea10d0e9a02409d085cdbee045986a5f91367` |

The authored command has no reverse switch. In a local harness the
first attempt read the wrong field on CorpusCase and exited 1 before
evaluation (0.266 s). The corrected harness below passed both seeds.
No tracked gate was changed. Run with the virtual environment Python.

```python
from codeimpact import evaluate as e
original=e.load_corpus
def load(*a,**kw):
 cases=original(*a,**kw)
 for c in cases:
  for s in (c.request.base,c.request.head):
   s.files=dict(reversed(s.files.items()))
 return cases
e.load_corpus=load
raise SystemExit(e.main(['--runtime-imports']))
```

## Source verification and resources

| Command | Exit | Seconds |
| --- | ---: | ---: |
| `.venv/bin/python -m scripts.transfer_sources a --mirrors reports/transfer-sources` | 0 | 16.129 |
| `.venv/bin/python -m scripts.transfer_sources b --mirrors reports/transfer-sources` | 0 | 38.381 |
| `PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_policy_transfer` | 0 | 107.147 |

Optional mirror checks used local bare Git objects. The network-independent
gate verifies the frozen ledgers and complete accepted captures. See
[raw times and peak RSS](resources.json) and the [reference reuse trials](reuse.json).
The latter used `PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_policy_transfer --reuse`
with exit 0. All four measured workload times are recorded in nanoseconds.

## Tests and CLI

| Command | Exit | Seconds |
| --- | ---: | ---: |
| `.venv/bin/pytest --no-cov -q tests/test_transfer_dispatch.py tests/test_transfer_exits.py tests/test_transfer_replay.py tests/test_transfer_setup.py tests/test_transfer_sources.py tests/test_compare_policy.py` | 0 | 14.289 |
| `make check` | 0 | 7789.888 |

Each command below ran twice. Both exits were zero and the output
bytes matched across seeds.

| Command | Seed 11 seconds | Seed 73 seconds |
| --- | ---: | ---: |
| `make compare-policy CASE=aioretry_policy BUDGET=5 POOL=unchanged REFERENCE=policy FORMAT=json` | 0.306 | 0.298 |
| `make compare-policy CASE=aioretry_policy BUDGET=5 POOL=unchanged REFERENCE=policy FORMAT=text` | 0.290 | 0.302 |
| `make compare-policy CASE=aiohttp_methods BUDGET=3 POOL=unchanged REFERENCE=shipped FORMAT=json` | 0.290 | 0.303 |
| `make compare-policy CASE=aiohttp_methods BUDGET=3 POOL=unchanged REFERENCE=shipped FORMAT=text` | 0.292 | 0.297 |
| `make compare-policy CASE=httpx_retry_sleep BUDGET=10 POOL=whole_head REFERENCE=policy FORMAT=json` | 0.298 | 0.290 |
| `make compare-policy CASE=httpx_retry_sleep BUDGET=10 POOL=whole_head REFERENCE=policy FORMAT=text` | 0.302 | 0.304 |
| `make compare-policy CASE=riprova_timeout BUDGET=10 POOL=unchanged REFERENCE=shipped FORMAT=json` | 0.301 | 0.306 |
| `make compare-policy CASE=riprova_timeout BUDGET=10 POOL=unchanged REFERENCE=shipped FORMAT=text` | 0.292 | 0.306 |

# First uncached trial

`make benchmark-receivers` ran with seed 11 on macOS-26.6.2-arm64-arm-64bit, Python
3.12.0. The last host sample before launch was 69.59% idle.
Other inference, builds and tests waited. Documentation continued. Ordinary desktop activity continued. Wall time including
startup was 966.674 s. The [raw receipt](resources.json) preserves
the first trial. No repeat replaced it.

The [harness](../../scripts/benchmark_receivers.py) uses the three existing
workloads. Each observation uses a fresh Python process. One validating
warm-up per arm and workload is discarded before eleven cyclic
rotations and their reverses. The gate sees 726 measured observations,
22 per arm and workload, plus 33 excluded warm-ups. Every process
checks the same report and proof digests for its arm. The replay
also checks all ten reference signatures against the prior trial.
Timing includes analysis, proofs and ordering, with request loading,
external validation and serialization outside the timer. Peak RSS is
a process measurement.

These workloads have no supplemental batch capture. They measure the
cost of preserving earlier analysis with the new candidate enabled.
A separate Cucco trial measures the active batch proof.

## Median milliseconds / maximum MiB

| Arm | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | 111.273 / 62.469 | 177.301 / 70.062 | 1555.916 / 154.297 |
| async | 109.786 / 61.922 | 193.637 / 70.172 | 1553.993 / 157.719 |
| policy | 123.148 / 63.734 | 190.787 / 69.828 | 1573.568 / 154.281 |
| transfer | 135.175 / 63.688 | 187.506 / 68.469 | 1525.319 / 147.766 |
| http | 138.605 / 63.812 | 190.625 / 71.797 | 1553.407 / 151.141 |
| scope | 141.089 / 63.969 | 194.470 / 69.281 | 1544.110 / 152.328 |
| package | 142.758 / 64.219 | 198.657 / 70.359 | 1572.738 / 157.922 |
| batch | 139.977 / 64.000 | 196.742 / 71.547 | 1560.908 / 151.578 |
| exported | 141.081 / 64.703 | 192.167 / 71.562 | 1548.263 / 157.266 |
| arguments | 139.437 / 63.953 | 196.090 / 70.375 | 1554.032 / 157.047 |
| combined | 134.689 / 63.578 | 194.262 / 68.484 | 1549.835 / 156.641 |

## Combined versus every reference

Each cell is relative median time in percent and change in maximum
RSS in MiB. Negative values mean lower cost. The limits apply to
each unrounded comparison.

| Reference | python-aioretry | Riprova | Traitlets |
| --- | ---: | ---: | ---: |
| shipped | +21.044% / +1.109 | +9.566% / -1.578 | -0.391% / +2.344 |
| async | +22.683% / +1.656 | +0.322% / -1.688 | -0.268% / -1.078 |
| policy | +9.371% / -0.156 | +1.821% / -1.344 | -1.508% / +2.359 |
| transfer | -0.359% / -0.109 | +3.603% / +0.016 | +1.607% / +8.875 |
| http | -2.825% / -0.234 | +1.908% / -3.312 | -0.230% / +5.500 |
| scope | -4.536% / -0.391 | -0.107% / -0.797 | +0.371% / +4.312 |
| package | -5.652% / -0.641 | -2.213% / -1.875 | -1.456% / -1.281 |
| batch | -3.778% / -0.422 | -1.261% / -3.062 | -0.709% / +5.062 |
| exported | -4.531% / -1.125 | +1.090% / -3.078 | +0.102% / -0.625 |
| arguments | -3.406% / -0.375 | -0.932% / -1.891 | -0.270% / -0.406 |

* **aioretry_policy** pass. Worst median overhead +22.683% (limit 25%). Largest peak RSS difference +1.656 MiB (limit +12 MiB).
* **riprova_timeout** pass. Worst median overhead +9.566% (limit 20%). Largest peak RSS difference +0.016 MiB (limit +12 MiB).
* **traitlets** pass. Worst median overhead +1.607% (limit 10%). Largest peak RSS difference +8.875 MiB (limit +12 MiB).

## Active batch control

Cucco uses the existing verified capture. Each arm had one validating
warm-up and twelve retained observations. Uncaptured means batch without
the supplemental data. This separate diagnostic has no release threshold.

| Arm | Median ms | Maximum MiB |
| --- | ---: | ---: |
| package | 172.656 | 65.062 |
| uncaptured | 177.627 | 64.297 |
| batch | 631.008 | 68.719 |
| exported | 639.797 | 66.672 |
| arguments | 621.862 | 68.734 |
| combined | 617.573 | 67.047 |

## Active receiver diagnostic

The gate workloads do not activate these receiver rules. After the
suite, two separate seed-11 processes measured just the projection on
the three active development requests. Each invocation starts from a
validated frozen parent. Twelve samples per case measure process CPU
time with parsing, decision and report projection. They exclude the
parent run, authentication, validation and checks after the timer.
The first process requested independent reconstruction for each ID.
The second allowed normal revision-local reuse within each projection.
Both checked equality of the resulting orders, report, additions,
removals and ledger on every invocation.

| Request | Cold median CPU ms | Local reuse median CPU ms |
| --- | ---: | ---: |
| tomlparse | 5.9815 | 5.9135 |
| LocalizationKit | 40.972 | 40.751 |
| torrentool | 299.2145 | 47.792 |

The stored path can reuse the per-side revision index across absent
tests. Cold validation still rebuilds it. The other paths inspect
their captures once per revision in either mode. This is a separate
diagnostic with no promotion threshold. It measures no full-request
speedup and changes no decision or release receipt.

Run from the root. For the second process replace the final `True`
in `receiver_engine.project` with `False`. Keep the parent cold.

```sh
PYTHONHASHSEED=11 .venv/bin/python - <<'PY'
from statistics import median
from time import process_time_ns

from scripts import argument_screen, receiver_engine
from scripts.evaluate_receiver_dispatch import load
from scripts.receiver_study import supplemental, transfer, transfer_corpus

report = load()
settings, _ = transfer_corpus.frozen(transfer.FREEZE)
for cid, pair, _ in argument_screen.load():
    if cid not in ("arg_bencode", "arg_tokens", "arg_config"):
        continue
    capture = supplemental(argument_screen, cid)
    run = receiver_engine.Experiment(capture=capture, cold=True)
    run.analyze(pair, **settings)
    run.validate()
    assert run.ledger == report["cases"][cid]["receivers"]
    expected = (run.report, run.orders, run.ledger, run.added, run.removed)
    samples = []
    for i in range(12):
        start = process_time_ns()
        result = receiver_engine.project(pair, run.parent, capture, True)
        elapsed = process_time_ns() - start
        assert expected == result
        samples.append(elapsed)
    print(cid, median(samples) / 1e6, samples)
PY
```

Raw observations list the case, median milliseconds and nanoseconds
per invocation. The first three rows are cold.

```text
arg_config 5.9815 [6866000, 6061000, 5958000, 5861000, 5956000, 6031000, 6081000, 5980000, 5983000, 5954000, 6077000, 5929000]
arg_tokens 40.972 [41046000, 40945000, 74440000, 40999000, 41033000, 40562000, 40744000, 40416000, 67207000, 40674000, 40494000, 41500000]
arg_bencode 299.2145 [271940000, 314956000, 299395000, 297457000, 271374000, 299102000, 299327000, 317793000, 288818000, 299347000, 306815000, 281888000]
arg_config 5.9135 [6900000, 5930000, 5874000, 6049000, 5910000, 5860000, 5917000, 5840000, 5992000, 5904000, 5877000, 6028000]
arg_tokens 40.751 [41896000, 40856000, 70904000, 40954000, 41253000, 40646000, 40306000, 40162000, 65213000, 40095000, 39695000, 40533000]
arg_bencode 47.792 [47732000, 48450000, 47852000, 47937000, 47659000, 47397000, 77227000, 47669000, 47991000, 47642000, 47375000, 47949000]
```

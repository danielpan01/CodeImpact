"""Balanced fresh-process decision-stage diagnostic. No release verdict."""

import argparse
import json
import os
import subprocess
import sys
import warnings
from statistics import median
from time import perf_counter_ns, process_time_ns

from codeimpact.real_evaluate import require
from scripts import relay_decisions, wsgi_delivery
from scripts.benchmark_operation import peak
from scripts.evaluate_wsgi import DATA, OUT, ROOT, prospective
from scripts.operation_record import digest
from scripts.scope_study import checked, serialize


def measure(sample, enabled):
    results = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        elapsed, cpu = perf_counter_ns(), process_time_ns()
        for a, b, inputs, prior, claims in sample:
            old = relay_decisions.infer(a, b, inputs, prior, claims)
            increment = wsgi_delivery.extend(a, b, inputs, old) if enabled else None
            results.append((old, increment))
        busy = process_time_ns() - cpu
        wall = perf_counter_ns() - elapsed
        memory = peak()
    return dict(wall_ns=wall, cpu_ns=busy, peak_bytes=memory, signature=digest(results))


def benchmark():
    archive = json.loads(
        checked(OUT, "report.json", json.loads((DATA / "receipt.json").read_bytes())["sha256"])
    )
    batch, _ = prospective()
    results = {}
    for name, keys in [
        ("panel", sorted(batch)),
        ("active", [k for k in sorted(batch) if archive["cases"][k]["proofs"]]),
    ]:
        require(keys, "No workload")
        tasks = [
            (a, b, inputs, relay["prior"], claims)
            for a, b, inputs, relay, claims in (batch[k] for k in keys)
        ]
        raw = serialize(tasks)
        want = {}
        for mode in ["relay", "enabled"]:
            expected = []
            for k in keys:
                ref = batch[k][3]
                row = archive["cases"][k]
                delta = dict(
                    order=row["orders"][mode], proofs=row["proofs"], refusals=row["refusals"]
                )
                expected.append((ref, delta if mode == "enabled" else None))
            want[mode] = digest(expected)
        samples = []
        for i in range(7):
            for mode in ["enabled", "relay"] if i % 2 == 0 else ["relay", "enabled"]:
                response = subprocess.run(
                    [sys.executable, "-m", "scripts.benchmark_wsgi", "--worker", mode],
                    cwd=ROOT,
                    input=raw,
                    capture_output=True,
                    check=True,
                    timeout=1200,
                    env=os.environ | dict(PYTHONHASHSEED="11"),
                )
                row = json.loads(response.stdout)
                require(row["signature"] == want[mode], "Timed decisions drifted")
                samples.append(dict(round=i, mode=mode, **row))

        def summary(mode, samples=samples):
            valid = [x for x in samples if x["mode"] == mode and x["round"] > 0]
            return dict(
                wall_ms=median(x["wall_ns"] for x in valid) / 1e6,
                cpu_ms=median(x["cpu_ns"] for x in valid) / 1e6,
                peak_mib=max(x["peak_bytes"] for x in valid) / 2**20,
            )

        results[name] = dict(
            keys=keys,
            input=digest(tasks),
            samples=samples,
            relay=summary("relay"),
            enabled=summary("enabled"),
        )
        print(name, results[name]["relay"], results[name]["enabled"], flush=True)
    (OUT / "timing.json").write_bytes(serialize(results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", choices=["enabled", "relay"])
    args = parser.parse_args()
    if args.worker:
        raw = sys.stdin.buffer.read(64 * 2**20 + 1)
        require(len(raw) <= 64 * 2**20, "Too much input")
        print(json.dumps(measure(json.loads(raw), args.worker == "enabled")))
    else:
        benchmark()


if __name__ == "__main__":
    main()

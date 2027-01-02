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
from scripts import relay_decisions, request_service, wsgi_delivery
from scripts.benchmark_operation import peak
from scripts.evaluate_request_service import DATA, OUT, ROOT, authenticated
from scripts.evaluate_wsgi import prospective
from scripts.operation_record import digest
from scripts.scope_study import checked, serialize


def measure(sample, enabled):
    results = []
    extra = 0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        elapsed, cpu = perf_counter_ns(), process_time_ns()
        for a, b, inputs, prior, claims in sample:
            old = relay_decisions.infer(a, b, inputs, prior, claims)
            parent = wsgi_delivery.extend(a, b, inputs, old)
            start = perf_counter_ns()
            increment = request_service.extend(
                a, b, inputs["settings"], parent["order"], parent["refusals"], enabled=enabled
            )
            extra += perf_counter_ns() - start
            results.append((old, parent, increment))
        busy = process_time_ns() - cpu
        wall = perf_counter_ns() - elapsed
        memory = peak()
    return dict(
        extra_ns=extra, wall_ns=wall, cpu_ns=busy, peak_bytes=memory, signature=digest(results)
    )


def benchmark():
    archive = json.loads(
        checked(OUT, "report.json", json.loads((DATA / "receipt.json").read_bytes())["sha256"])
    )
    parents = authenticated()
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
        for mode in ["disabled", "enabled"]:
            expected = []
            for k in keys:
                ref = batch[k][3]
                row = archive["cases"][k]
                delta = dict(
                    order=row["orders"][mode], proofs=row["proofs"], refusals=row["refusals"]
                )
                base = parents[k]
                parent = dict(
                    order=base["orders"]["enabled"],
                    proofs=base["proofs"],
                    refusals=base["refusals"],
                )
                if mode == "disabled":
                    delta.update(proofs={}, refusals={})
                expected.append((ref, parent, delta))
            want[mode] = digest(expected)
        samples = []
        for i in range(7):
            for mode in ["enabled", "disabled"] if i % 2 == 0 else ["disabled", "enabled"]:
                response = subprocess.run(
                    [sys.executable, "-m", "scripts.benchmark_request_service", "--worker", mode],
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
                extra_ms=median(x["extra_ns"] for x in valid) / 1e6,
                wall_ms=median(x["wall_ns"] for x in valid) / 1e6,
                cpu_ms=median(x["cpu_ns"] for x in valid) / 1e6,
                peak_mib=max(x["peak_bytes"] for x in valid) / 2**20,
            )

        results[name] = dict(
            keys=keys,
            input=digest(tasks),
            samples=samples,
            disabled=summary("disabled"),
            enabled=summary("enabled"),
        )
        print(name, results[name]["disabled"], results[name]["enabled"], flush=True)
    (OUT / "timing.json").write_bytes(serialize(results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", choices=["enabled", "disabled"])
    args = parser.parse_args()
    if args.worker:
        raw = sys.stdin.buffer.read(64 * 2**20 + 1)
        require(len(raw) <= 64 * 2**20, "Too much input")
        print(json.dumps(measure(json.loads(raw), args.worker == "enabled")))
    else:
        benchmark()


if __name__ == "__main__":
    main()

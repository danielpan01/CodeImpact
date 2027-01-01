"""Supplementary performance-only phase. Compare Relay on Compass's mirrored schedule."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_compass as compass
from scripts import benchmark_operation as bench
from scripts import phase_manifest
from scripts.scope_study import serialize

MODULE = "scripts.benchmark_relay_rotation"
VERSION = "relay-operation-rotation-v1"


def policy():
    return dict(
        operation="scripts.relay_runtime.study",
        schedule=[list(row) for row in compass.plan(False)],
        references=list(compass.ARMS[:-1]),
        time="median",
        memory="maximum",
    )


def assess(records, diagnostic=False):
    # The same signatures, elapsed-time and peak checks as on Compass. No
    # permission to adopt follows from a timing result in this isolated stage.
    report = compass.analyze(records, diagnostic)
    workloads = list(report["workloads"].values())
    eligible = not diagnostic and all(not w["crowded"] for w in workloads)
    return report | dict(
        qualified=eligible,
        passed=eligible and all(w["passed"] for w in workloads),
    )


def worker():
    """An isolated process imports both implementations before starting its clock."""
    from scripts import relay_runtime

    def propose(files, given, arm):
        require(arm == "combined", "Unexpected arm")
        return relay_runtime.study(*files, given, checks=bench.UNCHECKED)

    original = bench.propose
    try:
        bench.propose = propose
        value = bench.trial("combined", json.load(sys.stdin))
        sys.stdout.buffer.write(serialize(value))
    finally:
        bench.propose = original


def sample(arm, data):
    if arm != "optimized":
        return compass.observe(arm, data)
    raw = subprocess.check_output(
        [sys.executable, "-m", MODULE, "worker"],
        cwd=bench.ROOT,
        input=serialize(data | dict(warmup=False)),
        timeout=1200,
    )
    out = json.loads(raw)
    fields = {k: out.pop(k) for k in bench.fields("combined")}
    return fields | dict(hash=canonical_hash(out)), out


def measure(cid, data, i, order, cpu):
    records = []
    key = canonical_hash(data["request"])
    for arm in order:
        load = os.getloadavg()[0]
        sample_stats, result = sample(arm, data)
        records.append(
            sample_stats
            | dict(
                case=cid,
                row=i,
                arm=arm,
                input=key,
                processors=cpu,
                load=[load, os.getloadavg()[0]],
                result=result if i == 0 else None,
            )
        )
    hashes = {r["arm"]: r["hash"] for r in records}
    require(hashes["combined"] == hashes["optimized"], "Record mismatch")
    return records


def run(folder):
    from scripts.operation_contract import VERSION as grammar

    cpu = os.cpu_count() or 1
    require(not bench.crowded(os.getloadavg()[0], cpu), "Busy host")
    require(os.environ.get("PYTHONHASHSEED") == "11", "Seed must be 11")
    expected = bench.expected()
    inputs = dict(bench.workloads())
    schedule = policy()["schedule"]
    sources = {
        f"{cid}/{i:02}": bench.snapshots(data)
        for cid, data in inputs.items()
        for i in range(len(schedule))
    }
    settings = {}
    for cid, data in inputs.items():
        require(canonical_hash(data["request"]) == expected[cid]["input_sha256"], "Input drift")
        settings[cid] = {k: v for k, v in data.items() if k != "request"}
    plan = dict(
        phase=VERSION,
        grammar=grammar,
        entries=[MODULE],
        order=list(sources),
        inputs=list(bench.PINS),
        overlap={},
        reviews=[],
        sources=sources,
        resources=dict(increase_percent=bench.LIMITS, extra_peak_bytes=bench.EXTRA_PEAK),
        settings=dict(processors=cpu, workloads=settings),
        scoring=policy(),
    )
    require(not bench.crowded(os.getloadavg()[0], cpu), "Busy host")
    phase_manifest.freeze(folder, plan)
    require(not bench.crowded(os.getloadavg()[0], cpu), "Busy host")
    attempt = phase_manifest.reserve(folder)
    with bench.bytecode():
        for cid, data in inputs.items():
            for i, order in enumerate(schedule):
                rows = measure(cid, data, i, order, cpu)
                phase_manifest.record(attempt, f"{cid}/{i:02}", rows, bench.snapshots(data))
                print(cid, i, max(max(r["load"]) for r in rows), flush=True, file=sys.stderr)
    return verify(folder)


def verify(folder):
    manifest, _ = phase_manifest.load(folder)
    require(
        manifest["phase"] == VERSION
        and manifest["entries"] == [MODULE]
        and manifest["interpreter"]["hash_seed"] == "11"
        and manifest["scoring"] == policy()
        and manifest["resources"]
        == dict(increase_percent=bench.LIMITS, extra_peak_bytes=bench.EXTRA_PEAK),
        "Protocol mismatch",
    )
    receipt = phase_manifest.verify(folder)
    records = []
    for name, rows in receipt.pop("cases").items():
        require(
            all(
                name == f"{r['case']}/{r['row']:02}"
                and r["processors"] == manifest["settings"]["processors"]
                for r in rows
            ),
            "Detached sample",
        )
        records.extend(rows)
    return receipt | assess(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["worker", "run", "verify"])
    parser.add_argument("folder", nargs="?", type=Path)
    args = parser.parse_args()
    if args.action == "worker":
        worker()
    else:
        require(args.folder is not None, "Specify a fresh folder or an archived phase")
        print(
            json.dumps(
                (run if args.action == "run" else verify)(args.folder), indent=2, sort_keys=True
            )
        )

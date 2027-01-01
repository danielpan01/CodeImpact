"""Mirrored cold/warm operation diagnostics. No release verdict can be emitted here."""

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from contextlib import ExitStack, contextmanager
from functools import cache
from pathlib import Path
from time import perf_counter_ns, process_time_ns
from unittest.mock import patch

from codeimpact.real_evaluate import require
from scripts import benchmark_operation as bench
from scripts import operation_arms, operation_engine, operation_harness, relay_runtime
from scripts.operation_record import digest
from scripts.scope_study import serialize

# Each digest authenticates the entire label-free input including the inherited order.
# Reconstruct with --check-inputs via the frozen source and report checks in studied().
PINS = {
    "aioretry_policy": "a4e5c2f279b8cc55c6fff6104c3efa847f018bb5b87c3e0d9c98612172799ca1",
    "riprova_timeout": "b50e12be547a4ca2473ef99a183e8c6b3b657db47af0eaf6cbbcf58e25a4202d",
    "traitlets": "d4e2c16bd160a9d7e02293b9e1704e212f6ff75b10bc7e2fef538d2194338e07",
    "init_guard": "2749339a3146909572aaa1e7d984262371faff3915d8a8173092964209e9d778",
    "scrapedo_hooks": "92102ca0f64e6796790cd4c959597a76a45906a89885f0ae726a0b05ece609e8",
}
ROOT = bench.ROOT
FOLDER = ROOT / "reports/relay"
PHASES = ("study", "verification", "settlement", "serialization")
ARMS = ("ordinary", "relay")
MODES = ("cold", "warm")


def inputs(rebuild=False):
    held = {}
    for cid, sha in PINS.items():
        path = FOLDER / (cid + ".json")
        if path.is_file() and not rebuild:
            source = json.loads(path.read_bytes())
            require(digest(source) == sha, f"Cached input drift on {cid}")
            held[cid] = source
    if missing := tuple(k for k in PINS if k not in held):
        for cid, data, _ in bench.studied(missing):
            b, h = [data["request"][s]["files"] for s in ("base", "head")]
            held[cid] = [b, h, data["given"]]
            require(digest(held[cid]) == PINS[cid], f"Input drift on {cid}")
    require(held.keys() == PINS.keys(), "Missing workload")
    return held


@cache
def program():
    root = ROOT / "scripts"
    patterns = (
        "benchmark_relay.py",
        "benchmark_operation.py",
        "operation_*.py",
        "relay_runtime.py",
        "reach_check*.py",
        "avoid_check*.py",
        "runner_settings.py",
    )
    return digest(
        {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for pattern in patterns
            for p in root.glob(pattern)
        }
    )


def trial(data, arm):
    """One measured operation request including real audit, settlement and canonical output."""
    base, head, given = data
    checks = operation_arms.checkers()
    stats = {}
    require(arm in ARMS, "Unknown operation mode")
    wall, cpu = {}, {}
    start = perf_counter_ns()
    busy = process_time_ns()

    def finish(key):
        nonlocal start, busy
        now, spent = perf_counter_ns(), process_time_ns()
        wall[key] = now - start
        cpu[key] = spent - busy
        start, busy = now, spent

    if arm == "relay":
        proposals = relay_runtime.study(base, head, given, checks=bench.UNCHECKED, stats=stats)
    else:
        proposals = operation_arms.study(base, head, given, checks=bench.UNCHECKED)
    finish("study")
    peak = bench.peak()
    audited, verdicts = bench.audit((base, head), proposals, checks)
    finish("verification")
    settled = operation_arms.settle(given, audited)
    finish("settlement")
    raw = serialize(dict(proposed=proposals, audited=audited, settled=settled))
    finish("serialization")
    return dict(
        cpu=cpu,
        wall=wall,
        peak=peak,
        verified_peak=bench.peak(),
        bytes=len(raw),
        signature=hashlib.sha256(raw).hexdigest(),
        verdicts=verdicts,
        counters=stats,
    )


@contextmanager
def stages():
    """Diagnostic hooks only. Non-generator sites allow the inherited exclusive CPU clock."""
    clock = bench.Clock()
    hooks = (
        (operation_engine.Run, "load_module", "import resolution"),
        (operation_engine.Run, "module", "module initialization"),
        (operation_engine.Run, "bind", "argument binding"),
        (operation_engine.Run, "find", "receiver lookup"),
        (operation_harness.Delivery, "fixture", "fixture resolution"),
        (operation_harness.Delivery, "definition", "symbol discovery"),
    )
    with ExitStack() as stack:
        counts = stack.enter_context(bench.staged(clock))
        for cls, key, phase in hooks:
            stack.enter_context(patch.object(cls, key, clock.wrap(phase, getattr(cls, key))))
        yield clock, counts


def profile(data, arm):
    ordinary = trial(data, arm)
    base, head, given = data
    with stages() as (clock, counts), clock.stage("decision"):
        impl = relay_runtime if arm == "relay" else operation_arms
        raw = impl.study(base, head, given, checks=bench.UNCHECKED)
    audited, _ = bench.audit((base, head), raw, operation_arms.checkers())
    result = operation_arms.settle(given, audited)
    stamp = hashlib.sha256(
        serialize(dict(proposed=raw, audited=audited, settled=result))
    ).hexdigest()
    require(ordinary["signature"] == stamp, "Profiler altered a decision")
    return dict(
        arm=arm,
        signature=stamp,
        repeats=counts,
        calls=clock.calls,
        cpu_ns=clock.spent,
        external_cpu_ns={k: v for k, v in ordinary["cpu"].items() if k != "study"},
    )


def schedule():
    for i, cid in enumerate(PINS):
        for arm in ARMS if i % 2 == 0 else ARMS[::-1]:
            yield cid, arm


def observe(cid, arm, data, profiling=False):
    require(digest(data) == PINS[cid], f"Bad worker input for {cid}")
    before = os.getloadavg()[0]
    raw = subprocess.check_output(
        [
            sys.executable,
            "-m",
            "scripts.benchmark_relay",
            "--worker",
            arm,
            *(["--profile"] if profiling else []),
        ],
        cwd=ROOT,
        input=serialize(data),
        timeout=1200,
    )
    return json.loads(raw) | dict(
        case=cid,
        arm=arm,
        inputs=PINS[cid],
        load=[before, os.getloadavg()[0]],
        processors=os.cpu_count() or 1,
    )


def changes(old, new):
    def percent(a, b):
        return round(100 * (b / a - 1), 3)

    return dict(
        study_cpu_percent=percent(old["cpu"]["study"], new["cpu"]["study"]),
        cpu_percent=percent(sum(old["cpu"].values()), sum(new["cpu"].values())),
        wall_percent=percent(sum(old["wall"].values()), sum(new["wall"].values())),
        peak_mib=round((new["verified_peak"] - old["verified_peak"]) / 2**20, 3),
    )


def analyze(rows):
    require([(r["case"], r["arm"]) for r in rows] == list(schedule()), "Missing or reordered data")
    require(len({r["pid"] for r in rows}) == len(rows), "Process reused")
    cases = {}
    for row in rows:
        cid, arm = row["case"], row["arm"]
        require(
            row.keys() == {"pid", "inputs", "program", "case", "arm", "load", "processors", *MODES}
            and row["inputs"] == PINS[cid]
            and row["program"] == program(),
            "Drift in provenance",
        )
        require(
            bench.valid(row["pid"])
            and bench.valid(row["processors"])
            and len(row["load"]) == 2
            and all(type(n) in (float, int) and n >= 0 and math.isfinite(n) for n in row["load"]),
            "Missing host state",
        )
        case = cases.setdefault(cid, dict(samples={}, crowded=False))
        case["crowded"] |= bench.crowded(max(row["load"]), row["processors"])
        for mode in MODES:
            item = row[mode]
            require(
                item.keys()
                == {
                    "peak",
                    "verified_peak",
                    "bytes",
                    "cpu",
                    "wall",
                    "signature",
                    "verdicts",
                    "counters",
                }
                and all(bench.valid(item[k]) for k in ("peak", "verified_peak", "bytes"))
                and item["verified_peak"] >= item["peak"],
                "Invalid peak or size",
            )
            for clock in ("cpu", "wall"):
                stamps = item[clock]
                require(
                    stamps.keys() == set(PHASES) and all(bench.valid(n) for n in stamps.values()),
                    "Invalid measured interval",
                )
            require(
                re.fullmatch("[0-9a-f]{64}", item["signature"])
                and all(bench.valid(n) for n in item["verdicts"].values())
                and item["counters"].keys() <= {"collected", "hits", "steps_saved", "scans_saved"}
                and all(type(n) is int and n >= 0 for n in item["counters"].values())
                and (arm == "relay" or not item["counters"]),
                "Invalid operation record",
            )
            for key in ("signature", "verdicts", "bytes"):
                require(case.setdefault(key, item[key]) == item[key], f"{cid}: decision drift")
        require(row["cold"]["counters"] == row["warm"]["counters"], "Unstable reuse")
        case["samples"][arm] = {m: row[m] for m in MODES}
    for case in cases.values():
        case["delta"] = {m: changes(*(case["samples"][a][m] for a in ARMS)) for m in MODES}
    return dict(diagnostic=True, passed=False, workloads=cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnostic", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--check-inputs", action="store_true")
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--workload", choices=PINS)
    parser.add_argument("--worker", choices=ARMS)
    parser.add_argument("--output", type=Path, default=FOLDER / "timing.jsonl")
    args = parser.parse_args()
    require(
        sys.version_info[:2] == (3, 12) and os.getenv("PYTHONHASHSEED") == "11", "Use 3.12 seed 11"
    )
    if args.worker:
        data = json.load(sys.stdin)
        require(digest(data) in PINS.values(), "Detached input")
        result = (
            profile(data, args.worker)
            if args.profile
            else {m: trial(data, args.worker) for m in MODES}
        )
        print(json.dumps(result | dict(pid=os.getpid(), program=program()), allow_nan=False))
        return
    if args.check_inputs:
        print({k: digest(v) for k, v in inputs(True).items()})
        return
    require(args.diagnostic, "Only diagnostic timing is supported. Supply --diagnostic")
    if args.profile:
        require(not args.verify and args.workload, "Select one workload for phase attribution")
        source = inputs()[args.workload]
        for arm in ARMS:
            print(json.dumps(observe(args.workload, arm, source, True), sort_keys=True), flush=True)
        return
    require(not args.workload, "Diagnostic requires all five workloads")
    if not args.verify:
        cases = inputs()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as ledger:
            for cid, arm in schedule():
                row = observe(cid, arm, cases[cid])
                ledger.write(serialize(row))
                ledger.flush()
                print(cid, arm, row["cold"]["signature"], file=sys.stderr, flush=True)
    report = analyze([json.loads(line) for line in args.output.read_bytes().splitlines()])
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

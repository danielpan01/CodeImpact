"""Measure the request-local operation search on the three unchanged release workloads.

This isolates the implementation optimization. It cannot certify the live stack.
Use --diagnostic for the short mirrored schedule on a loaded development host.
"""

import argparse
import json
import math
import os
import statistics
import subprocess
import sys
from pathlib import Path

from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_operation as bench
from scripts.scope_study import serialize

ARMS = (*bench.REFERENCES, "combined", "optimized")


def gate(old, new, limit):
    return dict(
        time=bench.time_pass(new["ns"], old["ns"], limit),
        memory=new["peak"] <= old["peak"] + bench.EXTRA_PEAK,
        percent=round((new["ns"] / old["ns"] - 1) * 100, 3),
        extra_mib=round((new["peak"] - old["peak"]) / 2**20, 3),
    )


def stats(rows):
    require(
        all(bench.valid(row[n]) for row in rows for n in ("ns", "peak")), "Non-positive observation"
    )
    require(len(rows) >= 3 and len({r["pid"] for r in rows}) == len(rows), "Missing cold samples")
    require(len({r["hash"] for r in rows}) == 1, "Different decisions")
    samples = rows[1:]
    times = sorted(r["ns"] for r in samples)
    return dict(
        ns=statistics.median(times),
        p95=times[math.ceil(0.95 * len(times)) - 1],
        variance=statistics.pvariance(times),
        peak=max(r["peak"] for r in samples),
        n=len(samples),
        **{
            key: statistics.median(r[key] for r in samples)
            for key in ("cpu_ns", "verification_ns", "end_to_end_ns")
            if key in samples[0]
        },
    )


def optimized():
    from scripts import compass_runtime

    # This fresh worker exits after one trial. The parent never changes any binding.
    def propose(files, given, arm):
        require(arm == "combined", "Unexpected branch")
        return compass_runtime.study(*files, given, checks=bench.UNCHECKED)

    saved = bench.propose
    try:
        data = json.load(sys.stdin)
        bench.propose = propose
        value = bench.trial("combined", data)
        print(json.dumps(value, allow_nan=False))
    finally:
        bench.propose = saved


def observe(arm, data):
    # Rehearsal recounters run outside the clock and do not belong to this comparison.
    data = data | dict(warmup=False)
    if arm == "optimized":
        raw = subprocess.check_output(
            [sys.executable, "-m", "scripts.benchmark_compass", "--worker"],
            cwd=bench.ROOT,
            input=serialize(data),
            timeout=1200,
        )
        result = json.loads(raw)
    else:
        result = bench.worker(arm, data)
    fields = bench.fields("combined" if arm == "optimized" else arm)
    measurement = {k: result.pop(k) for k in fields}
    return measurement | dict(hash=canonical_hash(result)), result


def plan(diagnostic):
    n = 1 if diagnostic else bench.ROTATIONS
    rows = [ARMS[i % len(ARMS) :] + ARMS[: i % len(ARMS)] for i in range(n)]
    return [ARMS, *rows, *(r[::-1] for r in rows)]


def analyze(records, diagnostic):
    require({r["case"] for r in records} == set(bench.LIMITS), "Different workloads")
    workload = {}
    wanted = bench.expected()
    for cid, limit in bench.LIMITS.items():
        rows = [r for r in records if r["case"] == cid]
        schedule = plan(diagnostic)
        require(
            [(r["row"], r["arm"]) for r in rows]
            == [(i, a) for i, order in enumerate(schedule) for a in order],
            "Incomplete schedule",
        )
        require(len({r["pid"] for r in rows}) == len(rows), "Reused process")
        require(all(r["input"] == wanted[cid]["input_sha256"] for r in rows), "Input drift")
        first = {r["arm"]: r["result"] for r in rows if r["row"] == 0}
        for r in rows:
            a = r["arm"]
            fields = bench.fields("combined" if a == "optimized" else a)
            require(
                r.keys()
                == {"case", "row", "arm", "input", "hash", "result", "load", "processors", *fields},
                "Malformed row",
            )
            require(
                type(r["row"]) is int and all(bench.valid(r[k]) for k in fields),
                "Invalid duration or sample",
            )
            require(
                bench.valid(r["processors"])
                and len(r["load"]) == 2
                and all(type(x) in (int, float) and math.isfinite(x) and x >= 0 for x in r["load"]),
                "Invalid host state",
            )
            require(
                r["hash"] == canonical_hash(first[a]) and (not r["row"] or r["result"] is None),
                "Detached signature",
            )
            if a != "shipped":
                require(
                    r["verified_peak"] >= r["peak"]
                    and r["end_to_end_ns"] >= r["ns"] + r["verification_ns"] + r["signature_ns"],
                    "Clock mismatch",
                )
        for arm in ("inherited", "combined", "optimized"):
            result = first[arm]
            require(
                result["meridian"] == wanted[cid]["meridian"]["meridian"]
                and result["inherited"] == first["inherited"]["proposed"]
                and result["inherited"] == (wanted[cid]["queue"] or result["inherited"]),
                "Inherited order drift",
            )
        verified = all(
            first[a]["verdicts"].keys() <= {"accepted"} for a in ("combined", "optimized")
        )
        summary = {a: stats([r for r in rows if r["arm"] == a]) for a in ARMS}
        identity = {r["arm"]: r["hash"] for r in rows}
        require(
            identity["combined"] == identity["optimized"], "Different proposed or verified proof"
        )
        for a in ("shipped", "meridian"):
            require(identity[a] == canonical_hash(wanted[cid][a]), "Changed reference " + a)
        checks = {a: gate(summary[a], summary["optimized"], limit) for a in ARMS[:-1]}
        crowded = any(bench.crowded(max(r["load"]), r["processors"]) for r in rows)
        workload[cid] = dict(
            limit=limit,
            summary=summary,
            checks=checks,
            crowded=crowded,
            verified=verified,
            passed=verified
            and not crowded
            and not diagnostic
            and all(c["time"] and c["memory"] for c in checks.values()),
        )
    return dict(diagnostic=diagnostic, workloads=workload)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--worker", action="store_true")
    ap.add_argument("--diagnostic", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument(
        "--output", type=Path, default=bench.ROOT / "reports" / "compass" / "trial.jsonl"
    )
    args = ap.parse_args()
    if args.worker:
        optimized()
        return
    if not args.verify:
        require(os.environ.get("PYTHONHASHSEED") == "11", "Use hash seed 11")
        cpu = os.cpu_count() or 1
        require(args.diagnostic or not bench.crowded(os.getloadavg()[0], cpu), "Crowded host")
        wanted = bench.expected()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as log:
            for cid, data in bench.workloads():
                identity = canonical_hash(data["request"])
                require(identity == wanted[cid]["input_sha256"], "Workload drift")
                baseline = {}
                for i, order in enumerate(plan(args.diagnostic)):
                    for arm in order:
                        before = os.getloadavg()[0]
                        measured, output = observe(arm, data)
                        row = measured | dict(
                            arm=arm,
                            case=cid,
                            row=i,
                            input=identity,
                            processors=cpu,
                            result=output if i == 0 else None,
                            load=[before, os.getloadavg()[0]],
                        )
                        log.write(serialize(row))
                        log.flush()
                        print(cid, i, arm, measured["ns"], flush=True)
                        require(baseline.setdefault(arm, output) == output, "Changed signature")
                    require(baseline["combined"] == baseline["optimized"], "Optimized divergence")
    report = analyze(
        [json.loads(r) for r in args.output.read_bytes().splitlines()], args.diagnostic
    )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

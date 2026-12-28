"""One cold worker per observation. All 17 historical workers retain their original imports."""

import json
import os
import platform
import subprocess
import sys
from math import isfinite
from pathlib import Path
from time import perf_counter_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_prism as previous
from scripts.benchmark_atlas import LIMITS, MEASURES, ROOT, _load, _stats, inputs, peak
from scripts.scope_study import checked

REFERENCES = (*previous.REFERENCES, "prism")
ARMS = (*REFERENCES, "combined")
COMPONENTS = {"atlas": "atlas", "horizon": "horizon", "prism": "prism", "combined": "meridian"}


def schedule():
    rows = [ARMS[i:] + ARMS[:i] for i in range(len(ARMS))]
    return [ARMS, *rows, *(row[::-1] for row in rows)]


def signature(result):
    from scripts.meridian_contract import OPTIONS

    return canonical_hash(
        {name: {a: result[name][a] for a in OPTIONS} for name in ("orders", "categories")}
        | {
            k: result[k]
            for k in (
                "decisions",
                "safety",
                "vetoes",
                "graphs",
                "identities",
                "limit",
                "unsupported",
            )
        }
    )


def trial(data):
    from scripts import (
        atlas_engine,
        horizon_engine,
        meridian_engine,
        meridian_runtime,
        prism_engine,
        saferunner_engine,
    )
    from scripts.benchmark_atlas import signature as atlas_signature
    from scripts.saferunner_signature import signature as runner_signature

    pair = AnalysisRequest.model_validate(data["request"])

    def run(engine, cold):
        engine.analyze(pair, **data["opts"])
        parent, tests = inputs(engine)
        atlas = atlas_engine.infer(pair, parent, tests, cold=cold)
        horizon = horizon_engine.infer(pair, parent, tests, atlas, cold=cold)
        current = prism_engine.infer(pair, parent, tests, atlas, cold=cold, previous=horizon)
        successor = meridian_engine.infer(
            pair, parent, tests, atlas, cold=cold, previous=horizon, prism=current
        )
        return parent, tests, atlas, horizon, current, successor

    def validate(engine, parent, tests, atlas, horizon, current, successor):
        engine.validate()
        atlas_engine.verify(pair, parent, tests, atlas)
        horizon_engine.verify(pair, parent, tests, atlas, horizon)
        prism_engine.verify(pair, parent, tests, atlas, current, previous=horizon, cold=True)

        meridian_engine.verify(
            pair, parent, tests, atlas, successor, previous=horizon, prism=current, cold=True
        )

    engine = meridian_runtime.Experiment(data["metadata"], cold=True)
    start = perf_counter_ns()
    result = run(engine, True)
    stop = perf_counter_ns()
    rss = peak()
    pre = perf_counter_ns()
    validate(engine, *result)
    post = perf_counter_ns()
    parent = dict(
        parent=dict(parent=runner_signature(engine), atlas=atlas_signature(result[2])),
        horizon=previous.previous.signature(result[3]),
    )
    parent = dict(parent=parent, prism=previous.signature(result[4]))
    stamp = signature(result[5])
    end = perf_counter_ns()
    verified = peak()
    if data["warmup"]:
        other = saferunner_engine.Experiment(data["metadata"], cold=False)
        prepared = run(other, False)
        validate(other, *prepared)
        require(
            result[1:] == prepared[1:]
            and runner_signature(other) == parent["parent"]["parent"]["parent"],
            "Prepared drift",
        )
    return dict(
        parent=parent,
        meridian=stamp,
        pid=os.getpid(),
        ns=stop - start,
        peak=rss,
        verification_ns=post - pre,
        signature_ns=end - post,
        end_to_end_ns=end - start,
        verified_peak=verified,
    )


def worker(arm, **data):
    if arm != "combined":
        return previous.worker("combined" if arm == "prism" else arm, **data)
    return json.loads(
        subprocess.check_output(
            [sys.executable, "-m", "scripts.benchmark_meridian", "--trial"],
            input=json.dumps(data, allow_nan=False),
            text=True,
            cwd=ROOT,
            timeout=300,
        )
    )


def historical():
    from scripts.verify_prism import TRIAL

    record = json.loads(checked(ROOT / "datasets/prism-v1", "resources.json", TRIAL))
    previous.verify(record)
    return record["cases"]


def compare(case, old, expected=None):
    require(case["input_sha256"] == old["input_sha256"], "Workload changed")
    stamps = old["hashes"].copy()
    stamps["prism"] = stamps.pop("combined")
    candidate = case["hashes"]["combined"]
    stamp = candidate["meridian"]
    require(
        isinstance(stamp, str)
        and len(stamp) == 64
        and all(c in "0123456789abcdef" for c in stamp)
        and case["hashes"] == stamps | dict(combined=dict(parent=stamps["prism"], meridian=stamp)),
        "Historical signatures",
    )
    if expected is not None:
        require(expected["inputs_sha256"] == case["input_sha256"], "Mismatched study workload")
        require(stamp == signature(expected), "Measured decision differs from study")


def fields(name):
    return ("ns", "peak", "pid", *(MEASURES if name in COMPONENTS else ()))


def collect(cid, pair, opts, meta, prior):
    data = dict(request=pair.model_dump(mode="json"), opts=opts, metadata=meta)
    case = dict(
        input_sha256=canonical_hash(data["request"]),
        hashes={},
        samples={a: [] for a in ARMS},
        warmup={},
        host_load=[_load()],
    )
    for i, row in enumerate(schedule()):
        for pos, arm in enumerate(row):
            result = worker(arm, **data, warmup=i == 0)
            sample = {k: result.pop(k) for k in fields(arm)}
            sample.update(rotation=i, position=pos)
            # Emit the raw timing immediately, including the validating run. An
            # interruption leaves a useful partial record alongside the reservation.
            print(
                json.dumps([cid, arm, sample], separators=(",", ":")), file=sys.stderr, flush=True
            )
            require(case["hashes"].setdefault(arm, result) == result, "Trial signature drift")
            if i:
                case["samples"][arm].append(sample)
            else:
                case["warmup"][arm] = sample
        case["host_load"].append(_load())
        compare(case, prior)
        print(cid, i, "of", 2 * len(ARMS), file=sys.stderr, flush=True)
    return case


def valid(n):
    return type(n) is int and n > 0


def time_pass(candidate, reference, limit):
    return 100 * candidate <= (100 + limit) * reference


def validate(case):
    rows = schedule()
    require(
        all(set(case[k]) == set(ARMS) for k in ("samples", "warmup", "hashes")), "Missing worker"
    )
    require(
        len(case["host_load"]) == len(rows) + 1
        and all(
            valid(x["time_ns"])
            and len(x["load"]) == 3
            and all(type(v) in (int, float) and isfinite(v) and v >= 0 for v in x["load"])
            for x in case["host_load"]
        ),
        "Host context",
    )
    seen = set()
    for arm, samples in case["samples"].items():
        for i, (s, row) in enumerate(zip([case["warmup"][arm], *samples], rows, strict=True)):
            require(
                s.keys() == {"rotation", "position", *fields(arm)}
                and all(valid(s[k]) for k in fields(arm))
                and type(s["rotation"]) is type(s["position"]) is int
                and s["rotation"] == i
                and s["position"] == row.index(arm)
                and s["pid"] not in seen,
                "Invalid sample",
            )
            seen.add(s["pid"])
            if arm in COMPONENTS:
                require(
                    s["verified_peak"] >= s["peak"]
                    and s["end_to_end_ns"] >= s["ns"] + s["verification_ns"] + s["signature_ns"],
                    "Inconsistent interval",
                )


def assess(cases):
    require(cases.keys() == LIMITS.keys(), "Different workload set")
    results = {}
    for cid, limit in LIMITS.items():
        case = cases[cid]
        validate(case)
        samples = case["samples"]
        peaks = {a: max(s["peak"] for s in records) for a, records in samples.items()}
        latency = {a: sorted(r["ns"] for r in series) for a, series in samples.items()}
        mid = len(ARMS)
        twice = {a: v[mid - 1] + v[mid] for a, v in latency.items()}
        checks = {
            a: dict(
                time=time_pass(twice["combined"], twice[a], limit),
                memory=peaks["combined"] <= peaks[a] + 12 * 2**20,
            )
            for a in REFERENCES
        }
        results[cid] = dict(
            limit=limit,
            checks=checks,
            passed=all(all(v.values()) for v in checks.values()),
            latency_ns={a: _stats(v) for a, v in latency.items()},
            overhead_percent={a: 100 * (twice["combined"] / twice[a] - 1) for a in REFERENCES},
            peak_bytes=peaks,
            delta_bytes={a: peaks["combined"] - peaks[a] for a in REFERENCES},
            components={
                n: {k: _stats(s[k] for s in samples[a]) for k in MEASURES}
                for a, n in COMPONENTS.items()
            },
        )
    return results


def verify(receipt, study=None):
    require(
        receipt["arms"] == list(ARMS)
        and receipt["python"].startswith("3.12.")
        and receipt["implementation"] == "CPython"
        and type(receipt["seed"]) is int
        and receipt["seed"] == 11
        and valid(receipt["wall_ns"])
        and valid(receipt["cpu_count"]),
        "Trial settings",
    )
    results = assess(receipt["cases"])
    expected = historical()
    for cid, c in receipt["cases"].items():
        compare(c, expected[cid], study[cid] if study is not None and cid != "traitlets" else None)
    require(canonical_hash(results) == canonical_hash(receipt["results"]), "Trial summary changed")
    return results


def run(path):
    with path.open("x") as stream:
        prior = historical()
        start = perf_counter_ns()
        cases = {
            cid: collect(cid, pair, opts, meta, prior[cid])
            for cid, pair, opts, meta in previous.previous.benchmark_scope.workloads()
        }
        trial = dict(
            seed=11,
            python=platform.python_version(),
            system=platform.platform(),
            implementation=platform.python_implementation(),
            cpu_count=os.cpu_count(),
            arms=list(ARMS),
            cases=cases,
            results=assess(cases),
            wall_ns=perf_counter_ns() - start,
        )
        json.dump(trial, stream, sort_keys=True, separators=(",", ":"), allow_nan=False)
        stream.write("\n")
    verify(trial)


def replay(path):
    with path.open("rb") as stream:
        raw = stream.read(1000001)
    require(len(raw) <= 1000000, "Trial size")
    record = json.loads(raw)
    verify(record)
    seen = set()
    for cid, pair, opts, meta in previous.previous.benchmark_scope.workloads():
        request = pair.model_dump(mode="json")
        output = worker("combined", request=request, opts=opts, metadata=meta, warmup=True)
        row = record["cases"][cid]
        require(
            canonical_hash(request) == row["input_sha256"]
            and row["hashes"]["combined"] == {k: output[k] for k in ("parent", "meridian")},
            "Cold replay",
        )
        seen.add(cid)
    require(seen == LIMITS.keys(), "Trial coverage")
    print("Verified", len(ARMS), "engines,", len(seen), "workloads")


if __name__ == "__main__":
    previous.previous._environment()
    if sys.argv[1:] == ["--trial"]:
        print(json.dumps(trial(json.load(sys.stdin)), allow_nan=False))
    elif len(sys.argv) == 3 and sys.argv[1] == "--verify":
        replay(Path(sys.argv[2]))
    elif len(sys.argv) == 2:
        run(Path(sys.argv[1]))
    else:
        raise SystemExit("Supply a new path, or --verify PATH")

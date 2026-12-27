"""Cold Horizon trial against all fifteen predecessors, with one warm-up and 32 timed
observations per engine and workload. Verification and hashing follow the analysis gate.
"""

import json
import os
import platform
import re
import subprocess
import sys
from hashlib import sha256
from math import isfinite
from pathlib import Path
from time import perf_counter_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_atlas as prior
from scripts import benchmark_scope, saferunner_engine
from scripts.benchmark_atlas import LIMITS, MEASURES, ROOT, _load, _stats, inputs, peak
from scripts.saferunner_signature import signature as safe_signature

REFERENCE = ROOT / "datasets/atlas-v1/resources.json"
DIGEST = "e0d3d956a32a5f28ad879894cfba29586208c203e9e90e8fc116b21e4bfe6d53"
REFERENCES = (*prior.REFERENCES, "atlas")
ARMS = (*REFERENCES, "combined")
COMPONENTS = {"atlas": "atlas", "combined": "horizon"}
DETAILS = ("decisions", "audits", "coverage", "assistance", "diagnostics", "identities")


def schedule():
    rotations = [ARMS[i:] + ARMS[:i] for i in range(len(ARMS))]
    return [ARMS, *rotations, *(row[::-1] for row in rotations)]


def signature(projection):
    """Project a study row back to its inference-only output before hashing."""
    from scripts.horizon_engine import OPTIONS

    return canonical_hash(
        {key: {a: projection[key][a] for a in OPTIONS} for key in ("orders", "categories")}
        | {key: projection[key] for key in DETAILS}
    )


def trial(data):
    arm = data["arm"]
    require(arm in ARMS, "Unknown benchmark engine")
    if arm != "combined":
        return prior.trial(data | dict(arm="combined") if arm == "atlas" else data)

    # Historical workers do not import the successor or pay its startup RSS.
    from scripts import atlas_engine, horizon_engine

    pair = AnalysisRequest.model_validate(data["request"])

    def analyze(engine, cold):
        engine.analyze(pair, **data["opts"])
        old, tests = inputs(engine)
        atlas = atlas_engine.infer(pair, old, tests, cold=cold)
        result = horizon_engine.infer(pair, old, tests, atlas, cold=cold)
        return old, tests, atlas, result

    def validate(engine, old, tests, atlas, result):
        engine.validate()
        atlas_engine.verify(pair, old, tests, atlas)
        horizon_engine.verify(pair, old, tests, atlas, result)
        require(
            result.keys() == {"orders", "categories", *DETAILS}
            and all(
                result[k].keys() == set(horizon_engine.OPTIONS) for k in ("orders", "categories")
            ),
            "Incomplete signature schema",
        )

    engine = saferunner_engine.Experiment(data["metadata"], cold=True)
    start = perf_counter_ns()
    cold = analyze(engine, True)
    stop = perf_counter_ns()
    rss = peak()
    check_start = perf_counter_ns()
    validate(engine, *cold)
    checked = perf_counter_ns()
    _, _, atlas, result = cold
    parent = dict(parent=safe_signature(engine), atlas=prior.signature(atlas))
    stamp = signature(result)
    end = perf_counter_ns()
    verified_peak = peak()

    if data["warmup"]:
        # Validate prepared mode separately. It never contributes to a timed sample.
        prepared = saferunner_engine.Experiment(data["metadata"], cold=False)
        warm = analyze(prepared, False)
        validate(prepared, *warm)
        require(
            warm[1:] == cold[1:] and safe_signature(prepared) == parent["parent"],
            "Cold/prepared disagreement",
        )
    return dict(
        parent=parent,
        horizon=stamp,
        ns=stop - start,
        peak=rss,
        pid=os.getpid(),
        verification_ns=checked - check_start,
        signature_ns=end - checked,
        end_to_end_ns=end - start,
        verified_peak=verified_peak,
    )


def _historical():
    with REFERENCE.open("rb") as stream:
        raw = stream.read(200_001)
    require(sha256(raw).hexdigest() == DIGEST, "Atlas resource receipt drift")
    receipt = json.loads(raw)
    prior.verify(receipt)
    return receipt["cases"]


def _compare(cid, case, previous, study=None):
    require(case["input_sha256"] == previous["input_sha256"], "Workload drift")
    refs = previous["hashes"].copy()
    refs["atlas"] = refs.pop("combined")
    hashes = case["hashes"]
    current = hashes.get("combined", {})
    require(
        hashes == refs | {"combined": current}
        and isinstance(current, dict)
        and set(current) == {"parent", "horizon"}
        and current["parent"] == refs["atlas"]
        and isinstance(current["horizon"], str)
        and re.fullmatch(r"[0-9a-f]{64}", current["horizon"]),
        "Historical output or signature drift",
    )
    # Traitlets is a resource-only input. Check both workloads shared with development.
    if study is not None and cid != "traitlets":
        require(
            cid in study
            and study[cid].get("inputs_sha256") == case["input_sha256"]
            and current["horizon"] == signature(study[cid]),
            "Trial and development disagree",
        )


def _worker(data):
    return json.loads(
        subprocess.check_output(
            [sys.executable, "-m", "scripts.benchmark_horizon", "--trial"],
            input=json.dumps(data, allow_nan=False),
            text=True,
            cwd=ROOT,
            timeout=300,
        )
    )


def _fields(arm):
    return ("ns", "peak", "pid") + (MEASURES if arm in COMPONENTS else ())


def collect(cid, pair, opts, metadata):
    request = pair.model_dump(mode="json")
    previous = _historical()[cid]
    record = dict(
        input_sha256=canonical_hash(request),
        hashes={},
        warmup={},
        samples={name: [] for name in ARMS},
        host_load=[_load()],
    )
    require(record["input_sha256"] == previous["input_sha256"], "Workload drift")
    rows = schedule()
    for i, rotation in enumerate(rows):
        for j, name in enumerate(rotation):
            data = dict(request=request, opts=opts, metadata=metadata, arm=name, warmup=i == 0)
            result = _worker(data)
            sample = {key: result.pop(key) for key in _fields(name)}
            sample.update(rotation=i, position=j)
            require(record["hashes"].setdefault(name, result) == result, "Unstable output")
            if i:
                record["samples"][name].append(sample)
            else:
                record["warmup"][name] = sample
        record["host_load"].append(_load())
        if not i:
            _compare(cid, record, previous)
        print(cid, "rotation", i, "of", len(rows) - 1, file=sys.stderr, flush=True)
    return record


def _positive(n):
    return type(n) is int and n > 0


def _validate(case):
    rows = schedule()
    require(
        all(set(case[k]) == set(ARMS) for k in ("warmup", "hashes", "samples")), "Missing engine"
    )
    host = case["host_load"]
    require(
        len(host) == len(rows) + 1
        and all(
            _positive(h["time_ns"])
            and len(h["load"]) == 3
            and all(type(x) in (int, float) and isfinite(x) and x >= 0 for x in h["load"])
            for h in host
        ),
        "Missing host context",
    )
    seen = set()
    for arm, series in case["samples"].items():
        fields = _fields(arm)
        samples = [case["warmup"][arm], *series]
        require(len(samples) == len(rows), "Incomplete measurement")
        for i, (s, rotation) in enumerate(zip(samples, rows, strict=True)):
            require(
                s.keys() == {"rotation", "position", *fields}
                and all(_positive(s[k]) for k in fields)
                and type(s["rotation"]) is int
                and s["rotation"] == i
                and type(s["position"]) is int
                and s["position"] == rotation.index(arm)
                and s["pid"] not in seen,
                "Invalid process, value or order",
            )
            seen.add(s["pid"])
            if arm in COMPONENTS:
                require(
                    s["end_to_end_ns"] >= s["ns"] + s["verification_ns"] + s["signature_ns"]
                    and s["verified_peak"] >= s["peak"],
                    "Invalid component measurement",
                )


def assess(cases):
    require(cases.keys() == LIMITS.keys(), "Unexpected workloads")
    results = {}
    for cid, limit in LIMITS.items():
        _validate(cases[cid])
        raw = cases[cid]["samples"]
        times = {a: sorted(s["ns"] for s in series) for a, series in raw.items()}
        stats = {a: _stats(series) for a, series in times.items()}
        med = {a: s["median"] for a, s in stats.items()}
        rss = {a: max(s["peak"] for s in series) for a, series in raw.items()}
        # Exactly two complete rotations per engine. All gates use integer arithmetic.
        mid = len(ARMS)
        twice = {a: t[mid - 1] + t[mid] for a, t in times.items()}
        checks = {
            a: dict(
                time=100 * twice["combined"] <= (100 + limit) * twice[a],
                memory=rss["combined"] <= rss[a] + 12 * 2**20,
            )
            for a in REFERENCES
        }
        results[cid] = dict(
            limit_percent=limit,
            median_ns=med,
            p90_ns={a: s["p90"] for a, s in stats.items()},
            p95_ns={a: s["p95"] for a, s in stats.items()},
            maximum_ns={a: s["maximum"] for a, s in stats.items()},
            variance_ns2={a: s["variance"] for a, s in stats.items()},
            peak_bytes=rss,
            overhead_percent={a: 100 * (twice["combined"] / twice[a] - 1) for a in REFERENCES},
            delta_ns={a: med["combined"] - med[a] for a in REFERENCES},
            delta_bytes={a: rss["combined"] - rss[a] for a in REFERENCES},
            rss_percent={a: 100 * (rss["combined"] / rss[a] - 1) for a in REFERENCES},
            checks=checks,
            passed=all(all(v.values()) for v in checks.values()),
            **{
                name: {k: _stats(s[k] for s in raw[arm]) for k in MEASURES}
                for arm, name in COMPONENTS.items()
            },
        )
    return results


def verify(receipt, cases=None):
    require(
        type(receipt["seed"]) is int
        and receipt["seed"] == 11
        and receipt["implementation"] == "CPython"
        and receipt["python"].startswith("3.12.")
        and receipt["arms"] == list(ARMS)
        and _positive(receipt["wall_ns"])
        and _positive(receipt["cpu_count"]),
        "Invalid host or run settings",
    )
    raw = receipt["cases"]
    results = assess(raw)
    previous = _historical()
    for cid, case in raw.items():
        _compare(cid, case, previous[cid], cases)
    require(canonical_hash(results) == canonical_hash(receipt["results"]), "Resource summary drift")
    return results


def _environment():
    prior._environment()
    require(platform.python_implementation() == "CPython", "Use CPython")


def measure():
    _environment()
    start = perf_counter_ns()
    cases = {
        cid: collect(cid, pair, opts, meta) for cid, pair, opts, meta in benchmark_scope.workloads()
    }
    receipt = dict(
        cases=cases,
        seed=11,
        system=platform.platform(),
        implementation=platform.python_implementation(),
        python=platform.python_version(),
        cpu_count=os.cpu_count(),
        arms=list(ARMS),
        results=assess(cases),
        wall_ns=perf_counter_ns() - start,
    )
    verify(receipt)
    return receipt


def record(path):
    _environment()
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(measure(), stream, sort_keys=True, separators=(",", ":"), allow_nan=False)
        stream.write("\n")


def replay(path):
    _environment()
    with Path(path).open("rb") as stream:
        data = stream.read(1_000_001)
    require(len(data) <= 1_000_000, "Oversized resource receipt")
    receipt = json.loads(data)
    verify(receipt)
    seen = set()
    for cid, pair, opts, metadata in benchmark_scope.workloads():
        request = pair.model_dump(mode="json")
        case = receipt["cases"][cid]
        require(canonical_hash(request) == case["input_sha256"], "Changed benchmark input")
        out = _worker(
            dict(request=request, opts=opts, metadata=metadata, arm="combined", warmup=True)
        )
        require(
            case["hashes"]["combined"] == {k: out[k] for k in ("parent", "horizon")},
            "Horizon trial signature drift",
        )
        seen.add(cid)
    require(seen == LIMITS.keys(), "Incomplete replay")
    print("Verified", len(seen), "workloads and", len(ARMS), "engines")


if __name__ == "__main__":
    if sys.argv[1:] == ["--trial"]:
        _environment()
        print(json.dumps(trial(json.load(sys.stdin)), allow_nan=False))
    elif len(sys.argv) == 3 and sys.argv[1] == "--verify":
        replay(sys.argv[2])
    elif len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
        record(sys.argv[1])
    else:
        raise SystemExit("Pass a new output path or --verify PATH")

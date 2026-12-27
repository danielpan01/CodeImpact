"""Uncached Atlas resource study. One validating warm-up and 30 timed runs per arm.

The historical gate ends immediately after analysis. Atlas also reports independent
verification, signature generation and the complete measured interval separately.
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
from statistics import median, pvariance
from time import perf_counter_ns, time_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_safe_runner as prior
from scripts import benchmark_scope, saferunner_engine
from scripts.benchmark_policy_transfer import LIMITS, budget, peak

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "datasets/safe-runner-v1/resources.json"
DIGEST = "bda63063c89738eda15eb5cfad6d7dc85b668176963faf33099dbfddc9821917"
REFERENCES = (*prior.REFERENCES, "safe_runner")
ARMS = (*REFERENCES, "combined")
MEASURES = ("verification_ns", "signature_ns", "end_to_end_ns", "verified_peak")


def schedule():
    rotations = [ARMS[i:] + ARMS[:i] for i in range(len(ARMS))]
    return [ARMS, *rotations, *(row[::-1] for row in rotations)]


def inputs(engine):
    """Read only the graph facts needed for inference. No case, label or receipt lookups."""
    from scripts import atlas_engine, semantic_engine

    report = engine.report
    removed = set(report.removed)
    tests = tuple(sorted(n.id for n in report.nodes if n.kind == "test" and n.id not in removed))
    changes = tuple(c.model_dump(mode="json") for c in report.changes)
    order = tuple(engine.orders["combined"])
    index = {e.id: e for e in report.edges}
    # The isolation and independent closure checks use presence on each side.
    edges = {key: (e.source, e.kind, e.target, e.before, e.after) for key, e in index.items()}
    witnesses = {}
    categories = {}
    lifecycle = engine.parent
    semantic = lifecycle.parent
    inherited = semantic_engine.Baseline.read(semantic.reference)
    for rec in report.recommendations:
        sid = rec.symbol
        kind = budget.witness_kind(rec, index)
        witnesses[sid] = dict(
            kind=kind,
            path_revision=rec.path_revision,
            evidence_path=rec.evidence_path,
            evidence_edges=rec.evidence_edges,
        )
        category = kind
        if sid in engine.added:
            category = "setup argument" if "assumptions" in engine.ledger[sid] else "expression"
        elif sid not in engine.withdrawn:
            if sid in lifecycle.added:
                category = "conditional" if lifecycle.ledger[sid].get("contract") else "lifecycle"
            elif kind == "resolved" and rec.path_revision == "both":
                if sid in inherited.operations:
                    category = "prior operation"
                elif sid in semantic.added:
                    category = semantic.ledger[sid]["kind"]
        categories[sid] = category
    require(
        set(order) == categories.keys() and set(order) <= set(tests), "Detached benchmark graph"
    )
    return atlas_engine.Parent(
        order, categories, changes, edges, engine.ledger, tuple(sorted(inherited.veto)), witnesses
    ), tests


def signature(projection):
    """Hash all Atlas decisions. Development cases also carry historical comparator orders."""
    from scripts.atlas_engine import ARMS as alternatives

    return canonical_hash(
        {k: {a: projection[k][a] for a in alternatives} for k in ("orders", "categories")}
        | {k: projection[k] for k in ("decisions", "invalid", "identities")}
    )


def trial(data):
    arm = data["arm"]
    require(arm in ARMS, "Unknown benchmark engine")
    if arm != "combined":
        return prior.trial(data | dict(arm="combined") if arm == "safe_runner" else data)

    # Import the successor only in its own worker, before starting the historical timer.
    from scripts import atlas_engine

    pair = AnalysisRequest.model_validate(data["request"])
    engine = saferunner_engine.Experiment(data["metadata"], cold=True)
    start = perf_counter_ns()
    engine.analyze(pair, **data["opts"])
    parent, tests = inputs(engine)
    projection = atlas_engine.infer(pair, parent, tests, cold=True)
    stop = perf_counter_ns()
    rss = peak()
    check_start = perf_counter_ns()
    engine.validate()
    atlas_engine.verify(pair, parent, tests, projection)
    checked = perf_counter_ns()
    stamp = dict(parent=prior.signature(engine), atlas=signature(projection))
    end = perf_counter_ns()
    verified_peak = peak()
    if data["warmup"]:
        # Outside every reported measurement. Also verify the prepared path.
        prepared = saferunner_engine.Experiment(data["metadata"], cold=False)
        prepared.analyze(pair, **data["opts"])
        context, items = inputs(prepared)
        result = atlas_engine.infer(pair, context, items, cold=False)
        prepared.validate()
        atlas_engine.verify(pair, context, items, result)
        require(
            items == tests
            and result == projection
            and prior.signature(prepared) == stamp["parent"],
            "Cold/prepared disagreement",
        )
    return dict(
        **stamp,
        ns=stop - start,
        peak=rss,
        pid=os.getpid(),
        verification_ns=checked - check_start,
        signature_ns=end - checked,
        end_to_end_ns=end - start,
        verified_peak=verified_peak,
    )


def _load():
    # Load averages describe runnable demand, not CPU utilization. Never filter observations.
    return dict(time_ns=time_ns(), load=list(os.getloadavg()))


def _historical():
    with REFERENCE.open("rb") as stream:
        data = stream.read(200001)
    require(sha256(data).hexdigest() == DIGEST, "Historical timing receipt drift")
    return json.loads(data)["cases"]


def _compare(cases, old, replay):
    for cid, case in cases.items():
        baseline = old[cid]
        require(case["input_sha256"] == baseline["input_sha256"], "Workload drift")
        refs = baseline["hashes"].copy()
        refs["safe_runner"] = refs.pop("combined")
        stamps = case["hashes"]
        current = stamps.get("combined", {})
        require(
            stamps == refs | {"combined": current}
            and set(current) == {"parent", "atlas"}
            and current["parent"] == refs["safe_runner"]
            and re.fullmatch(r"[0-9a-f]{64}", current["atlas"]),
            "Reference or signature drift",
        )
        if replay is not None and cid in replay:
            require(current["atlas"] == signature(replay[cid]), "Trial and development disagree")


def collect(cid, pair, opts, metadata):
    request = pair.model_dump(mode="json")
    record = dict(
        hashes={},
        samples={name: [] for name in ARMS},
        warmup={},
        host_load=[_load()],
        input_sha256=canonical_hash(request),
    )
    rows = schedule()
    for i, rotation in enumerate(rows):
        for j, name in enumerate(rotation):
            payload = dict(request=request, opts=opts, metadata=metadata, arm=name, warmup=i == 0)
            result = json.loads(
                subprocess.check_output(
                    [sys.executable, "-m", "scripts.benchmark_atlas", "--trial"],
                    input=json.dumps(payload),
                    text=True,
                    cwd=ROOT,
                    timeout=300,
                )
            )
            keys = ("ns", "peak", "pid") + (MEASURES if name == "combined" else ())
            sample = {k: result.pop(k) for k in keys}
            sample.update(rotation=i, position=j)
            require(record["hashes"].setdefault(name, result) == result, "Unstable measurement")
            if i:
                record["samples"][name].append(sample)
            else:
                record["warmup"][name] = sample
        record["host_load"].append(_load())
        if not i:
            _compare({cid: record}, _historical(), None)
        print(cid, "rotation", i, "of", len(rows) - 1, file=sys.stderr, flush=True)
    return record


def _validate(case):
    schedule_rows = schedule()
    require(
        all(set(case[k]) == set(ARMS) for k in ("warmup", "hashes", "samples")), "Missing engine"
    )
    host = case["host_load"]
    require(
        len(host) == len(schedule_rows) + 1
        and all(
            type(h["time_ns"]) is int
            and h["time_ns"] > 0
            and len(h["load"]) == 3
            and all(type(x) in (int, float) and isfinite(x) and x >= 0 for x in h["load"])
            for h in host
        ),
        "Missing host context",
    )
    seen = set()
    for name, observations in case["samples"].items():
        expected = {"ns", "peak", "pid", "rotation", "position"}
        if name == "combined":
            expected.update(MEASURES)
        rows = [case["warmup"][name], *observations]
        require(len(rows) == len(schedule_rows), "Incomplete measurement")
        for i, (row, rotation) in enumerate(zip(rows, schedule_rows, strict=True)):
            require(
                set(row) == expected
                and all(type(v) is int for v in row.values())
                and row["rotation"] == i
                and row["position"] == rotation.index(name)
                and row["pid"] not in seen
                and all(v > 0 for k, v in row.items() if k not in {"position", "rotation"}),
                "Invalid process, value or order",
            )
            seen.add(row["pid"])
            if name == "combined":
                require(
                    row["end_to_end_ns"] >= row["ns"] + row["verification_ns"] + row["signature_ns"]
                    and row["verified_peak"] >= row["peak"],
                    "Invalid component measurement",
                )


def _stats(data):
    ordered = sorted(data)
    # Nearest rank. With 30 timed observations, p90 is the 27th and p95 the 29th.
    return dict(
        median=median(ordered),
        p90=ordered[(90 * len(ordered) - 1) // 100],
        p95=ordered[(95 * len(ordered) - 1) // 100],
        maximum=ordered[-1],
        variance=pvariance(ordered),
    )


def assess(cases):
    require(cases.keys() == LIMITS.keys(), "Unexpected workloads")
    results = {}
    for cid, limit in LIMITS.items():
        case = cases[cid]
        _validate(case)
        raw = case["samples"]
        stats = {name: _stats(row["ns"] for row in series) for name, series in raw.items()}
        med = {name: s["median"] for name, s in stats.items()}
        rss = {name: max(row["peak"] for row in series) for name, series in raw.items()}
        # Compare twice the median as an integer, never a rounded display percentage.
        mid = len(ARMS)
        twice = {
            name: sum(sorted(v["ns"] for v in series)[mid - 1 : mid + 1])
            for name, series in raw.items()
        }
        checks = {
            n: dict(
                time=100 * twice["combined"] <= (100 + limit) * twice[n],
                memory=rss["combined"] <= rss[n] + 12 * 2**20,
            )
            for n in REFERENCES
        }
        results[cid] = dict(
            limit_percent=limit,
            median_ns=med,
            peak_bytes=rss,
            p90_ns={n: v["p90"] for n, v in stats.items()},
            p95_ns={n: v["p95"] for n, v in stats.items()},
            maximum_ns={n: v["maximum"] for n, v in stats.items()},
            variance_ns2={n: v["variance"] for n, v in stats.items()},
            overhead_percent={n: 100 * (twice["combined"] / twice[n] - 1) for n in REFERENCES},
            delta_ns={n: med["combined"] - med[n] for n in REFERENCES},
            delta_bytes={n: rss["combined"] - rss[n] for n in REFERENCES},
            rss_percent={n: 100 * (rss["combined"] / rss[n] - 1) for n in REFERENCES},
            checks=checks,
            passed=all(all(v.values()) for v in checks.values()),
            atlas={k: _stats(r[k] for r in raw["combined"]) for k in MEASURES},
        )
    return results


def verify(receipt, cases=None):
    require(
        receipt["seed"] == 11
        and receipt["python"].startswith("3.12.")
        and receipt["arms"] == list(ARMS)
        and receipt["wall_ns"] > 0
        and receipt["cpu_count"] > 0,
        "Invalid host or run settings",
    )
    raw = receipt["cases"]
    results = assess(raw)
    _compare(raw, _historical(), cases)
    require(canonical_hash(results) == canonical_hash(receipt["results"]), "Resource summary drift")
    return results


def _environment():
    require(
        os.environ.get("PYTHONHASHSEED") == "11" and sys.version_info[:2] == (3, 12),
        "Use Python 3.12 and hash seed 11",
    )


def measure():
    _environment()
    start = perf_counter_ns()
    cases = {}
    for cid, pair, opts, meta in benchmark_scope.workloads():
        cases[cid] = collect(cid, pair, opts, meta)
    receipt = dict(
        cases=cases,
        seed=11,
        system=platform.platform(),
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
    for cid, pair, opts, metadata in benchmark_scope.workloads():
        request = pair.model_dump(mode="json")
        case = receipt["cases"][cid]
        require(canonical_hash(request) == case["input_sha256"], "Changed benchmark input")
        # Validate signatures only. Replay timings never enter the frozen study.
        out = trial(
            dict(request=request, opts=opts, metadata=metadata, arm="combined", warmup=True)
        )
        require(
            case["hashes"]["combined"] == {k: out[k] for k in ("parent", "atlas")},
            "Atlas trial signature drift",
        )
    print("Verified", len(LIMITS), "workloads and", len(ARMS), "engines")


if __name__ == "__main__":
    if sys.argv[1:] == ["--trial"]:
        print(json.dumps(trial(json.load(sys.stdin))))
    elif len(sys.argv) == 3 and sys.argv[1] == "--verify":
        replay(sys.argv[2])
    elif len(sys.argv) == 2:
        record(sys.argv[1])
    else:
        raise SystemExit("Pass a new output path or --verify PATH")

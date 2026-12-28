"""Separate diagnostic profile, including active paths absent from official workloads."""

import cProfile
import json
import pstats
import warnings
from time import perf_counter_ns, process_time_ns

from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_prism, evaluate_horizon, horizon_inputs, prism_engine, prism_inputs
from scripts.atlas_inputs import source_identity
from scripts.scope_study import ROOT


def summary(profile):
    stats = pstats.Stats(profile)
    targets = []
    for (filename, line, name), (_, calls, elapsed, cumulative, _) in stats.stats.items():
        if elapsed > 0.0002:
            targets.append(
                dict(
                    name=f"{filename.rsplit('/', 1)[-1]}:{line}:{name}",
                    calls=calls,
                    self_ms=elapsed * 1000,
                    cumulative_ms=cumulative * 1000,
                )
            )
    return sorted(targets, key=lambda r: -r["self_ms"])[:20]


def measure(fn, *args, **kwargs):
    start = perf_counter_ns()
    cpu = process_time_ns()
    value = fn(*args, **kwargs)
    return value, dict(cpu_ns=process_time_ns() - cpu, wall_ns=perf_counter_ns() - start)


def capture():
    report, load = measure(evaluate_horizon.load)
    cases = report["cases"]
    results = {}
    profile = cProfile.Profile()
    sample = {"horizon_" + i for i in ("005", "007", "034", "088", "297", "333", "295", "206")}
    for item, _, kwargs in horizon_inputs.prospective():
        cid = item[0]
        if cid not in sample:
            continue
        prior = cases[cid]
        pair = source_identity(item, prior, False)
        old, tests, atlas, args = prism_inputs.inputs(prior, kwargs)
        inputs = (pair, old, tests, atlas)
        record = {}
        stamps = set()
        for cold in (True, False):
            result, cost = measure(prism_engine.infer, *inputs, **args, cold=cold)
            _, verification = measure(prism_engine.verify, *inputs, result, **args, cold=cold)
            stamp, signature = measure(benchmark_prism.signature, result)
            stamps.add(stamp)
            record["cold" if cold else "prepared"] = dict(
                inference=cost, verification=verification, signature=signature
            )
        require(len(stamps) == 1, "Prepared path drift")
        record.update(
            sha256=stamp,
            files=len(pair.head.files),
            tests=len(tests),
            claims=len(result["decisions"]),
            premises=len(result["safety"]),
            vetoes=len(result["vetoes"]),
            unsupported=len(result["unsupported"]),
        )
        results[cid] = record
        raw = profile.runcall(prism_engine.infer, *inputs, **args, cold=True)
        profile.runcall(prism_engine.verify, *inputs, raw, **args, cold=True)
        require(canonical_hash(raw) == canonical_hash(result), "Profile result drift")
    require(results.keys() == sample, "Active sample missing")
    return dict(
        reference_load=load,
        active=results,
        peak_bytes=benchmark_prism.peak(),
        hotspots=summary(profile),
    )


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        output = capture()
    path = ROOT / "reports/prism-profile.json"
    path.write_text(json.dumps(output, sort_keys=True, indent=2) + "\n")
    print(path)

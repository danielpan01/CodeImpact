"""Measure cold and prepared stages separately from the official trial."""

import cProfile
import json
import pstats
import warnings
from time import process_time_ns

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    benchmark_meridian as bench,
)
from scripts import (
    benchmark_scope,
    evaluate_prism,
    meridian_engine,
    meridian_inputs,
    meridian_runtime,
    prism_screen,
    saferunner_engine,
    semantic_inputs,
)
from scripts.atlas_inputs import source_identity
from scripts.profile_prism import measure, summary
from scripts.saferunner_signature import signature
from scripts.scope_study import ROOT


def stages(profile):
    # Inclusive times overlap. A visit in a parser or index is counted there
    # and in the enclosing pass. The unprofiled wall and process times are separate.
    rows = {}
    for (filename, _, name), (_, calls, own, total, _) in pstats.Stats(profile).stats.items():
        key = (filename.split("/")[-1], name)
        if key in {
            ("ast.py", "parse"),
            ("ast.py", "walk"),
            ("analyzer.py", "build_index"),
            ("analyzer.py", "digest"),
            ("semantic_isolation.py", "inspect"),
            ("semantic_isolation_imports.py", "scan"),
            ("dispatch_calls.py", "scope"),
            ("dispatch_library.py", "library"),
            ("dispatch_calls.py", "trace"),
            ("meridian_runtime.py", "paths"),
            ("meridian_engine.py", "infer"),
            ("meridian_verify.py", "examine"),
            ("meridian_reach_check.py", "verify"),
            ("meridian_cut_check.py", "verify"),
        }:
            rows[".".join(key)] = dict(calls=calls, self_ms=1000 * own, inclusive_ms=1000 * total)
    return rows


def inherited():
    result = {}
    for cid, pair, opts, metadata in benchmark_scope.workloads():
        rows = result[cid] = {}
        stamp = None
        for key, engine in (
            ("inherited", saferunner_engine),
            ("prepared_clients", meridian_runtime),
        ):
            instance = engine.Experiment(metadata, cold=True)
            profile = cProfile.Profile()
            start = process_time_ns()
            profile.runcall(instance.analyze, pair, **opts)
            elapsed = process_time_ns() - start
            _, validate = measure(instance.validate)
            digest, encode = measure(signature, instance)
            require(not stamp or digest == stamp, "Parent signature drift")
            stamp = digest
            rows[key] = dict(
                profiled_cpu_ns=elapsed,
                validation=validate,
                serialization=encode,
                stages=stages(profile),
                sha256=canonical_hash(digest),
                peak_bytes=bench.peak(),
            )
    return result


def capture():
    costs = inherited()
    report, load = measure(evaluate_prism.load)
    sample = {"prism_" + s for s in ("008", "072", "145", "242", "277", "310", "320")}
    results = {}
    profile = cProfile.Profile()
    for item, _, kwargs in semantic_inputs.screened(prism_screen):
        cid = item[0]
        if cid not in sample:
            continue
        prior = report["cases"][cid]
        pair = source_identity(item, prior, False)
        old, tests, atlas, args = meridian_inputs.inputs(prior, kwargs)
        inputs = pair, old, tests, atlas
        times = {}
        stamps = set()
        for cold in (True, False):
            value, infer = measure(meridian_engine.infer, *inputs, **args, cold=cold)
            _, verify = measure(meridian_engine.verify, *inputs, value, **args, cold=cold)
            stamp, serialization = measure(bench.signature, value)
            stamps.add(stamp)
            times["cold" if cold else "prepared"] = dict(
                inference=infer, verification=verify, serialization=serialization
            )
        require(len(stamps) == 1, "Mode drift")
        result = profile.runcall(meridian_engine.infer, *inputs, **args, cold=True)
        profile.runcall(meridian_engine.verify, *inputs, result, **args, cold=True)
        require(bench.signature(result) == stamp, "Instrumented drift")
        results[cid] = dict(
            **times,
            files=len(pair.head.files),
            tests=len(tests),
            claims=len(result["decisions"]),
            sha256=stamp,
        )
    require(results.keys() == sample, "Missing active sample")
    return dict(
        inherited=costs,
        reference_load=load,
        active=results,
        peak_bytes=bench.peak(),
        hotspots=summary(profile),
        stages=stages(profile),
    )


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        record = capture()
    path = ROOT / "reports/meridian-v1/profile.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    print(path)

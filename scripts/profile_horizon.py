"""Diagnostic CPU, wall and peak cost by obligation. Never used for release timing."""

import cProfile
import json
import pstats
from pathlib import Path
from time import perf_counter_ns, process_time_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    atlas_engine,
    horizon_engine,
    profile_atlas,
    saferunner_engine,
)
from scripts import (
    benchmark_atlas as legacy,
)
from scripts.evaluate_atlas import pins
from scripts.scope_study import ROOT, checked, serialize

WATCH = {
    "parsing": {"ast.py": "parse"},
    "traversal": {"ast.py": "walk iter_child_nodes dump"},
    "binding": {
        "horizon_delivery.py": "namespace unique",
        "horizon_package.py": "load imports put",
    },
    "activation": {
        "horizon_driver_scope.py": "authenticate",
        "horizon_driver_runner.py": "launch",
        "horizon_driver_hooks.py": "configure requests",
    },
    "capture": {
        "horizon_values.py": "arguments supplied value guard",
        "horizon_delivery.py": "constructor registration",
    },
    "positive": {
        "horizon_driver.py": "prove proof",
        "horizon_callable.py": "attempt prove facts",
        "horizon_lookup.py": "prove",
    },
    "negative": {
        "horizon_annotations.py": "attempt prove scan delta clients",
        "horizon_cut.py": "prove changed closed rejection",
    },
    "graph": {"horizon_engine.py": "closure gate", "lifecycle_inventory.py": "alternatives"},
    "verification": {
        "horizon_engine.py": "verify",
        "horizon_annotations.py": "verify",
        "horizon_cut.py": "verify",
        "horizon_driver.py": "verify",
        "horizon_callable.py": "verify",
    },
    "evidence": {
        "atlas_core.py": "tree check_sites node event",
        "horizon_package.py": "flat validate",
    },
    "source": {"safeconfig_policy.py": "_inventory", "horizon_engine.py": "startup identities"},
    "orders": {"horizon_engine.py": "project diversify"},
}


def cost(stats):
    result = {}
    for (path, _, name), (_, calls, own, total, _) in sorted(pstats.Stats(stats).stats.items()):
        for k, group in WATCH.items():
            file = Path(path).name
            if name in group.get(file, "").split():
                result.setdefault(k, {})[file + "." + name] = dict(
                    calls=calls, self_ns=round(own * 1e9), inclusive_ns=round(total * 1e9)
                )
    return result


def stages(pair, graph, tests, atlas, kwargs, cold, instrument):
    profile = cProfile.Profile() if instrument else None
    rows = {}

    def stage(name, fn):
        t = perf_counter_ns()
        cpu = process_time_ns()
        value = profile.runcall(fn) if profile else fn()
        rows[name] = dict(
            cpu=process_time_ns() - cpu, wall=perf_counter_ns() - t, peak=legacy.peak()
        )
        return value

    result = stage(
        "inference", lambda: horizon_engine.infer(pair, graph, tests, atlas, cold=cold, **kwargs)
    )
    stage(
        "verification",
        lambda: horizon_engine.verify(pair, graph, tests, atlas, result, cold=cold, **kwargs),
    )
    stamp = stage("signature", lambda: canonical_hash(result))
    size = stage("serialize", lambda: len(serialize(result)))
    if profile:
        rows["functions"] = cost(profile)
    return dict(signature=stamp, bytes=size, stages=rows)


def sources():
    from scripts.horizon_inputs import archived

    archive = archived()
    cases = json.loads(checked(ROOT / "reports", "atlas-v1.json", pins()["report"]))["cases"]
    for key in [
        "atlas_keys",
        "atlas_inject",
        "atlas_processor",
        "atlas_template",
        "life_hashing",
        "tomli_load",
    ]:
        ref = cases[key]
        data = archive.get(key)
        if not data:
            dataset = "lifecycle-flow-v1" if key.startswith("life_") else "atlas-v1"
            data = json.loads(
                (ROOT / "datasets" / dataset / "screen" / (key + ".json")).read_bytes()
            )
        pair = AnalysisRequest.model_validate(dict(label=key, **data["inputs"]))
        require(
            canonical_hash(pair.model_dump(mode="json")) == ref["inputs_sha256"],
            "Profile pair drift",
        )
        graph = atlas_engine.Parent.from_reference(ref["reference"])
        yield (
            key,
            pair,
            graph,
            tuple(sorted(ref["labels"])),
            {
                name: ref[name]
                for name in ("orders", "categories", "decisions", "invalid", "identities")
            },
            dict(extra=data["review_data"], revisions=data["revisions"]),
        )


def profile():
    records = {}
    for k, pair, parent, tests, ref, args in sources():
        row = records[k] = {}
        for cold in (True, False):
            plain = stages(pair, parent, tests, ref, args, cold, False)
            measured = stages(pair, parent, tests, ref, args, cold, True)
            require(plain["signature"] == measured["signature"], "Profile mismatch")
            row["cold" if cold else "prepared"] = dict(plain=plain, profile=measured)
        require(
            row["cold"]["plain"]["signature"] == row["prepared"]["plain"]["signature"],
            "Preparation drift",
        )
    for k, pair, opts, meta in legacy.benchmark_scope.workloads():
        if k not in profile_atlas.WORKLOADS:
            continue
        engine = saferunner_engine.Experiment(meta, cold=True)
        profiler = cProfile.Profile()
        profiler.runcall(engine.analyze, pair, **opts)
        graph, tests = legacy.inputs(engine)
        atlas = profiler.runcall(atlas_engine.infer, pair, graph, tests, cold=True)
        records[k] = dict(
            earlier=profile_atlas.costs(profiler),
            horizon=stages(pair, graph, tests, atlas, {}, True, True),
        )
        engine.validate()
        atlas_engine.verify(pair, graph, tests, atlas)
    return dict(version=1, unit="ns", rss="cumulative high-water bytes", cases=records)


if __name__ == "__main__":
    dest = ROOT / "reports/horizon-profile.json"
    dest.write_bytes(serialize(profile()))
    print(dest)

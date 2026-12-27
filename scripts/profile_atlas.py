"""Sequential developer profiling of sealed development graphs, outside the release trial."""

import cProfile
import json
import os
import platform
import pstats
import subprocess
import sys
from collections import Counter
from itertools import islice
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter_ns, process_time_ns

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import atlas_engine, saferunner_engine
from scripts import benchmark_atlas as bench
from scripts.scope_study import ROOT, serialize

ACTIVE = ("life_fields", "life_feed", "safe_encode", "safe_register")
WORKLOADS = ("aioretry_policy", "riprova_timeout")
OUTPUT = ROOT / "reports/atlas-profile.json"
# Only file basenames and static analyzer functions are recorded. Never write raw
# pstats, paths to upstream files, source, configuration values or arguments.
WATCH = {
    "parse_and_build_ast": {"ast.py": "parse"},
    "ast_traversal": {"ast.py": "walk iter_child_nodes dump", "atlas_plugin_scope.py": "_startup"},
    "scopes": {
        "partial_bindings.py": "audit",
        "transfer_bindings.py": "scope",
        "policy_calls.py": "scope",
        "dispatch_calls.py": "scope",
    },
    "imports": {
        "analyzer.py": "module_name import_targets ambiguous_module_imports local_imports",
        "atlas_plugin_scope.py": "_imports load",
        "atlas_prerequisites.py": "_prefix",
    },
    "symbols": {
        "lifecycle_ir.py": "resolve definition",
        "atlas_core.py": "node tree",
        "semantic_core.py": "definition tree",
    },
    "receivers": {
        "lifecycle_flow.py": "method attribute expand",
        "safeproof_flow.py": "field_key",
        "atlas_plugin_proxy.py": "dispatch allocate direct",
        "atlas_fields.py": "provider",
        "atlas_registration.py": "inherited",
        "atlas_stream.py": "request",
    },
    "fixtures": {
        "lifecycle_fixtures.py": "visibility requests",
        "atlas_plugin_context.py": "deliver _closure",
        "atlas_plugin_scope.py": "fixture",
        "safeproof_flow.py": "pytest",
        "lifecycle_flow.py": "request",
    },
    "configuration": {
        "safeconfig_policy.py": "check _sections _inventory",
        "atlas_plugin_scope.py": "_config _registration authenticate",
        "atlas_prerequisites.py": "_configuration check_entry",
    },
    "graph": {"analyzer.py": "build_index merge_edges add_edge connect_calls collect"},
    "recommendations": {
        "analyzer.py": "walk reachable_paths active_paths",
        "atlas_engine.py": "rank choose",
    },
    "evidence": {
        "atlas_engine.py": "attempt infer",
        "atlas_plugin.py": "_pair",
        "atlas_core.py": "bilateral",
        "atlas_framework.py": "prove",
        "saferunner_engine.py": "project",
        "semantic_engine.py": "project",
    },
    "verification": {
        "atlas_engine.py": "verify",
        "atlas_core.py": "check_sites",
        "atlas_plugin.py": "verify _chain",
        "atlas_verifier.py": "validate",
        "saferunner_engine.py": "validate",
        "evaluate_fixed_budget.py": "validate_report",
    },
    "serialization": {
        "profile_atlas.py": "encode",
        "real_evaluate.py": "canonical_hash",
        "benchmark_atlas.py": "signature",
        "saferunner_signature.py": "signature",
    },
}


def costs(profiler):
    groups = {key: dict(calls=0, self_ns=0, functions={}) for key in WATCH}
    for (path, line, name), (_, calls, own, total, _) in sorted(
        pstats.Stats(profiler).stats.items()
    ):
        module = Path(path).name
        for group, targets in WATCH.items():
            if name not in targets.get(module, "").split():
                continue
            found = groups[group]
            found["calls"] += calls
            found["self_ns"] += round(own * 1e9)
            found["functions"][f"{module}:{line} {name}"] = dict(
                calls=calls, self_ns=round(own * 1e9), inclusive_ns=round(total * 1e9)
            )
    return groups


def encode(parent, result):
    # Include full Atlas outputs and the stable predecessor chain. Source text
    # does not need to be exported to establish output identity.
    stamp = dict(parent=bench.prior.signature(parent), atlas=bench.signature(result))
    return stamp, len(serialize(dict(signature=stamp, projection=result)))


def run(data, cold, profiled):
    pair = AnalysisRequest.model_validate(data["request"])
    capture = data["extra"].get("capture", {})
    inputs = dict(extra=capture.get("review_data"), revisions=capture.get("revisions"))
    parent = saferunner_engine.Experiment(data["metadata"], cold=cold, **data["extra"])
    record = dict(wall_ns={}, cpu_ns={}, peak_bytes={}, start_peak_bytes=bench.peak())
    profiler = cProfile.Profile() if profiled else None

    def stage(tag, fn):
        wall = perf_counter_ns()
        cpu = process_time_ns()
        value = profiler.runcall(fn) if profiler else fn()
        record["cpu_ns"][tag] = process_time_ns() - cpu
        record["wall_ns"][tag] = perf_counter_ns() - wall
        record["peak_bytes"][tag] = bench.peak()
        return value

    def project():
        graph, tests = bench.inputs(parent)
        result = atlas_engine.infer(pair, graph, tests, cold=cold, **inputs)
        return graph, tests, result

    def validate():
        parent.validate()
        atlas_engine.verify(pair, graph, tests, result, **inputs)

    stage("legacy", lambda: parent.analyze(pair, **data["opts"]))
    graph, tests, result = stage("projection", project)
    stage("verification", validate)
    stamp, size = stage("serialization", lambda: encode(parent, result))
    if profiler:
        record["costs"] = costs(profiler)
    return record, dict(
        stamp=stamp,
        bytes=size,
        actions=dict(
            Counter(row["kind"] + "/" + row["action"] for row in result["decisions"].values())
        ),
    )


def worker(data, *, cold):
    plain, expected = run(data, cold, False)
    profiled, observed = run(data, cold, True)
    require(expected == observed, "Instrumented signature drift")
    return dict(plain=plain, profiled=profiled, **expected)


def compare(cold, prepared, reference):
    require(cold["stamp"]["parent"] == reference, "Historical signature drift")
    require(cold["stamp"] == prepared["stamp"], "Prepared signature drift")


def sources():
    from scripts import lifecycle_screen, safescreen_study, semantic_inputs

    for cid, pair, opts, meta in islice(bench.benchmark_scope.workloads(), 2):
        require(cid in WORKLOADS, "Unknown historical workload")
        yield cid, pair, opts, meta, {}
    opts, _ = semantic_inputs.settings()
    for screen in (lifecycle_screen, safescreen_study):
        for item, _, kwargs in semantic_inputs.screened(screen):
            cid, _, pair, _, metadata = item
            if cid in ACTIVE:
                yield cid, pair, opts, metadata, kwargs


def profile():
    from scripts import atlas_inputs

    bench._environment()
    reference = atlas_inputs.historical_reference()
    cases = {}
    for cid, pair, opts, meta, extra in sources():
        request = pair.model_dump(mode="json")
        digest = canonical_hash(request)
        require(
            cid not in cases and digest == reference[cid]["inputs_sha256"], "Profile input drift"
        )
        payload = serialize(dict(request=request, opts=opts, metadata=meta, extra=extra))
        row = cases[cid] = dict(input_sha256=digest)
        for mode in ("cold", "prepared"):
            print(cid, mode, file=sys.stderr, flush=True)
            row[mode] = json.loads(
                subprocess.check_output(
                    [sys.executable, "-m", "scripts.profile_atlas", "--" + mode],
                    input=payload,
                    cwd=ROOT,
                    timeout=600,
                )
            )
        compare(row["cold"], row["prepared"], reference[cid]["combined"])
    require(cases.keys() == set(ACTIVE + WORKLOADS), "Incomplete profile")
    return dict(
        version=1,
        python=platform.python_version(),
        system=platform.platform(),
        seed=11,
        cases=cases,
        limitations=[
            "Development captures only. One fresh worker per mode, launched sequentially.",
            "One plain pass then one instrumented pass in that process. No release decisions.",
            "Wall time includes host contention. CPU times omit startup and decoding.",
            "Peak bytes are process high-water marks through each stage, including imports.",
            "Function costs cover named sites. Inclusive times overlap and must not be summed.",
            "ast.parse includes parsing and AST creation. Traversal is reported separately.",
            "Cold verification. Serialization covers signatures and projection.",
            "The profiler adds overhead. Use the plain observations for stage comparisons only.",
        ],
    )


def main():
    if sys.argv[1:] in (["--cold"], ["--prepared"]):
        bench._environment()
        payload = sys.stdin.buffer.read(8000001)
        require(len(payload) <= 8000000, "Oversized workload")
        print(json.dumps(worker(json.loads(payload), cold=sys.argv[1] == "--cold")))
        return
    require(len(sys.argv) == 1, "Unexpected profile option")
    data = profile()
    OUTPUT.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(dir=OUTPUT.parent, delete=False) as temp:
        temp.write(serialize(data))
    os.replace(temp.name, OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()

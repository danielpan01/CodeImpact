"""Attribution under cProfile, separate from release timing."""

import cProfile
import json
import pstats
import warnings
from pathlib import Path

from scripts import benchmark_scope, receiver_engine, receiver_screen, semantic_engine
from scripts.batch_study import supplemental


def capture(fn, *args, **opts):
    profiler = cProfile.Profile()
    profiler.runcall(fn, *args, **opts)
    summary = {}
    for (path, line, name), (_, count, own, total, _) in pstats.Stats(profiler).stats.items():
        if name not in {
            "parse",
            "audit",
            "build_index",
            "analyze",
            "validate",
            "dump",
            "canonical_hash",
            "signature",
            "witnesses",
            "version",
            "functions",
            "inspect",
            "project",
            "prove",
            "walk",
            "check_writes",
            "transitions",
            "binding",
            "review",
            "returned",
            "tree",
            "resolve",
            "merge_edges",
            "stable_digest",
            "validate_report",
            "trace",
            "semantic_rules",
            "definition",
        }:
            continue
        if "/scripts/" not in path and "/codeimpact/" not in path and not path.endswith("/ast.py"):
            continue
        summary[f"{Path(path).name}:{line}:{name}"] = dict(
            count=count, self_ms=round(own * 1000, 3), cumulative_ms=round(total * 1000, 3)
        )
    return summary


def profile():
    workloads = [
        (cid, pair, opts, meta, None)
        for cid, pair, opts, meta in benchmark_scope.workloads()
        if cid != "traitlets"
    ]
    workloads.extend(
        (cid, pair, {}, None, supplemental(receiver_screen, cid))
        for cid, pair, _ in receiver_screen.load()
    )
    for cid, pair, opts, metadata, data in workloads:
        for mode, cls, cold in [
            ("receivers", receiver_engine.Experiment, False),
            ("prepared", semantic_engine.Experiment, False),
            ("cold", semantic_engine.Experiment, True),
        ]:
            engine = cls(metadata, capture=data, cold=cold)
            analysis = capture(engine.analyze, pair, **opts)
            validation = capture(engine.validate)
            print(
                json.dumps(
                    dict(case=cid, mode=mode, analysis=analysis, validation=validation),
                    sort_keys=True,
                ),
                flush=True,
            )


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        profile()

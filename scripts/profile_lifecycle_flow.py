"""Use only development inputs. Keep instrumentation out of resource trials."""

import cProfile
import json
import pstats
import warnings
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from scripts import (
    benchmark_scope,
    lifecycle_engine,
    semantic_engine,
    semantic_inputs,
    semantic_screen,
)
from scripts.scope_study import serialize

NAMES = set(
    """parse walk audit validate analyze signature tree definition module_name import_targets
    ready scan resolve symbols build_index merge_edges methods validate_report changes
    project version semantic_rules inspect prove proposals visibility method expand requests
    truth clean validate_sites rank ranking extend closure changes witnesses build_report
    edge sorted order build_graph dump score validate_steps block""".split()
)


def profile(call, *args, **opts):
    stats = cProfile.Profile()
    stats.runcall(call, *args, **opts)
    result = {}
    for (p, line, k), (_, n, own, total, _) in pstats.Stats(stats).stats.items():
        if k in NAMES and ("/scripts/" in p or "/codeimpact/" in p or p.endswith("ast.py")):
            result[f"{Path(p).name}:{line} {k}"] = dict(
                calls=n, self_ms=round(own * 1000, 3), inclusive_ms=round(total * 1000, 3)
            )
    return result


def trial(pair, meta, opts, extras):
    from scripts.lifecycle_inputs import signature

    expected = None
    times = {}
    for cold in (True, False):
        values = []
        for _ in range(3):
            engine = lifecycle_engine.Experiment(meta, cold=cold, **extras)
            start = perf_counter_ns()
            engine.analyze(pair, **opts)
            analysis = perf_counter_ns()
            engine.validate()
            validated = perf_counter_ns()
            serialize(engine.ledger)
            stored = perf_counter_ns()
            proof = signature(engine)
            if expected is not None and proof != expected:
                raise ValueError("Active signature drift")
            expected = proof
            values.append(
                dict(
                    analysis=analysis - start,
                    validation=validated - analysis,
                    serialization=stored - validated,
                )
            )
        times["cold" if cold else "prepared"] = dict(
            samples_ns=values, median_ns={k: median(v[k] for v in values) for k in values[0]}
        )
    return dict(timings=times, signature=expected)


def main():
    for cid, pair, opts, meta in benchmark_scope.workloads():
        for name, cls in (
            ("semantic", semantic_engine.Experiment),
            ("combined", lifecycle_engine.Experiment),
        ):
            e = cls(meta, cold=True)
            print(
                json.dumps(
                    dict(
                        case=cid,
                        engine=name,
                        analysis=profile(e.analyze, pair, **opts),
                        validation=profile(e.validate),
                    ),
                    sort_keys=True,
                ),
                flush=True,
            )
    opts, _ = semantic_inputs.settings()
    captures = semantic_inputs.screened(semantic_screen)
    for item, _, extras in captures:
        cid, _, pair, _, meta = item
        if cid not in {
            "sem_collection",
            "sem_head",
            "sem_merchant",
            "sem_bookmarks",
            "sem_binary",
            "sem_keys",
            "sem_cron",
        }:
            continue
        e = lifecycle_engine.Experiment(meta, cold=True, **extras)
        print(
            json.dumps(
                dict(
                    case=cid,
                    engine="combined",
                    analysis=profile(e.analyze, pair, **opts),
                    active=trial(pair, meta, opts, extras),
                ),
                sort_keys=True,
            ),
            flush=True,
        )


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        main()

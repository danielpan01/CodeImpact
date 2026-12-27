"""Developer diagnostic for request-local preparation. Writes no study files."""

import cProfile
import json
import platform
import pstats
from itertools import islice
from pathlib import Path
from statistics import median
from time import process_time_ns

from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_scope, lifecycle_engine, safeperf_engine
from scripts.lifecycle_inputs import signature

ENGINES = {"frozen": lifecycle_engine.Experiment, "prepared": safeperf_engine.Experiment}
FUNCTIONS = {
    "ast.py": {"parse", "walk", "dump"},
    "analyzer.py": {"build_index", "analyze"},
    "dispatch_calls.py": {"scope", "trace"},
    "policy_calls.py": {"scope", "trace"},
    "transfer_bindings.py": {"scope"},
    "transfer_calls.py": {"trace", "clean"},
    "semantic_isolation_imports.py": {"version", "scan"},
    "async_dispatch.py": {"bilateral"},
    "retry_policy.py": {"bilateral"},
    "transfer_dispatch.py": {"bilateral"},
    "safeperf_engine.py": {"resolve", "prepare", "clients", "validate"},
}


def instrument(call, *args, **opts):
    sampler = cProfile.Profile()
    sampler.runcall(call, *args, **opts)
    result = {}
    for (path, line, name), (_, n, own, total, _) in pstats.Stats(sampler).stats.items():
        module = Path(path).name
        if name in FUNCTIONS.get(module, ()):
            result[f"{module}:{line} {name}"] = dict(
                calls=n, self_ms=round(own * 1000, 3), inclusive_ms=round(total * 1000, 3)
            )
    return result


def diagnostic(pair, opts, meta):
    samples = {name: [] for name in ENGINES}
    profile = {}
    reference = None
    for name, cls in ENGINES.items():
        run = cls(meta, cold=True)
        profile[name] = dict(
            analysis=instrument(run.analyze, pair, **opts),
            validation=instrument(run.validate),
        )
        stamp = signature(run)
        if reference is None:
            reference = stamp
        require(reference == stamp, "Instrumented output drift")
    for i in range(4):
        for name in reversed(ENGINES) if i % 2 else ENGINES:
            run = ENGINES[name](meta, cold=True)
            start = process_time_ns()
            run.analyze(pair, **opts)
            middle = process_time_ns()
            run.validate()
            end = process_time_ns()
            require(signature(run) == reference, "Output drift")
            samples[name].append(dict(analysis=middle - start, validation=end - middle))
    return dict(
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        signature=reference,
        instrumented=profile,
        cpu_ns=samples,
        median_cpu_ms={
            name: {
                stage: round(median(row[stage] for row in rows) / 1e6, 3)
                for stage in ("analysis", "validation")
            }
            for name, rows in samples.items()
        },
    )


def main():
    print(
        json.dumps(
            dict(
                python=platform.python_version(),
                cases={
                    cid: diagnostic(pair, opts, meta)
                    for cid, pair, opts, meta in islice(benchmark_scope.workloads(), 2)
                },
            ),
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()

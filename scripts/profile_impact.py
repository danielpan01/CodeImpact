"""Function timings in a separate instrumented process, independent of the RSS gate."""

import cProfile
import json
from pathlib import Path
from time import perf_counter

from scripts import transfer_corpus, transfer_sources
from scripts.benchmark_policy_transfer import peak
from scripts.evaluate_policy_transfer import FREEZE
from scripts.transfer_reference import REFERENCES, References


def profile():
    profiler = cProfile.Profile()
    stats = {}
    start = perf_counter()
    profiler.enable()
    opts, identity = transfer_corpus.frozen(FREEZE)
    cases = [*transfer_sources.inputs("a", opts), *transfer_sources.inputs("b", opts)]
    stats["pins_and_provenance"] = perf_counter() - start
    for cid, _, pair, _, metadata in cases:
        start = perf_counter()
        refs = References()
        for engine in REFERENCES:
            refs.get(engine, pair, opts, metadata, identity)
        stats[cid + "_three_validated_references"] = perf_counter() - start
        start = perf_counter()
        for engine in REFERENCES:
            refs.get(engine, pair, opts, metadata, identity)
        stats[cid + "_existing_key_lookup"] = perf_counter() - start
    profiler.disable()
    times = []
    for r in profiler.getstats():
        if isinstance(r.code, str):
            continue
        path = Path(r.code.co_filename)
        if path.parent.name not in {"codeimpact", "scripts"} and path.name not in {
            "ast.py",
            "encoder.py",
        }:
            continue
        times.append(
            dict(
                function=f"{path.name}:{r.code.co_firstlineno} {r.code.co_name}",
                calls=r.callcount,
                seconds=round(r.totaltime, 6),
                own=round(r.inlinetime, 6),
            )
        )
    return dict(
        peak_bytes=peak(),
        phases_s=stats,
        functions=sorted(times, key=lambda x: -x["seconds"])[:180],
    )


if __name__ == "__main__":
    print(json.dumps(profile(), sort_keys=True, indent=2))

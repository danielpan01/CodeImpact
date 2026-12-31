"""Compare every operation search response before verification. No shared worlds."""

import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from scripts import compass_runtime
from scripts import evaluate_metaclass_flow as meta
from scripts import operation_arms as arms
from scripts.benchmark_operation import UNCHECKED
from scripts.operation_record import digest
from scripts.scope_study import serialize

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "compass" / "equivalence.json"


def compare(job):
    cid, base, head, inputs = job
    counts = {}
    reports = []
    for engine in (arms, compass_runtime):
        opts = {} if engine is arms else dict(stats=counts)
        started = time.process_time()
        claims = engine.study(base, head, inputs, checks=UNCHECKED, **opts)
        result = arms.settle(inputs, claims)
        reports.append(serialize([claims, result]))
        print(
            cid,
            engine.__name__,
            len(claims),
            round(time.process_time() - started, 4),
            counts,
            flush=True,
        )
    if reports[0] != reports[1]:
        left, right = (json.loads(report)[0] for report in reports)
        raise ValueError((cid, [k for k in left if serialize(left[k]) != serialize(right[k])]))
    return cid, dict(
        tests=len(claims), saved=counts.get("skipped", 0), sha256=digest([claims, result])
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=3, choices=range(1, 9))
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--reverse", action="store_true")
    args = ap.parse_args()
    changes = meta.history(None, args.reverse)[0] | meta.vantage(None, args.reverse)[0]
    if len(changes) != 584:
        raise ValueError("Incomplete input")
    jobs = [(k, c.base, c.head, c.inputs) for k, c in changes.items()]
    jobs.sort(key=lambda t: (-len(t[3]["tests"]), t[0]))
    with ProcessPoolExecutor(args.workers) as workers:
        results = dict(workers.map(compare, jobs))
    raw = serialize(results)
    if args.verify:
        if OUT.read_bytes() != raw:
            raise ValueError("Changed equivalence inventory")
    else:
        OUT.parent.mkdir(exist_ok=True, parents=True)
        OUT.write_bytes(raw)
    print(
        os.getenv("PYTHONHASHSEED"),
        len(results),
        sum(r["tests"] for r in results.values()),
        sum(r["saved"] for r in results.values()),
        digest(results),
    )


if __name__ == "__main__":
    main()

"""Compare the full operation response with the archived ordinary and Compass runs."""

import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import evaluate_metaclass_flow as meta
from scripts import operation_arms as arms
from scripts import relay_runtime
from scripts.benchmark_operation import UNCHECKED, peak
from scripts.operation_record import digest
from scripts.scope_study import checked, serialize

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/relay"
DATA = ROOT / "datasets/relay-v1"
REFERENCE = "1bede1174949efd875a2f11cf31afb73dd7237aae2c51cd673c1b22754c8fc80"


def compass(reverse):
    from scripts import compass_capture_screen as screen
    from scripts import vantage_arms
    from scripts.compass_fresh import DATA as panel

    seen = json.loads((panel / "receipt.json").read_bytes())["first"]
    require({p[:-5] for p in seen} == screen.blind_cases().keys(), "Panel drift")
    for name, sha in sorted(seen.items()):
        cid = name[:-5]
        answer = json.loads(checked(panel / "first", name, sha))["answer"]
        raw = vantage_arms.source(screen.blind_pack(cid)["case"])
        step = answer["baseline"]["trail"][vantage_arms.OPERATION]
        source = step["source"]
        settings = {s: arms.captured(raw[s], raw["capture"], s) for s in arms.SIDES}
        inputs = dict(
            tests=source["tests"],
            direct=source["direct"],
            parent=source["order"],
            evidence=source["kinds"],
            protected=source["protected"],
            withdrawn=step["withdrawn"],
            settings=settings,
        )
        base, head = (dict(sorted(raw[s].items(), reverse=reverse)) for s in arms.SIDES)
        yield (
            cid,
            meta.Change("compass", base, head, inputs, source, meta.journal(step), {}),
            answer,
        )


def compare(job):
    cid, base, head, inputs, reference = job
    stats = {}
    before = time.process_time()
    actual = relay_runtime.study(base, head, inputs, stats=stats, checks=UNCHECKED)
    signature = digest([actual, arms.settle(inputs, actual)])
    cpu = time.process_time() - before
    if reference:
        require(
            signature == reference["sha256"] and len(actual) == reference["tests"],
            f"{cid}: ordinary operation evidence drift",
        )
    else:
        ordinary = arms.study(base, head, inputs, checks=UNCHECKED)
        require(serialize(ordinary) == serialize(actual), f"{cid}: new panel evidence drift")
        require(signature == digest([ordinary, arms.settle(inputs, ordinary)]), "order drift")
    print(cid, round(cpu, 4), peak(), stats, flush=True)
    return cid, dict(tests=len(actual), sha256=signature, **stats)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=3, choices=range(1, 9))
    ap.add_argument("--reverse", action="store_true")
    args = ap.parse_args()
    reference = json.loads(checked(ROOT / "datasets/compass-v1", "equivalence.json", REFERENCE))
    changes = meta.history(None, args.reverse)[0] | meta.vantage(None, args.reverse)[0]
    require(changes.keys() == reference.keys(), "Historical population drift")
    changes.update({cid: c for cid, c, _ in compass(args.reverse)})
    require(len(changes) == 596, "Missing cases")
    jobs = [(cid, c.base, c.head, c.inputs, reference.get(cid)) for cid, c in changes.items()]
    jobs.sort(key=lambda j: (-len(j[3]["tests"]), j[0]))
    with ProcessPoolExecutor(args.workers) as workers:
        inventory = dict(workers.map(compare, jobs))
    raw = serialize(inventory)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "equivalence.json").write_bytes(raw)
    if (DATA / "equivalence.json").exists():
        require(raw == (DATA / "equivalence.json").read_bytes(), "Changed inventory")
    print(os.getenv("PYTHONHASHSEED"), args.workers, args.reverse, digest(inventory))
    print(
        {
            k: sum(r.get(k, 0) for r in inventory.values())
            for k in ("tests", "collected", "hits", "steps_saved", "scans_saved")
        }
    )


if __name__ == "__main__":
    main()

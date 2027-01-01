"""Compare Relay with sealed development evidence. Never write a historical report."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from hashlib import sha256

from codeimpact.real_evaluate import require
from scripts import relay_decisions as decisions
from scripts import relay_inputs, relay_metrics
from scripts.relay_equivalence import DATA, OUT
from scripts.scope_study import serialize


def run(job):
    cid, (c, case, extra), target = job
    return cid, decisions.infer(c.base, c.head, c.inputs, case, c.former | extra, target=target)


def counts(rows):
    return dict(
        comparisons=dict(
            Counter(i["record"]["finding"] for r in rows for i in r["identities"].values())
        ),
        verified=sum(i["verified"] for r in rows for i in r["identities"].values()),
        avoided=sum(len(r["avoidance"]) for r in rows),
        receiver_cases=sum(bool(r["receiver"]["targets"]) for r in rows),
        deliveries=dict(Counter(p["adapter"] for r in rows for p in r["delivery"].values())),
    )


def evaluate(workers, reverse):
    batch, frames, groups = relay_inputs.development(reverse)
    addresses = relay_inputs.annotations()
    jobs = [
        (k, batch[k], relay_inputs.target(k, addresses)) for k in sorted(batch, reverse=reverse)
    ]
    with ProcessPoolExecutor(workers) if workers > 1 else nullcontext() as pool:
        cases = dict((pool.map if pool else map)(run, jobs))
    scores = {}
    inventory = {}
    for name, ids in groups.items():
        selected = {k: cases[k] for k in ids}
        inventory[name] = counts(selected.values())
        scores[name] = relay_metrics.compare(selected, frames)
        print(
            name,
            inventory[name],
            scores[name]["tables"]["unchanged"]["all"]["combined"]["counts"],
            flush=True,
        )
        require(
            not any(x["lost"] for x in scores[name]["changes"]["combined"]),
            "Incumbent displacement",
        )
    return dict(version="relay-v1", cases=cases, scores=scores, inventory=inventory)


def receipt(result):
    return dict(
        sha256=sha256(serialize(result)).hexdigest(),
        inventory=result["inventory"],
        unchanged={k: v["tables"]["unchanged"]["all"] for k, v in result["scores"].items()},
        targets=sha256((DATA / "targets.json").read_bytes()).hexdigest(),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 7), default=2)
    args = parser.parse_args()
    report = evaluate(args.workers, args.reverse)
    raw = serialize(report)
    claim = receipt(report)
    OUT.mkdir(parents=True, exist_ok=True)
    if (DATA / "receipt.json").is_file():
        require(serialize(claim) == (DATA / "receipt.json").read_bytes(), "Study receipt drift")
    if args.verify:
        require(raw == (OUT / "report.json").read_bytes(), "Replay drift")
    else:
        (OUT / "report.json").write_bytes(raw)
        (OUT / "receipt.json").write_bytes(serialize(claim))
    print(claim["sha256"])


if __name__ == "__main__":
    main()

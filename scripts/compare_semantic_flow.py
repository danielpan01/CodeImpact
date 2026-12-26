"""Select a single measured comparison or a single caller, including withheld paths."""

import argparse
import json
import os

from scripts import semantic_metrics as m
from scripts.evaluate_semantic_flow import load
from scripts.export_semantic_comparison import historical


def inputs(cid, case, arm):
    if arm in m.SUCCESSORS or arm == "receivers":
        return None
    stage, source = historical(cid, case, arm)
    return (stage, source["witnesses"], source["edges"]) if source else None


def detail(cid, case, arm, sid, pool, budget):
    order = m.score(case, arm, pool, "all")["picks"]
    rank = order.index(sid) + 1 if sid in order else None
    note = case["semantic"].get(sid)
    withheld = None
    stage = "semantic-flow-v1"
    if arm in m.SUCCESSORS or arm == "receivers":
        w = m.witness(case, arm, sid)
        if note and arm not in {"combined", "dependencies", note["kind"]}:
            note = None
        edges = case["edges"] if note else case["receiver_edges"]
        if not w:
            withheld = case["withheld"].get(sid) if note else case["receiver_withheld"].get(sid)
            edges = case["receiver_edges"]
    else:
        note = None
        data = inputs(cid, case, arm)
        stage, witnesses, edges = data or ("unavailable", {}, {})
        w = witnesses.get(sid)
    proof = w or withheld or {}
    links = proof.get("evidence_edges", [])
    return dict(
        engine=arm,
        rank=rank,
        in_budget=rank is not None and (budget == "all" or rank <= int(budget)),
        source=stage,
        witness=w,
        withheld=withheld,
        decision=note,
        edges={k: edges[k] for k in links if k in edges},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--explain", action="store_true")
    args = parser.parse_args()
    report = load()
    env = os.environ
    cid = env.get("CASE", "recv_number")
    if cid not in report["cases"]:
        parser.error("Unknown case")
    case = report["cases"][cid]
    ref = env.get("REFERENCE", "receivers")
    arm = env.get("CANDIDATE", "combined")
    pool = env.get("POOL", "unchanged")
    k = env.get("BUDGET", "all")
    if {ref, arm} - set(m.ARMS) or pool not in m.POOLS or k not in m.LIMITS:
        parser.error("Unknown reference, candidate, pool or budget")
    output = dict(
        version=1,
        case=cid,
        repository=case["repository"],
        population=case["population"],
        pool=pool,
        budget=k,
        review="draft",
        independent_review="pending",
        reference=ref,
        candidate=arm,
        revisions=case["revisions"],
    )
    if args.explain:
        sid = env.get("TEST", "tests/json5kit_test.py::test_json5_to_json")
        if sid not in case["labels"]:
            parser.error("Unknown test ID")
        if pool == "unchanged" and sid in case["direct"]:
            parser.error("Direct edit requires POOL=whole_head")
        output.update(
            test=sid,
            label=case["labels"][sid],
            comparison=[detail(cid, case, name, sid, pool, k) for name in (ref, arm)],
        )
    else:
        output.update(
            scores={name: m.score(case, name, pool, k) for name in (ref, arm)},
            comparison=m.compare(case, ref, arm, pool, k),
        )
    print(json.dumps(output, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

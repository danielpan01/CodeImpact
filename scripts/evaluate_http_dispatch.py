"""Replay pinned, source-only HTTP comparisons. Never update the first measurement."""

import argparse
import hashlib
import json

from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_impact as costs
from scripts import evaluate_annotation_impact as audit
from scripts import http_screen, impact_metrics, impact_protocol, impact_replay
from scripts.impact_audit import DATA, ROOT, first, transfer
from scripts.transfer_reference import checked, serialize

FREEZE = "c4467bf486e4106cf0b01236d3d0b8560d6063ff1d7d60d4fcce313f218ed049"
B_FREEZE = "bf8456d18079452570457d2c46ab62f512a69e9a0f63f64906daed32d17e06dd"
B_FIRST = "25f58350d49689659020a949edfb4d6296c3482be5a6b18daab693a1a7dcc399"
RESOURCES = "052e6978d8f87bf3af92b226ab6232e1ff2c902722a8e9406b77f591dc878a77"
FIRST = "86287ad00c7bd81b5b1ef3bd5934604dc9134625d365adb9c2f2d25e5999905a"


def resources(cases):
    trials = json.loads(checked(DATA, "resources.json", RESOURCES))
    assessment = costs.assess(trials["cases"])
    require(trials["seed"] == 11 and assessment == trials["results"], "Resource decision drift")
    originals = first()["cases"]
    for cid, row in trials["cases"].items():
        if cid == "traitlets":
            reference = audit.check_inputs()["traitlets"]
            expected = {k: dict(report=reference) for k in costs.ARMS}
            from scripts import evaluate_real_inherited_members as large
            from scripts.http_dispatch import Experiment

            pair, opts = large.inputs()[:2]
            engine = Experiment({})
            engine.analyze(pair, **opts)
            engine.validate()
            expected["combined"]["experimental"] = canonical_hash(
                [engine.order, engine.setup, engine.response, engine.ledger]
            )
        else:
            expected = {
                k: dict(report=impact_replay.arm(originals[cid], k)["report_sha256"])
                for k in impact_metrics.REFERENCES
            }
            case = cases[cid]
            expected["combined"] = dict(
                report=case["report_sha256"]["combined"],
                experimental=canonical_hash(
                    [case["orders"]["combined"], case["setup"], case["response"], case["ledger"]]
                ),
            )
        require(row["hashes"] == expected, "Resource output drift " + cid)
    return assessment


def assemble(development, b):
    require(serialize(b) == checked(DATA, "stage-b-first.json", B_FIRST), "Holdout changed")
    cases = {}
    for group in [*development, b["cases"]]:
        require(not cases.keys() & group.keys(), "Duplicate case across populations")
        cases.update(group)
    results = resources(cases)
    return dict(
        version=1,
        review="draft",
        freeze_sha256=FREEZE,
        resources_sha256=RESOURCES,
        first_sha256=dict(transfer=transfer.FIRST, a=impact_replay.A_FIRST, b=B_FIRST),
        search=dict(a=http_screen.verify("a"), b=b["search"]),
        resources=results,
        cases=cases,
        totals=impact_metrics.aggregate(cases),
        decision=impact_metrics.decision(cases, results),
    )


def measure(*, reverse=False, cold=False):
    holdout = impact_protocol.blind(FREEZE, B_FREEZE, reverse=reverse)
    development = [
        impact_replay.annotated(group, reverse=reverse, cold=cold)
        for group in ("history", "controls", "a")
    ]
    return assemble(development, holdout)


def replay(**opts):
    expected = checked(DATA, "first-result.json", FIRST)
    report = measure(**opts)
    require(serialize(report) == expected, "HTTP dispatch result drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument(
        "--cold", action="store_true", help="Reanalyze all historical references too"
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Compare in memory without writing under reports/",
    )
    flags = parser.parse_args()
    report = replay(reverse=flags.reverse, cold=flags.cold)
    raw = serialize(report)
    if not flags.verify_only:
        output = ROOT / "reports/http-dispatch-v1.json"
        output.parent.mkdir(exist_ok=True)
        output.write_bytes(raw)
        require(output.read_bytes() == raw, "Written report changed")
    print(len(report["cases"]), "cases", hashlib.sha256(raw).hexdigest())
    print(report["decision"]["blockers"] or "Eligible for integration review")

"""Offline comparison on authenticated Relay inputs, with no new labels."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict

from codeimpact.real_evaluate import require
from scripts import (
    compass_metrics as cm,
)
from scripts import (
    evaluate_metaclass_flow as meta,
)
from scripts import (
    operation_arms,
    relay_inputs,
    vantage_arms,
    wsgi_delivery,
    wsgi_recheck,
)
from scripts import (
    relay_equivalence as relay,
)
from scripts import (
    relay_prospective as panel,
)
from scripts.operation_record import digest
from scripts.scope_study import checked, serialize
from scripts.wsgi_sources import VERSION

ROOT = relay.ROOT
DATA = ROOT / "datasets" / VERSION
OUT = ROOT / "reports" / VERSION


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def prospective(reverse=False):
    sealed = json.loads(panel.RECEIPT.read_bytes())
    frames = panel.inputs()
    require(
        sha(serialize(panel.manifest())) == sealed["freeze"] == sha(panel.FREEZE.read_bytes()),
        "Relay freeze",
    )
    require(
        set(sealed["first"]) == {k + ".json" for k in frames} and len(frames) == 20, "Panel drift"
    )
    batch = {}
    for key in sorted(frames):
        name = key + ".json"
        raw = vantage_arms.source(panel.screen.blind_pack(key)["case"])
        require(
            (panel.FIRST / (key + ".started")).read_bytes()
            == serialize(dict(freeze=sealed["freeze"], source=sha(serialize(raw)))),
            "Changed prediction inputs",
        )
        answer = json.loads(checked(panel.FIRST, name, sealed["first"][name]))["answer"]
        parent = answer["parent"]
        trail = parent["baseline"]["trail"][vantage_arms.OPERATION]
        source = trail["source"]
        inputs = dict(
            tests=source["tests"],
            direct=source["direct"],
            parent=source["order"],
            withdrawn=trail["withdrawn"],
            settings={
                s: operation_arms.captured(raw[s], raw["capture"], s) for s in operation_arms.SIDES
            },
        )
        a, b = (dict(sorted(raw[s].items(), reverse=reverse)) for s in operation_arms.SIDES)
        claims = meta.journal(trail) | parent["metaclass"].get("claims", {})
        require(parent["decisions"] == answer["relay"]["prior"], "Detached parent")
        batch[key] = a, b, inputs, answer["relay"], claims
    return batch, frames


def all_cases(reverse):
    batch, frames, groups = relay_inputs.development(reverse)
    seal = json.loads((relay.DATA / "receipt.json").read_bytes())
    previous = json.loads(checked(relay.OUT, "report.json", seal["sha256"]))["cases"]
    require(previous.keys() == batch.keys(), "History drift")
    items = {}
    for cid, (c, case, _) in batch.items():
        require(previous[cid]["prior"] == case, "Compass mismatch")
        items[cid] = c.base, c.head, c.inputs, previous[cid]
        frames[cid].setdefault("direct", previous[cid]["prior"]["direct"])
    fresh, notes = prospective(reverse)
    require(not set(fresh) & items.keys(), "Duplicate case")
    items.update({k: v[:4] for k, v in fresh.items()})
    groups["panel"] = sorted(fresh)
    return items, frames | notes, groups


def validate(a, b, inputs, previous, result):
    """Reconstruct the permitted set and order separately from the arm builder."""
    require(previous["sources"] == [digest(a), digest(b)], "Source mismatch")
    prior = previous["prior"]
    incumbent = previous["orders"]["combined"]
    blocked = (
        set(incumbent)
        | set(inputs["direct"])
        | set(inputs["withdrawn"])
        | set(inputs["parent"])
        | set(prior["vetos"])
    )
    candidates = set(prior["discovered"]).intersection(inputs["tests"]) - blocked
    proofs = result["proofs"]
    require(
        proofs.keys() <= candidates
        and candidates - proofs.keys() == result["refusals"].keys()
        and result["order"] == incumbent + sorted(proofs),
        "Withdrawal, duplicate or prior veto",
    )
    if proofs:
        checks = wsgi_recheck.audit(a, b, inputs["settings"], proofs)
        require(
            checks.keys() == proofs.keys() and all(x is True for x in checks.values()),
            "Invalid WSGI proof",
        )


def compare(items):
    decisions = {}
    for k, (a, b, inputs, previous) in items.items():
        result = wsgi_delivery.extend(a, b, inputs, previous)
        empty = wsgi_delivery.extend(a, b, inputs, previous, enabled=False)
        orders = previous["orders"]
        require(empty == dict(order=orders["combined"], proofs={}, refusals={}), "Disabled drift")
        validate(a, b, inputs, previous, result)
        omitted = (
            set(previous["prior"]["discovered"]) - set(result["order"]) - result["refusals"].keys()
        )
        exclusions = {
            "direct": set(inputs["direct"]),
            "earlier withdrawal": set(inputs["withdrawn"]),
            "protected by parent": set(inputs["parent"]),
            "prior veto": set(previous["prior"]["vetos"]),
            "outside inherited input": omitted - set(inputs["tests"]),
        }
        decisions[k] = dict(
            orders=dict(
                shipped=orders["shipped"],
                compass=orders["compass"],
                relay=orders["combined"],
                disabled=empty["order"],
                enabled=result["order"],
            ),
            proofs=result["proofs"],
            refusals=result["refusals"],
            excluded={
                sid: [reason for reason, ids in exclusions.items() if sid in ids]
                for sid in sorted(omitted)
            },
            sources=previous["sources"],
        )
    return decisions


def rows(case, info):
    labels = info["labels"]["first"]

    def misses(order):
        selected = set(order)
        return sorted(s for s in labels if labels[s] == "affected" and s not in selected)

    return case | dict(
        project=info["family"],
        direct=sorted(info["direct"]),
        labels=labels,
        missed={arm: misses(order) for arm, order in case["orders"].items()},
        added={s: labels[s] for s in case["proofs"]},
        lost=sorted(set(case["orders"]["relay"]) - set(case["orders"]["enabled"])),
    )


def score(keys, items, frames, decisions, draft="first"):
    """Per-project and pooled micro rates. Cut after filtering, within each change."""
    projects = defaultdict(lambda: defaultdict(Counter))
    totals = defaultdict(Counter)
    for key in keys:
        choice = decisions[key]
        old = items[key][3]
        case = old["prior"] | dict(labels=frames[key]["labels"][draft])
        require(
            set(case["labels"]) == set(case["discovered"])
            and set(case["direct"]) == set(frames[key]["direct"]),
            "Unaligned labels",
        )
        for pool in ("whole", "unchanged"):
            for arm, order in choice["orders"].items():
                additions = (
                    set(old["delivery"]) if arm in ("relay", "enabled", "disabled") else set()
                )
                if arm == "enabled":
                    additions.update(choice["proofs"])
                view = case | dict(proofs=set(case["proofs"]) | additions)
                for limit in cm.CUTS:
                    tag = f"{pool}/{limit or 'all'}/{arm}"
                    count = cm.count(
                        view, order, pool, limit, "shipped" if arm == "shipped" else "combined"
                    )
                    projects[frames[key]["family"]][tag].update(count)
                    totals[tag].update(count)

    def rates(group):
        return {key: dict(counts=dict(v), rates=cm.rates(v)) for key, v in group.items()}

    return dict(pooled=rates(totals), projects={p: rates(v) for p, v in projects.items()})


def evaluate(reverse):
    items, frames, groups = all_cases(reverse)
    decisions = compare(items)
    cases = {k: rows(x, frames[k]) for k, x in decisions.items()}
    scores = {k: score(ids, items, frames, decisions) for k, ids in groups.items()}
    ids = groups["panel"]
    scores["alternate"] = score(ids, items, frames, decisions, "second")
    scores["web"] = score(
        [k for k in ids if frames[k]["stratum"] == "relay-web"], items, frames, decisions
    )
    for name, summary in scores.items():
        print(name, summary["pooled"]["unchanged/all/enabled"]["counts"])
    return dict(version=VERSION, groups=groups, cases=cases, scores=scores)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--case", help="Read one full case from the authenticated comparison")
    args = parser.parse_args()
    receipt = DATA / "receipt.json"
    if args.case:
        report = json.loads(checked(OUT, "report.json", json.loads(receipt.read_bytes())["sha256"]))
        print(json.dumps(report["cases"][args.case], indent=2))
        return
    report = evaluate(args.reverse)
    raw = serialize(report)
    changes = {k: v["added"] for k, v in report["cases"].items() if v["added"]}
    pin = serialize(dict(version=VERSION, sha256=sha(raw), changes=changes))
    if receipt.exists() or args.verify:
        require(pin == receipt.read_bytes(), "Comparison drift")
    if args.verify:
        require(raw == (OUT / "report.json").read_bytes(), "Reconstruction drift")
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "report.json").write_bytes(raw)
        (OUT / "receipt.json").write_bytes(pin)
    print(pin.decode())


if __name__ == "__main__":
    main()

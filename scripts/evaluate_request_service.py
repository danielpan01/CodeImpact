"""All 616 archived changes. Authenticated parents and source-only additions."""

import argparse
import json
from collections import Counter, defaultdict

from codeimpact.real_evaluate import require
from scripts import compass_metrics as metrics
from scripts import evaluate_wsgi as parent
from scripts import request_service as service
from scripts import request_service_check as checker
from scripts.operation_record import digest
from scripts.request_service_syntax import VERSION, screen
from scripts.scope_study import checked, serialize

ROOT = parent.ROOT
DATA = ROOT / "datasets" / VERSION
OUT = ROOT / "reports" / VERSION
ARMS = ("shipped", "compass", "relay", "wsgi", "disabled", "enabled")


def authenticated(*, full=False):
    pin = json.loads((parent.DATA / "receipt.json").read_bytes())
    report = json.loads(checked(parent.OUT, "report.json", pin["sha256"]))
    return report if full else report["cases"]


def validate(a, b, inputs, relay, old, new):
    """Rebuild the allowed set independently and veto any change to an incumbent."""
    prior = relay["prior"]
    before = old["orders"]["enabled"]
    require(old["sources"] == relay["sources"] == [digest(a), digest(b)], "snapshot identity")
    require(before == relay["orders"]["combined"] + sorted(old["proofs"]), "detached WSGI parent")
    blocked = (
        set(before)
        | set(prior["direct"])
        | set(inputs["direct"])
        | set(inputs["parent"])
        | set(inputs["withdrawn"])
        | prior["vetos"].keys()
    )
    eligible = set(inputs["tests"]).intersection(prior["discovered"]) - blocked
    proofs = new["proofs"]
    require(
        old["refusals"].keys() == eligible
        and proofs.keys() <= eligible
        and eligible - proofs.keys() == new["refusals"].keys()
        and new["order"] == before + sorted(proofs),
        "parent order, prior veto or unaccounted candidate",
    )
    if proofs:
        verdict = checker.audit(a, b, inputs["settings"], proofs)
        require(
            verdict.keys() == proofs.keys() and all(v is True for v in verdict.values()),
            "unverified proposal",
        )


def compare(items, old):
    require(items.keys() == old.keys(), "case mismatch")
    decisions = {}
    for k, (a, b, inputs, relay) in items.items():
        prior = old[k]
        before = prior["orders"]["enabled"]
        args = (a, b, inputs["settings"], before, prior["refusals"])
        disabled = service.extend(*args, enabled=False)
        enabled = service.extend(*args)
        require(disabled == dict(order=before, proofs={}, refusals={}), "disabled arm drift")
        validate(a, b, inputs, relay, prior, enabled)
        orders = {name: prior["orders"][name] for name in ARMS[:3]}
        orders.update(wsgi=before, disabled=disabled["order"], enabled=enabled["order"])
        decisions[k] = dict(
            sources=prior["sources"],
            orders=orders,
            proofs=enabled["proofs"],
            refusals=enabled["refusals"],
            protected=prior["excluded"],
            parent=digest(prior),
        )
    return decisions


def classification(previous, old, row, arm):
    p = previous["prior"]
    shipped = arm == "shipped"
    kinds = p["shipped_kinds"] if shipped else p["kinds"]
    conditional = set() if shipped else set(p["proofs"])
    if arm not in {"shipped", "compass"}:
        conditional.update(previous["delivery"])
    if arm in {"wsgi", "disabled", "enabled"}:
        conditional.update(old["proofs"])
    if arm == "enabled":
        conditional.update(row["proofs"])

    def kind(sid):
        if sid in p["direct"]:
            return "direct"
        if sid in conditional:
            return "conditional"
        if not shipped and sid in p["reach"]:
            return p["reach"][sid]
        label = kinds.get(sid, "other")
        return "prior conditional" if label == "conditional" else label

    return {sid: kind(sid) for sid in row["orders"][arm]}


def classify(row, info, previous, old):
    labels = info["labels"]["first"]
    require(labels == old["labels"] and set(info["direct"]) == set(old["direct"]), "changed draft")
    result = parent.rows(row, info)
    result["lost"] = sorted(set(row["orders"]["wsgi"]) - set(row["orders"]["enabled"]))
    result["reviews"] = info["labels"]
    result["evidence"] = {a: classification(previous, old, row, a) for a in ARMS}
    return result


def score(cases, ids, draft):
    project = defaultdict(lambda: defaultdict(Counter))
    totals = defaultdict(Counter)
    for cid in ids:
        row = cases[cid]
        labels = row["reviews"][draft]
        require(
            labels.keys() == row["labels"].keys() and set(labels.values()) <= metrics.LABELS,
            "unclassified inventory",
        )
        for pop in ("whole", "unchanged", "edited"):
            pool = metrics.pool(dict(direct=row["direct"], labels=labels), pop)
            all_counts = Counter(labels[x] for x in pool)
            for arm, order in row["orders"].items():
                require(
                    len(order) == len(set(order)) and set(order) <= labels.keys(), "invalid queue"
                )
                eligible = [s for s in order if s in pool]
                for cut in metrics.CUTS:
                    picks = eligible[:cut]
                    hits = Counter(labels[s] for s in picks)
                    reasons = Counter(row["evidence"][arm][s] for s in picks)
                    known = sum(reasons[k] for k in ("confirmed", "conditional", "direct"))
                    counts = Counter(
                        cases=1,
                        tests=len(pool),
                        capacity=min(len(pool), cut or len(pool)),
                        selected=len(picks),
                        tp=hits["affected"],
                        fp=hits["unaffected"],
                        tn=all_counts["unaffected"] - hits["unaffected"],
                        fn=all_counts["affected"] - hits["affected"],
                        uncertain=hits["uncertain"],
                        disputed=all_counts["uncertain"],
                        unclassified=hits["unclassified"],
                        unknown=all_counts["unclassified"],
                        certified=known,
                        direct=reasons["direct"],
                        resolved=reasons["resolved"],
                        confirmed=reasons["confirmed"],
                        conditional=reasons["conditional"],
                        fallback=reasons["conservative"],
                        other=len(picks) - known - reasons["resolved"] - reasons["conservative"],
                    )
                    tag = f"{pop}/{cut or 'all'}/{arm}"
                    totals[tag].update(counts)
                    project[row["project"]][tag].update(counts)

    def table(values):
        return {key: dict(counts=dict(n), rates=metrics.rates(n)) for key, n in values.items()}

    return dict(pooled=table(totals), projects={k: table(v) for k, v in project.items()})


def evaluate(reverse):
    items, frames, groups = parent.all_cases(reverse)
    # Finish eligibility inventory before any new recommendation.
    eligible = [k for k, (a, b, _, _) in items.items() if screen(a, b) is None]
    reference = authenticated(full=True)
    old = reference["cases"]
    decisions = compare(items, old)
    cases = {k: classify(row, frames[k], items[k][3], old[k]) for k, row in decisions.items()}
    groups["web"] = [k for k in groups["panel"] if frames[k]["stratum"] == "relay-web"]
    groups["historical"] = sorted(set(items) - set(groups["panel"]))
    scores = {k: score(cases, ids, "first") for k, ids in groups.items()}
    scores["alternate"] = score(cases, groups["panel"], "second")
    # Distinguish an old reason tag from a separately certified operation.
    for name, prior in reference["scores"].items():
        current = scores[name]
        require(prior["projects"].keys() == current["projects"].keys(), "project accounting")
        pairs = [(prior["pooled"], current["pooled"])]
        pairs.extend((v, current["projects"][k]) for k, v in prior["projects"].items())
        for left, right in pairs:
            for tag, row in left.items():
                new_tag = tag.replace("/enabled", "/wsgi").replace("/disabled", "/relay")
                counts = right[new_tag]["counts"]
                require(
                    all(counts[k] == v for k, v in row["counts"].items()), "historical count drift"
                )
    for name, summary in scores.items():
        print(name, summary["pooled"]["unchanged/all/enabled"]["counts"])
    return dict(
        version=VERSION, groups=groups, screened=sorted(eligible), cases=cases, scores=scores
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--case")
    args = parser.parse_args()
    receipt = DATA / "receipt.json"
    if args.case:
        pin = json.loads(receipt.read_bytes())
        row = json.loads(checked(OUT, "report.json", pin["sha256"]))["cases"][args.case]
        print(json.dumps(row, indent=2))
        return
    report = evaluate(args.reverse)
    raw = serialize(report)
    added = {k: v["added"] for k, v in report["cases"].items() if v["added"]}
    pin = serialize(
        dict(version=VERSION, sha256=parent.sha(raw), screened=report["screened"], added=added)
    )
    if receipt.exists() or args.verify:
        require(receipt.read_bytes() == pin, "receipt mismatch")
    if args.verify:
        require((OUT / "report.json").read_bytes() == raw, "different reconstruction")
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "report.json").write_bytes(raw)
        (OUT / "receipt.json").write_bytes(pin)
    print(pin.decode())


if __name__ == "__main__":
    main()

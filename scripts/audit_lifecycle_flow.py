"""Reconcile each budget, including unfavourable comparisons. No prediction code."""

from collections import Counter, defaultdict
from itertools import product
from statistics import mean

from scripts import lifecycle_metrics as m
from scripts.audit_semantic_flow import projects
from scripts.evaluate_lifecycle_flow import load
from scripts.lifecycle_inventory import DISPUTE, inventory
from scripts.lifecycle_receipt import sha
from scripts.scope_study import ROOT, serialize


def summarized(rows):
    result = m.prior.aggregate(rows)
    result["reduction"] = m.prior.ratio(result["eligible"] - result["selected"], result["eligible"])
    return result


def sensitivity(repos):
    counts = {repo: Counter({k: row[k] for k in m.prior.COUNTS}) for repo, row in repos.items()}
    total = Counter()
    for row in counts.values():
        total.update(row)
    macro = {}
    for key in ("precision", "recall", "f1"):
        sample = [r[key] if key == "f1" else r[key]["value"] for r in repos.values()]
        valid = [x for x in sample if x is not None]
        macro[key] = dict(defined=len(valid), value=mean(valid) if valid else None)
    return dict(
        repository_macro=macro,
        omit={name: m.prior.measures(total - row) for name, row in counts.items()},
    )


def panels(cases):
    groups = defaultdict(list)
    for cid, c in sorted(cases.items()):
        fresh = c["population"] in m.prior.FRESH
        if fresh:
            groups["fresh"].append(cid)
            groups[c["population"]].append(cid)
        else:
            groups["development"].append(cid)
            old = c["population"].startswith("semantic-")
            groups["previous18" if old else "previous408"].append(cid)
            if cid != "sem_collection":
                groups["excluding_plugin"].append(cid)
                if old:
                    groups["other17"].append(cid)
    return groups


def metrics(cases):
    cases = projects(cases)
    groups = panels(cases)
    tables = {}
    by_repo = {}
    paired = {}
    for pool, k in product(m.POOLS, m.LIMITS):
        key = pool + "/" + k
        rows = {}
        for cid, c in cases.items():
            rows[cid] = {}
            for arm in m.ARMS:
                rows[cid][arm] = m.score(c, arm, pool, k)
        for group, cids in groups.items():
            table = tables.setdefault(group, {}).setdefault(key, {})
            for arm in m.ARMS:
                values = [rows[cid][arm] for cid in cids]
                table[arm] = summarized(values)
                if group in ("fresh", "development") and arm in m.PRIMARY:
                    bucket = defaultdict(list)
                    for cid in cids:
                        if cases[cid]["population"] in {
                            "authored",
                            "derived",
                            "control",
                            "response-control",
                        }:
                            continue
                        bucket[cases[cid]["repository"]].append(rows[cid][arm])
                    repos = {repo: summarized(v) for repo, v in bucket.items()}
                    by_repo.setdefault(group, {}).setdefault(key, {})[arm] = repos
                    paired.setdefault(group, {}).setdefault(key, {})[arm] = sensitivity(repos)
    return dict(groups=dict(groups), tables=tables, repositories=by_repo, sensitivity=paired)


def deltas(cases):
    result = {}
    pairs = [(a, "combined") for a in m.REFERENCES] + [
        ("semantic", a) for a in m.SUCCESSORS if a != "combined"
    ]
    for cid, c in sorted(cases.items()):
        for ref, arm in pairs:
            if c["orders"][ref] == c["orders"][arm] and all(
                m.category(c, ref, s) == m.category(c, arm, s) for s in c["orders"][arm]
            ):
                continue
            for pool, k in product(m.POOLS, m.LIMITS):
                row = m.compare(c, ref, arm, pool, k)
                if any(row[v] for v in ("entered", "removed", "displaced", "moved", "evidence")):
                    row["classifications"] = {
                        s: c["labels"][s]
                        for v in ("entered", "removed", "displaced")
                        for s in row[v]
                    }
                    result.setdefault(cid, {}).setdefault(ref + "/" + arm, {})[pool + "/" + k] = row
    return result


def audit(cases):
    analysis = metrics(cases)
    old = {k: c["prior"] for k, c in cases.items() if c["population"] not in m.prior.FRESH}
    affected = {}
    for name in ("unaffected", "uncertain", "affected"):
        c = cases["sem_head"]
        variant = c | dict(labels=c["labels"] | {DISPUTE: name})
        affected[name] = {
            k: m.score(variant, k, "unchanged", "all") for k in ("semantic", "combined")
        }
    analysis["sensitivity_iterable"] = affected
    return {"audit": analysis, "inventory": inventory(old, cases), "deltas": deltas(cases)}


def main():
    report = load()
    folder = ROOT / "reports"
    folder.mkdir(exist_ok=True)
    for name, value in audit(report["cases"]).items():
        blob = serialize(value)
        (folder / ("lifecycle-flow-" + name + "-v1.json")).write_bytes(blob)
        print(name, sha(blob))
        if name == "audit":
            for group, table in value["tables"].items():
                for arm in m.PRIMARY:
                    x = table["unchanged/all"][arm]
                    print(
                        group, arm, *(x[k] for k in ("tp", "fp", "fn", "tn", "uncertain_selected"))
                    )
    print("Eligible for review", report["decision"]["eligible_for_review"])


if __name__ == "__main__":
    main()

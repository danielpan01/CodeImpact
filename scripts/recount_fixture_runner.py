"""Independently recount the materialized runner comparison without inference or score()."""

import json
from collections import Counter, defaultdict
from itertools import product

from codeimpact.real_evaluate import require
from scripts.scope_study import ROOT, checked


def count(case, order, pool, budget):
    labels = case["labels"]
    require(len(order) == len(set(order)) and set(order) <= labels.keys(), "Invalid selection")
    population = labels.keys() - (set(case["direct"]) if pool == "unchanged" else set())
    ranked = [x for x in order if x in population]
    selected = set(ranked if budget == "all" else ranked[: int(budget)])
    picked = Counter(labels[s] for s in selected)
    others = Counter(labels[s] for s in population - selected)
    missing = sorted(s for s in population - selected if labels[s] == "affected")
    return dict(
        cases=1,
        eligible=len(population),
        selected=len(selected),
        tp=picked["affected"],
        fp=picked["unaffected"],
        fn=len(missing),
        tn=others["unaffected"],
        uncertain_selected=picked["uncertain"],
        unclassified_selected=picked["unclassified"],
    ), missing


def audit(report, baseline, meridian):
    rows = defaultdict(Counter)
    require(
        report["cases"].keys() == baseline["cases"].keys() == meridian["cases"].keys(),
        "Mismatched cases",
    )
    for cid, case in meridian["cases"].items():
        previous = baseline["cases"][cid]
        record = report["cases"][cid]
        old = previous["retained"] + sorted(previous["added"])
        new = old + sorted(record["added"])
        require(
            record["retained"] == old
            and not record["withdrawn"]
            and record["claims"].keys() == record["added"].keys()
            and all(
                set(pair) == {"base", "head"}
                and pair["head"]["test"] == pair["base"]["test"] == sid
                and case["labels"][sid] == record["added"][sid]
                for sid, pair in record["claims"].items()
            ),
            "Unowned change",
        )
        groups = ["history", "project/" + case["repository"]]
        if cid in meridian["fresh"]:
            groups.append("previous_panel")
        for pool, cut in product(("whole_head", "unchanged"), ("1", "3", "5", "10", "all")):
            for arm, order in (("before", old), ("after", new)):
                amounts, missing = count(case, order, pool, cut)
                if cut == "all":
                    source = record if arm == "after" else previous
                    require(missing == sorted(source["remaining"][pool]), "Miss inventory mismatch")
                for group in groups:
                    rows[group, pool, cut, arm].update(amounts)
    require(len(rows) == 20 * len(report["totals"]), "Unexpected groups")
    for (group, pool, cut, arm), n in rows.items():
        saved = report["totals"][group][pool][cut][arm]
        require(all(saved[k] == v for k, v in n.items()), "Count drift")
        tp = n["tp"]
        for metric, den in (("precision", tp + n["fp"]), ("recall", tp + n["fn"])):
            require(
                saved[metric]
                == dict(numerator=tp, denominator=den, value=tp / den if den else None),
                "Ratio drift",
            )
        defined = (tp + n["fp"]) and (tp + n["fn"])
        f1 = 2 * tp / (2 * tp + n["fp"] + n["fn"]) if defined else None
        require(f1 == saved["f1"], "F1 drift")
    return len(rows)


def main():
    from scripts.evaluate_fixture_runner import DATA, OUTPUT, PARENT_PIN
    from scripts.verify_meridian import PIN

    datasets = ROOT / "datasets"
    receipt = json.loads((DATA / "receipt.json").read_bytes())
    parent = json.loads(checked(datasets / "logging-delivery-v1", "receipt.json", PARENT_PIN))
    require(receipt["parent"] == parent["sha256"], "Detached parent")
    report = json.loads(checked(OUTPUT.parent, OUTPUT.name, receipt["sha256"]))
    baseline = json.loads(checked(OUTPUT.parent, "logging-delivery-v1.json", parent["sha256"]))
    pins = json.loads(checked(datasets / "meridian-v1", "pins.json", PIN))
    original = json.loads(checked(OUTPUT.parent / "meridian-v1", "report.json", pins["report"]))
    print("Recounted", audit(report, baseline, original), "rows across both engines")


if __name__ == "__main__":
    main()

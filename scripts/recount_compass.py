"""Second accounting pass. Read only identities, orders and independent judgments."""

import argparse
import json
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts.scope_study import checked

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets" / "compass-v1"
OUT = ROOT / "reports" / "compass"


def compare(cases, labels, tables):
    """Reconstruct the confusion matrices by set difference, without score helpers."""
    total = 0
    for population, cuts in tables.items():
        for budget, arms in cuts.items():
            counts = {a: Counter() for a in arms}
            for cid, case in cases.items():
                known = labels[cid]
                require(set(known) == set(case["discovered"]), "Incomplete judgment coverage")
                universe = set(known)
                direct = set(case["direct"])
                if population == "edited":
                    universe.intersection_update(direct)
                if population == "unchanged":
                    universe.difference_update(direct)
                yes = {s for s in universe if known[s] == "affected"}
                no = {s for s in universe if known[s] == "unaffected"}
                maybe = {s for s in universe if known[s] == "uncertain"}
                size = len(universe) if budget == "all" else int(budget)
                orders = case["orders"] | dict(all=sorted(known), edited=sorted(direct))
                require(orders.keys() == arms.keys(), "Missing comparison")
                for arm, order in orders.items():
                    require(
                        set(order) <= known.keys() and len(order) == len(set(order)),
                        "Invalid order",
                    )
                    on = set([s for s in order if s in universe][:size])
                    counts[arm].update(
                        dict(
                            tp=len(yes & on),
                            fp=len(no & on),
                            fn=len(yes - on),
                            tn=len(no - on),
                            uncertain=len(maybe & on),
                            unclassified=len(on - yes - no - maybe),
                            tests=len(universe),
                            selected=len(on),
                            capacity=min(size, len(universe)),
                        )
                    )
            for arm, r in counts.items():
                row = arms[arm]
                require(r.items() <= row["counts"].items(), "Counts do not repeat")
                p = r["tp"] + r["fp"]
                a = r["tp"] + r["fn"]
                for key, den, num in (
                    ("precision", p, r["tp"]),
                    ("recall", a, r["tp"]),
                    ("f1", p + a if p and a else 0, 2 * r["tp"]),
                ):
                    require(row["micro"][key] == (num / den if den else None), "Rate drift")
                total += 1
    return total


def development():
    from scripts.recount_cross_file_state import archive

    known, _ = archive()
    receipt = json.loads((DATA / "receipt.json").read_bytes())
    for path, sha in receipt["files"].items():
        checked(DATA, path, sha)
    report = json.loads(checked(OUT, "report.json", receipt["sha256"]))
    require(report["cases"].keys() == known.keys(), "Population mismatch")
    total = 0
    for key, result in report["scores"].items():
        subset = {
            cid: r
            for cid, r in report["cases"].items()
            if (
                cid.startswith("meridian_")
                if key == "panel"
                else known[cid]["population"] == key.split("-")[0]
            )
        }
        labels = {
            cid: known[cid]["labels"]["second" if key.endswith("-second") else "first"]
            for cid in subset
        }
        total += compare(subset, labels, result["tables"])
        print(key, len(subset))
    inventory = [json.loads(line) for line in (DATA / "inventory.jsonl").read_bytes().splitlines()]
    expected = set()
    for cid, c in report["cases"].items():
        original = c["orders"]["isolated"]
        replacement = c["orders"]["combined"]
        removed = set(original) - set(replacement)
        added = set(replacement) - set(original)
        require(added == set(c["proofs"]), "Additions detached")
        require(
            removed <= c["vetos"].keys() and not removed.intersection(c["direct"]),
            "Unauthorized subtraction",
        )
        for sid in removed:
            record = c["vetos"][sid]
            require(
                record["accepted"] is True and record["record"] and not record["reason"],
                "Unverified veto",
            )
        for sid, label in known[cid]["labels"]["first"].items():
            if sid in c["direct"]:
                continue
            if sid in original and label == "unaffected":
                expected.add((cid, sid, "FP"))
            if sid not in original and label == "affected":
                expected.add((cid, sid, "FN"))
    require(
        {(e["case"], e["test"], e["problem"]) for e in inventory} == expected
        and len(expected) == len(inventory),
        "Inventory drift",
    )
    print("recounted", total, "tables and", len(expected), "errors")


def prospective():
    from scripts.compass_fresh import DATA as study
    from scripts.compass_fresh import materials

    receipt = json.loads((study / "receipt.json").read_bytes())
    scores = json.loads(checked(OUT, "fresh.json", receipt["scores"]))
    frames = materials()
    seen = {
        name[:-5]: json.loads(checked(study / "first", name, sha))
        for name, sha in receipt["first"].items()
    }
    require(frames.keys() == seen.keys(), "Fresh population drift")
    total = 0
    for key, by_draft in scores["scores"].items():
        cases = {
            k: r["answer"]["decisions"]
            for k, r in seen.items()
            if "answer" in r and key in ("both", frames[k]["stratum"])
        }
        for draft, result in by_draft.items():
            total += compare(
                cases, {k: frames[k]["labels"][draft] for k in cases}, result["tables"]
            )
    print("recounted", total, "prospective tables")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fresh", action="store_true")
    if parser.parse_args().fresh:
        prospective()
    else:
        development()

"""Inspect one draft comparison, an operation proof or the first blocking fact."""

import argparse
import json
import os

from codeimpact.real_evaluate import require
from scripts import batch_metrics
from scripts.compare_scope import fraction, location


def inspect_case(case, reference, candidate, pool, k, test=None):
    require(reference in batch_metrics.REFERENCES, "Unknown reference")
    require(candidate in batch_metrics.SLICES, "Unknown candidate")
    require(pool in batch_metrics.POOLS and k in batch_metrics.LIMITS, "Bad pool or budget")
    table = batch_metrics.table(case, pool, k)
    change = table["comparisons"][reference + "-" + candidate]
    scores = {name: table["scores"][name] for name in (reference, candidate)}
    result = dict(
        review="draft",
        pool=pool,
        budget=k,
        scores=scores,
        arms=[reference, candidate],
        change=change,
        rows={},
    )
    ranks = {}
    for arm in scores:
        order = [s for s in case["orders"][arm] if pool == "whole_head" or s not in case["direct"]]
        ranks[arm] = {s: i for i, s in enumerate(order, 1)}
    for sid, label in sorted(case["labels"].items()):
        if pool == "unchanged" and sid in case["direct"]:
            continue
        result["rows"][sid] = dict(
            label=label,
            ranks=[ranks[a].get(sid) for a in scores],
            selected=[sid in scores[a]["picks"] for a in scores],
        )
    if not test:
        return result
    require(test in result["rows"], "Unknown test in this pool. Use POOL=whole_head for edits.")
    selected = test in ranks[candidate]
    entry = case["added"].get(test) or case["prior_added"].get(test)
    proof = entry if selected else None
    batch = case["ledger"].get(test)
    witness = case["witnesses"].get(test) if selected else None
    note = case["formatter"].get(test)
    registry = case["registry"].get(test)
    calls = case["public"].get(test, [])
    if proof:
        reason = proof["after"]["outcome"]
    elif entry:
        reason = "Outside this isolated slice."
    elif batch:
        reason = batch["reason"]
    elif note:
        reason = note["reason"]
    elif witness:
        reason = "Inherited from the scope order."
    elif registry and any(registry.get(side) for side in ("before", "after")):
        reason = registry["reason"]
    elif calls:
        reason = "Bound package call. No direct edited target or ordered operation proof."
    else:
        reason = "No eligible bilateral pipeline or package call."
    result["test"] = dict(
        id=test,
        **result["rows"][test],
        reason=reason,
        proof=proof,
        witness=witness,
        edges=[case["edges"][eid] for eid in witness["evidence_edges"]] if witness else [],
        public=calls,
        registry=registry,
        formatter=note,
        batch=batch,
        changes=case["changes"],
        source_judgment=case.get("operation"),
    )
    return result


def display(data):
    print(data["case"], "draft", data["pool"], "K", data["budget"])
    for arm in data["arms"]:
        row = data["scores"][arm]
        print(
            arm,
            "precision",
            fraction(row["precision"]),
            "recall",
            fraction(row["recall"]),
            "uncertain",
            len(row["uncertain_picks"]),
            "unclassified",
            len(row["unclassified_picks"]),
            "saturated",
            row["saturated"],
        )
    for key in ("entered", "displaced", "removed"):
        if data["change"][key]:
            print(key, *data["change"][key])
    if "test" not in data:
        print("Ranks in arm order. * marks picks within budget.")
        for sid, entry in data["rows"].items():
            marks = [
                str(i or "-") + ("*" if pick else "")
                for i, pick in zip(entry["ranks"], entry["selected"], strict=True)
            ]
            print(" -> ".join(marks), entry["label"], sid)
        return
    test = data["test"]
    print(test["id"], test["label"])
    for arm, rank, picked in zip(data["arms"], test["ranks"], test["selected"], strict=True):
        print(arm, "rank", rank or "-", "picked" if picked else "outside selection")
    print(test["reason"])
    if w := test["witness"]:
        print(w["kind"], w["path_revision"], " -> ".join(w["evidence_path"]))
    for side in ("before", "after"):
        print(side)
        for call in test["public"]:
            print("  package", location(call[side]), call["target"])
            print("  bindings", ", ".join(map(location, call["bindings"][side])))
        if test["proof"]:
            for hop in test["proof"][side]["hops"]:
                print("  call", location(hop["call"]), "->", location(hop["target"]))
        route = (test["batch"] or {}).get(side)
        if route:
            fixture = route["fixture"]
            print("  fixture", location(fixture["fixture_site"]), "receiver", fixture["receiver"])
            print(
                "  constructed",
                location(fixture["receiver_construction"]),
                "stored",
                location(fixture["storage"]),
            )
            if trace := route["pipeline"]:
                if enum := trace["enumeration"]:
                    print(
                        "  recursive",
                        trace["recursive"],
                        "branch",
                        location(enum["branch"]),
                        "join",
                        location(enum["join"]),
                    )
                file = trace["file"]
                print(" ", trace["mode"], "input", file["path"], "line", file["line"], file["blob"])
                print("  consume", location(trace["consume"]), "yield", location(trace["yield"]))
                loop = route["loop"]
                print(
                    "  rule",
                    loop["first_rule"],
                    "dispatch",
                    location(loop["dispatch"]),
                    "edit",
                    location(loop["operation"]),
                )
            elif worker := route.get("worker"):
                print(
                    "  worker", location(worker["call"]), "start", *map(location, worker["starts"])
                )
        facts = (test["registry"] or {}).get(side, {})
        for step in facts.get("iterations", []):
            print(" ", step["receiver"], location(step["method"]), step["outcome"])
        if "predicate" in facts:
            print("  comparison", json.dumps(facts["predicate"], sort_keys=True))
        if "blocker" in facts:
            print("  stopped", facts["blocker"])
        if test["formatter"]:
            info = test["formatter"][side]
            print("  formatter", info["mode"], info.get("receiver", "-"), info.get("blocker", ""))
            for key in (
                "call",
                "fixture",
                "selection",
                "construction",
                "constructor",
                "attachment",
                "format",
            ):
                if info.get(key):
                    print(" ", key, location(info[key]))
    print("Use FORMAT=json for complete ranges and traces.")


def main():
    from scripts.evaluate_batch_pipeline import load

    parser = argparse.ArgumentParser(description=__doc__)
    get = os.environ.get
    try:
        cid = get("CASE", "pkg_cucco")
        fmt = get("FORMAT", "text")
        require(fmt in {"text", "json"}, "Unknown format")
        cases = load()["cases"]
        require(cid in cases, "Unknown case")
        view = inspect_case(
            cases[cid],
            get("REFERENCE", "package"),
            get("CANDIDATE", "combined"),
            get("POOL", "unchanged"),
            get("BUDGET", "all"),
            get("TEST"),
        )
        view["case"] = cid
        if fmt == "json":
            print(json.dumps(view, sort_keys=True))
        else:
            display(view)
    except (ValueError, OSError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

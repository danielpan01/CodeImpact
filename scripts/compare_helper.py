"""Inspect one draft comparison, an operation proof or the first blocking fact."""

import argparse
import json
import os

from codeimpact.real_evaluate import require
from scripts import compare_batch, helper_metrics
from scripts.compare_scope import location


def inspect_case(case, reference, candidate, pool, k, test=None):
    require(reference in helper_metrics.REFERENCES, "Unknown reference")
    require(candidate in helper_metrics.SLICES, "Unknown candidate")
    require(pool in helper_metrics.POOLS and k in helper_metrics.LIMITS, "Bad pool or budget")
    table = helper_metrics.table(case, pool, k)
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
    batch = case["batch_ledger"].get(test)
    factory = case["factory"].get(test)
    helper = case["ledger"].get(test)
    witness = case["witnesses"].get(test) if selected else None
    note = case["formatter"].get(test)
    registry = case["registry"].get(test)
    calls = case["public"].get(test, [])
    if proof:
        reason = proof["after"]["outcome"]
    elif entry:
        reason = "Outside this isolated slice."
    elif helper:
        reason = helper["reason"]
    elif factory:
        reason = factory["reason"]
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
        reason = "No eligible bilateral operation proof."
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
        helper=helper,
        factory=factory,
        changes=case["changes"],
        source_judgment=case.get("operation"),
    )
    return result


def display(data):
    compare_batch.display(data)
    test = data.get("test")
    if not test:
        return
    for side in ("before", "after"):
        facts = (test["helper"] or {}).get(side)
        if facts:
            print(side, "export", facts["target"], *map(location, facts["bindings"]))
            print("  arguments", json.dumps(facts["args"], sort_keys=True))
            if facts.get("guard"):
                print(
                    "  validation",
                    location(facts["validation"]),
                    "loop",
                    location(facts["loop"]),
                    "guard",
                    location(facts["guard"]),
                )
                print("  possible first classes, in display order")
                for item in facts["classes"]:
                    print(
                        " ",
                        item["path"],
                        item["count"],
                        facts["operator"],
                        facts["required"],
                        "=",
                        item["comparison"],
                    )
        factory = (test["factory"] or {}).get(side)
        if factory:
            print(
                side,
                factory["helper"],
                location(factory["call"]),
                "->",
                factory["parser"],
                location(factory["parse_call"]),
            )
            for attempt in factory["attempts"]:
                print(
                    " ",
                    attempt["factory"],
                    location(attempt["guard"]),
                    "accept" if attempt["accepted"] else "continue",
                )
            print("  constructor", factory["constructor"], location(factory["constructor_guard"]))


def main():
    from scripts.evaluate_exported_helper import load

    parser = argparse.ArgumentParser(description=__doc__)
    get = os.environ.get
    try:
        cid = get("CASE", "batch_split")
        fmt = get("FORMAT", "text")
        require(fmt in {"text", "json"}, "Unknown format")
        cases = load()["cases"]
        require(cid in cases, "Unknown case")
        view = inspect_case(
            cases[cid],
            get("REFERENCE", "batch"),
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

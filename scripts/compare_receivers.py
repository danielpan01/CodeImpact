"""Inspect one draft comparison, an operation proof or the first blocking fact."""

import argparse
import json
import os

from codeimpact.real_evaluate import require
from scripts import compare_helper, receiver_metrics


def inspect_case(case, reference, candidate, pool, k, test=None):
    require(reference in receiver_metrics.REFERENCES, "Unknown reference")
    require(candidate in receiver_metrics.SLICES, "Unknown candidate")
    require(pool in receiver_metrics.POOLS and k in receiver_metrics.LIMITS, "Bad pool or budget")
    table = receiver_metrics.table(case, pool, k)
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
    decision = case["receivers"].get(test)
    arguments = case["arguments"].get(test)
    withheld = case["withheld"].get(test) or case["prior_withheld"].get(test)
    witness = (case["witnesses"].get(test) or withheld) if selected else None
    evidence = witness or withheld
    note = case["formatter"].get(test)
    registry = case["registry"].get(test)
    calls = case["public"].get(test, [])
    if decision and (candidate in ("combined", decision["slice"])):
        reason = decision["reason"]
    elif decision:
        reason = "Outside this isolated slice."
    elif arguments:
        reason = arguments["reason"]
    elif proof:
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
        reason = "Inherited recommendation without a proved bilateral bypass."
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
        edges=[case["edges"][eid] for eid in evidence["evidence_edges"]] if evidence else [],
        withheld=withheld if not selected else None,
        arguments=arguments,
        receivers=decision,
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
    compare_helper.display(data)
    test = data.get("test")
    if not test:
        return
    if w := test["withheld"]:
        print("Withheld parent evidence", w["kind"], " -> ".join(w["evidence_path"]))
    if trace := test["receivers"] or test["arguments"]:
        print(trace["slice"], trace["reason"])
        for side in ("before", "after"):
            if side in trace:
                print(side, json.dumps(trace[side], sort_keys=True, ensure_ascii=True, indent=2))


def main():
    from scripts.evaluate_receiver_dispatch import load

    parser = argparse.ArgumentParser(description=__doc__)
    get = os.environ.get
    try:
        cid = get("CASE", "arg_bencode")
        fmt = get("FORMAT", "text")
        require(fmt in {"text", "json"}, "Unknown format")
        cases = load()["cases"]
        require(cid in cases, "Unknown case")
        view = inspect_case(
            cases[cid],
            get("REFERENCE", "arguments"),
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

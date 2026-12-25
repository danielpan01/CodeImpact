"""Inspect one decision or compare pinned offline orders at a per-case budget."""

import argparse
import json
import os
from collections import defaultdict

from codeimpact.real_evaluate import require
from scripts import compare_impact, scope_metrics
from scripts import evaluate_module_scope as evaluator
from scripts.impact_replay import arm

FILTERS = {"all", "removed", "retained", "unaffected", "missed", "entered", "displaced"}


def load():
    return evaluator.load()


def decision(row, sid, candidate):
    item = row["ledger"].get(sid)
    if item is None:
        # The downgrade audit only includes former precise paths. Membership
        # also accounts for conservative paths filtered by an earlier engine.
        prior = [ref for ref in scope_metrics.REFERENCES if sid in row["orders"][ref]]
        if prior:
            return dict(
                action="inherited",
                remove=False,
                prior=prior,
                reason="Already absent from the HTTP candidate. Inspect the prior comparison.",
            )
        return dict(action="unselected", remove=False, reason="No incoming HTTP recommendation.")
    if (item["remove"] and candidate not in ("combined", item["slice"])) or (
        item["action"] == "repair" and candidate != "combined"
    ):
        return dict(
            action="retain", remove=False, reason="Outside this isolated slice.", combined=item
        )
    return item


def compare(
    report,
    *,
    case,
    reference="http",
    candidate="combined",
    pool="unchanged",
    budget="all",
    filter_="all",
):
    require(case in report["cases"], "Unknown case")
    require(reference in ("shipped", "http"), "Unknown reference")
    require(candidate in ("body", "companion", "combined"), "Unknown candidate")
    require(filter_ in FILTERS, "Unknown filter")
    row = report["cases"][case]
    diff = scope_metrics.compare(row, reference, candidate, pool, budget)

    def ranks(name):
        ids = [s for s in row["orders"][name] if pool == "whole_head" or s not in row["direct"]]
        return {s: i for i, s in enumerate(ids, 1)}

    a, b = ranks(reference), ranks(candidate)
    diff["removed_at_budget"] = diff.pop("removed")
    diff["removed"] = [s for s in a if s not in b]
    diff["uncapped_precision_win"] = scope_metrics.compare(row, reference, candidate, pool, "all")[
        "precision_win"
    ]
    view = []
    for sid, label in row["labels"].items():
        if pool == "unchanged" and sid in row["direct"]:
            continue
        matches = dict(
            all=True,
            removed=sid in diff["removed"],
            retained=sid in a and sid in b,
            unaffected=label == "unaffected" and (sid in a or sid in b),
            missed=sid in diff["candidate"]["missed_affected"],
            entered=sid in diff["entered"],
            displaced=sid in diff["displaced"],
        )
        if matches[filter_]:
            note = decision(row, sid, candidate)
            view.append(
                dict(
                    test=sid,
                    label=label,
                    rank=[a.get(sid), b.get(sid)],
                    selected=[sid in diff[key]["picks"] for key in ("reference", "candidate")],
                    action=note["action"],
                    reason=note["reason"],
                )
            )
    return dict(
        case=case,
        repository=row["repository"],
        population=row["population"],
        pool=pool,
        budget=budget,
        arms=[reference, candidate],
        review=report["review"],
        rows=view,
        **diff,
    )


def reachable(edges, test, side):
    """Return all reachable sites once, even when a changed module sits on a cycle."""
    outgoing = defaultdict(list)
    for key, (source, kind, target, before, after) in edges.items():
        sites = before if side == "before" else after
        if sites:
            outgoing[source].append(
                dict(id=key, source=source, kind=kind, target=target, sites=sites)
            )
    found = []
    pending = [test]
    seen = set()
    while pending:
        source = pending.pop()
        if source in seen:
            continue
        seen.add(source)
        found.extend(outgoing[source])
        pending.extend(edge["target"] for edge in outgoing[source])
    return found


def explain(
    report, *, case, test, reference="http", candidate="combined", pool="unchanged", budget="all"
):
    require(case in report["cases"], "Unknown case")
    row = report["cases"][case]
    require(test in row["labels"], "Unknown test")
    require(pool in scope_metrics.POOLS, "Unknown pool")
    actual = "whole_head" if test in row["direct"] else pool
    diff = compare(
        report, case=case, reference=reference, candidate=candidate, pool=actual, budget=budget
    )
    info = next(entry for entry in diff["rows"] if entry["test"] == test)
    original = row["witnesses"].get(test)
    result = dict(
        **info,
        case=case,
        pool=actual,
        requested_pool=pool,
        budget=budget,
        arms=diff["arms"],
        review=report["review"],
        original=original,
        decision=decision(row, test, candidate),
        changes=row["changes"],
        paths={side: reachable(row["edges"], test, side) for side in ("before", "after")},
    )
    if candidate == "combined" and test in row["repairs"]:
        result["repaired"] = row["repairs"][test]
        if "repair_diagnostic" in row:
            result["diagnostic"] = row["repair_diagnostic"]
    if "operation" in row:
        result["operation"] = row["operation"]
    if reference == "shipped" or result["action"] == "inherited":
        if "shipped" in row:
            rec = row["shipped"].get(test)
            edges = row["shipped_edges"]
        else:
            parent = compare_impact.load()[case]["baseline"]
            rec = arm(parent, "shipped")["witnesses"].get(test)
            edges = parent["edges"]
        result["shipped"] = rec
        result["shipped_path"] = [edges[k] for k in rec["evidence_edges"]] if rec else []
    return result


def location(value):
    file, start, end = value
    return f"{file}:{start}-{end}"


def display_explanation(data):
    print(data["case"], data["test"], "draft", data["label"])
    if data["pool"] != data["requested_pool"]:
        print("Direct edit, showing whole_head.")
    print(data["pool"], "K", data["budget"])
    for name, rank, picked in zip(data["arms"], data["rank"], data["selected"], strict=True):
        print(name, "rank", rank or "-", "picked" if picked else "outside selection")
    print("Scope decision", data["action"], data["reason"])
    for name in ("shipped", "original", "repaired"):
        witness = data.get(name)
        if witness:
            print(
                name,
                witness["kind"],
                witness["path_revision"],
                "score",
                witness["score"],
                " -> ".join(witness["evidence_path"]),
            )
    note = data["decision"]
    proof = note.get("proof", {})
    for side, edges in data["paths"].items():
        print(side, len(edges), "reachable edges")
        for edge in edges:
            if data["original"] and edge["id"] in data["original"]["evidence_edges"]:
                for a, b, c, d in edge["sites"]:
                    print(f"  {edge['source']} {a}-{b} {edge['kind']} -> {edge['target']} {c}-{d}")
        facts = proof.get(side, {})
        for key in ("test", "binding", "definition", "application", "selected", "excluded", "edit"):
            if key in facts:
                print(" ", key, location(facts[key]))
        if "branch" in facts:
            print("  branch", facts["branch"])
        for site in facts.get("registration", []):
            print("  sibling", location(site))
        for symbol, site in facts.get("definitions", {}).items():
            print("  changed", symbol, location(site))
        if "references" in facts:
            print("  possible reads", len(facts["references"]), "definitions including the test")
        if "graph" in note:
            print("  reached changes", *note["graph"][side]["targets"])
    print("Use FORMAT=json for the complete graph, source ranges and decision record.")


def fraction(metric):
    return (
        f"{metric['numerator']}/{metric['denominator']}"
        if metric["denominator"]
        else "undefined (0/0)"
    )


def display(diff):
    print(diff["case"], "draft", *diff["arms"], diff["pool"], "K", diff["budget"])
    for key in ("reference", "candidate"):
        score = diff[key]
        print(
            key,
            *(f"{name} {fraction(score[name])}" for name in ("precision", "recall")),
            "uncertain",
            len(score["uncertain_picks"]),
            "unclassified",
            len(score["unclassified_picks"]),
            "saturated",
            score["saturated"],
        )
    print(
        "Affected change",
        diff["affected_delta"],
        "uncapped precision win",
        diff["uncapped_precision_win"],
    )
    for entry in diff["rows"]:
        ranks = [
            str(i or "-") + ("*" if picked else "")
            for i, picked in zip(entry["rank"], entry["selected"], strict=True)
        ]
        print(" -> ".join(ranks), entry["label"], entry["test"], entry["action"], entry["reason"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--explain", action="store_true")
    args = parser.parse_args()
    get = os.environ.get
    opts = dict(
        reference=get("REFERENCE", "http"),
        candidate=get("CANDIDATE", "combined"),
        pool=get("POOL", "unchanged"),
        budget=get("BUDGET", "all"),
    )
    case, group, fmt = get("CASE"), get("GROUP"), get("FORMAT", "text")
    try:
        require(fmt in ("json", "text"), "Unknown format")
        report = load()
        if args.explain:
            require(case and not group and get("TEST"), "Specify CASE and TEST")
            data = explain(report, case=case, test=get("TEST"), **opts)
            if fmt == "text":
                display_explanation(data)
                return
        else:
            require(bool(case) != bool(group), "Specify CASE or GROUP")
            ids = (
                [case]
                if case
                else [k for k, c in report["cases"].items() if group in ("all", c["population"])]
            )
            require(ids, "Unknown population")
            data = [compare(report, case=cid, filter_=get("FILTER", "all"), **opts) for cid in ids]
            if fmt == "text":
                print("* selected within budget. Actions describe changes to the HTTP candidate.")
                for diff in data:
                    display(diff)
                return
            if case:
                data = data[0]
        print(json.dumps(data, sort_keys=True))
    except (ValueError, OSError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

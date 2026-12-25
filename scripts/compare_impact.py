"""Inspect offline recommendations, including definitions outside either budget."""

import argparse
import hashlib
import json
import os

from codeimpact.models import Edge, Recommendation
from codeimpact.real_evaluate import require
from scripts import compare_policy, impact_metrics
from scripts.impact_audit import DATA, first
from scripts.impact_replay import A_FIRST, TAGS, arm
from scripts.transfer_reference import checked
from scripts.transfer_scores import LIMITS, POOLS


def read_receipt(root, name, digest):
    raw = checked(root, name, digest)

    def unique(pairs):
        record = dict(pairs)
        require(len(record) == len(pairs), "Duplicate receipt field")
        return record

    data = json.loads(raw, object_pairs_hook=unique)
    require(
        isinstance(data, dict)
        and type(data.get("version")) is int
        and data["version"] == 1
        and data.get("review", "draft") == "draft"
        and isinstance(data.get("cases"), dict)
        and bool(data["cases"]),
        "Invalid receipt",
    )
    return data


def attach(cases):
    prior = first()["cases"]
    stage_a = read_receipt(DATA, "stage-a-first.json", A_FIRST)["cases"]
    for cid, row in cases.items():
        if cid in prior or cid in stage_a:
            require("baseline" not in row, "Conflicting baseline")
            row["baseline"] = prior.get(cid, stage_a.get(cid))
        parent = row["baseline"]
        require(
            all(parent[k] == row[k] for k in ("labels", "direct", "inputs_sha256", "repository")),
            "Conflicting source or review metadata",
        )
    return cases


def load():
    from scripts.evaluate_http_dispatch import B_FIRST, FIRST

    heldout = read_receipt(DATA, "stage-b-first.json", B_FIRST)
    current = read_receipt(DATA, "first-result.json", FIRST)
    require(
        heldout["cases"]
        == {cid: r for cid, r in current["cases"].items() if r["population"] == "stage-b"},
        "Holdout receipt drift",
    )

    return attach(current["cases"])


def reviewed_operations(case):
    # This independent annotation layer was scored once for the combined engine.
    return [row | {"proof_engine": "combined"} for row in case.get("operations", [])]


def missing(case, sid, tags):
    if "setup" in tags and sid in case.get("unsupported", {}):
        return case["unsupported"][sid]
    if any(row["test"] == sid for row in case.get("operations", [])):
        return "Source-reviewed operation has no matching bilateral analyzer path."
    return "No complete operation proof in this engine. The first unsupported step is unknown."


def verify_path(sid, rec, path, direct):
    """Check the assembled witness after applying a sparse overlay."""
    r = Recommendation.model_validate(rec, strict=True)
    ids = r.evidence_path
    require(
        len(ids) == len(set(ids)) == r.distance + 1
        and ids[0] == sid == r.symbol
        and len(path) == r.distance
        # Textual edits include formatting-only changes ignored by semantic discovery.
        and (r.distance > 0 or sid in direct)
        and (rec["kind"] == "direct") == (r.distance == 0),
        "Broken evidence path",
    )
    present = {"before", "after"}
    for a, b, key, entry in zip(ids[:-1], ids[1:], r.evidence_edges, path, strict=True):
        edge = Edge.model_validate(entry, strict=True)
        expected = hashlib.sha256(json.dumps([a, b, edge.kind]).encode()).hexdigest()
        sides = {side for side in ("before", "after") if entry[side]}
        require(
            (edge.source, edge.target) == (a, b)
            and key == edge.id == expected
            and sides
            and edge.revision == ("both" if len(sides) == 2 else next(iter(sides)))
            and (rec["kind"] != "resolved" or edge.kind in {"call", "fixture"}),
            "Invalid edge or revision",
        )
        present &= sides
    if path:
        revision = "both" if len(present) == 2 else next(iter(present), "mixed")
        require(revision == r.path_revision, "Evidence revision disagreement")


def detail(case, sid, name, rank):
    source = case["baseline"]
    parent = arm(source, name if name in impact_metrics.REFERENCES else "transfer")
    original = parent["witnesses"].get(sid)
    change = case["updates"].get(name, {})
    rec = change.get("changed", {}).get(sid, original)
    if sid in change.get("removed", []):
        rec = None
    require((rank is None) == (rec is None), "Conflicting witness and rank")
    tags = TAGS.get(name, set())
    evidence = {tag: case[tag][sid] for tag in sorted(tags) if sid in case[tag]}
    ledger = evidence.get("ledger") or parent["exits"].get(sid)
    operations = compare_policy.ranges(source, sid, parent)
    for dst, side in (("base", "before"), ("head", "after")):
        for proof in evidence.values():
            r = proof[side]
            operations[dst].update(r.get("operations", {}))
            for key in ("call", "constructor", "exception", "returned"):
                if key in r:
                    operations[dst][key] = r[key]
    path = []
    components = {}
    if rec:
        changed = sid in change.get("changed", {})
        edges = case["edges"] if changed else source["edges"]
        path = [edges[k] for k in rec["evidence_edges"]]
        verify_path(sid, rec, path, case["direct"])
        points = 50 if rec["reason"].startswith("Conservative") else 90
        distance = -10 * rec["distance"]
        components = dict(
            start=points, distance=distance, fan_in_and_clipping=rec["score"] - points - distance
        )
        if name in {"combined", "ranking"}:
            proof = parent["proof"] | (case["setup"] if "setup" in tags else {})
            signals = case["response"] if "response" in tags else {}
            components["tier"] = impact_metrics.priority(sid, {sid: rec}, proof, signals)
    return dict(
        rank=rank,
        witness=rec,
        operations=operations,
        edges=path,
        score_components=components,
        evidence=evidence,
        prior_witness=original if rec != original else None,
        exit_reason=ledger["reason"] if ledger else None,
        missing_proof=missing(case, sid, tags)
        if not evidence and not any(operations.values())
        else None,
    )


def compare(cases, case, reference, candidate, pool, budget):
    require(case in cases, f"Unknown pinned case {case!r}")
    data = cases[case]
    for arm_name in (reference, candidate):
        require(arm_name in data["orders"], f"Unknown engine {arm_name!r} for {case}")
    names = (reference, candidate)
    scores = [impact_metrics.score(data, n, pool, budget) for n in names]
    ranks = [
        {s: i for i, s in enumerate(impact_metrics.score(data, n, pool, "all")["picks"], 1)}
        for n in names
    ]
    a, b = [set(r["picks"]) for r in scores]
    ids = [s for s in data["labels"] if pool == "whole_head" or s not in data["direct"]]
    rows = []
    for sid in dict.fromkeys([*scores[1]["picks"], *scores[0]["picks"], *sorted(ids)]):
        status = (
            ("remains" if sid in a else "enters")
            if sid in b
            else ("exits" if sid in a else "outside")
        )
        rows.append(
            dict(
                test=sid,
                label=data["labels"][sid],
                status=status,
                reference=detail(data, sid, reference, ranks[0].get(sid)),
                candidate=detail(data, sid, candidate, ranks[1].get(sid)),
            )
        )
    return dict(
        version="impact-comparison-v1",
        review="draft",
        case=case,
        repository=data["repository"],
        pool=pool,
        budget=budget,
        reference=reference,
        candidate=candidate,
        rows=rows,
        reference_scores=scores[0],
        candidate_scores=scores[1],
        source_review=data["baseline"].get("trace", {}),
        operation_review=reviewed_operations(data),
        sensitivity={
            n: {k: impact_metrics.score(data, n, pool, k)["affected_picks"] for k in LIMITS}
            for n in dict.fromkeys(names)
        },
    )


def explain(data, case, test, engine, pool):
    require(test in data["labels"], f"Unknown test ID {test!r}")
    require(engine in data["orders"], f"Unknown engine {engine!r}")
    require(pool in POOLS, "Unknown pool")
    if pool == "unchanged" and test in data["direct"]:
        pool = "whole_head"
    ids = impact_metrics.score(data, engine, pool, "all")["picks"]
    r = detail(data, test, engine, ids.index(test) + 1 if test in ids else None)
    return dict(
        version="impact-explanation-v1",
        review="draft",
        case=case,
        test=test,
        engine=engine,
        label=data["labels"][test],
        pool=pool,
        detail=r,
        operations=[o for o in reviewed_operations(data) if o["test"] == test],
        selected={k: test in impact_metrics.score(data, engine, pool, k)["picks"] for k in LIMITS},
    )


def group_view(cases, group, pool, budget):
    selected = {cid: r for cid, r in cases.items() if group in (r["population"], r["repository"])}
    require(selected, f"Unknown group {group!r}")
    summary = impact_metrics.aggregate(selected)[group]
    return dict(
        version="impact-totals-v1",
        review="draft",
        group=group,
        pool=pool,
        budget=budget,
        engines={k: v[pool][budget] for k, v in summary.items()},
    )


def render(view):
    if "engines" in view:
        yield f"{view['group']}  {view['pool']}  K={view['budget']}  draft labels"
        for key, v in view["engines"].items():

            def ratio(metric):
                return f"{metric['numerator']}/{metric['denominator']}"

            yield (
                f"{key:12s}  {v['cases']} cases  precision {ratio(v['precision'])}"
                f"  recall {ratio(v['recall'])}  {v.get('uncertain_picks', 0)} uncertain"
                f"  {v.get('unclassified_picks', 0)} unclassified  {v['saturated']} saturated"
            )
        return
    if "detail" in view:
        yield f"{view['test']}  {view['engine']}  {view['pool']}  draft {view['label']}"
        d = view["detail"]
        limits = ", ".join(k for k, v in view["selected"].items() if v)
        yield f"Rank {d['rank'] or '-'}  Selected at {limits or 'no measured budget'}"
        yield from compare_policy.describe(d)
        if d["missing_proof"]:
            yield d["missing_proof"]
        if d["prior_witness"]:
            yield "Prior path  " + " -> ".join(d["prior_witness"]["evidence_path"])
        if d["score_components"]:
            yield "Score components  " + json.dumps(d["score_components"], sort_keys=True)
        for e in d["edges"]:
            for side in ("before", "after"):
                for fact in e[side]:
                    loc = fact["location"]
                    yield f"{side}  {loc['path']}:{loc['line']}-{loc['end_line']}  {fact['text']}"
        return
    for key in ("reference", "candidate"):
        score = view[key + "_scores"]
        yield (
            view[key]
            + "  "
            + "  ".join(
                f"{v} {score[v]['numerator']}/{score[v]['denominator']}"
                for v in ("precision", "recall")
            )
        )
    yield from compare_policy.render(view)


def main(argv=None, *, cases=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in dict(
        case="httpx_retry_sleep",
        group="",
        reference="transfer",
        candidate="combined",
        budget="5",
        pool="unchanged",
        engine="combined",
        test="",
        format="text",
    ).items():
        parser.add_argument("--" + key, default=os.getenv(key.upper()) or default)
    parser.add_argument("--explain", action="store_true")
    a = parser.parse_args(argv)
    try:
        require(a.format in ("json", "text"), "Use FORMAT=json or text")
        require(a.budget in LIMITS and a.pool in POOLS, "Invalid budget or pool")
        if cases is None:
            cases = load()
        require(not (a.explain and a.group), "Choose one case for explanations")
        if a.group:
            view = group_view(cases, a.group, a.pool, a.budget)
        elif a.explain:
            require(a.case in cases, f"Unknown pinned case {a.case!r}")
            view = explain(cases[a.case], a.case, a.test, a.engine, a.pool)
        else:
            view = compare(cases, a.case, a.reference, a.candidate, a.pool, a.budget)
        print(
            json.dumps(view, sort_keys=True, indent=2)
            if a.format == "json"
            else "\n".join(render(view))
        )
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        parser.error(f"Invalid request or receipt — {exc}")


if __name__ == "__main__":
    main()

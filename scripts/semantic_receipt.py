"""Lossless storage of deltas against #175. No repeated matrices in version control."""

import hashlib
import json
from itertools import product

from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_scope, benchmark_semantic_flow, semantic_engine
from scripts import semantic_metrics as metrics
from scripts import semantic_study as study
from scripts.scope_study import checked, serialize
from scripts.semantic_inputs import DATA
from scripts.transfer_scores import LIMITS, POOLS


def delta(a, b):
    return {k: v for k, v in b.items() if a.get(k) != v or k not in a}


def ancestors(old):
    keys = (
        "repository",
        "population",
        "labels",
        "direct",
        "inputs_sha256",
        "changes",
        "prior_exclusions",
        "weaker",
        "kind",
        "operation",
        "mechanisms",
        "receivers",
    )
    return {k: old[k] for k in keys if k in old} | dict(
        reference_digests=old["reference_digests"] | dict(receivers=old["combined"]["report"]),
        receiver_edges=old["edges"],
        receiver_witnesses=old["witnesses"],
        receiver_withheld=old.get("prior_withheld", {}) | old.get("withheld", {}),
    )


def compact(case, old):
    retained = {s: v for s, v in old["witnesses"].items() if s not in case["withheld"]}
    orders = old["orders"]["combined"]
    kinds = {s: w["kind"] for s, w in old["witnesses"].items()}
    return {
        k: case[k] for k in ("population", "semantic", "revisions", "inherited_operations")
    } | dict(
        report=case["combined"]["report"],
        proofs=case["combined"]["proofs"],
        categories={
            arm: delta(kinds, row) for arm, row in case["categories"].items() if delta(kinds, row)
        },
        orders={
            arm: case["orders"][arm]
            for arm in semantic_engine.ARMS
            if case["orders"][arm] != orders
        },
        withheld=sorted(case["withheld"]),
        edges=delta(old["edges"], case["edges"]),
        dropped_edges=sorted(old["edges"].keys() - case["edges"].keys()),
        witnesses=delta(retained, case["witnesses"]),
    )


def restore(data, old):
    receivers = old["orders"]["combined"]
    orders = {k: old["orders"][k] for k in metrics.REFERENCES[:-1]}
    orders.update(
        receivers=receivers,
        **{arm: data["orders"].get(arm, receivers) for arm in semantic_engine.ARMS},
    )
    inherited = old["witnesses"]
    withheld = {sid: inherited[sid] for sid in data["withheld"]}
    retained = {sid: v for sid, v in inherited.items() if sid not in withheld}
    kinds = {sid: w["kind"] for sid, w in inherited.items()}
    categories = {}
    for arm in metrics.REFERENCES:
        overrides = data["categories"].get(arm, {})
        categories[arm] = {s: (overrides[s] if s in overrides else kinds[s]) for s in orders[arm]}
    edges = {k: e for k, e in old["edges"].items() if k not in data["dropped_edges"]}
    return ancestors(old) | dict(
        population=data["population"],
        revisions=data["revisions"],
        orders=orders,
        combined=dict(report=data["report"], parent=old["combined"], proofs=data["proofs"]),
        witnesses=retained | data["witnesses"],
        withheld=withheld,
        edges=edges | data["edges"],
        semantic=data["semantic"],
        inherited_operations=data["inherited_operations"],
        categories=categories,
    )


def resources(pin, cases, *, verify_large):
    raw = json.loads(checked(DATA, "resources.json", pin))
    prior = study.previous
    original = json.loads(checked(prior.DATA, "resources.json", prior.RESOURCES))
    result = benchmark_semantic_flow.assess(raw["cases"])
    require(
        raw["seed"] == 11
        and raw["results"] == result
        and raw["arms"] == list(benchmark_semantic_flow.ARMS)
        and raw["python"].startswith("3.12."),
        "Measurement policy drift",
    )
    for cid, entry in raw["cases"].items():
        refs = original["cases"][cid]["hashes"].copy()
        refs["receivers"] = refs.pop("combined")
        hashes = entry["hashes"]
        require(
            hashes["combined"]["parent"] == refs["receivers"]
            and hashes == refs | dict(combined=hashes["combined"]),
            "Historical signature drift",
        )
        if cid in cases:
            require(hashes["combined"] == cases[cid]["combined"], "Unmatched workload")
    if verify_large:
        for cid, pair, opts, meta in benchmark_scope.workloads():
            raw_case = raw["cases"][cid]
            require(
                raw_case["input_sha256"] == canonical_hash(pair.model_dump(mode="json")),
                "Input drift",
            )
            if cid not in cases:
                engine = semantic_engine.Experiment(meta, cold=False)
                engine.analyze(pair, **opts)
                engine.validate()
                require(
                    study.signature(engine) == raw_case["hashes"]["combined"], "Large case drift"
                )
    return result


def assemble(history, blind, resource_pin, *, verify_large=True):
    require(not history.keys() & blind["cases"].keys(), "Repeated change")
    cases = history | blind["cases"]
    results = resources(resource_pin, cases, verify_large=verify_large)
    return dict(
        version=1,
        review="draft",
        independent_review="pending",
        parent=study.previous.FIRST,
        source=blind["source"],
        freeze=blind["freeze"],
        fresh_sha256=hashlib.sha256(serialize(blind)).hexdigest(),
        resources_sha256=resource_pin,
        resources=results,
        screen=blind["screen"],
        decision=metrics.decision(cases, all(v["passed"] for v in results.values())),
        cases=cases,
    )


def pack(report, frozen):
    cases = report["cases"]
    patches = {cid: compact(cases[cid], old) for cid, old in frozen.items()}
    require(
        all(
            serialize(restore(patches[cid], old)) == serialize(cases[cid])
            for cid, old in frozen.items()
        ),
        "Lossy delta",
    )
    return {k: v for k, v in report.items() if k != "cases"} | dict(
        development=patches, materialized_sha256=hashlib.sha256(serialize(report)).hexdigest()
    )


def matrix(cases):
    """Per-case exact orders and statistics. Intern equal views within each case."""
    for cid, c in sorted(cases.items()):
        index = {}
        unique = []
        cells = {}
        for pool, k, arm in product(POOLS, LIMITS, metrics.ARMS):
            row = metrics.score(c, arm, pool, k, verify=True)
            key = serialize(row)
            if key not in index:
                index[key] = len(unique)
                unique.append(row)
            cells.setdefault(pool, {}).setdefault(k, {})[arm] = index[key]
        yield cid, dict(views=unique, lookup=cells)


def validate_case(case):
    ids = set(case["labels"])
    require(
        set(case["orders"]) == set(metrics.ARMS)
        and set(case["labels"].values()) <= set(metrics.LABELS),
        "Engine or label drift",
    )
    require(
        set(case["direct"]) <= ids and len(set(case["direct"])) == len(case["direct"]),
        "Unknown direct edit",
    )
    for arm, order in case["orders"].items():
        require(
            len(order) == len(set(order)) and set(order) <= ids, "Invalid recommendation membership"
        )
        if arm in metrics.REFERENCES:
            require(set(order) == case["categories"][arm].keys(), "Incomplete reference evidence")
    current = case["witnesses"]
    before = case["receiver_witnesses"]
    require(
        case["withheld"].keys() == before.keys() - current.keys()
        and all(before[s] == r for s, r in case["withheld"].items()),
        "Withheld witness drift",
    )
    for arm, rows, edges in (
        ("combined", current, case["edges"]),
        ("receivers", before, case["receiver_edges"]),
    ):
        require(set(case["orders"][arm]) == rows.keys(), "Missing witness")
        for sid, w in rows.items():
            path = w["evidence_path"]
            require(
                sid == w["symbol"] == path[0]
                and len(path) == w["distance"] + 1
                and path[-1] in {c["symbol"] for c in case["changes"]},
                "Detached decision",
            )
            for a, b, key in zip(path[:-1], path[1:], w["evidence_edges"], strict=True):
                require(
                    key in edges
                    and edges[key][0] == a
                    and edges[key][2] == b
                    and (edges[key][3] or edges[key][4]),
                    "Broken evidence direction",
                )
    for sid, rec in case["semantic"].items():
        action = rec["action"]
        require(
            sid in ids
            and rec["kind"] in semantic_engine.SLICES
            and action in {"retain", "add", "remove", "upgrade"}
            and rec["reason"],
            "Invalid decision",
        )
        if action != "retain":
            require(
                (action == "remove") == (sid in case["withheld"])
                and (action == "add") == (sid not in before),
                "Detached semantic action",
            )
            if rec["kind"] != "safety":
                require(
                    all(rec.get(k, {}).get("sites") for k in ("before", "after")),
                    "Missing bilateral observations",
                )

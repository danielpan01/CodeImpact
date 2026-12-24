"""Score validated reports. Store a single copy of identical arms per case."""

import json

from codeimpact.real_evaluate import blob_hash, canonical_hash, require
from scripts import async_dispatch, retry_policy, transfer_sources
from scripts import evaluate_fixed_budget as budget
from scripts.transfer_reference import DATA, PINS, REFERENCES, References
from scripts.transfer_scores import compare, scores


def policy_evidence(engine):
    proofs, bypasses = {}, {}
    while engine:
        if isinstance(engine, (async_dispatch.Experiment, retry_policy.Experiment)):
            proofs.update(engine.proof)
            bypasses.update(engine.bypasses)
        engine = getattr(engine, "parent", None)
    return proofs, bypasses


def store(case, name, engine, report, result, *, successor=False):
    proofs, bypasses = policy_evidence(engine)
    exits = {}
    if successor:
        proofs.update(engine.proof)
        bypasses.update(engine.bypasses)
        exits = engine.exits
    ids = {k for w in result["witnesses"].values() for k in w["evidence_edges"]}
    for rows in (proofs, bypasses, exits):
        for row in rows.values():
            ids.update(row.get("verified_edges", []))
    for key in sorted(ids):
        edge = result["evidence_edges"][key]
        require(case["edges"].setdefault(key, edge) == edge, "Conflicting witness")
    witnesses = result["witnesses"]
    arm = dict(
        report_sha256=result["report_sha256"],
        witnesses=witnesses,
        pools=scores(case["labels"], case["direct"], witnesses),
        proof=proofs,
        bypasses=bypasses,
        exits=exits,
    )
    key = canonical_hash(arm)
    case["arms"][name] = key
    case["results"].setdefault(key, arm)
    if name == "shipped":
        case["changes"] = {
            r.symbol: r.model_dump(mode="json") for r in report.changes if r.symbol in witnesses
        }


def result(case, name):
    return case["results"][case["arms"][name]]


def differences(case):
    return {
        name: {
            ref: compare(result(case, ref), result(case, name))
            for ref in REFERENCES
            if case["arms"][ref] != case["arms"][name]
            and (name not in REFERENCES or REFERENCES.index(name) > REFERENCES.index(ref))
        }
        for name in case["arms"]
    }


def run_case(item, opts, implementation, repository, *, reverse=False, arms=(), history=None):
    cid, population, pair, records, metadata = item
    if reverse:
        for snap in (pair.base, pair.head):
            snap.files = dict(reversed(snap.files.items()))
    labels = {s: r.get("label") or "unclassified" for s, r in records.items()}
    direct = sorted(s for s, r in records.items() if r["direct_edit"])
    require(
        set(budget.source_inventory(pair.head, policy=opts["policy"])["discovered_ids"])
        == labels.keys()
        and set(labels.values()) <= {"affected", "uncertain", "unaffected", "unclassified"},
        f"Label drift {cid}",
    )
    case = dict(
        repository=repository,
        population=population,
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        labels=labels,
        direct=direct,
        arms={},
        results={},
        edges={},
    )
    refs = References()
    for ref in REFERENCES:
        store(case, ref, *refs.get(ref, pair, opts, metadata, implementation))
    if history is not None:
        check_history(case, history)
    for name in arms:
        from scripts.transfer_validation import candidate

        _, prior, _ = refs.get("policy", pair, opts, metadata, implementation)
        current = candidate(name, pair, opts, metadata, prior)
        store(case, name, *current, successor=True)
    case["comparisons"] = differences(case)
    return case


def check_history(case, history):
    policy = result(case, "policy")
    require(
        [result(case, r)["report_sha256"] for r in REFERENCES]
        == [history["report_sha256"][r] for r in ("shipped", "previous", "candidate")]
        and case["inputs_sha256"] == history["inputs_sha256"]
        and case["labels"] == history["vs_previous"]["labels"]
        and case["direct"] == history["direct"]
        and case["population"] == history["population"]
        and policy["witnesses"] == history["witnesses"]
        and policy["pools"]["whole_head"]["all"]["picks"] == history["vs_previous"]["retained"],
        "Historical baseline drift",
    )


def driver_metadata(data):
    metadata = budget.read(DATA, "group-a-driver.json")
    for side in ("base", "head"):
        blobs = {r["path"]: r["sha"] for r in data["revisions"][side]["receipt"]["tree"]["tree"]}
        require(
            all(blob_hash(text.encode()) == blobs[p] for p, text in metadata[side].items()),
            "Driver metadata drift",
        )
    return metadata


def group_result(group, opts, implementation, *, reverse=False, arms=()):
    ledger = transfer_sources.verify(group)
    cases = {}
    for item in transfer_sources.inputs(group, opts):
        cid = item[0]
        require(cid not in cases, "Duplicate fresh case")
        data = json.loads(budget.safe_file(DATA, f"group-{group}/{cid}.json").read_bytes())
        if group == "a" and arms:
            item = (*item[:4], driver_metadata(data))
        case = run_case(item, opts, implementation, data["repository"], reverse=reverse, arms=arms)
        case["trace"] = data["trace"]
        sid = data["trace"]["affected"]["test"]
        policy = result(case, "policy")
        changed = list(policy["witnesses"].get(sid, {}).get("evidence_path", []))
        case["frozen_step"] = (
            "ranking"
            if sid in policy["proof"]
            else "provider layout"
            if not any(
                p.endswith("/retry.py") and "async def perform(" in text
                for p, text in item[2].head.files.items()
            )
            else "policy path unproved"
        )
        case["frozen_path"] = changed
        cases[cid] = case
    return dict(
        group=group,
        pins=PINS,
        search=ledger,
        cases=cases,
        settings=opts,
        implementation=implementation,
    )

"""Replay the first policy dispatch result and verify operation-level evidence."""

import argparse
import ast
import hashlib
import json

from codeimpact import analyzer
from codeimpact.real_evaluate import canonical_hash, require
from scripts import async_dispatch
from scripts import evaluate_annotation_impact as audit
from scripts import evaluate_async_dispatch as previous
from scripts import evaluate_fixed_budget as budget
from scripts import policy_validation as validation
from scripts.benchmark_retry_policy import assess
from scripts.evaluate_fixture_instances import capture
from scripts.evaluate_formatter_exports import REFERENCES, receipt, release
from scripts.evaluate_initialization_impact import comparison
from scripts.postponed_imports import span
from scripts.retry_policy import Experiment
from scripts.search_retry_policy import DATA

FIRST = "973e8415dc3ddb44991af445b88c0504d9d013e11f729300818b8d152b1fe023"
FIRST_SIZE = 9_290_755
VERSION = (3, 10)


def operations(snapshot, row):
    """Cross-check the reached AST expressions and their evaluation order."""
    ops = row["operations"]
    kind = row["outcome"]
    modern = row["modern"]
    if kind in ("lookup", "success"):
        require(not ops and row["pair"] is None and not row["unpacked"], "False dispatch")
        return
    path = row["path"][-1].split("::")[0]
    tree = ast.parse(snapshot.files[path])
    (fn,) = [n for n in tree.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "perform"]
    require(span(fn) == row["target"], "Wrong provider")
    expected = {"invoke": (ast.Call, "retry_policy(info)")}
    if kind not in {"raises", "arity"}:
        if modern:
            expected["inspect"] = (ast.Call, "inspect.isawaitable(retry_policy_rt)")
            if kind != "tuple":
                expected["await"] = (ast.Await, "await retry_policy_rt")
        expected["unpack"] = (ast.Assign, "(abandon, delay)")
    require(
        list(ops) == list(expected)
        and row["unpacked"] is (row["pair"] is not None)
        and row["unpacked"] is ("unpack" in expected and (modern or kind == "tuple")),
        "Operation order or result drift",
    )
    for key, (typ, expr) in expected.items():
        (node,) = [
            n
            for n in ast.walk(fn)
            if isinstance(n, typ)
            and span(n) == ops[key]
            and ast.unparse(n.targets[0] if key == "unpack" else n) == expr
        ]
        require(
            fn.lineno <= node.lineno <= node.end_lineno <= fn.end_lineno,
            "Operation outside perform",
        )


def verify(pair, prior, current, proof, bypasses):
    old = {e.id: e for e in prior.edges}
    new = {e.id: e for e in current.edges}
    omitted = {"edges", "recommendations", "stats"}
    require(
        prior.model_dump(exclude=omitted) == current.model_dump(exclude=omitted)
        and all(new.get(k) == v for k, v in old.items())
        and current.stats
        == prior.stats | {"edges": len(new), "elapsed_ms": current.stats["elapsed_ms"]},
        "Graph drift",
    )
    extra = {new[k].source: new[k] for k in new.keys() - old.keys()}
    require(
        extra.keys() == proof.keys()
        and len(new) - len(old) == len(proof)
        and proof.keys().isdisjoint(bypasses),
        "Unproved edges",
    )
    for sid, record in (proof | bypasses).items():
        require(record["before"]["modern"] != record["after"]["modern"], "Same protocol")
        for side, snapshot in [("before", pair.base), ("after", pair.head)]:
            row = record[side]
            operations(snapshot, row)
            require(all(getattr(old[k], side) for k in record["verified_edges"]), "Binding drift")
            if sid not in proof:
                require(not row["operations"], "False bypass")
                continue
            edge = extra[sid]
            (site,) = getattr(edge, side)
            src, dst = site.location, site.target_location
            wrapper, target = row["path"]
            require(
                edge.kind == "call"
                and edge.target == wrapper
                and edge.revision == "both"
                and target in current.changed
                and src.path == sid.split("::")[0]
                and [src.line, src.end_line] == row["call"]
                and dst.path == wrapper.split("::")[0]
                and [dst.line, dst.end_line] == row["definition"]
                and row["operations"]
                and all(
                    f"{op} at {dst.path}:{lo}-{hi}" in site.text
                    for op, (lo, hi) in row["operations"].items()
                ),
                "Wrong wrapper or operation",
            )


def compare(pair, opts, population, records, metadata, historical):
    labels = {s: r["label"] for s, r in records.items()}
    direct = {s for s, r in records.items() if r["direct_edit"]}
    require(
        set(budget.source_inventory(pair.head, policy=opts["policy"])["discovered_ids"])
        == labels.keys()
        and set(labels.values()) <= {"affected", "uncertain", "unaffected"},
        "Incomplete draft",
    )
    experiment = Experiment(metadata, version=VERSION)
    arms = [
        capture(engine, pair, opts)
        for engine in (analyzer, async_dispatch.Experiment(metadata, version=VERSION), experiment)
    ]
    hashes = {
        k: r["report_sha256"] for k, (_, r) in zip((*REFERENCES, "candidate"), arms, strict=True)
    }
    old, prior, new = [r["witnesses"] for _, r in arms]
    if historical:
        require(
            hashes["shipped"] == historical["report_sha256"]["shipped"]
            and hashes["previous"] == historical["report_sha256"]["candidate"]
            and canonical_hash(pair.model_dump(mode="json")) == historical["inputs_sha256"]
            and labels == historical["vs_previous"]["labels"]
            and prior == historical["witnesses"]
            and list(prior) == historical["vs_previous"]["retained"]
            and sorted(direct) == historical["direct"],
            "Historical witness drift",
        )
    proof = experiment.proof
    bypasses = experiment.bypasses
    verify(pair, arms[1][0], arms[2][0], proof, bypasses)
    require(
        prior.keys() == new.keys() and proof.keys() == {s for s in new if new[s] != prior.get(s)},
        "Selection drift",
    )
    edges = arms[2][1]["evidence_edges"]
    used = {k for rows in (old, prior, new) for w in rows.values() for k in w["evidence_edges"]}
    for bypass in bypasses.values():
        used.update(bypass["verified_edges"])
    for sid, item in proof.items():
        used.update(item["verified_edges"])
        path = new[sid]["evidence_path"]
        require(
            new[sid]["path_revision"] == "both"
            and new[sid]["kind"] == "resolved"
            and path == [sid, *item["before"]["path"]] == [sid, *item["after"]["path"]],
            "Path drift",
        )
        sources = {e["source"] for e in edges.values() if e["target"] == path[-1]}
        require(
            new[sid]["score"] == 90 - 10 * (len(path) - 1) + min(10, len(sources)), "Score drift"
        )
    return dict(
        population=population,
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        report_sha256=hashes,
        direct=sorted(direct),
        witnesses=new,
        removed_witnesses={s: old[s] for s in sorted(old.keys() - new.keys())},
        evidence_edges={k: edges[k] for k in sorted(used)},
        proof=proof,
        bypasses=bypasses,
        vs_shipped=comparison(old, new, labels, direct, population),
        vs_previous=comparison(prior, new, labels, direct, population),
    )


def measure(*, reverse=False):
    opts = validation.settings()
    search = validation.verify(budget.read(DATA, "search.json"))
    history = json.loads(receipt(previous.DATA, previous.FIRST_SIZE, previous.FIRST))["cases"]
    costs = budget.read(DATA, "resources.json")
    resources = assess(costs["cases"])
    require(
        resources == costs["results"]
        and costs["seed"] == "11"
        and set(costs["cases"]["traitlets"]["hashes"].values())
        == {audit.check_inputs()["traitlets"]},
        "Cost drift",
    )
    cases = {}
    for cid, population, pair, records, metadata in validation.inputs(opts):
        require(cid not in cases, "Duplicate case")
        if reverse:
            for snapshot in (pair.base, pair.head):
                snapshot.files = dict(reversed(snapshot.files.items()))
        cases[cid] = compare(pair, opts, population, records, metadata, history.get(cid))
    require(
        history.keys() <= cases.keys()
        and all(
            cases[k]["report_sha256"] == costs["cases"][k]["hashes"]
            for k in ("aioretry_policy", "riprova_timeout")
        ),
        "Regression or resource drift",
    )
    return dict(
        target_version=list(VERSION),
        search=search,
        freeze_sha256=validation.FREEZE,
        validation_freeze_sha256=validation.VALIDATION,
        previous_sha256=previous.FIRST,
        independent_review="pending",
        cases=cases,
        resource_results=resources,
        decision=release(cases, resources),
    )


def replay(*, reverse=False):
    expected = receipt(DATA, FIRST_SIZE, FIRST)
    report = measure(reverse=reverse)
    require(audit.serialize(report) == expected, "Retry policy replay drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(**vars(parser.parse_args()))
    path = budget.ROOT / "reports/retry-policy-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(audit.serialize(result))
    print(len(result["cases"]), "cases", hashlib.sha256(path.read_bytes()).hexdigest())
    print(result["decision"])

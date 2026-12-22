"""Offline retry cell replay with separate shipped and prior comparisons."""

import argparse
import hashlib
import json

from codeimpact import analyzer
from codeimpact.real_evaluate import canonical_hash, require
from scripts import cell_validation as validation
from scripts import evaluate_annotation_impact as audit
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_retry_wrappers as previous
from scripts.benchmark_retry_cells import assess
from scripts.cell_validation import DATA
from scripts.evaluate_fixture_instances import capture
from scripts.evaluate_formatter_exports import REFERENCES, receipt, release
from scripts.evaluate_initialization_impact import comparison
from scripts.retry_cells import Experiment

FIRST = "06f6c69cf4023a735e675e6590e0c021a113fdc00ac0910dbeafca5b6c3ea035"
FIRST_SIZE = 8_405_321


def check_overlay(prior, current, proof, bypasses):
    old = {e.id: e for e in prior.edges}
    new = {e.id: e for e in current.edges}
    omit = {"stats", "edges", "recommendations"}
    require(
        prior.model_dump(exclude=omit) == current.model_dump(exclude=omit)
        and all(new.get(k) == e for k, e in old.items())
        and current.stats
        == prior.stats | {"edges": len(new), "elapsed_ms": current.stats["elapsed_ms"]}
        and not proof.keys() & bypasses.keys(),
        "Graph drift",
    )
    added = [new[k] for k in sorted(new.keys() - old.keys())]
    require(sorted(e.source for e in added) == sorted(proof), "Unproved additions")
    for record in (proof | bypasses).values():
        for side in ("before", "after"):
            require(all(getattr(old[k], side) for k in record["verified_edges"]), "Partial path")
    for record in bypasses.values():
        for side in ("before", "after"):
            site = record[side]
            require(
                site["awaited"]
                and site["storage"] == "local"
                and site["path"][0] not in current.changed,
                "Invalid bypass",
            )
    for edge in added:
        require(
            edge.kind == "call" and edge.revision == "both" and edge.target in current.changed,
            "Partial call",
        )
        record = proof[edge.source]
        require(
            {record[side]["storage"] for side in ("before", "after")} == {"cell", "local"},
            "Unchanged storage",
        )
        for side in ("before", "after"):
            site = record[side]
            evidence = getattr(edge, side)
            require(
                not site["awaited"]
                and edge.target == site["path"][0]
                and len(evidence) == len(site["calls"]),
                "Invocation drift",
            )
            for item, call in zip(evidence, site["calls"], strict=True):
                src, dst = item.location, item.target_location
                bound = site["instances"][call["instance"]]["bound"]
                write = site["assignments"][int(bound == "max_time")][0]
                detail = (
                    f"{bound}={call['effective']} via {site['storage']} at "
                    f"{dst.path}:{write} before {call['attempts']} attempts"
                )
                require(
                    src.path == edge.source.split("::")[0]
                    and dst.path == site["provider"]
                    and [src.line, src.end_line] == call["call"]
                    and [dst.line, dst.end_line] == site["definition"]
                    and dst.line <= write < site["loop"][0]
                    and site["loop"][0] <= site["target_call"][0] <= dst.end_line
                    and detail in item.text,
                    "Unsupported retry invocation",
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
    experiment = Experiment(metadata)
    arms = [
        capture(engine, pair, opts)
        for engine in (analyzer, previous.Experiment(metadata), experiment)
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
    check_overlay(arms[1][0], arms[2][0], proof, experiment.bypasses)
    require(
        prior.keys() == new.keys() and proof.keys() == {s for s in new if new[s] != prior.get(s)},
        "Selection drift",
    )
    edges = arms[2][1]["evidence_edges"]
    used = {k for rows in (old, prior, new) for w in rows.values() for k in w["evidence_edges"]}
    for bypass in experiment.bypasses.values():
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
        bypasses=experiment.bypasses,
        vs_shipped=comparison(old, new, labels, direct, population),
        vs_previous=comparison(prior, new, labels, direct, population),
    )


def measure(*, reverse=False):
    opts = validation.settings()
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
            for k in ("backoff_limits", "backoff_giveup")
        ),
        "Regression or resource drift",
    )
    return dict(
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
    require(audit.serialize(report) == expected, "Retry cell replay drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(**vars(parser.parse_args()))
    path = budget.ROOT / "reports/retry-cells-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(audit.serialize(result))
    print(len(result["cases"]), "cases", hashlib.sha256(path.read_bytes()).hexdigest())
    print(result["decision"])

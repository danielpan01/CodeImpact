"""Offline returned wrapper replay with separate shipped and prior comparisons."""

import argparse
import hashlib
import json

from codeimpact import analyzer
from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_annotation_impact as audit
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_formatter_exports as previous
from scripts import wrapper_validation as validation
from scripts.benchmark_returned_wrappers import assess
from scripts.evaluate_fixture_instances import capture
from scripts.evaluate_formatter_exports import REFERENCES, receipt, release
from scripts.evaluate_initialization_impact import comparison
from scripts.returned_wrappers import Experiment
from scripts.search_returned_wrappers import DATA

FIRST = "f40043ec2b70909d67ed37916e87bf4dab3163b57ea4f2e1ed5b8c0d3572e818"
FIRST_SIZE = 6_599_542


def check_overlay(prior, current, proof):
    old = {e.id: e for e in prior.edges}
    new = {e.id: e for e in current.edges}
    omit = {"stats", "edges", "recommendations", "warnings"}
    require(
        prior.model_dump(exclude=omit) == current.model_dump(exclude=omit)
        and all(new.get(k) == e for k, e in old.items())
        and current.stats["edges"] == len(new)
        and current.stats["recommended_tests"] == len(current.recommendations),
        "Graph drift",
    )
    added = [new[k] for k in sorted(new.keys() - old.keys())]
    require(sorted(e.source for e in added) == sorted(proof), "Unproved additions")
    removed_warnings = set()
    for edge in added:
        record = proof[edge.source]
        require(edge.kind == "call" and edge.revision == "both", "Partial call")
        for side in ("before", "after"):
            site = record[side]
            evidence = getattr(edge, side)
            client = edge.source.split("::")[0]
            provider = edge.target.split("::")[0]
            events = site["receivers"][0]["events"]
            misses = [v for v in events if v["outcome"] == "miss"]
            write = site["operation"]
            require(
                edge.target == site["path"][0]
                and all(getattr(old[k], side) for k in record["verified_edges"])
                and len(misses) >= 1
                and [[e.location.line, e.location.end_line] for e in evidence]
                == [site["call"], *(v["call"] for v in misses)]
                and all(
                    e.location.path == client
                    and e.target_location.path == provider
                    and [e.target_location.line, e.target_location.end_line] == site["definition"]
                    for e in evidence
                ),
                "Unsupported site",
            )
            for item, miss in zip(evidence[1:], misses, strict=True):
                destination = f"{provider}:{write['site'][0]}"
                require(
                    f"invokes {site['bound']} returned via {site['spelling']}" in item.text
                    and f"key {miss['key']} reaches {write['kind']} at {destination}" in item.text,
                    "Unverified write",
                )
            removed_warnings.add(f"Unresolved call {site['spelling']}: {client}:{site['call'][0]}")
            removed_warnings.add(f"Dynamic call: {client}:{site['application'][0]}")
            for event in events:
                removed_warnings.add(
                    f"Unresolved call {site['bound']}: {client}:{event['call'][0]}"
                )
    require(
        [w for w in prior.warnings if w not in removed_warnings] == current.warnings,
        "Warning drift",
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
    check_overlay(arms[1][0], arms[2][0], proof)
    require(
        new.keys() == prior.keys() and proof.keys() == {s for s in prior if new[s] != prior[s]},
        "Selection drift",
    )
    edges = arms[2][1]["evidence_edges"]
    used = {k for rows in (old, prior, new) for w in rows.values() for k in w["evidence_edges"]}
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
            for k in ("humanize_private", "cachetools_locked")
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
    require(audit.serialize(report) == expected, "Returned wrapper replay drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(**vars(parser.parse_args()))
    path = budget.ROOT / "reports/returned-wrappers-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(audit.serialize(result))
    print(len(result["cases"]), "cases", hashlib.sha256(path.read_bytes()).hexdigest())
    print(result["decision"])

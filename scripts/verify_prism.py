"""Post-observation anchors and source-only audit of the offline projections."""

import argparse
import json
import warnings
from copy import deepcopy
from itertools import chain

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    atlas_inputs,
    benchmark_prism,
    evaluate_horizon,
    prism_engine,
    prism_screen,
    prism_verify,
    semantic_inputs,
    verify_horizon,
)
from scripts import (
    evaluate_prism as study,
)
from scripts import (
    prism_inputs as data,
)
from scripts.lifecycle_receipt import inventory, sha
from scripts.scope_study import ROOT, checked, serialize

PIN = "d6ea4f43d3ca89aab493c9c889d991bd11860c6e05b41fd981c7ba58d9372e06"
TRIAL = "1f98eb654ab1b236cc87d18e66f28d75e989aea50efbac1a15d391a839b96475"
DECISION = "831aa5cc173686ff6832daa299020ab33dd73d51d9c181efde637c8dc2132253"


def prior_inventory():
    record = json.loads((data.DATA / "baseline.json").read_bytes())
    inputs = json.loads((data.DATA / "historical.json").read_bytes())
    require(
        canonical_hash(inputs) == record["inventory_sha256"] and len(inputs) == record["paths"],
        "Changed starting point",
    )
    require(
        all(inputs.get(p) == v for p, v in record["anchors"].items()), "Changed historical receipt"
    )
    require(inventory([ROOT / p for p in inputs]) == inputs, "Historical content changed")
    require(evaluate_horizon.pins() == record["horizon"], "Historical study drift")
    return len(inputs)


def validate(pair, case, kwargs):
    prior = case["reference"]
    for field in ("direct", "inputs_sha256", "population", "repository", "labels", "changes"):
        require(case[field] == prior[field], "Shifting comparison input: " + field)
    old, tests, atlas, args = data.inputs(prior, kwargs)
    projected = {}
    for field in ("orders", "categories"):
        require(set(case[field]) == set(data.ARMS), "Incorrect projection set")
        for ref in data.FROZEN:
            k = {"horizon": "combined", "horizon_source": "source"}.get(ref, ref)
            require(case[field][ref] == prior[field][k], "Changed frozen order or evidence")
        projected[field] = {a: case[field][a] for a in prism_engine.OPTIONS}
    projected.update(
        {
            k: case[k]
            for k in (
                "decisions",
                "vetoes",
                "safety",
                "graphs",
                "identities",
                "limit",
                "unsupported",
            )
        }
    )
    # Consume recorded witnesses without access to inference worklists or final decisions.
    prism_verify.examine(
        pair,
        old,
        tests,
        atlas,
        args["previous"],
        projected,
        extra=args["extra"],
        revisions=args["revisions"],
        cold=True,
    )
    return len(projected["safety"]) + len(projected["decisions"])


def audit():
    count = prior_inventory()
    pins = study.pins()
    report = study.load()
    previous = evaluate_horizon.load()
    first = json.loads(checked(data.DATA, "fresh-first.json", pins["first"]))
    require(first["freeze"] == pins["freeze"] == report["freeze"], "Inconsistent observation")
    cases = report["cases"]
    dev = verify_horizon.development(cases, previous["cases"], first["cases"], report["fresh"])
    seen = set()
    missing = {}
    claims = 0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, note, kwargs in chain(data.historical(), semantic_inputs.screened(prism_screen)):
            cid = item[0]
            require(cid not in seen and cid not in missing, "Repeated input")
            if issue := data.unavailable(item, note):
                require(
                    issue["labels"] == previous["unavailable"][cid]["labels"],
                    "Shifted unsupported input",
                )
                missing[cid] = issue
                continue
            seen.add(cid)
            case = cases[cid]
            pair = atlas_inputs.source_identity(item, case, False)
            if cid not in dev:
                require(
                    case["population"] == note["population"]
                    and case["mechanisms"] == note["mechanisms"],
                    "Changed stratum",
                )
                verify_horizon.validate(pair, case["reference"], kwargs)
            claims += validate(pair, case, kwargs)
    require(
        seen == cases.keys()
        and missing == report["unavailable"]
        and missing.keys() == previous["unavailable"].keys(),
        "Missing cohort",
    )
    values = study.assemble(dev, missing, first)
    require(values.keys() == study.OUTPUT.keys(), "Missing artifact")
    for key, path in study.OUTPUT.items():
        require(serialize(values[key]) == checked(study.REPORTS, path, pins[key]), "Changed " + key)
    print(
        f"Matched {count} historical files, {len(dev)} development "
        f"and {len(first['cases'])} prospective cases, {claims} obligations"
    )
    return cases, values["summary"]["gates"]


def safety_review():
    from scripts.review_prism import review

    return review()


def release(cases, gates, trial):
    # Findings obtained after the first observation are a separate release veto.
    # Do not rewrite the original predictions, their checks, or their gate inputs.
    gates = deepcopy(gates)
    review = safety_review()
    failures = {}
    if trial is not None:
        receipt = json.loads(checked(data.DATA, "resources.json", trial))
        for workload, row in benchmark_prism.verify(receipt, cases).items():
            if not row["passed"]:
                failures[workload] = {r: v for r, v in row["checks"].items() if not all(v.values())}
    for v in gates.values():
        require(v.pop("resource_status") == "pending", "Expected unmeasured resource state")
        v["resource_status"] = "pending" if not trial else "failed" if failures else "passed"
        if failures or not trial:
            v["blockers"].append("Cold resource failure" if trial else "Resource trial pending")
        if not review["safe"]:
            v["blockers"].append("Post-freeze safety veto")
        v["eligible_for_review"] = not v["blockers"]
    return dict(
        version="prism-v1", resources=trial, failures=failures, projections=gates, review=review
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis-only", action="store_true")
    parser.add_argument("--historical", action="store_true")
    args = parser.parse_args()
    if args.historical:
        print(prior_inventory(), "historical files intact")
        return
    output = release(*audit(), None if args.analysis_only else TRIAL)
    content = serialize(output)
    digest = sha(content)
    print(digest)
    if not args.analysis_only:
        require(digest == DECISION, "Release decision drift")
    for name, gate in output["projections"].items():
        print(name, gate["blockers"])
    filename = "prism-review.json" if args.analysis_only else "prism-release-v1.json"
    (study.REPORTS / filename).write_bytes(content)


if __name__ == "__main__":
    main()

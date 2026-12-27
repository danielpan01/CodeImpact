"""Independent post-observation anchors and release audit for Horizon v1."""

import argparse
import warnings
from itertools import chain

from codeimpact.real_evaluate import require
from scripts import atlas_engine, atlas_study, evaluate_atlas, horizon_package
from scripts import benchmark_horizon as benchmark
from scripts import evaluate_horizon as study
from scripts import horizon_engine as engine
from scripts import horizon_inputs as inputs
from scripts import horizon_metrics as metrics
from scripts.lifecycle_receipt import sha
from scripts.scope_study import checked, serialize

PIN = "f0dd93b362fe2dc19182eeaa4743b6519da9db31aadff995e487aed18d7cd4c1"
TRIAL = "9af308c81293b576909d941c668f50032fd530f4b6327e09c54bd9ae0ec479d9"
DECISION = "242ebf5af902f663eb538697e2b6d1282434fddd9d65e7c9c21a1ceed893c61a"


def development(cases, previous, first, ids):
    require(
        ids == sorted(first)
        and previous.keys().isdisjoint(first)
        and cases.keys() == previous.keys() | first.keys(),
        "Dropped or extra cases",
    )
    require(all(cases[cid] == c for cid, c in first.items()), "Lost first observation")
    require(
        all(cases[cid]["reference"] == c for cid, c in previous.items()),
        "Detached historical observation",
    )
    return {i: cases[i] for i in previous}


def require_capture(revisions):
    require(
        isinstance(revisions, dict)
        and all(
            isinstance(revisions.get(side), dict) and revisions[side].get("receipt")
            for side in ("base", "head")
        ),
        "Withdrawal without bilateral runner receipts",
    )


def validate(pair, case, kwargs):
    ref = case["reference"]
    for k in ("repository", "inputs_sha256", "population", "labels", "changes", "direct"):
        require(case[k] == ref[k], "Incorrect join " + k)
    parent = atlas_engine.Parent.from_reference(ref["reference"])
    for key in ("orders", "categories"):
        projections = {arm: ref[key][arm] for arm in atlas_study.REFERENCES}
        projections.update(atlas=ref[key]["combined"], atlas_conditional=ref[key]["conditional"])
        require(
            case[key].keys() == projections.keys() | set(engine.OPTIONS)
            and all(case[key][k] == v for k, v in projections.items()),
            "Shifted comparator",
        )
    capture = kwargs.get("capture", {})
    if any(row["action"] == "remove" for row in case["decisions"].values()):
        require_capture(capture.get("revisions"))
    old = {k: ref[k] for k in ("orders", "categories", "decisions", "invalid", "identities")}
    result = {key: {a: case[key][a] for a in engine.OPTIONS} for key in ("orders", "categories")}
    result.update({k: case[k] for k in benchmark.DETAILS})
    engine.verify(
        pair,
        parent,
        tuple(sorted(case["labels"])),
        old,
        result,
        extra=capture.get("review_data"),
        revisions=capture.get("revisions"),
        cold=True,
    )


def check_failures(report, first, failures, ids):
    require(
        failures == first["unavailable"] == report["unavailable"]
        and failures.keys().isdisjoint(ids),
        "Missing, displaced or recoded analysis failure",
    )


def audit():
    pins = study.pins()
    report = study.load()
    first = study.authenticated(inputs.DATA, "fresh-first.json", pins["first"])
    require(
        first["freeze"] == pins["freeze"] and first["source"] == study.horizon_screen.FREEZE,
        "Observation depends on different inputs",
    )
    cases = report["cases"]
    dev = development(cases, evaluate_atlas.load()["cases"], first["cases"], report["fresh"])
    require(horizon_package.probe()["veto"], "Unsafe collision")
    seen = set()
    unavailable = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, _, kwargs in chain(inputs.history(), inputs.prospective(unavailable)):
            cid = item[0]
            require(cid in cases and cid not in seen, "Extra source or duplicate")
            seen.add(cid)
            pair = inputs.atlas_inputs.source_identity(item, cases[cid], False)
            validate(pair, cases[cid], kwargs)
    require(seen == cases.keys(), "Incomplete source")
    check_failures(report, first, unavailable, seen)
    rebuilt = study.assemble(dev, first)
    require(rebuilt.keys() == study.OUTPUT.keys(), "Changed set of analytical artifacts")
    for key, path in study.OUTPUT.items():
        require(
            serialize(rebuilt[key]) == checked(study.REPORTS, path, pins[key]),
            "Derived artifact mismatch " + key,
        )
    return cases, rebuilt["matrix"], set(first["cases"])


def decisions(trial):
    cases, matrix, fresh = audit()
    status = None
    if trial is not None:
        data = study.authenticated(inputs.DATA, "resources.json", trial)
        results = benchmark.verify(data, cases)
        status = all(v["passed"] for v in results.values())
    result = {a: metrics.gate(cases, matrix, fresh, a, status) for a in metrics.CANDIDATES}
    return result, len(cases), len(fresh)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis-only", action="store_true")
    args = parser.parse_args()
    result, count, fresh = decisions(None if args.analysis_only else TRIAL)
    raw = serialize(result)
    identity = sha(raw)
    if not args.analysis_only:
        require(identity == DECISION, "Changed release decision")
    path = "horizon-review.json" if args.analysis_only else "horizon-release-v1.json"
    (study.REPORTS / path).write_bytes(raw)
    print(count, "cases,", fresh, "prospective,", identity)
    for arm, row in result.items():
        print(arm, "eligible", row["eligible_for_review"], row["blockers"])


if __name__ == "__main__":
    main()

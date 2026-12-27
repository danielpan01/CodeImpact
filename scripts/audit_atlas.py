"""Validate frozen inputs, exact budget memberships, release gates and evidence replay."""

import argparse
import json

from codeimpact.real_evaluate import require
from scripts import atlas_metrics as metrics
from scripts import atlas_receipt as receipt
from scripts import benchmark_atlas, evaluate_atlas
from scripts.atlas_inputs import DATA
from scripts.lifecycle_receipt import sha
from scripts.scope_study import ROOT, checked, serialize


def verify_artifacts():
    pins = evaluate_atlas.pins()
    report = evaluate_atlas.load()
    first = json.loads(checked(DATA, "fresh-first.json", pins["first"]))
    fresh = set(report["fresh"])
    cases = report["cases"]
    require(
        fresh == first["cases"].keys() and all(cases[i] == first["cases"][i] for i in fresh),
        "Prospective panel drift",
    )
    frozen = receipt.inputs.historical_reference()
    require(frozen.keys() == cases.keys() - fresh, "Development membership drift")
    for key in sorted(frozen):
        require(frozen[key] == cases[key]["reference"], "Historical receipt mismatch")
    for name, path in evaluate_atlas.OUTPUT.items():
        checked(ROOT / "reports", path, pins[name])
    matrix = {k: metrics.cells(c) for k, c in sorted(cases.items())}
    for key, data in (
        ("matrix", matrix),
        ("audit", receipt.audit(cases, matrix)),
        ("summary", metrics.summary(cases, fresh, matrix)),
    ):
        require(sha(serialize(data)) == pins[key], "Derived artifact drift " + key)
    for arm in metrics.DECISIONS:
        result = metrics.gate(cases, matrix, fresh, arm, None)
        require(result == report["pre_resource_decisions"][arm], "Decision drift")
    return cases, matrix, fresh


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--analysis-only",
        action="store_true",
        help="Explicitly omit the separate performance observation",
    )
    a = p.parse_args()
    cases, matrix, fresh = verify_artifacts()
    status = None
    if not a.analysis_only:
        from scripts.verify_atlas import TRIAL

        receipt_data = json.loads(checked(DATA, "resources.json", TRIAL))
        resources = benchmark_atlas.verify(receipt_data, cases)
        status = all(r["passed"] for r in resources.values())
    decisions = {arm: metrics.gate(cases, matrix, fresh, arm, status) for arm in metrics.DECISIONS}
    if not a.analysis_only:
        from scripts.verify_atlas import DECISION

        require(sha(serialize(decisions)) == DECISION, "Release decision drift")
    output = (
        ROOT / "reports" / ("atlas-review.json" if a.analysis_only else "atlas-release-v1.json")
    )
    output.write_bytes(serialize(decisions))
    print(len(cases), "cases", len(fresh), "prospective", sha(output.read_bytes()))
    for arm, r in decisions.items():
        print(arm, r["blockers"], "eligible", r["eligible_for_review"])


if __name__ == "__main__":
    main()

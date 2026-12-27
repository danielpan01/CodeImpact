"""Post-recording anchors and offline audit of Atlas observations.

The archived audit_atlas entry point referenced a nonexistent receipt.inputs.
Use the real provider directly and reconstruct *all* derived artifacts with
the sealed assembler. No change to a candidate, cohort or decision rule.
"""

import argparse
import json

from codeimpact.real_evaluate import require
from scripts import atlas_inputs as inputs
from scripts import atlas_metrics as metrics
from scripts import atlas_receipt as receipt
from scripts import benchmark_atlas, evaluate_atlas
from scripts.scope_study import ROOT, checked, serialize

PIN = "124e1049eb475bbc887c1b1adc5f7bda94c270ba9822e0d04ccb526722760739"
TRIAL = "e0d3d956a32a5f28ad879894cfba29586208c203e9e90e8fc116b21e4bfe6d53"
DECISION = "2c9d7560a93c7f490a68cb32f514963780c3f9702ac51462f43f224e36d4b442"


def development(cases, prospective, fresh_ids):
    historical = inputs.historical_reference()
    require(
        fresh_ids == sorted(prospective)
        and historical.keys().isdisjoint(prospective)
        and cases.keys() == historical.keys() | prospective.keys(),
        "Atlas membership drift",
    )
    require(all(cases[i] == c for i, c in prospective.items()), "First observation mismatch")
    require(
        all(cases[i]["reference"] == c for i, c in historical.items()),
        "Historical receipt mismatch",
    )
    return {i: cases[i] for i in historical}


def check_attempt(freeze, directory=inputs.DATA):
    """Authenticate the pre-prediction interruption alongside the successful seal."""
    attempt = directory / "attempt-1"
    initial = "db5fe8f85bcd08966413b66cc0618f5693058ecb99971be945f5ed662ca69902"
    original = json.loads(checked(attempt, "freeze.json", initial))
    current = json.loads(checked(directory, "freeze.json", freeze))
    adapter = "scripts/atlas_inputs.py"
    before = original["implementation"].pop(adapter)
    after = current["implementation"].pop(adapter)
    require(before != after and original == current, "Unexpected changes after reference failure")
    checked(attempt, "atlas_inputs.py.txt", before)
    checked(attempt, "fresh-first.json", receipt.sha(b""))
    checked(
        attempt, "error.txt", "6d266d529132060672b4b06a20c1f01e431f9fe4d10c77ac59da2d12a4085a81"
    )


def retained(cases):
    """Independently check the actual result of each projection, including safety vetoes.

    The frozen gate carries forward the predecessor's regression list.
    Check for a new fallback at the successor boundary separately.
    """
    fallback = {"conservative", "mixed", "unavailable"}
    losses = []
    for cid, case in sorted(cases.items()):
        categories = case["categories"]
        for ref in metrics.REFERENCES:
            for arm in metrics.OPTIONS:
                for sid, category in categories[ref].items():
                    if category in fallback or sid not in categories[arm]:
                        continue
                    current = categories[arm][sid]
                    if current in fallback or category == "direct" and current != "direct":
                        losses.append((cid, ref, arm, sid, category, current))
    return losses


def verify_artifacts():
    pins = evaluate_atlas.pins()
    check_attempt(pins["freeze"])
    report = evaluate_atlas.load()
    first = json.loads(checked(inputs.DATA, "fresh-first.json", pins["first"]))
    dev = development(report["cases"], first["cases"], report["fresh"])
    losses = retained(report["cases"])
    require(not losses, f"Additional evidence downgrade {losses[:1]}")
    rebuilt = receipt.assemble(dev, first)
    require(rebuilt.keys() == evaluate_atlas.OUTPUT.keys(), "Unexpected materialization")
    for key, path in evaluate_atlas.OUTPUT.items():
        require(
            serialize(rebuilt[key]) == checked(ROOT / "reports", path, pins[key]),
            "Reconstructed artifact mismatch " + key,
        )
    return report["cases"], rebuilt["matrix"], set(report["fresh"])


def decisions(trial):
    cases, matrix, fresh = verify_artifacts()
    status = None
    if trial is not None:
        raw = json.loads(checked(inputs.DATA, "resources.json", trial))
        status = all(row["passed"] for row in benchmark_atlas.verify(raw, cases).values())
    result = {arm: metrics.gate(cases, matrix, fresh, arm, status) for arm in metrics.DECISIONS}
    return result, len(cases), len(fresh)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis-only", action="store_true")
    args = parser.parse_args()
    from scripts import verify_atlas as anchors

    result, count, prospective = decisions(None if args.analysis_only else anchors.TRIAL)
    raw = serialize(result)
    digest = receipt.sha(raw)
    if not args.analysis_only:
        require(digest == anchors.DECISION, "Release decision drift")
    path = "atlas-review.json" if args.analysis_only else "atlas-release-v1.json"
    (ROOT / "reports" / path).write_bytes(raw)
    print(count, "cases", prospective, "prospective", digest)
    for arm, row in result.items():
        print(arm, row["blockers"], "eligible", row["eligible_for_review"])
    from scripts import review_atlas

    risk = review_atlas.review(evaluate_atlas.load()["cases"])
    (ROOT / "reports" / "atlas-supplement-v1.json").write_bytes(serialize(risk))
    print(
        "Supplemental safety veto",
        risk["veto"],
        "observed collisions",
        risk["observed_collisions"],
        "of",
        risk["observed_exclusions"],
    )
    print(
        "Eligible after safety review",
        not risk["veto"] and result["combined"]["eligible_for_review"],
    )


if __name__ == "__main__":
    main()

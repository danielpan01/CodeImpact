"""Offline v8 filename-dispatch successor on the frozen draft labels and Git trees."""

import argparse
import json

from codeimpact.fresh_evaluate import FILENAME_TRANSITION, descriptor_fixture_source_hash, file_hash
from codeimpact.github import import_data_tree
from codeimpact.models import Recommendation
from codeimpact.real_evaluate import Provenance, require
from scripts import evaluate_real_v8 as v8
from scripts.evaluate_schema_validation import stable_digest
from scripts.review_real_v4 import draft_labels

RECEIPT = v8.ROOT / "datasets/real-v8-successors/filename-dispatch-v1.json"
OUTPUT = v8.ROOT / "reports/real-v8-filename-dispatch-v1-evaluation.json"


def measure(*, reverse=False, descriptor_fixtures=False):
    cases, _, engines = v8.load_inputs(v8.DIRECTORY)
    require(file_hash(v8.DIRECTORY / "first-result.json") == v8.FIRST, "V8 first result changed")
    previous = v8.read(v8.DIRECTORY, "first-result.json")
    transition = v8.ROOT / FILENAME_TRANSITION
    sources = json.loads(transition.read_bytes())["current_sources_sha256"]
    for path, digest in sources.items():
        actual = file_hash(v8.safe_file(v8.ROOT, path))
        require(
            descriptor_fixture_source_hash(v8.ROOT, path, actual) == digest,
            f"Filename-dispatch source drift: {path}",
        )
    if descriptor_fixtures:
        from scripts.frozen_v8.descriptor_analyzer import analyze
    else:
        archive = v8.safe_file(v8.ROOT, "scripts/frozen_v8/filename_analyzer.py")
        require(
            file_hash(archive) == sources["src/codeimpact/analyzer.py"], "Filename analyzer drift"
        )
        from scripts.frozen_v8.filename_analyzer import analyze
    all_labels, all_ids = {}, set()
    result = {}
    for cid in sorted(cases, reverse=reverse):
        case = cases[cid][0]
        if reverse:
            for snapshot in (case.request.base, case.request.head):
                snapshot.files = dict(reversed(list(snapshot.files.items())))
        # load_inputs validated the recursive Git tree hashes against these exact snapshots.
        provenance = Provenance.model_validate(v8.read(v8.DIRECTORY, f"provenance/{cid}.json"))
        trees = (import_data_tree(provenance.base.tree), import_data_tree(provenance.head.tree))
        report = analyze(case.request, **engines["merged"]["settings"], vendor_trees=trees)
        current = v8.evidence(case, report)
        old = previous["evidence"][cid]["merged"]
        retained = {row["symbol"]: row for row in current["recommendations"]}
        removed = [row for row in old["recommendations"] if row["symbol"] not in retained]
        labels = {sid: label for sid, (label, _) in draft_labels(case).items()}
        require(
            all(labels[row["symbol"]] == "unaffected" for row in removed),
            "Affected or uncertain removal",
        )
        summary = v8.metrics(labels, retained.keys())
        all_labels.update({f"{cid}/{sid}": label for sid, label in labels.items()})
        all_ids.update(f"{cid}/{sid}" for sid in retained)
        edge_ids = {eid for row in removed for eid in row["evidence_edges"]}
        result[cid] = {
            "before_sha256": old["report_sha256"],
            "after_sha256": current["report_sha256"],
            "removed": removed,
            "removed_path_edges": [edge for edge in old["edges"] if edge["id"] in edge_ids],
            "metrics": summary,
        }
        # Reverse only the declared removals and their two derived counts.
        # The frozen digest then covers every retained score, graph edge, range,
        # revision, symbol, source file and unchanged recommendation.
        report.recommendations.extend(Recommendation.model_validate(row) for row in removed)
        report.recommendations.sort(key=lambda r: (-r.score, r.symbol))
        report.impacted = sorted([*report.impacted, *(row["symbol"] for row in removed)])
        for count in ("impacted", "recommended_tests"):
            report.stats[count] += len(removed)
        require(stable_digest(report) == old["report_sha256"], f"Unrelated report drift: {cid}")
    return {
        "name": "filename-dispatch-v1",
        "freeze_sha256": v8.FREEZE,
        "predecessor_sha256": v8.FIRST,
        "preservation_sha256": file_hash(transition),
        "label_status": previous["label_status"],
        "cases": result,
        "overall": v8.metrics(all_labels, all_ids),
    }


def replay(*, reverse=False):
    result = measure(reverse=reverse)
    require(result == json.loads(RECEIPT.read_bytes()), "Filename-dispatch receipt drift")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    result = replay(reverse=args.reverse)
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    OUTPUT.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for cid, case in result["cases"].items():
        print(cid, case["metrics"]["counts"], "removed", [r["symbol"] for r in case["removed"]])
    print("overall", result["overall"]["counts"])


if __name__ == "__main__":
    main()

"""Compare the consumed-generator proof with both original frozen Bracex reports."""

import argparse
import json

from codeimpact.fresh_evaluate import consumed_generator_source_hash
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_literal_parser_ranking as literal
from scripts import evaluate_real_fresh_method as original
from scripts.frozen_v8 import consumed_generator_analyzer as analyzer

DATA = budget.ROOT / "datasets/consumed-generator-v1"
PRESERVATION = budget.ROOT / "benchmarks/consumed-generator-v1-preservation.json"
ENGINE_PIN = "9b42f027cdcba66cc1663d3a3cae00a4de156466f7f1e15a27640a71147a9980"


def measure(*, reverse=False):
    budget.require(budget.file_hash(PRESERVATION) == ENGINE_PIN, "Generator engine receipt drift")
    for name, sha in json.loads(PRESERVATION.read_bytes())["current_sources_sha256"].items():
        budget.require(
            consumed_generator_source_hash(
                budget.ROOT, name, budget.file_hash(budget.safe_file(budget.ROOT, name))
            )
            == sha,
            f"Drift: {name}",
        )
    budget.require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/consumed_generator_analyzer.py")
        == json.loads(PRESERVATION.read_bytes())["current_sources_sha256"][
            "src/codeimpact/analyzer.py"
        ],
        "Archived generator analyzer drift",
    )
    old = original.replay(reverse=reverse)["engines"]["merged"]
    freeze, request, trees, labels = original.verified_inputs(original.DATA, reverse=reverse)
    new = original.ranked(request, analyzer, freeze["settings"], trees, labels)
    # Compare every graph edge, including constructor and independent module evidence.
    graphs = []
    for engine in (original.ENGINES["merged"], analyzer):
        report = engine.analyze(request, **freeze["settings"], vendor_trees=trees)
        graphs.append({edge.id: edge.model_dump(mode="json") for edge in report.edges})
    before, after = graphs
    changed = sorted(
        sid for sid in old["selected"] if old["witnesses"][sid] != new["witnesses"].get(sid)
    )
    budget.require(old["selected"] == new["selected"], "Unexpected selection drift")
    displacements = {}
    for k in budget.BUDGETS:
        prior, current = (row["budgets"][str(k)]["combined"]["picks"] for row in (old, new))
        displacements[str(k)] = {
            "added": [sid for sid in current if sid not in prior],
            "displaced": [sid for sid in prior if sid not in current],
        }

    def order(row):
        return sorted(row["selected"], key=lambda sid: (-row["witnesses"][sid]["score"], sid))

    return {
        "original_sha256": original.FIRST,
        "engine_receipt_sha256": ENGINE_PIN,
        "result": new,
        "changes": {
            sid: {
                "before": old["witnesses"][sid],
                "after": new["witnesses"][sid],
                "before_rank": order(old).index(sid) + 1,
                "after_rank": order(new).index(sid) + 1,
            }
            for sid in changed
        },
        "edges_added": [after[eid] for eid in sorted(after.keys() - before.keys())],
        "edges_removed": sorted(before.keys() - after.keys()),
        "edges_changed": sorted(
            eid for eid in before.keys() & after.keys() if before[eid] != after[eid]
        ),
        "combined_budget_delta": displacements,
    }


def replay(*, reverse=False):
    path = DATA / "successor.json"
    budget.require(budget.file_hash(path) == SUCCESSOR, "Generator successor receipt drift")
    result = measure(reverse=reverse)
    budget.require(result == json.loads(path.read_bytes()), "Generator measurement drift")
    budget.require(
        budget.file_hash(literal.DATA / "first-result.json") == literal.FIRST,
        "Historical parser receipt drift",
    )
    budget.require(
        literal.measure(reverse=reverse, engine=analyzer.analyze)
        == budget.read(literal.DATA, "first-result.json"),
        "Real parser control drift",
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    path = budget.ROOT / "reports/consumed-generator-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for sid, row in result["changes"].items():
        print(
            sid, "rank", row["before_rank"], "->", row["after_rank"], row["after"]["evidence_path"]
        )
    for k, delta in result["combined_budget_delta"].items():
        print(f"K={k}", delta)
    print(path)


SUCCESSOR = "fbc57c25c0ad88466ac613e1c3761eaa7604d2f7cbccc0cc69030ed93baf4c7c"

if __name__ == "__main__":
    main()

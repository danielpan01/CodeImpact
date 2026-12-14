"""Replay the bound-method successor against the frozen local-receiver results."""

import argparse
import json

from codeimpact.fresh_evaluate import bound_alias_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_local_receiver as previous
from scripts.frozen_v8 import bound_alias_analyzer as analyzer

original = previous.original
budget = previous.budget
DATA = budget.ROOT / "datasets/bound-alias-v1"
TRANSITION = budget.ROOT / "benchmarks/bound-alias-v1-preservation.json"
ENGINE = "ef204065e932d0f68aeb9875fdec32f7ce0fde737c50eae1c60c6511c026ea5d"
FIRST = "b1b894b601164cb92727838b798b46c828e8ebe3d39ef703e3ea6ebd84058926"
LOCAL = previous.LOCAL
ALIAS = previous.TEST + "::LegacyShortUUIDTest.test_random"


def measure(*, reverse=False):
    require(budget.file_hash(TRANSITION) == ENGINE, "Bound alias engine drift")
    pins = budget.read(TRANSITION.parent, TRANSITION.name)
    require(pins["previous_receipt_sha256"] == previous.ENGINE, "Broken predecessor pin")
    local = budget.read(previous.TRANSITION.parent, previous.TRANSITION.name)
    require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/bound_alias_analyzer.py")
        == local["current_sources_sha256"]["src/codeimpact/analyzer.py"],
        "Archived bound alias entry drift",
    )
    for path, sha in pins["current_sources_sha256"].items():
        require(
            bound_alias_source_hash(
                budget.ROOT, path, budget.file_hash(budget.safe_file(budget.ROOT, path))
            )
            == sha,
            f"Engine drift: {path}",
        )
    baseline = previous.replay(reverse=reverse)
    freeze, request, trees, labels = original.verified_inputs(original.DATA, reverse=reverse)
    isolated = request.model_copy(deep=True)
    isolated.head.files = request.base.files | {
        original.PRODUCTION: request.head.files[original.PRODUCTION]
    }
    settings = freeze["settings"]
    prior = original.ranked(request, previous.analyzer, settings, trees, labels)
    require(
        prior["report_sha256"] == baseline["projections"]["full"]["after_sha256"]
        and prior["witnesses"] == baseline["witnesses"],
        "Local receiver predecessor drift",
    )
    full = original.ranked(request, analyzer, settings, trees, labels)
    production = original.ranked(isolated, analyzer, settings, trees, labels)
    require(full == production, "Production projection drift")
    old, new = prior["witnesses"], full["witnesses"]
    require(
        old.keys() == new.keys() == labels.keys()
        and {sid for sid in old if old[sid] != new[sid]} == {LOCAL, ALIAS}
        and old[LOCAL] | {"score": 82} == new[LOCAL]
        and old[ALIAS]["kind"] == "conservative"
        and new[ALIAS]["score"] == 82
        and new[ALIAS]["evidence_path"] == [ALIAS, previous.METHOD]
        and new[ALIAS]["path_revision"] == "both"
        and not full["missed_affected"],
        "Unexpected recommendation delta",
    )
    graph = previous.check_graph(
        request,
        settings,
        trees,
        prior,
        full,
        engines=(previous.analyzer, analyzer),
        caller=ALIAS,
        lines=(64, 66),
        callee="random",
    )
    return {
        "freeze_sha256": original.FREEZE,
        "previous_result_sha256": previous.FIRST,
        "engine_receipt_sha256": ENGINE,
        "draft_labels": labels,
        "unreviewed": baseline["unreviewed"],
        "graph": graph,
        "projections": {
            "full": previous.budget_delta(prior, full),
            "production_only": previous.budget_delta(prior, production),
        },
        "previous_witnesses": {sid: old[sid] for sid in (LOCAL, ALIAS)},
        "witnesses": new,
        "evidence_edges": prior["evidence_edges"] | full["evidence_edges"],
    }


def replay(*, reverse=False):
    receipt = budget.safe_file(DATA, "successor.json")
    require(budget.file_hash(receipt) == FIRST, "Bound alias result drift")
    result = measure(reverse=reverse)
    require(result == budget.read(DATA, receipt.name), "Bound alias ranking drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true", help="Reverse snapshot file order")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/bound-alias-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for scope, data in result["projections"].items():
        for k, delta in data["budgets"].items():
            after = delta["after"]
            print(scope, f"K={k}", "picks", after["picks"], "missed", after["missed_affected"])
    print(output)

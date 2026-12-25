"""Predecessor-only measurement for predeclared source samples."""

import json

from codeimpact.real_evaluate import require
from scripts import evaluate_policy_transfer as old
from scripts import http_screen, transfer_corpus
from scripts.impact_audit import DATA, budget
from scripts.transfer_reference import serialize
from scripts.transfer_replay import run_case


def sample(group, opts):
    rows, ledger = http_screen.checked(group, opts)
    root = http_screen.DATA / ("group-" + group)
    items = {}
    for item in rows:
        cid = item[0]
        case = budget.read(root, cid + ".json")
        require(cid not in items, "Duplicate project case")
        items[cid] = (item, case["repository"], case["trace"])
    return items, ledger


def measure_a(*, reverse=False):
    opts, implementation = transfer_corpus.frozen(old.FREEZE)
    inputs, ledger = sample("a", opts)
    cases = {}
    for cid, (item, repository, trace) in inputs.items():
        cases[cid] = run_case(
            item, opts, implementation, repository, reverse=reverse, arms=("successor",)
        ) | {"trace": trace}
    return dict(
        version=1,
        search=ledger,
        settings=opts,
        policy_transfer=old.FIRST,
        implementation=implementation,
        cases=cases,
    )


if __name__ == "__main__":
    output = DATA / "stage-a-first.json"
    result = measure_a()
    if output.exists():
        require(output.read_bytes() == serialize(result), "A first result changed")
    else:
        with output.open("xb") as handle:
            handle.write(serialize(result))
    print(json.dumps(result["search"], sort_keys=True), budget.file_hash(output))

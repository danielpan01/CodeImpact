"""Replay policy-transfer-v1 entirely from local pins. No timing or upstream fetch in CI."""

import argparse
import hashlib
import json

from codeimpact.real_evaluate import require
from scripts import benchmark_policy_transfer as cost
from scripts import evaluate_annotation_impact as audit
from scripts import transfer_corpus, transfer_inventory, transfer_sources
from scripts.transfer_decision import decision
from scripts.transfer_reference import DATA, REFERENCES, ROOT, checked, serialize
from scripts.transfer_replay import group_result, result
from scripts.transfer_scores import aggregate
from scripts.transfer_validation import ENGINES

FREEZE = "f8db9c0f6d6b0f0757e30e2e6d28c8769147c960fabdc8103d1dc60315bfd2ff"
A_FIRST = "b385e00296ed52268c8b94cdda5f50fe15618e98b14e9baab35b8613aaf9dcb6"
B_FREEZE = "d303f6eadc11ebef53acda2ca606e6211ba9612211c39aedfe5d49a6a3297413"
B_FIRST = "d9ef5e34ee0876f2f8fd50f74c83e592a2437075609126343b0a4aa2f29c93dd"
RESOURCES = "4d7290d2853b2bb4b4dce42132dce68f64a6ca732bc268e5717d26d6d6aa743f"
FIRST = "d27615269fa8716de2e0c152e8dea10d0e9a02409d085cdbee045986a5f91367"


def first():
    return json.loads(checked(DATA, "first-result.json", FIRST))


def references_match(a):
    """Allow the extra setup metadata only if every first reference remains identical."""
    original = json.loads(checked(DATA, "group-a-first.json", A_FIRST))
    require(
        a.keys() == original.keys()
        and all(a[k] == v for k, v in original.items() if k != "cases")
        and a["cases"].keys() == original["cases"].keys(),
        "Group A population drift",
    )
    for cid, old in original["cases"].items():
        case = a["cases"][cid]
        for key, rows in old.items():
            if key in {"edges", "arms", "comparisons", "results"}:
                require(all(case[key][k] == r for k, r in rows.items()), "Blind reference changed")
            else:
                require(case[key] == rows, "Group A input drift")


def costs(cases):
    trials = json.loads(checked(DATA, "resources.json", RESOURCES))
    results = cost.assess(trials["cases"])
    require(trials["seed"] == "11" and trials["results"] == results, "Resource decision drift")
    reuse = json.loads((DATA / "reuse.json").read_bytes())
    require(
        set(reuse["hashes"]) == set(cost.REPEATED)
        and [r["reuse"] for r in reuse["trials"]] == [False, True, True, False],
        "Missing trials",
    )
    for name, hashes in reuse["hashes"].items():
        require(
            hashes == {k: result(cases[name], k)["report_sha256"] for k in REFERENCES},
            "Reused reference drift",
        )
    for name, row in trials["cases"].items():
        expected = (
            dict.fromkeys(cost.ARMS, audit.check_inputs()["traitlets"])
            if name == "traitlets"
            else {k: result(cases[name], k)["report_sha256"] for k in cost.ARMS}
        )
        require(row["hashes"] == expected, "Benchmark differs from replay")
    return results


def assemble(development, a, b):
    references_match(a)
    require(serialize(b) == checked(DATA, "group-b-first.json", B_FIRST), "Blind successor drift")
    checked(DATA, "group-b/freeze.json", B_FREEZE)
    groups = {group["group"]: list(group["cases"]) for group in (a, b)}
    captures = []
    for name, ids in groups.items():
        for cid in ids:
            captures.append(json.loads((DATA / f"group-{name}" / (cid + ".json")).read_bytes()))
    transfer_sources.distinct_providers(captures)
    cases = dict(development)
    for name, group in (("a", a), ("b", b)):
        for cid, case in group["cases"].items():
            require(cid not in cases, "Overlap between populations")
            cases[cid] = case | {"population": "group-" + name}
    resources = costs(cases)
    return dict(
        version="policy-transfer-v1",
        freeze_sha256=FREEZE,
        first_sha256={"a": A_FIRST, "b": B_FIRST},
        resources_sha256=RESOURCES,
        inventory_sha256=transfer_inventory.verify(),
        independent_review="pending",
        search={"a": a["search"], "b": b["search"]},
        cases=cases,
        totals=aggregate(cases),
        resources=resources,
        decision=decision(cases, groups, resources),
    )


def measure(*, reverse=False):
    opts, implementation = transfer_corpus.frozen(FREEZE)
    checked(DATA, "group-b/freeze.json", B_FREEZE)
    development = transfer_corpus.development(opts, implementation, reverse=reverse)
    a = group_result("a", opts, implementation, reverse=reverse, arms=ENGINES)
    b = group_result("b", opts, implementation, reverse=reverse, arms=("successor",))
    return assemble(development, a, b)


def replay(*, reverse=False):
    expected = checked(DATA, "first-result.json", FIRST)
    report = measure(reverse=reverse)
    require(serialize(report) == expected, "Policy transfer replay drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    report = replay(**vars(parser.parse_args()))
    path = ROOT / "reports/policy-transfer-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(serialize(report))
    print(len(report["cases"]), "cases", hashlib.sha256(path.read_bytes()).hexdigest())
    print(report["decision"]["blockers"] or "Eligible for integration review")

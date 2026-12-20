"""Offline comparison for a postponed import behind a test package alias."""

import argparse

from codeimpact import analyzer
from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_annotation_impact as audit
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_postponed_imports as previous
from scripts import package_alias as candidate
from scripts import search_package_alias as search
from scripts.benchmark_package_alias import assess
from scripts.evaluate_data_read_ties import pinned
from scripts.evaluate_fixture_instances import capture
from scripts.search_package_alias import DATA
from scripts.test_alias_controls import examples

FIRST = "1d19cdc1538854a64be341c07e3192a83d298baec032faf01ff3326e17736058"


def module_edit(pair):
    """One literal replacement on two copies of the pinned Tomli head."""
    request = pair.model_copy(deep=True)
    request.label = "tomli_module"
    request.base = request.head.model_copy(deep=True)
    package = "src/tomli/__init__.py"
    source = request.head.files[package]
    old = "TOMLDecodeError.__module__ = __name__"
    require(source.splitlines()[10] == old and source.count(old) == 1, "Projection drift")
    request.head.files[package] = source.replace(old, 'TOMLDecodeError.__module__ = "changed"')
    return request


def cases(opts):
    for q, settings, records in previous.original.inputs():
        require(opts == settings, "Historical policy drift")
        yield q.label, "development", q, records
    q, records = previous.holdout.fresh(opts)
    yield q.label, "development", q, records
    for key, (pair, labels) in examples().items():
        yield "control-" + key, "authored", pair, audit.source_records(pair, labels)
    projection = module_edit(q)
    projected = budget.read(DATA, "labels.json")["cases"]["tomli_module"]
    for sid, row in projected.items():
        require(
            row["spans"] == dict.fromkeys(["base", "head"], records[sid]["spans"]["head"])
            and not row["direct_edit"]
            and row["rationale"],
            "Projected label drift",
        )
    yield projection.label, "authored", projection, projected
    control, labels = search.boundary(opts)
    yield control.label, "boundary", control, labels


def compare(pair, records, opts, population, expected):
    labels = {s: r["label"] for s, r in records.items()}
    require(
        set(budget.source_inventory(pair.head, policy=opts["policy"])["discovered_ids"])
        == labels.keys()
        and set(labels.values()) <= {"affected", "unaffected", "uncertain"},
        "Incomplete labels",
    )
    baseline, old = capture(analyzer, pair, opts)
    require(expected is None or old["report_sha256"] == expected, "Historical baseline drift")
    current, new = capture(candidate, pair, opts)
    before, after = old["witnesses"], new["witnesses"]
    removed = before.keys() - after.keys()
    proof = candidate.exclusions(pair, baseline)
    require(
        proof.keys() == removed
        and before.keys() <= labels.keys()
        and list(after.items()) == [(s, w) for s, w in before.items() if s not in removed],
        "Changed surviving path, order or score",
    )
    omit = {"recommendations", "impacted", "stats"}
    require(
        baseline.model_dump(exclude=omit) == current.model_dump(exclude=omit)
        and current.impacted == [s for s in baseline.impacted if s not in removed]
        and current.stats["recommended_tests"] == len(after)
        and current.stats["impacted"] == len(current.impacted),
        "Graph or impact drift",
    )
    if population == "boundary":
        require(not removed, "Boundary control lost evidence")
    direct = {s for s, r in records.items() if r["direct_edit"]}
    scopes = {}
    for key, excluded in zip(audit.POOLS, (direct, set()), strict=True):
        group = {s: v for s, v in labels.items() if s not in excluded}
        scopes[key] = audit.score_scope(
            group, *([s for s in rows if s in group] for rows in (before, after))
        )
    protected = {s for s in before if labels[s] != "unaffected"}
    if population == "authored":
        protected.update(s for s, v in labels.items() if v == "affected")
    used = {e for w in before.values() for e in w["evidence_edges"]}
    used.update(
        link["edge"]
        for row in proof.values()
        for side in ("before", "after")
        for link in row[side]["siblings"]
    )
    return dict(
        population=population,
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        report_sha256=[old["report_sha256"], new["report_sha256"]],
        labels=labels,
        direct=sorted(direct),
        removed=sorted(removed),
        retained=list(after),
        added=sorted(after.keys() - before.keys()),
        lost_protected=sorted(protected - after.keys()),
        proof=proof,
        witnesses=before,
        evidence_edges={e: old["evidence_edges"][e] for e in sorted(used)},
        **scopes,
    )


def measure(*, reverse=False):
    opts = search.settings()
    require(opts == previous.holdout.settings(), "Policy drift")
    history = pinned(previous.DATA, "first-result.json", previous.FIRST)
    baselines = {
        cid: c["report_sha256"][0]
        for cid, c in history["cases"].items()
        if c["population"] != "authored"
    }
    resource = budget.read(DATA, "resources.json")
    results = assess(resource["cases"])
    require(
        results == resource["results"]
        and resource["cases"]["traitlets"]["hashes"]["baseline"]
        == audit.check_inputs()["traitlets"],
        "Resource receipt drift",
    )
    measured = {}
    for cid, population, pair, records in cases(opts):
        require(cid not in measured, "Duplicate case")
        if reverse:
            for snapshot in (pair.base, pair.head):
                snapshot.files = dict(reversed(snapshot.files.items()))
        measured[cid] = compare(pair, records, opts, population, baselines.get(cid))
    require(
        baselines.keys() == {k for k, v in measured.items() if v["population"] == "development"}
        and measured["tomli_load"]["report_sha256"]
        == [resource["cases"]["tomli_load"]["hashes"][k] for k in ("baseline", "candidate")],
        "Development population or timed result drift",
    )
    decision = previous.decision(measured, results)
    return dict(
        freeze_sha256=search.FREEZE,
        validation_freeze_sha256=search.VALIDATION,
        previous_sha256=previous.FIRST,
        independent_review="pending",
        cases=measured,
        resource_results=results,
        transfer="unmeasured" if not decision["fresh_false_positives_removed"] else "measured",
        decision=decision,
    )


def replay(*, reverse=False):
    pinned(DATA, "first-result.json", FIRST)
    report = measure(reverse=reverse)
    require(
        audit.serialize(report) == (DATA / "first-result.json").read_bytes(),
        "Test package alias replay drift",
    )
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(**vars(parser.parse_args()))
    path = budget.ROOT / "reports/test-package-alias-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(audit.serialize(result))
    print(len(result["cases"]), "cases", budget.file_hash(path))
    print("Transfer", result["transfer"], result["decision"])

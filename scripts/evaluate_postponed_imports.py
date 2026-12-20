"""Replay a frozen, offline test of postponed typing imports behind package exports."""

import argparse

from codeimpact import analyzer
from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_annotation_impact as prior
from scripts import evaluate_fixed_budget as budget
from scripts import postponed_holdout as holdout
from scripts import postponed_imports as candidate
from scripts import search_annotation_impact as original
from scripts.benchmark_postponed_imports import assess
from scripts.evaluate_data_read_ties import pinned
from scripts.evaluate_fixture_instances import capture
from scripts.postponed_controls import examples
from scripts.search_postponed_imports import DATA

FIRST = "bcf27ca9579dd8ce87e6bf39f96b0e5cfd5180a2b8d1938fedf20865c5a0a2fb"


def compare(pair, opts, records, *, population, reverse, expected=None):
    if reverse:
        for snapshot in (pair.base, pair.head):
            snapshot.files = dict(reversed(snapshot.files.items()))
    labels = {s: r["label"] for s, r in records.items()}
    require(
        set(labels.values()) <= {"affected", "unaffected", "uncertain"}
        and set(budget.source_inventory(pair.head, policy=opts["policy"])["discovered_ids"])
        == labels.keys(),
        "Incomplete head labels",
    )
    baseline, old = capture(analyzer, pair, opts)
    require(expected is None or old["report_sha256"] == expected, "Original baseline drift")
    current, new = capture(candidate, pair, opts)
    before, after = old["witnesses"], new["witnesses"]
    removed = before.keys() - after.keys()
    proof = candidate.exclusions(pair, baseline)
    # Only witnesses with complete bilateral proof may disappear. All others
    # must survive in the same order, with the very same scores and paths.
    require(
        removed == proof.keys()
        and before.keys() <= labels.keys()
        and list(after.items()) == [(s, w) for s, w in before.items() if s not in removed],
        "Unexpected selection or changed witness",
    )
    omit = {"recommendations", "impacted", "stats"}
    require(
        baseline.model_dump(exclude=omit) == current.model_dump(exclude=omit)
        and current.impacted == [s for s in baseline.impacted if s not in removed]
        and current.stats["recommended_tests"] == len(after)
        and current.stats["impacted"] == len(current.impacted),
        "Unexpected graph or impact drift",
    )
    direct = {s for s, r in records.items() if r["direct_edit"]}
    scopes = {}
    for name, excluded in zip(prior.POOLS, (direct, set()), strict=True):
        group = {s: v for s, v in labels.items() if s not in excluded}
        scopes[name] = prior.score_scope(
            group, *([s for s in rows if s in group] for rows in (before, after))
        )
    used = {e for row in before.values() for e in row["evidence_edges"]}
    protected = {s for s in before if labels[s] != "unaffected"}
    if population == "authored":
        protected.update(s for s, v in labels.items() if v == "affected")
    return dict(
        population=population,
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        report_sha256=[old["report_sha256"], new["report_sha256"]],
        labels=labels,
        direct=sorted(direct),
        removed=sorted(removed),
        retained=list(after),
        added=[],
        lost_protected=sorted(protected - after.keys()),
        proof=proof,
        witnesses=before,
        evidence_edges={e: old["evidence_edges"][e] for e in sorted(used)},
        **scopes,
    )


def decision(cases, resources):
    losses = {
        cid: dict(
            protected=c["lost_protected"], **{p: c[p]["lost_affected_slots"] for p in prior.POOLS}
        )
        for cid, c in cases.items()
        if c["lost_protected"] or any(c[p]["lost_affected_slots"] for p in prior.POOLS)
    }
    gain = {
        cid: [s for s in c["removed"] if c["labels"][s] == "unaffected"]
        for cid, c in cases.items()
        if c["population"] == "fresh"
    }
    costs = [name for name in sorted(resources) if not resources[name]["passed"]]
    return dict(
        fresh_false_positives_removed=gain,
        preservation_failures=losses,
        resource_failures=costs,
        promotion_supported=any(gain.values()) and not losses and not costs,
    )


def measure(*, reverse=False):
    opts = holdout.settings()
    large = prior.check_inputs()["traitlets"]
    history = pinned(prior.DATA, "first-result.json", prior.FIRST)
    timing = budget.read(DATA, "resources.json")
    resources = assess(timing["cases"])
    require(
        timing["results"] == resources
        and timing["cases"]["traitlets"]["hashes"]["baseline"] == large,
        "Resource receipt drift",
    )
    pair, labels = holdout.fresh(opts)
    cases = {}
    for q, settings, records in original.inputs():
        require(opts == settings, "Policy drift")
        cases[q.label] = compare(
            q,
            opts,
            records,
            population="development",
            reverse=reverse,
            expected=history["cases"][q.label]["report_sha256"][0],
        )
    require(list(cases) == history["holdout_order"], "Original sample drift")
    io = cases["tomli_io"]
    require(
        io["report_sha256"]
        == [timing["cases"]["tomli_io"]["hashes"][s] for s in ("baseline", "candidate")],
        "Qualifying report drift",
    )
    for name, (request, labels_by_id) in examples().items():
        cases["control-" + name] = compare(
            request,
            opts,
            prior.source_records(request, labels_by_id),
            population="authored",
            reverse=reverse,
        )
    require(pair.label not in cases, "Repeated holdout")
    cases[pair.label] = compare(pair, opts, labels, population="fresh", reverse=reverse)
    return dict(
        freeze_sha256=holdout.FREEZE,
        holdout_freeze_sha256=holdout.HOLDOUT,
        original_sha256=prior.FIRST,
        independent_review="pending",
        cases=cases,
        resource_results=resources,
        decision=decision(cases, resources),
    )


def replay(*, reverse=False):
    expected = pinned(DATA, "first-result.json", FIRST)
    result = measure(reverse=reverse)
    require(
        result == expected and prior.serialize(result) == (DATA / "first-result.json").read_bytes(),
        "Postponed import replay drift",
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(**vars(parser.parse_args()))
    path = budget.ROOT / "reports/postponed-imports-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(prior.serialize(result))
    print(len(result["cases"]), "cases", budget.file_hash(path))
    print(result["decision"])

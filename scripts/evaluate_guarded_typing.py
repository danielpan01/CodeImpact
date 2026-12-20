"""Replay the guarded typing experiment on pinned sources, without network access."""

import argparse

from codeimpact import analyzer
from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_annotation_impact as audit
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_package_alias as parent
from scripts import guarded_typing as candidate
from scripts import guarded_validation as validation
from scripts.benchmark_guarded_typing import assess
from scripts.evaluate_data_read_ties import pinned
from scripts.evaluate_fixture_instances import capture
from scripts.guarded_controls import examples
from scripts.guarded_views import FIRST_PICK, projections
from scripts.search_guarded_typing import DATA

FIRST = "ba688e9693f80ea6ee645d3a010d00de570800233218495b64934ba801714fe8"


def development(opts):
    for cid, population, pair, records in parent.cases(opts):
        yield cid, "regression" if population != "authored" else population, pair, records
        if cid == "humanize_private":
            for view, labels in projections(pair, records):
                yield view.label, "derived", view, labels
    for key, (pair, labels) in examples().items():
        yield "guard-" + key, "authored", pair, audit.source_records(pair, labels)


def compare(pair, records, opts, population, previous):
    labels = {s: r["label"] for s, r in records.items()}
    require(
        set(budget.source_inventory(pair.head, policy=opts["policy"])["discovered_ids"])
        == labels.keys()
        and set(labels.values()) <= {"affected", "unaffected", "uncertain"},
        "Incomplete inventory",
    )
    baseline, old = capture(analyzer, pair, opts)
    current, new = capture(candidate, pair, opts)
    before, after = old["witnesses"], new["witnesses"]
    if previous:
        require(
            previous["labels"] == labels
            and previous["report_sha256"][0] == old["report_sha256"]
            and previous["witnesses"] == before,
            "Historical witness or label drift",
        )
    changes = candidate.refinements(pair, baseline)
    removed = before.keys() - after.keys()
    replaced = {s for s in before.keys() & after.keys() if before[s] != after[s]}
    require(
        before.keys() <= labels.keys()
        and after.keys() <= before.keys()
        and changes.keys() == removed | replaced,
        "Missing proof or unexpected recommendation",
    )
    for sid, (_, alternate) in changes.items():
        if alternate is None:
            require(sid in removed, "Unexpected survivor")
        else:
            require(
                alternate.model_dump(mode="json")
                == {k: v for k, v in after[sid].items() if k != "kind"},
                "Wrong replacement path",
            )
    omit = {"stats", "impacted", "recommendations"}
    require(
        baseline.model_dump(exclude=omit) == current.model_dump(exclude=omit)
        and current.impacted == [s for s in baseline.impacted if s not in removed]
        and current.stats["impacted"] == len(current.impacted)
        and current.stats["recommended_tests"] == len(after)
        and list(after) == sorted(after, key=lambda k: (-after[k]["score"], k)),
        "Impact, ordering or graph drift",
    )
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
    used = {e for rows in (before, after) for w in rows.values() for e in w["evidence_edges"]}
    proof = {s: r for s, (r, _) in changes.items()}
    used.update(e for p in proof.values() for e in p.get("companion_edges", []))
    return dict(
        population=population,
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        report_sha256=[old["report_sha256"], new["report_sha256"]],
        labels=labels,
        direct=sorted(direct),
        removed=sorted(removed),
        added=[],
        retained=list(after),
        lost_protected=sorted(protected - after.keys()),
        proof=proof,
        witnesses=before,
        replacements={s: after[s] for s in sorted(replaced)},
        evidence_edges={e: old["evidence_edges"][e] for e in sorted(used)},
        **scopes,
    )


def fate(cases):
    full = cases["humanize_private"]
    narrow = cases["humanize_annotation"]
    rest = cases["humanize_companions"]
    require(
        full["witnesses"][FIRST_PICK] == narrow["witnesses"][FIRST_PICK]
        and full["replacements"][FIRST_PICK] == rest["witnesses"][FIRST_PICK],
        "Independent projections disagree",
    )
    return dict(
        symbol=FIRST_PICK,
        baseline_rank=full["whole_head"]["baseline"]["ranked_ids"].index(FIRST_PICK) + 1,
        candidate_rank=full["retained"].index(FIRST_PICK) + 1,
        before=full["witnesses"][FIRST_PICK],
        after=full["replacements"][FIRST_PICK],
    )


def measure(*, reverse=False):
    opts = validation.settings()
    history = pinned(parent.DATA, "first-result.json", parent.FIRST)["cases"]
    resource = budget.read(DATA, "resources.json")
    results = assess(resource["cases"])
    require(
        results == resource["results"]
        and resource["cases"]["traitlets"]["hashes"]["baseline"]
        == audit.check_inputs()["traitlets"],
        "Resource receipt drift",
    )
    cases = {}
    for cid, population, pair, records in [*development(opts), *validation.fresh(opts)]:
        require(cid not in cases, "Repeated case")
        if reverse:
            for snapshot in pair.base, pair.head:
                snapshot.files = dict(reversed(snapshot.files.items()))
        cases[cid] = compare(pair, records, opts, population, history.get(cid))
    require(
        history.keys() <= cases.keys()
        and cases["humanize_private"]["report_sha256"]
        == [resource["cases"]["humanize_private"]["hashes"][k] for k in ("baseline", "candidate")],
        "Regression scope or timed report drift",
    )
    decision = parent.previous.decision(cases, results)
    return dict(
        freeze_sha256=validation.FREEZE,
        validation_freeze_sha256=validation.VALIDATION,
        previous_sha256=parent.FIRST,
        independent_review="pending",
        cases=cases,
        first_pick=fate(cases),
        resource_results=results,
        transfer="measured" if decision["fresh_false_positives_removed"] else "unmeasured",
        decision=decision,
    )


def replay(*, reverse=False):
    pinned(DATA, "first-result.json", FIRST)
    report = measure(reverse=reverse)
    require(
        audit.serialize(report) == (DATA / "first-result.json").read_bytes(),
        "Guarded typing replay drift",
    )
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(**vars(parser.parse_args()))
    path = budget.ROOT / "reports/guarded-typing-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(audit.serialize(result))
    print(len(result["cases"]), "cases", budget.file_hash(path))
    print("Transfer", result["transfer"], result["decision"])

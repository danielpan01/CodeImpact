"""Two-reference replay of the frozen initialization experiment."""

import argparse
import hashlib
from itertools import chain

from codeimpact import analyzer
from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_annotation_impact as audit
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_guarded_typing as previous
from scripts import guarded_typing
from scripts import initialization_impact as candidate
from scripts import initialization_validation as validation
from scripts.benchmark_initialization import assess
from scripts.evaluate_data_read_ties import pinned
from scripts.evaluate_fixture_instances import capture
from scripts.evaluate_postponed_imports import decision
from scripts.initialization_controls import examples, projections
from scripts.search_initialization import DATA

FIRST = "d17a5d5aee655ba0f5d3768d58d2ed4af84dad67aceebc51ce905e964b0cc3c0"
FIRST_SIZE = 4_984_939
REFERENCES = ("shipped", "previous")


def development(opts):
    for cid, population, pair, records in previous.development(opts):
        yield cid, population, pair, records
        if cid == "humanize_private":
            for view, labels in projections(pair, records):
                yield view.label, "derived", view, labels
    for key, (pair, labels) in examples().items():
        yield "init-" + key, "authored", pair, audit.source_records(pair, labels)


def comparison(before, after, labels, direct, population):
    replaced = {s for s in before.keys() & after.keys() if before[s] != after[s]}
    protected = {s for s in before if labels[s] != "unaffected"}
    if population == "authored":
        protected.update(s for s, v in labels.items() if v == "affected")
    scopes = {}
    for pool, excluded in zip(audit.POOLS, (direct, set()), strict=True):
        group = {s: v for s, v in labels.items() if s not in excluded}
        old, new = ([s for s in rows if s in group] for rows in (before, after))
        scores = audit.score_scope(group, old, new)
        scores["displacements"] = {
            str(k): dict(
                exited=[s for s in old[:k] if s not in new[:k]],
                entered=[s for s in new[:k] if s not in old[:k]],
            )
            for k in budget.BUDGETS
        }
        scopes[pool] = scores
    return dict(
        population=population,
        labels=labels,
        removed=sorted(before.keys() - after.keys()),
        retained=list(after),
        added=sorted(after.keys() - before.keys()),
        replacements={s: dict(old=before[s], new=after[s]) for s in sorted(replaced)},
        lost_protected=sorted(protected - after.keys()),
        **scopes,
    )


def compare(pair, opts, population, records, historical):
    labels = {s: r["label"] for s, r in records.items()}
    direct = {s for s, r in records.items() if r["direct_edit"]}
    require(
        set(budget.source_inventory(pair.head, policy=opts["policy"])["discovered_ids"])
        == labels.keys()
        and set(labels.values()) <= {"affected", "unaffected", "uncertain"},
        "Incomplete labels",
    )
    arms = [capture(engine, pair, opts) for engine in (analyzer, guarded_typing, candidate)]
    hashes = {
        k: v["report_sha256"] for k, (_, v) in zip((*REFERENCES, "candidate"), arms, strict=True)
    }
    baseline, parent, current = [report for report, _ in arms]
    old, prior, new = [v["witnesses"] for _, v in arms]
    if historical:
        require(
            [hashes[s] for s in REFERENCES] == historical["report_sha256"]
            and old == historical["witnesses"]
            and labels == historical["labels"]
            and prior
            == {s: historical["replacements"].get(s, old[s]) for s in historical["retained"]}
            and list(prior) == historical["retained"],
            "Historical comparison drift",
        )
    omit = {"stats", "recommendations", "impacted"}
    require(
        baseline.model_dump(exclude=omit)
        == parent.model_dump(exclude=omit)
        == current.model_dump(exclude=omit)
        and new.keys() <= prior.keys() <= old.keys() <= labels.keys(),
        "Unexpected graph or selection change",
    )
    removed = prior.keys() - new.keys()
    require(
        current.impacted == [s for s in parent.impacted if s not in removed]
        and current.stats["recommended_tests"] == len(new)
        and current.stats["impacted"] == len(current.impacted),
        "Impact drift",
    )
    changes = candidate.refinements(pair, parent)
    require(changes.keys() == removed | {s for s in new if new[s] != prior[s]}, "Missing proof")
    used = {e for w in old.values() for e in w["evidence_edges"]}
    for rows in prior, new:
        used.update(e for w in rows.values() for e in w["evidence_edges"])
    for sid, (evidence, alternate) in changes.items():
        require(
            (alternate is None and sid in removed)
            or (
                alternate is not None
                and alternate.path_revision == "both"
                and alternate.model_dump(mode="json")
                == {k: v for k, v in new[sid].items() if k != "kind"}
            ),
            "Unsupported replacement",
        )
        for stage in evidence.values():
            for key in ("verified_edges", "imports", "postponed_dependencies"):
                used.update(stage.get(key, []))
    return dict(
        population=population,
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        report_sha256=hashes,
        direct=sorted(direct),
        witnesses=new,
        removed_witnesses={s: old[s] for s in sorted(old.keys() - new.keys())},
        evidence_edges={e: arms[0][1]["evidence_edges"][e] for e in sorted(used)},
        proof={k: v[0] for k, v in changes.items()},
        vs_shipped=comparison(old, new, labels, direct, population),
        vs_previous=comparison(prior, new, labels, direct, population),
    )


def release(cases, resources):
    results = {
        key: decision({cid: v["vs_" + key] for cid, v in cases.items()}, resources)
        for key in REFERENCES
    }
    common = results["previous"]["fresh_false_positives_removed"]
    gains = {
        cid: sorted(set(ids) & set(results["shipped"]["fresh_false_positives_removed"][cid]))
        for cid, ids in common.items()
    }
    return dict(
        comparisons=results,
        new_fresh_removals=gains,
        promotion_supported=any(gains.values())
        and all(v["promotion_supported"] for v in results.values()),
    )


def measure(*, reverse=False):
    opts = validation.settings()
    history = pinned(previous.DATA, "first-result.json", previous.FIRST)["cases"]
    costs = budget.read(DATA, "resources.json")
    results = assess(costs["cases"])
    require(
        results == costs["results"]
        and set(costs["cases"]["traitlets"]["hashes"].values())
        == {audit.check_inputs()["traitlets"]},
        "Resource drift",
    )
    cases = {}
    for cid, population, pair, records in chain(development(opts), validation.fresh(opts)):
        require(cid not in cases, "Duplicate input")
        if reverse:
            for snapshot in pair.base, pair.head:
                snapshot.files = dict(reversed(snapshot.files.items()))
        cases[cid] = compare(pair, opts, population, records, history.get(cid))
    require(
        history.keys() <= cases.keys()
        and cases["humanize_private"]["report_sha256"]
        == costs["cases"]["humanize_private"]["hashes"],
        "Regression or timed report drift",
    )
    verdict = release(cases, results)
    return dict(
        freeze_sha256=validation.FREEZE,
        validation_freeze_sha256=validation.VALIDATION,
        previous_sha256=previous.FIRST,
        independent_review="pending",
        cases=cases,
        resource_results=results,
        decision=verdict,
    )


def replay(*, reverse=False):
    # The two-reference receipt exceeds the single-reference metadata cap.
    # Bound just this artifact by the exact length of its original serialization.
    with budget.safe_file(DATA, "first-result.json").open("rb") as file:
        expected = file.read(FIRST_SIZE + 1)
    require(
        len(expected) == FIRST_SIZE and hashlib.sha256(expected).hexdigest() == FIRST,
        "Initialization receipt drift",
    )
    report = measure(reverse=reverse)
    require(
        audit.serialize(report) == expected,
        "Initialization replay drift",
    )
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(**vars(parser.parse_args()))
    path = budget.ROOT / "reports/initialization-impact-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(audit.serialize(result))
    print(len(result["cases"]), "cases", hashlib.sha256(path.read_bytes()).hexdigest())
    print(result["decision"])

"""Verified development replay and independently sealed source-only holdout."""

import hashlib
import json

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    benchmark_package,
    benchmark_scope,
    http_dispatch,
    impact_metrics,
    impact_replay,
    package_engine,
    package_metrics,
    scope_screen,
)
from scripts import evaluate_module_scope as previous
from scripts import scope_study as base
from scripts.scope_study import ROOT, checked, digest, serialize, transfer, transfer_corpus
from scripts.transfer_scores import LIMITS, POOLS

DATA = ROOT / "datasets/package-dispatch-v1"


def manifest():
    base.check_freeze(previous.FREEZE)
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    scripts = (
        "package_engine",
        "package_exports",
        "package_registry",
        "package_registry_source",
        "package_formatter",
        "package_study",
        "package_metrics",
        "benchmark_package",
        "benchmark_scope",
        "scope_safety",
        "evaluate_module_scope",
        "scope_study",
        "scope_screen",
        "impact_metrics",
        "impact_replay",
        "evaluate_fixed_budget",
    )
    files = [ROOT / "scripts" / (name + ".py") for name in scripts]
    return dict(
        version=1,
        revision="c166c103339d0352fd7170f66490bfd911490ed3",
        files={str(p.relative_to(ROOT)): digest(p) for p in [*files, DATA / "RELEASE.md"]},
        parent_freeze=previous.FREEZE,
        parent_first=previous.FIRST,
        settings=opts,
        identity=identity,
        arms=list(package_metrics.ARMS),
        limits=benchmark_package.LIMITS,
        pools=list(POOLS),
        budgets=list(LIMITS),
    )


def source_pin():
    paths = sorted((DATA / "screen").rglob("*"))
    require(paths and not any(p.is_symlink() for p in paths), "Invalid holdout inventory")
    return {
        str(p.relative_to(ROOT)): digest(p)
        for p in [*paths, ROOT / "scripts/package_screen.py"]
        if p.is_file()
    }


def seals(freeze, source):
    require(checked(DATA, "freeze.json", freeze) == serialize(manifest()), "Candidate freeze drift")
    require(checked(DATA, "sources.json", source) == serialize(source_pin()), "Source drift")


def evaluate(item, old, opts, *, reverse=False, cold=False, signatures=None):
    cid, _, pair, records, meta = item
    if reverse:
        for snapshot in (pair.base, pair.head):
            snapshot.files = dict(reversed(snapshot.files.items()))
    require(
        old["inputs_sha256"] == canonical_hash(pair.model_dump(mode="json"))
        and old["labels"] == {s: r["label"] or "unclassified" for s, r in records.items()}
        and old["direct"] == sorted(s for s, r in records.items() if r["direct_edit"]),
        "Input drift " + cid,
    )
    run = package_engine.Experiment(meta, cold=cold, signatures=signatures)
    report = run.analyze(pair, **opts)
    run.validate()
    require(
        benchmark_scope.signature(run.parent) == old["combined"]
        and run.parent.orders == {k: old["orders"][k] for k in run.parent.orders},
        "Scope order, veto or witness drift " + cid,
    )
    inherited = http_dispatch.witnesses(run.parent.report)
    current = http_dispatch.witnesses(report)
    require(
        all(
            current[s]["evidence_path"] == w["evidence_path"] and current[s]["kind"] == w["kind"]
            for s, w in inherited.items()
        )
        and current.keys() - inherited.keys() == run.added.keys(),
        "Inherited path drift " + cid,
    )
    orders = {a: old["orders"][a] for a in package_metrics.REFERENCES if a != "scope"}
    orders.update(scope=old["orders"]["combined"], **run.orders)
    return dict(
        repository=old["repository"],
        population=old["population"],
        inputs_sha256=old["inputs_sha256"],
        labels=old["labels"],
        direct=old["direct"],
        changes=old["changes"],
        reference_digests=old["reference_digests"]
        | dict(http=old["http_digest"], scope=old["combined"]["report"]),
        combined=benchmark_package.signature(run),
        orders=orders,
        prior_exclusions=old["prior_exclusions"],
        weaker=old["weaker"],
        witnesses=current,
        edges=base.ranges(report.edges),
        public=run.public,
        registry=run.registry,
        formatter=run.formatter,
        added=run.added,
    )


def development(*, reverse=False, cold=False):
    frozen = previous.load()["cases"]
    if cold:
        history = base.history(reverse=reverse, cold=True)
        earlier = base.fresh(previous.FREEZE, previous.SOURCE, reverse=reverse, cold=True)
        require(serialize(history | earlier["cases"]) == serialize(frozen), "Cold reference drift")
    opts, _ = transfer_corpus.frozen(transfer.FREEZE)
    cases = {}
    for stage in ("history", "controls", "a", "b"):
        for item, repo, population, _ in impact_replay.sources(stage, opts):
            cid = item[0]
            old = frozen[cid]
            require(
                old["repository"] == repo and old["population"] == population and cid not in cases,
                "Case identity drift",
            )
            cases[cid] = evaluate(item, old, opts, reverse=reverse, cold=cold)
    for cid, pair, _ in scope_screen.load():
        annotation = scope_screen.annotations(cid)
        item = (cid, "fresh", pair, annotation["labels"], {})
        # The prior release seals the source, prefix inventory and
        # provenance. Never let a new project inherit these byte facts.
        record = json.loads((scope_screen.DATA / (cid + ".json")).read_bytes())
        require(
            record["inputs"] == pair.model_dump(mode="json", exclude={"label"}), "Detached fixture"
        )
        row = evaluate(
            item,
            frozen[cid],
            opts,
            reverse=reverse,
            cold=cold,
            signatures=record.get("fixture_signatures", {}),
        )
        cases[cid] = row | dict(
            population="scope-sample", kind=annotation["kind"], operation=annotation["operation"]
        )
    require(cases.keys() == frozen.keys() and len(cases) == 392, "Development set changed")
    return cases


def fresh(freeze, source, *, reverse=False, cold=False):
    seals(freeze, source)
    previous.load()
    from scripts import package_screen

    summary = package_screen.verify()
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    cases = {}
    for cid, pair, labels in package_screen.load():
        note = package_screen.annotations(cid)
        require(
            cid not in cases
            and cid.startswith("pkg_")
            and labels == {s: r["label"] for s, r in note["labels"].items()},
            "Holdout drift",
        )
        item = (cid, "fresh", pair, note["labels"], {})
        old = base.evaluate(item, cid, "fresh", None, opts, identity, reverse=reverse, cold=cold)
        row = evaluate(item, old, opts, cold=cold)
        cases[cid] = row | dict(operation=note["operation"], kind=note["kind"], reference=old)
    return dict(
        version=1, review="draft", freeze=freeze, source=source, screen=summary, cases=cases
    )


def resources(pin, cases):
    trial = json.loads(checked(DATA, "resources.json", pin))
    earlier = json.loads(checked(base.DATA, "resources.json", previous.RESOURCES))
    assessment = benchmark_package.assess(trial["cases"])
    require(trial["seed"] == 11 and assessment == trial["results"], "Resource decision drift")
    for cid, pair, opts, meta in benchmark_scope.workloads():
        expected = earlier["cases"][cid]["hashes"].copy()
        expected["scope"] = expected.pop("combined")
        if cid == "traitlets":
            engine = package_engine.Experiment(meta, cold=True)
            engine.analyze(pair, **opts)
            engine.validate()
            combined = benchmark_package.signature(engine)
        else:
            combined = cases[cid]["combined"]
        require(
            combined["parent"] == expected["scope"]
            and trial["cases"][cid]["hashes"] == expected | dict(combined=combined),
            "Trial identity drift " + cid,
        )
    return assessment


def assemble(history, blind, resource_pin):
    require(not history.keys() & blind["cases"].keys(), "Overlapping samples")
    cases = history | blind["cases"]
    results = resources(resource_pin, cases)
    return dict(
        version=1,
        review="draft",
        freeze=blind["freeze"],
        source=blind["source"],
        parent=previous.FIRST,
        resources_sha256=resource_pin,
        resources=results,
        blind_sha256=hashlib.sha256(serialize(blind)).hexdigest(),
        cases=cases,
        totals=impact_metrics.aggregate(cases),
        decision=package_metrics.decision(cases, all(r["passed"] for r in results.values())),
    )

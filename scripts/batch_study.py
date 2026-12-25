"""Frozen batch comparison. Keep the new screen separate until both seals match."""

import hashlib
import json

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    batch_engine,
    batch_metrics,
    benchmark_batch,
    benchmark_package,
    benchmark_scope,
    http_dispatch,
    impact_metrics,
    impact_replay,
    package_screen,
    scope_screen,
)
from scripts import evaluate_package_dispatch as previous
from scripts import package_study as base
from scripts import scope_study as scope
from scripts.scope_study import ROOT, checked, digest, serialize, transfer, transfer_corpus
from scripts.transfer_scores import LIMITS, POOLS

DATA = ROOT / "datasets/batch-pipeline-v1"


def manifest():
    base.seals(previous.FREEZE, previous.SOURCE)
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    files = [
        ROOT / "scripts" / (name + ".py")
        for name in (
            "batch_engine",
            "batch_paths",
            "batch_fixture",
            "batch_loop",
            "batch_metrics",
            "batch_study",
            "benchmark_batch",
            "evaluate_package_dispatch",
            "package_screen",
        )
    ]
    return dict(
        version=1,
        revision="b9fe7ffbf214805d93c14ffc706233a728cf35cb",
        files={str(p.relative_to(ROOT)): digest(p) for p in [*files, DATA / "RELEASE.md"]},
        parent_freeze=previous.FREEZE,
        parent_first=previous.FIRST,
        settings=opts,
        identity=identity,
        arms=list(batch_metrics.ARMS),
        limits=benchmark_batch.LIMITS,
        pools=list(POOLS),
        budgets=list(LIMITS),
    )


def source_pin():
    paths = sorted((DATA / "screen").rglob("*"))
    require(paths and not any(p.is_symlink() for p in paths), "Invalid source inventory")
    return {
        str(p.relative_to(ROOT)): digest(p)
        for p in [*paths, ROOT / "scripts/batch_screen.py"]
        if p.is_file()
    }


def seals(freeze, source):
    require(checked(DATA, "freeze.json", freeze) == serialize(manifest()), "Implementation drift")
    require(checked(DATA, "sources.json", source) == serialize(source_pin()), "Review data drift")


def supplemental(screen, cid):
    # The release verifies the entire input inventory, including this record.
    # Only raw provenance and source are allowed to cross into inference.
    data = json.loads((screen.DATA / (cid + ".json")).read_bytes())
    return {k: data[k] for k in ("revisions", "review_data", "license")}


def evaluate(item, old, opts, *, reverse=False, cold=False, capture=None, signatures=None):
    cid, _, pair, records, meta = item
    if reverse:
        for snapshot in (pair.base, pair.head):
            snapshot.files = dict(reversed(snapshot.files.items()))
    require(
        old["inputs_sha256"] == canonical_hash(pair.model_dump(mode="json"))
        and old["labels"] == {s: r["label"] or "unclassified" for s, r in records.items()}
        and old["direct"] == sorted(s for s, r in records.items() if r["direct_edit"]),
        "Input identity drift " + cid,
    )
    engine = batch_engine.Experiment(meta, capture=capture, signatures=signatures, cold=cold)
    report = engine.analyze(pair, **opts)
    engine.validate()
    require(
        benchmark_package.signature(engine.parent) == old["combined"]
        and engine.parent.orders == {k: old["orders"][k] for k in engine.parent.orders}
        and engine.parent.parent.orders["combined"] == old["orders"]["scope"],
        "Package or scope proof drift " + cid,
    )
    current = http_dispatch.witnesses(report)
    inherited = old["witnesses"]
    require(
        current.keys() - inherited.keys() == engine.added.keys()
        and all(
            all(
                current[s][k] == w[k]
                for k in ("kind", "evidence_path", "path_revision", "evidence_edges")
            )
            for s, w in inherited.items()
        ),
        "Inherited evidence drift " + cid,
    )
    orders = {n: old["orders"][n] for n in batch_metrics.REFERENCES if n != "package"}
    orders.update(package=old["orders"]["combined"], **engine.orders)
    retained = {
        k: old[k]
        for k in (
            "repository",
            "population",
            "labels",
            "direct",
            "inputs_sha256",
            "changes",
            "prior_exclusions",
            "weaker",
            "public",
            "registry",
            "formatter",
            "kind",
            "operation",
        )
        if k in old
    }
    return retained | dict(
        orders=orders,
        reference_digests=old["reference_digests"] | dict(package=old["combined"]["report"]),
        combined=benchmark_batch.signature(engine),
        witnesses=current,
        edges=scope.ranges(report.edges),
        ledger=engine.ledger,
        added=engine.added,
        prior_added=old["added"],
    )


def development(*, reverse=False, cold=False):
    frozen = previous.load()["cases"]
    if cold:
        # Rebuild all earlier references, including the old package holdout.
        historical = scope.history(reverse=reverse, cold=True)
        original = scope.fresh(
            base.previous.FREEZE, base.previous.SOURCE, reverse=reverse, cold=True
        )
        require(
            serialize(historical | original["cases"]) == serialize(base.previous.load()["cases"]),
            "Cold scope drift",
        )
        prior = base.fresh(previous.FREEZE, previous.SOURCE, reverse=reverse, cold=True)
        require(
            serialize(prior) == checked(base.DATA, "fresh-first.json", previous.FRESH),
            "Cold package drift",
        )
    opts, _ = transfer_corpus.frozen(transfer.FREEZE)
    cases = {}
    for stage in ("history", "controls", "a", "b"):
        for item, repo, population, _ in impact_replay.sources(stage, opts):
            cid = item[0]
            old = frozen[cid]
            require(
                cid not in cases and old["repository"] == repo and old["population"] == population,
                "Historical panel drift",
            )
            cases[cid] = evaluate(item, old, opts, reverse=reverse, cold=cold)
    for screen in (scope_screen, package_screen):
        for cid, pair, _ in screen.load():
            note = screen.annotations(cid)
            kwargs = {}
            if screen is package_screen:
                kwargs["capture"] = supplemental(screen, cid)
            else:
                record = json.loads((screen.DATA / (cid + ".json")).read_bytes())
                require(
                    record["inputs"] == pair.model_dump(mode="json", exclude={"label"}),
                    "Detached prefix inventory",
                )
                kwargs["signatures"] = record.get("fixture_signatures", {})
            require(cid not in cases, "Duplicate prior case")
            item = (cid, "fresh", pair, note["labels"], {})
            row = evaluate(item, frozen[cid], opts, reverse=reverse, cold=cold, **kwargs)
            if screen is package_screen:
                row["population"] = "package-sample"
            cases[cid] = row
    require(cases.keys() == frozen.keys() and len(cases) == 395, "Missing historical inputs")
    return cases


def fresh(freeze, source, *, reverse=False, cold=False):
    seals(freeze, source)
    previous.load()
    from scripts import batch_screen

    summary = batch_screen.verify()
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    cases = {}
    for cid, pair, labels in batch_screen.load():
        note = batch_screen.annotations(cid)
        require(
            cid not in cases
            and cid.startswith("batch_")
            and labels == {s: r["label"] for s, r in note["labels"].items()},
            "Reserved labels changed",
        )
        item = (cid, "fresh", pair, note["labels"], {})
        earlier = scope.evaluate(
            item, cid, "fresh", None, opts, identity, reverse=reverse, cold=cold
        )
        parent = base.evaluate(item, earlier, opts, cold=cold)
        row = evaluate(item, parent, opts, cold=cold, capture=supplemental(batch_screen, cid))
        cases[cid] = row | dict(
            kind=note["kind"],
            mechanisms=note["mechanisms"],
            operation=note["operation"],
            reference=earlier,
        )
    return dict(
        version=1, review="draft", freeze=freeze, source=source, screen=summary, cases=cases
    )


def resources(pin, cases):
    trial = json.loads(checked(DATA, "resources.json", pin))
    earlier = json.loads(checked(base.DATA, "resources.json", previous.RESOURCES))
    assessment = benchmark_batch.assess(trial["cases"])
    require(trial["seed"] == 11 and assessment == trial["results"], "Resource decision drift")
    for cid, pair, opts, meta in benchmark_scope.workloads():
        expected = earlier["cases"][cid]["hashes"].copy()
        expected["package"] = expected.pop("combined")
        if cid == "traitlets":
            engine = batch_engine.Experiment(meta, cold=True)
            engine.analyze(pair, **opts)
            engine.validate()
            combined = benchmark_batch.signature(engine)
        else:
            combined = cases[cid]["combined"]
        require(
            combined["parent"] == expected["package"]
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
        decision=batch_metrics.decision(cases, all(r["passed"] for r in results.values())),
    )

"""Receiver-sensitive dispatch study. Keep the new screen separate until both seals match."""

import hashlib
import json

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    argument_screen,
    batch_screen,
    batch_study,
    benchmark_arguments,
    benchmark_receivers,
    benchmark_scope,
    helper_screen,
    helper_study,
    http_dispatch,
    impact_metrics,
    impact_replay,
    package_screen,
    package_study,
    receiver_engine,
    receiver_metrics,
    scope_screen,
)
from scripts import argument_study as base
from scripts import evaluate_argument_dispatch as previous
from scripts import scope_study as scope
from scripts.batch_study import supplemental
from scripts.scope_study import ROOT, checked, digest, serialize, transfer, transfer_corpus
from scripts.transfer_scores import LIMITS, POOLS

DATA = ROOT / "datasets/receiver-dispatch-v1"


def manifest():
    base.seals(previous.FREEZE, previous.SOURCE)
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    files = [
        ROOT / "scripts" / (name + ".py")
        for name in (
            "receiver_methods",
            "receiver_controls",
            "receiver_validators",
            "receiver_engine",
            "receiver_metrics",
            "receiver_study",
            "benchmark_receivers",
            "evaluate_argument_dispatch",
            "argument_screen",
        )
    ]
    return dict(
        version=1,
        revision="460649542f087013ef232fe102a9825b457fa11c",
        files={str(p.relative_to(ROOT)): digest(p) for p in [*files, DATA / "RELEASE.md"]},
        parent_freeze=previous.FREEZE,
        parent_first=previous.FIRST,
        settings=opts,
        identity=identity,
        arms=list(receiver_metrics.ARMS),
        limits=benchmark_receivers.LIMITS,
        pools=list(POOLS),
        budgets=list(LIMITS),
    )


def source_pin():
    paths = sorted((DATA / "screen").rglob("*"))
    require(paths and not any(p.is_symlink() for p in paths), "Invalid source inventory")
    return {
        str(p.relative_to(ROOT)): digest(p)
        for p in [*paths, ROOT / "scripts/receiver_screen.py"]
        if p.is_file()
    }


def seals(freeze, source):
    require(checked(DATA, "freeze.json", freeze) == serialize(manifest()), "Implementation drift")
    require(checked(DATA, "sources.json", source) == serialize(source_pin()), "Review data drift")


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
    engine = receiver_engine.Experiment(meta, capture=capture, signatures=signatures, cold=cold)
    report = engine.analyze(pair, **opts)
    engine.validate()
    require(
        benchmark_arguments.signature(engine.parent) == old["combined"]
        and engine.parent.orders["combined"] == old["orders"]["combined"],
        "Argument-dispatch drift " + cid,
    )
    current = http_dispatch.witnesses(report)
    inherited = old["witnesses"]
    require(
        current.keys() - inherited.keys() == engine.added.keys()
        and inherited.keys() - current.keys() == engine.removed.keys()
        and all(current[s] == inherited[s] for s in current.keys() & inherited.keys()),
        "Retained witness drift " + cid,
    )
    orders = {n: old["orders"][n] for n in receiver_metrics.REFERENCES if n != "arguments"}
    orders.update(arguments=old["orders"]["combined"], **engine.orders)
    return {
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
            "mechanisms",
            "batch_ledger",
            "factory",
            "arguments",
        )
        if k in old
    } | dict(
        orders=orders,
        reference_digests=old["reference_digests"] | dict(arguments=old["combined"]["report"]),
        combined=benchmark_receivers.signature(engine),
        witnesses=current,
        edges=scope.ranges(report.edges),
        withheld={s: inherited[s] for s in engine.removed},
        receivers=engine.ledger,
        prior_withheld=old["withheld"],
        added=engine.added,
        ledger=old["ledger"],
        prior_added=old["prior_added"] | old["added"],
    )


def development(*, reverse=False, cold=False):
    frozen = previous.load()["cases"]
    if cold:
        historical = base.development(reverse=reverse, cold=True)
        original = base.fresh(previous.FREEZE, previous.SOURCE, reverse=reverse, cold=True)
        require(
            serialize(historical | original["cases"]) == serialize(frozen), "Cold reference drift"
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
    for screen in (scope_screen, package_screen, batch_screen, helper_screen, argument_screen):
        for cid, pair, _ in screen.load():
            note = screen.annotations(cid)
            kwargs = {}
            if screen is not scope_screen:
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
            if screen is batch_screen:
                row["population"] = "batch-sample"
            if screen is helper_screen:
                row["population"] = "exported-sample"
            if screen is argument_screen:
                row["population"] = "argument-sample"
            cases[cid] = row
    require(cases.keys() == frozen.keys() and len(cases) == 405, "Missing historical inputs")
    return cases


def fresh(freeze, source, *, reverse=False, cold=False):
    seals(freeze, source)
    previous.load()
    from scripts import receiver_screen

    summary = receiver_screen.verify()
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    cases = {}
    for cid, pair, labels in receiver_screen.load():
        note = receiver_screen.annotations(cid)
        require(
            cid not in cases
            and cid.startswith("recv_")
            and labels == {s: r["label"] for s, r in note["labels"].items()},
            "Reserved label drift",
        )
        item = (cid, "fresh", pair, note["labels"], {})
        capture = supplemental(receiver_screen, cid)
        earlier = scope.evaluate(
            item, cid, "fresh", None, opts, identity, reverse=reverse, cold=cold
        )
        package = package_study.evaluate(item, earlier, opts, cold=cold)
        batch = batch_study.evaluate(item, package, opts, cold=cold, capture=capture)
        helper = helper_study.evaluate(item, batch, opts, cold=cold, capture=capture)
        parent = base.evaluate(item, helper, opts, cold=cold, capture=capture)
        row = evaluate(item, parent, opts, cold=cold, capture=capture)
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
    assessment = benchmark_receivers.assess(trial["cases"])
    require(trial["seed"] == 11 and assessment == trial["results"], "Resource decision drift")
    for cid, pair, opts, meta in benchmark_scope.workloads():
        expected = earlier["cases"][cid]["hashes"].copy()
        expected["arguments"] = expected.pop("combined")
        if cid == "traitlets":
            engine = receiver_engine.Experiment(meta, cold=True)
            engine.analyze(pair, **opts)
            engine.validate()
            combined = benchmark_receivers.signature(engine)
        else:
            combined = cases[cid]["combined"]
        require(
            combined["parent"] == expected["arguments"]
            and trial["cases"][cid]["hashes"] == expected | dict(combined=combined),
            "Trial identity drift " + cid,
        )
    active = trial["active"]
    identity = active["hashes"]
    combined = cases["pkg_cucco"]["combined"]
    require(
        benchmark_receivers.active_result(active) == trial["active_result"]
        and identity["combined"] == combined
        and identity["arguments"] == combined["parent"]
        and identity["exported"] == identity["arguments"]["parent"]
        and identity["batch"] == identity["exported"]["parent"]
        and identity["uncaptured"]["parent"] == identity["package"] == identity["batch"]["parent"]
        and identity["uncaptured"]["report"] == identity["package"]["report"],
        "Detached active measurement",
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
        active=json.loads(checked(DATA, "resources.json", resource_pin))["active_result"],
        blind_sha256=hashlib.sha256(serialize(blind)).hexdigest(),
        cases=cases,
        totals=impact_metrics.aggregate(cases),
        decision=receiver_metrics.decision(cases, all(r["passed"] for r in results.values())),
    )

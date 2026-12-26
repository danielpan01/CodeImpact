"""Offline study assembly. Enforce identity before joining predictions and reviews."""

import json
import warnings

from codeimpact.real_evaluate import canonical_hash, require
from scripts import benchmark_receivers, http_dispatch, receiver_metrics, semantic_engine
from scripts import evaluate_receiver_dispatch as previous
from scripts import receiver_study as base
from scripts.scope_study import ROOT, checked, digest, ranges, serialize
from scripts.semantic_inputs import DATA, historical, screened, settings
from scripts.transfer_scores import LIMITS, POOLS

REFERENCES = (*receiver_metrics.REFERENCES, "receivers")


def manifest():
    base.seals(previous.FREEZE, previous.SOURCE)
    opts, identity = settings()
    files = [
        *sorted((ROOT / "scripts").glob("semantic_*.py")),
        ROOT / "scripts/benchmark_semantic_flow.py",
        ROOT / "scripts/evaluate_receiver_dispatch.py",
        DATA / "RELEASE.md",
        DATA / "CONTRACTS.md",
    ]
    return dict(
        version=1,
        revision="546d38be3efd01bbb9186440df8de4a9e0485aaa",
        files={str(p.relative_to(ROOT)): digest(p) for p in files},
        parent_freeze=previous.FREEZE,
        parent_first=previous.FIRST,
        parent_matrix=previous.VIEWS,
        parent_fresh=previous.FRESH,
        parent_resources=previous.RESOURCES,
        settings=opts,
        identity=identity,
        references=list(REFERENCES),
        arms=list(semantic_engine.ARMS),
        budgets=list(LIMITS),
        pools=list(POOLS),
        limits=benchmark_receivers.LIMITS,
        proof_limits=semantic_engine.LIMITS,
    )


def source_pin():
    paths = sorted((DATA / "screen").rglob("*"))
    require(paths and not any(p.is_symlink() for p in paths), "Invalid inventory")
    return {str(p.relative_to(ROOT)): digest(p) for p in paths if p.is_file()}


def seals(freeze, source):
    require(checked(DATA, "freeze.json", freeze) == serialize(manifest()), "Implementation drift")
    require(
        checked(DATA, "sources.json", source) == serialize(source_pin()), "Source or label drift"
    )


def signature(engine):
    return dict(
        report=http_dispatch.budget.stable_digest(engine.report),
        parent=benchmark_receivers.signature(engine.reference),
        proofs=canonical_hash(
            [engine.orders, engine.ledger, engine.added, engine.removed, sorted(engine.rejected)]
        ),
    )


def evaluate(item, old, opts, *, reverse=False, cold=False, **extra):
    cid, _, pair, records, meta = item
    if reverse:
        for snap in (pair.base, pair.head):
            snap.files = dict(reversed(snap.files.items()))
    require(
        old["inputs_sha256"] == canonical_hash(pair.model_dump(mode="json"))
        and old["labels"] == {s: r["label"] or "unclassified" for s, r in records.items()}
        and old["direct"] == sorted(s for s, r in records.items() if r["direct_edit"]),
        "Panel drift " + cid,
    )
    run = semantic_engine.Experiment(meta, cold=cold, **extra)
    report = run.analyze(pair, **opts)
    run.validate()
    stamp = signature(run)
    require(
        stamp["parent"] == old["combined"]
        and old["orders"]["combined"] == run.reference.orders["combined"],
        "Receiver reference drift " + cid,
    )
    current = http_dispatch.witnesses(report)
    inherited = old["witnesses"]
    require(
        inherited == http_dispatch.witnesses(run.reference.report)
        and old["edges"] == ranges(run.reference.report.edges),
        "Detached witnesses " + cid,
    )
    require(
        current.keys() - inherited.keys() == run.added.keys() - inherited.keys()
        and inherited.keys() - current.keys() == run.removed.keys() | run.rejected
        and all(
            current[s] == inherited[s]
            or (s in run.added and inherited[s]["kind"] == "conservative")
            or current[s] | {"score": inherited[s]["score"]} == inherited[s]
            for s in current.keys() & inherited.keys()
        ),
        "Retained witness drift " + cid,
    )
    orders = {k: old["orders"][k] for k in REFERENCES[:-1]}
    orders.update(receivers=old["orders"]["combined"], **run.orders)
    keep = (
        "repository",
        "population",
        "labels",
        "direct",
        "inputs_sha256",
        "changes",
        "prior_exclusions",
        "weaker",
        "kind",
        "operation",
        "mechanisms",
        "receivers",
    )
    case = {k: old[k] for k in keep if k in old}
    case.update(
        orders=orders,
        revisions={k: canonical_hash(getattr(pair, k).files) for k in ("base", "head")},
        reference_digests=old["reference_digests"] | dict(receivers=old["combined"]["report"]),
        combined=stamp,
        witnesses=current,
        edges=ranges(report.edges),
        receiver_edges=old["edges"],
        receiver_witnesses=inherited,
        withheld={s: inherited[s] for s in run.removed.keys() | run.rejected},
        receiver_withheld=old.get("prior_withheld", {}) | old.get("withheld", {}),
        semantic=run.ledger,
        inherited_operations=sorted(semantic_engine.Baseline.read(run.reference).operations),
    )
    reference_evidence(case, run, pair, opts, meta, cold=cold)
    return case


def development(*, cold=False, reverse=False, progress=None):
    frozen = previous.load()["cases"]
    opts, _ = settings()
    cases = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, note, extra in historical():
            cid = item[0]
            require(cid not in cases and cid in frozen, "Development membership drift")
            old = frozen[cid]
            if "population" in note:
                require(
                    note["population"] == old["population"]
                    and note["repository"] == old["repository"],
                    "Repository drift",
                )
            row = evaluate(item, old, opts, cold=cold, reverse=reverse, **extra)
            if row["population"] == "fresh":
                row["population"] = "receiver-sample"
            cases[cid] = row
            if progress:
                progress(cid, row)
    require(cases.keys() == frozen.keys() and len(cases) == 408, "Incomplete development panel")
    return cases


def reference_evidence(case, run, pair, opts, meta, *, cold):
    """Check every historical signature. Only equal report digests can share a view."""
    from scripts.transfer_reference import reference

    facts = {}
    validated = {}

    def register(name, report):
        target = case["reference_digests"][name]
        require(
            http_dispatch.budget.stable_digest(report) == target, "Reference report drift " + name
        )
        if target not in validated:
            validated[target] = http_dispatch.witnesses(report)
        facts[name] = validated[target]

    parent = run.reference
    for name in reversed(REFERENCES[4:]):
        register(name, parent.report)
        if name != "http":
            parent = parent.parent
    register("transfer", parent.previous)
    for name in REFERENCES[:3]:
        digest = case["reference_digests"][name]
        if cold or digest not in validated:
            engine = reference(name, meta)
            report = engine.analyze(pair, **opts)
            http_dispatch.budget.validate_report(pair, report, indexer=engine.build_index)
            register(name, report)
        else:
            facts[name] = validated[digest]
    require(
        all(set(case["orders"][n]) == facts[n].keys() for n in REFERENCES),
        "Reference witness membership drift",
    )
    case["categories"] = {n: {s: v["kind"] for s, v in w.items()} for n, w in facts.items()}
    if case["population"] in {"general", "enriched"}:
        # Actual fresh witnesses. Never use current explanations to fill older gaps.
        case["production"] = facts["shipped"]


def fresh(freeze, source, *, reverse=False, cold=False):
    seals(freeze, source)
    from scripts import semantic_screen

    previous.load()
    opts, identity = settings()
    cases = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        bundle = semantic_screen.checked()
        for item, note, extra in screened(semantic_screen, bundle):
            cid = item[0]
            require(cid.startswith("sem_") and cid not in cases, "Unexpected fresh identity")
            repo = json.loads((semantic_screen.DATA / (cid + ".json")).read_bytes())["repository"]
            initial = base.scope.evaluate(
                item, repo, note["population"], None, opts, identity, reverse=reverse, cold=cold
            )
            package = base.package_study.evaluate(item, initial, opts, cold=cold)
            batch = base.batch_study.evaluate(item, package, opts, cold=cold, **extra)
            helper = base.helper_study.evaluate(item, batch, opts, cold=cold, **extra)
            args = base.base.evaluate(item, helper, opts, cold=cold, **extra)
            receivers = base.evaluate(item, args, opts, cold=cold, **extra)
            row = evaluate(item, receivers, opts, cold=cold, **extra)
            require(row["production"] == initial["shipped"], "Production evidence drift")
            cases[cid] = row | dict(
                kind=note["kind"],
                mechanisms=note["mechanisms"],
                operation=note["operation"],
                delivery=note["delivery"],
                production_edges=initial["shipped_edges"],
            )
    return dict(
        version=1,
        review="draft",
        independent_review="pending",
        freeze=freeze,
        source=source,
        screen=bundle[2],
        cases=cases,
    )

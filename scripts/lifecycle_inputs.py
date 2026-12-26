"""The only bridge between source captures and lifecycle projections.

None of the candidate resolvers depend on this module.
"""

import json
import warnings
from itertools import chain

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    evaluate_semantic_flow as parent,
)
from scripts import (
    lifecycle_engine,
    semantic_inputs,
    semantic_screen,
)
from scripts import (
    semantic_study as study,
)
from scripts.http_dispatch import budget, witnesses
from scripts.lifecycle_metrics import REFERENCES
from scripts.scope_study import ROOT, ranges

DATA = ROOT / "datasets/lifecycle-flow-v1"


def signature(x):
    return dict(
        parent=study.signature(x.parent),
        report=budget.stable_digest(x.report),
        proofs=canonical_hash([x.ledger, x.orders, x.added, x.removed]),
    )


def previous():
    return chain(semantic_inputs.historical(), semantic_inputs.screened(semantic_screen))


def snapshots(cid):
    if cid.startswith("life_"):
        from scripts import lifecycle_screen

        for item, _, _ in semantic_inputs.screened(lifecycle_screen):
            if item[0] == cid:
                return item[2]
        raise ValueError("Unknown capture")
    return semantic_inputs.snapshots(cid)


def evaluate(item, old, opts, *, reverse=False, cold=False, **kwargs):
    cid, _, pair, records, metadata = item
    require(
        canonical_hash(pair.model_dump(mode="json")) == old["inputs_sha256"]
        and {s: r["label"] or "unclassified" for s, r in records.items()} == old["labels"]
        and sorted(s for s, r in records.items() if r["direct_edit"]) == old["direct"],
        "Observation drift " + cid,
    )
    for snapshot in (pair.base, pair.head):
        snapshot.files = dict(sorted(snapshot.files.items(), reverse=reverse))
    engine = lifecycle_engine.Experiment(metadata, cold=cold, **kwargs)
    report = engine.analyze(pair, **opts)
    engine.validate()
    stamp = signature(engine)
    require(
        stamp["parent"] == old["combined"]
        and engine.parent.orders["combined"] == old["orders"]["combined"]
        and witnesses(engine.parent.report) == old["witnesses"]
        and ranges(engine.parent.report.edges) == old["edges"],
        "Semantic predecessor drift " + cid,
    )
    fields = (
        "repository",
        "population",
        "labels",
        "direct",
        "inputs_sha256",
        "changes",
        "revisions",
        "operation",
        "kind",
        "mechanisms",
        "delivery",
    )
    case = {k: old[k] for k in fields if k in old}
    orders = {k: old["orders"][k] for k in REFERENCES[:-1]}
    orders.update(semantic=old["orders"]["combined"], **engine.orders)
    return case | dict(
        prior=old,
        orders=orders,
        combined=stamp,
        lifecycle=engine.ledger,
        edges=ranges(report.edges),
        witnesses=witnesses(report),
        withheld={s: old["witnesses"][s] for s in engine.removed},
    )


def development(*, reverse=False, cold=False, progress=None):
    opts, _ = semantic_inputs.settings()
    frozen = parent.load()["cases"]
    cases = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, _, kwargs in previous():
            cid = item[0]
            require(cid in frozen and cid not in cases, "Unexpected capture")
            row = evaluate(item, frozen[cid], opts, reverse=reverse, cold=cold, **kwargs)
            if row["population"] in ("general", "enriched"):
                row["population"] = "semantic-" + row["population"]
            cases[cid] = row
            if progress:
                progress(cid, row)
    require(cases.keys() == frozen.keys() and len(frozen) == 426, "Incomplete historical replay")
    return cases


def fresh(*, reverse=False, cold=False, progress=None):
    from scripts import lifecycle_screen as screen
    from scripts.semantic_study import base

    opts, identity = semantic_inputs.settings()
    bundle = screen.checked()
    cases = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, note, extra in semantic_inputs.screened(screen, bundle):
            cid = item[0]
            require(cid.startswith("life_") and cid not in cases, "Fresh identity drift")
            repo = json.loads((screen.DATA / (cid + ".json")).read_bytes())["repository"]
            initial = base.scope.evaluate(
                item, repo, note["population"], None, opts, identity, reverse=reverse, cold=cold
            )
            package = base.package_study.evaluate(item, initial, opts, cold=cold)
            batch = base.batch_study.evaluate(item, package, opts, cold=cold, **extra)
            helper = base.helper_study.evaluate(item, batch, opts, cold=cold, **extra)
            arguments = base.base.evaluate(item, helper, opts, cold=cold, **extra)
            receivers = base.evaluate(item, arguments, opts, cold=cold, **extra)
            old = study.evaluate(item, receivers, opts, cold=cold, **extra)
            require(old["production"] == initial["shipped"], "Detached production witness")
            old.update(
                kind=note["kind"],
                mechanisms=note["mechanisms"],
                operation=note["operation"],
                delivery=note.get("delivery"),
                production_edges=initial["shipped_edges"],
            )
            cases[cid] = evaluate(item, old, opts, reverse=reverse, cold=cold, **extra)
            if progress is not None:
                progress(cid, cases[cid])
    return cases

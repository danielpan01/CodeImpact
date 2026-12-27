"""Read-only source bridge for the successor. Prediction never receives label records."""

import json
import warnings
from itertools import chain

from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_lifecycle_flow as previous
from scripts import (
    http_dispatch,
    lifecycle_inputs,
    lifecycle_receipt,
    lifecycle_screen,
    saferunner_engine,
    semantic_inputs,
    semantic_study,
)
from scripts import saferunner_metrics as m
from scripts.lifecycle_receipt import exclusive as exclusive
from scripts.saferunner_signature import signature
from scripts.scope_study import ROOT, ranges

DATA = ROOT / "datasets/safe-runner-v1"


def validate_case(c, old):
    labels = c["labels"]
    require(
        c["direct"] == old["direct"]
        and labels == old["labels"]
        and c["inputs_sha256"] == old["inputs_sha256"],
        "Label or source drift",
    )
    require(set(c["orders"]) == set(m.ARMS), "Unexpected comparison")
    for a, v in c["orders"].items():
        require(
            len(set(v)) == len(v)
            and set(v) <= labels.keys()
            and set(v) == c["categories"][a].keys(),
            "Missing evidence or duplicate pick",
        )
    require(set(c["orders"]["combined"]) == c["witnesses"].keys(), "Detached selection")
    before = old["witnesses"]
    new = c["witnesses"]
    require(
        before.keys() - new.keys()
        == {
            s
            for s in c["withdrawn"]
            if c["decisions"][s]["action"] == "retain" and old["lifecycle"][s]["action"] == "add"
        },
        "Unaccounted removal",
    )
    for s, row in c["decisions"].items():
        require(s in old["lifecycle"] and s not in c["direct"], "Invalid decision")
        if row["action"] == "retain":
            continue
        path = [s, row["before"]["target"]]
        require(
            row["action"] in {"add", "upgrade"}
            and new[s]["kind"] == "resolved"
            and new[s]["path_revision"] == "both"
            and new[s]["evidence_path"] == path
            and row["after"]["target"] == path[-1]
            and any(k["symbol"] == path[-1] and k["status"] == "modified" for k in old["changes"]),
            "Unbacked operation",
        )
        if old["lifecycle"][s]["action"] == "retain":
            require(
                c["policies"][s.partition("::")[0]]["allowed"]
                and (
                    (s not in before and row["action"] == "add")
                    or (
                        s in before
                        and row["action"] == "upgrade"
                        and before[s]["kind"] == "conservative"
                    )
                ),
                "No configuration or unsupported replacement",
            )
    for s, w in new.items():
        if s not in c["withdrawn"] and c["decisions"].get(s, {}).get("action") not in {
            "add",
            "upgrade",
        }:
            require(
                s in before and w | {"score": before[s]["score"]} == before[s],
                "Unrecorded evidence change",
            )


def analyze(item, old, opts, *, reverse, cold, **extra):
    cid, _, pair, records, meta = item
    require(
        canonical_hash(pair.model_dump(mode="json")) == old["inputs_sha256"]
        and {s: r["label"] or "unclassified" for s, r in records.items()} == old["labels"]
        and sorted(s for s, r in records.items() if r["direct_edit"]) == old["direct"],
        "Observation drift " + cid,
    )
    for snapshot in (pair.base, pair.head):
        snapshot.files = dict(sorted(snapshot.files.items(), reverse=reverse))
    engine = saferunner_engine.Experiment(meta, cold=cold, **extra)
    result = engine.analyze(pair, **opts)
    engine.validate()
    stamp = signature(engine)
    parent = engine.parent
    require(
        stamp["parent"] == old["combined"]
        and parent.ledger == old["lifecycle"]
        and parent.orders["combined"] == old["orders"]["combined"]
        and http_dispatch.witnesses(parent.report) == old["witnesses"]
        and ranges(parent.report.edges) == old["edges"],
        "Lifecycle predecessor drift " + cid,
    )
    orders = {k: old["orders"][k] for k in m.parent.REFERENCES}
    orders.update(lifecycle=old["orders"]["combined"], **engine.orders)
    witnesses = http_dispatch.witnesses(result)
    categories = {
        a: {s: m.parent.category(old, "combined" if a == "lifecycle" else a, s) for s in orders[a]}
        for a in m.REFERENCES
    }
    for arm in m.CANDIDATES:
        values = categories[arm] = {}
        for sid in orders[arm]:
            row = engine.ledger.get(sid, {})
            if sid in engine.withdrawn and sid not in engine.added:
                values[sid] = witnesses[sid]["kind"]
            elif sid in engine.added and (
                arm == "combined"
                or sid in parent.added
                or (arm == "configuration" and row.get("configuration_only"))
            ):
                values[sid] = "setup argument" if "assumptions" in row else "expression"
            else:
                values[sid] = categories["lifecycle"][sid]
    weaker = list(old["prior"].get("weaker", []))
    for ref, prior in (("semantic", old["prior"]), ("lifecycle", old)):
        for sid in sorted(prior["witnesses"].keys() & witnesses.keys()):
            w = prior["witnesses"][sid]
            if w["kind"] not in {"conservative", "mixed"} and any(
                w[k] != witnesses[sid][k]
                for k in ("kind", "path_revision", "evidence_path", "evidence_edges")
            ):
                weaker.append([ref, sid])
    case = {
        k: old[k]
        for k in ("repository", "labels", "population", "direct", "inputs_sha256", "changes")
    }
    case.update(
        orders=orders,
        categories=categories,
        combined=stamp,
        decisions=engine.ledger,
        policies=engine.policies,
        withdrawn=engine.withdrawn,
        weaker=weaker,
        prior_exclusions=old["prior"].get("prior_exclusions", []),
        witnesses=witnesses,
        edges=ranges(result.edges),
    )
    validate_case(case, old)
    return case


def development(*, reverse=False, cold=False):
    opts, _ = semantic_inputs.settings()
    frozen = previous.load()["cases"]
    cases = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, _, extra in chain(
            lifecycle_inputs.previous(), semantic_inputs.screened(lifecycle_screen)
        ):
            cid = item[0]
            require(cid in frozen and cid not in cases, "Unexpected capture")
            cases[cid] = analyze(item, frozen[cid], opts, reverse=reverse, cold=cold, **extra)
    require(cases.keys() == frozen.keys() and len(cases) == 454, "Incomplete development replay")
    return cases


def fresh(*, reverse=False, cold=False):
    from scripts import safescreen_study as screen
    from scripts.semantic_study import base

    opts, identity = semantic_inputs.settings()
    cases = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        bundle = screen.checked()
        for item, note, extra in semantic_inputs.screened(screen, bundle):
            cid = item[0]
            require(cid.startswith("safe_") and cid not in cases, "Invalid fresh capture")
            repo = json.loads((screen.DATA / (cid + ".json")).read_bytes())["repository"]
            initial = base.scope.evaluate(
                item, repo, note["population"], None, opts, identity, reverse=reverse, cold=cold
            )
            package = base.package_study.evaluate(item, initial, opts, cold=cold)
            batch = base.batch_study.evaluate(item, package, opts, cold=cold, **extra)
            helper = base.helper_study.evaluate(item, batch, opts, cold=cold, **extra)
            arguments = base.base.evaluate(item, helper, opts, cold=cold, **extra)
            receiver = base.evaluate(item, arguments, opts, cold=cold, **extra)
            semantic = semantic_study.evaluate(item, receiver, opts, cold=cold, **extra)
            require(semantic["production"] == initial["shipped"], "Detached shipped evidence")
            semantic.update(
                kind=note["kind"],
                mechanisms=note["mechanisms"],
                operation=note["operation"],
                delivery=note.get("delivery"),
                production_edges=initial["shipped_edges"],
            )
            old = lifecycle_inputs.evaluate(
                item, semantic, opts, reverse=reverse, cold=cold, **extra
            )
            lifecycle_receipt.validate_case(old)
            cases[cid] = analyze(item, old, opts, reverse=reverse, cold=cold, **extra) | dict(
                reference=old
            )
    return cases

"""Authenticate and join independent snapshots at the evaluation boundary only."""

import json
import warnings
from itertools import chain

from codeimpact.real_evaluate import require
from scripts import (
    atlas_engine,
    atlas_inputs,
    evaluate_horizon,
    horizon_engine,
    horizon_inputs,
    prism_engine,
    prism_events,
    semantic_inputs,
)
from scripts.scope_study import ROOT

DATA = ROOT / "datasets/prism-v1"
FROZEN = (*horizon_inputs.REFERENCES, "atlas_conditional", "horizon_source", "horizon")
ARMS = (*FROZEN, *prism_engine.OPTIONS)


def inputs(previous, kwargs):
    ref = previous["reference"]
    atlas = {k: ref[k] for k in ("orders", "categories", "decisions", "invalid", "identities")}
    horizon = {
        key: {a: previous[key][a] for a in horizon_engine.OPTIONS}
        for key in ("orders", "categories")
    }
    horizon.update(
        {
            k: previous[k]
            for k in ("decisions", "audits", "coverage", "assistance", "diagnostics", "identities")
        }
    )
    capture = kwargs.get("capture", {})
    return (
        atlas_engine.Parent.from_reference(ref["reference"]),
        tuple(sorted(previous["labels"])),
        atlas,
        dict(
            previous=horizon, extra=capture.get("review_data"), revisions=capture.get("revisions")
        ),
    )


def project(item, previous, kwargs, *, reverse, cold):
    pair = atlas_inputs.source_identity(item, previous, reverse)
    old, tests, atlas, args = inputs(previous, kwargs)
    result = prism_engine.infer(pair, old, tests, atlas, cold=cold, **args)
    prism_engine.verify(pair, old, tests, atlas, result, cold=cold, **args)
    for key in ("orders", "categories"):
        for arm in FROZEN:
            orig = {"horizon_source": "source", "horizon": "combined"}.get(arm, arm)
            result[key][arm] = previous[key][orig]
    result.update(
        {
            k: previous[k]
            for k in ("direct", "repository", "population", "changes", "inputs_sha256", "labels")
        }
    )
    return dict(**result, reference=previous)


def historical():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        yield from chain(
            horizon_inputs.history(), semantic_inputs.screened(horizon_inputs_screen())
        )


def horizon_inputs_screen():
    from scripts import horizon_screen

    return horizon_screen


def unavailable(item, note):
    if competing := prism_events.layout(item[2]):
        return dict(
            competitors=competing,
            population=note["population"],
            labels={s: r["label"] for s, r in note["labels"].items()},
        )
    return None


def development(*, reverse=False, cold=False):
    frozen = evaluate_horizon.load()
    out = {}
    missing = {}
    for item, note, kwargs in historical():
        cid = item[0]
        require(cid not in out and cid not in missing, "Duplicate input")
        if issue := unavailable(item, note):
            missing[cid] = issue
            require(
                issue["labels"] == frozen["unavailable"][cid]["labels"],
                "Unavailable population drift",
            )
            continue
        try:
            out[cid] = project(item, frozen["cases"][cid], kwargs, reverse=reverse, cold=cold)
        except ValueError as exc:
            raise ValueError("Development input " + cid) from exc
    require(
        out.keys() == frozen["cases"].keys()
        and len(out) == 508
        and missing.keys() == frozen["unavailable"].keys(),
        "Incomplete history",
    )
    return out, missing


def prospective(*, reverse=False, cold=False, journal=None):
    from scripts import prism_screen

    bundle = prism_screen.checked()
    settings = semantic_inputs.settings()
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        items = list(semantic_inputs.screened(prism_screen, bundle))
        require(
            all(unavailable(i, n) is None for i, n, _ in items),
            "Unsupported layout in locked prospectives",
        )
        for item, note, kwargs in items:
            cid = item[0]
            require(cid not in out and cid.startswith("prism_"), "Invalid observation id")
            source = json.loads((prism_screen.DATA / (cid + ".json")).read_bytes())
            population = note["population"]
            require(population in {"prism-general", "prism-enriched"}, "Unknown group")
            parent = horizon_inputs.reference(
                item,
                note | dict(population=population.removeprefix("prism-")),
                kwargs,
                reverse,
                cold,
                settings,
                repository=source["repository"],
            )
            parent["population"] = population
            parent["reference"]["population"] = population
            parent["reference"]["reference"]["population"] = population
            previous = horizon_inputs.project(item[2], parent, kwargs, cold=cold, reverse=reverse)
            out[cid] = project(item, previous, kwargs, reverse=reverse, cold=cold)
            out[cid]["mechanisms"] = note["mechanisms"]
            if journal is not None:
                journal(cid, out[cid])
    return out

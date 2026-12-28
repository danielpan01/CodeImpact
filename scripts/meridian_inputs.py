"""Immutable input joins. The candidate receives test identifiers but no judgments."""

import json
import warnings
from itertools import chain

from codeimpact.real_evaluate import require
from scripts import (
    atlas_inputs,
    evaluate_prism,
    horizon_inputs,
    meridian_engine,
    prism_engine,
    prism_inputs,
    prism_screen,
    semantic_inputs,
)
from scripts.meridian_contract import OPTIONS
from scripts.scope_study import ROOT

DATA = ROOT / "datasets/meridian-v1"
PRISM = {("prism" if arm == "combined" else "prism_" + arm): arm for arm in prism_engine.OPTIONS}
FROZEN = (*prism_inputs.FROZEN, *PRISM)
ARMS = (*FROZEN, *OPTIONS)
FIELDS = ("direct", "repository", "population", "changes", "inputs_sha256", "labels")
RESULT = ("decisions", "graphs", "safety", "unsupported", "limit", "vetoes", "identities")


def historical():
    yield from chain(prism_inputs.historical(), semantic_inputs.screened(prism_screen))


def inputs(baseline, kwargs):
    old, tests, atlas, args = prism_inputs.inputs(baseline["reference"], kwargs)
    p = {k: baseline[k] for k in RESULT}
    for key in ("orders", "categories"):
        p[key] = {a: baseline[key][a] for a in prism_engine.OPTIONS}
    return old, tests, atlas, dict(**args, prism=p)


def project(item, baseline, kwargs, *, reverse, cold):
    pair = atlas_inputs.source_identity(item, baseline, reverse)
    old, tests, atlas, args = inputs(baseline, kwargs)
    candidate = meridian_engine.infer(pair, old, tests, atlas, cold=cold, **args)
    meridian_engine.verify(pair, old, tests, atlas, candidate, cold=cold, **args)
    for key in ("orders", "categories"):
        candidate[key].update({a: baseline[key][PRISM.get(a, a)] for a in FROZEN})
    candidate.update({k: baseline[k] for k in FIELDS})
    return dict(**candidate, reference=baseline)


def development(*, reverse=False, cold=False):
    frozen = evaluate_prism.load()
    out = {}
    missing = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, note, kwargs in historical():
            cid = item[0]
            require(cid not in out and cid not in missing, "Duplicate development input")
            issue = prism_inputs.unavailable(item, note)
            if issue:
                missing[cid] = issue
                continue
            try:
                out[cid] = project(item, frozen["cases"][cid], kwargs, reverse=reverse, cold=cold)
            except ValueError as exc:
                raise ValueError("Development input " + cid) from exc
    require(
        out.keys() == frozen["cases"].keys()
        and len(out) == 536
        and missing == frozen["unavailable"],
        "Unexplained development gap",
    )
    return out, missing


def prospective(*, reverse=False, cold=False, journal=None):
    from scripts import meridian_screen as screen

    bundle = screen.checked()
    settings = semantic_inputs.settings()
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        items = list(semantic_inputs.screened(screen, bundle))
        require(
            all(prism_inputs.unavailable(i, n) is None for i, n, _ in items),
            "Prospective layout drift",
        )
        for item, note, kwargs in items:
            cid = item[0]
            require(cid.startswith("meridian_") and cid not in out, "Repeated or foreign case")
            capture = json.loads((screen.DATA / (cid + ".json")).read_bytes())
            population = note["population"]
            require(population in {"meridian-general", "meridian-enriched"}, "Changed cohort")
            a = horizon_inputs.reference(
                item,
                note | dict(population=population.removeprefix("meridian-")),
                kwargs,
                reverse,
                cold,
                settings,
                repository=capture["repository"],
            )
            for record in (a, a["reference"], a["reference"]["reference"]):
                record["population"] = population
            h = horizon_inputs.project(item[2], a, kwargs, cold=cold, reverse=reverse)
            p = prism_inputs.project(item, h, kwargs, reverse=reverse, cold=cold)
            out[cid] = project(item, p, kwargs, reverse=reverse, cold=cold)
            out[cid]["mechanisms"] = note["mechanisms"]
            if journal is not None:
                journal(cid, out[cid])
    return out

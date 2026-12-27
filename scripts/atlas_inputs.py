"""Verified source iterators and study joins, kept outside candidate inference."""

import json
import warnings
from functools import lru_cache
from itertools import chain

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    atlas_diagnostic,
    lifecycle_inputs,
    lifecycle_screen,
    saferunner_study,
    safescreen_study,
    semantic_inputs,
    semantic_screen,
)
from scripts.scope_study import ROOT

DATA = ROOT / "datasets/atlas-v1"


def development():
    return chain(
        lifecycle_inputs.previous(),
        semantic_inputs.screened(lifecycle_screen),
        semantic_inputs.screened(safescreen_study),
    )


def prospective():
    from scripts import atlas_screen

    return semantic_inputs.screened(atlas_screen)


def iter_pairs(*, include_fresh=True):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, _, _ in chain(development(), prospective() if include_fresh else ()):
            yield item[0], item[2]


def snapshots(cid):
    for item, _, _ in prospective() if cid.startswith("atlas_") else development():
        if item[0] == cid:
            return item[2]
    raise ValueError("Unknown capture")


def reference(cid, case):
    prior = case["reference"]
    require(prior["inputs_sha256"] == case["inputs_sha256"], "Reference mismatch")
    return prior


@lru_cache(maxsize=1)
def notes():
    # Labels only. Never cache target source. The pinned report is verified separately.
    from scripts import atlas_screen

    result = {}
    for screen in (
        *semantic_inputs.SCREENS,
        semantic_screen,
        lifecycle_screen,
        safescreen_study,
        atlas_screen,
    ):
        path = screen.DATA / "annotations.json"
        if not path.exists():
            continue
        records = json.loads(path.read_bytes())
        for cid, note in records.get("cases", {}).items():
            result[cid] = {sid: r.get("rationale") for sid, r in note["labels"].items()}
    return result


def rationale(cid, sid):
    return notes().get(cid, {}).get(sid)


def historical_reference():
    return atlas_diagnostic.load()["cases"]


def reference_cohort(value):
    # semantic_study.reference_evidence attaches production witnesses for these keys only.
    require(value in {"atlas-general", "atlas-enriched"}, "Unknown Atlas cohort")
    return value.removeprefix("atlas-")


def fresh_reference(item, note, extra, reverse, cold, settings):
    """Reconstruct each historical engine on a new input. No study global mutation."""
    from scripts import atlas_screen, lifecycle_receipt, semantic_study
    from scripts.semantic_study import base

    cid = item[0]
    opts, identity = settings
    repo = json.loads((atlas_screen.DATA / (cid + ".json")).read_bytes())["repository"]
    row = base.scope.evaluate(
        item,
        repo,
        reference_cohort(note["population"]),
        None,
        opts,
        identity,
        reverse=reverse,
        cold=cold,
    )
    shipped = row["shipped"]
    edges = row["shipped_edges"]
    row = base.package_study.evaluate(item, row, opts, cold=cold)
    for engine in (base.batch_study, base.helper_study, base.base, base, semantic_study):
        row = engine.evaluate(item, row, opts, cold=cold, **extra)
    require(row["production"] == shipped, "Shipped reference drift")
    row.update(
        population=note["population"],
        kind=note["kind"],
        mechanisms=note["mechanisms"],
        operation=note["operation"],
        delivery=note.get("delivery"),
        production_edges=edges,
    )
    old = lifecycle_inputs.evaluate(item, row, opts, reverse=reverse, cold=cold, **extra)
    lifecycle_receipt.validate_case(old)
    return saferunner_study.analyze(item, old, opts, reverse=reverse, cold=cold, **extra) | dict(
        reference=old
    )


def source_identity(item, ref, reverse):
    _, _, pair, records, _ = item
    require(
        canonical_hash(pair.model_dump(mode="json")) == ref["inputs_sha256"]
        and {s: r["label"] or "unclassified" for s, r in records.items()} == ref["labels"]
        and sorted(s for s, r in records.items() if r["direct_edit"]) == ref["direct"],
        "Detached source or label inventory",
    )
    for snap in (pair.base, pair.head):
        snap.files = dict(sorted(snap.files.items(), reverse=reverse))
    return pair

"""Authenticated historical joins. Labels and project identities stop at project()."""

import json
import warnings
from itertools import chain

from codeimpact.real_evaluate import require
from scripts import atlas_engine, atlas_inputs, atlas_study, evaluate_atlas, semantic_inputs
from scripts import horizon_engine as engine
from scripts.scope_study import ROOT

DATA = ROOT / "datasets/horizon-v1"
REFERENCES = (*atlas_study.REFERENCES, "atlas")
ARMS = (*REFERENCES, "atlas_conditional", *engine.OPTIONS)

# Earlier regression strata were passed as Python-only pairs. Recover the
# actual Git tree and runner files for those with complete archived receipts.
SUPPLEMENT = (
    "datasets/postponed-imports-v1/tomli_load.json",
    "datasets/annotation-impact-v1/holdout/tomli_io.json",
)


def archived():
    records = {}
    for p in SUPPLEMENT:
        a = json.loads((ROOT / p).read_bytes())
        records[a["id"]] = a
    return records


def history():
    extra = archived()
    for item, note, kwargs in chain(atlas_inputs.development(), atlas_inputs.prospective()):
        if item[0] in extra:
            a = extra.pop(item[0])
            require(
                all(
                    a["inputs"][k]["files"] == dict(getattr(item[2], k).files)
                    for k in ("base", "head")
                ),
                "Detached archive",
            )
            kwargs = dict(capture={k: a[k] for k in ("review_data", "revisions")})
        yield item, note, kwargs
    require(not extra, "Missing archive")


def layout(pair):
    """Record exactly the duplicate-module rejection in shipped build_index."""
    from codeimpact.analyzer import module_name

    errors = {}
    for side in ("base", "head"):
        seen = {}
        for path in sorted(getattr(pair, side).files):
            name = module_name(path)
            if name in seen:
                errors.setdefault(side, []).append([name, seen[name], path])
            else:
                seen[name] = path
    return errors


def prospective(unavailable=None):
    from scripts import horizon_screen

    for item, note, kwargs in semantic_inputs.screened(horizon_screen):
        if duplicate := layout(item[2]):
            if unavailable is not None:
                unavailable[item[0]] = dict(
                    duplicate_modules=duplicate,
                    population=note["population"],
                    labels={s: r["label"] for s, r in note["labels"].items()},
                )
            continue
        yield item, note, kwargs


def iter_pairs():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, _, _ in chain(history(), prospective()):
            yield item[0], item[2]


def project(pair, ref, kwargs, *, cold=False, reverse=False):
    from codeimpact.real_evaluate import canonical_hash

    for snapshot in (pair.base, pair.head):
        snapshot.files = dict(sorted(snapshot.files.items(), reverse=reverse))
    require(canonical_hash(pair.model_dump(mode="json")) == ref["inputs_sha256"], "Detached source")
    old = atlas_engine.Parent.from_reference(ref["reference"])
    tests = tuple(sorted(ref["labels"]))
    capture = kwargs.get("capture", {})
    args = dict(extra=capture.get("review_data"), revisions=capture.get("revisions"))
    # Do not pass the case record or the historical judgments to the candidate.
    parent = {k: ref[k] for k in ("orders", "categories", "decisions", "invalid", "identities")}
    out = engine.infer(pair, old, tests, parent, cold=cold, **args)
    engine.verify(pair, old, tests, parent, out, cold=cold, **args)
    result = {
        k: ref[k]
        for k in ("direct", "repository", "population", "changes", "inputs_sha256", "labels")
    }
    for key in ("orders", "categories"):
        out[key].update({a: ref[key][a] for a in atlas_study.REFERENCES})
        out[key]["atlas"] = ref[key]["combined"]
        out[key]["atlas_conditional"] = ref[key]["conditional"]
    return dict(**result, **out, reference=ref)


def development(**mode):
    frozen = evaluate_atlas.load()["cases"]
    result = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, _, kwargs in history():
            cid = item[0]
            ref = frozen[cid]
            pair = atlas_inputs.source_identity(item, ref, mode.get("reverse", False))
            require(cid not in result, "Repeated development input")
            result[cid] = project(pair, ref, kwargs, **mode)
    require(result.keys() == frozen.keys() and len(frozen) == 483, "Missing history")
    return result


def reference(item, note, extra, reverse, cold, settings, repository=None):
    """Use exactly the Atlas predecessor ladder, with this study's screen root."""
    from scripts import horizon_screen, lifecycle_receipt, semantic_study
    from scripts.semantic_study import base

    cohort = note["population"].removeprefix("horizon-")
    require(cohort in {"general", "enriched"}, "Unknown cohort")
    opts, identity = settings
    repo = (
        repository
        or json.loads((horizon_screen.DATA / (item[0] + ".json")).read_bytes())["repository"]
    )
    row = base.scope.evaluate(item, repo, cohort, None, opts, identity, reverse=reverse, cold=cold)
    production = row["shipped"]
    edges = row["shipped_edges"]
    row = base.package_study.evaluate(item, row, opts, cold=cold)
    for predecessor in (base.batch_study, base.helper_study, base.base, base, semantic_study):
        row = predecessor.evaluate(item, row, opts, cold=cold, **extra)
    require(row["production"] == production, "Shipped drift")
    row.update(
        population=note["population"],
        kind=note["kind"],
        mechanisms=note["mechanisms"],
        operation=note["operation"],
        delivery=note.get("delivery"),
        production_edges=edges,
    )
    old = atlas_inputs.lifecycle_inputs.evaluate(
        item, row, opts, reverse=reverse, cold=cold, **extra
    )
    lifecycle_receipt.validate_case(old)
    prior = atlas_inputs.saferunner_study.analyze(
        item, old, opts, reverse=reverse, cold=cold, **extra
    ) | dict(reference=old)
    return atlas_study.project(item, prior, extra, cold=cold, reverse=reverse)


def fresh(*, unavailable, cold=False, reverse=False):
    out = {}
    settings = semantic_inputs.settings()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, note, kwargs in prospective(unavailable):
            cid = item[0]
            require(cid.startswith("horizon_") and cid not in out, "Cohort overlap")
            frozen = reference(item, note, kwargs, reverse, cold, settings)
            out[cid] = project(item[2], frozen, kwargs, cold=cold, reverse=reverse)
            out[cid]["mechanisms"] = note["mechanisms"]
    return out

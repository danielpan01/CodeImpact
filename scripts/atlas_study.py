"""Join the label-free projection to authenticated comparator orders for evaluation."""

import warnings

from codeimpact.real_evaluate import require
from scripts import atlas_engine as engine
from scripts import atlas_inputs as inputs
from scripts.audit_semantic_flow import projects
from scripts.saferunner_metrics import REFERENCES as PRIOR

REFERENCES = (*PRIOR, "safe_runner")
ARMS = (*REFERENCES, *engine.ARMS)
SKIP = {"authored", "derived", "control", "response-control"}


def project(item, ref, extra, *, cold=False, reverse=False):
    pair = inputs.source_identity(item, ref, reverse)
    capture = extra.get("capture", {})
    args = dict(extra=capture.get("review_data"), revisions=capture.get("revisions"))
    old = engine.Parent.from_reference(ref)
    tests = tuple(sorted(item[3]))
    result = engine.infer(pair, old, tests, cold=cold, **args)
    engine.verify(pair, old, tests, result, **args)
    case = {
        k: ref[k]
        for k in ("direct", "repository", "inputs_sha256", "changes", "population", "labels")
    }
    for key in ("orders", "categories"):
        result[key].update({k: ref[key][k] for k in PRIOR})
        result[key]["safe_runner"] = ref[key]["combined"]
    return dict(case, **result, reference=ref)


def development(*, cold=False, reverse=False):
    frozen = inputs.historical_reference()
    cases = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, _, kwargs in inputs.development():
            cid = item[0]
            require(cid in frozen and cid not in cases, "Overlapping history")
            cases[cid] = project(item, frozen[cid], kwargs, cold=cold, reverse=reverse)
    require(cases.keys() == frozen.keys() and len(cases) == 460, "Incomplete development study")
    return projects(cases)


def prospective(*, cold=False, reverse=False):
    cases = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        settings = inputs.semantic_inputs.settings()
        for item, note, kwargs in inputs.prospective():
            cid = item[0]
            require(
                cid.startswith("atlas_") and cid not in cases, "Unexpected prospective identity"
            )
            ref = inputs.fresh_reference(item, note, kwargs, reverse, cold, settings)
            cases[cid] = project(item, ref, kwargs, cold=cold, reverse=reverse)
            cases[cid]["mechanisms"] = note["mechanisms"]
    return cases

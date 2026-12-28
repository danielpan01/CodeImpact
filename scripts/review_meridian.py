"""Post-freeze review, outside the measured inputs. All example code stays inert."""

import argparse
import json

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import (
    check_prism,
    horizon_engine,
    meridian_engine,
    prism_engine,
    review_prism,
    semantic_inputs,
)
from scripts.scope_study import ROOT, serialize

SID = "checks/test_lamp.py::Lantern.test_lamp"
SHADOWED = {"_classSetupFailed": "False", "_class_cleanups": "[]"}


def example(field, head, reverse):
    files = review_prism.launcher(head, shadow=True)
    del files["shop/argparse.py"]
    path = SID.partition("::")[0]
    require(files[path].count("light") == 2, "Changed launcher")
    files[path] = files[path].replace("light", field)
    return {"files": dict(reversed(files.items())) if reverse else files}


def probe(field, reverse):
    pair = AnalysisRequest(base=example(field, False, reverse), head=example(field, True, reverse))
    old, tests, atlas = review_prism.prior(pair, semantic_inputs.settings()[0])
    args = check_prism.authored_runner(pair)
    inputs = pair, old, tests, atlas
    previous = horizon_engine.infer(*inputs, **args)
    horizon_engine.verify(*inputs, previous, **args)
    prism = prism_engine.infer(*inputs, previous=previous, **args)
    prism_engine.verify(*inputs, prism, previous=previous, **args)
    options = dict(**args, previous=previous, prism=prism, cold=reverse)
    result = meridian_engine.infer(*inputs, **options)
    meridian_engine.verify(*inputs, result, **options)
    claim = prism["decisions"][SID]
    require(
        SID not in old.order
        and claim["action"] == "add"
        and claim["kind"] == "script"
        and SID not in result["vetoes"]
        and SID not in result["orders"]["source"]
        and SID in result["orders"]["combined"],
        "Frozen conditional script decision not reproduced",
    )
    return dict(
        test=SID,
        inherited=claim,
        review=result["safety"][SID],
        overwritten_by=SHADOWED.get(field),
        rejection_required=field in SHADOWED,
    )


def review():
    claims = {}
    for field in ("light", *SHADOWED):
        row = probe(field, False)
        require(row == probe(field, True), "File order or preparation changed review")
        claims[field] = row
    return dict(
        scope="authored post-freeze review only",
        claims=claims,
        safe=not any(row["rejection_required"] for row in claims.values()),
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--require-safe", action="store_true")
    args = cli.parse_args()
    report = review()
    path = ROOT / "reports" / "meridian-v1" / "post-freeze.json"
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(serialize(report))
    print(json.dumps({"safe": report["safe"], "collisions": sorted(SHADOWED)}))
    if args.require_safe and not report["safe"]:
        raise SystemExit("Release rejected: TestCase replaces both launcher methods.")


if __name__ == "__main__":
    main()

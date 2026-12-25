"""Recompute the sealed first comparison and the full per-budget tables."""

import argparse
import hashlib
import json
import warnings

from codeimpact.real_evaluate import require
from scripts import argument_metrics
from scripts import argument_study as study
from scripts.argument_study import DATA, ROOT, checked, digest, previous, serialize

FREEZE = "a8337ff7872affa6fdbcc177e5ddcad95d8fe472daf392a813c0b69654ff671f"
SOURCE = "f2d348dda9fcefba45874c56b922923e7fd51b6d7eef43e2547af92e892baef5"
FRESH = "d2403185c048ace185e3ff5fafd7a9c699930af3df242b7f1b5aaba14dfafb9e"
RESOURCES = "b34fd733c1cc68f2f3925b520f56f62d4f1529909c696245f43b8397400f7198"
FIRST = "0c60d83cda1cad9b99ad4ec67e6ee56f6c4e375746cce5b7db76b4358097f12d"
VIEWS = "01eb0291671a60ec8ff5dfe50d945eec5a080dc3d37963074c0067ecc0c6f58e"


def load():
    study.seals(FREEZE, SOURCE)
    previous.load()
    checked(DATA, "resources.json", RESOURCES)
    blind = json.loads(checked(DATA, "fresh-first.json", FRESH))
    report = json.loads(checked(DATA, "first-result.json", FIRST))
    require(
        report["review"] == blind["review"] == "draft"
        and report["version"] == blind["version"] == 1
        and report["freeze"] == blind["freeze"] == FREEZE
        and report["source"] == blind["source"] == SOURCE
        and report["blind_sha256"] == FRESH
        and report["parent"] == previous.FIRST
        and report["resources_sha256"] == RESOURCES
        and blind["cases"]
        == {cid: c for cid, c in report["cases"].items() if c["population"] == "fresh"},
        "Inconsistent holdout or release metadata",
    )
    return report


def replay(*, reverse=False, cold=False):
    load()
    blind = study.fresh(FREEZE, SOURCE, reverse=reverse, cold=cold)
    require(
        serialize(blind) == checked(DATA, "fresh-first.json", FRESH), "First fresh result drift"
    )
    history = study.development(reverse=reverse, cold=cold)
    result = study.assemble(history, blind, RESOURCES)
    require(serialize(result) == checked(DATA, "first-result.json", FIRST), "Study result drift")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--cold", action="store_true")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="invalid escape sequence", category=SyntaxWarning)
        result = replay(reverse=args.reverse, cold=args.cold)
    views = serialize(argument_metrics.views(result, FIRST))
    require(hashlib.sha256(views).hexdigest() == VIEWS, "Budget matrix drift")
    if not args.verify_only:
        out = ROOT / "reports/argument-dispatch-v1.json"
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(serialize(result))
        matrix = out.with_name("argument-dispatch-picks-v1.json")
        matrix.write_bytes(views)
        require(digest(out) == FIRST and digest(matrix) == VIEWS, "Output changed")
    print(len(result["cases"]), "cases", FIRST)
    print("Budget tables", VIEWS)
    print("First fresh", FRESH)
    print(result["decision"])


if __name__ == "__main__":
    main()

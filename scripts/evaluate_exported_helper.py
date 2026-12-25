"""Recompute the sealed first comparison and the full per-budget tables."""

import argparse
import hashlib
import json
import warnings

from codeimpact.real_evaluate import require
from scripts import helper_metrics
from scripts import helper_study as study
from scripts.helper_study import DATA, ROOT, checked, digest, previous, serialize

FREEZE = "91cf47ed8c14a372182bbe52e1e8877813ffb0e2a357861481b302c1ab30336d"
SOURCE = "57e8d6a49c827772aa880115bfbe259c6dbb2c924bc59b376fe59c774bebd0c7"
FRESH = "15b497c056bbbbdb01a2621c500b133bceb749838184fda5d479ea76aee5fe6c"
RESOURCES = "0bf25441f0de320af7221f4ff693e2cad7afd09ed64fbed4d7f90e2d4c66c2da"
FIRST = "6dbb108efdbe16e7cd555a24612f87edbec8772d679b1ecc482cec34f8ff8e3e"
VIEWS = "5620d766fd8a8ea03c9f9f489b49e162d063573309adeda90f912e588a8b1837"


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
    views = serialize(helper_metrics.views(result, FIRST))
    require(hashlib.sha256(views).hexdigest() == VIEWS, "Budget matrix drift")
    if not args.verify_only:
        out = ROOT / "reports/exported-helper-v1.json"
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(serialize(result))
        matrix = out.with_name("exported-helper-picks-v1.json")
        matrix.write_bytes(views)
        require(digest(out) == FIRST and digest(matrix) == VIEWS, "Output changed")
    print(len(result["cases"]), "cases", FIRST)
    print("Budget tables", VIEWS)
    print("First fresh", FRESH)
    print(result["decision"])


if __name__ == "__main__":
    main()

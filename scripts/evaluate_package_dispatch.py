"""Recompute the sealed first comparison and the full per-budget tables."""

import argparse
import hashlib
import json
import warnings

from codeimpact.real_evaluate import require
from scripts import package_metrics
from scripts import package_study as study
from scripts.package_study import DATA, ROOT, checked, digest, previous, serialize

FREEZE = "77d0ae2214c251d59924982bb3ee06eadc9714ac77d090fb78042c06149ea55c"
SOURCE = "568c0e39bb69cd55510925b440e006cb9aa77428ed65933ffa8d6ebb54c7ad80"
FRESH = "f57699ea6663a4744a2d4cdc39f5b2dac34119379de346b598e991059fb949d0"
RESOURCES = "0da41b81ff1d70f4918ae27f9e89d614c6af6d46cfa7d33d6abf0188e4fe5c66"
FIRST = "6c5a4b836de1d81fbfb323f5cf1c6a9e64224fd365aebdff028345aa8a61c18a"
VIEWS = "63680509991bd396efaab9453fa11ccfd66a73711b5e2676f0e97137925f612f"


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
    views = serialize(package_metrics.views(result, FIRST))
    require(hashlib.sha256(views).hexdigest() == VIEWS, "Budget matrix drift")
    if not args.verify_only:
        out = ROOT / "reports/package-dispatch-v1.json"
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(serialize(result))
        matrix = out.with_name("package-dispatch-picks-v1.json")
        matrix.write_bytes(views)
        require(digest(out) == FIRST and digest(matrix) == VIEWS, "Output changed")
    print(len(result["cases"]), "cases", FIRST)
    print("Budget tables", VIEWS)
    print("First fresh", FRESH)
    print(result["decision"])


if __name__ == "__main__":
    main()

"""Recompute the sealed first comparison and the full per-budget tables."""

import argparse
import hashlib
import json
import warnings

from codeimpact.real_evaluate import require
from scripts import batch_metrics
from scripts import batch_study as study
from scripts.batch_study import DATA, ROOT, checked, digest, previous, serialize

FREEZE = "1beef232893c5a2bcd60fd02fddb4a9d920bb982a0024f221f041dd68c76111d"
SOURCE = "68f271d881303df4b48f8e7fcc478540cb3f5f2a8eb02fdfd398e1ee04f99a26"
FRESH = "e8614635bed98d2915175bada6f8782d6e79a5145ad003dcb3eb5de8f3e0ae21"
RESOURCES = "4f2e00af3ccdc1c996b6947ff2d528f093ce64472176ab35ac26b46db532d2e8"
FIRST = "0b80f22199020710032cb492f0698bbca79d653dbafa93c05c8f83cf1df54a46"
VIEWS = "28849f12e3643d1afdee7c13decd4aa5bb2a09ee55e244b48e39254821868600"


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
    views = serialize(batch_metrics.views(result, FIRST))
    require(hashlib.sha256(views).hexdigest() == VIEWS, "Budget matrix drift")
    if not args.verify_only:
        out = ROOT / "reports/batch-pipeline-v1.json"
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(serialize(result))
        matrix = out.with_name("batch-pipeline-picks-v1.json")
        matrix.write_bytes(views)
        require(digest(out) == FIRST and digest(matrix) == VIEWS, "Output changed")
    print(len(result["cases"]), "cases", FIRST)
    print("Budget tables", VIEWS)
    print("First fresh", FRESH)
    print(result["decision"])


if __name__ == "__main__":
    main()

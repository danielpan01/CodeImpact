"""Rebuild and compare all release bytes. Never overwrite the candidate or holdout."""

import argparse
import hashlib
import json

from codeimpact.real_evaluate import require
from scripts import scope_study as study
from scripts import scope_views
from scripts.scope_study import DATA, ROOT, checked, serialize

FREEZE = "4ac85a62fddea06faff3bdcdcfb3108e775bafa872621599425e79d6e09501a6"
SOURCE = "460277516d901a72c6c57ccd9fa7b07382ae0fc8752ed60222883fe4378fa815"
FRESH = "2f1657e655d1b38bc6265f7603ec4d2cda64ee8266397207fa56b0b0a020c48a"
RESOURCES = "30caec2d6fed560e663fa0c8c63589e12f28d755d83afa7580b89d279c13bcd4"
FIRST = "3396021037e5614d68ffb2af9bac4d699a8b9f095c12f5c6d8f69a37fe830e82"

VIEWS = "8c4ef3c6eb4180f7b35c6cde78a436afae5e3c2c73925db0c94e41ef1282ac4f"
SAFETY = "e8093d4815b2f2d90360716fbdb59240d9dfe6959509f1f1fac757e90c691db5"


def load():
    study.check_freeze(FREEZE)
    checked(ROOT, "scripts/scope_safety.py", SAFETY)
    require(
        checked(DATA, "sources.json", SOURCE) == serialize(study.source_pin()), "Source pin drift"
    )
    checked(DATA, "resources.json", RESOURCES)
    checked(study.predecessor.DATA, "first-result.json", study.predecessor.FIRST)
    report = json.loads(checked(DATA, "first-result.json", FIRST))
    holdout = json.loads(checked(DATA, "fresh-first.json", FRESH))
    require(
        report["freeze"] == FREEZE
        and report["review"] == "draft"
        and report["version"] == 1
        and report["source"] == SOURCE
        and report["blind_sha256"] == FRESH
        and report["parent"] == study.predecessor.FIRST
        and report["resources_sha256"] == RESOURCES
        and holdout["cases"]
        == {cid: c for cid, c in report["cases"].items() if c["population"] == "fresh"},
        "Conflicting study metadata",
    )
    return report


def replay(*, reverse=False, cold=False):
    load()
    fresh = study.fresh(FREEZE, SOURCE, reverse=reverse, cold=cold)
    require(serialize(fresh) == checked(DATA, "fresh-first.json", FRESH), "Fresh result changed")
    history = study.history(reverse=reverse, cold=cold)
    result = study.assemble(history, fresh, RESOURCES)
    require(serialize(result) == checked(DATA, "first-result.json", FIRST), "Scope result changed")
    count = scope_views.check_exclusions(result["cases"], reverse=reverse)
    print(count, "cases with exclusions passed additional safety review")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cold", action="store_true")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    result = replay(reverse=args.reverse, cold=args.cold)
    matrix = serialize(scope_views.views(result, FIRST))
    require(hashlib.sha256(matrix).hexdigest() == VIEWS, "Case and budget table drift")
    if not args.verify_only:
        out = ROOT / "reports/module-scope-v1.json"
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(serialize(result))
        require(study.digest(out) == FIRST, "Output changed")
        views = out.with_name("module-scope-picks-v1.json")
        views.write_bytes(matrix)
        require(study.digest(views) == VIEWS, "Budget export changed")
    print("Budget tables", VIEWS)
    print(len(result["cases"]), "cases", FIRST)
    print("Fresh", FRESH)
    print(result["decision"])


if __name__ == "__main__":
    main()

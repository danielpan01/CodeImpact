"""Post-freeze independence audit. No admission decisions or predictions are rewritten."""

import argparse
import ast
import json
from collections import defaultdict

from codeimpact.real_evaluate import require
from scripts import evaluate_product_transfer as study
from scripts.transfer_metrics import summarize
from scripts.transfer_panel import DATA, SIDES, read, sha


def overlaps(cases):
    """Flag shared accounts and identical nonempty modules, even across sides or paths."""
    owners = defaultdict(set)
    modules = defaultdict(lambda: defaultdict(set))
    for cid, case in cases.items():
        owners[case["repository"].split("/")[0].casefold()].add(cid)
        for side in SIDES:
            for path, text in case["inputs"][side]["files"].items():
                tree = ast.parse(text)
                if tree.body:
                    key = sha(ast.dump(tree).encode())
                    modules[key][cid].add(path)
    return {
        "owners": {k: sorted(ids) for k, ids in owners.items() if len(ids) > 1},
        "shared_modules": {
            key: {cid: sorted(paths) for cid, paths in projects.items()}
            for key, projects in modules.items()
            if len(projects) > 1
        },
    }


def flagged(matches):
    ids = set()
    for groups in matches.values():
        for shared in groups.values():
            ids.update(shared)
    return sorted(ids)


def sensitivity(records, notes, matches):
    """Drop both endpoints of every flag. Require the intact original inventory first."""
    require(records.keys() == notes.keys(), "Incomplete study")
    omitted = set(flagged(matches))
    require(omitted <= notes.keys(), "Foreign project")
    retained = {k: v for k, v in notes.items() if k not in omitted}
    return summarize({k: records[k] for k in retained}, retained)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sensitivity", action="store_true", help="Recount after flagging")
    args = parser.parse_args()
    notes = study.validate()
    matches = overlaps({cid: read(DATA / (cid + ".json")) for cid in notes})
    result = dict(projects=len(notes), flagged=flagged(matches), **matches)
    if args.sensitivity:
        original = study.recount(notes)
        require(study.receipt(original) == read(study.RECEIPT), "Original result drift")
        groups = sensitivity(original["cases"], notes, matches)
        result["sensitivity"] = {
            k: {
                field: group[field]
                for field in ("admitted", "completed", "failures", "changed_orders")
            }
            | dict(unchanged=group["scores"]["unchanged"]["all"])
            for k, group in groups.items()
        }
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

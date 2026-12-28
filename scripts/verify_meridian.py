"""Offline audit. Consume recorded proof obligations independently of search."""

import argparse
import json
import warnings
from copy import deepcopy
from itertools import chain

from codeimpact.real_evaluate import require
from scripts import (
    atlas_inputs,
    benchmark_meridian,
    check_meridian,
    evaluate_prism,
    meridian_cut_inventory,
    meridian_screen,
    meridian_verify,
    review_meridian,
    semantic_inputs,
    verify_horizon,
    verify_prism,
)
from scripts import evaluate_meridian as study
from scripts import meridian_inputs as data
from scripts.lifecycle_receipt import sha
from scripts.scope_study import checked, digest, serialize

PIN = "c5a87a43218d016131abaca71f32f5ae2f33a7696f611884c09dcc5fa3a393a8"
TRIAL = "d6dfd45508c393f286fb41178f2cb5708e3c97e91095d3767ab45b1696edaa60"
DECISION = "cc03bd4df5cdbd559ecdbce7103623cceaef0e4459bed82c50e30023835e2786"
MISSES = "4cd54fad9e2d90d23b48de425ccdf78d434df6baf8085d3d84fc973efd96d899"
EXTRAS = "61e6e07d25a154cd887457a1c4a803c84e958fa3454cef080fb51803cbb8e41a"


def retrospective(first, pins):
    """Check retrospective review coverage separately from all prediction inputs."""
    misses = json.loads(checked(data.DATA, "fresh-misses.json", MISSES))
    extras = json.loads(checked(data.DATA, "fresh-extras.json", EXTRAS))
    require(
        misses["first_sha256"] == extras["original_sha256"] == pins["first"]
        and misses["freeze"] == extras["freeze_sha256"] == pins["freeze"],
        "Review attached to a different observation",
    )
    expected = {}
    selected = {}
    for cid, case in first["cases"].items():
        labels, direct = case["labels"], set(case["direct"])
        whole = case["orders"]["combined"]
        queue = [s for s in whole if s not in direct]
        for sid, label in labels.items():
            if sid in direct:
                continue
            if label == "affected" and sid not in queue:
                expected.setdefault(cid, set()).add(sid)
            elif label in ("unaffected", "uncertain") and sid in queue:
                rank = dict(unchanged=queue.index(sid) + 1, whole=whole.index(sid) + 1)
                selected.setdefault(cid, {})[sid] = (label, rank)
    require(
        expected == {cid: set(c["callers"]) for cid, c in misses["cases"].items()},
        "Fresh miss review drift",
    )
    require(
        selected
        == {
            cid: {s: (r["label"], r["rank"]) for s, r in c["records"].items()}
            for cid, c in extras["cases"].items()
        },
        "Fresh extra or uncertain review drift",
    )


def inventory():
    base = evaluate_prism.DATA
    records = json.loads((data.DATA / "misses.json").read_bytes())
    first = evaluate_prism.pins()["first"]
    require(first == records["first_sha256"], "Changed error panel")
    panel = json.loads(checked(base, "fresh-first.json", first))["cases"]
    extra = meridian_cut_inventory.build()
    require(
        extra == json.loads((data.DATA / "extras.json").read_bytes()), "Changed extra inventory"
    )
    missing = set()
    expected = set()
    for cid, c in panel.items():
        picked = set(c["orders"]["combined"])
        expected.update(
            (cid, sid)
            for sid, v in c["labels"].items()
            if v == "affected" and sid not in c["direct"] and sid not in picked
        )
    for cid, case in records["cases"].items():
        source = json.loads(checked(base / "screen", cid + ".json", case["capture_sha256"]))
        require(
            case["repository"] == panel[cid]["repository"]
            and case["first_missing_dependency"]
            and case["first_unknown"],
            "Unidentified miss",
        )
        for sid, row in case["misses"].items():
            missing.add((cid, sid))
            for side in ("base", "head"):
                require(
                    case["revisions"][side]
                    == source["revisions"][side]["receipt"]["commit"]["sha"],
                    "Wrong revision",
                )
                for entry in row["path"]:
                    path, a, b = entry[side]
                    require(
                        1 <= a <= b <= len(source["inputs"][side]["files"][path].splitlines()),
                        "Bad diagnostic site",
                    )
                require(row["path"][0][side][0] == sid.partition("::")[0], "Detached test")
    require(missing == expected and len(expected) == 49, "Incomplete miss inventory")
    counts = extra["counts"]
    return (
        len(missing),
        *(
            sum(v for k, v in counts.items() if k.startswith(label + " /"))
            for label in ("unaffected", "uncertain")
        ),
    )


def validate(pair, case, kwargs):
    prior = case["reference"]
    require(all(case[f] == prior[f] for f in data.FIELDS), "Altered comparison input")
    old, tests, atlas, args = data.inputs(prior, kwargs)
    result = {k: case[k] for k in data.RESULT}
    for key in ("orders", "categories"):
        require(case[key].keys() == set(data.ARMS), "Missing projection")
        require(
            all(case[key][a] == prior[key][data.PRISM.get(a, a)] for a in data.FROZEN),
            "Altered reference",
        )
        result[key] = {a: case[key][a] for a in data.OPTIONS}
    meridian_verify.examine(pair, old, tests, atlas, result=result, **args)
    return len(case["decisions"]) + len(case["safety"])


def audit():
    require(inventory() == (49, 38, 7), "Missing error record")
    prior = evaluate_prism.load()
    pins = study.pins()
    report = study.load()
    first = json.loads(checked(data.DATA, "fresh-first.json", pins["first"]))
    retrospective(first, pins)
    require(first["freeze"] == report["freeze"] == pins["freeze"], "Changed first observation")
    cases = report["cases"]
    dev = verify_horizon.development(cases, prior["cases"], first["cases"], report["fresh"])
    seen = set()
    missing = {}
    claims = 0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for item, note, kwargs in chain(
            data.historical(), semantic_inputs.screened(meridian_screen)
        ):
            cid = item[0]
            require(cid not in seen and cid not in missing, "Duplicate input")
            if issue := data.prism_inputs.unavailable(item, note):
                missing[cid] = issue
                continue
            seen.add(cid)
            case = cases[cid]
            pair = atlas_inputs.source_identity(item, case, False)
            if cid not in dev:
                require(
                    case["population"] == note["population"]
                    and case["mechanisms"] == note["mechanisms"],
                    "Changed review cohort",
                )
                verify_horizon.validate(pair, case["reference"]["reference"], kwargs)
                verify_prism.validate(pair, case["reference"], kwargs)
            claims += validate(pair, case, kwargs)
    require(
        seen == cases.keys() and missing == report["unavailable"] == prior["unavailable"],
        "Study coverage",
    )
    values = study.assemble(dev, missing, first)
    for key, path in study.OUTPUT.items():
        require(
            serialize(values[key]) == checked(study.REPORTS, path, pins[key]),
            "Changed artifact " + path,
        )
    print(f"Verified {len(dev)} development and {len(first['cases'])} pairs, {claims} claims")
    return cases, values["summary"]["gates"]


def release(cases, gates, trial):
    gates = deepcopy(gates)
    safety = check_meridian.review()
    post_freeze = review_meridian.review()
    failed = {}
    if trial is not None:
        record = json.loads(checked(data.DATA, "resources.json", trial))
        for name, result in benchmark_meridian.verify(record, cases).items():
            if not result["passed"]:
                failed[name] = {k: v for k, v in result["checks"].items() if not all(v.values())}
    for g in gates.values():
        require(g["resource_status"] == "pending", "Prejudged resource trial")
        g["resource_status"] = "pending" if not trial else "failed" if failed else "passed"
        if not trial or failed:
            g["blockers"].append("Cold resource failure" if trial else "Resource trial pending")
        if not post_freeze["safe"]:
            g["blockers"].append("Post-freeze safety review failed")
        g["eligible_for_review"] = not g["blockers"]
    return dict(
        version="meridian-v1",
        projections=gates,
        controls=safety,
        post_freeze=post_freeze,
        resources=trial,
        failures=failed,
        activation=False,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical", action="store_true")
    parser.add_argument("--analysis-only", action="store_true")
    args = parser.parse_args()
    if args.historical:
        print(study.baseline(), "predecessor files matched", inventory(), "panel errors")
        return
    result = release(*audit(), None if args.analysis_only else TRIAL)
    raw = serialize(result)
    print(sha(raw))
    if not args.analysis_only:
        require(sha(raw) == DECISION, "Release decision drift")
    path = study.REPORTS / ("analysis.json" if args.analysis_only else "release.json")
    path.write_bytes(raw)
    require(digest(path) == sha(raw), "Release materialization failed")
    for arm, g in result["projections"].items():
        print(arm, g["blockers"])


if __name__ == "__main__":
    main()

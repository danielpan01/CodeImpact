"""Pinned, read-only Meridian comparison over a complete Prism projection."""

import argparse
import json
import os
import subprocess
import sys
import warnings
from functools import partial
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import (
    atlas_inputs,
    check_meridian,
    evaluate_meridian,
    meridian_inputs,
    meridian_screen,
    semantic_inputs,
    verify_meridian,
)
from scripts import export_atlas_comparison as atlas
from scripts import export_prism_comparison as prior
from scripts import export_semantic_comparison as archive
from scripts.scope_study import ROOT
from scripts.transfer_scores import LIMITS, POOLS

VERSION = "meridian-comparison-v1"
WEB = ROOT / "web/src"
INDEX = WEB / "meridian-index.json"
ARMS = ("source", "combined")
EXAMPLES = {"recover": "prism_145", "guard": "prism_277"}
SCENARIOS = {"pytest-provider-v1", "native-package-v1", "socket-setup-v1"}


def scenario(kind, assumptions):
    require(
        kind in {"scoped-call", "guard-dominance"}
        and isinstance(assumptions, list)
        and assumptions == sorted(set(assumptions))
        and set(assumptions) <= SCENARIOS
        and (kind == "scoped-call" or not assumptions),
        "Unknown scenario",
    )


def envelope(study, pool, budget):
    require(pool in POOLS and budget in LIMITS, "Unsupported pool or budget")
    value = dict(version=VERSION, study=study, pool=pool, budget=budget)
    return value | dict(checksum=atlas.checksum(value))


def authenticate(value, pins=None):
    study = value["study"]
    cid = study["prior"]["prior"]["atlas"]["case"]
    index = pins if pins is not None else json.loads(INDEX.read_bytes())
    require(
        value == envelope(study, value["pool"], value["budget"])
        and cid in index
        and study["candidate"] in ARMS
        and index[cid][study["candidate"]] == atlas.checksum(study),
        "Unrecognized Meridian projection",
    )


def bundled(name):
    require(name in EXAMPLES, "Unknown example")
    data = json.loads((WEB / f"meridian-{name}.json").read_bytes())
    authenticate(data)
    return data


def sources(one=None):
    if one is None or not one.startswith("meridian_"):
        yield from prior.sources(one)
    if one is None or one.startswith("meridian_"):
        yield from semantic_inputs.screened(meridian_screen)


def project(cid, case, pair, arm, rationale, capture, source, misses):
    baseline = case["reference"]
    p = prior.project(cid, baseline, pair, arm, rationale, capture, source)
    order = list(p["order"])
    require(
        order == case["orders"]["prism_source" if arm == "source" else "prism"], "Changed reference"
    )
    sites = atlas.Sites(source)
    proofs = {}
    stops = {}
    for sid in sorted(case["labels"]):
        why = case["unsupported"].get(sid, case["limit"])
        if why:
            stops[sid] = archive.text(why)
        if sid in misses.get("misses", {}):
            stops[sid] = archive.text(
                "Source review · "
                + misses["first_missing_dependency"]
                + " "
                + misses["first_unknown"]
            )
    # A veto cannot be exported as a new call. The five authored controls
    # have their own signed-offline reproduction, apart from measured rows.
    require(not case["vetoes"], "Use CLI to inspect a restored ancestor")
    for sid, row in sorted(case["decisions"].items()):
        scenario(row["kind"], row["assumptions"])
        if row["assumptions"] and arm == "source":
            stops[sid] = (
                "Requires " + ", ".join(row["assumptions"]) + ". Inspect the combined projection."
            )
            continue
        removing = row["action"] == "remove"
        require(
            sid not in case["direct"] and (sid in order) == removing and sid in case["labels"],
            "Conflicting change",
        )
        if removing:
            require(sid in case["graphs"], "Missing graph closure")
            order.remove(sid)
        else:
            order.append(sid)
        fact = sites.proof(
            sid,
            row
            | dict(
                action="exclude" if removing else "add",
                assumptions=[],
                reason=row.get(
                    "reason", "Bound arguments reach the changed operation in both revisions."
                ),
            ),
        )
        fact["assumptions"] = row["assumptions"]
        proofs[sid] = fact
        stops.pop(sid, None)
    require(order == case["orders"][arm], "Incorrect candidate order")
    return dict(
        candidate=arm,
        prior=p,
        proofs=proofs,
        order=order,
        definitions=sites.definitions,
        targets=sites.targets,
        stops=stops,
        prior_stops={
            sid: archive.text(reason)
            for sid in sorted(case["labels"])
            if (reason := baseline["unsupported"].get(sid, baseline["limit"]))
        },
    )


def projections(cases, one=None):
    misses = json.loads((meridian_inputs.DATA / "misses.json").read_bytes())["cases"]
    seen = set()
    for item, note, kwargs in sources(one):
        cid = item[0]
        if one and cid != one:
            continue
        require(cid in cases and cid not in seen, "Duplicate or missing input")
        seen.add(cid)
        case = cases[cid]
        pair = atlas_inputs.source_identity(item, case, False)
        verify_meridian.validate(pair, case, kwargs)
        rationale = partial(atlas_inputs.rationale, cid)
        if cid.startswith(("horizon_", "prism_", "meridian_")):
            rationale = {s: r.get("rationale") for s, r in note["labels"].items()}.get
        source = atlas.Sites.prepare(case["reference"]["reference"]["reference"]["reference"], pair)
        for arm in ARMS:
            try:
                yield (
                    cid,
                    arm,
                    project(
                        cid,
                        case,
                        pair,
                        arm,
                        rationale,
                        kwargs.get("capture"),
                        source,
                        misses.get(cid, {}),
                    ),
                )
            except (KeyError, ValueError, TypeError) as exc:
                raise ValueError("Comparison record " + cid + " " + arm) from exc
        if one:
            return
    require(one is None and seen == cases.keys(), "Incomplete projection set")


def controls():
    checks = check_meridian.review()["controls"]
    out = {}
    for name, sid, _, pair in check_meridian.authored():
        row = checks[name]
        facts = {}
        for key in ("base", "head"):
            facts[key] = []
            for event in row["review"][key]["events"]:
                line = event["site"][0]
                source = getattr(pair, key).files[event["path"]].splitlines()[line - 1]
                facts[key].append(event | dict(code=source.strip()))
        out[name] = dict(
            test=sid,
            facts=facts,
            selected=row["selected"],
            witness=row["prior_witness"],
            kind=row["rejected"]["kind"],
        )
    return out


def licenses():
    out = {}
    for cid in EXAMPLES.values():
        blob = json.loads((meridian_inputs.prism_screen.DATA / (cid + ".json")).read_bytes())
        out[cid] = blob["revisions"]["head"]["receipt"]["license"]["text"]
    return out


def stream(cases, index):
    if index:
        table = {}
        for cid, arm, study in projections(cases):
            table.setdefault(cid, {})[arm] = atlas.checksum(study)
        with INDEX.open("x") as out:
            json.dump(table, out, sort_keys=True, indent=2)
            out.write("\n")
        return
    pins = json.loads(INDEX.read_bytes())
    require(
        pins.keys() == cases.keys() and all(set(d) == set(ARMS) for d in pins.values()),
        "Comparison inventory drift",
    )
    for name, value in (("licenses", licenses()), ("controls", controls())):
        require(
            json.loads((WEB / f"meridian-{name}.json").read_bytes()) == value,
            "Changed bundled " + name,
        )
    examples = {cid: bundled(key) for key, cid in EXAMPLES.items()}
    with subprocess.Popen(
        ["node", str(atlas.READER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as child:
        try:
            for cid, arm, study in projections(cases):
                require(pins[cid][arm] == atlas.checksum(study), "Comparison stamp " + cid)
                if arm == "combined" and cid in examples:
                    require(
                        examples[cid] == envelope(study, "unchanged", "all"),
                        "Bundled projection drift",
                    )
                for pool, limit in (("whole_head", "all"), ("unchanged", "5")):
                    child.stdin.write(archive.encode(envelope(study, pool, limit)))
            child.stdin.close()
            require(child.wait(timeout=90) == 0, "Reader failed")
            result = json.loads(child.stdout.read(4096))
            require(result["files"] == 4 * len(cases), "Missing projection")
        except BaseException:
            child.kill()
            raise
    print(json.dumps(result, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--index", action="store_true")
    group.add_argument("--verify", action="store_true")
    for key, v in dict(
        case="prism_145", candidate="combined", pool="unchanged", budget="all", output="-"
    ).items():
        parser.add_argument("--" + key, default=os.environ.get(key.upper()) or v)
    args = parser.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        cases = evaluate_meridian.load()["cases"]
        if args.verify or args.index:
            return stream(cases, args.index)
        require(args.case in cases and args.candidate in ARMS, "Unsupported comparison")
        value = next(v for _, a, v in projections(cases, args.case) if a == args.candidate)
        result = envelope(value, args.pool, args.budget)
        authenticate(result)
        blob = archive.encode(result)
        if args.output == "-":
            sys.stdout.buffer.write(blob)
        else:
            with Path(args.output).open("xb") as out:
                out.write(blob)


if __name__ == "__main__":
    main()

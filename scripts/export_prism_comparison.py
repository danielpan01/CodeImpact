"""Bounded read-only delta over a complete Horizon projection."""

import argparse
import json
import os
import subprocess
import sys
import warnings
from functools import partial
from itertools import chain
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import atlas_inputs, horizon_inputs, prism_inputs, semantic_inputs
from scripts import (
    export_atlas_comparison as atlas,
)
from scripts import (
    export_horizon_comparison as h,
)
from scripts import (
    export_semantic_comparison as archive,
)
from scripts.scope_study import ROOT
from scripts.transfer_scores import LIMITS, POOLS

VERSION = "prism-comparison-v1"
INDEX = ROOT / "web/src/prism-index.json"
STOPS = INDEX.with_name("prism-stops.json")
ARMS = ("source", "combined")
CONTRACTS = {
    "prefix": ((),),
    "session": (("http-session-v1",), ("async-loop-v1", "http-session-v1")),
    "table": (("pandas-columns-v1",), ("numpy-range-v1", "pandas-columns-v1")),
    "script": (("python-script-v1",),),
    "console": (("posix-pipe-v1", "project-script-v1", "pytest-param-v1"),),
    "closed-call": ((),),
}
EXPLANATION = {
    "prefix": "An explicit call reaches the first changed statement.",
    "session": "The request prepares its headers before it can receive an external result.",
    "table": "The supplied columns reach the changed operation before the join.",
    "script": "Under the stated launch contract the script registers a changed option.",
    "console": "The invoked fixture helper supplies arguments to the declared entry point.",
    "closed-call": "Both revisions exclude the edited operation and independent startup paths.",
}


def scenario(key, scenarios):
    require(
        key in CONTRACTS and type(scenarios) is list and tuple(scenarios) in CONTRACTS[key],
        "Unknown scenario",
    )
    return True


def envelope(study, pool, budget):
    require(pool in POOLS and budget in LIMITS, "Unsupported pool or budget")
    out = dict(version=VERSION, study=study, pool=pool, budget=budget)
    return out | dict(checksum=atlas.checksum(out))


def project(cid, case, pair, arm, rationale, capture, source):
    from scripts import prism_cut_check, prism_reach_check

    require(arm in ARMS, "Unknown Prism arm")
    parent = case["reference"]
    former = h.project(cid, parent, pair, arm, rationale, capture=capture, prepared=source)
    origin = list(former["order"])
    require(
        origin == case["orders"]["horizon_source" if arm == "source" else "horizon"],
        "Detached reference",
    )
    order = origin.copy()
    sites = atlas.Sites(source)
    proofs = {}
    audit = prism_reach_check.Audit()
    old, _, _, args = prism_inputs.inputs(parent, dict(capture=capture or {}))
    for sid, row in sorted(case["decisions"].items()):
        kind = row["kind"]
        scenario(kind, row["assumptions"])
        if row["assumptions"] and arm == "source":
            continue
        removing = kind == "closed-call"
        require(
            sid not in case["direct"] and (sid in origin) == removing and sid in case["labels"],
            "Contradictory membership",
        )
        check = prism_cut_check if removing else audit
        check.verify(pair, old, sid, row, extra=args["extra"], revisions=args["revisions"])
        if removing:
            require(
                old.witnesses[sid]["path_revision"] == "both" and sid in case["graphs"],
                "Missing original path",
            )
            order.remove(sid)
        else:
            order.append(sid)
        fact = sites.proof(
            sid,
            row
            | dict(
                action="exclude" if removing else "add",
                assumptions=[],
                reason=row.get("reason", EXPLANATION[kind]),
            ),
        )
        fact["assumptions"] = row["assumptions"]
        proofs[sid] = fact
    require(
        order == case["orders"][arm] and len(set(order)) == len(order),
        "Projection contradicts selection",
    )
    return dict(
        candidate=arm,
        prior=former,
        proofs=proofs,
        order=order,
        definitions=sites.definitions,
        targets=sites.targets,
    )


def sources(one=None):
    if one is None or not one.startswith("prism_"):
        if one and one.startswith("horizon_"):
            yield from horizon_inputs.prospective()
        else:
            yield from chain(horizon_inputs.history(), horizon_inputs.prospective())
    if one is None or one.startswith("prism_"):
        from scripts import prism_screen

        yield from semantic_inputs.screened(prism_screen)


def projections(cases, one=None):
    seen = set()
    for item, note, kwargs in sources(one):
        cid = item[0]
        if one and one != cid:
            continue
        require(cid in cases and cid not in seen, "Missing or duplicate input")
        seen.add(cid)
        case = cases[cid]
        pair = atlas_inputs.source_identity(item, case, False)
        rationale = partial(atlas_inputs.rationale, cid)
        if cid.startswith(("prism_", "horizon_")):
            rationale = {s: r.get("rationale") for s, r in note["labels"].items()}.get
        source = atlas.Sites.prepare(case["reference"]["reference"]["reference"], pair)
        for arm in ARMS:
            try:
                yield (
                    cid,
                    arm,
                    project(cid, case, pair, arm, rationale, kwargs.get("capture"), source),
                )
            except (ValueError, TypeError, KeyError) as exc:
                raise ValueError(f"Unexportable case {cid} {arm}") from exc
        if one:
            return
    require(one is None and seen == cases.keys(), "Unmatched source inventory")


def diagnostics(cases):
    """Attach stops to the pinned whole-head IDs, independent of display rank."""
    notes = {}
    for cid, case in cases.items():
        reasons = case["unsupported"]
        require(reasons.keys() <= case["labels"].keys(), "Detached search diagnostic")
        # Prism v1 has no recorded veto transitions in the 536 sealed rows.
        # A future restoration would need its own validated projection format.
        require(not case["vetoes"], "Unrepresentable veto in sealed comparison")
        notes[cid] = [reasons.get(sid, case["limit"] or "") for sid in sorted(case["labels"])]
    messages = sorted({""} | {item for row in notes.values() for item in row})
    require(all(len(s) <= 200 for s in messages), "Long search diagnostic")
    codes = {s: i for i, s in enumerate(messages)}
    return dict(
        messages=messages,
        cases={cid: [codes[s] for s in row] for cid, row in notes.items()},
    )


def stream(cases, index):
    if index:
        table = {}
        for cid, arm, study in projections(cases):
            table.setdefault(cid, {})[arm] = atlas.checksum(study)
        with INDEX.open("x") as f:
            json.dump(table, f, sort_keys=True, indent=2)
            f.write("\n")
        return
    pins = json.loads(INDEX.read_bytes())
    require(diagnostics(cases) == json.loads(STOPS.read_bytes()), "Search diagnostic drift")
    require(
        cases.keys() == pins.keys() and all(set(d) == set(ARMS) for d in pins.values()),
        "Index drift",
    )
    with subprocess.Popen(
        ["node", str(atlas.READER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as child:
        try:
            for cid, arm, study in projections(cases):
                require(pins[cid][arm] == atlas.checksum(study), "Comparison stamp " + cid)
                for pool, budget in (("whole_head", "all"), ("unchanged", "5")):
                    child.stdin.write(archive.encode(envelope(study, pool, budget)))
            child.stdin.close()
            # The reader writes only its small final summary. Start the deadline
            # before consuming stdout, so a stalled child cannot hold us at EOF.
            require(child.wait(timeout=90) == 0, "Reader rejected comparison")
            result = json.loads(child.stdout.read(4096))
            require(
                result["files"] == 4 * len(cases),
                "Incomplete reader stream",
            )
        except BaseException:
            child.kill()
            raise
    print(json.dumps(result, sort_keys=True))


def main():
    from scripts import evaluate_prism

    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--index", action="store_true")
    flags.add_argument("--verify", action="store_true")
    for key, default in dict(
        case="horizon_007", candidate="combined", pool="unchanged", budget="all", output="-"
    ).items():
        parser.add_argument("--" + key, default=os.environ.get(key.upper()) or default)
    args = parser.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        cases = evaluate_prism.load()["cases"]
        if args.index or args.verify:
            return stream(cases, args.index)
        require(args.case in cases and args.candidate in ARMS, "Unknown case or comparison")
        study = next(d for _, a, d in projections(cases, args.case) if a == args.candidate)
        require(
            json.loads(INDEX.read_bytes())[args.case][args.candidate] == atlas.checksum(study),
            "Invalid release",
        )
        raw = archive.encode(envelope(study, args.pool, args.budget))
        if args.output == "-":
            sys.stdout.buffer.write(raw)
        else:
            with Path(args.output).open("xb") as file:
                file.write(raw)


if __name__ == "__main__":
    main()

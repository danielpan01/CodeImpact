"""Read-only Horizon v1 projection. Only a sealed local replay creates browser pins."""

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
from scripts import atlas_inputs, review_atlas
from scripts import export_atlas_comparison as atlas
from scripts import export_semantic_comparison as archive
from scripts.horizon_package import probe
from scripts.scope_study import ROOT
from scripts.transfer_scores import LIMITS, POOLS

VERSION = "horizon-comparison-v1"
ARMS = ("source", "combined", "ranking")
PINS = ROOT / "web/src/horizon-index.json"
EXAMPLES = ("atlas_keys", "atlas_freezer", "atlas_inject", "atlas_preprocess")
SCENARIOS = {
    "driver": (["pytest-installed-v1"], ["pytest-nested-v1"]),
    "callable": ([], ["pydantic-v2-construction-v1"]),
    "lookup": ([],),
    "bypass": ([],),
    "veto": ([],),
}


def collision():
    """Bundled authored example, never an imported research measurement."""
    pair = review_atlas.example()
    return probe() | dict(files={s: getattr(pair, s).files for s in ("base", "head")})


def envelope(study, pool, budget):
    require(pool in POOLS and budget in LIMITS, "Invalid review pool or budget")
    value = dict(version=VERSION, study=study, pool=pool, budget=budget)
    return value | dict(checksum=atlas.checksum(value))


def transition(sites, sid, record, selected, inherited, capture):
    """Validate role and rank before attaching separately bounded operation sites."""
    kind = record["kind"]
    action = record["action"]
    settings = record["assumptions"]
    require(kind in SCENARIOS and settings in SCENARIOS[kind], "Invalid scenario or mechanism")
    if kind == "veto":
        require(action == "restore" and not selected and sid in inherited, "Invalid restored pick")
        return dict(kind=kind, action=action, reason=archive.text(record["reason"]), assumptions=[])
    adding = kind in {"driver", "callable", "lookup"}
    require(
        (adding and not selected and action == "add")
        or (
            not adding
            and selected
            and action == "remove"
            and inherited.get(sid, {}).get("kind") in {"conservative", "resolved"}
            and inherited[sid]["path_revision"] == "both"
        ),
        "Decision incompatible with reference",
    )
    # Reuse the Atlas two-sided graph/source joins. The driver vocabulary is
    # audited separately above and restored in the result without translation.
    shape = record | dict(action="add" if adding else "exclude", assumptions=[])
    proof = sites.proof(sid, shape)
    if kind in {"callable", "lookup"}:
        from scripts import horizon_callable, horizon_lookup

        checker = horizon_callable if kind == "callable" else horizon_lookup
        checker.verify(sites.source.pair, sid, record["before"]["target"], record)
    if kind == "driver":
        from scripts import horizon_driver

        require(capture, "Missing captured driver")
        horizon_driver.verify(
            sites.source.pair,
            sid,
            record["before"]["target"],
            record,
            extra=capture.get("review_data"),
            revisions=capture.get("revisions"),
        )
    if not adding:
        from scripts import horizon_annotations, horizon_cut

        checker = horizon_annotations if record["before"]["cut"] == "postponed" else horizon_cut
        checker.verify(sites.source.pair, sid, record["before"]["target"], record)
        proof["routes"] = bypass_sites(sites, record)
    return proof | dict(assumptions=settings)


def bypass_sites(sites, record):
    """A cut applies to all edited operations. Keep the non-terminal sites too."""
    result = {}
    for rev, field in (("base", "before"), ("head", "after")):
        side = record[field]
        require(
            side["cut"] in {"guard", "binding", "postponed"}
            and side["operations"].get(side["target"]) == side["expression"]
            and len(side["operations"]) <= 64,
            "Detached cut",
        )
        operations = []
        for sid, site in sorted(side["operations"].items()):
            step = dict(symbol=sid, phase="operation", site=site, detail="Bypassed change")
            operations.append(sites.step(rev, step, site, previous=False))
            bounds = sites.definitions[sid][rev]
            change = sites.source.changes[sid]
            require(
                change["status"] == "modified"
                and change[field] == dict(line=bounds[0], end_line=bounds[1]),
                "Detached secondary terminal",
            )
            sites.targets.setdefault(sid, {})[rev] = bounds
        result[rev] = dict(
            provider=archive.text(side["provider"]), cut=side["cut"], operations=operations
        )
    return result


def assistance(sites, case, arm):
    """Keep bounded head-only questions apart from any recommendations."""
    if arm == "source":
        return []
    direct = set(case["reference"]["direct"])
    rows = case.get("assistance", [])
    result = {}
    require(len(rows) <= 5, "Excessive assistance")
    require(
        not rows or isinstance(case.get("coverage"), str) and case["coverage"].strip(),
        "Missing coverage explanation",
    )
    for row in rows:
        sid = row["test"]
        require(
            set(row) == {"test", "symbol", "site", "reason"}
            and row["symbol"] == sid
            and sid in case["reference"]["labels"]
            and sid not in direct
            and sid not in result
            and set(case["orders"][arm]) <= direct
            and case["diagnostics"].get(sid) == row["reason"],
            "Unattached assistance",
        )
        step = dict(symbol=sid, site=row["site"], phase="prerequisite", detail=row["reason"])
        result[sid] = sites.step("head", step, None, previous=False)
    return list(result.values())


def project(cid, case, pair, arm, rationale, *, prepared=None, capture=None):
    require(arm in ARMS, "Unknown Horizon arm")
    former = case["reference"]
    prior = atlas_inputs.reference(cid, former)
    labels = former["labels"]
    decisions = case["decisions"]
    diagnostics = case["diagnostics"]
    require(
        case["orders"]["atlas"] == former["orders"]["combined"]
        and decisions.keys() <= labels.keys()
        and diagnostics.keys() <= labels.keys(),
        "Detached Atlas order or test",
    )
    source = prepared or atlas.Sites.prepare(prior, pair)
    # Preserve the Atlas choices exactly, including conditions and withdrawals.
    origin = atlas._project(cid, former, prior, source, "combined", rationale)
    inherited = arm != "source" and any(d.get("assumptions") for d in former["decisions"].values())
    scenario = (
        atlas._project(cid, former, prior, source, "conditional", rationale) if inherited else None
    )
    expected = set(former["orders"]["conditional" if inherited else "combined"])
    sites = atlas.Sites(source)
    notes = {sid: archive.text(message) for sid, message in diagnostics.items()}
    changes = {}
    direct = set(former["direct"])
    for sid, record in sorted(decisions.items()):
        require(sid not in direct, "Cannot change direct edits")
        require(
            record["kind"] in SCENARIOS and record["assumptions"] in SCENARIOS[record["kind"]],
            "Unexpected condition",
        )
        if arm == "source" and record["assumptions"]:
            notes[sid] = (
                "This arm omits " + record["assumptions"][0] + ". Inspect the combined arm."
            )
            continue
        proof = transition(sites, sid, record, sid in expected, prior["witnesses"], capture)
        if proof["action"] == "exclude":
            expected.remove(sid)
        else:
            expected.add(sid)
        changes[sid] = proof
    order = case["orders"][arm]
    require(
        isinstance(order, list) and len(order) == len(expected) and set(order) == expected,
        "Order contradicts Horizon decisions",
    )
    questions = assistance(sites, case, arm)
    status = case.get("coverage") if arm != "source" else None
    require(len(sites.definitions) <= 2 * archive.MAX_ROWS, "Excessive Horizon definitions")
    return dict(
        candidate=arm,
        atlas=origin,
        scenario=scenario,
        order=order,
        proofs=changes,
        diagnostics=notes,
        questions=questions,
        coverage=archive.text(status) if status is not None else None,
        definitions=sites.definitions,
        targets=sites.targets,
    )


def projections(cases, arms, one=None):
    from scripts import horizon_inputs

    seen = set()
    # A single investigation needn't re-measure other projects. Resolve the
    # capture in its own stratum. A release stream reads the full inventory once.
    sources = chain(horizon_inputs.history(), horizon_inputs.prospective())
    if one and one.startswith("atlas_"):
        sources = atlas_inputs.prospective()
    if one and one.startswith("horizon_"):
        sources = horizon_inputs.prospective()
    for item, note, kwargs in sources:
        cid, pair = item[0], item[2]
        if one is not None and one != cid:
            continue
        require(cid in cases and cid not in seen, "Invalid case inventory")
        seen.add(cid)
        case = cases[cid]
        source = atlas.Sites.prepare(case["reference"]["reference"], pair)
        rationale = partial(atlas_inputs.rationale, cid)
        if cid.startswith("horizon_"):
            rationales = {sid: r.get("rationale") for sid, r in note["labels"].items()}
            rationale = rationales.get
        for arm in arms:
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
                        prepared=source,
                        capture=kwargs.get("capture"),
                    ),
                )
            except (ValueError, KeyError, TypeError) as exc:
                raise ValueError(f"{cid} {arm} comparison — {exc}") from exc
        if one is not None:
            return
    require(one is None and seen == cases.keys(), "Incomplete case inventory")


def stream(cases, *, index=False):
    iterator = projections(cases, ARMS)
    if index:
        pins = {}
        for cid, arm, study in iterator:
            pins.setdefault(cid, {})[arm] = atlas.checksum(study)
        existing = json.loads(PINS.read_bytes()) if PINS.exists() else {}
        require(
            all(
                cid in pins and set(row.items()) <= set(pins[cid].items())
                for cid, row in existing.items()
            ),
            "Conflicting release pins",
        )
        with PINS.open("w") as out:
            json.dump(pins, out, sort_keys=True, indent=2)
            out.write("\n")
        return
    pins = json.loads(PINS.read_bytes())
    require(
        pins.keys() == cases.keys() and all(set(a) == set(ARMS) for a in pins.values()),
        "Detached browser inventory",
    )
    with subprocess.Popen(
        ["node", str(atlas.READER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as child:
        try:
            for cid, arm, study in iterator:
                require(pins[cid][arm] == atlas.checksum(study), "Browser release differs")
                if arm == "combined" and cid in EXAMPLES:
                    example = PINS.with_name("horizon-" + cid.split("_")[1] + ".json")
                    require(
                        json.loads(example.read_bytes()) == envelope(study, "unchanged", "all"),
                        "Stale example",
                    )
                for pool, budget in (("whole_head", "all"), ("unchanged", "5")):
                    child.stdin.write(archive.encode(envelope(study, pool, budget)))
            child.stdin.close()
            reply = child.stdout.read(4096)
            require(child.wait(timeout=90) == 0, "TypeScript validation failed")
        except BaseException:
            child.kill()
            raise
    stats = json.loads(reply)
    require(stats["files"] == len(cases) * len(ARMS) * 2, "Incomplete Horizon comparison stream")
    print(json.dumps(stats, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--index", action="store_true", help="Generate release pins once")
    group.add_argument(
        "--verify", "--check", action="store_true", help="Stream all arms to TypeScript"
    )
    for key, fallback in dict(
        case="life_hashing", candidate="combined", budget="all", pool="unchanged", output="-"
    ).items():
        parser.add_argument("--" + key, default=os.environ.get(key.upper()) or fallback)
    args = parser.parse_args()
    try:
        from scripts import evaluate_horizon

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            cases = evaluate_horizon.load()["cases"]
            if args.index or args.verify:
                return stream(cases, index=args.index)
            require(args.case in cases, "Unknown case")
            _, _, study = next(projections(cases, [args.candidate], args.case))
            pins = json.loads(PINS.read_bytes())
            require(
                pins[args.case][args.candidate] == atlas.checksum(study), "Browser release differs"
            )
            raw = archive.encode(envelope(study, args.pool, args.budget))
            if args.output == "-":
                sys.stdout.buffer.write(raw)
            else:
                with Path(args.output).open("xb") as output:
                    output.write(raw)
    except (
        ValueError,
        TypeError,
        OSError,
        KeyError,
        AttributeError,
        IndexError,
        ImportError,
    ) as exc:
        parser.error(f"Cannot export Horizon comparison — {exc}")


if __name__ == "__main__":
    main()

"""Offline verification of runner inputs for surviving Atlas through Meridian changes."""

import argparse
import base64
import json
import sys
import warnings
from copy import deepcopy

from codeimpact.real_evaluate import blob_hash, canonical_hash, require
from scripts import (
    atlas_engine,
    atlas_inputs,
    check_prism,
    evaluate_meridian,
    export_meridian_comparison,
    horizon_engine,
    meridian_engine,
    meridian_inputs,
    runner_evidence,
    runner_evidence_check,
    verify_meridian,
)
from scripts import evaluate_call_binding as calls
from scripts import evaluate_package_safety as packages
from scripts import evaluate_source_observation as observations


def compare(pair, old, prior, claims, pins, **runner):
    evidence = runner_evidence.propose(pair, claims, **runner)
    result = runner_evidence_check.project(pair, old, prior, claims, pins, evidence, **runner)
    return dict(**result, evidence=evidence)


def control(sid, pair, runner, *, horizon_only=False):
    """Reconstruct the old decision and retain its original seals outside the proposal."""
    old, atlas = check_prism.control(pair, sid)
    h = horizon_engine.infer(pair, old, (sid,), atlas, **runner, cold=True)
    horizon_engine.verify(pair, old, (sid,), atlas, h, **runner, cold=True)
    result = h
    if not horizon_only:
        _, p = meridian_engine.ancestors(pair, old, (sid,), atlas, h, None, **runner, cold=True)
        args = dict(**runner, previous=h, prism=p, cold=True)
        result = meridian_engine.infer(pair, old, (sid,), atlas, **args)
        meridian_engine.verify(pair, old, (sid,), atlas, result, **args)
    prior = dict(order=result["orders"]["combined"], categories=result["categories"]["combined"])
    require(set(old.order) ^ set(prior["order"]) == {sid}, "Expected a membership change")
    return pair, old, prior, {sid: h["decisions"][sid]}, h["identities"]


def amend(runner, *, late=False):
    """Authored controls only. Preserve every file and update the synthetic object id."""
    other = deepcopy(runner)
    head = other["revisions"]["head"]
    commit = head["receipt"]["commit"]
    raw = base64.b64decode(head["raw_commit_base64"])
    if late:
        header, message = raw.split(b"\n\n", 1)
        tree, parent, author, committer = header.split(b"\n")
        raw = b"\n".join([tree, author, committer, parent, b"", message])
    else:
        raw += b" amended"
        commit["message"] += " amended"
    head["raw_commit_base64"] = base64.b64encode(raw).decode()
    commit["sha"] = blob_hash(raw, "commit")
    return other


def examples(reverse, metrics):
    results = {}
    for name, (sid, pair), expected in (
        ("original-null", check_prism.original("observer"), "restore"),
        ("cut", observations.example(0), "keep"),
        ("changed-head", observations.example(0), "restore"),
        ("late-parent", observations.example(0), "restore"),
        ("fixture", calls.registration(), "keep"),
        ("null-fixture", calls.registration(), "withhold"),
    ):
        if reverse:
            for rev in (pair.base, pair.head):
                rev.files = dict(reversed(rev.files.items()))
        runner = check_prism.authored_runner(pair)
        if name in {"original-null", "null-fixture"}:
            runner["revisions"] = dict(base=None, head=None)
        if name == "late-parent":
            runner = amend(runner, late=True)
        args = control(sid, pair, runner, horizon_only=name == "original-null")
        if name == "changed-head":
            runner = amend(runner)
        with packages.measure(metrics):
            result = compare(*args, **runner)
        decision = result["checks"][sid]
        require(decision["action"] == expected, "Control drift " + name)
        results[name] = dict(
            test=sid,
            prior=args[2]["order"],
            candidate=result["order"],
            **decision,
        )
    return results


def boundary(case):
    """Use only the layer that made the decision for each outstanding membership change."""
    old, _, atlas, args = meridian_inputs.inputs(case["reference"], {})
    prior = dict(order=case["orders"]["combined"], categories=case["categories"]["combined"])
    changed = set(old.order) ^ set(prior["order"])
    claims = {}
    pins = None
    for layer in (atlas, args["previous"], args["prism"], case):
        for sid in sorted(changed & layer["decisions"].keys()):
            row = layer["decisions"][sid]
            if row["action"] == "retain":
                continue
            require(sid not in claims, "Competing membership claims")
            claims[sid] = row
            if pins is None:
                pins = layer["identities"]
            require(pins == layer["identities"], "Conflicting decision identities")
    require(changed == claims.keys(), "Missing parent decision")
    return old, prior, claims, pins


def historical(parent, reverse):
    selected = {}
    for cid, case in parent["cases"].items():
        inputs = boundary(case)
        if inputs[2]:
            selected[cid] = inputs
    seen = set()
    for item, _, kwargs in export_meridian_comparison.sources():
        cid = item[0]
        if cid not in selected:
            continue
        require(cid not in seen, "Repeated pair")
        seen.add(cid)
        case = parent["cases"][cid]
        pair = atlas_inputs.source_identity(item, case, reverse)
        verify_meridian.validate(pair, case, kwargs)
        old, tests, atlas, args = meridian_inputs.inputs(case["reference"], kwargs)
        runner = dict(extra=args["extra"], revisions=args["revisions"])
        if selected[cid][2].keys() & atlas["decisions"].keys():
            # atlas_study adds comparator orders only after the original engine check.
            for key in ("orders", "categories"):
                atlas[key] = {arm: atlas[key][arm] for arm in atlas_engine.ARMS}
            atlas_engine.verify(pair, old, tests, atlas, **runner)
        yield cid, (pair, *selected[cid]), runner
    require(seen == selected.keys(), "Missing pair")


def replay(reverse, metrics):
    parent = evaluate_meridian.load()
    orders = {cid: case["orders"]["combined"] for cid, case in parent["cases"].items()}
    results = {}
    for cid, inputs, runner in historical(parent, reverse):
        with packages.measure(metrics):
            row = compare(*inputs, **runner)
        prior = inputs[2]
        require(
            row["order"] == prior["order"] and row["categories"] == prior["categories"],
            "Historical decision changed in " + cid + ": " + str(row["checks"]),
        )
        results[cid] = row
    return dict(
        meridian=evaluate_meridian.pins()["report"],
        cases=len(orders),
        entries=sum(map(len, orders.values())),
        orders_sha256=canonical_hash(orders),
        unavailable=sorted(parent["unavailable"]),
        results=results,
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--examples", action="store_true", help="Run six inert authored controls")
    cli.add_argument("--reverse", action="store_true")
    cli.add_argument("--measure", action="store_true")
    args = cli.parse_args()
    metrics = dict(cpu_ns=0, peak_bytes=0) if args.measure else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        result = (examples if args.examples else replay)(args.reverse, metrics)
    print(json.dumps(result, indent=2, sort_keys=True))
    if metrics is not None:
        print(json.dumps(metrics), file=sys.stderr)


if __name__ == "__main__":
    main()

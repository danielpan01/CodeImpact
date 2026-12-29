"""Compare private name checks on authenticated decisions, independent of labels."""

import argparse
import json
import sys
import warnings

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    atlas_inputs,
    check_prism,
    evaluate_meridian,
    export_meridian_comparison,
    horizon_engine,
    meridian_inputs,
    private_names,
    private_names_check,
    verify_meridian,
)
from scripts import evaluate_package_safety as packages


def compare(pair, old, prior, additions, cuts, **runner):
    rows = additions | cuts
    receipts = {s: private_names.propose(pair, s, row, **runner) for s, row in rows.items()}
    result = private_names_check.project(pair, old, prior, additions, cuts, receipts, **runner)
    return dict(**result, receipts=receipts)


def example(argument, *, parameter="__role", owner="Shelf"):
    sid, pair = check_prism.original("child")
    for rev in (pair.base, pair.head):
        files = rev.files
        files["shop/aux.py"] = "class Adapter:\n def __init__(self): pass\n"
        files.pop("shop/Shelf.py")
        files["shop/store.py"] = files["shop/store.py"].replace(
            "connect(self)", "connect(self, " + parameter + ")"
        )
        files["test_storage.py"] = files["test_storage.py"].replace(
            "connect()", "connect(" + argument + ")"
        )
        rev.files = {path: source.replace("Shelf", owner) for path, source in files.items()}
    return sid, pair


def positive(sid, pair):
    inputs, runner = packages.parent(sid, pair)
    prior = packages.compare(*inputs, **runner)
    require(prior["order"] == [sid], "Existing package veto")
    return (pair, inputs[1], prior, inputs[4], {}), runner


def guard(sid, pair):
    """Exercise the original withdrawal directly, before Prism's existing veto."""
    old, atlas = check_prism.control(pair, sid)
    runner = check_prism.authored_runner(pair)
    h = horizon_engine.infer(pair, old, (sid,), atlas, **runner)
    horizon_engine.verify(pair, old, (sid,), atlas, h, **runner)
    prior = dict(order=h["orders"]["combined"], categories=h["categories"]["combined"])
    require(sid in old.order and sid not in prior["order"], "Changed Horizon withdrawal")
    return (pair, old, prior, {}, {sid: h["decisions"][sid]}), runner


def examples(reverse, metrics):
    result = {}
    for key, (sid, pair), prepare, action in (
        ("keyword", example("__role='ok'"), positive, "withhold"),
        ("positional", example("'ok'"), positive, "keep"),
        ("local", check_prism.original("reproduce"), guard, "restore"),
    ):
        if reverse:
            for snap in (pair.base, pair.head):
                snap.files = dict(reversed(snap.files.items()))
        inputs, runner = prepare(sid, pair)
        with packages.measure(metrics):
            row = compare(*inputs, **runner)
        check = row["checks"][sid]
        require(
            check["action"] == action and not check["reason"].startswith("unsupported"),
            "Unexpected control",
        )
        result[key] = dict(
            prior=inputs[2]["order"],
            candidate=row["order"],
            **check,
            head=row["receipts"][sid]["head"]["facts"],
        )
    return result


def replay(reverse, metrics):
    parent = evaluate_meridian.load()
    orders = {}
    selected = {}
    for cid, case in parent["cases"].items():
        orders[cid] = case["orders"]["combined"]
        h = case["reference"]["reference"]
        cuts = {
            sid: row
            for sid, row in h["decisions"].items()
            if row["action"] == "remove"
            and row["before"]["cut"] in {"binding", "guard"}
            and sid not in orders[cid]
        }
        if cuts or "callable" in case["categories"]["combined"].values():
            selected[cid] = cuts

    results = {}
    for item, _, kwargs in export_meridian_comparison.sources():
        cid = item[0]
        if cid not in selected:
            continue
        require(cid not in results, "Duplicate source")
        case = parent["cases"][cid]
        pair = atlas_inputs.source_identity(item, case, reverse)
        verify_meridian.validate(pair, case, kwargs)
        old, _, atlas, args = meridian_inputs.inputs(case["reference"], kwargs)
        runner = dict(revisions=args["revisions"], extra=args["extra"])
        kinds = case["categories"]["combined"]
        claims, flat = packages.claims(orders[cid], kinds, args["previous"], atlas)
        prior = packages.compare(pair, old, orders[cid], kinds, claims, flat, **runner)
        adds = {s: r for s, r in claims.items() if s in prior["order"]}
        with packages.measure(metrics):
            row = compare(pair, old, prior, adds, selected[cid], **runner)
        require(
            row["order"] == orders[cid] and row["categories"] == kinds,
            "Historical decision changed in " + cid + ": " + str(row["checks"]),
        )
        results[cid] = row
        if results.keys() == selected.keys():
            break
    require(results.keys() == selected.keys(), "Missing source")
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
    cli.add_argument("--examples", action="store_true", help="Use only the three authored controls")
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

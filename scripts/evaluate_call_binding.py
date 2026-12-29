"""Offline verification of dispatch rejections and registration arguments."""

import argparse
import json
import sys
import warnings

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    atlas_inputs,
    call_binding,
    call_binding_check,
    check_prism,
    evaluate_meridian,
    export_meridian_comparison,
    meridian_engine,
    meridian_inputs,
    verify_meridian,
)
from scripts import evaluate_field_ownership as fields
from scripts import evaluate_package_safety as packages
from scripts import evaluate_private_names as names


def compare(pair, old, prior, additions, cuts, **runner):
    receipts = {
        sid: call_binding.propose(pair, sid, row, **runner)
        for sid, row in (additions | cuts).items()
    }
    result = call_binding_check.project(pair, old, prior, additions, cuts, receipts, **runner)
    return dict(**result, receipts=receipts)


def registration(suffix="", setup=""):
    sid, pair = fields.example()
    for rev in (pair.base, pair.head):
        f = rev.files
        f["test_storage.py"] = "from unittest.mock import Mock\n" + f["test_storage.py"].replace(
            " s.provide(feature)",
            " factory = Mock()\n" + setup + " s.provide(feature, factory=factory" + suffix + ")",
        )
    return sid, pair


def positive(sid, pair):
    inputs, runner = fields.prepare(sid, pair)
    prior = fields.compare(*inputs, **runner)
    require(prior["order"] == [sid], "Existing field veto")
    return (pair, inputs[1], prior, inputs[3], {}), runner


def dispatch(arguments, setup=""):
    sid, pair = check_prism.original("reproduce")
    for rev in (pair.base, pair.head):
        f = rev.files
        f["test_book.py"] = (
            f["test_book.py"].split("  __role")[0] + setup + "  dispatch(" + arguments + ")\n"
        )
    return sid, pair


def withdrawal(sid, pair):
    old, atlas = check_prism.control(pair, sid)
    runner = check_prism.authored_runner(pair)
    h, p = meridian_engine.ancestors(pair, old, (sid,), atlas, None, None, **runner, cold=True)
    opts = dict(previous=h, prism=p, **runner)
    m = meridian_engine.infer(pair, old, (sid,), atlas, **opts)
    meridian_engine.verify(pair, old, (sid,), atlas, m, **opts)
    prior = dict(order=m["orders"]["combined"], categories=m["categories"]["combined"])
    require(sid in old.order, "Missing original dispatch")
    cuts = {} if sid in prior["order"] else {sid: h["decisions"][sid]}
    checked = names.compare(pair, old, prior, {}, cuts, **runner)
    require(checked["order"] == prior["order"], "Existing private-name veto")
    return (pair, old, checked, {}, cuts), runner


def examples(reverse, metrics):
    results = {}
    for name, (sid, pair), prepare, action in (
        ("omitted", registration(), positive, "keep"),
        (
            "expanded",
            registration(", **options", " options = {'scope':'default'}\n"),
            positive,
            "withhold",
        ),
        ("mixed", dispatch("'bad', 'extra', wrong=1"), withdrawal, "keep"),
        ("guard", dispatch("role", "  role = 'bad'\n"), withdrawal, "keep"),
        ("valid", dispatch("role", "  role = 'ok'\n"), withdrawal, None),
    ):
        if reverse:
            for rev in (pair.base, pair.head):
                rev.files = dict(reversed(rev.files.items()))
        inputs, runner = prepare(sid, pair)
        with packages.measure(metrics):
            row = compare(*inputs, **runner)
        if action is None:
            require(row["order"] == [sid] and not row["checks"], "Unexpected exclusion")
            detail = dict(action="retain", reason="no withdrawal to verify")
        else:
            detail = row["checks"][sid]
            require(
                detail["action"] == action and not detail["reason"].startswith("unsupported"),
                "Unexpected result " + name + ": " + str(detail),
            )
            [call] = row["receipts"][sid]["head"]["calls"].values()
            if name == "mixed":
                require(call["rejection"]["name"] == "wrong", "Wrong first rejection")
                detail = dict(**detail, first_rejection=call["rejection"])
            elif name == "guard":
                require(call["rejection"] is None, "Dispatch did not bind")
                detail = dict(**detail, guard=call["guard"], bindings=call["bindings"])
            else:
                detail = dict(**detail, scope=call["inputs"][call["bindings"]["scope"]])
        results[name] = dict(test=sid, prior=inputs[2]["order"], candidate=row["order"], **detail)
    return results


def affected(case):
    registered = set()
    cuts = set()
    for sid, row in case["reference"]["reference"]["decisions"].items():
        if case["categories"]["combined"].get(sid) == "callable" and any(
            step["phase"] == "registration"
            for phase in ("before", "after")
            for step in row[phase]["steps"]
        ):
            registered.add(sid)
        if (
            row["action"] == "remove"
            and row["before"]["cut"] in {"binding", "guard"}
            and sid not in case["orders"]["combined"]
        ):
            cuts.add(sid)
    return registered, cuts


def replay(reverse, metrics):
    parent = evaluate_meridian.load()
    orders = {k: c["orders"]["combined"] for k, c in parent["cases"].items()}
    selected = {k: ids for k, c in parent["cases"].items() if any(ids := affected(c))}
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
        h = args["previous"]
        runner = dict(extra=args["extra"], revisions=args["revisions"])
        kinds = case["categories"]["combined"]
        claims, flat = packages.claims(orders[cid], kinds, h, atlas)
        checked = packages.compare(pair, old, orders[cid], kinds, claims, flat, **runner)
        active = {s: r for s, r in claims.items() if s in checked["order"]}
        registered, removed = selected[cid]
        cuts = {s: h["decisions"][s] for s in sorted(removed)}
        named = names.compare(pair, old, checked, active, cuts, **runner)
        adds = {s: active[s] for s in sorted(registered)}
        prior = fields.compare(pair, old, named, adds, {}, **runner)
        require(prior["order"] == orders[cid] and prior["categories"] == kinds, "Earlier veto")
        with packages.measure(metrics):
            row = compare(pair, old, prior, adds, cuts, **runner)
        require(
            row["order"] == orders[cid] and row["categories"] == kinds,
            "Historical decision changed in " + cid + ": " + str(row["checks"]),
        )
        results[cid] = row
        if results.keys() == selected.keys():
            break
    require(results.keys() == selected.keys(), "Missing replay input")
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
    cli.add_argument("--examples", action="store_true", help="Use only inert authored controls")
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

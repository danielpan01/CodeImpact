"""Compare only the affected package decisions against the sealed Meridian report."""

import argparse
import json
import time
import tracemalloc
import warnings
from contextlib import contextmanager

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    atlas_inputs,
    evaluate_meridian,
    export_meridian_comparison,
    meridian_inputs,
    package_safety,
    package_safety_check,
    verify_meridian,
)


def claims(order, categories, horizon, atlas):
    additions = {s: horizon["decisions"][s] for s in order if categories[s] == "callable"}
    cuts = {
        sid: (row, horizon["audits"].get(sid, {}).get("bindings"))
        for sid, row in atlas["decisions"].items()
        if row["kind"] == "isolation" and row["action"] == "exclude" and sid not in categories
    }
    return additions, cuts


def compare(pair, old, order, kinds, additions, cuts, **runner):
    rows = additions | {sid: row for sid, (row, _) in cuts.items()}
    receipts = {s: package_safety.propose(pair, s, row, **runner) for s, row in rows.items()}
    result = package_safety_check.project(
        pair, old, order, kinds, additions, cuts, receipts, **runner
    )
    return dict(**result, receipts=receipts)


@contextmanager
def measure(metrics):
    if metrics is None:
        yield
        return
    tracemalloc.start()
    start = time.process_time_ns()
    try:
        yield
    finally:
        metrics["cpu_ns"] += time.process_time_ns() - start
        metrics["peak_bytes"] = max(metrics["peak_bytes"], tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()


def example(body, *, rename=False):
    from scripts.check_prism import original

    sid, pair = original("child")
    for snap in (pair.base, pair.head):
        files = snap.files
        files["shop/aux.py"] = (
            "from .hooks.leaf import Boot\nclass Adapter:\n def __init__(self): pass\n"
        )
        files["shop/hooks/leaf.py"] = "class Boot:\n def ready(self): pass\n"
        files["shop/hooks/__init__.py"] = "class Loader:\n " + body + "\n"
        if rename:

            def change(text):
                return (
                    text.replace("shop", "depot").replace("Shelf", "Rack").replace("Loader", "Gate")
                )

            snap.files = {change(p): change(text) for p, text in files.items()}
    return sid, pair


def parent(sid, pair):
    from scripts import check_prism, meridian_engine

    old, atlas = check_prism.control(pair, sid)
    args = check_prism.authored_runner(pair)
    horizon, prism = meridian_engine.ancestors(
        pair, old, (sid,), atlas, None, None, **args, cold=True
    )
    options = dict(**args, previous=horizon, prism=prism)
    prior = meridian_engine.infer(pair, old, (sid,), atlas, **options)
    meridian_engine.verify(pair, old, (sid,), atlas, prior, **options)
    order = prior["orders"]["combined"]
    kinds = prior["categories"]["combined"]
    require(order == [sid] and kinds[sid] == "callable" and sid not in old.order, "Changed parent")
    return (pair, old, order, kinds, *claims(order, kinds, horizon, atlas)), args


def examples(reverse, metrics):
    out = {}
    for case, body in (
        ("eager", "import shop.Shelf"),
        ("deferred", "def later(self): import shop.Shelf"),
    ):
        sid, pair = example(body)
        if reverse:
            for snap in (pair.base, pair.head):
                snap.files = dict(reversed(snap.files.items()))
        inputs, args = parent(sid, pair)
        with measure(metrics):
            result = compare(*inputs, **args)
        check = result["checks"][sid]
        require(
            check["reason"] == ("replaced export" if case == "eager" else "verified"),
            "Unexpected control",
        )
        steps = result["receipts"][sid]["events"]["head"]
        out[case] = dict(
            source=pair.head.files["shop/hooks/__init__.py"],
            meridian=inputs[2],
            candidate=result["order"],
            action=check["action"],
            binding=check["bindings"]["head"],
            writes=[e for e in steps if e.get("key") == "Shelf"],
        )
    return out


def replay(reverse=False, metrics=None):
    parent = evaluate_meridian.load()
    orders = {}
    affected = {}
    for cid, case in parent["cases"].items():
        orders[cid] = case["orders"]["combined"]
        horizon = case["reference"]["reference"]
        additions, cuts = claims(
            orders[cid], case["categories"]["combined"], horizon, horizon["reference"]
        )
        if additions or cuts:
            affected[cid] = additions, cuts

    results = {}
    for item, _, kwargs in export_meridian_comparison.sources():
        cid = item[0]
        if cid not in affected:
            continue
        require(cid not in results, "Duplicate replay source")
        case = parent["cases"][cid]
        pair = atlas_inputs.source_identity(item, case, reverse)
        verify_meridian.validate(pair, case, kwargs)
        old, _, _, args = meridian_inputs.inputs(case["reference"], kwargs)
        kinds = case["categories"]["combined"]
        with measure(metrics):
            result = compare(
                pair,
                old,
                orders[cid],
                kinds,
                *affected[cid],
                revisions=args["revisions"],
                extra=args["extra"],
            )
        results[cid] = result
        require(
            result["order"] == orders[cid] and result["categories"] == kinds,
            "Changed historical decision in " + cid + ": " + str(result["checks"]),
        )
        if results.keys() == affected.keys():
            break
    require(results.keys() == affected.keys(), "Missing replay source")
    return dict(
        meridian=evaluate_meridian.pins()["report"],
        cases=len(orders),
        entries=sum(map(len, orders.values())),
        orders_sha256=canonical_hash(orders),
        unavailable=sorted(parent["unavailable"]),
        results=results,
    )


def main():
    import sys

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument(
        "--examples", action="store_true", help="Only compare two authored controls"
    )
    parser.add_argument(
        "--measure", action="store_true", help="Report candidate-only costs on stderr"
    )
    args = parser.parse_args()
    metrics = dict(cpu_ns=0, peak_bytes=0) if args.measure else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        report = (examples if args.examples else replay)(args.reverse, metrics)
    print(json.dumps(report, sort_keys=True, indent=2))
    if metrics is not None:
        print(json.dumps(metrics), file=sys.stderr)


if __name__ == "__main__":
    main()

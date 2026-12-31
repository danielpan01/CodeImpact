"""Offline check of indirect readers behind postponed-annotation withdrawals."""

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
    meridian_engine,
    meridian_inputs,
    source_observation,
    source_observation_check,
    verify_meridian,
)
from scripts import evaluate_field_ownership as fields
from scripts import evaluate_package_safety as packages


def compare(pair, old, prior, cuts, **runner):
    receipts = source_observation.propose(pair, cuts, **runner)
    result = source_observation_check.project(pair, old, prior, cuts, receipts, **runner)
    return dict(**result, receipts=receipts)


def example(index=-1):
    sid, pair = check_prism.original("observer")
    for rev in (pair.base, pair.head):
        files = rev.files
        files["src/books/io.py"] = files["src/books/io.py"].replace(
            "return open(__file__).read()", "raise ValueError('marker')"
        )
        reader = (
            "    assert 'marker' in str(caught.value)\n"
            if index is None
            else f"""    trace = caught.traceback
    entry = trace[{index}]
    code = entry.frame.code
    text = str(code.fullsource)
    assert 'BinaryIO' in text
"""
        )
        files["tests/test_work.py"] = (
            """import books as inventory
import pytest
def test_case():
    with pytest.raises(ValueError) as caught:
        inventory.snapshot()
"""
            + reader
        )
    return sid, pair


def prepare(sid, pair):
    old, atlas = check_prism.control(pair, sid)
    runner = check_prism.authored_runner(pair)
    h, p = meridian_engine.ancestors(pair, old, (sid,), atlas, None, None, **runner, cold=True)
    options = dict(previous=h, prism=p, **runner, cold=True)
    m = meridian_engine.infer(pair, old, (sid,), atlas, **options)
    meridian_engine.verify(pair, old, (sid,), atlas, m, **options)
    prior = dict(order=m["orders"]["combined"], categories=m["categories"]["combined"])
    require(sid in old.order and sid not in prior["order"], "Missing ancestor withdrawal")
    cuts = {sid: h["decisions"][sid]}
    checked = fields.compare(pair, old, prior, {}, cuts, **runner)
    require(checked["order"] == prior["order"], "Existing field veto")
    return (pair, old, checked, cuts), runner


def examples(reverse, metrics):
    out = {}
    for label, index in (("provider", -1), ("caller", 0), ("message", None)):
        sid, pair = example(index)
        if reverse:
            for rev in (pair.base, pair.head):
                rev.files = dict(reversed(rev.files.items()))
        inputs, runner = prepare(sid, pair)
        with packages.measure(metrics):
            result = compare(*inputs, **runner)
        decision = result["checks"][sid]
        require(
            decision["reason"] == ("edited source observed" if index == -1 else "verified"),
            "Unexpected observation: " + str(decision),
        )
        trace = result["receipts"][sid]["head"]["trace"]
        path = trace["source"]
        # An illustrative literal comparison only. The observer verdict ignores the text.
        marker = (
            None
            if not path
            else {s: "BinaryIO" in getattr(pair, s).files[path] for s in ("base", "head")}
        )
        out[label] = dict(
            test=sid,
            prior=inputs[2]["order"],
            candidate=result["order"],
            **decision,
            frame=index,
            observed_file=path,
            contains_BinaryIO=marker,
            steps=[s["op"] for s in trace["steps"]],
        )
    return out


def affected(case):
    return {
        sid
        for sid, row in case["reference"]["reference"]["decisions"].items()
        if row["action"] == "remove"
        and row["before"]["cut"] == "postponed"
        and sid not in case["orders"]["combined"]
    }


def replay(reverse, metrics):
    parent = evaluate_meridian.load()
    orders = {k: c["orders"]["combined"] for k, c in parent["cases"].items()}
    selected = {k: ids for k, c in parent["cases"].items() if (ids := affected(c))}
    results = {}
    for item, _, kwargs in export_meridian_comparison.sources():
        cid = item[0]
        if cid not in selected:
            continue
        require(cid not in results, "Duplicate source")
        case = parent["cases"][cid]
        pair = atlas_inputs.source_identity(item, case, reverse)
        verify_meridian.validate(pair, case, kwargs)
        old, _, _, args = meridian_inputs.inputs(case["reference"], kwargs)
        runner = dict(extra=args["extra"], revisions=args["revisions"])
        cuts = {s: args["previous"]["decisions"][s] for s in sorted(selected[cid])}
        prior = dict(order=orders[cid], categories=case["categories"]["combined"])
        # Only exclusions survive this boundary. No call or package claim can be introduced.
        field_cuts = {s: cuts[s] for s in fields.affected(case) if s in cuts}
        checked = fields.compare(pair, old, prior, {}, field_cuts, **runner)
        require(checked["order"] == prior["order"], "Earlier field veto")
        with packages.measure(metrics):
            row = compare(pair, old, checked, cuts, **runner)
        require(
            row["order"] == prior["order"] and row["categories"] == prior["categories"],
            "Historical decision changed in " + cid + ": " + str(row["checks"]),
        )
        results[cid] = row
        if results.keys() == selected.keys():
            break
    require(results.keys() == selected.keys(), "Missing input")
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
    cli.add_argument("--examples", action="store_true", help="Use three inert authored controls")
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

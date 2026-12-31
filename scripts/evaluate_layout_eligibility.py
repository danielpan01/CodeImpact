"""Offline layout preflight with a separate comparison against the sealed Meridian orders."""

import argparse
import json
import sys
import warnings
from collections import Counter
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import layout_eligibility as layout
from scripts import layout_eligibility_check as check
from scripts.evaluate_package_safety import measure


def example(parent, child, *, head=None):
    def files(path, value):
        return {
            **dict.fromkeys(parent, ""),
            path: f"def sale(): return {value}\n",
            "test_app.py": "from shop.cart import sale\ndef test_x(): sale()\n",
        }

    return AnalysisRequest(
        base=dict(files=files(child, 1)), head=dict(files=files(head or child, 2))
    )


def examples(reverse=False, metrics=None):
    results = {}
    for label, pair in (
        ("package", example(["shop/__init__.py"], "shop/cart.py")),
        ("module-parent", example(["shop.py"], "shop/cart.py")),
        ("split-package", example(["shop/__init__.py"], "src/shop/cart.py")),
        ("dotted-file", example([], "shop.cart.py")),
        ("duplicate", example(["shop.py", "shop/__init__.py"], "shop/cart.py")),
        ("moved", example([], "shop/cart.py", head="src/shop/cart.py")),
        ("empty", AnalysisRequest(base=dict(files={}), head=dict(files={}))),
    ):
        if reverse:
            for snap in (pair.base, pair.head):
                snap.files = dict(reversed(snap.files.items()))
        with measure(metrics):
            proof = layout.propose(pair)
            verdict = check.verify(pair, proof)
        verified, report = check.review(pair, proof)
        require(verified == verdict and verdict["status"] != "unverified", "Unverified example")
        if report is not None:
            verdict["order"] = [r.symbol for r in report.recommendations]
            verdict["evidence"] = [
                dict(revision=r.path_revision, path=r.evidence_path) for r in report.recommendations
            ]
        results[label] = verdict
    return results


def _prior(pair, case, kwargs):
    """Only eligible snapshots may reach the runner check or reuse an earlier order."""
    from scripts import evaluate_runner_evidence as runner

    old, prior, claims, pins = runner.boundary(case)
    if not claims:
        return prior["order"], 0
    capture = kwargs.get("capture", {})
    row = runner.compare(
        pair,
        old,
        prior,
        claims,
        pins,
        extra=capture.get("review_data"),
        revisions=capture.get("revisions"),
    )
    require(
        row["order"] == prior["order"] and row["categories"] == prior["categories"],
        "Runner evidence drift",
    )
    return row["order"], len(claims)


def compare(parent, sources, reverse=False, metrics=None):
    from scripts import atlas_inputs

    rows = {}
    orders = {}
    counts = Counter()
    checked = 0
    cases = parent["cases"]
    unavailable = parent["unavailable"]
    require(cases.keys().isdisjoint(unavailable), "Overlapping populations")
    for item, note, kwargs in sources:
        cid, _, pair, *_ = item
        require(cid not in rows and (cid in cases or cid in unavailable), "Unexpected input")
        if reverse:
            for snap in (pair.base, pair.head):
                snap.files = dict(reversed(snap.files.items()))
        with measure(metrics):
            proof = layout.propose(pair)
            verdict = check.verify(pair, proof)
        require(verdict["status"] != "unverified", "Unverified input " + cid)
        rows[cid] = dict(**verdict, inventory_sha256=canonical_hash(proof))
        for side in proof.values():
            counts.update(r["kind"] for group in side["owners"].values() for r in group)

        # The original comparison and review notes are joined only after classification.
        if cid in unavailable:
            prior = unavailable[cid]
            conflicts = {
                side: {r["module"]: r["paths"] for r in issues if r["kind"] == "duplicate"}
                for side, issues in verdict.get("issues", {}).items()
            }
            require(
                verdict["status"] == "incompatible"
                and prior["competitors"] == conflicts
                and prior["labels"] == {s: r["label"] for s, r in note["labels"].items()}
                and prior["population"] == note["population"],
                "Unavailable input drift",
            )
            continue
        case = cases[cid]
        atlas_inputs.source_identity(item, case, reverse)
        if verdict["status"] == "eligible":
            orders[cid], n = _prior(pair, case, kwargs)
            checked += n
    require(rows.keys() == cases.keys() | unavailable.keys(), "Incomplete layout replay")
    original = {cid: c["orders"]["combined"] for cid, c in cases.items()}
    return dict(
        historical=dict(
            cases=len(original),
            entries=sum(map(len, original.values())),
            orders_sha256=canonical_hash(original),
            unavailable=sorted(unavailable),
        ),
        eligible=len(orders),
        entries=sum(map(len, orders.values())),
        orders_sha256=canonical_hash(orders),
        runner_checks=checked,
        unavailable=sorted(rows.keys() - orders.keys()),
        newly_unavailable=sorted(cases.keys() - orders.keys()),
        roles=dict(counts),
        results=rows,
    )


def replay(reverse=False, metrics=None):
    from scripts import evaluate_meridian, meridian_inputs, meridian_screen, semantic_inputs

    parent = evaluate_meridian.load()
    # The ordinary comparison iterator filters layout failures out before yielding.
    sources = chain(meridian_inputs.historical(), semantic_inputs.screened(meridian_screen))
    return dict(
        meridian=evaluate_meridian.pins()["report"], **compare(parent, sources, reverse, metrics)
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--examples", action="store_true", help="Use seven small inert controls")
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

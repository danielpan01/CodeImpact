"""Offline review of registration field reads and inherited initializer writes."""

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
    field_ownership,
    field_ownership_check,
    meridian_inputs,
    verify_meridian,
)
from scripts import evaluate_package_safety as packages
from scripts import evaluate_private_names as names


def compare(pair, old, prior, additions, cuts, **runner):
    receipts = {
        sid: field_ownership.propose(pair, sid, row, **runner)
        for sid, row in (additions | cuts).items()
    }
    result = field_ownership_check.project(pair, old, prior, additions, cuts, receipts, **runner)
    return dict(**result, receipts=receipts)


def example(receiver="self", *, initializer="this", local=False):
    header = receiver
    prefix = ", self=None" if local else ""
    sid, pair = check_prism.original("child")
    for snap in (pair.base, pair.head):
        f = snap.files
        f.pop("shop/Shelf.py")
        f["shop/aux.py"] = "class Adapter:\n def __init__(self): pass\n"
        f["shop/scopes.py"] = """class Scope(object):
 def __init__(self, factory=None, value=None):
  self.factory = factory
  self.value = value
 def get(self): return self.value
"""
        f["shop/store.py"] = f["shop/store.py"].replace(
            "class Shelf:",
            f"""from .scopes import Scope
class Shelf:
 def __init__({initializer}):
  {initializer}.providers = {{}}
  {initializer}.aliases = {{}}
 def provide({header}, feature, factory=None, value=None, aliases=(), scope=Scope{prefix}):
  if feature in self.providers or feature in self.aliases: raise RuntimeError()
  for alias in aliases:
   if alias in self.providers or alias in self.aliases: raise RuntimeError()
  if factory:
   scope = scope(factory=factory)
  elif value:
   scope = Scope(value=value)
  self.providers[feature] = scope
  for alias in aliases: self.aliases[alias] = feature""",
        )
        f["test_storage.py"] = f["test_storage.py"].replace(
            " @s.connect()", " feature = object()\n s.provide(feature)\n @s.connect()"
        )
    return sid, pair


def prepare(sid, pair):
    inputs, runner = names.positive(sid, pair)
    prior = names.compare(*inputs, **runner)
    require(prior["order"] == [sid], "Parent veto")
    return (pair, inputs[1], prior, inputs[3], {}), runner


def examples(reverse, metrics):
    out = {}
    for name, receiver, local in (("bound", "self", False), ("different", "other", True)):
        sid, pair = example(receiver, local=local)
        if reverse:
            for rev in (pair.base, pair.head):
                rev.files = dict(reversed(rev.files.items()))
        inputs, runner = prepare(sid, pair)
        with packages.measure(metrics):
            result = compare(*inputs, **runner)
        decision = result["checks"][sid]
        require(
            decision["reason"] == ("different registration receiver" if local else "verified"),
            "Unexpected field decision",
        )
        proof = result["receipts"][sid]["head"]["registration"]
        out[name] = dict(
            prior=inputs[2]["order"],
            candidate=result["order"],
            **decision,
            initializer=proof["initializer"],
            parameter=proof["parameter"],
            first_access=proof["sites"][0],
        )
    return out


def affected(case):
    """Enumerate the entire surviving obligation set from the sealed parent."""
    ids = set()
    for sid, proof in case["safety"].items():
        if sid not in case["vetoes"] and any(
            event["role"] == "separate field" for side in proof.values() for event in side["events"]
        ):
            ids.add(sid)
    for sid, row in case["reference"]["reference"]["decisions"].items():
        if case["categories"]["combined"].get(sid) == "callable" and any(
            e["phase"] == "registration"
            for phase in ("before", "after")
            for e in row[phase]["steps"]
        ):
            ids.add(sid)
    return ids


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
        old, _, atlas, args = meridian_inputs.inputs(case["reference"], kwargs)
        h = args["previous"]
        runner = dict(extra=args["extra"], revisions=args["revisions"])
        kinds = case["categories"]["combined"]
        callable_rows, flat = packages.claims(orders[cid], kinds, h, atlas)
        checked = packages.compare(pair, old, orders[cid], kinds, callable_rows, flat, **runner)
        active = {s: r for s, r in callable_rows.items() if s in checked["order"]}
        prior = names.compare(pair, old, checked, active, {}, **runner)
        adds = {s: active[s] for s in sorted(selected[cid]) if s in prior["order"]}
        cuts = {s: h["decisions"][s] for s in sorted(selected[cid]) if s not in orders[cid]}
        require(adds.keys() | cuts.keys() == selected[cid], "Prior selection drift")
        with packages.measure(metrics):
            row = compare(pair, old, prior, adds, cuts, **runner)
        require(
            row["order"] == orders[cid] and row["categories"] == kinds,
            "Historical change " + cid + ": " + str(row["checks"]),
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
    cli.add_argument(
        "--examples", action="store_true", help="Compare two inert authored examples only"
    )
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

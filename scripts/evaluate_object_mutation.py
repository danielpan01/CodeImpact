"""Review method dispatch, aliases and mutations on returned objects from source only."""

import argparse
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_external_constructor as prior
from scripts import evaluate_fixture_activation as fixtures
from scripts import (
    fixture_identity,
    fixture_identity_check,
    object_mutation,
    object_mutation_check,
)
from scripts.evaluate_dependency_lifecycle import authored_bindings
from scripts.evaluate_package_safety import measure

RED = prior.RED
DRIVER = prior.DRIVER
METHODS = """
    def paint(self, *, color="teal"):
        self.tone = color
        return self

    def read(self):
        return self.tone
"""
ACCEPT = """
    def accept(self, item):
        self.current = item
        alias = self.current
        alias.paint(color="teal")
        self.link.set_ink(self.current.read())
"""
CHANGE = 'alias.paint(color="teal")'
CASES = {
    "rebind": 'alias = ink.Swatch("other", tone="False")\n        alias.paint(color="teal")',
    "direct-write": 'alias.tone = "teal"',
    "chain": 'alias.paint(color="blue").paint()',
    "shadow": "alias.paint = None\n        self.current.paint()",
    "unknown": "alias.missing()",
    "rejected": 'alias.paint("teal")',
    "duplicate": 'alias.paint(color="teal", **{"color": "purple"})',
    "escape": "alias.tone = item",
}


def review(pair, runner, *, sources=None, bindings=None, metrics=None):
    pins = fixtures.pins(pair, runner)
    if sources is None:
        sources = dict(base=None, head=None)
    if bindings is None:
        bindings = dict(base=None, head=None)
    with measure(metrics):
        proof = object_mutation.propose(pair, runner=runner, sources=sources)
        return object_mutation_check.verify(
            pair, proof, runner=runner, pins=pins, sources=sources, bindings=bindings
        )


def example(*, package=False, direct=False):
    pair, sources = prior.example(package=package, direct=direct)
    for side, source in sources.items():
        files = getattr(pair, side).files
        files[DRIVER] = files[DRIVER].replace(prior.ACCEPT, ACCEPT)
        source["files"]["pigment/surface.py" if package else "pigment.py"] += METHODS
    return pair, sources


def control(label, reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    pair, sources = example(package=label == "package", direct=label == "direct")
    text = pair.head.files[DRIVER]
    if label in CASES:
        pair.head.files[DRIVER] = text.replace(CHANGE, CASES[label])
    elif label == "hook":
        sources["head"]["files"]["pigment.py"] += "\n    def __getattr__(self, key): return None\n"
    elif label == "unchanged":
        pair.head.files[DRIVER] = pair.base.files[DRIVER]
    elif label == "unbound":
        sources["head"] = None
    else:
        require(label in {"alias", "direct", "package", "stale"}, "Unknown control")
    fixtures._order(pair, reverse)
    if reverse:
        for src in sources.values():
            if src:
                src["files"] = dict(reversed(src["files"].items()))
    runner = authored_runner(pair)
    bindings = authored_bindings(pair, runner, sources)
    if label == "stale":
        sources["head"]["files"]["pigment.py"] += "# changed\n"
    return review(pair, runner, sources=sources, bindings=bindings, metrics=metrics)


def examples(reverse=False, metrics=None):
    labels = ("alias", "package", "direct", *CASES, "hook", "unchanged", "unbound", "stale")
    return {k: control(k, reverse, metrics) for k in labels}


def demo(reverse=False, metrics=None):
    lines = ["Authored sources. Follow the alias and the field read in the head revision."]
    for label in ("alias", "rebind", "shadow"):
        row = control(label, reverse, metrics)["tests"][RED]
        view = row["head"]
        lines.append(f"\n{label}   {row['status']}")
        for i, e in enumerate(view["events"]):
            kind = e["kind"]
            if kind == "alias":
                lines.append(f"  [{i}] {e['local']} points to object [{e['value']['allocation']}]")
            elif kind == "lookup" and e["receiver"]["kind"] == "external-object":
                lines.append(f"  [{i}] {e['callee']} on object [{e['receiver']['allocation']}]")
            elif kind == "object-mutation":
                lines.append(
                    f"  [{i}] object [{e['allocation']}].{e['field']} = {e['value']['value']!r}"
                )
            elif kind == "write" and e["field"] == "ink":
                value = e["value"]
                lines.append(
                    f"  [{i}] ink = {value['value']!r} from object "
                    f"[{value['object']['allocation']}] via write [{value['object_write']}]"
                )
        if view["status"] != "supported":
            lines.append(f"  Stopped at L{view['stop'][0]}   {view['status']}")
    return "\n".join(lines)


def compare(parent, sources, reverse=False, metrics=None):
    results = {}

    def checked():
        for item, note, kwargs in sources:
            cid, _, pair, *_ = item
            paths = fixture_identity.propose(pair)
            if fixture_identity_check.verify(pair, paths)["status"] == "path-verified":
                copy = pair.model_copy(deep=True)
                fixtures._order(copy, reverse)
                verdict = review(copy, fixtures._runner(kwargs["capture"]), metrics=metrics)
                require(verdict["status"] == "verified", "Unverified object mutations " + cid)
                results[cid] = verdict
            yield item, note, kwargs

    previous = prior.compare(parent, checked(), reverse=reverse)
    earlier = previous["external_constructor"]
    require(results.keys() == earlier.keys(), "Mutation population")
    for cid, report in results.items():
        require(
            report["runner_sha256"] == earlier[cid]["runner_sha256"]
            and report["tests"].keys() == earlier[cid]["tests"].keys(),
            "Mismatched parent",
        )
    return dict(**previous, object_mutation=results)


def replay(reverse=False, metrics=None):
    from scripts import evaluate_meridian, meridian_inputs, meridian_screen, semantic_inputs

    parent = evaluate_meridian.load()
    sources = chain(meridian_inputs.historical(), semantic_inputs.screened(meridian_screen))
    return dict(
        meridian=evaluate_meridian.pins()["report"], **compare(parent, sources, reverse, metrics)
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument(
        "--trace",
        action="store_true",
        help="Trace the dispatch boundary and separate alias sites",
    )
    mode.add_argument("--examples", action="store_true", help="Run authored controls")
    mode.add_argument("--demo", action="store_true", help="Follow aliases and object mutations")
    cli.add_argument("--measure", action="store_true")
    cli.add_argument("--reverse", action="store_true")
    args = cli.parse_args()
    metrics = dict(cpu_ns=0, peak_bytes=0) if args.measure else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        if args.demo:
            print(demo(args.reverse, metrics))
        elif args.trace:
            print(trace(args.reverse, metrics))
        else:
            result = (examples if args.examples else replay)(args.reverse, metrics)
            print(json.dumps(result, sort_keys=True, indent=2))
    if metrics is not None:
        print(json.dumps(metrics), file=sys.stderr)


def trace(reverse=False, metrics=None):
    from scripts import prism_screen

    filename = "prism_157.json"
    require(filename in prism_screen.sealed_files(), "Missing capture")
    data = json.loads((prism_screen.DATA / filename).read_bytes())
    pair = AnalysisRequest.model_validate(data["inputs"])
    fixtures._order(pair, reverse)
    result = review(pair, fixtures._runner(data), metrics=metrics)
    require(result["status"] == "verified", "Unverified capture")
    lines = ["Prism 157. Source locations only. The separate methods may never run."]
    for sid, row in result["tests"].items():
        if "alias_sites" not in row["base"]:
            continue
        lines.append(sid)
        for side in ("base", "head"):
            view = row[side]
            require(row["status"] == "withheld" and not view["events"], "Expected syntax only")
            facts = view["alias_sites"]
            call = facts["dispatch"]
            other = facts["separate_scope"]
            lines.append(f"\n{side}   {data['revisions'][side]['receipt']['commit']['sha']}")
            lines.append(f"  L{call['write'][0]}   {call['field']} initially refers to self")
            lines.append(f"  L{call['barrier'][0]}   Unbound parent")
            lines.append(
                f"  L{call['site'][0]}   {call['field']}.{call['member']} receiver unknown"
            )
            for read in facts["reads"]:
                lines.append(
                    f"  L{read['site'][0]}   {read['method']}   "
                    f"{facts['returned_field']} read in {read['kind']}"
                )
            lines.append(f"  Separate method {other['method']}   local {other['local']}")
            for key in ("save", "replace", "suspend", "use", "restore"):
                lines.append(f"    L{other[key][0]}   {key}")
    require(len(lines) > 1, "Missing alias evidence")
    lines.append("\nWithheld. No method dispatch or mutation is proved by these sites.")
    return "\n".join(lines)


if __name__ == "__main__":
    main()

"""Inspect bounded built-in resolution and scalar conversions without executing project code."""

import argparse
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_fixture_activation as fixtures
from scripts import evaluate_keyword_forwarding as prior
from scripts import (
    fixture_identity,
    fixture_identity_check,
    scalar_conversion,
    scalar_conversion_check,
)
from scripts.evaluate_dependency_lifecycle import authored_bindings
from scripts.evaluate_package_safety import measure

RED = prior.RED
DRIVER = prior.DRIVER
EXPR = "str(self.pick(value))"
CASES = {
    "truth": 'bool("False")',
    "nested": 'str(bool(int("0")))',
    "read": 'str(options["tone"])',
    "decimal": 'int("-002")',
    "unproved": 'int("red")',
    "limit": 'int("18446744073709551616")',
    "receiver": "str(self)",
    "arity": "int(value, 10)",
}


def review(pair, runner, *, sources=None, bindings=None, metrics=None):
    pins = fixtures.pins(pair, runner)
    if sources is None:
        sources = dict(base=None, head=None)
    if bindings is None:
        bindings = dict(base=None, head=None)
    with measure(metrics):
        proof = scalar_conversion.propose(pair, runner=runner, sources=sources)
        return scalar_conversion_check.verify(
            pair, proof, runner=runner, pins=pins, sources=sources, bindings=bindings
        )


def example(*, local=False, package=False):
    pair, sources = prior.example(local=local, package=package)
    for snapshot in (pair.base, pair.head):
        snapshot.files[DRIVER] = (
            snapshot.files[DRIVER]
            .replace("self.route(color,", "self.route(False,")
            .replace("self.pick(value)", EXPR)
        )
    return pair, sources


def control(label, reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    pair, sources = example(local=label == "local", package=label == "package")
    text = pair.head.files[DRIVER]
    if label in CASES:
        pair.head.files[DRIVER] = text.replace(EXPR, CASES[label])
    elif label == "shadow":
        pair.head.files[DRIVER] = text.replace("value, **options", "value, str=None, **options")
    elif label == "unchanged":
        pair.head.files[DRIVER] = pair.base.files[DRIVER]
    elif label == "unbound":
        sources["head"] = None
    else:
        require(label in {"local", "convert", "package", "stale"}, "Unknown control")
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
    labels = ("convert", "local", "package", *CASES, "shadow", "unchanged", "unbound", "stale")
    return {label: control(label, reverse, metrics) for label in labels}


def _describe(step):
    return (
        f"{step['callee']}   {step['input']['value']!r} ({step['input_type']})"
        f" -> {step['output']['value']!r} ({step['output_type']})"
    )


def demo(reverse=False, metrics=None):
    lines = ["Authored sources. Trace the value forwarded as tone. No project code ran."]
    for label in ("convert", "truth", "nested", "shadow"):
        row = control(label, reverse, metrics)["tests"][RED]
        view = row["head"]
        context = " with a local str parameter" if label == "shadow" else ""
        lines.append(f"\n{CASES.get(label, EXPR)}{context}   {row['status']}")
        for i, e in enumerate(view["events"]):
            if e["kind"] == "conversion":
                lines.append(f"  [{i}] {_describe(e)}")
            elif e["kind"] == "set-key" and e["key"] == "tone" and "via" in e["value"]:
                lines.append(f"  [{i}] tone = {e['value']['value']!r} from [{e['value']['via']}]")
            elif e["kind"] == "write" and e["field"] == "ink":
                lines.append(f"  [{i}] ink = {e['value']['value']!r}")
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
                require(verdict["status"] == "verified", "Unverified conversions " + cid)
                results[cid] = verdict
            yield item, note, kwargs

    previous = prior.compare(parent, checked(), reverse=reverse)
    earlier = previous["keyword_forwarding"]
    require(results.keys() == earlier.keys(), "Conversion population")
    for cid, report in results.items():
        require(
            report["runner_sha256"] == earlier[cid]["runner_sha256"]
            and report["tests"].keys() == earlier[cid]["tests"].keys(),
            "Mismatched parent",
        )
    return dict(**previous, scalar_conversion=results)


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
        help="Trace conditional argument values behind an unbound parent",
    )
    mode.add_argument("--examples", action="store_true", help="Run authored controls")
    mode.add_argument(
        "--demo", action="store_true", help="Compare typed arguments and shadowed names"
    )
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
    lines = ["Prism 157. Argument values assuming the displayed methods and standard built-ins."]
    for sid, row in result["tests"].items():
        if "projection" not in row["base"]:
            continue
        lines.append(sid)
        for side in ("base", "head"):
            view = row[side]
            p = view["projection"]
            require(
                p["status"] == "conditional" and not view["events"] and row["status"] == "withheld",
                "Expected only conditional source evidence",
            )
            step = p["conversion"]
            lines.append(f"\n{side}   {data['revisions'][side]['receipt']['commit']['sha']}")
            lines.append(f"  L{view['boundary']['site'][0]}   Parent implementation unbound")
            lines.append(
                f"  L{step['input']['origin'][0]} -> L{p['parameter'][0]}   Explicit keyword"
            )
            lines.append(f"  L{step['site'][0]}   {_describe(step)}")
            args = [repr(a["value"]) for a in p["positional"]]
            args.extend(f"{item['key']}={item['value']['value']!r}" for item in p["keywords"])
            lines.append(f"  L{p['site'][0]}   {p['target']}({', '.join(args)})")
    require(len(lines) > 1, "Missing archive projection")
    lines.append("\nWithheld. Dispatch and external effects remain unresolved.")
    return "\n".join(lines)


if __name__ == "__main__":
    main()

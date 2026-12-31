"""Inspect external constructors, their arguments and returned objects from source only."""

import argparse
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_fixture_activation as fixtures
from scripts import evaluate_scalar_conversion as prior
from scripts import (
    external_constructor,
    external_constructor_check,
    fixture_identity,
    fixture_identity_check,
)
from scripts.evaluate_dependency_lifecycle import authored_bindings
from scripts.evaluate_package_safety import measure

RED = prior.RED
DRIVER = prior.DRIVER
CLASS = """
class Swatch:
    def __init__(self, name, *, tone, copies=1, paper="plain"):
        self.name = name
        self.tone = tone
        self.copies = copies
        self.paper = paper
"""
EXPR = 'ink.Swatch("sample", copies=copies, **options)'
ACCEPT = """
    def accept(self, item):
        self.current = item
        self.link.set_ink(self.current.tone)
"""
CASES = {
    "default": 'ink.Swatch("sample", **options)',
    "missing": 'ink.Swatch("sample")',
    "extra": 'ink.Swatch("sample", extra=True, **options)',
    "duplicate": 'ink.Swatch("sample", tone="blue", **options)',
    "unknown": 'ink.Missing("sample", **options)',
    "twice": 'ink.Swatch("sample", **options)',
}


def review(pair, runner, *, sources=None, bindings=None, metrics=None):
    pins = fixtures.pins(pair, runner)
    if sources is None:
        sources = dict(base=None, head=None)
    if bindings is None:
        bindings = dict(base=None, head=None)
    with measure(metrics):
        proof = external_constructor.propose(pair, runner=runner, sources=sources)
        return external_constructor_check.verify(
            pair, proof, runner=runner, pins=pins, sources=sources, bindings=bindings
        )


def example(*, package=False, direct=False):
    pair, sources = prior.example(package=package)
    for side, source in sources.items():
        files = getattr(pair, side).files
        text = (
            files[DRIVER].replace(
                "self.link.set_ink(ink.note(self, **options))", f"self.accept({EXPR})"
            )
            + ACCEPT
        )
        if direct:
            text = text.replace("import pigment as ink", "from pigment import Swatch as Chip")
            text = text.replace("ink.Swatch", "Chip")
        files[DRIVER] = text
        path = "pigment/surface.py" if package else "pigment.py"
        material = source["files"]
        material[path] = material[path].replace(prior.prior.NOTE, CLASS)
        if package:
            material["pigment/__init__.py"] = "from .surface import Surface, Swatch\n"
    return pair, sources


def control(label, reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    pair, sources = example(package=label == "package", direct=label == "direct")
    text = pair.head.files[DRIVER]
    if label in CASES:
        text = text.replace(EXPR, CASES[label])
        if label == "twice":
            text = text.replace(
                "self.apply(**options)", "self.apply(**options)\n        self.apply(**options)"
            )
        pair.head.files[DRIVER] = text
    elif label == "shadow":
        pair.head.files[DRIVER] = text.replace(
            "copies=1, **options", "copies=1, ink=None, **options"
        )
    elif label == "hook":
        files = sources["head"]["files"]
        files["pigment.py"] += "\n    def __new__(cls):\n        return other\n"
    elif label == "unchanged":
        pair.head.files[DRIVER] = pair.base.files[DRIVER]
    elif label == "unbound":
        sources["head"] = None
    else:
        require(label in {"module", "direct", "package", "stale"}, "Unknown control")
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
    labels = (
        "module",
        "package",
        "direct",
        *CASES,
        "shadow",
        "hook",
        "unchanged",
        "unbound",
        "stale",
    )
    return {k: control(k, reverse, metrics) for k in labels}


def demo(reverse=False, metrics=None):
    lines = ["Authored sources. Follow each returned object through the head revision."]
    for label in ("package", "twice", "missing"):
        row = control(label, reverse, metrics)["tests"][RED]
        view = row["head"]
        info = view["external"]
        lines.append(f"\n{label}   {info['public']} -> {info['class_id']}   {row['status']}")
        for i, e in enumerate(view["events"]):
            if e["kind"] == "initialize":
                args = ", ".join(
                    f"{k}={v['value']!r}"
                    for k, v in e["arguments"].items()
                    if v["kind"] == "scalar"
                )
                lines.append(f"  [{i}] {e['callee']}   {args}")
            elif e["kind"] == "object-return":
                lines.append(f"  [{i}] return object [{e['allocation']}]")
            elif e["kind"] == "write" and e["field"] == "ink":
                v = e["value"]
                lines.append(
                    f"  [{i}] ink = {v['value']!r} from object "
                    f"[{v['object']['allocation']}] via write [{v['object_write']}]"
                )
            elif e["kind"] == "reject":
                reason = e["binding"]["rejection"]
                lines.append(f"  [{i}] {reason['reason']}   {reason['name']}. No returned object.")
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
                require(verdict["status"] == "verified", "Unverified constructors " + cid)
                results[cid] = verdict
            yield item, note, kwargs

    previous = prior.compare(parent, checked(), reverse=reverse)
    earlier = previous["scalar_conversion"]
    require(results.keys() == earlier.keys(), "Constructor population")
    for cid, report in results.items():
        require(
            report["runner_sha256"] == earlier[cid]["runner_sha256"]
            and report["tests"].keys() == earlier[cid]["tests"].keys(),
            "Mismatched parent",
        )
    return dict(**previous, external_constructor=results)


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
        help="Trace the two external result uses",
    )
    mode.add_argument("--examples", action="store_true", help="Run authored controls")
    mode.add_argument(
        "--demo", action="store_true", help="Follow external objects and rejected calls"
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
    lines = ["Prism 157. Conditional source paths behind an unbound parent."]
    for sid, row in result["tests"].items():
        if "external_calls" not in row["base"]:
            continue
        lines.append(sid)
        for side in ("base", "head"):
            view = row[side]
            require(row["status"] == "withheld" and not view["events"], "Expected syntax only")
            lines.append(f"\n{side}   {data['revisions'][side]['receipt']['commit']['sha']}")
            for item in view["external_calls"]:
                use = item["consumer"]
                args = [repr(a["value"]) for a in item["positional"]]
                args.extend(f"{a['key']}={a['value']['value']!r}" for a in item["keywords"])
                lines.append(
                    f"  L{item['import_site'][0]} -> L{item['site'][0]}   "
                    f"{item['candidate']}({', '.join(args)})"
                )
                if use["kind"] == "argument":
                    lines.append(f"    argument {use['index']} of {use['callee']}")
                else:
                    sites = " -> ".join(f"L{s[0]}" for s in use["returns"])
                    lines.append(f"    return {sites} -> L{use['assignment'][0]}   {use['field']}")
    require(len(lines) > 1, "Missing external references")
    lines.append("\nWithheld. Imports alone establish no class, signature or returned object.")
    return "\n".join(lines)


if __name__ == "__main__":
    main()

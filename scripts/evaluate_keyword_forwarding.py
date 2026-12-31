"""Inspect bounded keyword expansion and forwarding without executing project code."""

import argparse
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_call_effects as prior
from scripts import evaluate_fixture_activation as fixtures
from scripts import (
    fixture_identity,
    fixture_identity_check,
    keyword_forwarding,
    keyword_forwarding_check,
)
from scripts.evaluate_dependency_lifecycle import authored_bindings
from scripts.evaluate_package_safety import measure

RED = prior.RED
DRIVER = prior.DRIVER
START = 'self.route(color, tone="grey", paper="linen")'
FORWARD = "self.apply(**options)"
METHODS = """
    def route(self, value, **options):
        options["tone"] = self.pick(value)
        options["copies"] = 2
        self.apply(**options)
        self.saved = options["tone"]

    def apply(self, *, copies=1, **options):
        self.link.set_ink(ink.note(self, **options))
        options["tone"] = "blue"
"""
NOTE = """
def note(obj, **attrs):
    obj.last = attrs["tone"]
    return obj.last
"""


def review(pair, runner, *, sources=None, bindings=None, metrics=None):
    pins = fixtures.pins(pair, runner)
    if sources is None:
        sources = dict(base=None, head=None)
    if bindings is None:
        bindings = dict(base=None, head=None)
    with measure(metrics):
        proof = keyword_forwarding.propose(pair, runner=runner, sources=sources)
        return keyword_forwarding_check.verify(
            pair, proof, runner=runner, pins=pins, sources=sources, bindings=bindings
        )


def example(*, local=False, package=False):
    pair, sources = prior.example(local=local, package=package)
    for side, src in sources.items():
        files = getattr(pair, side).files
        old = "self.link.set_ink(self.pick(color))" if local else prior.CALL
        methods = METHODS
        if local:
            methods = methods.replace("ink.note(self, **options)", 'options["tone"]')
        else:
            path = "pigment/surface.py" if package else "pigment.py"
            src["files"][path] = src["files"][path].replace(prior.HELPER, NOTE)
        files[DRIVER] = files[DRIVER].replace(old, START) + methods
    return pair, sources


def control(label, reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    pair, sources = example(local=label == "local", package=label == "package")
    changes = {
        "duplicate": 'self.apply(tone="violet", **options, later=self.pick("never"))',
        "missing": 'self.apply(**{"paper": "linen"})',
        "escape": "self.apply(options)",
        "unknown": "self.apply(**foreign)",
        "rejected": "self.apply(1, **options)",
    }
    if label in changes:
        pair.head.files[DRIVER] = pair.head.files[DRIVER].replace(FORWARD, changes[label])
    elif label == "merge":
        for snapshot in (pair.base, pair.head):
            snapshot.files[DRIVER] = snapshot.files[DRIVER].replace(
                FORWARD, 'self.apply(**{**options, "tone": "violet"})'
            )
    elif label == "unchanged":
        pair.head.files[DRIVER] = pair.base.files[DRIVER]
    elif label == "unbound":
        sources["head"] = None
    else:
        require(label in {"local", "forward", "package", "stale"}, "Unknown control")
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
    return {
        key: control(key, reverse, metrics)
        for key in (
            "forward",
            "local",
            "package",
            "merge",
            "duplicate",
            "missing",
            "unknown",
            "escape",
            "rejected",
            "unchanged",
            "unbound",
            "stale",
        )
    }


def demo(reverse=False, metrics=None):
    lines = ["Forwarding on authored sources. No project code ran."]
    for label, expr in (
        ("forward", FORWARD),
        ("merge", 'self.apply(**{**options, "tone": "violet"})'),
        ("duplicate", 'self.apply(tone="violet", **options, later=self.pick("never"))'),
    ):
        row = control(label, reverse, metrics)["tests"][RED]
        lines.append(f"\n{expr}   {row['status']}")
        events = row["head"]["events"]
        for i, e in enumerate(events):
            kind = e["kind"]
            if kind in ("capture", "expand"):
                items = ", ".join(f"{t['key']}={t['value']['value']!r}" for t in e["items"])
                if kind == "capture":
                    info = f"{e['caller'].split('::')[-1]} receives fresh **{e['parameter']}"
                else:
                    info = "expand"
                lines.append(f"  [{i}] {info}   {items}")
            elif kind == "set-key":
                lines.append(
                    f"  [{i}] mapping [{e['capture']}] sets {e['key']} = {e['value']['value']!r}"
                )
            elif kind == "call" and e["callee"].endswith(".apply"):
                lines.append(f"  [{i}] apply binds copies = {e['arguments']['copies']['value']}")
            elif kind == "write" and e["field"] in ("ink", "saved"):
                lines.append(f"  [{i}] {e['field']} = {e['value']['value']!r}")
            elif kind == "duplicate":
                lines.append(
                    f"  [{i}] Duplicate {e['key']!r} from [{e['first']}] and [{e['second']}]"
                )
        if "operation" in row:
            op = row["operation"]
            lines.append(
                f"  ink   {op['base']['value']['value']!r} -> {op['head']['value']['value']!r}"
            )
        else:
            lines.append("  Stopped before the later argument and before apply entered.")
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
                require(verdict["status"] == "verified", "Unverified keyword forwarding " + cid)
                results[cid] = verdict
            yield item, note, kwargs

    previous = prior.compare(parent, checked(), reverse=reverse)
    earlier = previous["call_effects"]
    require(results.keys() == earlier.keys(), "Keyword population")
    for cid, report in results.items():
        require(
            report["runner_sha256"] == earlier[cid]["runner_sha256"]
            and report["tests"].keys() == earlier[cid]["tests"].keys(),
            "Mismatched parent",
        )
    return dict(**previous, keyword_forwarding=results)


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
        "--trace", action="store_true", help="Trace keyword sources behind an unbound parent"
    )
    mode.add_argument("--examples", action="store_true", help="Run authored controls")
    mode.add_argument(
        "--demo", action="store_true", help="Compare fresh captures and duplicate keys"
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
    lines = [
        "Prism 157. Conditional keyword flow if the displayed definitions receive these calls."
    ]
    for sid, row in result["tests"].items():
        if not row["base"].get("forwarding"):
            continue
        lines.append(sid)
        for side in ("base", "head"):
            view = row[side]
            first, second = view["forwarding"]
            lines.append(f"\n{side}   {data['revisions'][side]['receipt']['commit']['sha']}")
            lines.append(f"  L{view['boundary']['site'][0]}   Parent implementation unbound")
            lines.append(
                f"  L{first['input'][0]} -> L{first['parameter'][0]}   "
                "default_value binds explicitly. The first **arg_kwargs starts empty."
            )
            write = first["write"]
            lines.append(f"  L{write['site'][0]}   {write['key']} = {write['literal']!r}")
            lines.append(
                f"  L{first['expansion'][0]}   Expand {first['keys']!r} alongside "
                "default_value from an unresolved call to str"
            )
            lines.append(
                f"  L{second['parameter'][0]}   Fresh **arg_kwargs receives {second['keys']!r}"
            )
            lines.append(
                f"  L{second['expansion'][0]}   Forward both keys to act.DeclareLaunchArgument"
            )
    lines.append("\nWithheld. Neither dispatch nor the external effects have been established.")
    return "\n".join(lines)


if __name__ == "__main__":
    main()

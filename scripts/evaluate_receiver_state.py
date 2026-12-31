"""Review post-construction dispatch separately from historical decisions."""

import argparse
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_dependency_lifecycle as prior
from scripts import evaluate_fixture_activation as fixtures
from scripts import fixture_identity, fixture_identity_check, receiver_state, receiver_state_check
from scripts.evaluate_package_safety import measure

DRIVER = "paints/palette.py"
FIXTURE = "samples/red.data.py"
RED = "test_palette.py::test_red"

HELPERS = """    def remember(self, number):
        self.code = number

    def set_ink(self, color):
        self.ink = color
"""
METHODS = """    def prepare(self, initial=1):
        self.link.remember(initial)
        return self.code

    def configure(self, color):
        self.link.set_ink(color)

    def send(self):
        def render():
            return {"seed": self.seed, "ink": self.ink}
        return render()
"""


def review(pair, runner, *, sources=None, bindings=None, metrics=None):
    pins = fixtures.pins(pair, runner)
    if sources is None:
        sources = dict(base=None, head=None)
    if bindings is None:
        bindings = dict(base=None, head=None)
    with measure(metrics):
        proof = receiver_state.propose(pair, runner=runner, sources=sources)
        return receiver_state_check.verify(
            pair, proof, runner=runner, pins=pins, sources=sources, bindings=bindings
        )


def example(*, local=False, package=False):
    pair = fixtures.example()
    sources = {}
    for side in ("base", "head"):
        files = getattr(pair, side).files
        files[FIXTURE] = fixtures.ENTRY.replace(
            'brush.send(color="red")', 'brush.configure(color="red")\n    brush.send()'
        )
        header = (
            "class Palette:\n"
            if local
            else "from pigment import Surface\nclass Palette(Surface):\n"
        )
        ctor = "    def __init__(self):\n        self.link = self\n"
        if not local:
            ctor += "        super().__init__()\n"
        ctor += "        self.seed = self.prepare(initial=3)\n\n"
        files[DRIVER] = header + ctor + METHODS + ("\n" + HELPERS if local else "")
        src = None
        if not local:
            src = prior.source("self.code = 0", package=package)
            src["files"]["pigment/surface.py" if package else "pigment.py"] += "\n" + HELPERS
        sources[side] = src
    pair.head.files[DRIVER] = pair.head.files[DRIVER].replace('"ink": self.ink', '"ink": "cyan"')
    return pair, sources


def control(label, reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    pair, sources = example(local=label == "local", package=label == "package")
    changes = {
        "rebound": ("self.link.set_ink(color)", "self.link = 0\n        self.link.set_ink(color)"),
        "shadowed": (
            "self.link.set_ink(color)",
            "self.link.set_ink(color)\n        self.send = None",
        ),
        "rejected": ("self.link.set_ink(color)", "self.link.set_ink(other=color)"),
        "callback": ("self.link.set_ink(color)", "publish(self)\n        self.link.set_ink(color)"),
        "unchanged": ('"ink": "cyan"', '"ink": self.ink'),
    }
    if label in changes:
        pair.head.files[DRIVER] = pair.head.files[DRIVER].replace(*changes[label])
    else:
        require(label in {"local", "inherited", "package", "unbound", "stale"}, "Unknown example")
    if label == "unbound":
        sources["head"] = None
    fixtures._order(pair, reverse)
    if reverse:
        for src in sources.values():
            if src:
                src["files"] = dict(reversed(src["files"].items()))
    runner = authored_runner(pair)
    bindings = prior.authored_bindings(pair, runner, sources)
    if label == "stale":
        sources["head"]["files"]["pigment.py"] += "# changed\n"
    return review(pair, runner, sources=sources, bindings=bindings, metrics=metrics)


def examples(reverse=False, metrics=None):
    return {
        key: control(key, reverse, metrics)
        for key in (
            "local",
            "inherited",
            "package",
            "rebound",
            "shadowed",
            "rejected",
            "callback",
            "unchanged",
            "unbound",
            "stale",
        )
    }


def demo(reverse=False, metrics=None):
    lines = ["Receiver state on authored sources. No project code ran."]
    for label, title in (
        ("inherited", "Follow the inherited helper"),
        ("rebound", "Replace the receiver alias"),
        ("shadowed", "Hide the method with an instance field"),
    ):
        row = control(label, reverse, metrics)["tests"][RED]
        lines.append(f"\n{title}   {row['status']}")
        view = row["head"]
        show = label == "inherited"
        for i, event in enumerate(view["events"]):
            kind = event["kind"]
            line = event["site"][0]
            if kind == "constructed":
                if show:
                    lines.append(f"  [{i}] Construction complete. The fixture has the instance.")
                show = True
            elif not show:
                continue
            elif kind in ("super", "activate"):
                lines.append(f"  [{i}] L{line} {event['caller']} -> {event['callee']}")
            elif kind == "return":
                lines.append(
                    f"  [{i}] L{line} {event['caller']} returns {event['value']['value']!r}"
                )
            elif kind == "write":
                v = event["value"]
                value = "the instance" if v["kind"] == "instance" else repr(v["value"])
                lines.append(f"  [{i}] {event['field']} gets {value}")
            elif kind == "call":
                receiver = next(iter(event["arguments"].values()))
                via = f" via write [{receiver['write']}]" if "write" in receiver else ""
                lines.append(f"  [{i}] L{line} {event['caller']} -> {event['callee']}{via}")
        if "operation" in row:
            op = row["operation"]
            before, after = (op[k]["value"]["value"] for k in ("base", "head"))
            lines.append(f"  {op['target']} reads {op['base']['key']}   {before!r} -> {after!r}")
        else:
            lines.append(f"  Head stops at L{view['stop'][0]}   {view['status']}")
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
                require(verdict["status"] == "verified", "Unverified state " + cid)
                results[cid] = verdict
            yield item, note, kwargs

    previous = prior.compare(parent, checked(), reverse=reverse)
    earlier = previous["lifecycle"]
    require(results.keys() == earlier.keys(), "Receiver population")
    for cid, report in results.items():
        require(
            report["runner_sha256"] == earlier[cid]["runner_sha256"]
            and report["tests"].keys() == earlier[cid]["tests"].keys(),
            "Mismatched parent",
        )
    return dict(**previous, receiver_state=results)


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
    mode.add_argument("--trace", action="store_true", help="Inspect unresolved receiver lookups")
    mode.add_argument("--examples", action="store_true", help="Run ten authored controls")
    mode.add_argument("--demo", action="store_true", help="Compare three receiver histories")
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

    file = "prism_157.json"
    require(file in prism_screen.sealed_files(), "Missing capture")
    data = json.loads((prism_screen.DATA / file).read_bytes())
    pair = AnalysisRequest.model_validate(data["inputs"])
    fixtures._order(pair, reverse)
    result = review(pair, fixtures._runner(data), metrics=metrics)
    require(result["status"] == "verified", "Missing review")
    lines = ["Receiver lookup in prism_157. Source candidates only."]
    for sid, test in result["tests"].items():
        if test["base"]["status"] != "unbound-parent":
            continue
        lines.append("\n" + sid)
        for side in ("base", "head"):
            row = test[side]
            lines.append(f"{side} {data['revisions'][side]['receipt']['commit']['sha']}")
            lines.append(
                f"  L{row['boundary']['site'][0]}   No pinned implementation of {row['target']}"
            )
            for route in row["lookups"]:
                for step in route:
                    line = step["site"][0]
                    if step["field"]:
                        lines.append(
                            f"  L{line}   {step['field']}.{step['member']} reads a field"
                            f" written at L{step['write'][0]}"
                        )
                        lines.append("  The parent call leaves the receiver's identity unknown.")
                        for key in step["other_owners"]:
                            lines.append(f"  Same name on another class   {key}")
                        for arg in step["argument_calls"]:
                            lines.append(
                                f"  L{arg['site'][0]}   Nested argument call to {arg['member']}"
                            )
                    elif step["definition"]:
                        lines.append(
                            f"  L{line}   {step['member']} has a local definition"
                            f" at L{step['definition'][0]}"
                        )
            use = row["request"]
            lines.append(
                f"  Fixture L{use['site'][0]}   {use['method']} is declared"
                f" at L{use['definition'][0]}"
            )
    lines.append("\nWithheld. No verified dispatch or ranking change.")
    return "\n".join(lines)


if __name__ == "__main__":
    main()

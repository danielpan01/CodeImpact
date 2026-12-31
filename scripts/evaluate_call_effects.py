"""Compare nested calls offline. Source plans never count as resolved effects."""

import argparse
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import call_effects, call_effects_check, fixture_identity, fixture_identity_check
from scripts import evaluate_fixture_activation as fixtures
from scripts import evaluate_receiver_state as prior
from scripts.evaluate_dependency_lifecycle import authored_bindings
from scripts.evaluate_package_safety import measure

RED = prior.RED
DRIVER = prior.DRIVER
CALL = "self.link.set_ink(ink.note(self, self.pick(color)))"
HELPER = """
def note(obj, value):
    obj.set_ink = None
    obj.last = value
    return obj.last
"""
PICK = """
    def pick(self, value):
        self.sample = value
        return self.sample
"""


def review(pair, runner, *, sources=None, bindings=None, metrics=None):
    pins = fixtures.pins(pair, runner)
    if sources is None:
        sources = dict(base=None, head=None)
    if bindings is None:
        bindings = dict(base=None, head=None)
    with measure(metrics):
        proof = call_effects.propose(pair, runner=runner, sources=sources)
        return call_effects_check.verify(
            pair, proof, runner=runner, pins=pins, sources=sources, bindings=bindings
        )


def example(*, local=False, package=False):
    pair, sources = prior.example(local=local, package=package)
    for side, src in sources.items():
        files = getattr(pair, side).files
        call = "self.link.set_ink(self.pick(color))" if local else CALL
        files[DRIVER] = files[DRIVER].replace("self.link.set_ink(color)", call) + PICK
        if not local:
            files[DRIVER] = "import pigment as ink\n" + files[DRIVER]
            src["files"]["pigment/surface.py" if package else "pigment.py"] += HELPER
            if package:
                src["files"]["pigment/__init__.py"] = "from .surface import Surface, note\n"
    return pair, sources


def control(label, reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    pair, sources = example(local=label == "local", package=label == "package")
    changes = {
        "later": CALL + "\n        self.link.set_ink(color)",
        "missing": "self.link.unknown(ink.note(self, color))",
        "rejected": "self.link.set_ink(other=ink.note(self, color))",
        "unknown": "self.link.set_ink(ink.missing(self, color))",
    }
    if label in changes:
        pair.head.files[DRIVER] = pair.head.files[DRIVER].replace(CALL, changes[label])
    elif label == "callback":
        files = sources["head"]["files"]
        files["pigment.py"] = files["pigment.py"].replace("obj.last = value", "publish(obj)")
    elif label == "unbound":
        sources["head"] = None
    elif label == "unchanged":
        pair.head.files[DRIVER] = pair.base.files[DRIVER]
    else:
        require(label in {"local", "saved", "package", "stale"}, "Unknown example")
    fixtures._order(pair, reverse)
    if reverse:
        for src in sources.values():
            if src:
                src["files"] = dict(reversed(src["files"].items()))
    runner = authored_runner(pair)
    bindings = authored_bindings(pair, runner, sources)
    if label == "stale":
        sources["head"]["files"]["pigment.py"] += "# new\n"
    return review(pair, runner, sources=sources, bindings=bindings, metrics=metrics)


def examples(reverse=False, metrics=None):
    return {
        key: control(key, reverse, metrics)
        for key in (
            "local",
            "saved",
            "package",
            "later",
            "missing",
            "rejected",
            "unknown",
            "callback",
            "unbound",
            "unchanged",
            "stale",
        )
    }


def demo(reverse=False, metrics=None):
    lines = ["Nested arguments in authored sources. No target code ran.", CALL]
    for label, title in (
        ("saved", "Use the method selected before the nested call"),
        ("later", "Look up the method again"),
        ("callback", "Pass the receiver to an unknown callback"),
    ):
        row = control(label, reverse, metrics)["tests"][RED]
        view = row["head"]
        lines.append(f"\n{title}   {row['status']}")
        events = view["events"]
        start = next(i for i, e in enumerate(events) if e.get("callee", "").endswith(".set_ink"))
        for i, e in enumerate(events[start:], start):
            kind = e["kind"]
            if kind == "lookup":
                info = "select " + e["callee"]
            elif kind == "call":
                info = f"enter {e['callee']} selected at [{e['lookup']}]"
            elif kind == "write":
                info = f"write {e['field']} = {e['value']['value']!r}"
            elif kind == "effect":
                info = f"{e['callee']} returns {e['result']['value']!r} after writes {e['writes']}"
            elif kind == "activate":
                info = "enter " + e["callee"]
            else:
                continue
            lines.append(f"  [{i}] {info}")
        if "operation" in row:
            op = row["operation"]
            lines.append(
                f"  {op['base']['key']}   {op['base']['value']['value']!r} -> "
                f"{op['head']['value']['value']!r}"
            )
        else:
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
                require(verdict["status"] == "verified", "Unverified nested arguments " + cid)
                results[cid] = verdict
            yield item, note, kwargs

    previous = prior.compare(parent, checked(), reverse=reverse)
    earlier = previous["receiver_state"]
    require(results.keys() == earlier.keys(), "Call effect population")
    for cid, report in results.items():
        require(
            report["runner_sha256"] == earlier[cid]["runner_sha256"]
            and report["tests"].keys() == earlier[cid]["tests"].keys(),
            "Mismatched parent",
        )
    return dict(**previous, call_effects=results)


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
        "--trace", action="store_true", help="Inspect nested calls behind an unbound parent"
    )
    mode.add_argument("--examples", action="store_true", help="Run authored controls")
    mode.add_argument("--demo", action="store_true", help="Show the effects of nested arguments")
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
    require(result["status"] == "verified", "Missing verification")
    lines = ["Prism 157. Source order only. No verified invocation."]
    for sid, row in result["tests"].items():
        if row["base"]["status"] != "unbound-parent":
            continue
        lines.append(sid)
        for side in ("base", "head"):
            view = row[side]
            lines.append(f"\n{side}   {data['revisions'][side]['receipt']['commit']['sha']}")
            stop = view["boundary"]
            lines.append(f"  L{stop['site'][0]}   Unbound {stop['target']}")
            path = view["owner"].split("::")[0]
            raw = getattr(pair, side).files[path].encode().splitlines()
            for plan in view["plans"]:
                lines.append(f"  L{plan['site'][0]}   Inside {plan['caller']}")
                for step in plan["steps"]:
                    line, col, end, limit = step["site"]
                    require(line == end, "Unexpected multiline expression")
                    text = raw[line - 1][col:limit].decode()
                    lines.append(f"    {step['kind']:<16}{text}")
                    for item in step.get("imports", []):
                        lines.append(f"    import at L{item['site'][0]}    {item['source']}")
    lines.append("\nWithheld. The parent, keyword expansion and external effects remain unproved.")
    return "\n".join(lines)


if __name__ == "__main__":
    main()

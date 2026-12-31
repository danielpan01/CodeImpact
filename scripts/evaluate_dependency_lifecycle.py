"""Explain what a dependency declaration and separately pinned source can establish."""

import argparse
import json
import sys
import warnings
from hashlib import sha256
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import (
    dependency_lifecycle,
    dependency_lifecycle_check,
    fixture_identity,
    fixture_identity_check,
)
from scripts import evaluate_external_activation as prior
from scripts import evaluate_fixture_activation as fixtures
from scripts.evaluate_package_safety import measure


def review(pair, runner, *, sources=None, bindings=None, metrics=None):
    pins = fixtures.pins(pair, runner)
    if sources is None:
        sources = dict(base=None, head=None)
    if bindings is None:
        bindings = dict(base=None, head=None)
    with measure(metrics):
        receipt = dependency_lifecycle.propose(pair, runner=runner, sources=sources)
        return dependency_lifecycle_check.verify(
            pair, receipt, pins=pins, runner=runner, sources=sources, bindings=bindings
        )


def example(prefix=None):
    return prior.example(
        prefix
        if prefix is not None
        else ["self.link = self", "super().__init__()", "self.ready = True"],
        external=False,
        base=True,
    )


def source(body="self.code = 3", *, package=False):
    """Authored Python text, never an installed dependency."""
    contents = "class Surface:\n    def __init__(self):\n        " + body + "\n"
    if package:
        files = {
            "pigment/__init__.py": "from .surface import Surface\n",
            "pigment/surface.py": contents,
        }
    else:
        files = {"pigment.py": contents}
    return dict(root="pigment", distribution="pigment-demo", version="1.2.3", files=files)


def authored_bindings(pair, runner, sources):
    """Synthetic trust input only. Never infer a real environment from the supplied files."""
    pins = fixtures.pins(pair, runner)
    result = {}
    for side, identity in pins.items():
        material = sources[side]
        if material is None:
            result[side] = None
            continue
        hashes = {p: sha256(text.encode()).hexdigest() for p, text in material["files"].items()}
        result[side] = dict(
            identity=identity,
            side=side,
            files=hashes,
            root=material["root"],
            distribution=material["distribution"],
            version=material["version"],
        )
    return result


def examples(reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    results = {}
    for label, left, right in (
        ("missing", None, None),
        ("one-sided", source(), None),
        ("module", source(), source()),
        ("export", source(package=True), source(package=True)),
        ("field-conflict", source(), source("self.link = 0")),
        ("method-shadow", source("self.send = None"), source()),
        ("callback", source(), source("register(self)")),
        ("stale", source(), source()),
    ):
        pair = example()
        fixtures._order(pair, reverse)
        runner = authored_runner(pair)
        sources = dict(base=left, head=right)
        if reverse:
            for item in sources.values():
                if item:
                    item["files"] = dict(reversed(item["files"].items()))
        bindings = authored_bindings(pair, runner, sources)
        if label == "stale":
            sources["head"] = source("self.code = 4")
        results[label] = review(pair, runner, sources=sources, bindings=bindings, metrics=metrics)
    return results


def trace(reverse=False, metrics=None):
    from scripts import prism_screen

    file = "prism_157.json"
    require(file in prism_screen.sealed_files(), "Missing source pin")
    capture = json.loads((prism_screen.DATA / file).read_bytes())
    pair = AnalysisRequest.model_validate(capture["inputs"])
    fixtures._order(pair, reverse)
    result = review(pair, fixtures._runner(capture), metrics=metrics)
    require(result["status"] == "verified", "Unverified lifecycle")
    lines = ["Dependency lifecycle in prism_157. Source inspection only."]
    for sid, test in result["tests"].items():
        if test["status"] != "withheld":
            continue
        lines.extend(["", sid])
        for side in ("base", "head"):
            row = test[side]
            dep = row["declaration"]
            require(
                row["status"] == "unbound" and dep and dep["version"] is None, "Unexpected binding"
            )
            lines.extend(
                [
                    f"{side} {row['commit']}",
                    f"  {dep['path']} L{dep['line']} declares {dep['name']} without a version",
                    f"  Git blob {dep['blob']}",
                    f"  No selected source for {row['target']}",
                    f"  {row['provider']} imports it at L{row['base']['site'][0]}",
                    f"  L{row['prefix'][0]['site'][0]} stores self in {row['prefix'][0]['field']}",
                    f"  L{row['boundary']['site'][0]} calls super().__init__()",
                ]
            )
            for route in row["followups"]:
                steps = [
                    f"L{edge['site'][0]} "
                    + (edge["field"] + "." if edge["field"] else "")
                    + edge["member"]
                    for edge in route
                ]
                lines.append("  Later sites to review")
                lines.append("    " + " -> ".join(steps))
            lines.append(f"  Fixture L{row['lookup']['site'][0]} needs {row['lookup']['method']}")
    lines.extend(
        [
            "",
            "Withheld. Allocation, initialization and method lookup remain unverified.",
            "The later sites are source references. Execution and field identity are unknown.",
        ]
    )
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
                require(verdict["status"] == "verified", "Unverified lifecycle " + cid)
                results[cid] = verdict
            yield item, note, kwargs

    previous = prior.compare(parent, checked(), reverse=reverse)
    earlier = previous["external"]["results"]
    require(results.keys() == earlier.keys(), "Lifecycle population")
    for cid, report in results.items():
        require(
            report["runner_sha256"] == earlier[cid]["runner_sha256"]
            and report["tests"].keys() == earlier[cid]["tests"].keys(),
            "Mismatched parent",
        )
    return dict(**previous, lifecycle=results)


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
        "--trace", action="store_true", help="Inspect a sealed dependency declaration"
    )
    mode.add_argument("--examples", action="store_true", help="Run eight authored controls")
    cli.add_argument("--measure", action="store_true")
    cli.add_argument("--reverse", action="store_true")
    args = cli.parse_args()
    metrics = dict(cpu_ns=0, peak_bytes=0) if args.measure else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        if args.trace:
            print(trace(args.reverse, metrics))
        else:
            result = (examples if args.examples else replay)(args.reverse, metrics)
            print(json.dumps(result, sort_keys=True, indent=2))
    if metrics is not None:
        print(json.dumps(metrics), file=sys.stderr)


if __name__ == "__main__":
    main()

"""Replay external assumptions separately from conditional fixture activation and rankings."""

import argparse
import ast
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_fixture_activation as prior
from scripts import (
    external_activation,
    external_activation_check,
    fixture_identity,
    fixture_identity_check,
)
from scripts.atlas_core import DECLINE, span
from scripts.evaluate_package_safety import measure


def review(pair, runner, metrics=None):
    pins = prior.pins(pair, runner)
    with measure(metrics):
        evidence = external_activation.propose(pair, **runner)
        return external_activation_check.verify(pair, evidence, pins=pins, **runner)


def example(prefix, *, external=True, base=False):
    """Construct a small caller whose receiver escapes only through the indicated prefix."""
    pair = prior.example()
    for snap in (pair.base, pair.head):
        imports = "from pigment.api import announce as note\n" if external else ""
        parent = ""
        if base:
            imports += "from pigment import Surface\n"
            parent = "(Surface)"
        body = "".join(f"        {line}\n" for line in prefix)
        header = f"{imports}class Palette{parent}:\n    def __init__(self):\n{body}"
        file = "paints/palette.py"
        snap.files[file] = snap.files[file].replace("class Palette:\n", header)
    return pair


def examples(reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    results = {}
    for label, pair in (
        ("local", example(["self.version = 1"], external=False)),
        ("import-only", example(["pass"])),
        ("scalar", example(["self.code = 3", "note(self.code)"])),
        ("direct", example(["note(self)"])),
        ("indirect", example(["self.ref = self", "self.link = self.ref", "note(self.link)"])),
        ("overwritten", example(["self.ref = self", "self.ref = 3", "note(self.ref)"])),
        ("method-replaced", example(["self.send = 3"], external=False)),
        ("external-base", example(["super().__init__()"], external=False, base=True)),
    ):
        prior._order(pair, reverse)
        results[label] = review(pair, authored_runner(pair), metrics)
    return results


def trace(reverse=False, metrics=None):
    """The display uses only a sealed source capture and its freshly checked record."""
    from scripts import prism_screen

    filename = "prism_157.json"
    require(filename in prism_screen.sealed_files(), "Missing source pin")
    capture = json.loads((prism_screen.DATA / filename).read_bytes())
    pair = AnalysisRequest.model_validate(capture["inputs"])
    prior._order(pair, reverse)
    verdict = review(pair, prior._runner(capture), metrics)
    require(verdict["status"] == "verified", "Unverified source")
    lines = ["External call review for prism_157. No tests were run or ranked."]
    for sid, record in verdict["tests"].items():
        if record["status"] != "withheld":
            continue
        lines.extend(["", sid, "Withheld from independent activation evidence"])
        for side in ("base", "head"):
            row = record[side]
            base = row["base"]
            stop = row["blocker"]
            commit = capture["revisions"][side]["receipt"]["commit"]["sha"]
            lines.extend(
                [
                    f"{side} {commit}",
                    f"  {row['entry']} constructs {row['owner']} at L{row['construct'][0]}",
                    f"  {row['provider']} imports {base['target']} at L{base['site'][0]}",
                    f"  L{base['use'][0]} uses that external base",
                ]
            )
            for write in row["writes"]:
                lines.append(
                    f"  L{write['site'][0]} stores the {write['kind']} in {write['field']}"
                )
            lines.append(f"  L{stop['site'][0]} would pass the receiver to {stop['target']}")
            use = row["lookup"]
            lines.append(f"  Fixture L{use['site'][0]} needs {use['method']} on that instance")
    unproved = sum(t["status"] == "unproved" for t in verdict["tests"].values())
    lines.extend(
        [
            "",
            "The base implementation is absent from the capture.",
            "Normal return alone cannot establish that method lookup and fields survive.",
            f"{unproved} other tests remain unproved.",
        ]
    )
    return "\n".join(lines)


def _survey(pair):
    """Count syntax occurrences only. A name match neither resolves nor authorizes a loader."""
    result = []
    for side in ("base", "head"):
        for path, text in sorted(getattr(pair, side).files.items()):
            if "spec_from_file_location" not in text:
                continue
            try:
                tree = ast.parse(text)
            except DECLINE:
                result.append(dict(side=side, path=path, unparsed=True))
                continue
            calls = []
            for n in ast.walk(tree):
                if isinstance(n, ast.Call) and (
                    getattr(n.func, "attr", None) == "spec_from_file_location"
                    or getattr(n.func, "id", None) == "spec_from_file_location"
                ):
                    calls.append(span(n))
            if calls:
                result.append(dict(side=side, path=path, sites=sorted(calls)))
    return result


def compare(parent, sources, reverse=False, metrics=None):
    results = {}
    sites = {}

    def checked():
        for item, note, kwargs in sources:
            cid, _, pair, *_ = item
            if inventory := _survey(pair):
                sites[cid] = inventory
            paths = fixture_identity.propose(pair)
            if fixture_identity_check.verify(pair, paths)["status"] == "path-verified":
                copy = pair.model_copy(deep=True)
                prior._order(copy, reverse)
                verdict = review(copy, prior._runner(kwargs["capture"]), metrics)
                require(verdict["status"] == "verified", "Unverified boundary " + cid)
                results[cid] = verdict
            yield item, note, kwargs

    previous = prior.compare(parent, checked(), reverse=reverse)
    require(results.keys() == previous["path_cases"].keys(), "Changed path selection")
    for cid, result in results.items():
        require(
            result["tests"].keys()
            == previous["path_cases"][cid]["revisions"]["head"]["requests"].keys(),
            "Incomplete audit",
        )
    return dict(**previous, external=dict(results=results, loader_sites=sites))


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
    mode.add_argument("--trace", action="store_true", help="Inspect an external initializer")
    mode.add_argument("--examples", action="store_true", help="Compare eight constructor prefixes")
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

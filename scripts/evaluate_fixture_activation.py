"""Offline activation review. Keep conditional operation evidence separate from rankings."""

import argparse
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_fixture_identity as identity
from scripts import fixture_activation, fixture_activation_check
from scripts.evaluate_package_safety import measure


def pins(pair, runner):
    """Take pins from the original capture before proposing any claims."""
    return {
        side: canonical_hash(
            [side, getattr(pair, side).files, runner["extra"][side], runner["revisions"][side]]
        )
        for side in ("base", "head")
    }


def review(pair, runner, metrics=None):
    expected = pins(pair, runner)
    with measure(metrics):
        receipt = fixture_activation.propose(pair, **runner)
        return fixture_activation_check.verify(pair, receipt, pins=expected, **runner)


PROVIDER = """class Palette:
    def send(self, color, enabled=True):
        def render():
            return {"enabled": enabled, "ink": color}
        return render()
"""
ENTRY = """import paints as p

def build():
    brush = p.Palette()
    brush.send(color="red")
    return brush
"""


def example(change="activated"):
    pair = identity.example()
    for snapshot in (pair.base, pair.head):
        snapshot.files.update(
            {
                "paints/__init__.py": "from .palette import Palette\n",
                "paints/palette.py": PROVIDER,
                "samples/red.data.py": ENTRY,
            }
        )
    if change != "unchanged":
        pair.head.files["paints/palette.py"] = PROVIDER.replace('"ink": color', '"ink": "cyan"')
    head = pair.head.files
    match change:
        case "declared-only":
            head["paints/palette.py"] = head["paints/palette.py"].replace(
                "return render()", "return render"
            )
        case "different-receiver":
            for snapshot in (pair.base, pair.head):
                snapshot.files["samples/red.data.py"] = ENTRY.replace("brush.send", "other.send")
        case "rejected":
            for snapshot in (pair.base, pair.head):
                snapshot.files["samples/red.data.py"] = ENTRY.replace("color=", "unknown=")
        case "retargeted":
            head["test_palette.py"] = identity.CLIENT.replace("red.data.py", "blue.data.py")
        case "activated" | "unchanged":
            pass
        case _:
            raise ValueError(change)
    return pair


def _order(pair, reverse):
    if reverse:
        for snapshot in (pair.base, pair.head):
            snapshot.files = dict(reversed(snapshot.files.items()))


def examples(reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    results = {}
    for key in (
        "activated",
        "declared-only",
        "different-receiver",
        "rejected",
        "unchanged",
        "retargeted",
    ):
        pair = example(key)
        _order(pair, reverse)
        results[key] = review(pair, authored_runner(pair), metrics)
    return results


def _runner(capture):
    return dict(extra=capture["review_data"], revisions=capture["revisions"])


def trace(reverse=False, metrics=None):
    """Display the conditional path from the sealed file request to its first edited value."""
    from scripts import prism_screen

    filename = "prism_157.json"
    require(filename in prism_screen.sealed_files(), "Missing source pin")
    capture = json.loads((prism_screen.DATA / filename).read_bytes())
    pair = AnalysisRequest.model_validate(capture["inputs"])
    _order(pair, reverse)
    result = review(pair, _runner(capture), metrics)
    require(result["status"] == "verified", "No verified activation")
    lines = ["Conditional fixture activation in prism_157. No tests were run or ranked."]
    for sid, claim in result["candidates"].items():
        lines.extend(["", sid, "Target " + claim["target"]])
        for side in ("base", "head"):
            row = claim[side]
            ctx = row["context"]
            commit = capture["revisions"][side]["receipt"]["commit"]["sha"]
            lines.extend(
                [
                    f"{side} {commit}",
                    f"  request L{row['request']['call'][0]}"
                    f" -> loader L{row['loader']['execute'][0]}"
                    f" -> entry call L{row['loader']['invoke'][0]}",
                    f"  {row['entry']} L{row['definition'][0]}",
                    f"  construct L{row['construct'][0]}"
                    f" -> method call L{row['binding']['call'][0]}",
                    f"  condition L{ctx['condition'][0]} ({ctx['branch']})"
                    f" -> enter L{ctx['enter'][0]}"
                    f" -> yield L{ctx['yield'][0]} -> invoke L{row['activate'][0]}",
                    f"  {claim['key']} L{row['operation'][0]} reads {row['value']!r}",
                ]
            )
        lines.extend(["", "Assumptions", *("  " + s for s in claim["assumptions"])])
    lines.append(f"\n{len(result['unproved'])} other tests remain unproved.")
    return "\n".join(lines)


def compare(parent, sources, reverse=False, metrics=None):
    results = {}

    def reviewed():
        for item, note, kwargs in sources:
            cid, _, pair, *_ = item
            if identity._review(pair, reverse, None)["status"] == "path-verified":
                verdict = review(pair, _runner(kwargs["capture"]), metrics)
                require(verdict["status"] != "unverified", "Unverified activation " + cid)
                results[cid] = verdict
            _order(pair, reverse)
            yield item, note, kwargs

    earlier = identity.compare(parent, reviewed(), reverse=reverse)
    require(earlier["path_cases"].keys() == results.keys(), "Detached path population")
    for cid, result in results.items():
        prior = earlier["path_cases"][cid]
        require(
            result["candidates"].keys() | set(result["unproved"])
            == prior["revisions"]["head"]["requests"].keys(),
            "Incomplete fixture review",
        )
    return dict(**earlier, activation=results)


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
    mode.add_argument("--examples", action="store_true", help="Six inert controls")
    mode.add_argument("--trace", action="store_true", help="Follow the captured fixture")
    cli.add_argument("--reverse", action="store_true")
    cli.add_argument("--measure", action="store_true")
    args = cli.parse_args()
    metrics = dict(cpu_ns=0, peak_bytes=0) if args.measure else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        if args.trace:
            print(trace(args.reverse, metrics))
        else:
            output = (examples if args.examples else replay)(args.reverse, metrics)
            print(json.dumps(output, sort_keys=True, indent=2))
    if metrics is not None:
        print(json.dumps(metrics), file=sys.stderr)


if __name__ == "__main__":
    main()

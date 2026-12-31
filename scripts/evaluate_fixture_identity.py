"""Compare verified file requests with the unchanged ordinary layout and historical orders."""

import argparse
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import evaluate_layout_eligibility as layouts
from scripts import fixture_identity, fixture_identity_check
from scripts.evaluate_package_safety import measure

CLIENT = """import importlib.util
from pathlib import Path

def locate(leaf):
    folder = Path(__file__).parent / "samples"
    return folder / leaf

def read_file(path):
    spec = importlib.util.spec_from_file_location("sample", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.build()

def test_red():
    read_file(locate("red.data.py"))

def test_blue():
    read_file(locate("blue.data.py"))
"""


def example(change=None):
    files = {
        "test_palette.py": CLIENT,
        "samples/red.data.py": "def build(): return 'red'\n",
        "samples/blue.data.py": "def build(): return 'blue'\n",
        "samples/green.data.py": "def build(): return 'green'\n",
    }
    head = files.copy()
    match change:
        case "retargeted":
            head["test_palette.py"] = CLIENT.replace("red.data.py", "blue.data.py")
        case "missing":
            del head["samples/red.data.py"]
        case "different-object":
            head["test_palette.py"] = CLIENT.replace("exec_module(module)", "exec_module(other)")
        case "collision":
            head["samples/red/data.py"] = files["samples/red.data.py"]
        case "shadowed":
            head["pathlib.py"] = ""
        case "ordinary":
            files = head = {}
        case None | "shared-name":
            pass
        case _:
            raise ValueError(change)
    return AnalysisRequest(base=dict(files=files), head=dict(files=head))


def _review(pair, reverse, metrics):
    if reverse:
        for snap in (pair.base, pair.head):
            snap.files = dict(reversed(snap.files.items()))
    with measure(metrics):
        evidence = fixture_identity.propose(pair)
        result = fixture_identity_check.verify(pair, evidence)
    require(result["status"] != "unverified", "Unverified fixture evidence")
    return result


def examples(reverse=False, metrics=None):
    return {
        key: _review(example(key), reverse, metrics)
        for key in (
            "shared-name",
            "retargeted",
            "missing",
            "different-object",
            "collision",
            "shadowed",
            "ordinary",
        )
    }


def provenance(pair, capture):
    """The historical input iterator authenticates the archive. Recheck its actual files."""
    from scripts import prism_effects, prism_guard

    extra, revisions = capture["review_data"], capture["revisions"]
    prism_effects.runner(pair, extra, revisions)
    prism_guard.runner(pair, extra, revisions)
    return {
        side: dict(
            commit=record["receipt"]["commit"]["sha"],
            identity=canonical_hash([side, getattr(pair, side).files, extra[side], record]),
        )
        for side, record in sorted(revisions.items())
    }


def trace(reverse=False, metrics=None):
    """Show a sealed source-only example without needing a saved Meridian report."""
    from scripts import prism_screen

    filename = "prism_157.json"
    require(filename in prism_screen.sealed_files(), "Missing capture")
    capture = json.loads((prism_screen.DATA / filename).read_bytes())
    pair = AnalysisRequest.model_validate(capture["inputs"])
    pins = provenance(pair, capture)
    result = _review(pair, reverse, metrics)
    require(result["status"] == "path-verified", "Unverified path example")
    lines = ["Conditional file requests in prism_157. No execution or ranking."]
    for side, row in result["revisions"].items():
        lines.append(f"\n{side} {pins[side]['commit']}")
        builder, loader = row["builder"], row["loader"]
        lines.append(f"{row['client']} uses the spec name {loader['name']!r}")
        lines.append(
            f"  directory L{builder['root'][0]} -> join L{builder['join'][0]}"
            f" -> spec L{loader['spec'][0]} -> create L{loader['create'][0]}"
            f" -> execute L{loader['execute'][0]} -> invoke L{loader['invoke'][0]}"
        )
        for sid, request in row["requests"].items():
            file = row["files"][request["path"]]
            lines.append(
                f"  {sid.partition('::')[2]} L{request['call'][0]} -> "
                f"{file['entry']} L{file['definition'][0]}"
            )
        for path in row["no_direct_request"]:
            lines.append(f"  No direct request for {path}")
    return "\n".join(lines)


def compare(parent, sources, reverse=False, metrics=None):
    path_cases = {}
    ordinary = set()
    unsupported = set()

    def checked():
        for item, note, kwargs in sources:
            cid, _, pair, *_ = item
            verdict = _review(pair, reverse, metrics)
            if verdict["status"] == "eligible":
                ordinary.add(cid)
            elif verdict["status"] == "incompatible":
                unsupported.add(cid)
            else:
                require(cid in parent["cases"], "Unavailable layout admitted")
                path_cases[cid] = dict(
                    **verdict,
                    provenance=provenance(pair, kwargs["capture"]),
                )
            yield item, note, kwargs

    # Replay the complete earlier join, including its source and label checks.
    # No path-only case is sent to the graph or added to its eligible orders.
    earlier = layouts.compare(parent, checked())
    require(
        set(earlier["unavailable"]) == unsupported | path_cases.keys()
        and ordinary == earlier["results"].keys() - set(earlier["unavailable"]),
        "Ordinary eligibility drift",
    )
    for cid, row in path_cases.items():
        case = parent["cases"][cid]
        require(
            all(v["requests"].keys() == case["labels"].keys() for v in row["revisions"].values()),
            "Test inventory drift",
        )
        row["historical_order"] = case["orders"]["combined"]
    return dict(
        ordinary=earlier["eligible"],
        ordinary_orders_sha256=earlier["orders_sha256"],
        runner_checks=earlier["runner_checks"],
        historical=earlier["historical"],
        path_cases=path_cases,
        unavailable={cid: earlier["results"][cid] for cid in sorted(unsupported)},
    )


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
    mode.add_argument("--examples", action="store_true", help="Run seven inert controls")
    mode.add_argument("--trace", action="store_true", help="Walk through the Prism file requests")
    cli.add_argument("--reverse", action="store_true")
    cli.add_argument("--measure", action="store_true")
    args = cli.parse_args()
    metrics = dict(cpu_ns=0, peak_bytes=0) if args.measure else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        if args.trace:
            print(trace(args.reverse, metrics))
        else:
            result = (examples if args.examples else replay)(args.reverse, metrics)
            print(json.dumps(result, indent=2, sort_keys=True))
    if metrics is not None:
        print(json.dumps(metrics), file=sys.stderr)


if __name__ == "__main__":
    main()

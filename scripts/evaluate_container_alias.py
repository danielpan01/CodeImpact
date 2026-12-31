"""Demonstrate reference restoration and visible mutations on pinned, inert inputs."""

import argparse
import json
import sys
import warnings
from itertools import chain

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import (
    container_alias,
    container_alias_check,
    fixture_identity,
    fixture_identity_check,
)
from scripts import evaluate_fixture_activation as fixtures
from scripts import evaluate_object_mutation as prior
from scripts.evaluate_dependency_lifecycle import authored_bindings
from scripts.evaluate_package_safety import measure

RED = prior.RED
DRIVER = prior.DRIVER
ACCEPT = """
    def accept(self, item):
        box = {"active": item}
        mirror = box
        saved = mirror["active"]
        original = saved.tone
        box["active"] = ink.Swatch("other", tone="False")
        saved.paint()
        mirror["active"] = saved
        self.link.set_ink(box["active"].read())
"""
PUT_BACK = 'mirror["active"] = saved'
CASES = {
    "replaced": "pass",
    "rollback": "saved.tone = original\n        " + PUT_BACK,
    "shadow": "saved.read = None\n        " + PUT_BACK,
    "missing": 'mirror["absent"].paint()',
    "dynamic": "mirror[item] = saved",
    "escape": 'mirror["active"] = mirror',
}
LABELS = (
    "restored",
    "list",
    "package",
    "direct",
    "retained",
    *CASES,
    "unchanged",
    "unbound",
    "stale",
)


def review(pair, runner, *, sources=None, bindings=None, metrics=None):
    pins = fixtures.pins(pair, runner)
    if sources is None:
        sources = dict(base=None, head=None)
    if bindings is None:
        bindings = dict(base=None, head=None)
    with measure(metrics):
        evidence = container_alias.propose(pair, runner=runner, sources=sources)
        return container_alias_check.verify(
            pair, evidence, runner=runner, sources=sources, bindings=bindings, pins=pins
        )


def example(*, direct=False, package=False, sequence=False):
    pair, sources = prior.example(package=package, direct=direct)
    code = ACCEPT.replace("ink.Swatch", "Chip") if direct else ACCEPT
    if sequence:
        code = code.replace('{"active": item}', "[item]").replace('["active"]', "[0]")
    for rev in (pair.base, pair.head):
        text = rev.files[DRIVER]
        require(prior.ACCEPT in text, "Missing constructor example")
        rev.files[DRIVER] = text.replace(prior.ACCEPT, code)
    return pair, sources


def control(label, reverse=False, metrics=None):
    from scripts.check_prism import authored_runner

    require(label in LABELS, "Unknown control")
    pair, sources = example(
        package=label == "package", direct=label == "direct", sequence=label == "list"
    )
    files = pair.head.files
    if label == "retained":
        files[DRIVER] = files[DRIVER].replace(
            'box["active"] = ink.Swatch("other", tone="False")', "pass"
        )
    elif label in CASES:
        files[DRIVER] = files[DRIVER].replace(PUT_BACK, CASES[label])
    elif label == "unbound":
        sources["head"] = None
    elif label == "unchanged":
        files[DRIVER] = pair.base.files[DRIVER]
    fixtures._order(pair, reverse)
    if reverse:
        for source in sources.values():
            if source:
                source["files"] = dict(reversed(source["files"].items()))
    runner = authored_runner(pair)
    bindings = authored_bindings(pair, runner, sources)
    if label == "stale":
        sources["head"]["files"]["pigment.py"] += "# changed\n"
    return review(pair, runner, sources=sources, bindings=bindings, metrics=metrics)


def examples(reverse=False, metrics=None):
    return {label: control(label, reverse, metrics) for label in LABELS}


def demo(reverse=False, metrics=None):
    lines = ["Authored sources. Each example starts with the string 'False'."]
    for label in ("replaced", "restored", "rollback", "shadow"):
        row = control(label, reverse, metrics)["tests"][RED]
        view = row["head"]
        lines.append(f"\n{label}   {row['status']}")
        for i, e in enumerate(view["events"]):
            if e["kind"] == "slot-read":
                lines.append(
                    f"  [{i}] read {e['key']!r} from [{e['source']}] → object [{e['allocation']}]"
                )
            elif e["kind"] == "slot-write":
                lines.append(f"  [{i}] {e['key']!r} now holds object [{e['value']['allocation']}]")
            elif e["kind"] == "object-mutation":
                lines.append(
                    f"  [{i}] object [{e['allocation']}].{e['field']} = {e['value']['value']!r}"
                )
            elif e["kind"] == "write" and e["field"] == "ink":
                value = e["value"]
                lines.append(
                    f"  [{i}] ink = {value['value']!r} via write [{value['object_write']}]"
                )
        if view["status"] == "supported":
            (record,) = view["observations"]
            lines.append(
                f"  Slot {record['reference']}. Original object's fields {record['state']}."
            )
        else:
            lines.append(f"  Stopped at L{view['stop'][0]}   {view['status']}")
    return "\n".join(lines)


def trace(reverse=False, metrics=None):
    from scripts import prism_screen

    filename = "prism_157.json"
    require(filename in prism_screen.sealed_files(), "Missing capture")
    data = json.loads((prism_screen.DATA / filename).read_bytes())
    pair = AnalysisRequest.model_validate(data["inputs"])
    fixtures._order(pair, reverse)
    result = review(pair, fixtures._runner(data), metrics=metrics)
    require(result["status"] == "verified", "Unverified capture")
    lines = ["Prism 157. Source locations only."]
    for sid, row in result["tests"].items():
        if "container_sites" not in row["base"]:
            continue
        lines.append(sid)
        for side in ("base", "head"):
            view = row[side]
            require(row["status"] == "withheld" and not view["events"], "Expected syntax only")
            loc = view["container_sites"]
            m, region = loc["mapping"], loc["lifetime"]
            lines.append(f"\n{side}   {data['revisions'][side]['receipt']['commit']['sha']}")
            lines.append(
                f"  L{m['guard'][0]}–{m['fresh'][0]}   Fresh dictionary only on the None branch"
            )
            lines.append(
                f"  L{m['write'][0]}–{m['returned'][0]}   "
                f"Write {m['key']!r}, return {m['parameter']}"
            )
            for call in m["calls"]:
                lines.append(f"  L{call['site'][0]}   {call['method']} rebinds {call['local']}")
            lines.append(f"  Separate method. Yield at L{region['suspend'][0]}.")
            for site in region["after"]:
                lines.append(f"  L{site[0]}   Call before reassignment")
            lines.append(
                f"  L{region['assignment'][0]}   Reassignment outside finally. Restoration unknown."
            )
    require(len(lines) > 1, "Missing container facts")
    lines.append("\nNo proved activation, sharing or restoration. All requests withheld.")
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
                require(verdict["status"] == "verified", "Unverified container history " + cid)
                results[cid] = verdict
            yield item, note, kwargs

    previous = prior.compare(parent, checked(), reverse=reverse)
    earlier = previous["object_mutation"]
    require(results.keys() == earlier.keys(), "Container population")
    for cid, report in results.items():
        require(
            report["runner_sha256"] == earlier[cid]["runner_sha256"]
            and report["tests"].keys() == earlier[cid]["tests"].keys(),
            "Mismatched parent",
        )
    return dict(**previous, container_alias=results)


def replay(reverse=False, metrics=None):
    from scripts import evaluate_meridian, meridian_inputs, meridian_screen, semantic_inputs

    parent = evaluate_meridian.load()
    sources = chain(meridian_inputs.historical(), semantic_inputs.screened(meridian_screen))
    return dict(
        meridian=evaluate_meridian.pins()["report"], **compare(parent, sources, reverse, metrics)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="Compare slot and field histories")
    mode.add_argument("--trace", action="store_true", help="Show the archive's interruption points")
    mode.add_argument("--examples", action="store_true", help="Show all authored histories")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--measure", action="store_true")
    args = parser.parse_args()
    metrics = dict(cpu_ns=0, peak_bytes=0) if args.measure else None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        if args.demo or args.trace:
            print((demo if args.demo else trace)(args.reverse, metrics))
        else:
            result = (examples if args.examples else replay)(args.reverse, metrics)
            print(json.dumps(result, sort_keys=True, indent=2))
    if metrics is not None:
        print(json.dumps(metrics), file=sys.stderr)


if __name__ == "__main__":
    main()

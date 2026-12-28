"""Prism v1 offline observation, authenticated development join and eight-mode replay."""

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from codeimpact.real_evaluate import require
from scripts import (
    benchmark_prism,
    evaluate_horizon,
)
from scripts import (
    prism_inputs as data,
)
from scripts import (
    prism_metrics as metrics,
)
from scripts.lifecycle_receipt import exclusive, inventory, sha
from scripts.prism_inputs import DATA
from scripts.scope_study import ROOT, checked, digest, serialize

REPORTS = ROOT / "reports"
OUTPUT = {
    k: "prism-" + (k + "-" if k != "report" else "") + "v1.json"
    for k in ("report", "matrix", "summary", "inventory", "sensitivity")
}


def reserve(path, action):
    with path.open("xb") as stream:
        raw = serialize(action())
        stream.write(raw)
    return sha(raw)


def required_files(paths):
    require(all(p.is_file() and not p.is_symlink() for p in paths), "Missing or linked study file")
    return inventory(paths)


def manifest():
    from scripts import prism_screen

    prev = evaluate_horizon.pins()
    evaluate_horizon.seal(prev["freeze"])
    return dict(
        version="prism-v1",
        baseline=prev,
        screen=prism_screen.FREEZE,
        settings=data.semantic_inputs.settings(),
        files=required_files(
            [
                *(DATA / "screen").rglob("*"),
                *(
                    DATA / n
                    for n in (
                        "baseline.json",
                        "historical.json",
                        "RELEASE.md",
                        "CONTRACTS.md",
                        "PLAN.md",
                    )
                ),
            ]
        ),
        implementation=required_files(
            [
                *(ROOT / "scripts").glob("prism_*.py"),
                *(
                    ROOT / "scripts" / p
                    for p in (
                        "benchmark_prism.py",
                        "evaluate_prism.py",
                        "profile_prism.py",
                        "check_prism.py",
                        "verify_horizon.py",
                        "review_horizon.py",
                        "review_atlas.py",
                        "evaluate_horizon.py",
                    )
                ),
                *(ROOT / "src/codeimpact").rglob("*.py"),
                ROOT / "requirements-dev.lock",
            ]
        ),
        arms=data.ARMS,
        frozen=data.FROZEN,
        points=metrics.POINTS,
        pairs=metrics.PAIRS,
        bootstrap=[metrics.stats.SEED, metrics.stats.DRAWS],
        resources=benchmark_prism.ARMS,
        limits=benchmark_prism.LIMITS,
        rotations=len(benchmark_prism.schedule()) - 1,
    )


def pins():
    from scripts.verify_prism import PIN

    return json.loads(checked(DATA, "pins.json", PIN))


def sealed(pin):
    require(serialize(manifest()) == checked(DATA, "freeze.json", pin), "Analytical input drift")


def load():
    expected = pins()
    sealed(expected["freeze"])
    return json.loads(checked(REPORTS, OUTPUT["report"], expected["report"]))


def observe(pin, **mode):
    sealed(pin)
    return dict(
        version="prism-v1",
        freeze=pin,
        review="draft",
        human_review="pending",
        cases=data.prospective(**mode),
    )


def first_observation():
    # A hard stop cannot erase previously completed cases. The top-level
    # reservation stays present even if the reference rejects an input.
    REPORTS.mkdir(exist_ok=True)
    with (REPORTS / "prism-progress.jsonl").open("xb") as file:

        def checkpoint(cid, case):
            file.write(serialize([cid, case]))
            file.flush()

        return observe(digest(DATA / "freeze.json"), journal=checkpoint)


def sensitivities(cases):
    from scripts import prism_screen

    result = {}
    for name, review in prism_screen.label_sets().items():
        require(review.keys() == cases.keys(), "Incomplete reviews")
        group = {}
        for i, c in cases.items():
            require(
                review[i].keys() == c["labels"].keys()
                and (name != "first" or review[i] == c["labels"]),
                "Unmatched draft",
            )
            group[i] = c | dict(labels=review[i])
        result[name] = metrics.totals(group, {i: metrics.matrix(c) for i, c in group.items()})
    return result


def assemble(dev, missing, first):
    fresh = first["cases"]
    require(
        len(dev) == 508 and len(missing) == 1 and not (dev.keys() | missing.keys()) & fresh.keys(),
        "Cohort overlap",
    )
    require(
        first["human_review"] == "pending"
        and first["review"] == "draft"
        and first["version"] == "prism-v1",
        "Changed review state",
    )
    named = {v["repository"].casefold() for v in fresh.values()}
    require(
        len(named) == len(fresh)
        and all(v["repository"].casefold() not in named for v in dev.values()),
        "Repeated repository",
    )
    cases = dev | fresh
    cells = {cid: metrics.matrix(c) for cid, c in sorted(cases.items())}
    report = first | dict(
        previous=evaluate_horizon.pins()["report"],
        cases=cases,
        unavailable=missing,
        fresh=sorted(fresh),
    )
    return dict(
        report=report,
        matrix=cells,
        summary=metrics.summarize(cases, cells, set(fresh)),
        inventory=metrics.inventory(cases, cells),
        sensitivity=sensitivities(fresh) if fresh else {},
    )


def materialize(values, *, prefix=None, write=False, expected=None):
    result = {}
    for k, v in values.items():
        raw = serialize(v)
        result[k] = sha(raw)
        if expected is not None:
            require(expected[k] == result[k], "Changed artifact " + k)
        if write:
            REPORTS.mkdir(exist_ok=True)
            path = REPORTS / (OUTPUT[k] if prefix is None else prefix + k + ".json")
            path.write_bytes(raw)
    return result


def develop(**mode):
    dev, missing = data.development(**mode)
    values = assemble(
        dev,
        missing,
        dict(version="prism-v1", freeze=None, cases={}, review="draft", human_review="pending"),
    )
    return materialize(values, write=True, prefix="prism-development-")


def data_study_keys():
    from scripts import prism_screen

    return prism_screen.label_sets()["first"].keys()


def replay(*, cold=False, reverse=False, record=False, write=False):
    mode = dict(cold=cold, reverse=reverse)
    result = dict(freeze=digest(DATA / "freeze.json"), first=digest(DATA / "fresh-first.json"))
    expected = None if record else pins()
    require(record or all(expected[k] == v for k, v in result.items()), "Reservation changed")
    saved = json.loads(checked(DATA, "fresh-first.json", result["first"]))
    require(
        saved["freeze"] == result["freeze"] and saved["cases"].keys() == data_study_keys(),
        "Incomplete first observation",
    )
    fresh = observe(result["freeze"], **mode)
    require(
        serialize(fresh) == checked(DATA, "fresh-first.json", result["first"]),
        "First prediction drift",
    )
    values = assemble(*data.development(**mode), fresh)
    result.update(materialize(values, write=write, expected=expected))
    if record:
        exclusive(DATA / "pins.json", result)
    else:
        require(result == expected, "Unexpected seal")
    return result


def independent(mode):
    seed, reverse, cold = mode
    flags = [flag for flag, v in (("--reverse", reverse), ("--cold", cold)) if v]
    raw = subprocess.check_output(
        [sys.executable, "-m", "scripts.evaluate_prism", "--verify-only", *flags],
        cwd=ROOT,
        env=dict(os.environ, PYTHONHASHSEED=seed),
        timeout=7200,
    )
    require(json.loads(raw) == pins(), "Independent process drift")
    return dict(seed=seed, reverse=reverse, cold=cold, hashes=json.loads(raw))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    for option in ("development", "freeze", "first", "seal", "verify-only", "fresh", "determinism"):
        group.add_argument("--" + option, action="store_true")
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=2)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--cold", action="store_true")
    args = parser.parse_args()
    mode = dict(reverse=args.reverse, cold=args.cold)
    if args.development:
        print(json.dumps(develop(**mode)))
    elif args.freeze:
        from scripts import prism_screen

        prism_screen.checked()
        print(exclusive(DATA / "freeze.json", manifest()))
    elif args.first:
        require(
            os.environ.get("PYTHONHASHSEED") == "11" and not any(mode.values()),
            "Canonical first mode",
        )
        print(reserve(DATA / "fresh-first.json", first_observation))
    elif args.fresh:
        table = pins()
        require(
            serialize(observe(table["freeze"], **mode))
            == checked(DATA, "fresh-first.json", table["first"]),
            "First prediction drift",
        )
        print(table["first"])
    elif args.determinism:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for output in pool.map(independent, evaluate_horizon.MODES):
                print(json.dumps(output, sort_keys=True), flush=True)
    else:
        print(
            json.dumps(replay(record=args.seal, write=not args.verify_only, **mode), sort_keys=True)
        )


if __name__ == "__main__":
    main()

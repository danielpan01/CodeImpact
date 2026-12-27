"""Replay Horizon v1. Separate exclusive first observation, materialization and audit."""

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product

from codeimpact.real_evaluate import require
from scripts import benchmark_horizon as benchmark
from scripts import (
    evaluate_atlas,
    horizon_screen,
)
from scripts import (
    horizon_inputs as inputs,
)
from scripts import (
    horizon_metrics as metrics,
)
from scripts.horizon_engine import MAX_TESTS, MAX_WORK
from scripts.horizon_inputs import DATA
from scripts.lifecycle_ir import LIMITS
from scripts.lifecycle_receipt import exclusive, inventory, sha
from scripts.scope_study import ROOT, checked, digest, serialize

REPORTS = ROOT / "reports"
OUTPUT = {
    k: "horizon-" + (k + "-" if k != "report" else "") + "v1.json"
    for k in ("report", "matrix", "audit", "summary", "sensitivity")
}
MODES = tuple(product(("11", "73"), (False, True), (False, True)))


def authenticated(root, name, pin):
    return json.loads(checked(root, name, pin))


def reserve(path, action):
    with path.open("xb") as stream:
        result = serialize(action())
        stream.write(result)
    return sha(result)


def manifest():
    for name in (
        "baseline.json",
        "RELEASE.md",
        "CONTRACTS.md",
        "DRIVER.md",
        "driver/contract-v1.json",
        "screen/PROTOCOL.md",
        "screen/TRACE.md",
    ):
        require((DATA / name).is_file(), "Missing Horizon protocol input")
    previous = evaluate_atlas.pins()
    evaluate_atlas.r.seals(previous["freeze"])
    settings, identity = inputs.semantic_inputs.settings()
    frozen = dict(
        version="horizon-v1",
        previous=previous,
        source=horizon_screen.FREEZE,
        files=inventory(
            [
                *(DATA / "screen").rglob("*"),
                *(DATA / "driver").rglob("*"),
                *(ROOT / n for n in inputs.SUPPLEMENT),
            ]
        ),
        implementation=inventory(
            [
                *(ROOT / "scripts").glob("horizon_*.py"),
                *(
                    ROOT / "scripts" / s
                    for s in (
                        "benchmark_horizon.py",
                        "evaluate_horizon.py",
                        "profile_horizon.py",
                        "evaluate_atlas.py",
                        "review_atlas.py",
                        "verify_atlas.py",
                    )
                ),
                *(ROOT / "src/codeimpact").rglob("*.py"),
                ROOT / "requirements-dev.lock",
                *(DATA / n for n in ("baseline.json", "RELEASE.md", "CONTRACTS.md", "DRIVER.md")),
            ]
        ),
        settings=settings,
        identity=identity,
        arms=list(inputs.ARMS),
        references=list(metrics.FROZEN),
        pairs=[list(p) for p in metrics.PAIRS],
        points=[list(p) for p in metrics.POINTS],
        limits=dict(**LIMITS, horizon_tests=MAX_TESTS, horizon_work=MAX_WORK),
        benchmark=list(benchmark.ARMS),
        workload_limits=benchmark.LIMITS,
        rotations=len(benchmark.schedule()) - 1,
        bootstrap=[metrics.prev.SEED, metrics.prev.DRAWS],
    )
    # Keep the failed reservation and prove that no analyzer, settings,
    # labels or selection rules moved in the measurement harness repair.
    attempt = DATA / "attempt-1"
    old = authenticated(
        attempt, "freeze.json", "3df3421fcaef82890b340d632d1ecb9de1cdb9629b20f63f095f4f573c8a407d"
    )
    for path in ("scripts/evaluate_horizon.py", "scripts/horizon_inputs.py"):
        checked(attempt, path.split("/")[-1] + ".txt", old["implementation"][path])
        old["implementation"][path] = frozen["implementation"][path]
    require(serialize(frozen) == serialize(old), "Analytical protocol changed after interruption")
    return dict(**frozen, interrupted=inventory(attempt.rglob("*")))


def seal(pin):
    require(
        serialize(manifest()) == checked(DATA, "freeze.json", pin),
        "Horizon source, engine or protocol drift",
    )


def pins():
    from scripts.verify_horizon import PIN

    return authenticated(DATA, "pins.json", PIN)


def load():
    index = pins()
    seal(index["freeze"])
    return authenticated(REPORTS, OUTPUT["report"], index["report"])


def observe(pin, **mode):
    seal(pin)
    unavailable = {}
    cases = inputs.fresh(unavailable=unavailable, **mode)
    return dict(
        version="horizon-v1",
        review="draft",
        human_review="pending",
        source=horizon_screen.FREEZE,
        freeze=pin,
        cases=cases,
        unavailable=unavailable,
    )


def review_sensitivity(cases, labels):
    out = {}
    for key, group in labels.items():
        require(group.keys() == cases.keys(), "Missing reviewed project")
        by_case = {}
        for cid, actual in cases.items():
            require(group[cid].keys() == actual["labels"].keys(), "Missing definitions in review")
            if key == "first":
                require(group[cid] == actual["labels"], "Different primary draft")
            by_case[cid] = metrics.matrix(actual | dict(labels=group[cid]))
        rows = {}
        for pool, k in metrics.POINTS:
            records = rows.setdefault(pool, {}).setdefault(k, {})
            for arm in ("shipped", "atlas", "source", "combined", "ranking"):
                records[arm] = metrics.combined(
                    [metrics.view(cell, arm, pool, k) for cell in by_case.values()]
                )
        out[key] = rows
    return out


def assemble(dev, first):
    fresh = first["cases"]
    require(
        len(dev) == 483
        and dev.keys().isdisjoint(fresh)
        and first["review"] == "draft"
        and first["human_review"] == "pending"
        and len(fresh) == len({c["repository"].casefold() for c in fresh.values()})
        and not {c["repository"].casefold() for c in dev.values()}
        & {c["repository"].casefold() for c in fresh.values()},
        "Cohort or review drift",
    )
    cases = dev | fresh
    cells = {cid: metrics.matrix(c) for cid, c in sorted(cases.items())}
    report = {k: v for k, v in first.items() if k != "cases"}
    report.update(
        previous=evaluate_atlas.pins()["report"],
        cases=cases,
        fresh=sorted(fresh),
        gates={
            arm: metrics.gate(cases, cells, set(fresh), arm, None) for arm in metrics.CANDIDATES
        },
    )
    drafts = horizon_screen.label_sets()
    for key, group in drafts.items():
        for cid, missing in first["unavailable"].items():
            labels = group.pop(cid)
            require(
                labels.keys() == missing["labels"].keys()
                and (key != "first" or labels == missing["labels"]),
                "Detached unavailable review",
            )
    return dict(
        report=report,
        matrix=cells,
        summary=metrics.summary(cases, set(fresh), cells),
        audit=metrics.audit(cases, cells),
        sensitivity=review_sensitivity(fresh, drafts),
    )


def replay(*, cold=False, reverse=False, record=False, write=False):
    identity = dict(freeze=digest(DATA / "freeze.json"), first=digest(DATA / "fresh-first.json"))
    expected = None if record else pins()
    require(record or all(expected[k] == v for k, v in identity.items()), "First observation drift")
    mode = dict(cold=cold, reverse=reverse)
    fresh = observe(identity["freeze"], **mode)
    require(
        serialize(fresh) == checked(DATA, "fresh-first.json", identity["first"]),
        "Prospective replay changed",
    )
    dev = inputs.development(**mode)
    values = assemble(dev, fresh)
    result = dict(identity)
    for key, value in values.items():
        raw = serialize(value)
        result[key] = sha(raw)
        if expected is not None:
            require(result[key] == expected[key], "Artifact drift " + key)
        if write:
            REPORTS.mkdir(exist_ok=True)
            (REPORTS / OUTPUT[key]).write_bytes(raw)
    if record:
        exclusive(DATA / "pins.json", result)
    else:
        require(expected == result, "Unexpected artifact")
    return result


def run(mode):
    seed, reverse, cold = mode
    args = [flag for flag, used in (("--cold", cold), ("--reverse", reverse)) if used]
    output = subprocess.check_output(
        [sys.executable, "-m", "scripts.evaluate_horizon", "--verify-only", *args],
        env=dict(os.environ, PYTHONHASHSEED=seed),
        cwd=ROOT,
        timeout=7200,
    )
    require(json.loads(output) == pins(), "Process or seed drift")
    return dict(seed=seed, reverse=reverse, cold=cold, hashes=json.loads(output))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    for opt in ("development", "freeze", "first", "seal", "fresh", "verify-only", "determinism"):
        modes.add_argument("--" + opt, action="store_true")
    parser.add_argument("--workers", choices=(1, 2, 3), type=int, default=2)
    parser.add_argument("--cold", action="store_true")
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    mode = dict(cold=args.cold, reverse=args.reverse)
    if args.development:
        cases = inputs.development(**mode)
        REPORTS.mkdir(exist_ok=True)
        cells = {cid: metrics.matrix(c) for cid, c in sorted(cases.items())}
        for kind, value in (
            ("development", cases),
            ("development-summary", metrics.summary(cases, set(), cells)),
            ("development-audit", metrics.audit(cases, cells)),
        ):
            path = REPORTS / ("horizon-" + kind + ".json")
            path.write_bytes(serialize(value))
            print(kind, digest(path))
    elif args.freeze:
        horizon_screen.checked()
        print(exclusive(DATA / "freeze.json", manifest()))
    elif args.first:
        require(
            os.environ.get("PYTHONHASHSEED") == "11" and not args.cold and not args.reverse,
            "Use the canonical first mode",
        )
        print(reserve(DATA / "fresh-first.json", lambda: observe(digest(DATA / "freeze.json"))))
    elif args.fresh:
        index = pins()
        result = observe(index["freeze"], **mode)
        require(
            serialize(result) == checked(DATA, "fresh-first.json", index["first"]),
            "First result drift",
        )
        print(index["first"])
    elif args.determinism:
        with ThreadPoolExecutor(max_workers=args.workers) as workers:
            for result in workers.map(run, MODES):
                print(json.dumps(result, sort_keys=True), flush=True)
    else:
        print(
            json.dumps(replay(record=args.seal, write=not args.verify_only, **mode), sort_keys=True)
        )


if __name__ == "__main__":
    main()

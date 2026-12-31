"""Replay the protected population after cross-file isolation, then join draft labels."""

import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys
import time
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_cross_file_state as cross
from scripts import evaluate_metaclass_flow as metaclass
from scripts import evaluate_protection_resolution as prior
from scripts import (
    lifecycle_engine,
    operation_arms,
    operation_targets,
    phase_manifest,
    protection_resolution,
)
from scripts import proof_obligations as rule
from scripts import review_metrics as metrics
from scripts.scope_study import ROOT, checked, serialize

VERSION = rule.VERSION
DATA = ROOT / "datasets" / VERSION
REPORT = ROOT / "reports/proof-obligations.json"
ARMS = ("isolated", "obligations")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def program():
    files = phase_manifest.closure(ROOT, ["scripts.proof_obligations"])[0]
    require(not any(k.startswith("scripts/evaluate_") for k in files), "Evaluator in method")
    own = [
        "scripts/proof_obligations.py",
        "scripts/proof_obligations_check.py",
        "scripts/evaluate_proof_obligations.py",
        f"datasets/{VERSION}/CONTRACT.md",
    ]
    return dict(
        files={n: digest(phase_manifest.content(ROOT, n)) for n in own},
        method=digest(serialize({k: v["sha256"] for k, v in files.items()})),
    )


def parents():
    protected = json.loads((prior.DATA / "receipt.json").read_bytes())
    signed = json.loads((cross.DATA / "receipt.json").read_bytes())
    before = json.loads(checked(prior.OUTPUT.parent, prior.OUTPUT.name, protected["sha256"]))
    parent = json.loads(checked(cross.OUTPUT.parent, cross.OUTPUT.name, signed["sha256"]))
    require(
        parent["parents"]
        == signed["parents"]
        == before["parents"] | dict(protection=protected["sha256"]),
        "Detached isolation",
    )
    require(parent["cases"].keys() == before["cases"].keys(), "Different populations")
    return before["cases"], parent["cases"], parent["parents"] | dict(isolation=signed["sha256"])


def callers(files, tests):
    """Unambiguous declaration sites, for the inventory only."""
    paths = {}
    found = dict.fromkeys(tests)
    for test in sorted(tests):
        path, _, qual = test.partition("::")
        if path not in files:
            continue
        if path not in paths:
            try:
                paths[path] = ast.parse(files[path])
            except (SyntaxError, ValueError, RecursionError):
                paths[path] = None
        node = paths[path]
        for name in qual.split("."):
            if node is None:
                break
            candidates = [
                x
                for x in node.body
                if type(x) in (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
                and x.name == name
            ]
            node = candidates[0] if len(candidates) == 1 else None
        if type(node) in (ast.FunctionDef, ast.AsyncFunctionDef):
            found[test] = rule.location(node)
    return found


def inspect(base, head, tests):
    source = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for side, files in zip(rule.SIDES, (base, head), strict=True):
            source[side] = dict(sha256=digest(serialize(files)), sites=callers(files, tests))
        source["changes"] = sorted(
            p for p in base.keys() | head.keys() if base.get(p) != head.get(p)
        )
        try:
            # Inventory is descriptive. Only the verified complete replay can authorize a cut.
            marks = operation_targets.align(base, head)
            for side, part in zip(rule.SIDES, marks, strict=True):
                source[side]["operations"] = rule.sites(part)
            source["alignment"] = (
                "recorded"
                if any(source[s]["operations"] for s in rule.SIDES)
                else "no body operation marked"
            )
        except (ValueError, SyntaxError, RecursionError) as exc:
            source["alignment"] = type(exc).__name__
    return source


def first_stop(origin, earlier, row, test, order):
    if test not in order:
        return "already withdrawn"
    if len(origin) != 1:
        return "multiple independent holds"
    if origin[0][:2] != ["lifecycle", "dependencies"] or origin[0][2] not in (
        rule.EXHAUSTED,
        rule.UNMATCHED,
    ):
        return "independent " + origin[0][4]
    if earlier["evidence"] != "conservative":
        return "precise evidence"
    if not row:
        return "no confirmed avoidance"
    if not row["isolated"]:
        return "cross-file isolation open"
    if row["role"] != "protected":
        return "inconsistent prior role"
    return ""


def study(job):
    base, head, inputs, former, levels, tests, isolations, order = job
    source = inspect(base, head, tests)
    decisions = {}
    for test, old in sorted(tests.items()):
        origin = protection_resolution.protections(levels, test)
        require(origin and origin == old["protections"], "Historical decision drift")
        row = isolations.get(test)
        stop = first_stop(origin, old, row, test, order)
        saved = dict(
            protections=origin,
            evidence=old["evidence"],
            obligations=old["obligations"],
            rank=order.index(test) + 1 if test in order else None,
            earlier_rank=old["rank"],
            isolation="unasked" if not row else "confirmed" if row["isolated"] else "open",
        )
        result = dict(withdrawn=False, reason=stop)
        if not stop:
            # Ask each producer independently. Do not duplicate a recorded answer.
            rest = inputs | dict(settings=dict.fromkeys(rule.SIDES))
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", SyntaxWarning)
                try:
                    sealed = operation_arms.study(base, head, rest, (test,))[test]
                    extended = metaclass.ask((base, head, rest, (test,)))[test]
                except Exception as error:
                    result["reason"] = "unavailable proof: " + type(error).__name__
                else:
                    require(sealed == former[test], "Sealed proof drift")
                    claims = dict(sealed=sealed, extended=extended)
                    result = rule.resolve(base, head, inputs, test, levels, claims, row)
        if result["withdrawn"]:
            # The old orchestration also imports evaluation machinery. Keep the
            # replay in this harness and out of the label-blind new method.
            pair = AnalysisRequest(base=dict(files=base), head=dict(files=head))
            extra = {
                s: {p: v for p, v in capture["texts"].items() if not p.endswith(".py")}
                for s, capture in inputs["settings"].items()
            }
            original = lifecycle_engine.proposals(pair, analyze(pair), extra, {test})
            require(
                original[test] == lifecycle_engine.note("dependencies", origin[0][2]),
                "Earlier lifecycle proposal did not repeat",
            )
        decisions[test] = saved | result
    return source, decisions


def replay(workers=1, reverse=False):
    earlier, parent, pins = parents()
    wanted = {cid for cid, case in earlier.items() if case["tests"]}
    with ProcessPoolExecutor(max_workers=workers) if workers > 1 else nullcontext() as pool:
        loading = pool.submit(prior.older) if pool else None
        past, known, one = metaclass.history(wanted, reverse)
        recent, settings, two = metaclass.vantage(wanted, reverse)
        levels, _ = loading.result() if pool else prior.older()
        require((one | two).items() <= pins.items(), "Different archives")
        changes = past | recent
        require(changes.keys() == wanted and levels.keys() == parent.keys(), "Missing sources")
        ids = sorted(wanted, reverse=reverse)
        jobs = (
            (
                c.base,
                c.head,
                c.inputs,
                c.former,
                levels[k],
                earlier[k]["tests"],
                parent[k]["tests"],
                parent[k]["orders"]["isolated"],
            )
            for k in ids
            for c in [changes[k]]
        )
        outputs = dict(zip(ids, (pool.map if pool else map)(study, jobs), strict=True))
    cases = {}
    for cid, case in sorted(parent.items()):
        source, decisions = outputs.get(cid, (None, {}))
        old = case["orders"]["isolated"]
        new = [t for t in old if not decisions.get(t, {}).get("withdrawn")]
        cases[cid] = dict(
            population=case["population"],
            direct=case["direct"],
            source=source,
            tests=decisions,
            orders=dict(isolated=old, obligations=new),
        )
    predictions = digest(serialize(cases))
    frames = metaclass.frames(known) | metaclass.vantage_run.reviews(settings, ROOT)
    return assemble(cases, pins, predictions, frames)


def assemble(cases, pins, predictions, frames):
    totals = {}
    changed = {}
    reasons = Counter()
    for name, draft in [("history", "first"), ("vantage", "first"), ("vantage", "second")]:
        rows = {}
        for cid, case in cases.items():
            if case["population"] != name:
                continue
            frame = frames[cid]
            labels = frame["labels"][draft]
            rows[cid] = dict(
                family=frame["family"],
                stratum=frame["stratum"],
                labels={t: v for t, v in labels.items() if v != "unclassified"},
                direct=case["direct"],
                orders=case["orders"],
                protected=sorted(case["tests"]),
            )
            if draft == "first":
                for t, row in case["tests"].items():
                    reasons[row["reason"]] += 1
                    if row["withdrawn"]:
                        changed.setdefault(cid, {})[t] = dict(
                            family=frame["family"],
                            labels={
                                d: v.get(t, "unclassified") for d, v in frame["labels"].items()
                            },
                            rank=row["rank"],
                            proof=row["confirmation"],
                        )
        table = metrics.validate(dict(version=1, arms=list(ARMS), cases=rows))
        for group, part in metaclass.populations(name, table).items():
            key = group if draft == "first" else group + " second"
            totals[key] = {
                p: {k: {a: metrics.totals(part, a, p, k) for a in ARMS} for k in metrics.CUTS}
                for p in metrics.POOLS
            }
    return dict(
        version=VERSION,
        parents=pins,
        predictions=predictions,
        cases=cases,
        totals=totals,
        withdrawn=changed,
        decisions=dict(reasons),
    )


def receipt(report, code):
    return dict(
        version=VERSION,
        sha256=digest(serialize(report)),
        parents=report["parents"],
        predictions=report["predictions"],
        program=code,
        decisions=report["decisions"],
        withdrawn=report["withdrawn"],
        totals={k: {p: v["all"] for p, v in rows.items()} for k, rows in report["totals"].items()},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=2)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--seed", choices=("11", "73"))
    modes = parser.add_mutually_exclusive_group()
    for key in ("draft", "receipt", "verify"):
        modes.add_argument("--" + key, action="store_true")
    args = parser.parse_args()
    if args.seed and args.seed != os.environ.get("PYTHONHASHSEED"):
        cmd = [sys.executable, "-m", "scripts.evaluate_proof_obligations", *sys.argv[1:]]
        raise SystemExit(
            subprocess.run(
                cmd, env=os.environ | {"PYTHONHASHSEED": args.seed}, check=False
            ).returncode
        )
    seal = DATA / "receipt.json"
    require(args.draft or seal.exists() != args.receipt, "Missing or already sealed receipt")
    start = time.perf_counter()
    code = program()
    report = replay(args.workers, args.reverse)
    require(program() == code, "Method changed during replay")
    result = receipt(report, code)
    if not args.draft:
        if args.receipt:
            with seal.open("x") as f:
                f.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
        require(serialize(json.loads(seal.read_bytes())) == serialize(result), "Receipt drift")
    if not args.verify:
        out = REPORT.with_name("proof-obligations-draft.json") if args.draft else REPORT
        out.write_bytes(serialize(report))
    print(result["decisions"], result["withdrawn"])
    print(
        VERSION,
        os.environ.get("PYTHONHASHSEED"),
        "reverse" if args.reverse else "forward",
        result["sha256"],
        round(time.perf_counter() - start, 1),
        "seconds",
    )


if __name__ == "__main__":
    main()

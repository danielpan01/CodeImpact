"""Replay the withdrawal of tests that only an old runner doubt keeps, and score the result.

python -m scripts.evaluate_protection_resolution [--verify | --receipt | --draft [ID ...]]
    [--seed 11|73] [--reverse] [--workers N]

The parent is the sealed combined order of milestone 98. Only a protected test that this order
selects is asked, and only a withdrawal changes the order. The arm `assumed` is a diagnosis. It
shows what would leave if other test files left captured modules alone, as earlier proofs assume.
Decisions are finished before a label is read. Both populations are development data. Nothing here
changes the shipped analyzer.
"""

import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
import warnings
from collections.abc import Callable, Iterable, Mapping
from concurrent.futures import Executor
from functools import partial
from itertools import product
from typing import Any

from codeimpact.real_evaluate import require
from scripts import evaluate_meridian, operation_arms, phase_manifest, protection_check, vantage_run
from scripts import evaluate_metaclass_flow as metaclass
from scripts import evaluate_operation_reach as reach
from scripts import protection_resolution as resolution
from scripts import review_metrics as m
from scripts.operation_contract import CONFLICT
from scripts.scope_study import ROOT, checked, serialize

Row = dict[str, Any]

VERSION = "protection-resolution-v1"
DATA = ROOT / "datasets" / VERSION
OUTPUT = ROOT / "reports/protection-resolution.json"
DRAFT = ROOT / "reports/protection-resolution-draft.json"
OWN = ("protection_resolution", "protection_check", "protection_check_settings")
ARMS = ("shipped", "parent", "sealed", "metaclass", "resolved", "assumed")
PAIRS = (
    ("metaclass", "resolved"),
    ("sealed", "resolved"),
    ("shipped", "resolved"),
    ("metaclass", "assumed"),
)
KEPT = ("action", "kind", "reason")


# Inputs


def levels(case: Row) -> dict[str, Row]:
    """The decisions of the older studies about one change, without anything else they saved."""
    found: dict[str, Row] = {}
    level = case
    for name in resolution.STUDIES:
        rows: Row = {}
        for key in ("decisions", "lifecycle"):
            # A row that added a test can lack a reason.
            rows[key] = {
                sid: {k: row[k] for k in KEPT if k in row}
                for sid, row in sorted((level.get(key) or {}).items())
            }
        rows["vetoes"] = sorted(level.get("vetoes") or ())
        rows["prior_exclusions"] = sorted(map(list, level.get("prior_exclusions") or ()))
        found[name] = {key: value for key, value in rows.items() if value}
        level = level.get("reference") or {}
    require(not level, "Unknown study level")
    return found


def parents() -> tuple[Row, Row]:
    """The sealed report of milestone 98 and the digests that this study builds on."""
    seal = json.loads((metaclass.DATA / "receipt.json").read_bytes())
    report = json.loads(checked(metaclass.OUTPUT.parent, metaclass.OUTPUT.name, seal["sha256"]))
    require(report["parents"] == seal["parents"], "Milestone 98 names other parents")
    return report, seal["parents"] | dict(metaclass=seal["sha256"])


def older() -> tuple[dict[str, Row], dict[str, list[str]]]:
    """The saved decisions of the older studies and the shipped order of every change."""
    # The parent report lacks the lifecycle decisions of the older changes.
    frozen = m.entire(evaluate_meridian.load()["cases"], ROOT / "datasets/lifecycle-flow-v1")
    seen = phase_manifest.verify(ROOT / vantage_run.PHASE, ROOT)["cases"]
    cases = dict(frozen) | {cid: row["trail"]["meridian"] for cid, row in seen.items()}
    require(len(cases) == len(frozen) + len(seen), "Two changes have one name")
    cases = {cid: levels(case) for cid, case in cases.items()}
    shipped = {cid: row["orders"]["shipped"] for cid, row in (frozen | seen).items()}
    return cases, shipped


# Inference. Nothing in this part receives a label, a project or a case name.


def told(claim: Row | None) -> str:
    """One word for the state of a claim."""
    if claim is None:
        return "not asked"
    if record := claim.get("record"):
        return ("refused " if "refused" in claim else "") + str(record["claim"])
    still = claim.get("open") or []
    if ["paths", CONFLICT] in still:
        return "conflict"
    return "internal" if any(why.startswith("internal ") for _, why in still) else "open"


def confirm(*given: Any, quiet: bool) -> str:
    """The answer of the second implementation. A crash is an answer that keeps the test."""
    try:
        answer = protection_check.check(*given, quiet=quiet)
    except Exception as error:
        return f"undecided: internal {type(error).__name__}"
    if answer is None:
        return "confirmed"
    if type(answer) is not str or not answer.startswith(("refused: ", "undecided: ")):
        return "undecided: internal invalid checker response"
    return answer


def ask(job: tuple[Any, ...]) -> dict[str, Row]:
    """The decisions about the protected tests of one change. May run in a worker."""
    base, head, inputs, given, saved, former = job
    capture = inputs["settings"]
    rest = inputs | dict(settings=dict.fromkeys(resolution.SIDES))  # `study` reads none.

    def late(row: Row) -> set[str]:
        """Names of the open obligations that the earlier proofs do not assume."""
        names = {name for name, state, _ in row["obligations"] if state != "settled"}
        return names.difference(resolution.STANDING)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        screen = resolution.Screen(base, head, capture)
        rows = {}
        for test in sorted(given):
            claims: Row = dict(sealed=former[test], extended=None)
            asked, crash = False, ""
            try:
                row = screen.decide(saved, test, claims)
                if late(row) == {"extended proof"}:
                    # Everything else is settled, so both methods are asked again from the source.
                    asked = True
                    again = operation_arms.study(base, head, rest, (test,))[test]
                    if again != former[test]:
                        again = again | dict(open=[["paths", "another answer than the sealed one"]])
                    fresh = metaclass.ask((base, head, rest, (test,)))[test]
                    claims = dict(sealed=again, extended=fresh)
                    row = screen.decide(saved, test, claims)
            except Exception as error:  # A defect of this study is never a reason to withdraw.
                crash = f"internal {type(error).__name__}"
                row = dict(
                    eligible=False, protections=[], obligations=[["producer", "open", crash]]
                )
            evidence = (base, head, capture, saved, test, claims)
            check = confirm(*evidence, quiet=False) if asked and not crash else None
            trust = confirm(*evidence, quiet=True) if check and not late(row) else None
            if any(
                answer
                and answer.startswith(
                    ("undecided: internal ", "undecided: the check stopped with ")
                )
                for answer in (check, trust)
            ):
                crash = "internal stop of the checker"
            rows[test] = dict(
                claims={name: told(claim) for name, claim in claims.items()},
                protections=row["protections"],
                obligations=row["obligations"],
                eligible=row["eligible"],
                check=check,
                withdrawn=row["eligible"] and check == trust == "confirmed" and not crash,
                assumed=trust,
                attempted=asked,
                crash=crash,
            )
    status, reason = screen.status()
    return {"": dict(status=status, reason=reason), **rows}


def sentence(row: Row) -> str:
    """Why the test leaves or stays."""
    if row["withdrawn"]:
        return "every runner doubt is settled and both methods show that the change is missed"
    if row["eligible"] and row["check"] == "confirmed":
        return f"the diagnostic check did not confirm the withdrawal: {row['assumed']}"
    if row["eligible"]:
        return f"the second implementation does not agree: {row['check']}"
    name, _, detail = next(r for r in row["obligations"] if r[1] != "settled")
    return f"{name}: {detail}"


def predict(
    parent: Mapping[str, Row],
    shipped: Mapping[str, list[str]],
    changes: Mapping[str, Any],
    saved: Mapping[str, Row],
    spread: Callable[..., Iterable[Any]] = map,
) -> dict[str, Row]:
    """Every order of this study. A change without a protected pick keeps its order."""

    def jobs() -> Iterable[tuple[Any, ...]]:
        for cid in changes:
            change, tests = changes[cid], picked(parent[cid], saved[cid])
            former = {sid: change.former[sid] for sid in tests}
            yield cid, change.base, change.head, change.inputs, tests, saved[cid], former

    answers = reach.share(spread, ask, jobs())
    cases = {}
    for cid, case in sorted(parent.items()):
        order, rows = case["orders"]["combined"], dict(answers.get(cid, {}))
        settings = rows.pop("", None)
        tests = {}
        for rank, sid in enumerate(order, 1):
            if sid in rows:
                row = rows.pop(sid)
                more = dict(rank=rank, evidence=case["kinds"].get(sid, ""), reason=sentence(row))
                tests[sid] = row | more
        require(not rows, f"{cid}: an answer about a test that is not selected")
        gone = {sid for sid, row in tests.items() if row["withdrawn"]}
        trusted = {sid for sid, row in tests.items() if row["assumed"] == "confirmed"}
        require(gone <= trusted, f"{cid}: the strict rule withdraws more")
        require(not trusted & set(case["direct"]), f"{cid}: an edited test was withdrawn")
        cases[cid] = dict(
            population=case["population"],
            direct=case["direct"],
            settings=settings,
            orders=dict(
                shipped=shipped[cid],
                parent=case["orders"]["parent"],
                sealed=case["sealed"]["orders"]["combined"],
                metaclass=order,
                resolved=[sid for sid in order if sid not in gone],
                assumed=[sid for sid in order if sid not in trusted],
            ),
            tests=tests,
        )
    return cases


def picked(case: Row, saved: Row) -> list[str]:
    """Unchanged tests that the parent order selects and an older study protects."""
    tests = sorted(set(case["orders"]["combined"]) - set(case["direct"]))
    return [sid for sid in tests if resolution.protections(saved, sid)]


# Judgment. Finished orders meet the labels.


def join(cases: Mapping[str, Row], known: Mapping[str, Row], draft: str) -> m.Table:
    rows = {}
    for cid, case in cases.items():
        labels = known[cid]["labels"][draft]
        rows[cid] = dict(
            family=known[cid]["family"],
            stratum=known[cid]["stratum"],
            labels={sid: v for sid, v in sorted(labels.items()) if v != "unclassified"},
            direct=case["direct"],
            orders=case["orders"],
            protected=sorted(case["tests"]),
        )
    return m.validate(dict(version=1, arms=list(ARMS), cases=rows))


def scores(table: m.Table) -> Row:
    moves: Row = {}
    for left, right in PAIRS:
        for pool, cut in product(m.POOLS, m.CUTS):
            found = m.compare(table, left, right, pool, cut)
            row = dict(totals=found["totals"], cases=found["cases"])
            moves.setdefault(f"{left} to {right}", {}).setdefault(pool, {})[cut] = row
    return dict(
        cases=len(table["cases"]),
        totals={
            pool: {cut: {arm: m.totals(table, arm, pool, cut) for arm in ARMS} for cut in m.CUTS}
            for pool in m.POOLS
        },
        moves=moves,
    )


def effort(cases: Mapping[str, Row]) -> dict[str, int]:
    """How often this study asked, and how it ended. Counts only, so it repeats exactly."""
    rows = [row for case in cases.values() for row in case["tests"].values()]
    asked = [row for row in rows if row["check"] is not None]
    ends = [r["reason"].lower() for r in rows if r["attempted"] and not r["withdrawn"]]
    trusted = [row for row in rows if row["assumed"] is not None]
    return dict(
        changes=sum(bool(case["tests"]) for case in cases.values()),
        tests=len(rows),
        attempts=sum(row["attempted"] for row in rows),
        eligible=sum(row["eligible"] for row in rows),
        checks=len(asked),
        confirmed=sum(row["check"] == "confirmed" for row in asked),
        refused=sum(row["check"] != "confirmed" for row in asked),
        limits=sum("limit" in reason for reason in ends),
        crashes=sum(bool(row["crash"]) for row in rows),
        withdrawn=sum(row["withdrawn"] for row in rows),
        diagnostic_checks=len(trusted),
        diagnostic_confirmed=sum(row["assumed"] == "confirmed" for row in trusted),
    )


def faults(report: Row, known: Mapping[str, Row]) -> dict[str, list[str]]:
    """What must be empty before the method can be recommended."""
    lost, unsupported = [], []
    for cid, case in report["cases"].items():
        for sid, row in case["tests"].items():
            if not row["withdrawn"]:
                continue
            drafts = {labels.get(sid) for labels in known[cid]["labels"].values()}
            if drafts != {"unaffected"}:
                lost.append(f"{cid} {sid}")
            settled = all(state == "settled" for _, state, _ in row["obligations"])
            if not (
                settled
                and row["check"] == row["assumed"] == "confirmed"
                and row["protections"]
                and not row["crash"]
            ):
                unsupported.append(f"{cid} {sid}")
    budgets = [
        f"{name} {pool} {cut}"
        for name, part in report["populations"].items()
        for pool, cuts in part["moves"]["metaclass to resolved"].items()
        for cut, row in cuts.items()
        if row["totals"]["lost"]
    ]
    return {"withdrawn, not unaffected": lost, "unsupported": unsupported, "budgets": budgets}


def assemble(cases: Row, known: Mapping[str, Row], pins: Row) -> Row:
    """Join the labels with finished orders. No order can change from here on."""
    predictions = hashlib.sha256(serialize(cases)).hexdigest()
    found: Row = {}
    for name in (metaclass.HISTORY, metaclass.VANTAGE):
        part = {cid: case for cid, case in cases.items() if case["population"] == name}
        if part:
            table = join(part, known, "first")
            parts = metaclass.populations(name, table)
            found |= {group: scores(rows) for group, rows in parts.items()}
            if name == metaclass.VANTAGE:
                second = scores(join(part, known, "second"))
    for cid, case in cases.items():
        case["discovered"] = sorted(known[cid]["labels"]["first"])
    report = dict(
        version=VERSION,
        parents=pins,
        predictions=predictions,
        cases=cases,
        effort=effort(cases),
        populations=found,
        second=second if metaclass.VANTAGE in found else {},
    )
    return report | dict(faults=faults(report, known))


# Runs


def replay(
    wanted: set[str] | None = None, *, pool: Executor | None = None, reverse: bool = False
) -> Row:
    def later(step: Callable[..., Any], *given: Any) -> Callable[[], Any]:
        """Load two inputs at the same time when there is a worker."""
        return partial(step, *given) if pool is None else pool.submit(step, *given).result

    before, pins = parents()
    parent = {c: r for c, r in before["cases"].items() if wanted is None or c in wanted}
    require(not (wanted or set()) - parent.keys(), "Unknown change")
    held = {cid: guarded(case) for cid, case in parent.items()}
    asked = {cid for cid, tests in held.items() if tests}
    studies = later(older)
    newer = later(metaclass.vantage, asked, reverse)
    past, historical, first = metaclass.history(asked, reverse)
    (saved, shipped), (recent, settings, more) = studies(), newer()
    require(saved.keys() == before["cases"].keys(), "The studies know other changes")
    require(first | more == before["parents"], "Milestone 98 has other parents")
    for cid, case in parent.items():
        require(picked(case, saved[cid]) == held[cid], f"{cid}: another protection")
    changes = {cid: (past | recent)[cid] for cid in sorted(asked, reverse=reverse)}
    cases = predict(parent, shipped, changes, saved, map if pool is None else pool.map)
    known = metaclass.frames(historical) | vantage_run.reviews(settings, ROOT)
    return assemble(cases, known, pins)


def guarded(case: Row) -> list[str]:
    """Unchanged tests that milestone 98 selects and names as protected."""
    return sorted(set(case["protected"]) & set(case["orders"]["combined"]) - set(case["direct"]))


def program() -> Row:
    """Digests of the new files behind a decision and of everything that the method can load."""
    names = [f"scripts/{name}.py" for name in OWN if (ROOT / f"scripts/{name}.py").exists()]
    modules = [name.removesuffix(".py").replace("/", ".") for name in names]
    files = phase_manifest.closure(ROOT, [*modules, "scripts.metaclass_run"])[0]
    own = [*names, "scripts/evaluate_protection_resolution.py", f"datasets/{VERSION}/CONTRACT.md"]
    return dict(
        files={n: hashlib.sha256(phase_manifest.content(ROOT, n)).hexdigest() for n in own},
        method=hashlib.sha256(serialize({n: r["sha256"] for n, r in files.items()})).hexdigest(),
    )


def receipt(report: Row, code: Row) -> Row:
    """What stays in the repository, because `reports/` is ignored."""
    kept = (*m.COUNTS, *m.RATES)
    groups = report["populations"] | {"vantage, second draft": report["second"]}
    return dict(
        version=VERSION,
        sha256=hashlib.sha256(serialize(report)).hexdigest(),
        predictions=report["predictions"],
        parents=report["parents"],
        program=code,
        effort=report["effort"],
        faults=report["faults"],
        withdrawn={
            cid: gone
            for cid, case in report["cases"].items()
            if (gone := [sid for sid, row in case["tests"].items() if row["withdrawn"]])
        },
        totals={
            name: {
                pool: {arm: {key: row[key] for key in kept} for arm, row in cuts["all"].items()}
                for pool, cuts in part["totals"].items()
            }
            for name, part in groups.items()
        },
    )


def show(report: Row) -> None:
    for name, part in report["populations"].items():
        for arm in ARMS:
            row = part["totals"]["unchanged"]["all"][arm]
            print(f"{name}, {arm}:", ", ".join(f"{key} {row[key]}" for key in m.COUNTS))
    for cid, case in report["cases"].items():
        for sid, row in case["tests"].items():
            if row["claims"]["sealed"] == "avoid":
                print("proof:", cid, "leaves" if row["withdrawn"] else "stays", sid, row["reason"])


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="compare and write nothing")
    mode.add_argument("--receipt", action="store_true", help="seal the first complete result")
    mode.add_argument("--draft", nargs="*", metavar="ID", help="all changes without an ID")
    parser.add_argument("--seed", choices=("11", "73"), help="hash seed of the run")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)
    if args.seed and os.environ.get("PYTHONHASHSEED") != args.seed:
        command = [sys.executable, "-m", "scripts.evaluate_protection_resolution"]
        env = os.environ | {"PYTHONHASHSEED": args.seed}
        given = sys.argv[1:] if argv is None else argv
        raise SystemExit(subprocess.run([*command, *given], env=env, check=False).returncode)
    seal, draft, start = DATA / "receipt.json", args.draft is not None, time.perf_counter()
    if not draft:
        fault = (
            "A receipt exists and is never replaced" if args.receipt else "No receipt to compare"
        )
        require(seal.exists() != args.receipt, fault)
    code = program()
    with reach.helpers(args.workers) as pool:
        report = replay(set(args.draft or ()) or None, pool=pool, reverse=args.reverse)
    require(draft or program() == code, "The program changed while it ran")
    raw = serialize(report)
    if draft:
        DRAFT.write_bytes(raw)
    if not args.verify:
        show(report)
    print("effort:", json.dumps(report["effort"]))
    print("faults:", json.dumps(report["faults"], indent=2))
    require(not report["faults"]["unsupported"], "A withdrawal lacks its evidence")
    if not draft:
        record = receipt(report, code)
        if args.receipt:
            with seal.open("x") as file:
                file.write(json.dumps(record, indent=2, sort_keys=True) + "\n")
        kept = json.loads(seal.read_bytes())
        changed = sorted(k for k in record.keys() | kept.keys() if record.get(k) != kept.get(k))
        require(not changed, f"Protection resolution drift in {', '.join(changed)}")
        if not args.verify:
            OUTPUT.write_bytes(raw)
    peak = [
        resource.getrusage(who).ru_maxrss
        for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)
    ]
    unit = 2**20 if sys.platform == "darwin" else 2**10
    # Time and memory differ from run to run, so no report contains them.
    print(
        f"cost: {time.perf_counter() - start:.1f} s with {args.workers} workers,",
        f"peak {peak[0] / unit:.0f} MiB in the main process, {peak[1] / unit:.0f} MiB in a worker",
    )
    print(
        VERSION,
        os.environ.get("PYTHONHASHSEED", "random"),
        "reverse" if args.reverse else "forward",
        "draft" if draft else "sealed",
        hashlib.sha256(raw).hexdigest(),
    )


if __name__ == "__main__":
    main()

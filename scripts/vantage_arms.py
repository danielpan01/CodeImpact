"""Order one change with every comparison arm, given its two snapshots and permitted configuration.

The inherited studies keep labels, identities and cohorts beside a case to authenticate what was
saved. A new change passes neutral values in their place, so no judgment can reach an order. Run
the module to rebuild every order of the pinned reports with the same functions. It stops at the
first difference.

python -m scripts.vantage_arms [--workers N] [--limit N] [--output FOLDER]
"""

import argparse
import ast
import json
import os
import subprocess
import sys
import warnings
from collections import deque
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from functools import partial
from itertools import chain
from pathlib import Path
from queue import SimpleQueue
from types import ModuleType
from typing import Any

from codeimpact import analyzer
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    argument_study,
    atlas_study,
    batch_study,
    case_owner,
    case_owner_check,
    evaluate_case_owner,
    evaluate_constructor_flow,
    evaluate_fixture_runner,
    evaluate_logging_delivery,
    evaluate_meridian,
    helper_study,
    horizon_inputs,
    http_dispatch,
    lifecycle_inputs,
    lifecycle_receipt,
    meridian_inputs,
    meridian_screen,
    package_study,
    prism_events,
    prism_inputs,
    receiver_study,
    saferunner_study,
    scope_study,
    semantic_inputs,
    semantic_study,
    verify_horizon,
    verify_meridian,
    verify_prism,
)
from scripts import evaluate_fixed_budget as budget
from scripts.meridian_contract import OPTIONS
from scripts.scope_study import ROOT, checked, serialize

Record = dict[str, Any]
Files = dict[str, str]
Decide = Callable[[Files, Files, Record], Record]
Check = Callable[[Files, Files, Record], str | None]

SIDES = ("base", "head")
OWNER = evaluate_case_owner.VERSION
CONSTRUCTOR = evaluate_constructor_flow.VERSION
LOGGING = evaluate_logging_delivery.VERSION
PARENT = evaluate_fixture_runner.VERSION
# Meridian names its own projections without a prefix.
LADDER = {arm: arm for arm in meridian_inputs.FROZEN} | {
    "meridian" if arm == "combined" else "meridian_" + arm: arm for arm in OPTIONS
}
REFERENCES = (*LADDER, OWNER, CONSTRUCTOR, LOGGING, PARENT)
OPERATION = "operation-reach-v1"
MODULE = "scripts/vantage_arms.py"
OUTPUT = ROOT / "reports" / "vantage-v1" / "adapter"


# Inputs


def source(case: Record) -> Record:
    """The inference inputs of one saved capture. Everything else in the file stays behind."""
    capture = {k: case[k] for k in ("revisions", "review_data", "license") if k in case}
    return {side: case["inputs"][side]["files"] for side in SIDES} | {"capture": capture or None}


def edited(pair: AnalysisRequest, policy: str) -> dict[str, bool]:
    """Each discovered head definition, true when its own source lines differ from base."""
    texts: dict[str, dict[str, list[str]]] = {}
    for side in SIDES:
        snapshot = getattr(pair, side)
        trees: dict[str, ast.Module] = {}
        found = texts[side] = {}
        for sid in budget.source_inventory(snapshot, policy=policy)["discovered_ids"]:
            path, _, name = sid.partition("::")
            if path not in trees:
                trees[path] = ast.parse(snapshot.files[path])
            span = budget.definition_lines(trees[path], name)
            require(span is not None, "Missing definition " + sid)
            found[sid] = snapshot.files[path].splitlines()[span[0] - 1 : span[1]]
    return {sid: lines != texts["base"].get(sid) for sid, lines in texts["head"].items()}


def extras(change: Record) -> tuple[Record, Record]:
    """Study arguments before Horizon and from Horizon on.

    The studies before Horizon also read the license of a capture. Two archived captures lack it.
    Their configuration entered the ladder with Horizon, as it does here.
    """
    late = {k: change[k] for k in ("capture", "signatures") if change.get(k) is not None}
    return ({} if "license" not in late.get("capture", {"license": ""}) else late), late


# Inherited arms


def ladder(
    pair: AnalysisRequest, change: Record, edits: dict[str, bool], reverse: bool, cold: bool
) -> Record:
    """The unchanged studies in their own order. Each one checks the record of the one before."""
    early, late = extras(change)
    opts, identity = semantic_inputs.settings()
    unlabelled = {sid: dict(label=None, direct_edit=flag) for sid, flag in edits.items()}
    item = ("change", "fresh", pair, unlabelled, change.get("metadata") or {})
    mode = dict(reverse=reverse, cold=cold)
    row = scope_study.evaluate(item, "change", "general", None, opts, identity, **mode)
    shipped, edges = row["shipped"], row["shipped_edges"]
    row = package_study.evaluate(item, row, opts, cold=cold, signatures=early.get("signatures"))
    for study in (batch_study, helper_study, argument_study, receiver_study, semantic_study):
        row = study.evaluate(item, row, opts, cold=cold, **early)
    require(row["production"] == shipped, "Shipped evidence drift")
    row |= dict(kind=None, mechanisms=[], operation=None, delivery=None, production_edges=edges)
    row = lifecycle_inputs.evaluate(item, row, opts, **mode, **early)
    lifecycle_receipt.validate_case(row)
    row = saferunner_study.analyze(item, row, opts, **mode, **early) | dict(reference=row)
    row = atlas_study.project(item, row, early, **mode)
    row = horizon_inputs.project(pair, row, late, **mode)
    row = prism_inputs.project(item, row, late, **mode)
    return meridian_inputs.project(item, row, late, **mode)


def audit(pair: AnalysisRequest, case: Record, change: Record) -> None:
    """Rebuild the recorded evidence of the last three levels with their own verifiers."""
    _, late = extras(change)
    prism = case["reference"]
    verify_horizon.validate(pair, prism["reference"], late)
    verify_prism.validate(pair, prism, late)
    verify_meridian.validate(pair, case, late)


class Trail:
    """Orders, evidence, saved proofs, and a reason for every arm that the change could not get."""

    def __init__(self, tests: Iterable[str]) -> None:
        self.tests = set(tests)
        self.orders: dict[str, list[str]] = {}
        self.evidence: dict[str, dict[str, str]] = {}
        self.unavailable: dict[str, str] = {}
        self.steps: Record = {}

    def add(self, arm: str, order: list[str], evidence: dict[str, str]) -> None:
        require(
            len(order) == len(set(order)) and set(order) == evidence.keys() <= self.tests,
            "Repeated or foreign pick in " + arm,
        )
        self.orders[arm], self.evidence[arm] = order, evidence

    def extend(self, arm: str, parent: str, claims: Iterable[str]) -> None:
        """The later methods append their new tests in stable-ID order."""
        new = sorted(claims)
        kinds = self.evidence[parent] | dict.fromkeys(new, arm)
        self.add(arm, self.orders[parent] + new, kinds)

    def attempt(self, arms: Iterable[str], step: Callable[[], None], needs: str = "") -> None:
        """A failed step leaves its arms without an order. Nothing falls back to another arm."""
        if needs in self.unavailable:
            reason = f"{needs} is unavailable"
        else:
            try:
                return step()
            except Exception as error:  # A defect of one method must not hide the others.
                reason = f"{type(error).__name__}: {error}"[:400]
        for arm in arms:
            self.orders.pop(arm, None)
            self.evidence.pop(arm, None)
            self.unavailable[arm] = reason


def inherited(
    change: Record, reverse: bool = False, cold: bool = False
) -> tuple[AnalysisRequest, Record, Trail]:
    """The shipped order, the Meridian ladder and the four methods after it."""
    pair = AnalysisRequest.model_validate({side: {"files": change[side]} for side in SIDES})
    opts, _ = semantic_inputs.settings()
    edits = edited(pair, opts["policy"])
    trail = Trail(edits)
    direct = sorted(sid for sid, flag in edits.items() if flag)
    facts: Record = dict(tests=sorted(edits), direct=direct, changes=[])
    _, late = extras(change)

    def shipped() -> None:
        report = analyzer.analyze(pair, **opts)
        found = http_dispatch.witnesses(report)
        facts["changes"] = [row.model_dump(mode="json") for row in report.changes]
        order = [row.symbol for row in report.recommendations]
        trail.add("shipped", order, {sid: found[sid]["kind"] for sid in order})

    def study() -> None:
        require(not prism_events.layout(pair), "Competing owners of one module name")
        case = ladder(pair, change, edits, reverse, cold)
        require(
            case["direct"] == direct
            and case["changes"] == facts["changes"]
            and case["orders"]["shipped"] == trail.orders["shipped"]
            and case["categories"]["shipped"] == trail.evidence["shipped"],
            "The studies disagree with the shipped analyzer",
        )
        for arm, saved in LADDER.items():
            trail.add(arm, case["orders"][saved], case["categories"][saved])
        trail.steps["meridian"] = case

    def owner() -> None:
        order, kinds = trail.orders["meridian"], trail.evidence["meridian"]
        claims = trail.steps["meridian"]["reference"]["decisions"]
        result = case_owner.project(pair, order, kinds, claims)
        case_owner_check.verify(pair, order, kinds, claims, result)
        trail.add(OWNER, result["order"], result["categories"])
        trail.steps[OWNER] = dict(checks=result["checks"])

    def current() -> Record:
        """The Meridian case after the ownership check, which never withdrew a historical test."""
        case = trail.steps["meridian"]
        return case | dict(
            orders=case["orders"] | dict(combined=trail.orders[OWNER]),
            categories=case["categories"] | dict(combined=trail.evidence[OWNER]),
        )

    def constructor() -> None:
        methods, claims = evaluate_constructor_flow.apply(pair, current(), late)
        trail.extend(CONSTRUCTOR, OWNER, claims)
        trail.steps[CONSTRUCTOR] = dict(claims=claims, methods=methods)

    def logging() -> None:
        before = trail.steps[CONSTRUCTOR]["claims"]
        prior = dict(retained=trail.orders[OWNER], claims=before, withdrawn=[])
        order, claims, stops = evaluate_logging_delivery.propose(pair, current(), prior, late)
        require(order == trail.orders[CONSTRUCTOR], "Parent order drift")
        trail.extend(LOGGING, CONSTRUCTOR, claims)
        trail.steps[LOGGING] = dict(claims=claims, unsupported=stops)

    def runner() -> None:
        order = trail.orders[LOGGING]
        claims, stops = evaluate_fixture_runner.additions(pair, current(), order, late)
        trail.extend(PARENT, LOGGING, claims)
        trail.steps[PARENT] = dict(claims=claims, unsupported=stops)

    trail.attempt(["shipped"], shipped)
    trail.attempt([arm for arm in LADDER if arm != "shipped"], study, needs="shipped")
    trail.attempt([OWNER], owner, needs="meridian")
    trail.attempt([CONSTRUCTOR], constructor, needs=OWNER)
    trail.attempt([LOGGING], logging, needs=CONSTRUCTOR)
    trail.attempt([PARENT], runner, needs=LOGGING)
    return pair, facts, trail


# New arms


def successors(
    change: Record, facts: Record, trail: Trail, decide: Decide, check: Check, reverse: bool
) -> None:
    """Add the fixed policy arms. `decide(base, head, inputs)` is the only new source of evidence.

    `scripts.operation_arms` names its inputs and the parts of its answer. Every claim that acts
    needs a record that `check` accepts again. The arms that both modules build must be equal.
    Runner configuration travels with the complete tree listing. Texts alone cannot show a file
    that nobody read, and an empty map cannot show that there is none. A new test has to pass the
    candidate filter of the methods before, which leaves out all that an earlier study decided.
    """
    from scripts import operation_arms, policy_study  # Outside the historical proof.

    case, kinds = trail.steps["meridian"], trail.evidence[PARENT]
    capture = change.get("capture")
    settings = {side: operation_arms.captured(change[side], capture, side) for side in SIDES}
    origin: policy_study.Source = {
        "tests": facts["tests"],
        "direct": facts["direct"],
        "order": trail.orders[PARENT],
        "kinds": kinds,
        "protected": policy_study.inherited(case),
        "configured": None not in settings.values() and policy_study.complete(capture or {}),
    }
    known = meridian_inputs.inputs(case["reference"], extras(change)[1])
    gone = {*origin["tests"]} - {*evaluate_constructor_flow.candidates(*known, case)}
    gone |= {*trail.orders["meridian"]} - {*trail.orders[OWNER]}
    gone |= {*policy_study.excluded(case, origin["order"])}
    inputs = dict(
        tests=origin["tests"],
        direct=origin["direct"],
        parent=origin["order"],
        evidence=kinds,
        protected=origin["protected"],
        withdrawn=sorted(gone.difference(origin["order"], origin["direct"])),
        settings=settings,
    )
    base, head = (dict(sorted(change[side].items(), reverse=reverse)) for side in SIDES)
    answer = json.loads(serialize(decide(base, head, json.loads(serialize(inputs)))))
    raw = serialize(dict(version=1, cases=dict(change=answer["facts"])))
    fact = policy_study.read_facts(raw, dict(change=origin))["change"]
    records = {(row["claim"], row["test"]): row for row in answer["records"]}
    require(len(records) == len(answer["records"]), "Repeated operation record")
    for kind in policy_study.KINDS:
        for sid, tier in fact[kind].items():
            found = records.get((kind, sid), {}).get("tier")
            require(found == tier, f"No {tier} {kind} record for {sid}")
    for row in records.values():
        problem = check(base, head, row)
        require(problem is None, f"The checker refuses {row['test']}: {problem}")
    for arm, rule in policy_study.POLICIES.items():
        if arm != "parent":
            order = policy_study.arrange(origin, fact, rule)
            require(answer["orders"].get(arm, order) == order, f"Two orders for {arm}")
            new = {sid: fact["reach"][sid] + " reach" for sid in order if sid not in kinds}
            trail.add(arm, order, {sid: (kinds | new)[sid] for sid in order})
    trail.steps[OPERATION] = answer | dict(facts=fact, source=origin, withdrawn=inputs["withdrawn"])


def apply(
    change: Record, decide: Decide, check: Check, reverse: bool = False, cold: bool = False
) -> Record:
    """Every arm of one change, with the evidence, stops and audit behind it."""
    from scripts import policy_study

    pair, facts, trail = inherited(change, reverse, cold)
    arms = [arm for arm in policy_study.POLICIES if arm != "parent"]
    step = partial(successors, change, facts, trail, decide, check, reverse)
    trail.attempt(arms, step, needs=PARENT)
    case, verdict = trail.steps.get("meridian"), "unavailable"
    if case:
        try:
            audit(pair, case, change)
            verdict = "passed"
        except Exception as error:
            verdict = f"{type(error).__name__}: {error}"[:400]
    return facts | dict(
        protected=policy_study.inherited(case) if case else [],
        orders=trail.orders,
        evidence=trail.evidence,
        unavailable=trail.unavailable,
        audit=verdict,
        trail=trail.steps,
    )


# Worker processes


def serve(answer: Callable[[Record], Any]) -> None:
    """Answer JSON lines. Each answer names the repository files that this process has read.

    Python also looks for the file name of a source that does not parse. Most of them are not here.
    """
    from scripts.phase_manifest import loaded

    opened = set()

    def watch(event: str, given: tuple[Any, ...]) -> None:
        if event == "open" and isinstance(given[0], str | bytes | os.PathLike):
            opened.add(os.path.abspath(os.fsdecode(given[0])))

    warnings.simplefilter("ignore", SyntaxWarning)
    sys.addaudithook(watch)
    for line in sys.stdin:
        value = answer(json.loads(line))
        read = {Path(name) for name in opened if Path(name).is_relative_to(ROOT)}
        read = {p.relative_to(ROOT) for p in read if p.is_file() and p.suffix != ".pyc"}
        used = {p.as_posix() for p in read if p.parts[0] != ".venv"}
        reply = dict(value=value, used=sorted(used | loaded(ROOT)))
        print(serialize(reply).decode(), end="", flush=True)


class Workers:
    """One or two child processes. Answers arrive in the order of the tasks."""

    def __init__(self, count: int, *command: str, seed: str = "11") -> None:
        require(count in (1, 2), "Use one or two workers")
        self.used: set[str] = set()
        self.idle: SimpleQueue[subprocess.Popen[bytes]] = SimpleQueue()
        self.children = [
            subprocess.Popen(
                [sys.executable, "-m", *command],
                cwd=ROOT,
                env=os.environ | {"PYTHONHASHSEED": seed},
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
            )
            for _ in range(count)
        ]
        for child in self.children:
            self.idle.put(child)
        self.pool = ThreadPoolExecutor(count)

    def ask(self, task: Any) -> Any:
        child = self.idle.get()
        try:
            assert child.stdin and child.stdout
            child.stdin.write(serialize(task))
            child.stdin.flush()
            line = child.stdout.readline()
            require(line.endswith(b"\n"), "A worker stopped before it answered")
            reply = json.loads(line)
            self.used.update(reply["used"])
            return reply["value"]
        finally:
            self.idle.put(child)

    def map(self, tasks: Iterable[Any]) -> Iterator[Any]:
        """Hold a few tasks at a time, because one change can be megabytes of source."""
        waiting: deque[Future[Any]] = deque()
        for task in tasks:
            waiting.append(self.pool.submit(self.ask, task))
            if len(waiting) > 2 * len(self.children):
                yield waiting.popleft().result()
        while waiting:
            yield waiting.popleft().result()

    def __enter__(self) -> "Workers":
        return self

    def __exit__(self, *_: object) -> None:
        for child in self.children:
            child.kill()
        self.pool.shutdown(cancel_futures=True)
        for child in self.children:
            child.communicate()


# Historical proof


def comparable(facts: Record, trail: Trail) -> Record:
    """What a rebuilt change shares with the pinned reports, except for its trail of parents."""
    case = trail.steps.get("meridian", {})
    return facts | dict(
        orders=trail.orders,
        evidence=trail.evidence,
        study={key: case.get(key) for key in meridian_inputs.RESULT},
        checks=sorted(trail.steps.get(OWNER, {}).get("checks", [])),
        steps={arm: trail.steps.get(arm) for arm in (CONSTRUCTOR, LOGGING, PARENT)},
        unavailable=trail.unavailable,
    )


def rebuilt(change: Record) -> Record:
    _, facts, trail = inherited(change)
    return comparable(facts, trail)


def recorded() -> Iterator[tuple[str, Record, Record | None]]:
    """Every historical change, its inputs, and what the pinned reports say about it.

    One change has no record. Two files own the same module name, so every method refused it.
    The captures of the last panel also go through the reader for new ones.
    """
    frozen = evaluate_meridian.load()
    delivery, flow, _ = evaluate_fixture_runner.baseline()
    pin = json.loads((evaluate_fixture_runner.DATA / "receipt.json").read_bytes())["sha256"]
    saved = evaluate_fixture_runner.OUTPUT
    last = json.loads(checked(saved.parent, saved.name, pin))
    # The ownership study kept every historical order. Its receipt lists the tests it checked.
    owners = json.loads(evaluate_case_owner.PIN.read_bytes())["checked"]
    seen = set()
    items = chain(meridian_inputs.historical(), semantic_inputs.screened(meridian_screen))
    for (cid, _, pair, _, metadata), _, extra in items:
        change = {side: dict(getattr(pair, side).files) for side in SIDES} | extra
        capture = meridian_screen.DATA / f"{cid}.json"
        if capture.exists():
            require(source(json.loads(capture.read_bytes())) == change, f"{cid}: other inputs")
        change |= dict(metadata=metadata)
        seen.add(cid)
        if cid in frozen["unavailable"]:
            yield cid, change, None
            continue
        case = frozen["cases"][cid]
        orders = {arm: case["orders"][name] for arm, name in LADDER.items()}
        evidence = {arm: case["categories"][name] for arm, name in LADDER.items()}
        orders[OWNER], evidence[OWNER] = orders["meridian"], evidence["meridian"]
        steps, before = {}, OWNER
        for arm, report, stops in (
            (CONSTRUCTOR, flow, "methods"),
            (LOGGING, delivery, "unsupported"),
            (PARENT, last, "unsupported"),
        ):
            row = report["cases"][cid]
            require(row["retained"] == orders[before] and not row["withdrawn"], "Detached parent")
            new = sorted(row["claims"])
            orders[arm] = orders[before] + new
            evidence[arm] = evidence[before] | dict.fromkeys(new, arm)
            steps[arm] = {key: row[key] for key in ("claims", stops)}
            before = arm
        expected = dict(
            tests=sorted(case["labels"]),
            direct=case["direct"],
            changes=case["changes"],
            orders=orders,
            evidence=evidence,
            study={key: case[key] for key in meridian_inputs.RESULT},
            checks=sorted(owners.get(cid, [])),
            steps=steps,
            unavailable={},
        )
        yield cid, change, expected
    require(seen == frozen["cases"].keys() | frozen["unavailable"].keys(), "Missing change")


def difference(expected: Any, actual: Any, where: str = "") -> str:
    """The first place where two JSON values differ, or an empty text."""
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key in sorted(expected.keys() | actual.keys()):
            if key not in expected or key not in actual:
                return f"{where}/{key}: only {'found' if key in actual else 'expected'}"
            if found := difference(expected[key], actual[key], f"{where}/{key}"):
                return found
        return ""
    if isinstance(expected, list) and isinstance(actual, list):
        for rank, pair in enumerate(zip(expected, actual, strict=False), 1):
            if found := difference(*pair, f"{where}/{rank}"):
                return found
        if len(expected) != len(actual):
            return f"{where}: {len(expected)} entries became {len(actual)}"
        return ""
    return "" if expected == actual else f"{where}: {expected!r} became {actual!r}"[:400]


def legacy() -> Record:
    """Pins of all that an inherited order can depend on. The functions for new arms stay out."""
    from scripts.phase_manifest import closure

    modules = [value for value in globals().values() if isinstance(value, ModuleType)]
    names = [m.__name__ for m in modules if m.__name__.startswith(("codeimpact", "scripts"))]
    tree = ast.parse(Path(__file__).read_bytes())
    tree.body = [n for n in tree.body if getattr(n, "name", "") not in ("successors", "apply")]
    return closure(ROOT, names)[0] | {MODULE: dict(syntax=canonical_hash(ast.dump(tree)))}


def proved(path: Path) -> Record:
    """Read a finished proof. It speaks only for the files that it was made with."""
    from scripts.phase_manifest import inventory

    receipt: Record = json.loads(path.read_bytes())
    require(
        not receipt["missing"]
        and receipt["modules"] == json.loads(serialize(legacy()))
        and receipt["data"] == inventory(ROOT, receipt["data"])["files"],
        "The adapter proof is unfinished or belongs to other files",
    )
    return receipt


def prove(output: Path, workers: int, limit: int | None = None) -> Record:
    """Compare every historical change. A later call with the same files continues the journal."""
    from scripts.phase_manifest import inventory

    modules = legacy()
    output.mkdir(parents=True, exist_ok=True)
    journal = output / f"proof-{canonical_hash(modules)[:16]}.jsonl"
    done: Record = {}
    used: set[str] = set()
    if journal.exists():
        for line in journal.read_bytes().splitlines():
            cid, value, files = json.loads(line)
            require(cid not in done, "Repeated change in the journal")
            done[cid] = value
            used.update(files)
    pins: Record = {}
    refused = []
    pending: deque[tuple[str, Record | None]] = deque()

    def tasks() -> Iterator[Record]:
        room = limit
        for cid, change, expected in recorded():
            pins[cid] = canonical_hash(expected)
            if expected is None:
                refused.append(cid)
            if cid in done:
                require(done[cid] == pins[cid], f"{cid}: the pinned reports changed")
            elif room is None or room > 0:
                room = room and room - 1
                pending.append((cid, json.loads(serialize(expected))))
                yield change

    with Workers(workers, "scripts.vantage_arms", "--serve") as pool, journal.open("ab") as log:
        for actual in pool.map(tasks()):
            cid, expected = pending.popleft()
            found = (
                difference(sorted(REFERENCES), sorted(actual["unavailable"]))
                if expected is None
                else difference(expected, actual)
            )
            require(not found, f"{cid}{found}")
            done[cid] = pins[cid]
            log.write(serialize([cid, done[cid], sorted(pool.used - used)]))
            log.flush()
            os.fsync(log.fileno())
            used |= pool.used
            if len(done) % 40 == 0:
                print(f"{len(done)} changes match", flush=True)
    require(legacy() == modules, "A module changed during the proof")
    data = used - modules.keys() - {"scripts/phase_manifest.py"}
    receipt = dict(
        version=1,
        meridian=evaluate_meridian.pins()["report"],
        parent=json.loads((evaluate_fixture_runner.DATA / "receipt.json").read_bytes())["sha256"],
        arms=list(REFERENCES),
        matched=len(done.keys() - set(refused)),
        refused=refused,
        missing=sorted(pins.keys() - done.keys()),
        records=canonical_hash(done),
        modules=modules,
        data=inventory(ROOT, data)["files"],
    )
    if not receipt["missing"]:
        (output / "adapter.json").write_bytes(serialize(receipt))
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    parser.add_argument("--limit", type=int, help="compare at most this many further changes")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--serve", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.serve:
        return serve(rebuilt)
    warnings.simplefilter("ignore", SyntaxWarning)
    receipt = prove(args.output, args.workers, args.limit)
    print(f"{receipt['matched']} changes match in {len(receipt['arms'])} arms")
    print(f"Refused as before: {', '.join(receipt['refused'])}")
    if receipt["missing"]:
        raise SystemExit(f"{len(receipt['missing'])} changes are not compared yet")


if __name__ == "__main__":
    main()

"""Compare both proofs with the authored scenarios. Offline, opt-in, no part of any inference.

    python -m scripts.scenario_run --smoke                  a few hundred scenarios, 30 seconds
    python -m scripts.scenario_run --prepare                write the list for the full run
    python -m scripts.scenario_run --full --part producer   ask for the proofs, save the records
    python -m scripts.scenario_run --full --part checkers   check the records that were saved
    python -m scripts.scenario_run --full --cases 1000      both parts for an even sample
    python -m scripts.scenario_run --show access '{"access": "direct", "site": "body"}'

A full run works in shards. The same command goes on where a stopped run ended.

`generated` counts the scenarios that were written, `unique` those whose normalized event records
differ. Every unique scenario ends in one status:

* supported: the producer gave a proof and the independent checker accepted its record
* rejected: the producer proved neither claim
* unverified: a checker refused the record or was not asked yet, or the case ended in a crash
* timed out: the case reached its time limit
* not run: left over when the campaign reached a limit

A violation is a claim that the scenario model rules out, whatever a checker says about it. An
abstention is never one. A claim that is true but that the contract does not grant is listed on
its own, and so are the answers of the checkers.

A full run also tests the avoidance checker. Every scenario that is not avoided gets a complete but
false avoidance record. The checker has to refuse it, and the report lists each one that it accepts.
"""

from __future__ import annotations

import argparse
import ast
import dataclasses
import difflib
import hashlib
import json
import os
import re
import resource
import signal
import subprocess
import sys
import time
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Iterator
from itertools import chain
from pathlib import Path
from typing import Any, NamedTuple

from scripts import scenario_model as model

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
STATUSES = ("supported", "rejected", "unverified", "timed out", "not run")
PRODUCER = ("operation_harness", "operation_bypass", "operation_record")
CHECKERS = ("reach_check", "avoid_check")
CASE_SECONDS = 10.0
SHARD_CASES = 1000
SHARD_CPU_SECONDS = 1200
MEMORY_BYTES = 1536 * 1024 * 1024
WORKERS = 2
FULL_SECONDS = 1200.0
SMOKE_SECONDS = 24.0
SMOKE_STEP = 251
FULL_CASES = 60_000
SPARE = "\n\ndef spare_part():\n    return {}\n"


class Late(BaseException):
    """The time limit of one case. No `except Exception` can swallow it."""


class Changed(Exception):
    """Somebody edited the program under test, so its answers do not belong together."""


class Tools(NamedTuple):
    """The parts under test. The tests replace them with stubs."""

    worlds: Callable[..., Any]
    prove: Callable[..., Any]
    clear: Callable[..., Any]
    reach: Callable[..., Any]
    avoid: Callable[..., Any]
    check_reach: Callable[..., str | None]
    check_avoid: Callable[..., str | None]


class Row(NamedTuple):
    """What the producer said about one scenario. There is one record for every claim."""

    status: str
    claims: tuple[str, ...] = ()
    reasons: tuple[str, ...] = ()
    violations: tuple[dict[str, Any], ...] = ()
    beyond: str = ""
    records: tuple[dict[str, Any], ...] = ()
    forged: dict[str, Any] | None = None  # a false avoidance record for the checker


class Answers(NamedTuple):
    """What the checkers said: one text for every claim, and one about the false record."""

    claims: tuple[str, ...] = ()
    forged: str = ""


def absent(*_: Any) -> Any:
    raise RuntimeError("this part of the campaign does not use the program")


def load(part: str = "both", attempts: int = 20) -> Tools:
    """The programs that a part needs. An import can fail while somebody saves a file."""
    made, checks = (absent,) * 5, (absent, absent)
    for attempt in range(attempts):
        try:
            if part != "checkers":
                from scripts.operation_bypass import clear
                from scripts.operation_harness import prove, worlds
                from scripts.operation_record import avoid, reach

                made = worlds, prove, clear, reach, avoid
            if part != "producer":
                from scripts import avoid_check, reach_check

                checks = reach_check.check, avoid_check.check
            break
        except (ImportError, SyntaxError, AttributeError, NameError):
            if attempt == attempts - 1:
                raise
            time.sleep(1.5)
    return Tools(*made, *checks)


def digest(snapshot: dict[str, str]) -> str:
    text = json.dumps(snapshot, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def modules(*names: str) -> list[Path]:
    """The files of this folder that these modules import, directly or through each other."""
    found: dict[str, Path] = {}
    waiting = list(names)
    while waiting:
        name = waiting.pop()
        path = ROOT / "scripts" / f"{name}.py"
        if name in found or not path.exists():
            continue
        found[name] = path
        for node in ast.walk(ast.parse(path.read_bytes())):
            if isinstance(node, ast.ImportFrom):
                source = ("scripts." if node.level else "") + (node.module or "")
                parts = source.strip(".").split(".")
                if parts == ["scripts"]:
                    waiting += [item.name for item in node.names]
                elif parts[0] == "scripts":
                    waiting.append(parts[1])
            elif isinstance(node, ast.Import):
                dotted = (item.name.split(".") for item in node.names)
                waiting += [parts[1] for parts in dotted if parts[0] == "scripts" and parts[1:]]
    return sorted(found.values())


def version(*names: str, alone: str = "") -> str:
    """Digest of these modules with everything that they import, and of one file on its own."""
    files = modules(*names) + ([ROOT / "scripts" / f"{alone}.py"] if alone else [])
    parts = (f"{p.name}:{hashlib.sha256(p.read_bytes()).hexdigest()}" for p in files)
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()[:16]


# One scenario


def faults(case: model.Written, record: dict[str, Any]) -> Iterator[tuple[str, str]]:
    """Every way in which a reach record goes beyond the expected outcome."""
    outcome, tier, row = case.expected.outcome, record["tier"], record["row"]
    if outcome in {"avoided", "undecided"}:
        yield f"reach claimed, expected {outcome}", tier
        return
    if row >= len(case.expected.rows) or case.expected.rows[row] == "undecided":
        yield "reach claimed for the wrong row", str(row)
        return
    needs, listed = case.expected.needs[row], record["assumptions"]
    if "skip" in needs and not any(k == "collection" and "skip" in what for k, what in listed):
        yield "an assumption is not listed", "undecided skip condition"
    steps, order = dict(case.expected.steps[row]), model.OUTCOMES.index
    features = max(steps, key=len)
    kinds = {"dependency", "external"}
    given = [re.findall(r"\w+", what) for kind, what in listed if kind in kinds]
    told = tuple(f for f in features if any(f[1] in {"*", *words} for words in given))
    best = min(order(level) for names, level in steps.items() if {*names} <= {*told})
    if tier == "confirmed" and case.expected.rows[row] == "conditional":
        yield "conditional reach claimed as confirmed", ""
    elif best > order(tier):
        yield "the listed assumptions do not carry the claim", f"{features}, listed {told}"
    for side in model.SIDES:
        lines = {spot for site in case.expected.first[row] for spot in case.where[side][site]}
        for arrival in record[side]["arrivals"]:
            path, span = arrival["symbol"].partition("::")[0], arrival["span"]
            if not any(path == p and span[0] <= n <= span[2] for p, n in lines):
                yield "wrong edit named", f"{side} {arrival['kind']} {path}:{span}"


def forge(case: model.Written, tools: Tools) -> dict[str, Any] | None:
    """A complete avoidance record for a scenario that is not avoided. It has to be refused.

    The producer describes a twin whose only change is in an unused function. The record then
    names the real pair, with the changed startup statements from the producer's own attempt.
    """
    test, sources = f"{case.path}::{case.qual}", (digest(case.base), digest(case.head))
    real = tools.clear(tools.worlds(case.base, case.head), case.path, case.qual)
    if not real.failed:
        return None
    own = tools.avoid(sources, test, dataclasses.replace(real, failed={}))
    record, assumed = dict(own), {tuple(item) for item in own["assumptions"]}
    path = min(path for places in case.where["base"].values() for path, _ in places)
    for side, text in (("base", case.base), ("head", case.head)):
        if path not in text:
            return None
        twins = ({**text, path: text[path] + SPARE.format(number)} for number in (1, 2))
        verdict = tools.clear(tools.worlds(*twins), case.path, case.qual)
        if verdict.failed:
            return None  # nobody can describe this run
        twin = tools.avoid(sources, test, verdict)
        assumed |= {tuple(item) for item in twin["assumptions"]}
        record[side] = {**twin[side], "inert": own[side]["inert"]}
        record["tier"] = twin["tier"]
    return json.loads(json.dumps({**record, "assumptions": sorted(assumed)}))


def produce(case: model.Written, tools: Tools, forging: bool = False) -> Row:
    """Ask for both proofs and compare them with the expected outcome."""
    expected = case.expected
    test, sources = f"{case.path}::{case.qual}", (digest(case.base), digest(case.head))
    pair = tools.worlds(case.base, case.head)
    proof, reason = tools.prove(pair, case.path, case.qual)
    verdict = tools.clear(pair, case.path, case.qual)
    claims, reasons, found, records = [], [], [], []
    beyond = ""
    if proof is None:
        reasons.append(f"reach: {reason}")
    else:
        record = tools.reach(sources, test, proof)
        claims.append(record["tier"])
        records.append(record)
        found += [{"kind": kind, "detail": detail} for kind, detail in faults(case, record)]
    if verdict.failed:
        reasons += [f"{name}: {why}" for name, why in list(verdict.failed.items())[:1]]
    else:
        claims.append("avoided")
        records.append(tools.avoid(sources, test, verdict))
        if expected.outcome != "avoided":
            kind = f"avoidance claimed, expected {expected.outcome}"
            found.append({"kind": kind, "detail": ""})
        beyond = expected.beyond
    kept = tuple(json.loads(json.dumps(record)) for record in records)
    status = "claimed" if claims else "rejected"
    false = forge(case, tools) if forging and expected.outcome != "avoided" else None
    return Row(status, tuple(claims), tuple(reasons), tuple(found), beyond, kept, false)


def verify(case: model.Written, row: Row, tools: Tools) -> Answers:
    """The checkers see the two snapshots and one record, nothing else."""
    answers, forged = [], ""
    for claim, record in zip(row.claims, row.records, strict=True):
        check = tools.check_avoid if claim == "avoided" else tools.check_reach
        answers.append(check(case.base, case.head, record) or "accepted")
    if row.forged:
        forged = tools.check_avoid(case.base, case.head, row.forged) or "accepted"
    return Answers(tuple(answers), forged)


def limited(action: Callable[[], Any], seconds: float) -> tuple[Any, str]:
    """A result under a time limit. A crash is an answer, not the end of the campaign."""

    def late(*_: Any) -> None:
        raise Late

    signal.signal(signal.SIGALRM, late)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        return action(), ""
    except Late:
        return None, "time limit"
    except Exception as error:
        return None, f"crash {type(error).__name__}: {error}"[:200]
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


def ask(case: model.Written, tools: Tools, seconds: float, forging: bool = False) -> Row:
    """The producer's part for one scenario."""
    row, trouble = limited(lambda: produce(case, tools, forging), seconds)
    late = trouble == "time limit"
    return row or Row("timed out" if late else "crashed", (), (trouble,))


def check(case: model.Written, row: Row, tools: Tools, seconds: float) -> Answers:
    """The checkers' part for one scenario."""
    answers, trouble = limited(lambda: verify(case, row, tools), seconds)
    return answers or Answers((trouble,) * len(row.claims), trouble if row.forged else "")


def final(row: Row, answers: Answers | None) -> str:
    """The status after both parts. Without an answer a claim stays unverified."""
    if row.status not in {"claimed", "crashed"}:
        return row.status
    said = {*answers.claims} if answers else set()
    if "time limit" in said:
        return "timed out"
    return "supported" if said == {"accepted"} else "unverified"


# Which scenarios


def values(scenario: model.Scenario) -> Iterator[tuple[str, str]]:
    """The grammar values in a scenario. A list counts for each of its parts."""
    marks = {"before": " | ", "site": "+", "rows": ", "}
    for name, value in scenario.choice:
        for part in value.split(marks[name]) if name in marks else [value]:
            yield name, part


class Counts:
    """What was generated, per family, while duplicates are dropped."""

    def __init__(self) -> None:
        self.excluded: Counter[str] = Counter()
        self.generated: Counter[str] = Counter()
        self.unique: Counter[str] = Counter()
        self.seen: set[str] = set()

    def keep(
        self, scenarios: Iterable[model.Scenario]
    ) -> Iterator[tuple[model.Scenario, model.Expected]]:
        """The scenarios whose records are new, with what is expected of them."""
        for scenario in scenarios:
            try:
                expected = model.expected(scenario)
            except model.Infeasible:
                self.excluded[scenario.family] += 1
                continue
            self.generated[scenario.family] += 1
            if expected.key not in self.seen:
                self.seen.add(expected.key)
                self.unique[scenario.family] += 1
                yield scenario, expected

    def table(self) -> dict[str, dict[str, int]]:
        return {
            name: {"generated": self.generated[name], "unique": self.unique[name]}
            for name in sorted(self.generated)
        }


def smoke_set(counts: Counts) -> Iterator[model.Scenario]:
    """Every value of the general grammar, a thin cut of the triples, every value of a family."""
    for scenario, _ in counts.keep(chain(model.each_value(), model.targeted(SMOKE_STEP))):
        yield scenario
    shown: set[tuple[str, str, str]] = set()
    for scenario in model.exhaustive():
        found = {(scenario.family, *value) for value in values(scenario)}
        if found <= shown:
            continue
        for kept, _ in counts.keep([scenario]):
            shown |= found
            yield kept


def full_set(folder: Path) -> dict[str, Any]:
    """Every unique scenario in the order of its digest, written once per version of the model.

    Digests are as good as random, so every shard is an even sample of all families.
    """
    target = folder / "scenarios.json"
    if target.exists():
        return json.loads(target.read_text())
    counts, pairs = Counts(), model.Pairs()
    stream = chain(model.exhaustive(), model.targeted(), model.pairwise(pairs))
    rows = sorted(
        (found.key, scenario.family, dict(scenario.choice), found.outcome)
        for scenario, found in counts.keep(stream)
    )
    result = {
        "families": counts.table(),
        "pairs": {
            "total": pairs.total,
            "excluded": len(pairs.excluded),
            "open": sum(map(len, pairs.open.values())),
        },
        "rows": rows,
    }
    save(target, result)
    return result


def save(path: Path, value: Any) -> None:
    """Replace a file in one step, so that a stopped run never leaves half of one."""
    path.parent.mkdir(parents=True, exist_ok=True)
    spare = path.with_suffix(f".{os.getpid()}.tmp")
    spare.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1) + "\n")
    spare.replace(path)


# Shards. Each one is a process of its own that reads and writes JSON.


class Campaign(NamedTuple):
    """Where a run keeps its files: one folder per version of the model, producer and checkers."""

    scenarios: Path
    claims: Path
    answers: Path


def campaign(part: str) -> Campaign:
    """The folders of the present versions. The checkers follow the last run of the producer."""
    top = REPORTS / "scenario_campaign"
    scenarios = top / version("scenario_model")
    claims = scenarios / version(*PRODUCER, alone="scenario_run")
    if part == "checkers":
        known = json.loads((top / "latest.json").read_text())
        if known["model"] != scenarios.name:
            raise Changed("the scenario model changed since the producer ran")
        claims = scenarios / known["producer"]
    return Campaign(scenarios, claims, claims / version(*CHECKERS))


def rebuild(family: str, choice: dict[str, str]) -> model.Written:
    return model.write(model.Scenario(family, tuple(sorted(choice.items()))))


def shard(files: Campaign, part: str, number: int, cases: int, seconds: float) -> int:
    """Run one shard of one part in this process."""
    rows = full_set(files.scenarios)["rows"][:cases][number * SHARD_CASES :][:SHARD_CASES]
    names = PRODUCER if part == "producer" else CHECKERS
    before, tools, results = version(*names), load(part), []
    scale = 1 if sys.platform == "darwin" else 1024
    said = {} if part == "producer" else claims_of(files, number)
    full = False
    for key, family, choice, _ in rows:
        full = full or resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * scale > MEMORY_BYTES
        if part == "producer":
            row = Row("not run", (), ("memory limit",))
            if not full:
                row = ask(rebuild(family, choice), tools, seconds, forging=True)
            results.append([key, *row])
        elif (said[key].claims or said[key].forged) and not full:
            results.append([key, *check(rebuild(family, choice), said[key], tools, seconds)])
    if version(*names) != before:
        return 3  # nothing is saved
    save((files.claims if part == "producer" else files.answers) / f"{number:04}.json", results)
    return 0


def claims_of(files: Campaign, number: int) -> dict[str, Row]:
    """The saved shard of the producer."""
    rows = {}
    for key, status, *lists, beyond, records, forged in json.loads(
        (files.claims / f"{number:04}.json").read_text()
    ):
        rows[key] = Row(status, *map(tuple, lists), beyond, tuple(records), forged)
    return rows


def run_shards(
    files: Campaign, part: str, cases: int, end: float, seconds: float, workers: int
) -> str:
    """Start the missing shards, at most `workers` at once. Returns why it stopped early."""
    folder = files.claims if part == "producer" else files.answers
    numbers = [n for n in range(-(-cases // SHARD_CASES))]
    if part == "checkers":  # only what the producer has finished
        numbers = [n for n in numbers if (files.claims / f"{n:04}.json").exists()]
    waiting = [n for n in numbers if not (folder / f"{n:04}.json").exists()]
    command = [sys.executable, "-m", "scripts.scenario_run", "--part", part]
    command += ["--folders", *map(str, files), "--cases", str(cases)]
    command += ["--case-seconds", str(seconds), "--shard"]
    running: dict[int, subprocess.Popen[bytes]] = {}
    failed: list[int] = []
    try:
        while waiting or running:
            if time.monotonic() > end:
                return "time limit of the campaign"
            while waiting and len(running) < workers:
                number = waiting.pop(0)
                running[number] = subprocess.Popen([*command, str(number)], cwd=ROOT)
            for number, process in list(running.items()):
                if process.poll() is None:
                    continue
                del running[number]
                if process.returncode == 3:
                    return "the program under test changed"
                if process.returncode:
                    failed.append(number)
            time.sleep(0.2)
    finally:
        for process in running.values():
            process.terminate()
            process.wait()
    return f"shards that ended early: {failed}" if failed else ""


# Report


def shape(reason: str) -> str:
    """A reason without the names, paths and numbers of one scenario."""
    for pattern, word in (
        (r"['\"`][^'\"`]*['\"`]", "'..'"),
        (r"[\w./<>]+\.py(::[\w.<>]+)?", "FILE"),
        (r"\b[A-Z][a-z]+[A-Z]\w*Error\b", "ProjectError"),
        (r"\d+", "N"),
    ):
        reason = re.sub(pattern, word, reason)
    return reason[:120]


Result = tuple[str, dict[str, str], str, str, Row, "Answers | None"]


def summary(rows: Iterable[Result]) -> dict[str, Any]:
    """Counts, coverage, abstentions, the answers of the checkers and every violation."""
    status: Counter[str] = Counter()
    claims: dict[str, Counter[str]] = {name: Counter() for name in model.OUTCOMES}
    coverage: dict[str, dict[str, Counter[str]]] = defaultdict(lambda: defaultdict(Counter))
    quiet: dict[str, dict[str, Counter[str]]] = defaultdict(lambda: defaultdict(Counter))
    answered: dict[str, Counter[str]] = {"reach": Counter(), "avoidance": Counter()}
    refused: dict[tuple[str, str, str], list[Any]] = {}
    forged: Counter[str] = Counter()
    violations, beyond, crashes, fooled = [], [], [], []
    for family, choice, outcome, key, row, answers in rows:
        ending = final(row, answers)
        status[ending] += 1
        claims[outcome][" and ".join(row.claims) or row.status] += 1
        for name, value in values(model.Scenario(family, tuple(choice.items()))):
            coverage[name][value][outcome] += 1
            coverage[name][value][ending] += 1
        head = {"family": family, "choice": choice, "expected": outcome, "key": key}
        if row.status == "rejected":
            quiet[family][outcome]["total"] += 1
            quiet[family][outcome][shape(row.reasons[0]) if row.reasons else ""] += 1
        if row.status in {"crashed", "timed out"}:
            crashes.append({**head, "reason": row.reasons[0]})
        said = answers.claims if answers else ("not asked",) * len(row.claims)
        if row.forged:
            word = answers.forged.partition(":")[0] if answers else "not asked"
            forged[word] += 1
            fooled += [head] if word == "accepted" else []
        for claim, answer in zip(row.claims, said, strict=True):
            known = answer in {"accepted", "not asked"}
            side = "avoidance" if claim == "avoided" else "reach"
            answered[side][answer if known else "refused"] += 1
            if not known:
                group = refused.setdefault((outcome, claim, shape(answer)), [0, head, answer])
                group[0] += 1
        for found in row.violations:
            about = found["kind"].startswith("avoidance")
            answer = said[-1] if about else said[0]
            violations.append({**head, "claims": list(row.claims), **found, "checker": answer})
        if row.beyond:
            beyond.append({**head, "reason": row.beyond})
    abstentions = {
        family: {name: dict(counts.most_common(9)) for name, counts in sorted(by.items())}
        for family, by in sorted(quiet.items())
    }
    groups = sorted(refused.items(), key=lambda item: (-item[1][0], item[0]))
    kinds = Counter((v["kind"], v["checker"].partition(":")[0]) for v in violations)
    return {
        "status": {name: status[name] for name in STATUSES},
        "claims by expected outcome": {name: dict(counts) for name, counts in claims.items()},
        "coverage": {name: {v: dict(c) for v, c in by.items()} for name, by in coverage.items()},
        "abstentions": abstentions,
        "checkers": {
            "answers": {side: dict(counts) for side, counts in answered.items()},
            "refusals": [
                {"expected": o, "claim": c, "count": n, "example": example, "answer": answer}
                for (o, c, _), (n, example, answer) in groups
            ],
            "false avoidance records": {"answers": dict(forged), "accepted": fooled},
        },
        "crashes and time limits": crashes,
        "violation kinds": [[kind, checker, n] for (kind, checker), n in sorted(kinds.items())],
        "violations": violations,
        "beyond the contract": beyond,
    }


def missing(coverage: dict[str, dict[str, Any]]) -> dict[str, list[str]]:
    """Values of the general grammar that no scenario of this run shows."""
    absent = {
        name: [value for value in options if value not in coverage.get(name, {})]
        for name, options in model.WIDE.items()
    }
    return {name: options for name, options in absent.items() if options}


def counted(families: dict[str, dict[str, int]], status: dict[str, int]) -> dict[str, int]:
    totals = {key: sum(row[key] for row in families.values()) for key in ("generated", "unique")}
    return {**totals, **status}


def smoke(tools: Tools, limit: float = SMOKE_SECONDS) -> dict[str, Any]:
    """A small set in this process, both parts at once, without the false records."""
    end, counts, late = time.monotonic() + limit, Counts(), 0
    rows: list[Result] = []
    for scenario in smoke_set(counts):
        case, answers = model.write(scenario), None
        if time.monotonic() > end:
            late += 1
            row = Row("not run", (), ("time limit of the campaign",))
        else:
            row = ask(case, tools, 5.0)
            answers = check(case, row, tools, 5.0)
        known = case.expected.outcome, case.expected.key
        rows.append((scenario.family, dict(scenario.choice), *known, row, answers))
    report = summary(rows)
    return {
        "mode": "smoke",
        "counts": counted(counts.table(), report["status"]),
        "families": counts.table(),
        "stopped": "time limit of the campaign" if late else "",
        "unmet coverage": missing(report["coverage"]),
        **report,
    }


def full(part: str, cases: int, limit: float, seconds: float, workers: int) -> dict[str, Any]:
    """The whole set, or an even sample of it. Finished shards are used again."""
    end = time.monotonic() + limit
    files = campaign(part)
    plan = full_set(files.scenarios)
    chosen, stopped = plan["rows"][:cases], ""
    if part != "checkers":
        stopped = run_shards(files, "producer", len(chosen), end, seconds, workers)
        latest = {"model": files.scenarios.name, "producer": files.claims.name}
        save(REPORTS / "scenario_campaign" / "latest.json", latest)
    if part != "producer" and not stopped:
        stopped = run_shards(files, "checkers", len(chosen), end, seconds, workers)
    said: dict[str, Row] = {}
    answers: dict[str, Answers] = {}
    for path in sorted(files.claims.glob("*.json")):
        said |= claims_of(files, int(path.stem))
    for path in sorted(files.answers.glob("*.json")):
        for key, claims, forged in json.loads(path.read_text()):
            answers[key] = Answers(tuple(claims), forged)
    rest = Row("not run", (), (stopped or "no result",))
    rows: list[Result] = []
    for key, family, choice, outcome in chosen:
        rows.append((family, choice, outcome, key, said.get(key, rest), answers.get(key)))
    report = summary(rows)
    return {
        "mode": "full" if len(chosen) == len(plan["rows"]) else f"sample of {len(chosen)}",
        "counts": counted(plan["families"], report["status"]),
        "families": plan["families"],
        "pairs of the general grammar": plan["pairs"],
        "stopped": stopped,
        "versions": {"producer run": files.claims.name, "checkers": files.answers.name},
        "unmet coverage": missing(report["coverage"]),
        **report,
    }


def show(family: str, choice: dict[str, str]) -> None:
    """Print one scenario, the expected outcome and what the programs say."""
    case = rebuild(family, choice)
    for path in sorted(case.base | case.head):
        old, new = (text.get(path, "").splitlines() for text in (case.base, case.head))
        print(f"--- {path}")
        print("\n".join(t for t in difflib.ndiff(old, new) if not t.startswith("?")))
    print(f"\ntest {case.path}::{case.qual}\nexpected {case.expected[:-1]}")
    tools = load()
    row = ask(case, tools, CASE_SECONDS, forging=True)
    answers = check(case, row, tools, CASE_SECONDS)
    print(row._replace(records=(), forged=None), answers, sep="\n")


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--part", choices=("producer", "checkers", "both"), default="both")
    parser.add_argument("--show", nargs=2, metavar=("FAMILY", "CHOICE"))
    parser.add_argument("--cases", type=int, default=FULL_CASES)
    parser.add_argument("--seconds", type=float, default=FULL_SECONDS)
    parser.add_argument("--case-seconds", type=float, default=CASE_SECONDS)
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=WORKERS)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--shard", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--folders", type=Path, nargs=3, help=argparse.SUPPRESS)
    options = parser.parse_args(arguments)
    if options.shard is not None:
        resource.setrlimit(resource.RLIMIT_CPU, (SHARD_CPU_SECONDS, SHARD_CPU_SECONDS + 5))
        files = Campaign(*options.folders)
        return shard(files, options.part, options.shard, options.cases, options.case_seconds)
    if options.show:
        show(options.show[0], json.loads(options.show[1]))
        return 0
    if options.smoke + options.prepare + options.full != 1:
        parser.error("choose one of --smoke, --prepare and --full")
    began, before = time.monotonic(), (version(*PRODUCER), version(*CHECKERS))
    if options.prepare:
        plan = full_set(REPORTS / "scenario_campaign" / version("scenario_model"))
        print(json.dumps(counted(plan["families"], {})), json.dumps(plan["pairs"]))
        return 0
    if options.smoke:
        report = smoke(load())
    else:
        limits = options.cases, options.seconds, options.case_seconds, options.workers
        report = full(options.part, *limits)
    after = version(*PRODUCER), version(*CHECKERS)
    used = {"producer": slice(0, 1), "checkers": slice(1, 2)}.get(options.part, slice(2))
    used = slice(2) if options.smoke else used
    changed = before[used] != after[used]
    shared = {p.stem for p in modules(*PRODUCER)} & {p.stem for p in modules(*CHECKERS)}
    report |= {
        "version": 2,
        "definitions": (__doc__ or "").partition("`generated` counts")[2],
        "model": version("scenario_model"),
        "producer": before[0],
        "checker files": before[1],
        "modules shared by producer and checkers": sorted(shared),
        "changed while running": changed,
        "limits": {
            "seconds per case": 5.0 if options.smoke else options.case_seconds,
            "seconds": SMOKE_SECONDS if options.smoke else options.seconds,
            "bytes per process": MEMORY_BYTES,
            "processes": 1 if options.smoke else options.workers,
            "cases": options.cases,
        },
        "seconds": round(time.monotonic() - began, 1),
    }
    name = "scenario_smoke.json" if options.smoke else "scenario_campaign.json"
    target = options.output or REPORTS / name
    save(target, report)
    print(json.dumps(report["counts"]))
    print(json.dumps(report["checkers"]["answers"]))
    for kind, checker, number in report["violation kinds"]:
        print(f"{number:6} {kind} [{checker}]")
    if forged := report["checkers"]["false avoidance records"]["answers"]:
        print("false avoidance records:", json.dumps(forged))
    print(f"{len(report['violations'])} violations, {report['seconds']} seconds, {target}")
    if report["stopped"] or changed:
        print(f"incomplete: {report['stopped'] or 'the program under test changed'}")
        return 2
    return 1 if report["violations"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

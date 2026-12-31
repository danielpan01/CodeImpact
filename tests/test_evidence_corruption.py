"""The corruption matrix, its pinned cells, and the independence of the blind checkers."""

import json
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REACH = "operation gap pattern handler finally binding derived absent default assumed conditional"
AVOID = "rows scripts entered loaded inert exposed plugin named everything"
REACH, AVOID = REACH.split(), AVOID.split()
# Changed programs about which the producer itself is wrong. Only the checker stops these claims.
MISLED = ("Sized.register", "type(os.environ).get", "echoes.Radar.ping")
# Changed copies for each mutation and pair, reach on the left. A dash is a cell that cannot exist.
CELLS = {
    "version": "1 1 1 1 1 1 1 1 1 1 1 | 1 1 1 1 1 1 1 1 1",
    "source hash": "3 3 3 3 3 3 3 3 3 3 3 | 3 3 3 3 3 3 3 3 3",
    "missing key": "3 3 3 3 3 3 3 3 3 3 3 | 3 3 3 3 3 3 3 3 3",
    "extra key": "3 3 3 3 3 3 3 3 3 3 3 | 3 3 3 3 3 3 3 3 3",
    "swapped revisions": "2 2 2 2 2 2 2 2 2 2 2 | 1 1 1 1 2 1 1 1 2",
    "other revision": "2 2 2 2 2 2 2 2 2 2 2 | - - - - 2 - - - 2",
    "missing assumption": "2 2 2 2 2 2 2 2 2 7 3 | 1 3 - - - 3 4 4 5",
    "changed assumption": "4 4 4 4 4 4 4 4 4 12 6 | 2 6 - - - 6 8 8 10",
    "extra assumption": "3 3 3 3 3 3 3 3 3 3 3 | 3 3 3 3 3 3 3 3 3",
    "repeated": "17 17 17 17 17 17 17 17 17 22 18 | 13 15 21 27 21 18 16 19 32",
    "order": "7 7 7 7 7 7 7 7 7 7 7 | 6 7 6 6 9 7 7 7 13",
    "row": "3 3 3 3 3 3 3 3 3 3 3 | - - - - - - - - -",
    "rows": "2 2 2 2 2 2 2 2 2 2 2 | 9 6 6 6 6 6 6 9 9",
    "scripts": "9 9 9 9 9 9 9 9 9 9 9 | 9 9 6 6 6 6 6 9 9",
    "aside": "6 6 6 6 6 6 6 6 6 6 12 | - - - - - - - - -",
    "type": "13 13 13 13 13 13 13 13 13 13 13 | 9 9 9 9 9 9 9 9 9",
    "limits": "4 4 4 4 4 4 4 4 4 4 4 | 6 6 6 6 6 6 6 6 6",
    "tier": "1 1 1 1 1 1 1 1 1 1 2 | 3 4 2 2 2 4 4 4 4",
    "test": "3 3 3 3 3 3 3 3 3 3 3 | 3 3 3 3 3 3 3 3 3",
    "other caller": "6 6 6 6 6 6 6 6 6 6 6 | 6 6 6 6 6 6 6 6 6",
    "opposite claim": "3 3 3 3 3 3 3 3 3 3 3 | 3 3 3 3 3 3 3 3 3",
    "missing arrival": "15 15 15 15 15 15 15 15 15 15 15 | - - - - - - - - -",
    "extra arrival": "6 5 6 6 6 6 6 5 6 6 6 | - - - - - - - - -",
    "missing link": "12 12 12 12 12 12 12 12 12 12 12 | - - - - - - - - -",
    "arrival kind": "12 11 12 12 12 12 12 11 12 12 12 | - - - - - - - - -",
    "declaration": "12 12 12 12 12 6 6 6 12 12 12 | - - - - 18 - - - 12",
    "path": "12 12 12 12 12 12 12 12 12 12 12 | - - - - 18 - - - 12",
    "span": "58 112 44 62 52 58 72 109 80 57 56 | - - - - 158 - - - 166",
    "wider span": "3 1 3 3 3 - - 1 - 3 3 | - - - - 9 - - - 6",
    "receiver": "12 12 12 12 12 12 12 15 15 12 15 | - - - - - - - - -",
    "call site": "43 51 38 32 48 35 35 41 43 33 35 | - - - - - - - - -",
    "nested call site": "12 18 12 10 12 11 11 14 10 11 11 | - - - - - - - - -",
    "caller": "15 15 15 15 15 15 15 15 15 15 15 | - - - - - - - - -",
    "missing entered": "- - - - - - - - - - - | 9 9 18 15 9 9 9 9 9",
    "missing loaded": "- - - - - - - - - - - | 9 9 9 18 9 9 9 9 12",
    "missing inert": "- - - - - - - - - - - | - - - - 12 - - - 9",
    "missing exposed": "- - - - - - - - - - - | - - - - - 3 - 3 9",
    "extra entered": "- - - - - - - - - - - | 8 8 10 11 10 12 10 12 15",
    "extra loaded": "- - - - - - - - - - - | 3 3 3 3 3 3 3 3 3",
    "extra inert": "- - - - - - - - - - - | 11 11 13 19 14 15 14 17 21",
    "extra exposed": "- - - - - - - - - - - | 10 10 15 15 12 13 12 13 15",
    "premise: value": "1 1 1 1 1 1 1 1 1 1 1 | 1 1 - - - - 1 - 2",
    "premise: row": "1 - - - - - - - - - - | 1 - - - - - - - -",
    "premise: guard": "1 1 1 - 1 1 1 - - 1 1 | 1 1 - - - - - - 2",
    "premise: receiver": "1 1 1 1 1 1 1 1 1 1 1 | - - 2 - - - - 1 -",
    "premise: exception": "1 - - 1 - - - - - 1 - | 1 - - - - 2 - 1 -",
    "premise: operand": "1 - - - - - - - - - - | - - - - - 1 - - -",
    "premise: state": "1 - - - - - - - - - - | - - - - - - - 4 2",
    "premise: declaration": "1 1 1 1 1 1 1 1 1 1 1 | 1 - 1 1 1 - - - -",
    "premise: order": "- - 1 - - - - - - - - | - - - - - - - - -",
    "premise: result": "- - - 1 - - - - - - 1 | - 1 1 1 - - 1 - -",
    "premise: owner": "- - - - - 1 1 1 - - - | - - - - - - - - -",
    "premise: binding": "- - - - - - 1 - 1 - - | - - - - - - - - -",
    "premise: patch": "- - - - - - - - - 2 - | - - - - - 4 - - -",
    "premise: modules": "- - - - - - - - - - - | - - - 2 2 2 - - 2",
    "premise: startup": "- - - - - - - - - - - | - - - 1 3 - - - 1",
    "premise: default": "- - - - - - - - - - - | - - - - 1 - - - -",
    "premise: callbacks": "- - - - - - - - - - - | - - - - - 5 - 1 2",
    "premise: loaders": "- - - - - - - - - - - | - - - - - 5 - 1 2",
    "premise: plugins": "- - - - - - - - - - - | - - - - - - 1 - 3",
}


@pytest.fixture(scope="module", autouse=True)
def corruption():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import evidence_corruption

        yield evidence_corruption


# The matrix


def test_the_matrix_is_complete_and_nothing_survives(corruption):
    """One test for all of it, because every process of a parallel run would build the matrix."""
    assert [*corruption.REACH] == REACH and [*corruption.AVOID] == AVOID
    found, page = corruption.rows([*REACH, *AVOID]), corruption.DOCUMENT.read_text()
    problems = {
        "a valid record is refused": [(k, row.valid) for k, row in found.items() if row.valid],
        "a corrupted copy survives": [
            (kind, v.mutation, v.note)
            for kind, row in found.items()
            for v, answer in row.answers
            if corruption.sign(kind, v, answer) == "!"
        ],
        "a cell is missing or new": sorted(cells(found).items() ^ CELLS.items()),
        "a reason for an accepted copy is unused": unused(corruption, found),
        "the document shows another run": corruption.filled(page, found) != page,
    }
    assert {name: what for name, what in problems.items() if what} == {}


def cells(found):
    seen = {}
    for kind, row in found.items():
        for v, _ in row.answers:
            seen.setdefault(v.mutation, dict.fromkeys(found, 0))[kind] += 1
    return {
        name: " | ".join(" ".join(str(row[k] or "-") for k in half) for half in (REACH, AVOID))
        for name, row in seen.items()
    }


def unused(corruption, found):
    """Every row of KNOWN has to excuse a copy in each group of pairs that it names."""
    accepted = {
        (kind, f"{v.mutation}: {v.note}")
        for kind, row in found.items()
        for v, answer in row.answers
        if answer is None
    }
    groups = dict(reach=REACH, avoid=AVOID)
    return [
        (part, rule)
        for pairs, rule, *_ in corruption.KNOWN
        for part in pairs.split()
        if not any(k in groups.get(part, [part]) and re.fullmatch(rule, s) for k, s in accepted)
    ]


def test_every_mutation_and_every_reason_is_explained(corruption):
    assert corruption.CHANGES.keys() == {n for n in CELLS if not n.startswith("premise: ")}
    assert all(mark in ("=", "s", "?") and why for *_, mark, why in corruption.KNOWN)


def test_a_crash_of_a_checker_is_no_refusal(corruption):
    def broken(base, head, record):
        raise KeyError("span")

    def told(base, head, record):
        return "undecided: the checker failed with KeyError at calls:7"

    for checker, word in ((broken, "stopped"), (told, "failed")):
        row = corruption.judge("operation", dict(reach=checker, avoid=checker))
        with pytest.raises(ValueError, match=f"operation, version, .* {word} with KeyError"):
            corruption.matrix(dict(operation=row))


# The attack itself


@pytest.mark.parametrize("kind", ["operation", "inert"])
def test_a_careless_checker_is_caught(corruption, kind):
    from scripts.operation_record import digest

    def careless(base, head, record):
        fits = [record[side]["source"] for side in ("base", "head")]
        return None if fits == [digest(base), digest(head)] else "malformed: another snapshot"

    row = corruption.judge(kind, dict(reach=careless, avoid=careless))
    alive = {v.mutation for v, a in row.answers if corruption.sign(kind, v, a) == "!"}
    true = {"source hash", "wider span", "nested call site"}
    assert {v.mutation for v, _ in row.answers} - alive <= true


@pytest.mark.parametrize("kind", [*REACH, *AVOID])
def test_the_pair_shows_its_kind(corruption, kind):
    from scripts.operation_contract import KINDS

    pair = corruption.PAIRS[kind]
    record, friend, other = (
        corruption.saved(pair.text, corruption.identity(pair.text, name)) for name in pair.tests
    )
    claims = ("reach", "reach", "avoid") if kind in REACH else ("avoid", "avoid", "reach")
    assert (record["claim"], friend["claim"], other["claim"]) == claims
    if kind in REACH:
        shown = record["base"]["arrivals"][0]["kind"]
        assert shown == (kind if kind in KINDS else dict(derived="binding").get(kind, "operation"))
        assert record["rows"] == 2 and record["row"] == 1
        assert all(len(record[side]["arrivals"]) == 2 for side in ("base", "head"))
    elif kind in ("rows", "scripts"):
        assert record["base"][kind] > 1
    else:
        full = corruption.LISTS if kind == "everything" else [kind] * (kind in corruption.LISTS)
        assert all(record[side][name] for side in ("base", "head") for name in full)


@pytest.mark.parametrize("kind", [*REACH, *AVOID])
def test_a_refusal_can_only_come_from_the_meaning(corruption, kind):
    """The hashes fit, every place exists, and a changed program really breaks the claim."""
    from scripts.operation_record import digest

    for v in corruption.variants(corruption.PAIRS[kind]):
        sides = (("base", v.base), ("head", v.head))
        fits = [v.record[side].get("source") == digest(files) for side, files in sides]
        assert all(fits) == (v.mutation != "source hash" and v.note != "with their hashes"), v.note
        if not v.mutation.startswith("premise: "):
            continue
        assert (v.producer == "same") == any(text in v.note for text in MISLED), v.note
        for side, files in sides:
            modules = corruption.definitions(files)
            for symbol, span in spans(v.record[side]):
                module = modules[f"{symbol.partition('::')[0]}::<module>"]
                ends = [s[2:] * 2 for s in corruption.places(module)]
                assert span in [*corruption.places(module, span), *ends], (v.note, span)


def spans(part):
    """(symbol of the file, span) for everything that one revision of a record points at."""
    for arrival in part.get("arrivals", ()):
        yield arrival["symbol"], arrival["span"]
        yield from ((caller, span) for caller, span, _ in arrival["chain"] if caller)
    yield from ((entry["symbol"], entry["span"]) for entry in part.get("inert", ()))


# Independence


PRODUCER = sorted(
    f"scripts.{path.stem}"
    for path in (ROOT / "scripts").glob("operation_*.py")
    if path.stem != "operation_contract"
)
STUDY = ["scripts.evidence_corruption", "scripts.evaluate_operation_reach"]
STUDY += ["scripts.evaluate_path_closure", "scripts.policy_study"]
CHECKERS = ["scripts.reach_check", "scripts.avoid_check"]
RECOUNTS = {
    "scripts.recount_operation_reach": ("operation-reach-v1", "operation-reach.json"),
    "scripts.recount_path_closure": ("path-closure-v1", "path-closure.json"),
}
CHILD = """
import importlib, json, sys

given = json.load(sys.stdin)

class Forbidden:
    def find_spec(self, name, path=None, target=None):
        if name in given["forbidden"]:
            raise AssertionError(f"{name} was imported")

sys.meta_path.insert(0, Forbidden())
module = importlib.import_module(given["module"])
if given["arguments"]:
    sys.argv = given["arguments"]
    module.main()
print(json.dumps([module.check(*case) for case in given["cases"]]))
assert not set(given["forbidden"]) & set(sys.modules)
"""


def alone(module, forbidden, cases=(), arguments=()):
    """The last line of a process in which every forbidden import raises."""
    given = dict(module=module, forbidden=forbidden, cases=cases, arguments=arguments)
    run = [sys.executable, "-c", CHILD]
    out = subprocess.run(run, input=json.dumps(given), cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout.splitlines()[-1])


def test_the_guard_of_this_audit_works():
    with pytest.raises(AssertionError, match="scripts.operation_engine was imported"):
        alone("scripts.operation_harness", ["scripts.operation_engine"])


@pytest.mark.parametrize("name, kinds", [(CHECKERS[0], REACH), (CHECKERS[1], AVOID)])
def test_a_checker_answers_without_any_module_of_the_producer(corruption, name, kinds):
    cases = []
    for kind in kinds:
        pair = corruption.PAIRS[kind]
        test = corruption.identity(pair.text, pair.tests[0])
        base, head = corruption.revisions(pair.text)
        record = corruption.saved(pair.text, test)
        cases += [(base, head, record), (base, head, corruption.replaced(record, ["test"], "x"))]
    answers = alone(name, [*PRODUCER, *STUDY], cases)
    assert answers[::2] == [None] * len(kinds)
    assert all(answers[1::2])


@pytest.mark.parametrize("name", [*CHECKERS, *RECOUNTS])
def test_no_import_of_the_second_side_leads_to_the_first(name):
    from scripts.phase_manifest import closure

    files, _ = closure(ROOT, [name])
    others = [c for c in CHECKERS if c != name]
    first = [f"{module.replace('.', '/')}.py" for module in [*PRODUCER, *STUDY, *others]]
    assert files.keys().isdisjoint(first)
    alone(name, [*PRODUCER, *STUDY, *others])


@pytest.mark.parametrize("name", RECOUNTS)
def test_a_recount_needs_neither_producer_nor_checker(name):
    study, report = RECOUNTS[name]
    seal, saved = ROOT / "datasets" / study / "receipt.json", ROOT / "reports" / report
    there = seal.exists() and saved.exists()
    if (
        not there
        or sha256(saved.read_bytes()).hexdigest() != json.loads(seal.read_text())["sha256"]
    ):
        pytest.skip(f"reports/ is ignored by Git and lacks the sealed {report}")
    alone(name, [*PRODUCER, *STUDY, *CHECKERS], arguments=[name])

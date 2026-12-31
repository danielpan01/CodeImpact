"""The producer extension itself: its boundary to the parent, its proofs and altered evidence."""

import re
from collections import Counter
from pathlib import Path

import pytest

EDIT = re.compile(r"<<(.*?)=>(.*?)>>", re.S)
GUILD = """\
=== guild/roster.py
import os
class Roster(type):
    desks = {}
    def __new__(mcls, name, bases, namespace):
        namespace["trades"] = [v for v in namespace.values() if hasattr(v, "wage")]
        made = super().__new__(mcls, name, bases, namespace)
        mcls.desks[name] = made
        return made
def paid(wage):
    def keep(work):
        work.wage = wage
        return work
    return keep
class Guild(metaclass=Roster):
    def __init__(self, size): self.size = size
    @paid(3)
    def carve(self): return self.size * <<2=>5>>
    @paid(1)
    def sweep(self): return self.size
    def rest(self): return 0
    def total(self): return sum(t(self) for t in self.trades)
class Crew(Guild):
    @paid(9)
    def sail(self): return self.size + 9
def ledger(size):
    if not size: return 0
    if os.environ.get("GUILD_AUDIT"): return Roster.desks["Guild"](size).total()
    return Guild(size).total()
def idle(size): return Roster.desks["Crew"](size).total()
=== tests/test_roster.py
import pytest
from guild.roster import Guild, Roster, idle, ledger
@pytest.mark.parametrize("size", [1, 0])
def test_ledger(size): assert ledger(size) >= size
def test_total(): assert Guild(2).total() > 2
def test_idle(): assert idle(1) == 10
"""


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def pair(text):
    files = [part.split("\n", 1) for part in re.split(r"^=== ", text, flags=re.M)[1:]]
    return [{path: EDIT.sub(rf"\{side}", body) for path, body in files} for side in (1, 2)]


def claims(base, head, test, extend=True):
    """Both answers of the producer, with the evidence of each claim."""
    from contextlib import nullcontext

    from scripts import metaclass_run, operation_bypass, operation_harness, operation_record

    path, _, name = test.partition("::")
    given = tuple(map(operation_record.digest, (base, head))), test
    with metaclass_run.extended() if extend else nullcontext():
        worlds = operation_harness.worlds(base, head)
        proof, why = operation_harness.prove(worlds, path, name)
        verdict = operation_bypass.clear(worlds, path, name)
    return (
        operation_record.reach(*given, proof) if proof else why,
        verdict.failed or operation_record.avoid(*given, verdict),
    )


def lib(text, test):
    return pair(f"=== lib.py\n{text}=== test_lib.py\nimport lib\n{test}")


def test_only_the_intended_parts_of_the_parent_change():
    from scripts import metaclass_run, operation_engine, operation_harness

    world = operation_harness.worlds({"a.py": "x = 1\n"}, {"a.py": "x = 2\n"})[0]
    parent = operation_engine.Run(world, (), False, False)
    own = {name for name in vars(metaclass_run.MetaRun) if name[:2] != "__"}
    assert {name for name in own if hasattr(parent, name)} == set(
        """linearize s_ClassDef type instance subclass class_attribute super_attribute setattr
        delattr getitem setitem contains native call construct leave escape overriding""".split()
    )
    state = vars(metaclass_run.MetaRun(world, (), False, False)).keys() - vars(parent).keys()
    assert state == {"makers", "metas", "notes", "proxies", "sites", "tables"}
    assert not state & set(dir(operation_engine.Run))


def test_the_block_ends_with_the_parent_classes():
    from scripts import metaclass_run, operation_bypass, operation_harness, operation_library

    def parts():
        harness = operation_harness.Run, operation_harness.Memory, operation_harness.Delivery
        library = operation_library.replace, operation_library.dataclass
        return *harness, operation_bypass.Company, *library

    before = parts()
    with pytest.raises(LookupError), metaclass_run.extended():
        assert all(a is not b for a, b in zip(before, parts(), strict=True))
        raise LookupError
    assert parts() == before


@pytest.mark.parametrize("base", ["", "(abc.ABC)", "(metaclass=abc.ABCMeta)", "(dict)", "(Old)"])
def test_without_a_project_metaclass_every_answer_is_the_parents(base):
    text = f"""\
import abc, dataclasses
class Old:
    def __init_subclass__(cls, **options): cls.options = options
@dataclasses.dataclass
class Point:
    x: int = 1
class Box{base}:
    limit = <<3=>4>>
    def size(self): return self.limit
    def name(self): return type(self).__name__
"""
    both = lib(
        text, "def test_it(): assert lib.Box().size()\ndef test_no(): assert lib.Point().x\n"
    )
    for name in ("test_it", "test_no"):
        found = claims(*both, f"test_lib.py::{name}")
        assert found == claims(*both, f"test_lib.py::{name}", extend=False)
        assert any(type(x) is dict and "claim" in x for x in found)


def test_the_parent_method_stops_where_the_extension_goes_on():
    test = "tests/test_roster.py::test_total"
    assert claims(*pair(GUILD), test, extend=False)[0] == "project metaclass"
    record = claims(*pair(GUILD), test)[0]
    assert record["tier"] == "confirmed"
    assert [a["symbol"] for a in record["head"]["arrivals"]] == ["guild/roster.py::Guild.carve"]


KEPT = """\
class Once(type):
    made = {}
    def __call__(cls, *args):
        if cls not in Once.made: Once.made[cls] = super().__call__(*args)
        return Once.made[cls]
class Desk(metaclass=Once):
    def __init__(self, size=0): self.size = size
def touched(): return <<1=>2>>
def work():
    if Desk().size: touched()
"""


def test_an_object_that_the_metaclass_keeps_can_come_from_another_test():
    alone = "def test_it(): lib.work()\n"
    assert "claim" in claims(*lib(KEPT, alone), "test_lib.py::test_it")[1]
    for other in ("lib.Desk(7)", "lib.Once.made[lib.Desk] = lib.Desk(7)", "getattr(lib, n)(7)"):
        rest = f"n = 'Desk'\ndef test_first(): {other}\n"
        assert "claim" not in claims(*lib(KEPT, rest + alone), "test_lib.py::test_it")[1]


COUNT = """\
class Meta(type):
    seen = []
    def __init__(cls, name, bases, namespace): Meta.seen.append(name)
class Desk(metaclass=Meta): pass
def touched(): return <<1=>2>>
def work():
    if len(Meta.seen) > 1: touched()
"""


def test_a_class_statement_of_another_test_runs_the_metaclass():
    test = "test_lib.py::test_it"
    alone = "def test_it(): lib.work()\n"
    assert "claim" in claims(*lib(COUNT, alone), test)[1]
    rest = "def test_first():\n    class Shelf(lib.Desk): pass\n"
    assert "claim" not in claims(*lib(COUNT, rest + alone), test)[1]


def test_outside_code_that_holds_a_class_holds_its_metaclass():
    text = """\
class Meta(type):
    def __call__(cls): return <<1=>2>>
class Desk(metaclass=Meta): pass
"""
    test = "import outside\ndef test_it(): outside.show(lib.Desk)\n"
    failed = claims(*lib(text, test), "test_lib.py::test_it")[1]
    assert "Meta.__call__" in failed["callbacks"]


ALTERED = {
    "reach": (
        ("test_ledger", "test_total", "test_idle"),
        (
            ("table", 'if hasattr(v, "wage")', 'if hasattr(v, "wages")'),
            ("late", "        made = super()", "        namespace = dict(); made = super()"),
            ("member", "    @paid(3)\n", "    @staticmethod\n"),
            ("replaced", "        return made\n", "        made.trades = []; return made\n"),
        ),
    ),
    "avoid": (
        ("test_idle", "test_idle_too", "test_total"),
        (
            ("registry", 'Roster.desks["Crew"](size)', 'Roster.desks["Guild"](size)'),
            (
                "inherited",
                'namespace["trades"] = [',
                'namespace["trades"] = [Guild.carve for _ in bases] + [',
            ),
            ("other test", "assert Guild(2).total() > 2", 'Roster.desks["Crew"] = Guild'),
        ),
    ),
}


@pytest.mark.parametrize("claim", list(ALTERED))
def test_altered_evidence_through_a_metaclass_is_refused(claim):
    """The mutations of the parent's audit, on records that need this extension."""
    from scripts import (
        evidence_corruption,
        metaclass_avoid_check,
        metaclass_reach_check,
        metaclass_run,
        operation_arms,
    )

    checks = dict(reach=metaclass_reach_check.check, avoid=metaclass_avoid_check.check)
    text = GUILD + "def test_idle_too(): assert idle(3) > Guild(1).rest()\n"
    names, premises = ALTERED[claim]
    given = evidence_corruption.Pair(text, names, premises)
    with metaclass_run.extended():
        record = evidence_corruption.saved(text, evidence_corruption.identity(text, names[0]))
        copies = list(evidence_corruption.variants(given))
    assert record["claim"] == claim
    assert operation_arms.confirm(*pair(text), record, checks) is None
    answers = [(v, operation_arms.confirm(v.base, v.head, v.record, checks)) for v in copies]
    kind = "reach" if claim == "reach" else "avoid"
    left = [
        f"{v.mutation}: {v.note}"
        for v, answer in answers
        if answer is None and not allowed(evidence_corruption, kind, v)
    ]
    assert not left
    assert len(copies) > 150 and Counter(v.mutation for v in copies)["premise: " + premises[0][0]]


def allowed(audit, kind, variant):
    """Copies that are still true, by the documented list of the parent's audit."""
    text = f"{variant.mutation}: {variant.note}"
    return any(kind in k[0].split() and re.fullmatch(k[1], text) for k in audit.KNOWN)

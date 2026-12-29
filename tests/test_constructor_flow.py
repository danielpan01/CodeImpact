"""Inert construction examples. No target import or execution."""

import ast
from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

PROVIDER = "src/press/motor.py"
TEST = "checks/test_paper.py"
SID = TEST + "::test_print"
ENTER = "drive.warm()"
GUARD = "if drive.online:\n            drive.warm()"
CODE = """class Printer:
    def __init__(drive, enabled=True, tray='plain'):
        drive.online = enabled
        drive.stock = tray
        drive.jobs = {}
        ACTION
        drive.finish()

    def warm(drive):
        pass

    def finish(drive):
        pass

    @staticmethod
    def ready():
        return True
"""


@pytest.fixture(autouse=True)
def packages(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def sample(
    call="device = Pen()",
    *,
    code=CODE,
    imports="from src.press import Machine as Pen",
    origin="from .motor import Printer as Machine",
    more=None,
    edit=None,
):
    from scripts.check_prism import authored_runner

    def files(side):
        src = code.replace("ACTION", ENTER if side == "base" else GUARD)
        test = imports + "\n\ndef test_print():\n    " + call.replace("\n", "\n    ") + "\n"
        entries = {
            "src/__init__.py": "",
            "src/press/__init__.py": origin,
            PROVIDER: src,
            TEST: test,
            **(more or {}),
        }
        if edit:
            edit(entries, side)
        return dict(files=entries)

    pair = AnalysisRequest(base=files("base"), head=files("head"))
    change = dict(symbol=PROVIDER + "::Printer.__init__", status="modified", path=PROVIDER)
    for key, side in (("before", "base"), ("after", "head")):
        ctor = ast.parse(getattr(pair, side).files[PROVIDER]).body[0].body[0]
        change[key] = dict(line=ctor.lineno, end_line=ctor.end_lineno)
    return pair, change, [SID], authored_runner(pair)


def run(inputs):
    from scripts import constructor_check as checker
    from scripts import constructor_flow as engine

    pair, change, ids, args = inputs
    result = engine.infer(pair, change, ids, **args)
    checker.verify(pair, change, ids, result, **args)
    return result


@pytest.mark.parametrize(
    "call,enabled",
    [
        ("device = Pen()", True),
        ("Pen(False)", False),
        ("Pen(enabled=False)", False),
        ("Pen(True, tray='photo')", True),
        ("flag = False\nPen(flag)", False),
        ("Copy = Pen\nCopy(tray=None)", True),
        ("folder = os.path.join('a', 'b')\nPen(tray=folder)", True),
    ],
)
def test_guard_is_observed_even_when_the_helper_is_skipped(call, enabled):
    result = run(sample(call, imports="import os\nfrom src.press import Machine as Pen"))
    row = result["claims"][SID]
    assert row["base"]["called"] is True
    assert row["head"]["called"] is enabled
    assert row["base"]["operation"] == [6, 8, 6, 20]
    assert row["head"]["operation"] == [6, 11, 6, 23]
    assert row["head"]["guarded_call"] == [7, 12, 7, 24]
    assert row["head"]["fields"][0]["value"] is enabled
    assert row["head"]["arguments"][0]["value"] is enabled
    assert row["head"]["helper"] == PROVIDER + "::Printer.warm"
    assert row["base"]["identity"] != row["head"]["identity"]


@pytest.mark.parametrize(
    "imports,origin",
    [
        ("from src.press.motor import Printer as Pen", ""),
        (
            "from src.press import Machine\nPen = Machine",
            "from src.press.motor import Printer as Machine",
        ),
        ("from src.press import Pen", "from .motor import Printer as Pen"),
    ],
)
def test_alias_and_direct_import(imports, origin):
    assert SID in run(sample(imports=imports, origin=origin))["claims"]


@pytest.mark.parametrize(
    "call",
    [
        "assert Pen.ready()",
        "Pen.ready()",
        "if maybe:\n    Pen()",
        "return\nPen()",
        "raise ValueError\nPen()",
        "skip()\nPen()",
        "Pen = other\nPen()",
        "Pen()\nPen = other",
        "Pen(unknown)",
        "Pen(**options)",
        "Pen(*args)",
        "Pen(True, enabled=False)",
        "Pen(missing=True)",
        "Pen(1)",
        "Pen('yes')",
        "Pen(enabled=1==1)",
        "x = Pen\nx = other\nx()",
        "Pen.__init__(obj)",
        "if False:\n    yield\nPen()",
        "Pen()\nyield",
    ],
)
def test_no_construction_proof(call):
    assert not run(sample(call))["claims"]


@pytest.mark.parametrize(
    "origin",
    [
        "from .motor import *",
        "from .motor import Printer as Machine\nMachine = proxy",
        "if flag:\n    from .motor import Printer as Machine",
        "from .elsewhere import Printer as Machine",
        "from .motor import Printer as Machine\nMachine.warm = f",
        "from .motor import Printer as Machine\ndef __getattr__(name): return Machine",
    ],
)
def test_ambiguous_export(origin):
    assert not run(sample(origin=origin))["claims"]


@pytest.mark.parametrize(
    "more",
    [
        {"src/press/Machine.py": ""},
        {"src/press/motor/__init__.py": ""},
        {"src/press.py": ""},
        {"src.py": ""},
        {"conftest.py": "def pytest_configure(): pass"},
        {"checks/conftest.py": "import src.press"},
        {"src/__init__.py": "import src.press"},
        {"os.py": ""},
        {"src/press/__init__.py": "from .motor import Printer as Machine\nMachine = None"},
    ],
)
def test_competing_owner_or_startup(more):
    assert not run(sample(more=more))["claims"]


@pytest.mark.parametrize(
    "old,new",
    [
        ("Printer:", "Printer(Base):"),
        ("Printer:", "Printer(metaclass=M):"),
        ("class Printer", "@wrap\nclass Printer"),
        ("drive.jobs = {}", "return"),
        ("drive.jobs = {}", "if drive.online: return"),
        ("drive.jobs = {}", "drive.online = False"),
        ("drive.jobs = {}", "drive.warm = None"),
        ("drive.jobs = {}", "drive = other"),
        ("drive.jobs = {}", "object.__setattr__(drive,'online',0)"),
        ("drive.jobs = {}", "unsafe(drive)"),
        ("enabled=True", "enabled=unknown()"),
        ("drive.online = enabled", "drive.online = unknown"),
        ("def warm(drive)", "def warm(drive, required)"),
        ("def warm(drive)", "@staticmethod\n    def warm(drive)"),
        ("def finish(drive)", "def __new__(cls)"),
        ("def finish(drive)", "def __getattribute__(drive, name)"),
        ("def finish(drive)", "def __setattr__(drive, name, v)"),
        ("def finish(drive)", "@property\n    def online(drive)"),
        ("def finish(drive)", "def warm(drive)"),
        ("drive.jobs = {}", "yield 42"),
        ("drive.finish()", "yield 42"),
    ],
)
def test_receiver_and_order_vetoes(old, new):
    assert not run(sample(code=CODE.replace(old, new)))["claims"]


@pytest.mark.parametrize("side", ["base", "head"])
def test_both_revisions_are_required(side):
    def edit(files, which):
        if side == which:
            files[TEST] = files[TEST].replace("Pen()", "Pen.ready()")

    assert not run(sample(edit=edit))["claims"]


def test_verify_without_producer_and_reject_tampering(monkeypatch):
    from scripts import constructor_check, constructor_flow

    pair, change, ids, args = inputs = sample()
    valid = run(inputs)

    def fail(*a, **kw):
        raise AssertionError("checker invoked inference")

    monkeypatch.setattr(constructor_flow, "infer", fail)
    monkeypatch.setattr(constructor_flow, "admit", fail)
    constructor_check.verify(pair, change, ids, valid, **args)
    for key in [
        "identity",
        "constructor",
        "call",
        "class_site",
        "imports",
        "fields",
        "helper",
        "arguments",
        "operation",
        "called",
        "guarded_call",
        "test_site",
    ]:
        forged = deepcopy(valid)
        del forged["claims"][SID]["head"][key]
        with pytest.raises(ValueError):
            constructor_check.verify(pair, change, ids, forged, **args)
    for key in ("arguments", "fields"):
        forged = deepcopy(valid)
        forged["claims"][SID]["head"][key][0]["value"] = 1
        with pytest.raises(ValueError):
            constructor_check.verify(pair, change, ids, forged, **args)
    for key, value in [("called", False), ("helper", "Other.warm"), ("operation", [7, 12, 7, 24])]:
        forged = deepcopy(valid)
        forged["claims"][SID]["head"][key] = value
        with pytest.raises(ValueError):
            constructor_check.verify(pair, change, ids, forged, **args)
    swapped = deepcopy(valid)
    swapped["claims"][SID]["base"] = swapped["claims"][SID]["head"]
    with pytest.raises(ValueError):
        constructor_check.verify(pair, change, ids, swapped, **args)
    change["before"]["line"] += 1
    with pytest.raises(ValueError):
        constructor_check.verify(pair, change, ids, valid, **args)


def test_omitted_claim_and_tampered_input():
    from scripts import constructor_check

    pair, change, ids, args = inputs = sample()
    valid = run(inputs)
    with pytest.raises(ValueError):
        constructor_check.verify(pair, change, ids, dict(valid, claims={}), **args)
    pair.head.files[TEST] += "# altered\n"
    with pytest.raises(ValueError):
        constructor_check.verify(pair, change, ids, valid, **args)


def test_light_cache_from_pinned_sources():
    import json

    from scripts.scope_study import ROOT, checked

    dataset = ROOT / "datasets/meridian-v1"
    snap = json.loads(
        checked(
            dataset / "screen",
            "meridian_346.json",
            "802286b60aef51e916a153ac40947cf84faa1c4c8c54532fd30d084dfc648c5a",
        )
    )
    case = json.loads(
        checked(
            dataset,
            "fresh-first.json",
            "521d4c65bba0693006567ec0e62fa71ba3c687540e90bb957270cc2fe421013d",
        )
    )["cases"]["meridian_346"]
    assert not any(case["orders"].values())
    expected = {k for k, v in case["labels"].items() if v == "affected"}
    assert len(expected) == 9 and len(case["labels"]) == 13
    [change] = [c for c in case["changes"] if c["symbol"].endswith(".__init__")]
    pair = AnalysisRequest(**snap["inputs"])
    inputs = (
        pair,
        change,
        list(case["labels"]),
        dict(extra=snap["review_data"], revisions=snap["revisions"]),
    )
    result = run(inputs)
    observed = set(result["claims"])
    assert observed == expected
    for row in result["claims"].values():
        assert row["base"]["operation"] == [16, 8, 16, 45]
        assert row["head"]["operation"] == [18, 11, 18, 29]
        assert row["head"]["called"]
        assert row["head"]["arguments"][0]["origin"] == "default"
        assert len(row["base"]["imports"]) == 2
    pair.base.files = dict(reversed(pair.base.files.items()))
    pair.head.files = dict(reversed(pair.head.files.items()))
    assert run(inputs) == result


def test_declaration_cannot_impersonate_an_ambient_import():
    def shadow(files, side):
        files[PROVIDER] += (
            "\nclass logging:\n    def getLogger(self): pass\n"
            "logger = logging.getLogger(__name__)\n"
        )

    assert not run(sample(edit=shadow))["claims"]


def test_alias_limit_is_conservative():
    aliases = ["from src.press import Machine as Pen"] + [
        f"P{i} = " + (f"P{i - 1}" if i else "Pen") for i in range(14)
    ]
    assert not run(sample(call="P13()", imports="\n".join(aliases)))["claims"]


def test_shadowed_join_cannot_be_used():
    assert not run(
        sample(
            call="x = os.path.join('a','b')\nPen(tray=x)\nos = fake",
            imports="import os\nfrom src.press import Machine as Pen",
        )
    )["claims"]


@pytest.mark.parametrize("which", ["base", "head"])
def test_single_side_export_and_configuration_conflict(which):
    def mutate(files, side):
        if side == which:
            files["src/press/__init__.py"] += "\nMachine = None"

    assert not run(sample(edit=mutate))["claims"]
    inputs = sample()
    inputs[-1]["extra"][which]["pytest.ini"] = "[pytest]\n"
    assert not run(inputs)["claims"]


@pytest.mark.parametrize("mode", ["guard", "call", "receiver", "signature", "tail"])
def test_reject_noncorresponding_operations(mode):
    def edit(files, side):
        if side == "head":
            old, new = {
                "guard": ("if drive.online", "if flag and drive.online"),
                "call": ("drive.warm()", "drive.finish()"),
                "receiver": ("if drive.online", "if other.online"),
                "signature": ("enabled=True", "enabled=False"),
                "tail": ("drive.finish()", "return"),
            }[mode]
            files[PROVIDER] = files[PROVIDER].replace(old, new)

    result = run(sample(edit=edit))
    assert result["admission"] is None and not result["claims"]


def test_move_class_and_flat_module_without_a_facade():
    from scripts.check_prism import authored_runner

    pair, _, ids, _ = sample()
    for snapshot in (pair.base, pair.head):
        snapshot.files = {
            "circuit.py": snapshot.files[PROVIDER].replace("Printer", "Relay"),
            TEST: "from circuit import Relay\n\ndef test_print():\n    Relay()\n",
        }
    change = sample()[1] | {"path": "circuit.py", "symbol": "circuit.py::Relay.__init__"}
    assert run((pair, change, ids, authored_runner(pair)))["claims"][SID]["head"]["called"]


def test_inherited_vetoes_are_never_candidates():
    from types import SimpleNamespace

    from scripts.evaluate_constructor_flow import candidates

    old = SimpleNamespace(veto=("old",), order=("prior",), changes=[{"symbol": "direct"}])
    atlas = dict(invalid=["invalid"], decisions={"archive": {}})
    args = dict(
        previous=dict(decisions={}, audits={"checked": {}}),
        prism=dict(decisions={"script": {}}, vetoes={"shadow": {}}),
    )
    case = dict(
        decisions={"removed": {}},
        safety={"other": {}},
        vetoes={"unsafe": {}},
        orders={"combined": ["selected"]},
    )
    ids = (
        "old prior direct invalid archive checked script shadow removed other unsafe selected free"
    ).split()
    assert candidates(old, ids, atlas, args, case) == ["free"]


@pytest.mark.parametrize("call", ["Pen()\nawait later()", "Pen()\nasync with x:\n    pass"])
def test_invalid_synchronous_test(call):
    assert not run(sample(call))["claims"]


def test_nonliteral_effect_in_sibling_registration():
    def edit(files, side):
        files[TEST] = (
            "import pytest\n"
            + files[TEST]
            + ("\n@pytest.mark.parametrize('v',[{[]:1}])\ndef test_broken(v): pass\n")
        )

    assert not run(sample(edit=edit))["claims"]


def test_unpaired_guard_input_does_not_borrow_the_other_side():
    def edit(files, side):
        if side == "head":
            files["src/press/__init__.py"] = ""

    assert not run(sample(edit=edit))["claims"]


def test_provider_cannot_also_be_a_package_containing_the_test():
    from scripts.check_prism import authored_runner

    pair, change, _, _ = sample(imports="from src.press.motor import Printer as Pen", origin="")
    nested = "src/press/motor/test_print.py"
    for snapshot in (pair.base, pair.head):
        snapshot.files["src/press/motor/__init__.py"] = ""
        snapshot.files[nested] = snapshot.files.pop(TEST)
    assert not run((pair, change, [nested + "::test_print"], authored_runner(pair)))["claims"]


def test_invalid_eager_union_prevents_class_creation():
    assert not run(sample(code=CODE.replace("enabled=True", "enabled: None | None=True")))["claims"]


@pytest.mark.parametrize("mark", ["'wrong', [1]", "'v', []", "'v', [1], indirect=True", "[], [1]"])
def test_unverified_sibling_collection(mark):
    def edit(files, side):
        files[TEST] = (
            "import pytest\n"
            + files[TEST]
            + f"\n@pytest.mark.parametrize({mark})\ndef test_other(v): pass\n"
        )

    assert not run(sample(edit=edit))["claims"]

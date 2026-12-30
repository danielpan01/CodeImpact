"""A search counts the branch scripts that still have to run, exactly up to its limit."""

from pathlib import Path

import pytest

AGREE = dict.fromkeys(("reach", "avoid"), lambda *given: None)
LIFT, NAME = "tests/test_crane.py::test_lift", "tests/test_crane.py::test_name"


def gates(count, indent="    "):
    """`count` conditions that nobody can decide. Together they give 2 ** count scripts."""
    lines = (f"if os.environ.get('GATE_{i}'):\n{indent}    steps.append({i})" for i in range(count))
    return indent + f"\n{indent}".join(["steps = []", *lines]) + "\n"


def crane(body, tests="def test_lift():\n    assert lift(1) >= 1\n"):
    files = {
        "dock/__init__.py": "",
        "dock/crane.py": f"import os\n\n\ndef lift(load):\n{body}    return load + 1\n\n\n"
        f"def name(load):\n{body}    return 'crane'\n",
        "tests/test_crane.py": "import pytest\n\nfrom dock.crane import lift, name\n\n\n"
        f"{tests}\n\ndef test_name():\n    assert name(1) == 'crane'\n",
    }
    return files, files | {"dock/crane.py": files["dock/crane.py"].replace("load + 1", "load + 2")}


@pytest.fixture(autouse=True)
def study_modules_are_importable(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def claim(monkeypatch):
    """The claim of one test and the number of scripts that ran for it."""
    from scripts import operation_arms as arms
    from scripts import operation_bypass, operation_harness
    from scripts.operation_contract import LIMITS

    def run(files, test, selected=False, **limits):
        for name, value in limits.items():
            monkeypatch.setitem(LIMITS, name, value)
        ran, trace = [], operation_harness.trace

        def counting(*args, **kwargs):
            ran.append("blind" if kwargs.get("blind") else bool(kwargs.get("wary")))
            return trace(*args, **kwargs)

        for owner in (operation_harness, operation_bypass):
            monkeypatch.setattr(owner, "trace", counting)
        given = dict(
            tests=[LIFT, NAME],
            direct=[],
            parent=[test] if selected else [],
            evidence={test: "resolved"} if selected else {},
            protected=[],
            withdrawn=[],
            settings=dict(base=None, head=None),
        )
        found = arms.study(*files, given, tests=[test], checks=AGREE)[test]
        monkeypatch.undo()
        return found, ran.count(False), ran.count(True)

    return run


def test_an_arrival_search_may_use_its_whole_limit(claim):
    files = crane(gates(4))
    found, ordinary, _ = claim(files, LIFT, paths=16)
    assert found["record"]["claim"] == "reach" and ordinary == 2 * 16
    found, ordinary, _ = claim(files, LIFT, paths=15)
    assert found["record"] is None and ["reach", "branch limit"] in found["open"]
    assert ordinary <= 15


def test_a_complete_search_may_use_its_whole_limit(claim):
    files = crane(gates(4))
    found, _, wary = claim(files, NAME, selected=True, scripts=16)
    assert found["record"]["claim"] == "avoid" and wary == 2 * 16
    found, _, wary = claim(files, NAME, selected=True, scripts=15)
    assert found["record"] is None and ["paths", "script limit"] in found["open"]
    assert wary <= 15


@pytest.mark.parametrize("selected", [False, True])
def test_a_script_with_too_many_open_choices_ends_the_search_at_once(claim, selected):
    """Every open choice of the first script is one more script that has to run."""
    from scripts.operation_contract import LIMITS

    test = NAME if selected else LIFT
    found, ordinary, wary = claim(crane(gates(LIMITS["scripts"] + 1)), test, selected)
    assert found["record"] is None
    assert ordinary == 1 and wary == int(selected)


def test_a_later_row_is_still_tried_after_a_row_beyond_the_limit(claim):
    body = "    if load:\n" + gates(6, "        ")
    rows = "@pytest.mark.parametrize('load', [1, 0])\n"
    tests = f"{rows}def test_lift(load):\n    assert lift(load) >= 1\n"
    found, _, _ = claim(crane(body, tests), LIFT, paths=8)
    assert found["record"]["claim"] == "reach"
    assert found["record"]["row"] == 1

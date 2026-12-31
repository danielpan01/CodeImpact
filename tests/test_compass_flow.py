"""Counterexamples for conditional plugin loading and repeated collection."""

import sys
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import compass_entry as entry  # noqa: E402
from scripts import compass_entry_check as check
from scripts import compass_runtime
from scripts import operation_arms as arms  # noqa: E402

CONF = "tests/conftest.py"
PLUGIN = "src/gizmo/providers.py"
TEST = "tests/test_units.py"
META = '[project.entry-points.pytest11]\ngizmos = "gizmo.providers"\n'
BODY = """import pytest
def piece():
    return 1

@pytest.fixture
def unit():
    return piece()

@pytest.fixture
def copied(unit):
    return unit

@pytest.fixture
def make():
    def build(on):
        if on:
            return piece()
    return build
"""
SUITE = """def test_plain(copied):
    assert copied

def test_call(make):
    assert make(True)

def test_skip(make):
    assert make(False) is None

def test_store(make):
    f = make
"""
PLAIN, CALL, SKIP, STORE = [TEST + "::test_" + x for x in ["plain", "call", "skip", "store"]]


def example():
    b = {
        CONF: "pytest_plugins = 'pytester'\n",
        PLUGIN: BODY,
        TEST: SUITE,
        "src/gizmo/__init__.py": "",
    }
    cfg = dict(texts={"pyproject.toml": META}, tree={})
    args = dict(
        tests=[PLAIN, CALL, SKIP, STORE],
        direct=[],
        parent=[],
        evidence={},
        protected=[],
        withdrawn=[],
        settings=dict(base=cfg, head=deepcopy(cfg)),
    )
    return b, b | {PLUGIN: BODY.replace("return 1", "return 2")}, args


def test_two_channels():
    b, h, g = example()
    records = entry.study(b, h, g)
    assert {s: r["route"] for s, r in records.items()} == {PLAIN: "fixture", CALL: "factory"}
    for sid, r in records.items():
        assert check.verify(b, h, g, sid, r)
        assert not check.verify(b, h, g, sid, r | {"extra": None})
        assert not check.verify(b, h, g, STORE, r)
        assert not check.verify(h, b, g, sid, r)
        assert not check.verify(b, h, g, sid, r | {"route": "wrong"})
        bad = deepcopy(r)
        bad["proof"]["head"]["arrivals"][0]["span"][0] += 1
        assert not check.verify(b, h, g, sid, bad)
    assert entry.study(b, h, g | {"withdrawn": [CALL], "direct": [PLAIN]}) == {}


@pytest.mark.parametrize(
    "problem",
    [
        "override",
        "conflict",
        "dynamic",
        "hooks",
        "multiple",
        "ambiguous",
        "missing",
        "disabled",
        "mutate",
        "shadow",
        "no config",
    ],
)
@pytest.mark.parametrize("side", ["base", "head"])
def test_activation_must_be_established(side, problem):
    b, h, g = example()
    f = b if side == "base" else h
    cfg = g["settings"][side]["texts"]
    if problem == "override":
        f[TEST] += "\nimport pytest\n@pytest.fixture\ndef unit(): return 0"
    if problem == "ambiguous":
        f["gizmo/providers.py"] = BODY
    if problem == "hooks":
        f[PLUGIN] += "\ndef pytest_collection_modifyitems(items): items.clear()"
    if problem == "mutate":
        f[PLUGIN] += "\ndef pytest_configure(config): globals().clear()"
    if problem == "multiple":
        cfg["pyproject.toml"] += 'x = "gizmo.other"'
    if problem == "dynamic":
        f[CONF] = "pytest_plugins = load()"
    if problem == "disabled":
        cfg["pyproject.toml"] += '[tool.pytest.ini_options]\naddopts="-p no:gizmos"'
    if problem == "conflict":
        cfg["pytest.ini"] = "[pytest]\n"
    if problem == "missing":
        del f[PLUGIN]
    if problem == "shadow":
        f["pytest.py"] = ""
    if problem == "no config":
        g["settings"][side] = None
    assert not entry.study(b, h, g)
    assert not check.verify(b, h, g, PLAIN, entry.study(*example())[PLAIN])


def test_permutation_and_renaming():
    b, h, g = example()

    def rename(f):
        return {p: s.replace("piece", "product") for p, s in reversed(f.items())}

    result = entry.study(rename(b), rename(h), g)
    assert set(result) == {PLAIN, CALL}
    assert check.verify(rename(b), rename(h), g, CALL, result[CALL])


def test_refusals_are_local_and_unchanged():
    b, h, g = example()
    g.update(parent=[PLAIN, SKIP], evidence={PLAIN: "conservative", SKIP: "conservative"})

    def compare(stub):
        left, right = (f | {TEST: stub + SUITE} for f in (b, h))
        counts = {}
        actual = compass_runtime.study(left, right, g, stats=counts)
        assert actual == arms.study(left, right, g)
        return counts.get("skipped", 0)

    problem = "class Meta(type): pass\nclass Cat(metaclass=Meta): pass\n"
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(compare, [problem, "", problem, ""])) == [4, 0, 4, 0]


@pytest.mark.parametrize(
    "text",
    [
        "from other import pytest_plugins",
        "from x import pytest_configure",
        "def unit(): return 0",
        """class Options:
    active=False
def pytest_addoption(other):
    other.addoption('--new',action='store_true',dest='switch')
def pytest_configure(y):
    Options.active=y.option.switch""",
    ],
)
def test_secondary_registrations(text):
    left, right, args = example()
    for f in (left, right):
        f[PLUGIN] += "\n" + text + "\n"
    assert entry.study(left, right, args) == {}


def test_activation_settings():
    b, h, g = example()
    for side in g["settings"].values():
        side["texts"]["tox.ini"] = "[pytest]\naddopts = -p no:gizmos"
    assert entry.study(b, h, g) == {}


def test_unrelated_class_namespace_does_not_replace_a_module_fixture():
    before, after, inputs = example()
    for f in (before, after):
        f[PLUGIN] += "\nclass Parts:\n    def unit(self): return None\n"
    assert set(entry.study(before, after, inputs)) == {PLAIN, CALL}


@pytest.mark.parametrize(
    "effect",
    [
        "import sys\nsys.path.reverse()",
        "import os\nos.environ['SWITCH']='on'",
        "def change(a=some_setup()): pass",
    ],
)
def test_earlier_plugin_activation_cannot_cross_unverified_initialization(effect):
    left, right, g = example()
    for files in (left, right):
        files[TEST] = effect + "\n" + files[TEST]
    assert not entry.study(left, right, g)

"""Bilateral exclusions. Each invalidation keeps the earlier analyzer's recommendation."""

from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

SID = "test_api.py::test_read"
PROVIDER = "def compute(n=2):\n    return n + 1\n"
CLIENT = """from api import compute as f

def test_read():
    assert callable(f)
    assert f.__name__ == 'compute'

def test_enter():
    assert f(1)
"""


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import http_dispatch, scope_body, transfer_reference

    return scope_body, http_dispatch, transfer_reference.settings()[0]


def example(client=CLIENT, provider=PROVIDER, package=False, extra=None):
    path = "api/core.py" if package else "api.py"
    files = {path: provider, "test_api.py": client, **(extra or {})}
    if package:
        files["api/__init__.py"] = "from .core import compute\n"
    return AnalysisRequest(
        base={"files": files},
        head={"files": files | {path: provider.replace("n + 1", "n + 2")}},
    )


def inspect(api, pair):
    rules, engine, settings = api
    report = engine.Experiment({}).analyze(pair, **settings)
    return rules.decide(pair, report)


@pytest.mark.parametrize("package", [False, True])
def test_observing_an_imported_function_does_not_enter_its_body(api, package):
    pair = example(package=package)
    result = inspect(api, pair)
    row = result[SID]
    assert row["remove"]
    assert row["before"]["definition"] == ["api/core.py" if package else "api.py", 1, 2]
    assert row["after"]["test"] == ["test_api.py", 3, 5]
    assert not result.get("test_api.py::test_enter", {}).get("remove")
    for snap in (pair.base, pair.head):
        snap.files = dict(reversed(snap.files.items()))
    assert inspect(api, pair) == result


@pytest.mark.parametrize(
    "prefix",
    [
        "x = compute()\n",
        "class X:\n    a = compute()\n",
        "def run(callback=compute()): pass\n",
        "def run(x: compute()): pass\n",
        "from elsewhere import *\n",
        "def __getattr__(name): return compute()\n",
        "@wrap\n",
    ],
)
def test_eager_or_unknown_setup_keeps_selection(api, prefix):
    pair = example(provider=prefix + PROVIDER if prefix.startswith("@") else PROVIDER + prefix)
    assert not inspect(api, pair).get(SID, {}).get("remove")


@pytest.mark.parametrize(
    "change",
    [
        "f(1)",
        "g = f\n    assert g(2)",
        "assert f.__code__",
        "assert f.__doc__",
        "assert callable(f)\n    opaque()",
        "assert f() or True",
    ],
)
def test_second_route_or_reflection(api, change):
    client = CLIENT.replace("assert callable(f)", change)
    assert not inspect(api, example(client)).get(SID, {}).get("remove")


@pytest.mark.parametrize(
    "extra",
    [
        "import pytest\n@pytest.fixture(autouse=True)\ndef supply(): f()\n",
        "def pytest_generate_tests(m): f()\n",
        "f = another\n",
        "def setup_function(): f()\n",
        "from api import compute as f\n",
        "def callable(x): return x()\n",
    ],
)
def test_collection_and_rebinding(api, extra):
    assert not inspect(api, example(CLIENT + extra)).get(SID, {}).get("remove")


def test_exhaustion_deletion_and_one_sided_change(api, monkeypatch):
    for extra in ({"conftest.py": "import api\n"}, {"test_more.py": "def test_more(): bad()\n"}):
        pair = example(extra=extra)
        if "conftest.py" in extra:
            assert not inspect(api, pair).get(SID, {}).get("remove")
        pair.head.files.pop(next(iter(extra)))
        assert not inspect(api, pair).get(SID, {}).get("remove")
    pair = example()
    pair.head.files["test_api.py"] = CLIENT.replace("callable(f)", "f()")
    assert not inspect(api, pair).get(SID, {}).get("remove")
    monkeypatch.setattr(api[0], "MAX_FILES", 1)
    assert not inspect(api, example()).get(SID, {}).get("remove")


def test_package_alias_or_import_rebound_on_one_side(api):
    pair = example(package=True)
    pair.head.files["api/__init__.py"] += "compute = other\n"
    assert not inspect(api, pair).get(SID, {}).get("remove")


def test_unlocked_decorator_is_a_different_closure(api):
    from scripts import wrapper_controls as controls

    for name in ("unlocked", "disabled", "miss", "shadow", "reassigned", "opaque", "setup"):
        pair, _ = controls.examples()[name]
        result = inspect(api, pair)
        assert bool(result.get(controls.TEST, {}).get("remove")) == (
            name in {"unlocked", "disabled"}
        )
    pair, _ = controls.examples()["unlocked"]
    pair.head.files[controls.LIB] = pair.head.files[controls.LIB].replace(
        "if k not in cache:", "if k in cache:"
    )
    assert not inspect(api, pair).get(controls.TEST, {}).get("remove")


@pytest.mark.parametrize(
    "hook", ["teardown_module", "teardown_function", "tearDownModule", "pytest_sessionfinish"]
)
def test_unmodeled_collection_cleanup(api, hook):
    from scripts import wrapper_controls as controls

    pair, _ = controls.examples()["unlocked"]
    for snap in (pair.base, pair.head):
        snap.files[controls.CLIENT] += (
            f"\ndef {hook}(arg):\n    api.remember({{}},lock=arg)(identity)(1)\n"
        )
    assert not inspect(api, pair).get(controls.TEST, {}).get("remove")


def test_conftest_cannot_be_a_binding_only_source(api):
    pair = example(package=True)
    for snap in (pair.base, pair.head):
        snap.files["conftest.py"] = snap.files.pop("api/core.py")
        del snap.files["api/__init__.py"]
        snap.files["test_api.py"] = CLIENT.replace("from api", "from conftest")
    assert not inspect(api, pair).get(SID, {}).get("remove")


def test_do_not_certify_a_malformed_edit(api):
    pair = example()
    pair.head.files["api.py"] += "    break\n"
    assert not inspect(api, pair).get(SID, {}).get("remove")

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import operation_arms as arms
from scripts import operation_harness
from scripts import relay_runtime as runtime


def scenario(prefix=""):
    names = [f"test_a.py::test_{i}" for i in range(5)]
    source = (
        prefix
        + "from app import calc\n"
        + "".join(f"def test_{i}(): calc({i})\n" for i in range(5))
    )
    base = {"test_a.py": source, "app.py": "def calc(i): return 1"}
    head = base | {"app.py": "def calc(i): return 2"}
    return (
        base,
        head,
        dict(
            tests=names,
            direct=[],
            parent=names[:3],
            evidence=dict.fromkeys(names[:3], "resolved"),
            settings=dict(base=None, head=None),
            protected=[],
            withdrawn=[],
        ),
    )


BAD = "class Meta(type): pass\nclass Bad(metaclass=Meta): pass\n"


def test_capture_only_actual_failure():
    saved = operation_harness.Delivery

    def check(prefix):
        data = scenario(prefix)
        stats = {}
        actual = runtime.study(*data, stats=stats)
        assert actual == arms.study(*data)
        return stats.get("hits", 0)

    with ThreadPoolExecutor(2) as pool:
        assert list(pool.map(check, [BAD, "", BAD, ""])) == [6, 0, 6, 0]
    assert operation_harness.Delivery is saved


@pytest.mark.parametrize(
    "prefix",
    ["", "import os\nif os.getenv('X'):\n    pass\n", "def missing(:\n", "import pytest\n"],
)
def test_order_settings_contamination(prefix):
    base, head, inputs = scenario(prefix)
    for which in (None, dict(tree={}, texts={"pytest.ini": "[pytest]\n"})):
        inputs["settings"]["head"] = which
        assert runtime.study(dict(reversed(base.items())), head, inputs) == arms.study(
            base, head, inputs
        )


def test_no_probe_on_first_request():
    stats = {}
    runtime.study(*scenario(BAD), tests=["test_a.py::test_0"], stats=stats)
    assert not stats.get("hits")
    assert stats["collected"] == 2


def test_recover_after_exhaustion(monkeypatch):
    with monkeypatch.context() as m:
        m.setitem(operation_harness.LIMITS, "steps", 1)
        stats = {}
        assert runtime.study(*scenario(), stats=stats) == arms.study(*scenario())
        assert not stats.get("hits")
    assert runtime.study(*scenario()) == arms.study(*scenario())

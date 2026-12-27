"""Negative evidence controls. All code examples are inert snapshot strings."""

from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

SID = "test_store.py::test_order"
TARGET = "store.py::Book.register.attach.decorated"
STORE = """class Book:
    def register(self, **values):
        def attach(fn):
            def decorated(**kw):
                for KEY in values:
                    item = values[KEY]
            return decorated
        return attach
"""
TEST = """from store import Book as Ledger

def test_order():
    book = Ledger()
    @book.register(flag=True)
    def stamp(): pass
    stamp()
"""


@pytest.fixture
def callable_api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import horizon_callable

    return horizon_callable


def pair():
    return AnalysisRequest.model_validate(
        {
            k: dict(files={"store.py": STORE.replace("KEY", key), "test_store.py": TEST})
            for k, key in (("base", "before"), ("head", "after"))
        }
    )


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "change",
    [
        "class Ledger: pass",
        "async def Ledger(): pass",
        "del values",
        "def values(): pass",
        "class values: pass",
        "try: pass\n                except Exception as values: pass",
        "missing deque",
        "shadowed wraps",
    ],
)
def test_unreachable_wrapper(callable_api, side, change):
    sample = pair()
    row = callable_api.prove(sample, SID, TARGET)
    assert row
    callable_api.verify(sample, SID, TARGET, row)
    files = getattr(sample, side).files
    source = files["store.py"]
    if "Ledger" in change:
        files["test_store.py"] += f"    {change}\n"
    elif change == "missing deque":
        files["store.py"] = source.replace(
            "class Book:", "class Book:\n    def __init__(self): self.q = defaultdict(deque)"
        )
    elif change == "shadowed wraps":
        files["store.py"] = "from functools import wraps\n" + source.replace(
            "attach(fn)", "attach(wraps)"
        ).replace("def decorated", "@wraps(wraps)\n            def decorated")
    else:
        files["store.py"] = source.replace(
            "            return decorated",
            f"                {change}\n            return decorated",
        )
    assert callable_api.prove(sample, SID, TARGET) is None
    with pytest.raises(ValueError):
        callable_api.verify(sample, SID, TARGET, row)


@pytest.mark.parametrize("side", ["base", "head"])
def test_importing_invalid_provider_blocks_package_cut(monkeypatch, side):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import horizon_package, review_atlas
    from scripts.atlas_core import Context

    sample = review_atlas.example()
    test = review_atlas.TEST
    target = review_atlas.TARGET
    for snap in (sample.base, sample.head):
        files = snap.files
        files["market/compute.py"] = "def measure(items): return len(items)"
        files["tests/test_volume.py"] = """import unittest
from market import measure as count
class Parcel(unittest.TestCase):
    def test_many(self):
        entry = [count][0]
        self.assertEqual(entry([1]) if True else entry.submit(1)(2), 1)
"""
    proof = horizon_package.certificate(Context(sample), test, target)
    horizon_package.validate(Context(sample), test, target, proof)
    files = getattr(sample, side).files
    # Successful AST parsing cannot establish successful compilation at import.
    old_return = "return 11" if side == "base" else "return 18"
    files["market/apps.py"] = files["market/apps.py"].replace(old_return, "return await row")
    with pytest.raises(ValueError):
        horizon_package.certificate(Context(sample), test, target)
    with pytest.raises(ValueError):
        horizon_package.validate(Context(sample), test, target, proof)

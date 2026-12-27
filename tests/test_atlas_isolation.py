from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import atlas_isolation

    return atlas_isolation


def files():
    return {
        "market/__init__.py": "from market.apps import *\nfrom market.compute import *\n",
        "market/apps.py": "def register(kind):\n def label(row):\n  return 11\n return label\n",
        "market/compute.py": "def volume(items):\n return len(items)\n",
        "tests/test_volume.py": "import unittest\nfrom market import volume as "
        "count\nclass Parcel(unittest.TestCase):\n def test_many(self):\n  "
        "self.assertEqual(count([2]),1)\n",
        "tests/__init__.py": "",
    }


def attempt(api, change=lambda x: x, *, side="head", rev=False):
    old = files()
    new = files()
    new["market/apps.py"] = new["market/apps.py"].replace("11", "18")
    change(new if side == "head" else old)
    if rev:
        new = dict(reversed(new.items()))
    pair = AnalysisRequest.model_validate(dict(base=dict(files=old), head=dict(files=new)))
    return api.prove(
        api.Context(pair),
        "tests/test_volume.py::Parcel.test_many",
        "market/apps.py::register.label",
    )


@pytest.mark.parametrize("rev", [True, False])
def test_disjoint_export(api, rev):
    assert attempt(api, rev=rev)["action"] == "exclude"


@pytest.mark.parametrize("side", ["head", "base"])
@pytest.mark.parametrize(
    "path,code",
    [
        ("market/__init__.py", "register(1)\n"),
        ("market/__init__.py", "from market.apps import register as volume\n"),
        ("market/compute.py", "from .apps import register\n"),
        ("market/compute.py", "getattr(volume, 'attr')\n"),
        ("market/apps.py", "__all__ = build()\n"),
        ("market/apps.py", "def volume(items): return register(1)\n"),
        ("market/apps.py", "@register(1)\ndef boot(): pass\n"),
        ("market/apps.py", "class Trigger:\n callback=register('a')\n"),
        ("tests/__init__.py", "from market.apps import register\nregister(1)\n"),
        ("tests/test_volume.py", "  from market import register\n  register(1)\n"),
        ("tests/test_volume.py", "  count.__globals__['secret']()\n"),
        ("tests/test_volume.py", "  import sys\n"),
        ("tests/conftest.py", "import pytest\n"),
    ],
)
def test_open_alternative(api, side, path, code):
    def mutate(src):
        src[path] = src.get(path, "") + code

    assert attempt(api, mutate, side=side)["action"] == "retain"


@pytest.mark.parametrize(
    "addition",
    [
        "from market import register\n",
        "import market.apps\n",
        "from market import *\n",
        "import os\n",
        "pytest_plugins = ['third_party']\n",
    ],
)
def test_unchanged_competing_path(api, addition):
    f = files()
    f["tests/test_volume.py"] = addition + f["tests/test_volume.py"]
    pair = AnalysisRequest.model_validate(
        {
            k: dict(files={p: s.replace("11", v) for p, s in f.items()})
            for k, v in (("base", "11"), ("head", "14"))
        }
    )
    assert (
        api.prove(
            api.Context(pair),
            "tests/test_volume.py::Parcel.test_many",
            "market/apps.py::register.label",
        )["action"]
        == "retain"
    )


@pytest.mark.parametrize(
    "code",
    [
        "from typing import TypeVar\n"
        "T=TypeVar('T')\n"
        "class Generic:\n"
        " def __class_getitem__(cls,x):\n"
        "  register(2)(x)\n"
        "  return object\n"
        "class Apply(Generic[T]): pass\n",
        "class Parent:\n def __init_subclass__(cls): register(2)(cls)\nclass Child(Parent): pass\n",
        "class Hook:\n def __class_getitem__(cls,item): return register(0)(item)\n",
    ],
)
def test_active_class_protocol(api, code):
    f = files()
    f["market/apps.py"] += code
    pair = AnalysisRequest.model_validate(
        {
            k: dict(files={p: s.replace("11", v) for p, s in f.items()})
            for k, v in (("base", "11"), ("head", "14"))
        }
    )
    assert (
        api.prove(
            api.Context(pair),
            "tests/test_volume.py::Parcel.test_many",
            "market/apps.py::register.label",
        )["action"]
        == "retain"
    )


@pytest.mark.parametrize(
    ("value", "call", "outcome"),
    [
        ("[0]", "edit(counts)", "exclude"),
        ("counter", "edit(counts)", "retain"),
        ("[0]", "edit(other)", "retain"),
        ("[0]", "edit(counts)\n  edit(other)", "retain"),
        ("[0]", "return edit", "retain"),
        ("[0]", "counts=other\n  edit(counts)", "retain"),
    ],
)
def test_nested_local_mutation(api, value, call, outcome):
    src = files()
    src["tests/test_volume.py"] += f""" def test_increment(self):
  counts={value}
  def edit(n):
   n[0]+=1
  {call}
"""
    pair = AnalysisRequest.model_validate(
        {
            k: dict(files={p: s.replace("11", v) for p, s in src.items()})
            for k, v in (("base", "11"), ("head", "15"))
        }
    )
    assert (
        api.prove(
            api.Context(pair),
            "tests/test_volume.py::Parcel.test_many",
            "market/apps.py::register.label",
        )["action"]
        == outcome
    )


@pytest.mark.parametrize(
    "stmt",
    [
        "match count:\n   case object(__globals__=g): "
        "g['__builtins__']['__import__']('market').register(2)",
        "match count:\n   case object(__globals__=g): "
        "g['__builtins__']['__import__']('market').__dict__",
        "match count:\n   case object(__globals__=g): g['__builtins__']['exec'](source)",
    ],
)
def test_hidden_attribute_lookup(api, stmt):
    f = files()
    f["tests/test_volume.py"] += "  " + stmt + "\n"
    pair = AnalysisRequest.model_validate(
        {
            k: dict(files={p: s.replace("11", v) for p, s in f.items()})
            for k, v in (("base", "11"), ("head", "14"))
        }
    )
    assert (
        api.prove(
            api.Context(pair),
            "tests/test_volume.py::Parcel.test_many",
            "market/apps.py::register.label",
        )["action"]
        == "retain"
    )

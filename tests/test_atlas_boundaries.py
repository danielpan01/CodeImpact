"""Independent one-sided attacks on Atlas startup, scope and collection obligations."""

import ast
import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
F = "rest_dataclasses/serializers.py"
G = "arxiv/__init__.py"
R = "apiman/flask.py"
CF = "tests/test_serializers.py"
CG = "tests/test_download.py"
CR = "tests/test_examples.py"
APP = "examples/_flask.py"
SOURCES = {
    "framework": (
        "life_fields",
        CF + "::TestModelSerializer.test_happy_path",
        F + "::DataclassSerializer.get_default_field_names",
    ),
    "generator": (
        "life_feed",
        CG + "::TestDownload.test_download_from_query",
        G + "::Client.__try_parse_feed",
    ),
    "registration": ("safe_register", CR + "::test_flask", R + "::Apiman.init_app"),
}


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import atlas_framework, atlas_prerequisites

    return atlas_framework, atlas_prerequisites


def captured(api, kind):
    case, sid, target = SOURCES[kind]
    folder = "safe-runner-v1" if kind == "registration" else "lifecycle-flow-v1"
    raw = json.loads((ROOT / "datasets" / folder / "screen" / (case + ".json")).read_bytes())
    ctx = api[0].Context(
        AnalysisRequest.model_validate(raw["inputs"]), raw["review_data"], raw["revisions"]
    )
    return ctx, sid, target


@pytest.mark.parametrize(
    "kind,expected", [("framework", 17), ("generator", 3), ("registration", 6)]
)
def test_existing_driver_paths_still_supported(api, kind, expected):
    ctx, sid, target = captured(api, kind)
    path, _, case = sid.rpartition("::")
    tests = [
        n.name
        for n in ast.walk(ctx.base.tree(path))
        if isinstance(n, ast.FunctionDef) and n.name.startswith("test")
    ]
    witnessed = []
    for key in tests:
        test = path + "::" + case.removesuffix(case.split(".")[-1]) + key
        row = api[0].prove(ctx, test, target, kind)
        if row["action"] != "add":
            continue
        for rev in (ctx.base, ctx.head):
            api[1].check_entry(rev, test, target, kind)
        witnessed.append(test)
    assert sid in witnessed and len(witnessed) == expected


@pytest.mark.parametrize(
    "kind,path,old,new",
    [
        ("framework", F, "import copy", "import copy\nimport optional_missing"),
        ("framework", F, "import copy", "from typing import Missing\nimport copy"),
        ("framework", F, "int: fields.IntegerField,", "unknown: fields.IntegerField,"),
        ("framework", F, "fields.CharField,", "fields.GhostField,"),
        (
            "framework",
            F,
            "def get_fields(self):",
            "def __classcell__(self): pass\n\n    def get_fields(self):",
        ),
        (
            "framework",
            F,
            "def get_fields(self):",
            "def __eq__(self,other): raise TypeError\n\n    def get_fields(self):",
        ),
        (
            "framework",
            F,
            "def get_fields(self):",
            "def broken(self,*args: Unknown): pass\n\n    def get_fields(self):",
        ),
        ("framework", F, "if depth is not None:", "while depth is not None:"),
        (
            "framework",
            F,
            "def get_extra_kwargs(self):",
            "def get_extra_kwargs(self,**keys: Missing):",
        ),
        (
            "framework",
            "rest_dataclasses/__init__.py",
            "from .__version__",
            "raise RuntimeError\nfrom .__version__",
        ),
        (
            "framework",
            "rest_dataclasses/__version__.py",
            "__author__ =",
            "missing_dependency()\n__author__ =",
        ),
        (
            "framework",
            "rest_dataclasses/utils.py",
            "def _django_to_drf",
            "raise ValueError\ndef _django_to_drf",
        ),
        (
            "framework",
            "rest_dataclasses/utils.py",
            "def _django_to_drf(e)",
            "def _django_to_drf(e = unknown())",
        ),
        ("framework", CF, 'RED = "red"', "mro = 'red'"),
        ("framework", CF, "class User:", "class User:\n    __classcell__ = 1"),
        (
            "framework",
            CF,
            "serializer.is_valid(raise_exception=True)",
            "serializer.is_valid(raise_exception=True)\n        def DataclassSerializer(): pass",
        ),
        (
            "framework",
            CF,
            "serializer.is_valid(raise_exception=True)",
            "serializer.is_valid(raise_exception=True)\n        import missing as User",
        ),
        ("framework", CF, "class Meta:", "class Meta:\n                User = 5"),
        (
            "framework",
            "tests/__init__.py",
            "import django\n",
            "import django\nfrom django import bad as other\n",
        ),
        ("generator", G, "class Result(object):", "class Result(object):\n    raise RuntimeError"),
        (
            "generator",
            G,
            "class Result(object):",
            "class Result(object):\n    class __slots__: pass",
        ),
        (
            "generator",
            G,
            "class Result(object):",
            "class Result(object):\n    def trigger(self,arg=missing()):pass",
        ),
        (
            "generator",
            G,
            "class Client(object):",
            "class Client(object):\n    def trigger(self,arg=[missing()]):pass",
        ),
        (
            "generator",
            G,
            "class Client(object):",
            "class Client(object):\n    def trigger(self,arg=missing.value):pass",
        ),
        ("generator", G, "class Client(object):", "class Client(object):\n    __slots__: int=1"),
        (
            "generator",
            G,
            "class Client(object):",
            "class Client(object):\n    def __set_name__(self):pass",
        ),
        ("generator", G, "import requests", "import requests\nimport external"),
        (
            "generator",
            G,
            "from datetime import datetime",
            "from datetime import missing as datetime",
        ),
        ("generator", G, "class SortOrder(Enum):", "class SortOrder(Enum):\n    mro='bad'"),
        (
            "generator",
            G,
            "resp = self._session.get",
            "def logger(): pass\n        resp = self._session.get",
        ),
        (
            "generator",
            G,
            "self._session = requests.Session()",
            "self._session = requests.Session()\n        requests = None",
        ),
        (
            "generator",
            G,
            "feed = self._parse_feed(page_url, first_page=True)",
            "feed = self._parse_feed(page_url, first_page=True)\n        import other as self",
        ),
        (
            "generator",
            G,
            "class Client(object):",
            "class Client(object):\n    def __init_subclass__(self):pass",
        ),
        (
            "generator",
            CG,
            "class TestDownload(unittest.TestCase):",
            "class TestDownload(unittest.TestCase):\n    def __new__(self): raise RuntimeError",
        ),
        (
            "generator",
            CG,
            "class TestDownload(unittest.TestCase):",
            "class TestDownload(unittest.TestCase):\n    def classmethod(self): raise RuntimeError",
        ),
        (
            "generator",
            CG,
            "class TestDownload(unittest.TestCase):",
            "class TestDownload(unittest.TestCase):\n    def __unittest_skip__(self): pass",
        ),
        (
            "generator",
            CG,
            "self.fetched_result_with_slash",
            "def next(x):return 0\n        self.fetched_result_with_slash",
        ),
        ("generator", "arxiv/arxiv.py", "warnings.warn(", "warnings.warn(42) #"),
        ("registration", R, "app: Flask", "app: Missing"),
        (
            "registration",
            R,
            "class Apiman(_Apiman):",
            "class Apiman(_Apiman):\n    def bad(self, a: Unknown):pass",
        ),
        (
            "registration",
            R,
            "class Apiman(_Apiman):",
            "class Apiman(_Apiman):\n    def bad(self, a: typing.Optional[int,str]):pass",
        ),
        (
            "registration",
            R,
            "class Apiman(_Apiman):",
            "class Apiman(_Apiman):\n    def bad(self, a: typing.Missing):pass",
        ),
        ("registration", R, "from .base", "from .missing import other\nfrom .base"),
        ("registration", R, "import typing", "from flask import Unknown\nimport typing"),
        ("registration", R, "import typing", "from flask import Request as str\nimport typing"),
        ("registration", APP, "import pytest", "from flask import Phantom\nimport pytest"),
        ("registration", CR, "from examples", "from examples import missing\nfrom examples"),
        ("registration", "examples/_bottle.py", "import os", "raise RuntimeError\nimport os"),
        (
            "registration",
            "examples/_falcon.py",
            "import pytest",
            "from examples import _flask\nimport pytest",
        ),
        ("registration", "apiman/base.py", "class Apiman:", "class Apiman:\n    INVALID={1:{[]}}"),
        ("registration", "apiman/base.py", "class Apiman:", "class Apiman:\n    INVALID={{1}}"),
        (
            "registration",
            "apiman/base.py",
            "class Apiman:",
            "class Apiman:\n    def bad(self, arg: 'for'): pass",
        ),
    ],
)
def test_failure_in_one_revision_before_entry(api, kind, path, old, new):
    ctx, sid, target = captured(api, kind)
    files = ctx.pair.head.files
    text = files[path]
    assert old in text
    text = text.replace(old, new, 1)
    assert text != files[path]
    files[path] = text
    # A new snapshot identity ensures the source guard, not receipt mismatch, is under test.
    rev = api[0].Context(ctx.pair, ctx.extra).head
    with pytest.raises(api[0].DECLINE):
        api[1].check_entry(rev, sid, target, kind)


@pytest.mark.parametrize("kind", list(SOURCES))
def test_collision_or_runner_override(api, kind):
    c, sid, target = captured(api, kind)
    extras = dict(c.extra["head"])
    extras["pytest.ini"] = "[pytest]\naddopts = -p unknown\n"
    override = api[0].Context(c.pair, {"base": {}, "head": extras}).head
    with pytest.raises(api[0].DECLINE):
        api[1].check_entry(override, sid, target, kind)
    c.pair.head.files["src/warnings.py"] = "broken()"
    with pytest.raises(api[0].DECLINE):
        api[1].check_entry(api[0].Context(c.pair, c.extra).head, sid, target, kind)


@pytest.mark.parametrize(
    "later", ["def go(): pass", "def next(x): pass", "import x as go", "import x as next"]
)
def test_local_shadow_at_later_statement_invalidates_first_demand(api, later):
    files = {
        "test_clock.py": "from ticks import go\ndef test_due():\n next(go())\n " + later + "\n",
        "ticks.py": "def go(): yield 7\n",
    }
    pair = AnalysisRequest.model_validate(dict(base=dict(files=files), head=dict(files=files)))
    rev = api[0].Context(pair).base
    with pytest.raises(api[0].DECLINE):
        api[1].check_entry(rev, "test_clock.py::test_due", "ticks.py::go", "source")


@pytest.mark.parametrize("base", ["logger", "_DEFAULT_TIME", "SortOrder", "SortCriterion"])
def test_eager_class_base_requires_an_extensible_class(api, base):
    ctx, sid, target = captured(api, "generator")
    files = ctx.pair.head.files
    files[G] = files[G].replace("class ArxivError(Exception):", f"class ArxivError({base}):")
    assert (
        api[0].prove(api[0].Context(ctx.pair, ctx.extra), sid, target, "generator")["action"]
        == "retain"
    )


@pytest.mark.parametrize(
    "text",
    [
        "top:\n  - hello\n  nested: invalid\n",
        "top:\n  nested:\tok\n",
        "top:\n\tnested: ok\n",
        "top:\n  - ok\n  x: second\n",
    ],
)
def test_reject_malformed_yaml_before_early_registration(api, text):
    ctx, sid, target = captured(api, "registration")
    extra = dict(ctx.extra["head"])
    extra["examples/docs/dog_template.yml"] = text
    side = api[0].Context(ctx.pair, {"base": {}, "head": extra}).head
    with pytest.raises(api[0].DECLINE):
        api[1].check_entry(side, sid, target, "registration")


@pytest.mark.parametrize("bad", ["from missing import VALUE", "from .utils import missing"])
def test_relative_import_validation_precedes_target_alias(api, bad):
    ctx, sid, target = captured(api, "framework")
    files = ctx.pair.base.files
    files["rest_dataclasses/__init__.py"] += "\n" + bad + "\n"
    result = api[0].prove(api[0].Context(ctx.pair, ctx.extra), sid, target, "framework")
    assert result["action"] == "retain"


def test_startup_preparation_is_local_to_exact_revision_tree(api, monkeypatch):
    ctx, sid, target = captured(api, "generator")
    checker = api[1]
    calls = []
    original = checker._startup

    def counted(tree):
        calls.append(tree)
        return original(tree)

    monkeypatch.setattr(checker, "_startup", counted)
    checker.check_entry(ctx.base, sid, target, "generator")
    first = list(calls)
    assert first
    checker.check_entry(ctx.base, sid, target, "generator")
    assert calls == first
    checker.check_entry(ctx.head, sid, target, "generator")
    assert not set(first).intersection(calls[len(first) :])
    changed = ast.parse(ctx.head.files[G] + "\ndef invalid(): break\n")
    ctx.head.trees[G] = changed
    with pytest.raises(api[0].DECLINE):
        checker.check_entry(ctx.head, sid, target, "generator")
    assert changed in calls
    another = api[0].Context(ctx.pair, ctx.extra).base
    checker.check_entry(another, sid, target, "generator")
    assert not set(first).intersection(calls[-len(first) :])

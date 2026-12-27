"""Seeded metamorphic families. The only inputs to the analyzer are strings."""

import json
from pathlib import Path
from random import Random

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
SEEDS = (11, 73)


@pytest.fixture(autouse=True)
def search_path(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))


@pytest.mark.parametrize("seed", SEEDS)
def test_namespace(seed):
    from scripts.horizon_package import resolve

    rng = Random(seed)
    for i in range(32):
        pkg = f"dep_{rng.randrange(100000)}"
        base, get, cls, alias = rng.sample(["gold", "copper", "silver", "sand", "stone"], 4)
        items = [
            ("test_v.py", f"from {pkg} import {base} as {alias}, {cls}\nimport {pkg}.{get}\n"),
            (f"{pkg}/__init__.py", f"from .{get} import *\nfrom .{get} import {base}"),
            (f"{pkg}/{get}.py", f"def {base}(): pass\nclass {cls}: pass"),
            ("other.py", "# unrelated\n"),
        ]
        rng.shuffle(items)
        files = dict(items)
        if i % 2:
            files = {p: "# header\n" + s for p, s in files.items()}
        r = resolve(files, "test_v.py")
        assert r.names[alias] == f"{pkg}/{get}.py::{base}"
        assert r.names[cls] == f"{pkg}/{get}.py::{cls}"
        files[f"{pkg}/{get}.py"] += f"\ndef {base}(): return 1"
        with pytest.raises(ValueError):
            resolve(files, "test_v.py")


@pytest.mark.parametrize("seed", SEEDS)
def test_delivery(seed):
    from scripts.horizon_callable import prove, verify

    rng = Random(seed)
    for i in range(24):
        cls, outer, fn, wrap, obj, alias = rng.sample(
            ["Alpha", "Beta", "Gamma", "Delta", "Group", "Shape"], 6
        )
        step = " " * rng.choice([1, 2, 4])
        path = "inventory" + str(i)
        sid = "test_local.py::test_event"
        target = f"{path}.py::{cls}.{outer}.{fn}.{wrap}"
        src = f"""class {cls}:
{step}def {outer}(this, key=1):
{step * 2}def {fn}(function):
{step * 3}def {wrap}(*args, **kwargs): return VALUE
{step * 3}return {wrap}
{step * 2}return {fn}"""
        test = f"""from {path} import {cls} as {alias}
def test_event():
{step}{obj}={alias}()
{step}@{obj}.{outer}(key={i})
{step}def local(): pass
{step}stored=local
{step}stored()
"""
        pair = AnalysisRequest.model_validate(
            {
                k: dict(files={path + ".py": src.replace("VALUE", str(v)), "test_local.py": test})
                for k, v in (("base", 0), ("head", 1))
            }
        )
        row = prove(pair, sid, target)
        assert row and row["action"] == "add"
        verify(pair, sid, target, row)
        snap = rng.choice([pair.base, pair.head])
        snap.files["test_local.py"] = test.replace(
            "stored()",
            rng.choice(
                [
                    "if flag: stored()",
                    "return stored",
                    "raise ValueError()",
                    "stored(unknown)",
                    "stored = other; stored()",
                    "yield stored()",
                ]
            ),
        )
        assert prove(pair, sid, target) is None


@pytest.mark.parametrize(
    "key,path,old,new",
    [
        ("inject", "diana/scopes.py", "class Scope", "raise ValueError()\nclass Scope"),
        ("inject", "diana/injector.py", "from functools", "import missing\nfrom functools"),
        (
            "inject",
            "tests/test_injector.py",
            "import pytest",
            "from absent import fake\nimport pytest",
        ),
        ("processor", "crinkle/flow.py", "name: str", "name: unknown()"),
        (
            "processor",
            "crinkle/processor.py",
            "[[ContextSpec], bool]",
            "[[ContextSpec], unknown()]",
        ),
        ("processor", "crinkle/processor.py", "[[ContextSpec], bool]", "[[BadName], bool]"),
        ("processor", "crinkle/context.py", "class Context", "@changed\nclass Context"),
        (
            "processor",
            "crinkle/__init__.py",
            "from crinkle.context",
            "from crinkle.flow import missing\nfrom crinkle.context",
        ),
    ],
)
def test_startup_guards(key, path, old, new):
    from scripts.horizon_callable import prove

    row = json.loads((ROOT / f"datasets/atlas-v1/screen/atlas_{key}.json").read_bytes())
    pair = AnalysisRequest.model_validate(row["inputs"])
    target = (
        "crinkle/flow.py::Flow.processor.decorator"
        if key == "processor"
        else "diana/injector.py::Injector._decorator._dec._inner"
    )
    tests = row["discovery"]["head"]["discovered_ids"]
    sid = next(s for s in tests if prove(pair, s, target))
    assert old in pair.base.files[path]
    pair.base.files[path] = pair.base.files[path].replace(old, new, 1)
    assert not prove(pair, sid, target)

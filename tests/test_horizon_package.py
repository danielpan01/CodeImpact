"""Programs are AST inputs only. No example or upstream import is run."""

import copy
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def hp(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import horizon_package

    return horizon_package


def test_original_accepted_exclusion_is_rejected_twice(hp):
    probe = hp.probe()
    assert probe["prior"]["accepted_exclusion"] and probe["veto"]
    assert "child" in probe["reason"]


@pytest.mark.parametrize("collision", ["base", "head", "both"])
@pytest.mark.parametrize("reverse", [False, True])
def test_one_sided_overwrites_never_authorize_package_cut(hp, collision, reverse):
    from scripts import review_atlas as prior
    from scripts.atlas_core import Context

    pair = prior.example()
    for key in ["base", "head"]:
        files = getattr(pair, key).files
        if collision not in [key, "both"]:
            files["market/warehouse.py"] = files.pop("market/apps.py")
            files["market/__init__.py"] = files["market/__init__.py"].replace("apps", "warehouse")
        if reverse:
            files["market/__init__.py"] = "\n".join(
                reversed(files["market/__init__.py"].splitlines())
            )
    with pytest.raises(ValueError):
        hp.certificate(Context(pair), prior.TEST, prior.TARGET)
    with pytest.raises(ValueError):
        hp.validate(Context(pair), prior.TEST, prior.TARGET, {})


@pytest.mark.parametrize("prefix", ["market", "mall.market", "kiosk"])
@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("alias", ["cost", "fare"])
def test_source_order_and_all(hp, prefix, reverse, alias):
    path = prefix.replace(".", "/")
    files = {
        path + "/__init__.py": "from .compute import *\nfrom .apps import *\n"
        "from .apps import act as apply\n",
        path + "/compute.py": "__all__ = ('apps','price')\n"
        "def apps(): pass\ndef price(): pass\ndef secret(): pass",
        path + "/apps.py": "def act(): pass",
        "test_shelf.py": f"from {prefix} import apps as entry, price as {alias}, apply\n"
        f"import {prefix}.apps as again",
    }
    if "." in prefix:
        files["mall/__init__.py"] = ""
    result = hp.resolve(dict(sorted(files.items(), reverse=reverse)), "test_shelf.py")
    ns = result.names
    assert ns["entry"] == ns["again"] == path + "/apps.py::<module>"
    assert ns[alias] == path + "/compute.py::price"
    assert ns["apply"] == path + "/apps.py::act"
    assert [
        e["kind"]
        for e in result.events
        if e["path"] == path + "/__init__.py" and e["local"] == "apps"
    ] == ["star", "child"]
    assert "secret" not in {e["local"] for e in result.events if e["kind"] == "star"}


@pytest.mark.parametrize(
    "stmt",
    [
        "from .missing import fn",
        "from . import cycle",
        "__all__ = build()",
        "if ok:\n from .tools import *",
        "def __getattr__(k): pass",
        "from .tools import fn\nfn = 0",
        "from .tools import *\nfrom .alt import *",
    ],
)
def test_open_initialization(hp, stmt):
    files = {
        "s/__init__.py": stmt,
        "s/cycle.py": "from s import fn",
        "s/tools.py": "def fn(): pass",
        "s/alt.py": "class fn: pass",
        "q.py": "from s import fn",
    }
    with pytest.raises(ValueError):
        hp.resolve(files, "q.py")


def test_exact_all_provider_coverage(hp):
    from scripts import review_atlas as prior
    from scripts.atlas_core import Context

    sample = json.loads((ROOT / "datasets/lifecycle-flow-v1/screen/life_hashing.json").read_bytes())
    pair = prior.AnalysisRequest.model_validate(sample["inputs"])
    ctx = Context(pair)
    target = "paprika/oo.py::equals_and_hashcode.__hash__"
    sid = next(s for s in sample["discovery"]["head"]["discovered_ids"] if "test_utility.py" in s)
    result = hp.certificate(ctx, sid, target)
    assert [r["name"] for r in result["before"]["providers"]] == [
        "sleep_after",
        "sleep_before",
        "repeat",
    ]
    hp.validate(Context(pair), sid, target, result)
    for field in ("events", "providers"):
        for rev in ("before", "after"):
            forged = copy.deepcopy(result)
            forged[rev][field].pop(0)
            with pytest.raises(ValueError):
                hp.validate(Context(pair), sid, target, forged)


def test_relative_from_does_not_load_a_child_for_existing_attribute(hp):
    files = {
        "s/__init__.py": "from .z import x\nfrom . import x as saved",
        "s/z.py": "def x(): pass",
        "s/x.py": "def other(): pass",
        "q.py": "from s import x as caller",
    }
    assert hp.resolve(files, "q.py").names["caller"] == "s/z.py::x"

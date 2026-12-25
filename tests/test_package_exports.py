"""The same caller text can refer to different objects in the two revisions."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
SID = "tests/test_p.py::test_x"
INIT = "from .impl import *\n"
CLIENT = "import p as api\n\ndef test_x():\n    assert api.f(3)\n"
PROVIDER = "def f(x): return x + 1\n"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import package_exports

    return package_exports


def request(init=INIT, client=CLIENT, provider=PROVIDER, extra=None):
    files = {
        "p/__init__.py": init,
        "p/impl.py": provider,
        "tests/test_p.py": client,
        **(extra or {}),
    }
    return AnalysisRequest(
        base=dict(files=files),
        head=dict(files=files | {"p/impl.py": provider.replace("+ 1", "+ 2")}),
    )


def calls(api, pair):
    return api.resolve(pair, analyze(pair))


@pytest.mark.parametrize(
    "init,client",
    [
        ("from .impl import f\n", CLIENT),
        ("from .impl import f as public\n", CLIENT.replace("api.f", "api.public")),
        (INIT, "from p import f as call\ndef test_x(): assert call(3)\n"),
        (INIT + INIT, CLIENT),
        ("from .middle import *\n", CLIENT),
        ("from .inner import f\n", CLIENT),
        ("from .inner import *\nfrom .impl import *\n", CLIENT),
        (
            "from .impl import *\n",
            CLIENT.replace("import p as api", "from p import *").replace("api.f", "f"),
        ),
    ],
)
def test_export_identity(api, init, client):
    extra = {
        "p/middle.py": "from .impl import *\n",
        "p/inner/__init__.py": "from ..impl import f\n",
    }
    pair = request(init, client, '__all__ = ("f",)\n' + PROVIDER, extra)
    result = calls(api, pair)
    (row,) = result[SID]
    assert row["target"] == "p/impl.py::f" and row["before"] == row["after"]
    assert all(row["bindings"][s] for s in ("before", "after"))
    for tree in (pair.base, pair.head):
        tree.files = dict(reversed(tree.files.items()))
    assert calls(api, pair) == result


@pytest.mark.parametrize(
    "init",
    [
        INIT + "from .other import f\n",
        INIT + "f = unknown\n",
        INIT + "del f\n",
        "if flag:\n    from .impl import f\n",
        INIT + "if flag:\n    f = 2\n",
        INIT + "def __getattr__(name): return f\n",
        INIT + "__all__=public()\n",
        INIT + "from .unknown import *\n",
        INIT + "from .cycle import *\n",
        INIT + "__all__=['f']\n__all__.append('x')\n",
        INIT + "globals()['f']=unknown\n",
        INIT + "def mutate():\n    global f\n    f=None\n",
        "from .impl import f as g\n",
        INIT + "from .impl import other as f\n",
    ],
)
def test_blockers(api, init):
    pair = request(init, extra={"p/other.py": PROVIDER, "p/cycle.py": "from p import *\n"})
    assert not calls(api, pair)


@pytest.mark.parametrize(
    "prefix",
    [
        "__all__ = []\n",
        "__all__ = choose()\n",
        "__all__=['f','f']\n",
        "__all__ = ['f', 'missing']\n",
        "__all__=['f']\nitems=__all__\nitems.clear()\n",
        "@decorate\n",
    ],
)
def test_provider_wildcard_boundary(api, prefix):
    assert not calls(api, request(provider=prefix + PROVIDER))


def test_explicit_import_ignores_literal_star_filter(api):
    assert calls(api, request("from .impl import f\n", provider="__all__=[]\n" + PROVIDER))


@pytest.mark.parametrize(
    "client",
    [
        CLIENT + "api = other\n",
        CLIENT + "api.f = other\n",
        CLIENT.replace("test_x()", "test_x(api)"),
        CLIENT + "    api=other\n",
        CLIENT.replace("assert", "def deferred(): assert"),
        CLIENT.replace("assert", "import unknown as api\n    assert"),
        CLIENT.replace("assert", "setattr(api,'f',other)\n    assert"),
        CLIENT.replace("assert", "if False: assert"),
    ],
)
def test_callsite_scope_and_rebinding(api, client):
    assert not calls(api, request(client=client))


def test_mixed_deleted_and_bounds(api, monkeypatch):
    pair = request(extra={"p/other.py": PROVIDER})
    pair.head.files["p/__init__.py"] = "from .other import f\n"
    assert not calls(api, pair)
    pair = request()
    del pair.head.files["p/impl.py"]
    assert not calls(api, pair)
    monkeypatch.setattr(api, "MAX_DEPTH", 1)
    assert not calls(api, request())


def test_equivalent_paths_and_literal_private_export(api):
    pair = request(INIT + "from .other import *\n", extra={"p/other.py": "from .impl import f\n"})
    entry = calls(api, pair)[SID][0]
    assert len([r for r in entry["bindings"]["before"] if r[0] == "p/__init__.py"]) == 2
    assert calls(
        api,
        request(
            client=CLIENT.replace("api.f", "api._f"),
            provider='__all__=["_f"]\n' + PROVIDER.replace("def f", "def _f"),
        ),
    )


@pytest.mark.parametrize("name,count", [("persian", 7), ("image", 3)])
def test_pinned_public_calls(api, name, count):
    path = ROOT / f"datasets/module-scope-v1/screen/scope_{name}.json"
    pair = AnalysisRequest.model_validate(json.loads(path.read_bytes())["inputs"])
    result = calls(api, pair)
    if name == "persian":
        assert len(result) == count
        assert {r["target"].split("::")[1] for rows in result.values() for r in rows} >= {
            "convert_fa_spaces",
            "decode_url",
        }
    else:
        for s in ["test_guess_video_invalid", "test_guess_heic", "test_guess_avif"]:
            assert any(sid.endswith("." + s) for sid in result)


@pytest.mark.parametrize(
    "client",
    [
        CLIENT.replace("assert", "other=api\n    other.f=changed\n    assert"),
        CLIENT + "\ndef test_x(): assert api.f(4)\n",
        CLIENT.replace("assert api.f(3)", "assert api.f()"),
        CLIENT.replace("assert api.f(3)", "assert api.f(mapping=3)"),
        CLIENT + "def setup_module():\n    p=api\n    p.f=diff\n",
    ],
)
def test_escaped_package_duplicate_test_or_impossible_call(api, client):
    assert not calls(api, request(client=client))


def test_missing_name_behind_wildcard_chain(api):
    assert not calls(
        api,
        request(
            "from .middle import *\n",
            extra={"p/middle.py": "from .impl import *\n__all__=['f','absent']\n"},
        ),
    )


@pytest.mark.parametrize("prefix", ["def f(x): return -1\n", "from .impl import f\n"])
def test_provider_collision_or_self_cycle(api, prefix):
    assert not calls(api, request(provider=prefix + PROVIDER))


def test_imports_are_independent_across_revisions(api):
    req = request()
    req.head.files["p/__init__.py"] = "from .impl import f\n"
    assert calls(api, req)[SID][0]["target"] == "p/impl.py::f"
    req.head.files["p/impl.py"] += "\ndef __getattr__(name): return None\n"
    assert not calls(api, req)


@pytest.mark.parametrize(
    "client,init,extra",
    [
        ("import p as copy\ncopy.f = replacement\n" + CLIENT, INIT, {}),
        (CLIENT, INIT + "from . import b\n", {"p/b.py": "import p\np.f = replacement\n"}),
        (
            CLIENT.replace("import p as api", "from p import nested as api"),
            "import math as nested\n",
            {"p/nested/__init__.py": "from ..impl import f\n"},
        ),
        ("from ...p import f\ndef test_x(): assert f(3)\n", INIT, {}),
        (
            CLIENT,
            INIT + "from . import b\n",
            {"p/b.py": "import p\nsetattr(p, 'f', replacement)\n"},
        ),
    ],
)
def test_alternate_package_object_or_alias_mutation(api, client, init, extra):
    assert not calls(api, request(init, client, extra=extra))


@pytest.mark.parametrize(
    "client",
    [
        "from p import f\nfrom builtins import globals as ns\n"
        "ns()['f']=other\ndef test_x(): assert f(3)\n",
        "from p import f as __fn\n_Test__fn=other\n"
        "class Test:\n def test_x(self): assert __fn(3)\n",
        CLIENT.replace("assert api", "assert 0 > 1 > api"),
    ],
)
def test_skipped_or_indirect_calls(api, client):
    assert not calls(api, request(client=client))


@pytest.mark.parametrize(
    "client",
    ["import p.f as call\ndef test_x(): call(3)\n", "import p.missing\ndef test_x(): p.f(3)\n"],
)
def test_module_import_is_not_a_function_import(api, client):
    assert not calls(api, request(client=client))


@pytest.mark.parametrize(
    "prefix",
    [
        "from p import *\nfrom p import *\n",
        "from p import f\nfrom p import f\n",
        "from p import *\nfrom p import f\n",
    ],
)
def test_repeated_equivalent_client_alias(api, prefix):
    (row,) = calls(api, request(client=prefix + "def test_x(): f(3)\n"))[SID]
    assert [s[1] for s in row["bindings"]["before"] if s[0] == "tests/test_p.py"] == [1, 2]


@pytest.mark.parametrize(
    "provider",
    [
        "__all__=['f']\nfrom . import helpers\n",
        "from .helpers import public as __all__\n",
    ],
)
def test_wildcard_missing_or_imported_filter(api, provider):
    assert not calls(api, request(INIT + "from .other import *\n", extra={"p/other.py": provider}))


def test_literal_provider_import_conflict_behind_star(api):
    pair = request(
        INIT + "from .other import *\n",
        extra={"p/other.py": "__all__ = ['absent']\nfrom .impl import *\n"},
    )
    assert not calls(api, pair)


def test_subpackage_initializer_shadowed_by_a_module(api):
    pair = request(
        "from .inner.core import f\n",
        extra={
            "p/inner.py": "pass\n",
            "p/inner/core.py": PROVIDER,
        },
    )
    assert not calls(api, pair)

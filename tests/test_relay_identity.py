"""Evidence remains attached to the exact changed operation in both revisions."""

import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import operation_arms as arms
from scripts import relay_identity as identity
from scripts import relay_identity_check as checker

TEST = "test_x.py::test_x"


def pair(before, after, caller="def test_x(): f()"):
    return tuple({"test_x.py": text + "\n" + caller + "\n"} for text in (before, after))


def claim(files):
    inputs = dict(
        tests=[TEST],
        direct=[],
        parent=[],
        evidence={},
        withdrawn=[],
        protected=[],
        settings=dict(base=None, head=None),
    )
    result = arms.study(*files, inputs)[TEST]
    assert "refused" not in result and result["record"], result
    return result["record"]


def test_same_line_separate_arrivals():
    files = pair("def f(): return (1,1)", "def f(): return (2,2)")
    catalog = identity.Catalog(*files)
    a, b = sorted(catalog.pairs, key=lambda k: k[0][-1])
    record = claim(files)
    found = catalog.describe(record, a)
    assert found["finding"] == "exact"
    assert checker.verify(*files, record, a, found)
    assert catalog.describe(record, b)["finding"] == "related"
    assert not checker.verify(*files, record, b, found)
    assert not checker.verify(*files, record, a, catalog.describe(record, b))
    assert catalog.describe(record, None)["finding"] == "insufficient"


@pytest.mark.parametrize(
    "field",
    [
        "syntax",
        "phase",
        "scope",
        "file",
        "role",
        "span",
        "owner",
        "route",
        "revision",
        "node",
        "kind",
        "expression",
    ],
)
def test_reject_spliced_site(field):
    files = pair("def f(): return 1", "def f(): return 2")
    catalog = identity.Catalog(*files)
    (target,) = catalog.pairs
    rec = claim(files)
    result = catalog.describe(rec, target)
    assert checker.verify(*files, rec, target, result)
    result["arrivals"][0]["head"][field] = None
    assert not checker.verify(*files, rec, target, result)


def test_wrong_chain_or_provenance():
    files = pair("def f(): return 1", "def f(): return 2")
    catalog = identity.Catalog(*files)
    (target,) = catalog.pairs
    rec = claim(files)
    for key in ("owner", "chain", "span", "source"):
        forged = deepcopy(rec)
        entry = forged["head"]["arrivals"][0]
        if key == "owner":
            entry["symbol"] = TEST
        if key == "chain":
            entry["chain"][-1][1][1] += 1
        if key == "span":
            entry["span"][1] -= 1
        if key == "source":
            forged["head"]["source"] = "a" * 64
        assert not checker.verify(*files, forged, target, catalog.describe(forged, target))


@pytest.mark.parametrize(
    ("body", "phase"),
    [
        ("def f():\n def inner(): return X\n return inner()", "invocation"),
        ("def f():\n try: raise ValueError()\n except ValueError: return X", "exception"),
        ("def f():\n try: pass\n finally: return X", "cleanup"),
        ("def f(): return [X for n in (1,)]", "invocation"),
        ("class T:\n @property\n def x(self): return X\ndef f(): return T().x", "property"),
        ("class T:\n def __init__(self): self.x=X\ndef f(): return T()", "constructor"),
        ("def f():\n if True: return X", "invocation"),
    ],
)
def test_phase(body, phase):
    files = pair(body.replace("X", "1"), body.replace("X", "2"))
    catalog = identity.Catalog(*files)
    (target,) = catalog.pairs
    record = claim(files)
    result = catalog.describe(record, target)
    assert result["finding"] == "exact" and result["arrivals"][0]["head"]["phase"] == phase
    assert checker.verify(*files, record, target, result)


@pytest.mark.parametrize("reverse", [False, True])
def test_deleted_statement_has_boundary(reverse):
    files = pair("def f():\n x=0\n return 1", "def f():\n return 1")[:: -1 if reverse else 1]
    catalog = identity.Catalog(*files)
    (target,) = catalog.pairs
    rec = claim(files)
    result = catalog.describe(rec, target)
    assert result["arrivals"][0]["head" if not reverse else "base"]["node"] == "Boundary"
    assert checker.verify(*files, rec, target, result)


def test_no_evidence_for_shadowed_or_untaken_call():
    for prefix in ("f=lambda:None; f()", "return; f()", "f=0; return f"):
        files = pair("def f(): return 1", "def f(): return 2", "def test_x(): " + prefix)
        catalog = identity.Catalog(*files)
        (target,) = catalog.pairs
        assert catalog.describe(None, target)["finding"] == "insufficient"
        assert not checker.verify(*files, None, target, {"finding": "avoided"})


def test_reordering_is_not_an_arrival():
    files = pair("def f():\n a=1\n b=2", "def f():\n b=2\n a=1")
    assert identity.Catalog(*files).describe(None, None)["finding"] == "insufficient"


@pytest.mark.parametrize(
    ("source", "caller", "phase"),
    [
        ("def __init__(): return X", "__init__()", "invocation"),
        ("def __get__(): return X", "__get__()", "invocation"),
        ("def fixture(fn): return fn\n@fixture\ndef f(): return X", "f()", "invocation"),
        ("def f(): return [i for i in (X,)]", "f()", "invocation"),
    ],
)
def test_shared_phase_assumptions(source, caller, phase):
    files = pair(source.replace("X", "1"), source.replace("X", "2"), "def test_x(): " + caller)
    cat = identity.Catalog(*files)
    (target,) = cat.pairs
    rec = claim(files)
    result = cat.describe(rec, target)
    site = result["arrivals"][0]["base"]
    assert site["phase"] == phase and len(site["scope"]) == 1
    assert checker.verify(*files, rec, target, result)
    site["phase"] = "descriptor"
    assert not checker.verify(*files, rec, target, result)


def test_local_parameter_shadows_descriptor():
    text = """def deco(fn): return fn
def f(property):
 class C:
  @property
  def x(self): return X
 return C().x()"""
    files = pair(text.replace("X", "1"), text.replace("X", "2"), "def test_x(): f(deco)")
    cat = identity.Catalog(*files)
    (target,) = cat.pairs
    rec = claim(files)
    result = cat.describe(rec, target)
    assert result["arrivals"][0]["head"]["phase"] == "invocation"
    assert checker.verify(*files, rec, target, result)


def test_reordered_shift_and_utf8_coordinate():
    files = pair("def f():\n a='π'; return (a,1)", "\ndef f():\n a='π'; return (a,2)")
    cat = identity.Catalog(*files)
    (target,) = cat.pairs
    record = claim(files)
    answer = cat.describe(record, target)
    assert answer["arrivals"][0]["base"]["span"][0] == 2
    assert answer["arrivals"][0]["head"]["span"][0] == 3
    assert checker.verify(*files, record, target, answer)


def test_setup_teardown_and_default_context():
    b = """import pytest
@pytest.fixture
def value():
    z = 1
    yield z
    final = 3
def test_x(value): pass
"""
    files = ({"test_x.py": b}, {"test_x.py": b.replace("= 1", "= 2").replace("= 3", "= 4")})
    catalog = identity.Catalog(*files)
    phases = {catalog.identify(0, p[0], TEST)["phase"] for p in catalog.pairs}
    assert phases == {"fixture setup", "fixture teardown"}


def test_startup_cannot_cover_production_change():
    files = pair(
        "fields=1\ndef f(): return 1", "fields=2\ndef f(): return 2", "def test_x(): return fields"
    )
    cat = identity.Catalog(*files)
    target = next(a for a in cat.pairs if a[0][1].endswith("::f"))
    rec = claim(files)
    result = cat.describe(rec, target)
    assert result["finding"] == "different"
    assert result["arrivals"][0]["head"]["phase"] == "module initialization"
    assert checker.verify(*files, rec, target, result)


def test_missing_revision_or_spliced_target():
    files = pair("def f(): return 1", "def f(): return 2")
    cat = identity.Catalog(*files)
    (target,) = cat.pairs
    rec = claim(files)
    observation = cat.describe(rec, target)
    assert not checker.verify({}, files[1], rec, target, observation)
    assert not checker.verify(
        *files, rec, (target[0], target[0][:-1] + ((1, 0, 1, 5),)), observation
    )

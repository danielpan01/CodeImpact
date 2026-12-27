import copy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def core(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import atlas_core

    return atlas_core


def inputs():
    return AnalysisRequest.model_validate(
        {
            s: dict(
                files={
                    "lib.py": "def price():\n return '€" + v + "'\n",
                    "test_rate.py": "def test_rate(): price()\n",
                }
            )
            for s, v in zip(("base", "head"), ("x", "yz"), strict=True)
        }
    )


def certificate(core):
    ctx = core.Context(inputs())
    sid = "test_rate.py::test_rate"
    target = "lib.py::price"

    def trace(rev):
        return [
            core.event("test", sid, rev.node(sid), "source"),
            core.event("operation", target, rev.node(target).body[0].value, "edited literal"),
        ]

    row = core.bilateral(ctx, sid, target, "example", "edit", trace)
    return ctx, sid, row


def test_revision_local_and_utf8(core):
    ctx, sid, row = certificate(core)
    core.check_sites(ctx, sid, row)
    assert ctx.base.tree("test_rate.py") is not ctx.head.tree("test_rate.py")
    assert row["before"]["expression"] == [2, 8, 2, 14] and row["after"]["expression"] == [
        2,
        8,
        2,
        15,
    ]


@pytest.mark.parametrize(
    "part", ["cross", "float", "coords", "reversed", "head", "suppressed", "detached"]
)
def test_bad_endpoints(core, part):
    ctx, sid, row = certificate(core)
    row = copy.deepcopy(row)
    if part == "cross":
        row["after"] = row["before"]
    if part == "float":
        row["before"]["expression"][0] = 2.0
    if part == "coords":
        row["before"]["steps"][0]["site"][1] += 1
    if part == "reversed":
        row["before"]["steps"].reverse()
    if part == "head":
        del row["after"]
    if part == "suppressed":
        row["action"] = "exclude"
    if part == "detached":
        row["before"]["target"] = sid
    with pytest.raises(ValueError):
        core.check_sites(ctx, sid, row)


def test_shared_syntax_preserves_single_obligation_bound(core, monkeypatch):
    monkeypatch.setitem(core.LIMITS, "nodes", 11)
    ctx = core.Context(inputs())
    a = ctx.base.tree("lib.py")
    with pytest.raises(core.Blocked):
        ctx.base.tree("test_rate.py")
    ctx.begin()
    ctx.base.tree("test_rate.py")
    with pytest.raises(core.Blocked):
        ctx.base.tree("lib.py")
    ctx.begin()
    assert core.ast.dump(ctx.base.tree("lib.py")) == core.ast.dump(a)

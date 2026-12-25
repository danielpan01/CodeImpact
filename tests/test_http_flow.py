import ast
from pathlib import Path

import pytest


@pytest.fixture
def flow(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import http_flow

    return http_flow


def test_provenance_join_and_conflict(flow):
    a, b = [flow.exact(1, (p, 2, 2)) for p in ("b.py", "a.py")]
    assert flow.join(a, b) == flow.join(b, a)
    assert flow.join(a, b).sites == (("a.py", 2, 2), ("b.py", 2, 2))
    assert flow.join(a, flow.exact(True, ("c.py", 1, 1))).kind == "ambiguous"
    assert flow.join(a, flow.UNKNOWN).kind == "ambiguous"
    with pytest.raises(flow.Unsupported):
        flow.join(*([a] * (flow.ALTERNATIVES + 1)))


def test_work_guard_and_untrusted_inputs(flow):
    work = flow.Work(remaining=1)
    work.use()
    with pytest.raises(flow.Unsupported):
        work.use()
    for text in (
        "x or True",
        "garbage()",
        "type(1)",
        "2 ** 1024",
        "[2] * 10000",
        "[] == ()",
        "1 is 1",
        "[None] * -1",
        "1 in 2",
        "'x' < 1",
    ):
        with pytest.raises(flow.Unsupported):
            flow.read(ast.parse(text, mode="eval").body, {}, "unit.py", flow.Work())


@pytest.mark.parametrize(
    "text,answer",
    [
        ("None is not None", False),
        ("not 0 <= 1.2 <= 1", True),
        ("not []", True),
        ("5 in {3, 4, 5}", True),
        ("3 not in (1, 2)", True),
        ("True or bad()", True),
        ("False and bad()", False),
        ("len([3]*2)", 2),
    ],
)
def test_conditions(flow, text, answer):
    result = flow.read(ast.parse(text, mode="eval").body, {}, "unit.py", flow.Work())
    assert result.value == answer and result.sites == (("unit.py", 1, 1),)


def test_bind(flow):
    fn = ast.parse("def make(a,b=None,*,c=2): pass").body[0]
    for text in ("make()", "make(1,a=2)", "make(1,d=2)", "make(1,2,3)", "make(*vals)"):
        with pytest.raises(flow.Unsupported):
            flow.bind(fn, ast.parse(text).body[0].value, {}, "x.py", "y.py", flow.Work())
    args = flow.bind(fn, ast.parse("make(2,c=4)").body[0].value, {}, "x.py", "y.py", flow.Work())
    assert args["a"].value == 2 and args["b"].value is None and args["c"].value == 4

"""Start from all six frozen failures, including the two availability failures."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def source(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


@pytest.mark.parametrize(
    "case,selected",
    [
        ("atlas", True),
        ("reproduce", True),
        ("observer", True),
        ("receipts", True),
        ("child", False),
        ("starred", True),
    ],
)
def test_projection(case, selected):
    from scripts.check_prism import run

    assert run(case) == selected


@pytest.mark.parametrize(
    "order", ["calculate as cost, handler", "handler as transport, calculate as cost"]
)
def test_completed_fromlist(order):
    from scripts import prism_events
    from scripts.check_prism import fromlist

    files = fromlist() | {"test_sale.py": "from shop import " + order}
    assert (
        prism_events.resolve(files, "test_sale.py").names["cost"] == "shop/calculate.py::<module>"
    )


@pytest.mark.parametrize(
    "body",
    [
        "from .missing import *",
        "from .impl import unknown",
        "if active: import shop.calculate",
        "from shop import calculate",
        "__all__ = generate()",
        "def __getattr__(x): pass",
    ],
)
def test_unresolved(body):
    from scripts import prism_events
    from scripts.check_prism import fromlist

    with pytest.raises(ValueError):
        prism_events.resolve(fromlist() | {"shop/__init__.py": body}, "test_sale.py")


def test_revision_owned_publication_and_collision():
    from scripts import prism_events, prism_guard
    from scripts.check_prism import fromlist

    files = fromlist()
    for side in ("base", "head"):
        namespace = prism_events.resolve(files, "test_sale.py", revision=side)
        assert {e.revision for e in namespace.events} == {side}
        assert [
            e.owner for e in namespace.events if e.action == "publish" and e.key == "calculate"
        ] == ["shop/__init__.py"]
        prism_guard.check_import(
            files, "test_sale.py", "cost", "shop/calculate.py::<module>", revision=side
        )
        with pytest.raises(ValueError):
            prism_guard.check_import(
                files, "test_sale.py", "cost", "shop/impl.py::calculate", revision=side
            )


def test_private_owners():
    from scripts.prism_events import private_bindings

    text = """class _T:
 def method(self,__flag):
  self.__field = __flag
  _T__flag = False
 class Part:
  __number = 1
"""
    assert {(owner, source, key) for owner, source, key, _ in private_bindings(text)} == {
        ("_T", "__flag", "_T__flag"),
        ("_T", "__field", "_T__field"),
        ("Part", "__number", "_Part__number"),
    }


def test_both_layouts():
    from codeimpact.models import AnalysisRequest
    from scripts.prism_events import layout

    pair = AnalysisRequest(
        base={"files": {"src/x.py": "", "x.py": ""}},
        head={"files": {"y/__init__.py": "", "y.py": ""}},
    )
    assert layout(pair) == {
        "base": {"x": ["src/x.py", "x.py"]},
        "head": {"y": ["y.py", "y/__init__.py"]},
    }


@pytest.mark.parametrize(
    "cmd", ["import pkg.X\nfrom pkg import X as token", "import pkg.X as token"]
)
def test_dotted_load_returns_to_true_importer(cmd):
    from scripts import prism_events, prism_guard

    files = {
        "test.py": cmd,
        "pkg/__init__.py": "from .mod import X",
        "pkg/mod.py": "class X:pass",
        "pkg/X.py": "def f():pass",
    }
    assert prism_events.resolve(files, "test.py").names["token"] == "pkg/X.py::<module>"
    prism_guard.check_import(files, "test.py", "token", "pkg/X.py::<module>")


def test_dotted_import_checks_every_attribute():
    from scripts import prism_events, prism_guard

    files = {
        "test_w.py": "import pkg\nimport pkg.sub.child as alias\ndef test_run(): alias.run()",
        "pkg/__init__.py": "from .sub import old\nfrom .other import alternate as sub\n",
        "pkg/sub/__init__.py": "old=1",
        "pkg/sub/child.py": "def run():return 1",
        "pkg/other.py": "class alternate:\n child=None",
    }
    with pytest.raises(ValueError):
        prism_events.resolve(files, "test_w.py")
    with pytest.raises(ValueError):
        prism_guard.check_import(files, "test_w.py", "alias", "pkg/sub/child.py::<module>")


@pytest.mark.parametrize("name,tag", [("reproduce", "Class-private"), ("observer", "Source file")])
@pytest.mark.parametrize("side", ["head", "base"])
def test_one_side_veto_with_complete_receipt(name, tag, side):
    from scripts import check_prism as harness
    from scripts import prism_effects, prism_engine, prism_guard

    sid, pair = harness.original(name)

    def harmless(snap):
        for path, text in snap.files.items():
            snap.files[path] = text.replace("__role", "role").replace(
                "open(__file__)", "open('book.txt')"
            )

    # The asymmetry itself can disqualify Horizon. Exercise the obligation
    # directly too, so another conservative veto cannot mask the defect.
    for stage in ("both", "one", "neither"):
        exposed = stage != "neither"
        if stage == "one":
            harmless(pair.head if side == "base" else pair.base)
        if not exposed:
            harmless(getattr(pair, side))
        old, prior = harness.control(pair, sid)
        args = harness.authored_runner(pair)
        for verify in (prism_guard.runner, prism_effects.runner):
            assert verify(pair, **args)
        result = prism_engine.infer(pair, old, (sid,), prior, **args)
        prism_engine.verify(pair, old, (sid,), prior, result, **args)
        assert (sid in result["orders"]["combined"]) == exposed
        if stage == "both":
            original = prism_engine.ancestry(pair, old, (sid,), prior, **args, cold=True)[
                "decisions"
            ][sid]
            assert tag in result["vetoes"][sid]["reason"]
        if exposed:
            with pytest.raises(ValueError, match=tag):
                prism_effects.premise(pair, sid, original)
        else:
            assert sid in result["safety"]


def test_runner_is_a_separate_prerequisite():
    from scripts import check_prism as harness
    from scripts import prism_engine

    sid, pair = harness.original("observer")
    for snap in (pair.base, pair.head):
        path = "src/books/io.py"
        snap.files[path] = snap.files[path].replace("open(__file__)", "open('book.txt')")
    old, prior = harness.control(pair, sid)
    args = harness.authored_runner(pair)
    good = prism_engine.infer(pair, old, (sid,), prior, **args)
    assert sid not in good["orders"]["combined"]
    for missing in (
        None,
        {},
        {"head": None, "base": None},
        [{}],
        {"base": args["revisions"]["base"]},
    ):
        args2 = args | {"revisions": missing}
        result = prism_engine.infer(pair, old, (sid,), prior, **args2)
        assert sid in result["orders"]["combined"]
        with pytest.raises(ValueError):
            prism_engine.verify(pair, old, (sid,), prior, good, **args2)


@pytest.mark.parametrize("edit", ["identity", "rank", "label", "assumptions", "cut", "typo"])
def test_independent_audit_does_not_trust_proposed_arm(edit):
    from scripts import check_prism as harness
    from scripts import prism_engine, prism_verify

    sid, pair = harness.original("starred")
    old, prior = harness.control(pair, sid)
    args = harness.authored_runner(pair)
    previous = prism_engine.ancestry(pair, old, (sid,), prior, **args, cold=False)
    result = prism_engine.infer(pair, old, (sid,), prior, previous=previous, **args)

    def check():
        prism_verify.examine(pair, old, (sid,), prior, previous, result, **args, cold=True)

    check()
    if edit == "identity":
        result["identities"]["head"] = result["identities"]["base"]
    if edit == "rank":
        result["orders"]["source"] = []
        result["categories"]["source"] = {}
    if edit == "label":
        result["categories"]["safe"][sid] = "direct"
    if edit == "assumptions":
        previous["decisions"][sid]["assumptions"] = ["invented"]
    if edit == "cut":
        result["safety"][sid]["base"]["supplied"] = ["other"]
    if edit == "typo":
        result["orders"]["typo"] = result["orders"]["source"]
        result["categories"]["typo"] = result["categories"]["source"]
    with pytest.raises(ValueError):
        check()

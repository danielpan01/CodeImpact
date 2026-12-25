from pathlib import Path

import pytest

from codeimpact.analyzer import analyze


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import http_setup, transfer_setup_controls

    return http_setup, transfer_setup_controls


def build(api, body):
    setup, control = api
    pair, _ = control.examples()["simple"]
    for side in (pair.base, pair.head):
        side.files[control.TEST.split("::")[0]] = control.CLIENT.replace(
            "opts = Short(tries=3)", body
        )
    return pair


@pytest.mark.parametrize(
    "body",
    [
        "n = 3\n    obj = Short(n)",
        "Alias = Short\n    obj = Alias(3, None)",
        "obj = Short(verbs={'head', 'post'})",
        "async def cb(): return True\n    obj = Short()",
        "with Short() as ctx: pass",
    ],
)
def test_setup_prefix(api, body):
    setup, c = api
    pair = build(api, body)
    proof = setup.prove(pair, analyze(pair), {})
    assert proof[c.TEST]["after"]["path"][-1] == c.POLICY + "::Options.__init__"
    assert proof[c.TEST]["after"]["operations"]["normalize"][0] == c.POLICY


@pytest.mark.parametrize(
    "body",
    [
        "raise ValueError()\n    obj = Short()",
        "return\n    obj = Short()",
        "unknown()\n    obj = Short()",
        "obj = Short(3, None, 4)",
        "Alias = Short\n    Alias = Other\n    obj = Alias()",
        "v = {}\n    v.update(x)\n    obj = Short(**v)",
        "if choose(): obj = Short()",
        "obj = Short(verbs={'ok', 1})",
        "obj = Short(*[2])",
        "obj = Short()\n    Short = other",
        "def cb(): yield 1\n    return",
        "obj = (Short if flag else Other)()",
    ],
)
def test_setup_declines(api, body):
    pair = build(api, body)
    assert not api[0].prove(pair, analyze(pair), {})


@pytest.mark.parametrize(
    "old,new",
    [
        ("class Fast(Options)", "class Fast(Options, Other)"),
        ("class Fast(Options)", "class Fast(Options, metaclass=M)"),
        ("class Fast", "@wrap\nclass Fast"),
        ("class Options:", "class Options:\n    def __new__(cls): pass"),
        ("class Options:", "class Options:\n    def __setattr__(self,name,v): pass"),
        ("class Options:", "class Options:\n    @property\n    def verbs(self): pass"),
        ("class Options:", "class Options:\n    verbs = Descriptor()"),
        ("        super()", "        if x: return\n        super()"),
        ("        super()", "        raise RuntimeError\n        super()"),
        ("tries=2", "tries=choose()"),
        ("        super()", "        super = other\n        super()"),
        ("class Options:", "set = bad\nclass Options:"),
    ],
)
def test_setup_one_sided_decline(api, old, new):
    setup, c = api
    pair = build(api, "n = 3\n    obj = Short(n)")
    s = pair.head.files[c.POLICY]
    assert old in s
    pair.head.files[c.POLICY] = s.replace(old, new)
    assert not setup.prove(pair, analyze(pair), {})


def test_helper_and_package_binding(api):
    setup, c = api
    pair = build(api, "obj = make(2)")
    path = c.TEST.split("::")[0]
    for side in (pair.base, pair.head):
        side.files["kit/__init__.py"] = "from .config import Fast\n"
        side.files[path] += "\ndef make(n):\n    return Short(n)\n"
    proof = setup.prove(pair, analyze(pair), {})
    assert proof[c.TEST]["after"]["path"][1] == path + "::make"
    for new in ("from .other import *", "from .other import Fast", "Fast = unknown"):
        pair.head.files["kit/__init__.py"] = "from .config import Fast\n" + new
        assert not setup.prove(pair, analyze(pair), {})
    pair.head.files["kit/__init__.py"] = "from .config import Fast\n"
    pair.head.files[path] = pair.head.files[path].replace("return Short(n)", "return make(n)")
    assert not setup.prove(pair, analyze(pair), {})


def test_real_setup(api):
    setup, _ = api
    from scripts.impact_audit import PREVIOUS, budget, driver_metadata
    from scripts.transfer_sources import inputs

    _, _, pair, _, _ = next(inputs("a", {"policy": budget.CURRENT_POLICY}))
    meta = driver_metadata(budget.read(PREVIOUS, "group-a/aiohttp_methods.json"))
    report = analyze(pair)
    proof = setup.prove(pair, report, meta)
    ids = {s.split("::")[1] for s in proof}
    assert {
        "test_internal_error",
        "test_override_options",
        "test_change_urls_in_request",
        "test_pass_bad_urls",
        "test_jitter_retry",
        "test_list_retry",
        "test_random_retry",
        "test_evaluate_response_callback",
        "test_list_retry_all_failed",
    } <= ids
    for snap in (pair.base, pair.head):
        snap.files = dict(reversed(snap.files.items()))
    assert proof == setup.prove(pair, report, meta)
    pair.head.files["tests/app.py"] = pair.head.files["tests/app.py"].replace(
        "self.counter = 0", "unknown()"
    )
    assert "tests/test_client.py::test_internal_error" not in setup.prove(pair, report, meta)


@pytest.mark.parametrize(
    "body",
    [
        "from unknown import flag\n    obj = Short()",
        "def cb(*, arg: unbound()): pass\n    obj = Short()",
        "def cb(*args: unbound()): pass\n    obj = Short()",
    ],
)
def test_prefix_must_complete(api, body):
    pair = build(api, body)
    assert not api[0].prove(pair, analyze(pair), {})


def test_owner_scope_and_scores(api):
    from scripts import http_dispatch
    from scripts.impact_audit import PREVIOUS, budget, driver_metadata
    from scripts.transfer_sources import inputs

    _, _, pair, _, _ = next(inputs("a", {"policy": budget.CURRENT_POLICY}))
    meta = driver_metadata(budget.read(PREVIOUS, "group-a/aiohttp_methods.json"))
    run = http_dispatch.Experiment(meta)
    report = run.analyze(pair)
    for r in report.recommendations:
        if r.symbol in run.parent.setup:
            fan = {e.source for e in report.edges if e.target == r.evidence_path[-1]}
            assert r.score == 90 - 10 * r.distance + min(10, len(fan))
    sid = "tests/test_client.py::test_internal_error"
    assert sid in run.setup
    run.analyze(pair, fixtures=False)
    assert sid not in run.setup
    client = "aiohttp_retry/client.py"
    old = pair.head.files[client]
    for symbol in ("logging", "ExponentialRetry", "self"):
        pair.head.files[client] = old.replace(
            "self._raise_for_status = raise_for_status", f"{symbol} = None"
        )
        assert sid not in api[0].prove(pair, report, meta)


def test_flat_package_copy(api):
    pair = build(api, "v = None\n    obj = Short(v)")
    key = api[1].TEST.split("::")[0]
    for snapshot, value in [(pair.base, "setting"), (pair.head, "False")]:
        snapshot.files = {
            key: snapshot.files[key],
            "kit.py": (
                "class Fast:\n    def __init__(self, setting=True):\n"
                f"        self.active = {value}\n"
            ),
        }
    proof = api[0].prove(pair, analyze(pair), {})
    assert proof[api[1].TEST]["after"]["operations"]["assign"] == ["kit.py", 3, 3]
    pair.head.files["kit.py"] = pair.head.files["kit.py"].replace("False", "make()")
    assert not api[0].prove(pair, analyze(pair), {})

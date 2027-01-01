"""Source text only. Neither the fixture nor the applications run."""

import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import wsgi_delivery as engine  # noqa: E402
from scripts import wsgi_recheck as checker  # noqa: E402
from scripts.relay_delivery_campaign import capture  # noqa: E402

TEST = "checks/test_wire.py::test_wire"
LIB = "src/vessel/core.py"
CLIENT = """from webtest import TestApp as Client
from vessel import Launch
"""
APP = """class Envelope:
    def __init__(self, source):
        self.method=source['REQUEST_METHOD']
        self.value=source.get('HTTP_COOKIE')
class Port:
    def __call__(self, environ, start):
        return self.prepare(environ)
    def prepare(self, bag):
        return Envelope(bag)
class Second:
    def __call__(self, environ, start):
        return self.prepare(environ)
    def prepare(self, bag):
        return []
"""
CALL = """def test_wire():
    app=Launch()
    bound=app
    client=Client(bound)
    wire=client
    response=wire.get('/health')
"""


def example():
    return {
        LIB: APP,
        "src/vessel/__init__.py": "from .core import Port as Launch",
        "checks/test_wire.py": CLIENT + CALL,
    }


def change(files):
    return files | {
        LIB: files[LIB].replace("source.get('HTTP_COOKIE')", "source.get('HTTP_AGENT')")
    }


def settings(a, b):
    return {"base": capture(a), "head": capture(b)}


def ask(a, b=None):
    if b is None:
        b = change(a)
    return engine.study(a, b, [TEST], settings(a, b))


def test_two_allocations():
    files = example()
    row = ask(files)[TEST]
    assert row["head"]["application"][0] == LIB + "::Port"
    assert row["head"]["path"][-1]["owner"] == LIB + "::Envelope.__init__"
    assert row["head"]["path"][-1]["span"][:3] == [4, 8, 4]
    assert any(n["phase"] == "bound method" for n in row["base"]["path"])
    assert checker.verify(files, change(files), settings(files, change(files)), TEST, row)
    files["src/vessel/__init__.py"] = "from .core import Second as Launch"
    assert not ask(files)


@pytest.mark.parametrize("fixture", ["checks/test_wire.py", "checks/conftest.py", "conftest.py"])
@pytest.mark.parametrize(
    "send", ["wire.get('/x')", "wire.post('/x',params={'q':'hello'})", "wire.post('/x',{'q':'z'})"]
)
def test_request_forms(fixture, send):
    files = example()
    files["checks/test_wire.py"] = ""
    files[fixture] = (
        CLIENT + "import pytest as pt\n@pt.fixture\ndef http():\n    return Client(Launch())\n"
    )
    files["checks/test_wire.py"] += "def test_wire(http):\n    wire=http\n    " + send
    assert TEST in ask(files)
    if fixture != "checks/test_wire.py":
        files["checks/test_wire.py"] += "\nimport pytest\n@pytest.fixture\ndef http(): return None"
        assert not ask(files)


@pytest.mark.parametrize(
    "prefix",
    [
        "app=object()",
        "app.prepare=object",
        "bound.state.append(1)",
        "leak(app)",
        "client.app=object()",
        "wire=object()",
        "wire.get=object",
        "aliases=[wire]",
        "return",
        "raise RuntimeError()",
        "if flag: return",
        "monkeypatch.setattr(bound,'prepare',other)",
        "Launch=other",
        "yield wire",
        "wire.post('/x')",
    ],
)
def test_prefix(prefix):
    files = example()
    files["checks/test_wire.py"] = CLIENT + CALL.replace("response=", prefix + "\n    response=")
    assert not ask(files)


@pytest.mark.parametrize(
    "before,after",
    [
        ("class Port:", "class Port(Parent):"),
        ("class Port:", "class Port(metaclass=Meta):"),
        ("class Port:", "class Port:\n    def __getattr__(self, key): return fake"),
        ("class Port:", "class Port:\n    def __init__(self): self.prepare=other"),
        ("def prepare", "async def prepare"),
        ("def __call__", "async def __call__"),
        ("return self.prepare", "return\n        return self.prepare"),
        (
            "return self.prepare",
            "if environ['REQUEST_METHOD']=='GET': return\n        return self.prepare",
        ),
        (
            "return self.prepare",
            "if environ['PATH_INFO']=='/health': return\n        return self.prepare",
        ),
        ("return Envelope(bag)", "return []"),
        ("return Envelope(bag)", "return Envelope(other)"),
        ("self.value=", "if self.method=='GET': return\n        self.value="),
        ("self.value=", "if unknown: return\n        self.value="),
        ("self.value=", "self.value=0\n        self.value="),
        ("class Second:", "Port.__call__ = fake\nclass Second:"),
        ("class Second:", "Port = factory()\nclass Second:"),
    ],
)
def test_unsafe_control(before, after):
    a = example()
    altered = a | {LIB: APP.replace(before, after)}
    for old, new in [(a, altered), (altered, a), (altered, altered)]:
        assert TEST not in ask(old, change(new))


@pytest.mark.parametrize(
    "suffix",
    [
        "Launch = other\n",
        "Launch.__call__ = replacement\n",
        "if active: Launch = other\n",
        "exec(text)\n",
        "from webtest import *\n",
        "def setup_module(): patch()\n",
        "class Shadow:\n    Launch.prepare = other\n",
    ],
)
def test_namespace(suffix):
    a = example()
    a["checks/test_wire.py"] += suffix
    assert not ask(a)


@pytest.mark.parametrize(
    "effect",
    [
        "from vessel import Launch\nLaunch.prepare=other",
        "import vessel\nsetattr(vessel.Launch,'prepare',fake)",
        "patch()",
        "import pytest\ndef pytest_configure(config): pass",
        "from vessel import Launch\nsaved = [Launch()]",
    ],
)
def test_sibling(effect):
    assert not ask(example() | {"checks/test_neighbor.py": effect})


def test_multiple_edits_deleted_and_ambiguous_factory():
    a = example()
    assert not ask(a, a)
    assert not ask(a, a | {LIB: APP.replace("self.value=source.get('HTTP_COOKIE')", "pass")})
    assert not ask(
        a, change(a) | {LIB: change(a)[LIB].replace("source['REQUEST_METHOD']", "'GET'")}
    )
    assert not ask(
        a | {"checks/test_wire.py": CLIENT + CALL.replace("Launch()", "choose(Launch(), other)")}
    )
    assert not ask(
        a | {"checks/test_wire.py": CLIENT + CALL.replace("wire.get('/health')", "render('about')")}
    )
    assert not ask(
        a | {"checks/test_wire.py": CLIENT + CALL.replace("wire.get('/health')", "Response('ok')")}
    )


def test_guards_can_pass():
    a = example()
    a[LIB] = APP.replace(
        "return self.prepare",
        "if environ['REQUEST_METHOD']=='POST': return\n        return self.prepare",
    )
    assert TEST in ask(a)


def test_malformed_and_independent(monkeypatch):
    a = example()
    b = change(a)
    cfg = settings(a, b)
    proof = ask(a)[TEST]
    monkeypatch.setattr(engine, "study", None)

    def valid(row):
        return checker.verify(a, b, cfg, TEST, row)

    assert valid(proof)
    for side in ["base", "head"]:
        for edit in ["method", "receiver", "missing", "range", "callback", "revision", "terminal"]:
            bad = deepcopy(proof)
            r = bad[side]
            if edit == "method":
                r["method"] = "DELETE"
            if edit == "receiver":
                r["application"][0] = LIB + "::Second"
            if edit == "missing":
                r["path"].pop(2)
            if edit == "range":
                r["path"][1]["span"][0] += 1
            if edit == "callback":
                r["path"][-2]["owner"] = "other.py::Other.__call__"
            if edit == "terminal":
                r["path"][-1]["span"][2] += 1
            if edit == "revision":
                del bad[side]
            assert not valid(bad)
    assert not valid(None)
    assert not valid(proof | {"unexpected": False})
    cfg["head"]["tree"]["tree"].pop()
    assert not valid(proof)


def test_spewe_panel():
    from scripts.operation_arms import captured

    f = json.loads((ROOT / "datasets/relay-fresh-v1/screen/relay_063.json").read_bytes())
    a, b = [f["inputs"][k]["files"] for k in ("base", "head")]
    cfg = {k: captured(f["inputs"][k]["files"], f, k) for k in ("base", "head")}
    tests = f["discovery"]["head"]["discovered_ids"]
    failures = {}
    proofs = engine.study(a, b, tests, cfg, failures=failures)
    assert set(proofs) == {
        "tests/test_app.py::test_" + name
        for name in [
            "404",
            "none_response",
            "response_default_headers",
            "response_as_str",
            "form_submission",
            "form_submission_with_file",
            "url_argument_parsing",
            "url_qs_parsing",
            "app_absent_template",
            "json_payload",
        ]
    }
    assert proofs == engine.study(
        dict(reversed(a.items())), dict(reversed(b.items())), tests[::-1], cfg
    )
    assert len(failures) == 5
    for sid, p in proofs.items():
        assert checker.verify(a, b, cfg, sid, p)
        assert p["base"]["path"][-1]["span"][::2] == [88, 88]
        assert p["head"]["path"][-1]["span"][::2] == [88, 89]


@pytest.mark.parametrize(
    "change_at,source",
    [
        ("test", "    Launch=None\n"),
        ("test", "    Client=None\n"),
        ("test", "    from external import Launch\n"),
        ("test", "    del Launch\n"),
        ("test", "    def Client(): pass\n"),
        ("callback", "        Envelope=None\n"),
        ("module", "from webtest import TestApp as X\nshadow=X\nshadow.get=other"),
        (
            "sibling",
            "from vessel import Launch\n"
            "class Manager:\n"
            "    def __init__(self): Launch.overwrite()\n"
            "obj=Manager()",
        ),
        (
            "sibling",
            "from vessel import Launch\n"
            "class Manager:\n"
            "    def __init__(self): self.other=Launch\n"
            "other=Manager()",
        ),
        (
            "sibling",
            "from vessel import Launch\n"
            "class Manager:\n"
            "    def __init__(self): self.data=()\n"
            "    def __getattr__(self,x): return None\n"
            "obj=Manager()",
        ),
        (
            "sibling",
            "from vessel import Launch\n"
            "class A:\n"
            "    def __init__(self): self=Launch; self.prepare=object\n"
            "a=A()",
        ),
        ("sibling", "from vessel import Launch\nobj=Launch()\nobj.prepare=other"),
        (
            "sibling",
            "from vessel import Launch\n"
            "class A:\n"
            "    def __init__(self): self.data=1\n"
            "    def __init_subclass__(self): return None\n"
            "class B(A): pass",
        ),
        ("sibling", "import pytest\n@pytest.fixture(autouse=True)\ndef disrupt(): pass"),
        ("sibling", "from external import Factory\nallocation=Factory()"),
        ("sibling", "import mysetup\nclass Other(mysetup.Base): pass"),
        ("sibling", "import setup"),
        ("module", "import pytest\n@pytest.fixture\ndef wire(): return None\npytestmark=[]"),
    ],
)
def test_shadow_or_mutation_outside_prefix(change_at, source):
    files = example()
    if change_at == "test":
        files["checks/test_wire.py"] += source
    if change_at == "module":
        files["checks/test_wire.py"] += "\n" + source
    if change_at == "callback":
        files[LIB] = APP.replace("return Envelope(bag)", "return Envelope(bag)\n" + source)
    if change_at == "sibling":
        files["checks/test_neighbor.py"] = source
    assert not ask(files)


@pytest.mark.parametrize(
    "effect",
    [
        "class Port:\n"
        "    def __init__(self): self.v=[]\n"
        "    def __call__(self, bag, start):\n"
        "        if self.v: return []\n"
        "        return Envelope(bag)",
        "class Port:\n"
        "    def __call__(self, bag, start):\n"
        "        return Envelope(bag)\n"
        "        yield []",
        "class Port:\n    def __call__(self, bag, start):\n        return self.__call__(bag,start)",
        "class Port:\n"
        "    def __call__(self, bag, start):\n"
        "        self.prepare = start\n"
        "        return self.prepare(bag)\n"
        "    def prepare(self, bag):return Envelope(bag)",
        "class Port:\n    def __call__(self, bag, Envelope): return Envelope(bag)",
    ],
)
def test_invalid_callable_identity(effect):
    files = example()
    files[LIB] = APP.split("class Port:")[0] + effect
    assert not ask(files)


def test_module_client_location_and_late_factory():
    files = example()
    files["checks/test_wire.py"] = (
        CLIENT + "from vessel.core import Second\n"
        "from vessel import Launch as A\n"
        "first=Second()\n"
        "endpoint=A()\n"
        "public=endpoint\n"
        "def test_wire():\n"
        "    c=Client(public)\n"
        "    c.get('/')"
    )
    assert TEST in ask(files)
    for old, new in [
        ("endpoint=A()", "endpoint=Second()"),
        ("endpoint=A()", "endpoint=factory()"),
        ("endpoint=A()\npublic=endpoint", "public=endpoint\nendpoint=A()"),
    ]:
        assert not ask(
            files | {"checks/test_wire.py": files["checks/test_wire.py"].replace(old, new)}
        )


def test_proposed_not_equivalent_to_verified(monkeypatch):
    monkeypatch.setattr(checker, "audit", lambda *args: {TEST: 1})
    assert not ask(example())


def test_previous_policy_and_limits():
    a = example()
    b = change(a)
    inputs = dict(tests=[TEST], settings=settings(a, b), withdrawn=[], direct=[], parent=[])
    relay = {
        "prior": {"orders": {"combined": []}, "discovered": [TEST], "vetos": {}},
        "orders": {"combined": ["kept"]},
    }
    assert engine.extend(a, b, inputs, relay)["order"] == ["kept", TEST]
    assert engine.extend(a, b, inputs, relay, enabled=False)["order"] == ["kept"]
    for key in ["withdrawn", "parent", "direct"]:
        assert engine.extend(a, b, inputs | {key: [TEST]}, relay)["order"] == ["kept"]
    relay["prior"]["vetos"] = {TEST: {"accepted": False}}
    assert engine.extend(a, b, inputs, relay)["order"] == ["kept"]
    assert not engine.study(a, b, [TEST] + [str(i) for i in range(256)], inputs["settings"])
    cfg = deepcopy(inputs["settings"])
    cfg["base"]["tree"]["truncated"] = True
    assert not engine.study(a, b, [TEST], cfg)


@pytest.mark.parametrize(
    "value",
    [
        "unknown(source)",
        "list(source.values())",
        "alias.get('HTTP_AGENT')",
        "{a:b for a,b in source.items() if checker(a)}",
    ],
)
def test_ineligible_replacement(value):
    a = example()
    assert not ask(a, a | {LIB: APP.replace("source.get('HTTP_COOKIE')", value)})


@pytest.mark.parametrize(
    "source",
    [
        "def test_wire():\n    wire=Client(Launch())\n    wire.get('/./bad')",
        "def test_wire():\n    wire=Client(Launch())\n    wire.get('/x', status=True)",
        "def test_wire():\n    wire=Client(Launch())\n    wire.post('/x', params={'a':[]})",
        "def test_wire():\n    wire=Client(Launch())\n    wire.get('/x', extra_environ={})",
        "def test_wire():\n    wire=Client(Launch())\n    wire.form.submit()",
        "def test_wire():\n"
        "    wire=Client(Launch())\n"
        "    wire.post('/x', params={'a':'1','a':'2'})",
    ],
)
def test_client_assumptions(source):
    assert not ask(example() | {"checks/test_wire.py": CLIENT + source})


def test_untrusted_and_partial_rows():
    from scripts.evaluate_wsgi import validate

    a = example()
    b = change(a)
    from scripts.operation_record import digest

    inputs = dict(tests=[TEST], settings=settings(a, b), withdrawn=[], direct=[], parent=[])
    prior = dict(discovered=[TEST], orders={"combined": []}, vetos={})
    relay = dict(prior=prior, orders={"combined": ["old"]}, sources=[digest(a), digest(b)])
    choice = engine.extend(a, b, inputs, relay)
    validate(a, b, inputs, relay, choice)
    for proposal in [
        choice | {"order": [TEST, "old"]},
        choice | {"proofs": {}},
        choice | {"refusals": {TEST: "?"}},
    ]:
        with pytest.raises(ValueError):
            validate(a, b, inputs, relay, proposal)
    for key in ["operation", "inputs", "conditions"]:
        changed = deepcopy(choice)
        del changed["proofs"][TEST][key]
        with pytest.raises(ValueError):
            validate(a, b, inputs, relay, changed)


def test_bound_early_exit_and_field():
    a = example()
    a[LIB] = APP.replace("self.value=", "if self.method!='GET': return\n        self.value=")
    assert TEST in ask(a)
    a["checks/test_wire.py"] = CLIENT + CALL.replace(
        "wire.get('/health')", "wire.post('/x', {'page':'1'})"
    )
    assert not ask(a)


def test_trusted_types_and_globals():
    for p, text in [
        ("src/vessel/setup.py", "import os\nsetup(run())"),
        ("checks/pytest.py", ""),
        ("checks/webtest/__init__.py", "class TestApp: pass"),
        ("src/vessel/__init__.py", "from .core import Port as Launch\nLaunch=Launch"),
        (
            "src/vessel/__init__.py",
            "from .core import Port as Launch\nfrom .core import Second as Launch",
        ),
        (
            "src/vessel/__init__.py",
            "from .core import Port as Launch\ndef __getattr__(key): return Launch",
        ),
    ]:
        assert not ask(example() | {p: text}), p


def test_sealed_receiver_path_rejects_interference():
    from scripts.operation_arms import captured

    f = json.loads((ROOT / "datasets/relay-fresh-v1/screen/relay_063.json").read_bytes())
    a, b = [f["inputs"][k]["files"] for k in ("base", "head")]
    sid = "tests/test_app.py::test_404"
    for p, old, new in [
        ("spewe/http.py", "HTTP_SAFE_METHODS =", "HTTP_SAFE_METHODS ="),
        (
            "spewe/__init__.py",
            "self.routes.append",
            "self.handle=wrapper\n            self.routes.append",
        ),
        (
            "spewe/__init__.py",
            "request = Request(env)",
            "return []\n        request = Request(env)",
        ),
        ("spewe/http.py", "from wsgiref.headers import Headers", "from unknown import Headers"),
        ("spewe/http.py", "self.method = env.get", "self.method = other.get"),
    ]:
        if old == new:
            x, y = (files | {p: files[p] + "\nHTTP_SAFE_METHODS.clear()\n"} for files in (a, b))
        else:
            x, y = (files | {p: files[p].replace(old, new)} for files in (a, b))
        assert not engine.study(x, y, [sid], settings(x, y))
    cfg = {k: captured(f["inputs"][k]["files"], f, k) for k in ("base", "head")}
    proof = engine.study(a, b, [sid], cfg)[sid]
    for phase in [
        "fixture",
        "client allocation",
        "WSGI invocation",
        "constructor",
        "guard binding",
        "field constructor import",
    ]:
        bad = deepcopy(proof)
        path = bad["head"]["path"]
        path.remove(next(x for x in path if x["phase"] == phase))
        assert not checker.verify(a, b, cfg, sid, bad)


def test_bounded_report_and_independent_records():
    a = example()
    test_file = TEST.partition("::")[0]
    a[test_file] += CALL.replace("test_wire", "test_again")
    b = change(a)
    cfg = settings(a, b)
    other = TEST.replace("::test_wire", "::test_again")
    both = engine.study(a, b, [TEST, other], cfg)
    both[TEST]["base"]["path"][-1]["span"].clear()
    assert checker.verify(a, b, cfg, other, both[other])
    callers = [TEST] + [str(i) for i in range(300)]
    inputs = dict(tests=callers, settings=cfg, withdrawn=[], direct=[], parent=[])
    relay = {
        "prior": {"orders": {"combined": []}, "discovered": callers, "vetos": {}},
        "orders": {"combined": []},
    }
    assert engine.extend(a, b, inputs, relay)["refusals"] == dict.fromkeys(callers, "caller budget")


def test_receiver_parameter_can_be_renamed():
    a = example()
    a[LIB] = a[LIB].replace("self", "instance")
    assert TEST in ask(a)


@pytest.mark.parametrize(
    "hazard",
    [
        "from opaque import Base\nclass Side(Base): pass",
        "import pytest\n@pytest.fixture(name='agent')\ndef alternative(): return None",
        "class Side:\n    def __init__(self): self.__dict__['prepare']=hidden\nvalue=Side()",
    ],
)
def test_sibling_class_effects(hazard):
    assert not ask(example() | {"checks/test_side.py": hazard})


def test_ambiguous_application_fields():
    a = example()
    a[LIB] = APP.replace(
        "class Port:",
        "class Port:\n    def __init__(self):\n        self.routes=[]\n        self.routes=None",
    )
    assert not ask(a)


def test_guard_binding_is_not_the_argument():
    a = example()
    a[LIB] = "REQUEST='GET'\n" + APP.replace("source", "REQUEST").replace(
        "self.value=", "if self.method != REQUEST: return\n        self.value="
    )
    b = a | {LIB: a[LIB].replace("HTTP_COOKIE", "HTTP_AGENT")}
    assert not ask(a, b)

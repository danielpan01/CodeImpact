"""Only authored text and authenticated data. No Pyramid, Wired or WebTest imports."""

import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import request_service as engine  # noqa: E402
from scripts import request_service_check as check  # noqa: E402
from scripts.relay_delivery_campaign import capture  # noqa: E402

PKG = "src/harbour/__init__.py"
TEST = "checks/test_port.py"
SID = TEST + "::test_first"
APP = """from wired import ServiceRegistry as Catalog
from pyramid.interfaces import IRequest as Token
from zope.interface import Interface
class Protocol(Interface):
    pass
def provision(incoming):
    stock=incoming.registry.getUtility(Protocol)
    box=stock.create_container()
    box.set(incoming, Token)
    return box
def search(packet):
    return packet.cargo.get(Token)
def includeme(settings):
    settings.add_request_method(provision, 'cargo', reify=True)
    settings.add_request_method(search, 'collect')
    settings.registry.registerUtility(Catalog(), Protocol)
"""
IMPORTS = """from pyramid.testing import setUp as begin
from webtest import TestApp as Browser
"""
SETUP = """    config=begin()
    alias=config
    alias.include('harbour')
    alias.add_view(display, renderer='string')
    app=config.make_wsgi_app()
    connection=Browser(app)
"""
VIEW = """def display(packet):
    same=packet
    return same.collect()
"""
CALL = (
    """def test_first():
"""
    + SETUP
    + """    session=connection
    session.get('/')
"""
)
FILES = {PKG: APP, TEST: IMPORTS + VIEW + CALL}


def changed(a):
    return a | {PKG: a[PKG].replace("box.set(", "box.register_singleton(")}


def inputs(a, b):
    return dict(base=capture(a), head=capture(b))


def ask(a=FILES, b=None):
    if b is None:
        b = changed(a)
    return engine.study(a, b, [SID], inputs(a, b))


@pytest.mark.parametrize("use", ["same.collect()", "same.cargo", "same.cargo.get(object)"])
@pytest.mark.parametrize("hook", ["add_view", "set_root_factory"])
def test_view_or_root(hook, use):
    text = (
        FILES[TEST]
        .replace("same.collect()", use)
        .replace("add_view(display, renderer='string')", hook + "(display)")
    )
    a = FILES | {TEST: text}
    row = ask(a)[SID]
    assert row["head"]["property"] == "cargo"
    assert row["base"]["path"][-1]["phase"] == "edited operation"
    assert check.verify(a, changed(a), inputs(a, changed(a)), SID, row)


@pytest.mark.parametrize("where", [TEST, "conftest.py", "checks/conftest.py"])
def test_provided_client(where):
    a = {PKG: APP, TEST: ""}
    a[where] = (
        IMPORTS
        + VIEW
        + "import pytest\n@pytest.fixture()\ndef client():\n"
        + SETUP
        + "    return connection\n"
    )
    a[TEST] += "def test_first(client):\n    client.get('/')"
    assert SID in ask(a)
    if where != TEST:
        a[TEST] += "\nimport pytest\n@pytest.fixture\ndef client(): return None"
        assert not ask(a)


@pytest.mark.parametrize(
    "prefix",
    [
        "packet.cargo=old",
        "del packet.cargo",
        "packet.__dict__['cargo']=old",
        "packet.cargo.clear()",
        "packet=other",
        "return None",
        "if active: return",
        "setattr(packet,'cargo',old)",
        "observe(packet)",
        "raise ValueError()",
        "other.collect()",
        "packet.registry=other",
        "yield packet",
        "packet.collect=other",
    ],
)
def test_first_access(prefix):
    assert not ask(FILES | {TEST: FILES[TEST].replace("same=packet", prefix + "\n    same=packet")})


@pytest.mark.parametrize(
    "before,after",
    [
        ("same.collect()", "other.collect()"),
        ("same.collect()", "same.unrelated"),
        ("same.collect()", "same.collect(1)"),
        ("same.collect()", "same.collect"),
        ("session.get('/')", "return session"),
        ("def display", "async def display"),
        ("alias.include", "second=begin()\n    alias.include"),
        ("alias.include", "if active: alias.include"),
        ("alias.add_view", "alias.add_view(display)\n    alias.add_view"),
        ("alias.add_view", "escape(display)\n    alias.add_view"),
        ("alias.add_view", "alias.set_request_factory(custom)\n    alias.add_view"),
        ("alias.add_view", "config=other\n    alias.add_view"),
        ("alias.add_view", "alias.add_request_method(fake,'cargo',reify=True)\n    alias.add_view"),
        ("Browser(app)", "Browser(other)"),
        ("Browser(app)", "Browser(factory())"),
        ("app=config", "alias.commit()\n    app=config"),
        ("app=config", "return\n    app=config"),
        ("session=connection", "alias.add_view(other)\n    session=connection"),
        ("config=begin()", "config=begin(autocommit=False)"),
        ("session.get('/')", "session.get(dynamic)"),
        ("session.get('/')", "session.get('/missing')"),
        ("session.get('/')", "session.get('/')\n    Browser=None"),
        ("session.get('/')", "session.get('/')\n    yield 1"),
        ("alias.add_view", "monkeypatch.setattr(alias,'make_wsgi_app',other)\n    alias.add_view"),
        ("display, renderer", "display, name='missing', renderer"),
    ],
)
def test_wrong_application_or_invocation(before, after):
    bad = FILES | {TEST: FILES[TEST].replace(before, after)}
    assert bad != FILES
    for a, b in [(FILES, bad), (bad, FILES), (bad, bad)]:
        assert not ask(a, changed(b))


@pytest.mark.parametrize(
    "before,after",
    [
        ("packet.cargo", "other.cargo"),
        ("packet.cargo", "packet.other"),
        ("return packet.cargo", "return None\n    return packet.cargo"),
        ("'cargo'", "dynamic"),
        ("reify=True", "reify=False"),
        ("reify=True", "reify=flag"),
        ("provision,", "other,"),
        ("def provision", "async def provision"),
        ("box=stock.", "return old\n    box=stock."),
        ("box=stock.", "box=foreign."),
        ("box=stock.", "box=stock.\u0066ake()."),
        ("box.set(incoming", "box.set(other"),
        ("box.set(", "if ready: box.set("),
        ("stock=incoming", "incoming=other\n    stock=incoming"),
        ("Token)", "unknown)"),
        ("from wired import", "from foreign import"),
        ("settings.registry.registerUtility(Catalog(), Protocol)", "pass"),
        (
            "settings.registry",
            "settings.registry.registerUtility(Catalog(),Protocol)\n    settings.registry",
        ),
        (
            "settings.add_request_method(search",
            "settings.add_request_method(search,'cargo')\n    settings.add_request_method(search",
        ),
        (
            "settings.add_request_method(search",
            "settings.add_request_method(search,'collect')\n    settings.add_request_method(search",
        ),
        (
            "settings.add_request_method(search",
            "escape(provision)\n    settings.add_request_method(search",
        ),
        ("settings.registry", "settings=other\n    settings.registry"),
    ],
)
def test_ambiguous_provider(before, after):
    bad = FILES | {PKG: APP.replace(before, after)}
    assert bad != FILES
    assert not ask(bad)
    assert not ask(FILES, changed(bad))
    assert not ask(bad, changed(FILES))


@pytest.mark.parametrize(
    "bad",
    [
        "from harbour import provision\nprovision=other",
        "def setup_function(): install()",
        "import pytest\n@pytest.fixture(autouse=True)\ndef side(): patch()",
        "def test_other():\n    Config.attr=custom",
        "def pytest_configure(config): pass",
        "state=[]",
        "class Request:\n    def __getattr__(self,n): return None",
        "import harbour\nharbour.provision=other",
        "import harbour\nsetattr(harbour,'provision',fake)",
        "def test_other(monkeypatch): monkeypatch.setattr(provision,'x',1)",
        "import harbour\nharbour.provision.__dict__['x']=True",
    ],
)
def test_interference(bad):
    assert not ask(FILES | {"checks/test_next.py": bad})


def test_inventory_and_edit_correspondence():
    b = changed(FILES)
    assert not ask(FILES, FILES)
    for text in [
        "pass",
        "box.register_singleton(incoming, Token)\n    box.register_singleton(incoming, Token)",
    ]:
        assert not ask(
            FILES, b | {PKG: b[PKG].replace("box.register_singleton(incoming, Token)", text)}
        )
    assert not ask(FILES, b | {PKG: b[PKG].replace("provision", "install")})
    assert not ask(FILES, b | {"more.py": ""})
    for side in ["base", "head"]:
        for fault in ["hash", "missing", "truncated"]:
            cfg = inputs(FILES, b)
            tree = cfg[side]["tree"]
            if fault == "hash":
                tree["tree"][0]["sha"] = "bad"
            if fault == "missing":
                tree["tree"].pop()
            if fault == "truncated":
                tree["truncated"] = True
            assert not engine.study(FILES, b, [SID], cfg)


def test_rebuild_and_corruption(monkeypatch):
    a = FILES
    b = changed(a)
    cfg = inputs(a, b)
    record = ask()[SID]
    monkeypatch.setattr(engine, "study", None)
    assert check.verify(a, b, cfg, SID, record)
    for k in record:
        x = deepcopy(record)
        del x[k]
        assert not check.verify(a, b, cfg, SID, x)
    for side in ("base", "head"):
        for key in (
            "configuration",
            "request",
            "getter",
            "property",
            "registration",
            "client",
            "callback",
            "cache",
            "method",
            "url",
            "utility",
        ):
            x = deepcopy(record)
            x[side][key] = "forged"
            assert not check.verify(a, b, cfg, SID, x)
        for i, _event in enumerate(record[side]["path"]):
            for key in ("owner", "span", "syntax", "phase"):
                x = deepcopy(record)
                x[side]["path"][i][key] = None
                assert not check.verify(a, b, cfg, SID, x)
            x = deepcopy(record)
            x[side]["path"].pop(i)
            assert not check.verify(a, b, cfg, SID, x)
    assert not check.verify(a, b, cfg, "tests/test_other.py::test_first", record)
    assert not check.verify(b, a, cfg, SID, record)
    assert not check.verify(a, b, cfg, SID, None)


def test_pyramid_capture():
    from scripts.operation_arms import captured

    c = json.loads((ROOT / "datasets/relay-fresh-v1/screen/relay_061.json").read_bytes())
    a, b = [c["inputs"][s]["files"] for s in ("base", "head")]
    cfg = {s: captured(c["inputs"][s]["files"], c, s) for s in ("base", "head")}
    ids = c["discovery"]["head"]["discovered_ids"]
    why = {}
    rows = engine.study(a, b, ids, cfg, why)
    expected = {
        "tests/test_it.py::TestIntegration_register_service" + kind + ".test_" + case
        for kind in ["", "_factory"]
        for case in ["context_sensitive", "iface", "name"]
    }
    expected.update(
        "tests/test_it.py::TestIntegration_register_service_factory.test_" + case
        for case in ["iface_as_class", "with_no_context", "context_does_not_affect_cache"]
    )
    assert set(rows) == expected, why
    assert rows == engine.study(
        dict(reversed(a.items())), dict(reversed(b.items())), ids[::-1], cfg
    )
    assert set(why) == set(ids) - expected
    for row in rows.values():
        for side in ["base", "head"]:
            assert row[side]["path"][-1]["span"][::2] == [134, 134]
            assert (
                row[side]["path"][-1]["owner"] == "src/pyramid_services/__init__.py::get_services"
            )
    assert all(check.audit(a, b, cfg, rows).values())


@pytest.mark.parametrize(
    "effect",
    [
        "settings.add_request_method(provision, 'cargo', reify=True)",
        "settings.add_request_method(provision, 'other', reify=maybe)",
        "settings.include('other')",
        "settings.registry.registerUtility(Catalog(), Protocol)",
        "if ready: settings.add_request_method(search)",
        "settings.set_root_factory(front)",
    ],
)
def test_late_registration(effect):
    assert not ask(FILES | {PKG: APP + "    " + effect + "\n"})


@pytest.mark.parametrize(
    "bad",
    [
        "from foreign import Activated\nclass Danger(Activated): pass",
        "def test_earlier():\n    shared.append(client)",
        "import os\nstart=launch()",
        "import unittest\nclass Before(unittest.TestCase):\n    def setUpClass(cls): mutate()",
        "def setup_module(): escape()",
    ],
)
def test_cross_scope_policy(bad):
    assert not ask(FILES | {"checks/test_earlier.py": bad})


def test_uses_one_client_only():
    for second in ["begin()", "Browser(other)", "some_factory()"]:
        a = FILES | {
            TEST: FILES[TEST].replace(
                "session=connection", "other=" + second + "\n    session=connection"
            )
        }
        assert not ask(a)


def test_module_alias_and_unbound_provider():
    renamed = APP.replace("def includeme", "chosen=provision\ndef includeme").replace(
        "(provision,", "(chosen,"
    )
    assert ask(FILES | {PKG: renamed})
    assert not ask(FILES | {PKG: renamed + "\nchosen=search"})
    assert not ask(FILES | {PKG: renamed.replace("chosen=provision", "chosen=foreign")})


@pytest.mark.parametrize(
    "key", ["registry", "__dict__", "context", "path", "method", "environ", "headers", "GET"]
)
def test_native_request_properties(key):
    assert not ask(FILES | {PKG: APP.replace("cargo", key)})


def test_inconsistent_revisions_and_top_level_receiver():
    b = changed(FILES)
    assert not ask(
        FILES, b | {TEST: FILES[TEST].replace("return same.collect()", "return same.cargo")}
    )
    assert not ask(
        FILES, b | {TEST: FILES[TEST].replace("session.get('/')", "session.get('/else')")}
    )
    assert not ask(
        FILES | {TEST: FILES[TEST].replace("alias.include", "config=other\n    alias.include")}
    )


def test_missing_scope_or_budget():
    b = changed(FILES)
    assert not engine.study(FILES, b, [SID], None)
    assert not engine.study(FILES, b, [SID] + [str(i) for i in range(256)], inputs(FILES, b))
    assert not engine.study(FILES, b, [SID], inputs(FILES, FILES))
    assert not ask(FILES | {TEST: "\n".join(["# comment"] * 180000) + FILES[TEST]})


def test_mechanism_off_and_checker_refusal(monkeypatch):
    b = changed(FILES)
    args = (FILES, b, inputs(FILES, b), ["retained"], [SID])
    assert engine.extend(*args, enabled=False)["order"] == ["retained"]
    assert engine.extend(*args)["order"] == ["retained", SID]
    monkeypatch.setattr(check, "audit", lambda *args: {SID: 1})
    assert engine.extend(*args)["order"] == ["retained"]


@pytest.mark.parametrize(
    "before,after",
    [
        ("def display(packet):", "def display(packet=missing):"),
        ("def display(packet):", "def display(packet):\n    pass\n    return None\n"),
        (
            "def test_first():",
            "class Before:\n    def __bool__(self): raise ValueError\ndef test_first():",
        ),
        ("def test_first():", "def test_other():\n    install(display)\ndef test_first():"),
        ("alias.add_view", "def unused(x=unknown): pass\n    alias.add_view"),
        ("def test_first():", "def teardown_module(): escape(display)\ndef test_first():"),
        (
            "def test_first():",
            "def test_prior():\n    display.cache['entry']=None\ndef test_first():",
        ),
        (
            "def test_first():",
            "def test_prior():\n    import harbour as lib\n"
            "    patch(lib.provision)\ndef test_first():",
        ),
        ("def test_first():", "def test_first():\n    config=begin()"),
    ],
)
def test_eager_effects_and_cross_test_escapes(before, after):
    assert not ask(FILES | {TEST: FILES[TEST].replace(before, after)})


def test_import_root_and_fixture_collision():
    assert not ask(FILES | {"checks/harbour.py": "def includeme(settings): pass"})
    assert not ask(FILES | {"checks/harbour/__init__.py": "def includeme(settings): pass"})
    a = {
        PKG: APP,
        TEST: IMPORTS + VIEW + "def test_first(Browser):\n" + SETUP + "    connection.get('/')",
        "conftest.py": "import pytest\n@pytest.fixture\ndef Browser():\n"
        + SETUP
        + "    return connection\n",
    }
    assert not ask(a)


def test_independent_callback_identity():
    test = FILES[TEST].replace(
        "alias.add_view(display, renderer='string')",
        "alias.set_root_factory(resource)\n    alias.add_view(display, context=Box)",
    )
    test = "from origin import resource\nclass Box:pass\n" + test
    assert not ask(
        FILES | {TEST: test, "origin.py": "class Box:pass\ndef resource(req):return Box()"}
    )


def test_negative_provider_prerequisites():
    for replacement in [
        "def provision(incoming):\n    return None",
        "def provision(incoming):\n    if again: return incoming.cargo",
    ]:
        assert not ask(FILES | {PKG: APP.replace("def provision(incoming):", replacement)})
    for fragment in [
        "class Bad(Interface): pass\nProtocol=Bad\n",
        "def teardown_function(): pass\n",
        "def not_called(missing=unknown): pass\n",
    ]:
        assert not ask(FILES | {PKG: APP + fragment})


def test_append_only_limits_and_veto_inventory():
    b = changed(FILES)
    args = (FILES, b, inputs(FILES, b))
    assert engine.extend(*args, ["protected", SID], [SID])["order"] == ["protected", SID]
    assert not engine.extend(*args, [], [])["proofs"]
    assert not engine.extend(*args, [], [str(i) for i in range(257)])["proofs"]


def test_same_name_different_configuration():
    a = FILES | {
        TEST: FILES[TEST]
        .replace("alias=config", "alias=begin()")
        .replace("alias.add_view", "config.include('harbour')\n    alias.add_view")
    }
    assert not ask(a)


def test_independent_records():
    files = FILES | {TEST: FILES[TEST] + CALL.replace("test_first", "test_second")}
    sid = TEST + "::test_second"
    entries = engine.study(files, changed(files), [SID, sid], inputs(files, changed(files)))
    a, b = entries[SID], entries[sid]
    assert a["head"]["request"] != b["head"]["request"]
    saved = deepcopy(b)
    a["inputs"].clear()
    for part in a["head"]["path"]:
        part["span"].clear()
    assert saved == b


@pytest.mark.parametrize(
    "old,new",
    [
        (
            "if isinstance(service_factory, SingletonServiceWrapper):",
            "if isinstance(service_factory, Missing):",
        ),
        (
            "type_name = _type_name(service_factory.service)",
            "type_name = _type_name(service_factory.other)",
        ),
        (
            'intr = config.introspectable(\n        category_name="pyramid_services"',
            'config = config.introspectable(\n        category_name="pyramid_services"',
        ),
        ('discriminator = ("service factories"', "discriminator = (unknown"),
        ('intr["registry"] = registry', 'intr["registry"] = other'),
        ("order=PHASE2_CONFIG", "order=unknown"),
        ("registry.registerUtility(registry,", "registry.registerUtility(other,"),
    ],
)
def test_action_prerequisites(old, new):
    c = json.loads((ROOT / "datasets/relay-fresh-v1/screen/relay_061.json").read_bytes())
    path = "src/pyramid_services/__init__.py"
    sides = []
    for side in ("base", "head"):
        files = c["inputs"][side]["files"]
        assert old in files[path]
        sides.append(files | {path: files[path].replace(old, new)})
    a, b = sides
    assert not engine.study(a, b, c["discovery"]["head"]["discovered_ids"], inputs(a, b))


@pytest.mark.parametrize("change", ["alias.include", "alias.make_wsgi_app", "alias.add_view"])
def test_wrong_config_instance(change):
    text = (
        FILES[TEST]
        .replace("app=config.make_wsgi_app", "app=alias.make_wsgi_app")
        .replace(change, change.replace("alias", "different"))
    )
    assert not ask(FILES | {TEST: text})


def test_historical_conditional_tag_does_not_imply_a_certificate():
    from scripts.evaluate_request_service import classification

    prior = dict(shipped_kinds={}, direct=[], kinds={SID: "conditional"}, reach={}, proofs={})
    info = dict(prior=prior, delivery={})
    chosen = dict(orders={"enabled": [SID]}, proofs={})
    assert classification(info, {"proofs": {}}, chosen, "enabled")[SID] == "prior conditional"
    prior["reach"][SID] = "conditional"
    assert classification(info, {"proofs": {}}, chosen, "enabled")[SID] == "conditional"


@pytest.mark.parametrize("hook", ["_callSetUp", "_callTestMethod", "_callTearDown", "_callCleanup"])
def test_framework_delivery_override(hook):
    import textwrap

    path = TEST + "::TestClient.test_first"
    text = IMPORTS + VIEW + "import unittest\nclass TestClient(unittest.TestCase):\n"
    text += textwrap.indent(CALL.replace("test_first()", "test_first(self)"), "    ")
    a = FILES | {TEST: text}
    assert engine.study(a, changed(a), [path], inputs(a, changed(a)))
    a[TEST] += f"    def {hook}(self, *args): return None\n"
    assert not engine.study(a, changed(a), [path], inputs(a, changed(a)))


def test_foreign_callback_argument_cannot_borrow_local_class():
    files = {
        PKG: APP.replace("def search(packet)", "def search(packet, detail)"),
        TEST: IMPORTS + "from branches import display\nclass Details: pass\n" + CALL,
        "branches.py": "class Details:\n    def __init__(self): raise LookupError\n"
        "def display(req): return req.collect(Details())",
    }
    assert not ask(files)


def test_local_builtin_replacement_before_default_guard():
    app = APP.replace(
        "def search(packet):",
        "marker=object()\ndef search(packet, value=marker, getattr=None):\n"
        "    if value is marker:\n        value=getattr(packet, 'context', None)",
    )
    assert not ask(FILES | {PKG: app})


def test_multiple_proposals_and_bad_input_shape():
    assert not check.audit(FILES, changed(FILES), inputs(FILES, changed(FILES)), [SID])
    assert not engine.study({TEST: None}, changed(FILES), [SID], {})

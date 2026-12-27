"""Static source counterexamples for conditional fixture and factory delivery."""

import json
from copy import deepcopy
from pathlib import Path
from random import Random

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
SID = "checks/test_lights.py::test_signal"
TARGET = "station.py::broadcast"
APP = "def broadcast(message):\n    return 41\n"
PLUGIN = """from pytest import fixture
from station import broadcast
@fixture(name="radio")
def provide():
    return broadcast
"""
CALL = "def test_signal(radio):\n    radio('ping')\n"
REG = 'pytest_plugins = ["signals"]\n'


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import atlas_plugin

    return atlas_plugin


def source(plugin=PLUGIN, test=CALL, reg=REG, app=APP):
    return AnalysisRequest.model_validate(
        {
            side: {
                "files": {
                    "conftest.py": reg,
                    "signals.py": plugin,
                    "checks/test_lights.py": test,
                    "station.py": app.replace("41", value),
                }
            }
            for side, value in [("base", "41"), ("head", "32")]
        }
    )


def infer(api, pair, *, enabled=True):
    return api.prove(
        pair, SID, TARGET, extra=dict(base={}, head={}), revisions=None, enabled=enabled
    )


def declined(row):
    return row is None or row["action"] == "retain"


def test_conditional_activation_and_ordered_sites(api):
    pair = source()
    assert api.applicable(TARGET, pair)
    row = infer(api, pair)
    assert row["action"] == "add" and row["kind"] == "plugin"
    assert row["assumptions"] == ["pytest-explicit-v1"]
    for side in ["before", "after"]:
        trace = row[side]["steps"]
        assert trace[0]["symbol"] == SID
        kinds = [item["phase"] for item in trace]
        assert kinds.index("activation") < kinds.index("fixture") < kinds.index("invocation")
        assert kinds[-1] == "operation"
        assert row[side]["expression"] == [2, 11, 2, 13]
        assert trace[-1]["site"] == row[side]["expression"]
    assert declined(infer(api, pair, enabled=False))


@pytest.mark.parametrize(
    "fixture,test",
    [
        ("return broadcast", "radio('ping')"),
        ("yield broadcast", "radio('ping')"),
        ("def send():\n        broadcast('go')\n    return send", "radio()"),
        ("return Beacon().fire", "radio()"),
        ("station = Beacon()\n    return station", "radio.fire()"),
        ("return Relay(broadcast)", "radio.fire()"),
        ("return Relay(broadcast).send", "radio('ok')"),
        ("return Beacon() if True else None", "radio.fire()"),
    ],
)
def test_value_delivery(api, fixture, test):
    plugin = PLUGIN.replace("return broadcast", fixture)
    plugin += """
class Beacon:
    def fire(self):
        broadcast('go')
class Relay:
    def __init__(self, sender):
        self.send = sender
    def fire(self):
        self.send('go')
"""
    row = infer(api, source(plugin=plugin, test=CALL.replace("radio('ping')", test)))
    assert row["action"] == "add"


@pytest.mark.parametrize(
    "reg",
    [
        "",
        'pytest_plugins = ["missing"]',
        'pytest_plugins = ["signals", "signals"]',
        "pytest_plugins = get_plugins()",
        'pytest_plugins = ["signals", "external"]',
        REG + "pytest_plugins = []",
        REG + "def pytest_sessionstart(session): pass",
        REG + "from pytest import fixture\n@fixture\ndef radio(): pass",
        REG + "from pytest import fixture\n@fixture(autouse=True)\ndef halt(): raise ValueError",
    ],
)
def test_registration_is_required_but_insufficient(api, reg):
    assert declined(infer(api, source(reg=reg)))


@pytest.mark.parametrize(
    "plugin",
    [
        PLUGIN.replace("return broadcast", "raise RuntimeError"),
        PLUGIN.replace("return broadcast", "yield None\n    broadcast('no')"),
        PLUGIN.replace("return broadcast", "return unknown()"),
        PLUGIN.replace("provide()", "provide(radio)"),
        PLUGIN.replace("provide()", "provide(unknown)"),
        PLUGIN.replace("name=", 'scope="session", name='),
        PLUGIN.replace("name=", "params=[1], name="),
        PLUGIN.replace("def provide", "async def provide"),
        PLUGIN.replace("return broadcast", "return other"),
        PLUGIN + '@fixture(name="radio")\ndef alternative(): return broadcast',
        PLUGIN + "broadcast = None",
        PLUGIN + "def pytest_addoption(parser): parser.report()",
        PLUGIN + "class Fault:\n    def __slots__(self): pass",
        PLUGIN + "class Fault(metaclass=foreign): pass",
        PLUGIN + "class Fault:\n    value = build()",
        PLUGIN + "class Fault:\n    def __init_subclass__(cls): pass",
        PLUGIN + "class Fault:\n    def __get__(self, obj, cls): pass",
    ],
)
def test_setup_or_binding_unverified_on_one_side(api, plugin):
    pair = source()
    pair.head.files["signals.py"] = plugin
    assert declined(infer(api, pair))


@pytest.mark.parametrize(
    "test",
    [
        "def test_signal(radio): pass",
        "def test_signal(): radio('ping')",
        "def test_signal(radio): radio = print; radio('ping')",
        "def test_signal(radio): raise ValueError; radio('ping')",
        "def test_signal(radio): stream = radio",
        "def test_signal(radio): use(radio)",
        "async def test_signal(radio): radio('ping')",
        "def test_signal(radio): yield radio('ping')",
        "def test_signal(radio): return; radio('ping')",
        "def test_signal(radio): yield from radio('ping')",
    ],
)
def test_request_is_distinct_from_invocation(api, test):
    assert declined(infer(api, source(test=test)))


def test_setup_dependency_and_competing_order(api):
    plugin = PLUGIN.replace("provide()", "provide(provider)").replace(
        "return broadcast", "return provider"
    )
    plugin += "@fixture\ndef provider(): return broadcast\n"
    assert infer(api, source(plugin=plugin))["action"] == "add"
    setup = PLUGIN + "@fixture(autouse=True)\ndef activate(radio): radio('setup')\n"
    assert infer(api, source(plugin=setup, test="def test_signal(): pass"))["action"] == "add"
    setup += "@fixture(autouse=True)\ndef broken(): raise RuntimeError\n"
    assert declined(infer(api, source(plugin=setup, test="def test_signal(): pass")))


def test_deterministic_renaming_fixture_alias_and_file_order(api):
    rng = Random(37)
    for i in range(12):
        word = "channel" + str(rng.randrange(10000))
        pair = source(plugin=PLUGIN.replace("radio", word), test=CALL.replace("radio", word))
        for rev in (pair.base, pair.head):
            rev.files["unused.py"] = f"RATE = {i}\n"
            rev.files["station.py"] = "\n# inert\n" + rev.files["station.py"]
        before = infer(api, pair)
        for rev in (pair.base, pair.head):
            rev.files = dict(reversed(rev.files.items()))
        assert before["action"] == "add" and before == infer(api, pair)


@pytest.fixture
def capture():
    data = json.loads((ROOT / "datasets/safe-runner-v1/screen/safe_encode.json").read_bytes())
    return AnalysisRequest.model_validate(data["inputs"]), data["review_data"], data["revisions"]


LIB = "pytest_automock/mock.py"
HOOK = "pytest_automock/plugin.py"
EDIT = LIB + "::default_encode"
TESTS = "tests/test_automock.py"
FIXTURE = "tests/test_plugin.py"
SYNC = TESTS + "::test_lock"
CONTEXT = FIXTURE + "::test_automock_sync"


def library(api, capture, sid, *, checked=False):
    pair, extra, revisions = capture
    return api.prove(pair, sid, EDIT, extra=extra, revisions=revisions if checked else None)


@pytest.mark.parametrize(
    "path,name,kind",
    [
        *[
            (TESTS, "test_" + name, "factory")
            for name in (
                "lock",
                "simple",
                "out_of_sequence",
                "exception",
                "multiple_instance",
                "broken_memory",
                "debug",
                "missed_key",
                "bad_attribute",
                "function_mock",
            )
        ],
        *[
            (FIXTURE, "test_" + name, "plugin")
            for name in (
                "automock_sync",
                "defaults",
                "target_variants",
                "remove",
            )
        ],
    ],
)
def test_real_factory_prefix(api, capture, path, name, kind):
    sid = path + "::" + name
    row = library(api, capture, sid, checked=True)
    assert row["action"] == "add" and row["kind"] == kind, row
    assert row["assumptions"] == ["pytest-explicit-v1"]
    for side in ("before", "after"):
        trace = row[side]["steps"]
        assert len(trace) <= 32
        assert trace[-1]["symbol"] == EDIT
        assert trace[-1]["site"] == row[side]["expression"]
        assert trace[-1]["site"][0] == 28
        assert {s["site"][0] for s in trace if s["symbol"].startswith(LIB)} >= {114, 124}
        phases = [s["phase"] for s in trace]
        assert phases.index("constructor") < phases.index("storage") < phases.index("operation")
        assert ("fixture" in phases) == (kind == "plugin")
        assert ("yield" in phases) == (name in {"test_remove", "test_automock_sync"})
    pair, extra, revisions = capture
    api.verify(pair, sid, EDIT, row, extra=extra, revisions=revisions)


def test_duplicate_name_does_not_advance_the_generator(api, capture):
    row = library(api, capture, FIXTURE + "::test_names_collision", checked=True)
    assert row["action"] == "retain" and "duplicate" in row["reason"].lower()


@pytest.mark.parametrize(
    "path,old,new,sid",
    [
        (LIB, "self.__encode = encode", "self.__encode = decode", SYNC),
        (LIB, "self.__encode = encode", "raise RuntimeError", SYNC),
        (LIB, "request = self.__encode", "request = self.__decode", SYNC),
        (
            LIB,
            "request = self.__encode",
            "if self.__locked: raise RuntimeError\n        request = self.__encode",
            SYNC,
        ),
        (LIB, "default_encode,", "default_decode,", SYNC),
        (LIB, "import gzip", "import gzip\ngzip.compress = print", SYNC),
        (LIB, "class _Proxy:", "class _Proxy:\n    __slots__ = ()", SYNC),
        (LIB, "class _Proxy:", "class _Proxy:\n    def __new__(self): pass", SYNC),
        (LIB, "class _Proxy:", "class _Proxy:\n    def __getattribute__(self, k): pass", SYNC),
        (LIB, "self.__counter = itertools.count()", "self.__counter = external()", SYNC),
        (LIB, "return partial(_Proxy", "return partial(_FunctionAsClass", SYNC),
        (TESTS, "memory=m, locked=True)(1)", "memory=m, locked=True)", SYNC),
        (TESTS, "memory=m, locked=True)(1)", "memory=m, locked=True)(opaque)", SYNC),
        (TESTS, "memory=m, locked=True)(1)", "memory=m, locked=True, encode=print)(1)", SYNC),
        (
            TESTS,
            "with pytest.raises(AutoMockException):",
            "raise ValueError\n    with pytest.raises(AutoMockException):",
            SYNC,
        ),
        (TESTS, "import time", "import time\nfrom somewhere import automock", SYNC),
        (TESTS, "import time", "import time\nautomock = lambda x: x", SYNC),
        (TESTS, "@pytest.mark.asyncio", "", TESTS + "::test_simple"),
        (HOOK, 'scope="session"', 'scope="class"', CONTEXT),
        (HOOK, "yield memories", "raise ValueError\n            yield memories", CONTEXT),
        (HOOK, "m.setattr(obj, name, mocked)", "m.setattr(obj, name, original)", CONTEXT),
        (HOOK, "encode=encode,", "encode=decode,", CONTEXT),
        (HOOK, "memory = {}", "memory = {}\n                encode(memory)", CONTEXT),
        (HOOK, "default=False", "default=True", FIXTURE + "::test_defaults"),
        (HOOK, "m.setattr(obj, name, mocked)", "pass", CONTEXT),
        ("tests/conftest.py", "import pytest", "import pytest\npytest_plugins=['other']", CONTEXT),
        ("tests/conftest.py", "tmp_path)", "request)", CONTEXT),
        ("tests/conftest.py", "storage=tmp_path", "storage='unknown'", CONTEXT),
        (FIXTURE, "t = Namespace.T()", "t = Namespace", CONTEXT),
        (FIXTURE, "t = Namespace.T()", "t = object()", CONTEXT),
        (
            FIXTURE,
            "unlocked=True, remove=False",
            "unlocked=True, remove=False, encode=print",
            CONTEXT,
        ),
    ],
)
def test_one_sided_factory_or_registration_drift(api, capture, path, old, new, sid):
    files = capture[0].head.files
    assert old in files[path]
    files[path] = files[path].replace(old, new)
    assert declined(library(api, capture, sid))


@pytest.mark.parametrize(
    "path,old,new",
    [
        ("pytest.ini", "-x", "-x --invalid"),
        ("pytest.ini", "-x", "-p no:automock"),
        ("pytest.ini", "strict", "auto"),
        ("setup.cfg", "pytest11", "other"),
        ("setup.cfg", "automock = pytest_automock.plugin", "automock = other"),
        (
            "setup.cfg",
            "automock = pytest_automock.plugin",
            "automock = pytest_automock.plugin\n    automock = extra",
        ),
    ],
)
def test_only_the_pinned_runner_scenario(api, capture, path, old, new):
    extra = capture[1]["base"]
    assert old in extra[path]
    extra[path] = extra[path].replace(old, new)
    assert declined(library(api, capture, CONTEXT))


@pytest.mark.parametrize("kind", ["file", "config", "truncated", "extra"])
def test_authenticated_inputs_required(api, capture, kind):
    pair, extra, revisions = capture
    if kind == "file":
        pair.base.files[TESTS] += "\n"
    if kind == "config":
        extra["base"]["pytest.ini"] += "\n"
    if kind == "truncated":
        revisions["head"]["receipt"]["tree"]["truncated"] = True
    if kind == "extra":
        pair.head.files["elsewhere.py"] = "x = 1"
    assert declined(library(api, capture, CONTEXT, checked=True))


@pytest.mark.parametrize(
    "tamper", ["wrong-side", "offset", "missing", "ordinal", "contract", "receiver", "step"]
)
def test_certificate_corruption(api, capture, tamper):
    pair, extra, revisions = capture
    result = library(api, capture, CONTEXT, checked=True)
    row = deepcopy(result)
    before = row["before"]
    if tamper == "wrong-side":
        row["after"] = before
    if tamper == "offset":
        before["expression"][1] += 1
    if tamper == "missing":
        before["steps"].pop(2)
    if tamper == "ordinal":
        before["steps"][0]["site"][0] = True
    if tamper == "contract":
        row["assumptions"] = []
    if tamper == "receiver":
        before["steps"][-2]["detail"] = "different receiver"
    if tamper == "step":
        before["steps"].reverse()
    with pytest.raises(ValueError):
        api.verify(pair, CONTEXT, EDIT, row, extra=extra, revisions=revisions)


@pytest.mark.parametrize(
    "path,old,new,sid",
    [
        (HOOK, "pytest_addoption(parser)", "pytest_addoption(*, parser)", SYNC),
        (HOOK, "pytest_addoption(parser)", "pytest_addoption(options)", SYNC),
        (HOOK, "--automock-remove", "--log-level", SYNC),
        (LIB, "def default_encode(v:", "def default_encode(*, v:", SYNC),
        (LIB, "def __build_call(self, method", "def __build_call(self, *, method", CONTEXT),
        (LIB, "class _Proxy:", "class _Proxy:\n    class __slots__: pass", SYNC),
        (LIB, "class _Proxy:", "class _Proxy:\n    def __classcell__(self): pass", SYNC),
        (LIB, "class _Proxy:", "class _Proxy:\n    class __classcell__: pass", SYNC),
        (LIB, "import gzip", "__builtins__ = False\nimport gzip", SYNC),
        (LIB, "import gzip", "import gzip\n__debug__ = 1", SYNC),
        (FIXTURE, "a = []", "def tmp_path_automock(*targets,**opts): raise RuntimeError", CONTEXT),
        (
            "pytest_automock/__init__.py",
            "from .mock import *",
            "__path__ = 0\nfrom .mock import *",
            CONTEXT,
        ),
        (LIB, "import gzip", "import gzip\n__hidden = int", SYNC),
    ],
)
def test_early_import_or_call_errors(api, capture, path, old, new, sid):
    files = capture[0].head.files
    assert old in files[path]
    files[path] = files[path].replace(old, new)
    assert declined(library(api, capture, sid))


def test_half_receipt_is_not_an_authored_pair(api, capture):
    capture[2]["head"] = None
    assert declined(library(api, capture, SYNC, checked=True))


def test_unverified_local_import_shadows_root(api):
    pair = source()
    pair.head.files["checks/station.py"] = "raise RuntimeError\n"
    assert declined(infer(api, pair))


def test_literal_plugin_name_cannot_match_a_builtin(api):
    pair = source()
    for rev in [pair.base, pair.head]:
        rev.files["warnings.py"] = rev.files.pop("signals.py")
        rev.files["conftest.py"] = REG.replace("signals", "warnings")
    assert declined(infer(api, pair))


def test_local_closure_keeps_its_receiver(api):
    plugin = PLUGIN.replace(
        "return broadcast",
        """target = Reporter(broadcast)
    def callback(message):
        target.notify(message)
    return callback""",
    )
    plugin += """
class Reporter:
    def __init__(self, route):
        self.deliver = route
    def notify(self, value):
        self.deliver(value)
"""
    pair = source(plugin=plugin)
    row = infer(api, pair)
    assert row["action"] == "add"
    api.verify(pair, SID, TARGET, row, extra={"head": {}, "base": {}}, revisions=None)
    pair.head.files["signals.py"] = plugin.replace(
        "return callback", "target=None\n    return callback"
    )
    assert declined(infer(api, pair))


def test_two_receivers_have_distinct_callbacks(api):
    plugin = PLUGIN.replace(
        "return broadcast",
        """good = Receiver(broadcast)
    other = Receiver(ignore)
    return good.fire""",
    )
    plugin += """
class Receiver:
    def __init__(self, deliver):
        self.route = deliver
    def fire(self,value):
        self.route(value)
def ignore(value):
    return None
"""
    pair = source(plugin=plugin)
    assert infer(api, pair)["action"] == "add"
    pair.head.files["signals.py"] = plugin.replace("good.fire", "other.fire")
    assert declined(infer(api, pair))


def test_moved_renamed_and_realiased_package(api, capture):
    pair, extra, _ = capture
    for side, rev in (("base", pair.base), ("head", pair.head)):
        moved = {}
        for path, source_text in rev.files.items():
            source_text = source_text.replace("pytest_automock", "networktools")
            source_text = source_text.replace("default_encode", "serialize").replace(
                "_Proxy", "Controller"
            )
            source_text = source_text.replace("__build_call", "__stage").replace(
                "__encode", "__pack"
            )
            source_text = source_text.replace(
                "from functools import partial", "from functools import partial as pin"
            ).replace("partial(", "pin(")
            source_text = source_text.replace("automock_implementation", "assemble").replace(
                "tests/mocks", "tmp/cache"
            )
            path = path.replace("pytest_automock", "networktools").replace("tests/", "cases/")
            moved[path] = source_text
        rev.files = moved
        extra[side] = {
            p: text.replace("pytest_automock", "networktools") for p, text in extra[side].items()
        }
    for sid in (SYNC, CONTEXT):
        symbol = sid.replace("tests/", "cases/")
        target = "networktools/mock.py::serialize"
        row = api.prove(pair, symbol, target, extra=extra, revisions=None)
        assert row["action"] == "add"
        api.verify(pair, symbol, target, row, extra=extra, revisions=None)


def test_plugin_request_through_child_conftest(api):
    p = source(test=CALL.replace("radio", "uplink"))
    for rev in (p.base, p.head):
        rev.files["checks/conftest.py"] = """from pytest import fixture
@fixture
def uplink(radio):
    return radio
"""
    row = infer(api, p)
    assert row["action"] == "add"
    assert [item["name"] for item in row["before"]["schedule"]] == ["radio", "uplink"]
    api.verify(p, SID, TARGET, row, extra={"base": {}, "head": {}}, revisions=None)


@pytest.mark.parametrize(
    "extra",
    [
        "def impossible():\n    __debug__=42\n",
        "class Driver:\n    def __init__(self,self): pass\n",
        "class Bad:\n    def fail(self): break\n",
    ],
)
def test_dormant_but_invalid_startup_blocks_collection(api, extra):
    assert declined(infer(api, source(plugin=PLUGIN + extra)))


@pytest.mark.parametrize("drift", ["provider", "marker", "setting", "order", "operator"])
def test_verifier_reconstructs_provider_and_source_without_inference(
    api, capture, monkeypatch, drift
):
    pair, extra, revisions = capture
    row = library(api, capture, CONTEXT, checked=True)
    before = row["before"]
    steps = before["steps"]
    if drift == "provider":
        step = next(s for s in steps if s["phase"] == "fixture")
        step.update(
            next(s for s in steps if s["phase"] == "fixture" and s["symbol"] != step["symbol"])
        )
    elif drift == "marker":
        row["assumptions"] = ["invented"]
    elif drift == "setting":
        before["runner"]["config"] = "0" * 64
    elif drift == "order":
        steps[-5], steps[-4] = steps[-4], steps[-5]
    elif drift == "operator":
        before["expression"] = steps[-1]["site"] = steps[-2]["site"]
    monkeypatch.setattr(api, "_pair", lambda *args: row)
    with pytest.raises(ValueError):
        api.verify(pair, CONTEXT, EDIT, row, extra=extra, revisions=revisions)


def test_factory_beyond_its_original_package(api):
    transport = """import itertools as sequence
import inspect as classify
import pickle as wire
from functools import partial as defer
import gzip as archive

def pack(input):
    return archive.compress(wire.dumps(input))
def unpack(message): return None

class Cell: pass
class Channel:
    def __init__(instance, cache, index, callback, enabled,
                 serializer, reader, diagnostic, *values, **options):
        instance.store=cache
        instance.index=next(index)
        instance.calls=sequence.count()
        instance.resource=None
        instance.ready=enabled
        instance.encoder=serializer
        instance.decoder=reader
        instance.trace=diagnostic
        transaction=instance.send("__init__",values,options)
    def send(instance,id,values,options):
        packet=instance.encoder((values,options))

def attach(endpoint,*,cache,enabled=True,encode=pack,decode=unpack,trace=None):
    serials=sequence.count()
    if classify.isfunction(endpoint) or classify.isbuiltin(endpoint):
        endpoint=defer(Cell,endpoint)
        return Channel(cache,serials,endpoint,enabled,encode,decode,trace)
    return defer(Channel,cache,serials,endpoint,enabled,encode,decode,trace)
"""
    pair = source(
        plugin="from pytest import fixture\n",
        test="""from station import attach as route
class Receiver: pass

def test_signal():
    log={}
    send=route(Receiver,cache=log)
    send("hello")
""",
        app=transport,
    )
    pair.head.files["station.py"] = transport.replace(
        "wire.dumps(input))", "wire.dumps(input),mtime=9)"
    )
    kwargs = {"extra": {"base": {}, "head": {}}, "revisions": None}
    target = "station.py::pack"
    row = api.prove(pair, SID, target, **kwargs)
    assert row["action"] == "add" and row["kind"] == "factory"
    api.verify(pair, SID, target, row, **kwargs)
    for rev in (pair.base, pair.head):
        rev.files["station.py"] = rev.files["station.py"].replace(
            "def pack(input)", "def pack(*, input)"
        )
    assert declined(api.prove(pair, SID, target, **kwargs))

"""Closed-world, source-only controls for negative test evidence."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def inspect_pair(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))

    def inspect(base, head, *, cold=False, capture=None, patch=None):
        from scripts.semantic_isolation import inspect

        pair = AnalysisRequest(base={"files": base}, head={"files": head})
        report = analyze(pair)
        if patch:
            patch(report)
        rows = inspect(pair, report, capture, cold=cold)
        assert list(rows) == sorted(rows)
        assert json.loads(json.dumps(rows)) == rows
        for sid, row in rows.items():
            assert row["reason"]
            if row["action"] == "remove":
                assert sid not in report.changed
                for side, files in (("before", base), ("after", head)):
                    assert row[side]["sites"]
                    for p, a, b in row[side]["sites"]:
                        assert 1 <= a <= b <= len(files[p].splitlines())
        return rows

    return inspect


def withheld(rows):
    return {k for k, v in rows.items() if v["action"] == "remove"}


def example(name):
    return json.loads((ROOT / "datasets" / name).read_bytes())["inputs"]


def sources(case):
    return case["base"]["files"], case["head"]["files"]


CONSTANTS = "pkg/settings.py"
CLASS = "pkg/worker.py"
TEST = "tests/test_client.py"
PACKAGE = "pkg/__init__.py"
SIBLING = TEST + "::test_plain"


def flags():
    base = {
        CONSTANTS: "import sys\nA = 4\n",
        CLASS: "class Worker(object):\n    async def run(self):\n        return 3\n",
        PACKAGE: "from .worker import Worker\nfrom .live import Live\n",
        "pkg/live.py": "class Live:\n    pass\n",
        TEST: "from pkg import Live\n\ndef test_plain():\n    Live()\n",
        "tests/test_job.py": "from pkg import Worker\n\ndef test_job():\n    Worker().run()\n",
    }
    head = base | {
        CONSTANTS: base[CONSTANTS] + "FRESH = sys.version_info >= (3,12)\n",
        CLASS: "from .settings import FRESH\n"
        + base[CLASS].replace("return 3", "return 2 if FRESH else 3"),
    }
    return base, head


def test_private_version_flag_with_independent_sync_client(inspect_pair):
    a, b = flags()
    rows = inspect_pair(a, b)
    assert withheld(rows) == {SIBLING}
    assert rows[SIBLING]["kind"] == "isolation"
    assert rows == inspect_pair(dict(reversed(a.items())), dict(reversed(b.items())), cold=True)

    def rename(files):
        def rewrite(s):
            return (
                s.replace("Worker", "Handler")
                .replace("FRESH", "FLAG")
                .replace("pkg", "example")
                .replace("test_plain", "test_sync")
            )

        return {rewrite(k): rewrite(v) for k, v in files.items()}

    assert withheld(inspect_pair(rename(a), rename(b))) == {SIBLING.replace("plain", "sync")}


@pytest.mark.parametrize(
    ("path", "append"),
    [
        (TEST, "    from pkg import Worker as W\n    W().run()\n"),
        (TEST, "    import pkg\n    getattr(pkg, field)().run()\n"),
        (TEST, "    from pkg.settings import FRESH\n    assert FRESH\n"),
        (TEST, "    import sys\n    print(sys.modules)\n"),
        (TEST, "    from pkg import utility\n    utility()\n"),
        (
            "tests/conftest.py",
            "import pytest\nfrom pkg import Worker\n"
            "@pytest.fixture(autouse=True)\ndef shared(): Worker().run()\n",
        ),
        ("tests/conftest.py", "def pytest_collection_modifyitems(items): pass\n"),
        (PACKAGE, "alias=Worker\n"),
        (CLASS, "eager=Worker()\n"),
        (CONSTANTS, "sys = object()\n"),
        ("pkg/live.py", "from .worker import Worker\nLive = Worker\n"),
        ("pkg/live.py", "class Hidden:\n    def __init_subclass__(cls): pass\n"),
    ],
)
def test_possible_second_path_or_dynamic_setup_retains(inspect_pair, path, append):
    a, b = flags()
    for s in (a, b):
        s[path] = s.get(path, "") + append
        if "utility" in append:
            s[PACKAGE] += "def utility(): Worker().run()\n"
    assert not withheld(inspect_pair(a, b))


def test_independent_graph_edge_cannot_be_ignored(inspect_pair):
    a, b = flags()

    def inject(report):
        report.edges.append(
            report.edges[0].model_copy(update={"source": SIBLING, "target": CLASS + "::Worker.run"})
        )

    assert not withheld(inspect_pair(a, b, patch=inject))


def annotations():
    a = {
        PACKAGE: "from .worker import output, sibling\n",
        CLASS: (
            "from __future__ import annotations\nfrom typing import BinaryIO\n"
            "def output(fp: BinaryIO): pass\n"
            "def sibling(): return 1\n"
        ),
        TEST: "import pkg\ndef test_plain(): assert pkg.sibling()\n"
        "def test_active(): pkg.output(None)\n",
    }
    b = a | {
        CLASS: a[CLASS].replace("import BinaryIO", "import IO").replace(": BinaryIO", ": IO[bytes]")
    }
    return a, b


def test_postponed_and_unobserved_import(inspect_pair):
    a, b = annotations()
    assert withheld(inspect_pair(a, b)) == {SIBLING}
    for statement in [
        "print(pkg.output.__annotations__)",
        "import typing\nprint(typing.get_type_hints(pkg.output))",
        "print(vars(pkg))",
        "from pkg.worker import *",
        "getattr(pkg, name)()",
    ]:
        assert not withheld(
            inspect_pair(
                a | {TEST: a[TEST] + statement + "\n"}, b | {TEST: b[TEST] + statement + "\n"}
            )
        )
    b[CLASS] += "print(IO)\n"
    assert not withheld(inspect_pair(a, b))


def test_eager_annotation_or_shadowed_import_retains(inspect_pair):
    a, b = annotations()
    for s in (a, b):
        s[CLASS] = s[CLASS].removeprefix("from __future__ import annotations\n")
    assert not withheld(inspect_pair(a, b))
    a, b = annotations()
    for s in (a, b):
        s["typing.py"] = "BinaryIO=IO=object()\n"
    assert not withheld(inspect_pair(a, b))


def test_real_sync_and_annotation_clients(inspect_pair):
    rows = inspect_pair(*sources(example("retry-cells-v1/riprova_timeout.json")))
    assert len(withheld(rows)) >= 40
    assert not any("async" in s for s in withheld(rows))
    assert "tests/constants_test.py::test_constants" in withheld(rows)
    rows = inspect_pair(*sources(example("annotation-impact-v1/holdout/tomli_io.json")))
    assert len(withheld(rows)) >= 15
    assert "tests/test_write_file.py::test_dump" not in withheld(rows)


FACTORY = "batch-pipeline-v1/screen/batch_factory.json"
CLIENT = "valideer/tests/test_validators.py"
PARENT = CLIENT + "::TestValidator."
OVERRIDDEN = PARENT + "test_required_properties_global"


def test_registered_schema_and_overridden_setup_are_distinct(inspect_pair):
    a, b = sources(example(FACTORY))
    rows = inspect_pair(a, b)
    # Overriding the parent method cuts the child's setup route. The base
    # setup still reads dynamically assigned policy and cannot be erased.
    assert not withheld(rows)
    direct = rows[OVERRIDDEN]["after"]
    assert direct["receivers"] == ["TestValidator", "TestValidatorModuleParse"]
    assert direct["shared_policy"]["writer"][0] == "valideer/base.py"
    assert direct["shared_policy"]["reader"][0] == "valideer/validators.py"
    assert "policy" in rows[OVERRIDDEN]["reason"]
    assert rows[PARENT + "test_int"]["after"]["added_method"]["kind"] == "wrapped partial"
    assert rows[PARENT + "test_adapts"]["after"]["schema_values"]["prefix"]
    assert rows[PARENT + "test_allof"]["after"]["schema_values"]["lambda"]
    for method in ("test_nullable_with_default", "test_adapt_by"):
        assert "lambda" not in rows[PARENT + method]["after"]["schema_values"]
    assert rows[PARENT + "test_chainof"]["after"]["direct"]
    assert rows[PARENT + "test_float"]["after"]["setups"][-1]["prefixes"][0]["value"] == "+number"
    assert "subclass" in rows[PARENT + "test_int"]["reason"].lower()
    assert rows[PARENT + "test_int"]["before"]["winner"].endswith("::_TypeFactory")
    assert rows[PARENT + "test_condition"]["after"]["winner"].endswith("::_ConditionFactory")
    assert not {
        PARENT + name
        for name in (
            "test_adapts",
            "test_condition",
            "test_chainof",
            "test_allof",
            "test_int",
            "test_float",
        )
    } & withheld(rows)
    assert not any("OptionalProperties" in sid for sid in withheld(rows))
    assert rows == inspect_pair(a, b, cold=True)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("from functools import partial, wraps", "from functools import partial, wraps as V"),
        (
            "def test_condition_partial(self):",
            "def test_condition_partial(self, trigger=V.Condition(int)):",
        ),
        ("def test_condition_partial(self):", "@external\n    def test_condition_partial(self):"),
        (
            "def test_condition_partial(self):",
            "def test_condition_partial(self)->V.Condition(int):",
        ),
        (
            "def test_condition_partial(self):",
            "def test_condition_partial(self):\n        V.register('number', V.Condition(int))",
        ),
        (
            "def test_condition_partial(self):",
            "def test_condition_partial(self):\n        setattr(V, key, other)",
        ),
        ("def setUp(self):", "def tearDown(self): V.Condition(int)\n    def setUp(self):"),
        ('"n": "number",', '"n": "+number",'),
        ('"foo": "number", "?bar": "boolean"', '"foo": "+number", "?bar": "boolean"'),
        (
            "class OptionalPropertiesTestValidator(TestValidator):",
            "class OptionalPropertiesTestValidator(TestValidator):\n    helper = object()",
        ),
        (
            "parse = staticmethod(V.parse)",
            "parse = staticmethod(V.parse)\n    def tearDownClass(cls): V.Condition(int)",
        ),
    ],
)
def test_no_factory_suppression_without_independent_collection_and_setup(inspect_pair, old, new):
    a, b = sources(example(FACTORY))
    assert old in b[CLIENT]
    b[CLIENT] = b[CLIENT].replace(old, new, 1)
    assert not withheld(inspect_pair(a, b))


def companions():
    path = "tests/test_units.py"
    original = (
        "import unittest\nfrom functools import partial\n"
        "class TestWorks(unittest.TestCase):\n"
        "    def test_first(self): self.assertTrue(True)\n"
    )
    modified = (
        original.replace("import partial", "import partial, wraps")
        + "    def test_second(self): assert 1\n"
    )
    return path, {path: original}, {path: modified}


def test_passive_test_registration_and_no_changed_execution(inspect_pair):
    path, a, b = companions()
    assert withheld(inspect_pair(a, b)) == {path + "::TestWorks.test_first"}
    a = {path: "from functools import partial\ndef test_first(): assert 1\n"}
    b = {
        path: a[path].replace("import partial", "import partial, wraps")
        + "def test_second(): assert True\n"
    }
    assert withheld(inspect_pair(a, b)) == {path + "::test_first"}


@pytest.mark.parametrize(
    "change",
    [
        "    def setUp(self): self.test_second()\n",
        "    def tearDown(self): self.test_second()\n",
        "    def __getattribute__(self,key): pass\n",
        "    registered = external()\n",
        "def load_tests(loader, tests, pattern): return tests\n",
        "def pytest_runtest_setup(item): pass\n",
        "wraps = external\n",
        "class Derived(TestWorks):\n    def setUp(self): self.test_second()\n",
    ],
)
def test_alternate_companion_and_inherited_setup(inspect_pair, change):
    p, a, b = companions()
    for files in (a, b):
        files[p] += change
    assert not withheld(inspect_pair(a, b))


def test_unresolved_eager_or_shared_fixture(inspect_pair):
    p, a, b = companions()
    a["tests/conftest.py"] = b["tests/conftest.py"] = (
        "import pytest\n@pytest.fixture(autouse=True)\ndef side_effect(): external()\n"
    )
    assert not withheld(inspect_pair(a, b))


BENCODE = "argument-dispatch-v1/screen/arg_bencode.json"


def test_scalar_and_write_only_receivers_retain_external_input(inspect_pair):
    a, b = sources(example(BENCODE))
    rows = inspect_pair(a, b)
    chosen = withheld(rows)
    assert "tests/test_torrent.py::test_setters" in chosen
    assert "tests/test_torrent.py::test_from_string" in chosen
    assert "tests/test_bencode.py::test_decode_errors" in chosen
    assert chosen <= {
        "tests/test_torrent.py::test_" + name
        for name in ("from_string", "setters", "setters_webseed", "setters_httpseed")
    } | {"tests/test_bencode.py::test_decode_errors"}


@pytest.mark.parametrize(
    ("p", "old", "new"),
    [
        ("tests/test_torrent.py", "t = Torrent()", "t = Torrent()\n    Torrent.from_string('le')"),
        (
            "tests/test_torrent.py",
            "t = Torrent()",
            "t = Torrent()\n    indirect = Torrent.from_file\n    indirect(binary)",
        ),
        (
            "torrentool/torrent.py",
            "self._struct =",
            "Bencode.read_string('le')\n        self._struct =",
        ),
        ("torrentool/torrent.py", "def name(self, val", "def other(self, val"),
        ("tests/test_torrent.py", "import pytest", "import pytest\npytestmark=unknown()"),
    ],
)
def test_second_route_or_shared_registration_preserved(inspect_pair, p, old, new):
    a, b = sources(example(BENCODE))
    for side in (a, b):
        assert old in side[p]
        side[p] = side[p].replace(old, new, 1)
    assert "tests/test_torrent.py::test_setters" not in withheld(inspect_pair(a, b))


def events():
    a = {
        "pkg/__init__.py": "",
        "pkg/errors.py": (
            "from __future__ import annotations\n"
            "class First(Exception): pass\n"
            "class Other(Exception):\n    def __init__(self,what): pass\n"
        ),
        "pkg/net.py": (
            "from typing import Self, Unpack, Callable, List\n"
            "from .errors import Other\n"
            "class Net:\n    def start(self): return Other(3)\n"
        ),
        "tests/conftest.py": (
            "import pytest\nfrom pkg.net import Net\n"
            "@pytest.fixture\ndef client(): return Net()\n"
            "@pytest.fixture\ndef label(): return 'abc'\n"
        ),
        "tests/test_models.py": (
            "import pytest\nfrom pkg.errors import First\n"
            "class TestModel:\n    @staticmethod\n"
            "    def test_sibling(label): assert First(label)\n"
        ),
        "tests/extra/conftest.py": (
            "import pytest\n@pytest.fixture(autouse=True)\ndef extra(): return 3\n"
        ),
    }
    b = a | {
        "pkg/errors.py": a["pkg/errors.py"]
        .replace("self,what", "self")
        .replace("class Other(Exception):", "class Other(Exception):\n    'new message'"),
        "pkg/net.py": a["pkg/net.py"]
        .replace("Unpack,", "Unpack, TypeAlias, TypedDict,")
        .replace(
            "class Net:",
            "Handler: TypeAlias = Callable[[int], bool]\n"
            "class Hooks(TypedDict, total=False):\n    subscribers: List[Handler]\n"
            "class Net:",
        )
        .replace("start(self)", "start(self, hooks: Hooks = None)")
        .replace("Other(3)", "Other()"),
        "tests/extra/conftest.py": a["tests/extra/conftest.py"].replace("return 3", "return 4"),
    }
    return a, b


EVENT_CASE = "tests/test_models.py::TestModel.test_sibling"


def test_unused_event_fixture_and_empty_package(inspect_pair):
    a, b = events()
    assert withheld(inspect_pair(a, b)) == {EVENT_CASE}
    assert inspect_pair(a, b) == inspect_pair(a, b, cold=True)


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (
            "tests/conftest.py",
            "@pytest.fixture\ndef client",
            "@pytest.fixture(autouse=True)\ndef client",
        ),
        ("tests/conftest.py", "def label():", "def label(client):"),
        ("tests/conftest.py", "return 'abc'", "return Net().start()"),
        ("tests/test_models.py", "test_sibling(label)", "test_sibling(label, client)"),
        (
            "tests/test_models.py",
            "from pkg.errors import First",
            "from pkg.errors import Other as First",
        ),
        (
            "tests/test_models.py",
            "assert First(label)",
            "from pkg.net import Net\n        Net().start()",
        ),
        (
            "tests/test_models.py",
            "@staticmethod",
            "@pytest.mark.usefixtures('client')\n    @staticmethod",
        ),
        (
            "tests/test_models.py",
            "@staticmethod",
            "@pytest.mark.parametrize('label', [setup()])\n    @staticmethod",
        ),
        (
            "pkg/errors.py",
            "class First(Exception): pass",
            "class First(Exception):\n    def __init__(self,msg): Other()",
        ),
        ("pkg/net.py", "from .errors import Other", "from .errors import Other\nsetup()"),
        ("pkg/net.py", "class Net:", "class Net(CustomMeta):"),
    ],
)
def test_dynamic_hook_and_visible_fixtures_are_vetoes(inspect_pair, path, old, new):
    a, b = events()
    for files in (a, b):
        assert old in files[path]
        files[path] = files[path].replace(old, new)
    assert not withheld(inspect_pair(a, b))


def test_nonpassive_event_metadata(inspect_pair):
    a, b = events()
    for old, new in (
        ("List[Handler]", "Writer[Handler]"),
        ("Handler: TypeAlias", "Handler: Unknown"),
        ("total=False", "total=shared()"),
        ("None", "create()"),
    ):
        head = b | {"pkg/net.py": b["pkg/net.py"].replace(old, new)}
        assert not withheld(inspect_pair(a, head))


def test_real_static_model_clients(inspect_pair):
    a, b = sources(example("http-dispatch-v1/screen/group-b/scrapedo_hooks.json"))
    rows = inspect_pair(a, b)
    assert len(withheld(rows)) >= 35
    assert all(sid.startswith("tests/unit/models/") for sid in withheld(rows))


@pytest.mark.parametrize(
    "case", ["helper", "classhook", "autouse", "eager", "type", "shadow", "cross"]
)
def test_unknown_dependencies_of_version_client(inspect_pair, case):
    a, b = flags()
    for s in (a, b):
        if case == "helper":
            s["tests/__init__.py"] = ""
            s["tests/side.py"] = "from pkg import Worker\ndef trigger(): Worker().run()\n"
            s[TEST] += "    from .side import trigger\n    trigger()\n"
        if case == "classhook":
            s[CLASS] = "from unittest import TestCase\n" + s[CLASS].replace(
                "class Worker(object):", "class Worker(TestCase):"
            )
        if case == "autouse":
            s[TEST] += "import pytest\n@pytest.fixture(autouse=True)\ndef auto(): external()\n"
        if case == "eager":
            s["tests/test_job.py"] += "task=Worker().run()\n"
        if case == "type":
            s[TEST] = s[TEST].replace("test_plain():", "test_plain(request):")
        if case == "shadow":
            s["tests/sys.py"] = "version_info=(3,)\n"
        if case == "cross":
            s["tests/conftest.py"] = "from pkg import Worker\n"
    assert not withheld(inspect_pair(a, b))


def test_side_effects_through_unchanged_annotation_helpers(inspect_pair):
    a, b = annotations()
    for s in (a, b):
        s[TEST] += "def action(): return pkg.output(None)\n"
        s[TEST] = s[TEST].replace("assert pkg.sibling()", "action()")
    assert not withheld(inspect_pair(a, b))


def test_misleading_configuration_and_orphaned_witness(inspect_pair):
    a, b = flags()
    bad = {"pytest.ini": "[pytest]\naddopts=-p hidden\n"}
    assert not withheld(inspect_pair(a, b, capture={"review_data": {"base": bad, "head": bad}}))

    def bad_edge(report):
        report.recommendations[0].evidence_edges = []
        report.recommendations[1].evidence_edges = []

    assert not withheld(inspect_pair(a, b, patch=bad_edge))


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (
            "torrentool/torrent.py",
            "from .utils import get_app_version",
            "from .utils import get_app_version, dispatch",
        ),
        (
            "torrentool/torrent.py",
            "self._struct = dict_struct",
            "self._struct = dict_struct\n        trigger()",
        ),
        ("torrentool/torrent.py", "class Torrent:", "class Torrent:\n    classmethod = custom"),
        ("tests/test_torrent.py", "from datetime import datetime", "from outside import datetime"),
        (
            "tests/test_torrent.py",
            "def test_setters():",
            "def test_setters():\n    external = factory",
        ),
        (
            "tests/test_torrent.py",
            "def test_setters():",
            "def test_setters():\n    with plugin: pass",
        ),
        (
            "tests/test_torrent.py",
            "from torrentool.api import Torrent",
            "from torrentool.api import Torrent\nfrom outside import autouse",
        ),
        (
            "torrentool/bencode.py",
            "except IndexError as e:",
            "except IndexError as e:\n                    patch_registry()",
        ),
    ],
)
def test_parser_import_or_implicit_mutations(inspect_pair, path, old, new):
    a, b = sources(example(BENCODE))
    for s in (a, b):
        if old not in s[path]:
            continue
        s[path] = s[path].replace(old, new, 1)
        if "dispatch" in new:
            s[path] = s[path].replace(
                "self._struct = dict_struct", "self._struct = dict_struct\n        dispatch()"
            )
            s["torrentool/utils.py"] += (
                "\ndef dispatch():\n    from .bencode import Bencode\n"
                "    Bencode.read_string('le')\n"
            )
    assert "tests/test_torrent.py::test_setters" not in withheld(inspect_pair(a, b))


@pytest.mark.parametrize(
    "change", ["order", "wrong_args", "annotation", "extras", "mark", "constructor", "observer"]
)
def test_eager_typed_registration_and_hidden_client_import(inspect_pair, change):
    a, b = events()
    if change == "order":
        s = b["pkg/net.py"]
        pre, tail = s.split("Handler:")
        middle, end = tail.split("class Net:")
        b["pkg/net.py"] = pre + "class Net:" + end + "Handler:" + middle
    if change == "wrong_args":
        b["pkg/net.py"] = b["pkg/net.py"].replace("List[Handler]", "List[Handler, int]")
    if change == "extras":
        b["tests/extra/conftest.py"] += "def pytest_configure(config): pass\n"
    if change == "mark":
        for s in (a, b):
            s["tests/extra/conftest.py"] = "from pkg.net import Net\n" + s[
                "tests/extra/conftest.py"
            ].replace(
                "@pytest.fixture", "@pytest.mark.parametrize('active',[Net()])\n@pytest.fixture"
            )
    if change == "annotation":
        for s in (a, b):
            s["tests/conftest.py"] = s["tests/conftest.py"].replace(
                "def label():", "def label() -> Net:"
            )
    if change == "constructor":
        for s in (a, b):
            s["pkg/net.py"] += "def make(): return Net().start()\n"
            s["tests/test_models.py"] = "from pkg.net import make\n" + s[
                "tests/test_models.py"
            ].replace("assert First(label)", "assert First(label) and make()")
    if change == "observer":
        for s in (a, b):
            s["tests/test_models.py"] += "\ndef pytest_generate_tests(metafunc): pass\n"
    assert not withheld(inspect_pair(a, b))


def test_timestamp_input_diagnostics_keep_external_and_dynamic_cases(inspect_pair):
    case = json.loads(
        (ROOT / "datasets/argument-dispatch-v1/screen/arg_timezone.json").read_bytes()
    )
    capture = {k: case[k] for k in ("revisions", "review_data", "license")}
    a, b = sources(case["inputs"])
    rows = inspect_pair(a, b, capture=capture)
    assert not withheld(rows)

    def row(name):
        return rows["tests/test_api.py::test_" + name]

    assert row("deepcopy_timezone")["before"]["values"][0]["category"] == "offset"
    for name in ("paths", "warnings"):
        data = row(name)["after"]
        assert any(
            v["category"] == "utc" and v.get("fixture") == "test.toml" for v in data["values"]
        )
        assert any(v["category"] == "quoted" for v in data["values"])
    assert "formatter" in row("numpy_floats")["reason"].lower()
    assert "external" in row("valid_tests")["reason"].lower()
    assert (
        not row("paths")["after"]["values"]
        == inspect_pair(a, b)["tests/test_api.py::test_paths"]["after"]["values"]
    )


def test_new_timestamp_guard_or_shorter_literal_invalidates_observation(inspect_pair):
    a, b = sources(example("argument-dispatch-v1/screen/arg_timezone.json"))
    sid = "tests/test_api.py::test_deepcopy_timezone"
    for s in (a, b):
        s["tests/test_api.py"] = s["tests/test_api.py"].replace(
            "1979-05-24T07:32:00-08:00", "1979-05-24"
        )
    rows = inspect_pair(a, b)
    assert rows[sid]["after"]["values"][0]["category"] == "short"
    b["toml/decoder.py"] = b["toml/decoder.py"].replace("len(val) > 19", "len(val) > n")
    rows = inspect_pair(a, b)
    assert not rows[sid].get("after")


@pytest.mark.parametrize("case", ["sibling-hook", "shadow"])
def test_global_hook_or_hidden_eager_builtin(inspect_pair, case):
    a, b = events()
    for side in (a, b):
        if case == "sibling-hook":
            side["tests/side/conftest.py"] = "def pytest_configure(config): config.trace()\n"
        else:
            side["pkg/net.py"] = (
                side["pkg/net.py"]
                .replace("def start", "def list(self): pass\n    def start")
                .replace("hooks: Hooks", "hooks: list[Hooks]")
            )
    assert not withheld(inspect_pair(a, b))


def test_unsafe_format_field_in_version_template(inspect_pair):
    a, b = flags()
    for side in (a, b):
        side[CONSTANTS] += 'LABEL = "{0.FRESH}"\n'
        side[TEST] += (
            "    from pkg.settings import LABEL\n    from pkg import settings\n"
            "    print(LABEL.format(settings))\n"
        )
    assert not withheld(inspect_pair(a, b))


def test_pattern_matching_is_an_implicit_attribute_read(inspect_pair):
    a, b = annotations()
    for side in (a, b):
        side[TEST] = side[TEST].replace(
            "def test_plain(): assert pkg.sibling()",
            "from types import ModuleType\ndef test_plain():\n    match pkg.worker:\n"
            "        case ModuleType(IO=value): print(value)",
        )
    assert not withheld(inspect_pair(a, b))


def test_eager_invalid_type_forward_reference(inspect_pair):
    a, b = events()
    b["pkg/net.py"] = b["pkg/net.py"].replace("List[Handler]", "List['Bad[']")
    assert not withheld(inspect_pair(a, b))


def test_external_logging_mutation_diagnosis_has_both_sites(inspect_pair):
    a, b = sources(example("module-scope-v1/screen/scope_color.json"))
    rows = inspect_pair(a, b)
    assert not withheld(rows)
    row = rows["colorlog/tests/test_colorlog.py::test_no_reset"]
    assert len(row["after"]["registrations"]) == 2
    assert row["before"]["registrations"] == []
    assert row["before"]["sites"] and row["after"]["sites"]

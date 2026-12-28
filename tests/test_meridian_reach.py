"""Ordinary exported calls. Examples and historical source are always inert."""

import ast
import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "datasets/prism-v1"
TEST = "checks/test_climate.py::test_forecast"
TARGET = "src/weather/core.py::normalize"


def read(path):
    return json.loads(path.read_bytes())


def test_inventory_covers_exact_prism_misses_with_bilateral_locations():
    ledger = read(ROOT / "datasets/meridian-v1/misses.json")
    assert ledger["first_sha256"] == read(PANEL / "pins.json")["first"]
    panel = read(PANEL / "fresh-first.json")["cases"]
    notes = read(PANEL / "screen/annotations.json")["cases"]
    wanted = {
        (key, sid)
        for key, d in notes.items()
        for sid, label in d["labels"].items()
        if label["label"] == "affected"
        and not label["direct_edit"]
        and sid not in panel[key]["orders"]["combined"]
    }
    found = set()
    for key, entry in ledger["cases"].items():
        path = PANEL / f"screen/{key}.json"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["capture_sha256"]
        cap = read(path)
        assert cap["repository"] == entry["repository"]
        for sid, trace in entry["misses"].items():
            found.add((key, sid))
            assert trace["predecessor_stop"] == panel[key]["unsupported"][sid]
            assert entry["first_missing_dependency"] and entry["alternative_paths"]
            for side in ("base", "head"):
                assert (
                    entry["revisions"][side] == cap["revisions"][side]["receipt"]["commit"]["sha"]
                )
                sites = [s[side] for s in trace["path"]]
                assert sites[0] == [sid.split("::")[0], *notes[key]["labels"][sid]["spans"][side]]
                assert sites[-1] == notes[key]["operation"][side]
                for file, a, b in sites:
                    assert 1 <= a <= b <= len(cap["inputs"][side]["files"][file].splitlines())
    assert found == wanted and len(found) == 49


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import meridian_reach, meridian_reach_check

    return meridian_reach.infer, meridian_reach_check.verify


def prior(pair, target):
    path, name = target.split("::")
    change = dict(path=path, symbol=target, status="modified")
    for side, field in (("base", "before"), ("head", "after")):
        tree = ast.parse(getattr(pair, side).files[path])
        n = next(i for i in tree.body if isinstance(i, ast.FunctionDef) and i.name == name)
        change[field] = {"line": n.lineno, "end_line": n.end_lineno}
    return SimpleNamespace(changes=(change,), veto=())


def fixture():
    def files(stop):
        return {
            TEST.split("::")[0]: """from weather import check as request

def test_forecast():
    deliver = request
    deliver("fog", count=2)
""",
            "src/weather/__init__.py": "from .public import *\n",
            "src/weather/public.py": """from .core import calculate as check
__all__ = ('check',)
""",
            "src/weather/core.py": f"""def normalize(value):
    if value == {stop!r}:
        return 0
    return 1

def calculate(weather, count=0):
    for n in range(count):
        return normalize(weather)
""",
        }

    return AnalysisRequest(base={"files": files("sun")}, head={"files": files("snow")})


def exercise(api, pair, test=TEST, target=TARGET, **kwargs):
    infer, verify = api
    old = prior(pair, target)
    rows = infer(pair, old, [test], {test}, **kwargs)
    for sid, row in rows.items():
        verify(pair, old, sid, row, extra=kwargs.get("extra"), revisions=kwargs.get("revisions"))
    return rows


def test_scoped_reexport_alias_first_iteration_and_renaming(api):
    pair = fixture()
    proof = exercise(api, pair)
    assert proof[TEST]["assumptions"] == []
    assert proof[TEST]["before"]["target"] == TARGET
    assert proof[TEST]["after"]["expression"][0] == 2
    assert any(s["phase"] == "iteration" for s in proof[TEST]["after"]["steps"])
    assert any(
        s["phase"] == "argument" and "fog" in s["detail"] for s in proof[TEST]["after"]["steps"]
    )
    for snapshot in (pair.base, pair.head):
        snapshot.files = dict(reversed(snapshot.files.items()))
    assert exercise(api, pair, cold=True) == proof
    for snapshot in (pair.base, pair.head):
        snapshot.files = {
            p.replace("weather", "charts"): ("# note\n" + s)
            .replace("weather", "charts")
            .replace("normalize", "draw")
            .replace("deliver", "use")
            .replace("check", "chart")
            for p, s in snapshot.files.items()
        }
    assert (
        exercise(api, pair, target="src/charts/core.py::draw")[TEST]["before"]["expression"][0] == 3
    )


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "before,after",
    [
        ("count=2", "count=0"),
        ("count=2", "count=unknown"),
        ("count=2", "other=2"),
        ("deliver = request", "deliver = request\n    deliver = 3"),
        ("deliver = request", "deliver = request\n    return"),
        ("deliver = request", "deliver = request\n    raise ValueError"),
        ("deliver = request", "deliver = request\n    if flag: return"),
        ("deliver = request", "deliver = request\n    yield 1"),
        ("deliver = request", "deliver = request\n    return\n    request = 2"),
        ("deliver = request", "request\n    return\n    deliver = request"),
        ("from .public import *", "from .public import *\ncheck = object()"),
        ("from .public import *", "from .public import *\nfrom .public import absent"),
        ("from .public import *", "from .public import *\ndef __getattr__(k): pass"),
        ("from .public import *", "from .public import *\nfrom . import check"),
        ("('check',)", "list(['check'])"),
        ("def normalize", "@fake\ndef normalize"),
        ("def calculate", "def calculate_renamed"),
        ("def calculate", "@property\ndef calculate"),
        ("for n in range(count):", "for n in range(count):\n        return"),
        ("for n in range(count):", "for n in range(count):\n        normalize = None"),
        ("return normalize(weather)", "return normalize(weather)\n        normalize = other"),
        ("return normalize(weather)", "return calculate(weather)"),
        ("return normalize(weather)", "return normalize"),
        ("return normalize(weather)", "return (yield normalize(weather))"),
        ("def normalize", "oops = 1/0\ndef normalize"),
        ("def normalize", "class X(metaclass=M): pass\ndef normalize"),
        ("def normalize(value):", "def normalize(value: Missing):"),
    ],
)
def test_disabling_prerequisite_on_either_side_invalidates_producer_and_checker(
    api, side, before, after
):
    pair = fixture()
    proof = exercise(api, pair)[TEST]
    changed = getattr(pair, side).files
    assert any(before in s for s in changed.values())
    for path in changed:
        changed[path] = changed[path].replace(before, after)
    old = prior(pair, TARGET)
    assert api[0](pair, old, [TEST], {TEST}) == {}
    with pytest.raises(ValueError):
        api[1](pair, old, TEST, proof)


@pytest.mark.parametrize(
    "change",
    [
        "step",
        "owner",
        "argument",
        "reverse",
        "location",
        "assumption",
        "kind",
        "expression",
        "target",
    ],
)
def test_independent_checker_rejects_corrupted_claims(api, change):
    pair = fixture()
    row = copy.deepcopy(exercise(api, pair)[TEST])
    side = row["before"]
    steps = side["steps"]
    if change == "step":
        steps.pop(1)
    if change == "owner":
        steps[1]["symbol"] = TARGET
    if change == "argument":
        next(s for s in steps if s["phase"] == "argument")["detail"] += "!"
    if change == "reverse":
        steps.reverse()
    if change == "location":
        steps[0]["site"][1] += 1
    if change == "assumption":
        row["assumptions"] = ["socket-setup-v1"]
    if change == "kind":
        row["kind"] = "forged"
    if change == "expression":
        side["expression"][2] += 1
    if change == "target":
        side["target"] = TEST
    with pytest.raises(ValueError):
        api[1](pair, prior(pair, TARGET), TEST, row)


@pytest.mark.filterwarnings("ignore:invalid escape sequence:SyntaxWarning")
@pytest.mark.parametrize(
    "key,minimum,assumption",
    [
        (
            "prism_072",
            {
                "test_none",
                "test_type_parsing_exception",
                "test_typing_types",
                "test_default_val_in_desc",
                "test_return_desc_required_exception",
                "test_param_type_exception",
                "test_call_method",
            },
            "native-package-v1",
        ),
        (
            "prism_145",
            {
                "test_latencyPoint_return_is_float",
                "test_latencyPoint_unreachable_host",
                "test_tcpLatency_multiple_runs",
                "test_tcpLatency_valid_list_return",
            },
            "socket-setup-v1",
        ),
    ],
)
def test_reproduced_predecessor_misses_require_owned_setup(api, key, minimum, assumption):
    d = read(PANEL / "screen" / f"{key}.json")
    pair = AnalysisRequest.model_validate(d["inputs"])
    previous = read(PANEL / "fresh-first.json")["cases"][key]
    old = SimpleNamespace(changes=previous["changes"], veto=())
    tests = d["discovery"]["head"]["discovered_ids"]
    eligible = set(tests) - set(previous["orders"]["combined"])
    kwargs = dict(extra=d["review_data"], revisions=d["revisions"])
    rows = api[0](pair, old, tests, eligible, **kwargs)
    assert minimum == {s.split("::")[-1].split(".")[-1] for s in rows}
    assert set(rows) <= eligible
    operation = read(PANEL / "screen/annotations.json")["cases"][key]["operation"]
    for sid, row in rows.items():
        assert row["assumptions"] == [assumption]
        assert previous["labels"][sid] == "affected"
        for rev, field in (("base", "before"), ("head", "after")):
            assert row[field]["expression"][::2] == operation[rev][1:]
        api[1](pair, old, sid, row, **kwargs)
    assert rows == api[0](pair, old, tests, eligible, cold=True, **kwargs)
    kwargs["revisions"]["head"]["receipt"]["commit"]["sha"] = "f" * 40
    assert not api[0](pair, old, tests, eligible, **kwargs)
    sid = next(iter(rows))
    with pytest.raises(ValueError):
        api[1](pair, old, sid, rows[sid], **kwargs)


def authored(consumer):
    pair = fixture()
    for snapshot in (pair.base, pair.head):
        snapshot.files[TEST.split("::")[0]] = consumer
    return pair


@pytest.mark.parametrize(
    "function",
    [
        "def test_forecast():\n    locate()('fog', count=1)\n",
        "def test_forecast():\n    store=locate()\n    store('fog',count=2)\n",
        "def test_forecast():\n    from weather import check as local\n    local('fog', count=3)\n",
        "def test_forecast():\n    assert locate()('fog', count=1) == 1\n",
    ],
)
def test_function_values_require_explicit_invocation(api, function):
    prologue = "import weather as w\ndef locate():\n    return w.check\n"
    row = exercise(api, authored(prologue + function))[TEST]
    assert row["assumptions"] == []
    assert row["before"]["target"] == TARGET
    assert not exercise(api, authored(prologue + "def test_forecast():\n    locate()\n"))


@pytest.mark.parametrize("replacement", ["", "    work('fog', count=1)\n"])
def test_local_fixture_value_and_independent_invocation(api, replacement):
    pair = authored(
        """import pytest as suite
from weather import check as delegate

@suite.fixture
def work():
    return delegate

def test_forecast(work):
    value = work
"""
        + replacement
    )
    from scripts.check_prism import authored_runner

    rows = exercise(api, pair, **authored_runner(pair))
    assert bool(rows) is bool(replacement)
    if rows:
        row = rows[TEST]
        assert row["assumptions"] == ["pytest-provider-v1"]
        phases = [s["phase"] for s in row["before"]["steps"]]
        assert phases.index("fixture") < phases.index("return") < phases.index("invocation")
        for change in ("@suite.fixture(autouse=True)", "@suite.fixture(name='other')", "@other"):
            alt = copy.deepcopy(pair)
            for snap in (alt.base, alt.head):
                p = TEST.split("::")[0]
                snap.files[p] = snap.files[p].replace("@suite.fixture", change)
            assert exercise(api, alt, **authored_runner(alt)) == {}
            with pytest.raises(ValueError):
                api[1](alt, prior(alt, TARGET), TEST, row, **authored_runner(alt))


METHOD = "checks/test_climate.py::Report.test_forecast"
SETUP = """import unittest as framework
from weather import check as dispatch

class Report(framework.TestCase):
    def setUp(instance):
        instance.deliver = dispatch

    def route(instance, city):
        instance.deliver(city, count=2)

    def test_forecast(instance):
        forward = instance.route
        forward("sea")
"""


@pytest.mark.parametrize(
    "substitute",
    [
        "instance.deliver = None",
        "instance.deliver = dispatch\n        instance.deliver = None",
        "instance.route = dispatch",
        "instance._testMethodName = dispatch",
        "if flag: instance.deliver = dispatch",
        "raise RuntimeError",
        "setattr(instance,'deliver',dispatch)",
        "instance.__dict__['deliver'] = dispatch",
        "instance.deliver = dispatch\n        return\n        yield",
    ],
)
def test_ordinary_testcase_receiver_requires_every_setup_step(api, substitute):
    row = exercise(api, authored(SETUP), test=METHOD)[METHOD]
    assert row["assumptions"] == []
    assert {"setup", "storage", "receiver"} <= {s["phase"] for s in row["before"]["steps"]}
    alt = authored(SETUP.replace("instance.deliver = dispatch", substitute))
    assert exercise(api, alt, test=METHOD) == {}
    with pytest.raises(ValueError):
        api[1](alt, prior(alt, TARGET), METHOD, row)


@pytest.mark.parametrize(
    "field", ["__class__", "_outcome", "_testMethodName", "assertEqual", "setUp"]
)
def test_cannot_claim_ownership_of_inherited_or_dynamic_member(api, field):
    assert exercise(api, authored(SETUP.replace("deliver", field)), test=METHOD) == {}


def test_competing_module_publication_cannot_be_ignored(api):
    pair = fixture()
    for snap in (pair.base, pair.head):
        snap.files["src/weather/__init__.py"] += "from .check import metadata\n"
        snap.files["src/weather/check.py"] = "metadata = 1\n"
    assert exercise(api, pair) == {}


@pytest.mark.parametrize(
    "unexecuted",
    [
        "def bad():\n    from weather import *",
        "def bad():\n    break",
        "def bad():\n    continue",
        "def bad():\n    await request()",
        "def bad():\n    nonlocal unknown",
        "def bad():\n    return 1\n    global request\n    request = 2",
    ],
)
def test_invalid_module_cannot_supply_a_precise_call(api, unexecuted):
    pair = fixture()
    for snap in (pair.base, pair.head):
        snap.files["src/weather/public.py"] += unexecuted + "\n"
    assert exercise(api, pair) == {}


CLOSURE = """from weather import check as action

def plan(days):
    def visit(location):
        action(location, count=days)
    return visit

def test_forecast():
    task = plan(2)
    task("hill")
"""


def test_returned_closure_requires_consumer_and_immutable_capture(api):
    row = exercise(api, authored(CLOSURE))[TEST]
    assert row["assumptions"] == []
    assert any(
        s["phase"] == "definition" and "days=2" in s["detail"] for s in row["before"]["steps"]
    )
    for a, b in [
        ('task("hill")', "return task"),
        ("plan(2)", "plan(0)"),
        ("return visit", "days = 0\n    return visit"),
        ('task("hill")', 'task = None\n    task("hill")'),
        ("visit(location)", "visit(location, days=0)"),
        ("def visit(location):", "@callback\n    def visit(location):"),
        ("def visit(location):", "def visit(location: unknown):"),
    ]:
        pair = authored(CLOSURE.replace(a, b))
        assert exercise(api, pair) == {}
        with pytest.raises(ValueError):
            api[1](pair, prior(pair, TARGET), TEST, row)


SIGNATURE = """from weather import check as action
import inspect as metadata
from dataclasses import dataclass as record

@record
class Policy:
    reject: bool = False

def register(required=None):
    required = required if required is not None else Policy.reject
    def bind(callback):
        if callback.__doc__:
            raise ValueError()
        if fields := metadata.signature(callback).parameters:
            for key, param in fields.items():
                if key == 'ignore':
                    continue
                kind = param.annotation
                if kind is metadata._empty:
                    raise ValueError()
                if required and not callback.__doc__:
                    raise ValueError()
                action(key, count=1)
    return bind

def test_forecast():
    @register()
    def measure(hill: str):
        pass
"""


def test_explicit_decorator_signature_binding_and_first_rejection(api):
    proof = exercise(api, authored(SIGNATURE))[TEST]
    assert any("hill" in s["detail"] and s["phase"] == "iteration" for s in proof["after"]["steps"])
    explicit = SIGNATURE.replace("    @register()\n", "") + "    register()(measure)\n"
    assert exercise(api, authored(explicit))
    for src in [
        explicit.replace("register()(measure)", "register()"),
        SIGNATURE.replace("    @register()\n", ""),
        SIGNATURE.replace("hill: str", "hill"),
        SIGNATURE.replace("hill: str", "hill: Missing"),
        SIGNATURE.replace("hill: str", ""),
        SIGNATURE.replace("hill: str", "ignore: str"),
        SIGNATURE.replace("@register()", "@register(True)"),
        SIGNATURE.replace("    reject: bool = False", "    reject: bool = True"),
        SIGNATURE.replace("        pass", '        """Documentation"""'),
        SIGNATURE.replace("import inspect as metadata", "import unittest as metadata"),
        SIGNATURE.replace("return bind", "return None"),
        SIGNATURE.replace("action(key,", "return\n                action(key,"),
    ]:
        pair = authored(src)
        assert exercise(api, pair) == {}
        with pytest.raises(ValueError):
            api[1](pair, prior(pair, TARGET), TEST, proof)


def test_inert_test_package_and_dual_publisher(api):
    pair = fixture()
    for snap in (pair.base, pair.head):
        snap.files["checks/__init__.py"] = '"""checks"""'
    assert exercise(api, pair)
    pair.head.files["checks/__init__.py"] = "from weather import check\n"
    assert exercise(api, pair) == {}


def test_unittest_context_construction_validates_pattern_before_dispatch(api):
    source = SETUP.replace(
        "class Report", "class BadWeather(Exception):\n    pass\n\nclass Report"
    ).replace(
        '        forward("sea")',
        '        with instance.assertRaisesRegex(BadWeather, r"city [a-zA-Z_]*"):\n'
        '            forward("sea")',
    )
    proof = exercise(api, authored(source), test=METHOD)[METHOD]
    for pat in ("[z-a]", "[a-z", ".*", "(?=x)", "[a-z]**"):
        pair = authored(source.replace("[a-zA-Z_]*", pat))
        assert exercise(api, pair, test=METHOD) == {}
        with pytest.raises(ValueError):
            api[1](pair, prior(pair, TARGET), METHOD, proof)


@pytest.mark.parametrize(
    "body",
    [
        "from typing import Optional, Union\ndef dangling(a: Optional[Union]): pass",
        "from typing import Optional\ndef dangling(a: Optional[Optional]): pass",
        "def active():\n    if False: return\n    nonlocal missing",
        "class Bad:\n    def __slots__(self): pass",
    ],
)
def test_eager_annotation_rejection_supersedes_apparent_success(api, body):
    pair = fixture()
    for snap in [pair.base, pair.head]:
        snap.files["src/weather/core.py"] += "\n" + body + "\n"
    assert exercise(api, pair) == {}


def test_local_class_decorator_uses_first_non_skipped_parameter_only(api):
    source = (
        SIGNATURE[: SIGNATURE.index("    @register()")]
        + """    class Station:
        @register()
        def read(ignore, place: str):
            pass
"""
    )
    row = exercise(api, authored(source))[TEST]
    assert any("place" in s["detail"] for s in row["before"]["steps"] if s["phase"] == "iteration")
    for a, b in [
        ("class Station:", "class Station(metaclass=Unknown):"),
        ("class Station:", "class Station:\n        register = None"),
        ("ignore, place: str", "ignore"),
        ("ignore, place: str", "ignore, place"),
        ("ignore, place: str", "other, place: str"),
        ("continue", "return"),
        ("continue", "break"),
        ("@register()", "@register(True)"),
    ]:
        mutated = authored(source.replace(a, b))
        assert exercise(api, mutated) == {}
        with pytest.raises(ValueError):
            api[1](mutated, prior(mutated, TARGET), TEST, row)


@pytest.mark.parametrize(
    "local",
    [
        "checks/weather.py",
        "checks/weather/__init__.py",
        "checks/typing/__init__.py",
        "checks/socket/__init__.py",
        "checks/conftest.py",
    ],
)
def test_adjacent_modules_and_packages_can_compete_with_imports(api, local):
    pair = fixture()
    proof = exercise(api, pair)[TEST]
    pair.base.files[local] = "def check(*args, **kwargs): pass"
    assert exercise(api, pair) == {}
    with pytest.raises(ValueError):
        api[1](pair, prior(pair, TARGET), TEST, proof)


def test_named_expression_and_dynamic_scopes_cannot_bypass_startup(api):
    for s in (
        "def auxiliary():\n    return [x:=i for x in ()]",
        "def auxiliary():\n    match 1:\n        case _: pass\n        case 1: pass",
    ):
        pair = fixture()
        pair.head.files["src/weather/public.py"] += s + "\n"
        assert exercise(api, pair) == {}


def test_later_publication_cannot_overwrite_an_explicit_alias(api):
    pair = fixture()
    for snap in (pair.base, pair.head):
        snap.files["src/weather/check.py"] = "meta=True"
        snap.files["src/weather/__init__.py"] += "from .check import meta\n"
    assert exercise(api, pair) == {}


def test_new_test_value_is_not_inherited_by_checker(api, monkeypatch):
    from scripts import meridian_reach

    pair = fixture()
    certified = exercise(api, pair)[TEST]
    bad = fixture()
    for snapshot in (bad.base, bad.head):
        path = TEST.split("::")[0]
        snapshot.files[path] = snapshot.files[path].replace("count=2", "count=1")
    # The edited predicate still runs. An otherwise valid proof must fail
    # when a different argument is claimed at the same source offsets.
    assert exercise(api, bad)

    def no_producer(*args, **kwargs):
        raise AssertionError("Checker consulted producer")

    monkeypatch.setattr(meridian_reach, "Walk", no_producer)
    monkeypatch.setattr(meridian_reach, "Public", no_producer)
    api[1](pair, prior(pair, TARGET), TEST, certified)
    with pytest.raises(ValueError):
        api[1](bad, prior(bad, TARGET), TEST, certified)


def test_prepared_lexical_index_is_revision_local_and_disposable(api, monkeypatch):
    from scripts import meridian_reach

    pair = fixture()
    tests = [TEST, TEST.replace("forecast", "sky")]
    for snap in (pair.base, pair.head):
        snap.files[TEST.split("::")[0]] += "\ndef test_sky():\n    request('bay', count=1)\n"
    old = prior(pair, TARGET)
    calls = []
    original = meridian_reach.bound_names

    def count(fn):
        calls.append(fn)
        return original(fn)

    monkeypatch.setattr(meridian_reach, "bound_names", count)
    prepared = api[0](pair, old, tests, set(tests))
    n = len(calls)
    assert len(prepared) == 2 and len({id(fn) for fn in calls if fn.name == "normalize"}) == 2
    calls.clear()
    assert api[0](pair, old, tests, set(tests), cold=True) == prepared
    assert len(calls) > n
    calls.clear()
    pair.head.files["src/weather/public.py"] = "raise ValueError()\n"
    assert api[0](pair, old, tests, set(tests)) == {}


def test_proof_budget_is_a_stop_and_preserves_an_independent_caller(api):
    source = "from weather import check as run\n"
    source += "def test_awake():\n    run('start',count=1)\n"
    source += "def test_forecast():\n" + "".join(f"    v{i}={i}\n" for i in range(40))
    source += "    run('end',count=2)\n"
    pair = authored(source)
    tests = [TEST, TEST.replace("forecast", "awake")]
    diagnostics = {}
    old = prior(pair, TARGET)
    rows = api[0](pair, old, tests, tests, unsupported=diagnostics)
    assert list(rows) == tests[1:]
    assert diagnostics == {TEST: "Scoped event limit"}
    api[1](pair, old, tests[1], rows[tests[1]])


@pytest.mark.parametrize("side", ["base", "head"])
def test_deleted_binding_and_forged_header_range_are_not_modified_operations(api, side):
    pair = fixture()
    old = prior(pair, TARGET)
    row = exercise(api, pair)[TEST]
    path = TARGET.partition("::")[0]
    getattr(pair, side).files[path] = (
        getattr(pair, side).files[path].replace("def normalize", "def obsolete")
    )
    assert not api[0](pair, old, [TEST], [TEST])
    with pytest.raises(ValueError):
        api[1](pair, old, TEST, row)
    pair = fixture()
    old.changes[0]["before" if side == "base" else "after"]["line"] += 1
    assert not api[0](pair, old, [TEST], [TEST])
    with pytest.raises(ValueError):
        api[1](pair, old, TEST, row)


@pytest.mark.parametrize("ambient", ["sys", "os", "builtins", "__main__", "_pytest"])
def test_ambient_module_cannot_be_claimed_as_a_project_export(api, ambient):
    pair = fixture()
    pair.base.files = {
        p.replace("weather", ambient): s.replace("weather", ambient)
        for p, s in pair.base.files.items()
    }
    pair.head.files = {
        p.replace("weather", ambient): s.replace("weather", ambient)
        for p, s in pair.head.files.items()
    }
    assert exercise(api, pair, target=TARGET.replace("weather", ambient)) == {}


@pytest.mark.parametrize(
    "expression",
    [
        "False and value ==",
        "True if True else value ==",
        "value == ('fog' if True else ",
    ],
)
def test_unconsumed_edit_inside_changed_expression_is_not_an_operation(api, expression):
    pair = fixture()
    for snapshot in (pair.base, pair.head):
        path = TARGET.partition("::")[0]
        text = snapshot.files[path].replace("if value ==", "if " + expression)
        if expression.endswith("else "):
            text = text.replace("':", "'):")
        snapshot.files[path] = text
    assert exercise(api, pair) == {}


@pytest.mark.parametrize(
    "startup",
    [
        "class __Policy: pass\nclass F:\n    def g(self, x:__Policy): pass",
        "class F:\n    def __qualname__(self): pass",
        "def bad():\n    *x = 1",
        "def bad():\n    return [(yield x) for x in ()]",
        "def bad():\n    try: pass\n    except: pass\n    except Exception: pass",
        "def bad():\n    import sys as __debug__",
        "def bad():\n    try: pass\n    except Exception as __debug__: pass",
        "def bad():\n    from __future__ import annotations",
    ],
)
def test_non_executable_module_must_not_supply_a_provider(api, startup):
    pair = fixture()
    proof = exercise(api, pair)[TEST]
    pair.base.files["src/weather/core.py"] += "\n" + startup + "\n"
    assert exercise(api, pair) == {}
    with pytest.raises(ValueError):
        api[1](pair, prior(pair, TARGET), TEST, proof)


def test_class_local_name_mangling_cannot_shadow_a_proposed_alias(api):
    source = """from weather import check as action
import unittest
_Report__inner = action
class Report(unittest.TestCase):
    def test_forecast(self):
        def __inner(): pass
        _Report__inner('fog',count=2)
"""
    assert exercise(api, authored(source), test=METHOD) == {}


@pytest.mark.parametrize("implicit", ["__qualname__", "__module__", "__class__"])
def test_local_class_decorator_shadowed_by_class_cells(api, implicit):
    source = (
        SIGNATURE[: SIGNATURE.index("    @register()")]
        + f"""    {implicit} = register
    class Station:
        @{implicit}()
        def read(ignore, place: str):
            pass
"""
    )
    assert exercise(api, authored(source)) == {}


@pytest.mark.parametrize(
    "body",
    [
        "    def local[T, T](): pass",
        "".join("    " * i + "for x in ():\n" for i in range(1, 23)) + "    " * 23 + "pass",
        "    with " + ", ".join(["thing"] * 21) + ": pass",
        "    return *values",
        "    return (*values)",
    ],
)
def test_hidden_compile_contexts_veto_a_source_claim(api, body):
    pair = fixture()
    proof = exercise(api, pair)[TEST]
    old = prior(pair, TARGET)
    pair.head.files["src/weather/core.py"] += "\ndef bad():\n" + body + "\n"
    assert api[0](pair, old, [TEST], [TEST]) == {}
    with pytest.raises(ValueError):
        api[1](pair, old, TEST, proof)


def test_private_import_module_in_class_may_be_mangled(api):
    pair = authored("""from weather import check as load
import unittest
class Report(unittest.TestCase):
    def test_forecast(self):
        from weather import check as serve
        serve('fog', count=1)
""")
    assert exercise(api, pair, test=METHOD)
    for snap in (pair.base, pair.head):
        snap.files = {
            p.replace("weather", "__weather"): s.replace("from weather", "from __weather")
            for p, s in snap.files.items()
        }
    assert exercise(api, pair, test=METHOD, target=TARGET.replace("weather", "__weather")) == {}


def test_class_annotation_does_not_borrow_module_doc_alias(api):
    pair = fixture()
    pair.base.files["src/weather/core.py"] += '''
from typing import Optional
__doc__ = normalize
class F:
    """x +"""
    def f(self, name:Optional[__doc__]): pass
'''
    assert exercise(api, pair) == {}


@pytest.mark.parametrize("side", ["base", "head"])
def test_incompatible_encoding_not_a_literal(api, side):
    pair = fixture()
    key = TEST.split("::")[0]
    files = getattr(pair, side).files
    files[key] = "#!/usr/bin/python\n# -*- coding: latin-1 -*-\n" + files[key]
    assert not exercise(api, pair)


def test_first_rejected_source_does_not_depend_on_insertion_order(api):
    pair = fixture()
    for side in (pair.base, pair.head):
        side.files["stops.py"] = "# coding=nonstandard\n"
        side.files["lines.py"] = "# bad\fline\n"
    one, two = {}, {}
    assert not exercise(api, pair, unsupported=one)
    for side in (pair.base, pair.head):
        side.files = dict(reversed(side.files.items()))
    assert not exercise(api, pair, unsupported=two)
    assert one == two

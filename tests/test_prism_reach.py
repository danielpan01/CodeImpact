"""Inert fixtures for Prism's explicit call prefix and its independent checker."""

import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import prism_reach, prism_reach_check

    return prism_reach.infer, prism_reach_check.verify


def example(mutate=None):
    rows = {}
    for side, result in (("base", 1), ("head", 2)):
        files = {
            "test_harvest.py": """from farm import Bin as Basket

def test_ripe():
    Basket.choose("pear", ripe=True)

def test_wrong():
    Basket.choose("plum")

def test_skipped():
    Basket
""",
            "farm/__init__.py": "from .harvest import *",
            "farm/harvest.py": f"""__all__ = ['Bin']

def tally(fruit):
    return {result}

class Bin:
    @classmethod
    def choose(cls, fruit, ripe=False):
        if not ripe:
            return
        return cls.weigh(fruit)

    @staticmethod
    def weigh(name):
        return tally(name)
""",
        }
        if mutate:
            mutate(files, side)
        rows[side] = {"files": files}
    return AnalysisRequest.model_validate(rows)


TEST = "test_harvest.py::test_ripe"
TARGET = "farm/harvest.py::tally"


def prior(*targets):
    return SimpleNamespace(
        changes=tuple(
            dict(symbol=sid, path=sid.split("::")[0], status="modified") for sid in targets
        ),
        veto=(),
    )


def probe(api, pair, target=TARGET, tests=(TEST,), *, selected=(), cold=False):
    infer, verify = api
    old = prior(target)
    result = infer(pair, old, tests, set(selected), extra=None, revisions=None, cold=cold)
    for sid, row in result.items():
        verify(pair, old, sid, row, extra=None, revisions=None)
    return result


def test_renamed_classmethod_dispatch_needs_actual_entry(api):
    cases = (TEST, "test_harvest.py::test_wrong", "test_harvest.py::test_skipped")
    pair = example()
    rows = probe(api, pair, tests=cases)
    assert list(rows) == [TEST]
    assert rows[TEST]["assumptions"] == []
    assert rows[TEST]["before"]["target"] == TARGET
    assert probe(api, pair, selected=[TEST]) == {}
    for snap in (pair.base, pair.head):
        snap.files = dict(reversed(snap.files.items()))
    assert probe(api, pair, cold=True) == rows

    def rename(files, side):
        for path, source in files.items():
            files[path] = "# documentation\n" + source.replace("Bin", "Crate").replace(
                "Basket", "Choices"
            )

    assert probe(api, example(rename)).keys() == rows.keys()


@pytest.mark.parametrize(
    "old,new",
    [
        ("Basket.choose", "return\n    Basket.choose"),
        ("Basket.choose", "yield\n    Basket.choose"),
        ("ripe=True", "ripe=False"),
        ("ripe=True", "ripe=True, missing=1"),
        ("ripe=True", "ripe=unknown"),
        ("Basket.choose", "Basket = None\n    Basket.choose"),
        ("return cls.weigh", "raise KeyError\n        return cls.weigh"),
        ("@classmethod", "@property"),
        ("class Bin:", "class Bin(Other):"),
        ("class Bin:", "class Bin(metaclass=Other):"),
        ("class Bin:", "class Bin:\n    weigh = other"),
        ("def weigh(name):", "def weigh(name):\n        tally = lambda x: 1"),
        ("return tally(name)", "return weigh(name)"),
        ("return tally(name)", "return tally(name)\n        tally = None"),
        ("return tally(name)", "return tally(name)\n        yield"),
        ("def tally(fruit):", "async def tally(fruit):"),
        ("return tally(name)", "return tally()"),
        ("def tally(fruit):", "def tally(fruit, other):"),
        ("def tally(fruit):", "def tally(fruit):\n    return 0"),
        ("def tally(fruit):", "@wrap\ndef tally(fruit):"),
        ("from .harvest import *", "from .harvest import *\nBin = None"),
        ("from .harvest import *", "if active:\n    from .harvest import *"),
    ],
)
@pytest.mark.parametrize("only_side", ["base", "head"])
def test_each_revision_must_establish_the_call(api, old, new, only_side):
    def replace(files, side):
        if side == only_side:
            for path, source in files.items():
                files[path] = source.replace(old, new)

    pair = example(replace)
    assert not probe(api, pair)
    original = probe(api, example())[TEST]
    with pytest.raises(ValueError):
        api[1](pair, prior(TARGET), TEST, original, extra=None, revisions=None)


@pytest.mark.parametrize("what", ["identity", "phase", "rank", "detail", "order", "assumptions"])
def test_verifier_rejects_detached_argument_or_site(api, what):
    pair = example()
    row = probe(api, pair)[TEST]
    steps = row["after"]["steps"]
    if what == "identity":
        steps[1]["symbol"] = TARGET
    elif what == "phase":
        steps[1]["phase"] = "operation"
    elif what == "rank":
        steps[1]["site"][0] += 1
    elif what == "detail":
        steps[1]["detail"] = "unavailable binding"
    elif what == "order":
        steps.reverse()
    else:
        row["assumptions"].append("forged")
    with pytest.raises(ValueError):
        api[1](pair, prior(TARGET), TEST, row, extra=None, revisions=None)


def archived(number):
    data = json.loads((ROOT / f"datasets/horizon-v1/screen/horizon_{number}.json").read_bytes())
    return AnalysisRequest.model_validate(data["inputs"]), data["discovery"]["head"][
        "discovered_ids"
    ]


@pytest.mark.parametrize(
    "number,target,minimum",
    [
        ("005", "pandance/pandance.py::_estimate_mem_cost_cartesian", 4),
        ("007", "dmr/utils/headers.py::get_headers", 8),
    ],
)
def test_establish_actual_changed_statement_before_external_result(api, number, target, minimum):
    pair, tests = archived(number)
    rows = probe(api, pair, target, tests, selected=["test/test_ops.py::test_mem_usage"])
    assert len(rows) >= minimum
    assert not any("validate_license_plate" in sid or "type_combos" in sid for sid in rows)
    assert all(row["assumptions"] for row in rows.values())
    for snap in (pair.base, pair.head):
        snap.files = dict(reversed(snap.files.items()))
    assert rows == probe(api, pair, target, tests, selected=["test/test_ops.py::test_mem_usage"])


@pytest.mark.parametrize(
    "path,old,new",
    [
        ("tests/test_dmr_methods.py", '"GGGGGGG"', '"invalid input"'),
        ("dmr/dmr.py", "if not cls.validate", "if cls.validate"),
        ("dmr/dmr.py", "data = scrape(", "return\n        data = scrape("),
        ("dmr/utils/scraper.py", "with Session()", "with Mystery()"),
        ("dmr/utils/scraper.py", "token, new_url =", "return\n        token, new_url ="),
        ("dmr/utils/scraper.py", "get_token(session)", "get_token(session, extra)"),
        ("dmr/utils/scraper.py", "headers=get_headers()", "headers={}"),
        ("dmr/utils/user_agent.py", "choice(USER_AGENTS)", "choice([])"),
        ("dmr/utils/headers.py", "get_user_agent(),", "unknown(),"),
    ],
)
def test_every_preceding_operation_matters(api, path, old, new):
    pair, _ = archived("007")
    sid = "tests/test_dmr_methods.py::test_invalid_license_plate"
    target = "dmr/utils/headers.py::get_headers"
    original = probe(api, pair, target, (sid,))[sid]
    pair.head.files[path] = pair.head.files[path].replace(old, new)
    assert probe(api, pair, target, (sid,)) == {}
    with pytest.raises(ValueError):
        api[1](pair, prior(target), sid, original, extra=None, revisions=None)


def test_calling_coroutine_is_not_awaiting_it(api):
    pair, _ = archived("007")
    path = "tests/test_dmr_methods.py"
    sid = path + "::test_invalid_license_plate_async"
    target = "dmr/utils/headers.py::get_headers"
    row = probe(api, pair, target, (sid,))[sid]
    changed = copy.deepcopy(pair)
    changed.base.files[path] = changed.base.files[path].replace("loop.run_until_complete(", "(")
    assert not probe(api, changed, target, (sid,))
    with pytest.raises(ValueError):
        api[1](changed, prior(target), sid, row, extra=None, revisions=None)


@pytest.mark.parametrize(
    "path,old,new",
    [
        ("test/test_ops.py", "on='key'", "on='Missing'"),
        ("test/test_ops.py", "condition=lambda", "unknown=lambda"),
        ("pandance/__init__.py", "import *", "import fuzzy_join"),
        ("pandance/pandance.py", "if condition is None:", "if condition is not None:"),
        ("pandance/pandance.py", "left[[left_on]]", "left[['absent']]"),
        ("pandance/pandance.py", "deep=True", "deep=arbitrary()"),
        ("pandance/pandance.py", "cost_a[1]", "cost_a[2]"),
    ],
)
def test_literal_columns_and_memory_prerequisites_are_checked(api, path, old, new):
    pair, _ = archived("005")
    sid = "test/test_ops.py::test_theta_join_numeric"
    target = "pandance/pandance.py::_estimate_mem_cost_cartesian"
    original = probe(api, pair, target, (sid,))[sid]
    pair.base.files[path] = pair.base.files[path].replace(old, new)
    assert not probe(api, pair, target, (sid,))
    with pytest.raises(ValueError):
        api[1](pair, prior(target), sid, original, extra=None, revisions=None)


@pytest.mark.parametrize(
    "declaration",
    [
        "def mutate(obj):\n    obj.choose = None\n\nunused = mutate(Bin)",
        "class Secret:\n    Bin.weigh = lambda item: None",
        "def cloak(fn):\n    Bin.weigh = None\n    return fn\n\n@cloak\ndef noop(): pass",
        "def noop(x=Bin.choose('x', True)): pass",
    ],
)
def test_import_effects_can_invalidate_an_unrelated_classmethod(api, declaration):
    def add(files, side):
        if side == "head":
            files["farm/harvest.py"] += "\n" + declaration + "\n"

    pair = example(add)
    assert not probe(api, pair)
    with pytest.raises(ValueError):
        api[1](pair, prior(TARGET), TEST, probe(api, example())[TEST], extra=None, revisions=None)


def test_package_attribute_rechecked_after_a_later_child_load(api):
    def replace(files, side):
        files["test_harvest.py"] = (
            files["test_harvest.py"]
            .replace("from farm import Bin as Basket", "import farm")
            .replace("Basket", "farm.Bin")
        )
        if side == "base":
            files["test_harvest.py"] = "import farm\nimport farm.Bin\n" + files["test_harvest.py"]
            files["farm/Bin.py"] = "def choose(*args): pass\n"

    assert not probe(api, example(replace))


def test_inference_does_not_treat_a_private_reference_as_an_unmangled_global(api):
    def add(files, side):
        if side == "head":
            files["farm/harvest.py"] = (
                files["farm/harvest.py"]
                .replace("class Bin:", "__weight = tally\n\nclass Bin:")
                .replace("return tally(name)", "return __weight(name)")
            )

    pair = example(add)
    assert not api[0](pair, prior(TARGET), (TEST,), set(), extra=None, revisions=None)


def test_work_bound_stops_before_an_otherwise_valid_call(api):
    def add(files, side):
        files["test_harvest.py"] = files["test_harvest.py"].replace(
            "    Basket.choose", "    n = 1\n" * 230 + "    Basket.choose"
        )

    pair = example(add)
    assert not probe(api, pair)


@pytest.mark.parametrize(
    "where,value",
    [
        ("class Bin:", "class Bin:\n    def classmethod(fn): return lambda *args, **kw: None"),
        ("class Bin:", "class Bin:\n    def staticmethod(fn): return lambda *args, **kw: None"),
        ("class Bin:", "never = 1/0\nclass Bin:"),
        ("class Bin:", "def never(fail=1/0): pass\nclass Bin:"),
        ("class Bin:", "def never(fail: unresolved): pass\nclass Bin:"),
        ("class Bin:", "def never(fail: Late): pass\nLate = True\nclass Bin:"),
        (
            "from farm import Bin as Basket",
            "from farm import Bin as Basket\ndef patch():\n"
            "    Basket.choose=lambda *a,**k:None\nx=patch()",
        ),
        (
            'Basket.choose("pear", ripe=True)',
            "if isinstance(zip([1],[2]), list): Basket.choose('pear', ripe=True)",
        ),
        (
            'Basket.choose("pear", ripe=True)',
            "if isinstance(np.arange(1,3,1,dtype='int'), list): Basket.choose('pear', ripe=True)",
        ),
    ],
)
def test_startup_and_value_category_counterexamples(api, where, value):
    def mutate(files, side):
        files["test_harvest.py"] = "import numpy as np\n" + files["test_harvest.py"]
        for p, source in files.items():
            files[p] = source.replace(where, value)

    pair = example(mutate)
    assert not api[0](pair, prior(TARGET), (TEST,), set(), extra=None, revisions=None)


def test_memory_values_do_not_inherit_tuple_identity(api):
    pair, _ = archived("005")
    path = "pandance/pandance.py"
    target = path + "::_estimate_mem_cost_cartesian"
    sid = "test/test_ops.py::test_theta_join_numeric"
    for snapshot in (pair.base, pair.head):
        snapshot.files[path] = snapshot.files[path].replace(
            "    cost_cols =",
            "    if not isinstance(cost_a, tuple):\n        return 0\n    cost_cols =",
        )
    assert not probe(api, pair, target, (sid,))


@pytest.mark.parametrize("change", ["head", "base"])
def test_request_local_checker_rejects_replaced_source(api, change):
    from scripts.prism_reach_check import Audit

    pair = example()
    old = prior(TARGET)
    row = probe(api, pair)[TEST]
    verify = Audit().verify
    for _ in range(2):
        verify(pair, old, TEST, row, extra=None, revisions=None)
    getattr(pair, change).files["farm/__init__.py"] = "from .harvest import tally"
    with pytest.raises(ValueError):
        verify(pair, old, TEST, row, extra=None, revisions=None)


@pytest.mark.parametrize("kind", ["ready", "new", "broken", "conditional", "shadow"])
def test_delayed_import_requires_loaded_provider_and_explicit_local_bind(api, kind):
    def transform(files, side):
        src = files["test_harvest.py"]
        prefix = "import farm" if kind != "new" else ""
        load = "from farm import Bin as Basket"
        if kind == "conditional":
            load = "if unknown: " + load
        if kind == "broken" and side == "head":
            load = "from farm import Missing as Basket"
        if kind == "shadow":
            load += "\n    Basket=None"
        files["test_harvest.py"] = src.replace("from farm import Bin as Basket", prefix).replace(
            '    Basket.choose("pear"', f'    {load}\n    Basket.choose("pear"'
        )

    proof = probe(api, example(transform))
    if kind == "ready":
        assert proof[TEST]["before"]["steps"][1]["phase"] == "import"
        assert "Basket" in proof[TEST]["after"]["steps"][1]["detail"]
    else:
        assert proof == {}


@pytest.mark.parametrize(
    "declaration",
    [
        "def f(x: Bin.nonexistent): pass",
        "unknown = Bin.nonexistent",
        "broken = {[]: 0}",
        "broken = {('literal', []): 42}",
        "from datetime import datetime\nmoment = datetime()",
        "from datetime import datetime as clock\nvalue = clock(1900, 2, 29)",
        "import datetime as calendar\nvalue = calendar.datetime(2024, 2, 29, 24)",
        "import datetime\nvalue = datetime.missing",
        "import logging as logs\nvalue = logs.getLogger([], 2)",
        "import numpy as data\nvalue = data.finfo()",
        "from typing import Optional\nAliased = Optional[int, str]",
        "from typing import Optional as Maybe\nAliased = Maybe[()]",
        "from typing import Union\nAliased = Union[int, []]",
        "from typing import Callable\nAliased = Callable[int, str]",
        "class Broken(str, str): pass",
        "from enum import Enum\nclass Shade(str, Enum):\n    gold='g'\nunknown=Shade.silver",
        "from enum import Enum\nclass Shade(str, Enum):\n    gold='g'\n    gold='b'",
        "import datetime as dt\nclass Event:\n    dt=None\n    start=dt.datetime(2000,1,1)",
        "from hypothesis import given\n@given()\ndef examples(x):pass",
    ],
)
def test_earlier_header_failures_veto_both_passes(api, declaration):
    infer, verify = api
    pair = example()
    old = prior(TARGET)
    row = probe(api, pair)[TEST]
    pair.head.files["farm/harvest.py"] += "\n" + declaration + "\n"
    # The valid terminal and all its locations are still present. A separate
    # declaration now prevents the module from completing initialization.
    with pytest.raises(ValueError):
        verify(pair, old, TEST, row, extra=None, revisions=None)
    assert not infer(pair, old, (TEST,), set(), extra=None, revisions=None)


def test_supported_definitions_can_still_initialize(api):
    def declare(files, side):
        files["farm/harvest.py"] += """
from datetime import datetime as clock
from typing import Optional as Maybe, Callable
from enum import Enum
class Shade(str, Enum):
    gold='g'
valid = {'color': Shade.gold, 'date': clock(2000, 2, 29, 23, 59, 59)}
def sibling(fn: Callable[..., bool], default: Maybe[int] = None): pass
"""

    assert TEST in probe(api, example(declare))


@pytest.mark.parametrize(
    "startup",
    [
        "clock = None\nepoch = clock(2023, 1, 1)\nfrom datetime import datetime as clock",
        "from __future__ import annotations",
        "from typing import Optional\nclass Choice:\n    int = []\n    field: Optional[int]",
        "class Unsupported:\n    __classcell__ = 1",
    ],
)
def test_a_final_namespace_cannot_certify_an_earlier_eager_read(api, startup):
    pair = example()
    row = probe(api, pair)[TEST]
    pair.base.files["farm/harvest.py"] += "\n" + startup + "\n"
    with pytest.raises(ValueError):
        api[1](pair, prior(TARGET), TEST, row, extra=None, revisions=None)
    assert not api[0](pair, prior(TARGET), (TEST,), set(), extra=None, revisions=None)

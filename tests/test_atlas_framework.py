import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def contracts(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import atlas_framework

    return atlas_framework


def fixture(api, cid):
    path = next((ROOT / "datasets").glob("*/screen/" + cid + ".json"))
    data = json.loads(path.read_bytes())
    return api.Context(
        AnalysisRequest.model_validate(data["inputs"]), data["review_data"], data["revisions"]
    )


P = "rest_dataclasses/serializers.py"
T = "tests/test_serializers.py"
SID = T + "::TestModelSerializer.test_happy_path"
TARGET = P + "::DataclassSerializer.get_default_field_names"


def test_fields_are_conditional_and_distinct(contracts):
    c = fixture(contracts, "life_fields")
    row = contracts.prove(c, SID, TARGET, "framework")
    assert row["action"] == "add" and row["assumptions"] == ["drf-fields-v1"]
    assert row["before"]["expression"] != row["after"]["expression"]
    contracts.check_sites(c, SID, row)


@pytest.mark.parametrize(
    "path,start,end",
    [
        ("tests/__init__.py", "settings.configure()", "pass"),
        ("tests/__init__.py", "django.setup()", "select_django()"),
        ("tests/__init__.py", "settings.configure()", "settings.configure(DEBUG=enable())"),
        (
            T,
            "class Serializer(DataclassSerializer):",
            "class Serializer(DataclassSerializer, metaclass=Unknown):",
        ),
        (
            T,
            "class Serializer(DataclassSerializer):",
            "class Serializer(DataclassSerializer):\n            def get_fields(self): return {}",
        ),
        (
            T,
            "class Meta:",
            "@property\n            def fields(self): return {}\n            class Meta:",
        ),
        (T, 'fields = "__all__"', 'fields = ("name",)'),
        (T, "model = User", "model = choose()"),
        (T, "class User:", "class User:\n    def __post_init__(self): raise ValueError"),
        (T, "serializer.is_valid(raise_exception=True)", "raise ValueError"),
        (
            T,
            "class TestModelSerializer(SimpleTestCase):",
            "class TestModelSerializer(SimpleTestCase):\n    def setUp(self): raise ValueError",
        ),
        (P, "return list(dataclass_fields)", "return list(dynamic())"),
        (P, "import copy", "import copy\nlist = another"),
        (P, "def get_fields(self):", "def get_fields(self):\n        return {}"),
        (
            P,
            "class DataclassSerializer(serializers.Serializer):",
            "class DataclassSerializer(serializers.Serializer):\n    @property\n    def "
            "fields(self): return {}",
        ),
        (P, "return self.Meta.model", "return proxy"),
        (P, "def get_field_names(self,", "def get_field_names(self,"),
    ],
)
def test_defeated_framework_prerequisites(contracts, path, start, end):
    c = fixture(contracts, "life_fields")
    pair = c.pair
    src = pair.head.files[path]
    assert start in src
    if start == end:
        src += "\ndef list(xs): return []\n"
    pair.head.files[path] = src.replace(start, end, 1)
    # Exercise inference without a tree receipt so blob authentication cannot mask a defect.
    r = contracts.prove(contracts.Context(pair, c.extra), SID, TARGET, "framework")
    assert r["action"] == "retain"


@pytest.mark.parametrize(
    "expr",
    [
        "[x for x in xs if x]",
        "[x.upper() for x in xs]",
        "[x for x in get()]",
        "[y for x in xs]",
        "[x for x in xs for y in x]",
        "list(*xs)",
        "list(xs,key=1)",
    ],
)
def test_no_iterable_equivalence(contracts, expr):
    import ast

    assert not contracts.collection(ast.parse(expr).body[0].value, "xs")


def test_simple_comprehension_pair(contracts):
    import ast

    assert (
        contracts.collection(ast.parse("[item for item in xs]").body[0].value, "xs")
        == "comprehension"
    )
    assert contracts.collection(ast.parse("list(xs)").body[0].value, "xs") == "list"


APP = "warehouse/views.py"
ENTRY = "specs/test_prices.py"
SUBJECT = APP + "::Pager.install"
TEST = ENTRY + "::test_count"


def registration(api, *, update=None, side="base"):
    files = {
        "warehouse/__init__.py": "",
        "specs/__init__.py": "",
        "demo/__init__.py": "",
        APP: "from flask import Flask\n"
        "class Pager:\n"
        " def install(self, site: Flask):\n"
        "  site.before_first_request(lambda: None)\n",
        ENTRY: ("from demo import service\ndef test_count(): pass\n"),
        "demo/service.py": "from flask import Flask\n"
        "from warehouse.views import Pager as Feed\n"
        "site=Flask(__name__)\n"
        "p=Feed()\n"
        "p.install(site)\n",
    }
    pair = AnalysisRequest.model_validate(
        {
            "base": {"files": files},
            "head": {
                "files": files | {APP: files[APP].replace("before_first_request", "before_request")}
            },
        }
    )
    if update:
        path, old, new = update
        assert old in getattr(pair, side).files[path]
        getattr(pair, side).files[path] = getattr(pair, side).files[path].replace(old, new, 1)
    return api.prove(api.Context(pair), TEST, SUBJECT, "registration")


def test_eager_import_without_callback_delivery(contracts):
    row = registration(contracts)
    assert row["action"] == "add" and row["assumptions"] == ["flask-registration-v1"]
    assert row["after"]["steps"][-2]["phase"] == "registration"


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "update",
    [
        (ENTRY, "from demo", "if enabled: from demo"),
        (ENTRY, "from demo", "def make(): from demo"),
        (ENTRY, "from demo", "raise RuntimeError\nfrom demo"),
        ("demo/service.py", "p.install(site)", "def later(): p.install(site)"),
        ("demo/service.py", "p.install(site)", "site=Flask(__name__)\np.install(site)"),
        ("demo/service.py", "p.install(site)", "p=other\np.install(site)"),
        ("demo/service.py", "p.install(site)", "p.install(other)"),
        ("demo/service.py", "p.install(site)", "if os.getenv('ENV'): p.install(site)"),
        ("demo/service.py", "site=Flask", "import specs.test_prices\nsite=Flask"),
        ("demo/service.py", "site=Flask", "site=factory"),
        ("demo/service.py", "p=Feed()", "p=Feed(template='missing.yaml')"),
        ("demo/service.py", "p=Feed()", "p=Feed(template=select())"),
        (APP, "class Pager:", "class Pager:\n def __init__(self): raise RuntimeError"),
        (APP, "class Pager:", "class Pager:\n def __new__(cls): return Other()"),
        (APP, "  site.", "  if ok: return\n  site."),
        (APP, "lambda: None", "callback()"),
    ],
)
def test_no_registration(contracts, side, update):
    assert registration(contracts, update=update, side=side)["action"] == "retain"


def test_template_is_pinned(contracts):
    c = fixture(contracts, "safe_register")
    s = "tests/test_examples.py::test_flask"
    t = "apiman/flask.py::Apiman.init_app"
    assert contracts.prove(c, s, t, "registration")["action"] == "add"
    c.extra["base"]["examples/docs/dog_template.yml"] += "\nother: something"
    assert (
        contracts.prove(contracts.Context(c.pair, c.extra, c.revisions), s, t, "registration")[
            "action"
        ]
        == "retain"
    )

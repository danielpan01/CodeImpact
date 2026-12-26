"""A wrapper is distinct from the value hashed on its behalf."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]

WRAPPER = """class Ticket:
    def __init__(self, code):
        self.ref = code

    def __hash__(self):
        return hash(self.ref)

    def __eq__(self, other):
        return type(self) == type(other) and self.ref == getattr(other, 'ref', None)
"""
TEST = """import pytest
from ferry import Ticket

@pytest.fixture
def boarding():
    return Ticket(7)

def test_scan(boarding):
    assert hash(boarding) == hash(boarding.ref)
"""
SID = "tests/test_queue.py::test_scan"


@pytest.fixture(autouse=True)
def source_path(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))


def run(wrapper=WRAPPER, test=TEST, **extra):
    from scripts.lifecycle_membership import inspect

    files = {"ferry.py": wrapper, "tests/test_queue.py": test, **extra}
    pair = AnalysisRequest(
        base={"files": files},
        head={
            "files": {
                **files,
                "ferry.py": wrapper.replace(
                    "type(self) == type(other)", "type(self) is type(other)"
                ),
            }
        },
    )
    return inspect(pair, analyze(pair), {"base": {}, "head": {}})


def test_hash_projection():
    assert run()[SID]["action"] == "remove"
    assert (
        run(WRAPPER.replace("Ticket", "QueueItem"), TEST.replace("Ticket", "QueueItem"))[SID][
            "action"
        ]
        == "remove"
    )


@pytest.mark.parametrize(
    "expr",
    [
        "boarding == other",
        "boarding in [other]",
        "check(boarding)",
        "hash(boarding) and boarding == other",
        "hash(boarding) == hash(boarding.ref)\n    compare(boarding)",
        "hash(boarding) == hash(boarding.ref)\n    assert boarding.__eq__(boarding)",
        "hash(boarding) == hash(boarding.ref)\n    assert getattr(boarding, method)(other)",
    ],
)
def test_competing_uses(expr):
    rows = run(test=TEST.replace("hash(boarding) == hash(boarding.ref)", expr))
    assert all(r["action"] != "remove" for r in rows.values())


@pytest.mark.parametrize(
    "change",
    [
        "if self == other: pass\n        return hash(self.ref)",
        "return hash([self, other])",
        "return hash(self.check())",
        "return hash(self.ref) if self in other else 0",
    ],
)
def test_unverified_hash(change):
    assert all(
        r["action"] != "remove"
        for r in run(wrapper=WRAPPER.replace("return hash(self.ref)", change)).values()
    )


def test_ambiguous_setup():
    for rows in (
        run(test=TEST.replace("return Ticket(7)", "check(Ticket(8))\n    return Ticket(7)")),
        run(test=TEST.replace("def test_scan", "@custom\ndef test_scan")),
        run(test=TEST.replace("def test_scan", "hash = compare\ndef test_scan")),
        run(wrapper=WRAPPER + "\nif Ticket(2) == Ticket(3): pass\n"),
        run(wrapper=WRAPPER.replace("self.ref = code", "self.ref = code\n        compare(self)")),
        run(**{"tests/conftest.py": "def pytest_runtest_setup(item): pass"}),
    ):
        assert all(r["action"] != "remove" for r in rows.values())


def test_wrapper_development_controls():
    from scripts.lifecycle_evidence import validate_sites
    from scripts.lifecycle_membership import inspect

    src = json.loads((ROOT / "datasets/semantic-flow-v1/screen/sem_bookmarks.json").read_text())
    pair = AnalysisRequest.model_validate(src["inputs"])
    records = inspect(pair, analyze(pair), src["review_data"])
    removed = {s for s, r in records.items() if r["action"] == "remove"}
    base = "tests/test_safaribookmarks.py::TestSafariBookmarkItem."
    assert {
        base + "test_" + suffix
        for suffix in ("hash", "len", "str", "id", "is_bookmark", "is_folder")
    } <= removed
    labels = json.loads((ROOT / "datasets/semantic-flow-v1/fresh-first.json").read_text())["cases"][
        "sem_bookmarks"
    ]["labels"]
    for sid in removed:
        assert labels[sid] == "unaffected"
        validate_sites(pair, sid, records[sid])
    assert not any(sid.startswith("tests/test_cli.py") for sid in removed)
    assert len(removed) == 13
    files = "tests/test_safaribookmarks.py::TestSafariBookmarks."
    assert "tmp_path" in records[files + "test_dump__error"]["reason"]
    assert "stream" in records[files + "test_dump"]["reason"]
    assert "membership" in records[base + "test_contains"]["reason"]
    assert all(
        "fixture" in r["reason"]
        for sid, r in records.items()
        if sid.startswith("tests/test_cli.py")
    )


def test_bounded_fixture_fanout():
    # Several paths repeatedly request the same fixture. Unbounded recursive
    # traversal here can overwhelm a proof with a small source input.
    fixture = "import pytest\nfrom ferry import Ticket\n"
    for i in range(5):
        for n in range(4):
            deps = ", ".join(f"part{i - 1}_{j}" for j in range(4)) if i else ""
            fixture += f"@pytest.fixture\ndef part{i}_{n}({deps}): return Ticket(2)\n"
    fixture += "def test_scan(part4_0): assert hash(part4_0) == 1\n"
    assert all(r["action"] != "remove" for r in run(test=fixture).values())


@pytest.mark.parametrize(
    "case",
    [
        WRAPPER + "\n    @property\n    def ref(self): return self == other\n"
        "    @ref.setter\n    def ref(self, key): self == other\n",
        WRAPPER + "\n    def __class_getitem__(cls, item): return Ticket(7) == Ticket(8)\n",
        WRAPPER + "\nTicket.__hash__ = invoke_comparison\n",
        WRAPPER.replace(
            "def __hash__",
            "def __getattribute__(self, name): return self == other\n    def __hash__",
        ),
    ],
)
def test_competing_receiver_semantics(case):
    assert all(r["action"] != "remove" for r in run(wrapper=case).values())


@pytest.mark.parametrize(
    "prefix",
    [
        "@pytest.mark.parametrize('x', [{Ticket(7): 1, Ticket(7): 2}])\ndef test_else(x): pass\n",
        "@pytest.fixture(autouse=True)\ndef eager(): Ticket(7)==Ticket(8)\n",
        "def pytest_generate_tests(meta): Ticket(7)==Ticket(8)\n",
        "def setup_module(): Ticket(7)==Ticket(8)\n",
    ],
)
def test_alternate_startup(prefix):
    assert all(r["action"] != "remove" for r in run(test=TEST + prefix).values())


def test_competing_model_access_does_not_close():
    model = """from pydantic import BaseModel, Field
from ferry import Ticket
class Balance(BaseModel):
    value: int = Field(alias='v')
    def __hash__(self): return int(Ticket(7) == Ticket(8))
"""
    test = TEST.replace("import pytest", "import pytest\nfrom value import Balance").replace(
        "return Ticket(7)", "return Ticket(Balance(v=7))"
    )
    assert all(r["action"] != "remove" for r in run(test=test, **{"value.py": model}).values())


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("if not item.movable:", "if False:"),
        ("if not item.movable:", "if item.movable:"),
        ("return self.is_bookmark or self.is_folder", "return True"),
        ('raise RuntimeError("Invalid item")', "pass"),
    ],
)
def test_rejection_must_precede_membership(before, after):
    from scripts.lifecycle_membership import inspect

    src = json.loads((ROOT / "datasets/semantic-flow-v1/screen/sem_bookmarks.json").read_text())
    data = src["inputs"]
    for side in ("base", "head"):
        p = "src/safaribookmarks/safaribookmarks.py"
        assert before in data[side]["files"][p]
        data[side]["files"][p] = data[side]["files"][p].replace(before, after)
    pair = AnalysisRequest.model_validate(data)
    records = inspect(pair, analyze(pair), src["review_data"])
    key = "tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_append_error"
    assert records[key]["action"] != "remove"

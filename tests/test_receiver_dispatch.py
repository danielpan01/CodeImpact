"""Contracts for stored receivers, dispatch boundaries and negative evidence."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
TEST = "tests/test_bencode.py"
SIMPLE = TEST + "::test_decode_simple"
TARGET = "torrentool/bencode.py::Bencode.decode"
CONFIG = "tests/test_argparse.py::TestArgparse.test_"
CALLER = "tests/test_base_calls.py::test_base_call"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import receiver_engine

    return receiver_engine


def sample(name):
    src = json.loads((ROOT / f"datasets/argument-dispatch-v1/screen/arg_{name}.json").read_bytes())
    return AnalysisRequest.model_validate(src["inputs"]), {
        k: src[k] for k in ("revisions", "review_data", "license")
    }


def test_first_terminator(api):
    pair, _ = sample("bencode")
    for revision, line in ((pair.base, 163), (pair.head, 164)):
        facts = api.methods.trace(revision, SIMPLE, TARGET)
        assert facts["receiver"] == "torrentool/bencode.py::Bencode"
        assert facts["offset"] == 13
        assert facts["input"] == "l4:spam4:eggse"
        assert len(facts["preceding"]) == 6
        assert facts["calls"][0] == [TEST, 44, 44]
        assert facts["operation"][1] == line
        assert facts["path"] == [SIMPLE, "torrentool/bencode.py::Bencode.read_string", TARGET]


@pytest.mark.parametrize(
    ("value", "kind", "offset"),
    [
        ("u:some", "invalid", 0),
        ("e", "unmatched", 0),
        ("4:spame", "unmatched", 6),
        ("i-3e", "scalar", None),
        ("i04e", "scalar", None),
        ("1:e", "scalar", None),
        ("le", "list", 1),
        ("li3ee", "list", 4),
        ("l1:ee", "list", 4),
        ("li3e", "truncated", None),
        ("l4:ee", "truncated", None),
        ("l1:e", "truncated", None),
        ("i3", "truncated", None),
        ("l4spam", "truncated", None),
        ("l" + "1:e" * 100 + "e", "unknown", None),
        ("λ", "unknown", None),
        (None, "unknown", None),
        ("l" + "4" * 20 + ":xe", "unknown", None),
    ],
)
def test_cursor(api, value, kind, offset):
    row = api.methods.scan(value)
    assert (row["kind"], row.get("offset")) == (kind, offset)


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (TEST, "decode = Bencode.read_string", "decode = Bencode.read_string\\ndecode = other"),
        (TEST, "assert decode('4:spam')", "decode = other\\n    assert decode('4:spam')"),
        (TEST, "== 'spam'", "== 'wrong'"),
        (TEST, "decode('l4:spam4:eggse')", "decode(unknown)"),
        (TEST, "decode('l4:spam4:eggse')", "decode('le', byte_keys=names)"),
        (
            TEST,
            "decode = Bencode.read_string",
            "class Custom(Bencode): pass\\ndecode=Custom.read_string",
        ),
        (
            "torrentool/api.py",
            "from .bencode import Bencode",
            "from .bencode import Bencode\\nBencode = fake",
        ),
        ("torrentool/bencode.py", "cls.decode(string,", "Other.decode(string,"),
        ("torrentool/bencode.py", "class Bencode:", "class Bencode(Other):"),
        ("torrentool/bencode.py", "char_sub_idx += 1", "char_sub_idx += 2"),
        ("torrentool/bencode.py", "while encoded:", "while False:"),
        (
            "torrentool/bencode.py",
            "return cls.decode(string,",
            "cls = Other\\n        return cls.decode(string,",
        ),
        ("tests/conftest.py", "import pytest", "import pytest\\ndef pytest_configure(): pass"),
    ],
)
def test_ambiguous_or_incomplete(api, path, old, new):
    rev = sample("bencode")[0].head
    assert old in rev.files[path]
    rev.files[path] = rev.files[path].replace(old, new.replace("\\n", "\n"))
    assert not api.methods.trace(rev, SIMPLE, TARGET)


def test_reusable_classmethod(api):
    rev = AnalysisRequest.model_validate(
        {
            side: {
                "files": {
                    "test_client.py": "from lib import Reader as R\nload = R.read\n"
                    "def test_reads(): assert load('x')\n",
                    "lib.py": "class Reader:\n @classmethod\n"
                    " def read(cls,text):return cls.handle(text)\n"
                    f" @classmethod\n def handle(cls,text):return {v}\n",
                }
            }
            for side, v in zip(("base", "head"), ("text", "len(text)"), strict=True)
        }
    )
    sid = "test_client.py::test_reads"
    for snapshot in (rev.base, rev.head):
        assert api.methods.trace(snapshot, sid, "lib.py::Reader.handle")["input"] == "x"
        snapshot.files["lib.py"] += "\nReader.handle = other\n"
        assert not api.methods.trace(snapshot, sid, "lib.py::Reader.handle")


@pytest.mark.parametrize(
    ("name", "arm", "added", "removed", "keep"),
    [
        ("bencode", "stored", 1, 0, 14),
        ("tokens", "validators", 0, 12, 2),
        ("config", "superclass", 0, 4, 6),
    ],
)
def test_separate_slices(api, name, arm, added, removed, keep):
    pair, capture = sample(name)
    engine = api.Experiment(capture=capture)
    report = engine.analyze(pair)
    engine.validate()
    assert len(engine.added) == added and len(engine.removed) == removed
    assert engine.orders[arm] == engine.orders["combined"]
    assert len(engine.orders[arm]) == keep
    for k in set(engine.orders) - {arm, "combined"}:
        assert engine.orders[k] == engine.parent.orders["combined"]
    for sid in engine.removed:
        assert all(engine.ledger[sid][side]["bypass"] for side in ("before", "after"))
    if arm == "stored":
        assert set(engine.added) == {SIMPLE}
        assert "tests/test_torrent.py::test_bogus" in engine.orders[arm]
        assert next(r for r in report.recommendations if r.symbol == SIMPLE).path_revision == "both"
    if arm == "validators":
        assert set(engine.orders[arm]) == {
            CALLER,
            "tests/test_invalid_tokens.py::test_invalid_tokens",
        }
        assert "InvalidTokens" in engine.ledger[CALLER]["after"]["selected"]
    if arm == "superclass":
        assert all("test_cmdl_" in s for s in engine.removed)
        assert engine.ledger[CONFIG + "missing_toml"]["before"]["config"] == "./tests/missing.toml"
        assert (
            engine.ledger[CONFIG + "parse_args_with_namespace"]["after"]["namespace"] == "namespace"
        )


@pytest.mark.parametrize(
    ("kind", "path", "old", "new"),
    [
        ("config", "tests/test_argparse.py", "parser.extract_args()", "parser.parse_args()"),
        ("config", "tests/test_argparse.py", "import sys", "import sys\nimport plugin"),
        ("config", "tomlparse/argparse.py", "super().parse_args([])", "self.parse_args([])"),
        (
            "config",
            "tests/test_argparse.py",
            "class TestArgparse(unittest.TestCase):",
            "class TestArgparse(unittest.TestCase):\n    def setUp(self): pass",
        ),
        ("tokens", "tests/conftest.py", "@pytest.fixture", "@pytest.fixture(autouse=True)"),
        (
            "tokens",
            "tests/test_key_length.py",
            "import sys",
            "import sys\npytest_plugins = ['plugin']",
        ),
        (
            "tokens",
            "tests/test_key_length.py",
            "result = key_length_test.execute()",
            "result = localizationkit.run_tests(configuration,collection)",
        ),
        (
            "tokens",
            "localizationkit/tests/key_length.py",
            "class KeyLength(LocalizationTestCase):",
            "class KeyLength(InvalidTokens):",
        ),
        (
            "tokens",
            "localizationkit/tests/__init__.py",
            "import localizationkit.tests.key_length",
            "import localizationkit.tests.key_length\nrun_tests()",
        ),
        (
            "tokens",
            "localizationkit/tests/test_case.py",
            "violations = self.run_test()",
            "violations = other.run_test()",
        ),
    ],
)
def test_open_execution_veto(api, kind, path, old, new):
    pair, c = sample(kind)
    snap = pair.head
    assert old in snap.files[path]
    snap.files[path] = snap.files[path].replace(old, new)
    result = api.controls.inspect(snap, c["review_data"]["head"])
    sid = (
        CONFIG + "cmdl_without_args"
        if kind == "config"
        else "tests/test_key_length.py::test_key_length"
    )
    assert not result.get(sid, {}).get("bypass")


def test_blacklist(api):
    pair, c = sample("tokens")
    data = c["review_data"]["base"]
    data["tests/config.toml"] = data["tests/config.toml"].replace(
        "blacklist = []", 'blacklist = ["invalid_tokens"]'
    )
    row = api.controls.inspect(pair.base, data).get(CALLER)
    assert row and "InvalidTokens" not in row["selected"]
    assert not api.controls.inspect(pair.head, {})


@pytest.mark.parametrize(
    ("path", "statement"),
    [
        (TEST, "def side(x=alter()): pass"),
        ("torrentool/__init__.py", "install_patch()"),
        ("torrentool/bencode.py", "@replace\ndef extra(): pass"),
        ("torrentool/api.py", "import unexpected"),
        ("tests/conftest.py", "@pytest.fixture\ndef extra(x=alter()): pass"),
    ],
)
def test_eager_setup(api, path, statement):
    revision = sample("bencode")[0].base
    revision.files[path] += "\n" + statement + "\n"
    assert not api.methods.trace(revision, SIMPLE, TARGET)


def test_cross_revision_closure(api):
    pair, capture = sample("tokens")
    edits = {
        api.controls.TOKENS: ("InvalidTokens", "run_test"),
        "tests/test_invalid_tokens.py": (None, "test_invalid_tokens"),
    }
    assert api.controls.body_edits(pair, edits, capture)
    pair.head.files[api.controls.TOKENS] += "\nimport re\n"
    assert not api.controls.body_edits(pair, edits, capture)
    pair, capture = sample("config")
    capture["review_data"]["head"]["tests/config.toml"] += "\n"
    assert not api.controls.body_edits(
        pair, {api.controls.CONFIG: ("ArgumentParser", "load_toml")}, capture
    )


def test_independent_call_or_drift(api):
    pair, capture = sample("config")
    experiment = api.Experiment(capture=capture)
    experiment.analyze(pair)
    report = experiment.parent.report
    sid = next(iter(experiment.removed))
    record = experiment.ledger[sid]
    edge = next(e for e in report.edges if e.source == sid and e.kind == "call")
    report.edges.append(
        edge.model_copy(update={"target": api.controls.CONFIG + "::ArgumentParser.load_toml"})
    )
    assert not api.independent(report, sid, record)
    report.edges.pop()
    record["before"]["config"] = "changed"
    with pytest.raises(ValueError, match="Receiver proof drift"):
        experiment.validate()


def test_no_suppression_without_capture(api):
    pair, _ = sample("tokens")
    engine = api.Experiment()
    engine.analyze(pair)
    assert not engine.removed
    assert engine.orders["combined"] == engine.parent.orders["combined"]

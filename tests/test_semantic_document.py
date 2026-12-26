import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
SID = "tests/test_ass.py::TestDocument.test_dump_encoding"
TARGET = "ass/document.py::Document.dump_file"


@pytest.fixture
def case(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts.semantic_document import inspect

    raw = json.loads(
        (ROOT / "datasets/receiver-dispatch-v1/screen/recv_document.json").read_bytes()
    )
    return (
        inspect,
        AnalysisRequest.model_validate(raw["inputs"]),
        {k: raw[k] for k in ("revisions", "license", "review_data")},
    )


def test_conditional_writer(case):
    inspect, pair, data = case
    row = inspect(pair, SID, TARGET, data)
    assert row["action"] == "retain"
    for side, line in (("before", 150), ("after", 151)):
        r = row[side]
        assert r["loop"][1] == line and r["fixture"]["bytes"] == 1614
        assert r["factory"] == "ass/document.py::Document.parse_file"
        assert r["conditions"] and r["established"] is False
        assert len(r["decoders"]) == 4
    assert not inspect(pair, SID, TARGET, None)
    data["review_data"]["base"]["tests/test.ass"] = ""
    assert not inspect(pair, SID, TARGET, data)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("utf_8_sig", "ascii"),
        ('open("r"', 'open("rb"'),
        ("import tempfile", "raise OSError()"),
        ("return doc", "return other"),
        ("doc = cls()", "doc = other()"),
        ("parse = parse_file", "parse = other"),
        ("doc.dump_file(f)", "doc = other\n                doc.dump_file(f)"),
    ],
)
def test_unknown_stream_or_receiver(case, old, new):
    inspect, pair, data = case
    for p, t in pair.head.files.items():
        pair.head.files[p] = t.replace(old, new)
    assert not inspect(pair, SID, TARGET, data)

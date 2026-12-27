import copy
import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.demo import demo_request


@pytest.fixture
def tool(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import review_report

    return review_report


def test_review_roundtrip(tool, tmp_path):
    raw = analyze(demo_request()).model_dump(mode="json")
    p = tmp_path / "review.json"
    p.write_text(json.dumps(raw))
    with pytest.raises(ValueError, match="Missing input"):
        tool.validate(tool.read(p))
    actual = tool.review(tool.validate(tool.read(p), demo_request()))
    assert [t["id"] for t in actual["queue"]] == [s["symbol"] for s in raw["recommendations"]]
    sid = actual["queue"][-1]["id"]
    assert tool.review(raw, sid)["queue"][0]["rank"] == len(actual["queue"])
    assert "full suite" in tool.markdown(actual)
    with pytest.raises(ValueError):
        tool.review(raw, "bad")


@pytest.mark.parametrize(
    "field", ["rank", "duplicate-source", "boolean", "path", "extra", "elapsed", "empty"]
)
def test_review_tampering(tool, field):
    data = analyze(demo_request()).model_dump(mode="json")
    r = data["recommendations"][0]
    if field == "rank":
        data["recommendations"].reverse()
    elif field == "duplicate-source":
        data["source_files"].append(copy.deepcopy(data["source_files"][0]))
    elif field == "boolean":
        r["distance"] = True
    elif field == "path":
        r["evidence_path"].pop()
    elif field == "extra":
        data["trusted"] = True
    elif field == "empty":
        data["source_files"] = []
    else:
        data["stats"]["elapsed_ms"] = -3
    with pytest.raises(ValueError):
        tool.validate(data, demo_request())


@pytest.mark.parametrize(
    "raw", [b'{"x":1,"x":2}', b"\xff", b'{"a":NaN}', b"[]", b"[" * 200 + b"]" * 200]
)
def test_input_bounds(tool, tmp_path, raw):
    p = tmp_path / "broken.json"
    p.write_bytes(raw)
    with pytest.raises(ValueError):
        tool.read(p)


def test_symlink_and_size(tool, tmp_path, monkeypatch):
    p = tmp_path / "orig"
    p.write_bytes(b'{"key":12}')
    q = tmp_path / "link"
    q.symlink_to(p)
    with pytest.raises((ValueError, OSError)):
        tool.read(q)
    monkeypatch.setattr(tool, "LIMIT", 4)
    with pytest.raises(ValueError):
        tool.read(p)


@pytest.mark.parametrize(
    "code,status",
    [("unsupported_source", 2), ("too_large", 2), ("unavailable", 3), ("report_too_large", 3)],
)
def test_worker_exit_status(tool, monkeypatch, capsys, code, status):
    async def stop(_):
        raise tool.WorkerError(code, "sensitive untrusted detail")

    monkeypatch.setattr(tool, "rebuild", stop)
    monkeypatch.setattr("sys.argv", ["review", "--demo"])
    with pytest.raises(SystemExit) as failure:
        tool.main()
    assert failure.value.code == status
    assert "sensitive" not in capsys.readouterr().err


def test_mismatched_replay_exit(tool, tmp_path, monkeypatch, capsys):
    data = analyze(demo_request()).model_dump(mode="json")
    data["recommendations"].reverse()
    p = tmp_path / "report.json"
    p.write_text(json.dumps(data))
    monkeypatch.setattr("sys.argv", ["review", "--demo", "--report", str(p)])
    with pytest.raises(SystemExit) as failure:
        tool.main()
    assert failure.value.code == 4
    assert "replay" in capsys.readouterr().err

"""Check the browser boundary on the frozen development captures."""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import export_prism_comparison

    return export_prism_comparison


@pytest.mark.parametrize("key", ["session", "script", "console", "closed-call", "prefix", "table"])
def test_whole_scenario(api, key):
    assert all(api.scenario(key, list(s)) for s in api.CONTRACTS[key])
    for invalid in (["arbitrary"], ["project-script-v1"], ["async-loop-v1", "async-loop-v1"]):
        with pytest.raises(ValueError):
            api.scenario(key, invalid)


def test_bounded_envelope(api):
    with pytest.raises(ValueError):
        api.envelope({}, "all", "5")
    with pytest.raises(ValueError):
        api.envelope({}, "unchanged", "4")
    assert api.envelope({}, "unchanged", "3")["version"] == "prism-comparison-v1"


def test_fixture_integrity(api):
    for k in ("call", "cut"):
        data = json.loads((ROOT / f"web/tests/prism-{k}.json").read_bytes())
        assert data == api.envelope(data["study"], "unchanged", "all")
        assert data["study"]["prior"]["atlas"]["review"] == "draft"


def test_prism_search_stops_are_owned_by_the_complete_case(api):
    case = dict(
        labels={"t_b": "affected", "t_a": "uncertain"},
        unsupported={"t_b": "Unknown receiver"},
        limit=None,
        vetoes={},
    )
    info = api.diagnostics({"unit": case})
    assert info["cases"]["unit"] == [0, 1]
    assert info["messages"] == ["", "Unknown receiver"]
    case["unsupported"]["other"] = "Detached"
    with pytest.raises(ValueError):
        api.diagnostics({"unit": case})


def test_example_notices_match_both_licensed_sources():
    notices = json.loads((ROOT / "web/src/prism-licenses.json").read_bytes())
    assert sorted(notices) == ["horizon_007", "horizon_088"]
    for cid, text in notices.items():
        record = json.loads((ROOT / f"datasets/horizon-v1/screen/{cid}.json").read_bytes())
        for revision in ("base", "head"):
            assert text == record["revisions"][revision]["receipt"]["license"]["text"]

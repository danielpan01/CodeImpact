import json
from copy import deepcopy
from pathlib import Path

import pytest


@pytest.fixture
def audit(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import impact_audit

    return impact_audit


def test_inventory_independently_checks_order_edges_and_pools(audit):
    cases = audit.first()["cases"]
    c = cases["httpx_retry_sleep"]
    arm = audit.result(c, "successor")
    score = audit.verify(c, arm)
    assert len(score["unchanged"]["all"]["unnecessary_picks"]) == 7
    for key in ("direction", "order", "count"):
        altered = deepcopy(c)
        view = audit.result(altered, "successor")
        if key == "direction":
            next(iter(altered["edges"].values()))["source"] = "fake"
        elif key == "order":
            view["pools"]["unchanged"]["all"]["picks"].reverse()
        else:
            view["pools"]["unchanged"]["1"]["unused_slots"] = 1
        with pytest.raises(ValueError):
            audit.verify(altered, view)


def test_layer_rejects_review_label_and_range_drift(audit):
    data = json.loads((audit.DATA / "operations.json").read_bytes())
    for field in ("review", "label", "range"):
        altered = deepcopy(data)
        row = altered["cases"]["aiohttp_methods"][0]
        if field == "review":
            altered["review"] = "approved"
        elif field == "label":
            row["bypass"] += row["reach"]
        else:
            row["base"][1] = 0
        with pytest.raises(ValueError):
            audit.validate_layer(altered, audit.first()["cases"])

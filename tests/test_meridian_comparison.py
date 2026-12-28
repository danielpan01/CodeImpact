"""Integrity of the offline presentation is independent of the report contract."""

from copy import deepcopy
from pathlib import Path

import pytest


@pytest.fixture
def exporter(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import export_meridian_comparison as exporter

    return exporter


def test_bundled_exports(exporter):
    for name in ("recover", "guard"):
        export = exporter.bundled(name)
        assert export["version"] == "meridian-comparison-v1"
        assert export["study"]["candidate"] == "combined"
        assert export["study"]["proofs"]
        changed = deepcopy(export)
        changed["study"]["order"].append("test.py::bogus")
        with pytest.raises(ValueError):
            exporter.authenticate(changed)


def test_unsupported_pool_and_scenario(exporter):
    with pytest.raises(ValueError):
        exporter.envelope({}, "whole", "all")
    with pytest.raises(ValueError):
        exporter.envelope({}, "unchanged", "2")
    with pytest.raises(ValueError):
        exporter.scenario("guard-dominance", ["socket-setup-v1"])
    with pytest.raises(ValueError):
        exporter.scenario("scoped-call", ["unknown-v1"])

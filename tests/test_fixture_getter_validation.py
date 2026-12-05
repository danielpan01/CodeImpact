"""The fixture-first slice must preserve its source labels and first measurement."""

import ast
import json
import shutil
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_fixture_getters")


@pytest.mark.parametrize("name", ["snapshot.json", "labels.json", "first-result.json"])
def test_rejects_changed_pins(gate, tmp_path, name):
    shutil.copytree(gate.DIRECTORY, tmp_path, dirs_exist_ok=True)
    path = tmp_path / name
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="changed"):
        gate.replay(tmp_path)


def test_rejects_wrong_head_span_even_for_valid_id(gate):
    req, inventory, definitions, _, _ = gate.frozen_inputs(gate.DIRECTORY)
    row = definitions["tests/cli/test_venv.py::test_venv_activate"]
    row["spans"]["head"][0] += 1
    with pytest.raises(ValueError, match="Wrong span"):
        gate.validate_labels(req, inventory, definitions)


def test_marked_consumers_request_setup_on_the_shared_project(gate):
    req, _, definitions, _, _ = gate.frozen_inputs(gate.DIRECTORY)
    for snapshot in (req.base, req.head):
        fixture = next(
            fn
            for fn in ast.parse(snapshot.files["src/pdm/pytest.py"]).body
            if isinstance(fn, ast.FunctionDef) and fn.name == "venv_backends"
        )
        uses = [
            node
            for node in ast.walk(fixture)
            if isinstance(node, ast.Attribute) and ast.unparse(node) == "project.project_config"
        ]
        assert len(uses) == 3
        for sid, row in definitions.items():
            if row["group"] != "marked_setup":
                continue
            path, name = sid.split("::")
            fn = next(
                fn
                for fn in ast.parse(snapshot.files[path]).body
                if isinstance(fn, ast.FunctionDef) and fn.name == name
            )
            assert "project" in {arg.arg for arg in fn.args.args}
            assert any(
                isinstance(d, ast.Call)
                and ast.unparse(d.func) == "pytest.mark.usefixtures"
                and any(isinstance(a, ast.Constant) and a.value == "venv_backends" for a in d.args)
                for d in fn.decorator_list
            )


def test_gate_rejects_an_evidence_change_at_constant_selection(gate, monkeypatch):
    result = json.loads((gate.DIRECTORY / "first-result.json").read_bytes())
    witness = next(iter(result["slice_evidence_by_report"].values()))["recommendations"][0]
    witness["score"] += 1
    monkeypatch.setattr(gate, "measure", lambda *args, **kwargs: result)
    with pytest.raises(ValueError, match="outcome or evidence drift"):
        gate.replay()

"""Source-only controls for the fixed-budget mapping branch proof."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

DATA = Path(__file__).parents[1] / "datasets/fixed-budget-settings-v1"
TEST = "test_settings.py"
CREATE = f"{TEST}::test_create"
REWRITE = f"{TEST}::test_rewrite"


def request():
    return AnalysisRequest.model_validate_json((DATA / "snapshot.json").read_bytes())


def checked(pair):
    report = analyze(pair)
    validate_report(pair, report)
    return report, {rec.symbol: rec for rec in report.recommendations}


def test_creation_bypasses_only_changed_seed():
    report, recs = checked(request())
    assert list(recs) == [REWRITE]
    assert any(
        e.source == CREATE
        and e.target == "settings.py::write_settings"
        and e.kind == "call"
        and e.before
        and e.after
        for e in report.edges
    )
    first = json.loads((DATA / "first-result.json").read_text())["witnesses"][REWRITE]
    assert recs[REWRITE].model_dump(mode="json") == {k: v for k, v in first.items() if k != "kind"}


@pytest.mark.parametrize(
    "old,new",
    [
        ("files = {}", "files = obtain_state()"),
        ("files = {}", "files = {}\n    populate(files)"),
        ("files = {}", "files = {}\n    files['settings.ini'] = 'custom'"),
        (
            "write_settings(files)\n    assert",
            "write_settings(files)\n    write_settings(files)\n    assert",
        ),
    ],
)
def test_ambiguous_or_intervening_state(old, new):
    pair = request()
    for side in (pair.base, pair.head):
        side.files[TEST] = side.files[TEST].replace(old, new)
    assert checked(pair)[1][CREATE].reason == "Resolved call path"


@pytest.mark.parametrize("module", [TEST, "settings.py"])
def test_independent_initialization_survives(module):
    pair = request()
    for side, marker in [(pair.base, "old"), (pair.head, "new")]:
        side.files[module] += f"\nMARKER = {marker!r}\n"
    rec = checked(pair)[1][CREATE]
    assert rec.evidence_path[-1] == f"{module}::<module>"
    assert rec.path_revision == "both"
    assert rec.reason == "Conservative module/import dependency"


def test_changed_creation_arm_and_one_sided_proof():
    pair = request()
    pair.head.files["settings.py"] = pair.head.files["settings.py"].replace("mode=default", "new")
    assert checked(pair)[1][CREATE].reason == "Resolved call path"


def test_renamed_present_and_absent_paths():
    pair = request()
    for side in (pair.base, pair.head):
        side.files = {
            path.replace("settings", "catalog"): text.replace("settings", "catalog")
            .replace("files", "entries")
            .replace("entries = {}", "entries = {'other': 'data'}")
            for path, text in side.files.items()
        }
    _, rows = checked(pair)
    assert list(rows) == ["test_catalog.py::test_rewrite"]


def test_one_revision_tests_different_key():
    pair = request()
    pair.head.files["settings.py"] = pair.head.files["settings.py"].replace(
        '"settings.ini" in files', '"other.ini" in files'
    )
    assert checked(pair)[1][CREATE].reason == "Resolved call path"


def test_real_isort_and_authored_budget_replays(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(DATA.parents[1]))
    gate = import_module("scripts.evaluate_settings_budget")
    results = gate.replay(reverse=True)
    assert results["first-result"]["budgets"]["1"]["combined"]["missed_affected"] == [REWRITE]
    assert results["successor"]["budgets"]["1"]["combined"]["picks"] == [REWRITE]


def test_intervening_side_effect_in_writer():
    pair = request()
    for side in (pair.base, pair.head):
        side.files["settings.py"] = side.files["settings.py"].replace(
            "    if ", "    populate(files)\n    if "
        )
    assert checked(pair)[1][CREATE].reason == "Resolved call path"


def test_imported_collection_hook_and_conftest_override():
    pair = request()
    for side in (pair.base, pair.head):
        for name in side.files:
            side.files[name] = side.files[name].replace("write_settings", "setup_function")
    assert checked(pair)[1][CREATE].reason == "Resolved call path"
    pair = request()
    for side in (pair.base, pair.head):
        side.files["conftest.py"] = "def pytest_configure(config):\n    configure_store(config)\n"
    assert checked(pair)[1][CREATE].reason == "Resolved call path"

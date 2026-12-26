"""Authored demonstration and adversarial projection checks. No target execution."""

import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.models import AnalysisRequest, Snapshot
from codeimpact.real_evaluate import canonical_hash

DEMO = Path(__file__).resolve().parents[1] / "web/src/lifecycle-example.json"
TESTS = "tests/test_report.py"
SOURCE = "reports/plugin.py"
FIXTURE = "tests/conftest.py::report_for"
INIT = SOURCE + "::JSONReport.__init__"
HOOK = SOURCE + "::pytest_configure"
PROVIDER = """class JSONReport:
    def __init__(self):
        self.include_logs = False

def pytest_configure(config):
    if config.option.json_report:
        config.report = JSONReport()

def preview(enabled):
    if not enabled:
        return {}
    return JSONReport()
"""
FILES = {
    SOURCE: PROVIDER,
    "tests/conftest.py": """import pytest
from reports.plugin import JSONReport

@pytest.fixture
def report_for():
    def build():
        return JSONReport()
    return build
""",
    TESTS: """from reports import plugin

def test_details(report_for):
    assert report_for().include_logs

def test_defaults():
    assert plugin.JSONReport().include_logs

def test_preview():
    assert plugin.preview(False) == {}

def test_callback(scheduler):
    scheduler.enqueue(plugin.JSONReport)

def test_nested(pytester):
    pytester.runpytest('--json-report')

def test_custom():
    name = 'JSON' + 'Report'
    assert getattr(plugin, name)().include_logs
""",
}


@pytest.fixture(autouse=True)
def add_root(monkeypatch):
    monkeypatch.syspath_prepend(str(DEMO.parents[2]))


def illustration():
    """Ranks and dependencies are deliberately authored, never evaluation results."""
    pair = AnalysisRequest(
        base=Snapshot(files=FILES),
        head=Snapshot(files=FILES | {SOURCE: PROVIDER.replace("False", "True")}),
    )
    index = build_index(pair.head)
    changes = [change.model_dump() for change in analyze(pair).changes]
    details, defaults, preview, callback, nested, custom = [
        TESTS + "::test_" + name
        for name in ("details", "defaults", "preview", "callback", "nested", "custom")
    ]
    labels = dict.fromkeys((details, defaults, nested, custom), "affected") | {
        preview: "unaffected",
        callback: "uncertain",
    }
    orders = dict(
        semantic=[defaults, preview, callback], combined=[details, defaults, nested, callback]
    )
    edges = {}
    witnesses = {}
    module = SOURCE + "::<module>"

    def witness(*path, calls, kind="call"):
        ids = []
        for a, b, line in zip(path[:-1], path[1:], calls, strict=True):
            category = kind if not ids else "call"
            key = hashlib.sha256(json.dumps([a, b, category]).encode()).hexdigest()
            ids.append(key)
            definition = index.ranges[b]
            locations = [[line, line, definition.line, definition.end_line]]
            edges[key] = [a, category, b, locations, locations]
        witnesses[path[0]] = dict(
            symbol=path[0],
            score=40 if kind == "import" else 80,
            distance=len(ids),
            reason={
                "import": "Conservative module/import dependency",
                "fixture": "Resolved fixture dependency",
                "call": "Resolved call path",
            }[kind],
            evidence_path=list(path),
            evidence_edges=ids,
            path_revision="both",
            kind="conservative" if kind == "import" else "resolved",
        )

    witness(details, FIXTURE, INIT, calls=[3, 7], kind="fixture")
    witness(defaults, INIT, calls=[7])
    witness(nested, HOOK, INIT, calls=[16, 7])
    witness(preview, module, calls=[10], kind="import")
    witness(callback, module, calls=[13], kind="import")
    notes = {}

    def note(test, action, kind, reason, *events, contract=None):
        record = dict(action=action, kind=kind, reason=reason, contract=contract)
        if events:
            for side in ("before", "after"):
                steps = [
                    ("test", test, index.nodes[test].line, "Unchanged test definition."),
                    *events,
                    ("operation", INIT, 3, "Edited log setting in the constructor."),
                ]
                record[side] = dict(
                    target=INIT,
                    steps=[
                        dict(
                            kind=tag,
                            symbol=s,
                            site=[
                                s.split("::")[0],
                                line,
                                index.nodes[s].end_line if tag in {"test", "fixture"} else line,
                            ],
                            detail=detail,
                        )
                        for tag, s, line, detail in steps
                    ],
                )
        notes[test] = record

    note(
        details,
        "add",
        "closures",
        "The test invokes the callable supplied by report_for.",
        ("fixture", FIXTURE, 5, "The local conftest provides report_for."),
        ("return", FIXTURE, 8, "Return build without invoking it."),
        ("invoke", details, 4, "Call the returned function with no arguments."),
        ("constructor", FIXTURE, 7, "build constructs a JSONReport instance."),
    )
    notes[details]["features"] = ["closures", "constructor", "fixtures"]
    note(
        preview,
        "remove",
        "inputs",
        "The disabled preview returns before construction.",
        ("argument", preview, 10, "Pass False to preview."),
        ("branch", SOURCE + "::preview", 10, "The first condition accepts False."),
        ("bypass", SOURCE + "::preview", 11, "The empty mapping is returned before allocation."),
    )
    note(
        nested,
        "add",
        "driver",
        "The controller initializes the report when enabled.",
        ("argument", nested, 16, "The nested request includes --json-report."),
        ("driver", nested, 16, "Assume the plugin is installed and active on the controller."),
        ("branch", HOOK, 6, "The reporting option is enabled."),
        ("constructor", HOOK, 7, "The hook constructs the controller report."),
        contract="pytest-json-v1",
    )
    note(
        custom,
        "retain",
        "dependencies",
        "Dynamic getattr prevents binding the constructor.",
    )
    notes[custom]["stops"] = {"before": [TESTS, 20, 20], "after": [TESTS, 20, 20]}
    note(callback, "retain", "dependencies", "Callback delivery depends on the scheduler.")
    common = dict(
        labels=labels,
        direct=[],
        changes=changes,
        repository="example/reports",
        population="illustration",
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        revisions={s: canonical_hash(getattr(pair, s).files) for s in ("base", "head")},
    )
    prior = dict(
        **common,
        orders={"combined": orders["semantic"]},
        witnesses={s: witnesses[s] for s in orders["semantic"]},
        semantic={},
        receiver_witnesses={},
        receiver_edges=edges,
        receiver_withheld={},
        edges=edges,
    )
    return dict(
        **common,
        orders=orders,
        prior=prior,
        lifecycle=notes,
        witnesses={s: witnesses[s] for s in orders["combined"]},
        edges=edges,
        withheld={preview: witnesses[preview]},
    ), pair


def example(case, pair, **kw):
    from scripts import export_lifecycle_comparison as ui

    return ui.compare("Report settings", case, pair, "semantic", "combined", "unchanged", **kw)


def test_example_matches_authored_receipt():
    data = example(*illustration(), budget="all")
    assert data == json.loads(DEMO.read_text())
    assert data["budget_scores"]["candidate"]["all"]["uncertain"] == 1
    assert data["rows"][0]["candidate"]["witness"]["kind"] == "resolved"
    assert data["version"] == "lifecycle-comparison-v1"


def test_reject_detached_lifecycle_facts():
    case, pair = illustration()
    steps = case["lifecycle"][TESTS + "::test_details"]["after"]["steps"]
    changes = [
        (0, {"kind": "fixture"}),
        (1, {"symbol": INIT}),
        (2, {"site": ["tests/conftest.py", 1, 1]}),
        (3, {"kind": "invented"}),
        (4, {"detail": "x" * 2049}),
        (5, {"symbol": FIXTURE}),
        (4, {"site": [SOURCE, 1, 1]}),
        (1, {"extra": "invented"}),
    ]
    for i, delta in changes:
        old = deepcopy(steps[i])
        steps[i].update(delta)
        with pytest.raises(ValueError):
            example(case, pair, budget="all")
        steps[i] = old
    case["lifecycle"][TESTS + "::test_details"].pop("after")
    with pytest.raises(ValueError):
        example(case, pair, budget="all")


def test_reject_archive_and_engine_drift():
    from scripts import export_lifecycle_comparison as ui

    case, pair = illustration()
    for key, value in (
        ("inputs_sha256", "0" * 64),
        ("direct", [TESTS + "::test_preview"]),
        ("labels", {}),
    ):
        with pytest.raises(ValueError):
            example(case | {key: value}, pair, budget="1")
    with pytest.raises(ValueError):
        ui.compare("Example", case, pair, "invalid", "combined", "unchanged", "all")
    for bad in ("pytest-json-v0", None):
        case["lifecycle"][TESTS + "::test_nested"]["contract"] = bad
        with pytest.raises(ValueError):
            example(case, pair, budget="all")


def test_reject_wrong_intermediate_ranges_and_decisions():
    case, pair = illustration()
    sid = TESTS + "::test_details"
    edge = case["edges"][case["witnesses"][sid]["evidence_edges"][0]]
    edge[3][0][-1] -= 1
    with pytest.raises(ValueError):
        example(case, pair, budget="all")
    case, pair = illustration()
    case["lifecycle"][sid]["action"] = "remove"
    with pytest.raises(ValueError):
        example(case, pair, budget="all")


def test_projections_support_ablation_comparisons_without_borrowing_paths():
    from scripts import export_lifecycle_comparison as ui

    case, pair = illustration()
    nested = TESTS + "::test_nested"
    case["orders"]["without_driver"] = [s for s in case["orders"]["combined"] if s != nested]
    data = ui.compare("Reports", case, pair, "without_driver", "combined", "whole_head", "3")
    row = next(r for r in data["rows"] if r["test"] == nested)
    assert row["reference"]["witness"] is None
    assert row["candidate"]["witness"]["symbol"] == nested
    assert nested not in data["lifecycle"]["reference"]
    assert data["lifecycle"]["candidate"][nested]["contract"] == ui.DRIVER


def test_contradictions_against_semantic_predecessor():
    case, pair = illustration()
    case["lifecycle"][TESTS + "::test_details"]["action"] = "upgrade"
    with pytest.raises(ValueError):
        example(case, pair, budget="all")
    case, pair = illustration()
    sid = TESTS + "::test_preview"
    case["withheld"][sid] = case["withheld"][sid] | {"score": 39}
    with pytest.raises(ValueError):
        example(case, pair, budget="all")


def test_verified_materialization_has_fixed_name_size_status_and_checksum(tmp_path, monkeypatch):
    from scripts import export_lifecycle_comparison as ui

    folder = tmp_path / "reports"
    folder.mkdir()
    path = folder / "lifecycle-flow-v1.json"
    doc = dict(review="draft", independent_review="pending", cases={"offer": {"order": []}})

    def write(**extra):
        body = json.dumps(doc | extra).encode()
        path.write_bytes(body)
        return hashlib.sha256(body).hexdigest()

    with pytest.raises(ValueError):
        ui.materialized(tmp_path, "0" * 64)
    expected = write()
    assert ui.materialized(tmp_path, expected) == doc
    other = folder / "different"
    path.rename(other)
    path.symlink_to(other)
    with pytest.raises(ValueError):
        ui.materialized(tmp_path, expected)
    path.unlink()
    drift = write(review="accepted")
    with pytest.raises(ValueError):
        ui.materialized(tmp_path, drift)
    with pytest.raises(ValueError):
        ui.materialized(tmp_path, expected)
    expected = write()
    monkeypatch.setattr(ui, "MAX_REPORT", 1)
    with pytest.raises(ValueError):
        ui.materialized(tmp_path, expected)


def test_reusing_pair_context_requires_unchanged_material_identity():
    from scripts import export_lifecycle_comparison as ui

    case, pair = illustration()
    source = ui.Source(case, pair)

    def project():
        return ui.compare(
            "Reports", case, pair, "semantic", "combined", "whole_head", "3", source=source
        )

    first = project()
    assert first == project()
    pair.head.files[SOURCE] = PROVIDER.replace("False", "None")
    case["inputs_sha256"] = case["prior"]["inputs_sha256"] = canonical_hash(
        pair.model_dump(mode="json")
    )
    case["revisions"]["head"] = canonical_hash(pair.head.files)
    with pytest.raises(ValueError):
        project()


def test_contract_stream_visits_all_verified_cases_once_and_never_opens_an_early_panel(monkeypatch):
    from scripts import check_lifecycle_comparisons as stream

    def item(cid):
        return ((cid, None, object()), {}, {})

    original = dict.fromkeys(f"old_{i}" for i in range(426))
    new = original | {"panel_a": {}, "panel_b": {}}
    monkeypatch.setattr(
        stream.semantic_inputs, "historical", lambda: map(item, list(original)[:408])
    )
    monkeypatch.setattr(
        stream.semantic_inputs, "screened", lambda _: map(item, list(original)[408:])
    )

    def panel():
        raise AssertionError("No sealed observations")

    monkeypatch.setattr(stream, "additional", panel)
    assert len(list(stream.source_pairs(original, False))) == 426
    assert len(list(stream.source_pairs(original, True))) == 426
    monkeypatch.setattr(stream, "additional", lambda: [item("panel_b"), item("panel_a")])
    assert [key for key, _ in stream.source_pairs(new, True)][-2:] == ["panel_b", "panel_a"]
    with pytest.raises(ValueError):
        list(stream.source_pairs(new, False))
    monkeypatch.setattr(stream, "additional", lambda: [item("panel_a"), item("panel_a")])
    with pytest.raises(ValueError):
        list(stream.source_pairs(new, True))


def test_engine_and_mechanisms_must_correspond():
    case, pair = illustration()
    sid = TESTS + "::test_details"
    case["lifecycle"][sid]["kind"] = "imaginary"
    with pytest.raises(ValueError):
        example(case, pair, budget="all")
    for invalid in (["driver"], ["calls", "calls"], ["inferred"]):
        case["lifecycle"][sid].update(kind="closures", features=invalid)
        with pytest.raises(ValueError):
            example(case, pair, budget="all")


def test_example_is_distinct_from_measured_authored_cases():
    data = example(*illustration(), budget="all")
    assert data["population"] == "illustration"
    proof = data["lifecycle"]["candidate"][TESTS + "::test_details"]
    assert proof["features"] == ["closures", "constructor", "fixtures"]


def test_unresolved_locations_are_bilateral_diagnostics_without_paths():
    case, pair = illustration()
    sid = TESTS + "::test_custom"
    stops = case["lifecycle"][sid]["stops"] = {"before": [TESTS, 20, 20], "after": [TESTS, 20, 20]}
    result = example(case, pair, budget="all")
    row = next(r for r in result["rows"] if r["test"] == sid)
    assert row["candidate"]["witness"] is None
    assert sid not in result["lifecycle"]["candidate"]
    assert row["candidate"]["decision"]["operations"]["base"] == {
        "unsupported_step": stops["before"]
    }
    stops["before"][1] = 99
    with pytest.raises(ValueError):
        example(case, pair, budget="all")
    del stops["before"]
    with pytest.raises(ValueError):
        example(case, pair, budget="all")


def test_reactivated_fallback_needs_original_witness_and_locations():
    from scripts import export_lifecycle_comparison as ui

    case, pair = illustration()
    sid = TESTS + "::test_preview"
    prior = case["prior"]
    old = prior["witnesses"].pop(sid)
    prior["withheld"] = {sid: deepcopy(old)}
    prior["receiver_witnesses"][sid] = deepcopy(old)
    prior["semantic"][sid] = dict(
        action="remove", kind="isolation", reason="Assumed isolated.", after={"requested": []}
    )
    prior["orders"]["combined"].remove(sid)
    case["orders"]["combined"].append(sid)
    case["orders"]["driver"] = [
        s for s in case["orders"]["combined"] if s != TESTS + "::test_details"
    ]
    case["orders"]["source"] = [
        s for s in case["orders"]["combined"] if s != TESTS + "::test_nested"
    ]
    case["witnesses"][sid] = case["withheld"].pop(sid)
    case["lifecycle"][sid] = dict(
        action="retain", kind="fields", reason="Missing eager annotation proof.", contract=None
    )
    prior["receiver_edges"] = deepcopy(prior["edges"])

    def project(arm):
        report = ui.compare("Reports", case, pair, "semantic", arm, "unchanged", "all")
        return next(r for r in report["rows"] if r["test"] == sid)

    for arm in ("source", "driver", "combined"):
        row = project(arm)
        assert row["reference"]["withheld"] == row["candidate"]["witness"] == old
        assert row["candidate"]["decision"]["kind"] == "restored"
    prior["receiver_edges"][old["evidence_edges"][0]][3][0][0] -= 1
    with pytest.raises(ValueError):
        project("driver")


def test_driver_contract_cannot_be_used_for_a_removal():
    case, pair = illustration()
    sid = TESTS + "::test_preview"
    note = case["lifecycle"][sid]
    note.update(kind="driver", contract="pytest-json-v1")
    for side in ("before", "after"):
        note[side]["steps"][1]["kind"] = "driver"
    with pytest.raises(ValueError):
        example(case, pair, budget="all")

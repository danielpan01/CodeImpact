"""Complete revision-local paths from a marked test to a cold cached-property getter."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

FILES = json.loads((Path(__file__).parent / "fixtures/fixture-receivers.json").read_bytes())[
    "base"
]["files"]
MODEL, PLUGIN, MARK = (FILES[k] for k in ("pigment.py", "brushes.py", "tests/test_palette.py"))
TEST = "tests/test_palette.py::test_canvas"
SETUP = "brushes.py::prepare"
PROVIDER = "brushes.py::tin"
GETTER = "pigment.py::Swatch.shade"


def run(base=None, head=None):
    files = FILES | (base or {})
    updated = {**files, "pigment.py": files["pigment.py"].replace("return 1", "return 2")}
    request = AnalysisRequest.model_validate(
        {"base": {"files": files}, "head": {"files": updated | (head or {})}}
    )
    report = analyze(request)
    validate_report(request, report)
    return report


def reads(report):
    return [edge for edge in report.edges if (edge.source, edge.target) == (SETUP, GETTER)]


def test_fresh_provider_supplies_cold_getter_to_marked_setup():
    report = run()
    assert any(e.source == TEST and e.target == SETUP and e.kind == "fixture" for e in report.edges)
    (edge,) = reads(report)
    assert (edge.kind, edge.revision) == ("call", "both")
    for site in [*edge.before, *edge.after]:
        assert (site.location.path, site.location.line, site.location.end_line) == (
            "brushes.py",
            10,
            10,
        )
        assert (site.target_location.path, site.target_location.line) == ("pigment.py", 3)
        assert PROVIDER in site.text
    (injection,) = [e for e in report.edges if e.source == SETUP and e.target == PROVIDER]
    assert (injection.kind, injection.revision) == ("fixture", "both")
    for site in [*injection.before, *injection.after]:
        assert (site.location.line, site.target_location.line) == (9, 4)
    (rec,) = report.recommendations
    assert (rec.evidence_path, rec.reason, rec.path_revision) == (
        [TEST, SETUP, GETTER],
        "Resolved fixture dependency",
        "both",
    )
    assert rec.evidence_edges[-1] == edge.id


@pytest.mark.parametrize(
    "changes",
    [
        {
            "tests/conftest.py": FILES["tests/conftest.py"]
            + "import pytest\n@pytest.fixture\ndef tin(): return other()"
        },
        {"tests/test_palette.py": MARK + "@pytest.fixture(name='tin')\ndef shadow(): pass"},
        {"brushes.py": PLUGIN.replace("return Swatch()", "return factory()")},
        {"brushes.py": PLUGIN.replace("return Swatch()", "return Swatch() if mode else other()")},
        {
            "brushes.py": PLUGIN.replace(
                "return Swatch()", "obj = Swatch()\n    obj.shade\n    return obj"
            )
        },
        {"brushes.py": PLUGIN.replace("return tin.shade", "warm(tin)\n    return tin.shade")},
        {
            "brushes.py": PLUGIN.replace(
                "@pytest.fixture\ndef tin", "@pytest.fixture(scope='module')\ndef tin"
            )
        },
        {"pigment.py": MODEL + "Swatch.shade = replacement\n"},
        {
            "pigment.py": MODEL.replace(
                "    @cached_property",
                "    def __init__(self): self.shade = 3\n    @cached_property",
            )
        },
        {"tests/brushes.py": "import pytest\n@pytest.fixture\ndef tin(): return other()"},
        {"tests/pigment.py": "class Swatch: pass"},
        {"functools.py": "from elsewhere import cached_property"},
        {"tests/test_palette.py": MARK.replace("'prepare'", "'other', 'prepare'")},
    ],
)
def test_unproved_receiver_or_cache_retains_no_resolved_getter_path(changes):
    report = run(changes)
    assert not reads(report)
    assert all(r.evidence_path != [TEST, SETUP, GETTER] for r in report.recommendations)


@pytest.mark.parametrize("revision", ["before", "after"])
def test_receiver_resolution_is_revision_specific(revision):
    ambiguous = {"brushes.py": PLUGIN.replace("return Swatch()", "return factory()")}
    report = run(head=ambiguous) if revision == "before" else run(ambiguous, {"brushes.py": PLUGIN})
    (edge,) = reads(report)
    assert edge.revision == revision
    (rec,) = [r for r in report.recommendations if r.symbol == TEST]
    assert rec.path_revision == revision and rec.evidence_path == [TEST, SETUP, GETTER]


def test_request_and_cold_provider_cannot_be_joined_across_revisions():
    report = run(
        {"tests/conftest.py": ""},
        {
            "tests/conftest.py": FILES["tests/conftest.py"],
            "brushes.py": PLUGIN.replace("return Swatch()", "return factory()"),
        },
    )
    assert not reads(report)
    assert all(r.evidence_path != [TEST, SETUP, GETTER] for r in report.recommendations)


def test_competing_consumer_cannot_supply_provider_evidence():
    report = run(
        {
            "tests/nested/test_palette_copy.py": MARK,
            "tests/nested/conftest.py": (
                "import pytest\n@pytest.fixture\ndef tin(): return replacement()"
            ),
        }
    )
    assert not reads(report)


def test_direct_change_preserves_precedence():
    report = run(head={"tests/test_palette.py": MARK.replace("pass", "assert True")})
    (read,) = reads(report)
    assert read.revision == "both"
    (rec,) = [r for r in report.recommendations if r.symbol == TEST]
    assert rec.reason == "Test itself changed" and rec.evidence_path == [TEST]


def test_pinned_receiver_delta_separates_authored_and_pdm_results(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    gate = import_module("scripts.evaluate_fixture_receivers")
    result = gate.replay()
    real = result["pdm"]
    assert real["candidate_report_sha256"] == real["previous_report_sha256"]
    assert all(
        not rows for name in ("edge_delta", "recommendation_delta") for rows in real[name].values()
    )
    assert len(real["marked_setup"]) == 6
    assert all(
        row == {"getter_witness": False, "other_endpoint": None}
        for row in real["marked_setup"].values()
    )
    (added,) = result["synthetic"]["recommendation_delta"]["added"]
    assert (added["symbol"], added["path_revision"], added["evidence_path"]) == (
        TEST,
        "both",
        [TEST, SETUP, GETTER],
    )
    result["synthetic"]["edge_delta"]["added"][0]["after"] = []
    monkeypatch.setattr(gate, "measure", lambda **kwargs: result)
    with pytest.raises(ValueError, match="evidence or outcome drift"):
        gate.replay()


def test_packaged_provider_and_getter_keep_their_qualified_source_locations():
    files = {
        "checks/conftest.py": "pytest_plugins = ['palette.pytest']",
        "checks/test_palette.py": MARK,
        "src/palette/__init__.py": "",
        "src/palette/pigment.py": MODEL,
        "src/palette/pytest.py": PLUGIN.replace("from pigment", "from palette.pigment"),
    }
    request = AnalysisRequest.model_validate(
        {
            "base": {"files": files},
            "head": {
                "files": {**files, "src/palette/pigment.py": MODEL.replace("return 1", "return 2")}
            },
        }
    )
    report = analyze(request)
    validate_report(request, report)
    (rec,) = report.recommendations
    assert rec.evidence_path == [
        "checks/test_palette.py::test_canvas",
        "src/palette/pytest.py::prepare",
        "src/palette/pigment.py::Swatch.shade",
    ]

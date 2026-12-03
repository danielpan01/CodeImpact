"""Verify v6 freeze, provenance, label and report integrity offline."""

import copy
import json
from pathlib import Path
from shutil import copytree

import pytest

from codeimpact import v6_evaluate as v6
from codeimpact import v6_suite as suite
from codeimpact.fresh_evaluate import file_hash

XML_CASE = "cases/xmltodict_doctype.json"


@pytest.fixture
def dataset(tmp_path):
    return copytree(v6.DIRECTORY, tmp_path / "real-v6")


@pytest.fixture(scope="module")
def report():
    return v6.collect(v6.DIRECTORY)


def load(path: Path):
    return json.loads(path.read_bytes())


def save(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def rehash_input(dataset: Path, name: str) -> None:
    manifest = load(dataset / v6.FREEZE)
    manifest["files_sha256"][name] = file_hash(dataset / name)
    save(dataset / v6.FREEZE, manifest)


@pytest.fixture
def verified_reference(report, monkeypatch):
    monkeypatch.setattr(v6, "collect", lambda _: copy.deepcopy(report))
    return v6.evaluate_v6(v6.DIRECTORY)


@pytest.mark.parametrize("change", ["missing", "reordered"])
def test_v6_suite_requires_profiles_in_receipt_order(change, monkeypatch, tmp_path, capsys):
    profiles = suite.SUCCESSORS
    altered = profiles[:-1] if change == "missing" else (profiles[1], profiles[0], *profiles[2:])
    monkeypatch.setattr(suite, "SUCCESSORS", altered)
    monkeypatch.setattr(v6, "evaluate_v6", lambda _: pytest.fail("unexpected analysis"))

    assert suite.main(["--output-dir", str(tmp_path)]) == 2
    assert "V6 suite profile inventory or order differs" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_v6_suite_rejects_tampered_receipt(verified_reference, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(v6, "evaluate_v6", lambda _: verified_reference)
    project = tmp_path / "project"
    monkeypatch.setattr(suite.xml_declaration_evaluate, "PROJECT", project)
    receipt_path = Path("datasets/real-v6-successors/xml-declaration-v1.json")
    receipt = load(receipt_path)
    receipt["preservation_sha256"] = "0" * 64
    tampered = project / receipt_path
    tampered.parent.mkdir(parents=True)
    save(tampered, receipt)
    transition_path = Path("benchmarks/xml-declaration-v1-preservation.json")
    transition = project / transition_path
    transition.parent.mkdir(parents=True)
    transition.write_bytes(transition_path.read_bytes())

    output_dir = tmp_path / "reports"
    assert suite.main(["--output-dir", str(output_dir)]) == 2
    assert "xml-declaration-v1 preservation receipt changed" in capsys.readouterr().err
    assert {path.name for path in output_dir.iterdir()} == {v6.OUTPUT.name}


def test_v6_suite_rejects_predecessor_drift(verified_reference, monkeypatch, tmp_path, capsys):
    verified_reference["summary"]["selected_count"] += 1
    monkeypatch.setattr(v6, "evaluate_v6", lambda _: verified_reference)
    monkeypatch.setattr(
        suite.xml_declaration_evaluate,
        "collect",
        lambda *args, **kwargs: pytest.fail("unexpected analysis"),
    )

    assert suite.main(["--output-dir", str(tmp_path)]) == 2
    assert "xml-declaration-v1 predecessor replay differs" in capsys.readouterr().err
    assert {path.name for path in tmp_path.iterdir()} == {v6.OUTPUT.name}


@pytest.mark.parametrize(
    ("module", "replay", "message"),
    [
        (suite.token_roundtrip_evaluate, suite.roundtrip_report, "Roundtrip audit changed"),
        (suite.dotenv_values_evaluate, suite.dotenv_values_report, "Dotenv values audit changed"),
    ],
)
def test_v6_suite_rejects_tampered_audits(module, replay, message, monkeypatch, tmp_path):
    original = Path(module.AUDIT)
    tampered = tmp_path / original
    tampered.parent.mkdir(parents=True)
    tampered.write_bytes(original.read_bytes() + b"\n")
    monkeypatch.setattr(suite.preservation, "PROJECT", tmp_path)

    with pytest.raises(ValueError, match=message):
        replay({})


def test_v6_suite_rejects_roundtrip_evidence_drift():
    previous = {"evaluation": {"cases": [], "regressions": []}}
    with pytest.raises(ValueError, match="Roundtrip predecessor report changed"):
        suite.roundtrip_report(previous)


def test_v6_suite_rejects_failed_dotenv_production_evidence(monkeypatch):
    dotenv = suite.dotenv_values_evaluate
    audit = load(Path(dotenv.AUDIT))
    case = load(v6.DIRECTORY / "cases" / f"{audit['case']}.json")
    previous = {"evaluation": {"cases": [{"case": case}], "regressions": []}}
    monkeypatch.setattr(suite, "file_digest", lambda _: audit["predecessor_report_sha256"])
    requests = []

    def production_paths(request):
        requests.append(request.model_dump())
        return {sid: ["unexpected path"] for sid in audit["candidates"]}

    monkeypatch.setattr(dotenv, "production_paths", production_paths)
    with pytest.raises(ValueError, match="Dotenv values production-only evidence changed"):
        suite.dotenv_values_report(previous)
    assert requests == [case["request"]]


def test_v6_suite_reuses_verified_predecessors_and_isolates_mutation(monkeypatch):
    analyzed = []
    audits = []

    def measurement(name):
        analyzed.append(name)
        return {"name": name, "evaluation": {"regressions": [], "cases": [{"path": ["original"]}]}}

    def successor(_directory, previous, receipt, _mode, _title, **_options):
        assert previous["name"] == analyzed[-1]
        assert previous["evaluation"] == {"regressions": [], "cases": [{"path": ["original"]}]}
        return measurement(receipt.name)

    def roundtrip(previous):
        assert previous["name"] == "token-curly-escape-v1"
        assert not previous["evaluation"]["regressions"]
        audits.append("roundtrip")
        return {**previous, "roundtrip_audit": {"path": ["original audit"]}}

    def dotenv_values(previous):
        assert previous["roundtrip_audit"] == {"path": ["original audit"]}
        assert not previous["evaluation"]["regressions"]
        audits.append("dotenv")
        return {**previous, "dotenv_values_audit": {}}

    monkeypatch.setattr(v6, "evaluate_v6", lambda _: measurement("reference"))
    monkeypatch.setattr(suite.xml_declaration_evaluate, "measure_xml", successor)
    monkeypatch.setattr(suite, "roundtrip_report", roundtrip)
    monkeypatch.setattr(suite, "dotenv_values_report", dotenv_values)
    outputs = []
    for output, report in suite.evaluate_suite(v6.DIRECTORY):
        outputs.append(output)
        report["evaluation"]["cases"][0]["path"].clear()
        report["evaluation"]["regressions"].append("consumer mutation")
        if "roundtrip_audit" in report:
            report["roundtrip_audit"]["path"].clear()

    assert len(outputs) == len(set(outputs)) == 22
    assert outputs == [
        v6.OUTPUT,
        *(p.standalone.OUTPUT for p in suite.SUCCESSORS),
        suite.token_roundtrip_evaluate.OUTPUT,
        suite.dotenv_values_evaluate.OUTPUT,
    ]
    assert analyzed == ["reference", *(p.standalone.NAME for p in suite.SUCCESSORS)]
    assert audits == ["roundtrip", "dotenv"]


def test_v6_replays_frozen_measurement(report, monkeypatch):
    monkeypatch.setattr(v6, "collect", lambda _: copy.deepcopy(report))
    replay = v6.evaluate_v6(v6.DIRECTORY)
    assert not replay["evaluation"]["regressions"]
    assert replay["independent_review"] == "pending"
    assert replay["summary"]["test_count"] == 399
    assert replay["summary"]["outside_discovery_count"] == 0
    assert len(replay["repositories"]) == 3
    assert replay["first_regressions"]


def test_v6_declines_an_unexpected_dataset_file(dataset):
    (dataset / "unreviewed.json").write_text("{}\n")
    with pytest.raises(ValueError, match="Unexpected or missing v6 files"):
        v6.validate_frozen(dataset)


def test_v6_freeze_detects_edited_snapshot(dataset):
    path = dataset / XML_CASE
    item = load(path)
    item["request"]["head"]["files"]["xmltodict.py"] += "\n"
    save(path, item)
    with pytest.raises(ValueError, match="V6 frozen input changed"):
        v6.validate_frozen(dataset)


def test_v6_provenance_detects_an_incomplete_snapshot(dataset):
    path = dataset / XML_CASE
    item = load(path)
    del item["request"]["head"]["files"]["xmltodict.py"]
    save(path, item)
    with pytest.raises(ValueError, match="complete supported Python tree"):
        v6.collect(dataset)


@pytest.mark.parametrize("mutation", ["missing", "overlapping"])
def test_v6_refuses_incomplete_or_overlapping_labels(dataset, mutation):
    path = dataset / XML_CASE
    item = load(path)
    sid = next(iter(item["expected_affected"]))
    if mutation == "missing":
        del item["expected_affected"][sid]
    else:
        item["expected_unaffected"][sid] = "Overlapping draft label"
    save(path, item)
    with pytest.raises(ValueError, match="Every head test needs|labels must be disjoint"):
        v6.collect(dataset)


def test_v6_engine_digest_is_verified(dataset):
    path = dataset / "analyzer.json"
    reference = load(path)
    reference["sources_sha256"]["src/codeimpact/analyzer.py"] = "0" * 64
    save(path, reference)
    rehash_input(dataset, "analyzer.json")
    with pytest.raises(ValueError, match="V6 reference source changed"):
        v6.validate_frozen(dataset)


def test_v6_exclusion_ledger_must_match_selection(dataset):
    path = dataset / "candidates.json"
    receipt = load(path)
    receipt["repositories"][0]["commits"][0]["reason"] = "Changed exclusion"
    save(path, receipt)
    rehash_input(dataset, "candidates.json")
    with pytest.raises(ValueError, match="V6 candidate decisions differ"):
        v6.validate_frozen(dataset)


def test_v6_first_run_receipt_is_pinned(dataset):
    path = dataset / v6.FIRST
    receipt = load(path)
    receipt["initial_regressions"] = []
    save(path, receipt)
    with pytest.raises(ValueError, match="V6 first run changed"):
        v6.evaluate_v6(dataset)


def test_v6_gate_detects_evidence_drift(report, monkeypatch):
    changed = copy.deepcopy(report)
    item = changed["evaluation"]["cases"][0]["analysis"]
    recommendation = next(row for row in item["recommendations"] if row["evidence_edges"])
    edge = next(edge for edge in item["edges"] if edge["id"] == recommendation["evidence_edges"][0])
    entry = (edge["before"] + edge["after"])[0]
    entry["text"] += " Changed evidence"
    monkeypatch.setattr(v6, "collect", lambda _: changed)
    replay = v6.evaluate_v6(v6.DIRECTORY)
    assert replay["evaluation"]["regressions"] == [
        "V6 report differs from the frozen first measurement"
    ]


def test_v6_gate_detects_changed_discrepancies(dataset, report, monkeypatch):
    path = dataset / v6.BASELINE
    baseline = load(path)
    baseline["expected"]["xmltodict_doctype"]["false_positives"].pop()
    save(path, baseline)
    monkeypatch.setattr(v6, "collect", lambda _: copy.deepcopy(report))
    replay = v6.evaluate_v6(dataset)
    assert replay["evaluation"]["regressions"] == [
        "V6 discrepancies differ from the recorded baseline"
    ]


def test_xml_successor_preserves_affected_uncertain_edges_and_other_cases():
    from codeimpact.xml_declaration_evaluate import evaluate_xml_declaration

    before = v6.evaluate_v6(v6.DIRECTORY)
    after = evaluate_xml_declaration(v6.DIRECTORY)
    assert not after["evaluation"]["regressions"]
    assert after["discovery"] == before["discovery"]
    assert after["summary"]["selected_count"] == 227
    assert after["summary"]["metrics"]["counts"] == {
        "tp": 27,
        "fn": 0,
        "fp": 196,
        "tn": 164,
        "unclassified_recommendations": 4,
    }
    for old, new in zip(before["evaluation"]["cases"], after["evaluation"]["cases"], strict=True):
        key = old["case"]["id"]
        delta = after["delta"][key]
        assert not delta["added"] and not delta["changed"]
        if key.startswith("xmltodict_"):
            assert old["analysis"]["edges"] == new["analysis"]["edges"]
            assert len(delta["removed"]) == 6
            assert set(delta["removed"]) <= set(old["case"]["expected_unaffected"])
        else:
            assert new == old


def test_xml_formatting_successor_prunes_only_the_proved_calls():
    from codeimpact.xml_declaration_evaluate import evaluate_xml_declaration
    from codeimpact.xml_formatting_evaluate import evaluate_xml_formatting

    before = evaluate_xml_declaration(v6.DIRECTORY)
    after = evaluate_xml_formatting(v6.DIRECTORY)
    assert not before["evaluation"]["regressions"]
    assert not after["evaluation"]["regressions"]
    assert after["discovery"] == before["discovery"]
    assert after["summary"]["selected_count"] == 221
    assert after["summary"]["metrics"]["counts"] == {
        "tp": 27,
        "fn": 0,
        "fp": 190,
        "tn": 170,
        "unclassified_recommendations": 4,
    }
    expected = {
        f"tests/test_xmltodict.py::{name}"
        for name in ("test_force_cdata", "test_minimal", "test_skip_attrib")
    }
    for old, new in zip(before["evaluation"]["cases"], after["evaluation"]["cases"], strict=True):
        key = old["case"]["id"]
        delta = after["delta"][key]
        assert not delta["added"] and not delta["changed"]
        if key.startswith("xmltodict_"):
            assert old["analysis"]["edges"] == new["analysis"]["edges"]
            assert set(delta["removed"]) == expected
            assert set(delta["removed"]) <= set(old["case"]["expected_unaffected"])
        else:
            assert new == old


@pytest.mark.parametrize("case_id", ("xmltodict_doctype", "xmltodict_entity_policy"))
def test_pinned_attr_prefix_call_only_changes_local_keys(case_id):
    from codeimpact.analyzer import analyze
    from codeimpact.corpus import CorpusCase
    from codeimpact.evaluate import validate_report

    case = CorpusCase.model_validate(load(v6.DIRECTORY / "cases" / f"{case_id}.json"))
    report = analyze(case.request)
    validate_report(case.request, report)
    test = "tests/test_xmltodict.py::test_custom_attrib"
    assert test not in {r.symbol for r in report.recommendations}
    edge = next(
        e
        for e in report.edges
        if e.source == test and e.target == "xmltodict.py::parse" and e.kind == "call"
    )
    assert [site.location.line for site in edge.before] == [114]
    assert [site.location.line for site in edge.after] == [114]


def test_xml_attr_prefix_successor_changes_only_the_proved_recommendations():
    from codeimpact.xml_attr_prefix_evaluate import evaluate_xml_attr_prefix
    from codeimpact.xml_formatting_evaluate import evaluate_xml_formatting

    before = evaluate_xml_formatting(v6.DIRECTORY)
    after = evaluate_xml_attr_prefix(v6.DIRECTORY)
    assert not before["evaluation"]["regressions"]
    assert not after["evaluation"]["regressions"]
    assert after["discovery"] == before["discovery"]
    assert after["summary"]["selected_count"] == 219
    assert after["summary"]["metrics"]["counts"] == {
        "tp": 27,
        "fn": 0,
        "fp": 188,
        "tn": 172,
        "unclassified_recommendations": 4,
    }
    test = "tests/test_xmltodict.py::test_custom_attrib"
    for old, new in zip(before["evaluation"]["cases"], after["evaluation"]["cases"], strict=True):
        key = old["case"]["id"]
        delta = after["delta"][key]
        assert not delta["added"] and not delta["changed"]
        if key.startswith("xmltodict_"):
            assert old["analysis"]["edges"] == new["analysis"]["edges"]
            assert delta["removed"] == [test]
            assert test in old["case"]["expected_unaffected"]
        else:
            assert new == old


@pytest.mark.parametrize("case_id", ("xmltodict_doctype", "xmltodict_entity_policy"))
@pytest.mark.parametrize(
    ("test_name", "call_lines"),
    [("test_custom_cdata", [98]), ("test_semi_structured", [122, 123])],
)
def test_pinned_text_formatting_only_changes_local_output(case_id, test_name, call_lines):
    from codeimpact.analyzer import analyze
    from codeimpact.corpus import CorpusCase
    from codeimpact.evaluate import validate_report

    case = CorpusCase.model_validate(load(v6.DIRECTORY / "cases" / f"{case_id}.json"))
    report = analyze(case.request)
    validate_report(case.request, report)
    test = f"tests/test_xmltodict.py::{test_name}"
    assert test not in {r.symbol for r in report.recommendations}
    edge = next(
        e
        for e in report.edges
        if e.source == test and e.target == "xmltodict.py::parse" and e.kind == "call"
    )
    assert [site.location.line for site in edge.before] == call_lines
    assert [site.location.line for site in edge.after] == call_lines


@pytest.fixture(scope="module")
def text_formatting_sources():
    request = load(v6.DIRECTORY / XML_CASE)["request"]
    return tuple(request[side]["files"]["xmltodict.py"] for side in ("base", "head"))


def analyze_text_formatting(sources, body, *, after_body=None, independent=False):
    from codeimpact.analyzer import analyze
    from codeimpact.evaluate import validate_report
    from codeimpact.models import AnalysisRequest, Snapshot

    def snapshot(source, test_body, revision):
        files = {
            "xmltodict.py": source,
            "test_text.py": "from xmltodict import parse\n" + test_body,
        }
        if independent:
            files["other.py"] = f"def changed(): return {revision}\n"
        return Snapshot(files=files)

    request = AnalysisRequest(
        base=snapshot(sources[0], body, 0),
        head=snapshot(sources[1], after_body if after_body is not None else body, 1),
    )
    report = analyze(request)
    validate_report(request, report)
    return report


TEXT_CALL = 'parse("<a>abc<b/>def</a>", cdata_separator="\\n")'
KEY_CALL = 'parse("<a>data</a>", force_cdata=True, cdata_key="_CDATA_")'


@pytest.mark.parametrize(
    "call",
    [
        'parse("<a>data</a>", force_cdata=True, cdata_key=key)',
        'parse("<a>data</a>", force_cdata=callback, cdata_key="_CDATA_")',
        'parse("<a>data</a>", cdata_key="_CDATA_")',
        'parse("<a>data</a>", force_cdata=True, cdata_key="other")',
        'parse("<a>data</a>", cdata_separator=separator)',
        'parse("<a>data</a>", cdata_separator=" ")',
        'parse("<a>data</a>", **{"cdata_separator": "\\n"})',
        'parse("<a>data</a>", force_cdata=True, **{"cdata_key": "_CDATA_"})',
        'parse("<a>data</a>", cdata_separator="\\n", expat=custom)',
        'parse("<a>data</a>", cdata_separator="\\n", postprocessor=callback)',
        'parse("<a>data</a>", cdata_separator="\\n", item_callback=callback)',
        'parse("<a>data</a>", cdata_separator="\\n", dict_constructor=dict)',
        'parse(source, cdata_separator="\\n")',
        'parse("<a>data</a>", cdata_separator="\\n", process_comments=True)',
        'parse("<a>data</a>", cdata_separator="\\n", force_cdata=True)',
    ],
)
def test_text_formatting_retains_unproved_arguments(text_formatting_sources, call):
    report = analyze_text_formatting(text_formatting_sources, f"def test_keep(): {call}\n")
    assert [r.symbol for r in report.recommendations] == ["test_text.py::test_keep"]
    assert report.recommendations[0].path_revision == "both"


@pytest.mark.parametrize("proved_call", (TEXT_CALL, KEY_CALL))
@pytest.mark.parametrize("unproved_first", (False, True))
def test_text_formatting_requires_every_call(text_formatting_sources, proved_call, unproved_first):
    calls = [proved_call, 'parse(source, cdata_separator="\\n")']
    if unproved_first:
        calls.reverse()
    body = "def test_keep():\n" + "".join(f"    {call}\n" for call in calls)
    report = analyze_text_formatting(text_formatting_sources, body)
    assert [r.symbol for r in report.recommendations] == ["test_text.py::test_keep"]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("dict_constructor=dict", "dict_constructor=list"),
        ("self.data.append(data)", "self.data.append(self)"),
        ("self.data.append(data)", "self.data.append(self.cdata_separator)"),
        ("self.data.append(data)", "self.data.append(data); self.cdata_key = '#text'"),
        (
            "self.data.append(data)",
            "self.data.append(data); self.__class__.push_data = self._attrs_to_dict",
        ),
        (
            "self.push_data(item, self.cdata_key, data)",
            "self.push_data(item, data, self.cdata_key)",
        ),
        ("value = item[key]", "value = item[data]"),
    ],
)
def test_text_formatting_requires_local_handler_state(text_formatting_sources, old, new):
    assert all(old in source for source in text_formatting_sources)
    sources = tuple(source.replace(old, new) for source in text_formatting_sources)
    report = analyze_text_formatting(sources, f"def test_keep(): {KEY_CALL}\n")
    assert [r.symbol for r in report.recommendations] == ["test_text.py::test_keep"]


@pytest.mark.parametrize("side", (0, 1))
def test_text_formatting_keeps_evidence_when_only_one_revision_proves_it(
    text_formatting_sources, side
):
    sources = list(text_formatting_sources)
    sources[side] = sources[side].replace(
        "self.cdata_separator.join(self.data)", "''.join(self.data)"
    )
    report = analyze_text_formatting(sources, f"def test_keep(): {TEXT_CALL}\n")
    assert report.recommendations[0].evidence_path == [
        "test_text.py::test_keep",
        "xmltodict.py::parse",
    ]
    assert report.recommendations[0].path_revision == "both"


def test_text_formatting_keeps_direct_changed_test(text_formatting_sources):
    test = f"def test_keep():\n    {TEXT_CALL}\n"
    report = analyze_text_formatting(
        text_formatting_sources, test, after_body=test + "    assert True\n"
    )
    assert [r.reason for r in report.recommendations] == ["Test itself changed"]


def test_text_formatting_keeps_independent_evidence(text_formatting_sources):
    test = f"from other import changed\ndef test_keep():\n    {KEY_CALL}\n    return changed()\n"
    report = analyze_text_formatting(text_formatting_sources, test, independent=True)
    assert report.recommendations[0].evidence_path == [
        "test_text.py::test_keep",
        "other.py::changed",
    ]


def test_xml_text_formatting_successor_changes_only_the_proved_recommendations():
    from codeimpact.xml_attr_prefix_evaluate import evaluate_xml_attr_prefix
    from codeimpact.xml_text_formatting_evaluate import evaluate_xml_text_formatting

    before = evaluate_xml_attr_prefix(v6.DIRECTORY)
    after = evaluate_xml_text_formatting(v6.DIRECTORY)
    assert not before["evaluation"]["regressions"]
    assert not after["evaluation"]["regressions"]
    assert after["discovery"] == before["discovery"]
    assert after["summary"]["selected_count"] == 215
    assert after["summary"]["metrics"]["counts"] == {
        "tp": 27,
        "fn": 0,
        "fp": 184,
        "tn": 176,
        "unclassified_recommendations": 4,
    }
    removed = [
        "tests/test_xmltodict.py::test_custom_cdata",
        "tests/test_xmltodict.py::test_semi_structured",
    ]
    for old, new in zip(before["evaluation"]["cases"], after["evaluation"]["cases"], strict=True):
        key = old["case"]["id"]
        delta = after["delta"][key]
        assert not delta["added"] and not delta["changed"]
        if key.startswith("xmltodict_"):
            assert old["analysis"]["edges"] == new["analysis"]["edges"]
            assert delta["removed"] == removed
            assert set(removed) <= set(old["case"]["expected_unaffected"])
        else:
            assert new == old


SELECTIVE_CDATA_CALL_LINES = {
    "test_selective_force_cdata_tuple": [31],
    "test_selective_force_cdata_single_element": [41],
    "test_selective_force_cdata_empty_tuple": [49],
    "test_selective_force_cdata_nested_elements": [71],
    "test_selective_force_cdata_with_attributes": [79],
    "test_selective_force_cdata_backwards_compatibility": [87, 92],
}


@pytest.mark.parametrize("case_id", ("xmltodict_doctype", "xmltodict_entity_policy"))
@pytest.mark.parametrize("test_name", SELECTIVE_CDATA_CALL_LINES)
def test_pinned_selective_cdata_only_changes_local_text_wrapping(case_id, test_name):
    from codeimpact.analyzer import analyze
    from codeimpact.corpus import CorpusCase
    from codeimpact.evaluate import validate_report

    case = CorpusCase.model_validate(load(v6.DIRECTORY / "cases" / f"{case_id}.json"))
    report = analyze(case.request)
    validate_report(case.request, report)
    recommendations = {rec.symbol: rec for rec in report.recommendations}
    test = f"tests/test_xmltodict.py::{test_name}"
    assert test not in recommendations
    edge = next(
        e
        for e in report.edges
        if e.source == test and e.target == "xmltodict.py::parse" and e.kind == "call"
    )
    assert [site.location.line for site in edge.before] == SELECTIVE_CDATA_CALL_LINES[test_name]
    assert [site.location.line for site in edge.after] == SELECTIVE_CDATA_CALL_LINES[test_name]


SELECTIVE_CDATA_CALL = 'parse("<a><b>text</b></a>", force_cdata=("b",))'


@pytest.mark.parametrize(
    "call",
    [
        'parse("<a>text</a>", force_cdata=names)',
        'parse("<a>text</a>", force_cdata=("a", name))',
        'parse("<a>text</a>", force_cdata=("a", 1))',
        'parse("<a>text</a>", force_cdata=(b"a",))',
        'parse("<a>text</a>", force_cdata=("a", ("b",)))',
        'parse("<a>text</a>", force_cdata=(*names,))',
        'parse("<a>text</a>", force_cdata=["a"])',
        'parse("<a>text</a>", force_cdata=0)',
        'parse("<a>text</a>", force_cdata=("prefix:a",))',
        'parse("<a>text</a>", force_cdata=' + repr(("a",) * 33) + ")",
        'parse("<a>text</a>", force_cdata=' + repr(("a" * 4097,)) + ")",
        'parse("<a>text</a>", **{"force_cdata": ("a",)})',
        'parse(*("<a>text</a>",), force_cdata=("a",))',
        'parse("<a>text</a>", force_cdata=("a",), expat=custom)',
        'parse("<a>text</a>", force_cdata=("a",), postprocessor=callback)',
        'parse("<a>text</a>", force_cdata=callback)',
        'parse("<a>text</a>", force_cdata=("a",), dict_constructor=dict)',
        'parse("<a>text</a>", force_cdata=False, cdata_key="_CDATA_")',
        'parse("<a>text</a>", force_cdata=("a",), process_namespaces=True)',
    ],
    ids=[
        "alias",
        "dynamic-member",
        "integer-member",
        "bytes-member",
        "nested-tuple",
        "starred-member",
        "list",
        "zero",
        "namespace-name",
        "too-many-names",
        "too-many-characters",
        "expanded-keywords",
        "expanded-input",
        "custom-parser",
        "custom-postprocessor",
        "callable",
        "constructor-override",
        "false-with-custom-key",
        "namespace-processing",
    ],
)
def test_selective_cdata_retains_unproved_arguments(text_formatting_sources, call):
    report = analyze_text_formatting(text_formatting_sources, f"def test_keep(): {call}\n")
    assert [r.symbol for r in report.recommendations] == ["test_text.py::test_keep"]
    assert report.recommendations[0].path_revision == "both"


@pytest.mark.parametrize("unproved_first", (False, True))
def test_selective_cdata_requires_every_call(text_formatting_sources, unproved_first):
    calls = [SELECTIVE_CDATA_CALL, 'parse("<a>text</a>", force_cdata=("a", name))']
    if unproved_first:
        calls.reverse()
    body = "def test_keep():\n" + "".join(f"    {call}\n" for call in calls)
    report = analyze_text_formatting(text_formatting_sources, body)
    assert [r.symbol for r in report.recommendations] == ["test_text.py::test_keep"]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("self.force_cdata = force_cdata", "self.force_cdata = ('a',)"),
        ("self.data.append(data)", "self.data.append(data); self.force_cdata = ('a',)"),
        (
            "self.data.append(data)",
            "self.data.append(data); self.__class__._should_force_cdata = self._attrs_to_dict",
        ),
        ("return key in self.force_cdata", "return key in self.force_cdata[::-1]"),
        ("name = self._build_name(full_name)", "name = full_name.lower()"),
    ],
)
def test_selective_cdata_requires_proved_handler_state(text_formatting_sources, old, new):
    assert all(old in source for source in text_formatting_sources)
    sources = tuple(source.replace(old, new) for source in text_formatting_sources)
    report = analyze_text_formatting(sources, f"def test_keep(): {SELECTIVE_CDATA_CALL}\n")
    assert [r.symbol for r in report.recommendations] == ["test_text.py::test_keep"]


@pytest.mark.parametrize("side", (0, 1))
def test_selective_cdata_keeps_evidence_when_only_one_revision_proves_it(
    text_formatting_sources, side
):
    sources = list(text_formatting_sources)
    sources[side] = sources[side].replace(
        "return key in self.force_cdata", "return key not in self.force_cdata"
    )
    report = analyze_text_formatting(sources, f"def test_keep(): {SELECTIVE_CDATA_CALL}\n")
    assert report.recommendations[0].evidence_path == [
        "test_text.py::test_keep",
        "xmltodict.py::parse",
    ]
    assert report.recommendations[0].path_revision == "both"


def test_selective_cdata_keeps_direct_changed_test(text_formatting_sources):
    test = f"def test_keep():\n    {SELECTIVE_CDATA_CALL}\n"
    report = analyze_text_formatting(
        text_formatting_sources, test, after_body=test + "    assert True\n"
    )
    assert [r.reason for r in report.recommendations] == ["Test itself changed"]


def test_selective_cdata_keeps_independent_evidence(text_formatting_sources):
    test = (
        "from other import changed\ndef test_keep():\n"
        f"    {SELECTIVE_CDATA_CALL}\n    return changed()\n"
    )
    report = analyze_text_formatting(text_formatting_sources, test, independent=True)
    assert report.recommendations[0].evidence_path == [
        "test_text.py::test_keep",
        "other.py::changed",
    ]


def test_xml_selective_cdata_successor_changes_only_the_proved_recommendations():
    from codeimpact.xml_selective_cdata_evaluate import evaluate_xml_selective_cdata
    from codeimpact.xml_text_formatting_evaluate import evaluate_xml_text_formatting

    before = evaluate_xml_text_formatting(v6.DIRECTORY)
    after = evaluate_xml_selective_cdata(v6.DIRECTORY)
    assert not before["evaluation"]["regressions"]
    assert not after["evaluation"]["regressions"]
    assert after["discovery"] == before["discovery"]
    assert after["summary"]["selected_count"] == 203
    assert after["summary"]["metrics"]["counts"] == {
        "tp": 27,
        "fn": 0,
        "fp": 172,
        "tn": 188,
        "unclassified_recommendations": 4,
    }
    removed = sorted(f"tests/test_xmltodict.py::{name}" for name in SELECTIVE_CDATA_CALL_LINES)
    for old, new in zip(before["evaluation"]["cases"], after["evaluation"]["cases"], strict=True):
        key = old["case"]["id"]
        delta = after["delta"][key]
        assert not delta["added"] and not delta["changed"]
        if key.startswith("xmltodict_"):
            assert old["analysis"]["edges"] == new["analysis"]["edges"]
            assert delta["removed"] == removed
            assert set(removed) <= set(old["case"]["expected_unaffected"])
        else:
            assert new == old


CDATA_CALLBACK_ID = "tests/test_xmltodict.py::test_selective_force_cdata_callable"
CDATA_CALLBACK = '    def choose(path, key, value):\n        return key in ["b", "d"]\n'
CDATA_CALLBACK_CALL = 'parse("<a><b>text</b></a>", force_cdata=choose)'


@pytest.mark.parametrize("case_id", ("xmltodict_doctype", "xmltodict_entity_policy"))
def test_pinned_local_cdata_callback_only_changes_local_text_wrapping(case_id):
    from codeimpact.analyzer import analyze
    from codeimpact.corpus import CorpusCase
    from codeimpact.evaluate import validate_report

    case = CorpusCase.model_validate(load(v6.DIRECTORY / "cases" / f"{case_id}.json"))
    previous = analyze(case.request, xml_declaration="selective-cdata")
    old = next(rec for rec in previous.recommendations if rec.symbol == CDATA_CALLBACK_ID)
    assert old.evidence_path == [CDATA_CALLBACK_ID, "xmltodict.py::parse"]
    assert old.path_revision == "both"

    report = analyze(case.request)
    validate_report(case.request, report)
    assert CDATA_CALLBACK_ID not in {rec.symbol for rec in report.recommendations}
    assert report.edges == previous.edges
    edge = next(
        e
        for e in report.edges
        if e.source == CDATA_CALLBACK_ID and e.target == "xmltodict.py::parse" and e.kind == "call"
    )
    assert [site.location.line for site in edge.before] == [61]
    assert [site.location.line for site in edge.after] == [61]


def cdata_callback_body(*statements, definition=CDATA_CALLBACK, prefix="", suffix=""):
    return (
        "def test_callback():\n"
        + prefix
        + definition
        + "".join(f"    {statement}\n" for statement in statements)
        + suffix
    )


@pytest.mark.parametrize(
    "membership",
    ['["b", "d"]', '["b", "", "ns:d", "é"]'],
    ids=["ordinary-names", "arbitrary-exact-strings"],
)
def test_local_cdata_callback_checks_every_supported_call(text_formatting_sources, membership):
    body = cdata_callback_body(
        CDATA_CALLBACK_CALL,
        'parse("<a>text</a>", force_cdata=False)',
        CDATA_CALLBACK_CALL,
        definition=CDATA_CALLBACK.replace('["b", "d"]', membership),
    )
    report = analyze_text_formatting(text_formatting_sources, body)
    assert not report.recommendations


@pytest.mark.parametrize("unproved_first", (False, True))
def test_local_cdata_callback_keeps_an_unproved_use_of_the_same_callback(
    text_formatting_sources, unproved_first
):
    calls = [CDATA_CALLBACK_CALL, 'parse("<a><!--note--><b>text</b></a>", force_cdata=choose)']
    if unproved_first:
        calls.reverse()
    report = analyze_text_formatting(text_formatting_sources, cdata_callback_body(*calls))
    assert [rec.symbol for rec in report.recommendations] == ["test_text.py::test_callback"]
    assert report.recommendations[0].path_revision == "both"


@pytest.mark.parametrize(
    ("definition", "prefix"),
    [
        (CDATA_CALLBACK.replace('["b", "d"]', "names"), '    names = ["b", "d"]\n'),
        (CDATA_CALLBACK.replace('["b", "d"]', '["b", value]'), ""),
        (CDATA_CALLBACK.replace('["b", "d"]', '["b", 1]'), ""),
        (CDATA_CALLBACK.replace('["b", "d"]', '["b", *names]'), ""),
        (CDATA_CALLBACK.replace('["b", "d"]', repr(["b"] * 33)), ""),
        (CDATA_CALLBACK.replace('["b", "d"]', repr(["b" * 4097])), ""),
        (CDATA_CALLBACK.replace('["b", "d"]', "('b', 'd')"), ""),
        (CDATA_CALLBACK.replace("key in", "path in"), ""),
        (CDATA_CALLBACK.replace("key in", "key not in"), ""),
        (CDATA_CALLBACK.replace("value):", "value=None):"), ""),
        (CDATA_CALLBACK.replace("value):", "*, value):"), ""),
        (CDATA_CALLBACK.replace("value):", "value, *args):"), ""),
        (CDATA_CALLBACK.replace("key,", "key: str,"), ""),
        ("    @decorate\n" + CDATA_CALLBACK, ""),
        (CDATA_CALLBACK.replace("def choose", "async def choose"), ""),
        (CDATA_CALLBACK.replace("        return", "        pass\n        return"), ""),
        (
            CDATA_CALLBACK.replace("    def", "        def").replace(
                "        return", "            return"
            ),
            "    if flag:\n",
        ),
    ],
)
def test_local_cdata_callback_keeps_unsupported_functions(
    text_formatting_sources, definition, prefix
):
    body = cdata_callback_body(CDATA_CALLBACK_CALL, definition=definition, prefix=prefix)
    report = analyze_text_formatting(text_formatting_sources, body)
    assert [rec.symbol for rec in report.recommendations] == ["test_text.py::test_callback"]


@pytest.mark.parametrize(
    ("statements", "suffix"),
    [
        (("choose = replacement", CDATA_CALLBACK_CALL), ""),
        ((CDATA_CALLBACK_CALL,), "    choose = replacement\n"),
        (("alias = choose", CDATA_CALLBACK_CALL.replace("=choose", "=alias")), ""),
        ((CDATA_CALLBACK_CALL,), "    alias = choose\n"),
        ((CDATA_CALLBACK_CALL,), "    return choose\n"),
        ((CDATA_CALLBACK_CALL,), "    consume(choose)\n"),
        ((CDATA_CALLBACK_CALL,), "    choose.__code__ = replacement\n"),
        ((CDATA_CALLBACK_CALL.replace("force_cdata=choose", '**{"force_cdata": choose}'),), ""),
        ((CDATA_CALLBACK_CALL.replace("=choose)", "=choose, expat=custom)"),), ""),
        ((CDATA_CALLBACK_CALL.replace("=choose)", "=choose, postprocessor=custom)"),), ""),
        ((CDATA_CALLBACK_CALL.replace("=choose)", "=choose, process_namespaces=True)"),), ""),
        ((f"({CDATA_CALLBACK_CALL} for _ in ())",), ""),
        ((CDATA_CALLBACK_CALL, 'parse("<a/>", force_cdata=unknown)'), ""),
        (('parse("<a/>", force_cdata=unknown)', CDATA_CALLBACK_CALL), ""),
    ],
)
def test_local_cdata_callback_keeps_unsupported_uses(text_formatting_sources, statements, suffix):
    report = analyze_text_formatting(
        text_formatting_sources, cdata_callback_body(*statements, suffix=suffix)
    )
    assert [rec.symbol for rec in report.recommendations] == ["test_text.py::test_callback"]


@pytest.mark.parametrize("side", (0, 1))
@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("self.force_cdata = force_cdata", "self.force_cdata = replacement"),
        ("self.path[:-1], key, value", "self.path[:-1], value, key"),
        ("name = self._build_name(full_name)", "name = self"),
    ],
)
def test_local_cdata_callback_requires_both_handler_revisions(
    text_formatting_sources, side, old, new
):
    sources = list(text_formatting_sources)
    assert old in sources[side]
    sources[side] = sources[side].replace(old, new)
    report = analyze_text_formatting(sources, cdata_callback_body(CDATA_CALLBACK_CALL))
    assert len(report.recommendations) == 1
    assert report.recommendations[0].path_revision == "both"


def test_local_cdata_callback_preserves_changed_test_precedence(text_formatting_sources):
    body = cdata_callback_body(CDATA_CALLBACK_CALL)
    report = analyze_text_formatting(text_formatting_sources, body, after_body=body + "    pass\n")
    assert [rec.reason for rec in report.recommendations] == ["Test itself changed"]


def test_local_cdata_callback_preserves_independent_evidence(text_formatting_sources):
    body = "from other import changed\n" + cdata_callback_body(
        CDATA_CALLBACK_CALL, "return changed()"
    )
    report = analyze_text_formatting(text_formatting_sources, body, independent=True)
    assert [rec.evidence_path for rec in report.recommendations] == [
        ["test_text.py::test_callback", "other.py::changed"]
    ]


def test_cdata_callback_successor_changes_only_the_two_proved_recommendations():
    from codeimpact.xml_cdata_callback_evaluate import evaluate_xml_cdata_callback
    from codeimpact.xml_selective_cdata_evaluate import evaluate_xml_selective_cdata

    before = evaluate_xml_selective_cdata(v6.DIRECTORY)
    after = evaluate_xml_cdata_callback(v6.DIRECTORY)
    assert not after["evaluation"]["regressions"]
    assert after["discovery"] == before["discovery"]
    assert after["summary"]["selected_count"] == 201
    assert after["summary"]["metrics"]["counts"] == {
        "tp": 27,
        "fn": 0,
        "fp": 170,
        "tn": 190,
        "unclassified_recommendations": 4,
    }
    for old, new in zip(before["evaluation"]["cases"], after["evaluation"]["cases"], strict=True):
        key = old["case"]["id"]
        delta = after["delta"][key]
        assert not delta["added"] and not delta["changed"]
        if key.startswith("xmltodict_"):
            assert old["analysis"]["edges"] == new["analysis"]["edges"]
            assert delta["removed"] == [CDATA_CALLBACK_ID]
            assert CDATA_CALLBACK_ID in old["case"]["expected_unaffected"]
        else:
            assert new == old


POSTPROCESSOR_LINES = {
    "test_postprocessor": 196,
    "test_postprocessor_attribute": 205,
    "test_postprocessor_skip": 215,
}
POSTPROCESSOR_RENAME = """    def choose(path, key, value):
        try:
            return key + ':int', int(value)
        except (ValueError, TypeError):
            return key, value
"""
POSTPROCESSOR_SKIP = """    def choose(path, key, value):
        if key == 'b':
            value = int(value)
            if value == 3:
                return None
        return key, value
"""
POSTPROCESSOR_CALL = 'parse("<a><b>1</b><b>3</b></a>", postprocessor=choose)'


@pytest.mark.parametrize("case_id", ("xmltodict_doctype", "xmltodict_entity_policy"))
@pytest.mark.parametrize("test_name", POSTPROCESSOR_LINES)
def test_pinned_local_postprocessor_keeps_the_parser_edge(case_id, test_name):
    from codeimpact.analyzer import analyze
    from codeimpact.corpus import CorpusCase
    from codeimpact.evaluate import validate_report

    case = CorpusCase.model_validate(load(v6.DIRECTORY / "cases" / f"{case_id}.json"))
    old = analyze(case.request, xml_declaration="cdata-callback")
    report = analyze(case.request)
    validate_report(case.request, report)
    test_id = f"tests/test_xmltodict.py::{test_name}"
    previous = next(rec for rec in old.recommendations if rec.symbol == test_id)
    assert previous.evidence_path == [test_id, "xmltodict.py::parse"]
    assert previous.path_revision == "both"
    assert test_id not in {rec.symbol for rec in report.recommendations}
    assert report.edges == old.edges
    edge = next(
        e
        for e in report.edges
        if e.source == test_id and e.target == "xmltodict.py::parse" and e.kind == "call"
    )
    for sites in (edge.before, edge.after):
        assert [site.location.line for site in sites] == [POSTPROCESSOR_LINES[test_name]]


@pytest.mark.parametrize(
    ("definition", "xml"),
    [
        (
            POSTPROCESSOR_RENAME,
            '<a b="1"><b>nonnumeric</b><empty/><nested><child>2</child></nested></a>',
        ),
        (POSTPROCESSOR_SKIP, '<a b="text"><b>  +3 </b><c><child/></c></a>'),
        (POSTPROCESSOR_SKIP, "<b>-2</b>"),
    ],
)
def test_local_postprocessor_proves_each_callback_value(text_formatting_sources, definition, xml):
    body = cdata_callback_body(f"parse({xml!r}, postprocessor=choose)", definition=definition)
    report = analyze_text_formatting(text_formatting_sources, body)
    assert not report.recommendations


@pytest.mark.parametrize(
    "xml",
    [
        "<a><b>1</b><b/></a>",
        "<a><b>1</b><b>   </b></a>",
        "<a><b>1</b><b>text</b></a>",
        "<a><b>1</b><b><c>3</c></b></a>",
        '<a><b>1</b><b x="3">2</b></a>',
        "<a><b>1</b><b>3<!--note--></b></a>",
        "<b>" + "3" * 33 + "</b>",
    ],
)
def test_local_postprocessor_skip_requires_decimal_text_for_every_b(text_formatting_sources, xml):
    body = cdata_callback_body(
        f"parse({xml!r}, postprocessor=choose)", definition=POSTPROCESSOR_SKIP
    )
    report = analyze_text_formatting(text_formatting_sources, body)
    assert [rec.symbol for rec in report.recommendations] == ["test_text.py::test_callback"]
    assert report.recommendations[0].path_revision == "both"


@pytest.mark.parametrize(
    ("definition", "prefix", "suffix"),
    [
        (POSTPROCESSOR_RENAME.replace("int(value)", "custom(value)"), "", ""),
        (POSTPROCESSOR_RENAME, "    int = custom\n", ""),
        (POSTPROCESSOR_RENAME, "", "    int = custom\n"),
        (POSTPROCESSOR_RENAME, "    TypeError = CustomError\n", ""),
        (POSTPROCESSOR_RENAME, "    ValueError = CustomError\n", ""),
        (POSTPROCESSOR_RENAME.replace("path, key", "int, key"), "", ""),
        (POSTPROCESSOR_RENAME.replace("':int'", "suffix"), "    suffix = ':int'\n", ""),
        (POSTPROCESSOR_RENAME.replace("int(value)", "int(path[-1])"), "", ""),
        (POSTPROCESSOR_RENAME.replace("ValueError, TypeError", "ValueError, Exception"), "", ""),
        (POSTPROCESSOR_RENAME.replace("return key, value", "raise"), "", ""),
        (POSTPROCESSOR_SKIP.replace("value == 3", "value == stop"), "    stop = 3\n", ""),
        (POSTPROCESSOR_SKIP.replace("key == 'b'", "key == '@b'"), "", ""),
        (POSTPROCESSOR_SKIP.replace("value):", "value=None):"), "", ""),
        ("    @decorate\n" + POSTPROCESSOR_RENAME, "", ""),
        (POSTPROCESSOR_RENAME, "", "    choose = replacement\n"),
        (POSTPROCESSOR_RENAME, "", "    alias = choose\n"),
        (POSTPROCESSOR_RENAME, "", "    return choose\n"),
        (POSTPROCESSOR_RENAME, "", "    consume(choose)\n"),
    ],
)
def test_local_postprocessor_keeps_unproved_definition(
    text_formatting_sources, definition, prefix, suffix
):
    body = cdata_callback_body(
        POSTPROCESSOR_CALL, definition=definition, prefix=prefix, suffix=suffix
    )
    report = analyze_text_formatting(text_formatting_sources, body)
    assert [rec.symbol for rec in report.recommendations] == ["test_text.py::test_callback"]


@pytest.mark.parametrize("unproved_first", (False, True))
@pytest.mark.parametrize(
    "unproved",
    [
        "parse(xml, postprocessor=choose)",
        'parse("<a/>", postprocessor=choose, expat=custom)',
        'parse("<a/>", postprocessor=choose, dict_constructor=custom)',
        'parse("<a/>", postprocessor=choose, process_namespaces=True)',
        'parse("<a><b>2</b><b/></a>", postprocessor=choose)',
        'parse("<a/>", **{"postprocessor": choose})',
    ],
)
def test_local_postprocessor_requires_every_call(text_formatting_sources, unproved_first, unproved):
    calls = [POSTPROCESSOR_CALL, unproved]
    if unproved_first:
        calls.reverse()
    report = analyze_text_formatting(
        text_formatting_sources, cdata_callback_body(*calls, definition=POSTPROCESSOR_SKIP)
    )
    assert [rec.symbol for rec in report.recommendations] == ["test_text.py::test_callback"]


@pytest.mark.parametrize("side", (0, 1))
@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("self.postprocessor = postprocessor", "self.postprocessor = item_callback"),
        ("self.postprocessor(self.path, key, value)", "self.postprocessor(self.path, key, attrs)"),
        ("self.postprocessor(self.path, key, data)", "self.postprocessor(self.path, key, item)"),
    ],
)
def test_local_postprocessor_requires_both_handler_revisions(
    text_formatting_sources, side, old, new
):
    sources = list(text_formatting_sources)
    assert old in sources[side]
    sources[side] = sources[side].replace(old, new)
    body = cdata_callback_body(POSTPROCESSOR_CALL, definition=POSTPROCESSOR_RENAME)
    report = analyze_text_formatting(sources, body)
    assert len(report.recommendations) == 1
    assert report.recommendations[0].path_revision == "both"


def test_local_postprocessor_preserves_changed_test_precedence(text_formatting_sources):
    body = cdata_callback_body(POSTPROCESSOR_CALL, definition=POSTPROCESSOR_RENAME)
    report = analyze_text_formatting(text_formatting_sources, body, after_body=body + "    pass\n")
    assert [rec.reason for rec in report.recommendations] == ["Test itself changed"]


def test_local_postprocessor_preserves_independent_evidence(text_formatting_sources):
    body = "from other import changed\n" + cdata_callback_body(
        POSTPROCESSOR_CALL, "return changed()", definition=POSTPROCESSOR_RENAME
    )
    report = analyze_text_formatting(text_formatting_sources, body, independent=True)
    assert [rec.evidence_path for rec in report.recommendations] == [
        ["test_text.py::test_callback", "other.py::changed"]
    ]


def test_postprocessor_successor_pins_the_six_removals():
    from codeimpact.xml_postprocessor_evaluate import evaluate_xml_postprocessor

    report = evaluate_xml_postprocessor(v6.DIRECTORY)
    assert not report["evaluation"]["regressions"]
    assert report["summary"]["selected_count"] == 195
    assert report["summary"]["metrics"]["counts"] == {
        "tp": 27,
        "fn": 0,
        "fp": 164,
        "tn": 196,
        "unclassified_recommendations": 4,
    }
    removed = sorted(f"tests/test_xmltodict.py::{name}" for name in POSTPROCESSOR_LINES)
    for cid, delta in report["delta"].items():
        assert not delta["added"] and not delta["changed"]
        assert delta["removed"] == (removed if cid.startswith("xmltodict_") else [])

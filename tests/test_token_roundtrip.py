"""Regressions for retaining file-based tokenizer evidence without runner context."""

import pytest
from test_middle_tokens import LIBRARY, TEST_FILE, request_for
from test_token_pipelines import output, recommendation
from test_token_string_parts import modify_test

TEST = "test_roundtrip_tokenize"
SID = f"{TEST_FILE}::{TEST}"
TARGET = f"{LIBRARY}::src_to_tokens"


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_roundtrip_keeps_exact_converter_evidence(case):
    report = output(request_for(case))
    record = recommendation(report, TEST)
    assert record.evidence_path == [SID, TARGET]
    assert record.path_revision == "both"
    assert record.score == 90
    assert any(
        edge.kind == "call"
        and (edge.source, edge.target) == (SID, TARGET)
        and edge.before
        and edge.after
        for edge in report.edges
    )


@pytest.mark.parametrize(
    "setup",
    ["    open = custom_open\n", "    os.chdir(directory)\n"],
)
def test_unproved_file_binding_keeps_converter_evidence(setup):
    payload = request_for("tstrings")
    modify_test(
        payload, TEST, lambda source: source.replace("    with open", setup + "    with open")
    )
    record = recommendation(output(payload), TEST)
    assert record.evidence_path == [SID, TARGET]
    assert record.path_revision == "both"


def test_mismatched_capture_keeps_converter_evidence():
    payload = request_for("tstrings")
    payload["head"]["files"]["testing/resources/empty.py"] = "x = 3\n"
    assert recommendation(output(payload), TEST).evidence_path == [SID, TARGET]


def test_independent_changed_reconstruction_keeps_a_recommendation():
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[LIBRARY] = files[LIBRARY].replace("''.join(tok.src", "' '.join(tok.src", 1)
    report = output(payload)
    assert f"{LIBRARY}::tokens_to_src" in report.changed
    assert recommendation(report, TEST).symbol == SID


def test_roundtrip_offline_gate_rejects_a_changed_replay(monkeypatch):
    from codeimpact import token_roundtrip_evaluate as replay

    monkeypatch.setattr(replay, "evaluate_token_curly_escape", lambda _: {"recommendations": []})
    with pytest.raises(ValueError, match="Roundtrip predecessor report changed"):
        replay.evaluate_token_roundtrip(replay.DIRECTORY)


def test_roundtrip_offline_gate_rejects_a_tampered_audit(tmp_path):
    from codeimpact import token_roundtrip_evaluate as replay

    target = tmp_path / replay.AUDIT
    target.parent.mkdir(parents=True)
    target.write_bytes((replay.PROJECT / replay.AUDIT).read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Roundtrip audit changed"):
        replay.read_audit(tmp_path)

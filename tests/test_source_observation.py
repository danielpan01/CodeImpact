"""A traceback can expose a source file without an explicit file operation."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def test_last_frame_exposes_the_edited_file_through_local_aliases():
    from scripts import check_prism, meridian_engine
    from scripts import evaluate_field_ownership as fields

    sid, pair = check_prism.original("observer")
    for rev in (pair.base, pair.head):
        files = rev.files
        files["src/books/io.py"] = files["src/books/io.py"].replace(
            "return open(__file__).read()", "raise ValueError('marker')"
        )
        files["tests/test_work.py"] = """import books as inventory
import pytest
def test_case():
    with pytest.raises(ValueError) as caught:
        inventory.snapshot()
    trace = caught.traceback
    last = trace[-1]
    code = last.frame.code
    text = str(code.fullsource)
    assert 'BinaryIO' in text
"""
    assert "BinaryIO" in pair.base.files["src/books/io.py"]
    assert "BinaryIO" not in pair.head.files["src/books/io.py"]
    old, atlas = check_prism.control(pair, sid)
    runner = check_prism.authored_runner(pair)
    h, p = meridian_engine.ancestors(pair, old, (sid,), atlas, None, None, **runner, cold=True)
    args = dict(previous=h, prism=p, cold=True, **runner)
    m = meridian_engine.infer(pair, old, (sid,), atlas, **args)
    meridian_engine.verify(pair, old, (sid,), atlas, m, **args)
    assert old.order == (sid,) and old.evidence[sid] == "conservative"
    assert all(not stage["orders"]["combined"] for stage in (h, p, m))
    prior = dict(order=m["orders"]["combined"], categories=m["categories"]["combined"])
    cuts = {sid: h["decisions"][sid]}
    checked = fields.compare(pair, old, prior, {}, cuts, **runner)
    assert not checked["order"]
    from scripts import evaluate_source_observation as observation

    result = observation.compare(pair, old, checked, cuts, **runner)
    assert result["order"] == [sid] and result["categories"] == old.evidence
    assert result["checks"][sid]["reason"] == "edited source observed"


@pytest.mark.parametrize(
    "index,observed", [(-2, False), (-1, True), (0, False), (1, True), (None, False)]
)
@pytest.mark.parametrize("rename", [False, True])
def test_file_identity_follows_the_selected_frame(index, observed, rename):
    from scripts import evaluate_source_observation as obs

    sid, pair = obs.example(index)
    if rename:

        def change(text):
            return (
                text.replace("books", "library")
                .replace("inventory", "shelf")
                .replace("snapshot", "peek")
                .replace("caught", "problem")
                .replace("entry", "selected")
                .replace("trace =", "frames =")
                .replace("= trace[", "= frames[")
            )

        for rev in (pair.base, pair.head):
            rev.files = {change(p): change(s) for p, s in rev.files.items()}
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["order"] == ([sid] if observed else [])
    assert result["checks"][sid]["reason"] == ("edited source observed" if observed else "verified")
    for side in ("base", "head"):
        facts = result["receipts"][sid][side]
        assert facts["commit"] == runner["revisions"][side]["receipt"]["commit"]["sha"]
        trace = facts["trace"]
        provider = "src/library/io.py" if rename else "src/books/io.py"
        assert [f["symbol"] for f in trace["frames"]] == [
            sid,
            provider + ("::peek" if rename else "::snapshot"),
        ]
        assert trace["source"] == (
            None if index is None else provider if observed else "tests/test_work.py"
        )
        steps = trace["steps"]
        assert [s["step"] for s in steps] == list(range(len(steps)))
        assert steps[0]["site"][0] == 4 and steps[0]["op"] == "capture"
        assert steps[-1]["op"] == "contains"
        assert [s["value"] for s in steps if s["op"] == "entry"] == (
            [] if index is None else [index]
        )
        rev = getattr(pair, side)
        rev.files = dict(reversed(rev.files.items()))
    assert result == obs.compare(*inputs, **runner)


@pytest.mark.parametrize(
    "expression",
    [
        "assert 'BinaryIO' in str(caught.traceback[-1].frame.code.fullsource)",
        "alias = caught\nassert 'BinaryIO' in str(alias.traceback[1].frame.code.fullsource)",
        "text = caught.traceback[-1].frame.code.fullsource\nassert 'unrelated' in str(text)",
    ],
)
def test_observation_does_not_depend_on_search_term_or_number_of_aliases(expression):
    from scripts import evaluate_source_observation as obs

    sid, pair = obs.example()
    for rev in (pair.base, pair.head):
        files = rev.files
        files["tests/test_work.py"] = (
            files["tests/test_work.py"].split("    trace =")[0]
            + "    "
            + expression.replace("\n", "\n    ")
            + "\n"
        )
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["checks"][sid] == dict(action="restore", reason="edited source observed")


@pytest.mark.parametrize(
    "old,new",
    [
        ("trace[0]", "trace[slot]"),
        ("trace[0]", "trace[1+0]"),
        ("trace[0]", "trace[2]"),
        ("trace[0]", "trace[False]"),
        ("trace[0]", "trace[0:1]"),
        ("trace[0]", "trace[-1] if flag else trace[0]"),
        ("entry = trace[0]", "entry = trace[0]\n    entry = trace[-1]"),
        ("trace = caught.traceback", "trace = caught.traceback\n    other = trace[-1]"),
        ("caught.traceback", "unbound.traceback"),
        ("code.fullsource", "code.source()"),
        ("str(code.fullsource)", "code.fullsource"),
        ("str(code.fullsource)", "render(code.fullsource)"),
        ("str(code.fullsource)", "str(caught.getrepr())"),
        ("str(code.fullsource)", "str(entry.statement)"),
        ("str(code.fullsource)", "str(caught.value)"),
        ("assert 'BinaryIO' in text", "consume(text)"),
        ("assert 'BinaryIO' in text", "assert 'BinaryIO' in text, caught.getrepr()"),
    ],
)
def test_unknown_reader_cannot_justify_removal(old, new):
    from scripts import evaluate_source_observation as obs

    sid, pair = obs.example(0)
    for rev in (pair.base, pair.head):
        text = rev.files["tests/test_work.py"]
        assert old in text
        rev.files["tests/test_work.py"] = text.replace(old, new)
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["checks"][sid]["reason"].startswith("unsupported:")
    assert result["order"] == [sid] and result["categories"] == inputs[1].evidence


@pytest.mark.parametrize(
    "tail",
    [
        "    consume(caught)\n",
        "    assert 'BinaryIO' in extract(caught)\ndef extract(problem):\n"
        "    return str(problem.traceback[-1].frame.code.fullsource)\n",
        "    assert 'marker' in str(caught.value)\ndef another(err): return err.getrepr()\n",
    ],
)
def test_unresolved_capture_or_a_second_consumer_is_not_ignored(tail):
    from scripts import evaluate_source_observation as obs

    sid, pair = obs.example()
    for rev in (pair.base, pair.head):
        rev.files["tests/test_work.py"] = (
            rev.files["tests/test_work.py"].split("    trace =")[0] + tail
        )
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["order"] == [sid] and result["checks"][sid]["reason"].startswith("unsupported:")


def test_one_more_reader_in_another_file_invalidates_the_exclusion():
    from scripts import evaluate_source_observation as obs

    sid, pair = obs.example(0)
    for rev in (pair.base, pair.head):
        rev.files["tests/util.py"] = (
            "def read(err): return err.traceback[-1].frame.code.fullsource\n"
        )
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["order"] == [sid] and result["checks"][sid]["reason"].startswith("unsupported:")


def test_nearby_exception_messages_use_distinct_bindings_even_with_the_same_name():
    from scripts import evaluate_source_observation as obs
    from scripts import source_observation_check as check

    sid, pair = obs.example(None)
    for rev in (pair.base, pair.head):
        rev.files["tests/test_error.py"] = """import unittest
class Case(unittest.TestCase):
 def test_other(self):
  with self.assertRaises(ValueError) as issue:
   int('x')
  self.assertTrue('x' in str(issue.exception))
  for arg in ('y', 'z'):
   with self.assertRaises(ValueError) as issue:
    int(arg)
   self.assertTrue(arg in str(issue.exception))
"""
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["order"] == []
    proof = result["receipts"]
    bindings = proof[sid]["base"]["messages"]
    assert [(r[2][0], r[3][0]) for r in bindings] == [(4, 6), (8, 10)]
    bindings[1][2] = bindings[0][2]
    assert check.project(*inputs, proof, **runner)["order"] == [sid]


@pytest.mark.parametrize("change", ["rebound", "escape", "competing", "detached"])
def test_exception_message_requires_its_adjacent_binding(change):
    from scripts import evaluate_source_observation as obs

    sid, pair = obs.example(None)
    text = """import unittest
class Case(unittest.TestCase):
 def test_other(self):
  with self.assertRaises(ValueError) as issue:
   int('x')
  self.assertTrue('x' in str(issue.exception))
"""
    if change == "rebound":
        text = text.replace("  self.assertTrue", "  issue = other\n  self.assertTrue")
    if change == "escape":
        text = text.replace("str(issue.exception)", "format_error(issue.exception)")
    if change == "competing":
        text = text.replace("   int(", "   issue = other\n   int(")
    if change == "detached":
        text = text.replace("str(issue.", "str(elsewhere.")
    for rev in (pair.base, pair.head):
        rev.files["tests/test_error.py"] = text
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["order"] == [sid] and result["checks"][sid]["reason"].startswith("unsupported:")


def test_data_read_and_source_read_keep_distinct_evidence():
    from scripts import (
        check_prism,
    )
    from scripts import (
        evaluate_source_observation as obs,
    )
    from scripts import (
        source_observation_check as check,
    )

    sid, pair = check_prism.original("observer")
    for rev in (pair.base, pair.head):
        rev.files["src/books/io.py"] = rev.files["src/books/io.py"].replace(
            "__file__", "'data.txt'"
        )
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["order"] == []
    proof = result["receipts"]
    facts = proof[sid]["head"]
    assert facts["readers"] == [["src/books/io.py", [5, 23, 5, 27], "open"]]
    assert facts["trace"] is None
    facts["readers"].clear()
    assert check.project(*inputs, proof, **runner)["order"] == [sid]


@pytest.fixture
def approved():
    from scripts import evaluate_source_observation as obs

    sid, pair = obs.example(0)
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["checks"][sid] == dict(action="keep", reason="verified")
    return sid, inputs, runner, result["receipts"]


def test_independent_reconstruction_and_restoration(approved, monkeypatch):
    from copy import deepcopy
    from dataclasses import replace

    from scripts import source_observation
    from scripts import source_observation_check as check

    sid, (pair, old, _, cuts), runner, proof = approved
    kinds = {"left": "direct", "right": "resolved", "added": "callable"}
    old = replace(old, order=("left", sid, "right"), evidence=old.evidence | kinds)
    prior = dict(order=list(kinds), categories=kinds.copy())

    def forbidden(*args, **kwargs):
        raise AssertionError("the checker used producer state")

    for name in ("propose", "trace", "frames", "inventory", "_messages"):
        monkeypatch.setattr(source_observation, name, forbidden)

    def project(receipts):
        return check.project(pair, old, prior, cuts, receipts, **runner)

    assert project(proof)["checks"][sid]["reason"] == "verified"
    for mutation in (
        "drop",
        "self-signed",
        "side",
        "commit",
        "frame",
        "source",
        "call",
        "step",
        "swap",
        "index",
        "action",
        "reader",
        "claim",
        "target",
        "binding",
        "span",
    ):
        damaged = deepcopy(proof)
        facts = damaged[sid]["base"]
        trace = facts["trace"]
        steps = trace["steps"]
        match mutation:
            case "drop":
                damaged.clear()
            case "self-signed":
                facts["verified"] = True
            case "side":
                damaged[sid].pop("head")
            case "commit":
                damaged[sid]["head"] = facts
            case "frame":
                trace["frames"].pop()
            case "source":
                trace["source"] = "src/books/io.py"
            case "call":
                trace["frames"][0]["site"][0] += 1
            case "step":
                steps.pop()
            case "swap":
                steps.reverse()
            case "index":
                next(s for s in steps if s["op"] == "entry")["value"] = False
            case "action":
                steps[2]["op"] = "value"
            case "reader":
                facts["sites"].clear()
            case "claim":
                damaged[sid]["claim"] = "0" * 64
            case "target":
                facts["target"] = "different.py::reader"
            case "binding":
                steps[0]["value"] = "other"
            case "span":
                steps[-1]["site"][-1] += 1
        restored = project(damaged)
        assert restored["order"] == ["left", sid, "right", "added"], mutation
        assert (
            restored["categories"] == old.evidence
            and restored["checks"][sid]["action"] == "restore"
        )
    assert sid not in prior["order"] and prior["categories"] == kinds


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize("fault", ["source", "raw", "missing", "other", "claim"])
def test_both_source_identities_are_required(approved, side, fault):
    from scripts import source_observation_check as check

    sid, inputs, runner, receipts = approved
    pair, _, _, cuts = inputs
    rev = runner["revisions"]
    if fault == "source":
        getattr(pair, side).files["tests/test_work.py"] += "\n"
    elif fault == "raw":
        rev[side]["raw_commit_base64"] = "AA=="
    elif fault == "missing":
        del rev[side]
    elif fault == "other":
        rev[side] = rev["head" if side == "base" else "base"]
    else:
        phase = "before" if side == "base" else "after"
        cuts[sid][phase]["expression"][0] += 1
    result = check.project(*inputs, receipts, **runner)
    assert result["order"] == [sid] and result["checks"][sid]["reason"].startswith("unsupported:")


def test_observation_limits_never_mean_no_observer():
    from scripts import (
        evaluate_source_observation as obs,
    )
    from scripts import (
        source_observation as producer,
    )
    from scripts import (
        source_observation_check as checker,
    )
    from scripts.atlas_core import Context

    _, pair = obs.example(None)
    pair.head.files["tests/extra.py"] = "entry.fullsource\n" * 65
    for collect in (producer.inventory, checker._inventory):
        with pytest.raises(ValueError, match="[Oo]bservation"):
            collect(Context(pair).head)


def test_example_replay_keeps_every_prior_veto():
    from scripts import evaluate_source_observation as obs

    output = obs.examples(False, None)
    assert output == obs.examples(True, None)
    assert output["provider"]["contains_BinaryIO"] == {"base": True, "head": False}
    assert output["provider"]["action"] == "restore"
    assert output["caller"]["action"] == output["message"]["action"] == "keep"


def test_pair_local_preparation_matches_fresh_checks_and_isolates_corrupted_evidence():
    from scripts import check_prism, meridian_engine, review_prism, semantic_inputs
    from scripts import evaluate_source_observation as obs
    from scripts import source_observation_check as check

    _, pair = check_prism.original("observer")
    for rev in (pair.base, pair.head):
        f = rev.files
        f["src/books/io.py"] = f["src/books/io.py"].replace("__file__", "'data.txt'")
        f["tests/test_work.py"] += "def test_again():\n assert inventory.snapshot()\n"
    old, tests, atlas = review_prism.prior(pair, semantic_inputs.settings()[0])
    runner = check_prism.authored_runner(pair)
    h, p = meridian_engine.ancestors(pair, old, tests, atlas, None, None, **runner, cold=True)
    options = dict(previous=h, prism=p, **runner, cold=True)
    m = meridian_engine.infer(pair, old, tests, atlas, **options)
    meridian_engine.verify(pair, old, tests, atlas, m, **options)
    prior = dict(order=m["orders"]["combined"], categories=m["categories"]["combined"])
    cuts = {sid: h["decisions"][sid] for sid in tests}
    left, right = tests
    assert old.order == tests and not prior["order"]
    combined = obs.compare(pair, old, prior, cuts, **runner)
    assert combined == obs.compare(pair, old, prior, dict(reversed(cuts.items())), **runner)
    for sid in tests:
        fresh = obs.compare(pair, old, prior, {sid: cuts[sid]}, **runner)
        assert combined["receipts"][sid] == fresh["receipts"][sid]
        assert (
            combined["checks"][sid]
            == fresh["checks"][sid]
            == dict(action="keep", reason="verified")
        )
    evidence = combined["receipts"]
    evidence[left]["base"]["readers"].clear()
    isolated = check.project(pair, old, prior, cuts, evidence, **runner)
    assert isolated["order"] == [left] and isolated["checks"][right]["action"] == "keep"
    missing = check.project(pair, old, prior, cuts, {}, **runner)
    assert missing["order"] == list(old.order) and missing["categories"] == old.evidence


def test_proposals_cannot_supply_layout_or_claim_authority(approved):
    from scripts import source_observation_check as check

    sid, (pair, old, prior, cuts), runner, receipts = approved
    with pytest.raises(ValueError, match="Unrelated"):
        check.project(pair, old, prior, {"unrelated": cuts[sid]}, receipts, **runner)
    with pytest.raises(ValueError, match="Unrelated"):
        check.project(
            pair, old, dict(order=[sid], categories=old.evidence), cuts, receipts, **runner
        )


def test_unknown_construction_in_provider_vetoes_the_proposed_frame():
    from scripts import evaluate_source_observation as obs

    sid, pair = obs.example(0)
    for rev in (pair.base, pair.head):
        path = "src/books/io.py"
        rev.files[path] = rev.files[path].replace("ValueError('marker')", "ValueError(str(1))")
    inputs, runner = obs.prepare(sid, pair)
    result = obs.compare(*inputs, **runner)
    assert result["order"] == [sid]
    assert result["checks"][sid]["reason"] == "unsupported: No unique literal exception"

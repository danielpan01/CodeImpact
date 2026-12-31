"""Both recorded revisions have to authorize each surviving order change."""

import base64
from copy import deepcopy
from pathlib import Path

import pytest


@pytest.fixture(scope="module", autouse=True)
def local():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
        yield


def test_fixture_call_survives_frozen_checks_with_no_runner_records():
    from scripts import check_prism, meridian_engine
    from scripts import evaluate_call_binding as calls

    sid, pair = calls.registration()
    old, atlas = check_prism.control(pair, sid)
    runner = dict(extra=dict(base={}, head={}), revisions=dict(base=None, head=None))
    h, p = meridian_engine.ancestors(pair, old, (sid,), atlas, None, None, **runner, cold=True)
    args = dict(previous=h, prism=p, cold=True, **runner)
    m = meridian_engine.infer(pair, old, (sid,), atlas, **args)
    meridian_engine.verify(pair, old, (sid,), atlas, m, **args)
    assert old.order == ()
    assert all(layer["orders"]["combined"] == [sid] for layer in (h, p, m))
    prior = dict(order=[sid], categories=m["categories"]["combined"])

    from scripts import evaluate_runner_evidence as study

    result = study.compare(pair, old, prior, h["decisions"], h["identities"], **runner)
    assert not result["order"] and not result["categories"]
    assert result["checks"][sid]["action"] == "withhold"


def test_same_python_and_tree_different_commit_cannot_replace_the_parent():
    from codeimpact.real_evaluate import blob_hash
    from scripts import evaluate_source_observation as obs
    from scripts import horizon_engine

    sid, pair = obs.example(0)
    inputs, runner = obs.prepare(sid, pair)
    pins = horizon_engine.identities(pair, **runner)
    record = runner["revisions"]["head"]
    commit = record["receipt"]["commit"]
    raw = base64.b64decode(record["raw_commit_base64"]) + b" amended"
    commit["message"] += " amended"
    commit["sha"] = blob_hash(raw, "commit")
    record["raw_commit_base64"] = base64.b64encode(raw).decode()
    assert obs.compare(*inputs, **runner)["checks"][sid]["action"] == "keep"

    from scripts import evaluate_runner_evidence as study

    result = study.compare(*inputs, pins, **runner)
    assert result["order"] == [sid] and result["categories"] == {sid: "conservative"}
    assert result["checks"][sid]["reason"] == "head identity mismatch"


@pytest.fixture(scope="module")
def cases(local):
    from scripts import check_prism
    from scripts import evaluate_call_binding as calls
    from scripts import evaluate_runner_evidence as study
    from scripts import evaluate_source_observation as obs

    out = {}
    for name, (sid, pair) in (("cut", obs.example(0)), ("add", calls.registration())):
        runner = check_prism.authored_runner(pair)
        inputs = study.control(sid, pair, runner)
        result = study.compare(*inputs, **runner)
        assert result["checks"][sid] == dict(action="keep", reason="verified")
        out[name] = (sid, inputs, runner, result["evidence"])
    return out


def replace_raw(record, raw):
    from codeimpact.real_evaluate import blob_hash

    record["raw_commit_base64"] = base64.b64encode(raw).decode()
    record["receipt"]["commit"]["sha"] = blob_hash(raw, "commit")


def recapture(pair, extra):
    """Only build the inert tree. Supplemental files are outside the Python inventory."""
    from scripts import check_prism

    full = pair.model_copy(deep=True)
    for side in ("base", "head"):
        getattr(full, side).files.update(extra[side])
    runner = check_prism.authored_runner(full)
    for side, data in extra.items():
        for path in data:
            del runner["revisions"][side]["receipt"]["source_sha256"][path]
    runner["extra"] = extra
    return runner


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "fault",
    [
        "none",
        "missing",
        "mixed",
        "empty",
        "license",
        "raw",
        "metadata",
        "tree",
        "truncated",
        "size",
        "extra",
        "source",
        "overlap",
        "digest",
        "unknown",
        "detached",
    ],
)
def test_bad_revisions_cannot_support_either_direction_even_with_matching_pins(cases, side, fault):
    from scripts import horizon_engine, runner_evidence
    from scripts import runner_evidence_check as check

    for name, (sid, inputs, runner, proof) in deepcopy(cases).items():
        pair, old, prior, claims, _ = inputs
        revisions = runner["revisions"]
        record = revisions[side]
        obj = record["receipt"]
        source = getattr(pair, side).files
        path = next(iter(source))
        match fault:
            case "none":
                revisions[side] = None
            case "missing":
                del revisions[side]
            case "mixed":
                revisions[side] = revisions["base" if side == "head" else "head"]
            case "empty":
                revisions[side] = {}
            case "license":
                obj["license"]["text"] += "!"
            case "raw":
                record["raw_commit_base64"] = "broken"
            case "metadata":
                obj["commit"]["message"] += "!"
            case "tree":
                obj["tree"]["tree"].pop()
            case "truncated":
                obj["tree"]["truncated"] = True
            case "size":
                next(e for e in obj["tree"]["tree"] if e["path"] == path)["size"] += 1
            case "extra":
                del runner["extra"][side]
            case "source":
                source[path] += "\n"
            case "overlap":
                runner["extra"][side][path] = source[path]
            case "digest":
                obj["source_sha256"][path] = "0" * 64
            case "unknown":
                obj["commit"]["verified"] = True
            case "detached":
                runner["extra"][side]["tox.ini"] = ""
        pins = horizon_engine.identities(pair, **runner)
        assert runner_evidence.propose(pair, claims, **runner) is None
        result = check.project(pair, old, prior, claims, pins, proof, **runner)
        assert result["checks"][sid]["action"] == ("restore" if name == "cut" else "withhold")
        assert result["order"] == list(old.order)
        assert result["categories"] == old.evidence


@pytest.mark.parametrize(
    "mode", ["late", "double-tree", "repeat-parent", "extra", "missing", "cr", "oversized"]
)
def test_unsupported_raw_headers_decline_even_after_updating_identity(cases, mode):
    from scripts import horizon_engine, prism_effects, prism_guard, runner_evidence
    from scripts import runner_evidence_check as check

    sid, (pair, old, prior, claims, _), runner, proof = deepcopy(cases["cut"])
    head = runner["revisions"]["head"]
    header, message = base64.b64decode(head["raw_commit_base64"]).split(b"\n\n")
    tree, parent, author, committer = header.split(b"\n")
    lines = [tree, parent, author, committer]
    match mode:
        case "late":
            lines.append(lines.pop(1))
        case "double-tree":
            lines.insert(1, tree)
        case "repeat-parent":
            lines.insert(1, parent)
            head["receipt"]["commit"]["parents"] *= 2
        case "extra":
            lines.append(b"additional value")
        case "missing":
            lines.remove(author)
        case "cr":
            lines[2] += b"\r"
        case "oversized":
            lines.append(b"gpgsig " + b"X" * 131072)
    replace_raw(head, b"\n".join(lines) + b"\n\n" + message)
    pins = horizon_engine.identities(pair, **runner)
    if mode != "oversized":
        assert prism_effects.runner(pair, **runner) and prism_guard.runner(pair, **runner)
    assert runner_evidence.propose(pair, claims, **runner) is None
    result = check.project(pair, old, prior, claims, pins, proof, **runner)
    assert result["checks"][sid]["action"] == "restore"
    assert result["checks"][sid]["reason"] != "Missing or altered runner evidence"


def test_merge_parent_order_and_opaque_continuations_are_bound_to_raw_ranges(cases):
    from scripts import evaluate_runner_evidence as study
    from scripts import horizon_engine

    sid, (pair, old, prior, claims, _), runner, _ = deepcopy(cases["add"])
    head = runner["revisions"]["head"]
    header, message = base64.b64decode(head["raw_commit_base64"]).split(b"\n\n")
    second = "2" * 40
    commit = head["receipt"]["commit"]
    commit["parents"].append(dict(sha=second))
    lines = header.split(b"\n")
    lines.insert(2, b"parent " + second.encode())
    lines.extend([b"gpgsig opaque", b" parent continuation", b" end"])
    raw = b"\n".join(lines) + b"\n\n" + message
    replace_raw(head, raw)

    def review():
        pins = horizon_engine.identities(pair, **runner)
        return study.compare(pair, old, prior, claims, pins, **runner)

    result = review()
    assert result["order"] == [sid]
    record = result["evidence"]["sides"]["head"]
    assert record["parents"] == [runner["revisions"]["base"]["receipt"]["commit"]["sha"], second]
    assert [raw[a:b] for _, a, b in record["headers"]] == [
        *lines[:5],
        b"\n".join(lines[5:]),
        message,
    ]
    commit["parents"].reverse()
    assert review()["order"] == []
    lines[1], lines[2] = lines[2], lines[1]
    replace_raw(head, b"\n".join(lines) + b"\n\n" + message)
    assert review()["order"] == []


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "path", [".pytest.ini", "test/pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg"]
)
def test_empty_runner_configuration_needs_an_owned_blob_on_each_side(cases, side, path):
    from scripts import evaluate_runner_evidence as study
    from scripts import horizon_engine

    sid, (pair, old, prior, claims, _), _, _ = deepcopy(cases["cut"])
    runner = recapture(pair, {k: {path: "", "data.txt": "marker"} for k in ("base", "head")})

    def review():
        pins = horizon_engine.identities(pair, **runner)
        return study.compare(pair, old, prior, claims, pins, **runner)

    result = review()
    assert not result["order"]
    inputs = result["evidence"]["sides"][side]["inputs"]
    assert [p for p, role, _, size in inputs if role == "config" and size == 0] == [path]
    assert [p for p, role, _, _ in inputs if role == "supplement"] == ["data.txt"]
    runner["extra"][side][path] = "unowned"
    assert review()["order"] == [sid]
    del runner["extra"][side][path]
    assert review()["order"] == [sid]


@pytest.mark.parametrize("name", ["pytest.toml", ".pytest.toml"])
def test_configuration_outside_the_inherited_contract_is_never_assumed_absent(cases, name):
    from scripts import evaluate_runner_evidence as study
    from scripts import horizon_engine

    sid, (pair, old, prior, claims, _), _, _ = deepcopy(cases["cut"])
    runner = recapture(pair, {"base": {}, "head": {name: ""}})
    for data in ({name: ""}, {}):
        runner["extra"]["head"] = data
        pins = horizon_engine.identities(pair, **runner)
        result = study.compare(pair, old, prior, claims, pins, **runner)
        assert result["order"] == [sid] and result["evidence"] is None


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "damage", ["delete", "offset", "step", "parent", "identity", "role", "file", "reverse", "bool"]
)
def test_independent_checker_rebuilds_the_facts_even_with_a_new_claim_link(
    cases, side, damage, monkeypatch
):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import prism_effects, runner_evidence
    from scripts import runner_evidence_check as check

    def forbidden(*args, **kwargs):
        raise AssertionError("producer used during verification")

    for key in ("_side", "_headers", "propose"):
        monkeypatch.setattr(runner_evidence, key, forbidden)
    monkeypatch.setattr(prism_effects, "runner", forbidden)
    sid, inputs, runner, proof = deepcopy(cases["cut"])
    assert check.project(*inputs, proof, **runner)["order"] == []
    record = proof["sides"][side]
    match damage:
        case "delete":
            del proof["sides"][side]
        case "offset":
            record["headers"][-1][1] += 1
        case "step":
            record["headers"].pop()
        case "parent":
            record["parents"].append("0" * 40)
        case "identity":
            record["identity"] = "0" * 64
        case "role":
            record["inputs"][0][1] = "config"
        case "file":
            record["inputs"].pop()
        case "reverse":
            record["inputs"].reverse()
        case "bool":
            record["headers"][0][1] = False
    proof["links"][sid] = canonical_hash([sid, inputs[3][sid], canonical_hash(proof["sides"])])
    result = check.project(*inputs, proof, **runner)
    assert result["order"] == [sid]
    assert result["checks"][sid]["reason"] == "Missing or altered runner evidence"


@pytest.mark.parametrize(
    "fault", ["missing", "null", "foreign", "partial", "extra", "reverse", "replace"]
)
def test_parent_identity_cannot_be_inferred_from_the_proposal(cases, fault):
    from scripts import runner_evidence_check as check

    sid, (pair, old, prior, claims, pins), runner, proof = deepcopy(cases["add"])
    match fault:
        case "missing":
            pins = {}
        case "null":
            pins = None
        case "foreign":
            pins = cases["cut"][1][-1]
        case "partial":
            del pins["head"]
        case "extra":
            pins["verified"] = True
        case "reverse":
            pins["base"], pins["head"] = pins["head"], pins["base"]
        case "replace":
            pins["base"] = "0" * 64
    result = check.project(pair, old, prior, claims, pins, proof, **runner)
    assert not result["order"] and result["checks"][sid]["action"] == "withhold"


@pytest.mark.parametrize("fault", ["missing", "empty", "flag", "foreign", "null", "stale", "side"])
def test_partial_or_self_signed_evidence_is_insufficient(cases, fault):
    from scripts import runner_evidence_check as check

    sid, inputs, runner, proof = deepcopy(cases["cut"])
    match fault:
        case "missing":
            del proof["links"]
        case "empty":
            proof = {}
        case "flag":
            proof["verified"] = True
        case "foreign":
            proof["links"]["extra"] = proof["links"][sid]
        case "null":
            proof = None
        case "stale":
            proof = cases["add"][3]
        case "side":
            proof["sides"]["head"] = proof["sides"]["base"]
    assert check.project(*inputs, proof, **runner)["order"] == [sid]


def test_individual_links_cannot_transfer_between_tests_and_order_is_restored(cases):
    from dataclasses import replace

    from scripts import runner_evidence
    from scripts import runner_evidence_check as check

    sid, (pair, old, _, claims, pins), runner, _ = deepcopy(cases["cut"])
    kinds = {"first": "direct", "middle": "resolved", "last": "conservative"}
    old = replace(
        old,
        order=("first", "z", sid, "middle", "a", "last"),
        evidence=old.evidence | kinds | {"a": "resolved", "z": "conservative"},
    )
    prior = dict(order=[*kinds, "new"], categories=kinds | {"new": "callable"})
    claims.update(a=claims[sid], z=claims[sid], new={"kind": "callable", "action": "add"})
    proof = runner_evidence.propose(pair, claims, **runner)

    def review(evidence):
        return check.project(pair, old, prior, claims, pins, evidence, **runner)

    assert review(proof)["order"] == prior["order"]
    assert proof["links"]["z"] != proof["links"]["a"]
    proof["links"]["z"] = proof["links"]["a"]
    del proof["links"]["new"]
    result = review(proof)
    assert result["order"] == ["first", "z", "middle", "last"]
    assert result["categories"] == kinds | {"z": "conservative"}
    del claims["a"]
    assert review(proof)["order"] == ["first", "z", "middle", "a", "last"]
    claims[sid] = dict(claims[sid], kind="unrelated")
    assert review(proof)["order"] == list(old.order)
    assert review(None)["categories"] == old.evidence
    assert prior["order"] == [*kinds, "new"] and prior["categories"] == kinds | {"new": "callable"}
    claims["first"] = claims[sid]
    with pytest.raises(ValueError, match="Unrelated"):
        review(proof)


def test_runner_success_cannot_resurrect_a_vetoed_addition_or_drop_a_retained_test(cases):
    from scripts import runner_evidence_check as check

    for _, (pair, old, _, _, pins), runner, proof in cases.values():
        prior = dict(order=list(old.order), categories=old.evidence.copy())
        result = check.project(pair, old, prior, {}, pins, proof, **runner)
        assert result == dict(**prior, checks={})


def test_renaming_and_permuting_files_preserve_outcomes_but_not_foreign_receipts(cases):
    from scripts import check_prism
    from scripts import evaluate_runner_evidence as study
    from scripts import evaluate_source_observation as obs
    from scripts import runner_evidence_check as check

    sid, pair = obs.example(0)
    for rev in (pair.base, pair.head):
        rev.files = {
            p.replace("books", "library"): s.replace("books", "library").replace(
                "inventory", "shelf"
            )
            for p, s in rev.files.items()
        }
    runner = check_prism.authored_runner(pair)
    inputs = study.control(sid, pair, runner)
    one = study.compare(*inputs, **runner)
    assert one["checks"][sid]["action"] == "keep"
    for rev in (pair.base, pair.head):
        rev.files = dict(reversed(rev.files.items()))
    for key in ("extra", "revisions"):
        runner[key] = dict(reversed(runner[key].items()))
    assert one == study.compare(*inputs, **runner)
    assert check.project(*inputs, cases["cut"][3], **runner)["order"] == [sid]


def test_all_authored_controls_replay_with_reversed_source_order():
    from scripts import evaluate_runner_evidence as study

    examples = study.examples(False, None)
    assert examples == study.examples(True, None)
    assert {k: r["action"] for k, r in examples.items()} == {
        "original-null": "restore",
        "cut": "keep",
        "changed-head": "restore",
        "late-parent": "restore",
        "fixture": "keep",
        "null-fixture": "withhold",
    }


@pytest.mark.parametrize("side", ["base", "head"])
def test_empty_sequence_cannot_stand_in_for_an_empty_file_map(cases, side):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import horizon_engine, runner_evidence
    from scripts import runner_evidence_check as check

    sid, (pair, old, prior, claims, _), runner, proof = deepcopy(cases["cut"])
    runner["extra"][side] = []
    pins = horizon_engine.identities(pair, **runner)
    proof["sides"][side]["identity"] = pins[side]
    proof["links"][sid] = canonical_hash([sid, claims[sid], canonical_hash(proof["sides"])])
    assert runner_evidence.propose(pair, claims, **runner) is None
    result = check.project(pair, old, prior, claims, pins, proof, **runner)
    assert result["checks"][sid]["reason"] == "Missing runner inventory"
    assert result["order"] == [sid]


def test_a_missing_supplement_invalidates_its_original_decision_even_if_tree_is_complete(cases):
    from scripts import evaluate_runner_evidence as study
    from scripts import horizon_engine

    sid, (pair, old, prior, claims, _), _, _ = deepcopy(cases["cut"])
    runner = recapture(pair, {"base": {"data.txt": "old"}, "head": {"data.txt": "new"}})
    pins = horizon_engine.identities(pair, **runner)
    assert study.compare(pair, old, prior, claims, pins, **runner)["order"] == []
    runner["extra"]["base"].clear()
    result = study.compare(pair, old, prior, claims, pins, **runner)
    assert result["order"] == [sid]
    assert result["checks"][sid]["reason"] == "base identity mismatch"

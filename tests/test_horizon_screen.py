"""Source-only reproducibility and fail-closed boundaries for the Horizon panel."""

from collections import Counter
from copy import deepcopy
from importlib import import_module
from pathlib import Path
from shutil import copytree
from types import SimpleNamespace

import pytest

pytestmark = pytest.mark.filterwarnings("ignore::SyntaxWarning")


@pytest.fixture
def capture(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.horizon_capture")


@pytest.fixture
def screen(capture):
    return import_module("scripts.horizon_screen")


def project(i, focus="general", name=None):
    return {
        "repository": name or f"org/item{i}",
        "github_id": i,
        "tip": f"{i:040x}",
        "branch": "main",
        "size": 45,
        "commits": 30,
        "test_files": 3,
        "license": "MIT",
        "focus": focus,
    }


def test_metadata_filters_and_deterministic_frame(capture):
    node = dict(
        nameWithOwner="org/item17",
        databaseId=17,
        defaultBranchRef=dict(
            name="main", target=dict(oid=f"{17:040x}", history=dict(totalCount=30))
        ),
        licenseInfo={"spdxId": "MIT"},
        isFork=False,
        isPrivate=False,
        isArchived=False,
        diskUsage=45,
        test=None,
        tests=dict(
            entries=[
                dict(name=p, type="blob")
                for p in ("test.py", "test_1.py", "x_test.py", "test.txt", "test_.py")
            ]
        ),
    )
    assert capture.pin_candidate(node, "general") == project(17)
    for edits in (
        dict(isFork=True),
        dict(isPrivate=True),
        dict(licenseInfo=None),
        dict(defaultBranchRef=None),
        dict(defaultBranchRef={"name": "main", "target": None}),
        dict(tests=None),
        dict(diskUsage=501),
    ):
        assert isinstance(capture.pin_candidate(node | edits, "general"), str)
    group = [project(i) for i in range(1, 11)]
    other = [project(12, "guards"), project(14, "runner"), project(15, "callable")]
    repeated = [project(11, "runner", "other/ITEM2"), project(3, "callable")]
    blocked = capture.pin_keys(group[0])
    pins, dropped = capture.select([{"pins": [*group, *other, *repeated]}], blocked)
    assert pins == sorted(group[1:], key=capture.order_key) + [*other[1:], other[0]]
    assert dropped == {"prior": 1, "repeat_identity": 2}
    other[0]["test_files"] = 4
    with pytest.raises(ValueError, match="bounds"):
        capture.select([{"pins": other}], blocked)


def test_query_attempts_and_panel_exhaustion(capture, monkeypatch):
    calls = []

    def offline(command, **kwargs):
        calls.append((command, kwargs))
        if len(calls) == 1:
            raise capture.subprocess.TimeoutExpired(command, 45)
        return SimpleNamespace(returncode=1)

    monkeypatch.setattr(capture.time, "sleep", lambda _: None)
    monkeypatch.setattr(capture.subprocess, "run", offline)
    result = capture.query_one("general", "test query")
    assert result["attempts"] == ["timeout", "query_error", "query_error"]
    assert not result["pins"] and not result["excluded"]
    assert len(calls) == 3
    assert all(cmd[-1] == "term=test query" and opts["timeout"] == 45 for cmd, opts in calls)
    monkeypatch.setattr(capture, "published_keys", set)
    monkeypatch.setattr(capture, "terms", lambda i: [(str(i), "general", "test query")])
    data = dict(panels=1, queries={"0": result}, earlier_matches=[], excluded={})
    with pytest.raises(ValueError, match="stopping"):
        capture.verify_metadata(data)
    data.update(panels=len(capture.PERIODS), queries={str(i): result for i in range(4)})
    assert capture.verify_metadata(data) == []
    data["queries"]["0"] = result | {"attempts": []}
    with pytest.raises(ValueError, match="retrieval"):
        capture.verify_metadata(data)


def test_transport_is_bare_pinned_and_bounded(capture, tmp_path, monkeypatch):
    calls = []

    def fake(argv, **kwargs):
        calls.append((argv, kwargs))
        return SimpleNamespace(returncode=128)

    monkeypatch.setattr(capture.subprocess, "run", fake)
    monkeypatch.setattr(capture.time, "sleep", lambda n: None)
    path = tmp_path / "new.git"
    assert capture.transport(path, project(1)) == ["exit_128"] * 3
    assert len(calls) == 4 and "--bare" in calls[0][0]
    for command, options in calls[1:]:
        assert "fetch" in command and "--depth=41" in command
        assert "http.followRedirects=false" in command and "core.hooksPath=/dev/null" in command
        assert command[-2:] == ["https://github.com/org/item1.git", project(1)["tip"]]
        assert options["env"]["GIT_CONFIG_GLOBAL"] == "/dev/null"
        assert not options.get("shell")
    with pytest.raises(FileExistsError):
        capture.transport(path, project(1))
    for name in ("x/.../repo", "x/..", "x/y;file", "x/\ny"):
        with pytest.raises(ValueError):
            capture.transport(path, project(1, name=name))
    assert len(calls) == 4


def test_primary_requires_room_and_supported_mechanism(screen):
    counts = Counter({"plugin": 5})
    assert screen.primary(["plugin", "guard"], "enriched", counts) == "guard"
    assert screen.primary(["ordinary", "companion"], "general", counts) == "ordinary"
    for tags in (["plugin"], ["ordinary"], ["companion"], ["guard", "guard"], ["unknown"]):
        with pytest.raises(ValueError):
            screen.primary(tags, "enriched", counts)


def test_unresolved_adjudication_and_incomplete_review_rejected(screen):
    first = {"c": {"t": {"label": "unaffected", "rationale": "Only bypasses"}}}
    other = deepcopy(first)
    other["c"]["t"]["label"] = "uncertain"
    diff = screen.disagreements(first, other)
    assert diff == {"c": {"t": ["unaffected", "uncertain"]}}
    with pytest.raises(ValueError):
        screen.reconcile(first, other, {})
    resolved = {"c": {"t": {"label": "uncertain", "rationale": "The alias is opaque."}}}
    assert screen.reconcile(first, other, resolved) == {"c": {"t": "uncertain"}}
    with pytest.raises(ValueError):
        screen.reconcile(first, other, {"c": {"t": {"label": "affected", "rationale": ""}}})
    with pytest.raises(ValueError):
        screen.disagreements(first, {"c": {}})
    with pytest.raises(ValueError):
        screen.reconcile(first, first, resolved)


def test_population_and_payloads(screen):
    inputs = import_module("scripts.semantic_inputs")
    bundle = screen.checked()
    _, notes, result, reviews = bundle
    assert result["pairs"] == result["leads"] + sum(result["excluded"].values())
    assert (result["projects"], result["attempts"], result["pairs"]) == (340, 339, 10220)
    assert result["decisions"] == {"eligible": 26, "excluded": 327, "skipped": 29}
    assert result["unused"] == {"general": 1, "enriched": 1}
    assert result["independent_review"] == "agent"
    assert (result["agreements"], result["disagreements"]) == (290, 16)
    assert result["direct_edits"] == 13
    assert set(screen.KINDS) <= set(result["coverage"])
    assert result["overlapping_projects"] == 0
    assert result["human_review"] == "pending" and result["unclassified"] == []
    labels = screen.label_sets()
    assert set(labels) == {"first", "second", "adjudicated"}
    assert Counter(note["population"] for note in notes.values()) == {
        "horizon-general": 13,
        "horizon-enriched": 13,
    }
    assert {
        name: Counter(v for rows in cases.values() for v in rows.values())
        for name, cases in labels.items()
    } == {
        "first": dict(affected=141, unaffected=150, uncertain=15),
        "second": dict(affected=146, unaffected=156, uncertain=4),
        "adjudicated": dict(affected=146, unaffected=147, uncertain=13),
    }
    for (cid, _, pair, rows, meta), note, kwargs in inputs.screened(screen, bundle):
        assert note == notes[cid] and rows == note["labels"] and not meta
        assert note["population"] in {"horizon-general", "horizon-enriched"}
        raw = screen.read(screen.DATA, cid + ".json")
        assert pair.model_dump(mode="json", exclude={"label"}) == raw["inputs"]
        assert kwargs["capture"] == {k: raw[k] for k in ("license", "review_data", "revisions")}
        assert kwargs["capture"]["review_data"] == reviews[cid]
        for field, label in (("reaches", "affected"), ("bypasses", "unaffected")):
            sid = note["operation"][field]
            row = rows[sid]
            assert not row["direct_edit"] and row["label"] == label and all(row["spans"].values())
            assert {mapping[cid][sid] for mapping in labels.values()} == {label}
        for mapping in labels.values():
            assert set(mapping[cid]) == set(rows)


def test_ledger_refuses_fork_shortcut_and_reordered_history(screen, monkeypatch):
    ledger = screen.read(screen.DATA, "search.json")
    pins = screen.projects()
    assert [p["focus"] for p in pins] == (
        ["general"] * 140 + ["runner", "callable", "guards"] * 65 + ["guards"] * 5
    )
    assert len({p["repository"].casefold().split("/")[-1] for p in pins}) == 340
    assert len({p["github_id"] for p in pins}) == 340
    assert len({p["tip"] for p in pins}) == 340
    monkeypatch.setattr(screen, "projects", lambda: pins)
    record = next(rec for rec in ledger["repositories"] if not rec.get("overlap", True))
    with monkeypatch.context() as m:
        m.setattr(screen, "previous", lambda: {record["tip"]: "earlier/fork"})
        with pytest.raises(ValueError, match="overlap"):
            screen.check_search(ledger)
    record["chain"].reverse()
    with pytest.raises(ValueError):
        screen.check_search(ledger)
    ledger["repositories"].pop()
    with pytest.raises(ValueError, match="frame"):
        screen.check_search(ledger)


def test_blind_pack_and_manifest_integrity(screen, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cid = next(iter(screen.read(screen.DATA, "blind.json")["cases"]))
    pack = screen.blind_pack(cid)
    assert set(pack) == {"case", "operation", "tests", "blind_sha256"}
    assert set(pack["operation"]) == {"base", "head"}
    assert all(set(row) == {"direct_edit", "spans"} for row in pack["tests"].values())
    with pytest.raises(ValueError, match="Unknown"):
        screen.blind_pack("../annotations")
    copy = copytree(screen.DATA, tmp_path / "screen")
    monkeypatch.setattr(screen, "DATA", copy)
    (copy / "extra.json").write_text("{}")
    with pytest.raises(ValueError, match="inventory"):
        screen.checked()
    (copy / "second.json").write_text("{}")
    assert screen.blind_pack(cid) == pack
    with pytest.raises(ValueError, match="drift"):
        screen.checked()
    with pytest.raises(ValueError, match="drift"):
        screen.label_sets()
    (copy / f"{cid}.json").write_text("{}")
    with pytest.raises(ValueError, match="drift"):
        screen.blind_pack(cid)


def test_operation_needs_a_real_syntax_change_and_complete_span(screen):
    case = {
        "inputs": {
            "base": {"files": {"lib.py": "def f():\n    return 1\n"}},
            "head": {"files": {"lib.py": "def f():\n    return 2\n"}},
        }
    }
    op = dict.fromkeys(("base", "head"), ["lib.py", 2, 2])
    before, after = screen.operation_key(case, op)
    assert before != after
    with pytest.raises(ValueError, match="complete"):
        screen.operation_key(case, dict(op, base=["lib.py", 2, 3]))
    case["inputs"]["head"] = {"files": {"lib.py": "def f():\n    return 1 # comment\n"}}
    with pytest.raises(ValueError, match="Unchanged"):
        screen.operation_key(case, op)


@pytest.mark.parametrize(
    "attempts,stop",
    [
        (["ok", "ok"], "root"),
        (["timeout"], "unavailable"),
        (["exit_128"] * 3 + ["ok"], "root"),
        (["ok"] * 3, "unavailable"),
    ],
)
def test_attempts_cannot_disappear_or_restart_after_success(screen, attempts, stop):
    with pytest.raises(ValueError, match="acquisition"):
        screen.check_attempts({"attempts": attempts, "stop": stop, "reason": "Transport failure"})


def test_partial_or_oversized_records_do_not_replace_prior_metadata(capture, tmp_path):
    path = tmp_path / "receipt.json"
    capture.store(path, {"attempts": ["timeout"]})
    with pytest.raises(FileExistsError):
        capture.store(path, {"attempts": ["ok"]})
    with pytest.raises(ValueError, match="Oversize"):
        capture.store(path, {"extra": "x" * 4_000_000})
    assert capture.read(tmp_path, path.name) == {"attempts": ["timeout"]}


def test_prior_identity_blocked_before_transport(capture, tmp_path, monkeypatch):
    blocked = ({"org/old", "old"}, {project(3)["tip"]})
    monkeypatch.setattr(capture, "older_receipts", lambda: blocked)
    monkeypatch.setattr(capture, "transport", lambda *_: pytest.fail("Unexpected network access"))
    pins = [project(1, name="org/Old"), project(2, name="another/OLD"), project(3)]
    capture.acquire(tmp_path, pins)
    for i, pin in enumerate(pins, 1):
        row = capture.read(tmp_path, f"p{i:03}.ledger")
        assert row == capture.prior_rejection(pin, blocked)
        assert row["attempts"] == [] and row["stop"] == "prior_identity"
    assert capture.prior_rejection(project(4), blocked) is None


def test_frozen_reviewer_metadata_and_disputes(screen):
    first = screen.read(screen.DATA, "annotations.json")
    second = screen.read(screen.DATA, "second.json")
    reconciliation = screen.read(screen.DATA, "adjudication.json")
    for key, value in (
        ("author", screen.AUTHOR),
        ("blind_sha256", "0" * 64),
        ("human_review", "approved"),
    ):
        with pytest.raises(ValueError, match="Reviewer metadata"):
            screen.verify_reviews(first, second | {key: value}, reconciliation)
    with pytest.raises(ValueError, match="Disagreement record"):
        screen.verify_reviews(first, second, reconciliation | {"disagreements": {}})
    with pytest.raises(ValueError, match="Adjudication cases"):
        screen.verify_reviews(first, second, reconciliation | {"decisions": {}})
    cid, sid = next(
        (cid, sid)
        for cid, note in first["cases"].items()
        for sid, row in note["labels"].items()
        if row["direct_edit"]
    )
    second["cases"][cid][sid]["label"] = "uncertain"
    with pytest.raises(ValueError, match="Invalid second review"):
        screen.verify_reviews(first, second, reconciliation)


def test_support_ranges_must_exist_and_view_is_readable(screen, monkeypatch):
    first = screen.read(screen.DATA, "annotations.json")
    cid = next(iter(screen.read(screen.DATA, "adjudication.json")["decisions"]))
    monkeypatch.setattr(screen, "checked", lambda: ([], first["cases"], {}, {}))
    pack = screen.review_pack(cid)
    context = pack["context"]
    assert pack["human_review"] == "pending"
    pack["source"]["case"]["repository"] = "project\x1b[0m\u202e"
    rendered = screen.review_text(pack)
    assert all(c.isprintable() or c == "\n" for c in rendered)
    for term in ("base operation", "head operation", "Reconciled", "pending human review"):
        assert term in rendered
    screen.check_context(pack["source"]["case"], context)
    context["ranges"][0][2][0] = 0
    with pytest.raises(ValueError, match="supporting range"):
        screen.check_context(pack["source"]["case"], context)


def test_blank_human_worksheet_has_no_suggested_label(screen, monkeypatch):
    cases = {"sample": {"tests": {"tests/test_a.py::test_b": {}}}}
    monkeypatch.setattr(screen, "blind_cases", lambda: cases)
    monkeypatch.setattr(screen, "blind_pack", cases.get)
    result = screen.worksheet(human=True)
    assert result["author"] == "" and result["human_review"] == "pending"
    assert result["cases"] == {"sample": {"tests/test_a.py::test_b": dict(label="", rationale="")}}


def test_case_rejects_false_control_or_moved_cohort(screen):
    ledger = screen.read(screen.DATA, "search.json")
    pin = screen.read(screen.DATA, "frame.json")[0]
    row = next(
        entry
        for entry in ledger["repositories"][0]["pairs"]
        if entry.get("review", {}).get("decision") == "eligible"
    )
    cid = row["review"]["id"]
    note = screen.read(screen.DATA, "annotations.json")["cases"][cid]
    case = screen.read(screen.DATA, cid + ".json")
    with pytest.raises(ValueError, match="population"):
        screen.check_case(cid, pin, row, case, note | {"population": "horizon-enriched"})
    note["operation"]["bypasses"] = note["operation"]["reaches"]
    with pytest.raises(ValueError, match="unaffected control"):
        screen.check_case(cid, pin, row, case, note)

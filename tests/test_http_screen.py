"""Reject incomplete source screens and corrupt holdout metadata."""

from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.http_screen")


def test_source_screen_allows_sync_and_requires_unchanged_control(screen):
    tests = b"def test_call(): pass\ndef test_other(): pass\n"
    base = {"test_ops.py": tests, "ops.py": b"def retry(): return 0"}
    head = {**base, "ops.py": b"def retry(): return 1"}
    assert screen.screen(base, head) == ["ops.py"]
    assert screen.screen(base, {**head, "test_ops.py": tests + b"\n"}) == ["ops.py"]
    assert (
        screen.screen(base, {**head, "test_ops.py": tests.replace(b"other", b"ctrl")})
        == "insufficient_unchanged"
    )
    assert screen.screen(base, {**base, "ops.py": b"def retry(): return 0 # retry"}) == (
        "no_retry_edit"
    )
    assert screen.screen(base, {**head, "more.py": b"!"}) == "parse_error"


def test_frame_and_review_order(screen):
    a, b = (screen.projects(g) for g in ("a", "b"))
    assert (len(a), len(b)) == (18, 36)
    with pytest.raises(ValueError, match="stage"):
        screen.projects("../b")
    with pytest.raises(ValueError, match="frame"):
        screen.check_search("a", {"group": "a", "repositories": []})


@pytest.fixture
def draft(screen):
    root = screen.DATA / "group-a"
    cid = "resilient_delay"
    case = screen.budget.read(root, cid + ".json")
    records = screen.budget.read(root, "labels.json")["fresh"][cid]
    operation = screen.budget.read(root, "operations.json")["cases"][cid]
    pin, row = screen.check_search("a", screen.budget.read(root, "search.json"))[0][cid]
    return case, records, pin, row, cid, {"policy": screen.budget.CURRENT_POLICY}, operation


@pytest.mark.parametrize(
    ("defect", "error"),
    [
        ("source", "Source blob"),
        ("missing", "complete supported"),
        ("sha", "SHA256"),
        ("license", "license"),
        ("review", "provenance"),
        ("annotation", "annotation"),
        ("overlap", "separate bypass"),
        ("range", "range"),
        ("unclassified", "labels"),
        ("operation", "changed production"),
        ("metadata", "metadata"),
    ],
)
def test_invalid_capture_refused_before_ranking(screen, draft, defect, error):
    case, records, *_, operation = draft
    receipt = case["revisions"]["head"]["receipt"]
    path = operation["head"][0]
    if defect == "source":
        case["inputs"]["head"]["files"][path] += "#"
    elif defect == "missing":
        del case["inputs"]["head"]["files"][path]
    elif defect == "sha":
        receipt["source_sha256"][path] = "0" * 64
    elif defect == "license":
        receipt["license"]["text"] += "x"
    elif defect == "review":
        case["review_data"]["base"].clear()
    elif defect == "annotation":
        operation["bypasses"] = operation["reaches"]
    elif defect == "overlap":
        case["trace"]["bypass"]["test"] = operation["reaches"]
    elif defect == "range":
        case["trace"]["affected"]["head"][2] = 5000
    elif defect == "unclassified":
        del records[operation["reaches"]]
    elif defect == "operation":
        for side, i in (("base", 5), ("head", 6)):
            operation[side] = case["trace"]["affected"][side] = ["tests/test_retry.py", i, i]
    else:
        case["change_url"] = "invalid"
    with pytest.raises(ValueError, match=error):
        screen.check_case(*draft)


def test_stage_a_counts_and_revision_order(screen):
    rows, result = screen.checked("a", {"policy": screen.budget.CURRENT_POLICY})
    assert (result["projects"], result["pairs"], result["leads"], result["reviewed"]) == (
        18,
        722,
        34,
        11,
    )
    assert result["labels"] == {"affected": 165, "unaffected": 33}
    assert len(rows) == 4
    for _, _, pair, records, _ in rows:
        raw = [
            {p: s.encode() for p, s in snapshot.files.items()}
            for snapshot in (pair.base, pair.head)
        ]
        assert screen.screen(*raw) == screen.screen(*(dict(reversed(m.items())) for m in raw))
        assert all(r["label"] == "affected" for r in records.values() if r["direct_edit"])


@pytest.mark.parametrize("defect", ["review", "stop", "order", "root", "cycle", "duplicate"])
def test_invalid_ledger(screen, defect):
    ledger = screen.budget.read(screen.DATA / "group-a", "search.json")
    records = ledger["repositories"]
    project = records[0]
    rows = project["pairs"]
    leads = [r for r in rows if isinstance(r["screen"], list)]
    if defect == "review":
        leads[0]["review"]["reason"] = " "
    elif defect == "stop":
        leads[-1]["review"]["decision"] = "excluded"
    elif defect == "order":
        records.reverse()
    elif defect == "root":
        project["stop"] = "root"
    elif defect == "cycle":
        rows[-1]["base"] = rows[0]["head"]
    else:
        ledger["selected"] *= 2
    with pytest.raises(ValueError):
        screen.check_search("a", ledger)


def test_unreviewed_addition_and_metadata_drift(screen, monkeypatch, tmp_path):
    import json
    from shutil import copytree

    root = tmp_path / "screen"
    copytree(screen.DATA / "group-a", root / "group-a")
    for path in screen.PLAN:
        (root / path).write_bytes((screen.DATA / path).read_bytes())
    monkeypatch.setattr(screen, "DATA", root)
    (root / "group-a" / "unknown.json").write_text("{}")
    with pytest.raises(ValueError, match="Unexpected"):
        screen.verify("a")
    (root / "group-a" / "unknown.json").unlink()
    path = root / "group-a" / "labels.json"
    labels = json.loads(path.read_text())
    labels["independent_review"] = "complete"
    path.write_text(json.dumps(labels))
    with pytest.raises(ValueError, match="Frozen"):
        screen.verify("a")


def test_forged_review_status_does_not_pass_inner_validation(screen, monkeypatch):
    read = screen.budget.read

    def forged(directory, name):
        data = read(directory, name)
        if name == "labels.json":
            data["independent_review"] = "approved"
        return data

    monkeypatch.setattr(screen.budget, "read", forged)
    with pytest.raises(ValueError, match="Review metadata"):
        screen.verify("a")


def test_unopened_or_invalid_validation_stage(screen, monkeypatch, tmp_path):
    monkeypatch.setattr(screen, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Missing receipt"):
        screen.verify("b")
    (tmp_path / "group-b.sha256").write_text("incomplete")
    with pytest.raises(ValueError, match="Invalid validation manifest"):
        screen.verify("b")


def test_duplicate_providers_declined(screen, draft):
    case = draft[0]
    with pytest.raises(ValueError, match="Shared retry"):
        screen.prior.distinct_providers([case, case])


def test_stage_b_counts_and_controls(screen):
    rows, result = screen.checked("b", {"policy": screen.budget.CURRENT_POLICY})
    assert (result["projects"], result["pairs"], result["leads"], result["reviewed"]) == (
        36,
        1867,
        45,
        17,
    )
    assert result["labels"] == {"affected": 315, "unaffected": 147, "uncertain": 18}
    assert result["unclassified"] == []
    assert len(rows) == 6
    assert sum(r["direct_edit"] for _, _, _, records, _ in rows for r in records.values()) == 72
    assert result["freeze_sha256"] == (
        "bf8456d18079452570457d2c46ab62f512a69e9a0f63f64906daed32d17e06dd"
    )


def test_mirror_duplicate_proof_requires_over_100_distinct_test_ids(screen):
    adapter = import_module("scripts.replay_screen_mirrors")
    source = "".join(f"def test_{i}(): pass\n" for i in range(100)).encode()
    ordinary = {"tests/test_many.py": source}
    assert adapter.mirror_definitions(ordinary) == screen.definitions(ordinary)
    repeated = {
        "tests/test_many.py": source + b"def test_0(): pass\n",
        "helper.py": b"def test_101(): pass\n",
        "tests/test_more.py": b"if condition:\n    def test_extra(): pass\n",
    }
    assert adapter.ordinary_test_count(repeated) == 100
    with pytest.raises(ValueError, match="Ambiguous duplicate"):
        adapter.mirror_definitions(repeated)
    repeated["tests/test_more.py"] = b"class Group:\n    async def test_0(self): pass\n"
    assert adapter.ordinary_test_count(repeated) == 101
    assert adapter.mirror_definitions(repeated) == "review_size"
    with pytest.raises(ValueError, match="Ambiguous duplicate"):
        screen.definitions(repeated)


def test_mirror_adapter_propagates_unrelated_failure_and_restores_reader(screen, monkeypatch):
    adapter = import_module("scripts.replay_screen_mirrors")
    original = screen.definitions

    def fail(files):
        raise ValueError("Malformed input")

    def mirror_check(group, mirrors):
        assert screen.definitions is adapter.mirror_definitions
        screen.definitions({})

    monkeypatch.setattr(adapter, "definitions", fail)
    monkeypatch.setattr(screen, "verify", lambda group: {})
    monkeypatch.setattr(screen, "mirror_check", mirror_check)
    with pytest.raises(ValueError, match="Malformed input"):
        adapter.replay("b", Path("."))
    assert screen.definitions is original


def test_selected_providers_distinct_from_earlier_retry_captures(screen):
    import ast

    def functions(source):
        return [
            n
            for n in ast.walk(ast.parse(source))
            if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)
        ]

    previous = set()
    for path in (
        "async-dispatch-v1/aioretry_policy.json",
        "retry-wrappers-v1/backoff_limits.json",
        "retry-cells-v1/riprova_timeout.json",
        "policy-transfer-v1/group-a/aiohttp_methods.json",
        "policy-transfer-v1/group-b/httpx_retry_sleep.json",
    ):
        root = screen.DATA.parents[1] / path
        prior = screen.budget.read(root.parent, root.name)
        for revision in prior["inputs"].values():
            for source in revision["files"].values():
                previous.update(ast.dump(node) for node in functions(source))
    assert len(previous) == 552
    for group in ("a", "b"):
        root = screen.DATA / ("group-" + group)
        for cid in screen.budget.read(root, "search.json")["selected"]:
            case = screen.budget.read(root, cid + ".json")
            for side in ("base", "head"):
                path, start, end = case["trace"]["affected"][side]
                scopes = [
                    n
                    for n in functions(case["inputs"][side]["files"][path])
                    if n.lineno <= start <= end <= n.end_lineno
                ]
                provider = min(scopes, key=lambda n: n.end_lineno - n.lineno)
                assert ast.dump(provider) not in previous

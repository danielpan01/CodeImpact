"""Reachability and independent evidence for a literal store_true CLI switch."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.corpus import CorpusCase
from codeimpact.evaluate import validate_report

V8 = Path(__file__).resolve().parents[1] / "datasets/real-v8"
CASE = "identify_env_shebang"
CLI = "tests/cli_test.py"
PRODUCTION = "identify/identify.py"
TARGETS = {f"{CLI}::test_identify_cli_filename_only{suffix}" for suffix in ("", "_unidentified")}


def request():
    return CorpusCase.model_validate_json((V8 / f"cases/{CASE}.json").read_bytes()).request


def vendor_trees():
    provenance = json.loads((V8 / f"provenance/{CASE}.json").read_bytes())
    return tuple(
        next(
            row["sha"]
            for row in provenance[rev]["tree"]["tree"]
            if row["path"] == "identify/vendor"
        )
        for rev in ("base", "head")
    )


def rows(req, **kwargs):
    report = analyze(req, **kwargs)
    validate_report(req, report)
    return {r.symbol: r.model_dump(mode="json") for r in report.recommendations}


def test_filename_only_dispatch_and_retained_evidence():
    req = request()
    old = json.loads((V8 / "first-result.json").read_bytes())["evidence"][CASE]["merged"]
    baseline = {r["symbol"]: r for r in old["recommendations"]}
    for target in TARGETS:
        assert baseline[target]["evidence_path"] == [
            target,
            "identify/cli.py::main",
            "identify/cli.py::<module>",
            f"{PRODUCTION}::<module>",
        ]
        assert baseline[target]["path_revision"] == "both"
        assert baseline[target]["score"] == 30
    candidate = rows(req, vendor_trees=vendor_trees())
    assert candidate == {sid: row for sid, row in baseline.items() if sid not in TARGETS}
    for sid in (
        f"{CLI}::test_identify_cli",
        f"{CLI}::test_file_not_found",
        "tests/identify_test.py::test_parse_shebang_from_file_does_not_exist",
        "tests/identify_test.py::test_tags_from_path_file_with_shebang_executable",
    ):
        assert candidate[sid] == baseline[sid]


def test_uncertified_snapshot_keeps_eager_import_fallback():
    assert TARGETS <= rows(request()).keys()


@pytest.mark.parametrize("side", ["base", "head"])
def test_import_must_be_established_in_both_revisions(side):
    trees = list(vendor_trees())
    trees[side == "head"] = None
    assert TARGETS <= rows(request(), vendor_trees=tuple(trees)).keys()


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (CLI, "('setup.py', '--filename-only')", "argv"),
        (CLI, "('setup.py', '--filename-only')", "('--', '--filename-only')"),
        (CLI, "('setup.py', '--filename-only')", "('setup.py', *flags)"),
        ("identify/cli.py", "action='store_true'", "action='store_false'"),
        ("identify/cli.py", "func = identify.tags_from_filename", "func = identify.tags_from_path"),
        (PRODUCTION, "ret = set()", "parse_shebang(path)\n    ret = set()"),
        (PRODUCTION, "WS_RE = re.compile", "parse_shebang(None)\nWS_RE = re.compile"),
        (CLI, "from identify import cli", "from identify import cli\ncli.main = other"),
    ],
)
def test_unproved_call_or_binding_retains_fallback(path, old, new):
    req = request()
    for side in (req.base, req.head):
        assert old in side.files[path]
        side.files[path] = side.files[path].replace(old, new)
    assert f"{CLI}::test_identify_cli_filename_only" in rows(req, vendor_trees=vendor_trees())


def test_independent_changed_call_keeps_its_own_path():
    req = request()
    for i, side in enumerate((req.base, req.head)):
        side.files[CLI] = (
            side.files[CLI].replace(
                "ret = cli.main(('setup.py', '--filename-only'))",
                "watch()\n    ret = cli.main(('setup.py', '--filename-only'))",
            )
            + f"\ndef watch():\n    return {i}\n"
        )
    sid = f"{CLI}::test_identify_cli_filename_only"
    result = rows(req, vendor_trees=vendor_trees())[sid]
    assert result["evidence_path"] == [sid, CLI + "::watch"]
    assert result["path_revision"] == "both"


def test_visible_data_only_import_closes_fallback_without_tree_metadata():
    req = request()
    for side in (req.base, req.head):
        side.files["identify/vendor/__init__.py"] = ""
        side.files["identify/vendor/licenses.py"] = "LICENSES = (('unit', 'text'),)\n"
    assert TARGETS.isdisjoint(rows(req))


def test_switch_and_test_identity_are_derived_from_source():
    req = request()
    for side in (req.base, req.head):
        side.files["identify/cli.py"] = (
            side.files["identify/cli.py"]
            .replace("--filename-only", "--by-name")
            .replace("args.filename_only", "args.by_name")
        )
        side.files[CLI] = (
            side.files[CLI]
            .replace("--filename-only", "--by-name")
            .replace("def test_identify_cli_filename_only(", "def test_by_name(")
        )
    assert f"{CLI}::test_by_name" not in rows(req, vendor_trees=vendor_trees())


def test_one_sided_parser_change_keeps_both_fallbacks():
    req = request()
    req.head.files["identify/cli.py"] = req.head.files["identify/cli.py"].replace(
        "action='store_true'", "action='store_false'"
    )
    assert TARGETS <= rows(req, vendor_trees=vendor_trees()).keys()


def test_visible_effectful_initializer_takes_precedence_over_a_tree_hint():
    req = request()
    req.head.files["identify/vendor/__init__.py"] = "install_import_hook()"
    req.head.files["identify/vendor/licenses.py"] = "LICENSES = ()"
    assert TARGETS <= rows(req, vendor_trees=vendor_trees()).keys()


@pytest.mark.parametrize("path", ["identify/vendor/licenses.py", "setup.cfg", "tox.ini"])
def test_altered_import_or_collection_blobs_cannot_certify_dispatch(path):
    from codeimpact.github import Tree, import_data_tree

    data = json.loads((V8 / f"provenance/{CASE}.json").read_bytes())["head"]["tree"]
    tree = Tree.model_validate(data)
    assert import_data_tree(tree) == vendor_trees()[1]
    next(e for e in tree.tree if e.path == path).sha = "0" * 40
    assert import_data_tree(tree) is None


def test_worker_uses_trusted_git_metadata_and_rejects_upload_metadata():
    import asyncio

    from pydantic import ValidationError

    from codeimpact.execution import WorkerRunner
    from codeimpact.models import AnalysisRequest

    req = request()
    report = asyncio.run(WorkerRunner().run(req, vendor_trees=vendor_trees())).report
    validate_report(req, report)
    assert TARGETS.isdisjoint({row.symbol for row in report.recommendations})
    with pytest.raises(ValidationError, match="Extra inputs"):
        AnalysisRequest.model_validate(req.model_dump() | {"vendor_trees": vendor_trees()})


@pytest.mark.parametrize("side", ["base", "head"])
def test_local_git_tree_and_snapshot_export_have_distinct_evidence(monkeypatch, tmp_path, side):
    from codeimpact import cli

    req = request()
    provenance = json.loads((V8 / f"provenance/{CASE}.json").read_bytes())
    files = getattr(req, side).files
    prov = provenance[side]
    expected_sha = prov["commit"]["sha"]
    records = [
        f"{e['mode']} {e['type']} {e['sha']}\t{e['path']}".encode() for e in prov["tree"]["tree"]
    ]
    blobs = {
        e["sha"]: files[e["path"]].encode() for e in prov["tree"]["tree"] if e["path"] in files
    }

    def read(_, operation, *args):
        if operation == "ls-tree":
            assert args == ("-rzt", "--full-tree", expected_sha)
            return b"\0".join(records) + b"\0"
        mode, oid = args
        assert operation == "cat-file"
        return str(len(blobs[oid])).encode() if mode == "-s" else blobs[oid]

    monkeypatch.setattr(cli, "git", read)
    snapshot, certificate = cli.snapshot_and_tree(tmp_path, expected_sha)
    assert snapshot.model_dump() == {"files": files}
    assert certificate == vendor_trees()[0]

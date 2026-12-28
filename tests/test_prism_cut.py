"""Closed-body withdrawals must account for the entire startup and consumer."""

from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import blob_hash


@pytest.fixture(autouse=True)
def path(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def parent(pair):
    from scripts import atlas_engine, http_dispatch
    from scripts.scope_study import ranges

    report = analyze(pair)
    evidence = http_dispatch.witnesses(report)
    return atlas_engine.Parent(
        tuple(evidence),
        {s: evidence[s]["kind"] for s in evidence},
        tuple(c.model_dump(mode="json") for c in report.changes),
        ranges(report.edges),
        {},
        (),
        evidence,
    )


def capture(snapshots):
    # These authored receipts exercise the isolated cut grammar. The outer
    # experiment authenticates real Git commits before invoking this layer.
    revisions = {}
    for side, files in snapshots.items():
        entries = [
            dict(
                path=p, type="blob", mode="100644", size=len(t.encode()), sha=blob_hash(t.encode())
            )
            for p, t in files.items()
        ]
        revisions[side] = dict(
            receipt=dict(
                tree=dict(tree=entries, sha=side, truncated=False),
                commit=dict(tree=dict(sha=side)),
            )
        )
    pair = AnalysisRequest.model_validate({k: dict(files=v) for k, v in snapshots.items()})
    return pair, dict(extra={"base": {}, "head": {}}, revisions=revisions)


def samples(kind="selector", name="coupon", reverse=False):
    snapshots = {}
    for side in ("base", "head"):
        if kind == "empty":
            files = {
                "store/__init__.py": "from . import stock\n",
                "store/stock.py": (
                    f"def {name}(codes):\n"
                    "    buckets = {}\n"
                    "    if len(list(codes)) == 0:\n"
                    "        buckets[0] = 'none'\n"
                    "    else:\n"
                    f"        for code in {'codes' if side == 'head' else 'codes[0]'}:\n"
                    "            buckets[code] = 'available'\n"
                    "    return buckets\n"
                ),
                "tests/test_stock.py": (
                    "import unittest\n"
                    "from store import stock\n"
                    "class TestLists(unittest.TestCase):\n"
                    "    def test_preview(self):\n"
                    "        inventory = []\n"
                    f"        result = stock.{name}(inventory)\n"
                    "        self.assertEqual(result, {0:'none'})\n"
                    "class TestOther(unittest.TestCase):\n"
                    "    def test_loaded(self):\n"
                    f"        stock.{name}([{'2' if side == 'head' else '1'}])\n"
                ),
            }
            sid = "tests/test_stock.py::TestLists.test_preview"
        else:
            files = {
                "src/notes/__init__.py": "from .values import convert\n",
                "src/notes/values.py": (
                    f"def {name}(value):\n"
                    f"    return value + {3 if side == 'head' else 2}\n"
                    "def trim(value):\n"
                    "    return value\n"
                    "def convert(value, style='plain'):\n"
                    "    if not value:\n"
                    "        return 0\n"
                    "    elif style == 'plain':\n"
                    "        return trim(value)\n"
                    "    else:\n"
                    f"        return {name}(value)\n"
                ),
                "tests/test_values.py": (
                    "import pytest\n"
                    "from notes.values import *\n"
                    "def test_preview():\n"
                    + (
                        "    assert trim(1) == 1\n"
                        if kind == "disjoint"
                        else "    assert convert(1) == 1\n"
                    )
                    + "def test_loaded():\n"
                    + "    assert convert(2, 'full') >= 2\n"
                    + (
                        "@pytest.mark.parametrize('item', [(1,), (2,)])\n"
                        "def test_sizes(item):\n"
                        "    assert convert(item, 'full')\n"
                        if side == "head"
                        else ""
                    )
                ),
            }
            sid = "tests/test_values.py::test_preview"
        snapshots[side] = dict(sorted(files.items(), reverse=reverse))
    return snapshots, sid


def claims(snapshots, sid, cold=False):
    from scripts import prism_cut, prism_cut_check

    pair, kwargs = capture(snapshots)
    old = parent(pair)
    assert sid in old.order
    rows = prism_cut.infer(pair, old, old.order, {sid}, cold=cold, **kwargs)
    if sid in rows:
        prism_cut_check.verify(pair, old, sid, rows[sid], **kwargs)
    return rows


@pytest.mark.parametrize("kind", ["selector", "empty", "disjoint"])
@pytest.mark.parametrize("name", ["coupon", "translate"])
def test_renamed_closed_call(kind, name):
    snapshots, sid = samples(kind, name)
    result = claims(snapshots, sid)
    assert result[sid]["action"] == "remove"
    for side in ("before", "after"):
        record = result[sid][side]
        assert record["cut"] == kind
        assert record["target"].endswith("::" + name)
        assert record["expression"] == record["steps"][-1]["site"]
        assert record["steps"][0]["symbol"] == sid
    assert claims(*samples(kind, name, reverse=True), cold=True) == result


@pytest.mark.parametrize(
    ("kind", "path", "needle", "change"),
    [
        ("selector", "values", "style='plain'", "style='heavy'"),
        ("selector", "values", "if not value", "style='other'\n    if not value"),
        ("selector", "values", "return 0", "return coupon(2)"),
        ("selector", "values", "return value\n", "return coupon(value)\n"),
        ("selector", "values", "return value\n", "return open(__file__).read()\n"),
        ("selector", "values", "return value\n", "return globals()['coupon'](value)\n"),
        ("selector", "values", "return value\n", "return (lambda: coupon(2))()\n"),
        ("selector", "values", "return value\n", "return open('notes/values.py').read()\n"),
        ("selector", "test_values", "convert(1)", "convert(1, **opts)"),
        ("selector", "test_values", "convert(1)", "convert(1, style='full')"),
        ("selector", "test_values", "convert(1)", "convert(1) + coupon(5)"),
        ("selector", "test_values", "convert(1)", "next(coupon(2))"),
        ("selector", "test_values", "convert(1)", "convert(coupon(1))"),
        ("selector", "test_values", "convert(1)", "test_loaded()"),
        ("selector", "test_values", "import pytest", "import pytest\npytest_plugins = ['y']"),
        ("selector", "test_values", "test_preview()", "test_preview(monkeypatch)"),
        ("selector", "test_values", "def test_preview", "@pytest.fixture\ndef test_preview"),
        ("selector", "test_values", "import *", "import *\nconvert = coupon"),
        ("selector", "test_values", "import *", "import *\ndef setup_module(): coupon(1)"),
        ("empty", "test_stock", "inventory = []", "inventory = [1]"),
        ("empty", "test_stock", "inventory = []", "inventory = iter(())"),
        ("empty", "test_stock", "inventory = []", "inventory = []\n        inventory.append(9)"),
        ("empty", "test_stock", "result =", "stock.coupon([1])\n        result ="),
        ("empty", "test_stock", "inventory = []", "__a = []\n        _TestLists__a = [1]"),
        ("empty", "stock", "== 0", "!= 0"),
        ("empty", "stock", "buckets = {}", "buckets = {}\n    codes.append(1)"),
        ("empty", "stock", "buckets = {}", "buckets = {}\n    list = lambda _: [1]"),
        ("empty", "stock", "buckets = {}", "buckets = {}\n    yield None"),
    ],
)
def test_critical_prerequisite_is_checked_by_both_passes(kind, path, needle, change):
    from scripts import prism_cut, prism_cut_check

    snapshots, sid = samples(kind)
    row = claims(snapshots, sid)[sid]
    for files in snapshots.values():
        member = next(k for k in files if k.endswith(f"/{path}.py"))
        assert needle in files[member]
        files[member] = files[member].replace(needle, change)
        if change.startswith("__a"):
            files[member] = files[member].replace("coupon(inventory)", "coupon(__a)")
    pair, kwargs = capture(snapshots)
    old = parent(pair)
    assert not prism_cut.infer(pair, old, old.order, {sid}, **kwargs)
    with pytest.raises(ValueError):
        prism_cut_check.verify(pair, old, sid, row, **kwargs)


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("conftest.py", "import pytest\n@pytest.fixture(autouse=True)\ndef auto(): pass"),
        ("src/notes/__init__.py", "from .values import coupon\ncoupon(1)\n"),
        ("src/notes/coupon.py", "from .values import *"),
        ("pytest.py", "from notes.values import coupon\ncoupon(1)"),
    ],
)
def test_one_side_new_owner_blocks_cut(side, key, value):
    from scripts import prism_cut, prism_cut_check

    snapshots, sid = samples()
    row = claims(snapshots, sid)[sid]
    snapshots[side][key] = value
    pair, kwargs = capture(snapshots)
    old = parent(pair)
    assert not prism_cut.infer(pair, old, old.order, {sid}, **kwargs)
    with pytest.raises(ValueError):
        prism_cut_check.verify(pair, old, sid, row, **kwargs)


@pytest.mark.parametrize("kind", ["selector", "empty", "disjoint"])
def test_proof_tampering_and_missing_configuration(kind):
    from scripts import prism_cut, prism_cut_check

    snapshots, sid = samples(kind)
    pair, kwargs = capture(snapshots)
    old = parent(pair)
    row = claims(snapshots, sid)[sid]
    for key in ("expression", "steps", "cut", "operations", "target"):
        invalid = deepcopy(row)
        invalid["after"][key] = None
        with pytest.raises(ValueError):
            prism_cut_check.verify(pair, old, sid, invalid, **kwargs)
    kwargs["extra"]["base"]["pyproject.toml"] = '[tool.pytest.ini_options]\naddopts="-p custom"'
    assert not prism_cut.infer(pair, old, old.order, {sid}, **kwargs)
    with pytest.raises(ValueError):
        prism_cut_check.verify(pair, old, sid, row, **kwargs)


def file_examples():
    snapshots, sid = samples("disjoint")
    for files in snapshots.values():
        files["src/notes/values.py"] = (
            "import os\n"
            + files["src/notes/values.py"]
            + "def normalize(item):\n"
            + "    path = os.path.abspath(os.path.normpath(item))\n"
            + "    return path\n"
            + "def read_note(raw):\n"
            + "    final = normalize(raw)\n"
            + "    with open(final,'r') as stream:\n"
            + "        return stream.read()\n"
        )
        files["tests/test_values.py"] = files["tests/test_values.py"].replace(
            "trim(1)", "read_note('records.txt')"
        )
    return snapshots, sid


@pytest.mark.parametrize(
    "fault", ["altered", "shadowed", "wrong_layout", "invalid_row", "alias", "early"]
)
def test_observed_file_must_be_untouched_and_confined(fault):
    from scripts import prism_cut, prism_cut_check

    snapshots, sid = file_examples()
    row = claims(snapshots, sid)[sid]
    assert any("records.txt" in s["detail"] for s in row["before"]["steps"])
    for files in snapshots.values():
        test = "tests/test_values.py"
        helper = "src/notes/values.py"
        if fault == "shadowed":
            files[helper] = (
                files[helper]
                .replace(
                    "def normalize(item):",
                    "def normalize(item, path='src/notes/values.py'):\n    if False:",
                )
                .replace("    path = os.", "        path = os.")
            )
        elif fault == "wrong_layout":
            files[test] = files[test].replace("records.txt", "src/notes/values.py")
        elif fault == "invalid_row":
            files[test] = (
                files[test]
                .replace("'item', [(1,), (2,)]", "'item,count', [(1,), (2,)]")
                .replace("test_sizes(item)", "test_sizes(item,count)")
            )
        elif fault == "alias":
            files[helper] = files[helper].replace("return path", "path = __file__\n    return path")
        elif fault == "early":
            files[helper] = files[helper].replace(
                "    path = os.", "    return __file__\n    path = os."
            )
    pair, kwargs = capture(snapshots)
    if fault == "altered":
        kwargs["revisions"]["head"]["receipt"]["tree"]["tree"].append(
            dict(path="records.txt", type="blob", mode="100644", size=1, sha=blob_hash(b"x"))
        )
    old = parent(pair)
    assert not prism_cut.infer(pair, old, old.order, {sid}, **kwargs)
    with pytest.raises(ValueError):
        prism_cut_check.verify(pair, old, sid, row, **kwargs)


def test_observation_receipt_and_detached_edge():
    from scripts import prism_cut_check

    snapshots, sid = file_examples()
    row = claims(snapshots, sid)[sid]
    pair, kwargs = capture(snapshots)
    old = parent(pair)
    assert row["before"]["data"] == {"records.txt": None}
    divergent = deepcopy(row)
    divergent["after"]["data"]["records.txt"] = "f" * 40
    with pytest.raises(ValueError):
        prism_cut_check.verify(pair, old, sid, divergent, **kwargs)
    old.edges["fake"] = [
        "tests/test_values.py::<module>",
        "import",
        "new.py::<module>",
        [],
        [[1, 1, 1, 1]],
    ]
    with pytest.raises(ValueError):
        prism_cut_check.verify(pair, old, sid, row, **kwargs)


def test_edited_loader_or_more_calls_exhausting_bound_stay_selected():
    from scripts import prism_cut, prism_cut_check

    snapshots, sid = samples("disjoint")
    row = claims(snapshots, sid)[sid]
    for files in snapshots.values():
        path = "tests/test_values.py"
        files[path] = files[path].replace(
            "    assert trim", "    trim(0)\n" * 19 + "    assert trim"
        )
    pair, kwargs = capture(snapshots)
    old = parent(pair)
    assert not prism_cut.infer(pair, old, old.order, {sid}, **kwargs)
    with pytest.raises(ValueError):
        prism_cut_check.verify(pair, old, sid, row, **kwargs)


def test_original_unnecessary_selections_and_protected_controls():
    """Exercise the complete supported panel with authenticated original graph inputs."""
    import json

    from scripts import atlas_engine, horizon_inputs, prism_cut, prism_cut_check
    from scripts.prism_effects import runner

    cases = json.loads((horizon_inputs.DATA / "fresh-first.json").read_bytes())["cases"]
    selected_fp = {}
    removed = {}
    for cid, case in cases.items():
        source = json.loads((horizon_inputs.DATA / f"screen/{cid}.json").read_bytes())
        pair = AnalysisRequest.model_validate(source["inputs"])
        old = atlas_engine.Parent.from_reference(case["reference"]["reference"])
        kwargs = dict(extra=source["review_data"], revisions=source["revisions"])
        picks = set(case["orders"]["combined"]) - set(case["direct"])
        for sid in picks:
            if case["labels"][sid] == "unaffected":
                selected_fp[cid, sid] = old.witnesses[sid]["kind"]
        rows = prism_cut.infer(pair, old, tuple(case["labels"]), picks, **kwargs)
        if rows:
            assert runner(pair, **kwargs)
            for sid, row in rows.items():
                prism_cut_check.verify(pair, old, sid, row, **kwargs)
                removed[cid, sid] = row["after"]["cut"]
    assert len(selected_fp) == 45
    assert len([k for k, v in selected_fp.items() if v == "resolved"]) == 11
    assert removed.keys() <= selected_fp.keys()
    assert removed == {
        ("horizon_088", "tests/test_srt_equalizer.py::test_load_srt"): "disjoint",
        ("horizon_088", "tests/test_srt_equalizer.py::test_load_srt_file_not_found"): "disjoint",
        ("horizon_088", "tests/test_srt_equalizer.py::test_path_validation_security"): "disjoint",
        ("horizon_088", "tests/test_srt_equalizer.py::test_split_subtitle"): "selector",
        ("horizon_088", "tests/test_srt_equalizer.py::test_split_subtitle_halving"): "selector",
        (
            "horizon_333",
            "tests/test_queryset_utils.py::TestMakeMockInBulkDict.test_make_mock_in_bulk_dict_empty_args",
        ): "empty",
    }

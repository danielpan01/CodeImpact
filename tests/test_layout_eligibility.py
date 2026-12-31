"""A dotted graph key must have one physical owner and a compatible package chain."""

from pathlib import Path

import pytest

from codeimpact import analyzer
from codeimpact.models import AnalysisRequest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def request_pair(base, head=None):
    return AnalysisRequest(base={"files": base}, head={"files": base if head is None else head})


def store(parent, child, *, package="shop"):
    def files(amount):
        paths = {p: "" for p in parent}
        paths[child] = f"def sale(): return {amount}\n"
        paths["test_app.py"] = "from shop.cart import sale\ndef test_x(): sale()\n"
        return {p.replace("shop", package): t.replace("shop", package) for p, t in paths.items()}

    return request_pair(files(1), files(2))


@pytest.mark.parametrize(
    "parent,child,reason",
    [
        (["shop.py"], "shop/cart.py", "module-parent"),
        (["shop/__init__.py"], "src/shop/cart.py", "split-package"),
        ([], "shop.cart.py", "noncanonical"),
    ],
)
def test_flat_key_uniqueness_is_insufficient_for_a_resolved_call(
    parent, child, reason, monkeypatch
):
    from scripts import prism_events

    pair = store(parent, child)
    assert prism_events.layout(pair) == {}
    edge = ("test_app.py::test_x", child + "::sale", "call")
    assert all(edge in analyzer.build_index(snap).edges for snap in (pair.base, pair.head))

    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    def forbidden(*args, **kwargs):
        raise AssertionError("ineligible input reached graph construction")

    monkeypatch.setattr(analyzer, "build_index", forbidden)
    verdict, report = check.review(pair, layout.propose(pair))
    assert report is None and verdict["status"] == "incompatible"
    for side in ("base", "head"):
        [problem] = verdict["issues"][side]
        assert problem["kind"] == reason
        assert problem["paths"] == sorted([*parent, child])


def test_frozen_horizon_pair_is_unavailable_with_both_owners_in_both_revisions():
    import json

    from scripts import (
        horizon_screen,
    )
    from scripts import (
        layout_eligibility as layout,
    )
    from scripts import (
        layout_eligibility_check as check,
    )

    path = "horizon_082.json"
    freeze = horizon_screen.sealed_files()
    assert path in freeze
    record = json.loads((horizon_screen.DATA / path).read_bytes())
    pair = AnalysisRequest.model_validate(record["inputs"])
    problem = dict(
        kind="duplicate", module="sockslib", paths=["sockslib.py", "sockslib/__init__.py"]
    )
    for snapshot in (pair.base, pair.head):
        with pytest.raises(ValueError, match="Ambiguous module layout"):
            analyzer.build_index(snapshot)
    expected = dict(status="incompatible", issues={"base": [problem], "head": [problem]})
    assert check.review(pair, layout.propose(pair)) == (expected, None)


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "paths, name",
    [
        (["src/__init__.py", "__init__.py", "src.py"], ""),
        (["src/a.py", "a.py", "a/__init__.py", "src/a/__init__.py"], "a"),
        (["pkg.sub.py", "pkg/sub.py", "pkg/sub/__init__.py"], "pkg.sub"),
        (["a/src/z.py", "src/a/src/z.py"], "a.src.z"),
        ([".hidden.py", "src/.hidden.py"], ".hidden"),
        (["路径.py", "路径/__init__.py"], "路径"),
    ],
)
def test_every_competitor_is_preserved_on_the_affected_side(paths, name, side):
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = request_pair({"other.py": ""})
    getattr(pair, side).files.update(dict.fromkeys(paths, ""))
    proof = layout.propose(pair)
    verdict = check.verify(pair, proof)
    assert verdict["status"] == "incompatible"
    assert list(verdict["issues"]) == [side]
    assert [p for p in verdict["issues"][side] if p["kind"] == "duplicate"] == [
        dict(kind="duplicate", module=name, paths=sorted(paths))
    ]
    getattr(pair, side).files = dict(reversed(getattr(pair, side).files.items()))
    assert layout.propose(pair) == proof and check.verify(pair, proof) == verdict


@pytest.mark.parametrize("name", ["shop", "warehouse", "仓库"])
@pytest.mark.parametrize("root", ["", "src/"])
def test_parent_checks_cross_namespace_gaps_and_respect_component_boundaries(name, root):
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    other = "" if root else "src/"
    paths = [
        root + name + ".py",
        root + name + "/deep/cart.py",
        root + name + "per/deep/cart.py",
        root + name + "2.py",
        other + name + "/deep/more/__init__.py",
    ]
    pair = request_pair(dict.fromkeys(paths, ""))
    results = check.verify(pair, layout.propose(pair))
    for side in ("base", "head"):
        assert {tuple(p["paths"]) for p in results["issues"][side]} == {
            tuple(sorted((paths[0], paths[1]))),
            tuple(sorted((paths[0], paths[4]))),
        }
    pair = request_pair({root + name + "/__init__.py": "", "x.py": "", paths[1]: "", paths[2]: ""})
    assert check.verify(pair, layout.propose(pair)) == dict(status="eligible", changes=[])
    pair.head.files[paths[4]] = ""
    assert check.verify(pair, layout.propose(pair))["issues"] == {
        "head": [
            dict(
                kind="split-package",
                module=name,
                paths=sorted([root + name + "/__init__.py", paths[4]]),
            )
        ]
    }


@pytest.mark.parametrize(
    "path,key,role",
    [
        ("src/__init__.py", "", "root"),
        ("__init__.py", "", "root"),
        ("src/src.py", "src", "module"),
        ("pkg/src/child.py", "pkg.src.child", "module"),
        ("src/pkg/__init__.py", "pkg", "package"),
        ("a/__init__/__init__.py", "a.__init__", "package"),
        ("src/tools/a-b.py", "tools.a-b", "path-only"),
        (".github/task.py", ".github.task", "path-only"),
        (".py", ".py", "path-only"),
        ("src/.py", ".py", "path-only"),
        ("src/工具.py", "工具", "module"),
    ],
)
def test_graph_names_match_the_shipped_index_even_for_non_import_spelling(path, key, role):
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = request_pair({path: "# data only\n"})
    assert analyzer.module_name(path) == key
    proof = layout.propose(pair)
    assert proof["base"]["owners"] == {
        key: [dict(path=path, kind=role, root="src" if path.startswith("src/") else ".")]
    }
    assert check.verify(pair, proof) == dict(status="eligible", changes=[])


@pytest.mark.parametrize(
    "path", ["a.b.py", "a.b/c.py", "a/b.c/__init__.py", "src.py", "src/ab.c.py"]
)
def test_keys_without_a_matching_ordinary_owner_are_incompatible(path):
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = request_pair({path: ""})
    verdict = check.verify(pair, layout.propose(pair))
    assert verdict["issues"]["base"] == [
        dict(kind="noncanonical", module=analyzer.module_name(path), paths=[path])
    ]


def test_same_key_new_revision_different_path_never_connects_snapshots():
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = store([], "shop/cart.py")
    pair.head.files["src/shop/cart.py"] = pair.head.files.pop("shop/cart.py")
    verdict, report = check.review(pair, layout.propose(pair))
    assert verdict == dict(
        status="eligible",
        changes=[dict(module="shop.cart", base="shop/cart.py", head="src/shop/cart.py")],
    )
    [recommendation] = report.recommendations
    assert "shop/cart.py::sale" in report.removed
    assert recommendation.path_revision == "before"
    assert recommendation.evidence_path == ["test_app.py::test_x", "shop/cart.py::sale"]
    assert report.model_dump(exclude={"stats"}) == analyzer.analyze(pair).model_dump(
        exclude={"stats"}
    )


def test_added_removed_and_package_replacement_are_description_only():
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = request_pair({"p.py": "", "src/old.py": ""}, {"p/__init__.py": "", "new.py": ""})
    result = check.verify(pair, layout.propose(pair))
    assert result == dict(
        status="eligible",
        changes=[
            dict(module="new", base=None, head="new.py"),
            dict(module="old", base="src/old.py", head=None),
            dict(module="p", base="p.py", head="p/__init__.py"),
        ],
    )


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "damage",
    [
        "missing",
        "wrong-side",
        "delete",
        "role",
        "origin",
        "path",
        "identity",
        "collapse",
        "order",
        "ignore",
        "moved",
        "source",
        "self-signed",
    ],
)
def test_tampering_cannot_clear_a_layout_stop(side, damage, monkeypatch):
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = store(["shop.py", "shop/__init__.py"], "shop/cart.py")
    proof = layout.propose(pair)
    info = proof[side]
    owners = info["owners"]["shop"]
    match damage:
        case "missing":
            del proof[side]
        case "wrong-side":
            proof[side] = proof["base" if side == "head" else "head"]
        case "delete":
            owners.pop()
        case "role":
            owners[0]["kind"] = "package"
        case "origin":
            owners[0]["root"] = "src"
        case "path":
            owners[0]["path"] = "src/shop.py"
        case "identity":
            info["identity"] = "0" * 64
        case "collapse":
            del info["owners"]["shop.cart"]
        case "order":
            owners.reverse()
        case "ignore":
            info["issues"].clear()
        case "moved":
            info["issues"][0]["paths"].pop()
        case "source":
            getattr(pair, side).files["test_app.py"] += "# altered\n"
        case "self-signed":
            proof["eligible"] = True

    def forbidden(*args, **kwargs):
        raise AssertionError("invalid layout reached analysis")

    monkeypatch.setattr(analyzer, "analyze", forbidden)
    assert check.review(pair, proof) == (dict(status="unverified"), None)


def test_checker_does_not_reuse_production_mapping_or_producer(monkeypatch):
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = store(["shop/__init__.py"], "shop/cart.py")
    proof = layout.propose(pair)
    monkeypatch.setattr(layout, "module_name", lambda path: "wrong." + path[:-3])
    corrupted = layout.propose(pair)

    def forbidden(*args, **kwargs):
        raise AssertionError("checker reused the producer")

    monkeypatch.setattr(layout, "_inventory", forbidden)
    monkeypatch.setattr(layout, "propose", forbidden)
    monkeypatch.setattr(analyzer, "module_name", forbidden)
    assert check.verify(pair, proof)["status"] == "eligible"
    for bad in (corrupted, None, {}, {"status": "eligible"}, True):
        assert check.verify(pair, bad) == dict(status="unverified")


def test_equal_files_still_require_two_revision_identities():
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = request_pair({"foo.py": "x=1"})
    proof = layout.propose(pair)
    assert proof["base"]["identity"] != proof["head"]["identity"]
    proof["head"] = proof["base"]
    assert check.verify(pair, proof) == dict(status="unverified")


@pytest.mark.parametrize(
    "bad",
    [
        "/root.py",
        "../p.py",
        "pkg//a.py",
        "a\\b.py",
        "x.py:other.py",
        "x\0.py",
        "a.txt",
        "a" * 500 + ".py",
    ],
)
def test_mutated_paths_cannot_bypass_snapshot_validation(bad):
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = request_pair({"ok.py": ""})
    proof = layout.propose(pair)
    pair.head.files[bad] = ""
    assert layout.propose(pair) is None
    assert check.review(pair, proof) == (dict(status="unverified"), None)


def test_bounded_preflight_never_parses_or_imports_the_snapshots(monkeypatch):
    import ast

    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    def forbidden(*args, **kwargs):
        raise AssertionError("parsed a source during preflight")

    pair = request_pair({f"src/x{i}.py": "unparseable text (" for i in range(300)})
    with monkeypatch.context() as patch:
        patch.setattr(ast, "parse", forbidden)
        proof = layout.propose(pair)
        assert check.verify(pair, proof)["status"] == "eligible"
        pair.head.files["overflow.py"] = ""
        assert layout.propose(pair) is None
        assert check.verify(pair, proof) == dict(status="unverified")


def test_seven_examples_distinguish_unavailable_from_a_valid_empty_result():
    from scripts import evaluate_layout_eligibility as study

    cases = study.examples()
    assert cases == study.examples(reverse=True)
    assert cases["empty"] == dict(status="eligible", changes=[], order=[], evidence=[])
    assert cases["package"]["order"] == cases["moved"]["order"] == ["test_app.py::test_x"]
    assert cases["package"]["evidence"][0]["revision"] == "both"
    assert cases["moved"]["evidence"][0]["revision"] == "before"
    for key in ("dotted-file", "duplicate", "module-parent", "split-package"):
        assert set(cases[key]) == {"status", "issues"} and cases[key]["status"] == "incompatible"


def panel():
    from codeimpact.real_evaluate import canonical_hash

    original = request_pair({"a.py": "", "src/a.py": ""})
    bad = request_pair({"tests/data/file.launch.py": ""})
    good = request_pair({"test_plain.py": "def test_plain(): pass\n"})
    cases = {}
    sources = []
    note = dict(population="group", labels={})
    for cid, pair in (("unavailable", original), ("unsupported", bad), ("empty", good)):
        if cid != "unavailable":
            cases[cid] = dict(
                orders=dict(combined=[]),
                inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
                labels={},
                direct=[],
            )
        sources.append(((cid, "", pair, {}, {}), note, {}))
    competitors = {k: {"a": ["a.py", "src/a.py"]} for k in ("base", "head")}
    missing = {"unavailable": dict(competitors=competitors, **note)}
    return dict(cases=cases, unavailable=missing), sources


def test_preflight_precedes_the_order_join_preserving_the_entire_population(monkeypatch):
    from codeimpact.real_evaluate import canonical_hash
    from scripts import evaluate_layout_eligibility as study

    parent, items = panel()

    def only_supported(pair, case, kwargs):
        assert case is parent["cases"]["empty"]
        return [], 0

    monkeypatch.setattr(study, "_prior", only_supported)
    result = study.compare(parent, items)
    assert result == study.compare(parent, reversed(items), reverse=True)
    assert result["eligible"] == 1 and result["entries"] == 0 and len(result["results"]) == 3
    assert result["orders_sha256"] == canonical_hash({"empty": []})
    assert result["unavailable"] == ["unavailable", "unsupported"]
    assert result["historical"]["cases"] == 2
    assert result["newly_unavailable"] == ["unsupported"]
    assert result["historical"]["orders_sha256"] == canonical_hash({"empty": [], "unsupported": []})


@pytest.mark.parametrize(
    "fault", ["extra", "missing", "detached", "owner", "labels", "malformed", "overlap"]
)
def test_comparison_rejects_inventory_drift(monkeypatch, fault):
    from scripts import evaluate_layout_eligibility as study

    parent, items = panel()
    monkeypatch.setattr(study, "_prior", lambda *args: ([], 0))
    match fault:
        case "extra":
            items.append(items[0])
        case "missing":
            items.pop()
        case "detached":
            items[1][0][2].base.files["different.py"] = ""
        case "owner":
            parent["unavailable"]["unavailable"]["competitors"]["base"]["a"].pop()
        case "labels":
            parent["unavailable"]["unavailable"]["labels"] = {"extra": "affected"}
        case "malformed":
            monkeypatch.setattr(study.layout, "propose", lambda pair: None)
        case "overlap":
            parent["cases"]["unavailable"] = {}
    with pytest.raises(ValueError):
        study.compare(parent, items)


def test_unrelated_labels_do_not_affect_owner_inventory():
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    pair = store(["shop/__init__.py"], "shop/cart.py")
    proof = layout.propose(pair)
    pair.label = "a different review"
    assert layout.propose(pair) == proof and check.verify(pair, proof)["status"] == "eligible"
    pair.head.files["src/shop/cart.py"] = pair.head.files["shop/cart.py"]
    assert check.verify(pair, proof)["status"] == "unverified"
    assert check.verify(pair, layout.propose(pair))["status"] == "incompatible"


def test_producer_and_checker_agree_on_nested_and_interleaved_owners():
    from scripts import layout_eligibility as layout
    from scripts import layout_eligibility_check as check

    paths = [
        "a/__init__.py",
        "src/a/b/__init__.py",
        "src/a/b/c.py",
        "a-b.py",
        "a/b/d.py",
        "ab/__init__.py",
        "ab/x.py",
        "b.py",
        "b/c/d.py",
        "b/c/e.py",
        "x.y/z.py",
        "x/__init__.py",
    ]
    pair = request_pair(dict.fromkeys(paths, ""))
    findings = check.verify(pair, layout.propose(pair))["issues"]["head"]
    assert [(f["module"], f["kind"]) for f in findings] == [
        ("a", "split-package"),
        ("a.b", "split-package"),
        ("b", "module-parent"),
        ("b", "module-parent"),
        ("x", "split-package"),
        ("x.y.z", "noncanonical"),
    ]

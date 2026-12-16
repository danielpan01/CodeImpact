"""Audit ULID's fixture-supplied Api receiver separately from provider mock behavior."""

import argparse
import ast
import json

from codeimpact.equality import body
from codeimpact.package_methods import audited_setup
from codeimpact.real_evaluate import require
from scripts import evaluate_export_equality as equality
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_real_bound_alias as ulid
from scripts.evaluate_data_read_ties import pinned
from scripts.frozen_v8 import export_equality_analyzer as analyzer

DATA = budget.ROOT / "datasets/ulid-mock-api-v1"
FIRST = "1e97703f0dcb19dc5b2608527a7e0a1b1b90f1708d1b9a760849aae9e502a51d"
BASE = "b85fda2a71100e1729a6a77c0e937885602ca2f7"
HEAD = "c111067b72b38d105f4cda991d29d65a77ce0d03"
CLIENT = "tests/test_api_api.py"
OWNER = "ulid/api/api.py"
PREFIX = CLIENT + "::test_api_new_calls_provider_"
OLD = [PREFIX + "randomness", PREFIX + "timestamp"]
NEW = PREFIX + "new"


def function(fn, args, statements, *, fixture=False):
    """Check every executable statement, including the first operation before each assertion."""
    require(isinstance(fn, ast.FunctionDef), "Missing or ambiguous function binding")
    decorators = ["pytest.fixture(scope='function')"] if fixture else []
    require(
        [ast.unparse(d) for d in fn.decorator_list] == decorators
        and ast.unparse(fn.args) == args
        and [ast.unparse(s) for s in body(fn)] == statements,
        f"Unexpected signature, setup or dispatch in {fn.name}",
    )
    return {
        "range": [fn.decorator_list[0].lineno if fixture else fn.lineno, fn.end_lineno],
        "parameters": args,
        "statements": [{"line": s.lineno, "text": ast.unparse(s)} for s in body(fn)],
    }


def provider_targets(bindings, production):
    """Resolve the spec and possible side-effect targets without simulating Mock."""
    package = "ulid/providers/__init__.py"
    spec = bindings.binding("ulid/providers/base.py", "Provider")
    default = bindings.binding("ulid/providers/default.py", "Provider")
    alias = bindings.binding(package, "Provider")
    instance = bindings.binding(package, "DEFAULT")
    require(
        isinstance(spec, ast.ClassDef)
        and isinstance(default, ast.ClassDef)
        and [ast.unparse(b) for b in default.bases] == ["base.Provider"]
        and isinstance(alias, ast.Assign)
        and ast.unparse(alias) == "Provider = base.Provider"
        and isinstance(instance, ast.Assign)
        and ast.unparse(instance) == "DEFAULT = default.Provider()",
        "Provider spec or default drift",
    )

    def methods(cls):
        return {
            n.name: [n.lineno, n.end_lineno] for n in cls.body if isinstance(n, ast.FunctionDef)
        }

    base_methods, default_methods = methods(spec), methods(default)
    parts = {"timestamp", "randomness"}
    require(
        set(default_methods) == parts
        and set(base_methods) == (parts | {"new"} if production == HEAD else parts),
        "Provider method inventory drift",
    )
    return {"base.Provider": base_methods, "default.Provider": default_methods}


def trace(snapshot, *, production, tests):
    """Check one pinned source combination. These observations never become graph edges."""
    require((production, tests) in {(BASE, BASE), (HEAD, BASE), (HEAD, HEAD)}, "Invalid origins")
    index = analyzer.build_index(snapshot)
    bindings = index.partials
    require(bindings is not None, "Missing source bindings")
    imports = {}
    for name, target in (
        ("pytest", "pytest"),
        ("providers", "ulid.providers"),
        ("Api", "ulid.api.api.Api"),
    ):
        stmt = bindings.binding(CLIENT, name)
        require(
            stmt is not None and bindings.imports[CLIENT].get(name) == (target, stmt),
            f"Ambiguous {name} import",
        )
        imports[name] = {"source": target, "line": stmt.lineno}

    cls = bindings.binding(OWNER, "Api")
    method = index.syntax.get(ulid.METHOD)
    require(
        bindings.modules.get("ulid.api.api") == OWNER
        and isinstance(cls, ast.ClassDef)
        and not (cls.bases or cls.keywords or cls.decorator_list)
        and isinstance(method, ast.FunctionDef)
        and method in cls.body,
        "Missing or replaced Api.new",
    )
    constructor = function(
        index.syntax.get(OWNER + "::Api.__init__"),
        "self, provider: providers.Provider",
        ["self.provider = provider"],
    )
    dispatch = (
        [
            "timestamp = self.provider.timestamp()",
            "randomness = self.provider.randomness(timestamp)",
        ]
        if production == BASE
        else ["timestamp, randomness = self.provider.new()"]
    )
    real_method = function(method, "self", [*dispatch, "return ulid.ULID(timestamp + randomness)"])

    # This checks the complete production initializer and collection inventory,
    # including conftest and fixture bodies. It excludes the method and test bodies.
    require(
        audited_setup(bindings.trees, None, "ulid", OWNER, cls, method),
        "Ambiguous fixture registration, initialization or method replacement",
    )
    configured = ["timestamp", "randomness"]
    if tests == HEAD:
        configured.insert(0, "new")
    provider = function(
        bindings.binding(CLIENT, "mock_provider"),
        "mocker",
        [
            "provider = mocker.Mock(spec=providers.Provider)",
            *(
                f"provider.{name} = mocker.Mock(side_effect=providers.DEFAULT.{name})"
                for name in configured
            ),
            "return provider",
        ],
        fixture=True,
    )
    receiver = function(
        bindings.binding(CLIENT, "mock_api"),
        "mock_provider",
        ["return Api(mock_provider)"],
        fixture=True,
    )
    calls = {}
    for sid in [NEW] if tests == HEAD else OLD:
        name = sid.removeprefix(PREFIX)
        randomness = name == "randomness"
        arg = "mocker.ANY" if randomness else ""
        calls[sid] = function(
            bindings.binding(CLIENT, sid.split("::")[1]),
            "mocker, mock_api" if randomness else "mock_api",
            ["mock_api.new()", f"mock_api.provider.{name}.assert_called_once_with({arg})"],
        )
    return {
        "production_revision": production,
        "test_revision": tests,
        "imports": imports,
        "mock_provider": provider,
        "mock_api": receiver,
        "calls": calls,
        "Api.__init__": constructor,
        "Api.new": real_method,
        "provider_methods": provider_targets(bindings, production),
        "provider_new_explicitly_configured": "new" in configured,
    }


def sources(case, pairs):
    commits = {k: v["receipt"]["commit"] for k, v in case["revisions"].items()}
    require(
        commits["base"]["sha"] == BASE
        and commits["head"]["sha"] == HEAD
        and commits["head"]["parents"] == [{"sha": BASE}],
        "Revision or parent drift",
    )
    plugin = case["review_data"]["base"]["requirements/test.txt"].splitlines()[8:15]
    require(
        plugin == case["review_data"]["head"]["requirements/test.txt"].splitlines()[8:15],
        "Plugin requirements drift",
    )
    full, isolated = pairs["full"], pairs["production_only"]
    require(
        full.base == isolated.base
        and full.base.files == case["inputs"]["base"]["files"]
        and full.head.files == case["inputs"]["head"]["files"]
        and isolated.head.files
        == full.base.files
        | {path: text for path, text in full.head.files.items() if path.startswith("ulid/")},
        "Projection drift",
    )
    return {
        "requirements/test.txt:9-15": plugin,
        "shared_base": trace(full.base, production=BASE, tests=BASE),
        "production_only_head": trace(isolated.head, production=HEAD, tests=BASE),
        "full_head": trace(full.head, production=HEAD, tests=HEAD),
    }


def ranking(scope, pair, settings, records, prior):
    report = analyzer.analyze(pair, **settings)
    budget.validate_report(pair, report, indexer=analyzer.build_index)
    digest = budget.stable_digest(report)
    require(digest == prior["report_sha256"], "Equality report drift")
    full = scope == "full"
    side = "head" if full else "base"
    labels = {sid: r["label"] for sid, r in records.items() if r["spans"][side]}
    rows = {r.symbol: r.model_dump(mode="json") for r in report.recommendations}
    view = ulid.competition(labels, rows)
    reference = prior["whole_head"]
    require(
        view["budgets"] == {k: b["after"] for k, b in reference["budgets"].items()}
        and view["uncapped"]["counts"] == reference["uncapped"],
        "Whole-head budget drift",
    )
    observed = [NEW] if full else OLD
    require(
        {sid for sid in rows if sid.startswith(PREFIX)} == set(observed)
        and ulid.METHOD in report.changed
        and all(labels[sid] == "affected" for sid in observed),
        "Changed target or test population drift",
    )
    # Include the existing constructor call even though it isn't part of a chosen path.
    used = {eid for sid in observed for eid in rows[sid]["evidence_edges"]}
    fixtures = {CLIENT + "::mock_api", CLIENT + "::mock_provider"}
    callers = {*OLD, NEW}
    edges = [e for e in report.edges if e.id in used or e.source in fixtures | callers]
    require(
        any(
            e.kind == "call"
            and e.target == OWNER + "::Api"
            and e.revision == "both"
            and e.source == CLIENT + "::mock_api"
            for e in edges
        )
        and all(e.kind == "module" for e in edges if e.source in callers)
        and (callers & set(report.removed)) == (set(OLD) if full else set()),
        "Constructor or test dispatch evidence drift",
    )
    return {
        "stable_report_sha256": digest,
        "changes": {
            c.symbol: c.model_dump(mode="json")
            for c in report.changes
            if c.symbol in callers | fixtures or c.symbol == ulid.METHOD
        },
        "uncapped": reference["uncapped"],
        "budgets": view["budgets"],
        "witnesses": {
            sid: {"rank": view["ranked_ids"].index(sid) + 1, **rows[sid]} for sid in observed
        },
        "graph_edges": {e.id: e.model_dump(mode="json") for e in edges},
    }


def measure(*, reverse=False):
    equality.check_engine()
    prior = pinned(equality.DATA, "successor.json", equality.FIRST)
    settings, records, pairs = ulid.inputs(ulid.DATA, reverse)
    case = budget.read(ulid.DATA, "case.json")
    return {
        "freeze_sha256": ulid.FREEZE,
        "equality_receipt_sha256": equality.FIRST,
        "review": "source drafts, independent review pending",
        "runtime": "unmeasured",
        "source_scope": "entry to Api.new given ordinary fixture injection and normal setup",
        "external_boundary": "mocker fixture, Mock behavior, delegation, unpacking and assertions",
        "sources": sources(case, pairs),
        "whole_head": {
            scope: ranking(scope, pair, settings, records, prior["projections"][scope])
            for scope, pair in pairs.items()
        },
    }


def replay(*, reverse=False):
    expected = pinned(DATA, "audit.json", FIRST)
    result = measure(reverse=reverse)
    require(result == expected, "ULID mock API audit drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/ulid-mock-api-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for scope, view in result["whole_head"].items():
        for sid, row in view["witnesses"].items():
            print(scope, sid, "rank", row["rank"], "score", row["score"], row["evidence_path"])
        print("K=10 missed", view["budgets"]["10"]["missed_affected"])
    print(output)

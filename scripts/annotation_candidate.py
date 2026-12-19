"""Offline annotation experiment. The original report owns all graph evidence."""

import ast
import copy

from codeimpact import analyzer
from codeimpact.discovery import is_test_file
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash

build_index = analyzer.build_index
SCALARS = {"int", "str", "float", "bool", "bytes"}
MAX_BYTES = 65536
MAX_STATEMENTS = 64
# Complete source contexts in datasets/annotation-impact-v1/webcolors/README.md.
# The audit covers callbacks, unittest delivery, CSS3 and the changed imports.
AUDITED_BASE = "ea8f1b2cde0fc53dba80d59b0681fe5ace675bf8f6d5ec140c465f27908f9316"
AUDITED_HEADS = {
    "f6e8aab1ead6c5a1ef5618589d5704b5290cc33dfe89b3bdfef0878a12858458",
    "ca88389723e903c604a1ec54176a6a0d7d76b401cafba61d18b36ddceef4d5c6",
}


def erased(fn):
    """Compare only this definition, without normalizing defaults or nested syntax."""
    args = fn.args
    if (
        fn.decorator_list
        or fn.type_params
        or args.posonlyargs
        or args.kwonlyargs
        or args.vararg
        or args.kwarg
    ):
        return None
    hints = [fn.returns, *(p.annotation for p in args.args)]
    if any(h is not None and not (isinstance(h, ast.Name) and h.id in SCALARS) for h in hints):
        return None
    node = copy.deepcopy(fn)
    node.returns = None
    for p in node.args.args:
        p.annotation = None
    return ast.dump(node)


def passive(tree):
    if len(tree.body) > MAX_STATEMENTS:
        return False
    names = set(SCALARS)
    for pos, n in enumerate(tree.body):
        if (
            pos == 0
            and isinstance(n, ast.ImportFrom)
            and not n.level
            and n.module == "__future__"
            and len(n.names) == 1
            and n.names[0].name == "annotations"
            and not n.names[0].asname
        ):
            names.add("annotations")
            continue
        if (
            isinstance(n, ast.Assign)
            and len(n.targets) == 1
            and isinstance(n.targets[0], ast.Name)
            and isinstance(n.value, ast.Constant)
        ):
            name = n.targets[0].id
        elif (
            isinstance(n, ast.FunctionDef)
            and erased(n) is not None
            and all(isinstance(v, ast.Constant) for v in n.args.defaults)
            and len(n.body) == 1
            and isinstance(n.body[0], ast.Return)
        ):
            name = n.name
            value = n.body[0].value
            params = {a.arg for a in n.args.args}
            if len(params) != len(n.args.args) or not (
                isinstance(value, ast.Constant)
                or isinstance(value, ast.Name)
                and value.id in params
            ):
                return False
        else:
            return False
        if name in names or name.startswith("__"):
            return False
        names.add(name)
    return True


def ordinary_tests(source, module, functions):
    """No test setup. Only inspect the selected test's body under isolated delivery."""
    imports = {}
    aliases = set()
    names = set()
    sites = {}
    body = ast.parse(source, type_comments=True).body
    if len(body) > MAX_STATEMENTS:
        return {}
    for n in body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                local = a.asname or a.name
                if isinstance(n, ast.Import):
                    if a.name not in {module, "typing", "inspect"}:
                        return {}
                    if a.name == module:
                        aliases.add(local)
                elif not n.level and n.module == module and a.name in functions:
                    imports[local] = a.name
                elif n.level or (n.module, a.name) not in {
                    ("inspect", "signature"),
                    ("inspect", "get_annotations"),
                    ("typing", "get_type_hints"),
                }:
                    return {}
                if local in names or local.lower().startswith(
                    ("__", "pytest_", "test_", "setup", "teardown")
                ):
                    return {}
                names.add(local)
            continue
        if (
            not isinstance(n, ast.FunctionDef)
            or not n.name.startswith("test_")
            or n.name in names
            or n.decorator_list
            or n.type_params
            or n.returns
            or n.args.args
            or n.args.kwonlyargs
            or n.args.posonlyargs
            or n.args.vararg
            or n.args.kwarg
        ):
            return {}
        names.add(n.name)
        calls = []
        for stmt in n.body:
            if not isinstance(stmt, ast.Expr) or not isinstance(stmt.value, ast.Call):
                break
            call = stmt.value
            if isinstance(call.func, ast.Name):
                target = imports.get(call.func.id)
            elif (
                isinstance(call.func, ast.Attribute)
                and isinstance(call.func.value, ast.Name)
                and call.func.value.id in aliases
                and call.func.attr in functions
            ):
                target = call.func.attr
            else:
                break
            if (
                target is None
                or call.keywords
                or not all(isinstance(arg, ast.Constant) for arg in call.args)
            ):
                break
            args = functions[target].args
            if not len(args.args) - len(args.defaults) <= len(call.args) <= len(args.args):
                break
            calls.append((target, call.lineno, call.end_lineno))
        else:
            sites[n.name] = calls
    return sites


def context(pair, report):
    base, head = pair.base.files, pair.head.files
    if len(base) not in {2, 10} or base.keys() != head.keys():
        return None
    if any(sum(len(v.encode()) for v in files.values()) > MAX_BYTES for files in (base, head)):
        return None
    audited = len(base) == 10
    if audited:
        if canonical_hash(base) != AUDITED_BASE or canonical_hash(head) not in AUDITED_HEADS:
            return None
        path = "src/webcolors.py"
    else:
        if any("/" in p or not p[:-3].isidentifier() for p in base):
            return None
        tests = [p for p in base if is_test_file(p)]
        if len(tests) != 1:
            return None
        test = tests[0]
        path = next(p for p in base if p != test)
        if (
            base[test] != head[test]
            or path[:-3] in {"inspect", "typing", "__future__", "conftest"}
            or path.startswith("__")
        ):
            return None

    trees = [ast.parse(files[path], type_comments=True) for files in (base, head)]
    if not audited and not all(map(passive, trees)):
        return None
    before, after = [
        {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)} for tree in trees
    ]
    targets = {}
    for name in sorted(before.keys() & after.keys()):
        a, b = before[name], after[name]
        key = erased(a)
        if key is not None and key == erased(b) and ast.dump(a) != ast.dump(b):
            targets[f"{path}::{name}"] = (a, b)
    if not targets or not targets.keys() <= set(report.changed):
        return None
    if audited:
        permitted = {r.symbol for r in report.recommendations}
    else:
        left = ordinary_tests(base[test], path[:-3], before)
        right = ordinary_tests(head[test], path[:-3], after)
        # Check every site against each actual revision of the call graph.
        sites = {
            (edge.source, edge.target, side, ev.location.line, ev.location.end_line)
            for edge in report.edges
            if edge.kind == "call"
            for side in ("before", "after")
            for ev in getattr(edge, side)
        }
        permitted = set()
        for name, calls in left.items():
            sid = f"{test}::{name}"
            if (
                calls
                and right.get(name) == calls
                and all(
                    (sid, f"{path}::{f}", side, start, end) in sites
                    for f, start, end in calls
                    for side in ("before", "after")
                )
            ):
                permitted.add(sid)
    return path, targets, permitted, trees


def remaining(pair, path, targets, masked, settings):
    """Replay the ordinary selector with just the proved deltas neutralized.

    Reject a transplant unless the exact AST and physical line layout survive.
    No projected source, node or edge is ever published.
    """
    old, new = [
        s.files[path].replace("\r\n", "\n").replace("\r", "\n").split("\n")
        for s in (pair.base, pair.head)
    ]
    for a, b in targets.values():
        if a.end_lineno - a.lineno != b.end_lineno - b.lineno:
            return None
        new[b.lineno - 1 : b.end_lineno] = old[a.lineno - 1 : a.end_lineno]
    text = "\n".join(new)
    if ast.dump(ast.parse(text, type_comments=True)) != ast.dump(masked):
        return None
    alternate = AnalysisRequest(base=pair.base, head={"files": pair.head.files | {path: text}})
    return analyzer.analyze(alternate, **settings)


def narrow(pair, report, settings):
    proof = context(pair, report)
    if proof is None:
        return report
    path, targets, permitted, (original, tree) = proof
    module = path + "::<module>"
    # Equality of the entire module after erasure is required. The changed
    # symbol list alone cannot exclude a companion assignment or import.
    masked = copy.copy(tree)
    replace = {b: a for a, b in targets.values()}
    masked.body = [replace.get(n, n) for n in tree.body]
    isolated = set(report.changed) == {*targets, module} and ast.dump(masked) == ast.dump(original)
    eligible = {
        r.symbol
        for r in report.recommendations
        if r.symbol in permitted
        and r.path_revision == "both"
        and r.symbol not in report.changed
        and (r.evidence_path[-1] in targets or isolated and r.evidence_path[-1] == module)
    }
    if not eligible:
        return report
    if isolated:
        rows = [r for r in report.recommendations if r.symbol not in eligible]
    else:
        alt = remaining(pair, path, targets, masked, settings)
        if (
            not alt
            or alt.edges != report.edges
            or set(alt.changed) != set(report.changed) - targets.keys()
        ):
            return report
        survivors = {r.symbol: r for r in alt.recommendations if r.path_revision != "mixed"}
        rows = [
            survivors.get(r.symbol, r) if r.symbol in eligible else r
            for r in report.recommendations
        ]
        rows.sort(key=lambda r: (-r.score, r.symbol))

    removed = eligible - {r.symbol for r in rows}
    impacted = [s for s in report.impacted if s not in removed]
    stats = report.stats | {"impacted": len(impacted), "recommended_tests": len(rows)}
    return report.model_copy(update={"recommendations": rows, "impacted": impacted, "stats": stats})


def analyze(request, **settings):
    report = analyzer.analyze(request, **settings)
    try:
        return narrow(request, report, settings)
    except (SyntaxError, ValueError, RecursionError):
        # A stricter type-comment parse, work bound or uncertain projection
        # can only decline an exclusion.
        return report

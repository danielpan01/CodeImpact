"""Additional vetoes from adversarial review, outside the immutable first experiment.

Only an existing proposed removal can be affected. No change of score,
witness, rank policy, classification, or eligibility is possible here.
"""

import ast
import symtable
from pathlib import PurePosixPath

from codeimpact.partial_bindings import audit, dotted
from codeimpact.real_evaluate import require
from scripts import scope_engine
from scripts.scope_companion import BUILTINS, FUNCTIONS, Blocked, check, site

MAX_NODES = 32_000
MAX_READS = 4_096


def valid_flow(node, loop=False):
    # A parse tree alone admits break or continue outside the enclosing loop.
    if isinstance(node, (ast.Break, ast.Continue)):
        check(loop, "Loop control outside a loop")
    if isinstance(node, (ast.ClassDef, *FUNCTIONS)):
        loop = False
    if isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
        for stmt in node.body:
            valid_flow(stmt, True)
        for stmt in node.orelse:
            valid_flow(stmt, loop)
    else:
        for child in ast.iter_child_nodes(node):
            valid_flow(child, loop)


def syntax(snapshot):
    trees = {}
    left = MAX_NODES
    for path, text in sorted(snapshot.files.items()):
        tree = ast.parse(text)
        left -= sum(1 for _ in ast.walk(tree))
        check(left >= 0, "Additional syntax review limit")
        valid_flow(tree)
        trees[path] = tree
    return trees


def check_consumers(trees, client):
    # An import of the client can introduce another receiver for an
    # inherited method even if the forward graph never leaves its file.
    stem = PurePosixPath(client).stem
    unsafe = {
        stem,
        "*",
        "importlib",
        "__import__",
        "import_module",
        "__subclasses__",
        "modules",
        "exec_module",
        "load_module",
        "__loader__",
        "run_path",
        "run_module",
        "exec",
        "eval",
        "globals",
        "vars",
        "locals",
        "builtins",
        "__builtins__",
        "getmodule",
        "__globals__",
    }
    for path, tree in trees.items():
        if path == client:
            continue
        for n in ast.walk(tree):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                names = [getattr(n, "module", None) or "", *(a.name for a in n.names)]
                check(
                    all(not unsafe.intersection(name.split(".")) for name in names),
                    f"Possible external test receiver in {path}",
                )
            elif isinstance(n, (ast.Attribute, ast.Name)):
                name = n.attr if isinstance(n, ast.Attribute) else n.id
                check(name not in unsafe, f"Unverified receiver lookup in {path}")


def review_closure(trees, data):
    client, first, last = data["test"]
    check_consumers(trees, client)
    (test,) = [
        n
        for n in ast.walk(trees[client])
        if isinstance(n, ast.FunctionDef) and n.lineno == first and n.end_lineno == last
    ]
    membership = [
        n
        for n in ast.walk(test)
        if isinstance(n, ast.Call) and dotted(n.func) in {"self.assertIn", "self.assertNotIn"}
    ]
    if not membership:
        return
    check(
        data["branch"] == "lock is None"
        and all(isinstance(call.args[1], ast.Name) for call in membership),
        "Unverified expression supplying the membership container",
    )
    # A failed assertion may call the receiver's representation.
    for path in sorted({r["cache_module"] for r in data["receivers"] if "cache_module" in r}):
        (cls,) = [n for n in trees[path].body if isinstance(n, ast.ClassDef) and n.name == "Cache"]
        (method,) = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__repr__"]
        expected = ast.parse("""
def __repr__(self):
    return "%s(%r, maxsize=%r, currsize=%r)" % (
        self.__class__.__name__, list(self.__data.items()), self.__maxsize, self.__currsize)
""").body[0]
        check(
            ast.dump(method) == ast.dump(expected) and not audit(trees[path].body).counts["list"],
            "Assertion failure may invoke an unverified representation",
        )


def lexical_globals(table, available):
    check(
        all(
            not s.is_global() or not s.is_referenced() or s.get_name() in available
            for s in table.get_symbols()
        ),
        "Unresolved global in a reachable scope",
    )
    for child in table.get_children():
        lexical_globals(child, available)


def companion(snapshot, trees, sites):
    by_file = {}
    for symbol, loc in sites.items():
        by_file.setdefault(loc[0], {})[symbol.split("::")[1]] = loc
    remaining = MAX_READS
    for path, wanted in sorted(by_file.items()):
        # Symbol table construction only. No import, bytecode or evaluation.
        root = symtable.symtable(snapshot.files[path], path, "exec")
        available = set(audit(trees[path].body).counts) | BUILTINS
        for name, loc in wanted.items():
            (fn,) = [
                n
                for n in trees[path].body
                if isinstance(n, FUNCTIONS) and n.name == name and site(path, n) == loc
            ]
            lexical_globals(root.lookup(name).get_namespace(), available)
            parents = {c: p for p in ast.walk(fn) for c in ast.iter_child_nodes(p)}
            remaining -= len(parents)
            check(remaining >= 0, "Additional reference review limit")
            for n, parent in parents.items():
                check(not isinstance(n, ast.Match), "Unverified pattern attribute reads")
                if not isinstance(n, ast.Attribute):
                    continue
                check(
                    not n.attr.startswith(("tb_", "f_", "gi_", "cr_", "co_", "ag_")),
                    "Frame or code metadata may be observed",
                )
                if n.attr != "exc_info":
                    continue
                # Only accept the common logging idiom that discards the traceback.
                stmt = parents[parent]
                check(
                    isinstance(parent, ast.Call)
                    and dotted(n) == "sys.exc_info"
                    and not parent.args
                    and not parent.keywords
                    and isinstance(stmt, ast.Assign)
                    and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Tuple)
                    and len(stmt.targets[0].elts) == 3
                    and all(isinstance(t, ast.Name) for t in stmt.targets[0].elts)
                    and not any(
                        isinstance(t, ast.Name)
                        and isinstance(t.ctx, ast.Load)
                        and t.id == stmt.targets[0].elts[2].id
                        for t in parents
                    ),
                    "Traceback value can escape",
                )


def review(pair, ledger):
    """Apply independent checks to both trees, leaving the original ledger intact."""
    approved = ledger.copy()
    ids = [s for s, d in ledger.items() if d["remove"]]
    if not ids:
        return approved
    for side, snapshot in (("before", pair.base), ("after", pair.head)):
        try:
            trees = syntax(snapshot)
        except (Blocked, ValueError, SyntaxError, RecursionError) as exc:
            why = str(exc) if isinstance(exc, Blocked) else "Incomplete syntax review"
            for sid in ids:
                approved[sid] = ledger[sid] | dict(
                    remove=False, action="retain", reason=f"{side} · {why}"
                )
            break
        for sid in ids:
            if not approved[sid]["remove"]:
                continue
            row = ledger[sid]
            try:
                data = row["proof"][side]
                if row["slice"] == "companion":
                    companion(snapshot, trees, data["references"])
                elif "branch" in data:
                    review_closure(trees, data)
            except (
                Blocked,
                LookupError,
                TypeError,
                ValueError,
                SyntaxError,
                RecursionError,
            ) as exc:
                why = str(exc) if isinstance(exc, Blocked) else "Incomplete safety review"
                approved[sid] = row | dict(remove=False, action="retain", reason=f"{side} · {why}")
    return approved


class Experiment(scope_engine.Experiment):
    """Use for new offline comparisons. Keep the scored experiment replayable as written."""

    def analyze(self, pair, **opts):
        super().analyze(pair, **opts)
        self.ledger = review(pair, self.ledger)
        self.report, self.orders = scope_engine.project(self.parent, self.ledger, self.repairs)
        return self.report

    def validate(self):
        self.parent.validate()
        ledger, repairs = scope_engine.inspect(
            self.parent.pair, self.parent.report, enabled=self.parent.enabled, cold=True
        )
        checked = review(self.parent.pair, ledger)
        require(checked == self.ledger and self.repairs == repairs, "Safety proof drift")
        require(
            scope_engine.project(self.parent, checked, repairs) == (self.report, self.orders),
            "Safety projection drift",
        )

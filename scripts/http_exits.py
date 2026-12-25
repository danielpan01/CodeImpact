"""Bilateral literal validation diagnostics and a separate closed-world withholding rule."""

import ast
from functools import lru_cache

from codeimpact.partial_bindings import audit, dotted
from codeimpact.real_evaluate import require as check
from scripts import http_response_scope as declarations
from scripts.http_contracts import imported
from scripts.http_flow import MAX_CHARS, SOURCES, Work, bind, loc, read, truth
from scripts.http_response import DECLINE
from scripts.http_setup import FUNCTIONS, plain
from scripts.postponed_imports import Unsupported, require
from scripts.transfer_setup import one


def guards(fn, values, path, work, pattern):
    """Follow only executed comparisons up to a literal built-in error or return."""
    history = []
    for stmt in fn.body:
        work.step()
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        require(isinstance(stmt, ast.If) and not stmt.orelse)
        branch = truth(read(stmt.test, values, path, work))
        history.append(dict(test=list(loc(path, stmt.test)), taken=branch))
        if not branch:
            continue
        last = one(stmt.body)
        if isinstance(last, ast.Return):
            require(
                last.value is None
                or isinstance(last.value, ast.Constant)
                and last.value.value is None
            )
            return dict(guards=history, returned=list(loc(path, last)))
        require(
            isinstance(last, ast.Raise)
            and not last.cause
            and isinstance(last.exc, ast.Call)
            and dotted(last.exc.func) == "ValueError"
            and not last.exc.keywords
            and len(last.exc.args) <= 1
            and all(isinstance(a, ast.Constant) and type(a.value) is str for a in last.exc.args)
        )
        if pattern is not None:
            # Never compile an input regular expression. A nonempty literal
            # fragment with no regex operators has plain substring semantics.
            require(
                pattern
                and all(c.isalnum() or c in " _-" for c in pattern)
                and pattern in one(last.exc.args).value
            )
        return dict(guards=history, exception=list(loc(path, last)), error=ast.unparse(last.exc))
    raise Unsupported


def entry(parse, sid, target):
    client, name = sid.split("::")
    provider, cls = target.split("::")
    test_tree = parse(client)
    test = one(n for n in test_tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    plain(test)
    caller = audit(test_tree.body)
    require(
        not ast.unparse(test.args)
        and not caller.wildcard
        and not any(caller.counts[k] for k in ("ValueError", "len"))
    )
    imported(test_tree.body, "pytest", "pytest")
    stmt = one(test.body)
    require(isinstance(stmt, ast.With))
    manager = one(stmt.items)
    ctx = manager.context_expr
    require(
        not manager.optional_vars
        and isinstance(ctx, ast.Call)
        and dotted(ctx.func) == "pytest.raises"
        and dotted(one(ctx.args)) == "ValueError"
        and len(ctx.keywords) <= 1
        and all(
            k.arg == "match" and isinstance(k.value, ast.Constant) and type(k.value.value) is str
            for k in ctx.keywords
        )
    )
    expr = one(stmt.body)
    require(
        isinstance(expr, ast.Expr)
        and isinstance(expr.value, ast.Call)
        and isinstance(expr.value.func, ast.Name)
    )
    call = expr.value
    source = parse(provider)
    definition = one(n for n in source.body if isinstance(n, ast.ClassDef) and n.name == cls)
    require(not definition.bases and not definition.decorator_list and not definition.keywords)
    scope = audit(source.body)
    require(not scope.wildcard and not any(scope.counts[k] for k in ("ValueError", "len")))
    init = one(
        n for n in definition.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"
    )
    plain(init)
    require(
        init.args.args[0].arg == "self"
        and not init.args.vararg
        and not init.args.kwarg
        and not any(a.arg.startswith("__") for a in init.args.args + init.args.kwonlyargs)
        and not (
            {"ValueError", "len", "self"}
            & (
                audit(init.body, local=True).counts.keys()
                | {a.arg for a in init.args.args[1:] + init.args.kwonlyargs}
            )
        )
    )
    work = Work()
    values = bind(init, call, {}, client, provider, work, method=True)
    require(all(v.kind == "literal" for v in values.values()))
    pattern = ctx.keywords[0].value.value if ctx.keywords else None
    steps = guards(init, values, provider, work, pattern)
    return dict(
        **steps,
        call=list(loc(client, call)),
        constructor=list(loc(provider, init)),
        name=call.func.id,
        arguments={k: v.value for k, v in values.items()},
        sites={k: list(map(list, v.sites)) for k, v in values.items()},
        keywords=[k.arg for k in call.keywords],
        positional=len(call.args),
    )


def diagnose(pair, report):
    if (
        report.removed
        or pair.base.files.keys() != pair.head.files.keys()
        or any(
            len(s.files) > SOURCES or sum(map(len, s.files.values())) > MAX_CHARS
            for s in (pair.base, pair.head)
        )
    ):
        return {}
    changed = set(report.changed)
    targets = {s for s in changed if s + ".__init__" in changed}
    if not targets:
        return {}
    tests = [
        r
        for r in report.recommendations
        if r.path_revision == "both"
        and r.distance == 1
        and r.evidence_path[-1] in targets
        and r.symbol not in changed
        and r.reason == "Resolved call path"
    ]
    if len(tests) > 64:
        return {}
    parsers = [lru_cache(maxsize=SOURCES)(s.files.__getitem__) for s in (pair.base, pair.head)]
    trees = [lru_cache(maxsize=SOURCES)(lambda p, f=f: ast.parse(f(p))) for f in parsers]
    out = {}
    for rec in tests:
        sid, target = rec.evidence_path
        try:
            a, b = (entry(parse, sid, target) for parse in trees)
            out[sid] = dict(
                before=a, after=b, target=target, verified_edges=list(rec.evidence_edges)
            )
        except DECLINE:
            continue
    return out


def literal_defaults(fn):
    args = fn.args
    require(not (args.kwonlyargs or args.posonlyargs or args.vararg or args.kwarg))
    return {
        p.arg: ast.dump(d) if d else None
        for p, d in zip(
            args.args, [None] * (len(args.args) - len(args.defaults)) + args.defaults, strict=True
        )
    }


def registrations(a, b, target):
    """Require stable test collection and eager parameter defaults outside the constructor."""
    for sid, fn in b.syntax.items():
        args = fn.args
        if sid not in a.syntax:
            require(not args.defaults and not any(args.kw_defaults) and sid not in b.generators)
            continue
        old = a.syntax[sid]
        require(
            type(old) is type(fn)
            and list(map(ast.dump, old.decorator_list)) == list(map(ast.dump, fn.decorator_list))
            and (sid in a.generators) == (sid in b.generators)
        )
        if sid == target + ".__init__":
            continue
        if "." not in sid.split("::")[1]:
            require(ast.dump(old.args) == ast.dump(args))
        elif ast.dump(old.args) != ast.dump(args):
            # Passive type annotations may change on unrelated methods.
            require(list(literal_defaults(old).items()) == list(literal_defaults(fn).items()))


def passive_bindings(tree, table):
    # Class and imported objects remain shared across independent test bodies.
    require(not audit(tree.body).blocked.intersection(table))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            require(
                dotted(node.func) not in {"setattr", "delattr", "globals", "vars", "exec", "eval"}
            )
        if isinstance(node, ast.arguments):
            params = [*node.args, *node.posonlyargs, *node.kwonlyargs]
            params.extend(a for a in (node.vararg, node.kwarg) if a)
            require(len(params) == len({p.arg for p in params}))
        if isinstance(node, (ast.arg, ast.AnnAssign, *FUNCTIONS)):
            annotation = node.returns if isinstance(node, FUNCTIONS) else node.annotation
            # A typing generic can parse nested strings as forward references
            # while the definition is registered.
            if isinstance(annotation, ast.Subscript):
                require(
                    not any(
                        isinstance(x, ast.Constant)
                        and isinstance(x.value, str)
                        or isinstance(x, ast.Subscript)
                        and x is not annotation
                        and dotted(x.value) in {"Final", "typing.Final"}
                        for x in ast.walk(annotation)
                    )
                )


def closed(pair, metadata):
    """Check eager imports, definitions and collection before looking at any exit."""
    require(pair.base.files.keys() == pair.head.files.keys())
    scopes = []
    for key, snapshot in (("base", pair.base), ("head", pair.head)):
        scope = declarations.Scope(snapshot.files)
        scopes.append(scope)
        if any(
            v.name == "httpx" or v.name.startswith("httpx.")
            for table in scope.tables.values()
            for v in table.values()
        ):
            declarations.driver(metadata.get(key, {}))
        for path, tree in scope.trees.items():
            passive_bindings(tree, scope.tables[path])
            for n in tree.body:
                if isinstance(n, FUNCTIONS):
                    require(
                        not n.name.startswith(("setup", "teardown", "pytest_", "setUp", "tearDown"))
                    )
                if isinstance(n, ast.ClassDef):
                    require(not n.name.startswith("Test"))
                if isinstance(n, (ast.Import, ast.ImportFrom)):
                    require(not any(a.asname and a.asname != a.name for a in n.names))
                if isinstance(n, ast.If):
                    require(isinstance(one(n.orelse), ast.ClassDef))
                if isinstance(n, (ast.Assign, ast.AnnAssign)):
                    require(
                        not any(
                            isinstance(x, ast.Call)
                            and ast.unparse(x) != "logging.getLogger(__name__)"
                            for x in ast.walk(n)
                        )
                    )
    a, b = scopes
    require(a.bases == b.bases and a.fixtures == b.fixtures)
    for path in a.trees:

        def skeleton(tree):
            keep = []
            for n in tree.body:
                if isinstance(n, ast.ClassDef):
                    keep.append(("class", n.name))
                elif isinstance(n, FUNCTIONS):
                    if not n.name.startswith("test_"):
                        keep.append(ast.dump(n))
                elif isinstance(n, ast.ImportFrom) and n.module == "typing" and not n.level:
                    require(
                        all(
                            x.name
                            in {
                                "Any",
                                "Optional",
                                "Union",
                                "Final",
                                "Tuple",
                                "Type",
                                "List",
                                "Dict",
                            }
                            for x in n.names
                        )
                    )
                elif isinstance(n, ast.ImportFrom) and n.module in a.modules and not n.level:
                    # An extra named class import through an already loaded package
                    # has no separate initialization. Compare all old bindings below.
                    keep.append(("package", n.module))
                elif isinstance(n, ast.Import) and ast.unparse(n) == "import httpx":
                    continue
                else:
                    keep.append(ast.dump(n))
            return keep

        require(skeleton(a.trees[path]) == skeleton(b.trees[path]))
        old, new = a.tables[path], b.tables[path]
        for k, v in old.items():
            require(k in new and v.kind == new[k].kind and v.name == new[k].name)
        for k in new.keys() - old.keys():
            if new[k].name in {"httpx", "typing.Tuple", "typing.Type"}:
                # An additional import of an existing package may bind a
                # passive type or module. A first import can run new setup.
                root = new[k].name.split(".")[0]
                require(any(v.name == root or v.name.startswith(root + ".") for v in old.values()))
                continue
            require(
                new[k].kind == "class"
                and new[k].name in a.classes
                or new[k].kind == "ref"
                and k.startswith("test_")
                and all(
                    dotted(d) == "pytest.mark.asyncio" for d in b.syntax[new[k].name].decorator_list
                )
            )
    for key, cls in a.classes.items():
        right = b.classes[key]
        require(cls.fields.keys() <= right.fields.keys())
        for k, v in cls.fields.items():
            if v.kind != "ref":
                require(
                    cls.kind == "enum"
                    and v.kind == right.fields[k].kind == "literal"
                    and type(v.literal) is type(right.fields[k].literal)
                    and v.literal == right.fields[k].literal
                    or ast.dump(member(a, key, k)) == ast.dump(member(b, key, k))
                )
            else:
                require(right.fields[k].kind == "ref")
        for k in right.fields.keys() - cls.fields.keys():
            extra = right.fields[k]
            require(
                not k.startswith("_")
                and (
                    extra.kind == "ref"
                    or extra.kind == "tuple"
                    and extra.items
                    and all(
                        x.kind == "external" and x.name.startswith("httpx.") for x in extra.items
                    )
                )
            )
    return scopes


def member(scope, key, name):
    path, cls = key.split("::")
    body = one(n for n in scope.trees[path].body if isinstance(n, ast.ClassDef) and n.name == cls)
    return one(
        n
        for n in body.body
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and declarations.assignment(n)[0] == name
    )


def isolated(scopes, sid, proof, outgoing):
    client = sid.split("::")[0]
    target = proof["target"]
    a, b = proof["before"], proof["after"]
    require(
        "exception" in a
        and "exception" in b
        and a["error"] == b["error"]
        and not a["positional"]
        and not b["positional"]
        and a["keywords"] == b["keywords"]
    )
    require(ast.dump(scopes[0].syntax[sid]) == ast.dump(scopes[1].syntax[sid]))
    registrations(*scopes, target)
    inits = [s.syntax[target + ".__init__"] for s in scopes]
    left, right = map(literal_defaults, inits)
    require(
        left.items() <= right.items()
        and list(left) == [key for key in right if key in left]
        and all(right[k] == ast.dump(ast.Constant(None)) for k in right.keys() - left.keys())
    )
    for scope, step in zip(scopes, (a, b), strict=True):
        require(entry(scope.trees.__getitem__, sid, target) == step)
        table = scope.tables[client]
        require(table[step["name"]].name == target and table["pytest"].name == "pytest")

    def prefix(fn, entry):
        return [ast.dump(n) for n in fn.body if n.lineno <= entry["exception"][1]]

    require(prefix(inits[0], a) == prefix(inits[1], b))
    call = one(e for e in outgoing if e.kind == "call")
    require(
        call.target == target
        and call.id == one(proof["verified_edges"])
        and all(
            e is call or e.kind == "module" and e.target == client + "::<module>" for e in outgoing
        )
    )
    for side, step in (("before", a), ("after", b)):
        source = one(getattr(call, side)).location
        require([source.path, source.line, source.end_line] == step["call"])


def decide(pair, report, notes, metadata):
    if not notes:
        return {}
    try:
        scopes = closed(pair, metadata)
    except DECLINE:
        scopes = None
    ledger = {}
    for rec in report.recommendations:
        sid = rec.symbol
        if sid not in notes:
            continue
        proof = notes[sid]
        outgoing = [e for e in report.edges if e.source == sid]
        try:
            require(scopes is not None and sid not in report.changed and not report.removed)
            require(
                rec.path_revision == "both"
                and rec.distance == 1
                and rec.reason == "Resolved call path"
                and list(rec.evidence_path) == [sid, proof["target"]]
                and list(rec.evidence_edges) == proof["verified_edges"]
                and proof["target"] in report.changed
                and proof["target"] + ".__init__" in report.changed
            )
            isolated(scopes, sid, proof, outgoing)
            safe = True
        except DECLINE:
            safe = False
        ledger[sid] = dict(
            **proof,
            withheld=safe,
            removed=rec.model_dump(mode="json") if safe else None,
            competing=[e.model_dump(mode="json") for e in outgoing],
            reason="Same keyword binding and validation error before every edited operation. "
            "Passive imports and independent test registration checked."
            if safe
            else "Another dependency or initialization effect remains possible.",
        )
    return ledger


def validate(pair, report, ledger, metadata):
    check(ledger == decide(pair, report, diagnose(pair, report), metadata), "Exit or witness drift")

"""Second pass over raw source, independent of the request join and first verdict.

The adapters are a shared syntax grammar. Re-read delivery backwards from a
bound request, re-evaluate route selection and guards and locate every site by
its owning scope. Do not call the producer or consume a selection verdict.
"""

import ast
import json
import re

from scripts import relay_delivery_django, relay_delivery_pyramid
from scripts.relay_delivery_syntax import (
    CONDITIONS,
    FAILURES,
    VERSION,
    Index,
    body,
    digest,
    dotted,
    eligible,
    imports,
    need,
    unique,
)


def locate(index, owner, node):
    path, qualified = owner.split("::")
    scope = index.by_path[path]
    if qualified != "<module>":
        for key in qualified.split("."):
            scope = unique(
                n
                for n in scope.body
                if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == key
            )
    if scope is not node:
        pending = [scope]
        while pending:
            current = pending.pop()
            if current is node:
                break
            if current is scope or not isinstance(
                current, (ast.ClassDef, ast.FunctionDef, ast.Lambda)
            ):
                pending.extend(ast.iter_child_nodes(current))
        else:
            raise ValueError("wrong lexical scope")
    return [getattr(node, k) for k in ("lineno", "col_offset", "end_lineno", "end_col_offset")]


def event(sites, key):
    return unique(n for phase, _, n in sites if phase == key)


def distinct(fn, statements, captured=()):
    """Prefix values must still denote their original allocations at use."""
    names = [a.arg for a in fn.args.args]
    names.extend(a.arg for a in (fn.args.vararg, fn.args.kwarg) if a)
    names.extend(captured)
    for stmt in statements:
        for node in ast.walk(stmt):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                names.append(node.id)
            elif isinstance(node, ast.alias):
                names.append(node.asname or node.name)
    need(len(names) == len(set(names)))


def within(index, sites, event_name):
    owner = unique(owner for label, owner, _ in sites if label == event_name)
    path, qual = owner.split("::")
    node = index.by_path[path]
    for part in qual.split("."):
        node = unique(
            n
            for n in node.body
            if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name == part
        )
    return node


def pyramid(sites):
    fn = event(sites, "test")
    request = event(sites, "request")
    need(request.func.attr in ("get", "post", "head", "put", "patch", "delete"))
    wrapper = event(sites, "WebTest")
    build = event(sites, "build and commit")

    # Lookup the last assignment before use, including the case of rebinding the same name.
    def latest(key, until):
        definitions = [
            n.value
            for n in fn.body
            if isinstance(n, ast.Assign)
            and isinstance(n.targets[0], ast.Name)
            and n.targets[0].id == key
            and (n.lineno, n.col_offset) < (until.lineno, until.col_offset)
            and n.value is not until
        ]
        return definitions[-1]

    need(latest(request.func.value.id, request) is wrapper)
    supplied = wrapper.args[0]
    need(supplied is build or latest(supplied.id, wrapper) is build)
    need(build.func.value.id == fn.args.args[0].arg)
    given = event(sites, "fixture yield").value.id
    include = event(sites, "include")
    need(given == include.func.value.id and include.lineno < event(sites, "fixture yield").lineno)
    sequence = [k for k, _, _ in sites]
    need(sequence.index("include") < sequence.index("inclusion") < sequence.index("fixture yield"))
    if "deferred registration" in sequence:
        need(sequence.index("build and commit") < sequence.index("policy factory"))
    else:
        need(sequence.index("install policy") < sequence.index("fixture yield"))
    callback = event(sites, "execution policy")
    need(callback.name == event(sites, "return callback").value.id)
    commit = event(sites, "install policy")
    install = event(sites, "inclusion")
    need(commit.func.value.id == install.args.args[0].arg)
    if isinstance(commit.args[0], ast.Name):
        assignment = unique(
            n
            for n in ast.walk(install)
            if isinstance(n, ast.Assign) and n.value is event(sites, "policy factory")
        )
        need(commit.args[0].id == assignment.targets[0].id)
    else:
        need(commit.args[0] is event(sites, "policy factory"))
    op = event(sites, "policy operation")
    start = unique(
        i
        for i, n in enumerate(callback.body)
        if n is op or isinstance(n, ast.Expr) and n.value is op
    )
    distinct(callback, callback.body[:start])
    for stmt in callback.body[:start]:
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        need(
            isinstance(stmt, ast.Assign)
            and stmt.value in [event(sites, "context"), event(sites, "begin")]
        )


def django(index, sites):
    auth = within(index, sites, "invoke handler")
    distinct(auth, body(auth)[:2])
    reader = within(index, sites, "header read")
    distinct(reader, body(reader)[:1])
    loader = within(index, sites, "import callback")
    distinct(loader, body(loader)[0].body)
    handler = within(index, sites, "decode operation")
    distinct(handler, body(handler))
    config_path = next(owner.partition("::")[0] for key, owner, _ in sites if key == "default")
    config = index.by_path[config_path]
    fields = {stmt.targets[0].id for stmt in body(config) if isinstance(stmt, ast.Assign)}
    for node in ast.walk(handler):
        if isinstance(node, ast.Attribute) and node is not event(sites, "decode operation").func:
            need(node.attr in fields)
    caller = event(sites, "test")
    request = event(sites, "request")
    setup = event(sites, "client")
    p, q = sites[0][1].split("::")
    cls = unique(
        n
        for n in index.by_path[p].body
        if isinstance(n, ast.ClassDef) and n.name == q.split(".")[0]
    )
    fixture = unique(n for n in cls.body if n.name == "setUp")
    need(fixture.body[-1].value is setup)
    need(request.func.value.attr == fixture.body[-1].targets[0].attr)
    need(request.func.value.value.id == caller.args.args[0].arg)
    method = request.func.attr
    need(
        any(
            isinstance(fn, ast.FunctionDef) and fn.name == method
            for fn in event(sites, "view").body
        )
    )
    route = request.args[0].value
    root = event(sites, "URL configuration").value.value
    registry = index.by_path[index.modules[root]]
    rows = unique(n.value for n in registry.body if isinstance(n, ast.Assign))
    target = "^" + route.removeprefix("/") + "$"
    need(
        unique(pair for pair in rows.args[1:] if pair.elts[0].value == target)
        is event(sites, "URL match")
    )
    need(len({p.elts[0].value for p in rows.args[1:]}) == len(rows.args) - 1)
    header = unique(kw.value for kw in request.keywords if kw.arg == "HTTP_AUTHORIZATION")
    if isinstance(header, ast.Name):
        header = unique(
            n.value
            for n in caller.body
            if isinstance(n, ast.Assign)
            and isinstance(n.targets[0], ast.Name)
            and n.targets[0].id == header.id
        )
    if isinstance(header, ast.Call):
        need(header is event(sites, "format header") and event(sites, "token encoding"))
        raw = header.func.value.value.replace("{0}", "x").replace("{}", "x")
    else:
        raw = header.value
    need(type(raw) is str and 0 < len(raw) <= 4096 and all(32 <= ord(ch) < 127 for ch in raw))
    fields = raw.encode("ascii").split()
    defaults = [n for kind, _, n in sites if kind == "default"]
    scheme = defaults[0].value.args[-1].value
    need(len(fields) == 2 and fields[0].lower() == scheme.encode("ascii").lower())
    guard = event(sites, "scheme check")
    need(isinstance(guard.op, ast.Or) and isinstance(guard.values[1].ops[0], ast.NotEq))
    lower, upper = (event(sites, k) for k in ("missing credentials", "excess credentials"))
    need(isinstance(lower.ops[0], ast.Eq) and isinstance(upper.ops[0], ast.Gt))
    need(len(fields) != lower.comparators[0].value and len(fields) <= upper.comparators[0].value)
    need(event(sites, "invoke handler").args[0].slice.value == 1)
    func = defaults[1].value.args[-1].args[0].value
    module, qual = func.rsplit(".", 1)
    need(sites[-1][1] == index.modules[module] + "::" + qual)
    need(event(sites, "decode operation").func.attr == "decode")


def bindings(index, sites):
    """Veto eager effects and shadowing even when all the requested sites exist."""
    trusted = {
        "pytest.fixture",
        "pytest.yield_fixture",
        "pytest.mark.django_db",
    }
    critical = {
        "len",
        "getattr",
        "isinstance",
        "type",
        "int",
        "object",
        "Exception",
        "BaseException",
        "pytest_plugins",
        "pytestmark",
        "setUpModule",
        "setup_module",
    }
    yields = [node for key, _, node in sites if key == "fixture yield"]
    # Check import ancestors even if extraction needed only a child module.
    for module, path in index.modules.items():
        if path in index.nodes or not path.endswith("/__init__.py"):
            continue
        if any(p in index.nodes and k.startswith(module + ".") for k, p in index.modules.items()):
            for stmt in body(index.by_path[path]):
                need(isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Constant))
                need(module + "." + stmt.targets[0].id not in index.modules)
    for path, tree in index.nodes.items():
        env = imports(tree)
        reserved = critical | set(env)
        children = {n.name for n in body(tree) if isinstance(n, (ast.ClassDef, ast.FunctionDef))}
        for stmt in body(tree):
            if isinstance(stmt, ast.Assign):
                reserved.add(stmt.targets[0].id)
                # Only a URL table or settings defaults can run at module startup.
                for item in ast.walk(stmt.value):
                    if isinstance(item, ast.Call):
                        key = dotted(item.func)
                        if stmt.targets[0].id == "urlpatterns":
                            need(
                                env.get(key) == "django.conf.urls.patterns"
                                or key.endswith(".as_view")
                            )
                        else:
                            need(
                                key in {"getattr", "datetime.timedelta"}
                                or key in env
                                and env[key].rpartition(".")[0] in index.modules
                            )
        need(not (critical & (set(env) | children)))
        direct = {s.targets[0] for s in body(tree) if isinstance(s, ast.Assign)}
        for n in ast.walk(tree):
            if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
                need(n.id not in critical)
                if n.id in reserved or (path != index.conf and n.id in children):
                    need(n in direct)
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                need(n.name not in critical)
                for dec in n.decorator_list:
                    if isinstance(dec, ast.Call):
                        need(
                            env.get(dotted(dec.func)) == "zope.interface.implementer"
                            and len(dec.args) == 1
                            and isinstance(dec.args[0], ast.Name)
                            and not dec.keywords
                        )
                    else:
                        need(dotted(dec) in trusted)
                if isinstance(n, ast.FunctionDef):
                    need(not (n.returns or any(a.annotation for a in n.args.args)))
                    need(all(isinstance(v, ast.Constant) for v in n.args.defaults))
            if isinstance(n, ast.arg):
                need(n.arg not in reserved)
            if isinstance(n, (ast.Yield, ast.YieldFrom)):
                need(n in yields)
            if isinstance(n, ast.Call):
                keys = [kw.arg for kw in n.keywords if kw.arg is not None]
                need(len(keys) == len(set(keys)))
            need(not isinstance(n, (ast.Await, ast.AsyncFor, ast.AsyncWith)))


def replay(files, adapter, sid):
    index = Index(files)
    extraction = relay_delivery_django if adapter == "django" else relay_delivery_pyramid
    trace = extraction.extract(index, sid)
    sites = trace.sites
    need(sites[0][1] == sid)
    bindings(index, sites)
    if adapter == "django":
        django(index, sites)
    else:
        pyramid(sites)
    request = event(sites, "request")
    path = request.args[0].value
    need(
        len(path) <= 256
        and path.startswith("/")
        and "//" not in path
        and re.search("[^/a-zA-Z0-9_-]", path) is None
    )
    evidence = []
    for label, owner, node in sites:
        evidence.append(
            dict(
                span=locate(index, owner, node),
                syntax=digest(ast.dump(node)),
                phase=label,
                owner=owner,
                kind=node.__class__.__name__,
            )
        )
    return dict(
        application=trace.application, route=path, method=request.func.attr, path=evidence
    ), sites


def verify(base, head, settings, record):
    """Decline malformed or contradictory proofs, even when their individual sites exist."""
    try:
        adapter = record["adapter"]
        test = record["test"]
        eligible(base, head, settings, adapter)
        original, left = replay(base, adapter, test)
        changed, right = replay(head, adapter, test)
        need(len(left) == len(right))
        for i, (phase, owner, _) in enumerate(left):
            need(right[i][:2] == (phase, owner))
        need(original["path"][0]["syntax"] == changed["path"][0]["syntax"])
        need(original["path"][-1]["syntax"] != changed["path"][-1]["syntax"])
        need(all(original[key] == changed[key] for key in ("application", "method", "route")))
        a, b = left[-1][-1], right[-1][-1]
        if isinstance(a, ast.Call):
            need(isinstance(b, ast.Call) and ast.unparse(a.func) == ast.unparse(b.func))
        else:
            wrapper = unique(n for n in (a, b) if isinstance(n, ast.Try))
            guard = unique(n for n in (a, b) if isinstance(n, ast.If))
            need(wrapper.handlers and ast.dump(wrapper.body[0]) == ast.dump(guard))
        expected = dict(
            version=VERSION,
            test=test,
            adapter=adapter,
            conditions=CONDITIONS[adapter],
            inputs=[digest(obj) for obj in (base, head, settings)],
            base=original,
            head=changed,
        )
        return digest(record) == digest(expected) and json.loads(json.dumps(record)) == record
    except FAILURES:
        return False

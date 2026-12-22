"""Follow one returned closure through a short sequence of ordinary integer calls."""

import ast

from codeimpact.partial_bindings import audit, dotted
from scripts.formatter_bindings import code
from scripts.postponed_imports import require, span
from scripts.wrapper_bindings import (
    RESERVED,
    header,
    key_contract,
    mapping,
    method,
    methods,
    statements,
    unique,
)

# Match only the executed locked branch. Keep the two write contracts separate.
LOOKUP = """k = key(*args, **kwargs)
try:
    with lock:
        return cache[k]
except KeyError:
    pass
v = func(*args, **kwargs)"""
WRITES = {
    "assignment": """try:
    with lock:
        cache[k] = v
except ValueError:
    pass
return v""",
    "setdefault": """try:
    with lock:
        return cache.setdefault(k, v)
except ValueError:
    return v""",
}


def factory(modules, path, fn):
    env = modules[path]
    require(isinstance(fn, ast.FunctionDef) and not fn.decorator_list)
    require(
        [a.arg for a in fn.args.args] == ["cache", "key", "lock"] and len(fn.args.defaults) == 2
    )
    key = dotted(fn.args.defaults[0])
    require(key and header(fn) == f"cache, key={key}, lock=None")
    if key in env["links"]:
        origin, token, binding = env["links"][key]
    else:
        require(key in env["defs"])
        origin, token, binding = path, env["defs"][key], env["defs"][key]
    hashing = key_contract(modules[origin], token)
    outer = statements(fn)
    require(len(outer) == 2 and isinstance(outer[0], ast.FunctionDef))
    dec = outer[0]
    require(
        not dec.decorator_list
        and header(dec) == "func"
        and ast.unparse(outer[1]) == "return " + dec.name
    )
    body = statements(dec)
    require(
        len(body) == 2
        and isinstance(body[0], ast.If)
        and ast.unparse(body[0].test) == "cache is None"
    )
    require(len(body[0].orelse) == 1)
    branch = body[0].orelse[0]
    require(
        isinstance(branch, ast.If)
        and ast.unparse(branch.test) == "lock is None"
        and len(branch.orelse) == 1
    )
    wrapper = branch.orelse[0]
    require(
        isinstance(wrapper, ast.FunctionDef)
        and not wrapper.decorator_list
        and header(wrapper) == "*args, **kwargs"
    )
    require(
        wrapper.name not in RESERVED | {"cache", "func", "lock", "key", "functools"}
        and dec.name not in {"cache", "lock", "key", "functools", "KeyError", "ValueError"}
    )
    for other in (body[0].body, branch.body):
        require(
            len(other) == 1
            and isinstance(other[0], ast.FunctionDef)
            and other[0].name == wrapper.name
            and not other[0].decorator_list
            and header(other[0]) == "*args, **kwargs"
        )
    require(
        "import functools" in env["imports"]
        and ast.unparse(body[1]) == f"return functools.update_wrapper({wrapper.name}, func)"
    )
    steps = statements(wrapper)
    require(code(steps[:3]) == code(ast.parse(LOOKUP).body))
    kinds = [k for k, s in WRITES.items() if code(steps[3:]) == code(ast.parse(s).body)]
    require(len(kinds) == 1)
    write = steps[3].body[0].body[0]
    return dict(
        definition=span(fn),
        factory_return=span(outer[1]),
        decorator=span(dec),
        key_module=origin,
        key_binding=span(binding),
        key_function=span(token),
        hashing=hashing,
        wrapper=span(wrapper),
        wrapper_return=span(body[1]),
        lookup=span(steps[1].body[0].body[0]),
        operation=dict(kind=kinds[0], site=span(write), text=ast.unparse(write)),
    )


def test_setup(snapshot, path):
    """Limit package setup to inert unittest mixin definitions."""
    if "/" not in path:
        return
    require(path.count("/") == 1)
    source = snapshot.files.get(path.split("/")[0] + "/__init__.py", "")
    tree = ast.parse(source)
    unique(tree)
    for n in statements(tree):
        if isinstance(n, ast.Import):
            require(ast.unparse(n) in {"import sys", "import unittest"})
            continue
        require(
            isinstance(n, ast.ClassDef)
            and code(n.bases) == ["object"]
            and not n.decorator_list
            and not n.keywords
            and not n.type_params
        )
        for f in statements(n):
            if isinstance(f, ast.Assign):
                require(ast.unparse(f) == "Cache = None")
            else:
                require(isinstance(f, ast.FunctionDef))
                header(f)
                require(
                    not f.args.defaults
                    and code(f.decorator_list)
                    in (
                        [],
                        ["unittest.skipUnless(sys.version_info >= (3, 7), 'requires Python 3.7')"],
                    )
                )


def client(snapshot, path, root, public, modules):
    test_setup(snapshot, path)
    tree = ast.parse(snapshot.files[path])
    classes = {}
    funcs = {}
    imports = {}
    bound = []
    for n in statements(tree):
        if isinstance(n, ast.Import):
            require(len(n.names) == 1)
            a = n.names[0]
            if a.name == root:
                bound.append((a.asname or root, public, n))
            elif a.name == root + ".keys":
                require(any(p.removeprefix("src/") == root + "/keys.py" for p in modules))
                require(not a.asname and bound and bound[0][0] == root and root in imports)
                continue
            else:
                require(ast.unparse(n) == "import unittest")
            name = a.asname or a.name
        elif isinstance(n, ast.ImportFrom):
            require(
                not n.level and n.module == root and len(n.names) == 1 and n.names[0].name == public
            )
            name = n.names[0].asname or public
            bound.append((name, None, n))
        elif isinstance(n, ast.ClassDef):
            bases = code(n.bases)
            require(
                bases in (["object"], ["unittest.TestCase"])
                or (
                    len(bases) == 2
                    and bases[0] == "unittest.TestCase"
                    and bases[1] in classes
                    and code(classes[bases[1]][0].bases) == ["object"]
                )
            )
            require(bases == ["object"] or "unittest" in imports)
            members = methods(n)
            for f in members.values():
                require(not f.decorator_list and not f.args.defaults)
                header(f)
                require(f.name.startswith("test_") or f.name in {"cache", "func"})
            classes[n.name] = (n, members)
            name = n.name
        else:
            require(isinstance(n, ast.FunctionDef) and not n.decorator_list and not n.args.defaults)
            header(n)
            require(
                n.name
                not in {
                    "setup_module",
                    "setup_function",
                    "setUpModule",
                    "load_tests",
                    "pytest_generate_tests",
                }
            )
            funcs[n.name] = n
            name = n.name
        require(name not in imports and name not in RESERVED)
        imports[name] = n
    scope = audit(tree.body)
    require(len(bound) == 1 and not scope.wildcard and not scope.blocked & imports.keys())
    local, member, source = bound[0]
    if classes:
        require("unittest" in imports and ast.unparse(imports["unittest"]) == "import unittest")
    return local, local + "." + member if member else local, source, classes, funcs


def providers(classes, owner):
    node, _ = classes[owner]
    bases = code(node.bases)
    if bases == ["object"]:
        mixin = owner
        targets = []
        for name, (sub, _) in classes.items():
            if mixin in code(sub.bases):
                require(code(sub.bases) == ["unittest.TestCase", mixin])
                targets.append(name)
        require(targets)
    else:
        require(len(bases) == 2 and bases[0] == "unittest.TestCase" and bases[1] in classes)
        mixin = bases[1]
        require(code(classes[mixin][0].bases) == ["object"])
        targets = [owner]
    require(not any(set(code(n.bases)) & set(targets) for n, _ in classes.values()))
    require("func" in classes[mixin][1])
    callback = classes[mixin][1]["func"]
    method(
        callback,
        "self, *args, **kwargs",
        """if hasattr(self, 'count'):
    self.count += 1
else:
    self.count = 0
return self.count""",
    )
    for name in sorted(targets):
        _, members = classes[name]
        require("cache" in members and "func" not in members)
        if name != owner:
            require(not (members.keys() & classes[mixin][1].keys() - {"cache"}))
        yield name, members["cache"], callback


def number(expr):
    require(isinstance(expr, ast.Constant) and type(expr.value) is int and 0 <= expr.value <= 1000)
    return expr.value


def receivers(classes, owner, funcs, callback, expr, local, exports, modules):
    if not owner:
        require(dotted(callback) in funcs and ast.unparse(expr) in {"{}", "dict()"})
        fn = funcs[dotted(callback)]
        method(fn, "value", "return value")
        return [{"callback": span(fn), "capacity": None, "constructor": span(expr), "class": None}]
    require(
        dotted(callback) == "self.func"
        and isinstance(expr, ast.Call)
        and dotted(expr.func) == "self.cache"
        and len(expr.args) == 1
        and not expr.keywords
    )
    size = number(expr.args[0])
    results = []
    for name, provider, fn in providers(classes, owner):
        require(header(provider) == "self, minsize")
        row = dict(provider=span(provider), callback=span(fn), capacity=None)
        row["class"] = name
        if code(statements(provider)) != ["return dict()"]:
            require(
                code(statements(provider)) == [f"return {local}.Cache(maxsize=minsize)"]
                and "Cache" in exports
            )
            origin, cls, binding = exports["Cache"]
            require(isinstance(cls, ast.ClassDef))
            row.update(
                capacity=size,
                constructor=span(cls),
                cache_module=origin,
                cache_export=span(binding),
                methods=mapping(modules[origin], cls),
            )
        results.append(row)
    return results


def lock_class(lock):
    require(
        isinstance(lock, ast.ClassDef)
        and code(lock.bases) in ([], ["object"])
        and not lock.decorator_list
        and not lock.keywords
        and not lock.type_params
    )
    fields = statements(lock)
    require(len(fields) == 3 and ast.unparse(fields[0]) == "count = 0")
    enter, leave = fields[1:]
    require(
        isinstance(enter, ast.FunctionDef)
        and enter.name == "__enter__"
        and isinstance(leave, ast.FunctionDef)
        and leave.name == "__exit__"
    )
    method(enter, "self", f"{lock.name}.count += 1")
    method(leave, "self, *exc", "pass")


def calls(steps, store, lock, wrapper, receiver):
    """Prove all preceding assertions and run a bounded abstract cache per receiver."""
    contents = {}
    events = []
    entries = 0
    computes = 0
    require(1 <= len(steps) <= 16)
    for stmt in steps:
        if isinstance(stmt, ast.Assert):
            check = stmt.test
            require(
                isinstance(check, ast.Compare)
                and len(check.ops) == 1
                and isinstance(check.ops[0], ast.Eq)
            )
            expr, expected = check.left, check.comparators[0]
        else:
            require(
                receiver["class"]
                and isinstance(stmt, ast.Expr)
                and isinstance(stmt.value, ast.Call)
            )
            call = stmt.value
            require(
                dotted(call.func) == "self.assertEqual"
                and len(call.args) == 2
                and not call.keywords
            )
            expr, expected = call.args
        if dotted(expr) == wrapper + ".__wrapped__":
            require(receiver["class"] and dotted(expected) == "self.func")
            continue
        if dotted(expr) == lock + ".count":
            result = entries
        elif ast.unparse(expr) == f"len({store})":
            result = len(contents)
        else:
            require(
                isinstance(expr, ast.Call)
                and dotted(expr.func) == wrapper
                and len(expr.args) == 1
                and not expr.keywords
            )
            key = number(expr.args[0])
            hit = key in contents
            entries += 1 if hit else 2
            if hit:
                result = contents[key]
            else:
                result = computes if receiver["class"] else key
                computes += 1
                cap = receiver["capacity"]
                if cap != 0:
                    require(cap is None or len(contents) < cap)
                    contents[key] = result
            events.append(
                dict(
                    call=span(expr),
                    key=key,
                    outcome="hit" if hit else "miss",
                    entries=entries,
                    stored=not hit and key in contents,
                    result=result,
                )
            )
        require(number(expected) == result)
    require(events and events[0]["outcome"] == "miss")
    receiver["events"] = events


def trace(scope, qualified, exports, modules):
    local, spelling, source, classes, funcs = scope
    owner, _, name = qualified.rpartition(".")
    require(not owner or owner in classes)
    namespace = classes[owner][1] if owner else funcs
    require(name in namespace)
    fn = namespace[name]
    require(header(fn) == ("self" if owner else "") and not fn.decorator_list)
    stmts = statements(fn)
    require(len(stmts) >= 4)
    lock, create, assign = stmts[:3]
    lock_class(lock)
    for n in (create, assign):
        require(
            isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
        )
    store, wrapper = create.targets[0].id, assign.targets[0].id
    bindings = {store, wrapper, lock.name}
    require(len(bindings) == 3 and not bindings & (RESERVED | {local, "self"} | funcs.keys()))
    require(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal, ast.NamedExpr))
            for n in ast.walk(fn)
        )
    )
    apply = assign.value
    require(isinstance(apply, ast.Call) and len(apply.args) == 1 and not apply.keywords)
    factory_call = apply.func
    require(
        isinstance(factory_call, ast.Call)
        and dotted(factory_call.func) == spelling
        and code(factory_call.args) == [store]
        and len(factory_call.keywords) == 1
        and factory_call.keywords[0].arg == "lock"
        and ast.unparse(factory_call.keywords[0].value) == lock.name + "()"
    )
    targets = receivers(classes, owner, funcs, apply.args[0], create.value, local, exports, modules)
    for target in targets:
        calls(stmts[3:], store, lock.name, wrapper, target)
    require(all(r["events"] == targets[0]["events"] for r in targets))
    return dict(
        test=span(fn),
        binding=span(source),
        spelling=spelling,
        lock=span(lock),
        lock_name=lock.name,
        lock_call=span(factory_call.keywords[0].value),
        cache=span(create),
        call=span(factory_call),
        application=span(apply),
        bound=wrapper,
        receivers=targets,
    )

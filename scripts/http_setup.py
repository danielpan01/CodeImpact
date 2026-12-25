"""Prove entry to an edited option normalization, independent of any later HTTP result."""

import ast
from functools import lru_cache

from codeimpact.arguments import binding
from codeimpact.partial_bindings import audit, dotted
from scripts import http_contracts as contracts
from scripts.http_flow import (
    DEPTH,
    ITEMS,
    MAX_CHARS,
    SOURCES,
    Fact,
    Work,
    bind,
    loc,
    read,
)
from scripts.postponed_imports import Unsupported, require, span
from scripts.transfer_setup import module, normalization, one

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
ERRORS = (
    Unsupported,
    KeyError,
    ValueError,
    SyntaxError,
    RecursionError,
    TypeError,
    IndexError,
    AttributeError,
)


def plain(fn):
    require(
        not fn.decorator_list
        and not fn.type_params
        and not any(
            isinstance(n, (ast.Global, ast.Nonlocal, ast.Yield, ast.YieldFrom, ast.NamedExpr))
            for n in ast.walk(fn)
        )
    )


def constructor(cls):
    require(
        not cls.keywords
        and not cls.type_params
        and not cls.decorator_list
        and len(cls.bases) <= 1
        and all(isinstance(b, ast.Name) for b in cls.bases)
    )
    for n in cls.body:
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        require(
            isinstance(n, ast.FunctionDef)
            and (n.name == "__init__" or not n.name.startswith("__"))
            and all(dotted(d) == "abc.abstractmethod" for d in n.decorator_list)
        )
    fn = one(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
    plain(fn)
    require(
        not fn.args.vararg
        and not fn.args.kwarg
        and fn.args.args[0].arg == "self"
        and not {"super", "__class__", "set", "len"}
        & (
            set(audit(fn.body, local=True).counts)
            | {p.arg for p in fn.args.args + fn.args.kwonlyargs}
        )
    )
    return fn


def path_to_class(files, parse, owner, name):
    """Resolve one import or explicit re-export. A star must have a closed provider."""
    body = ast.parse(files[owner]).body
    exports = []
    if owner.endswith("/__init__.py"):
        require(not name.startswith("_") and 0 < len(body) <= 4)
        choices = []
        for n in body:
            require(
                isinstance(n, ast.ImportFrom) and n.level == 1 and n.module and "." not in n.module
            )
            target = owner.rsplit("/", 1)[0] + "/" + n.module + ".py"
            require(target[:-3] + "/__init__.py" not in files)
            tree = parse(target)
            check = audit(tree.body)
            require(not check.wildcard and not check.counts["__getattr__"])
            for a in n.names:
                if a.name == "*":
                    require(not check.counts["__all__"] and not check.counts["__dir__"])
                    if check.counts[name]:
                        choices.append((target, name, n))
                elif (a.asname or a.name) == name:
                    choices.append((target, a.name, n))
        target, name, site = choices[-1]
        # A preceding star may have re-exported precisely the same class.
        for earlier, alias, _ in choices[:-1]:
            link = one(
                i
                for i in parse(earlier).body
                if isinstance(i, ast.ImportFrom)
                for a in i.names
                if (a.asname or a.name) == alias and a.name == name
            )
            require(audit(parse(earlier).body).counts[alias] == 1)
            require(link.level == 1 and link.module == target.split("/")[-1][:-3])
        exports.append(loc(owner, site))
        owner = target
    tree = parse(owner)
    scope = audit(tree.body)
    require(scope.counts[name] == 1 and name not in scope.blocked)
    cls = one(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name)
    return owner, cls, exports


class Reached(Exception):
    def __init__(self, row):
        self.row = row


class Query:
    def __init__(self, files, parse, sid, target, driver, work):
        self.files, self.parse, self.sid, self.target, self.driver = (
            files,
            parse,
            sid,
            target,
            driver,
        )
        self.work = work
        self.route = [sid]
        self.hops = []
        self.setup = []
        self.contracts = set()
        self.local = {}
        self.branch = "literal"
        self.stopped = None

    def push(self, path, call, provider, cls, fn, kind="call"):
        dest = provider + "::" + (cls.name + "." if cls else "") + fn.name
        require(dest not in self.route and len(self.route) <= DEPTH)
        self.route.append(dest)
        self.hops.append(
            dict(call=list(loc(path, call)), target=list(loc(provider, fn)), kind=kind)
        )

    def resolve(self, path, symbol, env):
        if symbol in env:
            ref = env[symbol]
            require(ref.kind == "class")
            return ref.value
        tree = self.parse(path)
        scope = audit(tree.body)
        require(not scope.wildcard and symbol not in scope.blocked)
        if symbol in self.local:
            imp = self.local[symbol]
            require(not scope.counts[symbol])
        else:
            require(scope.counts[symbol] == 1)
            imp = one(
                i
                for i in tree.body
                if isinstance(i, ast.ImportFrom)
                for a in i.names
                if (a.asname or a.name) == symbol
            )
        member = one(a.name for a in imp.names if (a.asname or a.name) == symbol)
        require(imp.module and imp.level in (0, 1))
        root = imp.module.replace(".", "/")
        if imp.level:
            root = path.rsplit("/", 1)[0] + "/" + root
        elif "/" in root:
            init = root.split("/")[0] + "/__init__.py"
            require(not self.files.get(init, "").strip())
        require(
            "src/" + root + ".py" not in self.files
            and "src/" + root + "/__init__.py" not in self.files
        )
        owner = one(p for p in (root + ".py", root + "/__init__.py") if p in self.files)
        provider, cls, exports = path_to_class(self.files, self.parse, owner, member)
        self.setup.extend([loc(path, imp), *exports])
        return provider, cls

    def policy(self, path, cls, call, env, caller, supplied):
        tree = self.parse(path)
        scope = audit(tree.body)
        require(not any(scope.counts[k] for k in ("super", "set", "len", "__getattr__")))
        seen = set()
        while True:
            require(len(seen) < 4 and cls.name not in seen and scope.counts[cls.name] == 1)
            seen.add(cls.name)
            fn = constructor(cls)
            self.push(caller, call, path, cls, fn)
            values = bind(fn, call, env, caller, path, self.work, method=True, supplied=supplied)
            for fact in values.values():
                self.setup.extend(fact.sites)
            if self.route[-1] == self.target:
                require(not cls.bases)
                if len(fn.body) == 1:
                    stmt = fn.body[0]
                    require(isinstance(stmt, (ast.Assign, ast.AnnAssign)))
                    field = one(stmt.targets) if isinstance(stmt, ast.Assign) else stmt.target
                    require(
                        isinstance(field, ast.Attribute)
                        and dotted(field.value) == "self"
                        and not field.attr.startswith("__")
                        and stmt.value
                    )
                    value = read(stmt.value, values, path, self.work)
                    require(value.kind in {"literal", "tuple", "set", "list"})
                    self.setup.extend(value.sites)
                    raise Reached(
                        self.hit(field.attr, "assign", path, span(stmt), ast.dump(stmt.value))
                    )
                key, operation, modern = normalization(fn)
                data = values[key]
                require(
                    data.kind == "literal"
                    and data.value is None
                    or data.kind in {"list", "tuple", "set"}
                    and all(type(x) is str for x in data.value)
                )
                # No descriptor can intercept these writes. Validate the prefix
                # separately from the expression matcher used by the parent.
                fields = set()
                for stmt in fn.body:
                    self.work.step()
                    if isinstance(stmt, ast.If):
                        require(
                            isinstance(stmt.test, ast.Compare)
                            and isinstance(stmt.test.left, ast.Name)
                        )
                        require(stmt.test.left.id in values)
                        value = stmt.body[0].value
                        if isinstance(value, ast.Set):
                            require(stmt.test.left.id == key and len(value.elts) <= ITEMS)
                        else:
                            require(stmt.test.left.id != key)
                    else:
                        field = stmt.target.attr
                        require(field not in fields and not field.startswith("__"))
                        fields.add(field)
                    if span(stmt) == operation:
                        break
                raise Reached(
                    self.hit(key, "normalize" if modern else "assign", path, operation, None)
                )
            first = fn.body[0]
            require(
                isinstance(first, ast.Expr)
                and isinstance(first.value, ast.Call)
                and ast.unparse(first.value.func) == "super().__init__"
            )
            base = one(cls.bases).id
            cls = one(
                n
                for n in tree.body
                if isinstance(n, ast.ClassDef) and n.name == base and n.lineno < fn.lineno
            )
            env, call, caller, supplied = values, first.value, path, None

    def hit(self, key, op, path, site, syntax):
        return dict(
            path=self.route,
            hops=self.hops,
            field=key,
            syntax=syntax,
            outcome="setup",
            operations={op: [path, *site]},
            contracts=sorted(self.contracts),
            branch=self.branch,
            provenance=[list(x) for x in sorted(set(self.setup))],
        )

    def owner(self, caller, path, cls, call, env, supplied):
        members = contracts.plain_members(cls)
        fn = members["__init__"]
        require(isinstance(fn, ast.FunctionDef) and fn.args.args[0].arg == "self")
        plain(fn)
        self.local = {}
        require(not fn.decorator_list)
        locals_ = {a.arg for a in ast.walk(fn.args) if isinstance(a, ast.arg)}
        assigned = audit(fn.body, local=True).counts
        require(not assigned["self"] and not assigned.keys() & locals_)
        shadow = locals_ | assigned.keys()
        require(
            not shadow & {"len", "logging", "ClientSession"}
            and not audit(self.parse(path).body).counts["len"]
        )
        self.push(caller, call, path, cls, fn)
        values = bind(fn, call, env, caller, path, self.work, method=True, supplied=supplied)
        fields = set()
        for stmt in fn.body:
            self.work.step()
            if isinstance(stmt, ast.If):
                # A supplied, non-None session takes the direct local-copy branch.
                test = stmt.test
                require(
                    isinstance(test, ast.Compare)
                    and isinstance(test.left, ast.Name)
                    and ast.unparse(test) == test.left.id + " is not None"
                )
                active = values[test.left.id]
                if active.kind == "fixture_result":
                    chosen = stmt.body
                else:
                    require(active.kind == "literal" and active.value is None)
                    chosen = stmt.orelse
                for child in chosen:
                    name, v = binding(child)
                    require(name not in values)
                    if isinstance(v, ast.Call):
                        contracts.imported(
                            self.parse(path).body, "ClientSession", "aiohttp", "ClientSession"
                        )
                        require(
                            isinstance(v.func, ast.Name)
                            and v.func.id == "ClientSession"
                            and v.func.id not in values
                            and fn.args.vararg
                            and fn.args.kwarg
                            and ast.unparse(v)
                            == f"ClientSession(*{fn.args.vararg.arg}, **{fn.args.kwarg.arg})"
                            and "aiohttp 3.9.5" in self.contracts
                        )
                        values[name] = Fact("session")
                    else:
                        values[name] = read(v, values, path, self.work)
                    self.setup.append(loc(path, child))
                continue
            require(isinstance(stmt, (ast.Assign, ast.AnnAssign)))
            target = one(stmt.targets) if isinstance(stmt, ast.Assign) else stmt.target
            require(
                isinstance(target, ast.Attribute)
                and dotted(target.value) == "self"
                and not target.attr.startswith("__")
                and target.attr not in fields
                and target.attr not in members
            )
            fields.add(target.attr)
            self.setup.append(loc(path, stmt))
            v = stmt.value
            if isinstance(v, ast.BoolOp) and isinstance(v.op, ast.Or):
                first, default = v.values
                fact = read(first, values, path, self.work)
                require(
                    fact.kind == "literal" and fact.value is None and isinstance(default, ast.Call)
                )
                if dotted(default.func) == "logging.getLogger":
                    contracts.imported(self.parse(path).body, "logging", "logging")
                    require(
                        "logging" not in values
                        and not default.keywords
                        and isinstance(one(default.args), ast.Constant)
                        and type(default.args[0].value) is str
                    )
                    self.contracts.add("stdlib logging")
                    continue
                require(isinstance(default.func, ast.Name) and default.func.id not in shadow)
                source, child = self.resolve(path, default.func.id, values)
                require(source == self.target.split("::")[0])
                self.branch = "delegated default"
                self.policy(source, child, default, values, path, None)
            read(v, values, path, self.work)
        raise Unsupported

    def expression(self, path, node, env, depth=0):
        try:
            return self.evaluate(path, node, env, depth)
        except ERRORS:
            if self.stopped is None:
                name = dotted(node.func) if isinstance(node, ast.Call) else None
                self.stopped = f"{path}:{node.lineno} ({name or type(node).__name__})"
            raise

    def evaluate(self, path, node, env, depth):
        self.work.use(depth)
        tree = self.parse(path)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            owner = env[node.value.id]
            require(owner.kind == "application_owner" and owner.value == node.attr)
            return Fact("application").at(loc(path, node), *owner.sites)
        if (
            isinstance(node, ast.Attribute)
            or isinstance(node, ast.Call)
            and dotted(node.func) == "random.seed"
        ):
            self.contracts.add("stdlib random")
            return contracts.random_fact(node, tree, env, path, self.work)
        if isinstance(node, ast.Name) and node.id not in env:
            return Fact("class", self.resolve(path, node.id, env), (loc(path, node),))
        awaited = isinstance(node, ast.Await)
        if awaited:
            node = node.value
            require(isinstance(node, ast.Call))
        if not isinstance(node, ast.Call):
            return read(node, env, path, self.work)
        if isinstance(node.func, ast.Attribute):
            owner = self.expression(path, node.func, env, depth + 1)
            require(
                owner.kind == "application" and not node.args and not node.keywords and not awaited
            )
            return owner.at(loc(path, node))
        require(isinstance(node.func, ast.Name))
        symbol = node.func.id
        if symbol in env and env[symbol].kind == "fixture":
            app = self.expression(path, one(node.args), env, depth + 1)
            require(awaited and not node.keywords and app.kind == "application")
            return Fact("fixture_result").at(loc(path, node), *app.sites)
        helper = [n for n in tree.body if isinstance(n, FUNCTIONS) and n.name == symbol]
        if helper:
            fn = one(helper)
            plain(fn)
            require(
                symbol not in env
                and symbol not in self.local
                and audit(tree.body).counts[symbol] == 1
            )
        else:
            provider, cls = self.resolve(path, symbol, env)
        require(len(node.args) + len(node.keywords) <= ITEMS)
        supplied = {}
        for n in [*node.args, *(k.value for k in node.keywords)]:
            supplied[n] = self.expression(path, n, env, depth + 1)
        if helper:
            require(
                len(self.route) == 1
                and awaited == isinstance(fn, ast.AsyncFunctionDef)
                and not fn.args.vararg
                and not fn.args.kwarg
            )
            values = bind(fn, node, env, path, path, self.work, supplied=supplied)
            self.push(path, node, path, None, fn)
            self.local = {}
            self.walk(path, fn, values)
        require(not awaited)
        if provider == self.target.split("::")[0]:
            self.policy(provider, cls, node, env, path, supplied)
        if provider.rsplit("/", 1)[0] == self.target.rsplit("/", 1)[0]:
            self.owner(path, provider, cls, node, env, supplied)
        contracts.fixture_driver(self.driver)
        require(not node.args and not node.keywords and "pytest auto" in self.contracts)
        self.contracts.add("aiohttp 3.9.5")
        instance = contracts.application(self.parse(provider), cls, provider, self.work)
        self.setup.extend([*instance.sites, loc(path, node)])
        return instance

    def walk(self, path, fn, env):
        scope = audit(fn.body, local=True)
        args = set(env)
        require(not scope.wildcard and not args.intersection(scope.counts))
        require(
            not any(
                isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
                for n in ast.walk(fn)
            )
        )
        self.local = {}
        for n in fn.body:
            self.work.step()
            if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
                continue
            if isinstance(n, ast.ImportFrom):
                require(not n.level)
                for a in n.names:
                    name = a.asname or a.name
                    require(scope.counts[name] == 1)
                    self.local[name] = n
                    self.resolve(path, name, env)
                continue
            if isinstance(n, FUNCTIONS):
                require(
                    not n.decorator_list
                    and not n.type_params
                    and not n.args.defaults
                    and not any(n.args.kw_defaults)
                    and scope.counts[n.name] == 1
                )
                if (
                    any(isinstance(a, ast.arg) and a.annotation for a in ast.walk(n.args))
                    or n.returns
                ):
                    require(
                        any(
                            isinstance(x, ast.ImportFrom)
                            and x.module == "__future__"
                            and any(a.name == "annotations" for a in x.names)
                            for x in self.parse(path).body
                        )
                    )
                env[n.name] = Fact("callable", n.name, (loc(path, n),))
                self.branch = "local callback"
                continue
            if isinstance(n, (ast.With, ast.AsyncWith)):
                expr = one(n.items).context_expr
            else:
                require(
                    isinstance(n, (ast.Assign, ast.AnnAssign, ast.Expr, ast.Return)) and n.value
                )
                expr = n.value
            for child in ast.walk(expr):
                if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
                    require(not scope.counts[child.id] or child.id in env or child.id in self.local)
            if isinstance(expr, ast.Await):
                self.branch = "inline argument"
            fact = self.expression(path, expr, env)
            self.setup.extend(fact.sites)
            if isinstance(n, ast.Expr):
                continue
            name, _ = binding(n)
            require(scope.counts[name] == 1 and name not in env)
            env[name] = fact
        raise Unsupported


def trace(snapshot, sid, target, driver, parse, work, notes=None):
    client, name = sid.split("::")
    tree = parse(client)
    counts = audit(tree.body).counts
    require(
        counts[name] == 1
        and not any(
            counts[k]
            for k in (
                "pytestmark",
                "pytest_plugins",
                "setup_function",
                "setup_module",
                "aiohttp_client_cls",
            )
        )
    )
    fn = one(n for n in tree.body if isinstance(n, FUNCTIONS) and n.name == name)
    results = []
    for row in contracts.rows(fn, tree, client, driver, work):
        q = Query(snapshot.files, parse, sid, target, driver, work)
        if isinstance(fn, ast.AsyncFunctionDef):
            q.contracts.add("pytest auto")
        try:
            q.walk(client, fn, row)
        except Reached as hit:
            results.append(hit.row)
        except ERRORS:
            if notes is not None and q.stopped:
                notes[sid] = (
                    "Constructor analysis stopped at "
                    + q.stopped
                    + ". Completion or binding is unproved."
                )
            raise
    require(
        results
        and all(
            r["path"] == results[0]["path"] and r["operations"] == results[0]["operations"]
            for r in results
        )
    )
    return results[0] | dict(
        rows=len(results),
        provenance=[
            list(p) for p in sorted({tuple(site) for row in results for site in row["provenance"]})
        ],
    )


def parser(snapshot):
    @lru_cache(maxsize=SOURCES)
    def parse(path):
        return module(snapshot.files[path], frozenset())[0]

    return parse


def prove(pair, report, metadata, notes=None):
    targets = [s for s in report.changed if s.endswith(".__init__") and s.count("/") <= 1]
    if len(targets) != 1 or report.removed or pair.base.files.keys() != pair.head.files.keys():
        return {}
    target = targets[0]
    if any(
        len(s.files) > SOURCES
        or sum(map(len, s.files.values())) > MAX_CHARS
        or any(p.endswith("conftest.py") for p in s.files)
        or any(
            p.split("/")[0].removesuffix(".py")
            in {"aiohttp", "pytest", "random", "logging", "pytest_aiohttp"}
            for p in s.files
        )
        for s in (pair.base, pair.head)
    ):
        return {}
    tests = sorted(n.id for n in report.nodes if n.kind == "test" and n.id not in report.changed)
    if len(tests) > 64:
        return {}
    result = {}
    sides = [
        ("before", pair.base, metadata.get("base", {}), parser(pair.base)),
        ("after", pair.head, metadata.get("head", {}), parser(pair.head)),
    ]
    for sid in tests:
        try:
            proof = {
                side: trace(snapshot, sid, target, driver, parse, Work(), notes)
                for side, snapshot, driver, parse in sides
            }
            a, b = proof.values()
            require(
                a["path"] == b["path"]
                and a["field"] == b["field"]
                and "assign" in a["operations"]
                and (
                    a["syntax"] is None
                    and "normalize" in b["operations"]
                    or a["syntax"] is not None
                    and b["syntax"] is not None
                    and a["syntax"] != b["syntax"]
                )
            )
            result[sid] = proof
        except ERRORS:
            continue
    return result

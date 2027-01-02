"""Bounded Pyramid/WebTest syntax facts. No selection, scores or labels."""

import ast
from dataclasses import dataclass
from pathlib import PurePosixPath

from scripts.operation_record import digest
from scripts.relay_delivery_syntax import SHARED, body, complete, literal
from scripts.runner_settings import compare
from scripts.wsgi_sources import (
    BANNED,
    Open,
    Source,
    dotted,
    fixture,
    function,
    lexical,
    path_id,
    require,
    safe_url,
    site,
)

VERSION = "request-service-v1"
ASSUMPTIONS = SHARED + [
    "Pyramid testing setUp uses a fresh registry and immediate actions; include runs includeme",
    "WebTest sends the first synchronous local GET to its supplied WSGI application",
    "Pyramid runs the root before ordinary traversal and one matching view",
    "Fresh request, standard method binding, no externally seeded cache or interception",
    "Reification invokes the getter on first read and caches a successful result on this request",
    "Compatible Wired, Pyramid and Zope interfaces on each revision; arrival only",
]
MARKERS = ("add_request_method", "reify", "make_wsgi_app", "create_container", "webtest")
RESERVED = {
    "getattr",
    "isinstance",
    "object",
    "type",
    "str",
    "setattr",
    "property",
    "globals",
    "locals",
    "vars",
    "delattr",
}
CRITICAL = {
    "registry",
    "context",
    "__dict__",
    "__class__",
    "response",
    "environ",
    "request",
    "root",
    "path",
    "url",
    "method",
    "headers",
    "GET",
    "POST",
    "params",
    "cookies",
    "session",
    "body",
    "authenticated_userid",
    "application_url",
    "json",
    "json_body",
    "matchdict",
    "matched_route",
    "client_addr",
    "domain",
    "host",
    "content_type",
    "accept",
    "view_name",
    "path_info",
    "subpath",
}


def screen(a, b):
    """The first cheap necessary condition avoids indexing unrelated projects."""
    if any(
        type(tree) is not dict
        or any(type(s) is not str or type(p) is not str for p, s in tree.items())
        for tree in (a, b)
    ):
        return "invalid snapshot"
    if (
        max(len(a), len(b)) > 128
        or sum(len(s) for files in (a, b) for s in files.values()) > 1500000
    ):
        return "snapshot budget"
    for word in MARKERS:
        if any(not any(word in s for s in files.values()) for files in (a, b)):
            return "no bilateral " + word + " marker"
    return None


def string(n):
    v = literal(n)
    require(type(v) is str and len(v) <= 256, "literal string")
    return v


def simple_name(n):
    require(type(n) is ast.Name, "simple name")
    return n.id


def kw(call, allowed):
    keys = {k.arg: k.value for k in call.keywords}
    require(
        keys.keys() <= set(allowed) and len(keys) == len(call.keywords),
        "unsupported or duplicate option",
    )
    return keys


def exact(call, name, count):
    require(
        type(call) is ast.Call
        and dotted(call.func) == name
        and len(call.args) == count
        and not call.keywords,
        "call contract",
    )
    return call.args


def one_statement(fn):
    (s,) = body(fn)
    return s


def declaration(node, argc):
    require(not node.decorator_list, "decorated callback")
    return function(node, argc)


class Index(Source):
    """One syntax inventory per revision per pass. No inherited WSGI decisions."""

    def __init__(self, files):
        self.registrations = {}
        self.effects = {}
        super().__init__(files)
        for mod in self.modules:
            require(
                not any(other.endswith("." + mod) for other in self.modules),
                "competing package roots",
            )

    def startup(self, p, tree):
        if p == "setup.py":
            # The packaging file is never imported. Runner metadata is checked separately.
            return
        require(
            not set(self.modules).intersection({"unittest", "wired", "pyramid", "zope"})
            and all(
                not set(m.split(".")) & {"unittest", "wired", "pyramid", "zope"}
                for m in self.modules
            ),
            "shadowed framework",
        )
        names = self.bindings[p]
        require(
            not (
                RESERVED
                | {
                    "teardown_function",
                    "teardown_method",
                    "teardown_class",
                    "teardown_module",
                    "teardown",
                }
            ).intersection(names),
            "shadowed builtin",
        )
        top_imports = set(tree.body)
        for n in body(tree):
            if isinstance(n, ast.Import | ast.ImportFrom):
                require(not isinstance(n, ast.ImportFrom) or not n.level, "relative import")
                for alias in n.names:
                    module = n.module if isinstance(n, ast.ImportFrom) else alias.name
                    require(
                        module in self.modules
                        or module
                        in {
                            "unittest",
                            "pytest",
                            "pyramid",
                            "pyramid.testing",
                            "pyramid.config",
                            "pyramid.interfaces",
                            "wired",
                            "wired.container",
                            "zope.interface",
                            "webtest",
                        },
                        "unverified import effects",
                    )
                continue
            if type(n) is ast.Assign:
                # The only module values are private identity sentinels and direct aliases.
                if type(n.value) is ast.Name:
                    other = names.get(n.value.id)
                    require(other and other.lineno < n.lineno, "forward alias")
                else:
                    exact(n.value, "object", 0)
                continue
            if type(n) is ast.FunctionDef:
                require(not n.decorator_list or fixture(self, p, n), "fixture policy or decorator")
                continue
            require(
                type(n) is ast.ClassDef
                and not (n.decorator_list or n.keywords or n.type_params)
                and len(n.bases) <= 1,
                "dynamic class creation",
            )
            if n.bases:
                base = n.bases[0]
                require(
                    dotted(base) == "object"
                    or self.external(p, base) in {"unittest.TestCase", "zope.interface.Interface"}
                    or type(base) is ast.Name
                    and isinstance(names.get(base.id), ast.ClassDef)
                    and names[base.id].lineno < n.lineno,
                    "unknown base",
                )
            seen = set()
            for m in body(n):
                if type(m) is ast.Pass:
                    continue
                require(
                    type(m) is ast.FunctionDef
                    and not m.decorator_list
                    and m.name
                    not in seen
                    | BANNED
                    | {
                        "setUpClass",
                        "setup_class",
                        "setup_method",
                        "tearDownClass",
                        "tearDownModule",
                        "__bool__",
                        "__hash__",
                        "__eq__",
                        "__len__",
                        "__getattr__",
                        "__delattr__",
                    },
                    "class body, interception or method override",
                )
                seen.add(m.name)
        receivers = set()
        for cls in tree.body:
            if type(cls) is not ast.ClassDef:
                continue
            for fn in cls.body:
                if type(fn) is ast.FunctionDef and fn.args.args:
                    receivers.update(
                        x
                        for x in ast.walk(fn)
                        if type(x) is ast.Attribute
                        and type(x.value) is ast.Name
                        and x.value.id == fn.args.args[0].arg
                    )
        for x in ast.walk(tree):
            require(
                type(x)
                not in (
                    ast.AsyncFunctionDef,
                    ast.Await,
                    ast.Global,
                    ast.Nonlocal,
                    ast.NamedExpr,
                    ast.Delete,
                    ast.AugAssign,
                    ast.Match,
                    ast.Yield,
                    ast.YieldFrom,
                    ast.TypeAlias,
                ),
                "dynamic execution or mutation",
            )
            if type(x) in (ast.Import, ast.ImportFrom):
                require(
                    x in top_imports
                    or type(x) is ast.ImportFrom
                    and not x.level
                    and x.module in self.modules
                    and all(
                        type(self.bindings[self.modules[x.module]].get(alias.name)) is ast.ClassDef
                        and not alias.asname
                        for alias in x.names
                    ),
                    "local imports",
                )
            if type(x) is ast.Subscript and type(x.ctx) is ast.Store:
                require(
                    type(x.value) is ast.Name and x.value.id not in names, "shared mapping write"
                )
            if type(x) is ast.Call and type(x.func) is ast.Name:
                require(
                    x.func.id in names or x.func.id in RESERVED | {"LookupError"},
                    "unresolved callee",
                )
            if type(x) is ast.Name:
                require(
                    type(x.ctx) is ast.Load or x.id not in RESERVED, "local builtin replacement"
                )
                require(
                    x.id
                    not in {
                        "monkeypatch",
                        "setattr",
                        "delattr",
                        "globals",
                        "locals",
                        "vars",
                        "exec",
                        "eval",
                    },
                    "mutation or dynamic scope",
                )
            if type(x) is ast.Call and type(x.func) is ast.Attribute:
                require(
                    x.func.attr
                    not in {
                        "append",
                        "extend",
                        "clear",
                        "setdefault",
                        "update",
                        "pop",
                        "patch",
                        "setattr",
                        "delattr",
                        "insert",
                    },
                    "shared mutation or cache invalidation",
                )
            if type(x) is ast.Attribute:
                require(
                    (x.attr == "__name__" or not x.attr.startswith("__"))
                    and (type(x.ctx) is ast.Load or x in receivers),
                    "external attribute write or escape",
                )
            if type(x) is ast.FunctionDef:
                a = x.args
                require(
                    not {a.arg for a in (*a.args, a.vararg, a.kwarg) if a}.intersection(RESERVED)
                    and not x.returns
                    and not x.type_params
                    and not (a.kwonlyargs or a.posonlyargs)
                    and not any(i.annotation for i in (*a.args, a.vararg, a.kwarg) if i)
                    and all(
                        type(v) is ast.Constant
                        or type(v) is ast.Name
                        and v.id in names
                        and names[v.id].lineno < x.lineno
                        for v in a.defaults
                    ),
                    "eager default or annotation",
                )

    def resolve(self, p, name):
        for _ in range(10):
            n = self.bindings[p].get(name)
            if type(n) is ast.Assign and type(n.value) is ast.Name:
                name = n.value.id
            elif type(n) is ast.ImportFrom and n.module in self.modules:
                name = self.imports[p][name][0].name
                p = self.modules[n.module]
            else:
                require(n is not None, "missing callback")
                return p, n
        raise Open("binding depth")

    def entry(self, package):
        path = self.modules.get(package)
        require(path and path != "setup.py", "unknown registration package")
        n = self.bindings[path].get("includeme")
        require(type(n) is ast.FunctionDef, "missing include callback")
        return path, n


def prepare(base, head, settings):
    require(base.keys() == head.keys() and not screen(base, head), "ineligible snapshot pair")
    require(type(settings) is dict and settings.keys() == {"base", "head"}, "runner inputs")
    inventories = [complete(f, settings[s]) for f, s in ((base, "base"), (head, "head"))]
    require(not any(v is None for t in inventories for v in t.values()), "incomplete runner")
    cfg = compare(*inventories)
    require(cfg.status == "supported" and not cfg.changes and not cfg.open, "uncertain runner")
    return (Index(base), Index(head)), [digest(f) for f in (base, head, settings)]


@dataclass(frozen=True)
class Step:
    path: str
    owner: str
    kind: str
    node: ast.AST
    dest: tuple | None = None
    use: tuple | None = None

    def record(self, index):
        return site(index, self.kind, self.owner, self.node)


class Timeline:
    """Lower only definite assignments up to one GET. Do not infer any delivery."""

    def __init__(self, index, sid):
        self.index = index
        self.sid = sid
        self.steps = []
        self.local = {}
        self.flags = {}
        self.cls = None
        self.bound = set()
        p, key = sid.split("::")
        require(p != "setup.py", "packaging is not a caller")
        names = index.bindings[p]
        if "." in key:
            cname, key = key.split(".")
            cls = self.cls = names[cname]
            require(
                type(cls) is ast.ClassDef
                and len(cls.bases) == 1
                and index.external(p, cls.bases[0]) == "unittest.TestCase",
                "test ownership",
            )
            self.members = {n.name: n for n in body(cls) if type(n) is ast.FunctionDef}
            require(
                not self.members.keys()
                & {
                    "__init__",
                    "setUpClass",
                    "run",
                    "__call__",
                    "setUpModule",
                    "_callSetUp",
                    "_callTestMethod",
                    "_callTearDown",
                    "_callCleanup",
                    "_classSetupFailed",
                    "_class_cleanups",
                    "setup_method",
                    "setup_class",
                    "__test__",
                },
                "test initialization",
            )
            fn = self.members[key]
            self.add(p, sid, "test", fn)
            declaration(fn, 1)
            if "setUp" in self.members:
                setup = self.members["setUp"]
                declaration(setup, 1)
                self.add(p, path_id(p, cname + ".setUp"), "setup", setup)
                self.lower(p, setup, path_id(p, cname + ".setUp"), "setup")
        else:
            fn = names[key]
            require(type(fn) is ast.FunctionDef, "test definition")
            self.add(p, sid, "test", fn)
            args = declaration(fn, len(fn.args.args))
            if args:
                (param,) = args
                require(
                    param not in names
                    or type(names[param]) is ast.FunctionDef
                    and fixture(index, p, names[param]),
                    "fixture parameter shadows binding",
                )
                paths = [p, *[str(d / "conftest.py") for d in PurePosixPath(p).parents]]
                (q,) = [q for q in paths if param in index.bindings.get(q, {})]
                provider = index.bindings[q][param]
                require(
                    type(provider) is ast.FunctionDef and fixture(index, q, provider),
                    "unresolved fixture",
                )
                function(provider, 0)
                owner = path_id(q, param)
                self.add(q, owner, "fixture", provider)
                self.lower(q, provider, owner, "fixture", (sid, param))
        require(key.startswith("test_"), "test identity")
        require(
            any(
                type(n) is ast.Call
                and type(n.func) is ast.Attribute
                and n.func.attr == "get"
                and n.args
                and type(n.args[0]) is ast.Constant
                and type(n.args[0].value) is str
                and n.args[0].value.startswith("/")
                for n in ast.walk(fn)
            ),
            "no local WebTest GET",
        )
        self.lower(p, fn, sid, "test")
        require(self.steps[-1].kind == "GET", "no synchronous GET")

    def result(self, side, state, setup, step, cb, getter, proof):
        require(len(proof) <= 160, "evidence budget")
        index = self.index
        configure, build, client, send = [
            state[k].record(index) for k in ("configure", "build", "client", "GET")
        ]
        registration = site(
            index, "property registration", path_id(setup.path, setup.entry.name), getter.node
        )
        return dict(
            revision=side,
            configuration=configure,
            application=build,
            client=client,
            request=digest([side, self.sid, configure, build, client, send]),
            method="GET",
            url=string(state["GET"].node.args[0]),
            callback=cb.owner,
            dispatch=step.record(index),
            property=getter.name,
            registration=registration,
            getter=path_id(getter.path, getter.fn.name),
            utility=path_id(setup.path, setup.utility),
            cache="fresh request, first read",
            path=[dict(s, span=list(s["span"])) for s in proof],
        )

    def add(self, p, owner, kind, node, dest=None, use=None):
        require(len(self.steps) < 72, "lifecycle bound")
        if dest:
            require(dest not in self.bound, "rebound local or receiver")
            self.bound.add(dest)
        self.steps.append(Step(p, owner, kind, node, dest, use))

    def lower(self, p, fn, owner, role, output=None):
        index = self.index
        lexical(fn, index.bindings[p], role == "test" and self.cls is None)
        receiver = fn.args.args[0].arg if self.cls else None

        def ref(node):
            if isinstance(node, ast.Name):
                require(node.id != receiver, "receiver rebound")
                return owner, node.id
            require(
                receiver
                and type(node) is ast.Attribute
                and dotted(node.value) == receiver
                and node.attr not in self.members
                and not node.attr.startswith("_"),
                "unknown receiver field",
            )
            return self.cls.name, node.attr

        def bind(expr, dest):
            if isinstance(expr, (ast.Name, ast.Attribute)):
                self.add(p, owner, "alias", expr, dest, ref(expr))
                return
            require(isinstance(expr, ast.Call), "unknown initializer")
            ext = index.external(p, expr.func)
            if ext == "pyramid.testing.setUp":
                exact(expr, dotted(expr.func), 0)
                self.add(p, owner, "configure", expr, dest)
            elif ext == "webtest.TestApp":
                (arg,) = exact(expr, dotted(expr.func), 1)
                if type(arg) is ast.Call:
                    use = (owner, "<inline>")
                    bind(arg, use)
                else:
                    use = ref(arg)
                self.add(p, owner, "client", expr, dest, use)
            elif isinstance(expr.func, ast.Attribute) and expr.func.attr == "make_wsgi_app":
                exact(expr, dotted(expr.func), 0)
                self.add(p, owner, "build", expr, dest, ref(expr.func.value))
            elif (
                role == "test"
                and receiver
                and type(expr.func) is ast.Attribute
                and dotted(expr.func.value) == receiver
            ):
                exact(expr, dotted(expr.func), 0)
                helper = self.members[expr.func.attr]
                require(
                    not helper.name.startswith("__") and helper.name != "setUp", "helper ownership"
                )
                declaration(helper, 1)
                key = path_id(p, self.cls.name + "." + helper.name)
                self.add(p, key, "app helper", expr)
                self.lower(p, helper, key, "helper", dest)
            else:
                raise Open("unverified factory or client")

        for s in body(fn):
            if type(s) is ast.Return:
                require(output is not None, "early return")
                bind(s.value, output)
                return
            if type(s) in (ast.FunctionDef, ast.ClassDef):
                require(
                    s.name not in index.bindings[p] and not s.decorator_list,
                    "local callback shadow",
                )
                self.add(p, owner, "local declaration", s, (owner, s.name))
                self.local[owner, s.name] = s
                continue
            if type(s) is ast.Assign:
                (target,) = s.targets
                dest = ref(target)
                require(type(target) is ast.Name or role == "setup", "field replacement")
                if ast.dump(s.value) == ast.dump(
                    ast.List(elts=[ast.Constant(value=False)], ctx=ast.Load())
                ):
                    self.add(p, owner, "local flag", s, dest)
                    self.flags[owner, target.id] = s
                    continue
            else:
                dest = None
            require(isinstance(s, (ast.Expr, ast.Assign)), "conditional or unsupported prefix")
            x = s.value
            if type(x) is ast.Call and type(x.func) is ast.Attribute and x.func.attr == "get":
                require(role == "test" and len(x.args) == 1 and not x.keywords, "request ambiguity")
                safe_url(string(x.args[0]))
                self.add(p, owner, "GET", x, None, ref(x.func.value))
                return
            if dest:
                bind(x, dest)
                continue
            require(
                type(x) is ast.Call and isinstance(x.func, ast.Attribute),
                "unknown configuration effect",
            )
            op = x.func.attr
            require(
                op
                not in {
                    "commit",
                    "set_request_factory",
                    "add_request_method",
                    "add_directive",
                    "add_subscriber",
                    "add_route",
                    "action",
                    "add_tween",
                },
                "competing registration",
            )
            kind = {"set_root_factory": "root", "add_view": "view", "include": "include"}.get(
                op, "directive"
            )
            self.add(p, owner, kind, x, None, ref(x.func.value))
        require(role == "setup", "no request or returned value")


def wire(sid, pins, rows):
    return dict(
        version=VERSION,
        test=sid,
        inputs=list(pins),
        conditions=list(ASSUMPTIONS),
        operation=digest([pins[:2], *[r["path"][-1] for r in rows]]),
        base=rows[0],
        head=rows[1],
    )

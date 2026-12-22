"""Acyclic imports and the small mapping and key contracts used in wrapper proofs."""

import ast
from pathlib import PurePosixPath

from codeimpact.partial_bindings import audit, dotted, passive
from scripts.formatter_bindings import code
from scripts.postponed_imports import plain, require, span

MODULES = {"collections", "functools", "random", "time", "unittest", "sys"}
RESERVED = {
    "dict",
    "tuple",
    "property",
    "staticmethod",
    "object",
    "KeyError",
    "ValueError",
    "len",
    "hasattr",
    "__getattr__",
    "__builtins__",
}


def statements(node):
    return [s for s in node.body if not plain(s)]


def unique(node):
    scope = audit(node.body)
    require(not scope.wildcard and not scope.counts.keys() & (scope.blocked | RESERVED))
    require(all(v == 1 for v in scope.counts.values()))


def header(fn):
    a = fn.args
    require(not fn.type_params and not fn.returns and not a.posonlyargs and not a.kwonlyargs)
    require(not any(isinstance(v, ast.arg) and v.annotation for v in ast.walk(a)))
    return ast.unparse(a)


def methods(cls):
    require(not cls.decorator_list and not cls.keywords and not cls.type_params)
    found = {}
    for n in statements(cls):
        require(
            isinstance(n, ast.FunctionDef) and n.name not in found and n.name != "__init_subclass__"
        )
        found[n.name] = n
    return found


def method(fn, args, expected, decorators=()):
    require(header(fn) == args and code(fn.decorator_list) == list(decorators))
    require(code(statements(fn)) == code(ast.parse(expected).body))


def implementation(cls, required):
    """No dispatch hooks, duplicate methods or descriptors outside the checked class body."""
    found = {s.name: s for s in cls.body if isinstance(s, ast.FunctionDef)}
    require(required.keys() <= found.keys())
    for name, (args, body, *decorators) in required.items():
        method(found[name], args, body, decorators)
    return {k: span(found[k]) for k in required}


def mapping(module, cls):
    """Model unit-size storage only up to capacity. Eviction is outside the proof."""
    require(
        code(cls.bases) == ["MutableMapping"]
        and "from collections.abc import MutableMapping" in module["imports"]
    )
    require(cls.name == "Cache" and "_DefaultSize" in module["defs"])
    size = module["defs"]["_DefaultSize"]
    require(isinstance(size, ast.ClassDef) and code(size.bases) == ["object"])
    require(code([n for n in size.body if isinstance(n, ast.Assign)]) == ["__slots__ = ()"])
    require(
        code([n for n in cls.body if isinstance(n, ast.Assign)])
        == ["__marker = object()", "__size = _DefaultSize()"]
    )
    require(
        {n.name for n in size.body if isinstance(n, ast.FunctionDef)}
        == {"__getitem__", "__setitem__", "pop"}
    )
    implementation(size, {"__setitem__": ("self, _, value", "assert value == 1")})
    allowed = {
        "__init__",
        "__getitem__",
        "__missing__",
        "__setitem__",
        "__contains__",
        "__len__",
        "__repr__",
        "__delitem__",
        "__iter__",
        "get",
        "pop",
        "setdefault",
        "maxsize",
        "currsize",
        "getsizeof",
    }
    require(all(n.name in allowed for n in cls.body if isinstance(n, ast.FunctionDef)))
    return implementation(
        cls,
        {
            "__init__": (
                "self, maxsize, getsizeof=None",
                """if getsizeof:
    self.getsizeof = getsizeof
if self.getsizeof is not Cache.getsizeof:
    self.__size = dict()
self.__data = dict()
self.__currsize = 0
self.__maxsize = maxsize""",
            ),
            "__getitem__": (
                "self, key",
                """try:
    return self.__data[key]
except KeyError:
    return self.__missing__(key)""",
            ),
            "__missing__": ("self, key", "raise KeyError(key)"),
            "__contains__": ("self, key", "return key in self.__data"),
            "__len__": ("self", "return len(self.__data)"),
            "getsizeof": ("value", "return 1", "staticmethod"),
            "setdefault": (
                "self, key, default=None",
                """if key in self:
    value = self[key]
else:
    self[key] = value = default
return value""",
            ),
            "__setitem__": (
                "self, key, value",
                """maxsize = self.__maxsize
size = self.getsizeof(value)
if size > maxsize:
    raise ValueError('value too large')
if key not in self.__data or self.__size[key] < size:
    while self.__currsize + size > maxsize:
        self.popitem()
if key in self.__data:
    diffsize = size - self.__size[key]
else:
    diffsize = size
self.__data[key] = value
self.__size[key] = size
self.__currsize += diffsize""",
            ),
        },
    )


def key_contract(module, fn):
    """For one positional integer the key must preserve tuple equality and hash."""
    require(
        isinstance(fn, ast.FunctionDef)
        and header(fn) == "*args, **kwargs"
        and not fn.decorator_list
    )
    if code(statements(fn)) == ["return args"]:
        return {}
    body = statements(fn)
    require(len(body) == 1 and isinstance(body[0], ast.If) and dotted(body[0].test) == "kwargs")
    require(
        code(body[0].orelse) == ["return _HashedTuple(args)"] and "_HashedTuple" in module["defs"]
    )
    cls = module["defs"]["_HashedTuple"]
    require(isinstance(cls, ast.ClassDef) and code(cls.bases) == ["tuple"])
    require(code([n for n in cls.body if isinstance(n, ast.Assign)]) == ["__hashvalue = None"])
    require(
        {n.name for n in cls.body if isinstance(n, ast.FunctionDef)}
        == {"__hash__", "__add__", "__radd__", "__getstate__"}
    )
    require(not audit(fn.body, local=True).counts["_HashedTuple"])
    require(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal, ast.NamedExpr))
            for n in ast.walk(fn)
        )
    )
    return implementation(
        cls,
        {
            "__hash__": (
                "self, hash=tuple.__hash__",
                """hashvalue = self.__hashvalue
if hashvalue is None:
    self.__hashvalue = hashvalue = hash(self)
return hashvalue""",
            )
        },
    )


def passive_class(n, env):
    require(not n.decorator_list and not n.keywords and not n.type_params)
    require(
        len(n.bases) == 1 and dotted(n.bases[0]) in {"object", "tuple", "Cache", "MutableMapping"}
    )
    if dotted(n.bases[0]) == "MutableMapping":
        require("from collections.abc import MutableMapping" in env["imports"])
    if dotted(n.bases[0]) == "Cache":
        require("Cache" in env["links"] and isinstance(env["links"]["Cache"][1], ast.ClassDef))
    seen = set()
    for s in statements(n):
        if isinstance(s, ast.Assign):
            require(len(s.targets) == 1 and isinstance(s.targets[0], ast.Name))
            name = s.targets[0].id
            if ast.unparse(s.value) == "_DefaultSize()":
                size = env["defs"].get("_DefaultSize")
                require(isinstance(size, ast.ClassDef) and code(size.bases) == ["object"])
                require(
                    all(
                        m.name in {"__getitem__", "__setitem__", "pop"}
                        for m in size.body
                        if isinstance(m, ast.FunctionDef)
                    )
                )
            require(
                name in {"__slots__", "__marker", "__size", "__hashvalue"}
                and (
                    passive(s.value)
                    or ast.unparse(s.value) == "object()"
                    or (ast.unparse(s.value) == "_DefaultSize()" and "_DefaultSize" in env["defs"])
                )
            )
        else:
            require(isinstance(s, ast.FunctionDef) and s.name != "__init_subclass__")
            name = s.name
            header(s)
            require(code(s.decorator_list) in ([], ["property"], ["staticmethod"]))
            for d in s.args.defaults:
                require(
                    passive(d)
                    or dotted(d)
                    in {
                        "Cache.__getitem__",
                        "Cache.__setitem__",
                        "Cache.__delitem__",
                        "Cache.__repr__",
                        "tuple.__hash__",
                        "tuple.__add__",
                        "random.choice",
                        "time.monotonic",
                        "__marker",
                    }
                )
        require(name not in seen and name not in RESERVED - {"__getattr__"})
        seen.add(name)


def package(snapshot, source):
    """Inspect only eager siblings of the imported root, once per revision."""
    files = snapshot.files
    folder = source.rsplit("/", 1)[0]
    root = folder.removeprefix("src/")
    require(root.isidentifier() and root not in MODULES)
    for p in files:
        parts = PurePosixPath(p.removesuffix(".py")).parts
        require(not set(parts) & MODULES and parts[-1] != "conftest")
    modules = {}

    def load(path, active):
        require(path in files and path not in active)
        if path in modules:
            return modules[path]
        tree = ast.parse(files[path])
        unique(tree)
        env = dict(defs={}, links={}, imports=set())
        for n in statements(tree):
            if isinstance(n, ast.Import):
                require(all(a.name in MODULES and not a.asname for a in n.names))
                env["imports"].add(ast.unparse(n))
            elif isinstance(n, ast.ImportFrom):
                if ast.unparse(n) == "from collections.abc import MutableMapping":
                    env["imports"].add(ast.unparse(n))
                    continue
                require(
                    n.module and (n.level == 1 or (not n.level and n.module.startswith(root + ".")))
                )
                child = n.module if n.level else n.module[len(root) + 1 :]
                require(child.isidentifier())
                dep = folder + "/" + child + ".py"
                other = load(dep, active | {path})
                for alias in n.names:
                    local = alias.asname or alias.name
                    require(alias.name in other["defs"] and local not in MODULES)
                    require(
                        path != folder + "/__init__.py" or folder + "/" + local + ".py" not in files
                    )
                    env["links"][local] = (dep, other["defs"][alias.name], n)
            elif isinstance(n, (ast.ClassDef, ast.FunctionDef)):
                if isinstance(n, ast.ClassDef):
                    passive_class(n, env)
                else:
                    header(n)
                    require(not n.decorator_list)
                    require(
                        all(
                            passive(d) or dotted(d) in env["links"].keys() | env["defs"].keys()
                            for d in n.args.defaults
                        )
                    )
                env["defs"][n.name] = n
            else:
                require(
                    isinstance(n, ast.Assign)
                    and len(n.targets) == 1
                    and isinstance(n.targets[0], ast.Name)
                )
                require(
                    passive(n.value)
                    or (ast.unparse(n.value) == "(_HashedTuple,)" and "_HashedTuple" in env["defs"])
                )
        modules[path] = env
        return env

    init = folder + "/__init__.py"
    pkg = load(init, set())
    require(source in modules)
    return root, init, pkg["links"], modules

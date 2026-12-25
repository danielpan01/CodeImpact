"""Closed source vocabulary for the offline ordered registry experiment."""

import ast
from pathlib import PurePosixPath

from codeimpact.analyzer import import_targets, module_name
from codeimpact.partial_bindings import audit


class Unknown(Exception):
    """A required fact was unavailable or beyond the supported grammar."""


def require(ok, reason="unsupported source shape"):
    if not ok:
        raise Unknown(reason)


def site(path, node):
    return [path, node.lineno, node.end_lineno]


def name(node):
    require(isinstance(node, ast.Name), "expected a simple name")
    return node.id


def body(node):
    stmts = node.body
    if stmts and isinstance(stmts[0], ast.Expr) and isinstance(stmts[0].value, ast.Constant):
        return stmts[1:]
    return stmts


def assigned(node):
    require(isinstance(node, ast.Assign) and len(node.targets) == 1, "expected single assignment")
    return name(node.targets[0]), node.value


def call(node, arity):
    require(
        isinstance(node, ast.Call) and len(node.args) == arity and not node.keywords,
        "unknown call or arguments",
    )
    return node.func


def only(nodes):
    require(len(nodes) == 1, "ambiguous source")
    return nodes[0]


def args(fn):
    a = fn.args
    require(
        not a.posonlyargs
        and not a.kwonlyargs
        and not a.vararg
        and not a.kwarg
        and not any(v.annotation for v in a.args)
        and not fn.returns
        and not fn.type_params
        and not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)),
        "dynamic signature or generator",
    )
    return [v.arg for v in a.args]


def local_names(fn):
    # Even a binding after a use makes a name local throughout a Python function.
    scope = audit(fn.body, local=True)
    require(not scope.wildcard, "dynamic local binding")
    return set(args(fn)) | scope.counts.keys() | scope.blocked


def integer(node):
    require(
        isinstance(node, ast.Constant) and type(node.value) is int and node.value >= 0,
        "expected nonnegative literal",
    )
    return node.value


def literal(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, bytes):
        return node.value, "bytes"
    require(
        name(call(node, 1)) == "bytearray" and isinstance(node.args[0], ast.List),
        "unknown byte input",
    )
    values = [integer(el) for el in node.args[0].elts]
    require(all(v < 256 for v in values), "invalid byte")
    return bytes(values), "bytearray"


BUILTINS = {
    "len",
    "list",
    "bytes",
    "bytearray",
    "str",
    "open",
    "isinstance",
    "property",
    "object",
    "staticmethod",
    "super",
    "__file__",
    "__builtins__",
}
STANDARD = {"unittest", "os", "struct", "codecs", "pathlib", "__future__"}


def members(cls):
    require(
        not cls.decorator_list and not cls.keywords and not cls.type_params and len(cls.bases) <= 1,
        "dynamic class",
    )
    mapping = {}
    for n in body(cls):
        if isinstance(n, ast.FunctionDef):
            key = n.name
            args(n)
            require(
                not n.args.defaults
                and [ast.unparse(d) for d in n.decorator_list]
                in ([], ["property"], ["staticmethod"])
                and (not key.startswith("__") or key == "__init__"),
                "dynamic method",
            )
        else:
            key, val = assigned(n)
            require(isinstance(val, ast.Constant) and not key.startswith("__"), "class effect")
        require(key not in mapping and key not in BUILTINS, "class rebinding")
        mapping[key] = n
    return mapping


class Sources:
    """Resolve references only in explicit direct imports and single bindings."""

    def __init__(self, files, target):
        self.package = module_name(target).split(".")[0]
        self.modules = {module_name(p): p for p in files}
        require(
            len(files) == len(self.modules) and not (STANDARD & self.modules.keys()),
            "ambiguous module roots",
        )
        self.tables = {}
        self.imports = {}
        self.classes = {}
        self.registry = {}
        self.nodes = 0
        self.remaining = 512
        for path in sorted(files):
            if module_name(path).split(".")[0] == self.package and not path.endswith(
                "/__main__.py"
            ):
                tree = ast.parse(files[path])
                if path == target:
                    self.edited_tree = tree
                self.scan(path, tree, False)
            if PurePosixPath(path).name == "conftest.py":
                raise Unknown("test setup is open")
        for path in sorted(files):
            if path.startswith("tests/"):
                self.scan(path, ast.parse(files[path]), True)
        for key in self.registry:
            self.registry[key] = self.order(*key)

    def scan(self, path, tree, tests):
        self.nodes += sum(1 for _ in ast.walk(tree))
        require(self.nodes <= 25_000, "syntax limit")
        table = self.tables[path] = {}

        def bind(key, node):
            require(key not in table and key not in BUILTINS, "rebinding or shadowing")
            table[key] = node

        for n in body(tree):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                imports, mods = import_targets(n, path, self.modules)
                require(
                    all(
                        mod in STANDARD
                        or mod in self.modules
                        and mod.split(".")[0] == self.package
                        and not mod.endswith(".__main__")
                        for mod in mods
                    ),
                    "open import",
                )
                if any(alias.name == "*" for alias in n.names):
                    require(
                        module_name(path) == self.package and mods[0] in self.modules,
                        "wildcard inside registry",
                    )
                for key, ref in imports:
                    require(ref not in STANDARD or ref == key, "shadowed standard module")
                    bind(key, ref)
                    self.imports[path, key] = site(path, n)
            elif isinstance(n, ast.ClassDef):
                if not tests and n.bases:
                    base = name(only(n.bases))
                    require(base == "object" or base in table, "unknown class base")
                bind(n.name, n)
                fields = self.classes[path, n.name] = members(n)
                if tests:
                    require(
                        [ast.unparse(base) for base in n.bases] == ["unittest.TestCase"]
                        and all(
                            key.startswith("test")
                            and isinstance(fn, ast.FunctionDef)
                            and not fn.decorator_list
                            for key, fn in fields.items()
                        ),
                        "test setup",
                    )
            elif isinstance(n, ast.FunctionDef):
                args(n)
                require(
                    not n.decorator_list
                    and all(
                        isinstance(d, ast.Constant) or name(d) in table for d in n.args.defaults
                    )
                    and not n.name.startswith("__")
                    and (not tests or n.name.startswith("test")),
                    "definition or setup effect",
                )
                bind(n.name, n)
            elif isinstance(n, ast.Assign):
                for dest in n.targets:
                    key = name(dest)
                    bind(key, n)
                    if isinstance(n.value, ast.Constant):
                        continue
                    if tests:
                        fixture_directory(n)
                    elif isinstance(n.value, ast.Name):
                        require(n.value.id in table and n.value.id != key, "unbound alias")
                    else:
                        self.registry[path, key] = None
            else:
                require(
                    ast.unparse(n) == "try:\n    import pathlib\nexcept ImportError:\n    pass",
                    "module effect or mutation",
                )
                bind("pathlib", "pathlib")
        if tests:
            for n in ast.walk(tree):
                if isinstance(n, (ast.Attribute, ast.Subscript)):
                    require(isinstance(n.ctx, ast.Load), "test mutation")
                if isinstance(n, ast.Call):
                    if ast.unparse(n.func) == "open":
                        require(
                            not n.keywords
                            and len(n.args) == 2
                            and ast.unparse(n.args[1]) == "'rb'",
                            "fixture write",
                        )
                    require(
                        ast.unparse(n.func)
                        in {
                            "os.path.dirname",
                            "os.path.abspath",
                            "os.path.join",
                            "bytearray",
                            "memoryview",
                            "open",
                            "benchmark",
                            "self.assertEqual",
                            "self.assertTrue",
                            "self.assertIsNotNone",
                        }
                        or (
                            isinstance(n.func, ast.Attribute)
                            and name(n.func.value) == self.package
                            and any(
                                isinstance(t.get(n.func.attr), ast.FunctionDef)
                                and self.forwarder(t[n.func.attr])
                                for t in self.tables.values()
                            )
                        ),
                        "unknown test side effect",
                    )

    @staticmethod
    def forwarder(fn):
        stmts = body(fn)
        if not stmts or not isinstance(stmts[0], (ast.Return, ast.Assign)):
            return False
        value = stmts[0].value
        if isinstance(value, ast.IfExp):
            value = value.body
        return isinstance(value, ast.Call) and isinstance(value.func, ast.Name)

    def resolve(self, path, key):
        node = self.tables[path].get(key)
        if isinstance(node, str):
            module, _, key = node.rpartition(".")
            require(module in self.modules, "external binding")
            path = self.modules[module]
            node = self.tables[path].get(key)
        require(isinstance(node, ast.AST), "unresolved binding")
        return path, key, node

    def function(self, path, key):
        path, key, node = self.resolve(path, key)
        require(isinstance(node, ast.FunctionDef), "unknown callable")
        return path, node

    def order(self, path, key):
        """Expand list(A + B) in evaluation order. No mutation or computed entries."""
        if self.registry.get((path, key)) is not None:
            return self.registry[path, key]
        table = self.tables[path]
        stmt = table[key]
        require(isinstance(stmt, ast.Assign) and len(stmt.targets) == 1, "ambiguous registry")
        value = stmt.value
        if isinstance(value, ast.Tuple):
            self.remaining -= len(value.elts)
            require(len(value.elts) <= 128 and self.remaining >= 0, "registry limit")
            entries = []
            for elt in value.elts:
                attr = call(elt, 0)
                require(isinstance(attr, ast.Attribute), "unresolved receiver")
                ref = table.get(name(attr.value))
                require(isinstance(ref, str) and ref in self.modules, "unknown matcher module")
                binding = self.imports[path, name(attr.value)]
                require(binding[2] < stmt.lineno, "late module binding")
                source = self.modules[ref]
                initializers = self.constructor(source, attr.attr)
                entries.append((source, attr.attr, site(path, elt), binding, initializers))
            return entries
        require(name(call(value, 1)) == "list", "unknown registry builder")

        def flatten(expr):
            if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
                combined = flatten(expr.left) + flatten(expr.right)
                require(len(combined) <= 128, "registry limit")
                return combined
            group = table[name(expr)]
            require(
                isinstance(group, ast.Assign)
                and isinstance(group.value, ast.Tuple)
                and group.lineno < stmt.lineno,
                "registry order unknown",
            )
            return self.order(path, expr.id)

        entries = flatten(value.args[0])
        require(0 < len(entries) <= 128, "registry limit")
        return entries

    def constructor(self, path, key):
        """Allow inert object allocation or a chain passing two constants to private stores."""
        supplied = []
        initializers = []
        members_seen = set()
        for _ in range(8):
            cls = self.tables[path][key]
            fields = self.classes[path, key]
            members_seen.update(fields)
            init = fields.get("__init__")
            if init:
                require(
                    isinstance(init, ast.FunctionDef)
                    and not init.decorator_list
                    and args(init) == ["self", *supplied],
                    "dynamic constructor",
                )
                initializers.append(site(path, init))
                stmts = body(init)
                if supplied and [ast.unparse(n) for n in stmts] == [
                    f"self.__{arg} = {arg}" for arg in supplied
                ]:
                    require(not cls.bases or name(cls.bases[0]) == "object", "custom base")
                    require(
                        all(f"_{key.lstrip('_')}__{arg}" not in members_seen for arg in supplied),
                        "private field collision",
                    )
                    return initializers
                stmt = only(stmts)
                require(
                    isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call),
                    "unknown initializer",
                )
                invocation = stmt.value
                require(
                    ast.unparse(invocation.func) == f"super({key}, self).__init__"
                    and not invocation.args
                    and len(invocation.keywords) == 2,
                    "constructor effect",
                )
                names = [k.arg for k in invocation.keywords]
                require(
                    len(set(names)) == 2 and all(v and not v.endswith("__") for v in names),
                    "unsupported keyword expansion",
                )
                for keyword in invocation.keywords:
                    value = keyword.value
                    if supplied:
                        require(name(value) in supplied, "computed forwarding")
                    else:
                        require(
                            isinstance(value, ast.Attribute)
                            and name(value.value) == key
                            and isinstance(fields.get(value.attr), ast.Assign),
                            "unknown class literal",
                        )
                supplied = names
            if not cls.bases or name(cls.bases[0]) == "object":
                require(not supplied, "missing initializer")
                return initializers
            path, key, _ = self.resolve(path, name(cls.bases[0]))
        raise Unknown("inheritance limit")


def fixture_directory(stmt):
    _, expr = assigned(stmt)
    require(
        isinstance(expr, ast.BinOp)
        and isinstance(expr.op, ast.Add)
        and ast.unparse(expr.left) == "os.path.dirname(os.path.abspath(__file__))",
        "unknown fixture directory",
    )
    return fragment(expr.right)


def fragment(node):
    require(
        isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and node.value.startswith("/")
        and len(node.value.split("/")) == 2
        and node.value[1:] not in ("", ".", "..")
        and "\\" not in node.value,
        "nonliteral path component",
    )
    return node.value


def test_input(world, sid, entry, location, signatures, trace):
    path, qual = sid.split("::")
    cls, method = qual.split(".")
    fn = world.classes[path, cls][method]
    require(path.startswith("tests/") and args(fn) == ["self"], "unknown test setup")
    table = world.tables[path]
    require(
        table.get(world.package) == world.package
        and table.get("unittest") == "unittest"
        and not local_names(fn) & (BUILTINS | table.keys()),
        "unknown test imports",
    )
    data = {}
    bound = {"self"}
    for stmt in body(fn)[:2]:
        dest, expr = assigned(stmt)
        if site(path, stmt) == location and isinstance(expr, ast.Call):
            func = call(expr, 1)
            require(
                isinstance(func, ast.Attribute)
                and name(func.value) == world.package
                and func.attr == entry
                and site(path, expr) == location,
                "ambiguous public site",
            )
            val = expr.args[0]
            if isinstance(val, ast.Name):
                require(val.id in data, "unknown input binding")
                return data[val.id]
            if isinstance(val, ast.BinOp) and isinstance(val.op, ast.Add):
                require(
                    table.get("os") == "os" and name(val.left) not in bound, "fixture shadowing"
                )
                directory = table[name(val.left)]
                key = (
                    str(PurePosixPath(path).parent)
                    + fixture_directory(directory)
                    + fragment(val.right)
                )
                info = trace["input"] = dict(
                    site=site(path, val), fixture=key, directory=site(path, directory)
                )
                sig = signatures.get(key)
                require(
                    isinstance(sig, str)
                    and len(sig) == 48
                    and all(ch in "0123456789abcdef" for ch in sig),
                    "missing pinned fixture prefix",
                )
                return bytes.fromhex(sig), "str", info | dict(prefix=sig)
            content, kind = literal(val)
            return content, kind, dict(site=site(path, val), literal=content.hex())
        require(dest not in bound and dest not in table and dest not in BUILTINS, "local rebinding")
        content, kind = literal(expr)
        bound.add(dest)
        data[dest] = content, kind, dict(site=site(path, expr), literal=content.hex())
    raise Unknown("no straight-line input")

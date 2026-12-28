"""Check a claimed call chain against a freshly parsed bilateral source pair.

The checker consumes a certificate left to right. A stack of frames has its
own argument binder, independent import namespace and closed value grammar.
The claimed final site is supplied only as a candidate location. It must be
at the same prefix boundary in both functions, and all preceding statements
and argument expressions must finish without an unsupported step.
"""

import ast
from calendar import monthrange
from dataclasses import dataclass
from string import ascii_uppercase, digits
from types import MappingProxyType

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts.prism_guard import _reconstruct


def valid(ok):
    require(ok, "Contradictory or incomplete prefix certificate")


def coords(node):
    return [node.lineno, node.col_offset, node.end_lineno, node.end_col_offset]


def rows(node):
    first, *rest = node.body
    if (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and type(first.value.value) is str
    ):
        return rest
    return node.body


def fixed(node):
    match node:
        case ast.Constant(value=v) if type(v) in (float, int, bool, str, type(None)):
            valid(type(v) is not str or len(v) <= 512)
            return v
        case ast.Tuple(elts=items) if len(items) <= 32:
            return tuple(map(fixed, items))
    raise ValueError("Not a supported literal")


@dataclass(frozen=True)
class Fact:
    tag: str
    value: str = ""
    data: object = None


def label(item):
    if isinstance(item, Fact):
        return (item.tag + " " + item.value).rstrip()
    return repr(item) if type(item) in (str, int, bool, type(None)) else type(item).__name__


def class_tags(fn):
    for n in ast.walk(fn):
        if isinstance(n, (ast.Name, ast.Attribute, ast.arg)):
            value = getattr(n, "id", None) or getattr(n, "attr", None) or n.arg
            valid(not value.startswith("__") or value.endswith("__"))


def declarations(fn):
    names = set()
    for n in ast.walk(fn):
        if isinstance(n, (ast.Global, ast.Nonlocal, ast.YieldFrom, ast.Yield, ast.NamedExpr)):
            raise ValueError("Escaped or deferred control")
        if isinstance(n, ast.Name) and type(n.ctx) is not ast.Load:
            names.add(n.id)
        elif isinstance(n, ast.arg):
            names.add(n.arg)
        elif isinstance(n, ast.alias):
            names.add(n.asname or n.name.split(".")[0])
        elif isinstance(n, ast.MatchMapping):
            names.add(n.rest)
        elif hasattr(n, "name") and n is not fn:
            names.add(n.name)
    return names


def argmap(fn, values, opts):
    sig = fn.args
    valid(not sig.vararg and not sig.kwarg and not sig.kwonlyargs and not sig.posonlyargs)
    valid(len(values) <= len(sig.args) <= 12)
    defaults = list(map(fixed, sig.defaults))
    envy = {}
    for idx, p in enumerate(sig.args):
        valid(p.arg not in envy)
        if idx < len(values):
            result = values[idx]
        elif p.arg in opts:
            result = opts.pop(p.arg)
        else:
            required = len(sig.args) - len(defaults)
            valid(idx >= required)
            result = defaults[idx - required]
        envy[p.arg] = result
    valid(not opts)
    return envy


class Startup(ast.NodeVisitor):
    """Consider eager sites only. Reject side effects outside the environment model."""

    type_names = {
        "numpy.integer",
        "numpy.floating",
        "numpy.timedelta64",
        "numpy.float32",
        "numpy.float64",
        "numpy.ndarray",
        "pandas.DataFrame",
        "pandas.Timedelta",
        "intervaltree.IntervalTree",
        "datetime.datetime",
        "decimal.Decimal",
    }

    def __init__(self, ns, classes):
        self.ns = ns
        self.classes = classes

    def visit_Module(self, n):
        valid(
            not set(self.ns).intersection(
                {"__test__", "pytestmark", "pytest_plugins", "classmethod", "staticmethod"}
            )
        )
        self.known = set()
        # The end-of-import table is valid for an eager read only when
        # this key has no later assignment in the same module.
        self.last = {}
        for item in n.body:
            if type(item) in (ast.Import, ast.ImportFrom):
                self.last.update({a.asname or a.name.partition(".")[0]: item for a in item.names})
            elif type(item) is ast.Assign:
                self.last.update({k.id: item for k in item.targets})
            elif type(item) is ast.AnnAssign:
                self.last[item.target.id] = item
            elif type(item) in (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef):
                self.last[item.name] = item
        for stmt in n.body:
            if isinstance(stmt, ast.ImportFrom) and stmt.module == "__future__":
                [feature] = stmt.names
                valid(
                    not stmt.level
                    and stmt is rows(n)[0]
                    and feature.name == "annotations"
                    and not feature.asname
                )
            self.visit(stmt)
            if isinstance(stmt, (ast.ImportFrom, ast.Import)):
                self.known.update(a.asname or a.name.split(".")[0] for a in stmt.names)
            elif isinstance(stmt, ast.Assign):
                self.known.update(x.id for x in stmt.targets)
            elif isinstance(stmt, ast.AnnAssign):
                self.known.add(stmt.target.id)
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.known.add(stmt.name)

    def generic_visit(self, n):
        if isinstance(n, ast.stmt):
            valid(
                type(n)
                in (ast.Import, ast.ImportFrom, ast.ClassDef, ast.Assign, ast.AnnAssign, ast.Pass)
                or type(n) is ast.Expr
                and type(n.value) is ast.Constant
            )
        if isinstance(n, ast.expr):
            valid(
                type(n)
                in (
                    ast.Constant,
                    ast.Call,
                    ast.Attribute,
                    ast.List,
                    ast.Tuple,
                    ast.Subscript,
                    ast.Dict,
                )
            )
        super().generic_visit(n)

    def visit_Name(self, n):
        if type(n.ctx) is ast.Load:
            if n.id in (
                "str",
                "dict",
                "bool",
                "list",
                "int",
                "float",
                "tuple",
                "Exception",
                "classmethod",
                "staticmethod",
            ):
                valid(n.id not in self.ns)
            else:
                valid(
                    n.id in self.known and n.id in self.ns and self.last[n.id].end_lineno < n.lineno
                )
        else:
            valid(n.id not in ("staticmethod", "classmethod"))

    def visit_alias(self, n):
        valid((n.asname or n.name.split(".")[0]) not in ("staticmethod", "classmethod"))

    def visit_Dict(self, n):
        for key in n.keys:
            valid(isinstance(key, ast.Constant))
        self.generic_visit(n)

    def visit_Attribute(self, n):
        valid(type(n.ctx) is ast.Load)
        if type(n.value) is ast.Call:
            valid(n.attr in ("eps", "resolution") and self.identity(n.value.func) == "numpy.finfo")
        elif type(n.value) is ast.Name and self.ns[n.value.id] in self.classes:
            # The value must be an actually declared member on the imported enum.
            bindings, cls = self.classes[self.ns[n.value.id]]
            valid(len(cls.bases) == 2 and bindings[cls.bases[-1].id] == "external:enum.Enum")
            valid(any(isinstance(s, ast.Assign) and s.targets[0].id == n.attr for s in cls.body))
        else:
            valid(
                self.identity(n)
                in self.type_names
                | {
                    "logging.getLogger",
                    "numpy.finfo",
                    "pydantic.create_model",
                    "hypothesis.given",
                    "hypothesis.seed",
                    "hypothesis.strategies.datetimes",
                    "hypothesis.strategies.integers",
                    "hypothesis.strategies.floats",
                    "hypothesis.extra.numpy.arrays",
                }
            )
        self.generic_visit(n)

    def type_argument(self, arg):
        if type(arg) is ast.Subscript:
            return  # Its own visit validates this nested form.
        if type(arg) is ast.Name:
            if arg.id in ("str", "dict", "list", "tuple", "int", "float", "bool"):
                valid(arg.id not in self.ns)
                return
            if self.ns[arg.id] in self.classes:
                return
        if type(arg) is ast.Call:
            valid(self.identity(arg.func) == "pydantic.create_model")
            return
        valid(self.identity(arg) in self.type_names)

    def visit_Subscript(self, n):
        valid(type(n.ctx) is ast.Load)
        match self.identity(n.value):
            case "typing.Optional":
                self.type_argument(n.slice)
            case "typing.Callable":
                valid(type(n.slice) is ast.Tuple)
                inputs, result = n.slice.elts
                if isinstance(inputs, ast.List):
                    valid(len(inputs.elts) <= 12)
                    for item in inputs.elts:
                        self.type_argument(item)
                else:
                    valid(type(inputs) is ast.Constant and inputs.value is Ellipsis)
                self.type_argument(result)
            case "typing.Union":
                valid(type(n.slice) is ast.Tuple and 2 <= len(n.slice.elts) <= 12)
                for item in n.slice.elts:
                    self.type_argument(item)
            case _:
                raise ValueError("Unknown startup subscript")
        self.generic_visit(n)

    def visit_FunctionDef(self, n):
        valid(n.name not in {"classmethod", "staticmethod", "__getattr__", "__getattribute__"})
        for d in n.decorator_list:
            if type(d) is ast.Call:
                valid(self.identity(d.func) in ("hypothesis.seed", "hypothesis.given"))
                if self.identity(d.func) == "hypothesis.given":
                    valid(
                        not n.args.defaults
                        and sorted(k.arg for k in d.keywords) == sorted(a.arg for a in n.args.args)
                    )
                self.visit(d)
            else:
                valid(
                    type(d) is ast.Name
                    and d.id in ("staticmethod", "classmethod")
                    and d.id not in self.ns
                )
        self.visit(n.args)
        if n.returns:
            self.visit(n.returns)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, n):
        valid(n.name not in {"classmethod", "staticmethod", "__getattr__", "__getattribute__"})
        valid(not n.decorator_list and not n.keywords and not n.type_params)
        enumeration = len(n.bases) == 2
        if enumeration:
            left, right = n.bases
            valid(left.id == "str" and self.identity(right) == "enum.Enum")
        elif n.bases:
            [base] = n.bases
            valid(base.id in ("Exception", "str") or self.identity(base) == "pydantic.BaseModel")
        occupied = set(self.ns) | {
            "__classcell__",
            "__annotations__",
            "__slots__",
            "classmethod",
            "staticmethod",
            "int",
            "float",
            "bool",
            "list",
            "dict",
            "tuple",
            "str",
            "Exception",
        }
        for child in rows(n):
            if type(child) is ast.Pass:
                continue
            if type(child) is ast.Assign:
                [field] = child.targets
                key = field.id
            elif type(child) is ast.AnnAssign:
                key = child.target.id
            else:
                valid(type(child) in (ast.FunctionDef, ast.AsyncFunctionDef))
                key = child.name
            valid(key not in occupied)
            occupied.add(key)
            if enumeration:
                valid(
                    type(child) is ast.Assign and type(fixed(child.value)) is str and key[:1] != "_"
                )
        self.generic_visit(n)

    def identity(self, n):
        path = []
        while isinstance(n, ast.Attribute):
            path.insert(0, n.attr)
            n = n.value
        root = self.ns[n.id]
        valid(root.startswith("external:"))
        return ".".join([root.split(":", 1)[1], *path])

    @staticmethod
    def date_fields(n):
        valid(not n.keywords and len(n.args) in range(3, 8))
        digits = [fixed(arg) for arg in n.args]
        valid(all(type(v) is int for v in digits))
        year, month, day, *rest = digits
        valid(1 <= year <= 9999 and 1 <= month <= 12 and 1 <= day <= monthrange(year, month)[1])
        for i, value in enumerate(rest):
            valid(0 <= value < (24, 60, 60, 1000000)[i])
        return tuple(digits + [0] * (7 - len(digits)))

    def visit_Call(self, n):
        args = n.args
        kw = {}
        for field in n.keywords:
            valid(field.arg and field.arg not in kw)
            kw[field.arg] = field.value
        valid(len(kw) <= 12)
        match self.identity(n.func):
            case "datetime.datetime":
                self.date_fields(n)
            case "logging.getLogger":
                valid(not kw and len(args) <= 1 and all(type(fixed(v)) is str for v in args))
            case "numpy.finfo":
                [unit] = args
                valid(not kw and self.identity(unit) in {"numpy.float32", "numpy.float64"})
            case "pydantic.create_model":
                [title] = args
                valid(fixed(title).isidentifier() and list(kw) == ["__base__"])
                scope, model = self.classes[self.ns[kw["__base__"].id]]
                [parent] = model.bases
                valid(scope[parent.id] == "external:pydantic.BaseModel")
            case "hypothesis.given":
                valid(not args and kw)
                for source in kw.values():
                    valid(
                        isinstance(source, ast.Call)
                        and self.identity(source.func)
                        in {
                            "hypothesis.strategies.datetimes",
                            "hypothesis.strategies.integers",
                            "hypothesis.strategies.floats",
                            "hypothesis.extra.numpy.arrays",
                        }
                    )
            case "hypothesis.seed":
                [seed] = args
                valid(not kw and type(fixed(seed)) is int)
            case "hypothesis.strategies.integers":
                low, high = map(fixed, args)
                valid(not kw and type(low) is int and type(high) is int and high >= low)
            case "hypothesis.strategies.datetimes":
                valid(not args and len(kw) == 3 and type(fixed(kw["allow_imaginary"])) is bool)
                begin, end = kw["min_value"], kw["max_value"]
                for value in (begin, end):
                    valid(self.identity(value.func) == "datetime.datetime")
                valid(self.date_fields(begin) <= self.date_fields(end))
            case "hypothesis.strategies.floats":
                valid(not args)
                if "min_value" in kw:
                    valid(len(kw) == 2)
                    lo, hi = kw["min_value"], fixed(kw["max_value"])
                    valid(lo.attr == "resolution" and self.identity(lo.value.func) == "numpy.finfo")
                    valid(type(hi) is int and hi in range(1, 1000000))
                else:
                    for field, source in kw.items():
                        value = fixed(source)
                        if field == "width":
                            valid(type(value) is int and value in (16, 32, 64))
                        else:
                            valid(
                                field in ("allow_nan", "allow_infinity", "allow_subnormal")
                                and type(value) is bool
                            )
            case "hypothesis.extra.numpy.arrays":
                [unit] = args
                valid(self.identity(unit) in ("numpy.float32", "numpy.float64"))
                valid(set(kw) <= {"shape", "elements"})
                dims = kw["shape"]
                if type(dims) is ast.Call:
                    valid(
                        self.identity(dims.func) == "hypothesis.strategies.integers"
                        and fixed(dims.args[0]) > 0
                    )
                else:
                    valid(type(fixed(dims)) is int and fixed(dims) > 0)
                if "elements" in kw:
                    valid(self.identity(kw["elements"].func) == "hypothesis.strategies.floats")
            case _:
                raise ValueError("Unknown startup factory")
        self.generic_visit(n)


class Done(Exception):
    pass


class Finish(Exception):
    pass


class Audit:
    """At most one import closure per revision, invalidated on any file or entry change.

    Never cache control flow, claim results, environments or arguments. Private syntax
    stays read-only in this request. No namespace is supplied by the inference side.
    """

    def __init__(self):
        self._frames = {}

    def index(self, files, entry, key):
        identity = (entry, tuple(sorted(files.items())))
        if key not in self._frames or self._frames[key][0] != identity:
            table = _reconstruct(files, entry, all_modules=True)
            syntax = {src: ast.parse(files[src]) for src in table}
            classes = {
                src + "::" + cls.name: (table[src], cls)
                for src, tree in syntax.items()
                for cls in tree.body
                if type(cls) is ast.ClassDef
            }
            for src, ns in table.items():
                tree = syntax[src]
                Startup(ns, classes).visit(tree)
                valid(
                    not any(
                        isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and n.name.startswith(("setup_", "pytest_", "setUp"))
                        for n in tree.body
                    )
                )
            self._frames[key] = (
                identity,
                MappingProxyType({s: MappingProxyType(t) for s, t in table.items()}),
                MappingProxyType(syntax),
            )
        return self._frames[key][1:]

    def verify(self, pair, old, sid, row, *, extra, revisions):
        return verify(pair, old, sid, row, extra=extra, revisions=revisions, _audit=self)


class Certificate:
    def __init__(self, files, sid, side, audit, key):
        valid(set(side) == {"target", "steps", "expression"} and 2 < len(side["steps"]) <= 32)
        valid(not any(p.endswith("conftest.py") for p in files))
        valid(any(p.endswith("/__init__.py") for p in files))
        self.notes = iter(side["steps"])
        self.name = sid
        self.files = files
        self.required = set()
        self.visited = []
        self.steps = 400
        self.calls = 12
        self.table, self.syntax = audit.index(files, sid.partition("::")[0], key)
        self.goal = side["target"]
        self.final = side["expression"]

    def definition(self, identity):
        src, key = identity.split("::")
        item = self.syntax[src]
        for name in key.split("."):
            [item] = [
                n
                for n in item.body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and n.name == name
            ]
        return item

    def path(self):
        source, root = self.name.split("::")
        valid("." not in root and self.table[source].get(root) == self.name)
        fn = self.definition(self.name)
        valid(isinstance(fn, ast.FunctionDef) and not fn.args.args and is_test_file(source))
        self.consume(self.name, fn, "test", "Enter a plain test function.")
        try:
            self.enter(Fact("callable", self.name), None, [], {}, False)
        except Done:
            valid(next(self.notes, self) is self)
            return
        raise ValueError("No entry evidence")

    def consume(self, symbol, n, kind, detail):
        note = next(self.notes)
        wanted = dict(symbol=symbol, phase=kind, site=coords(n), detail=detail)
        valid(note == wanted and all(type(i) is int for i in note["site"]) and len(detail) <= 400)

    def enter(self, callee, site, args, kwargs, driven):
        self.calls -= 1
        sid = callee.value
        valid(self.calls >= 0 and len(self.visited) < 9 and sid not in self.visited)
        node = self.definition(sid)
        valid(isinstance(node, ast.AsyncFunctionDef if driven else ast.FunctionDef))
        valid(not node.type_params)
        if "." not in sid.split("::")[1]:
            valid(not node.decorator_list)
        if callee.data:
            args.insert(0, callee.data)
        variables = argmap(node, args, kwargs)
        if site:
            desc = ", ".join(k + "=" + label(v) for k, v in variables.items())
            self.consume(self.visited[-1], site, "invocation", f"{sid}({desc})")
        self.visited.append(sid)
        frame = Frame(self, sid, variables, declarations(node))
        try:
            frame.sequence(rows(node))
        except Finish as result:
            return result.args[0]
        finally:
            self.visited.pop()
        return None


class Frame(ast.NodeVisitor):
    def __init__(self, certificate, owner, initial, local):
        self.c = certificate
        self.owner = owner
        self.path = owner.split("::")[0]
        self.var = initial
        self.local = local

    def note(self, n, phase, detail):
        self.c.consume(self.owner, n, phase, detail)

    def sequence(self, statements):
        for n in statements:
            if self.owner == self.c.goal and self.c.final == coords(n):
                self.note(n, "operation", "Enter the first changed statement. Result unknown.")
                raise Done
            self.visit(n)

    def visit(self, node):
        self.c.steps -= 1
        valid(self.c.steps >= 0)
        return super().visit(node)

    def generic_visit(self, node):
        raise ValueError("Unsupported predecessor")

    def visit_ImportFrom(self, n):
        from scripts.prism_guard import _module

        [alias] = n.names
        valid(not n.level and n.module and n.module.isidentifier() and alias.name != "*")
        [src] = [p for p in self.c.table if _module(p) == (n.module,)]
        local = alias.asname or alias.name
        value = self.lookup(src, alias.name)
        valid(
            local in self.local
            and not local.startswith("__")
            and isinstance(value, Fact)
            and value.tag in {"callable", "class"}
        )
        self.var[local] = value
        self.note(n, "import", f"Local {local} binds {value.value}.")

    def visit_Return(self, n):
        raise Finish(None if n.value is None else self.visit(n.value))

    def visit_Expr(self, n):
        self.visit(n.value)

    def visit_If(self, n):
        value = self.visit(n.test)
        valid(type(value) in (bool, type(None)) or value == Fact("match"))
        self.note(n.test, "guard", f"Condition is {bool(value)}.")
        self.sequence(n.body if value else n.orelse)

    def visit_Assign(self, n):
        x = self.visit(n.value)
        [lhs] = n.targets
        if isinstance(lhs, ast.Name):
            self.var[lhs.id] = x
        else:
            valid(isinstance(lhs, ast.Tuple) and type(x) is tuple and len(x) == len(lhs.elts))
            for i, t in enumerate(lhs.elts):
                valid(isinstance(t, ast.Name))
                self.var[t.id] = x[i]

    def visit_With(self, n):
        [item] = n.items
        expected = "requests.Session" if isinstance(n, ast.With) else "aiohttp.ClientSession"
        valid(self.visit(item.context_expr) == Fact("manager", expected))
        self.c.required.add("http-session-v1")
        self.note(item.context_expr, "constructor", f"Assume normal entry of {expected}.")
        valid(isinstance(item.optional_vars, ast.Name))
        self.var[item.optional_vars.id] = Fact("session", expected)
        self.sequence(n.body)
        raise ValueError("Cannot assume manager exit")

    visit_AsyncWith = visit_With

    def visit_Name(self, n):
        if n.id in self.var:
            return self.var[n.id]
        valid(n.id not in self.local)
        if n.id in ("classmethod", "staticmethod", "zip", "list", "tuple", "isinstance"):
            valid(n.id not in self.c.table[self.path])
            return Fact("primitive", n.id)
        return self.lookup(self.path, n.id)

    def lookup(self, path, word):
        token = self.c.table[path][word]
        if token.startswith("external:"):
            return Fact("primitive", token.split(":", 1)[1])
        if token.startswith("value:"):
            valid(token == "value:" + path + "::" + word)
            tree = self.c.syntax[path]
            [definition] = [
                n
                for n in tree.body
                if isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == word
            ]
            valid(
                all(isinstance(n, (ast.Assign, ast.FunctionDef, ast.ImportFrom)) for n in tree.body)
            )
            valid(not any(isinstance(n, ast.alias) and n.name == "*" for n in ast.walk(tree)))
            valid(isinstance(definition.value, ast.List) and 1 <= len(definition.value.elts) <= 64)
            return list(map(fixed, definition.value.elts))
        if token.endswith("::<module>"):
            return Fact("module", token.split("::")[0])
        kind = "class" if isinstance(self.c.definition(token), ast.ClassDef) else "callable"
        return Fact(kind, token)

    def visit_Attribute(self, n):
        val = self.visit(n.value)
        attr = n.attr
        if type(val) is str and attr == "upper":
            return Fact("upper", val)
        valid(isinstance(val, Fact))
        match val.tag:
            case "module":
                return self.lookup(val.value, attr)
            case "class":
                owner = self.c.definition(val.value)
                valid(
                    not any((owner.bases, owner.keywords, owner.decorator_list, owner.type_params))
                )
                available = {}
                for action in rows(owner):
                    valid(
                        isinstance(action, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and action.name not in available
                    )
                    available[action.name] = action
                member = available[attr]
                valid(not attr.startswith("__") or attr.endswith("__"))
                class_tags(member)
                [deco] = member.decorator_list
                valid(isinstance(deco, ast.Name) and deco.id in {"classmethod", "staticmethod"})
                valid(deco.id not in self.c.table[val.value.split("::")[0]])
                return Fact(
                    "callable", val.value + "." + attr, val if deco.id == "classmethod" else None
                )
            case "primitive":
                return Fact("primitive", val.value + "." + attr)
            case "memory" if attr == "values":
                return Fact("vector", data=len(val.data) + 1)
            case "table" if attr == "shape":
                return (Fact("count"), len(val.data))
            case "session" if attr == "get":
                return Fact("method", attr, val)
            case "loop" if attr == "run_until_complete":
                return Fact("method", attr, val)
            case "table" if attr in {"memory_usage", "sort_values", "reset_index"}:
                return Fact("method", attr, val)
        raise ValueError("Unverified receiver")

    def visit_Constant(self, n):
        return fixed(n)

    def visit_Lambda(self, n):
        valid(not any((n.args.defaults, n.args.vararg, n.args.kwarg, n.args.kwonlyargs)))
        return Fact("lambda")

    def visit_List(self, n):
        valid(len(n.elts) <= 32)
        return list(map(self.visit, n.elts))

    def visit_Tuple(self, n):
        return tuple(self.visit_List(n))

    def visit_Dict(self, n):
        for i, key in enumerate(n.keys):
            valid(type(fixed(key)) is str)
            self.visit(n.values[i])
        return Fact("mapping")

    def visit_Compare(self, n):
        [other] = n.comparators
        [op] = n.ops
        valid(type(op) in (ast.Is, ast.IsNot) and fixed(other) is None)
        value = self.visit(n.left)
        return value is None if type(op) is ast.Is else value is not None

    def visit_BoolOp(self, n):
        for op in n.values:
            result = self.visit(op)
            valid(type(result) is bool)
            if result and isinstance(n.op, ast.Or) or not result and isinstance(n.op, ast.And):
                return result
        return result

    def visit_UnaryOp(self, n):
        valid(type(n.op) is ast.Not)
        result = self.visit(n.operand)
        valid(type(result) is bool)
        return not result

    def visit_IfExp(self, n):
        value = self.visit(n.test)
        valid(type(value) is bool)
        return self.visit(n.body if value else n.orelse)

    def visit_Subscript(self, n):
        receiver = self.visit(n.value)
        key = self.visit(n.slice)
        if isinstance(receiver, Fact) and receiver.tag == "vector":
            valid(type(key) is int and 0 <= key < receiver.data)
            return Fact("count")
        if type(receiver) is tuple:
            valid(type(key) is int and 0 <= key < len(receiver))
            return receiver[key]
        valid(
            receiver.tag == "table"
            and type(key) is list
            and len(key) == 1
            and key[0] in receiver.data
        )
        self.note(n, "argument", f"Project column {key[0]!r}.")
        return Fact("table", data=key)

    def visit_BinOp(self, n):
        valid(type(n.op) in (ast.Mult, ast.Add))
        valid(self.visit(n.left) == Fact("count") and self.visit(n.right) == Fact("count"))
        return Fact("count")

    def visit_Await(self, n):
        valid(type(n.value) is ast.Call)
        return self.visit_Call(n.value, True)

    def visit_Call(self, n, driven=False):
        func = self.visit(n.func)
        valid(isinstance(func, Fact))
        if func == Fact("method", "run_until_complete", Fact("loop")):
            [wrapped] = n.args
            valid(type(wrapped) is ast.Call and not n.keywords and not driven)
            self.c.required.add("async-loop-v1")
            self.note(n, "activation", "Drive one explicit coroutine on a new event loop.")
            return self.visit_Call(wrapped, True)
        args = list(map(self.visit, n.args))
        opts = {}
        for kw in n.keywords:
            valid(kw.arg and kw.arg not in opts)
            opts[kw.arg] = self.visit(kw.value)
        if func.tag == "callable":
            return self.c.enter(func, n, args, opts, driven)
        valid(not driven)
        if func.tag == "upper":
            valid(not args and not opts and func.value.isascii() and func.value.isalnum())
            return func.value.upper()
        if func.tag == "method":
            tab = func.data
            valid(tab.tag == "table")
            if func.value == "memory_usage":
                valid(
                    not args
                    and opts.get("deep") is True
                    and opts.get("index") is True
                    and len(opts) == 2
                )
                self.note(n, "prerequisite", "Measure one index and the selected columns.")
                return Fact("memory", data=tab.data)
            if func.value == "sort_values":
                [by] = args
                valid(by in tab.data and len(opts) == 1 and type(opts["ascending"]) is bool)
            else:
                valid(
                    func.value == "reset_index"
                    and not args
                    and len(opts) == 1
                    and opts["drop"] is True
                )
            return tab
        valid(func.tag == "primitive")
        which = func.value
        if which in ("pandas.DataFrame", "pandas.DataFrame.from_records"):
            [records] = args
            columns = opts.pop("columns")
            valid(
                type(columns) is list
                and 0 < len(columns) == len(set(columns))
                and all(type(x) is str for x in columns)
            )
            valid(type(records) is list and 1 <= len(records) <= 32)
            if opts:
                valid(
                    list(opts) == ["index"]
                    and type(opts["index"]) is list
                    and len(opts["index"]) == len(records)
                    and all(type(x) is str for x in opts["index"])
                )
            if which == "pandas.DataFrame.from_records":
                valid(not opts and isinstance(records[0], tuple))
            valid(all(isinstance(r, tuple) == isinstance(records[0], tuple) for r in records))
            for record in records:
                if not isinstance(record, tuple):
                    record = (record,)
                valid(
                    len(record) == len(columns)
                    and all(type(x) in (str, int, float) for x in record)
                )
            self.c.required.add("pandas-columns-v1")
            self.note(n, "constructor", f"Construct {len(records)} rows with columns {columns!r}.")
            return Fact("table", data=columns)
        if which == "numpy.arange":
            first, last, step = args
            valid(
                opts == {"dtype": "int"}
                and all(type(v) is int and -1000 < v < 1000 for v in args)
                and step > 0
            )
            seq = []
            while first < last:
                valid(len(seq) < 32)
                seq.append(first)
                first += step
            self.c.required.add("numpy-range-v1")
            return Fact("array", data=seq)
        valid(not opts)
        match which:
            case "zip":
                a, b = [x.data if isinstance(x, Fact) and x.tag == "array" else x for x in args]
                valid(type(a) in (list, tuple) and type(b) in (list, tuple))
                return Fact("zip", data=[(a[i], b[i]) for i in range(min(len(a), len(b)))])
            case "list":
                [values] = args
                if isinstance(values, Fact) and values.tag == "zip":
                    valid(isinstance(n.args[0], ast.Call))
                    return values.data
                valid(type(values) in (list, str) and len(values) <= 32)
                return list(values)
            case "isinstance":
                value, kind = args
                valid(
                    kind in (Fact("primitive", "tuple"), Fact("primitive", "list"))
                    and type(value) in (str, tuple, list, type(None))
                )
                return isinstance(value, tuple if kind.value == "tuple" else list)
            case "random.choice":
                [values] = args
                valid(type(values) is list and values and all(type(v) is str for v in values))
                self.note(
                    n, "prerequisite", f"Select from {len(values)} literal strings. Value unknown."
                )
                return Fact("string")
            case "re.search":
                pattern, text = args
                valid(type(text) is str and text and set(text) <= set(ascii_uppercase + digits))
                prefix, spec = pattern.split("0-9]{")
                valid(prefix.startswith("^[A-Z") and all(ord(c) > 127 for c in prefix[5:]))
                valid(
                    len(spec) == 5
                    and spec[1] == ","
                    and spec.endswith("}$")
                    and spec[0] in "123456789"
                    and spec[2] in "123456789"
                )
                low, high = int(spec[0]), int(spec[2])
                valid(low <= high)
                self.note(
                    n, "guard", f"ASCII letters or digits with length {len(text)} in {low}..{high}."
                )
                return Fact("match") if low <= len(text) <= high else None
            case "asyncio.new_event_loop" if not args:
                self.c.required.add("async-loop-v1")
                return Fact("loop")
            case "requests.Session" | "aiohttp.ClientSession" if not args:
                return Fact("manager", which)
        raise ValueError("Unknown external predecessor")


def verify(pair, old, sid, row, *, extra, revisions, _audit=None):
    """Check exact path, evidence, identities, assumptions and terminal boundary."""
    if isinstance(row, dict) and row.get("kind") in ("script", "console"):
        from scripts import prism_process_check

        return prism_process_check.verify(pair, old, sid, row, extra=extra, revisions=revisions)

    try:
        valid(
            row.keys() == {"action", "kind", "before", "after", "assumptions"}
            and row["action"] == "add"
        )
        target = row["before"]["target"]
        path = target.split("::")[0]
        valid(
            path != sid.split("::")[0]
            and not is_test_file(path)
            and target == row["after"]["target"]
        )
        valid(
            sid not in old.veto
            and any(
                c["symbol"] == target and c["path"] == path and c["status"] == "modified"
                for c in old.changes
            )
        )
        prefixes = []
        endings = []
        sizes = []
        for snapshot, key in ((pair.base, "before"), (pair.head, "after")):
            side = row[key]
            valid(all(type(i) is int for i in side["expression"]))
            cert = Certificate(snapshot.files, sid, side, _audit or Audit(), key)
            fn = cert.definition(target)
            body = rows(fn)
            sizes.append(len(body))
            [ix] = [i for i, n in enumerate(body) if coords(n) == side["expression"]]
            prefixes.append(list(map(ast.dump, body[:ix])))
            stmt = body[ix]
            valid(isinstance(stmt, (ast.If, ast.Return, ast.Assign)))
            terminal = stmt.test if isinstance(stmt, ast.If) else stmt.value
            valid(terminal is not None)
            endings.append(terminal)
            cert.path()
            valid(row["assumptions"] == sorted(cert.required))
            kind = "prefix"
            if "http-session-v1" in cert.required:
                kind = "session"
            if "pandas-columns-v1" in cert.required:
                kind = "table"
            valid(row["kind"] == kind)
        a, b = endings
        valid(prefixes[0] == prefixes[1] and ast.dump(a) != ast.dump(b))
        valid(type(a) is not type(b) or type(a) is ast.Constant and sizes[0] == sizes[1])
    except (
        AttributeError,
        IndexError,
        KeyError,
        RecursionError,
        TypeError,
        SyntaxError,
        StopIteration,
        OverflowError,
    ) as exc:
        raise ValueError("Invalid prefix evidence") from exc

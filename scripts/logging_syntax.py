"""Small, closed source language shared by the offline logging passes.

Patterns below are authored Python grammar fragments. Target ASTs are only
compared as data. V_ holes bind identifiers, X_ holes bind expression nodes.
"""

import ast
import sys
import tomllib
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import body, headers, only, span
from scripts.meridian_ownership import source_text

VERSION = "logging-delivery-v1"
SIDES = (("base", "before"), ("head", "after"))
LEVELS = {"DEBUG": 10, "INFO": 20, "WARNING": 30, "ERROR": 40, "CRITICAL": 50}
RESERVED = frozenset(
    (
        "args asctime created exc_info exc_text filename funcName levelname levelno "
        "lineno module msecs message msg name pathname process processName relativeCreated "
        "stack_info thread threadName taskName"
    ).split()
)
STANDARD = {
    "logging": {
        "Logger",
        "Filter",
        "Formatter",
        "StreamHandler",
        "FileHandler",
        "getLogger",
        *LEVELS,
    },
    "datetime": {"datetime"},
    "typing": {"Generator", "Optional"},
    "contextlib": {"contextmanager"},
    "collections": {"OrderedDict"},
    "json": {"dumps"},
    "unittest": {"mock"},
    **{
        k: set()
        for k in (
            "sys io socket time inspect os tempfile warnings unittest.mock threading uuid"
        ).split()
    },
}
BUILTINS = set(
    "str dict int bool list tuple bytes float hasattr getattr setattr type super max len "
    "isinstance object Exception OSError TimeoutError ConnectionRefusedError "
    "TypeError ValueError staticmethod".split()
)


def same(a, b):
    return ast.dump(a) == ast.dump(b)


def shape(n, pattern, **known):
    """Match a statement, expression or statement list with consistent captures."""

    def visit(a, b):
        if isinstance(b, ast.Name) and b.id.startswith("X_"):
            key = b.id[2:]
            require(
                isinstance(a, ast.expr) and same(known.setdefault(key, a), a), "Expression mismatch"
            )
        elif isinstance(b, str) and b.startswith("V_"):
            key = b[2:]
            require(
                type(a) is str
                and a.isidentifier()
                and a.isascii()
                and known.setdefault(key, a) == a,
                "Unbound identifier",
            )
        elif isinstance(b, ast.AST):
            require(type(a) is type(b), "Unexpected operation")
            for k, v in ast.iter_fields(b):
                visit(getattr(a, k), v)
        elif isinstance(b, list):
            require(len(a) == len(b), "Statement count")
            for x, y in zip(a, b, strict=True):
                visit(x, y)
        else:
            require(type(a) is type(b) and a == b, "Changed expression")

    pattern_nodes = ast.parse(pattern).body
    template = pattern_nodes if isinstance(n, list) else only(pattern_nodes)
    visit(n, template.value if isinstance(n, ast.expr) else template)
    return known


def ident(n):
    require(type(n) is ast.Name and n.id.isascii(), "Expected name")
    return n.id


def literal(n):
    require(
        isinstance(n, ast.Constant)
        and type(n.value) in (str, int, float, bool, type(None))
        and len(repr(n.value)) <= 512,
        "Unknown literal",
    )
    return n.value


def strings(n):
    require(type(n) in (ast.List, ast.Tuple) and len(n.elts) <= 64, "Unknown string sequence")
    result = [literal(x) for x in n.elts]
    require(all(type(x) is str for x in result), "Non-string key")
    return result


def mapping(n):
    if n is None or isinstance(n, ast.Constant) and n.value is None:
        return {}
    require(type(n) is ast.Dict and len(n.keys) <= 16, "Unknown record")
    result = {}
    for k, v in zip(n.keys, n.values, strict=True):
        key = literal(k)
        require(type(key) is str and key not in result, "Unbound field")
        result[key] = literal(v)
    return result


def method(cls, name):
    fn = only(f for f in body(cls) if type(f) is ast.FunctionDef and f.name == name)
    immediate(fn)
    return fn


def immediate(fn):
    require(
        isinstance(fn, ast.FunctionDef)
        and not fn.args.posonlyargs
        and not fn.args.kwonlyargs
        and not fn.args.kwarg
        and not fn.args.vararg
        and not fn.decorator_list
        and not any(
            isinstance(
                n,
                (
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Await,
                    ast.AsyncWith,
                    ast.AsyncFor,
                    ast.Global,
                    ast.Nonlocal,
                ),
            )
            for n in ast.walk(fn)
        ),
        "Deferred or intercepted execution",
    )


def params(fn, count, defaults=0):
    args = fn.args
    require(
        len(args.args) == count
        and len(args.defaults) == defaults
        and not (args.posonlyargs or args.vararg or args.kwarg or args.kwonlyargs),
        "Signature",
    )
    return [a.arg for a in args.args]


def bind(fn, call):
    """Extract raw argument sites including defaults. No target evaluation."""
    names = params(fn, len(fn.args.args), len(fn.args.defaults))
    require(len(names) <= 10 and len(call.args) <= len(names), "Argument count")
    result = dict(zip(names, call.args, strict=False))
    for kw in call.keywords:
        require(kw.arg in names and kw.arg not in result, "Unknown or duplicate keyword")
        result[kw.arg] = kw.value
    for k, v in zip(reversed(names), reversed(fn.args.defaults), strict=False):
        result.setdefault(k, v)
    return [result[k] for k in names]


def framework(n, imports):
    if isinstance(n, ast.Attribute):
        return imports[ident(n.value)] + "." + n.attr
    return imports[ident(n)]


def severity(n, imports):
    if isinstance(n, ast.Constant):
        val = literal(n)
        if type(val) is str:
            return LEVELS[val]
        require(type(val) is int and val in LEVELS.values(), "Unsupported level")
        return val
    prefix, level = framework(n, imports).rsplit(".", 1)
    require(prefix == "logging", "Unknown logging constant")
    return LEVELS[level]


def location(path, n, role, **facts):
    return dict(path=path, site=span(n), role=role, **facts)


def clean(fn, imports):
    require(
        not fn.type_params
        and not fn.args.kwonlyargs
        and not fn.args.kwarg
        and not fn.args.posonlyargs,
        "Signature effects",
    )
    for a in [*fn.args.args, fn.args.vararg, fn.returns]:
        n = a.annotation if isinstance(a, ast.arg) else a
        if n is not None:
            if isinstance(n, ast.Name):
                require(n.id in BUILTINS or imports.get(n.id) == "logging.Logger", "Unknown type")
            elif isinstance(n, ast.Subscript) and framework(n.value, imports) == "typing.Optional":
                shape(n.slice, "dict")
            else:
                require(
                    imports.get("Generator") == "typing.Generator"
                    and imports.get("Logger") == "logging.Logger",
                    "Unknown annotation",
                )
                shape(n, "Generator[Logger,None,None]")
    for default in fn.args.defaults:
        if isinstance(default, ast.Name):
            severity(default, imports)
        else:
            literal(default)
    require(
        len(fn.decorator_list) <= 1
        and all(
            isinstance(d, ast.Name)
            and (d.id == "staticmethod" or imports.get(d.id) == "contextlib.contextmanager")
            for d in fn.decorator_list
        ),
        "Decorator effect",
    )


def add(table, name, value):
    require(
        name.isascii()
        and name not in table
        and name not in BUILTINS
        and not name.startswith(("__", "pytest_", "setup_", "teardown_")),
        "Competing binding",
    )
    table[name] = value


def standard(stmt, table, imports):
    if type(stmt) is ast.Import:
        for a in stmt.names:
            require(a.name in STANDARD, "External startup")
            key = a.asname or a.name.split(".")[0]
            if a.name == "unittest.mock" and not a.asname and imports.get("unittest") == "unittest":
                continue
            add(table, key, stmt)
            imports[key] = a.name if a.asname else a.name.split(".")[0]
    else:
        require(type(stmt) is ast.ImportFrom and not stmt.level, "Unknown import")
        for a in stmt.names:
            require(a.name in STANDARD[stmt.module], "Unknown framework name")
            key = a.asname or a.name
            add(table, key, stmt)
            imports[key] = stmt.module + "." + a.name


def owner(cls, imports):
    require(
        not (cls.keywords or cls.decorator_list or cls.type_params) and len(cls.bases) <= 1,
        "Dynamic owner",
    )
    return framework(cls.bases[0], imports) if cls.bases else None


def inventory(files, extra, revision):
    require(len(files) <= 16 and sum(map(len, files.values())) <= 100000, "Inventory limit")
    require(set(extra) <= {"pyproject.toml", "requirements-dev.txt"}, "Runner configuration")
    for entry in revision["receipt"]["tree"]["tree"]:
        require(
            not entry["path"].lower().endswith((".pth", ".so", ".pyc", ".zip", ".pyd", ".egg")),
            "Import effects",
        )
    nodes = {}
    budget = 10000
    for p, text in sorted(files.items()):
        parts = PurePosixPath(p).parts
        require(
            p == "/".join(parts)
            and len(parts) <= 5
            and parts[-1] not in ("conftest.py", "usercustomize.py", "sitecustomize.py")
            and all(s.isascii() and s.isidentifier() for s in (*parts[:-1], parts[-1][:-3]))
            and parts[0].removesuffix(".py") not in sys.stdlib_module_names - {"test"}
            and parts[-1][:-3] not in STANDARD,
            "Ambiguous inventory",
        )
        source_text(text)
        root = ast.parse(text)
        headers(root)
        budget -= sum(1 for _ in ast.walk(root))
        require(budget >= 0, "Syntax limit")
        nodes[p] = root
    return nodes


class Source:
    """Revision-local declaration index. No prior predictions or review labels."""

    def __init__(self, pair, change, side, slot, extra, revision):
        files = getattr(pair, side).files
        self.side = side
        self.identity = canonical_hash([VERSION, side, files, extra, revision])
        self.trees = inventory(files, extra, revision)
        self.path = p = change["path"]
        self.target = change["symbol"]
        path, qual = self.target.split("::")
        self.cls, self.member = qual.split(".")
        require(
            path == p and change["status"] == "modified" and not is_test_file(p), "Wrong target"
        )
        config = tomllib.loads(extra.get("pyproject.toml", ""))
        require(
            not config.get("project", {}).get("entry-points")
            and config.get("tool", {}).keys() <= {"setuptools", "ruff"},
            "Runner effects",
        )
        self.setup = config.get("tool", {}).get("setuptools", {})
        if p == "__init__.py":
            [key] = self.setup["packages"]
            require(
                key.isidentifier()
                and key not in sys.stdlib_module_names
                and self.setup == {"packages": [key], "package-dir": {key: "."}}
                and not any(f.startswith(key + "/") or f == key + ".py" for f in files),
                "Package root",
            )
            self.module = key
            lines = extra["pyproject.toml"].splitlines()
            start = only(i for i, row in enumerate(lines) if row.strip() == "[tool.setuptools]")
            stop = only(
                i for i, row in enumerate(lines) if row.strip() == "[tool.setuptools.package-dir]"
            )
            require(
                start + 1 < stop
                and lines[start + 1].partition("=")[0].strip() == "packages"
                and lines[stop + 1].partition("=")[0].strip() == key,
                "Unlocated mapping",
            )
            self.config_site = [start + 2, 0, stop + 2, len(lines[stop + 1].encode())]
        else:
            require(
                not self.setup and p.count("/") <= 1 and not p.endswith("/__init__.py"),
                "Unsupported layout",
            )
            self.module = p[:-3].replace("/", ".")
        self.package = self.module.rpartition(".")[0]
        self.facade = self.package + "/__init__.py"
        self.defs = {}
        self.imports = {}
        self.exports = {}
        self.ambient = set()
        self.table = {}
        if self.package:
            require(self.package + ".py" not in files, "Competing package")
            self.read_exports()
        for name in (self.module, self.package):
            if name:
                require(
                    name.replace(".", "/") + "/__init__.py" not in files or name == self.package,
                    "Module replaced by package",
                )
        for n in body(self.trees[p]):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                standard(n, self.table, self.imports)
            elif isinstance(n, ast.Assign):
                key = ident(only(n.targets))
                add(self.table, key, n)
                if type(n.value) in (ast.Tuple, ast.List):
                    strings(n.value)
                elif type(n.value) is ast.Dict:
                    mapping(n.value)
                elif type(n.value) is ast.Compare:
                    v = shape(n.value, "os.environ.get(X_key) == X_value")
                    require(
                        self.imports.get("os") == "os"
                        and type(literal(v["key"])) is str
                        and type(literal(v["value"])) is str
                        and literal(v["value"]),
                        "External flag",
                    )
                else:
                    require(
                        not n.value.args
                        and not n.value.keywords
                        and framework(n.value.func, self.imports)
                        in ("tempfile.gettempdir", "threading.local"),
                        "Initializer",
                    )
            elif isinstance(n, ast.FunctionDef) and n.name == "__getattr__":
                require(not self.package and not n.decorator_list, "Dynamic lookup")
                clean(n, self.imports)
                [key] = params(n, 1)
                require(
                    isinstance(body(n)[0], ast.If) and not body(n)[0].orelse, "Dynamic attribute"
                )
                shape(body(n)[0].test, "V_key != '__version__'", key=key)
                require(type(only(body(n)[0].body)) is ast.Raise, "Dynamic fallback")
            else:
                add(self.table, n.name, n)
                self.defs[n.name] = n
                if type(n) is ast.FunctionDef:
                    clean(n, self.imports)
                else:
                    base = owner(n, self.imports)
                    require(
                        base in (None, "logging.Logger", "logging.Filter", "logging.Formatter"),
                        "Unsupported inheritance",
                    )
                    seen = set()
                    for f in body(n):
                        key = ident(only(f.targets)) if isinstance(f, ast.Assign) else f.name
                        require(
                            key not in seen
                            and key not in self.imports
                            and key not in BUILTINS
                            and (
                                not key.startswith("__")
                                or key in ("__init__", "__enter__", "__exit__")
                                and type(f) is ast.FunctionDef
                            ),
                            "Class rebinding",
                        )
                        seen.add(key)
                        if isinstance(f, ast.Assign):
                            literal(f.value)
                        else:
                            clean(f, self.imports)
        cls = self.defs[self.cls]
        self.fn = method(cls, self.member)
        require(
            change[slot] == dict(line=self.fn.lineno, end_line=self.fn.end_lineno),
            "Detached method",
        )
        self.kind = {"logging.Filter": "logger-filter", "logging.Formatter": "formatter"}[
            owner(cls, self.imports)
        ]
        if self.kind == "logger-filter":
            require(self.member == "filter" and len(body(cls)) == 1, "Overridden filter")
        else:
            require(
                len(body(cls)) == 2
                and self.member
                not in (
                    "format",
                    "formatException",
                    "formatStack",
                    "formatTime",
                    "formatMessage",
                    "usesTime",
                )
                and not self.member.startswith("__"),
                "Overridden formatter",
            )
        for key, node in self.exports.items():
            [a] = [a for a in node.names if (a.asname or a.name) == key]
            require(a.name in self.defs and key != self.module.split(".")[-1], "Unowned export")

    def read_exports(self):
        seen = {}
        imports = {}
        for n in body(self.trees[self.facade]):
            if isinstance(n, ast.ImportFrom) and n.module == self.module and not n.level:
                for a in n.names:
                    key = a.asname or a.name
                    add(seen, key, n)
                    self.exports[key] = n
            elif isinstance(n, ast.Import):
                standard(n, seen, imports)
            elif isinstance(n, ast.Assign):
                require(
                    ident(only(n.targets)) == "__all__"
                    and set(strings(n.value)) == set(self.exports),
                    "Exports",
                )
            else:
                q = shape(n, "logging.getLogger(X_name).setLevel(X_level)")
                require(imports.get("logging") == "logging", "Unknown logger")
                severity(q["level"], imports)
                require(type(literal(q["name"])) is str, "Unknown ambient logger")
                self.ambient.add(literal(q["name"]))


def check_setup(fn, source):
    """Four independent mock patches. Verify the targets before relying on them."""
    immediate(fn)
    [self] = params(fn, 1)
    require(self not in {"unittest", "io", "datetime"}, "Setup shadowing")
    rows = body(fn)
    used = set()
    fields = set()
    for attr, call, count in [
        ("sys.stderr", None, 3),
        ("datetime", "utcnow", 4),
        ("socket", "gethostname", 4),
        ("os", "getpid", 4),
    ]:
        group, rows = rows[:count], rows[count:]
        name = attr if call is None else source.module + "." + attr
        st = shape(
            group[0],
            "V_p = unittest.mock.patch(X_dest, new_callable=io.StringIO)"
            if not call
            else "V_p = unittest.mock.patch(X_dest)",
        )
        require(
            literal(st["dest"]) == name
            and st["p"] not in used | {"unittest", "datetime", "io", self},
            "Unowned patch",
        )
        used.add(st["p"])
        shape(group[1], "V_s.addCleanup(V_p.stop)", s=self, p=st["p"])
        field = shape(group[2], "V_s.V_field = V_p.start()", s=self, p=st["p"])["field"]
        require(
            field not in fields | {"addCleanup", "assertRaises"} and not field.startswith("__"),
            "Setup collision",
        )
        fields.add(field)
        if call:
            val = shape(
                group[3], "V_s.V_field.V_attr.return_value = X_val", s=self, field=field, attr=call
            )["val"]
            if attr == "datetime":
                date = shape(val, "datetime(X_y,X_m,X_d)")
                y, m, d = (literal(date[k]) for k in ("y", "m", "d"))
                require(
                    all(type(v) is int for v in (y, m, d))
                    and 1 <= y <= 9999
                    and 1 <= m <= 12
                    and 1 <= d <= 28,
                    "Invalid datetime",
                )
            else:
                literal(val)
    if rows:
        literal(shape(rows, "V_s.maxDiff = X_diff", s=self)["diff"])


class Caller:
    def __init__(self, source, sid):
        from scripts.horizon_scope import bound_names

        self.source = source
        self.sid = sid
        self.path, qual = sid.split("::")
        require(
            is_test_file(self.path)
            and self.path != source.path
            and self.path[:-3] + "/__init__.py" not in source.trees
            and len(qual.split(".")) <= 2,
            "Unsupported caller",
        )
        self.table = {}
        self.imports = {}
        self.links = []
        self.steps = []
        self.test_owner = None
        for parent in PurePosixPath(self.path).parents:
            if parent.parts:
                init = str(parent / "__init__.py")
                require(
                    init != source.path
                    and (init not in source.trees or not body(source.trees[init])),
                    "Test package startup",
                )
        for n in body(source.trees[self.path]):
            if (
                type(n) is ast.Import
                and len(n.names) == 1
                and n.names[0].name == source.module
                and not source.package
            ):
                add(self.table, n.names[0].asname or n.names[0].name, n)
                self.links.append(n)
            elif (
                type(n) is ast.ImportFrom
                and not n.level
                and n.module
                and n.module in (source.module, source.package)
            ):
                [a] = n.names
                require(
                    a.name in (source.defs if n.module == source.module else source.exports),
                    "Unknown import",
                )
                add(self.table, a.asname or a.name, n)
                self.links.append(n)
            elif type(n) in (ast.Import, ast.ImportFrom):
                standard(n, self.table, self.imports)
            elif type(n) is ast.Assign:
                if type(n.value) is ast.Attribute:
                    require(
                        self.table[ident(n.value.value)] in self.links
                        and type(self.table[ident(n.value.value)]) is ast.Import
                        and n.value.attr in source.defs,
                        "Module alias",
                    )
                else:
                    require(self.table[ident(n.value)] in self.links, "Early alias")
                add(self.table, ident(only(n.targets)), n)
                self.links.append(n)
            elif type(n) is ast.ClassDef:
                require(owner(n, self.imports) == "unittest.TestCase", "Unknown test base")
                add(self.table, n.name, n)
                names = set()
                for f in body(n):
                    require(
                        type(f) is ast.FunctionDef
                        and (f.name.startswith("test_") or f.name == "setUp")
                        and f.name not in names
                        and not f.decorator_list,
                        "Test hook",
                    )
                    clean(f, self.imports)
                    names.add(f.name)
            else:
                require(
                    type(n) is ast.FunctionDef
                    and n.name.startswith("test_")
                    and not n.decorator_list,
                    "Test module effect",
                )
                add(self.table, n.name, n)
                clean(n, self.imports)
        require(len(self.links) <= 8, "Alias limit")
        if "." in qual:
            name, member = qual.split(".")
            self.test_owner = cls = self.table[name]
            self.fn = method(cls, member)
            [self.receiver] = params(self.fn, 1)
            self.step(cls, "test-class")
            for f in body(cls):
                if f.name == "setUp":
                    require(
                        all(
                            self.imports.get(k) == v
                            for k, v in [
                                ("unittest", "unittest"),
                                ("io", "io"),
                                ("datetime", "datetime.datetime"),
                            ]
                        ),
                        "Setup imports",
                    )
                    check_setup(f, source)
                    self.step(f, "setup", provider=source.module)
        else:
            self.fn = self.table[qual]
            immediate(self.fn)
            params(self.fn, 0)
        self.local = bound_names(self.fn)
        require(not self.local & (set(self.table) | BUILTINS), "Shadowed caller")
        self.step(self.fn, "test")
        self.rows = body(self.fn)
        self.entry = self.rows[0]
        if type(self.entry) is ast.With:
            self.call = self.entry.items[0].context_expr
        elif type(self.entry) is ast.Expr:
            self.call = self.entry.value
        else:
            self.call = None

    def step(self, n, role, **facts):
        self.steps.append(location(self.path, n, role, **facts))


def forced_socket(c):
    """Infer exactly the first mocked failure. No real socket or clock result."""
    require(c.test_owner and c.imports.get("mock") == "unittest.mock", "Unknown patch")
    rows = c.rows
    if type(rows[0]) is ast.Assign:
        first = rows[0].value
        require(
            type(first) is ast.Call and ast.unparse(first.func) == "mock.MagicMock",
            "No proven first socket failure",
        )
        name = shape(rows[0], "V_sock = mock.MagicMock()")["sock"]
        shape(rows[1], "V_sock.__enter__.return_value = V_sock", sock=name)
        st = shape(rows[2], "V_sock.V_step.side_effect = X_effect", sock=name)
        event = st["step"]
        require(event in ("connect", "setsockopt"), "Unknown socket effect")
        failure = st["effect"]
        if type(failure) is ast.List:
            require(
                1 <= len(failure.elts) <= 8
                and all(type(x) is ast.Constant for x in failure.elts[1:]),
                "Eager side-effect list",
            )
            failure = failure.elts[0]
        start = 3
        if type(rows[start]) is ast.Assign:
            require(
                c.imports.get("time") == "time"
                and shape(rows[start], "V_t = time.monotonic()")["t"] != name,
                "Clock effect",
            )
            start += 1
        group = rows[start]
        require(name != c.receiver and group.items[0].optional_vars is None, "Replaced socket")
        shape(
            group.items[0].context_expr,
            "mock.patch('socket.socket',return_value=V_sock)",
            sock=name,
        )
    else:
        group = rows[0]
        event = "socket"
        failure = shape(
            group.items[0].context_expr, "mock.patch('socket.socket',side_effect=X_effect)"
        )["effect"]
    require(
        ident(failure.func) in ("OSError", "TimeoutError", "ConnectionRefusedError")
        and not failure.keywords
        and len(failure.args) <= 2
        and all(type(literal(x)) in (str, int) for x in failure.args),
        "Unproven OSError",
    )
    require(type(group) is ast.With and len(group.items) <= 2, "Context effects")
    for item in group.items:
        if item.optional_vars:
            require(ident(item.optional_vars) != c.receiver, "Replaced test instance")
    if len(group.items) == 2:
        info = shape(group.items[1].context_expr, "V_self.assertRaises(V_exc)", self=c.receiver)
        require(
            info["exc"] in ("OSError", "TimeoutError", "ConnectionRefusedError"), "Exception setup"
        )
    call = only(group.body)
    require(type(call) is ast.Expr and type(call.value) is ast.Call, "Unknown protected call")
    c.step(group, "patch", failure=event, exception=failure.func.id, origin=span(failure))
    c.call = call.value
    return event


def socket_handler(c, fn, event):
    s = c.source
    immediate(fn)
    require(
        s.imports.get("time") == "time" and s.imports.get("socket") == "socket",
        "Missing framework import",
    )
    ip, port, timeout, interval = params(fn, 4, 2)
    vals = [literal(v) for v in bind(fn, c.call)]
    require(
        type(vals[0]) is str
        and type(vals[1]) is int
        and all(type(v) in (int, float) and 0 < v <= 3600 for v in vals[2:]),
        "Interval or timeout",
    )
    check, deadline, loop = body(fn)
    shape(check.test, "V_i <= 0", i=interval)
    require(
        type(check) is ast.If
        and not check.orelse
        and type(loop) is ast.While
        and literal(loop.test) is True,
        "Iteration not proven",
    )
    end = shape(deadline, "V_d = time.monotonic() + V_t", t=timeout)["d"]
    attempt = only(loop.body)
    require(
        type(attempt) is ast.Try and not attempt.finalbody and not attempt.orelse,
        "Exception routing",
    )
    context, stop = attempt.body
    require(type(context) is ast.With and type(stop) is ast.Return, "Socket prefix")
    item = only(context.items)
    shape(item.context_expr, "socket.socket(socket.AF_INET,socket.SOCK_STREAM)")
    sock = ident(item.optional_vars)
    option, remaining, limit, connect = context.body
    shape(option, "V_s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)", s=sock)
    left = shape(remaining, "V_r = V_end - time.monotonic()", end=end)["r"]
    shape(limit, "V_s.settimeout(max(V_r,0.001))", s=sock, r=left)
    shape(connect, "V_s.connect((V_ip,V_port))", s=sock, ip=ip, port=port)
    except_block = only(attempt.handlers)
    require(ident(except_block.type) == "OSError" and not except_block.name, "Unsupported handler")
    call = except_block.body[0]
    match = shape(call, "V_emit(X_msg)")
    require(
        len({ip, port, timeout, interval, sock, left, end}) == 7
        and not {ip, port, timeout, interval, sock, left, end} & (s.table.keys() | BUILTINS),
        "Rebound local",
    )
    require(
        type(match["msg"]) is ast.JoinedStr
        and all(
            type(v) is ast.Constant
            or type(v) is ast.FormattedValue
            and not v.format_spec
            and type(v.value) is ast.Tuple
            and [ident(x) for x in v.value.elts] == [ip, port]
            for v in match["msg"].values
        ),
        "Unproven failure message",
    )
    failed = {"socket": item.context_expr, "setsockopt": option, "connect": connect}[event]
    return match["emit"], [
        location(s.path, check, "interval", value=vals[-1]),
        location(s.path, failed, "first-failure", action=event),
        location(s.path, call, "caught", exception="OSError"),
    ]


def certificate(route, name, threshold, emitted, handler, keys, op, tail):
    s = route.s
    return dict(
        identity=s.identity,
        test=route.c.sid,
        target=s.target,
        kind=s.kind,
        definition=span(s.fn),
        receiver=name,
        level=threshold,
        emitted=emitted,
        handler_level=handler,
        assumptions=route.assumptions,
        fields=keys,
        operation=span(op),
        steps=route.steps + tail + [location(s.path, op, "operation")],
    )


def report(ids, claims):
    return dict(version=VERSION, claims=claims, unsupported=sorted(set(ids) - claims.keys()))

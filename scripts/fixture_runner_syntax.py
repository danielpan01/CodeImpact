"""Closed source vocabulary for a conditional, single-module pytest runner proof."""

import ast
import re
import sys
import tomllib
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import body, only, span
from scripts.horizon_scope import bound_names
from scripts.logging_syntax import ident, inventory, literal, location, shape
from scripts.meridian_ownership import startup

VERSION = "fixture-runner-v1"
BUILTIN = {"request", "tmp_path", "monkeypatch", "capsys"}
STANDARD = {"shlex", "shutil", "sys", "subprocess", "argparse", "textwrap", "pytest"}
FROM = {
    "pathlib": {"Path"},
    "dataclasses": {"dataclass", "field"},
    "getopt": {"getopt", "GetoptError"},
    "collections.abc": {"Sequence"},
}
PROTECTED = set(
    (
        "str int list len Exception ValueError SystemExit __name__ pytestmark "
        "setUpModule tearDownModule setup_module teardown_module"
    ).split()
)
ASSUMPTIONS = [
    "Ordinary isolated Python 3.12 POSIX imports with captured package roots and stdlib.",
    "pytest 8 default discovery, built-in fixtures, non-strict markers, no external plugins.",
    "Usable cwd, fresh canonical tmp_path, successful chdir and mkdir, no filesystem races.",
    "Ordinary argv and parser initialization. Proof ends at Path construction.",
]
SEGMENT = re.compile(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,63}")
WORD = re.compile(r"[-a-zA-Z0-9_./]+(?: [-a-zA-Z0-9_./]+)*")
TEMP = "@tmp"
AMBIENT = "@cwd"


def distinct(names):
    require(len(names) == len(set(names)), "Competing names")


def parameters(fn, *, forwarding=False):
    require(type(fn) is ast.FunctionDef and not fn.type_params, "Ordinary function required")
    a = fn.args
    require(not (a.posonlyargs or a.kwonlyargs or a.defaults or a.kw_defaults), "Dynamic signature")
    names = [p.arg for p in a.args]
    if a.vararg or a.kwarg:
        require(forwarding and not names and a.vararg and a.kwarg, "Incomplete forwarding")
    require(len(names) <= 8, "Parameter limit")
    return names


def validate(raw, tree):
    require(raw.isascii(), "Unverified normalized names")
    startup(tree)
    nodes = list(ast.walk(tree))
    require(len(nodes) <= 6000, "Syntax limit")
    require(
        not any(
            isinstance(
                n,
                (
                    ast.Global,
                    ast.Nonlocal,
                    ast.NamedExpr,
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Await,
                    ast.AsyncFunctionDef,
                    ast.AsyncFor,
                    ast.AsyncWith,
                    ast.Delete,
                    ast.Match,
                    ast.TypeAlias,
                ),
            )
            for n in nodes
        ),
        "Unsupported scope",
    )


def imports(tree, provider=None):
    names = set()
    imported = None
    definitions = {}
    future = False
    for i, n in enumerate(body(tree)):
        if type(n) in (ast.ClassDef, ast.FunctionDef):
            require(
                n.name not in names | PROTECTED
                and not n.name.startswith(("pytest_", "setup_", "teardown_", "__"))
                and not n.type_params,
                "Competing definition",
            )
            definitions[n.name] = n
            names.add(n.name)
        elif type(n) is ast.If and provider is None and i == len(body(tree)) - 1:
            shape(n, "if __name__ == '__main__':\n raise SystemExit(V_entry())")
        else:
            require(
                not definitions and type(n) in (ast.Import, ast.ImportFrom), "Unresolved startup"
            )
            for a in n.names:
                key = a.asname or a.name
                require(
                    key not in names | PROTECTED
                    and not key.startswith(("pytest_", "setup_", "teardown_", "__")),
                    "Shadowed import",
                )
                names.add(key)
                if type(n) is ast.Import:
                    require(not a.asname and a.name in STANDARD, "Unknown import")
                elif n.module == "__future__":
                    shape(n, "from __future__ import annotations")
                    require(i == 0, "Late future")
                    future = True
                elif provider and n.module == provider[0]:
                    require(
                        not n.level and a.name == provider[1] and imported is None, "Wrong export"
                    )
                    imported = (key, n)
                else:
                    require(
                        not a.asname and not n.level and a.name in FROM[n.module],
                        "Unsupported import binding",
                    )
    if not future:
        require(
            not any(
                isinstance(n, ast.AnnAssign)
                or getattr(n, "annotation", None)
                or getattr(n, "returns", None)
                for n in ast.walk(tree)
            ),
            "Eager annotations",
        )
    for fn in definitions.values():
        require(
            not bound_names(fn).intersection(
                names | PROTECTED if not provider else (names - set(definitions)) | PROTECTED
            ),
            "Shadowed global",
        )
    return names - set(definitions), definitions, imported


def record(cls):
    shape(only(cls.decorator_list), "dataclass")
    require(
        not cls.bases and not cls.keywords and not cls.name.startswith("Test"), "Record hierarchy"
    )
    keys = []
    for row in body(cls):
        require(type(row) is ast.AnnAssign and row.simple, "Record field")
        k = ident(row.target)
        require(not k.startswith("_") and k not in PROTECTED | {"Path", "field"}, "Record binding")
        keys.append(k)
        if isinstance(row.value, ast.Call):
            arg = shape(row.value, "field(default_factory=X_factory)")["factory"]
            require(ast.unparse(arg) in ("list", "Path.cwd"), "Unsafe factory")
        else:
            literal(row.value)
        require(
            ast.unparse(row.annotation) in ("int", "str", "list[str]", "Path"), "Record annotation"
        )
    distinct(keys)
    return keys


class Source:
    def __init__(self, pair, change, side, key, extra, revision):
        self.side = side
        files = getattr(pair, side).files
        require(len(files) <= 16 and sum(map(len, files.values())) <= 100000, "Snapshot limit")
        trees = inventory(files, extra, revision)
        for module, tree in trees.items():
            validate(files[module], tree)
        self.identity = canonical_hash([VERSION, side, files, extra, revision])
        self.target = change["symbol"]
        path, owner = self.target.split("::")
        outer, inner = owner.split(".")
        self.path = path
        require(
            path == change["path"] and change["status"] == "modified" and not is_test_file(path),
            "Not a production modification",
        )
        self.check = only(p for p in files if is_test_file(p))
        test = PurePosixPath(self.check)
        require(test.name.startswith("test_") and len(test.parts) <= 2, "Test discovery")
        allowed = {path, self.check}
        if len(test.parts) == 2:
            init = str(test.parent / "__init__.py")
            if init in files:
                require(not trees[init].body, "Test startup")
                allowed.add(init)
        parts = PurePosixPath(path).parts
        self.exports = []
        if len(parts) == 1:
            package = PurePosixPath(path).stem
            require(not extra, "Unmodeled configuration")
        else:
            root, package, leaf = parts
            require(
                root == "src"
                and extra.keys() == {"pyproject.toml"}
                and leaf not in ("__init__.py", "__main__.py"),
                "Package layout",
            )
            metadata = tomllib.loads(extra["pyproject.toml"])
            require(metadata.keys() <= {"build-system", "tool"}, "Unmodeled project hooks")
            config = metadata["tool"]
            require(
                config.keys() <= {"poetry", "coverage", "black", "isort"}
                and config["poetry"]["packages"] == [{"include": package, "from": root}]
                and "plugins" not in config["poetry"],
                "Unknown runner settings",
            )
            init = f"{root}/{package}/__init__.py"
            allowed.update([init, f"{root}/{package}/__main__.py"])
            rows = body(trees[init])
            shape(rows[0], "from .V_leaf import V_public", leaf=leaf[:-3], public=outer)
            if len(rows) > 1:
                require(
                    literal(shape(only(rows[1:]), "__all__=[X_name]")["name"]) == outer,
                    "Ambiguous export",
                )
            self.exports = [location(init, rows[0], "export", package=package, root=root)]
        require(
            package.isidentifier()
            and package not in {"__init__", "__main__"}
            and package not in sys.stdlib_module_names | {"pytest"}
            and test.parts[0] not in sys.stdlib_module_names | {package, "pytest"}
            and files.keys() <= allowed,
            "Competing source or registration",
        )
        self.modules, defs, _ = imports(trees[path])
        self.entry = defs.pop(outer)
        self.helpers = defs
        self.local = only(
            n for n in body(self.entry) if type(n) is ast.FunctionDef and n.name == inner
        )
        require(
            change[key] == dict(line=self.local.lineno, end_line=self.local.end_lineno),
            "Detached definition",
        )
        self.names, decl, binding = imports(trees[self.check], (package, outer))
        self.alias, self.import_node = binding
        require(
            "pytest" in self.names
            and self.alias not in BUILTIN | STANDARD | {"Path", "field", "dataclass"}
            and not self.alias.startswith("test"),
            "Missing pytest or shadowed import",
        )
        self.records = {}
        self.fixtures = {}
        self.tests = {}
        for name, fn in decl.items():
            require(
                name not in BUILTIN | STANDARD | {"Path", "field", "dataclass"}, "Competing fixture"
            )
            if type(fn) is ast.ClassDef:
                require({"dataclass", "field", "Path"} <= self.names, "Missing record dependency")
                self.records[name] = (fn, record(fn))
                continue
            parameters(fn)
            if name.startswith("test_"):
                if fn.decorator_list:
                    mark = shape(only(fn.decorator_list), "pytest.mark.V_key.with_args(X_value)")
                    require(
                        mark["key"]
                        not in {
                            "parametrize",
                            "usefixtures",
                            "skip",
                            "skipif",
                            "xfail",
                            "filterwarnings",
                            "tryfirst",
                            "trylast",
                        }
                        and not mark["key"].startswith("_")
                        and mark["key"] not in {"pytestmark", "markers", "mark"}
                        and type(mark["value"]) is ast.Lambda
                        and not mark["value"].args.defaults
                        and not mark["value"].args.kwonlyargs,
                        "Dynamic registration",
                    )
                self.tests[self.check + "::" + name] = fn
            else:
                shape(only(fn.decorator_list), "pytest.fixture")
                self.fixtures[name] = fn


def string(n):
    value = literal(n)
    require(type(value) is str and len(value) <= 256 and WORD.fullmatch(value), "Unknown word")
    return value


def words(values):
    require(
        len(values) <= 32 and all(type(x) is str and len(x) <= 256 for x in values),
        "Argument limit",
    )
    return values


def report(ids, claims):
    return dict(version=VERSION, claims=claims, unsupported=sorted(set(ids) - claims.keys()))


class Fixture:
    """Declarations only. Resolution, delivery and guard decisions belong to the passes."""

    def __init__(self, s, fn):
        self.fn = fn
        self.deps = parameters(fn)
        rows = body(fn)
        self.end = rows[-1]
        require(type(self.end) is ast.Return, "No fixture return")
        if len(rows) == 1:
            self.kind = "list"
            require(type(self.end.value) is ast.List, "No literal command")
        elif type(rows[0]) is ast.Expr:
            self.kind = "cwd"
            shape(rows, "monkeypatch.chdir(tmp_path)\nreturn tmp_path")
            require({"tmp_path", "monkeypatch"} <= set(self.deps), "Unbound temporary directory")
        elif len(rows) in (3, 5) and type(rows[0]) is ast.FunctionDef:
            self.kind = "lookup"
            self.inner = rows[0]
            self.patch = rows[-2]
            name = self.inner.name
            require(
                "shutil" in s.names
                and "monkeypatch" in self.deps
                and not self.inner.decorator_list,
                "Unbound patch",
            )
            shape(body(self.inner), "return V_word", word=only(parameters(self.inner)))
            shape(rows[-2:], "monkeypatch.setattr(shutil,'which',V_fn)\nreturn V_fn", fn=name)
            self.marker = None
            if len(rows) == 5:
                h = shape(
                    rows[1:3],
                    """V_mark = request.node.get_closest_marker(X_key)
if V_mark is not None:
    V_fn = V_mark.args[0]""",
                    fn=name,
                )
                self.marker = literal(h["key"])
                require("request" in self.deps and type(self.marker) is str, "Unknown marker")
                distinct([*self.deps, name, h["mark"]])
        else:
            self.kind = "runner"
            self.inner = rows[-2]
            self.args = parameters(self.inner, forwarding=True)
            require(not self.inner.decorator_list and len(rows) <= 3, "Unverified closure")
            self.capture = s.alias
            if len(rows) == 3:
                self.capture = shape(rows[0], "V_alias = V_entry", entry=s.alias)["alias"]
            distinct([*self.deps, self.inner.name, self.capture])
            require(
                self.capture not in bound_names(self.inner)
                and not set(self.deps) & bound_names(self.inner),
                "Shadowed capture",
            )
            shape(self.end, "return V_fn", fn=self.inner.name)
            self.prefix = body(self.inner)
            self.setup = None
            if type(self.prefix[0]) is ast.Return:
                self.delivery = self.prefix[0].value
            else:
                ctor, callback, patch, write = self.prefix[:4]
                h = shape(ctor, "V_obj = V_type()")
                record_node, fields = s.records[h["type"]]
                require(
                    "monkeypatch" in self.deps
                    and "subprocess" in s.names
                    and type(callback) is ast.FunctionDef
                    and not callback.decorator_list
                    and not callback.type_params
                    and not callback.args.defaults
                    and not any(callback.args.kw_defaults),
                    "Unverified callback setup",
                )
                shape(patch, "monkeypatch.setattr(subprocess,'run',V_cb)", cb=callback.name)
                h = shape(write, "V_obj.V_field = X_call", **h)
                require(
                    h["field"] in fields and h["type"] not in bound_names(fn),
                    "Unverified result type",
                )
                distinct(
                    [
                        h["obj"],
                        callback.name,
                        *[a.arg for a in ast.walk(self.inner.args) if type(a) is ast.arg],
                    ]
                )
                self.setup = [record_node, ctor, callback, patch]
                self.delivery = h["call"]
            require(
                type(self.delivery) is ast.Call and ident(self.delivery.func) == self.capture,
                "Unverified delivery",
            )
        if hasattr(self, "inner"):
            require(self.inner.name not in self.deps, "Closure replacement")


def testimony(s, sid, program, fixtures, caller, events, argv, token):
    """Canonical encoding. All decisions, arguments and selected sites come from the pass."""
    return dict(
        identity=s.identity,
        test=sid,
        target=s.target,
        fixture=caller,
        argv=argv,
        token=token,
        revision=s.side,
        assumptions=list(ASSUMPTIONS),
        operation=span(program.operation),
        construction=span(program.construction),
        steps=[
            *s.exports,
            location(s.check, s.import_node, "import", binding=s.alias),
            location(s.check, s.tests[sid], "test", requests=parameters(s.tests[sid])),
            *[site for name in sorted(fixtures) for site in fixtures[name]],
            *events,
        ],
    )


def registration(s, f):
    return [
        location(s.check, only(f.fn.decorator_list), "registration", name=f.fn.name),
        location(s.check, f.fn, "fixture", dependencies=f.deps),
    ]


def setup_sites(s, f):
    sites = []
    if f.setup:
        for node, role in zip(
            f.setup, ("record", "initialize", "callback", "patch-run"), strict=True
        ):
            sites.append(location(s.check, node, role))
    return sites


def guard_sites(s, p, mode, directory, token, parts, default):
    """Stable sites for the closed option grammar, ending at the first Path call."""

    def at(n, role, **facts):
        return location(s.path, n, role, **facts)

    sites = [at(s.entry, "entry", parameter=p.arg), at(p.default, "argv", patched=default)]
    if p.parser:
        sites.extend([at(p.create, "build-help"), at(p.parser, "parser")])
    sites.extend(
        [
            at(p.options, "getopt", mode=mode),
            at(p.loop, "options", help=False),
            at(p.present, "nonempty"),
            at(p.unpack, "unpack"),
            at(p.split, "split", words=parts),
            at(p.extend, "extend"),
        ]
    )
    if mode in ("directory", "level"):
        option = p.loop.body[0].orelse[0].orelse[0]
        if mode == "level":
            option = option.orelse[0]
        # The selected arm consists of a conflict check and a guarded conversion.
        sites.extend([at(option.body[0], "compatible"), at(option.body[1].body[0], "convert")])
    if p.level:
        sites.append(at(p.level, "level-guard", satisfied=True))
    sites.extend(
        [
            at(p.directory, "directory", value=directory),
            at(p.exists, "is-directory"),
            at(p.lookup, "lookup", value=token),
            at(p.found, "found"),
            at(s.local, "helper", name=s.local.name),
            at(p.iteration, "first", value=token),
            at(p.call, "call", argument=token),
            at(p.operation, "operation"),
            at(p.construction, "construction", argument=token),
        ]
    )
    return sites

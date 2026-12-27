"""Independent startup and lexical prerequisites for the external driver slices.

These guards only reject candidate paths. They do not establish activation or
operation reach, both of which still require the separate per-driver walk.
"""

import ast
import re
import sys
import tomllib
from pathlib import PurePosixPath

from codeimpact.partial_bindings import audit
from scripts.atlas_core import body, check, name, only
from scripts.atlas_plugin_scope import _startup
from scripts.lifecycle_ir import valid_name
from scripts.safeconfig_policy import ORDER, _sections
from scripts.safeproof_flow import mangled

# Names supplied by each explicit runtime contract. A package root alone
# never authorizes an arbitrary import from the package.
FIELDS = frozenset(
    """
__future__.absolute_import __future__.print_function __future__.unicode_literals
collections.OrderedDict copy dataclasses datetime.date datetime.datetime datetime.time
datetime.timedelta decimal.Decimal django django.conf.settings
django.core.exceptions.NON_FIELD_ERRORS
django.core.exceptions.ValidationError django.test.SimpleTestCase django.test.utils enum
itertools rest_enumfield.EnumField rest_framework.exceptions.ValidationError rest_framework.fields
rest_framework.serializers rest_framework.serializers.ValidationError
rest_framework.settings.api_settings
typing.Dict typing.List
""".split()
)
SESSION = frozenset(
    """
__future__.annotations calendar.timegm datetime.datetime datetime.timedelta datetime.timezone
enum.Enum feedparser itertools logging math os re requests shutil tempfile time typing.Dict
typing.Generator typing.List typing.Optional unittest urllib.parse.urlencode urllib.parse.urlparse
urllib.request.urlretrieve warnings
""".split()
)
APP = frozenset(
    """
collections.OrderedDict copy flask.Flask flask.Request flask.Response flask.jsonify flask.request
flask.views.MethodView jinja2.Template json jsonschema_rs os pytest typing unittest xmltodict yaml
""".split()
)
EXTERNAL = {s.partition(".")[0] for s in FIELDS | SESSION | APP}
BUILTINS = frozenset(
    """
str bool int float bytes dict list tuple property super object classmethod staticmethod self
getattr hasattr issubclass isinstance open type TypeError Exception DeprecationWarning iter next
__builtins__ __path__ __spec__ __classcell__ __dict__ __slots__ __module__ __debug__ __test__
""".split()
)
METADATA = {"__version__", "__author__", "__author_email__", "__description__"}


def _configuration(rev, kind):
    # The isolated driver overrides the one recognized project profile. This is
    # not permission to accept arbitrary options in normal pytest discovery.
    for path, text in rev.extra.items():
        if PurePosixPath(path).name not in ORDER:
            continue
        check(
            len(text) <= 16384 and re.fullmatch(r"[ -~\t\n]*", text.replace("\r\n", "\n")),
            "Unsupported runner configuration",
        )
        if path == "pyproject.toml":
            cfg = tomllib.loads(text)
            tools = cfg.get("tool", {})
            check(
                cfg.keys() <= {"tool", "build-system"}
                and tools.keys() <= {"black", "poetry"}
                and "plugins" not in tools.get("poetry", {}),
                "Competing tool or registration",
            )
            continue
        sections = _sections(text)
        if path == "tox.ini" and kind == "framework":
            # The explicit unittest driver does not use tox. A pytest
            # section would introduce a second competing startup profile.
            check(
                all(
                    key == "tox" or re.fullmatch(r"testenv(:[a-zA-Z0-9-]+)?", key)
                    for key in sections
                ),
                "Competing runner section",
            )
            continue
        if path == "pytest.ini" and kind == "registration":
            words = sections["pytest"]["addopts"]["value"]
            check(
                sections.keys() == {"pytest"}
                and sections["pytest"].keys() == {"addopts"}
                and words[:2] == ["--strict", "-vvl"]
                and re.fullmatch(r"--cov=[a-zA-Z_]\w*", words[2])
                and words[3:] == ["--cov-report=term-missing", "--cov-fail-under=85"],
                "Unverified application runner override",
            )
            continue
        check(
            path == "setup.cfg"
            and sections.keys()
            <= {"metadata", "tool:pytest", "bdist_wheel", "flake8", "yapf", "pycodestyle"},
            "Competing runner or configuration",
        )
        expected = (
            {"addopts": ["--verbose"], "log_cli": ["True"], "log_cli_level": ["DEBUG"]}
            if kind == "generator"
            else {"addopts": ["--tb", "native", "-r", "sfxX"]}
        )
        check(
            all(expected.get(k) == v["value"] for k, v in sections.get("tool:pytest", {}).items()),
            "Unsupported test options",
        )


def _tree(rev, path):
    tree = rev.tree(path)
    # The syntax owner evicts this entry with the immutable tree. This proves
    # scope syntax only. Bindings, runner and all invocation checks still run.
    if rev.startup.get(tree) != path:
        _startup(tree)
        rev.startup[tree] = path
    return tree


def _prefix(rev, path, allowed, *, local=()):
    rows = body(_tree(rev, path))
    bindings = {}
    local = set(local)
    future = True
    for i, n in enumerate(rows):
        if not isinstance(n, (ast.Import, ast.ImportFrom)):
            return bindings, rows[i:]
        from_module = isinstance(n, ast.ImportFrom)
        if from_module and n.module == "__future__":
            check(
                future and not n.level and not any(item.asname for item in n.names),
                "Misplaced future directive",
            )
        else:
            future = False
        for item in n.names:
            key = item.asname or item.name
            origin = ("." * n.level + (n.module or "") + "." if from_module else "") + item.name
            check(
                key not in bindings
                and key not in BUILTINS
                and (not key.startswith("__") or key in METADATA)
                and (origin in allowed or origin in local),
                "Unavailable import or shadowed identity",
            )
            if not from_module:
                check(
                    "." not in origin or origin == "django.test.utils" and not item.asname,
                    "Ambiguous direct import",
                )
            bindings[key] = origin
    return bindings, []


def _locals(fn, required):
    scope = audit(fn.body, local=True)
    check(
        not scope.wildcard and not scope.counts.keys() & required, "Earlier read of a local binding"
    )


def _class_members(cls, *, allowed=()):
    keys = set()
    for row in body(cls):
        if isinstance(row, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            key = row.name
        elif isinstance(row, ast.AnnAssign):
            key = name(row.target)
        elif isinstance(row, ast.Assign):
            key = name(only(row.targets))
        elif (
            isinstance(row, ast.Pass)
            or isinstance(row, ast.Expr)
            and isinstance(row.value, ast.Constant)
        ):
            continue
        else:
            check(False, "Active class body")
        key = mangled(cls, key)
        check(
            key not in keys
            and key not in BUILTINS
            and (not key.startswith("__") or key in allowed),
            "Competing class binding or protocol",
        )
        keys.add(key)
    return keys


def _passive_imports(rev, path):
    """Check one-hop relative utility and metadata modules under the package root."""
    tree = rev.tree(path)
    exposed = set()
    for stmt in tree.body:
        if not isinstance(stmt, ast.ImportFrom) or not stmt.level:
            continue
        check(
            stmt.level == 1 and stmt.module and valid_name(stmt.module),
            "Unsupported utility import",
        )
        location = path.partition("/")[0] + "/" + stmt.module + ".py"
        check(location != path, "Circular provider")
        env, items = _prefix(rev, location, FIELDS)
        seen = set(env)
        for node in items:
            if isinstance(node, ast.FunctionDef):
                key = node.name
                check(
                    not (
                        node.decorator_list
                        or node.returns
                        or node.type_params
                        or node.args.defaults
                        or any(node.args.kw_defaults)
                        or any(x.annotation for x in ast.walk(node.args) if isinstance(x, ast.arg))
                    ),
                    "Active utility definition",
                )
            else:
                key = name(only(node.targets))
                check(
                    isinstance(node, ast.Assign)
                    and key in METADATA
                    and isinstance(node.value, ast.Constant)
                    and type(node.value.value) is str,
                    "Active package metadata",
                )
            check(key not in seen and key not in BUILTINS, "Rebound utility")
            seen.add(key)
        for item in stmt.names:
            check(item.name in seen - env.keys(), "Missing utility binding")
            exposed.add("." + stmt.module + "." + item.name)
    return exposed


def _field_table(stmt, imports):
    check(isinstance(stmt.value, ast.Dict), "Unverified field table")
    keys = {
        "int",
        "str",
        "datetime.date",
        "datetime.datetime",
        "datetime.time",
        "datetime.timedelta",
        "decimal.Decimal",
        "enum.Enum",
    }
    factory = {
        "rest_framework.fields." + s + "Field"
        for s in ("Integer", "Char", "Date", "DateTime", "Decimal", "Time", "Duration")
    }
    factory.add("rest_enumfield.EnumField")

    def resolve(node):
        if isinstance(node, ast.Attribute):
            return imports[name(node.value)] + "." + node.attr
        return imports.get(name(node), node.id)

    found = set()
    for k, v in zip(stmt.value.keys, stmt.value.values, strict=True):
        identity = resolve(k)
        check(identity in keys - found and resolve(v) in factory, "Unknown field mapping")
        found.add(identity)


def _fields(rev, test, path, sid, target):
    root = path.partition("/")[0] + "/__init__.py"
    _, items = _prefix(rev, root, FIELDS, local=_passive_imports(rev, root))
    check(not items, "Active provider package")
    imports, classes = _prefix(rev, path, FIELDS, local=_passive_imports(rev, path))
    cls = only(classes)
    names = _class_members(cls, allowed={"__init__"})
    check(
        "serializer_field_mapping" in names and "_declared_fields" not in names,
        "Competing field table or provider",
    )
    for n in body(cls):
        if isinstance(n, ast.Assign):
            _field_table(n, imports)
            continue
        check(
            isinstance(n, ast.FunctionDef)
            and not any(a.annotation for a in ast.walk(n.args) if isinstance(a, ast.arg)),
            "Unverified method annotation",
        )
        if n.name == "get_fields":
            check(isinstance(body(n)[3], ast.If), "Depth guard is not a single branch")
        if n.name in {
            "model",
            "get_fields",
            "get_field_names",
            "get_default_field_names",
            "__init__",
        }:
            _locals(
                n,
                {
                    "list",
                    "tuple",
                    "getattr",
                    "hasattr",
                    "super",
                    "copy",
                    "da",
                    "isinstance",
                    "serializers",
                },
            )
    test_root = test.partition("/")[0] + "/__init__.py"
    _prefix(rev, test_root, FIELDS)
    test_imports, defs = _prefix(
        rev, test, FIELDS, local={target.split("::")[0][:-3].replace("/", ".") + "." + cls.name}
    )
    names = set(test_imports)
    for n in defs:
        check(
            isinstance(n, ast.ClassDef) and n.name not in names | BUILTINS,
            "Conflicting test namespace",
        )
        names.add(n.name)
        keys = _class_members(n)
        if n.bases and ast.unparse(only(n.bases)) == "enum.Enum":
            check(
                "mro" not in keys and all(not k.startswith("_") for k in keys),
                "Invalid enum member",
            )
    current = rev.node(sid)
    _locals(current, names | {"TypeError"})
    local = body(current)[0]
    _class_members(local)
    for item in body(local):
        if isinstance(item, ast.ClassDef):
            keys = _class_members(item)
            check(not keys & (names - test_imports.keys()), "Ambiguous metadata binding")


def _defaults(fn, known, enums):
    for arg in (*fn.args.defaults, *fn.args.kw_defaults):
        if (
            arg is None
            or isinstance(arg, ast.Constant)
            or isinstance(arg, ast.List)
            and not arg.elts
        ):
            continue
        if isinstance(arg, ast.Name):
            check(arg.id == "_DEFAULT_TIME" and arg.id in known, "Unresolved default")
        else:
            check(
                isinstance(arg, ast.Attribute) and arg.attr in enums[name(arg.value)],
                "Active or unresolved default",
            )


def _inert_class(cls, known, enums, exceptions, depth=0):
    check(
        depth < 3 and not (cls.keywords or cls.type_params or cls.decorator_list),
        "Unverified generator class",
    )
    base = name(only(cls.bases))
    # An earlier binding might be a constant, a logger, or a sealed enum.
    # Only a verified exception hierarchy is extensible in this slice.
    check(base in exceptions or base in {"object", "Enum"}, "Unverified base")
    if base in exceptions and not depth:
        exceptions.add(cls.name)
    names = _class_members(cls, allowed={"__init__", "__eq__", "__str__", "__repr__"})
    if base == "Enum":
        check(
            not depth and "mro" not in names and all(not k.startswith("_") for k in names),
            "Invalid enumeration",
        )
        enums[cls.name] = names
    for n in body(cls):
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        if base == "Enum":
            check(
                isinstance(n, ast.Assign)
                and isinstance(n.value, ast.Constant)
                and isinstance(n.value.value, str)
                and n.value.value.encode("utf-8"),
                "Unsupported enumeration value",
            )
        elif isinstance(n, ast.ClassDef):
            check(n.name not in known, "Overlapping nested class")
            _inert_class(n, known, enums, exceptions, depth + 1)
        elif isinstance(n, ast.FunctionDef):
            check(not n.decorator_list and not n.type_params, "Unknown method decorator")
            _defaults(n, known - names, {k: v for k, v in enums.items() if k not in names})
        elif isinstance(n, ast.AnnAssign):
            check(n.value is None and n.simple, "Executable class annotation")
        else:
            check(
                isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant),
                "Dynamic class constant",
            )


def _session(rev, test, path, sid, target):
    root = path.partition("/")[0]
    aliases, tests = _prefix(
        rev,
        test,
        {"os", "shutil", "tempfile", "unittest"},
        local={root}
        | {
            root + "." + PurePosixPath(p).stem
            for p in rev.files
            if p.startswith(root + "/") and not p.endswith("__init__.py")
        },
    )
    cls = only(tests)
    members = _class_members(cls)
    check(
        all(k.startswith("test") or k in {"setUpClass", "setUp", "tearDown"} for k in members),
        "Custom unittest lifecycle",
    )
    setup = rev.node(sid.rpartition(".")[0] + ".setUpClass")
    _locals(setup, set(aliases) | {"next", "classmethod"})
    for value in aliases.values():
        if value.startswith(root + "."):
            facade = root + "/" + value.partition(".")[2] + ".py"
            warn = body(_tree(rev, facade))[-1]
            check(
                isinstance(warn, ast.Expr) and isinstance(only(warn.value.args).value, str),
                "Invalid compatibility warning",
            )
    imports, rows = _prefix(rev, path, SESSION)
    check(
        imports.get("datetime") == "datetime.datetime"
        and imports.get("annotations") == "__future__.annotations",
        "Unverified bootstrap imports",
    )
    enums = {}
    exceptions = {"Exception"}
    known = {"logger", "_DEFAULT_TIME"}
    for n in rows[2:]:
        check(n.name not in known | imports.keys() | BUILTINS, "Rebound class or module")
        if isinstance(n, ast.ClassDef):
            _inert_class(n, known, enums, exceptions)
        else:
            check(
                isinstance(n, ast.FunctionDef) and not n.decorator_list,
                "Unverified module execution",
            )
            _defaults(n, known, enums)
        known.add(n.name)
    active = known | imports.keys() | {"iter", "DeprecationWarning", "self"}
    roles = {target.partition("::")[2].partition(".")[0]} | {
        n.func.attr
        for n in ast.walk(body(setup)[0])
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id in aliases
    }
    for c in rows[2:]:
        if isinstance(c, ast.ClassDef) and c.name in roles:
            for fn in body(c):
                if isinstance(fn, ast.FunctionDef):
                    _locals(fn, active)
                    check(
                        not any(
                            isinstance(v, (ast.Global, ast.Nonlocal, ast.Import, ast.ImportFrom))
                            for v in ast.walk(fn)
                        ),
                        "Dynamic binding inside a request provider",
                    )


def _annotation(node, env, depth=0):
    check(depth <= 6, "Annotation depth")
    if node is None or isinstance(node, ast.Constant) and node.value is None:
        return
    if isinstance(node, ast.Name):
        check(
            node.id in {"int", "str", "bytes", "bool"}
            or env.get(node.id) in {"flask.Flask", "flask.Request", "flask.Response"},
            "Unknown eager type",
        )
        return
    if isinstance(node, ast.Attribute):
        check(
            env[name(node.value)] == "typing" and node.attr in {"Dict", "Callable", "Any"},
            "Unverified eager type",
        )
        return
    check(
        isinstance(node, ast.Subscript)
        and isinstance(node.value, ast.Attribute)
        and env[name(node.value.value)] == "typing",
        "Unsupported eager annotation",
    )
    base = node.value.attr
    args = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
    check(
        len(args)
        == {"Union": 2, "Dict": 2, "Sequence": 1, "Tuple": 2, "Generator": 3, "Optional": 1}[base],
        "Wrong annotation arity",
    )
    if base == "Tuple" and isinstance(args[1], ast.Constant) and args[1].value is Ellipsis:
        args = args[:1]
    for child in args:
        _annotation(child, env, depth + 1)


def _constants(n, *, key=False):
    if isinstance(n, ast.Constant):
        return
    if isinstance(n, ast.Tuple):
        for value in n.elts:
            _constants(value, key=key)
        return
    check(not key and isinstance(n, (ast.Set, ast.Dict)), "Invalid class literal")
    if isinstance(n, ast.Dict):
        for k, v in zip(n.keys, n.values, strict=True):
            _constants(k, key=True)
            _constants(v)
    else:
        for v in n.elts:
            _constants(v, key=True)


def _extension(cls, env):
    keys = _class_members(cls, allowed={"__init__"})
    check(
        not keys & {"typing", "Flask", "os", "getattr", "property", "staticmethod"},
        "Earlier class binding shadows a header",
    )
    for n in body(cls):
        if isinstance(n, ast.Assign):
            if isinstance(n.value, ast.JoinedStr):
                check(
                    isinstance(n.value.values[0], ast.FormattedValue)
                    and n.value.values[0].conversion == -1,
                    "Computed path conversion",
                )
            else:
                _constants(n.value)
            continue
        check(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)), "Active extension body")
        for arg in ast.walk(n.args):
            if isinstance(arg, ast.arg):
                _annotation(arg.annotation, env)
        _annotation(n.returns, env)


def _siblings(rev, aliases, target_app, path):
    # The scenario starts with earlier sibling examples already imported.
    # Reject visible contradictions to that assumption. Do not claim a proof
    # of their arbitrary external initialization from a list of imports.
    app_module = target_app[:-3].replace("/", ".")
    for origin in aliases:
        if origin in {"os", "unittest"}:
            continue
        if origin == app_module:
            break
        sibling = origin.replace(".", "/") + ".py"
        for n in body(_tree(rev, sibling)):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                check(
                    not isinstance(n, ast.ImportFrom)
                    or (
                        not n.level
                        and n.module != app_module.split(".")[0]
                        and n.module != path[:-3].replace("/", ".")
                    ),
                    "Premature application import",
                )
                check(
                    all(a.name != app_module and a.name != "*" for a in n.names),
                    "Competing example dependency",
                )
            elif isinstance(n, ast.If):
                check(
                    ast.unparse(n.test) == "__name__ == '__main__'" and not n.orelse,
                    "Conditional sibling effect",
                )
            elif isinstance(n, ast.Expr):
                check(
                    isinstance(n.value, ast.Call)
                    and isinstance(n.value.func, ast.Attribute)
                    and n.value.func.attr in {"init_app", "add_route"},
                    "Active sibling initializer",
                )
            elif isinstance(n, ast.Assign):
                check(
                    isinstance(only(n.targets), ast.Name)
                    and isinstance(n.value, ast.Call)
                    and isinstance(n.value.func, ast.Name)
                    and not n.value.args
                    and not n.value.keywords,
                    "Unexpected sibling assignment",
                )
            else:
                check(isinstance(n, (ast.FunctionDef, ast.ClassDef)), "Earlier example failed")


def _template(rev, ctor):
    # The main registration checker also requires a pinned regular file,
    # unique keys and a bounded scalar grammar. Check boundaries before it
    # normalizes whitespace so a malformed document cannot appear valid.
    for keyword in ctor.keywords:
        if keyword.arg != "template":
            continue
        key = PurePosixPath(keyword.value.value).as_posix()
        content = rev.extra[key]
        check(
            len(content) <= 8192 and re.fullmatch(r"[ -~\n]+", content.replace("\r\n", "\n")),
            "Unsupported template characters",
        )
        sequence = None
        for line in content.splitlines():
            depth = len(line) - len(line.lstrip(" "))
            check(sequence is None or depth < sequence, "Mixed mapping and sequence")
            sequence = depth if line.lstrip(" ").startswith("- ") else None


def _registration(rev, test, path, sid, target):
    root = path.partition("/")[0]
    stmt = only(n for n in body(rev.tree(test)) if isinstance(n, ast.ImportFrom))
    check(not stmt.level and valid_name(stmt.module), "Ambiguous application package")
    incoming = {stmt.module + "." + n.name for n in stmt.names}
    imports, _ = _prefix(rev, test, {"os", "unittest"}, local=incoming)
    check(len(stmt.names) == len(incoming) <= 8, "Competing application imports")
    cls_name = target.partition("::")[2].partition(".")[0]
    expected = path[:-3].replace("/", ".") + "." + cls_name
    candidates = []
    for item in stmt.names:
        app = stmt.module + "/" + item.name + ".py"
        if any(
            isinstance(n, ast.ImportFrom)
            and not n.level
            and n.module == expected.rpartition(".")[0]
            and any(k.name == cls_name for k in n.names)
            for n in rev.tree(app).body
        ):
            candidates.append(app)
    app = only(candidates)
    _siblings(rev, imports.values(), app, path)
    _, startup = _prefix(rev, app, APP, local={expected})
    _template(rev, startup[1].value)
    ext = _tree(rev, path)
    cls = only(n for n in body(ext) if isinstance(n, ast.ClassDef))
    local = set()
    if cls.bases:
        base = name(only(cls.bases))
        link = only(
            n
            for n in body(ext)
            if isinstance(n, ast.ImportFrom)
            and n.level == 1
            and any((k.asname or k.name) == base for k in n.names)
        )
        item = only(link.names)
        local.add("." + link.module + "." + item.name)
        origin = root + "/" + link.module + ".py"
        env, rows = _prefix(rev, origin, APP, local={root})
        _extension(only(rows), env)
    env, _ = _prefix(rev, path, APP, local=local)
    _extension(cls, env)


def _source(rev, test, path, sid):
    provider = path[:-3]
    check(valid_name(provider), "Invalid generator module")
    declarations = body(_tree(rev, path))
    keys = {n.name for n in declarations}
    check(len(keys) == len(declarations), "Duplicate generator name")
    imports, _ = _prefix(rev, test, {"itertools.islice"}, local={provider + "." + k for k in keys})
    _locals(rev.node(sid), set(imports) | {"next"})
    for fn in declarations:
        _locals(fn, keys)


def check_entry(rev, sid, target, kind):
    """Fail closed before interpreting a driver-specific source path."""
    test = sid.partition("::")[0]
    path = target.partition("::")[0]
    check(path != test and path in rev.files and test in rev.files, "Detached driver source")
    for candidate in rev.files:
        parts = PurePosixPath(candidate).with_suffix("").parts
        if parts[0] == "src":
            parts = parts[1:]
        check(
            parts and parts[0] not in EXTERNAL | sys.stdlib_module_names,
            "Local shadow of framework or interpreter",
        )
    if kind == "source":
        _source(rev, test, path, sid)
        return
    _configuration(rev, kind)
    {"generator": _session, "framework": _fields, "registration": _registration}[kind](
        rev, test, path, sid, target
    )

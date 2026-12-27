"""Extract immutable premises for local decorator expressions on fresh receivers.

Scope: one straight-line setup prefix, one object and one local definition.
A constructor, fixture return, factory call and eventual wrapper demand are
different events. Statements after the demonstrated operation are irrelevant.
"""

import ast
from dataclasses import dataclass
from pathlib import PurePosixPath

from scripts.atlas_core import body, check, event, method, module, name, only, span
from scripts.horizon_values import Ref, arguments, value

MODEL = "pydantic-v2-construction-v1"


def code(nodes):
    return [ast.unparse(n) for n in nodes]


def imported(tree, key):
    return only(
        (n, a)
        for n in body(tree)
        if isinstance(n, (ast.Import, ast.ImportFrom))
        for a in n.names
        if (a.asname or a.name) == key
    )


def unique(tree):
    keys = set()
    for n in body(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            names = [a.asname or a.name for a in n.names]
        elif isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            names = [n.name]
        elif isinstance(n, ast.Assign):
            names = [name(only(n.targets))]
        else:
            raise ValueError("Conditional module declaration")
        for k in names:
            check(
                k not in keys
                and k
                not in {
                    "*",
                    "__getattr__",
                    "__dir__",
                    "__builtins__",
                    "pytest_plugins",
                    "__getattribute__",
                    "object",
                    "str",
                    "bool",
                    "super",
                    "__import__",
                }
                and "." not in k
                and not k.startswith("pytest_"),
                "Competing module declaration",
            )
            keys.add(k)
    return keys


def simple_test(tree):
    from scripts.horizon_scope import block

    block(tree)
    check(
        not any(isinstance(n, (ast.Global, ast.Nonlocal)) for n in ast.walk(tree)),
        "Mutated binding",
    )
    declarations = unique(tree)
    check(
        not any(
            k.lower()
            in {
                "setup_module",
                "setup_function",
                "setupmodule",
                "teardownmodule",
                "pytestmark",
                "load_tests",
                "pytest_plugins",
            }
            for k in declarations
        ),
        "Unresolved module hook",
    )
    for n in body(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        check(
            isinstance(n, ast.FunctionDef)
            and not n.args.defaults
            and not n.args.kwonlyargs
            and not n.returns
            and not n.type_params
            and not any(a.annotation for a in ast.walk(n.args) if isinstance(a, ast.arg)),
            "Test startup",
        )
        check(
            code(n.decorator_list) in ([], ["pytest.fixture"])
            and n.name not in {"setup_module", "setup_function", "setUpModule", "tearDownModule"},
            "Test activation",
        )


def namespace(rev, owner, target, call):
    """Exact constructor binding through one direct import or package facade."""
    tree = rev.tree(owner)
    path, _, key = target.partition("::")
    cls = key.split(".")[0]
    if isinstance(call.func, ast.Attribute):
        stmt, a = imported(tree, name(call.func.value))
        check(isinstance(stmt, ast.Import) and call.func.attr == cls, "Module constructor")
        package = a.name
    else:
        stmt, a = imported(tree, name(call.func))
        check(
            isinstance(stmt, ast.ImportFrom) and not stmt.level and a.name == cls,
            "Constructor alias",
        )
        package = stmt.module
    root = package.replace(".", "/")
    check(
        "." not in package
        and not {"src/" + root + ".py", "src/" + root + "/__init__.py"}.intersection(rev.files),
        "Ambiguous source root",
    )
    steps = [
        event("import", module(owner), a, "Resolve the constructor through its lexical import.")
    ]
    from scripts.horizon_scope import ordinary_module

    ordinary_module(root)
    init = root + "/__init__.py"
    if path == root + ".py":
        check(init not in rev.files, "Ambiguous module")
    else:
        check(root + ".py" not in rev.files, "Ambiguous package")
        pkg = rev.tree(init)
        unique(pkg)
        imp, decl = imported(pkg, cls)
        check(
            isinstance(imp, ast.ImportFrom)
            and imp.level <= 1
            and decl.name == cls
            and path == ((root + "/") if imp.level else "") + imp.module.replace(".", "/") + ".py",
            "Detached re-export",
        )
        for n in body(pkg):
            if isinstance(n, ast.ImportFrom):
                check(
                    n.module is not None
                    and n.level <= 1
                    and (n.level == 1 or n.module.startswith(package + ".")),
                    "Indirect facade",
                )
                source = (root + "/" if n.level else "") + n.module.replace(".", "/") + ".py"
                check(
                    source in rev.files and source.split("/")[-1] != cls + ".py",
                    "Missing or colliding child",
                )
            else:
                check(
                    isinstance(n, ast.Assign)
                    and n.lineno > imp.lineno
                    and isinstance(n.value, ast.Call)
                    and name(n.value.func) == cls
                    and not n.value.args
                    and not n.value.keywords,
                    "Active facade",
                )
        steps.append(
            event(
                "binding",
                module(init),
                decl,
                "The package re-exports this class from its defining module.",
            )
        )
    return steps


def constructor(cls, call, obj):
    bases = code(cls.bases)
    model = bases == ["BaseModel"]
    check(
        not cls.decorator_list
        and not cls.type_params
        and not cls.keywords
        and (model or bases in ([], ["object"])),
        "Unresolved MRO",
    )
    fields = set()
    init = None
    for n in body(cls):
        if isinstance(n, ast.AnnAssign) and model:
            check(
                name(n.target) not in fields
                and (
                    not n.value
                    or isinstance(n.value, ast.Constant)
                    or ast.unparse(n.value) == "deque()"
                ),
                "Model field",
            )
            fields.add(n.target.id)
            continue
        check(
            isinstance(n, ast.FunctionDef)
            and n.name not in fields
            and (not n.name.startswith("__") or n.name in {"__init__", "__call__"})
            and not n.type_params,
            "Class mutation, descriptor or interception",
        )
        fields.add(n.name)
        if n.name == "__init__":
            init = n
    state = {}
    if not init:
        check(not model and not call.args and not call.keywords, "Unknown default allocation")
    else:
        bound = arguments(init, call, {}, receiver=obj)
        check(bound.state == "bound" and not init.decorator_list, "Constructor binding")
        lines = body(init)
        if model:
            check(
                bound.values.get("processors", False) is None
                and type(bound.values.get("name")) is str
                and len(lines) == 5,
                "Model arguments",
            )
            check(
                code(lines[:2])
                == ["super().__init__(name=name)", "if processors is None:\n    processors = []"]
                and isinstance(lines[2], ast.If)
                and not lines[2].orelse
                and ast.unparse(lines[2].test)
                == "any((not isinstance(processor, ProcessorBase) for processor in processors))"
                and code(lines[3:]) == ["self._processors.extend(processors)", "self._name = name"],
                "Constructor prefix",
            )
        else:
            for n in lines:
                if isinstance(n, ast.Pass):
                    continue
                check(isinstance(n, ast.Assign), "Unknown constructor prerequisite")
                field = only(n.targets)
                check(
                    isinstance(field, ast.Attribute)
                    and bound.values[name(field.value)] is obj
                    and field.attr not in fields | state.keys()
                    and not field.attr.startswith("__"),
                    "Replaced receiver method",
                )
                state[field.attr] = (
                    "deque"
                    if ast.unparse(n.value) == "defaultdict(deque)"
                    else value(n.value, bound.values)
                )
    return state, model


@dataclass(frozen=True)
class Delivery:
    events: tuple
    instance: Ref
    factory: ast.Call
    original: ast.FunctionDef
    captures: dict
    test: ast.FunctionDef
    rest: tuple
    receiver: str
    owner: ast.ClassDef
    model: bool
    fields: dict
    registered: bool


def registration(rev, path, owner, obj, fields, stmt, alias, env):
    """First provider into two empty mappings. A duplicate or escaped instance stops here."""
    call = stmt.value
    check(isinstance(call, ast.Call) and name(call.func.value) == alias, "Receiver prerequisite")
    fn = method(owner, call.func.attr)
    check(
        not fn.decorator_list and fields.get("providers") == {} and fields.get("aliases") == {},
        "Registration state",
    )
    first, aliases, branch, store, bind = body(fn)
    check(
        isinstance(first, ast.If)
        and not first.orelse
        and ast.unparse(first.test) == "feature in self.providers or feature in self.aliases"
        and isinstance(aliases, ast.For)
        and not aliases.orelse
        and name(aliases.target) == "alias"
        and name(aliases.iter) == "aliases",
        "Registration guards",
    )
    inside = only(aliases.body)
    check(
        isinstance(inside, ast.If)
        and not inside.orelse
        and ast.unparse(inside.test) == "alias in self.providers or alias in self.aliases",
        "Alias guard",
    )
    check(
        code([branch, store, bind])
        == [
            "if factory:\n    scope = scope(factory=factory)\n"
            "elif value:\n    scope = Scope(value=value)",
            "self.providers[feature] = scope",
            "for alias in aliases:\n    self.aliases[alias] = feature",
        ],
        "Unverified registration prefix",
    )
    globals_ = rev.tree(path)
    imp, a = imported(globals_, "Scope")
    check(imp.level == 1 and a.name == "Scope", "Unknown storage provider")
    source = path.rpartition("/")[0] + "/" + imp.module + ".py"
    storage = rev.node(source + "::Scope")
    unique(rev.tree(source))
    check(
        code(storage.bases) == ["object"]
        and not storage.keywords
        and not storage.decorator_list
        and [n.name for n in body(storage)] == ["__init__", "get"],
        "Storage class",
    )
    init = method(storage, "__init__")
    check(
        not init.decorator_list
        and ast.unparse(init.args) == "self, factory=None, value=None"
        and code(body(init)) == ["self.factory = factory", "self.value = value"],
        "Storage initializer",
    )
    bound = arguments(fn, call, env, receiver=obj, defaults={"Scope": "default"})
    vals = bound.values
    check(
        bound.state == "bound"
        and vals["scope"] == "default"
        and not any(k.arg == "scope" for k in call.keywords)
        and len(call.args) <= 2
        and isinstance(vals["feature"], Ref)
        and vals["feature"].role == "object"
        and isinstance(vals["aliases"], tuple)
        and all(type(a) is str for a in vals["aliases"])
        and all(
            x is None or isinstance(x, Ref) and x.role == "Mock"
            for x in (vals["value"], vals["factory"])
        ),
        "Potential duplicate or dynamic provider",
    )
    return (
        event(
            "registration",
            obj.symbol + "." + fn.name,
            fn,
            "The first registration uses fresh maps and an ordinary storage constructor.",
        ),
        event(
            "constructor",
            source + "::Scope.__init__",
            init,
            "Store the supplied value or factory without invoking it.",
        ),
    )


def prefix(rev, sid, target):
    path = sid.partition("::")[0]
    prod, _, key = target.partition("::")
    test = rev.node(sid)
    check(
        isinstance(test, ast.FunctionDef)
        and not test.decorator_list
        and not test.args.vararg
        and not test.args.kwarg
        and not test.args.posonlyargs,
        "Test modifiers",
    )
    imported_names = {
        a.asname or a.name
        for stmt in body(rev.tree(path))
        if isinstance(stmt, (ast.ImportFrom, ast.Import))
        for a in stmt.names
    }
    from scripts.horizon_scope import bound_names

    check(
        not bound_names(test) & (imported_names | {"object", "RuntimeError", "pytest"}),
        "Test local shadows prerequisite",
    )
    for n in ast.walk(test):
        check(
            not isinstance(
                n,
                (
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Import,
                    ast.ImportFrom,
                    ast.Nonlocal,
                    ast.Global,
                    ast.NamedExpr,
                    ast.Delete,
                    ast.ExceptHandler,
                    ast.Match,
                ),
            ),
            "Deferred test or local shadow",
        )
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            check(
                n.id not in imported_names | {"object", "RuntimeError", "pytest"},
                "Shadowed constructor import",
            )
        if isinstance(n, ast.FunctionDef) and n is not test:
            check(n.name not in imported_names, "Shadowed local definition")
    simple_test(rev.tree(path))
    objid = prod + "::" + key.split(".")[0]
    cls = rev.node(objid)
    check(isinstance(cls, ast.ClassDef), "Class identity")
    events = [event("test", sid, test, "Enter the ordinary synchronous test.")]
    lines = list(body(test))
    conftests = [k for k in rev.files if PurePosixPath(k).name == "conftest.py"]
    owner = path
    if test.args.args:
        request = only(test.args.args)
        alias = request.arg
        owner = only(conftests)
        check(PurePosixPath(owner).parent in PurePosixPath(path).parents, "Invisible fixture")
        tree = rev.tree(owner)
        simple_test(tree)
        fixture = only(n for n in body(tree) if isinstance(n, ast.FunctionDef))
        check(
            fixture.name == alias
            and ast.unparse(fixture.args) == ""
            and code(fixture.decorator_list) == ["pytest.fixture"]
            and isinstance(imported(tree, "pytest")[0], ast.Import)
            and imported(tree, "pytest")[1].name == "pytest"
            and alias not in unique(rev.tree(path)),
            "Fixture ambiguity",
        )
        ret = only(body(fixture))
        check(isinstance(ret, ast.Return), "Unknown fixture result")
        call = ret.value
        events.extend(
            (
                event("request", sid, request, "Request by parameter name."),
                event(
                    "fixture",
                    owner + "::" + alias,
                    fixture,
                    "The visible zero-argument fixture returns a new receiver.",
                ),
            )
        )
    else:
        check(not conftests, "Unverified setup")
        alloc = lines.pop(0)
        check(isinstance(alloc, ast.Assign), "Missing allocation")
        alias = name(only(alloc.targets))
        call = alloc.value
    check(isinstance(call, ast.Call), "Missing constructor")
    events.extend(namespace(rev, owner, target, call))
    obj = Ref(objid, tuple(span(call)), "receiver")
    fields, model = constructor(cls, call, obj)
    if any(
        isinstance(n, ast.Call) and ast.unparse(n) == "defaultdict(deque)" for n in ast.walk(cls)
    ):
        init = method(cls, "__init__")
        check(
            {"defaultdict", "deque"} <= unique(rev.tree(prod)) - bound_names(init),
            "Unbound mapping initializer",
        )
    events.extend(
        (
            event(
                "allocation",
                module(owner),
                call,
                "Bind constructor arguments to one fresh instance.",
            ),
            event(
                "constructor",
                objid,
                cls,
                "Check constructor prefix and instance state before attribute access.",
            ),
        )
    )
    env = {}
    registered = False
    while lines and not isinstance(lines[0], ast.FunctionDef):
        stmt = lines.pop(0)
        if isinstance(stmt, ast.Expr) and not registered:
            events.extend(registration(rev, prod, cls, obj, fields, stmt, alias, env))
            events.append(
                event("invocation", sid, stmt, "Complete registration before decoration.")
            )
            registered = True
        else:
            check(isinstance(stmt, ast.Assign), "Unsupported prefix")
            local = name(only(stmt.targets))
            check(
                local not in env and local != alias and local not in unique(rev.tree(path)),
                "Rebound setup value",
            )
            if isinstance(stmt.value, ast.Call):
                init = stmt.value
                kind = name(init.func)
                check(
                    kind in {"object", "Mock"}
                    and not init.args
                    and not init.keywords
                    and kind != alias,
                    "External setup call",
                )
                if kind == "Mock":
                    imp, a = imported(rev.tree(path), kind)
                    check(
                        imp.module in {"mock", "unittest.mock"}
                        and not imp.level
                        and a.name == kind,
                        "Competing mock binding",
                    )
                env[local] = Ref(sid, tuple(span(init)), kind)
            else:
                env[local] = value(stmt.value, env)
            events.append(
                event(
                    "storage", sid, stmt, "Capture a local value before the decorator expression."
                )
            )
    original = lines.pop(0)
    check(original.name not in env and original.name != alias, "Rebound receiver")
    factory = only(original.decorator_list)
    check(
        isinstance(factory, ast.Call)
        and name(factory.func.value if isinstance(factory.func, ast.Attribute) else factory.func)
        == alias,
        "Different decorator receiver",
    )
    events.append(
        event("receiver", sid, factory, "Evaluate the decorator expression on this instance.")
    )
    return Delivery(
        tuple(events),
        obj,
        factory,
        original,
        env,
        test,
        tuple(lines),
        alias,
        cls,
        model,
        fields,
        registered,
    )

"""Separate nonescaping projections of a wrapper from its equality protocol.

This deliberately does not equate a reference to an instance with a dispatch
of __eq__. Compare only scalar observations of newly constructed wrappers.
Unknown methods, membership, alias escape and other execution paths are vetoes.
"""

import ast
from dataclasses import dataclass, field, replace

from codeimpact.analyzer import import_targets
from codeimpact.partial_bindings import dotted
from scripts.argument_syntax import body, function, one
from scripts.lifecycle_bypass import bypass, surface
from scripts.lifecycle_fixtures import arguments
from scripts.lifecycle_ir import event, valid_name
from scripts.scope_companion import Blocked, check
from scripts.semantic_pattern import contract

LIBRARIES = {
    "os",
    "typing",
    "pytest",
    "uuid",
    "pydantic",
    "datetime",
    "io",
    "hashlib",
    "plistlib",
    "contextlib",
    "pathlib",
}
BUILTINS = {
    "hash",
    "getattr",
    "len",
    "str",
    "int",
    "type",
    "hasattr",
    "setattr",
    "property",
    "classmethod",
    "isinstance",
    "iter",
    "list",
    "super",
    "tuple",
    "dict",
    "RuntimeError",
    "KeyError",
    "TypeError",
}
PROTOCOLS = {"hash": "__hash__", "str": "__str__", "len": "__len__"}


def called(fn):
    return dotted(fn.func if isinstance(fn, ast.Call) else fn)


def annotation(expr):
    if expr is None:
        return
    for n in ast.walk(expr):
        check(
            isinstance(
                n, (ast.Name, ast.Attribute, ast.Load, ast.Subscript, ast.Tuple, ast.Constant)
            ),
            "Computed eager annotation",
        )
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            check(valid_name(n.value), "Unknown forward reference")
        if isinstance(n, ast.Subscript):
            check(
                dotted(n.value) in {"list", "dict", "tuple", "Optional", "Iterable", "Literal"},
                "Active annotation subscription",
            )


def declarations(scope):
    for n in body(scope):
        if isinstance(n, ast.FunctionDef):
            check(
                not n.type_params and not n.name.startswith(("pytest_", "setup_", "teardown_")),
                "Additional setup or hook",
            )
            for arg in ast.walk(n.args):
                if isinstance(arg, ast.arg):
                    annotation(arg.annotation)
            annotation(n.returns)
            check(
                all(
                    x is None or isinstance(x, ast.Constant)
                    for x in [*n.args.defaults, *n.args.kw_defaults]
                ),
                "Active default",
            )
            yield n
        elif isinstance(n, ast.ClassDef):
            check(
                not (n.bases or n.keywords or n.type_params or n.decorator_list),
                "Unknown test class policy",
            )
            yield from declarations(n)
        elif isinstance(n, ast.Assign):
            check(
                isinstance(scope, ast.Module) and isinstance(one(n.targets), ast.Name),
                "Active class initialization",
            )
            contract(
                [ast.Expr(value=n.value)],
                "Path(__file__).parent.joinpath(ANY_CONSTANT, ANY_CONSTANT, ANY_CONSTANT)",
            )
        else:
            check(isinstance(n, (ast.Import, ast.ImportFrom)), "Active test module")


@dataclass(frozen=True)
class Object:
    owner: str
    data: str


@dataclass
class Wrapper:
    path: str
    root: str
    field: str
    classes: dict
    models: dict = field(default_factory=dict)
    observations: dict = field(default_factory=dict)
    remaining: int = 128

    def record(self, fn, detail):
        # A property and its setter may share a spelling. Use the enclosing
        # class identity and the exact source method location in that case.
        owner = one(k for k, c in self.classes.items() if fn in c.body)
        self.observations[fn.lineno] = event("method", self.path + "::" + owner, fn, detail)

    def method(self, owner, key):
        options = [
            s
            for s in body(self.classes[owner])
            if isinstance(s, ast.FunctionDef)
            and s.name == key
            and not any(called(d) == key + ".setter" for d in s.decorator_list)
        ]
        if not options and owner != self.root:
            return self.method(self.root, key)
        return one(options)

    def observe(self, obj, key, trail=()):
        check(len(trail) < 5 and key not in trail, "Property recursion")
        method = self.method(obj.owner, key)
        check(
            (key in PROTOCOLS.values() and not method.decorator_list)
            or (
                key not in PROTOCOLS.values()
                and len(method.decorator_list) == 1
                and dotted(method.decorator_list[0]) == "property"
            ),
            "Not an ordinary property",
        )
        value = one(body(method)).value
        check(
            isinstance(one(body(method)), ast.Return) and arguments(method) == ["self"],
            "Unknown observation",
        )

        def project(x):
            check(isinstance(x, ast.Attribute) and dotted(x.value) == "self", "Unknown projection")
            return self.observe(obj, x.attr, (*trail, key))

        data = "self." + self.field
        self.record(method, f"Trace {key} on the constructed wrapper")
        if isinstance(value, ast.Constant):
            return value.value
        if isinstance(value, ast.Attribute):
            if dotted(value.value) == data:
                return None
            return project(value)
        if isinstance(value, ast.BoolOp) and isinstance(value.op, ast.Or):
            xs = [project(x) for x in value.values]
            check(all(type(x) is bool for x in xs), "Unknown boolean projection")
            return any(xs)
        check(isinstance(value, ast.Call) and not value.keywords, "Unverified getter")
        target = dotted(value.func)
        if target == "hash" and dotted(one(value.args)) == data:
            self.record(method, f"Hash {data} directly, without comparing wrappers")
            return None
        if target == "len":
            return project(one(value.args))
        if target == "getattr":
            check(
                dotted(value.args[0]) == data
                and all(isinstance(x, ast.Constant) for x in value.args[1:]),
                "Computed attribute",
            )
            return None
        if target == "isinstance":
            x, cls = value.args
            check(
                dotted(x) == data and dotted(cls) in self.models and obj.data in self.models,
                "Unknown instance type",
            )
            return dotted(cls) in self.models[obj.data]
        if target == "list":
            contract([ast.Expr(value=value)], "list(iter(self))")
            iterator = function(self.classes[obj.owner], "__iter__", "self")
            self.record(iterator, "Iterate children without membership or equality")
            roles = contract(
                body(iterator),
                """
                for role_child in getattr(self.role_field, ANY_CONSTANT, []):
                    yield role_wrapper(role_node=role_child, role_parent=self)
            """,
                field=self.field,
                wrapper=self.root,
            )
            # The only possible back-reference test in the child constructor.
            ctor = function(self.classes[self.root], "__init__")
            check(
                arguments_without_defaults(ctor) == ["self", roles["node"], roles["parent"]],
                "Different child constructor",
            )
            condition = body(ctor)[0].test.operand
            self.observe(obj, condition.args[1].value, (*trail, key))
            return None
        raise Blocked("Observation calls an unsupported helper")

    def instance(self, expr, env):
        if isinstance(expr, ast.Name):
            return env[expr.id]
        check(isinstance(expr, ast.Call), "Missing constructed fixture value")
        cls = dotted(expr.func)
        if cls in self.classes:
            check(not expr.keywords, "Unknown wrapper keywords")
            source = one(expr.args)
            data = "literal" if isinstance(source, ast.Constant) else self.instance(source, env)
            check(type(data) is str, "Wrapper escape to another wrapper")
            return Object(cls, data)
        check(cls in self.models, "Unknown data constructor")
        for n in ast.walk(expr):
            if isinstance(n, ast.Call):
                check(dotted(n.func) in self.models.keys() | {"datetime"}, "Unknown model input")
            elif isinstance(n, ast.Name):
                check(
                    n.id in self.models.keys() | {"datetime"} or type(env.get(n.id)) is str,
                    "Unresolved model argument",
                )
            else:
                check(
                    isinstance(n, (ast.keyword, ast.Load, ast.Constant, ast.List, ast.Dict)),
                    "Active model input",
                )
        return cls

    def fixture(self, key, available, steps, trail=()):
        check(self.remaining > 0, "Fixture expansion budget")
        self.remaining -= 1
        if key == "tmp_path" and key not in available:
            raise Blocked("tmp_path fixture and file mode need an external filesystem contract")
        check(key in available and len(trail) < 6 and key not in trail, "Missing or cyclic fixture")
        symbol, fn = available[key]
        args = arguments(fn)
        env = {
            name: self.fixture(name, available, steps, (*trail, key))
            for name in args
            if name != "self"
        }
        ret = one(body(fn))
        check(isinstance(ret, ast.Return), "Competing fixture effect")
        obj = self.instance(ret.value, env)
        if isinstance(obj, Object):
            steps[symbol] = event("fixture", symbol, ret, f"Fresh {obj.owner} wrapping {obj.data}")
        return obj


def arguments_without_defaults(fn):
    a = fn.args
    check(not (a.vararg or a.kwarg or a.posonlyargs or a.kwonlyargs), "Unresolved signature")
    return [arg.arg for arg in a.args]


def wrapper(rev, target):
    p, _, q = target.partition("::")
    root = q.partition(".")[0]
    classes = {s.name: s for s in body(rev.tree(p)) if isinstance(s, ast.ClassDef)}
    eq = rev.definition(target)
    a, b = arguments(eq)
    value = one(body(eq)).value
    check(
        isinstance(one(body(eq)), ast.Return) and isinstance(value.op, ast.And),
        "Unverified equality",
    )
    identity, lookup = value.values
    op = one(identity.ops)
    check(isinstance(op, (ast.Is, ast.Eq)), "Unknown equality operation")
    contract(
        [ast.Expr(value=identity)],
        "type(role_x) is type(role_y)"
        if isinstance(op, ast.Is)
        else "type(role_x) == type(role_y)",
        x=a,
        y=b,
    )
    role = contract(
        [ast.Expr(value=lookup)],
        "role_x.role_data == getattr(role_y, ANY_CONSTANT, None)",
        x=a,
        y=b,
    )
    field = role["data"]
    check(lookup.comparators[0].args[1].value == field, "Different compared field")
    for decl in body(rev.tree(p)):
        check(isinstance(decl, (ast.ClassDef, ast.Import, ast.ImportFrom)), "Active wrapper module")
    for key, cls in classes.items():
        check(
            not (cls.decorator_list or cls.type_params or cls.keywords)
            and (
                (key == root and not cls.bases) or (key != root and dotted(one(cls.bases)) == root)
            ),
            "Unknown wrapper inheritance",
        )
        seen = set()
        for m in body(cls):
            if isinstance(m, ast.Assign):
                check(
                    dotted(one(m.targets)) == "__slots__"
                    and isinstance(m.value, ast.Tuple)
                    and all(isinstance(x, ast.Constant) for x in m.value.elts),
                    "Class effect",
                )
                continue
            check(
                isinstance(m, ast.FunctionDef)
                and not m.type_params
                and m.name
                not in {
                    "__getattribute__",
                    "__getattr__",
                    "__setattr__",
                    "__new__",
                    "__init_subclass__",
                    "__del__",
                    "__delattr__",
                    "__get__",
                    "__set__",
                    "__class_getitem__",
                },
                "Special receiver semantics",
            )
            for arg in ast.walk(m.args):
                if isinstance(arg, ast.arg):
                    annotation(arg.annotation)
            annotation(m.returns)
            check(
                all(
                    x is None or isinstance(x, ast.Constant)
                    for x in [*m.args.defaults, *m.args.kw_defaults]
                ),
                "Active method header",
            )
            decorators = [dotted(d) for d in m.decorator_list]
            check(
                (m.name not in seen and decorators in ([], ["property"], ["classmethod"]))
                or (m.name in seen and decorators == [m.name + ".setter"]),
                "Unknown method decorator",
            )
            seen.add(m.name)
        ctor = function(cls, "__init__")
        args = arguments_without_defaults(ctor)
        check(args[0] == "self" and len(args) == len(set(args)), "Ambiguous receiver")
        if key != root:
            roles = contract(body(ctor)[:1], "super().__init__(role_arg=role_value)")
            check(
                args == ["self", roles["value"]]
                and all(
                    isinstance(x, ast.Assign)
                    and dotted(x.targets[0].value) == "self"
                    and isinstance(x.value, ast.Constant)
                    for x in body(ctor)[1:]
                ),
                "Unknown delegated construction",
            )
        elif len(args) == 2:
            contract(body(ctor), "self.role_field = role_arg", field=field, arg=args[1])
        else:
            check(
                len(args) == 3 and args[0] == "self" and one(ctor.args.defaults).value is None,
                "Unverified wrapper constructor",
            )
            contract(
                body(ctor),
                """
                if not getattr(role_parent, ANY_CONSTANT, True):
                    raise ValueError(ANY_CONSTANT)
                self.role_field = role_arg
                self.role_backlink = role_parent
            """,
                parent=args[2],
                arg=args[1],
                field=field,
            )
    stores = {
        x.attr
        for c in classes.values()
        for x in ast.walk(function(c, "__init__"))
        if isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Store)
    }
    check(
        not any(x.startswith("__") for x in stores)
        and not any(
            isinstance(n, ast.FunctionDef) and n.name in stores
            for c in classes.values()
            for n in c.body
        ),
        "Constructor field has descriptor or custom storage",
    )
    return Wrapper(p, root, field, classes), type(op)


def prepare(revs, target):
    (a, left), (b, right) = [wrapper(r, target) for r in revs]
    check(left != right and a.field == b.field, "Different or unresolved equality edit")
    return a, b


def ready(rev, p, obj):
    paths = surface(rev, p, LIBRARIES)
    check(obj.path in paths, "Missing equality provider")
    for q in paths:
        check(
            not rev.names(q).wildcard and not (rev.names(q).counts.keys() & BUILTINS),
            "Ambiguous builtin or import",
        )
        for n in body(rev.tree(q)):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                check(all(not a.asname for a in n.names), "Competing import alias")
                if q not in (p, obj.path) and any(
                    isinstance(x, ast.ClassDef) for x in rev.tree(q).body
                ):
                    check(
                        all(key in LIBRARIES for key in import_targets(n, q, rev.modules)[1]),
                        "Model can reference wrappers",
                    )
                continue
            if q in (p, obj.path):
                continue
            if isinstance(n, ast.ClassDef):
                # A model has no access to wrappers. Verify inheritance and the
                # direction of imports before using exact instance types.
                parent = dotted(one(n.bases))
                check(parent == "BaseModel" or parent in obj.models, "Unknown external model")
                obj.models[n.name] = {n.name} | obj.models.get(parent, set())
                check(
                    not (n.decorator_list or n.type_params)
                    and all(
                        isinstance(x.value, ast.Constant) and x.arg in {"extra", "populate_by_name"}
                        for x in n.keywords
                    ),
                    "Dynamic model",
                )
                for m in body(n):
                    if isinstance(m, ast.AnnAssign):
                        annotation(m.annotation)
                        check(called(m.value) == "Field", "Unknown model initializer")
                    else:
                        check(
                            isinstance(m, ast.FunctionDef)
                            and (not m.name.startswith("__") or m.name == "__hash__")
                            and all(
                                dotted(d) in {"property", m.name + ".setter"}
                                for d in m.decorator_list
                            ),
                            "Unknown model effect",
                        )
            else:
                check(
                    isinstance(n, ast.Assign) and isinstance(one(n.targets), ast.Name),
                    "Active imported policy",
                )
                for x in ast.walk(n.value):
                    check(
                        isinstance(
                            x,
                            (
                                ast.Constant,
                                ast.List,
                                ast.Subscript,
                                ast.Tuple,
                                ast.Attribute,
                                ast.Name,
                                ast.Load,
                                ast.Call,
                                ast.keyword,
                            ),
                        )
                        and (not isinstance(x, ast.Call) or dotted(x.func) == "Field"),
                        "Unknown package initialization",
                    )
        if q not in (p, obj.path):
            for n in rev.walk(q):
                if isinstance(n, (ast.Import, ast.ImportFrom)):
                    check(n in rev.tree(q).body, "Late import")
                if isinstance(n, ast.Name):
                    check(
                        n.id
                        not in {
                            "globals",
                            "vars",
                            "locals",
                            "eval",
                            "exec",
                            "__import__",
                            "getattr",
                            "setattr",
                            "__builtins__",
                        },
                        "Dynamic model",
                    )
    check(
        rev.resolve(p, obj.root).value.key == obj.path + "::" + obj.root,
        "CLI delivery or indirect wrapper selection",
    )
    for key in sorted(obj.models.keys() | obj.classes.keys()):
        if rev.names(p).counts[key]:
            link = rev.resolve(p, key)
            check(
                link.value.kind == "class" and link.value.key.endswith("::" + key),
                "Unverified fixture class",
            )
    for n in declarations(rev.tree(p)):
        check(not n.name.startswith(("__", "setup", "teardown")), "Test class lifecycle")
        for d in n.decorator_list:
            check(rev.resolve(p, "pytest").value.key == "pytest", "Unresolved pytest")
            if called(d) == "pytest.fixture":
                check(
                    not isinstance(d, ast.Call) or not (d.args or d.keywords), "Nonlocal activation"
                )
            else:
                check(
                    called(d) == "pytest.mark.parametrize" and len(d.args) == 2 and not d.keywords,
                    "Unsupported registration",
                )
                labels = d.args[0]
                check(
                    all(
                        isinstance(k, ast.Constant) and valid_name(k.value)
                        for k in (labels.elts if isinstance(labels, ast.Tuple) else [labels])
                    ),
                    "Dynamic parameter names",
                )
                for x in ast.walk(d.args[1]):
                    if isinstance(x, ast.Dict):
                        check(
                            all(isinstance(k, ast.Constant) for k in x.keys),
                            "Potential registration-time equality",
                        )
                    check(
                        isinstance(
                            x,
                            (
                                ast.Constant,
                                ast.Tuple,
                                ast.List,
                                ast.Dict,
                                ast.Name,
                                ast.Load,
                                ast.Call,
                                ast.keyword,
                            ),
                        ),
                        "Dynamic registration",
                    )
                    if isinstance(x, ast.Call):
                        if dotted(x.func) in obj.classes:
                            obj.instance(x, {})
                        else:
                            check(
                                dotted(x.func)
                                in obj.models.keys()
                                | {"tuple", "RuntimeError", "KeyError", "TypeError"},
                                "Unverified eager call",
                            )
    return paths


def rows(test):
    if not test.decorator_list:
        return [{}]
    d = one(test.decorator_list)
    check(called(d) == "pytest.mark.parametrize" and not d.keywords, "Unknown test decoration")
    labels, choices = d.args
    keys = [n.value for n in labels.elts] if isinstance(labels, ast.Tuple) else [labels.value]
    check(
        0 < len(keys) <= 4
        and len(set(keys)) == len(keys)
        and all(valid_name(x) for x in keys)
        and set(keys) <= set(arguments(test))
        and 0 < len(choices.elts) <= 16,
        "Dynamic fixture choices",
    )

    def literal(n):
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, ast.Dict) and all(isinstance(x, ast.Constant) for x in n.keys + n.values):
            return None
        raise Blocked("Nonliteral parameter or comparison object")

    return [
        dict(zip(keys, map(literal, [n] if len(keys) == 1 else n.elts), strict=True))
        for n in choices.elts
    ]


def setter(obj, which, key):
    cls = obj.classes[which.owner]
    fn = one(
        n
        for n in cls.body
        if isinstance(n, ast.FunctionDef)
        and n.name == key
        and [dotted(d) for d in n.decorator_list] == [key + ".setter"]
    )
    receiver, value = arguments(fn)
    obj.record(fn, "Assign a literal to the underlying model")
    contract(
        body(fn),
        """
        if hasattr(role_self.role_field, ANY_CONSTANT):
            setattr(role_self.role_field, ANY_CONSTANT, role_value)
    """,
        self=receiver,
        field=obj.field,
        value=value,
    )
    check(
        all(
            isinstance(n.value, str) and valid_name(n.value) and not n.value.startswith("_")
            for n in ast.walk(fn.body[0])
            if isinstance(n, ast.Constant)
        ),
        "Computed setter target",
    )


def rejected(obj, stmt, env):
    if any(called(item.context_expr) == "BytesIO" for item in stmt.items):
        raise Blocked("Serialization through an external stream is outside scalar projections")
    check(len(stmt.items) == 1 and not stmt.items[0].optional_vars, "Unknown file-mode path")
    context = stmt.items[0].context_expr
    check(
        dotted(context.func) == "pytest.raises"
        and dotted(one(context.args)) == "RuntimeError"
        and all(isinstance(kw.value, ast.Constant) for kw in context.keywords),
        "Unverified rejection context",
    )
    row = one(stmt.body)
    call = row.value
    check(isinstance(row, ast.Expr) and not call.keywords, "Unverified rejection call")
    instance = env[call.func.value.id]
    candidate = env[one(call.args).id]
    check(
        isinstance(instance, Object) and isinstance(candidate, Object), "Unknown candidate object"
    )
    method = obj.method(instance.owner, call.func.attr)
    obj.record(method, "Validate the candidate before checking membership")
    check(not method.decorator_list and len(body(method)) >= 3, "Unknown guarded method")
    a, b = arguments(method)
    roles = contract(
        body(method)[:3],
        """
        if not role_self.role_ready:
            raise RuntimeError(ANY_CONSTANT)
        if not role_other.role_allowed:
            raise RuntimeError(ANY_CONSTANT)
        if role_other in role_self:
            return
    """,
        self=a,
        other=b,
    )
    check(
        obj.observe(instance, roles["ready"]) is True
        and obj.observe(candidate, roles["allowed"]) is False,
        "Guard can continue into wrapper membership",
    )
    return f"Every row rejects on {roles['allowed']} before membership"


def measure(obj, test, env, available, steps):
    """Track only wrapper identities, underlying data and scalar results."""

    def read(expr):
        if isinstance(expr, ast.Compare) and any(
            isinstance(op, (ast.In, ast.NotIn)) for op in expr.ops
        ):
            raise Blocked("Wrapper membership may compare each yielded child")
        if isinstance(expr, ast.Name):
            return env[expr.id]
        if isinstance(expr, ast.Constant):
            return expr.value
        if isinstance(expr, ast.Attribute):
            receiver = env[expr.value.id]
            check(isinstance(receiver, Object), "Unknown receiver")
            if expr.attr == obj.field:
                return receiver.data
            return obj.observe(receiver, expr.attr)
        check(isinstance(expr, ast.Call) and not expr.keywords, "Unknown comparison input")
        target = dotted(expr.func)
        if target == "request.getfixturevalue":
            check("request" in arguments(test) and "request" not in env, "Unknown fixture request")
            return obj.fixture(read(one(expr.args)), available, steps)
        if target in PROTOCOLS:
            value = read(one(expr.args))
            if isinstance(value, Object):
                return obj.observe(value, PROTOCOLS[target])
            check(target == "hash", "Unknown protocol")
            return None
        if target == "getattr":
            owner, key, default = expr.args
            check(
                isinstance(owner, ast.Attribute)
                and owner.attr == obj.field
                and isinstance(env[owner.value.id], Object)
                and type(read(key)) is str
                and isinstance(default, ast.Constant),
                "Unknown data projection",
            )
            return None
        raise Blocked("Unresolved helper or receiver path")

    check(len(body(test)) <= 8, "Test statement limit")
    operation = None
    for stmt in body(test):
        if isinstance(stmt, ast.Assign):
            dest = one(stmt.targets)
            if isinstance(dest, ast.Name):
                check(dest.id not in BUILTINS | {"pytest", "request"}, "Reassigned builtin")
                env[dest.id] = read(stmt.value)
            else:
                check(isinstance(stmt.value, ast.Constant), "Unknown setter value")
                setter(obj, env[dest.value.id], dest.attr)
                operation = "Set a scalar field on underlying data only"
        elif isinstance(stmt, ast.Assert):
            check(
                stmt.msg is None
                and isinstance(stmt.test, ast.Compare)
                and isinstance(one(stmt.test.ops), (ast.Eq, ast.Gt)),
                "Possible wrapper membership",
            )
            for value in [stmt.test.left, *stmt.test.comparators]:
                check(
                    not isinstance(read(value), Object), "Comparison can dispatch wrapper equality"
                )
            if not operation:
                operation = "Only scalar observations are compared"
        elif isinstance(stmt, ast.With):
            operation = rejected(obj, stmt, env)
        elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            call = stmt.value
            instance = env[call.func.value.id]
            check(
                not call.args and not call.keywords and isinstance(instance, Object),
                "Unresolved container operation",
            )
            method = obj.method(instance.owner, call.func.attr)
            obj.record(method, "Mutate the underlying collection only")
            check(not method.decorator_list and arguments(method) == ["self"], "Nonlocal mutation")
            contract(
                body(method), "getattr(self.role_data, ANY_CONSTANT, []).clear()", data=obj.field
            )
            operation = "Clear underlying data without a wrapper comparison"
        else:
            raise Blocked("Unsupported test operation")
    check(operation and steps, "Missing fixture or operation")
    return operation


def inspect_side(rev, sid, target, obj):
    path, _, qual = sid.partition("::")
    if any(isinstance(node, ast.arg) and node.arg == "monkeypatch" for node in rev.walk(path)):
        raise Blocked("Monkeypatch fixture and command delivery remain unresolved")
    obj = replace(obj, models={}, observations={})
    imports = ready(rev, path, obj)
    test = rev.definition(sid)
    local = rev.locals(test)
    check(not local.counts.keys() & (BUILTINS | {"pytest", "request"}), "Competing local binding")
    scopes = [(path + "::", rev.tree(path))]
    if "." in qual:
        owner = sid.rpartition(".")[0]
        scopes.append((owner + ".", rev.definition(owner)))
        check(arguments(test)[0] == "self", "Unknown method binding")
    available = {}
    for prefix, scope in scopes:
        for n in body(scope):
            if (
                isinstance(n, ast.FunctionDef)
                and n.decorator_list
                and called(n.decorator_list[0]) == "pytest.fixture"
            ):
                check(n.name not in available and len(n.decorator_list) == 1, "Competing fixture")
                available[n.name] = (prefix + n.name, n)
    fixtures = {}
    choices = rows(test)
    for choice in choices:
        env = choice.copy()
        for arg in arguments(test):
            if arg not in env and arg not in {"self", "request"}:
                env[arg] = obj.fixture(arg, available, fixtures)
        detail = measure(obj, test, env, available, fixtures)
    eq = rev.definition(target)
    init = obj.method(obj.root, "__init__")
    return dict(
        target=target,
        imports=imports,
        rows=len(choices),
        steps=[
            event("test", sid, test, f"Check all {len(choices)} fixture rows"),
            *fixtures.values(),
            event(
                "constructor",
                target.rpartition(".")[0] + ".__init__",
                init,
                f"Store underlying value in {obj.field}",
            ),
            *obj.observations.values(),
            event("bypass", sid, body(test)[-1], detail),
            event("operation", target, one(body(eq)), "Wrapper type comparison is bypassed"),
        ],
    )


def inspect(pair, report, supplemental):
    choices = [s for s in report.changed if s.endswith(".__eq__")]
    if len(choices) != 1:
        return {}
    return bypass(
        pair,
        report,
        supplemental,
        "membership",
        choices[0],
        prepare,
        inspect_side,
        "Closed wrapper use. No row dispatches the edited equality method.",
    )

"""Django/DRF field discovery under an explicit, isolated unittest contract."""

import ast

from scripts.argument_syntax import match
from scripts.atlas_core import body, check, event, method, module, name, only
from scripts.atlas_framework import assigned, collection, kw, plain, statements


def literal(v, models=None, depth=0):
    if depth > 7:
        return False

    def rec(x):
        return literal(x, models, depth + 1)

    if isinstance(v, ast.Constant):
        return isinstance(v.value, (int, str, bool)) or v.value is None
    if isinstance(v, (ast.List, ast.Tuple)):
        return all(map(rec, v.elts))
    if isinstance(v, ast.Dict):
        return all(
            isinstance(k, ast.Constant) and isinstance(k.value, str) for k in v.keys
        ) and all(map(rec, v.values))
    if models and isinstance(v, ast.Call) and not v.args:
        return kw(v).keys() <= models[name(v.func)] and all(map(rec, kw(v).values()))
    return False


def boot(rev, t):
    parent, leaf = t.split("/")
    path = parent + "/__init__.py"
    bootstrap = body(rev.tree(path))
    imports, actions = statements(bootstrap)
    check(
        set(imports.values())
        <= {
            "__future__.absolute_import",
            "__future__.print_function",
            "__future__.unicode_literals",
            "django",
            "django.test.utils",
            "django.conf.settings",
        }
        and imports.get("settings") == "django.conf.settings"
        and imports.get("django") == "django"
        and "django.test.utils" in imports
        and match(
            actions,
            "settings.configure()\ndjango.setup()\ndjango.test.utils.setup_test_environment()",
        ),
        "Settings selection, prior initialization or test environment",
    )
    return [
        event("setup", module(path), s, detail)
        for s, detail in zip(
            actions,
            (
                "Configure default settings exactly once.",
                "Initialize Django.",
                "Set up the test environment before importing test definitions.",
            ),
            strict=True,
        )
    ]


def models_before(rev, t, cls, export, source):
    env, classes = statements(body(rev.tree(t)))
    check(
        env.get(export) == source + "." + export
        and env.get("da") == "dataclasses"
        and env.get("SimpleTestCase") == "django.test.SimpleTestCase",
        "Unbound serializer or Django base",
    )
    check(
        all(
            k not in {"int", "str", "bool", "TypeError", "list"}
            and (
                n.split(".")[0]
                in {"__future__", "typing", "enum", "dataclasses", "django", "rest_framework"}
                or k == export
            )
            for k, n in env.items()
        ),
        "Other test import",
    )
    models = {}
    known = {"int", "str", "bool"}
    for c in classes:
        check(
            isinstance(c, ast.ClassDef) and c.name not in known | env.keys(),
            "Rebound test class or competing initializer",
        )
        if c is cls:
            continue
        check(not (c.keywords or c.type_params), "Dynamic class creation")
        if c.bases:
            plain(c, "enum.Enum")
            check(
                env["enum"] == "enum"
                and all(
                    isinstance(x.value, ast.Constant) and not name(only(x.targets)).startswith("_")
                    for x in body(c)
                ),
                "Custom enum initialization",
            )
        else:
            check(
                ast.unparse(only(c.decorator_list)) == "da.dataclass",
                "Unsupported data model decorator",
            )
            fields = set()
            for f in body(c):
                check(
                    isinstance(f, ast.AnnAssign)
                    and f.simple
                    and not name(f.target).startswith("_")
                    and f.target.id not in known | env.keys()
                    and f.target.id not in fields
                    and ast.unparse(f.value) == "da.field(default=None)",
                    "Model descriptor or dynamic default",
                )
                annotation = f.annotation
                if isinstance(annotation, ast.Subscript):
                    args = (
                        annotation.slice.elts
                        if isinstance(annotation.slice, ast.Tuple)
                        else [annotation.slice]
                    )
                    check(
                        (env[name(annotation.value)], len(args))
                        in {("typing.List", 1), ("typing.Dict", 2)}
                        and all(name(a) in known for a in args),
                        "Invalid collection annotation",
                    )
                else:
                    check(name(annotation) in known, "Unresolved field annotation")
                fields.add(f.target.id)
            models[c.name] = fields
        known.add(c.name)
    return models, env


def validation(fn, export, models, env):
    local, *stmts = body(fn)
    plain(local, export)
    check(
        local.name not in models.keys() | env.keys() | {"self", "TypeError"}, "Shadowed serializer"
    )
    meta = only(n for n in body(local) if isinstance(n, ast.ClassDef))
    plain(meta)
    check(meta.name == "Meta", "No serializer metadata")
    for s in body(local):
        if s is meta:
            continue
        k, v = assigned(s)
        check(
            not k.startswith("_")
            and k
            not in {
                "fields",
                "model",
                "Meta",
                "get_fields",
                "is_valid",
                "get_field_names",
                "get_default_field_names",
                "run_validation",
                "to_internal_value",
                "_writable_fields",
            }
            and env.get("fields") == "rest_framework.fields"
            and ast.unparse(v) == "fields.CharField(required=False)",
            "Overridden provider or lazy field",
        )
    data = {}
    for s in body(meta):
        k, v = assigned(s)
        check(
            k not in data
            and k in {"model", "fields", "exclude", "extra_kwargs", "read_only_fields"}
            and (k == "model" or literal(v)),
            "Dynamic model metadata",
        )
        data[k] = v
    check(
        name(data["model"]) in models
        and (
            (
                "fields" in data
                and ast.unparse(data["fields"]) == "'__all__'"
                and "exclude" not in data
            )
            or "fields" not in data
            and isinstance(data.get("exclude"), (ast.List, ast.Tuple))
        ),
        "Explicit field selection or rejection before defaults",
    )
    client, call = assigned(stmts.pop(0))
    if name(call.func) != local.name:
        check(
            client not in env.keys() | models.keys() | {local.name, "self", "TypeError"}
            and name(call.func) == name(data["model"])
            and literal(call, models),
            "Construction before validation",
        )
        instance = client
        client, call = assigned(stmts.pop(0))
        check(name(only(call.args)) == instance, "Competing instance")
    else:
        check(not call.args, "Unexpected positional argument")
    args = kw(call)
    check(
        name(call.func) == local.name
        and args.keys() <= {"data", "partial"}
        and isinstance(args.get("data"), ast.Dict)
        and literal(args["data"])
        and ("partial" not in args or ast.unparse(args["partial"]) == "True"),
        "Unverified validation input",
    )
    v = stmts[0]
    if isinstance(v, ast.With):
        manager = only(v.items)
        guard = manager.context_expr
        check(
            not manager.optional_vars
            and not guard.keywords
            and ast.unparse(guard.func) == "self.assertRaisesMessage"
            and len(guard.args) == 2
            and name(guard.args[0]) == "TypeError"
            and isinstance(guard.args[1], ast.Constant)
            and client not in ("self", "TypeError"),
            "Unverified context before validation",
        )
        v = v.body[0]
    check(ast.unparse(v) == client + ".is_valid(raise_exception=True)", "No immediate validation")
    return local, meta, call, v


def provider(cls):
    plain(cls, "serializers.Serializer")
    seen = set()
    for s in body(cls):
        if isinstance(s, ast.Assign):
            k, v = assigned(s)
            check(
                k == "serializer_field_mapping"
                and isinstance(v, ast.Dict)
                and all(isinstance(x, (ast.Name, ast.Attribute)) for x in v.keys + v.values),
                "Dynamic field table",
            )
        else:
            check(
                isinstance(s, ast.FunctionDef)
                and s.name
                not in {
                    "fields",
                    "run_validation",
                    "is_valid",
                    "__new__",
                    "__getattribute__",
                    "__getattr__",
                    "__setattr__",
                    "_writable_fields",
                    "to_internal_value",
                    "__init_subclass__",
                    "__slots__",
                    "validate_empty_values",
                }
                and (
                    s.name == "model"
                    and [ast.unparse(d) for d in s.decorator_list] == ["property"]
                    or s.name != "model"
                    and not s.decorator_list
                ),
                "Overridden validation or property",
            )
            check(
                not (
                    s.returns
                    or s.type_params
                    or s.args.kwonlyargs
                    or any(a.annotation for a in s.args.args)
                    or any(not isinstance(x, ast.Constant) for x in s.args.defaults)
                ),
                "Evaluated header",
            )
            k = s.name
        check(k not in seen, "Competing field provider")
        seen.add(k)
    init, model, build, names, leaf = [
        method(cls, k)
        for k in ("__init__", "model", "get_fields", "get_field_names", "get_default_field_names")
    ]
    for fn, params in zip(
        (init, model, build, names, leaf),
        (
            "self, *args, **kwargs",
            "self",
            "self",
            "self, declared_fields, dataclass_fields",
            "self, declared_fields, dataclass_fields",
        ),
        strict=True,
    ):
        check(ast.unparse(fn.args) == params, "Unsupported invocation signature")
        check(
            not any(
                isinstance(x, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
                for x in ast.walk(fn)
            ),
            "Deferred field construction",
        )
    check(
        match(
            body(init),
            """
        self.allow_nested_updates = kwargs.pop('allow_nested_updates', True)
        self.allow_create = kwargs.pop('allow_create', True)
        super().__init__(*args, **kwargs)
    """,
        ),
        "Serializer constructor",
    )
    guard, get = body(model)
    check(
        isinstance(guard, ast.Assert)
        and ast.unparse(guard.test) == "hasattr(self.Meta, 'model')"
        and ast.unparse(get) == "return self.Meta.model",
        "Other model property",
    )
    a, b, c, d, e = body(build)[:5]
    check(
        match(
            [a, b, c],
            """
        declared_fields = copy.deepcopy(self._declared_fields)
        dataclass_fields = {f.name: f for f in da.fields(self.model)}
        depth = getattr(self.Meta,'depth',0)
    """,
        )
        and ast.unparse(d.test) == "depth is not None"
        and not d.orelse
        and len(d.body) == 2
        and [ast.unparse(x.test) for x in d.body if isinstance(x, ast.Assert)]
        == ["depth >= 0", "depth <= 5"]
        and ast.unparse(e)
        == "field_names = self.get_field_names(declared_fields, dataclass_fields)",
        "Unsupported field assembly before dispatch",
    )
    p, q, r, s, u, v, w, x, y = body(names)[:9]
    check(
        match(
            [p, q],
            """
        fields=getattr(self.Meta,'fields',None)
        exclude=getattr(self.Meta,'exclude',None)
    """,
        )
        and [ast.unparse(f.test) for f in (r, s, u, v, w, x)]
        == [
            "fields and fields != serializers.ALL_FIELDS and (not isinstance(fields, "
            "(list, tuple)))",
            "exclude and (not isinstance(exclude, (list, tuple)))",
            "not (fields and exclude)",
            "not (fields is None and exclude is None)",
            "fields == serializers.ALL_FIELDS",
            "fields is not None",
        ]
        and all(isinstance(z, ast.If) and not z.orelse for z in (r, s, w, x))
        and all(isinstance(z, ast.Assert) for z in (u, v))
        and match(w.body, "fields=None")
        and ast.unparse(y)
        == "fields = self.get_default_field_names(declared_fields, dataclass_fields)",
        "Unknown metadata guard or early exit",
    )
    for f in (leaf, names, build, model):
        for n in ast.walk(f):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                check(
                    n.id
                    not in {
                        "self",
                        "getattr",
                        "hasattr",
                        "copy",
                        "isinstance",
                        "serializers",
                        "list",
                        "tuple",
                        "da",
                    },
                    "Shadowed builtin or receiver",
                )
    op = only(body(leaf))
    check(
        isinstance(op, ast.Return) and collection(op.value, "dataclass_fields"),
        "Unsupported collection expression",
    )
    return init, get, b, e, y, op.value


def path(rev, sid, target):
    t, test = sid.split("::")
    p, local = target.split("::")
    export, fn = local.split(".")
    check(fn == "get_default_field_names", "Other edited operation")
    current = rev.node(sid)
    root = rev.node(sid.split(".py::")[0] + ".py::" + test.split(".")[0])
    plain(root, "SimpleTestCase")
    check(
        all(
            isinstance(x, ast.FunctionDef)
            and x.name.startswith("test")
            and ast.unparse(x.args) == "self"
            and not x.decorator_list
            and not x.returns
            for x in body(root)
        ),
        "Custom setup or test delivery",
    )
    steps = [
        event(
            "test",
            sid,
            current,
            "Isolated synchronous SimpleTestCase under Django and DRF contract.",
        ),
        *boot(rev, t),
    ]
    models, env = models_before(rev, t, root, export, p[:-3].replace("/", "."))
    local, meta, call, v = validation(current, export, models, env)
    check(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
            or isinstance(n, ast.Name)
            and isinstance(n.ctx, ast.Store)
            and n.id in models.keys() | env.keys() | {"TypeError"}
            for stmt in current.body
            if stmt is not local
            for n in ast.walk(stmt)
        ),
        "Rebinding or deferred test",
    )
    imports, defs = statements(body(rev.tree(p)))
    check(
        imports.get("serializers") == "rest_framework.serializers"
        and imports.get("da") == "dataclasses"
        and imports.get("copy") == "copy"
        and not imports.keys()
        & {"list", "tuple", "getattr", "hasattr", "isinstance", "property", "super", export},
        "Rebound framework dependency",
    )
    cls = only(defs)
    check(cls.name == export, "Competing serializer definition")
    init, get, b, e, y, op = provider(cls)
    origin = p + "::" + export + "."
    steps.extend(
        [
            event(
                "definition",
                sid,
                local,
                "Serializer subclass with one statically selected Meta model.",
            ),
            event("constructor", sid, call, "Mapping supplied as data, no many=True dispatch."),
            event(
                "constructor",
                origin + "__init__",
                init,
                "Constructor delegates to ordinary DRF serializer initialization.",
            ),
            event(
                "invocation", sid, v, "DRF validation requests writable fields from the mapping."
            ),
            event("receiver", origin + "model", get, "Meta selects a plain dataclass."),
            event(
                "allocation", origin + "get_fields", b, "Concrete dictionary of dataclass fields."
            ),
            event(
                "invocation",
                origin + "get_fields",
                e,
                "Dispatch to the inherited field-name provider.",
            ),
            event(
                "guard",
                origin + "get_field_names",
                y,
                "Valid all-fields or exclusion path enters default construction.",
            ),
            event(
                "operation",
                target,
                op,
                "Evaluate "
                + str(collection(op, "dataclass_fields"))
                + " over the field dictionary. No equivalence or result claim.",
            ),
        ]
    )
    return steps

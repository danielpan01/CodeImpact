"""Bypass an edited bytes-only field arm for an isolated generic allocation.

The useful invariant is one unaliased reader constructor, one provider use
outside the provider, and recursion passing only a declared field or its
list element type. Unknown types or uses void the entire proof.
"""

import ast
from dataclasses import dataclass, field

from codeimpact.analyzer import import_targets
from codeimpact.partial_bindings import audit, dotted
from scripts.argument_syntax import body, one
from scripts.lifecycle_bypass import bypass, surface
from scripts.lifecycle_ir import event, valid_name
from scripts.scope_companion import check
from scripts.semantic_pattern import contract

LIBRARIES = {
    "__future__",
    "dataclasses",
    "collections",
    "struct",
    "inspect",
    "random",
    "typing",
    "enum",
    "pytest",
}
PRIMITIVES = {"type", "int", "float", "str", "list", "bytes", "dict", "tuple", "bool"}
TYPING = {"Annotated", "Generic", "TypeVar", "NewType", "get_args", "get_origin", "Final"}


def explicit(rev, p, n):
    return one(
        full
        for s in rev.tree(p).body
        if isinstance(s, (ast.Import, ast.ImportFrom))
        for local, full in import_targets(s, p, rev.modules)[0]
        if local == n
    )


def binding(rev, path, key, seen=()):
    """One explicit chain or a wildcard from a module declaring scalar NewTypes."""
    check(valid_name(key) and len(seen) < 6 and path not in seen, "Type binding limit")
    if key in PRIMITIVES:
        check(not rev.names(path).counts[key], "Shadowed primitive")
        return key
    scope = rev.names(path)
    if scope.wildcard and not scope.counts[key]:
        wildcard = one(
            n
            for n in rev.tree(path).body
            if isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names)
        )
        target = rev.modules[import_targets(wildcard, path, rev.modules)[1][0]]
        check(
            not rev.names(target).wildcard and not rev.names(target).counts["__all__"],
            "Unresolved export list",
        )
        return binding(rev, target, key, (*seen, path))
    check(scope.counts[key] == 1 and key not in scope.blocked, "Missing or competing type binding")
    for s in rev.tree(path).body:
        if isinstance(s, ast.ClassDef) and s.name == key:
            return path + "::" + key
        if isinstance(s, ast.Assign) and len(s.targets) == 1 and dotted(s.targets[0]) == key:
            x = s.value
            check(
                isinstance(x, ast.Call)
                and dotted(x.func) == "NewType"
                and explicit(rev, path, "NewType") == "typing.NewType"
                and len(x.args) == 2
                and isinstance(x.args[0], ast.Constant)
                and x.args[0].value == key
                and dotted(x.args[1]) in {"int", "float"}
                and not x.keywords,
                "Unverified scalar declaration",
            )
            return dotted(x.args[1])
    full = explicit(rev, path, key)
    mod, _, member = full.rpartition(".")
    if mod in LIBRARIES:
        return full
    return binding(rev, rev.modules[mod], member, (*seen, path))


def inert(value):
    """Literal and type declaration grammar. Compute no annotations."""
    if value is None:
        return
    for n in ast.walk(value):
        check(
            isinstance(
                n,
                (
                    ast.Name,
                    ast.Constant,
                    ast.Attribute,
                    ast.Load,
                    ast.Subscript,
                    ast.Tuple,
                    ast.Dict,
                    ast.List,
                    ast.BinOp,
                    ast.BitOr,
                ),
            )
            and not (isinstance(n, ast.BinOp) and not isinstance(n.op, ast.BitOr)),
            "Active initializer or annotation",
        )


def header(s, rev, path):
    check(not s.type_params and not s.decorator_list, "Wrapped declaration")
    deferred = any(
        isinstance(n, ast.ImportFrom)
        and n.module == "__future__"
        and any(a.name == "annotations" for a in n.names)
        for n in rev.tree(path).body
    )
    if not deferred:
        for v in [s.returns, *(a.annotation for a in ast.walk(s.args) if isinstance(a, ast.arg))]:
            if v is None:
                continue
            for n in ast.walk(v):
                if isinstance(n, ast.Name):
                    check(
                        n.id in PRIMITIVES
                        or rev.resolve(path, n.id, before=s.lineno).value.kind == "class",
                        "Unknown eager type",
                    )
                if isinstance(n, ast.Subscript):
                    check(
                        dotted(n.value) in {"tuple", "list", "dict"}, "Unknown eager subscription"
                    )
                check(
                    not isinstance(n, ast.Attribute)
                    and not (isinstance(n, ast.Constant) and n.value is not None),
                    "Unknown forward reference",
                )
    for x in [
        s.returns,
        *(a.annotation for a in ast.walk(s.args) if isinstance(a, ast.arg)),
        *s.args.defaults,
        *s.args.kw_defaults,
    ]:
        inert(x)
        if x:
            check(
                all(
                    not (
                        isinstance(v, ast.Constant)
                        and isinstance(v.value, str)
                        and not valid_name(v.value)
                    )
                    for v in ast.walk(x)
                ),
                "Invalid forward annotation",
            )


def policies(rev, paths, caller):
    for path in paths:
        names = rev.names(path)
        check(not (names.counts.keys() & PRIMITIVES), "Shadowed builtin")
        for s in body(rev.tree(path)):
            if isinstance(s, (ast.Import, ast.ImportFrom)):
                check(not any(a.asname for a in s.names), "Unresolved import alias")
                if path == caller and isinstance(s, ast.ImportFrom):
                    check(
                        s.module != "__future__" and not names.wildcard,
                        "Deferred or wildcard field declaration",
                    )
                for local, full in import_targets(s, path, rev.modules)[0]:
                    if local in TYPING:
                        check(
                            binding(rev, path, local) == "typing." + local,
                            "Shadowed typing construct",
                        )
                    if local == "*":
                        mod = rev.modules[full.rpartition(".")[0]]
                        other = rev.names(mod)
                        overlap = names.counts.keys() & other.counts.keys()
                        check(
                            not other.wildcard
                            and not other.counts["__all__"]
                            and overlap <= {"NewType"}
                            and all(
                                explicit(rev, q, "NewType") == "typing.NewType"
                                for q in (mod, path)
                                if overlap
                            )
                            and all(
                                isinstance(x, (ast.ImportFrom, ast.Assign))
                                for x in body(rev.tree(mod))
                            ),
                            "Competing wildcard binding",
                        )
                continue
            if isinstance(s, ast.FunctionDef):
                header(s, rev, path)
                check(not s.name.startswith(("pytest_", "setup_", "teardown_")), "Setup hook")
                continue
            if isinstance(s, ast.ClassDef):
                check(
                    not s.keywords and not s.type_params and len(s.bases) <= 1,
                    "Dynamic class definition",
                )
                if s.decorator_list:
                    check(
                        not s.bases
                        and binding(rev, path, dotted(one(s.decorator_list)))
                        == "dataclasses.dataclass",
                        "Unknown dataclass decoration",
                    )
                if s.bases:
                    inert(s.bases[0])
                    check(
                        dotted(s.bases[0]) == "Enum"
                        or (
                            isinstance(s.bases[0], ast.Subscript)
                            and dotted(s.bases[0].value) == "Generic"
                        ),
                        "Unknown base",
                    )
                for child in body(s):
                    if isinstance(child, ast.FunctionDef):
                        check(
                            path != caller
                            and not s.decorator_list
                            and (
                                not child.name.startswith("__")
                                or child.name in {"__init__", "__len__", "__bool__", "__lshift__"}
                            ),
                            "Special method, setup or descriptor",
                        )
                        header(child, rev, path)
                    else:
                        check(isinstance(child, (ast.AnnAssign, ast.Assign)), "Active class body")
                        inert(getattr(child, "annotation", None))
                        inert(child.value)
                continue
            check(
                path != caller and isinstance(s, (ast.Assign, ast.AnnAssign)), "Active module body"
            )
            inert(getattr(s, "annotation", None))
            if isinstance(s.value, ast.Call):
                check(
                    dotted(s.value.func) in {"TypeVar", "NewType"}
                    and all(isinstance(x, (ast.Name, ast.Constant)) for x in s.value.args)
                    and not s.value.keywords,
                    "Unknown type constructor",
                )
            else:
                inert(s.value)


def scalar_fields(rev, path, cls, seen=()):
    """Prove every field, recursively, including list-of-structure types."""
    check(
        cls.name not in seen
        and len(seen) < 6
        and len(body(cls)) <= 32
        and binding(rev, path, dotted(one(cls.decorator_list))) == "dataclasses.dataclass",
        "Non-plain or recursive dataclass",
    )
    blocked = []
    checks = 0
    for row in body(cls):
        check(
            isinstance(row, ast.AnnAssign)
            and isinstance(row.target, ast.Name)
            and row.value is None
            and row.simple
            and row.target.id not in blocked,
            "Computed field or duplicate declaration",
        )
        ann = row.annotation
        for n in ast.walk(ann):
            if isinstance(n, ast.Name):
                check(n.id not in blocked, "Class-local type shadow")
        blocked.append(row.target.id)
        checks += 1
        if isinstance(ann, ast.Subscript):
            check(
                binding(rev, path, dotted(ann.value)) == "typing.Annotated"
                and isinstance(ann.slice, ast.Tuple),
                "Unknown annotation",
            )
            arg, length = ann.slice.elts
            check(
                isinstance(length, ast.Constant)
                and type(length.value) is int
                and 0 < length.value <= 4096,
                "Unknown field length",
            )
            check(dotted(arg) != "bytes", "Annotated bytes field can reach the edit")
            check(
                isinstance(arg, ast.Subscript) and dotted(arg.value) == "list",
                "Unproved annotated argument",
            )
            ann = arg.slice
            if isinstance(ann, ast.Subscript):
                # A nested list of annotated integer lists gets rejected by this grammar.
                sub, dimension = ann.slice.elts
                check(
                    binding(rev, path, dotted(ann.value)) == "typing.Annotated"
                    and isinstance(sub, ast.Subscript)
                    and dotted(sub.value) == "list"
                    and dotted(sub.slice) in {"int", "float"}
                    and isinstance(dimension, ast.Constant)
                    and type(dimension.value) is int
                    and 0 < dimension.value <= 4096,
                    "Unknown list element",
                )
                continue
        key = binding(rev, path, dotted(ann))
        if key not in {"int", "float"}:
            check(key.startswith(path + "::"), "Nonlocal or unsupported field type")
            nested = rev.definition(key)
            check(nested.end_lineno < cls.lineno, "Late nested field binding")
            checks += scalar_fields(rev, path, nested, (*seen, cls.name))
        check(checks <= 64, "Nested field budget")
    return checks


def marker(node, gate):
    if node is gate:
        return ("guard", ast.dump(gate.test), tuple(ast.dump(n) for n in gate.orelse))
    if isinstance(node, ast.AST):
        return (type(node), tuple(marker(v, gate) for _, v in ast.iter_fields(node)))
    if isinstance(node, list):
        return tuple(marker(v, gate) for v in node)
    return type(node), node


@dataclass
class Shape:
    gate: object
    calls: set
    checked: dict = field(default_factory=dict)
    operation: object = None


def descriptor(rev, target):
    rev.clean()
    path = target.partition("::")[0]
    fn = rev.definition(target)
    arg = one(fn.args.args).arg
    check(
        not (fn.args.kwonlyargs or fn.args.vararg or fn.args.kwarg or fn.args.posonlyargs),
        "Dynamic descriptor arguments",
    )
    for key, origin in [
        ("fields", "dataclasses"),
        ("get_args", "typing"),
        ("get_origin", "typing"),
        ("Annotated", "typing"),
    ]:
        check(explicit(rev, path, key) == origin + "." + key, "Unverified field accessor")
    loop = one(n for n in body(fn) if isinstance(n, ast.For))
    column = loop.target.id
    contract([ast.Expr(value=loop.iter)], "fields(role_model)", model=arg)
    check(len(loop.body) == 1 and not loop.orelse, "Unknown descriptor iteration")
    selection = loop.body[0]
    for _ in range(3):
        if (
            isinstance(selection.test, ast.Compare)
            and dotted(selection.test.comparators[0]) == "Annotated"
        ):
            break
        selection = one(selection.orelse)
    contract(
        [ast.Expr(value=selection.test)], "get_origin(role_field.type) == Annotated", field=column
    )
    names = contract(selection.body[:1], "role_args = get_args(role_field.type)", field=column)
    gate = selection.body[-1]
    names = contract([ast.Expr(value=gate.test)], "role_item == bytes", **names)
    defs = one(
        n
        for n in selection.body[1:-1]
        if isinstance(n, ast.Assign) and dotted(one(n.targets)) == names["item"]
    )
    contract([defs], "role_item = role_args[0]", **names)
    local = audit(fn.body, local=True)
    check(
        local.counts[arg] == 0
        and all(local.counts[x] == 1 for x in names.values())
        and not (local.counts.keys() & {"bytes", "fields", "get_args", "get_origin", "Annotated"})
        and arg not in names.values()
        and set(names.values()).isdisjoint(local.blocked),
        "Competing field binding",
    )
    recursion = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Call) and dotted(n.func) == fn.name:
            x = one(n.args)
            check(not n.keywords, "Computed recursion")
            if dotted(x) != column + ".type":
                # Only a list element recovered directly from this field's type arguments.
                list_type = x.id
                assignments = [s for s in gate.orelse[0].body if isinstance(s, ast.Assign)]
                data = contract(
                    assignments[:2],
                    """
                    role_items = get_args(role_item)
                    role_element = role_items[0]
                """,
                    element=list_type,
                    item=names["item"],
                )
                check(all(local.counts[k] == 1 for k in data.values()), "Ambiguous recursive field")
            recursion.add(n.func)
    return Shape(gate, recursion)


def prepare(revs, target):
    shapes = [descriptor(r, target) for r in revs]
    a, b = [marker(r.definition(target), s.gate) for r, s in zip(revs, shapes, strict=True)]
    check(
        a == b and all(1 <= len(s.gate.body) <= 2 for s in shapes), "Edit outside guarded bytes arm"
    )
    old, new = (s.gate.body for s in shapes)
    if len(old) == len(new):
        changed = one(
            i for i, (x, y) in enumerate(zip(old, new, strict=True)) if ast.dump(x) != ast.dump(y)
        )
        for shape in shapes:
            shape.operation = shape.gate.body[changed]
    else:
        check(
            len(old) == 1
            and len(new) == 2
            and all(isinstance(x, ast.Assign) for x in old + new)
            and ast.dump(old[0]) != ast.dump(new[-1])
            and ast.dump(one(old[0].targets)) == ast.dump(one(new[-1].targets)),
            "Ambiguous field operation",
        )
        for shape in shapes:
            shape.operation = shape.gate.body[-1]
    return shapes


def enum_projection(rev, path, call):
    """A direct member-to-literal mapping has no reader or descriptor dispatch."""
    owner = call.func.value
    check(
        not call.args and not call.keywords and isinstance(owner, ast.Attribute),
        "Unknown projection arguments",
    )
    key = rev.resolve(path, owner.value.id).value
    check(key.kind == "class", "Unverified enum")
    p = key.key.partition("::")[0]
    cls = rev.definition(key.key)
    check(
        dotted(one(cls.bases)) == "Enum" and explicit(rev, p, "Enum") == "enum.Enum",
        "Non-enum method",
    )
    action = rev.definition(key.key + "." + call.func.attr)
    check(
        not action.decorator_list
        and not action.args.kwonlyargs
        and not action.args.defaults
        and not action.args.posonlyargs,
        "Unknown enum signature",
    )
    receiver = one(action.args.args).arg
    members = {
        one(n.targets).id
        for n in body(cls)
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)
    }
    check(owner.attr in members, "Missing enum member")
    *branches, stop = body(action)
    check(len(branches) <= 16, "Enum branch limit")
    contract([stop], "raise Exception(ANY_CONSTANT)")
    for branch in branches:
        roles = contract(
            [branch],
            """
           if role_obj == role_enum.role_member:
               return ANY_CONSTANT
        """,
            obj=receiver,
            enum=cls.name,
        )
        check(roles["member"] in members, "Unknown enum case")


def allocation(rev, sid, target):
    fn = rev.definition(sid)
    path = sid.partition("::")[0]
    check(
        not fn.decorator_list
        and not (
            fn.args.args
            or fn.args.posonlyargs
            or fn.args.kwonlyargs
            or fn.args.vararg
            or fn.args.kwarg
        ),
        "Test setup or fixture dependency",
    )
    row = body(fn)[0]
    if isinstance(row, ast.With):
        check(
            dotted(one(row.items).context_expr.func) == "pytest.raises"
            and explicit(rev, path, "pytest") == "pytest",
            "Unresolved context manager",
        )
        row = one(row.body)
    check(isinstance(row, ast.Assign) and isinstance(row.value, ast.Call), "No direct allocation")
    local = one(row.targets).id
    alloc = row.value
    receiver = alloc.func.value
    source = receiver.func
    check(
        not alloc.args
        and not alloc.keywords
        and not receiver.keywords
        and len(receiver.args) <= 1
        and isinstance(source, ast.Subscript)
        and isinstance(source.value, ast.Name),
        "Unknown generic allocation",
    )
    cls = source.value.id
    record = source.slice.id
    roles = audit(fn.body, local=True)
    check(
        not (roles.counts.keys() & {cls, record}) and roles.counts[local] == 1,
        "Reassigned generic receiver",
    )
    reader = rev.resolve(path, cls).value
    record_class = rev.definition(path + "::" + record)
    check(
        reader.kind == "class" and isinstance(record_class, ast.ClassDef),
        "Unresolved allocation type",
    )
    count = scalar_fields(rev, path, record_class)
    check(count > 0, "No known field")
    for n in ast.walk(fn):
        if isinstance(n, ast.Call) and n not in (alloc, receiver):
            key = dotted(n.func)
            if key in {"len", "range", "enumerate", "str", "isinstance"}:
                check(not rev.names(path).counts[key], "Shadowed ordinary operation")
            elif key in {"randint", "randbytes", "struct.pack", "pytest.raises"}:
                base = key.partition(".")[0]
                expected = "random." + base if base in {"randint", "randbytes"} else base
                check(explicit(rev, path, base) == expected, "Unverified external operation")
            elif isinstance(n.func, ast.Attribute) and dotted(n.func.value) == local:
                check(
                    n.func.attr != alloc.func.attr and not n.func.attr.startswith("__"),
                    "Second allocation",
                )
            elif isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Attribute):
                enum_projection(rev, path, n)
            else:
                check(
                    isinstance(n.func, ast.Attribute)
                    and n.func.attr == "startswith"
                    and isinstance(n.func.value, ast.Call)
                    and dotted(n.func.value.func) == "str",
                    "Independent helper or allocation",
                )
        if isinstance(n, ast.Name) and n.id == cls:
            check(n is source.value, "Additional reader use")
        if isinstance(n, ast.Attribute):
            check(isinstance(n.ctx, ast.Load), "Receiver mutation")
    return fn, alloc, reader.key, record_class, count


def channel(rev, caller, paths, reader, method, target, shape):
    """Account for every read of the descriptor, including uses outside the chosen graph path."""
    path, _, clsname = reader.partition("::")
    origin, _, func = target.partition("::")
    check(
        origin in paths
        and path in paths
        and origin != path
        and rev.resolve(path, func).value.key == target,
        "Unverified descriptor import",
    )
    check(
        explicit(rev, path, "Generic") == "typing.Generic"
        and explicit(rev, path, "TypeVar") == "typing.TypeVar",
        "Unverified generic base",
    )
    cls = rev.definition(reader)
    base = one(cls.bases)
    check(
        dotted(base.value) == "Generic" and isinstance(base.slice, ast.Name), "Unknown generic base"
    )
    var = base.slice.id
    declaration = one(
        n
        for n in rev.tree(path).body
        if isinstance(n, ast.Assign) and dotted(one(n.targets)) == var
    )
    check(
        dotted(declaration.value.func) == "TypeVar" and one(declaration.value.args).value == var,
        "Unknown generic parameter",
    )
    owner = reader + "." + method
    allocator = rev.definition(owner)
    obj = one(allocator.args.args).arg
    stored = contract(
        body(allocator)[:1], "role_self.role_data = role_self.__orig_class__.__args__[0]", self=obj
    )["data"]
    call = one(n for n in ast.walk(allocator) if isinstance(n, ast.Call) and dotted(n.func) == func)
    check(
        not call.keywords
        and dotted(one(call.args)) == obj + "." + stored
        and not rev.locals(allocator).counts[func]
        and not rev.locals(allocator).counts[obj]
        and obj != func,
        "Different descriptor argument",
    )
    pre = body(allocator)
    index = one(i for i, n in enumerate(pre) if isinstance(n, ast.Assign) and n.value is call)
    check(index in (1, 2), "Unknown prerequisite before field read")
    if index == 2:
        check(
            explicit(rev, path, "inspect") == "inspect"
            and explicit(rev, path, "is_dataclass") == "dataclasses.is_dataclass",
            "Unknown allocation predicate",
        )
        contract(
            pre[1:2],
            """
            if (not inspect.isclass(role_self.role_data) or
                not is_dataclass(role_self.role_data) or role_self.role_data is None):
                raise Exception(ANY_CONSTANT)
        """,
            self=obj,
            data=stored,
        )
    check(
        not (
            rev.writes
            & {
                "__orig_class__",
                "__args__",
                "__annotations__",
                "__dataclass_fields__",
                "type",
                method,
                "__class_getitem__",
                "get_args",
                "get_origin",
                "is_dataclass",
                "fields",
                "isclass",
            }
        ),
        "Runtime class or field mutation",
    )
    for p in paths:
        for n in rev.walk(p):
            if isinstance(n, ast.Name):
                if n.id == func:
                    check(n is call.func or n in shape.calls, "Independent descriptor use")
                if n.id == clsname and p != caller:
                    check(
                        p == path
                        and any(
                            n in ast.walk(s.returns)
                            for s in cls.body
                            if isinstance(s, ast.FunctionDef) and s.returns
                        ),
                        "Independent reader reference",
                    )
            if isinstance(n, ast.Attribute):
                check(
                    n.attr
                    not in {
                        func,
                        clsname,
                        "__dataclass_fields__",
                        "__annotations__",
                        "__setattr__",
                        "__delattr__",
                    },
                    "Alternate descriptor or reflection",
                )
                if p != caller:
                    check(n.attr != method, "Independent allocation")
            if isinstance(n, ast.Call) and dotted(n.func) == "getattr":
                check(
                    len(n.args) == 2
                    and dotted(n.args[1]) is not None
                    and dotted(n.args[1]).endswith(".name")
                    and p not in {origin, path, caller},
                    "Reflective dependency",
                )
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                check(n in rev.tree(p).body, "Late import")
            if isinstance(n, ast.Subscript) and not isinstance(n.ctx, ast.Load):
                check(p == origin and isinstance(n.value, ast.Name), "Possible indirect mutation")
    return owner, call


def inspect_side(rev, sid, target, shape):
    caller = sid.partition("::")[0]
    paths = surface(rev, caller, LIBRARIES)
    if caller not in shape.checked:
        policies(rev, paths, caller)
    fn, alloc, reader, record, count = allocation(rev, sid, target)
    key = (caller, reader, alloc.func.attr)
    if key not in shape.checked:
        shape.checked[key] = channel(rev, caller, paths, reader, alloc.func.attr, target, shape)
        shape.checked[caller] = True
    owner, call = shape.checked[key]
    return dict(
        target=target,
        fields=count,
        imports=paths,
        steps=[
            event("test", sid, fn, "No fixtures or active collection hooks"),
            event(
                "constructor",
                sid,
                alloc,
                f"Allocate {reader.partition('::')[2]} for {record.name} only",
            ),
            event(
                "field",
                caller + "::" + record.name,
                record,
                f"{count} declared fields including nested records, no annotated bytes",
            ),
            event(
                "method", owner, call, "Only the original generic argument reaches the descriptor"
            ),
            event(
                "bypass", target, shape.gate.test, "No field can satisfy the annotated bytes guard"
            ),
            event("operation", target, shape.operation, "Changed assignment is inside that guard"),
        ],
    )


def inspect(pair, report, supplemental):
    candidates = [
        c.symbol
        for c in report.changes
        if c.status == "modified"
        and c.symbol.partition("::")[2] != "<module>"
        and "." not in c.symbol.partition("::")[2]
        and all(
            token in pair.head.files.get(c.path, "")
            for token in ("get_args", "get_origin", "Annotated", "bytes", "fields")
        )
    ]
    if len(candidates) != 1:
        return {}
    return bypass(
        pair,
        report,
        supplemental,
        "fields",
        candidates[0],
        prepare,
        inspect_side,
        "Only unrelated declared fields reach this descriptor. The bytes arm is excluded.",
    )

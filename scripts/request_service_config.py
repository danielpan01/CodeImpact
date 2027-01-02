"""Closed registration effects for Pyramid configuration and Wired registry setup."""

import ast
from dataclasses import dataclass
from types import MappingProxyType

from scripts.relay_delivery_syntax import body
from scripts.request_service_syntax import (
    CRITICAL,
    declaration,
    exact,
    kw,
    one_statement,
    simple_name,
    string,
)
from scripts.wsgi_sources import (
    dotted,
    lexical,
    ordinary,
    path_id,
    plain_assignment,
    require,
    site,
)


def function_site(index, p, fn, phase, node):
    return site(index, phase, path_id(p, fn.name), node)


def field_write(s, receiver):
    require(type(s) is ast.Assign and len(s.targets) == 1, "constructor side effect")
    dest = s.targets[0]
    require(
        type(dest) is ast.Attribute
        and dotted(dest.value) == receiver
        and not dest.attr.startswith("_"),
        "field identity",
    )
    return dest.attr


def constructor(cls, argc):
    """Plain positional value wrappers only, no execution of the stored callback."""
    methods = ordinary(cls)
    if "__init__" not in methods:
        require(argc == 0, "constructor missing")
        return
    init = methods["__init__"]
    this, *args = declaration(init, argc + 1)
    writes = set()
    for stmt in body(init):
        name = field_write(stmt, this)
        require(
            name not in writes and name not in methods and simple_name(stmt.value) in args,
            "wrapper value or method replacement",
        )
        writes.add(name)


def token_class(index, p, key):
    cls = index.bindings[p][key]
    require(
        type(cls) is ast.ClassDef
        and len(cls.bases) == 1
        and index.external(p, cls.bases[0]) == "zope.interface.Interface"
        and all(type(s) is ast.Pass for s in body(cls)),
        "unknown utility interface",
    )


def created(index, p, node):
    require(
        type(node) is ast.Call
        and not node.args
        and not node.keywords
        and index.external(p, node.func)
        in {"wired.ServiceRegistry", "wired.container.ServiceRegistry"},
        "unverified registry allocation",
    )


@dataclass(frozen=True)
class Registration:
    name: str
    path: str
    fn: ast.FunctionDef
    node: ast.Call
    cached: bool


@dataclass(frozen=True)
class Setup:
    path: str
    entry: ast.FunctionDef
    methods: tuple
    directives: MappingProxyType
    utility: str
    proof: tuple


def install(index, p, fn):
    """Only the captured registry and interface may flow into the config action."""
    lexical(fn, index.bindings[p])
    c, v = declaration(fn, 2)
    nested, description, attach, action = body(fn)
    declaration(nested, 0)
    require(type(nested) is ast.FunctionDef and nested.name not in {c, v}, "action ownership")
    stmt = one_statement(nested)
    require(type(stmt) is ast.Expr, "action statement")
    obj, token = exact(stmt.value, c + ".registry.registerUtility", 2)
    require(simple_name(obj) == v, "substituted provider")
    key = simple_name(token)
    token_class(index, p, key)
    info = plain_assignment(description)
    require(
        info not in {c, v, nested.name}
        and type(description.value) is ast.Call
        and dotted(description.value.func) == c + ".introspectable"
        and not description.value.args,
        "unknown introspection",
    )
    fields = kw(description.value, {"category_name", "discriminator", "title", "type_name"})
    require(
        len(fields) == 4 and all(type(string(x)) is str for x in fields.values()),
        "dynamic introspection",
    )
    require(
        type(attach) is ast.Assign
        and len(attach.targets) == 1
        and type(attach.targets[0]) is ast.Subscript
        and dotted(attach.targets[0].value) == info
        and type(string(attach.targets[0].slice)) is str
        and simple_name(attach.value) == v,
        "introspection escape",
    )
    require(
        type(action) is ast.Expr
        and type(action.value) is ast.Call
        and dotted(action.value.func) == c + ".action",
        "missing configuration action",
    )
    tag, callback = action.value.args
    options = kw(action.value, {"introspectables", "order"})
    (value,) = options["introspectables"].elts
    require(
        type(options["introspectables"]) is ast.Tuple
        and simple_name(value) == info
        and string(tag) == string(fields["discriminator"])
        and simple_name(callback) == nested.name
        and index.external(p, options["order"]) == "pyramid.config.PHASE2_CONFIG",
        "action order",
    )
    return key, [
        function_site(index, p, fn, "configuration action", action.value),
        site(index, "utility install", path_id(p, fn.name + "." + nested.name), stmt.value),
    ]


def read_setup(index, package):
    # This index belongs to a single revision of a single proof pass.
    if package not in index.registrations:
        index.registrations[package] = _read_setup(index, package)
    return index.registrations[package]


def _read_setup(index, package):
    """Immutable registration inputs only. Neither activation nor cache hits follow."""
    p, entry = index.entry(package)
    (c,) = declaration(entry, 1)
    lexical(entry, index.bindings[p])
    methods = []
    directives = {}
    aliases = {c}
    proof = [function_site(index, p, entry, "include callback", entry)]
    utility = None
    require(len(body(entry)) <= 24, "registration budget")
    for stmt in body(entry):
        if type(stmt) is ast.Assign:
            name = plain_assignment(stmt)
            require(
                name not in aliases and simple_name(stmt.value) in aliases,
                "conditional or replaced configuration",
            )
            aliases.add(name)
            proof.append(function_site(index, p, entry, "configuration alias", stmt))
            continue
        require(type(stmt) is ast.Expr and type(stmt.value) is ast.Call, "conditional registration")
        call = stmt.value
        obj, _, api = dotted(call.func).partition(".")
        require(obj in aliases, "registration receiver")
        if api == "add_request_method":
            args = call.args
            opts = kw(call, {"name", "reify"})
            require(
                1 <= len(args) <= 2 and not (len(args) == 2 and "name" in opts),
                "registration arguments",
            )
            q, fn = index.resolve(p, simple_name(args[0]))
            require(type(fn) is ast.FunctionDef and not fn.decorator_list, "provider binding")
            name = (
                string(args[1])
                if len(args) == 2
                else string(opts["name"])
                if "name" in opts
                else fn.name
            )
            require(
                name.isidentifier()
                and not name.startswith("_")
                and name not in CRITICAL
                and not any(x.name == name for x in methods),
                "competing or native request attribute",
            )
            cached = "reify" in opts
            require(
                not cached or type(opts["reify"]) is ast.Constant and opts["reify"].value is True,
                "unverified cache semantics",
            )
            methods.append(Registration(name, q, fn, call, cached))
        elif api == "add_directive":
            token, handler = exact(call, obj + ".add_directive", 2)
            name = string(token)
            require(
                name.isidentifier()
                and name not in directives
                and not name.startswith("_")
                and name
                not in {
                    "include",
                    "action",
                    "add_view",
                    "add_request_method",
                    "make_wsgi_app",
                    "set_root_factory",
                    "commit",
                    "add_directive",
                    "maybe_dotted",
                    "introspectable",
                    "registry",
                },
                "competing directive",
            )
            q, fn = index.resolve(p, simple_name(handler))
            require(
                q == p and type(fn) is ast.FunctionDef and not fn.decorator_list,
                "directive ownership",
            )
            directives[name] = fn
            proof.append(function_site(index, p, entry, "directive registration", call))
        elif api == "registry.registerUtility":
            require(utility is None, "provider replacement")
            instance, key = exact(call, obj + "." + api, 2)
            created(index, p, instance)
            utility = simple_name(key)
            token_class(index, p, utility)
            proof.append(function_site(index, p, entry, "utility install", call))
        else:
            require(utility is None and api in directives, "unresolved setup effect")
            (value,) = exact(call, obj + "." + api, 1)
            created(index, p, value)
            proof.append(function_site(index, p, entry, "registry allocation", call))
            utility, actions = install(index, p, directives[api])
            proof.extend(actions)
    require(utility and methods, "incomplete registration")
    return Setup(p, entry, tuple(methods), MappingProxyType(directives), utility, tuple(proof))


def pure_description(fn):
    """A non-calling name fallback over an inert value or its type."""
    (arg,) = declaration(fn, 1)
    get, guard, end = body(fn)
    label = plain_assignment(get)
    obj, key, default = exact(get.value, "getattr", 3)
    require(
        simple_name(obj) == arg
        and string(key) == "__name__"
        and isinstance(default, ast.Constant)
        and default.value is None
        and type(guard) is ast.If
        and not guard.orelse,
        "effectful service description",
    )
    require(ast.unparse(guard.test) == label + " is None", "description condition")
    (sub,) = guard.body
    require(
        plain_assignment(sub) == label
        and ast.unparse(sub.value) == f"type({arg}).__name__"
        and type(end) is ast.Return
        and simple_name(end.value) == label,
        "description effect",
    )


def directive(index, setup, key):
    identity = (setup.entry, key)
    if identity not in index.effects:
        index.effects[identity] = tuple(_directive(index, setup, key))
    return index.effects[identity]


def _directive(index, setup, key, seen=()):
    """Prove that ordinary service declarations only register a delayed factory.

    Resolve the public directive by its registration, never by a conventional name.
    Accept an optional positional wrapper followed by one factory action.
    """
    require(
        key not in seen and len(seen) < 2 and key in setup.directives,
        "unknown directive or recursion",
    )
    p = setup.path
    fn = setup.directives[key]
    lexical(fn, index.bindings[p])
    c, service, iface, context, name = [a.arg for a in fn.args.args]
    require(
        not fn.args.vararg
        and not fn.args.kwarg
        and len(fn.args.defaults) == 3
        and index.external(p, fn.args.defaults[0]) == "zope.interface.Interface"
        and ast.unparse(fn.args.defaults[1]) == "None"
        and string(fn.args.defaults[2]) == "",
        "directive signature",
    )
    steps = body(fn)
    proof = [function_site(index, p, fn, "service declaration", fn)]

    def normalize(stmt, identifier):
        (arg,) = exact(stmt.value, c + ".maybe_dotted", 1)
        require(
            plain_assignment(stmt) == simple_name(arg) == identifier, "dynamic service resolution"
        )

    normalize(steps[0], service)
    if len(steps) == 3:
        _, make, forward = steps
        ref = plain_assignment(make)
        require(ref not in {c, service, iface, context, name}, "service shadow")
        wrapper = index.bindings[p][simple_name(make.value.func)]
        constructor(wrapper, 1)
        (arg,) = exact(make.value, wrapper.name, 1)
        require(simple_name(arg) == service and type(forward) is ast.Expr, "service wrapper")
        dest, api = dotted(forward.value.func).split(".")
        opts = kw(forward.value, {"context", "name"})
        require(
            dest == c
            and [simple_name(a) for a in forward.value.args] == [ref, iface]
            and simple_name(opts["context"]) == context
            and simple_name(opts["name"]) == name,
            "factory forwarding",
        )
        return proof + _directive(index, setup, api, seen + (key,))
    require(len(steps) == 11, "unknown factory effects")
    normalize(steps[1], iface)
    normalize(steps[2], context)
    nested, disc, branch, info, *writes, schedule = steps[3:]
    declaration(nested, 0)
    get, put = body(nested)
    var = plain_assignment(get)
    (token,) = exact(get.value, c + ".registry.getUtility", 1)
    require(
        simple_name(token) == setup.utility
        and type(put) is ast.Expr
        and dotted(put.value.func) == var + ".register_factory",
        "unverified factory registration",
    )
    factory, interface = put.value.args
    proxy = index.bindings[p][simple_name(factory.func)]
    constructor(proxy, 1)
    (arg,) = exact(factory, proxy.name, 1)
    opts = kw(put.value, {"context", "name"})
    require(
        simple_name(arg) == service
        and simple_name(interface) == iface
        and simple_name(opts["context"]) == context
        and simple_name(opts["name"]) == name,
        "provider escape",
    )
    # Discriminator and introspection are evaluated eagerly. Only inert arguments,
    # field copies, the source-visible name helper and description builtins may run.
    require(
        type(branch) is ast.If and len(branch.body) == len(branch.orelse) == 1,
        "introspection branch",
    )
    discr = plain_assignment(disc)
    intr = plain_assignment(info)
    require(
        type(disc.value) is ast.Tuple
        and type(info.value) is ast.Call
        and dotted(info.value.func) == c + ".introspectable"
        and type(schedule) is ast.Expr
        and dotted(schedule.value.func) == c + ".action",
        "configuration scheduling",
    )
    target, handler = schedule.value.args
    (desc,) = kw(schedule.value, {"introspectables"})["introspectables"].elts
    require(
        simple_name(target) == discr
        and simple_name(handler) == nested.name
        and simple_name(desc) == intr,
        "configuration action identity",
    )
    require(
        all(
            type(s) is ast.Assign
            and len(s.targets) == 1
            and type(s.targets[0]) is ast.Subscript
            and simple_name(s.targets[0].value) == intr
            and type(string(s.targets[0].slice)) is str
            and simple_name(s.value) in {iface, name, context}
            for s in writes
        ),
        "shared registration write",
    )
    # Check both arms. Neither may run the service while formatting metadata.
    require(
        len({c, service, iface, context, name, discr, intr, nested.name}) == 8
        and var not in {service, iface, context, name, c},
        "action scope shadow",
    )
    category, keys = disc.value.elts
    string(category)
    require(
        type(keys) is ast.Tuple and [simple_name(k) for k in keys.elts] == [iface, context, name],
        "dynamic discriminator",
    )
    subject, wrapper = exact(branch.test, "isinstance", 2)
    require(simple_name(subject) == service, "description subject")
    cls = index.bindings[p][simple_name(wrapper)]
    constructor(cls, 1)
    init = ordinary(cls)["__init__"]
    field = field_write(one_statement(init), init.args.args[0].arg)
    yes, no = branch.body[0], branch.orelse[0]
    label = plain_assignment(yes)
    require(
        label == plain_assignment(no)
        and label not in {c, service, iface, context, name, nested.name, intr, discr},
        "conditional rebinding",
    )
    helper = simple_name(yes.value.func)
    pure_description(index.bindings[p][helper])
    for assignment, source in [(yes, service + "." + field), (no, service)]:
        (arg,) = exact(assignment.value, helper, 1)
        require(dotted(arg) == source, "unverified metadata read")
    options = kw(info.value, {"category_name", "discriminator", "title", "type_name"})
    string(options["category_name"])
    require(
        not info.value.args
        and simple_name(options["discriminator"]) == discr
        and simple_name(options["type_name"]) == label,
        "introspection fields",
    )
    (title,) = exact(options["title"], "str", 1)
    first, second, last = title.elts
    require(type(title) is ast.Tuple and simple_name(last) == name, "introspection title")
    for sub, key_arg in [(first, iface), (second, context)]:
        (arg,) = exact(sub, helper, 1)
        require(simple_name(arg) == key_arg, "introspection title argument")
    require(
        type(schedule.value.keywords[0].value) is ast.Tuple, "unverified introspection collection"
    )
    proof.append(
        site(index, "register delayed factory", path_id(p, fn.name + "." + nested.name), put.value)
    )
    return proof

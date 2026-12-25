"""Prove the first lookup in a default-driven loop, independently in both revisions."""

import ast
import warnings

from codeimpact.analyzer import Index, module_name
from codeimpact.call_arguments import UNKNOWN, Query, Uncertain
from codeimpact.equality import body
from codeimpact.partial_bindings import audit, dotted
from scripts.package_formatter import MAX_CHARS, MAX_FILES, definition, syntax
from scripts.postponed_imports import plain
from scripts.scope_companion import Blocked, check, site

BUILTINS = {
    "getattr",
    "isinstance",
    "str",
    "staticmethod",
    "object",
    "dict",
    "set",
    "AttributeError",
}
REFLECTION = {
    "globals",
    "locals",
    "setattr",
    "delattr",
    "eval",
    "exec",
    "vars",
    "__dict__",
    "__setattr__",
    "__delattr__",
    "__import__",
    "patch",
    "monkeypatch",
    "getattr",
    "__getattribute__",
    "__getattr__",
    "__new__",
    "__class__",
    "__code__",
    "__defaults__",
    "__builtins__",
    "attrgetter",
}
VERSION_STR = "str if sys.version_info[0] > 2 else (str, unicode)"


def default(path, fn, param):
    offset = [p.arg for p in fn.args.args].index(param) - len(fn.args.args)
    return site(path, fn.args.defaults[offset])


def name(node):
    check(isinstance(node, ast.Name), "Expected a name")
    return node.id


def field(node, receiver):
    check(isinstance(node, ast.Attribute) and name(node.value) == receiver, "Indirect field")
    return node.attr


def assignment(stmt):
    check(isinstance(stmt, ast.Assign) and len(stmt.targets) == 1, "Competing assignment")
    return stmt.targets[0], stmt.value


def bind(path, fn, count, *, static=False):
    """Only ordinary positional parameters and immutable literal defaults."""
    a = fn.args
    check(
        not a.posonlyargs
        and not a.kwonlyargs
        and not a.vararg
        and not a.kwarg
        and not fn.type_params
        and not fn.returns
        and not any(p.annotation for p in a.args)
        and [dotted(d) for d in fn.decorator_list] == (["staticmethod"] if static else [])
        and all(isinstance(default, ast.Constant) for default in a.defaults),
        "Dynamic signature",
    )
    params = [arg.arg for arg in a.args]
    local = audit(fn.body, local=True)
    check(
        not (BUILTINS & (set(params) | local.counts.keys() | local.blocked))
        and not local.wildcard
        and (static or not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)))
        and len(set(params)) == len(params),
        "Shadowed builtin",
    )
    return Query(Index(), set()).bind(path + "::" + fn.name, fn, [UNKNOWN] * count, {})


def simple_class(scope, path, key, rules=None):
    cls = scope.binding(path, key)
    outer = scope.scopes[path]
    check(
        isinstance(cls, ast.ClassDef)
        and not cls.keywords
        and not cls.decorator_list
        and not cls.type_params
        and [dotted(base) for base in cls.bases] in ([], ["object"])
        and not BUILTINS & (outer.counts.keys() | outer.blocked),
        "Unknown receiver",
    )
    for top in scope.trees[path].body:
        if plain(top) or top is cls or isinstance(top, (ast.Import, ast.ImportFrom)):
            continue
        _, value = assignment(top)
        check(
            isinstance(value, ast.Constant)
            or isinstance(value, ast.List)
            and all(isinstance(n, ast.Constant) for n in value.elts)
            or ast.unparse(value) in {"os.path.dirname(__file__)", VERSION_STR},
            "Unknown module initialization",
        )
    seen = set()
    for member in body(cls):
        if isinstance(member, ast.FunctionDef):
            label = member.name
            check(
                [dotted(d) for d in member.decorator_list] in ([], ["staticmethod"])
                and all(isinstance(v, ast.Constant) for v in member.args.defaults)
                and not any(a.annotation for a in member.args.args)
                and not member.returns
                and not member.args.kwonlyargs
                and not member.type_params,
                "Dynamic class member",
            )
        else:
            dest, value = assignment(member)
            label = name(dest)
            check(
                isinstance(value, ast.Constant)
                or isinstance(value, ast.Name)
                and label == rules
                and value.id not in seen
                or ast.unparse(value) == "set(string.punctuation)",
                "Class effect",
            )
        check(
            label not in seen | BUILTINS
            and (not label.startswith("__") or label == "__init__" or not label.endswith("__")),
            "Class hook or rebinding",
        )
        seen.add(label)
    return cls


def parser(scope, path, cls, key, trace):
    fn = definition(cls, key)
    (seq,) = bind(path, fn, 1, static=True)
    nodes = list(body(fn))
    string = "str"
    if len(nodes) == 2:
        dest, version = assignment(nodes.pop(0))
        string = name(dest)
        check(
            ast.unparse(version) == VERSION_STR
            and "sys" not in {seq, string}
            and scope.imports[path]["sys"][0] == "sys"
            and isinstance(scope.binding(path, "sys", cls), ast.Import),
            "Unknown string type",
        )
    (loop,) = nodes
    check(isinstance(loop, ast.For) and name(loop.iter) == seq and not loop.orelse, "Unknown order")
    item = name(loop.target)
    check(len({seq, string, item}) == 3 and item != "sys", "Parser rebinding")
    (emit,) = loop.body
    pair = f"({item}, {{}})"
    check(
        isinstance(emit, ast.Expr)
        and isinstance(emit.value, ast.Yield)
        and ast.unparse(emit.value.value)
        in {pair, f"{pair} if isinstance({item}, {string}) else {item}"},
        "First item not yielded with empty arguments",
    )
    trace.update(parser=site(path, fn), iteration=site(path, loop))
    trace["yield"] = site(path, emit)


def operation(path, fn, trace):
    env = bind(path, fn, 2)
    receiver, text, options = env
    check(env[options] is None, "Overridden rules")
    loop, end = body(fn)
    check(
        isinstance(loop, ast.For)
        and not loop.orelse
        and isinstance(loop.target, ast.Tuple)
        and isinstance(end, ast.Return)
        and name(end.value) == text,
        "Loop not consumed",
    )
    rule, kwargs = map(name, loop.target.elts)
    check(len({receiver, text, options, rule, kwargs}) == 5, "Ambiguous loop variables")
    call = loop.iter
    check(isinstance(call, ast.Call) and not call.keywords, "Unknown iterator")
    key = field(call.func, receiver)
    (choice,) = call.args
    check(
        isinstance(choice, ast.BoolOp)
        and isinstance(choice.op, ast.Or)
        and len(choice.values) == 2
        and name(choice.values[0]) == options,
        "Unknown default",
    )
    config_read = choice.values[1]
    check(isinstance(config_read, ast.Attribute), "Unknown configuration")
    config = field(config_read.value, receiver)

    (region,) = loop.body
    wrapped = isinstance(region, ast.Try)
    if wrapped:
        (handler,) = region.handlers
        check(
            name(handler.type) == "AttributeError"
            and not region.orelse
            and not region.finalbody
            and not any(
                isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
                for n in ast.walk(handler)
            ),
            "Unsupported handler",
        )
        (dispatch,) = region.body
    else:
        dispatch = region
    target, lookup = assignment(dispatch)
    check(
        name(target) == text
        and ast.unparse(lookup) == f"getattr({receiver}, {rule})({text}, **{kwargs})",
        "Unknown dispatch",
    )
    trace.update(
        method=site(path, fn),
        argument_default=default(path, fn, options),
        loop=site(path, loop),
        consumption=site(path, call),
        read=site(path, config_read),
        operation=site(path, region),
        dispatch=site(path, dispatch),
    )
    return key, config, config_read, loop, dispatch, wrapped


def setup(scope, path, cls, fn, trace, logger=None, depth=0):
    """Bound setup helpers to logging and private cache population."""
    check(depth < 3 and len(trace["setup"]) < 6, "Setup depth")
    trace["setup"].append(site(path, fn))
    env = bind(path, fn, 2 if cls else 1)
    receiver = next(iter(env))
    nodes = body(fn)
    check(nodes and isinstance(nodes[-1], ast.Return), "Unknown setup completion")
    if not cls:
        result = name(nodes[-1].value)
        check(
            scope.imports[path]["logging"][0] == "logging"
            and isinstance(scope.binding(path, "logging"), ast.Import)
            and audit(nodes, local=True).counts[result] == 1
            and any(
                isinstance(n, ast.Assign)
                and dotted(n.targets[0]) == result
                and isinstance(n.value, ast.Call)
                and dotted(n.value.func) == "logging.getLogger"
                for n in nodes
            ),
            "Unbound logger",
        )
    for n in ast.walk(fn):
        check(
            not isinstance(
                n,
                (
                    ast.Global,
                    ast.Nonlocal,
                    ast.Raise,
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Try,
                    ast.While,
                    ast.NamedExpr,
                    ast.Delete,
                    ast.AugAssign,
                    ast.Assert,
                ),
            )
            and not (isinstance(n, ast.Return) and n is not nodes[-1])
            and not (isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)),
            "Setup effect",
        )
        if isinstance(n, ast.Call):
            callee = dotted(n.func)
            if cls and isinstance(n.func, ast.Attribute) and dotted(n.func.value) == receiver:
                setup(scope, path, cls, definition(cls, n.func.attr), trace, logger, depth + 1)
            else:
                if isinstance(n.func, ast.Attribute) and n.func.attr == "debug":
                    check(logger and callee == f"{receiver}.{logger}.debug", "Logger not installed")
                check(
                    callee
                    in {
                        "logging.getLogger",
                        "logging.Formatter",
                        "logging.StreamHandler",
                        "os.path.join",
                        "os.path.isfile",
                        "os.listdir",
                        "codecs.open",
                        "set",
                    }
                    or isinstance(n.func, ast.Attribute)
                    and n.func.attr
                    in {"debug", "split", "strip", "add", "setLevel", "setFormatter", "addHandler"},
                    "Unverified setup call",
                )


def config_default(scope, path, provider, field_name, trace):
    origin = scope.binding(path, provider)
    check(isinstance(origin, ast.ImportFrom), "Configuration is not directly imported")
    trace["config_import"] = site(path, origin)
    module, _, key = scope.imports[path][provider][0].rpartition(".")
    path = scope.modules[module]
    cls = simple_class(scope, path, key, field_name)
    init = definition(cls, "__init__")
    env = bind(path, init, 1)
    self = next(iter(env))
    (bind_rule,) = [
        n for n in cls.body if isinstance(n, ast.Assign) and dotted(n.targets[0]) == field_name
    ]
    _, ref = assignment(bind_rule)
    defaults = scope.binding(path, name(ref), cls)
    _, items = assignment(defaults)
    check(
        isinstance(items, ast.List)
        and 0 < len(items.elts) <= 64
        and all(
            isinstance(n, ast.Constant) and type(n.value) is str and n.value.isidentifier()
            for n in items.elts
        ),
        "Unknown default list",
    )
    trace.update(
        config=path + "::" + key,
        config_definition=site(path, cls),
        config_constructor=site(path, init),
        binding=site(path, bind_rule),
        defaults=site(path, defaults),
        first_rule=items.elts[0].value,
        first_item=site(path, items.elts[0]),
    )
    inactive = set()
    logger_field = None
    assigned = {field_name}
    for n in body(init):
        if isinstance(n, ast.If):
            check(env[name(n.test)] is None and not n.orelse, "Possible configuration override")
            trace["inactive_override"] = site(path, n)
            trace["override_default"] = default(path, init, name(n.test))
            inactive.update(ast.walk(n))
            continue
        attr, value = assignment(n)
        check(field(attr, self) not in assigned, "Default overwritten")
        assigned.add(attr.attr)
        values = (
            value.values
            if isinstance(value, ast.BoolOp) and isinstance(value.op, ast.Or)
            else [value]
        )
        for item in values:
            if isinstance(item, ast.Call):
                check(
                    isinstance(item.func, ast.Attribute)
                    and not item.keywords
                    and len(item.args) == 1
                    and name(item.args[0]) in env,
                    "Dynamic configuration",
                )
                logger = name(item.func.value)
                check(isinstance(scope.binding(path, logger), ast.Import), "Unknown setup module")
                helper = scope.modules[scope.imports[path][logger][0]]
                setup(scope, helper, None, definition(scope.trees[helper], item.func.attr), trace)
                check(
                    logger_field is None
                    and item is values[-1]
                    and all(env[name(v)] is None for v in values[:-1]),
                    "Logger bypassed",
                )
                logger_field = attr.attr
            else:
                check(name(item) in env and name(item) != self, "Unknown default assignment")
    trace.update(logger_field=logger_field, config_fields=sorted(assigned))
    return ref, inactive, logger_field


def constructor(scope, path, cls, config, protected, field_name, trace):
    init = definition(cls, "__init__")
    env = bind(path, init, 1)
    receiver = next(iter(env))
    assign, *tail = body(init)
    target, value = assignment(assign)
    check(
        field(target, receiver) == config and config not in protected,
        "Different configuration field",
    )
    if isinstance(value, ast.IfExp):
        arg = name(value.test)
        check(env[arg] is None and name(value.body) == arg, "Unknown configuration guard")
        trace["constructor_default"] = default(path, init, arg)
        value = value.orelse
    check(
        isinstance(value, ast.Call) and not value.args and not value.keywords, "Non-default config"
    )
    provider = name(value.func)
    check(
        provider not in env and not audit(init.body, local=True).counts[provider],
        "Shadowed constructor",
    )
    trace.update(constructor=site(path, init), assignment=site(path, assign), setup=[])
    ref, inactive, logger_field = config_default(scope, path, provider, field_name, trace)
    logger = None
    fields = {n.name for n in cls.body if isinstance(n, ast.FunctionDef)}
    check(config not in fields, "Configuration shadows a method")
    fields.add(config)
    for n in tail:
        if isinstance(n, ast.Expr):
            call = n.value
            check(
                isinstance(call, ast.Call) and not call.keywords and len(call.args) == 1,
                "Unknown setup",
            )
            arg = call.args[0]
            check(
                isinstance(arg, ast.IfExp)
                and env[name(arg.test)] is False
                and ast.unparse(arg.orelse) == "None"
                and isinstance(arg.body, ast.Attribute),
                "Unknown setup argument",
            )
            setup(scope, path, cls, definition(cls, field(call.func, receiver)), trace, logger)
        else:
            dest, expr = assignment(n)
            attr = field(dest, receiver)
            check(attr not in fields, "Receiver mutation")
            if ast.unparse(expr) != "dict()":
                check(
                    logger_field and dotted(expr) == f"{receiver}.{config}.{logger_field}",
                    "Unknown field source",
                )
                logger = attr
            fields.add(attr)
    return ref, inactive


def mutations(scope, ref, read, protected, inactive, lookup, provider):
    """Reject aliases of the mutable default, including stores in other modules."""
    for path, tree in scope.trees.items():
        parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
        for n, parent in parents.items():
            if isinstance(n, ast.alias):
                check(
                    n.name not in REFLECTION | {"*"} and not (n.name == ref.id and n.asname),
                    "Unknown import alias",
                )
            elif isinstance(n, ast.Name):
                check(n.id not in REFLECTION or n is lookup, "Reflective access")
                if n.id == ref.id and n is not ref and isinstance(n.ctx, ast.Load):
                    call = parents.get(parent)
                    check(
                        path.startswith("tests/")
                        and isinstance(parent, ast.keyword)
                        and parent.arg == read.attr
                        and isinstance(call, ast.Call)
                        and isinstance(scope.binding(path, name(call.func), call), ast.ImportFrom)
                        and scope.imports[path][name(call.func)][0] == provider,
                        "Default list escape",
                    )
            elif isinstance(n, ast.Attribute):
                check(n.attr not in REFLECTION | {ref.id}, "Indirect list access")
                check(
                    n.attr not in protected | BUILTINS or isinstance(n.ctx, ast.Load),
                    "Method mutation",
                )
                if n.attr == read.attr and n is not read and n not in inactive:
                    check(
                        path.startswith("tests/")
                        and isinstance(parent, ast.Call)
                        and dotted(parent.func) in {"len", "isinstance"},
                        "Rule list mutation",
                    )


def revision(snapshot, target):
    path, qual = target.split("::")
    owner, key = qual.split(".")
    scope = syntax(snapshot)
    cls = simple_class(scope, path, owner)
    fn = definition(cls, key)
    trace = dict(receiver=path + "::" + owner, definition=site(path, cls))
    iterator, config, read, loop, dispatch, wrapped = operation(path, fn, trace)
    parser(scope, path, cls, iterator, trace)
    protected = {key, iterator, "__init__", "version_info"}
    ref, inactive = constructor(scope, path, cls, config, protected, read.attr, trace)
    config_path, config_name = trace["config"].split("::")
    mutations(
        scope,
        ref,
        read,
        protected,
        inactive,
        dispatch.value.func.func,
        module_name(config_path) + "." + config_name,
    )
    # One helper may occur on both arms of a setup branch. These are source
    # locations inspected for interference, never a count of runtime calls.
    trace["setup"] = [s for i, s in enumerate(trace["setup"]) if s not in trace["setup"][:i]]
    # Work only on this private parsed tree. Compare everything except the wrapper.
    loop.body = [dispatch]
    return trace, wrapped, ast.dump(scope.trees[path])


def prove(pair, target):
    """Assume a verified fresh no-arg receiver called with exactly one line."""
    try:
        path = target.partition("::")[0]
        a, b = pair.base.files, pair.head.files
        check(
            len(a) <= MAX_FILES
            and a.keys() == b.keys()
            and all(sum(map(len, s.values())) <= MAX_CHARS for s in (a, b))
            and all(a[p] == b[p] for p in a if p != path),
            "Mixed or large change",
        )
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            before, left, old = revision(pair.base, target)
            after, right, new = revision(pair.head, target)
        check(left != right and old == new, "Edit outside the dispatch wrapper")
        return dict(before=before, after=after)
    except (
        Blocked,
        Uncertain,
        KeyError,
        ValueError,
        TypeError,
        IndexError,
        AttributeError,
        SyntaxError,
        RecursionError,
        OverflowError,
    ):
        return {}

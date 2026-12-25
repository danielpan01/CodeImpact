"""Source-only parser diagnostics. A factory bypass leaves collection evidence intact."""

import ast
import warnings

from codeimpact.analyzer import Index, module_name
from codeimpact.cached_registration import ordinary_args
from codeimpact.call_arguments import UNKNOWN, Query, Uncertain
from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit, before, dotted
from scripts.batch_paths import shape
from scripts.package_formatter import MAX_CHARS, MAX_FILES, definition, syntax
from scripts.package_registry_source import Unknown, args, assigned, body, call, name, only, require
from scripts.scope_companion import Blocked, site

MAX_IDS = 128
DECLINE = (Blocked, Unknown, Uncertain, SyntaxError, RecursionError, ValueError, IndexError)


def eligible(files):
    return (
        len(files) <= MAX_FILES
        and sum(map(len, files.values())) <= MAX_CHARS
        and any(is_test_file(p) and "staticmethod" in s for p, s in files.items())
        and any(p.endswith("/__init__.py") and "*" in s for p, s in files.items())
        and any(
            all(word in s for word in ("__all__", "staticmethod", "insert", "isclass"))
            for s in files.values()
        )
    )


def direct(scope, path, module):
    node = scope.binding(path, module)
    require(isinstance(node, ast.Import) and scope.imports[path][module][0] == module)


def driver(scope, client, owner):
    cls = definition(scope.trees[client], owner, ast.ClassDef)
    direct(scope, client, "unittest")
    require(
        not cls.decorator_list
        and not cls.keywords
        and [dotted(b) for b in cls.bases] == ["unittest.TestCase"]
    )
    decl = only([n for n in cls.body if isinstance(n, ast.Assign)])
    alias, wrapper = assigned(decl)
    require(name(call(wrapper, 1)) == "staticmethod")
    ref = wrapper.args[0]
    require(isinstance(ref, ast.Attribute))
    local = name(ref.value)
    # The test can assign configuration on a different package member.
    # Check writes to the actual parser and registry names separately.
    counts = audit(cls.body).counts
    require(counts[alias] == 1 and not ({"staticmethod", local} & counts.keys()))
    require(not any(n.startswith("__") for n in counts))
    require(scope.scopes[client].counts[local] == 1 and local in scope.imports[client])
    package, source = scope.imports[client][local]
    require(isinstance(source, ast.Import) and before(source, decl) and package in scope.modules)
    path = scope.modules[package]
    require(path.endswith("/__init__.py") and "." not in package)
    stars = body(scope.trees[path])
    require(len(stars) == 2)
    providers, exports = [], []
    for star in stars:
        require(
            isinstance(star, ast.ImportFrom)
            and star.level == 1
            and star.module
            and len(star.names) == 1
            and star.names[0].name == "*"
        )
        module = f"{package}.{star.module}"
        require(module in scope.modules)
        provider = scope.modules[module]
        names = scope.exports(provider)
        declaration = scope.binding(provider, "__all__")
        require(
            names
            and isinstance(declaration, ast.Assign)
            and len(declaration.value.elts) == len(names)
            and all(scope.binding(provider, key) for key in names)
        )
        providers.append(provider)
        exports.append(site(provider, declaration))
    base, factories = providers
    require(
        ref.attr in scope.exports(base)
        and ref.attr not in scope.exports(factories)
        and package + "." + ref.attr not in scope.modules
    )
    parser = definition(scope.trees[base], ref.attr)
    facts = dict(
        binding=site(client, decl),
        package_import=site(client, source),
        stars=[site(path, n) for n in stars],
        exports=exports,
        parser=f"{base}::{ref.attr}",
        parser_site=site(base, parser),
    )
    methods = {
        n.name: n for n in cls.body if isinstance(n, ast.FunctionDef) and counts[n.name] == 1
    }
    return methods, alias, base, factories, parser, facts


def search(scope, path, parser, facts):
    """Match the actual prechecks, named lookup, early break and returned object."""
    direct(scope, path, "inspect")
    arg, *opts = args(parser)
    require(
        not parser.decorator_list
        and len(opts) == 3
        and len(parser.args.defaults) == 3
        and all(isinstance(n, ast.Constant) and n.value is None for n in parser.args.defaults)
    )
    setup, initial, branch, check, result = body(parser)
    require(isinstance(setup, ast.If) and not setup.orelse)
    shape([ast.Expr(setup.test)], "not (A is B is C is None)", A=opts[0], B=opts[1], C=opts[2])
    labels = shape(
        [initial, branch, check, result],
        """
VALUE = None
if isinstance(ARG, ROOT):
    VALUE = ARG
elif inspect.isclass(ARG) and issubclass(ARG, ROOT):
    VALUE = ARG()
else:
    try:
        VALUE = NAMED[ARG]
    except (KeyError, TypeError):
        for FACTORY in REGISTRY:
            VALUE = FACTORY(ARG)
            if VALUE is not None:
                break
    else:
        if inspect.isclass(VALUE) and issubclass(VALUE, ROOT):
            NAMED[ARG] = VALUE = VALUE()
if not isinstance(VALUE, ROOT):
    raise ERROR("%r cannot be parsed as a Validator" % ARG)
return VALUE
""",
        ARG=arg,
    )
    require(len(set(labels.values()) | set(opts)) == len(labels) + len(opts))
    local = audit(parser.body, local=True)
    require(
        not (
            {
                "inspect",
                "isinstance",
                "issubclass",
                "KeyError",
                "TypeError",
                labels["ROOT"],
                labels["REGISTRY"],
                labels["NAMED"],
            }
            & (local.counts.keys() | set(args(parser)))
        )
    )
    loop = branch.orelse[0].orelse[0].handlers[0].body[0]
    facts.update(
        search=site(path, branch),
        loop=site(path, loop),
        dispatch=site(path, loop.body[0]),
        stop=site(path, loop.body[1]),
    )
    return labels


def meta(scope, path, owner, named, facts):
    """Check the source-defined class wrapper and the two named-registration writers."""
    decorator = only(owner.decorator_list)
    key = name(call(decorator, 1))
    require(key in scope.imports[path])
    qualified = scope.imports[path][key][0]
    module, _, helper = qualified.rpartition(".")
    require(module in scope.modules)
    compat = scope.modules[module]
    wrapper = definition(scope.trees[compat], helper)
    require(not wrapper.decorator_list and ordinary_args(wrapper, 1))
    shape(
        body(wrapper),
        """
def decorator(cls):
    body = vars(cls).copy()
    body.pop('__dict__', None)
    body.pop('__weakref__', None)
    return META(cls.__name__, cls.__bases__, body)
return decorator
""",
        META=wrapper.args.args[0].arg,
    )
    versions = only([n for n in scope.trees[compat].body if isinstance(n, ast.If)])
    for branch, target in ((versions.body, "long"), (versions.orelse, "int")):
        value = only(
            [n for n in branch if isinstance(n, ast.Assign) and dotted(n.targets[0]) == "long"]
        )
        require(name(value.value) == target)
    cls = scope.binding(path, name(decorator.args[0]), decorator)
    require(
        isinstance(cls, ast.ClassDef)
        and not cls.decorator_list
        and [dotted(n) for n in cls.bases] == ["type"]
    )
    constructor = only(cls.body)
    require(
        isinstance(constructor, ast.FunctionDef)
        and constructor.name == "__new__"
        and not constructor.decorator_list
        and ordinary_args(constructor, 4)
    )
    mcs, label, bases, attrs = args(constructor)
    shape(
        body(constructor),
        """
RESULT = type.__new__(META, LABEL, BASES, ATTRS)
KEY = ATTRS.get("name")
if KEY is not None:
    NAMES[KEY] = RESULT
return RESULT
""",
        META=mcs,
        LABEL=label,
        BASES=bases,
        ATTRS=attrs,
        NAMES=named,
    )
    writer = definition(scope.trees[path], "register")
    require(not writer.decorator_list and ordinary_args(writer, 2))
    shape(
        [body(writer)[-1]],
        "NAMES[KEY] = VALUE",
        NAMES=named,
        KEY=writer.args.args[0].arg,
        VALUE=writer.args.args[1].arg,
    )
    facts.update(
        metaclass=site(path, constructor),
        wrapper=site(compat, wrapper),
        named_writer=site(path, writer),
    )


def registration(scope, path, provider, labels, facts):
    root, registry, named = (labels[k] for k in ("ROOT", "REGISTRY", "NAMED"))
    require(isinstance(scope.binding(provider, root), ast.ImportFrom))
    require(scope.imports[provider].get(root, ("",))[0] == f"{module_name(path)}.{root}")
    tree = scope.trees[path]
    owner = definition(tree, root, ast.ClassDef)
    meta(scope, path, owner, named, facts)
    initial = scope.binding(path, registry)
    require(initial and named in scope.direct[path] and scope.scopes[path].counts[named] == 1)
    shape([initial, scope.direct[path][named]], "QUEUE=[]\nNAMES={}", QUEUE=registry, NAMES=named)
    # The same list must be initialized, prepended to, then read by the parser.
    touched = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == registry]
    require(len(touched) == 3)
    insert = only(
        [
            fn
            for fn in tree.body
            if isinstance(fn, ast.FunctionDef)
            and any(n in touched for n in ast.walk(fn))
            and fn.name != facts["parser"].partition("::")[2]
        ]
    )
    require(not insert.decorator_list and ordinary_args(insert, 1) and before(initial, insert))
    arg = insert.args.args[0].arg
    require(arg != registry)
    shape(body(insert), "QUEUE.insert(0, ITEM)\nreturn ITEM", QUEUE=registry, ITEM=arg)
    link = only(
        [
            n
            for n in owner.body
            if isinstance(n, ast.Assign)
            and any(isinstance(v, ast.Name) and v.id == insert.name for v in ast.walk(n))
        ]
    )
    alias, wrapper = assigned(link)
    require(
        name(call(wrapper, 1)) == "staticmethod"
        and name(wrapper.args[0]) == insert.name
        and scope.binding(path, insert.name, link) is insert
        and audit(owner.body).counts[alias] == 1
    )
    facts.update(
        registry=site(path, initial),
        named=site(path, scope.direct[path][named]),
        registration=f"{path}::{insert.name}",
        inherited=site(path, link),
        insertion=site(path, body(insert)[0]),
    )
    return alias


def inherited(scope, path, cls, root, alias):
    chain = []
    for _ in range(6):
        require(isinstance(cls, ast.ClassDef) and not cls.decorator_list and not cls.keywords)
        require(not ({alias, "__new__", "__getattribute__"} & audit(cls.body).counts.keys()))
        chain.append(site(path, cls))
        base = only(cls.bases)
        if name(base) == root:
            return chain
        cls = scope.binding(path, base.id, base)
    raise Unknown()


def predicate(expr, arg, pattern):
    """Each form is classified only for a local function or a builtin class."""
    guards = {
        "mapping": "isinstance(ARG, dict)",
        "tuple": "isinstance(ARG, tuple)",
        "list": "isinstance(ARG, list) and len(ARG) <= 1",
        "pattern": "isinstance(ARG, PATTERN)",
        "class": "inspect.isclass(ARG)",
        "routine": "inspect.isroutine(ARG)",
        "callable": "callable(ARG) and not inspect.isclass(ARG)",
        "optional": "isinstance(ARG, string_types) and ARG.startswith('?')",
        "required": "isinstance(ARG, string_types) and ARG.startswith('+')",
    }
    for kind, text in guards.items():
        try:
            shape([ast.Expr(expr)], text, ARG=arg, PATTERN=pattern)
        except (Unknown, ValueError):
            continue
        return kind
    raise Unknown()


def registry(scope, path, root, alias, facts):
    direct(scope, path, "inspect")
    direct(scope, path, "re")
    tree = scope.trees[path]
    assignment = only(
        [n for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)]
    )
    pattern, _ = assigned(assignment)
    shape([assignment], "PATTERN=type(re.compile(''))", PATTERN=pattern)
    require(scope.binding(path, pattern) is assignment)
    facts["pattern"] = site(path, assignment)
    items, seen = [], set()
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef) or not fn.decorator_list:
            continue
        mark = only(fn.decorator_list)
        require(isinstance(mark, ast.Attribute) and mark.attr == alias and ordinary_args(fn, 1))
        owner = scope.binding(path, name(mark.value), mark)
        chain = inherited(scope, path, owner, root, alias)
        arg = only(args(fn))
        guard = only(body(fn))
        require(isinstance(guard, ast.If) and not guard.orelse)
        require(
            not (
                {arg, *audit(fn.body, local=True).counts}
                & {
                    "inspect",
                    "callable",
                    "isinstance",
                    "tuple",
                    "dict",
                    "list",
                    "len",
                    "string_types",
                    owner.name,
                    pattern,
                }
            )
        )
        kind = predicate(guard.test, arg, pattern)
        require(kind not in seen)
        seen.add(kind)
        if kind in {"class", "routine", "callable"}:
            shape(guard.body, "return OWNER(ARG)", OWNER=owner.name, ARG=arg)
        facts["registrations"].append(
            dict(factory=f"{path}::{fn.name}", site=site(path, mark), bases=chain)
        )
        items.insert(0, (kind, fn, owner, guard))
    require(len(items) == 8 and len(seen & {"routine", "callable"}) == 1)
    require({kind for kind, *_ in items[-2:]} == {"optional", "required"})
    return items


def stable(scope, base, provider, alias, labels, facts):
    """Do not follow alternate registry mutations or uncertain predicate lookups."""
    builtins = {
        "int",
        "float",
        "callable",
        "staticmethod",
        "isinstance",
        "issubclass",
        "tuple",
        "dict",
        "list",
        "len",
        "type",
        "object",
        "KeyError",
        "TypeError",
    }
    protected = {
        alias,
        labels["NAMED"],
        labels["REGISTRY"],
        labels["ROOT"],
        facts["parser"].partition("::")[2],
        "isclass",
        "isroutine",
        "__all__",
    }
    require(not scope.modules.keys() & {"unittest", "inspect", "re"})
    client = facts["binding"][0]
    compat = module_name(facts["wrapper"][0])
    require(
        scope.imports[client].get("long", ("",))[0] == f"{compat}.long"
        and isinstance(scope.binding(client, "long"), ast.ImportFrom)
    )
    refs, marks, named = 0, 0, 0
    for path, tree in scope.trees.items():
        bindings = scope.scopes[path]
        require(not (builtins & bindings.counts.keys()))
        if bindings.wildcard:
            require(path == facts["stars"][0][0])
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute):
                if n.attr == alias:
                    require(path == provider)
                    marks += 1
                if n.attr in protected:
                    require(isinstance(n.ctx, ast.Load))
                require(
                    n.attr
                    not in {
                        "__dict__",
                        "__code__",
                        "modules",
                        "patch",
                        labels["REGISTRY"],
                        labels["NAMED"],
                    }
                )
            elif isinstance(n, ast.Name):
                if n.id == alias:
                    require(path == base)
                    refs += 1
                if n.id == labels["NAMED"]:
                    require(path == base)
                    named += 1
                if n.id == labels["REGISTRY"]:
                    require(path == base)
                require(n.id not in {"globals", "locals", "exec", "eval", "delattr", "__import__"})
                require(n.id != "setattr" or path == base)
            elif isinstance(n, ast.alias):
                require(
                    n.name
                    not in {
                        alias,
                        labels["NAMED"],
                        labels["REGISTRY"],
                        "register",
                        "setattr",
                        "delattr",
                        "globals",
                        "locals",
                        "vars",
                    }
                )
            elif isinstance(n, ast.Call) and (dotted(n.func) or "").split(".")[-1] == "register":
                require(
                    n.args
                    and isinstance(n.args[0], ast.Constant)
                    and isinstance(n.args[0].value, str)
                )
            elif isinstance(n, ast.Assign):
                for target in n.targets:
                    if dotted(target) == "name":
                        require(
                            isinstance(n.value, ast.Constant)
                            and (n.value.value is None or isinstance(n.value.value, str))
                        )
            elif isinstance(n, (ast.Nonlocal, ast.Global, ast.NamedExpr)):
                raise Unknown()
    require((refs, marks, named) == (2, len(facts["registrations"]), 5))


def test_input(scope, path, test):
    """Use one unconditional helper call or the first element of a literal tuple."""
    require(ordinary_args(test, 1) and not test.decorator_list)
    receiver = test.args.args[0].arg
    stmts = body(test)
    first = stmts[0]
    local = audit(stmts, local=True)
    require(receiver not in local.counts)
    if isinstance(first, ast.FunctionDef):
        require(
            ordinary_args(first, 1) and not first.decorator_list and local.counts[first.name] == 1
        )
        # A local class must be safely constructible. Its bound and static
        # methods are eagerly read when the loop's iterable tuple is formed.
        position = 1
        functions = {first.name}
        if isinstance(stmts[position], ast.Assign):
            key, value = assigned(stmts[position])
            require(isinstance(value, ast.Lambda) and not value.args.defaults and key != first.name)
            functions.add(key)
            position += 1
        members = set()
        if isinstance(stmts[position], ast.ClassDef):
            cls = stmts[position]
            require(
                not cls.decorator_list
                and not cls.keywords
                and [dotted(b) for b in cls.bases] in ([], ["object"])
            )
            for node in cls.body:
                if isinstance(node, ast.FunctionDef):
                    require(not node.decorator_list and ordinary_args(node, 2))
                    key = node.name
                else:
                    key, value = assigned(node)
                    require(
                        name(call(value, 1)) == "staticmethod" and name(value.args[0]) in functions
                    )
                require(not key.startswith("__") and key not in members)
                members.add(key)
            position += 1
        loop = stmts[position]
        require(
            isinstance(loop, ast.For)
            and isinstance(loop.iter, ast.Tuple)
            and name(loop.iter.elts[0]) == first.name
        )
        for item in loop.iter.elts[1:]:
            require(isinstance(item, ast.Attribute) and item.attr in members)
            root = call(item.value, 0) if isinstance(item.value, ast.Call) else item.value
            require(name(root) == cls.name)
        argument = name(loop.target)
        require(argument != receiver and argument not in functions)
        first = loop.body[0]
        kind, value, origin = "function", stmts[0].name, stmts[0]
    else:
        kind, value, origin = "class", None, first
    require(isinstance(first, ast.Expr) and isinstance(first.value, ast.Call))
    invoke = first.value
    require(isinstance(invoke.func, ast.Attribute) and name(invoke.func.value) == receiver)
    supplied = name(only(invoke.args))
    if kind == "function":
        require(supplied == argument)
    else:
        require(
            supplied in {"int", "float"} and supplied not in local.counts and supplied != receiver
        )
        value = supplied
    for keyword in invoke.keywords:
        require(keyword.arg is not None)
        permitted = set()
        for item in ast.walk(keyword.value):
            if isinstance(item, ast.Call):
                require(
                    name(call(item, 1)) == "long"
                    and isinstance(item.args[0], ast.Constant)
                    and "long" in scope.imports[path]
                    and "long" not in local.counts
                )
                permitted.add(item.func)
            elif isinstance(item, ast.Name):
                require(item in permitted)
            else:
                require(
                    isinstance(
                        item,
                        (
                            ast.List,
                            ast.Constant,
                            ast.UnaryOp,
                            ast.USub,
                            ast.Load,
                            ast.Dict,
                        ),
                    )
                )
    return invoke, dict(
        argument=kind, value=value, source=site(path, origin), call=site(path, invoke)
    )


def caller(scope, client, owner, methods, alias, test, written):
    invoke, facts = test_input(scope, client, test)
    fn = methods.get(invoke.func.attr)
    require(fn)
    params = args(fn)
    require(not fn.decorator_list and len(params) >= 2)
    env = {kw.arg: UNKNOWN for kw in invoke.keywords}
    require(len(env) == len(invoke.keywords))
    helper = f"{client}::{owner}.{fn.name}"
    Query(Index(), set()).bind(helper, fn, [UNKNOWN, UNKNOWN], env)
    _, forwarded = assigned(body(fn)[0])
    require(
        dotted(call(forwarded, 1)) == f"{params[0]}.{alias}"
        and name(forwarded.args[0]) == params[1]
    )
    require(not ({fn.name, alias, "__class__"} & written))
    facts.update(helper=helper, helper_site=site(client, fn), parse_call=site(client, forwarded))
    return facts


def dispatch(path, items, facts):
    attempts = facts["attempts"] = []
    for kind, fn, owner, guard in items:
        match = kind == "class" if facts["argument"] == "class" else kind in {"routine", "callable"}
        sid = f"{path}::{fn.name}"
        attempts.append(
            dict(
                factory=sid,
                guard=site(path, guard.test),
                predicate=ast.unparse(guard.test),
                accepted=match,
            )
        )
        if not match:
            continue
        init = definition(owner, "__init__")
        params = args(init)
        require(not init.decorator_list and len(params) >= 2)
        Query(Index(), set()).bind(sid, init, [UNKNOWN, UNKNOWN], {})
        check = body(init)[0]
        require(isinstance(check, ast.If))
        if kind == "class":
            require(
                len(params) == 3
                and not any(
                    item["predicate"].startswith(("inspect.isroutine(", "callable("))
                    for item in attempts
                )
            )
            shape(
                body(init),
                """
if ARG is not None:
    SELF.accept_types = ARG
if OTHER is not None:
    SELF.reject_types = OTHER
""",
                SELF=params[0],
                ARG=params[1],
                OTHER=params[2],
            )
        else:
            require(
                len(params) == 3
                and not check.orelse
                and isinstance(only(check.body), ast.Raise)
                and isinstance(check.test, ast.UnaryOp)
                and isinstance(check.test.op, ast.Not)
                and predicate(check.test.operand, params[1], "") == kind
            )
            shape(
                body(init)[1:],
                "SELF._predicate = ARG\nSELF._traps = TRAPS",
                SELF=params[0],
                ARG=params[1],
                TRAPS=params[2],
            )
        facts.update(
            winner=sid,
            acceptance=site(path, guard.body[0]),
            constructor=f"{path}::{owner.name}.__init__",
            constructor_site=site(path, init),
            constructor_guard=site(path, check.test),
        )
        return facts
    raise Unknown()


def revision(snapshot, ids):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        scope = syntax(snapshot)
    written = {
        n.attr
        for t in scope.trees.values()
        for n in ast.walk(t)
        if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load)
    }
    groups = {}
    for sid in ids:
        client, _, qual = sid.partition("::")
        owner, _, method = qual.partition(".")
        if client in scope.trees and is_test_file(client) and method.startswith("test_"):
            groups.setdefault((client, owner), []).append((sid, method))
    require(len(groups) <= 8)
    result = {}
    for (client, owner), candidates in groups.items():
        try:
            methods, alias, base, provider, parser, common = driver(scope, client, owner)
            labels = search(scope, base, parser, common)
            link = registration(scope, base, provider, labels, common)
            common["registrations"] = []
            items = registry(scope, provider, labels["ROOT"], link, common)
            stable(scope, base, provider, link, labels, common)
        except DECLINE:
            continue
        for sid, method in candidates:
            try:
                test = methods.get(method)
                require(test)
                facts = caller(scope, client, owner, methods, alias, test, written)
                result[sid] = ast.dump(test), dispatch(provider, items, {**common, **facts})
            except DECLINE:
                continue
    return result


def inspect(pair, ids):
    """Report only bilateral traces. No selection decisions or label inputs."""
    if not ids or len(ids) > MAX_IDS or not all(eligible(s.files) for s in (pair.base, pair.head)):
        return {}
    try:
        left, right = (revision(s, sorted(ids)) for s in (pair.base, pair.head))
    except DECLINE:
        return {}
    result = {}
    for sid in sorted(left.keys() & right.keys()):
        old, before = left[sid]
        new, after = right[sid]
        keys = ("argument", "value", "helper", "parser", "winner", "constructor")
        if old == new and all(before[k] == after[k] for k in keys):
            choice = (
                "The local function reaches the callable factory."
                if before["argument"] == "function"
                else "A class factory accepts the type before the callable factory."
            )
            result[sid] = dict(
                before=before,
                after=after,
                reason=choice + " Independent module registration remains open.",
            )
    return result

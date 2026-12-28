"""Independently check a proposed guard cut, backwards from the excluded site.

Use a separate syntax context, runner authenticator, import and lexical
inventory, argument binder and guard reconstruction. The only shared policy
is finite vocabulary and rendering. An accepted caller is never an input.
"""

import ast
import builtins
import copy
import hashlib
import json
import re
import sys

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts import meridian_cut_contract as words
from scripts import prism_guard
from scripts.atlas_core import DECLINE, SIDES, Context, check_sites, module, span


def _id(node):
    require(isinstance(node, ast.Name), "Not a lexical name")
    return node.id


def _single(nodes):
    [found] = nodes
    return found


def _literal(node):
    sign = isinstance(node, ast.UnaryOp)
    if sign:
        require(isinstance(node.op, ast.USub), "Not a numeric negative")
        node = node.operand
    require(isinstance(node, ast.Constant), "Nonliteral operand")
    value = node.value
    if type(value) in (int, float):
        require(-(2**96) <= value <= 2**96, "Number too large")
        return -value if sign else value
    require(
        not sign and (value is None or type(value) is str and len(value) <= 128),
        "Unsupported literal",
    )
    return value


def _windows(block):
    """Inventory every eager read and assignment in an unchanged ctypes declaration."""
    [imp, dll, *signature] = block.body
    [failure] = block.handlers
    [unsupported] = failure.body
    [supported] = block.orelse
    require(
        isinstance(imp, ast.ImportFrom)
        and not imp.level
        and imp.module == "ctypes"
        and sorted(n.name for n in imp.names) == sorted(words.NATIVE)
        and not any(n.asname for n in imp.names)
        and not block.finalbody
        and not failure.name
        and ast.unparse(failure.type) == "(ImportError, AttributeError, OSError, ValueError)"
        and all(isinstance(stmt, ast.Assign) for stmt in (dll, *signature, unsupported, supported))
        and ast.unparse(dll.value) == "WinDLL('kernel32', use_last_error=True)"
        and ast.unparse(unsupported.value) == "False"
        and ast.unparse(supported.value) == "os.name == 'nt'",
        "Nondeclarative platform startup",
    )
    flag = _id(_single(unsupported.targets))
    require(_id(_single(supported.targets)) == flag, "Multiple platform flags")
    lib = _id(_single(dll.targets))
    exports = []
    for stmt in signature:
        lhs = _single(stmt.targets)
        arg = stmt.value
        if isinstance(lhs, ast.Attribute):
            require(
                _id(lhs.value) in exports and lhs.attr in ("argtypes", "restype"),
                "Unowned native signature",
            )
            for t in arg.elts if isinstance(arg, ast.Tuple) else [arg]:
                require(
                    isinstance(t, ast.Attribute)
                    and _id(t.value) == "wintypes"
                    and t.attr.isupper(),
                    "Unverified native type",
                )
        else:
            require(
                isinstance(arg, ast.Attribute)
                and _id(arg.value) == lib
                and arg.attr[0].isupper()
                and arg.attr.isascii(),
                "Active module access",
            )
            exports.append(_id(lhs))
    return [lib, flag, *words.NATIVE, *exports], flag


def _packaging(rev):
    if "setup.py" not in rev.files:
        return
    nodes = list(ast.walk(rev.tree("setup.py")))
    [manifest] = [
        call for call in nodes if isinstance(call, ast.Call) and ast.unparse(call.func) == "setup"
    ]
    require(not manifest.args, "Indirect setup")
    for node in nodes:
        if isinstance(node, ast.keyword):
            require(node.arg is not None, "Possible plugin registration")
            if node.arg == "entry_points":
                require(node in manifest.keywords and isinstance(node.value, ast.Dict), "Plugin")
                [group], [targets] = node.value.keys, node.value.values
                require(
                    _literal(group) == "console_scripts"
                    and isinstance(targets, ast.List)
                    and all(type(_literal(t)) is str for t in targets.elts),
                    "Active entry point",
                )
        if isinstance(node, ast.Constant) and type(node.value) is str:
            require("pytest11" not in node.value, "Possible pytest plugin")


def _scope(tree, source=None):
    written = []
    literals = set()
    std = set()
    imported = []
    flags = set()
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            slots = n.args
            require(
                not any(
                    (
                        n.decorator_list,
                        n.returns,
                        n.type_params,
                        slots.posonlyargs,
                        slots.kwonlyargs,
                        slots.kwarg,
                        slots.vararg,
                    )
                )
                and len(slots.args) <= 12
                and not any(arg.annotation for arg in slots.args)
                and all(type(op) is ast.Constant for op in slots.defaults),
                "Eager declaration",
            )
            written.append(n.name)
        elif isinstance(n, ast.Expr):
            require(isinstance(n.value, ast.Constant), "Unknown initialization")
        elif isinstance(n, ast.Assign):
            require(
                all(
                    type(part) in {ast.Load, ast.Dict, ast.Tuple, ast.List, ast.Constant}
                    for part in ast.walk(n.value)
                ),
                "Active module value",
            )
            variable = _id(_single(n.targets))
            literals.add(variable)
            written.append(variable)
        elif isinstance(n, ast.If):
            require(
                ast.unparse(n.test) == "__name__ == '__main__'"
                and not n.orelse
                and isinstance(_single(n.body), ast.Expr)
                and isinstance(n.body[0].value, ast.Call),
                "Unverified startup condition",
            )
        elif isinstance(n, ast.Try) and not source:
            require("os" in std, "Platform module owner")
            keys, flag = _windows(n)
            written.extend(keys)
            flags.add(flag)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            [member] = n.names
            written.append(member.asname or member.name)
            if isinstance(n, ast.Import) and member.name in words.IMPORTS and not member.asname:
                std.add(member.name)
            else:
                require(
                    source
                    and (
                        member.name == source
                        if isinstance(n, ast.Import)
                        else not n.level and n.module == source
                    ),
                    "Unexpected import",
                )
                imported.append(n)
        else:
            raise ValueError("Unverified eager effect")
    require(
        len(written) == len(set(written))
        and not set(written).intersection(vars(builtins))
        and set(written) & words.IMPORTS == std
        and "tmp_path" not in written,
        "Conflicting import, global or fixture",
    )
    for key in written:
        require(
            key.isascii()
            and key.isidentifier()
            and (
                key in {"__all__", "__version__", "pytest"}
                or not key.lower().startswith(words.RESERVED)
            ),
            "Active collection name",
        )
    return std, literals, flags, _single(imported) if source else None


def _operand(call, function, formal):
    """Locate the supplier for a single parameter, including default ownership."""
    names = [a.arg for a in function.args.args]
    actual = [kw.arg for kw in call.keywords]
    n = len(call.args)
    required = len(names) - len(function.args.defaults)
    require(
        n <= len(names)
        and not any(isinstance(arg, ast.Starred) for arg in call.args)
        and set(actual) <= set(names[n:])
        and len(actual) == len(set(actual))
        and set(names[n:required]) <= set(actual),
        "Ambiguous parameter binding",
    )
    idx = names.index(formal)
    if idx < n:
        return call.args[idx], False
    if formal in actual:
        return call.keywords[actual.index(formal)].value, False
    return function.args.defaults[idx - required], True


def _read_test(test, binding, entry, formal, imports, data, sid, entry_id):
    """Start from every lookup of the provider, reject all non-invoking uses."""
    alias = _single(binding.names)
    key = alias.asname or alias.name
    if isinstance(binding, ast.ImportFrom):
        require(alias.name == entry.name, "Mismatched import")
        expr = key
    else:
        expr = key + "." + entry.name
    params = [n.arg for n in test.args.args]
    require(params in ([], ["tmp_path"]) and not test.args.defaults, "Unclosed fixture")
    fixture = _single(test.args.args) if params else None
    writes = {}
    paths = set()
    # Index whole statements, then inspect all consumer expressions. No hidden control flow.
    expressions = []
    for top in test.body:
        stmt = top
        if isinstance(top, ast.With):
            item = _single(top.items)
            require(
                "pytest" in imports
                and not item.optional_vars
                and ast.unparse(item.context_expr) == "pytest.raises(ValueError)",
                "Unknown context behavior",
            )
            stmt = _single(top.body)
        if top is stmt and isinstance(stmt, ast.Assign):
            name = _id(_single(stmt.targets))
            require(
                name not in {*writes, key, *data, *imports, "tmp_path", "ValueError"}, "Rebinding"
            )
            n = stmt.value
            if isinstance(n, ast.Call):
                require(
                    "copy" in imports
                    and _id(_single(n.args)) in data
                    and ast.unparse(n.func) == "copy.deepcopy"
                    and not n.keywords,
                    "Unknown data source",
                )
            elif isinstance(n, ast.BinOp):
                require(
                    fixture
                    and isinstance(n.op, ast.Div)
                    and _id(n.left) == "tmp_path"
                    and re.fullmatch("[A-Za-z0-9_]+[.][A-Za-z0-9_]+", _literal(n.right)),
                    "Unknown path",
                )
                paths.add(name)
            else:
                _literal(n)
            writes[name] = n
        elif isinstance(stmt, ast.Assert):
            require(not stmt.msg, "Active failure expression")
            expressions.append((stmt.test, set(writes)))
        elif isinstance(stmt, ast.Expr):
            n = stmt.value
            if isinstance(n, ast.Constant):
                continue
            require(isinstance(n, ast.Call), "Unexpected expression")
            if isinstance(n.func, ast.Attribute) and n.func.attr == "touch":
                require(
                    _id(n.func.value) in paths and not n.args and not n.keywords,
                    "Unknown path operation",
                )
            else:
                expressions.append((n, set(writes)))
        else:
            raise ValueError("Additional observer")
    uses = []
    for n, available in expressions:
        parents = {c: p for p in ast.walk(n) for c in ast.iter_child_nodes(p)}
        for part in ast.walk(n):
            if isinstance(part, ast.Name):
                require(part.id in available | {key}, "Unverified global read")
                if part.id == key:
                    parent = parents[part]
                    if isinstance(parent, ast.Attribute):
                        part = parent
                        parent = parents[part]
                    require(isinstance(parent, ast.Call) and parent.func is part, "Alias escape")
            elif isinstance(part, ast.Attribute):
                require(ast.unparse(part) == expr, "Unexpected external member")
            elif isinstance(part, ast.Call):
                require(ast.unparse(part.func) == expr, "Independent invocation")
                for arg in (*part.args, *(kw.value for kw in part.keywords)):
                    if isinstance(arg, ast.Name):
                        require(arg.id in available, "Provider escape")
                    else:
                        _literal(arg)
                value, default = _operand(part, entry, formal)
                if isinstance(value, ast.Name):
                    value = writes[value.id]
                uses.append(
                    (
                        sid,
                        part,
                        entry_id,
                        formal,
                        _literal(value),
                        entry_id if default else sid,
                        value,
                    )
                )
            else:
                require(
                    isinstance(
                        part,
                        (
                            ast.Load,
                            ast.Constant,
                            ast.keyword,
                            ast.Compare,
                            ast.Is,
                            ast.Eq,
                            ast.Subscript,
                            ast.UnaryOp,
                            ast.USub,
                        ),
                    ),
                    "Unmodeled observer",
                )
    require(1 <= len(uses) <= 8, "Unverified consumer count")
    return sorted(uses, key=lambda c: span(c[1])), fixture


def _relay(entry, target, slot):
    """Every reference to the target must be a direct call with a stable parameter."""
    parameters = {arg.arg for arg in entry.args.args}
    nodes = [n for stmt in entry.body for n in ast.walk(stmt)]
    parents = {c: p for p in nodes for c in ast.iter_child_nodes(p)}
    stores = {n.id for n in nodes if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    available = stores | parameters
    require(not available & (words.PLAIN | {target.name}), "Shadowed relay")
    arguments = {}
    for n in nodes:
        if isinstance(n, ast.Name):
            require(n.id in available | words.PLAIN | {target.name}, "External relay effect")
            if n.id in available:
                continue
            p = parents[n]
            require(
                isinstance(p, ast.Call)
                and (p.func is n or n.id == "list" and ast.unparse(p.func) == "isinstance"),
                "Method or alias escape",
            )
            if n.id == target.name:
                operand, default = _operand(p, target, slot)
                require(not default and _id(operand) in parameters - stores, "Unproven forwarding")
                arguments[p] = operand
        elif isinstance(n, ast.Call):
            require(
                isinstance(n.func, ast.Attribute) or _id(n.func) in words.PLAIN | {target.name},
                "Unknown dispatch",
            )
        elif isinstance(n, ast.Attribute):
            require(
                n.attr in words.METHODS
                and isinstance(parents[n], ast.Call)
                and parents[n].func is n,
                "Attribute effect",
            )
        else:
            require(
                type(n)
                in {
                    ast.Assign,
                    ast.If,
                    ast.IfExp,
                    ast.For,
                    ast.Expr,
                    ast.Return,
                    ast.Constant,
                    ast.Load,
                    ast.Store,
                    ast.Subscript,
                    ast.keyword,
                    ast.BinOp,
                    ast.UnaryOp,
                    ast.USub,
                    ast.Add,
                    ast.Mult,
                    ast.Sub,
                    ast.Compare,
                    ast.In,
                    ast.NotIn,
                    ast.Eq,
                    ast.GtE,
                    ast.Lt,
                    ast.Slice,
                    ast.Dict,
                    ast.List,
                },
                "Unhandled relay operation",
            )
    require(1 <= len(arguments) <= 4, "Relay call count")
    return _single({_id(n) for n in arguments.values()}), arguments


def _selector(fn, operation, imports):
    branch = _single(n for n in ast.walk(fn) if isinstance(n, ast.If) and n.body == [operation])
    test = branch.test
    require(
        isinstance(test, ast.Compare) and isinstance(_single(test.ops), ast.Eq),
        "Unsupported comparison",
    )
    formal = _id(test.left)
    inputs = {a.arg for a in fn.args.args}
    require(formal in inputs and not inputs & (words.PLAIN | {"json"}), "Selector ownership")
    for stmt in fn.body:
        for node in ast.walk(stmt):
            if isinstance(node, ast.Name):
                require(node.id in inputs | words.PLAIN | (imports & {"json"}), "Escaped read")
            elif isinstance(node, ast.Call):
                require(
                    ast.unparse(node.func) in words.PLAIN | {"json.loads"}
                    or isinstance(node.func, ast.Attribute)
                    and node.func.attr == "lower"
                    and _id(node.func.value) in inputs,
                    "Alternate invocation",
                )
            elif isinstance(node, ast.Attribute):
                require(node.attr == "lower" or ast.unparse(node) == "json.loads", "Descriptor")
            else:
                require(
                    type(node)
                    in {
                        ast.If,
                        ast.Return,
                        ast.Raise,
                        ast.Expr,
                        ast.Eq,
                        ast.Compare,
                        ast.Constant,
                        ast.Load,
                        ast.BinOp,
                        ast.Add,
                        ast.Sub,
                        ast.Mult,
                        ast.FormattedValue,
                        ast.JoinedStr,
                    },
                    "Assignment, capture or unsupported selector",
                )
    return formal, test, test, _literal(_single(test.comparators))


def _rejection(fn, operation, standards, flags):
    index = fn.body.index(operation)
    guard = next(stmt for stmt in reversed(fn.body[:index]) if not isinstance(stmt, ast.Assign))
    i = fn.body.index(guard)
    require(
        isinstance(guard, ast.If)
        and index - i <= 9
        and not guard.orelse
        and isinstance(guard.test, ast.UnaryOp)
        and isinstance(guard.test.op, ast.Not),
        "Missing prior negative guard",
    )
    expr = guard.test.operand
    require(
        isinstance(expr, ast.Compare) and list(map(type, expr.ops)) == [ast.Lt, ast.Lt], "Range"
    )
    [operand, bound] = expr.comparators
    slot = _id(operand)
    params = {arg.arg for arg in fn.args.args}
    protected = flags | words.PLAIN | {"os", "OSError"}
    require(slot in params and not protected & params, "Parameter identity")
    for line in fn.body:
        for n in ast.walk(line):
            if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
                require(n.id not in protected, "Lexical shadow")
            require(
                type(n)
                in {
                    ast.Raise,
                    ast.Return,
                    ast.Assign,
                    ast.If,
                    ast.Expr,
                    ast.Name,
                    ast.Store,
                    ast.Load,
                    ast.Call,
                    ast.Attribute,
                    ast.Constant,
                    ast.Lt,
                    ast.Eq,
                    ast.Compare,
                    ast.Not,
                    ast.Add,
                    ast.Mod,
                    ast.Mult,
                    ast.Sub,
                    ast.USub,
                    ast.UnaryOp,
                    ast.BinOp,
                    ast.BitAnd,
                    ast.BitOr,
                    ast.LShift,
                    ast.RShift,
                },
                "Unverified control or lifetime",
            )
    low = _literal(expr.left)
    if isinstance(bound, ast.BinOp):
        exp = _literal(bound.right)
        require(
            type(exp) is int
            and 0 <= exp <= 96
            and isinstance(bound.op, ast.LShift)
            and type(_literal(bound.left)) is int
            and _literal(bound.left) == 1,
            "Rejected shift",
        )
        high = 2**exp
    else:
        high = _literal(bound)
    require(type(low) is type(high) is int and low < high, "Invalid comparison")

    def exception(case, wanted):
        raise_node = _single(case.body)
        require(
            isinstance(raise_node, ast.Raise)
            and not raise_node.cause
            and isinstance(raise_node.exc, ast.Call)
            and _id(raise_node.exc.func) == wanted
            and not raise_node.exc.keywords,
            "Unproven failure",
        )
        if raise_node.exc.args:
            text = _single(raise_node.exc.args)
            if isinstance(text, ast.BinOp):
                require(
                    isinstance(text.op, ast.Mod) and _id(text.right) == slot, "Unknown formatting"
                )
                text = text.left
            require(isinstance(text, ast.Constant) and type(text.value) is str, "Failure effects")
        return raise_node

    stop = exception(guard, "ValueError")
    transforms = []
    for stmt in reversed(fn.body[:i]):
        if isinstance(stmt, ast.If):
            test = stmt.test
            require(
                not stmt.orelse
                and isinstance(test, ast.UnaryOp)
                and isinstance(test.op, ast.Not)
                and _id(test.operand) in flags,
                "Unverified prefix",
            )
            exception(stmt, "OSError")
        elif isinstance(stmt, ast.Assign):
            lhs = _id(_single(stmt.targets))
            if lhs == slot:
                transforms.append(stmt.value)
                continue
            require(
                "os" in standards
                and lhs in params
                and ast.unparse(stmt.value) == f"os.path.normpath(os.path.abspath(str({lhs})))",
                "Unknown normalization",
            )
        else:
            require(
                isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant),
                "Unknown prefix",
            )
    return slot, guard.test, stop, (low, high, _single(transforms) if transforms else None)


def _outside(value, slot, bounds):
    lo, hi, conversion = bounds
    if conversion:
        require(
            isinstance(conversion, ast.Call)
            and _id(conversion.func) == "int"
            and not conversion.keywords
            and type(value) in (int, float),
            "Non-numeric conversion",
        )
        [add] = conversion.args
        require(
            isinstance(add, ast.BinOp)
            and isinstance(add.op, ast.Add)
            and isinstance(add.left, ast.BinOp)
            and isinstance(add.left.op, ast.Mult)
            and _id(add.left.left) == slot,
            "Unverified transformation",
        )
        scale = _literal(add.left.right)
        plus = _literal(add.right)
        require(type(scale) is type(plus) is int, "Unknown numeric operands")
        # Exact integers until a binary64 operand participates. Keep operation order.
        product = value * scale
        value = int(product + plus)
    require(type(value) is int and (value <= lo or value >= hi), "Range allows entry")
    return value, conversion


def _graph(old, rev, column, route, binding, calls):
    """Reverse check the supplied edge list against every source site."""
    test, provider = route[0].split("::")[0], route[-1].split("::")[0]
    expected = {}

    def add(a, kind, b, node):
        path, _, suffix = b.partition("::")
        if suffix == "<module>":
            interval = [1, len(rev.files[path].splitlines())]
        else:
            definition = rev.node(b)
            interval = [definition.lineno, definition.end_lineno]
        key = hashlib.sha256(json.dumps((a, b, kind), ensure_ascii=True).encode()).hexdigest()
        # The historical graph records distinct line intervals. Keep *all*
        # column-specific invocations in the separate guard certificate.
        sites = expected.setdefault(key, [a, kind, b, []])[3]
        point = [node.lineno, node.end_lineno, *interval]
        if point not in sites:
            sites.append(point)
            sites.sort()
        return key

    add(module(test), "import", module(provider), binding)
    for sid in route:
        add(sid, "module", module(sid.partition("::")[0]), rev.node(sid))
    witnesses = []
    for a, call, b, *_ in calls:
        key = add(a, "call", b, call)
        if key not in witnesses:
            witnesses.append(key)
    require(old.witnesses[route[0]]["evidence_edges"] == witnesses, "Different predecessor witness")
    sources = {*route, module(test), module(provider)}
    actual = {
        k: [a, t, b, sites[column]]
        for k, (a, t, b, *sites) in old.edges.items()
        if a in sources and sites[column]
    }
    require(
        canonical_hash(actual) == canonical_hash(expected),
        "Detached or competing predecessor sites",
    )


def _review(rev, column, old, sid, record, extra):
    route = old.witnesses[sid]["evidence_path"]
    test = rev.node(sid)
    target_id = route[-1]
    fn = rev.node(target_id)
    entry = rev.node(route[1])
    provider = target_id.partition("::")[0]
    owner = sid.partition("::")[0]
    root = provider.removesuffix("/__init__.py").removesuffix(".py")
    require(
        provider != owner
        and set(rev.files) - {owner, provider, "setup.py"} == set()
        and is_test_file(owner)
        and not is_test_file(provider)
        and owner.count("/") <= 1
        and root.isidentifier()
        and root not in words.IMPORTS | sys.stdlib_module_names | {"setup", "conftest"}
        and provider in {root + ".py", root + "/__init__.py"}
        and test in rev.tree(owner).body
        and test.name.startswith("test_")
        and entry in rev.tree(provider).body
        and fn in rev.tree(provider).body,
        "Ambiguous layout or invocation owner",
    )
    receipt = rev.receipt["receipt"]
    require(
        not rev.extra
        and all(
            e["mode"] == "040000" or e["path"] in words.AUXILIARY | rev.files.keys()
            for e in receipt["tree"]["tree"]
        ),
        "Unverified runner supplement",
    )
    _packaging(rev)
    standards, _, flags, _ = _scope(rev.tree(provider))
    imports, data, _, binding = _scope(rev.tree(owner), root)
    operation = _single(
        n for n in ast.walk(fn) if isinstance(n, ast.stmt) and span(n) == record["expression"]
    )
    kind = record["cut"]
    if kind == "selector":
        slot, tested, excluded, condition = _selector(fn, operation, standards)
    else:
        require(kind == "range" and entry is fn, "Unsupported guard branch")
        slot, tested, excluded, condition = _rejection(fn, operation, standards, flags)
    via, forwards = (slot, {}) if entry is fn else _relay(entry, fn, slot)
    calls, fixture = _read_test(test, binding, entry, via, imports, data, sid, route[1])
    value = calls[0][4]
    require(all(type(u[4]) is type(value) and u[4] == value for u in calls), "Distinct values")
    for site in sorted(forwards, key=span):
        calls.append((route[1], site, target_id, slot, value, route[1], forwards[site]))
    _graph(old, rev, column, route, binding, calls)
    conversion = None
    if kind == "range":
        value, conversion = _outside(value, slot, condition)
    else:
        require(value != condition, "Changed suite reachable")
    proof = words.certificate(
        sid,
        test,
        binding,
        extra,
        target_id,
        calls,
        value,
        tested,
        excluded,
        operation,
        kind,
        fixture,
        conversion,
        receipt["commit"]["sha"],
    )
    require(canonical_hash(record) == canonical_hash(proof), "Evidence sequence differs")
    unchanged = copy.deepcopy(rev.tree(provider), {id(operation): ast.Pass()})
    return ast.dump(unchanged)


def verify(pair, old, sid, row, *, extra=None, revisions=None):
    try:
        prism_guard.runner(pair, extra, revisions)
        ctx = Context(pair, extra, revisions)
        from scripts import meridian_recheck

        for rev in (ctx.base, ctx.head):
            for file in sorted(rev.files):
                meridian_recheck.decoding(rev.files[file])
                meridian_recheck.declarations(rev.tree(file))
        check_sites(ctx, sid, {**row, "action": "exclude"})
        require(
            set(row) == {"kind", "action", "assumptions", "reason", "before", "after"}
            and row["kind"] == "guard-dominance"
            and row["action"] == "remove"
            and row["reason"] == words.REASON
            and row["assumptions"] == []
            and row["before"]["cut"] == row["after"]["cut"],
            "Unsupported exclusion",
        )
        witness = old.witnesses[sid]
        route = witness["evidence_path"]
        require(
            sid in old.order
            and sid not in old.veto
            and sid not in old.proof
            and witness["symbol"] == sid == route[0]
            and witness["path_revision"] == "both"
            and witness["kind"] == old.evidence[sid] == "resolved"
            and len(old.edges) <= 2048
            and 2 <= len(route) <= 3
            and len(route) == len(set(route))
            and route[-1] == row["before"]["target"]
            and witness["distance"] == len(route) - 1,
            "Unowned original witness",
        )
        owner = sid.partition("::")[0]
        provider = route[-1].partition("::")[0]
        require(
            ctx.base.files.keys() == ctx.head.files.keys()
            and ctx.base.files.get("setup.py") == ctx.head.files.get("setup.py"),
            "Unknown runner input",
        )
        before, after = ctx.base.tree(owner), ctx.head.tree(owner)
        edits = {module(provider): "modified", route[-1]: "modified"}
        peer = None
        if ast.dump(before) != ast.dump(after):
            extra_id = _single(c["symbol"] for c in old.changes if c["status"] == "added")
            peer = ctx.head.node(extra_id)
            require(
                peer in after.body
                and isinstance(peer, ast.FunctionDef)
                and peer.name.startswith("test_")
                and ast.unparse(peer.args) in ("", "tmp_path"),
                "Changed registration",
            )
            for line in peer.body:
                for part in ast.walk(line):
                    require(
                        type(part)
                        in {
                            ast.Pass,
                            ast.Assert,
                            ast.Return,
                            ast.Name,
                            ast.Attribute,
                            ast.Assign,
                            ast.Constant,
                            ast.Load,
                            ast.Store,
                            ast.Call,
                            ast.Expr,
                            ast.Eq,
                            ast.Compare,
                            ast.Div,
                            ast.BinOp,
                        },
                        "Unverified companion",
                    )
            edits.update({extra_id: "added", module(owner): "modified"})
            require(
                [ast.dump(n) for n in after.body if n is not peer]
                == list(map(ast.dump, before.body)),
                "Independent companion change",
            )
        require(
            len(old.changes) == len(edits)
            and {e["symbol"]: e["status"] for e in old.changes} == edits,
            "New or missing change",
        )
        residual = []
        for column, (key, side) in enumerate(SIDES):
            rev = getattr(ctx, key)
            for edit in old.changes:
                sym = edit["symbol"]
                bounds = None
                if column or edit["status"] != "added":
                    node = rev.node(sym)
                    if isinstance(node, ast.Module):
                        bounds = {
                            "line": 1,
                            "end_line": len(rev.files[sym.split("::")[0]].splitlines()),
                        }
                    else:
                        bounds = {"line": node.lineno, "end_line": node.end_lineno}
                require(
                    sym.partition("::")[0] == edit["path"] and edit[side] == bounds,
                    "Invalid change span",
                )
            residual.append(_review(rev, column, old, sid, row[side], peer if column else None))
        require(residual[0] == residual[1], "Independent production edit")
    except DECLINE as exc:
        raise ValueError(f"Invalid guard exclusion: {exc}") from exc

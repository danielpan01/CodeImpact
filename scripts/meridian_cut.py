"""Forward guard-dominance proposals over authenticated, isolated pytest inputs.

A call edge proves neither entry into a suite nor exhaustion of alternative
uses. Require a closed consumer and import graph. A first rejection can only
remove paths when all earlier effects and the rest of the change are known.
"""

import ast
import builtins
import math
import re
import sys

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import horizon_engine, prism_effects
from scripts import meridian_cut_contract as vocab
from scripts.atlas_core import DECLINE, SIDES, Context, module, name, only, span


def _native(stmt):
    """Declarative standard Windows API bindings only. Never load or call a DLL."""
    imports, loader, *definitions = stmt.body
    require(
        isinstance(imports, ast.ImportFrom)
        and imports.module == "ctypes"
        and not imports.level
        and all(not a.asname for a in imports.names)
        and {a.name for a in imports.names} == vocab.NATIVE
        and len(imports.names) == len(vocab.NATIVE)
        and isinstance(loader, ast.Assign)
        and ast.unparse(loader.value) == "WinDLL('kernel32', use_last_error=True)",
        "Unsupported native initialization",
    )
    handle = name(only(loader.targets))
    functions = []
    for decl in definitions:
        require(isinstance(decl, ast.Assign), "Active platform statement")
        lhs = only(decl.targets)
        rhs = decl.value
        if isinstance(lhs, ast.Name):
            require(
                isinstance(rhs, ast.Attribute)
                and name(rhs.value) == handle
                and rhs.attr.isascii()
                and rhs.attr[0].isupper(),
                "Unowned native attribute",
            )
            functions.append(lhs.id)
        else:
            require(
                isinstance(lhs, ast.Attribute)
                and name(lhs.value) in functions
                and lhs.attr in {"argtypes", "restype"},
                "Unknown initialization write",
            )
            for field in rhs.elts if isinstance(rhs, ast.Tuple) else [rhs]:
                require(
                    isinstance(field, ast.Attribute)
                    and name(field.value) == "wintypes"
                    and field.attr.isupper(),
                    "Unknown field type",
                )
    handler = only(stmt.handlers)
    require(
        not handler.name
        and ast.unparse(handler.type) == "(ImportError, AttributeError, OSError, ValueError)"
        and not stmt.finalbody,
        "Platform exception handler",
    )
    yes, no = only(stmt.orelse), only(handler.body)
    flag = name(only(yes.targets))
    require(
        name(only(no.targets)) == flag
        and ast.unparse(no.value) == "False"
        and ast.unparse(yes.value) == "os.name == 'nt'",
        "Unverified platform flag",
    )
    return [*(a.name for a in imports.names), handle, *functions, flag], flag


def _data(node):
    return all(
        isinstance(n, (ast.Constant, ast.List, ast.Tuple, ast.Dict, ast.Load))
        for n in ast.walk(node)
    )


def _registration(rev):
    """No project build occurs. Veto even a possible declared runner plugin."""
    if "setup.py" not in rev.files:
        return
    manifest = rev.tree("setup.py")
    setup = only(
        node
        for node in ast.walk(manifest)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "setup"
    )
    require(not setup.args, "Indirect package metadata")
    for node in ast.walk(manifest):
        if isinstance(node, ast.Constant) and type(node.value) is str:
            require("pytest11" not in node.value, "Runner plugin declaration")
        if isinstance(node, ast.keyword):
            require(node.arg, "Unknown registration dictionary")
            if node.arg == "entry_points":
                entries = node.value
                require(
                    node in setup.keywords
                    and isinstance(entries, ast.Dict)
                    and _literal(only(entries.keys)) == "console_scripts"
                    and isinstance(only(entries.values), ast.List)
                    and all(type(_literal(item)) is str for item in entries.values[0].elts),
                    "Unknown plugin registration",
                )


def _startup(rev, path, root):
    """Compute the unambiguous module dictionary after all eager effects."""
    names, imports, flags, data, functions = set(), {}, set(), set(), {}
    binding = None
    consumer = root is not None
    for stmt in rev.tree(path).body:
        if isinstance(stmt, ast.Import):
            alias = only(stmt.names)
            key = alias.asname or alias.name
            if alias.name == root:
                require(binding is None, "Competing provider")
                binding = stmt
            else:
                require(alias.name in vocab.IMPORTS and not alias.asname, "External import")
            imports[key] = alias.name
            added = [key]
        elif isinstance(stmt, ast.ImportFrom):
            alias = only(stmt.names)
            require(
                root and stmt.module == root and not stmt.level and binding is None,
                "Unknown from-import",
            )
            binding = stmt
            added = [alias.asname or alias.name]
        elif isinstance(stmt, ast.FunctionDef):
            a = stmt.args
            require(
                not (stmt.decorator_list or stmt.returns or stmt.type_params)
                and not (a.kwonlyargs or a.posonlyargs or a.kwarg or a.vararg)
                and len(a.args) <= 12
                and all(not x.annotation for x in a.args)
                and all(isinstance(x, ast.Constant) for x in a.defaults),
                "Active header",
            )
            added = [stmt.name]
            functions[stmt.name] = stmt
        elif isinstance(stmt, ast.Assign):
            key = name(only(stmt.targets))
            require(_data(stmt.value), "Unknown eager expression")
            added = [key]
            data.add(key)
        elif isinstance(stmt, ast.Try) and not consumer and "os" in imports:
            added, key = _native(stmt)
            flags.add(key)
        elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        else:
            require(
                isinstance(stmt, ast.If)
                and ast.unparse(stmt.test) == "__name__ == '__main__'"
                and not stmt.orelse
                and isinstance(only(stmt.body), ast.Expr)
                and isinstance(stmt.body[0].value, ast.Call),
                "Unverified startup",
            )
            continue
        for key in added:
            require(
                key.isascii()
                and key.isidentifier()
                and key not in names
                and key not in vars(builtins)
                and key != "tmp_path"
                and (
                    key in {"__version__", "__all__", "pytest"}
                    or not key.lower().startswith(vocab.RESERVED)
                )
                and (key not in vocab.IMPORTS or imports.get(key) == key),
                "Conflicting or runner-owned binding",
            )
            names.add(key)
    return binding, imports, flags, data, functions


def _literal(node):
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        v = node.operand.value
        require(isinstance(node.operand, ast.Constant) and type(v) in (int, float), "Sign")
        v = -v
    else:
        require(isinstance(node, ast.Constant), "Unknown literal")
        v = node.value
    require(
        v is None
        or type(v) is str
        and len(v) <= 128
        or type(v) in (int, float)
        and abs(v) <= 2**96
        and math.isfinite(v),
        "Literal bound",
    )
    return v


def _bind(call, fn, slot, fixed):
    slots = [n.arg for n in fn.args.args]
    require(len(call.args) <= len(slots), "Too many arguments")
    actual = dict(zip(slots, call.args, strict=False))
    for kw in call.keywords:
        require(kw.arg in slots and kw.arg not in actual, "Conflicting arguments")
        actual[kw.arg] = kw.value
    for param, default in zip(reversed(slots), reversed(fn.args.defaults), strict=False):
        actual.setdefault(param, default)
    require(actual.keys() == set(slots), "Missing argument")
    value = actual[slot]
    return fixed[value.id] if isinstance(value, ast.Name) else _literal(value)


def _consumer(fn, binding, provider, imports, data, slot):
    """Demand every route. No receiver escape, helper invocation or metadata access."""
    alias = only(binding.names)
    local = alias.asname or alias.name
    wanted = local
    if isinstance(binding, ast.Import):
        wanted += "." + provider.name
    else:
        require(alias.name == provider.name, "Unexpected import owner")
    fixture = None
    if fn.args.args:
        fixture = only(fn.args.args)
        require(fixture.arg == "tmp_path" and not fn.args.defaults, "Unknown fixture")
    locals_, paths, calls = {}, set(), []
    for stmt in fn.body:
        if isinstance(stmt, ast.Assign):
            key = name(only(stmt.targets))
            require(
                key not in {*locals_, *imports, *data, "tmp_path", local, "ValueError"},
                "Rebound consumer",
            )
            v = stmt.value
            if isinstance(v, ast.BinOp) and isinstance(v.op, ast.Div):
                leaf = _literal(v.right)
                require(
                    fixture
                    and name(v.left) == "tmp_path"
                    and type(leaf) is str
                    and re.fullmatch(r"[a-zA-Z0-9_]+[.][a-zA-Z0-9_]+", leaf),
                    "Unknown temporary path",
                )
                paths.add(key)
                locals_[key] = ...
            elif isinstance(v, ast.Call):
                require(
                    "copy" in imports
                    and ast.unparse(v.func) == "copy.deepcopy"
                    and name(only(v.args)) in data
                    and not v.keywords,
                    "Unknown copy",
                )
                locals_[key] = ...
            else:
                locals_[key] = _literal(v)
            continue
        if isinstance(stmt, ast.With):
            require(
                "pytest" in imports
                and not only(stmt.items).optional_vars
                and ast.unparse(stmt.items[0].context_expr) == "pytest.raises(ValueError)",
                "Unknown context",
            )
            stmt = only(stmt.body)
        if isinstance(stmt, ast.Assert):
            require(
                not stmt.msg
                and all(
                    isinstance(
                        n,
                        (
                            ast.Compare,
                            ast.Eq,
                            ast.Is,
                            ast.Subscript,
                            ast.Constant,
                            ast.Load,
                            ast.Name,
                            ast.Call,
                            ast.Attribute,
                            ast.keyword,
                        ),
                    )
                    for n in ast.walk(stmt.test)
                ),
                "Unsupported assertion",
            )
            bound_names = {
                c.func if isinstance(c.func, ast.Name) else c.func.value
                for c in ast.walk(stmt.test)
                if isinstance(c, ast.Call) and isinstance(c.func, (ast.Name, ast.Attribute))
            }
            for node in ast.walk(stmt.test):
                if isinstance(node, ast.Name):
                    require(
                        node.id in locals_ or node.id == local and node in bound_names,
                        "Independent observation",
                    )
                if isinstance(node, ast.Attribute):
                    require(ast.unparse(node) == wanted, "Unexpected receiver")
            items = [n for n in ast.walk(stmt.test) if isinstance(n, ast.Call)]
        else:
            require(isinstance(stmt, ast.Expr), "Unknown consumer statement")
            expr = stmt.value
            if isinstance(expr, ast.Constant):
                continue
            require(isinstance(expr, ast.Call), "Unverified expression")
            if isinstance(expr.func, ast.Attribute) and expr.func.attr == "touch":
                require(
                    name(expr.func.value) in paths and not expr.args and not expr.keywords,
                    "Unowned file",
                )
                continue
            items = [expr]
        for call in items:
            require(ast.unparse(call.func) == wanted, "Independent call")
            for value in (*call.args, *(kw.value for kw in call.keywords)):
                if isinstance(value, ast.Name):
                    require(value.id in locals_, "Unbound or escaped argument")
                else:
                    _literal(value)
            bound = _bind(call, provider, slot, locals_)
            require(bound is not ..., "Unknown discriminator")
            calls.append((call, bound))
    require(0 < len(calls) <= 8, "Consumer call count")
    return sorted(calls, key=lambda c: span(c[0])), fixture


def _different(left, right):
    return ast.dump(left) != ast.dump(right)


def _guard(base, head):
    """The entire edited suite lies on one edge of an unchanged comparison."""
    require(len(base.body) == len(head.body), "Unrelated statements")
    i = only(
        i for i, (a, b) in enumerate(zip(base.body, head.body, strict=True)) if _different(a, b)
    )
    a, b = base.body[i], head.body[i]
    for j in range(i - 1, max(-1, i - 10), -1):
        previous = base.body[j]
        if isinstance(previous, ast.If) and isinstance(previous.test, ast.UnaryOp):
            return "range", i, j
        if not isinstance(previous, ast.Assign):
            break
    depth = 0
    while depth < 12:
        require(
            isinstance(a, ast.If) and isinstance(b, ast.If) and not _different(a.test, b.test),
            "Changed selector",
        )
        if ast.dump(ast.Module(body=a.body, type_ignores=[])) != ast.dump(
            ast.Module(body=b.body, type_ignores=[])
        ):
            require(
                len(a.body) == len(b.body) == 1
                and list(map(ast.dump, a.orelse)) == list(map(ast.dump, b.orelse)),
                "Competing branch edit",
            )
            return "selector", i, depth
        a, b = only(a.orelse), only(b.orelse)
        depth += 1
    raise ValueError("Branch depth")


def _relay(fn, key, slot):
    """Prove a forwarding parameter is never changed, even inside a loop."""
    uses = []
    args = {x.arg for x in fn.args.args}
    nodes = list(ast.walk(fn))
    parents = {n: p for p in nodes for n in ast.iter_child_nodes(p)}
    known = args | {n.id for n in nodes if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    require(not known & (vocab.PLAIN | {key.name}), "Shadowed operation")
    for n in nodes:
        require(
            isinstance(
                n,
                (
                    ast.FunctionDef,
                    ast.arguments,
                    ast.arg,
                    ast.Assign,
                    ast.Expr,
                    ast.For,
                    ast.If,
                    ast.Name,
                    ast.Constant,
                    ast.Attribute,
                    ast.Call,
                    ast.Subscript,
                    ast.keyword,
                    ast.Return,
                    ast.Load,
                    ast.Store,
                    ast.BinOp,
                    ast.UnaryOp,
                    ast.USub,
                    ast.Mult,
                    ast.Add,
                    ast.Sub,
                    ast.IfExp,
                    ast.Compare,
                    ast.In,
                    ast.NotIn,
                    ast.GtE,
                    ast.Lt,
                    ast.Eq,
                    ast.Slice,
                    ast.Dict,
                    ast.List,
                ),
            )
            and (n is fn or not isinstance(n, ast.FunctionDef)),
            "Unsupported relay",
        )
        if isinstance(n, ast.Name):
            require(n.id in known or n.id in vocab.PLAIN or n.id == key.name, "External lookup")
            if n.id == key.name or n.id in vocab.PLAIN:
                require(
                    isinstance(parents[n], ast.Call)
                    and (
                        parents[n].func is n
                        or n.id == "list"
                        and ast.unparse(parents[n].func) == "isinstance"
                    ),
                    "Escaped helper",
                )
        if isinstance(n, ast.Attribute):
            require(
                n.attr in vocab.METHODS
                and isinstance(parents[n], ast.Call)
                and parents[n].func is n,
                "Escaped attribute",
            )
        if isinstance(n, ast.Call):
            require(
                isinstance(n.func, ast.Attribute) or name(n.func) in vocab.PLAIN | {key.name},
                "Dynamic dispatch",
            )
            if isinstance(n.func, ast.Name) and n.func.id == key.name:
                uses.append((n, _bind(n, key, slot, {x: x for x in args})))
    forwarded = only(set(v for _, v in uses))
    require(
        0 < len(uses) <= 4
        and forwarded in args
        and all(
            not isinstance(n, ast.Name) or n.id != forwarded or isinstance(n.ctx, ast.Load)
            for n in nodes
        )
        and all(isinstance(_actual(c, key, slot), ast.Name) for c, _ in uses),
        "Mutable or unbound relay discriminator",
    )
    return forwarded, sorted((n for n, _ in uses), key=span)


def _actual(call, fn, slot):
    idx = [arg.arg for arg in fn.args.args].index(slot)
    return (
        call.args[idx]
        if idx < len(call.args)
        else only(k.value for k in call.keywords if k.arg == slot)
    )


def _selector(fn, index, depth, imports):
    node = fn.body[index]
    for _ in range(depth):
        node = only(node.orelse)
    cmp = node.test
    require(
        isinstance(cmp, ast.Compare) and isinstance(only(cmp.ops), ast.Eq), "Unknown comparison"
    )
    reject = _literal(only(cmp.comparators))
    slot = name(cmp.left)
    args = {a.arg for a in fn.args.args}
    require(slot in args and not args & (vocab.PLAIN | {"json"}), "Shadowed comparison")
    for stmt in fn.body:
        for n in ast.walk(stmt):
            require(
                isinstance(
                    n,
                    (
                        ast.If,
                        ast.Raise,
                        ast.Expr,
                        ast.Return,
                        ast.Compare,
                        ast.Name,
                        ast.Eq,
                        ast.Constant,
                        ast.Load,
                        ast.Call,
                        ast.Attribute,
                        ast.BinOp,
                        ast.Mult,
                        ast.Sub,
                        ast.Add,
                        ast.JoinedStr,
                        ast.FormattedValue,
                    ),
                ),
                "Unclosed selector effect",
            )
            if isinstance(n, ast.Name):
                require(
                    n.id in args | vocab.PLAIN or n.id == "json" and n.id in imports,
                    "Unknown owner",
                )
            if isinstance(n, ast.Call):
                require(
                    ast.unparse(n.func) in vocab.PLAIN | {"json.loads"}
                    or isinstance(n.func, ast.Attribute)
                    and n.func.attr == "lower"
                    and name(n.func.value) in args,
                    "Unknown selector effect",
                )
            if isinstance(n, ast.Attribute):
                require(ast.unparse(n) == "json.loads" or n.attr == "lower", "External receiver")
    return slot, cmp, cmp, only(node.body), reject


def _range(fn, index, position, flags, imports):
    guard = fn.body[position]
    condition = guard.test
    comp = condition.operand
    require(
        isinstance(condition.op, ast.Not)
        and isinstance(comp, ast.Compare)
        and len(comp.ops) == 2
        and all(isinstance(op, ast.Lt) for op in comp.ops)
        and not guard.orelse
        and isinstance(only(guard.body), ast.Raise),
        "Not a strict rejection",
    )
    slot = name(comp.comparators[0])
    low = _literal(comp.left)
    limit = comp.comparators[1]
    if isinstance(limit, ast.BinOp):
        shift = _literal(limit.right)
        require(
            isinstance(limit.op, ast.LShift)
            and type(_literal(limit.left)) is int
            and _literal(limit.left) == 1
            and type(shift) is int
            and 0 <= shift <= 96,
            "Unknown bound",
        )
        high = 1 << shift
    else:
        high = _literal(limit)
    require(type(low) is type(high) is int and high > low, "Invalid limits")
    args = {x.arg for x in fn.args.args}
    require(
        slot in args and not args & (vocab.PLAIN | flags | {"os", "OSError"}), "Unowned parameter"
    )
    for part in fn.body:
        for n in ast.walk(part):
            require(
                isinstance(
                    n,
                    (
                        ast.If,
                        ast.Name,
                        ast.Return,
                        ast.Assign,
                        ast.Expr,
                        ast.Raise,
                        ast.Compare,
                        ast.Eq,
                        ast.Lt,
                        ast.BinOp,
                        ast.UnaryOp,
                        ast.Not,
                        ast.USub,
                        ast.Mult,
                        ast.Add,
                        ast.Sub,
                        ast.Mod,
                        ast.BitOr,
                        ast.BitAnd,
                        ast.LShift,
                        ast.RShift,
                        ast.Load,
                        ast.Store,
                        ast.Constant,
                        ast.Attribute,
                        ast.Call,
                    ),
                )
                and not (
                    isinstance(n, ast.Name)
                    and not isinstance(n.ctx, ast.Load)
                    and n.id in vocab.PLAIN | flags | {"OSError", "os"}
                ),
                "Competing binding",
            )
    factor, offset = 1, 0
    converted = None
    for stmt in fn.body[:position]:
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        if isinstance(stmt, ast.If):
            require(
                isinstance(stmt.test, ast.UnaryOp)
                and isinstance(stmt.test.op, ast.Not)
                and name(stmt.test.operand) in flags
                and not stmt.orelse
                and isinstance(only(stmt.body), ast.Raise),
                "Unexpected prefix branch",
            )
            _raises(stmt.body[0], "OSError", slot)
            continue
        require(isinstance(stmt, ast.Assign), "Unknown prefix")
        lhs = name(only(stmt.targets))
        if lhs != slot:
            require(
                "os" in imports
                and lhs in args
                and ast.unparse(stmt.value) == f"os.path.normpath(os.path.abspath(str({lhs})))",
                "Unknown preprocessing",
            )
            continue
        cast = stmt.value
        require(
            not converted
            and isinstance(cast, ast.Call)
            and name(cast.func) == "int"
            and not cast.keywords,
            "Unknown conversion",
        )
        expr = only(cast.args)
        require(
            isinstance(expr, ast.BinOp)
            and isinstance(expr.op, ast.Add)
            and isinstance(expr.left, ast.BinOp)
            and isinstance(expr.left.op, ast.Mult)
            and name(expr.left.left) == slot,
            "Uncertain arithmetic",
        )
        factor = _literal(expr.left.right)
        offset = _literal(expr.right)
        require(type(factor) is type(offset) is int, "Numeric domain")
        converted = cast
    _raises(guard.body[0], "ValueError", slot)
    return slot, condition, guard.body[0], fn.body[index], (factor, offset, low, high, converted)


def _raises(stmt, key, slot):
    call = stmt.exc
    require(
        not stmt.cause
        and isinstance(call, ast.Call)
        and name(call.func) == key
        and not call.keywords
        and len(call.args) <= 1,
        "Unknown failure effect",
    )
    if call.args:
        argument = only(call.args)
        if isinstance(argument, ast.BinOp):
            require(
                isinstance(argument.op, ast.Mod) and name(argument.right) == slot, "Error metadata"
            )
            argument = argument.left
        require(isinstance(argument, ast.Constant) and type(argument.value) is str, "Error message")


def _side(rev, sid, path, peer, shape, entry):
    owner, _, test_name = sid.partition("::")
    provider = path.partition("::")[0]
    root = provider.split("/")[0].removesuffix(".py")
    require(
        root not in sys.stdlib_module_names | vocab.IMPORTS | {"setup", "conftest"}
        and root.isidentifier()
        and provider in {root + ".py", root + "/__init__.py"}
        and is_test_file(owner)
        and not is_test_file(provider)
        and len(owner.split("/")) <= 2
        and {owner, provider} <= rev.files.keys() <= {owner, provider, "setup.py"},
        "Ambiguous layout",
    )
    _registration(rev)
    binding, imports, _, data, functions = _startup(rev, owner, root)
    _, native_imports, flags, _, defs = _startup(rev, provider, None)
    require(binding and test_name.startswith("test_"), "Missing import")
    test = functions[test_name]
    target = defs[path.partition("::")[2]]
    kind, index, depth = shape
    if kind == "selector":
        slot, cmp, branch, op, check = _selector(target, index, depth, native_imports)
    else:
        slot, cmp, branch, op, check = _range(target, index, depth, flags, native_imports)
    first = defs[entry.partition("::")[2]]
    require(first is target or kind == "selector", "Unsupported range relay")
    via, uses = (slot, []) if first is target else _relay(first, target, slot)
    calls, fixture = _consumer(test, binding, first, imports, data, via)
    raw = only({(type(v), v) for _, v in calls})[1]
    details = []
    for call, _ in calls:
        args = [a.arg for a in first.args.args]
        positional = args.index(via)
        source = sid
        if positional < len(call.args) or any(k.arg == via for k in call.keywords):
            actual = _actual(call, first, via)
            if isinstance(actual, ast.Name):
                actual = only(
                    stmt.value
                    for stmt in test.body
                    if isinstance(stmt, ast.Assign) and name(only(stmt.targets)) == actual.id
                )
        else:
            source = entry
            actual = first.args.defaults[positional - len(args)]
        details.append((sid, call, entry, via, raw, source, actual))
    details.extend((entry, n, path, slot, raw, entry, _actual(n, target, slot)) for n in uses)
    converted = None
    if kind == "range":
        factor, offset, lo, hi, converted = check
        require(
            type(raw) in (int, float) and (converted or type(raw) is int), "Unknown numeric type"
        )
        value = int(raw * factor + offset)
        require(not lo < value < hi, "Guard admits input")
    else:
        value = raw
        require(value != check, "Branch selection")
    return vocab.certificate(
        sid,
        test,
        binding,
        peer,
        path,
        details,
        value,
        cmp,
        branch,
        op,
        kind,
        fixture,
        converted,
        rev.receipt["receipt"]["commit"]["sha"],
    )


def _propose(ctx, old, sid):
    route = old.witnesses[sid]
    ids = route["evidence_path"]
    require(
        sid in old.order
        and sid not in old.veto
        and sid not in old.proof
        and old.evidence[sid] == route["kind"] == "resolved"
        and 2 <= len(ids) <= 3
        and len(set(ids)) == len(ids)
        and all(old.edges[k][1] == "call" for k in route["evidence_edges"]),
        "Missing ordinary bilateral calls",
    )
    graph = horizon_engine.closure(old, sid)
    target = ids[-1]
    owner = sid.partition("::")[0]
    path = target.partition("::")[0]
    require(
        all(v.partition("::")[0] == path for v in ids[1:])
        and owner != path
        and "." not in target.partition("::")[2]
        and ctx.base.files.keys() == ctx.head.files.keys()
        and ctx.base.files.get("setup.py") == ctx.head.files.get("setup.py"),
        "Unexpected owner or file change",
    )
    for closure in graph.values():
        for edge in closure["edges"]:
            a, k, b, *_ = old.edges[edge]
            require(
                (a, k, b)
                in {(u, "call", v) for u, v in zip(ids, ids[1:], strict=False)}
                | {(u, "module", module(u.partition("::")[0])) for u in ids}
                | {(module(owner), "import", module(path))},
                "Independent evidence path",
            )
    changes = {c["symbol"]: c["status"] for c in old.changes}
    required = {target: "modified", module(path): "modified"}
    peer = None
    prior = list(ctx.base.tree(owner).body)
    later = list(ctx.head.tree(owner).body)
    if len(later) == len(prior) + 1:
        peer = only(
            n
            for n in later
            if isinstance(n, ast.FunctionDef)
            and n.name.startswith("test_")
            and not any(isinstance(v, ast.FunctionDef) and n.name == v.name for v in prior)
        )
        require(ast.unparse(peer.args) in {"", "tmp_path"}, "Active new fixture request")
        later.remove(peer)
        required.update({module(owner): "modified", owner + "::" + peer.name: "added"})
    require(
        changes == required and list(map(ast.dump, prior)) == list(map(ast.dump, later)),
        "Competing companion or registration edit",
    )
    base, head = ctx.base.node(target), ctx.head.node(target)
    for a, b in zip(ctx.base.tree(path).body, ctx.head.tree(path).body, strict=True):
        if a is base:
            require(
                b is head and ast.dump(a.args) == ast.dump(b.args),
                "Changed declaration",
            )
        else:
            require(not _different(a, b), "Independent production change")
    shape = _guard(base, head)
    row = dict(kind="guard-dominance", action="remove", reason=vocab.REASON, assumptions=[])
    if peer:
        require(
            all(
                type(n)
                in {
                    ast.Expr,
                    ast.Assign,
                    ast.Call,
                    ast.Name,
                    ast.Assert,
                    ast.Compare,
                    ast.Attribute,
                    ast.Eq,
                    ast.Load,
                    ast.Store,
                    ast.Constant,
                    ast.BinOp,
                    ast.Div,
                    ast.Return,
                    ast.Pass,
                }
                for stmt in peer.body
                for n in ast.walk(stmt)
            ),
            "Unsupported companion body",
        )
    for key, side in SIDES:
        row[side] = _side(
            getattr(ctx, key), sid, target, peer if key == "head" else None, shape, ids[1]
        )
    return row


def infer(pair, old, tests, eligible, *, extra=None, revisions=None, cold=False, unsupported=None):
    """Charge source bounds per caller. No selected rows are shared with verification."""
    if not (
        revisions
        and extra
        and len(tests) <= 128
        and len(old.changes) in {2, 4}
        and len(pair.head.files) in {2, 3}
        and len(pair.base.files) == len(pair.head.files)
    ):
        return {}
    pool = sorted(s for s in set(tests).intersection(eligible) if old.evidence.get(s) == "resolved")
    if not 0 < len(pool) <= 32:
        return {}
    try:
        prism_effects.runner(pair, extra, revisions)
        for side, _ in SIDES:
            require(not extra[side], "Unmodeled configuration")
            for record in revisions[side]["receipt"]["tree"]["tree"]:
                require(
                    record["mode"] == "040000"
                    or record["path"] in getattr(pair, side).files
                    or record["path"] in vocab.AUXILIARY,
                    "Unsupported runner artifact",
                )
        from scripts import meridian_ownership

        ctx = Context(pair, extra, revisions)
        for rev in (ctx.base, ctx.head):
            for file, src in rev.files.items():
                meridian_ownership.source_text(src)
                meridian_ownership.startup(rev.tree(file))
    except DECLINE:
        if unsupported is not None:
            for s in pool:
                unsupported.setdefault(s, "Runner identity or configuration unavailable")
        return {}
    results = {}
    for sid in pool:
        try:
            work = Context(pair, extra, revisions) if cold else ctx
            work.begin()
            results[sid] = _propose(work, old, sid)
        except DECLINE as exc:
            if unsupported is not None:
                unsupported.setdefault(sid, str(exc)[:180] or "Unsupported guard prerequisite")
    return results

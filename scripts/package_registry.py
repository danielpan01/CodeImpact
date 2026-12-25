"""Offline proof of a reached, edited byte test in an ordered first-match registry."""

import ast
from copy import deepcopy

from scripts.package_registry_source import (
    BUILTINS,
    Sources,
    Unknown,
    args,
    assigned,
    body,
    call,
    integer,
    literal,
    local_names,
    name,
    only,
    require,
    site,
    test_input,
)


def edited(worlds, target):
    """The sole AST delta must be literal RHS bytes of same-index equality tests."""
    path, qual = target.split("::")
    cls, method = qual.split(".")
    trees = [world.classes[path, cls][method] for world in worlds]
    copies = {}
    normalized_module = deepcopy(worlds[1].edited_tree, copies)
    normalized = copies[id(trees[1])]
    old_nodes, new_nodes = (
        [n for n in ast.walk(t) if isinstance(n, ast.Compare)] for t in (trees[0], normalized)
    )
    require(len(old_nodes) == len(new_nodes), "predicate shape changed")
    changed = []
    for old, new in zip(old_nodes, new_nodes, strict=True):
        if ast.dump(old) == ast.dump(new):
            continue
        require(
            isinstance(old.left, ast.Subscript) and isinstance(only(old.ops), ast.Eq),
            "unsupported edit",
        )
        integer(old.left.slice)
        expected = integer(only(old.comparators))
        require(max(expected, integer(only(new.comparators))) < 256, "not a byte edit")
        changed.append((old.lineno, old.col_offset))
        new.comparators[0].value = expected
    require(
        changed and ast.dump(worlds[0].edited_tree) == ast.dump(normalized_module),
        "mixed predicate edit",
    )
    pos = min(changed)
    index = next(i for i, n in enumerate(old_nodes) if (n.lineno, n.col_offset) == pos)
    return [[n for n in ast.walk(tree) if isinstance(n, ast.Compare)][index] for tree in trees]


def identifier(path, fn):
    return path + "::" + fn.name


def follow(world, entry, trace):
    path, key = entry.split("::")
    path, fn = world.function(path, key)
    require(identifier(path, fn) == entry, "entry not a definition")
    steps = trace["calls"] = []
    for _ in range(4):
        stmts = body(fn)
        if len(args(fn)) == 2:
            return loop(world, path, fn, stmts, trace)
        param = only(args(fn))
        require(not fn.args.defaults and param not in BUILTINS, "unknown wrapper")
        if len(stmts) == 1 and isinstance(stmts[0], ast.Return):
            expr = stmts[0].value
            if isinstance(expr, ast.IfExp):
                require(
                    name(expr.test) == param
                    and isinstance(expr.orelse, ast.Constant)
                    and expr.orelse.value is None,
                    "unknown guard",
                )
                expr = expr.body
        else:
            require(
                len(stmts) == 2
                and isinstance(stmts[1], ast.Return)
                and not any(
                    isinstance(n, (ast.NamedExpr, ast.Lambda, ast.comprehension))
                    for n in ast.walk(stmts[1])
                ),
                "unsupported wrapper",
            )
            _, expr = assigned(stmts[0])
        dest = name(call(expr, 1))
        require(dest not in local_names(fn) and name(expr.args[0]) == param, "altered argument")
        new_path, new_fn = world.function(path, dest)
        steps.append(
            dict(
                caller=identifier(path, fn),
                target=identifier(new_path, new_fn),
                site=site(path, expr),
            )
        )
        path, fn = new_path, new_fn
    raise Unknown("wrapper depth limit")


def loop(world, path, fn, stmts, trace):
    param, table = args(fn)
    source = name(only(fn.args.defaults))
    require(
        len(stmts) == 3
        and isinstance(stmts[1], ast.For)
        and ast.unparse(stmts[2]) == "return None",
        "unsupported dispatch body",
    )
    block, reader = assigned(stmts[0])
    reader_name = name(call(reader, 1))
    require(
        name(reader.args[0]) == param and reader_name not in local_names(fn),
        "unknown input transformation",
    )
    iteration = stmts[1]
    receiver = name(iteration.target)
    require(
        len({param, table, block, receiver}) == 4
        and name(iteration.iter) == table
        and not iteration.orelse,
        "unknown iteration order",
    )
    branch = only(iteration.body)
    require(
        isinstance(branch, ast.If)
        and not branch.orelse
        and ast.unparse(only(branch.body)) == f"return {receiver}",
        "not first match",
    )
    method = call(branch.test, 1)
    require(
        isinstance(method, ast.Attribute)
        and name(method.value) == receiver
        and name(branch.test.args[0]) == block,
        "unknown receiver",
    )
    reg_path, reg_name, reg = world.resolve(path, source)
    entries = world.order(reg_path, reg_name)
    trace["registry"] = dict(
        default=site(path, fn.args.defaults[0]),
        source=site(reg_path, reg),
        binding=world.imports.get((path, source), site(reg_path, reg)),
        loop=site(path, iteration),
        size=len(entries),
        read=site(path, reader),
    )
    return (
        world.function(path, reader_name),
        entries,
        method.attr,
        dict(caller=identifier(path, fn), site=site(path, branch.test)),
    )


def reader_limit(world, reader, kind, trace):
    """Recognize prefix-preserving implementations, including the actual byte cap."""
    path, fn = reader
    param = only(args(fn))
    require(not fn.args.defaults and not local_names(fn) & BUILTINS, "reader shadowing")
    for stmt in body(fn):
        require(isinstance(stmt, ast.If) and not stmt.orelse, "unknown conversion")
        check = stmt.test
        require(
            name(call(check, 2)) == "isinstance" and name(check.args[0]) == param,
            "unknown type check",
        )
        typ = name(check.args[1])
        require(typ in {"str", "bytes", "bytearray"}, "unknown input branch")
        if typ != kind:
            continue
        ret = only(stmt.body)
        require(isinstance(ret, ast.Return), "reader not a return")
        helper = name(call(ret.value, 1))
        require(
            helper not in local_names(fn) and name(ret.value.args[0]) == param,
            "reader rewrites argument",
        )
        location, prefix = world.function(path, helper)
        data = only(args(prefix))
        require(
            not prefix.args.defaults and not local_names(prefix) & BUILTINS,
            "prefix helper shadowing",
        )
        statements = body(prefix)
        if kind == "str":
            context = only(statements)
            require(isinstance(context, ast.With), "unknown file read")
            binding = only(context.items)
            handle = name(binding.optional_vars)
            require(ast.unparse(binding.context_expr) == f"open({data}, 'rb')", "unknown file open")
            returned = only(context.body)
            require(
                isinstance(returned, ast.Return) and name(call(returned.value, 1)) == "bytearray",
                "unknown file conversion",
            )
            read = returned.value.args[0]
            require(ast.unparse(call(read, 1)) == handle + ".read", "unknown file source")
            limit = name(read.args[0])
        else:
            require(len(statements) == 3, "unknown slicing")
            length, measured = assigned(statements[0])
            index, choice = assigned(statements[1])
            require(
                isinstance(choice, ast.IfExp) and len({length, index, data}) == 3,
                "unknown prefix selection",
            )
            limit = name(choice.body)
            require(
                ast.unparse(measured) == f"len({data})"
                and ast.unparse(choice) == f"{limit} if {length} > {limit} else {length}"
                and ast.unparse(statements[2]) == f"return {data}[:{index}]",
                "non-prefix slice",
            )
        require(limit not in local_names(prefix), "shadowed prefix limit")
        definition = world.tables[location][limit]
        _, constant = assigned(definition)
        cap = integer(constant)
        require(0 < cap <= 65536, "unsupported prefix limit")
        trace["reader"] = dict(
            branch=site(path, stmt),
            helper=site(location, prefix),
            limit=site(location, definition),
            cap=cap,
        )
        return cap
    raise Unknown("input conversion missing")


class PredicateReached(Exception):
    """Stop at the edited comparison. Downstream outcomes are irrelevant."""


class Predicate:
    """Partial Boolean interpreter. None denotes two possible truth values."""

    def __init__(self, content, upper, changed):
        self.content = content
        self.upper = upper
        self.changed = changed
        self.remaining = 512

    def run(self, path, fn, step):
        self.path = path
        self.reads = step["checks"] = []
        receiver, self.buf = args(fn)
        require(
            not fn.decorator_list and receiver != self.buf and not local_names(fn) & BUILTINS,
            "dynamic method binding",
        )
        ret = only(body(fn))
        require(isinstance(ret, ast.Return), "not a single returned predicate")
        return self.truth(ret.value, True)

    def truth(self, node, certain):
        self.remaining -= 1
        require(self.remaining >= 0 and len(self.reads) < 96, "predicate limit")
        if isinstance(node, ast.BoolOp):
            stop = isinstance(node.op, ast.Or)
            for term in node.values:
                value = self.truth(term, certain)
                if value is stop:
                    return stop
                if value is None:
                    certain = False
            return not stop if certain else None
        if isinstance(node, ast.Constant) and type(node.value) is bool:
            return node.value
        require(isinstance(node, ast.Compare) and len(node.ops) == 1, "unknown matcher outcome")
        left, op, right = node.left, node.ops[0], only(node.comparators)
        check = {"site": site(self.path, node)}
        if isinstance(op, ast.Gt) and isinstance(left, ast.Call):
            require(
                name(call(left, 1)) == "len" and name(left.args[0]) == self.buf, "unknown length"
            )
            bound = integer(right)
            result = True if len(self.content) > bound else False if self.upper <= bound else None
            check.update(greater_than=bound, length=[len(self.content), self.upper])
        else:
            require(
                isinstance(op, ast.Eq)
                and isinstance(left, ast.Subscript)
                and name(left.value) == self.buf,
                "unknown byte comparison",
            )
            if isinstance(left.slice, ast.Slice):
                s = left.slice
                require(s.step is None, "unknown slice stride")
                low = integer(s.lower) if s.lower else 0
                high = integer(s.upper)
                require(
                    high <= len(self.content) or len(self.content) == self.upper, "uncaptured slice"
                )
                actual = self.content[low:high]
                expected, _ = literal(right)
                check.update(slice=[low, high], actual=actual.hex(), expected=expected.hex())
            else:
                index = integer(left.slice)
                require(index < len(self.content), "uncaptured byte")
                actual = self.content[index]
                expected = integer(right)
                check.update(index=index, actual=actual, expected=expected)
            result = actual == expected
        check.update(result=result, certain=certain)
        self.reads.append(check)
        if node is self.changed:
            require(certain, "only possible predicate reach")
            raise PredicateReached
        return result


def evaluate(world, changed, target, sid, public, side, signatures, trace):
    entry = public["target"]
    content, kind, trace["input"] = test_input(
        world, sid, entry.split("::")[1], public[side], signatures, trace
    )
    require(0 < len(content) <= 8192, "empty or oversized input")
    reader, entries, method, dispatch = follow(world, entry, trace)
    cap = reader_limit(world, reader, kind, trace)
    prefix = content[:cap]
    proof = Predicate(prefix, cap if kind == "str" else len(prefix), changed)
    trace["iterations"] = []
    for path, cls, origin, binding, initializers in entries:
        receiver = path + "::" + cls
        key = receiver + "." + method
        fn = world.classes[path, cls].get(method)
        require(isinstance(fn, ast.FunctionDef), "unknown or inherited matcher")
        step = dict(
            receiver=receiver,
            constructor=origin,
            binding=binding,
            initializers=initializers,
            definition=site(path, world.tables[path][cls]),
            method=site(path, fn),
            outcome="unknown",
        )
        trace["iterations"].append(step)
        try:
            result = proof.run(path, fn, step)
        except PredicateReached:
            require(key == target, "wrong predicate owner")
            step["outcome"] = "reach"
            trace["predicate"] = step["checks"][-1]
            trace["calls"].append(dispatch | dict(target=key))
            return
        if key == target:
            step["outcome"] = "short-circuit"
            raise Unknown("method entered, comparison skipped")
        require(result is not None, "uncertain earlier matcher")
        step["outcome"] = "matched" if result else "continue"
        require(not result, "earlier matcher accepted")
    raise Unknown("no edited receiver")


LIMITS = (
    Unknown,
    KeyError,
    ValueError,
    TypeError,
    AttributeError,
    IndexError,
    SyntaxError,
    RecursionError,
    OverflowError,
)


def decision(worlds, edits, target, sid, calls, signatures):
    result = {"reach": False}
    try:
        public = only(calls)
        for world, changed, side, revision in zip(
            worlds, edits, ("before", "after"), ("base", "head"), strict=True
        ):
            trace = result[side] = {}
            try:
                evaluate(
                    world, changed, target, sid, public, side, signatures.get(revision, {}), trace
                )
            except LIMITS as exc:
                trace["blocker"] = (
                    str(exc) if isinstance(exc, Unknown) else "unresolved registry fact"
                )
                result.setdefault("reason", trace["blocker"])
        if "reason" in result:
            return result
        hops = []
        for a, b in zip(result["before"]["calls"], result["after"]["calls"], strict=True):
            require((a["caller"], a["target"]) == (b["caller"], b["target"]), "mixed route")
            hops.append([a["caller"], a["target"], a["site"][1:], b["site"][1:]])
        result.update(reach=True, hops=hops, reason="ordered matchers reach edited byte comparison")
    except LIMITS as exc:
        result["reason"] = str(exc) if isinstance(exc, Unknown) else "unresolved registry fact"
    return result


def decide(pair, report, public, signatures):
    """Consume authenticated revision metadata and independently proved public calls."""
    if not public:
        return {}
    try:
        targets = [
            c.symbol
            for c in report.changes
            if c.status == "modified" and c.symbol.partition("::")[2].count(".") == 1
        ]
        require(len(targets) == 1, "expected a single modified method")
        target = targets[0]
        path = target.partition("::")[0]
        a, b = pair.base.files, pair.head.files
        require(
            len(public) <= 160
            and len(a) <= 48
            and a.keys() == b.keys()
            and all(sum(map(len, files.values())) <= 150_000 for files in (a, b))
            and all(a[k] == b[k] for k in a if k != path),
            "mixed revisions or source bound",
        )
        worlds = [Sources(files, path) for files in (a, b)]
        edits = edited(worlds, target)
    except LIMITS as exc:
        reason = str(exc) if isinstance(exc, Unknown) else "unresolved registry source"
        return {sid: dict(reach=False, reason=reason) for sid in sorted(public)}
    return {
        sid: decision(worlds, edits, target, sid, public[sid], signatures) for sid in sorted(public)
    }

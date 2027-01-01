"""Independent source recount for the local property study.

Use forward name traversal and a separate heap indexed by allocation number. Resolve an
attribute from its declaring class at the time of access, including inherited descriptors.
No producer objects, graph, decisions or traces enter reconstruction.
"""

import ast
import hashlib
import json
from collections import Counter, defaultdict


class Unknown(Exception):
    pass


def require(condition):
    if not condition:
        raise Unknown


def position(n):
    return [getattr(n, k) for k in ("lineno", "col_offset", "end_lineno", "end_col_offset")]


def descriptor(node):
    ds = node.decorator_list
    if not ds:
        return "call"
    if len(ds) == 1:
        d = ds[0]
        if type(d) is ast.Name and d.id == "property":
            return "get"
        if type(d) is ast.Attribute and (d.attr, getattr(d.value, "id", None)) == (
            "setter",
            node.name,
        ):
            return "set"
    return None


def inventory(modules):
    records = {}
    for path, root in modules.items():
        bindings = Counter(getattr(n, "name", None) for n in root.body)
        for cls in (n for n in root.body if type(n) is ast.ClassDef):
            for fn in (n for n in cls.body if type(n) is ast.FunctionDef):
                action = descriptor(fn)
                if action in {"get", "set"}:
                    key = path + "::" + cls.name + "." + fn.name + "#" + action
                    require(bindings[cls.name] == 1 and key not in records)
                    records[key] = fn
    return records


class References(ast.NodeVisitor):
    def __init__(self):
        self.loads, self.attrs = set(), set()

    def visit_Name(self, node):
        if type(node.ctx) is ast.Load:
            self.loads.add(node.id)

    def visit_Attribute(self, node):
        self.attrs.add(node.attr)
        self.generic_visit(node)


def traverse(modules, tests, keys):
    """Forward search through the direct name uses of every definition in the slice."""
    direct = {}
    symbols = defaultdict(References)
    for path, tree in modules.items():
        for stmt in tree.body:
            if isinstance(stmt, ast.FunctionDef | ast.ClassDef | ast.AsyncFunctionDef):
                qualified = path + "::" + stmt.name
                direct[qualified] = stmt
                symbols[stmt.name].visit(stmt)
                if type(stmt) is ast.ClassDef:
                    for member in stmt.body:
                        if isinstance(member, ast.FunctionDef | ast.AsyncFunctionDef):
                            direct[qualified + "." + member.name] = member
            elif type(stmt) is ast.ImportFrom:
                for item in stmt.names:
                    if item.asname is not None:
                        symbols[item.asname].loads.add(item.name)
            elif type(stmt) is ast.Assign and type(stmt.targets[0]) is ast.Name:
                symbols[stmt.targets[0].id].visit(stmt)

    out = {}
    size = 0
    for test in tests:
        item = out[test] = dict(owners=[], spelling=[], trace=[], accesses=[], state="missing")
        if test not in direct:
            continue
        item["state"] = "open"
        walker = References()
        walker.visit(direct[test])
        size += len(walker.loads) + len(walker.attrs)
        require(size <= 160_000)
        todo = list(walker.loads)
        while todo:
            alias = todo.pop()
            if alias in symbols:
                more = symbols[alias]
                todo.extend(more.loads - walker.loads)
                walker.loads.update(more.loads)
                walker.attrs.update(more.attrs)
        for key in keys:
            cls, _, attr = key.rpartition("::")[2].partition(".")
            if cls in walker.loads:
                item["owners"].append(key)
            if attr.partition("#")[0] in walker.attrs:
                item["spelling"].append(key)
    return out


def inspect_fn(fn):
    args = fn.args
    require(not (args.posonlyargs or args.kwonlyargs or args.defaults or args.vararg or args.kwarg))
    require(not (fn.returns or fn.type_params or any(a.annotation for a in args.args)))
    local = {a.arg for a in args.args}
    require(len(local) == len(args.args))
    for child in ast.walk(fn):
        if child is fn:
            continue
        require(
            type(child)
            in {
                ast.arguments,
                ast.arg,
                ast.Attribute,
                ast.Assign,
                ast.Call,
                ast.Constant,
                ast.Expr,
                ast.If,
                ast.keyword,
                ast.Load,
                ast.Name,
                ast.Pass,
                ast.Return,
                ast.Store,
            }
        )
        if type(child) is ast.Name and type(child.ctx) is ast.Store:
            local.add(child.id)
        for field in ("attr", "arg", "id"):
            require(not str(getattr(child, field, "")).startswith("__"))
    return local


class Definitions:
    def __init__(self, modules):
        require(len(modules) == 1)
        self.path = next(iter(modules))
        tree = modules[self.path]
        require(len(list(ast.walk(tree))) <= 2_000)
        self.types, self.parents, self.top, self.bound = {}, {}, {}, {}
        for n in tree.body:
            require(type(n) in {ast.ClassDef, ast.FunctionDef})
            require(not n.type_params and not n.decorator_list)
            require(n.name not in self.top and n.name not in self.types)
            require(n.name != "property" and not n.name.startswith("__"))
            if type(n) is ast.FunctionDef:
                self.top[n.name] = n
                self.bound[n] = inspect_fn(n)
            else:
                require(not n.keywords and len(n.bases) < 2)
                if n.bases:
                    parent = getattr(n.bases[0], "id", None)
                    require(parent in self.types)
                    self.parents[n.name] = parent
                members = defaultdict(list)
                for method in n.body:
                    if type(method) is ast.Pass:
                        continue
                    require(type(method) is ast.FunctionDef and method.name != "property")
                    require(not method.name.startswith("__") or method.name == "__init__")
                    self.bound[method] = inspect_fn(method)
                    members[method.name].append(method)
                for key, defs in members.items():
                    actions = tuple(map(descriptor, defs))
                    require(actions in {("call",), ("get",), ("get", "set")})
                    require(key != "__init__" or actions == ("call",))
                self.types[n.name] = dict(members)


class Simulation:
    def __init__(self, source, keys):
        self.src, self.keys = source, keys
        self.events, self.hits = [], []
        self.classes, self.heap = {}, {}
        self.stack = []
        self.count = 0

    def step(self):
        self.count += 1
        require(self.count <= 512)

    def lookup(self, ref, member):
        require(type(ref) is tuple and ref in self.classes)
        cls = self.classes[ref]
        while member not in self.src.types[cls]:
            if cls not in self.src.parents:
                return None, ()
            cls = self.src.parents[cls]
        return cls, self.src.types[cls][member]

    def access(self, ref, site, kind, params=(), kw=None):
        member = site.attr
        owner, definitions = self.lookup(ref, member)
        if not definitions:
            require(kind != "call")
            operation = {"get": "read", "set": "write"}[kind]
            self.events.append([operation, ref[0], member, position(site)])
            if kind == "get":
                require((ref, member) in self.heap)
                return self.heap[ref, member]
            self.heap[ref, member] = params[0]
            return
        impl = next((f for f in definitions if descriptor(f) == kind), None)
        require(impl)
        key = self.src.path + "::" + owner + "." + member + "#" + kind
        self.events.append([kind, ref[0], key, position(site)])
        if key in self.keys:
            self.hits.append(key)
        return self.call(impl, (ref, *params), kw or {})

    def expr(self, node):
        self.step()
        current, names = self.stack[-1]
        match node:
            case ast.Constant(value=x):
                return x
            case ast.Name(id=n) if n in names:
                return names[n]
            case ast.Attribute(value=obj):
                return self.access(self.expr(obj), node, "get")
            case ast.Call(func=func, args=args, keywords=kws):
                if type(func) is ast.Attribute:
                    target = self.expr(func.value)
                values = tuple(self.expr(a) for a in args)
                named = {}
                for k in kws:
                    require(k.arg and k.arg not in named)
                    named[k.arg] = self.expr(k.value)
                if type(func) is ast.Attribute:
                    return self.access(target, func, "call", values, named)
                require(type(func) is ast.Name and func.id not in self.src.bound[current])
                if func.id in self.src.top:
                    return self.call(self.src.top[func.id], values, named)
                require(func.id in self.src.types)
                token = (len(self.classes) + 1,)
                self.classes[token] = func.id
                self.events.append(["new", token[0], func.id, position(node)])
                _, init = self.lookup(token, "__init__")
                if init:
                    require(self.call(init[0], (token, *values), named) is None)
                else:
                    require(not (values or named))
                return token
            case _:
                raise Unknown

    def call(self, fn, values, named):
        require(len(self.stack) < 16)
        params = fn.args.args
        require(len(params) == len(values) + len(named))
        env = dict(named)
        for i, arg in enumerate(params):
            if i < len(values):
                require(arg.arg not in named)
                env[arg.arg] = values[i]
            else:
                require(arg.arg in env)
        self.stack.append((fn, env))
        pending = list(reversed(fn.body))
        answer = None
        while pending:
            s = pending.pop()
            self.step()
            match s:
                case ast.If(test=cond):
                    value = self.expr(cond)
                    require(type(value) is bool)
                    pending.extend(reversed(s.body if value else s.orelse))
                case ast.Return(value=expr):
                    answer = self.expr(expr) if expr else None
                    break
                case ast.Expr(value=node):
                    self.expr(node)
                case ast.Assign(targets=[ast.Name(id=dst)]):
                    env[dst] = self.expr(s.value)
                case ast.Assign(targets=[ast.Attribute(value=target) as site]):
                    value = self.expr(s.value)
                    self.access(self.expr(target), site, "set", (value,))
                case ast.Pass():
                    continue
                case _:
                    raise Unknown
        self.stack.pop()
        return answer


def side(modules, tests, keys):
    rows = traverse(modules, tests, keys)
    try:
        source = Definitions(modules)
    except Unknown:
        return rows
    for sid, target in rows.items():
        path, _, name = sid.partition("::")
        if path == source.path and name in source.top:
            sim = Simulation(source, keys)
            try:
                sim.call(source.top[name], (), {})
            except Unknown:
                continue
            target.update(accesses=sim.hits, state="closed", trace=sim.events)
    return rows


def modules(files):
    result = {}
    total = 0
    for path, text in files.items():
        result[path] = ast.parse(text)
        level = [result[path]]
        for _ in range(48):
            total += len(level)
            require(total <= 80_000)
            level = [child for parent in level for child in ast.iter_child_nodes(parent)]
            if not level:
                break
        require(not level)
    return result


def reproduce(base, head, tests):
    report = {"tests": {}, "targets": {}, "refusal": "unsupported"}
    try:
        tests = sorted(set(tests))
        require(len(tests) <= 256)
        for revision in (base, head):
            require(len(revision) <= 64 and sum(len(v) for v in revision.values()) <= 500_000)
        report["sources"] = [
            hashlib.sha256(json.dumps(revision, sort_keys=True).encode()).hexdigest()
            for revision in (base, head)
        ]
        require(
            any(
                p in head and base[p] != head[p] and ("property" in text or "property" in head[p])
                for p, text in base.items()
            )
        )
        snapshots = [modules(base), modules(head)]
        left, right = map(inventory, snapshots)
        keys = {
            k: [position(left[k]), position(right[k])]
            for k in sorted(left)
            if k in right and ast.dump(left[k]) != ast.dump(right[k])
        }
        require(1 <= len(keys) <= 16)
        a, b = (side(modules, tests, keys) for modules in snapshots)
        report.update(
            targets=keys, refusal="", tests={s: {"base": a[s], "head": b[s]} for s in tests}
        )
    except (Unknown, SyntaxError, RecursionError, ValueError, OverflowError):
        pass
    return report


def exact(want, seen):
    if type(want) is not type(seen):
        return False
    if type(want) is dict:
        return want.keys() == seen.keys() and all(exact(v, seen[k]) for k, v in want.items())
    if type(want) is list:
        return len(want) == len(seen) and all(exact(v, seen[i]) for i, v in enumerate(want))
    return want == seen


def verify(base, head, tests, report):
    """Validate all claims including no-claim records. Never authorizes a selection change."""
    return exact(reproduce(base, head, tests), report)

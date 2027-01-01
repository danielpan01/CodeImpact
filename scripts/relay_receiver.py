"""Bounded property diagnostics. Neither a lexical gap nor a local run grants a withdrawal."""

import ast
import hashlib
import json
from collections import defaultdict, deque
from dataclasses import dataclass, field


class Open(Exception):
    """This source exceeds the local contract."""


def need(ok):
    if not ok:
        raise Open


def span(node):
    return [node.lineno, node.col_offset, node.end_lineno, node.end_col_offset]


def role(fn):
    match fn.decorator_list:
        case [ast.Name(id="property")]:
            return "get"
        case [ast.Attribute(value=ast.Name(id=name), attr="setter")] if name == fn.name:
            return "set"
        case []:
            return "call"
    return "other"


def properties(trees):
    """Catalogue syntactic candidates. No assumption about external descriptor behavior."""
    result = {}
    for path, tree in trees.items():
        classes = set()
        for owner in tree.body:
            if not isinstance(owner, ast.ClassDef):
                continue
            for fn in owner.body:
                if not isinstance(fn, ast.FunctionDef) or role(fn) not in ("get", "set"):
                    continue
                key = f"{path}::{owner.name}.{fn.name}#{role(fn)}"
                need(key not in result)
                result[key] = fn
                classes.add(owner.name)
        seen = set()
        for node in tree.body:
            name = getattr(node, "name", None)
            if name in classes:
                need(name not in seen)
                seen.add(name)
    return result


def words(node):
    names, fields = set(), set()
    for item in ast.walk(node):
        if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load):
            names.add(item.id)
        if isinstance(item, ast.Attribute):
            fields.add(item.attr)
    return names, fields


def slice_tests(trees, targets, ids):
    """Work backwards from each spelling, joining top-level names across files on purpose."""
    declarations, reverse, users = {}, defaultdict(set), defaultdict(set)
    for path, tree in trees.items():
        for decl in tree.body:
            if isinstance(decl, ast.ImportFrom):
                for alias in decl.names:
                    if alias.asname:
                        reverse[alias.name].add(alias.asname)
            if isinstance(decl, ast.FunctionDef | ast.ClassDef | ast.AsyncFunctionDef):
                declarations[f"{path}::{decl.name}"] = decl
                if isinstance(decl, ast.ClassDef):
                    for fn in decl.body:
                        if isinstance(fn, ast.FunctionDef | ast.AsyncFunctionDef):
                            declarations[f"{path}::{decl.name}.{fn.name}"] = fn
                local = decl.name
            elif isinstance(decl, ast.Assign) and isinstance(decl.targets[0], ast.Name):
                local = decl.targets[0].id
            else:
                continue
            names, fields = words(decl)
            for name in names:
                reverse[name].add(local)
            for field_name in fields:
                users[field_name].add(local)

    def ancestors(roots):
        pending, visited = deque(roots), set(roots)
        while pending:
            for caller in reverse[pending.popleft()] - visited:
                visited.add(caller)
                pending.append(caller)
        return visited

    rows = {sid: dict(owners=[], spelling=[]) for sid in ids}
    calls = {sid: words(declarations[sid]) for sid in ids if sid in declarations}
    for sid in set(ids) - calls.keys():
        rows[sid]["state"] = "missing"
    need(sum(len(n) + len(f) for n, f in calls.values()) <= 160_000)
    for key in targets:
        cls, name = key.rsplit("::", 1)[1].split("#")[0].split(".")
        owners, spellings = ancestors([cls]), ancestors(users[name])
        for sid, (names, fields) in calls.items():
            if names & owners:
                rows[sid]["owners"].append(key)
            if name in fields or names & spellings:
                rows[sid]["spelling"].append(key)
    return rows


@dataclass
class Object:
    cls: str
    serial: int
    values: dict = field(default_factory=dict)


class Local:
    """Straight-line source, fresh objects and ordinary single inheritance.

    Every call has its own locals. Aliases share the same Object. Never widen a field into
    a guess about a class, or carry any part of the heap into another test or revision.
    """

    def __init__(self, trees):
        need(len(trees) == 1)
        [(self.path, tree)] = trees.items()
        need(sum(1 for _ in ast.walk(tree)) <= 2_000)
        self.classes, self.functions, self.locals = {}, {}, {}
        for decl in tree.body:
            need(isinstance(decl, ast.ClassDef | ast.FunctionDef))
            name = decl.name
            need(not name.startswith("__") and name != "property")
            need(name not in self.functions and name not in self.classes)
            need(not decl.decorator_list and not decl.type_params)
            if isinstance(decl, ast.FunctionDef):
                self.functions[name] = self.function(decl)
                continue
            need(not decl.keywords and len(decl.bases) <= 1)
            methods = {}
            if decl.bases:
                base = decl.bases[0]
                need(isinstance(base, ast.Name) and base.id in self.classes)
                methods.update(self.classes[base.id])
            own = set()
            for fn in decl.body:
                if isinstance(fn, ast.Pass):
                    continue
                need(isinstance(fn, ast.FunctionDef) and fn.name != "property")
                need(not fn.name.startswith("__") or fn.name == "__init__")
                kind = role(fn)
                need(kind != "other" and (fn.name != "__init__" or kind == "call"))
                if kind == "set":
                    need(fn.name in own and set(methods[fn.name]) == {"get"})
                else:
                    need(fn.name not in own)
                    methods[fn.name] = {}
                methods[fn.name][kind] = name, self.function(fn)
                own.add(fn.name)
            self.classes[name] = methods

    def function(self, fn):
        args = fn.args
        need(not args.defaults and not args.posonlyargs and not args.kwonlyargs)
        need(not args.kwarg and not args.vararg and not fn.type_params and not fn.returns)
        names = {arg.arg for arg in args.args if not arg.annotation}
        need(len(names) == len(args.args))
        for node in ast.walk(fn):
            need(
                isinstance(
                    node,
                    (
                        ast.FunctionDef,
                        ast.arguments,
                        ast.arg,
                        ast.Name,
                        ast.Load,
                        ast.Store,
                        ast.Attribute,
                        ast.Assign,
                        ast.Pass,
                        ast.Constant,
                        ast.Return,
                        ast.If,
                        ast.keyword,
                        ast.Call,
                        ast.Expr,
                    ),
                )
            )
            need(not isinstance(node, ast.FunctionDef) or node is fn)
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                names.add(node.id)
            need(not any(str(getattr(node, k, "")).startswith("__") for k in ("id", "arg", "attr")))
        self.locals[fn] = names
        return fn


class Walk:
    def __init__(self, program, targets):
        self.program, self.targets = program, targets
        self.trace, self.accesses = [], []
        self.next = self.depth = 0
        self.fuel = 512

    def tick(self):
        self.fuel -= 1
        need(self.fuel >= 0)

    def invoke(self, fn, positional, keywords):
        self.depth += 1
        need(self.depth <= 16)
        formal = [arg.arg for arg in fn.args.args]
        need(len(positional) <= len(formal))
        frame = dict(zip(formal, positional, strict=False))
        need(set(formal[len(positional) :]) == keywords.keys())
        frame.update(keywords)
        value = self.block(fn, frame, fn.body)
        self.depth -= 1
        return value[0] if value else None

    def block(self, fn, frame, body):
        for stmt in body:
            self.tick()
            if isinstance(stmt, ast.Return):
                return (self.value(fn, frame, stmt.value) if stmt.value else None,)
            if isinstance(stmt, ast.If):
                cond = self.value(fn, frame, stmt.test)
                need(type(cond) is bool)
                if out := self.block(fn, frame, stmt.body if cond else stmt.orelse):
                    return out
            elif isinstance(stmt, ast.Assign):
                need(len(stmt.targets) == 1)
                v = self.value(fn, frame, stmt.value)
                lhs = stmt.targets[0]
                if isinstance(lhs, ast.Name):
                    frame[lhs.id] = v
                else:
                    self.member(self.value(fn, frame, lhs.value), lhs, "set", [v], {})
            elif isinstance(stmt, ast.Expr):
                self.value(fn, frame, stmt.value)
            else:
                need(isinstance(stmt, ast.Pass))

    def member(self, obj, site, kind, args, kw):
        need(isinstance(obj, Object))
        name = site.attr
        table = self.program.classes[obj.cls].get(name)
        if table:
            need(kind in table)
            owner, fn = table[kind]
            key = f"{self.program.path}::{owner}.{name}#{kind}"
            self.trace.append([kind, obj.serial, key, span(site)])
            if key in self.targets:
                self.accesses.append(key)
            return self.invoke(fn, [obj, *args], kw)
        need(kind != "call")
        self.trace.append(["write" if kind == "set" else "read", obj.serial, name, span(site)])
        if kind == "set":
            obj.values[name] = args[0]
        else:
            need(name in obj.values)
            return obj.values[name]

    def value(self, fn, frame, node):
        self.tick()

        def get(expr):
            return self.value(fn, frame, expr)

        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            need(node.id in frame)
            return frame[node.id]
        if isinstance(node, ast.Attribute):
            return self.member(get(node.value), node, "get", [], {})
        need(isinstance(node, ast.Call))
        callee = node.func
        if isinstance(callee, ast.Attribute):
            obj = get(callee.value)
        args = [get(item) for item in node.args]
        kw = {k.arg: get(k.value) for k in node.keywords}
        need(None not in kw and len(kw) == len(node.keywords))
        if isinstance(callee, ast.Attribute):
            return self.member(obj, callee, "call", args, kw)
        need(isinstance(callee, ast.Name) and callee.id not in self.program.locals[fn])
        name = callee.id
        if name in self.program.functions:
            return self.invoke(self.program.functions[name], args, kw)
        need(name in self.program.classes)
        self.next += 1
        obj = Object(name, self.next)
        self.trace.append(["new", self.next, name, span(node)])
        init = self.program.classes[name].get("__init__")
        if init:
            need(self.invoke(init["call"][1], [obj, *args], kw) is None)
        else:
            need(not args and not kw)
        return obj


def analyze(trees, targets, ids):
    rows = slice_tests(trees, targets, ids)
    try:
        program = Local(trees)
    except Open:
        program = None
    for sid in ids:
        r = rows[sid]
        r.update(state=r.get("state", "open"), accesses=[], trace=[])
        path, _, name = sid.partition("::")
        if program is None or program.path != path or name not in program.functions:
            continue
        walk = Walk(program, targets)
        try:
            walk.invoke(program.functions[name], [], {})
        except Open:
            continue
        r.update(state="closed", accesses=walk.accesses, trace=walk.trace)
    return rows


def parse(files):
    trees, remaining = {}, 80_000
    for path, text in sorted(files.items()):
        tree = trees[path] = ast.parse(text)
        todo = [(tree, 1)]
        while todo:
            node, depth = todo.pop()
            remaining -= 1
            need(remaining >= 0 and depth <= 48)
            todo.extend((child, depth + 1) for child in ast.iter_child_nodes(node))
    return trees


def study(base, head, tests):
    """Return JSON diagnostics only. A missing or unsupported candidate makes no claim."""
    report = dict(targets={}, tests={}, refusal="unsupported")
    try:
        ids = sorted(set(tests))
        need(len(ids) <= 256)
        for files in (base, head):
            need(len(files) <= 64 and sum(map(len, files.values())) <= 500_000)
        report["sources"] = [
            hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
            for files in (base, head)
        ]
        changed = [p for p in base.keys() & head.keys() if base[p] != head[p]]
        need(any("property" in base[p] or "property" in head[p] for p in changed))
        revisions = []
        for files in (base, head):
            trees = parse(files)
            revisions.append((trees, properties(trees)))
        (left, old), (right, new) = revisions
        targets = {}
        for key in sorted(old.keys() & new.keys()):
            before, after = old[key], new[key]
            if ast.dump(before) != ast.dump(after):
                targets[key] = [span(before), span(after)]
        need(0 < len(targets) <= 16)
        a = analyze(left, targets, ids)
        b = analyze(right, targets, ids)
        report.update(
            targets=targets, tests={sid: dict(base=a[sid], head=b[sid]) for sid in ids}, refusal=""
        )
    except (Open, SyntaxError, ValueError, RecursionError, OverflowError):
        pass
    return report

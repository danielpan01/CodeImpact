"""Prove that a collected test finishes without a changed operation, or say what is missing.

Reaching an edit needs one path. Avoiding it needs all of them, so every parameter row, branch
script, startup effect and callback has its own obligation, in both revisions. Any obligation
that is not discharged keeps the recommendation.
"""

import ast
import re
from dataclasses import dataclass, field

from scripts import operation_exports
from scripts.operation_contract import LIMITS, OBLIGATIONS
from scripts.operation_engine import Frame
from scripts.operation_harness import innermost, trace
from scripts.operation_library import FRAMEWORKS, STDLIB, builtin, stamped
from scripts.operation_values import (
    Extern,
    Func,
    Gen,
    Inst,
    Iter,
    Klass,
    Map,
    Method,
    Mod,
    Seq,
    Unknown,
    Wrapper,
    members,
    typename,
)

WORD = re.compile(r"[A-Za-z_]\w*")
DYNAMIC = frozenset(
    """eval exec compile globals locals vars __import__ import_module reload __subclasses__
    _getframe currentframe""".split()
)
LOOKUPS = frozenset("getattr setattr delattr hasattr".split())
PLUGINS = frozenset(("asyncio test runner", "pytest-mock"))


def imported(node):
    """Every part of the module names that an import statement mentions."""
    parts = [getattr(node, "module", None) or "", *(a.name for a in node.names)]
    return {x for part in parts for x in part.split(".") if x}


class Names:
    """Identifiers of one revision and the definitions that carry them. Receivers are ignored."""

    def __init__(self, side):
        self.side = side
        self.defs = {}
        self.known = {}
        self.lists = {key[0]: mark for key, mark in side.gaps.items()}
        self.functions = {key[0]: mark for key, mark in side.defaults.items()}
        self.words = {}
        self.notes = set()
        for tree in side.trees.values():
            for node in ast.walk(tree):
                for note in (getattr(node, "annotation", None), getattr(node, "returns", None)):
                    if isinstance(note, ast.AST):
                        self.notes |= {id(x) for x in ast.walk(note) if isinstance(x, ast.Constant)}
        for table in (side.bindings, side.absent):
            for names in table.values():
                for name, mark in names.items():
                    self.words.setdefault(name, mark)
        for tree in side.trees.values():
            for node in ast.walk(tree):
                for name in self.bound(node):
                    self.defs.setdefault(name, []).append(node)
        self.loads = {}
        self.loads = self.loading()

    def loading(self):
        """Last name of every module whose import runs a changed statement, to its first mark."""
        found, later = {}, {}
        for path, tree in self.side.trees.items():
            name = path.removesuffix(".py").removesuffix("/__init__").rpartition("/")[2]
            pending = list(tree.body)
            while pending:
                x = pending.pop()
                for table in (self.side.nodes, self.side.after, self.side.startup):
                    if id(x) in table:
                        found.setdefault(name, table[id(x)])
                if isinstance(x, (ast.Import, ast.ImportFrom)):
                    later.setdefault(name, set()).update(imported(x))
                body = (
                    x.body
                    if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
                    else ()
                )
                inside = body if isinstance(body, list) else [body]
                pending += [c for c in ast.iter_child_nodes(x) if not any(c is b for b in inside)]
        size = -1
        while size != len(found):
            size = len(found)
            for name, used in later.items():
                mark = next((found[x] for x in sorted(used) if x in found), None)
                if mark is not None:
                    found.setdefault(name, mark)
        return found

    @staticmethod
    def bound(node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return [node.name]
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            return [
                x.id if isinstance(x, ast.Name) else x.attr
                for t in targets
                for x in ast.walk(t)
                if isinstance(x, (ast.Name, ast.Attribute)) and isinstance(x.ctx, ast.Store)
            ]
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            return [a.asname for a in node.names if a.asname]
        return []

    def facts(self, node):
        """(changed operation inside, identifiers, dynamic lookup) for one definition."""
        if id(node) not in self.known:
            side, mark, words, dynamic = self.side, None, set(), None
            for x in ast.walk(node):
                mark = mark or next(
                    (
                        t[id(x)]
                        for t in (
                            side.nodes,
                            side.after,
                            side.signed,
                            side.startup,
                            self.functions,
                        )
                        if id(x) in t
                    ),
                    None,
                )
                for value in vars(x).values():
                    if isinstance(value, list) and id(value) in self.lists:
                        mark = mark or self.lists[id(value)]
                if isinstance(x, ast.Name):
                    words.add(x.id)
                elif isinstance(x, ast.Attribute):
                    words.add(x.attr)
                elif isinstance(x, (ast.Import, ast.ImportFrom)):
                    words.update(a.name.rpartition(".")[2] for a in x.names)
                    loaded = (self.loads[n] for n in sorted(imported(x)) if n in self.loads)
                    mark = mark or next(loaded, None)
                elif isinstance(x, ast.Constant) and isinstance(x.value, str):
                    if x.value.isidentifier() and x.value in self.defs:
                        words.add(x.value)
                    elif id(x) in self.notes:
                        words.update(WORD.findall(x.value))
                if isinstance(x, ast.Call):
                    name = getattr(x.func, "id", getattr(x.func, "attr", None))
                    if name in DYNAMIC:
                        dynamic = name
                    if name in LOOKUPS and len(x.args) > 1:
                        if not isinstance(x.args[1], ast.Constant):
                            dynamic = name
            self.known[id(node)] = mark, frozenset(words), dynamic
        return self.known[id(node)]

    def leads(self):
        """Every name whose definitions may enter the change, by mentioned names alone."""
        known, table = set(self.words), {}
        for name, nodes in self.defs.items():
            words = set()
            for node in nodes:
                mark, mentioned, dynamic = self.facts(node)
                words |= mentioned
                if mark is not None or dynamic is not None:
                    known.add(name)
            table[name] = words
        size = -1
        while size != len(known):
            size = len(known)
            known |= {name for name, words in table.items() if not words.isdisjoint(known)}
        return frozenset(known)


def names(world):
    if world.names is None:
        world.names = Names(world.side)
        world.leads = world.names.leads()
        world.anchors = anchors(world.side)
    return world.names


def anchors(side):
    """Statements whose completion implies that a changed operation was observed.

    This knows nothing about evaluation. It only compares executed statements with the syntax
    that they cannot avoid, so a missed observation refuses the proof instead of passing.
    """
    ran, passed = {}, {}
    marks = {**side.after, **side.nodes}

    def always(node):
        """Subexpressions that evaluate whenever this one completes."""
        yield node
        if isinstance(node, (ast.Lambda, ast.GeneratorExp)):
            return
        for key, value in ast.iter_fields(node):
            if isinstance(node, ast.BoolOp) and key == "values":
                value = value[:1]
            elif isinstance(node, ast.IfExp) and key != "test":
                continue
            elif isinstance(node, ast.Compare) and key == "comparators":
                value = value[:1]
            elif isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp)):
                value = [value[0].iter] if key == "generators" else []
            for x in value if isinstance(value, list) else [value]:
                if isinstance(x, (ast.expr, ast.keyword)):
                    yield from always(x)

    for tree in side.trees.values():
        for node in ast.walk(tree):
            if isinstance(node, ast.stmt):
                if id(node) in marks:
                    ran[id(node)] = marks[id(node)]
                header = [
                    x
                    for key, value in ast.iter_fields(node)
                    for x in (value if isinstance(value, list) else [value])
                    if isinstance(x, (ast.expr, ast.withitem))
                    and not (isinstance(node, ast.Assert) and key == "msg")
                    and key not in ("annotation", "returns")
                ]
                header = [x.context_expr if isinstance(x, ast.withitem) else x for x in header]
                for x in header:
                    for y in always(x):
                        if id(y) in marks and not isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                            ran.setdefault(id(node), marks[id(y)])
            for value in vars(node).values():
                if isinstance(value, list) and value and isinstance(value[0], ast.stmt):
                    for i in range(len(value) + 1):
                        mark = side.gaps.get((id(value), i))
                        if mark is not None:
                            if i < len(value):
                                ran.setdefault(id(value[i]), mark)
                            if i:
                                passed.setdefault(id(value[i - 1]), mark)
    return ran, passed


SPECIAL = ("loader", "module name", "iterator", "untracked value")


def leak(run_exposed, state, world):
    """First way an outside operation could enter the change through code it received."""
    table = names(world)
    pending, seen, words = [], set(), set()
    exposed = dict(run_exposed)
    queue = list(exposed.items())
    while queue or pending:
        while queue:
            (kind, where, qual), (via, node) = queue.pop()
            if kind in SPECIAL:
                name = "loaders" if kind in ("loader", "module name") else "callbacks"
                return name, f"{kind} {where} via {via}"
            pending.append((node, via))
        node, via = pending.pop()
        if id(node) in seen:
            continue
        seen.add(id(node))
        mark, mentioned, dynamic = table.facts(node)
        where = f"{getattr(node, 'name', type(node).__name__)} via {via}"
        if mark is not None:
            return "callbacks", f"{mark.hunk} through {where}"
        if dynamic is not None:
            return "callbacks", f"dynamic {dynamic} in {where}"
        for word in sorted(mentioned - words):
            words.add(word)
            if word in table.words:
                return "callbacks", f"changed name {word} through {where}"
            pending += [(n, via) for n in table.defs.get(word, ())]
            for entry in state(word):
                if entry[0] not in exposed:
                    exposed[entry[0]] = entry[1]
                    queue.append(entry)
    return None


# How a use treats a stored container. These calls never hand out a member, or only read it.
ASKING = frozenset("bool callable hash id isinstance issubclass len print repr str type".split())
PROOFS = frozenset("isfunction isclass ismethod ismodule isbuiltin isroutine".split())
PATCHES = frozenset("object setattr delattr raises".split())
READING = frozenset(
    "all any dict enumerate filter frozenset iter list map max min range reversed set sorted sum "
    "tuple zip".split()
)
ACCESS = frozenset(
    "copy count decode difference elements encode endswith format get index intersection "
    "isdisjoint issubset issuperset items join keys lower most_common split startswith strip "
    "symmetric_difference union upper values".split()
)
HOOKS = frozenset(
    "setUp tearDown asyncSetUp asyncTearDown setUpClass tearDownClass setUpModule tearDownModule "
    "setup_module teardown_module setup_function teardown_function setup_class teardown_class "
    "setup_method teardown_method setup teardown runTest".split()
)
PATCHED = "a patched name"
REGISTER = "addHandler", "addFilter"
REBUILT = frozenset("__bases__ __class__ __code__ __defaults__ __dict__ __kwdefaults__".split())
PROBES, STEPS = 48, 20_000  # rows and branch scripts of one other test, and their steps
ROUNDS = 4  # passes over one test while more places turn out to be undecided
KEPT, DEEP = 100, 9  # nothing gets out of a container; levels of nesting that are told apart
# The runner never starts such a test.
ABSENT = ("skipped test", "test is not collected", "test class is not collected")
ONCE = frozenset("setUpClass setup_class setUpModule setup_module".split())


class Effects:
    """How the body of one function can change state that outlives the call.

    `uses` holds outer names and attributes and `given` holds parameters. The number says how
    much of a container stored there gets out: 0 itself, 1 a member, KEPT nothing at all.
    """

    def __init__(self, world, node, cls):
        self.world = world
        self.binds, self.stores = set(), {}
        self.uses, self.given = {}, {}
        self.parents = {id(c): p for p in ast.walk(node) for c in ast.iter_child_nodes(p)}
        self.made = {}  # name -> what is called for each value that it gets
        self.loaded, self.shared, self.proven = {}, set(), set()
        self.handed = set()  # names whose whole value goes somewhere else
        self.keyed = False  # a lookup under a key, which fills some dictionaries
        self.opened, self.closes = False, False  # patches without a `with` or a decorator
        self.registers = set()  # names given to a registry of the standard library
        for n in ast.walk(node):
            if isinstance(n, ast.If):
                self.proven |= {ast.dump(x) for x in proofs(n.test)}
            if isinstance(n, (ast.Global, ast.Nonlocal)):
                self.shared |= {*n.names}
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                self.loaded.setdefault(n.id, []).append(n)
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                p = self.parents.get(id(n))
                call = (
                    getattr(p, "value", None) if isinstance(p, (ast.Assign, ast.AnnAssign)) else 0
                )
                dotted = isinstance(call, ast.Call) and all(
                    isinstance(x, (ast.Name, ast.Attribute, ast.Load)) for x in ast.walk(call.func)
                )
                self.made.setdefault(n.id, []).append(call.func if dotted else None)
        if isinstance(node, ast.Module):
            self.body(node.body, {}, frozenset(), frozenset())
        else:
            self.scan(node, cls, {}, frozenset(), frozenset())

    def scan(self, fn, cls, receivers, local, params):
        scope, a = self.world.scope(fn), fn.args
        named = [p.arg for p in (*a.posonlyargs, *a.args)]
        own = {*named, *(p.arg for p in (*a.kwonlyargs, a.vararg, a.kwarg) if p is not None)}
        receivers = {name: r for name, r in receivers.items() if name not in own}
        plain = {getattr(d, "id", None) for d in getattr(fn, "decorator_list", ())}
        if cls is not None and named and "staticmethod" not in plain:
            shared = "classmethod" in plain or named[0] in ("cls", "mcs", "metacls")
            receivers[named[0]] = "class" if shared else "self", cls
        outer = scope.globals | scope.nonlocal_
        self.binds |= outer
        local, params = (local | scope.local) - outer, (params - scope.local) | own
        body = fn.body if isinstance(fn.body, list) else [fn.body]
        self.body(body, receivers, local, params)

    def body(self, pending, receivers, local, params):
        pending = list(pending)
        while pending:
            n = pending.pop()
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                pending += [*getattr(n, "decorator_list", ()), *n.args.defaults]
                pending += [d for d in n.args.kw_defaults if d is not None]
                self.scan(n, None, receivers, local, params)
                continue
            if isinstance(n, ast.ClassDef):
                pending += [*n.decorator_list, *n.bases, *n.keywords]
                for s in n.body:
                    if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        pending += s.decorator_list
                        self.scan(s, n, receivers, local, params)
                    else:
                        pending.append(s)
                continue
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                if n.id in params:
                    self.note(self.given, n.id, n)
                elif n.id not in local:
                    self.note(self.uses, n.id, n)
            elif isinstance(n, ast.Attribute):
                who = self.who(n.value, receivers, local, params)
                if not isinstance(n.ctx, ast.Load):
                    self.stores[(None, None, None) if n.attr in REBUILT else (n.attr, *who)] = None
                elif n.attr == "register":
                    self.stores[("register()", None, None)] = None
                elif n.attr == "__dict__":
                    self.space(n, who)
                self.note(self.uses, n.attr, n)
            elif isinstance(n, ast.Subscript):
                self.keyed |= isinstance(n.ctx, ast.Load)
            elif isinstance(n, ast.Call):
                name = getattr(n.func, "id", getattr(n.func, "attr", None))
                own = isinstance(n.func, ast.Attribute)
                owner = getattr(getattr(n.func, "value", None), "id", None)
                if name in REGISTER or owner in ("atexit", "codecs", "signal"):
                    given = [x for a in (*n.args, *n.keywords) for x in ast.walk(a)]
                    self.registers |= {getattr(x, "id", getattr(x, "attr", None)) for x in given}
                self.opened |= name == "MonkeyPatch"
                if own and name == "start" and not n.args:
                    self.opened |= patcher(n.func.value, patchers(self.world))
                if name in (
                    ("__setattr__", "__delattr__") if own else ("setattr", "delattr", "vars")
                ):
                    args = [n.func.value, *n.args] if own else n.args
                    who = self.who(args[0], receivers, local, params) if args else ()
                    text = getattr(args[1], "value", None) if len(args) > 1 else None
                    if name == "vars":
                        self.space(n, who or (None, None))
                    elif who:
                        self.stores[(text if isinstance(text, str) else None, *who)] = None
                elif name == "getattr" and not own and len(n.args) > 1:
                    text = getattr(n.args[1], "value", None)
                    self.note(self.uses, text if isinstance(text, str) else None, n)
                elif name in ("globals", "locals") and not own:
                    self.space(n, (None, None))
            pending += ast.iter_child_nodes(n)

    def space(self, node, who):
        """A namespace in the form of a dictionary gives every value in it, whatever its name."""
        level = self.level(node, keyed=True)
        if level == 0:
            self.stores[(None, *who)] = None
        if level < KEPT:
            self.uses[None] = min(self.uses.get(None, KEPT), max(level - 1, 0))

    def who(self, node, receivers, local, params):
        """How a receiver is bound: to `self`, a class, a global, results of calls, or unknown."""
        root = node
        while isinstance(root, ast.Attribute):
            root = root.value
        if isinstance(root, ast.Name) and root.id not in local | params | receivers.keys():
            return "named", node
        if not isinstance(node, ast.Name):
            return None, None
        if node.id in receivers:
            return receivers[node.id]
        made = self.made.get(node.id)
        if node.id not in local or node.id in params or not made or None in made:
            return None, None
        roots = [next(x for x in ast.walk(call) if isinstance(x, ast.Name)) for call in made]
        if any(x.id in local | params for x in roots):
            return None, None
        return "made", tuple(made)

    def note(self, table, name, node):
        level, p = self.level(node), self.parents.get(id(node))
        table[name] = min(table.get(name, KEPT), level)
        self.closes |= name in ("stop", "stopall", "undo")
        # The access functions are looked at on their own, and a patch is undone or followed.
        patches = isinstance(p, ast.Call) and (
            getattr(p.func, "attr", None) in PATCHES
            or getattr(p.func, "id", None) in ("getattr", "setattr", "delattr", "vars", "dir")
        )
        if level == 0 and not isinstance(p, ast.Attribute) and not patches:
            self.handed.add(name)

    def level(self, node, seen=(), keyed=False):
        """How deep below this container the first object lies that gets out. 0 is itself.

        A `keyed` one is known to be a dictionary, so that a loop over it only gives keys.
        """
        p, each = self.parents.get(id(node)), KEPT if keyed else 1
        if self.proven and self.tested(node):
            return KEPT
        if isinstance(p, ast.Subscript):
            if p.slice is node:
                return KEPT
            if not isinstance(p.ctx, ast.Load):
                return 0
            inner = self.level(p, seen)
            return max(1, inner) if isinstance(p.slice, ast.Slice) else 1 + inner
        if isinstance(p, ast.Attribute):
            if not isinstance(p.ctx, ast.Load):
                return KEPT
            call = self.parents.get(id(p))
            if not (isinstance(call, ast.Call) and call.func is p and p.attr in ACCESS):
                return 0
            if p.attr in ("count", "index", "keys") or self.level(call, seen) >= KEPT:
                return KEPT
            return 1 + self.level(call, seen) if p.attr == "get" else 1
        if isinstance(p, ast.Call):
            name = getattr(p.func, "id", None)
            if node is p.func or name in ASKING or getattr(p.func, "attr", None) in PROOFS:
                return KEPT
            return 0 if name not in READING else 1 if name == "dict" else each
        if isinstance(p, (ast.BoolOp, ast.Await)) or isinstance(p, ast.IfExp) and p.test != node:
            return self.level(p, seen, keyed)
        if isinstance(p, (ast.Starred, ast.comprehension, ast.For, ast.AsyncFor)):
            return each
        if isinstance(p, ast.BinOp) or isinstance(p, ast.AugAssign) and node is p.value:
            return 1
        if isinstance(p, ast.keyword) and p.arg is None:
            return 1
        if isinstance(p, ast.Assign) and len(p.targets) == 1 and self.private(p):
            name = p.targets[0].id
            uses = () if name in seen else self.loaded.get(name, ())
            return min((self.level(x, (*seen, name), keyed) for x in uses), default=KEPT)
        asked = ast.Compare, ast.FormattedValue, ast.Expr, ast.Assert, ast.If, ast.While, ast.IfExp
        return KEPT if isinstance(p, (*asked, ast.Slice, ast.UnaryOp)) else 0

    def tested(self, node):
        """Did a branch around this expression find that it is a function, class or module?"""
        text, child = ast.dump(node), node
        while text in self.proven and child is not None:
            p = self.parents.get(id(child))
            if isinstance(p, ast.If) and any(child is s for s in p.body):
                if any(ast.dump(x) == text for x in proofs(p.test)):
                    return True
            child = p
        return False

    def private(self, assign):
        """Does this statement bind a name that only the same function can read?"""
        target, p = assign.targets[0], assign
        while p is not None and not isinstance(p, (ast.ClassDef, ast.Module)):
            if isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return isinstance(target, ast.Name) and target.id not in self.shared
            p = self.parents.get(id(p))
        return False


def proofs(test):
    """What a condition shows to be a function, class, module or property when it holds."""
    for x in test.values if isinstance(test, ast.BoolOp) and type(test.op) is ast.And else [test]:
        if isinstance(x, ast.Call) and getattr(x.func, "attr", None) in PROOFS and x.args:
            yield x.args[0]
        if isinstance(x, ast.Compare) and isinstance(x.ops[0], (ast.Is, ast.Eq)):
            kind, call = getattr(x.comparators[0], "id", None), x.left
            if kind == "property" and isinstance(call, ast.Call) and len(x.ops) == 1:
                if getattr(call.func, "id", None) == "type" and len(call.args) == 1:
                    yield call.args[0]


def spread(v):
    """Containers in the namespace of a module or class, and in the modules and classes there."""
    out, pending, seen = set(), [v], set()
    while pending:
        v = pending.pop()
        if id(v) in seen:
            continue
        seen.add(id(v))
        if type(v) in (Mod, Klass):
            pending += [*v.ns.values(), *(getattr(v, "mro", None) or ())]
        else:
            out |= boxes(v)[0]
    return out


def grows(v):
    """Does a lookup under a new key store something, here or in a container inside?"""
    pending, seen = [v], set()
    while pending:
        v = pending.pop()
        if id(v) in seen:
            continue
        seen.add(id(v))
        if type(v) is Inst:
            if any("__missing__" in c.ns for c in v.cls.mro if type(c) is Klass):
                return True
            pending += [*v.fields.values(), *([v.data] if v.data is not None else [])]
        elif type(v) in (Seq, Map):
            if type(v) is Map and v.factory is not None:
                return True
            pending += members(v)
    return False


def boxes(v):
    """Containers inside a value that can change, and how deep below it the last one lies."""
    out, last, pending, seen = set(), -1, [(v, 0)], set()
    while pending:
        v, depth = pending.pop()
        v = v.data if type(v) is Inst and v.data is not None else v
        if (id(v), depth) in seen or depth > DEEP:
            continue
        seen.add((id(v), depth))
        if type(v) in (Gen, Iter):
            out.add(id(v))
            last = DEEP
        elif type(v) in (Seq, Map):
            if type(v) is Map or v.kind not in ("tuple", "frozenset"):
                out.add(id(v))
                last = max(last, depth)
            pending += [(x, depth + 1) for x in members(v)]
    return out, last


class Company:
    """Other tests of the same file that may run before one of them and change what it reads."""

    def __init__(self, world, out):
        self.world, self.table, self.out = world, names(world), out
        if not world.functions:
            for path, tree in world.side.trees.items():
                self.gather(path, tree, None)
                world.places |= {id(n): path for n in ast.walk(tree)}

    def gather(self, path, node, cls):
        for s in ast.iter_child_nodes(node):
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.world.functions[id(s)] = s, cls, path
            elif isinstance(s, ast.ClassDef):
                self.gather(path, s, s)
            elif isinstance(s, ast.stmt):
                self.world.outer.add(id(s))
                self.gather(path, s, cls)

    def conflicts(self):
        """What other tests may change for this one, as (text, places) pairs.

        `places` is None when only names tell. Then nobody knows what the test leaves behind.
        """
        self.study()
        key = self.out.path, id(self.out.target), frozenset(self.keys)
        if key not in self.world.shared:
            self.world.shared[key] = list(self.judge())
        return self.world.shared[key]

    def judge(self):
        tests, hooks, runner = self.started()
        found = self.clash(runner)
        if found is not None:
            yield f"a runner hook can change {found} for this test", None
            return
        this = self.out.qual
        others = [x for x in tests if x[0] != this and not (x[0] is None and self.same(x))]
        held = self.holders(others, hooks, tests)
        if held is not None:
            yield held, None
            return
        if not any(node is None for _, _, node in others):
            if not others or self.clash([*hooks, *(node for _, _, node in others)]) is None:
                return
        table = None
        for qual, name, node in others:
            if node is None:
                yield f"{name} is an untracked test of the same file", None
                return
            found, places = self.clash([*hooks, node]), None
            if found is None:
                continue
            table = table or self.residue(tests)
            one, own = table[qual], table.get(this)
            if one is None:
                found = self.may([*hooks, node])
                if found is None:
                    continue
            if one is not None:
                found = self.clash(one.received)
                if found is None:
                    places = meets(self.keys, one.beyond(own.wide if own is not None else {}))
                    found = next(iter(places.values()), None)
                    if found is None and not self.firm(qual, tests, hooks, table):
                        yield f"{name} may act differently after another test", None
                        return
            if found is not None:
                yield f"{name} can change {found} for this test", places
                if places is None:
                    return

    def holders(self, others, hooks, tests):
        """Code that another test left in a registry of the standard library, or replaced there."""
        table = self.residue(tests) if others else {}
        for qual, name, node in others:
            one = table[qual]
            if one is not None:
                found = leak(one.given, self.out.state, self.world) if one.given else None
                if found is not None:
                    return f"{name} left {found[1]}"
                if any(k == "outside" and x.startswith("sys.") for k, x in one.left):
                    return f"{name} leaves a name of sys replaced"
            elif node is not None:
                words = {w for n in self.reached([*hooks, node]) for w in self.effects(n).registers}
                roots = [n for w in sorted(words - {None}) for n in self.table.defs.get(w, ())]
                roots = [n for n in roots if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
                given = {("function", str(i), ""): (name, n) for i, n in enumerate(roots)}
                found = leak(given, self.out.state, self.world) if given else None
                if found is not None:
                    return f"{name} may register {found[1]}"
        return None

    def same(self, test):
        return test[2] is self.out.target and test[1] == self.out.qual.rpartition(".")[2]

    def study(self):
        """What this run read from state that is older than the test, by name and by number."""
        out, known, held = self.out, self.out.memory.known, self.out.memory.names
        self.read, self.mine, self.keys = {}, set(), set()
        for oid, name in out.reads:
            if oid == "outside":
                self.keys.add((oid, name))
            elif oid in known:
                self.keys.add((known[oid][3], name))
                if name is not None:
                    self.read.setdefault(name, []).append(known[oid][0])
        self.keys |= {(known[oid][3], name) for oid, name in out.glances if oid in known}
        asked, words, self.caches = {n for n, _ in self.keys}, {n for _, n in self.keys}, {}
        self.special = any(type(n) is tuple and n[0] == "fill" for n in words)
        for v, _, _, number in known.values():
            if type(v) is Wrapper and v.kind in ("cached", "cached_property"):
                node = code(v.parts["fn"])
                if number in asked if v.kind == "cached" else getattr(node, "name", None) in words:
                    self.caches[id(node)] = node
                    self.special |= any(boxes(x)[0] for x in v.parts.get("memo", {}).values())
        asked = set()
        for node in {id(n): n for n in (*out.bodies, out.target) if n}.values():
            a = getattr(node, "args", None)
            asked |= {p.arg for p in (*a.posonlyargs, *a.args, *a.kwonlyargs)} if a else set()
        pending, seen = [*out.seen.values(), *out.given], set()
        for name in asked & held.keys():
            pending += [value for owner, value in held[name] if owner is None]
        while pending:
            v = pending.pop()
            if id(v) in seen:
                continue
            seen.add(id(v))
            entry = known.get(id(v))
            if type(v) is Inst:
                pending += [v.data] if v.data is not None else []
                # Generated methods and copies read every field without a visible access.
                if v.cls.style in (None, "testcase") and (id(v), None) not in out.reads:
                    continue
                for name, x in v.fields.items():
                    self.read.setdefault(name, []).append(v)
                    pending.append(x)
            elif type(v) in (Seq, Map, Gen, Iter):
                self.mine |= {id(v)} & known.keys()
                pending += members(v) if type(v) in (Seq, Map) else ()
                # What it held at the start counts as well.
                first = [*entry[2][0].values(), *entry[2][1]] if entry is not None else ()
                pending += [known[i][0] for i in first if i in known]
            else:
                continue
            if entry is not None:
                self.keys.add((entry[3], None))

    def started(self):
        """Every test by name, the hooks that run with each of them and the runner's own.

        They come from the loaded modules and classes, not from the text of the file, because a
        file also collects what it imports, inherits, renames or makes.
        """
        tests, hooks, runner, seen = {}, [], [], set()
        module, own = self.out.spaces[self.out.path], self.out.owner
        own = own.mro if own is not None else ()
        chains = {id(chain[-1][2]): [name for _, name, _ in chain] for chain in self.out.classes}
        spaces = [(mod, mod is module, []) for mod in self.out.sources]
        for chain in self.out.classes:
            for c in chain[-1][2].mro:
                if type(c) is Klass and id(c) not in seen:
                    seen.add(id(c))
                    spaces.append((c, True, chains.get(id(c))))
        for space, collects, chain in spaces:
            mine = space is module or any(c is space for c in own)
            for name, value in space.ns.items():
                node = code(value)
                auto = type(value) is Wrapper and value.kind == "fixture"
                if collects and name.startswith("test"):
                    vague = type(value) is Unknown and "outside" not in value.known
                    if node is not None or vague:
                        qual = None if chain is None else ".".join([*chain, name])
                        tests[qual, id(node)] = qual, name, node
                elif node is not None and name.startswith("pytest_"):
                    runner.append(node)
                elif node is not None and not (name in ONCE and mine):
                    if name in HOOKS or auto and "autouse" in value.parts["options"]:
                        hooks.append(node)
        return list(tests.values()), hooks, runner

    def residue(self, tests):
        """What each test of the file leaves changed when any of the others ran before it.

        None stands for a test that is not followed to its end.
        """
        world, path = self.world, self.out.path
        if path in world.residues:
            return world.residues[path]
        table, stale, todo = {}, {}, [qual for qual, _, _ in tests]
        for _ in range(ROUNDS):
            for qual in todo:
                known, before = stale.get(qual, {}), table.get(qual)
                one = remains(world, path, qual, known) if qual is not None else None
                table[qual] = one.joined(before) if one is not None and before is not None else one
            todo = []
            for qual, one in table.items():
                fresh = {}
                for other in table.values() if one is not None else ():
                    if other is not None and (other is not one or one.rows > 1):
                        fresh |= meets(one.keys, other.beyond(one.wide))
                fresh = {k: x for k, x in fresh.items() if k not in stale.get(qual, {})}
                if any(number is None for number, _ in fresh):
                    table[qual] = None
                elif fresh:
                    stale[qual] = {**stale.get(qual, {}), **fresh}
                    todo.append(qual)
            if not todo:
                break
        world.residues[path] = table = {**table, **dict.fromkeys(todo)}
        world.stale[path] = stale
        return table

    def firm(self, qual, tests, hooks, table):
        """Is this test out of reach for the ones whose effect is not known?"""
        world, this = self.world, self.out.qual
        key = self.out.path, qual, this if table.get(this) is None else None
        if key not in world.firm:
            roots = [x for q, _, x in tests if table[q] is None and x is not None and q != this]
            roots += [n for q, one in table.items() if one is not None for n in one.received]
            stale, companies = world.stale[self.out.path].get(qual, {}), []
            if roots:
                remains(world, self.out.path, qual, stale, companies)
            world.firm[key] = all(c.may([*hooks, *roots]) is None for c in companies)
        return world.firm[key]

    def reached(self, roots):
        """Every function, by mentioned names alone, that this code can enter."""
        functions, seen, words, files = self.world.functions, set(), set(), self.files()
        pending, first = list(roots), {id(s) for s in roots}
        for s in roots:
            _, cls, _ = functions.get(id(s), (None, None, None))
            pending += cls.decorator_list if cls is not None else ()
        while pending:
            node = pending.pop()
            if id(node) in seen or node is self.out.target:
                continue
            seen.add(id(node))
            if isinstance(node, ast.ClassDef):
                # Outside code that holds a class can call every method of it.
                first |= {id(s) for s in node.body} if id(node) in first else set()
                pending += [*node.decorator_list, *node.body]
                continue
            named = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
            if (
                isinstance(node, ast.Module)
                or named
                and (id(node) in functions or id(node) in first)
            ):
                yield node
            _, mentioned, dynamic = self.table.facts(node)
            if dynamic is not None:
                own = {mod.path for mod in self.out.sources}
                yield from (s for s, _, p in list(functions.values()) if p not in own)
            if named:
                a = node.args
                mentioned = mentioned | {p.arg for p in (*a.posonlyargs, *a.args, *a.kwonlyargs)}
                pending += self.imported(node)
            for word in sorted(mentioned - words):
                words.add(word)
                pending += [
                    n
                    for n in self.table.defs.get(word, ())
                    if self.world.places.get(id(n)) in files and self.leads(n, word)
                ]

    def leads(self, node, word):
        """Can this definition of a name be found from another function?"""
        if id(node) in self.world.functions or id(node) in self.world.outer:
            return True
        if isinstance(node, (ast.ClassDef, ast.Import, ast.ImportFrom)):
            return True
        if id(node) not in self.world.leading:
            self.world.leading[id(node)] = {
                x.attr
                for x in ast.walk(node)
                if isinstance(x, ast.Attribute) and not isinstance(x.ctx, ast.Load)
            }
        return word in self.world.leading[id(node)]

    def files(self):
        """Every file that is loaded or that some import in these files names. None stands in."""
        known = frozenset(self.out.loaded)
        if known not in self.world.loadable:
            found, pending = {None, *known}, sorted(known)
            while pending:
                tree = self.world.side.trees.get(pending.pop())
                more = [self.world.places[id(t)] for t in self.imported(tree)] if tree else []
                pending += [path for path in more if path not in found]
                found.update(more)
            self.world.loadable[known] = found
        return self.world.loadable[known]

    def imported(self, node):
        """Files that a function body can load after this test's own imports are done."""
        if id(node) not in self.world.stems:
            stems = set()
            for s in ast.walk(node):
                if isinstance(s, (ast.Import, ast.ImportFrom)):
                    known = [getattr(s, "module", None) or "", *(a.name for a in s.names)]
                    stems |= {name.rpartition(".")[2] for name in known}
            self.world.stems[id(node)] = [
                (path, tree)
                for path, tree in self.world.side.trees.items()
                if stems
                and path.removesuffix("/__init__.py").removesuffix(".py").rpartition("/")[2]
                in stems
            ]
        return [t for path, t in self.world.stems[id(node)] if path not in self.out.loaded]

    def clash(self, roots, caches=True):
        opened, self.closed = False, False
        for node in self.reached(roots):
            path, effects = self.world.places.get(id(node)), self.effects(node)
            opened, self.closed = opened or effects.opened, self.closed or effects.closes
            found = self.changes(node, path, effects, caches)
            if found is not None:
                return found
        return PATCHED if opened else None

    def may(self, roots):
        """What these functions can change for this test when nobody follows them."""
        found = self.clash(roots)
        if found in {getattr(n, "name", None) for n in self.caches.values()}:
            found = self.clash(roots, False) or self.keeps(roots)
        return None if found == PATCHED and self.closed else found

    def keeps(self, roots):
        """Can these tests leave another result in a cache than a call from this test gives?

        This test ran the same function. So a changed place that the result depends on is found
        anyway. Undone patches, effects of the function and shared results that change are not.
        """
        tools = {"monkeypatch", "patch", "mocker", "setattr", "MonkeyPatch"}
        special = self.special or any(self.table.facts(n)[1] & tools for n in self.reached(roots))
        for n in self.reached(list(self.caches.values())):
            e = self.effects(n)
            special = special or e.binds or e.stores
        return "a cached result" if special else None

    def effects(self, node):
        if id(node) not in self.world.effects:
            _, cls, _ = self.world.functions.get(id(node), (None, None, None))
            self.world.effects[id(node)] = Effects(self.world, node, cls)
        return self.world.effects[id(node)]

    def changes(self, node, path, e, caches=True):
        """A name behind which this function can change something that the test read."""
        if caches and id(node) in self.caches:
            return getattr(node, "name", "a cached result")
        for name in sorted(e.binds & self.read.keys()):
            if any(type(o) is Frame or getattr(o, "path", None) == path for o in self.read[name]):
                return name
        for name, kind, about in e.stores:
            if kind == "made" and all(self.fresh(self.resolve(call, path)) for call in about):
                continue
            target = self.resolve(about, path) if kind == "named" else None
            if type(target) is Extern:
                if name is None or ("outside", f"{target.name}.{name}") in self.keys:
                    return f"{target.name}.{name}"
                continue
            if type(target) in (Mod, Klass, Inst, Func):
                number = self.out.memory.known.get(id(target), [None] * 4)[3]
                if any(k == number and name in (None, n) for k, n in self.keys):
                    return name or "an attribute"
                continue
            for word in sorted(self.read) if name is None else {name} & self.read.keys():
                for owner in self.read[word]:
                    if type(owner) is Func and word in owner.defaults:
                        continue
                    host = owner if kind == "class" else getattr(owner, "cls", None)
                    if kind not in ("self", "class"):
                        return word
                    if type(host) is Klass and any(
                        getattr(c, "node", 0) is about for c in host.mro
                    ):
                        return word
        held = self.out.memory.names
        for table in (e.uses, e.given):
            whole = table.get(None, KEPT)  # what is reached under a name that is not known
            for name in sorted(held if whole < KEPT else table.keys() & held.keys()):
                for owner, value in held[name]:
                    param = type(owner) is Func and owner.defaults.get(name) is value
                    if table is e.given and not (owner is None or param and owner.node is node):
                        continue
                    if table is e.uses and (owner is None or param):
                        continue
                    found, last = boxes(value)
                    if min(table.get(name, KEPT), whole) <= last and found & self.mine:
                        return name
                    if e.keyed and found & self.mine and grows(value):
                        return name
                    if name in e.handed and type(value) in (Mod, Klass):
                        if spread(value) & self.mine:
                            return name
        return None

    def resolve(self, node, path):
        """The value of a dotted global name in a file, or None."""
        steps = []
        while isinstance(node, ast.Attribute):
            steps.append(node.attr)
            node = node.value
        mod = self.out.spaces.get(path)
        value = mod and mod.ns.get(node.id, builtin(node.id))
        while steps:
            name = steps.pop()
            if type(value) in (Mod, Klass):
                value = value.ns.get(name)
            elif type(value) is Inst:
                value = value.fields.get(name)
            elif type(value) is Extern:
                value = Extern(f"{value.name}.{name}")
            elif not (type(value) is Unknown and "outside" in value.known):
                return None
        return value

    @staticmethod
    def fresh(value):
        """Does this callee build a new instance or belong to outside code?"""
        if type(value) is Klass:
            return not any("__new__" in c.ns for c in value.mro if type(c) is Klass)
        return type(value) is Extern or type(value) is Unknown and "outside" in value.known


def meets(keys, left):
    """The places, with a label each, that one run left changed and another looked up."""
    asked, out = {number for number, _ in keys}, {}
    for (number, name), label in left.items():
        if {(number, name), (number, None)} & keys or name is None and number in asked:
            plain = type(name) is not str or number == "outside"
            out[number, name] = label if plain else f"{label} {name}"
    return out


def patchers(world):
    """Names that hold a patch of the mock library somewhere, or a collection of them."""
    if "patchers" not in world.shared:
        found = {"patch"}
        for _ in range(2):  # a list of patches and then the variable of a loop over it
            for tree in world.side.trees.values():
                for n in ast.walk(tree):
                    pairs = []
                    if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None:
                        pairs = [(t, n.value) for t in getattr(n, "targets", None) or [n.target]]
                    elif isinstance(n, (ast.For, ast.AsyncFor, ast.comprehension)):
                        pairs = [(n.target, n.iter)]
                    for target, value in pairs:
                        if patcher(value, found):
                            for x in ast.walk(target):
                                found.add(getattr(x, "id", getattr(x, "attr", None)))
        world.shared["patchers"] = found - {None, "self", "cls"}
    return world.shared["patchers"]


def patcher(node, names):
    """Does this expression mention a patch or a name that can hold one?"""
    return any(getattr(x, "id", getattr(x, "attr", None)) in names for x in ast.walk(node))


def kept(via):
    """Does this operation of the standard library keep what it gets after the call?"""
    top, last = via.partition(".")[0], via.rpartition(".")[2]
    if top == "logging":
        return last.startswith(("add", "set", "basicConfig", "dictConfig"))
    return top in ("signal", "codecs", "atexit", "threading", "concurrent", "sys", "warnings")


def code(value):
    """The syntax node of the function behind a collected name, or None."""
    while type(value) is Unknown and "decorated" in value.known:
        value = value.known["decorated"][0]
    value = innermost(value)
    value = value.func if type(value) is Method else value
    return value.node if type(value) is Func else None


@dataclass
class Remains:
    """Everything that one test may leave behind for the tests after it."""

    wide: dict = field(default_factory=dict)  # changed by its wider fixtures
    left: dict = field(default_factory=dict)  # changed by its own part
    received: list = field(default_factory=list)  # project code that outside operations hold
    given: dict = field(default_factory=dict)  # the part of it that the standard library keeps
    keys: set = field(default_factory=set)  # places that it looks up
    rows: int = 1

    def joined(self, other):
        """The test may run first or after the others, so the effects of both runs count."""
        self.wide, self.left = {**other.wide, **self.wide}, {**other.left, **self.left}
        self.received, self.keys = [*other.received, *self.received], self.keys | other.keys
        self.given = {**other.given, **self.given}
        return self

    def beyond(self, wide):
        """What it changes for a test that has these wider fixtures itself."""
        return {**self.left, **{k: x for k, x in self.wide.items() if k not in wide}}


def remains(world, path, qual, stale, companies=None):
    """Follow a test as if nothing had changed. None when a path is not followed to its end.

    Nothing is known about the `stale` places. `companies` takes one Company for each path.
    """
    found, received, row, count, steps = Remains(), {}, 0, 0, 0
    while row < found.rows:
        pending, finished = [()], False
        while pending:
            if count + len(pending) > PROBES or steps >= STEPS:
                return None
            script = pending.pop()
            out = trace(world, path, qual, row, script, wary=True, blind=True, stale=stale)
            count, steps, found.rows = count + 1, steps + out.steps, max(found.rows, out.rows)
            if out.outcome == "stopped" and out.reason in ABSENT and not out.halted:
                finished = True
                continue
            if out.outcome == "stopped" or out.memory is None or out.modeled:
                return None
            finished |= out.outcome == "finished"
            found.wide |= out.wide
            found.left |= out.marks
            received |= {id(node): node for _, node in out.exposed.values() if node is not None}
            found.given |= {k: x for k, x in out.exposed.items() if kept(x[0]) and x[1] is not None}
            company = Company(world, out)
            company.study()
            found.keys |= company.keys
            if companies is not None:
                companies.append(company)
            picks = [p for p, _ in out.taken]
            pending += [(*picks[:n], 1) for n in range(len(script), len(picks))]
        if not finished:
            return None
        row += 1
    found.received = list(received.values())
    return found


@dataclass
class Verdict:
    """`failed` maps each open obligation to its earliest reason. Empty means a full proof."""

    failed: dict = field(default_factory=dict)
    rows: list = field(default_factory=lambda: [0, 0])
    scripts: list = field(default_factory=lambda: [0, 0])
    steps: int = 0
    assumed: dict = field(default_factory=dict)
    entered: tuple = field(default_factory=lambda: (set(), set()))
    loaded: tuple = field(default_factory=lambda: (set(), set()))
    exposed: tuple = field(default_factory=lambda: (set(), set()))
    imported: tuple = field(default_factory=lambda: (set(), set()))
    inert: tuple = field(default_factory=lambda: ({}, {}))
    course: tuple = field(default_factory=lambda: ({}, {}))  # (row, script) -> how it went
    mark: object = None

    def fail(self, name, reason):
        assert name in OBLIGATIONS
        self.failed.setdefault(name, reason)


def outcome(text):
    """Typed state of an unfinished path obligation."""
    return "exhausted" if text.endswith("limit") else "unsupported"


def runner_code(world):
    """A changed file with runner hooks can be loaded by the runner itself."""
    side = world.side
    changed = {
        m.path for t in (side.nodes, side.after, side.gaps, side.startup) for m in t.values()
    }
    changed |= {m.path for t in side.bindings.values() for m in t.values()}
    changed |= {m.path for t in side.absent.values() for m in t.values()}
    for path in sorted(changed):
        name = path.rpartition("/")[2]
        if name == "conftest.py" or name.startswith("test_") or name.endswith("_test.py"):
            continue
        for node in ast.walk(side.trees[path]):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("pytest_"):
                    return f"{path} defines {node.name}"
                for d in node.decorator_list:
                    d = d.func if isinstance(d, ast.Call) else d
                    if getattr(d, "attr", getattr(d, "id", None)) in ("fixture", "hookimpl"):
                        return f"{path} defines runner fixture {node.name}"
    return None


def survey(world, i, path, qual, verdict, budget):
    """Follow every row and script of one revision, then once more without what others change."""
    stale, trial = {}, verdict
    for _ in range(ROUNDS):
        found = follow(world, i, path, qual, trial, budget, stale)
        fresh = {place: text for place, text in found.items() if place not in stale}
        if trial.failed or not fresh:
            break
        stale, trial = {**stale, **fresh}, Verdict()
    if trial is not verdict:
        for k in trial.assumed:
            verdict.assumed.setdefault(k)
        if trial.failed or fresh:
            verdict.fail("paths", next(iter(stale.values())))


def follow(world, i, path, qual, verdict, budget, stale):
    """Every row and script when nothing is known about the `stale` places.

    Returns the places that this test reads and another test or row can leave changed.
    """
    row, total, found, left = 0, 1, {}, {}
    companies = []
    while row < total:
        pending, finished = [()], False
        while pending:
            if verdict.scripts[i] + len(pending) > LIMITS["scripts"]:
                return verdict.fail("paths", "script limit") or {}
            if budget[0] <= 0:
                return verdict.fail("paths", "definition step limit") or {}
            script = pending.pop()
            out = trace(world, path, qual, row, script, wary=True, stale=stale)
            verdict.scripts[i] += 1
            verdict.steps += out.steps
            budget[0] -= out.steps
            total = max(total, out.rows)
            if total > LIMITS["rows"]:
                return verdict.fail("paths", "parameter row limit") or {}
            for k in out.assumed:
                verdict.assumed.setdefault(k)
            if out.outcome == "reached":
                verdict.mark = out.mark
                return verdict.fail("paths", f"reached {out.mark.hunk}") or {}
            if out.outcome == "stopped":
                return verdict.fail("paths", out.reason) or {}
            if out.outcome == "raised" and out.modeled:
                return verdict.fail("paths", f"unexplained {out.reason}") or {}
            if out.memory is None:
                return verdict.fail("paths", "shared setup fails") or {}
            finished |= out.outcome == "finished"
            caught = [(where, typename(exc.value)) for where, exc, _ in out.guards]
            verdict.course[i][row, script] = out.outcome, len(out.taken), caught
            account(world, i, out, verdict)
            if verdict.failed:
                return {}
            # A failing script counts too. Other state could let it pass and go on.
            company = Company(world, out)
            for text, places in company.conflicts():
                if places is None or any(number is None for number, _ in places):
                    return verdict.fail("paths", text) or {}
                found = {**dict.fromkeys(places, text), **found}
            if total > 1:
                left |= out.marks
                companies.append(company)
            picks = [p for p, _ in out.taken]
            pending += [(*picks[:n], 1) for n in range(len(script), len(picks))]
        if not finished:
            return verdict.fail("paths", "no completing script") or {}
        verdict.rows[i] = row + 1
        row += 1
    for company in companies if left else ():
        for (number, name), label in meets(company.keys, left).items():
            text = f"one row changes {label} for the next"
            if number is None:
                return verdict.fail("paths", text) or {}
            found.setdefault((number, name), text)
    return found


def account(world, i, out, verdict):
    """Startup effects, module identity, plugins and code that left tracked source."""
    side = world.side
    for mark in out.active.values():
        verdict.fail("startup", f"{mark.hunk} runs with an effect")
    loaded = set(out.loaded)
    for path in sorted(loaded & side.modes):
        verdict.fail("startup", f"{path} compiles its annotations differently")
    for done, table in zip((out.ran, out.passed), world.anchors, strict=True):
        for key in filter(done.__contains__, table):
            verdict.fail("paths", f"unobserved {table[key].hunk}")
    for (path, scope), mark in side.ordered.items():
        if path in loaded:
            verdict.fail("startup", f"{path} reorders {scope or 'module'} statements")
            verdict.mark = verdict.mark or mark
    for path in sorted(loaded & side.files):
        verdict.fail("modules", f"{path} exists in one revision")
    for mark in side.startup.values():
        if mark.path in loaded:
            verdict.inert[i].setdefault((mark.symbol, mark.span), mark)
    for name in sorted(out.imported):
        if name.partition(".")[0] in FRAMEWORKS:
            verdict.fail("loaders", f"{name.partition('.')[0]} finds project code by name")
    for kind, detail in out.assumed:
        if kind == "plugin" and detail not in PLUGINS:
            verdict.fail("plugins", detail)
        if kind == "dependency" and detail.partition(".")[0] in world.tops:
            if not stamped(detail):
                verdict.fail("modules", f"{detail} has no single captured owner")
        if kind == "dependency" and "__init__.py" in side.trees:
            verdict.fail("modules", f"{detail} may name the captured root package")
    verdict.entered[i].update(out.entered)
    verdict.exposed[i].update(out.exposed)
    verdict.loaded[i].update(loaded)
    verdict.imported[i].update(out.imported)
    exposed = {**out.lurking, **out.exposed}
    key = frozenset(id(node) for _, node in exposed.values()) | {
        entry for entry in exposed if entry[0] in SPECIAL
    }
    if key not in world.leaks:  # The text of a leak depends on the way that leads to it.
        if found := leak(exposed, out.state, world):
            verdict.fail(*found)
        else:
            world.leaks.add(key)


def borrowed(world, path, qual):
    """Another file that takes over this definition and runs it with fixtures of its own."""
    first, stem = qual.partition(".")[0], path.removesuffix(".py").rpartition("/")[2]
    ordinary = path.rpartition("/")[2].startswith("test_") or path.endswith("_test.py")
    if ordinary not in world.taken:
        taken = world.taken[ordinary] = {}
        for other, tree in world.side.trees.items():
            name = other.rpartition("/")[2]
            if ordinary and not (name.startswith("test_") or name.endswith("_test.py")):
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    source = (node.module or "").rpartition(".")[2]
                    for a in node.names:
                        name = f"* {source}" if a.name == "*" else a.name
                        taken.setdefault(name, set()).add(other)
                elif isinstance(node, ast.Attribute):
                    taken.setdefault(node.attr, set()).add(other)
    taken = world.taken[ordinary]
    found = taken.get(first, set()) | taken.get(f"* {stem}", set())
    return min(found - {path}, default=None)


def clear(worlds, path, qual, limit=None):
    """Return a Verdict for one definition over both revisions."""
    verdict = Verdict()
    budget = [limit or LIMITS["complete"]]
    for i, world in enumerate(worlds):
        names(world)
        code = runner_code(world)
        if code is not None:
            verdict.fail("plugins", code)
        other = borrowed(world, path, qual)
        if other is not None:
            verdict.fail("paths", f"{other} takes over this definition")
            return verdict
        survey(world, i, path, qual, verdict, budget)
        if verdict.failed:
            return verdict
    # Without a touched edit both revisions run the same statements in the same order.
    if verdict.entered[0] != verdict.entered[1] or verdict.course[0] != verdict.course[1]:
        verdict.fail("paths", "the revisions run different code")
    alone = sorted(verdict.loaded[0] ^ verdict.loaded[1])
    if alone:
        verdict.fail("modules", f"{alone[0]} is initialized in one revision")
    for name in sorted(verdict.imported[0] ^ verdict.imported[1]):
        # A plain standard library import only binds a name. Others run code or extend a package.
        if name not in STDLIB and not operation_exports.exported(name):
            verdict.fail("startup", f"{name} is imported in one revision")
    return verdict

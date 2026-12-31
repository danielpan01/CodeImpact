"""How code uses what it names: it reads it, changes it or passes it on."""

import ast

from scripts.avoid_check_diff import COMPREHENSIONS, FUNCTIONS

# Methods of containers and texts that leave the object as it is.
READS = set(
    """get items keys values index count copy isdisjoint issubset issuperset union intersection
    difference symmetric_difference most_common elements total""".split()
)
# Built-in functions whose result holds neither the argument nor anything inside of it.
TESTS = set(
    """len isinstance issubclass callable hash id repr str bool type hasattr format print any all
    ascii float int bytes""".split()
)
# Built-in functions whose result can hold what is inside of the argument.
COPIES = set(
    """list tuple set frozenset dict sorted min max sum enumerate zip reversed map filter iter
    next""".split()
)
LOOKUPS = {"getattr", "setattr", "hasattr", "delattr"}
PATCHES = {"setattr", "delattr", "setitem", "delitem", "object", "dict", "multiple"}
PATCHERS = {"monkeypatch", "patch", "mocker"}
CLASS_PARAMETERS = {"cls", "klass", "mcs", "mcls", "metacls"}
CLASS_METHODS = {"__new__", "__init_subclass__", "__class_getitem__"}


class Uses:
    """What happens to the objects behind the names of a definition.

    leaks: passed on or kept, so that other code can change the object itself
    inner: something inside of the object is passed on
    changed: contents changed through this name
    member: an attribute or method of the object is used that is not known to read only"""

    def __init__(self):
        self.leaks, self.inner, self.changed, self.member = {}, {}, {}, {}
        self.named, self.owned, self.vague = {}, {}, {}  # attribute stores by their receiver
        self.gives_self = False

    def add(self, other):
        for name in ("leaks", "inner", "changed", "member", "named", "owned", "vague"):
            getattr(self, name).update(getattr(other, name))
        self.gives_self = self.gives_self or other.gives_self


def uses_of(world, node):
    """Summarize a function, a lambda or a list of statements."""
    return Reader(world, node).found


class Reader:
    def __init__(self, world, node):
        self.world, self.found, self.parents = world, Uses(), {}
        self.loads, self.local, self.following = {}, set(), set()
        roots = node if isinstance(node, list) else [node]
        for root in roots:
            for n in ast.walk(root):
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                    self.loads.setdefault(n.id, []).append(n)
                for child in ast.iter_child_nodes(n):
                    self.parents[child] = n
            if isinstance(root, (*FUNCTIONS, ast.Lambda)):
                info = world.info(root)
                self.local = info.local - info.shared - info.outer
        for root in roots:
            if isinstance(root, (*FUNCTIONS, ast.Lambda)):
                self.function(root, {})
            else:
                self.visit(root, {})

    def function(self, node, bound):
        """`bound` maps local names to None, to an imported name or to 'self' and 'cls'."""
        a, info = node.args, self.world.info(node)
        inner = {k: v for k, v in bound.items() if k not in info.shared}
        inner |= dict.fromkeys(info.local)
        for n in ast.walk(node):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                for alias in n.names:
                    name = alias.asname or alias.name.split(".")[0]
                    whole = alias.name if alias.asname else name
                    inner[name] = ("import", whole.rpartition(".")[2])
        first = [*a.posonlyargs, *a.args][:1]
        if first and not isinstance(node, ast.Lambda):
            words = {d.id for d in node.decorator_list if isinstance(d, ast.Name)}
            of_class = first[0].arg in CLASS_PARAMETERS or node.name in CLASS_METHODS
            kind = "cls" if of_class or "classmethod" in words else "self"
            if "staticmethod" not in words and first[0].arg not in self.rebound(node):
                inner[first[0].arg] = (kind, first[0].arg)
        body = node.body if isinstance(node.body, list) else [node.body]
        for n in body:
            self.visit(n, inner)

    def rebound(self, node):
        return {
            n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
        }

    def visit(self, n, bound):
        if isinstance(n, (*FUNCTIONS, ast.Lambda)):
            for x in [*n.args.defaults, *n.args.kw_defaults, *getattr(n, "decorator_list", ())]:
                if x is not None:
                    self.visit(x, bound)
            self.function(n, bound)
            return
        if isinstance(n, COMPREHENSIONS):
            bound = bound | dict.fromkeys(self.world.info(n).local)
        if isinstance(n, ast.AnnAssign):
            for x in (n.target, n.value):
                if x is not None:
                    self.visit(x, bound)
            return
        if isinstance(n, ast.Name):
            self.name(n, bound)
        elif isinstance(n, ast.Attribute):
            if isinstance(n.ctx, ast.Load):
                self.mention(n.attr, n)
            else:
                self.store(n.value, n.attr, bound)
                if isinstance(self.parents.get(n), ast.AugAssign):
                    self.found.changed[n.attr] = None
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and len(n.args) > 1:
            name = n.args[1]
            if isinstance(name, ast.Constant) and isinstance(name.value, str):
                if n.func.id in ("setattr", "delattr"):
                    self.store(n.args[0], name.value, bound)
                elif n.func.id == "getattr":
                    self.mention(name.value, n)
        for child in ast.iter_child_nodes(n):
            self.visit(child, bound)

    def name(self, n, bound):
        kind = bound.get(n.id)
        if n.id in bound and kind is None:
            return
        if not isinstance(n.ctx, ast.Load):
            if isinstance(self.parents.get(n), ast.AugAssign):
                self.found.changed[n.id] = None
            return
        if kind is not None and kind[0] in ("self", "cls"):
            if self.flow(n) == "leak":
                self.found.gives_self = True
            return
        self.mention(n.id if kind is None else kind[1], n)

    def mention(self, name, n):
        flow = self.flow(n)
        table = {"leak": self.found.leaks, "inner": self.found.inner, "change": self.found.changed}
        table["member"] = self.found.member
        if flow in table:
            table[flow][name] = None

    def store(self, receiver, attr, bound):
        """An attribute is set or deleted. The receiver tells whose attribute it can be."""
        found = self.found
        if isinstance(receiver, ast.Name):
            kind = bound.get(receiver.id)
            if receiver.id not in bound:
                found.named[receiver.id, attr] = None
            elif kind is not None and kind[0] == "import":
                found.named[kind[1], attr] = None
            elif kind is None:
                found.vague[attr] = None
            elif kind[0] == "cls":
                found.owned[attr] = None
        elif isinstance(receiver, ast.Attribute) and receiver.attr != "__class__":
            found.named[receiver.attr, attr] = None
        elif isinstance(receiver, ast.Attribute):
            found.owned[attr] = None
        elif isinstance(receiver, ast.Call) and isinstance(receiver.func, ast.Name):
            (found.owned if receiver.func.id in ("type", "super") else found.vague)[attr] = None
        else:
            found.vague[attr] = None

    def flow(self, n):
        """What the surrounding code does with the value of an expression."""
        p = self.parents.get(n)
        if isinstance(p, ast.Attribute):
            call = self.parents.get(p)
            called = isinstance(call, ast.Call) and call.func is p
            if not isinstance(p.ctx, ast.Load):
                return "test"
            if p.attr in READS:
                return self.inside(call) if called else "leak"
            return "member"
        if isinstance(p, ast.Subscript):
            if p.slice is n:
                return "test"
            return self.inside(p) if isinstance(p.ctx, ast.Load) else "change"
        if isinstance(p, ast.keyword):
            call = self.parents.get(p)
            if p.arg is None:
                return "inner"
            return self.argument(call) if isinstance(call, ast.Call) else "leak"
        if isinstance(p, ast.Call):
            return "call" if p.func is n else self.argument(p)
        if isinstance(p, (ast.Compare, ast.FormattedValue, ast.JoinedStr, ast.Expr, ast.Slice)):
            return "test"
        if isinstance(p, ast.BoolOp) or isinstance(p, ast.IfExp) and p.test is not n:
            return self.flow(p)
        if isinstance(p, ast.Assign) and len(p.targets) == 1 and p.value is n:
            return self.alias(p.targets[0])
        if isinstance(p, (ast.IfExp, ast.If, ast.While, ast.Assert, ast.UnaryOp, ast.Match)):
            return "test"
        if isinstance(p, ast.BinOp):
            return self.inside(p)
        if isinstance(p, ast.comprehension):
            return "inner" if p.iter is n else "test"
        if isinstance(p, (ast.For, ast.AsyncFor, ast.Starred, ast.AugAssign)):
            return "inner"
        if isinstance(p, ast.ExceptHandler):
            return "test"
        if isinstance(p, FUNCTIONS) and n in p.decorator_list:
            return "call"
        return "leak"

    def alias(self, target):
        """A local variable gets the value. All later uses of the variable count."""
        name = getattr(target, "id", None)
        if name is None or name not in self.local or name in self.following:
            return "leak" if name not in self.following else "test"
        self.following.add(name)
        flows = {self.flow(n) for n in self.loads.get(name, ())}
        self.following.discard(name)
        order = ["leak", "change", "member", "inner"]
        return next((f for f in order if f in flows), "test")

    def argument(self, call):
        if isinstance(call.func, ast.Name):
            if call.func.id in TESTS or call.func.id in LOOKUPS:
                return "test"
            if call.func.id in COPIES:
                return self.inside(call)
        elif isinstance(call.func, ast.Attribute) and call.func.attr in PATCHES:
            owner = call.func.value
            if getattr(owner, "id", getattr(owner, "attr", "")) in PATCHERS:
                return "test"  # the runner or the block takes it back
        return "leak"

    def inside(self, n):
        """The expression holds something from inside of the object, not the object."""
        return "test" if self.flow(n) == "test" else "inner"

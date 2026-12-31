"""Follow a test in a whole run and let it fail at every statement while something is changed.

The rules are in datasets/cross-file-state-v1/CONTRACT.md, sections 3, 7 and 8. `watched()` puts
these classes in the place of the ones of milestone 98. A run first imports every file that the
runner collects. Then it looks at a given set of places after each statement.
"""

import ast
import contextlib
import copy
import posixpath
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

from scripts import metaclass_run, operation_bypass, operation_harness, operation_library
from scripts.metaclass_run import MetaCompany, MetaDelivery, MetaMemory, MetaRun, metaclass
from scripts.operation_values import (
    NATIVE,
    Inst,
    Klass,
    Mod,
    Raised,
    Stop,
    Unknown,
    Wrapper,
    foreign,
)

Place = tuple[Any, Any]
STILL = (ast.Pass, ast.Global, ast.Nonlocal, ast.Break, ast.Continue, ast.Try)
SIMPLE = (ast.Expr, ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Return, ast.Assert, ast.Delete)
KINDS = ("ordinary", "final")


@dataclass
class Plan:
    """What one run looks at, and at which points it fails."""

    order: tuple[str, ...] = ()
    keys: frozenset[Place] = frozenset()
    faults: tuple[tuple[int, str], ...] = ()
    imports: bool = False


@dataclass
class Point:
    """A statement that can fail while a watched place is changed."""

    taken: int  # decisions before it
    node: int
    line: int = 0


@dataclass
class Foreign:
    """An import that changes an object of another module."""

    writer: str
    owner: str
    label: str
    fixed: bool  # a package that holds both decides about the order


@dataclass
class Imports:
    foreign: list[Foreign] = field(default_factory=list)
    edges: set[tuple[str, str]] = field(default_factory=set)


class Watched(MetaRun):
    """One path of one test inside a run of the whole session."""

    def __init__(self, world: Any, *args: Any, **kwargs: Any) -> None:
        super().__init__(world, *args, **kwargs)
        self.plan: Plan = world.shared.get("plan") or Plan()
        self.loading: list[str] = []
        self.found = Imports()
        self.ledger: Any = None
        self.makers: dict[int, str] = {}
        self.first: Any = None  # the state before the first fixture
        self.watching: Any = None
        self.size = -1
        self.points: list[Point] = []
        self.during: dict[Place, str] = {}
        self.early: dict[Place, str] = {}  # the same while a wider scope is prepared
        self.last: dict[Place, str] = {}
        self.wanted: set[str] = set()  # modules that the test itself imports
        self.where: set[str] = set()  # files whose statements change a watched place
        world.shared["run"] = self

    # Imports

    def module(self, path: str, name: str) -> Any:
        known = self.modules.get(path)
        if self.loading:
            self.found.edges.add((self.loading[-1], path))
        if self.first is not None:
            self.wanted.add(path)
        if known is not None or not self.plan.imports:
            return super().module(path, name)
        folder = posixpath.dirname(path)
        inner = path.endswith("/__init__.py")
        outer = posixpath.dirname(folder) if inner else folder
        # The package comes first and belongs to whoever asked for it.
        if name.rpartition(".")[0] and not name.startswith("?"):
            self.package(outer, name.rpartition(".")[0])
            if path in self.modules:
                return super().module(path, name)
        self.sweep()
        self.loading.append(path)
        try:
            return super().module(path, name)
        finally:
            self.sweep()
            self.loading.pop()

    def sweep(self) -> None:
        """Give every change since the last look to the module that is being imported."""
        writer = self.loading[-1] if self.loading else ""
        if self.ledger is None:
            self.ledger = MetaMemory(self)
            self.ledger.started = False
        ledger = self.ledger
        before = {entry[3]: entry[2][0] for entry in ledger.known.values() if entry[2]}
        for number, name, label in ledger.changes(self):
            owner = self.makers.get(number, "") if number != "outside" else "outside"
            if owner == writer or type(name) is tuple and name[0] == "fill":
                continue
            if self.part(owner, name) and name not in before.get(number, ()):
                continue
            text = label if type(name) is not str or number == "outside" else f"{label} {name}"
            self.found.foreign.append(Foreign(writer, owner, text, self.fixed(writer, owner)))
        for entry in list(ledger.known.values()):
            for v, label in ledger.look(entry):
                ledger.add(v, label)
        ledger.moved = set()
        ledger.extend(self)
        ledger.replaced = {n: operation_harness.same(v) for n, v in self.overrides.items()}
        for _, _, _, number in ledger.known.values():
            self.makers.setdefault(number, writer)

    def part(self, owner: str, name: Any) -> bool:
        """A package gets the name of each module in it that somebody imports."""
        if type(name) is not str or not owner.endswith("__init__.py"):
            return False
        folder = posixpath.dirname(owner)
        inside = (f"{folder}/{name}.py", f"{folder}/{name}/__init__.py")
        value = self.modules[owner].ns.get(name) if owner in self.modules else None
        return type(value) is Mod and value.path in inside

    def fixed(self, *paths: str) -> bool:
        """Is a package being imported that holds all these files? Then it sets the order."""
        folders = [posixpath.dirname(p) for p in self.loading if p.endswith("__init__.py")]
        return any(all(p.startswith(f"{f}/" if f else "") for p in paths) for f in folders)

    # State

    def begin(self, memory: Any) -> None:
        """The first fixture comes next. Remember which objects are watched."""
        self.first = memory
        self.watching = object.__new__(MetaMemory)
        self.size = -1

    def relevant(self) -> dict[Place, str]:
        """Watched places that differ now from the start of the test."""
        if self.watching is None or not self.plan.keys:
            return {}
        first, asked = self.first, {number for number, _ in self.plan.keys}
        if self.size != len(first.known):  # a module that is loaded late adds its objects
            self.size = len(first.known)
            self.watching.known = {i: e for i, e in first.known.items() if e[3] in asked}
        self.watching.moved, self.watching.replaced = first.moved, first.replaced
        changed = {(k, n): label for k, n, label in self.watching.changes(self)}
        return operation_bypass.meets(self.plan.keys, changed) if changed else {}

    def look(self) -> None:
        now = self.relevant()
        if now:
            if now.keys() - self.during.keys():
                self.where.add(self.path)
            (self.during if self.memory is not None else self.early).update(now)

    def fail(self, node: Any) -> None:
        """One more point where this path can fail. The plan says whether it does."""
        now = self.relevant()
        if not now or self.memory is None:
            return
        if now.keys() - self.during.keys():
            self.where.add(self.path)
        self.during.update(now)
        self.last = now
        number = len(self.points)
        self.points.append(Point(len(self.taken), id(node), getattr(node, "lineno", 0)))
        for place, kind in self.plan.faults:
            if place == number:
                exc = foreign() if kind == KINDS[0] else Inst(NATIVE["BaseException"])
                raise Raised(exc, node, self.path)

    def statement(self, s: Any, f: Any) -> Any:
        if self.first is None or not self.plan.keys:
            return (yield from super().statement(s, f))
        if not self.safe(s, f):
            self.fail(s)
        self.last = {}
        out = yield from super().statement(s, f)
        self.look()
        if isinstance(s, SIMPLE) and sum(isinstance(x, ast.Call) for x in ast.walk(s)) > 1:
            if self.relevant() != self.last:
                self.fail(s)  # the last part of a statement can fail as well
        return out

    def fallible(self, detail: str, node: Any) -> None:
        """An outside operation between two parts of a statement."""
        if self.first is not None and self.plan.keys and not operation_library.total(detail):
            now = self.relevant()
            if now and now != self.last:
                self.fail(node)
        super().fallible(detail, node)

    def setattr(self, v: Any, name: Any, value: Any, node: Any, custom: bool = True) -> Any:
        """An object that nobody knows can be any older one with this name."""
        if type(v) is Unknown and self.first is not None:
            if any(
                n == name or type(n) is str and n.endswith(f".{name}") for _, n in self.plan.keys
            ):
                raise Stop(f"an unknown object gets another {name}")
        return super().setattr(v, name, value, node, custom)

    def safe(self, s: Any, f: Any) -> bool:
        """Section 7: a statement that cannot fail."""
        if isinstance(s, STILL):
            return True
        if isinstance(s, ast.Return):
            return s.value is None or self.still(s.value, f)
        if isinstance(s, ast.Assign) and self.still(s.value, f):
            return all(
                isinstance(t, ast.Name)
                or isinstance(t, ast.Attribute)
                and self.open(self.glimpse(t.value, f), t.attr)
                for t in s.targets
            )
        return False

    def still(self, node: Any, f: Any) -> bool:
        if isinstance(node, ast.Attribute):
            owner = self.glimpse(node.value, f)
            return self.open(owner, None) and node.attr in owner.ns
        return isinstance(node, (ast.Name, ast.Constant))

    @staticmethod
    def open(owner: Any, name: str | None) -> bool:
        """A module, or a class whose attributes no metaclass guards."""
        if type(owner) is Klass and owner.node is not None:
            return not owner.opaque and owner.meta.get("maker") is None and not metaclass(owner)
        return type(owner) is Mod and "__getattr__" not in owner.ns

    def glimpse(self, node: Any, f: Any) -> Any:
        """The value of a dotted name, without any effect."""
        if isinstance(node, ast.Attribute):
            owner = self.glimpse(node.value, f)
            return owner.ns.get(node.attr) if type(owner) in (Mod, Klass) else None
        if not isinstance(node, ast.Name):
            return None
        g = f
        while g is not None and g.kind != "module":
            if node.id in g.names:
                return g.names[node.id]
            g = g.outer
        return f.module.ns.get(node.id)


class Growing(ast.NodeTransformer):
    """Spell `x += y` as a call that can change the object behind `x`."""

    def visit_AugAssign(self, node: ast.AugAssign) -> Any:
        if not isinstance(node.target, ast.Name):
            return node
        owner = ast.Name(node.target.id, ast.Load())
        call = ast.Call(ast.Attribute(owner, "__iadd__", ast.Load()), [node.value], [])
        return [ast.fix_missing_locations(ast.copy_location(ast.Expr(call), node)), node]


class SessionCompany(MetaCompany):
    """The comparison by names, which also sees what an operator changes in place."""

    def conflicts(self) -> list[Any]:
        """The other tests of the file are compared like all tests of the run."""
        self.study()
        return []

    def effects(self, node: Any) -> Any:
        if id(node) not in self.world.effects:
            if any(isinstance(x, ast.AugAssign) for x in ast.walk(node)):
                _, cls, _ = self.world.functions.get(id(node), (None, None, None))
                grown = Growing().visit(copy.deepcopy(node))
                self.world.shared.setdefault("grown", []).append(grown)
                effects = operation_bypass.Effects(self.world, grown, cls)
                self.world.effects[id(node)] = effects
        return super().effects(node)


class SessionMemory(MetaMemory):
    """The state before the first fixture of a test. Its run looks at some of it all the time."""

    def __init__(self, run: Any) -> None:
        super().__init__(run)
        run.begin(self)


class SessionDelivery(MetaDelivery):
    """A test after the import of every file that the runner collects."""

    def collect(self) -> Any:
        run, world = self.run, self.run.world
        order = run.plan.order
        if not order:
            return super().collect()
        bases = frozenset(world.base(posixpath.dirname(p)) for p in order)
        run.bases = bases
        for path in order:
            run.module(path, world.title(path))
        run.steps = 0  # every module has a limit of its own
        module = super().collect()
        run.bases = bases
        return module


def guarded(owner: Any, name: Any) -> None:
    """Refuse a patch whose end would not bring the old state back."""
    if type(owner) is Klass and metaclass(owner.meta.get("maker")):
        if any("__setattr__" in c.ns for c in owner.meta["maker"].mro):
            raise Stop("a patch of a class with its own rules for attributes")
    if type(owner) is not Inst:
        return
    classes = [c for c in owner.cls.mro if type(c) is Klass and c.native is None]
    if any(hook in c.ns for c in classes for hook in ("__setattr__", "__delattr__")):
        raise Stop("a patch of an object with its own rules for attributes")
    if any(type(c.ns.get(name)) in (Wrapper, Inst) for c in classes):
        raise Stop("a patch of a computed attribute")


def replace(run: Any, owner: Any, name: Any, value: Any, node: Any) -> Any:
    guarded(owner, name)
    return REPLACE(run, owner, name, value, node)


def monkeypatch(run: Any, owner: Any, name: Any, args: Any, node: Any) -> Any:
    """`monkeypatch` reads an instance through its class and later stores that value in it."""
    if name in ("setattr", "delattr") and args and type(args[0]) is Inst and len(args) > 1:
        if getattr(args[1], "value", None) not in args[0].fields:
            raise Stop("a patch of an inherited attribute")
    if name in ("setitem", "delitem") and args and type(args[0]) is Inst:
        mapped(args[0])
    return (yield from MONKEYPATCH(run, owner, name, args, node))


def mapped(box: Any) -> None:
    hooks = "__setitem__", "__delitem__", "update", "clear", "copy"
    if type(box) is Inst and any(
        hook in c.ns for c in box.cls.mro if type(c) is Klass and c.native is None for hook in hooks
    ):
        raise Stop("a patch of a dictionary with its own rules")


def enter(run: Any, w: Any, node: Any, f: Any) -> Any:
    if w.kind == "patch_dict":
        mapped(w.parts["box"])
    return (yield from ENTER(run, w, node, f))


REPLACE = metaclass_run.replace
MONKEYPATCH, ENTER = operation_library.monkeypatch, operation_library.enter


@contextlib.contextmanager
def watched(world: Any, plan: Plan) -> Iterator[None]:
    """Use this file for every path that is followed inside the block."""
    places = [
        (operation_harness, "Run", Watched),
        (operation_harness, "Memory", SessionMemory),
        (operation_harness, "Delivery", SessionDelivery),
        (operation_bypass, "Company", SessionCompany),
        (operation_library, "replace", replace),
        (operation_library, "monkeypatch", monkeypatch),
        (operation_library, "enter", enter),
    ]
    saved = [getattr(module, name) for module, name, _ in places]
    world.shared["plan"] = plan
    for module, name, value in places:
        setattr(module, name, value)
    try:
        yield
    finally:
        for (module, name, _), value in zip(places, saved, strict=True):
            setattr(module, name, value)
        world.shared.pop("plan")


__all__ = ["KINDS", "Foreign", "Imports", "Plan", "Point", "Watched", "watched"]

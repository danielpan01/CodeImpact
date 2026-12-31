"""Machines of the cross-file checker: the proof, the collection and one neighbor test.

They extend the machine of the avoidance checker. See datasets/cross-file-state-v1/CONTRACT.md."""

import ast
import math
import posixpath
import sys

from scripts import avoid_check_explore, avoid_check_share
from scripts.avoid_check_explore import Clock, Findings, Vague
from scripts.avoid_check_foreign import holders
from scripts.avoid_check_state import KEEPERS, Script, Shared
from scripts.avoid_check_values import (
    MISSING,
    Again,
    Class,
    Group,
    Listing,
    Merged,
    Module,
    Raised,
    Stop,
    Table,
    Thing,
    Touch,
    Unknown,
    same,
)
from scripts.cross_file_check_names import late_names, place_words
from scripts.metaclass_avoid_check_machine import BuiltMachine, BuiltRunner

PATHS, STEPS, POINTS, ROWS = 48, 20_000, 64, 80
SMALL = dict(scripts=100_000, steps=5_000_000, restarts=12, rows=ROWS)
MARKS = (ast.Pass, ast.Global, ast.Nonlocal, ast.Break, ast.Continue, ast.Try)


class Meter:
    """The step budget of one decision."""

    def __init__(self, most=5_000_000):
        self.most, self.steps = most, 0

    def add(self, steps):
        self.steps += steps
        if self.steps > self.most:
            raise Stop("step limit of the decision")


def every(world, kind, run, meter, limit=PATHS):
    """A machine for each path of `run`. A path that a loop summary covers ends early."""
    shared, path, restarts, found = Shared(), [], 0, []
    while path is not None:
        script = Script(path)
        m = kind(world, script, shared)
        m.failure = None
        try:
            run(m)
        except Merged:
            pass
        except Again:
            shared.dirty = True
        except Raised as error:
            m.failure = error
        except (Touch, Vague) as problem:
            raise Stop(f"cannot be followed: {problem}") from None
        except RecursionError:
            raise Stop("recursion limit") from None
        meter.add(m.steps)
        if shared.dirty:
            restarts += 1
            if restarts > SMALL["restarts"]:
                raise Stop("restart limit")
            shared.dirty, path, found = False, [], []
            continue
        found.append(m)
        path = Script.after(script.path)
        if path is not None and len(found) >= limit:
            raise Stop("path limit")
    return found


# The proof -------------------------------------------------------------------------------------


class Strict(BuiltMachine):
    """An operator that changes a container in place has to be one that the machine knows."""

    def combine(self, name, fn, a, b, inplace=False):
        before = self.version
        found = yield from super().combine(name, fn, a, b, inplace=inplace)
        if inplace and isinstance(a, (Listing, Table, Group)):
            if found is not a or self.version == before:
                raise Stop(f"an operator that changes a container in place: {name}")
        return found


class Proving(Strict):
    """The machine of the proof. It also tells which modules start when something has changed."""

    def start(self, dotted, where):
        note_start(self, dotted, where, self.world.late)
        return (yield from super().start(dotted, where))


def note_start(m, dotted, where, table):
    if m.row_start is not None and m.row_start is not math.inf and where[0] != "space":
        changed = bool(m.first or m.lost or m.during or any(m.active.values()))
        table[where[1]] = table.get(where[1]) or changed


def play(m, test, row, found, clock):
    """`play` of the avoidance checker. The world names modules that are there before the test."""
    runner = BuiltRunner(m, test)
    m.drive(runner.load())
    for path in m.world.preload:
        open_file(m, path)
    table = m.drive(runner.rows())
    if len(table) > clock.limits["rows"]:
        raise Stop("row limit")
    if found.rows is None:
        found.rows = len(table)
    if found.rows != len(table):
        raise Stop("the number of rows depends on an undecided value")
    m.row_start = Thing.clock
    m.drive(runner.play(table[row]))
    return True


def prove(world, test, preload, meter):
    """What the test of the proof reads in one revision."""
    world.late, world.preload = {}, preload
    kept = avoid_check_explore.Machine, avoid_check_explore.play
    avoid_check_explore.Machine, avoid_check_explore.play = Proving, play
    clock = Clock()
    try:
        return avoid_check_explore.explore(world, test, clock), dict(world.late)
    except (Touch, Vague) as problem:
        raise Stop(f"the test cannot be followed: {problem}") from None
    finally:
        avoid_check_explore.Machine, avoid_check_explore.play = kept
        world.preload = ()
        meter.add(clock.steps)


# The collection --------------------------------------------------------------------------------


class Loading(Strict):
    """Initializes many modules and tells what each of them does to the others.

    An object belongs to the module whose start created it."""

    def setup(self):
        super().setup()
        self.loose, self.row_start = True, math.inf
        self.stack, self.spans, self.links = [], [], {}
        self.wrote, self.looked = {}, {}  # (module that runs, owner) -> places
        self.absent, self.shadowed = set(), {}
        self.calls, self.kept, self.changed, self.needs = {}, {}, {}, {}

    def half_done(self):
        return False  # a module that raises ends the collection in any case

    @property
    def top(self):
        return self.stack[-1] if self.stack else None

    def start(self, dotted, where):
        if where[0] == "space":
            return (yield from super().start(dotted, where))
        span = [Thing.clock, math.inf, where[1], tuple(self.stack)]
        self.spans.append(span)
        self.stack.append(where[1])
        try:
            module = yield from super().start(dotted, where)
        finally:
            self.stack.pop()
            span[1] = Thing.clock
        above, _, leaf = dotted.rpartition(".")
        if above in self.modules:
            old = self.modules[above].names.get(leaf, MISSING)
            if old is not MISSING and old is not module:
                self.shadowed[where[1]] = dotted
        return module

    def load_module(self, dotted, whole=None):
        found = yield from super().load_module(dotted, whole)
        if self.stack and isinstance(found, Module) and found.path:
            self.links.setdefault(self.top, {})[found.path] = None
        return found

    def owner(self, born):
        """The innermost module that was starting when the object was made."""
        found = None
        for first, last, path, _ in self.spans:
            if first < born <= last:
                found = path  # later spans that also fit are inside of the earlier ones
        return found

    def assign_to(self, table, place, born):
        owner = self.owner(born)
        if owner is None or owner != self.top:
            table.setdefault((self.top, owner), {})[place] = None

    def note_read(self, place, born, own, weak=False):
        self.assign_to(self.looked, place, born)
        if place[0] == "var":
            module = next((x for x in self.modules.values() if x.node is place[1]), None)
            if module is not None and place[2] not in module.names:
                self.absent.add(place)
        super().note_read(place, born, own, weak)

    def note_write(self, place, born, own=None, now=None):
        self.assign_to(self.wrote, place, born)
        super().note_write(place, born, own, now)

    def note_native(self, thing):
        kind = ("object", type(thing).__name__, getattr(thing, "kind", ""))
        self.assign_to(self.wrote, kind, thing.born)
        super().note_native(thing)

    def operation(self, name, values, vague=False):
        self.calls.setdefault(self.top, {})[name] = None
        super().operation(name, values, vague)

    def import_outside(self, name, how=None):
        self.needs.setdefault(self.top, {})[name.partition(".")[0]] = None
        return super().import_outside(name, how)

    def keep(self, name, values):
        before = len(self.carried)
        super().keep(name, values)
        if len(self.carried) > before:
            self.kept[self.top] = name

    def outside(self, name, args, named, vague=False):
        before = len(self.received)
        found = super().outside(name, args, named, vague)
        if len(self.received) > before and keeps(name):
            self.kept[self.top] = name
        return found

    def alter(self, what):
        if isinstance(what, str):
            self.changed.setdefault(self.top, {})[what] = None
        elif self.owner(what.born) != self.top:
            for place in holders(self, what):
                self.wrote.setdefault((self.top, self.owner(what.born)), {})[place] = None
        super().alter(what)


def collect(world, files, extra, meter):
    """Every path of an import of all collected files, and of other modules after them."""

    def run(m):
        for path in files:
            folder = posixpath.dirname(path)
            parts = folder.split("/") if folder else []
            for k in range(len(parts) + 1):
                above = "/".join([*parts[:k], "conftest.py"])
                if above in world.trees:
                    open_file(m, above)
            open_file(m, path)
        m.collection = sorted(m.paths)
        for path in extra:
            open_file(m, path)

    done = []
    for m in every(world, Loading, run, meter):
        if m.failure is None:
            done.append(m)
        elif not isinstance(m.failure.value, Unknown):
            raise Stop(f"the collection fails: {avoid_check_explore.describe(m.failure)}")
    # Outside operations return normally. The proof already assumes that.
    if not done or any(not hasattr(m, "collection") for m in done):
        raise Stop("the collection cannot be followed to its end")
    return done


def open_file(m, path):
    """Import one file the way the runner does it."""
    world = m.world
    if path in m.paths:
        return
    if not path.endswith("__init__.py"):
        m.drive(BuiltRunner(m, f"{path}::").open(path))
        return
    folder = posixpath.dirname(path)
    if not folder:
        raise Stop("a package in the root folder")
    base = world.base(folder)
    m.folders.add(base)
    dotted = folder[len(base) + 1 if base else 0 :].replace("/", ".")
    found = m.drive(m.load_module(dotted))
    if not isinstance(found, Module) or found.path != path:
        raise Stop(f"{path} is hidden by another module")


def keeps(name):
    """The operation may keep what it receives. Most of the standard library does not."""
    top = name.removeprefix("assignment to ").removeprefix("with ").partition(".")[0]
    return top not in sys.stdlib_module_names or top in KEEPERS


# One neighbor test -----------------------------------------------------------------------------


class Faulty(Strict):
    """Follows a test and lets one statement fail while a watched place has another value.

    `world.watched` holds the places, `world.plan` the number of the point that fails."""

    def setup(self):
        super().setup()
        self.loose = True
        self.saved = {}  # own key -> [place, old value, current value, patch that wrote it]
        self.touched, self.writers = {}, {}
        self.count = self.points = 0
        self.fired = self.pending = self.opening = False
        self.line, self.parked = [], {}
        self.held = []
        self.raised, self.patchers = [], []  # exceptions of `raise` and `assert`, older patches
        self.given = {}  # outside operations that receive captured code and may keep it

    def half_done(self):
        return False  # the fault points stand for every early end

    def start(self, dotted, where):
        note_start(self, dotted, where, self.world.late)
        return (yield from super().start(dotted, where))

    def s_Raise(self, s, fr):
        try:
            return (yield from super().s_Raise(s, fr))
        except Raised as error:
            self.raised.append(error.value)
            raise

    def s_Assert(self, s, fr):
        try:
            return (yield from super().s_Assert(s, fr))
        except Raised as error:
            self.raised.append(error.value)
            raise

    def odd_failure(self):
        """The test ends with an error that only this machine expects."""
        if self.failure is None or self.fired or isinstance(self.failure.value, Unknown):
            return False
        return not any(v is self.failure.value for v in self.raised)

    # Watched places ---------------------------------------------------------------------------

    def note_write(self, place, born, own=None, now=None):
        if self.row_start is not None and born <= self.row_start:
            self.record(place, own, now)
        super().note_write(place, born, own, now)

    def note_native(self, thing):
        if self.row_start is not None and thing.born <= self.row_start:
            if getattr(thing, "kind", "") == "patcher":
                self.patchers.append(thing)
            elif thing not in (self.cleanups, self.later):
                self.record(("object", type(thing).__name__, getattr(thing, "kind", "")))
        super().note_native(thing)

    def closed_patches(self):
        """An older patch object that is not active at the end is as it was."""
        good = self.patchers and not any(v.data["active"] for v in self.patchers)
        return {PATCHER} if good else set()

    def left(self):
        gone = self.closed_patches()
        return {p: wild for p, wild in super().left().items() if p not in gone}

    def remember(self, table, value):
        """A filled cache is a write, also where it only saves a later call."""
        if self.row_start is not None and table.born <= self.row_start:
            self.record(("object", "Native", "cached"))
        super().remember(table, value)

    def record(self, place, own=None, now=None):
        self.touched[place] = None
        paths = {fr.module.path for _, fr in self.line}
        self.writers.setdefault(place, set()).update(paths)
        if place not in self.world.watched:
            return
        self.count += 1
        self.pending = True
        if own is None:
            self.saved[object()] = [place, None, None, None]
        elif own not in self.saved:
            old = now()
            old = old.copy() if isinstance(old, (list, dict)) else old
            self.held += self.patches  # their identities stay valid
            self.saved[own] = [place, old, now, self.patcher]
        elif self.patcher is None and self.saved[own][3] not in {id(p) for p in self.patches}:
            self.saved[own][3] = None

    def dirty(self):
        started = {id(p) for p in self.patches}
        for _, old, now, patch in self.saved.values():
            if now is None or (patch is None or patch in started) and not same(old, now()):
                return True
        return False

    def unrestored(self):
        """Watched places that differ at the end, whoever wrote them."""
        rows = self.saved.values()
        return [place for place, old, now, _ in rows if now is None or not same(old, now())]

    def outside(self, name, args, named, vague=False):
        before = len(self.received)
        try:
            return super().outside(name, args, named, vague)
        finally:
            if self.row_start is not None and len(self.received) > before and keeps(name):
                self.given[name] = None

    # Faults -----------------------------------------------------------------------------------

    def fault(self):
        self.pending = False
        if self.fired or not self.dirty():
            return
        self.points += 1
        if self.points > POINTS:
            raise Stop("limit of fault points")
        if self.points == self.world.plan:
            self.fired = True
            raise Raised(Unknown("exception", "a failing statement", wild=1))

    def statement(self, s, fr):
        if self.row_start is None:
            return (yield from super().statement(s, fr))
        if self.pending or not self.calm(s, fr):
            self.fault()
        depth, before, opening = len(self.line), self.count, self.opening
        self.line.append((s, fr))
        self.opening = False
        try:
            found = yield from super().statement(s, fr)
        finally:
            del self.line[depth:]
            self.opening = opening
        if self.count != before and not isinstance(s, MARKS):
            if self.pending and self.final(s):
                self.pending = False  # the write was the last action of the statement
            elif not self.stores(s):
                self.fault()
        self.pending = False
        return found

    def calm(self, s, fr):
        """Section 7: the statements that cannot fail."""
        if isinstance(s, MARKS):
            return True
        if isinstance(s, ast.Expr) and isinstance(s.value, ast.Yield):
            # What the block of a `with` raises arrives here by itself.
            return s.value.value is None or self.simple(s.value.value, fr)
        if isinstance(s, ast.Return):
            return s.value is None or self.simple(s.value, fr)
        if isinstance(s, ast.Assign):
            return self.simple(s.value, fr) and all(self.easy(t, fr) for t in s.targets)
        return False

    def simple(self, n, fr):
        if isinstance(n, ast.Attribute):
            return isinstance(self.peek(n.value, fr), (Module, Class))
        return isinstance(n, (ast.Name, ast.Constant))

    def easy(self, t, fr):
        """A plain name, or an attribute of a module or class that nothing intercepts."""
        if isinstance(t, ast.Name):
            return True
        holder = self.peek(t.value, fr) if isinstance(t, ast.Attribute) else None
        if isinstance(holder, Module):
            return True
        return isinstance(holder, Class) and holder.meta is None

    def stores(self, s):
        """The last action of the statement is one store."""
        if isinstance(s, ast.Assign):
            return len(s.targets) == 1 and not isinstance(s.targets[0], (ast.Tuple, ast.List))
        if isinstance(s, ast.Delete):
            return len(s.targets) == 1
        return isinstance(s, ast.AugAssign)

    def final(self, s):
        """Nothing that can fail follows the outermost call, or the store."""
        if isinstance(s, (ast.Expr, ast.Return)):
            return isinstance(s.value, ast.Call)
        if isinstance(s, ast.Assign) and self.stores(s):
            return not isinstance(s.value, ast.Call) or isinstance(s.targets[0], ast.Name)
        return self.stores(s)

    def ev(self, n, fr):
        if self.pending:
            self.fault()
        return (yield from super().ev(n, fr))

    def call(self, fn, args, named=None):
        if self.pending:
            self.fault()
        return (yield from super().call(fn, args, named))

    def invoke(self, fn, args, named):
        before = self.count
        found = yield from super().invoke(fn, args, named)
        self.returned(before)
        return found

    def returned(self, before):
        """Captured code gave control back to a statement of its caller."""
        if self.count == before or not self.line or self.opening:
            return
        s = self.line[-1][0]
        if self.final(s) and not (
            self.stores(s) and not isinstance(getattr(s, "value", None), ast.Call)
        ):
            self.pending = True
        else:
            self.fault()

    def resume(self, g, sent=None, failure=None):
        depth, before = len(self.line), self.count
        self.line += self.parked.pop(id(g), [])
        opening, self.opening = self.opening, False
        try:
            found = yield from super().resume(g, sent, failure)
        finally:
            if g.state == "suspended":
                self.parked[id(g)] = self.line[depth:]
                self.held.append(g)
            del self.line[depth:]
            self.opening = opening
        self.returned(before)
        return found

    def open_manager(self, manager, asynchronous=False):
        """After the entry nothing can fail before the interpreter protects the block."""
        kept, self.opening = self.opening, True
        try:
            found = yield from super().open_manager(manager, asynchronous)
        finally:
            self.opening = kept
        self.pending = False
        return found

    def turn(self, s, turns, forks):
        super().turn(s, turns, forks)
        if self.row_start is not None:
            self.fault()


PATCHER = "object", "Native", "patcher"


class Trace:
    """Everything that a followed test does to older state, over all rows, paths and faults."""

    def __init__(self):
        self.left, self.writers, self.words = avoid_check_share.Left(), {}, {}
        self.touched, self.unrestored, self.bound, self.reads = {}, {}, {}, {}
        self.needs, self.calls, self.given, self.entered = {}, {}, {}, {}
        self.outside = self.dropped = False
        self.late = {}

    def add(self, m):
        self.left.add(m)
        self.touched |= m.touched
        for place, paths in m.writers.items():
            self.writers.setdefault(place, set()).update(paths)
            self.words.setdefault(place, set()).update(place_words(m, place))
        self.unrestored |= dict.fromkeys(m.unrestored())
        self.bound |= dict.fromkeys(late_names(m))
        reads = {**m.reads, **m.mentions}
        self.reads |= {p: None for p in reads if p not in m.closed_patches()}
        self.needs |= m.distributions
        self.calls |= m.operations
        self.calls |= m.opaques
        self.given |= m.given
        self.entered |= m.entered
        self.entered |= m.possible
        self.outside = self.outside or bool(m.operations or m.opaques or m.outlets)
        self.dropped = self.dropped or bool(m.dropped) or m.moved_path


def follow(world, test, watched, ways, meter):
    """All rows and paths of a test, then the same again with every fault.

    Each of the `ways` names modules that somebody else already loaded."""
    trace = Trace()
    world.late, world.watched = {}, watched
    for preload in ways:
        world.plan, world.preload = 0, preload
        most = play_all(world, test, trace, meter)
        if trace.touched.keys() & watched:
            for plan in range(1, most + 1):
                world.plan = plan
                most = max(most, play_all(world, test, trace, meter))
    trace.late, world.preload = dict(world.late), ()
    return trace


def play_all(world, test, trace, meter):
    found, row, most = Findings(), 0, 0
    clock = Clock(SMALL)
    while found.rows is None or row < found.rows:

        def run(m, row=row):
            play(m, test, row, found, clock)

        for m in every(world, Faulty, run, meter):
            if m.row_start is None:
                raise Stop("the test does not start")
            if m.odd_failure():
                raise Stop(f"it fails: {avoid_check_explore.describe(m.failure)}")
            if m.steps > STEPS * 3:
                raise Stop("step limit of one test")
            trace.add(m)
            most = max(most, m.points)
        row += 1
    return most


def outer_attribute(place):
    """The place is an attribute of an object that has no captured definition."""
    return place[0] == "attr" and "::" not in str(place[1])

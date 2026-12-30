"""State that another row or another test of the same file can leave behind."""

import ast
import re

from scripts.avoid_check_diff import FUNCTIONS
from scripts.avoid_check_digest import LOADS
from scripts.avoid_check_explore import Clock, Findings, Vague, play
from scripts.avoid_check_foreign import foreign, holders, labels
from scripts.avoid_check_machine import Machine
from scripts.avoid_check_names import PATCHERS, uses_of
from scripts.avoid_check_object import FIXED, REGISTRY
from scripts.avoid_check_reach import Reach
from scripts.avoid_check_settings import below, depends, home, owners, settings
from scripts.avoid_check_state import KEEPERS, Script, Shared
from scripts.avoid_check_tests import Runner
from scripts.avoid_check_values import (
    MISSING,
    Again,
    Class,
    Function,
    Generator,
    Group,
    Instance,
    Iterator,
    Listing,
    Merged,
    Module,
    Native,
    Outer,
    Raised,
    Stop,
    Table,
    Thing,
    Touch,
    contents,
    plain,
)
from scripts.avoid_check_world import holds_tests

WORD = re.compile(r"[.:/]")
# Names of the library that let code run beside the program or at any later moment.
STARTERS = set(
    """Thread Timer start_new_thread start_new ThreadPoolExecutor ThreadingHTTPServer submit
    signal setitimer settrace setprofile addaudithook callbacks scheduler to_thread
    run_in_executor ThreadPool Process ProcessPoolExecutor call_soon call_later call_at
    create_task ensure_future add_signal_handler""".split()
)
# Names of the library through which one test can leave code for another one.
KEEPING = STARTERS | set(
    """addHandler addFilter handlers filters register register_error excepthook displayhook
    unraisablehook showwarning formatwarning captureWarnings setLoggerClass finalize
    setLogRecordFactory dictConfig fileConfig basicConfig ContextVar setcontext copyreg meta_path
    path_hooks install_opener register_adapter register_converter register_dialect
    register_archive_format register_unpack_format register_at_fork set_event_loop
    set_event_loop_policy""".split()
)
# One other test may use this much. Its closure decides when that is not enough.
SMALL = dict(scripts=128, steps=300_000, restarts=12, rows=80)
TOTAL = 5_000_000


class Left:
    """What one test can leave behind."""

    def __init__(self):
        self.places = {}  # changed for every later test. True: the new value can lead to code
        self.during = {}  # (setup step, place), while a shared fixture is active
        self.carried = {}  # changed code that outside code keeps
        self.running = False  # outside code runs it at any time
        self.stores = {}  # (last word of the owner, attribute) that the text sets
        self.names, self.contents = {}, False  # any owner and any container, by name only
        self.members = {}  # attributes that methods set on any object
        self.words = set()  # all names of a test that is not followed
        self.altered = {}  # changed objects of the library

    def add(self, m):
        for place, wild in m.left().items():
            self.places[place] = self.places.get(place) or wild
        self.altered |= m.altered
        self.altered |= {f"{p[1]}.{p[2]}": None for p in m.left() if unnamed(p)}
        self.during |= m.during
        self.carried |= m.carried
        self.running = self.running or m.running

    def affects(self, function, steps):
        """A changed attribute, table or context of the library that this function reads."""
        places = [*self.places, *(place for step, place in self.during if step not in steps)]
        for kind, key, name in places:
            if kind == "attr" and "::" not in key and depends(function, key, name):
                return True
        if self.words & settings(function):
            return True
        names = below(home(function))[1]
        return any(n in names and word in owners(function) for word, n in self.stores)

    def may_change(self, world, place):
        """The text of a test that is not followed names the place."""
        kind, key, name = place
        if kind in ("items", "object"):
            return self.contents
        if kind in ("module", "library"):
            return False
        if name in self.names or name in self.members and str(key).endswith(" object"):
            return True
        if (WORD.split(key)[-1] if isinstance(key, str) else "", name) in self.stores:
            return True
        return kind == "var" and any((w, name) in self.stores for w in world.words(key))


def conflict(world, test, found):
    """A place that the test reads and that an earlier row or test may have changed."""
    path = test.partition("::")[0]
    for name, left in leftovers(world, path).items():
        if name == test and found.rows == 1:
            continue
        during = [p for step, p in left.during if step not in found.steps]
        others = [*left.altered, *(f"{p[1]}.{p[2]}" for p in during if unnamed(p))]
        if others:
            return f"{name.partition('::')[2]} may change {min(others)}, which is not captured"
        for place, wild in left.places.items():
            if place in found.reads or wild and place in found.mentions:
                return f"{name.partition('::')[2]} can leave {describe(place)}"
        for place in [*found.reads, *found.mentions]:
            if left.may_change(world, place):
                return f"{name.partition('::')[2]} may leave {describe(place)}"
        for step, place in left.during:
            if step not in found.steps and (place in found.reads or place in found.mentions):
                return f"a shared fixture of {name.partition('::')[2]} changes {describe(place)}"
        for _, function, _ in [p for p in found.reads if p[0] == "library"]:
            if left.affects(function, found.steps):
                return f"{name.partition('::')[2]} may change what {function} uses"
        busy = left.running or found.operations or found.opaques or found.outlets
        if left.carried and busy:
            return f"{name.partition('::')[2]} gives outside code {min(left.carried)}"
    return None


def unnamed(place):
    """An attribute of something that has no captured definition."""
    return place[0] == "attr" and "::" not in str(place[1])


def describe(place):
    kind, key, name = place
    if kind == "items":
        return f"other contents of the {name} from line {getattr(key, 'lineno', '?')}"
    return f"another state of {name or key}"


def leftovers(world, path):
    """Every test of the file with the places that it can change."""
    if path not in world.left:
        spent, found = 0, {}
        for test in tests(world, path):
            clock, left = Clock(SMALL), None
            if spent < TOTAL and not test.endswith(".*"):
                left = follow(world, test, clock)
                spent += clock.steps
            found[test] = left or enclose(world, test)
        world.left[path] = found
    return world.left[path]


def tests(world, path):
    """Identifiers of all tests that the file defines or inherits."""
    m = Machine(world, Script([]), Shared())
    m.loose = True
    runner = Runner(m, f"{path}::")
    try:
        m.drive(runner.load())
    except (Touch, Raised, Again, Merged) as problem:
        raise Stop("the other tests of the file are not known") from problem
    return [f"{path}::{name}" for name in runner.names(runner.module.names)]


def follow(world, test, clock):
    """Run a test without any claim about it. None when it cannot be followed."""
    left, found, row = Left(), Findings(), 0
    try:
        while found.rows is None or row < found.rows:
            if not run(world, test, row, found, clock, left):
                return Left()
            row += 1
    except (Stop, Touch, Vague, RecursionError):
        return None
    return left


def run(world, test, row, found, clock, left):
    """Every script of one row. False when the test is skipped or cannot start."""
    shared, path, restarts = Shared(), [], 0
    while path is not None:
        script = Script(path)
        m = Machine(world, script, shared)
        m.loose = True
        try:
            play(m, test, row, found, clock)
        except Merged:
            pass
        except Again:
            shared.dirty = True
        except Raised:
            if m.row_start is None:
                return False
        clock.count(m)
        if shared.dirty:
            restarts += 1
            if restarts > clock.limits["restarts"]:
                raise Stop("restart limit")
            shared.dirty, path = False, []
            continue
        left.add(m)
        path = Script.after(script.path)
    return True


def enclose(world, test):
    """Everything that the code in reach of a test could write, by name."""
    left, m = Left(), Machine(world, Script([]), Shared())
    m.loose = True
    runner = Runner(m, test)
    m.drive(runner.load())
    if test.endswith(".*"):
        roots = members(runner.module, test.partition("::")[2])
    else:
        roots = m.drive(runner.roots())
        roots += [mark for v in roots for mark in m.marks.get(v, ())]
        spaces = [runner.module, *(v for v in roots if isinstance(v, Class))]
        roots += [s.names["pytestmark"] for s in spaces if "pytestmark" in s.names]
        roots += [v for holder in runner.levels() for _, v in runner.fixtures(holder)]
    m.row_start = Thing.clock
    found = Reach(m, loading=True, quiet=True, whole=True)
    for value in roots:
        found.add(value)
    found.run()
    if "MonkeyPatch" in found.used or "patch" in found.used and "start" in found.used:
        found.fail("a patch that is started by hand")
    if patches(found):
        if "modules" in found.finds and (m.late_modules or {"delitem", "pop"} & found.used.keys()):
            found.fail("a module that is loaded again under a patch")
        words = replaced(m, found)
        for name in m.late_modules:
            seen = m.starts.get(name)
            if seen is None or seen & words:
                left.places["module", name, ""] = True
    uses, finds = found.uses, bool(found.finds)
    if finds:
        for path, tree in world.trees.items():
            if path != runner.module.path and holds_tests(path.rpartition("/")[2]):
                continue
            for node in outermost(tree):
                digest = world.digest(node)
                found.dynamic(path, digest)
                uses.add(world.uses(node))
                found.stores |= digest.stores
                left.names |= digest.shared
                found.used |= digest.names | digest.attrs
                found.met |= dict.fromkeys(f"code of {path}" for _ in digest.marks)
            if LOADS & found.finds.keys():
                uses.add(uses_of(world, list(tree.body)))
        left.names |= dict.fromkeys([*uses.owned, *uses.vague, *(a for _, a in uses.named)])
        left.contents, left.members = True, dict(found.stores)
    if any(name in found.stores for name in FIXED):
        found.fail("a replaced class or code")
    if found.unknown:
        raise Stop(f"{test.partition('::')[2]} may change any state: {found.unknown}")
    left.add(m)
    left.words = set(found.used)
    left.stores |= uses.named
    if KEEPING & found.used.keys() or any(owner in KEEPERS for owner, _ in uses.named):
        left.carried |= found.met
        left.running = bool(left.carried) and bool(STARTERS & found.used.keys())
    for scope, name in found.scopes:
        left.places["var", scope.node, name] = True
    if "register" in found.used:
        left.places[REGISTRY] = left.places["object", "Native", "dispatch"] = True
    Changes(m, found, left).collect()
    for what in foreign(m, found):
        if isinstance(what, str):
            left.altered[what] = None
        else:
            left.places |= dict.fromkeys(holders(m, what), True)
            if getattr(what, "shared", False):
                left.altered[what.why] = None
    return left


def patches(found):
    """The code names a tool that replaces values for some time, perhaps as a parameter."""
    if PATCHERS & found.used.keys():
        return True
    nodes = [node for node, _ in found.codes if isinstance(node, FUNCTIONS)]
    return any(a.arg in PATCHERS for n in nodes for a in ast.walk(n.args) if isinstance(a, ast.arg))


def replaced(m, found):
    """Words that the code can use to say what it replaces: all texts and patched containers."""
    trees = [node for node, _ in found.codes]
    trees += [d for c in found.classes if c.node is not None for d in c.node.decorator_list]
    pieces = [n.value for t in trees for n in ast.walk(t) if isinstance(n, ast.Constant)]
    for space in [x.names for x in [*m.modules.values(), *found.classes]]:
        pieces += [v for k, v in space.items() if k in found.used]
    words = {w for p in pieces if isinstance(p, str) for w in re.findall(r"\w+", p)}
    for n in (n for t in trees for n in ast.walk(t) if isinstance(n, ast.Call) and n.args):
        if getattr(n.func, "attr", "") in ("dict", "setitem", "delitem"):
            words |= {getattr(x, "id", getattr(x, "attr", "")) for x in ast.walk(n.args[0])}
    return words | ({"environ", "getenv"} if {"setenv", "delenv"} & found.used.keys() else set())


def members(module, name):
    """A class that only outside code can call a test class, with everything inside of it."""
    space = module.names
    for word in name.split(".")[:-1]:
        cls = space[word]
        space = cls.names
    found, stack = [], [cls]
    while stack:
        c = stack.pop()
        if isinstance(c, Class) and c not in found:
            stack += [x for o in c.order if isinstance(o, Class) for x in o.names.values()]
        found.append(c)
    return found


def outermost(tree):
    """Functions of a module and of its classes. They contain all others."""
    stack = list(tree.body)
    while stack:
        n = stack.pop()
        if isinstance(n, (*FUNCTIONS, ast.Lambda)):
            yield n
        else:
            stack += ast.iter_child_nodes(n)


class Changes:
    """What the code around a test can do to the objects that exist before it."""

    def __init__(self, m, found, left):
        self.m, self.found, self.left, self.uses = m, found, left, found.uses
        self.kept = set()

    def collect(self):
        found, uses = self.found, self.uses
        for v in list(found.things):
            if isinstance(v, (Native, Generator, Iterator)):
                if found.items:
                    self.left.places["object", type(v).__name__, getattr(v, "kind", "")] = True
                if getattr(v, "kind", "") != "cached" or patches(found):
                    self.inside(v)
            elif isinstance(v, Instance):
                for name in found.stores:
                    self.left.places["attr", self.m.holder_name(v), name] = True
                if uses.gives_self or v.payload is not MISSING:
                    self.inside(v)
            elif isinstance(v, Class):
                for name in uses.owned:
                    self.left.places["attr", v.symbol, name] = True
            elif isinstance(v, Function):
                for x in v.defaults.values():
                    self.whole(x)
        for name, v in labels(self.m, found.things):
            if name in uses.leaks:
                self.passed(v)
            elif isinstance(v, (Listing, Table, Group)):
                if name in uses.changed or name in uses.member:
                    self.whole(v)
                elif name in uses.inner:
                    self.inside(v)
            elif name in uses.inner:
                self.inside(v)
            for owner, attr in uses.named:
                if owner == name:
                    self.stored(v, attr)

    def stored(self, v, attr):
        if isinstance(v, Module):
            self.left.places["var", v.node, attr] = True
        elif isinstance(v, (Class, Function, Instance, Outer)):
            self.left.places["attr", self.m.holder_name(v), attr] = True

    def passed(self, v):
        """Other code gets the object. It can set attributes and change what is inside."""
        for attr in [*self.uses.vague, *(a for _, a in self.uses.named)]:
            self.stored(v, attr)
        self.whole(v)

    def whole(self, v):
        if isinstance(v, (Listing, Table, Group)):
            self.left.places["items", v.site, v.kind] = True
        self.inside(v)

    def inside(self, v):
        """Every container that can be reached from the object."""
        stack = list(v.names.values()) if isinstance(v, Module) else contents(v)
        while stack:
            x = stack.pop()
            if plain(x) or id(x) in self.kept:
                continue
            self.kept.add(id(x))
            if isinstance(x, (Listing, Table, Group)):
                self.left.places["items", x.site, x.kind] = True
            if isinstance(x, Class):
                stack += x.names.values()
            elif not isinstance(x, (Function, Module, Outer)):
                stack += contents(x)

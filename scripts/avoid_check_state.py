"""State of one script: decisions, written places, imports and contact with outside code."""

import abc
import decimal
import enum
import posixpath
import signal
import sys

from scripts.avoid_check_diff import FUNCTIONS
from scripts.avoid_check_foreign import CHANGERS, foreign, holders
from scripts.avoid_check_optional import MERGED, SIGNALS, optional
from scripts.avoid_check_outer import (
    MODULES,
    SPECIAL,
    VARIABLE,
    member,
)
from scripts.avoid_check_reach import LABELS, Reach
from scripts.avoid_check_settings import CONTAINERS, CONTEXT, depends
from scripts.avoid_check_values import (
    MISSING,
    Broken,
    Class,
    Contents,
    Function,
    Generator,
    Group,
    Instance,
    Iterator,
    Listing,
    Method,
    Module,
    Native,
    Outer,
    Raised,
    Stop,
    Table,
    Thing,
    Touch,
    Unknown,
    captured,
    contents,
    equal_state,
    placed,
    plain,
    same,
)
from scripts.avoid_check_world import OUTSIDE

OUTSIDE_VALUE = "changed by outside code"
# Libraries that find project code through settings or installed names.
FINDERS = set(
    """django celery sphinx scrapy airflow wagtail rest_framework channels kedro stevedore yapsy
    pluginbase nose behave pytest_django oscar mezzanine cms buildbot trac errbot sopel""".split()
)
LOADERS = set(
    """entry_points iter_entry_points load_entry_point import_string import_module load_module
    import_object import_from_string get_entry_points import_by_path""".split()
)
GENERATED = {"_version", "version", "__version__", "_scm_version"}
# Names that some supported releases do not have.
# Paths follow the rules of POSIX. These constants belong to them.
POSIX = set(
    """os.sep os.altsep os.extsep os.curdir os.pardir os.pathsep os.devnull os.F_OK
    os.R_OK os.W_OK os.X_OK os.SEEK_SET os.SEEK_CUR os.SEEK_END os.path.sep os.path.altsep
    os.path.extsep os.path.curdir os.path.pardir os.path.pathsep os.path.devnull""".split()
)
LIMITS = dict(
    steps=250_000,
    depth=48,
    loop=1_500,
    forks=5,
    samples=8,
    items=20_000,
    text=60_000,
)


class Script:
    """Choices for the undecided conditions of one run."""

    def __init__(self, path):
        self.path, self.at = path, 0

    def choose(self, count):
        if self.at == len(self.path):
            self.path.append([0, count])
        pick, size = self.path[self.at]
        if size != count:
            raise Stop("the run cannot be repeated")
        self.at += 1
        return pick

    @staticmethod
    def after(path):
        """The next path in depth first order, or None."""
        while path:
            pick, count = path[-1]
            if pick + 1 < count:
                return [*path[:-1], [pick + 1, count]]
            path = path[:-1]
        return None


# Modules of the library that keep code and run it beside the program or at any later moment.
RUNNERS = set("threading _thread signal concurrent sched asyncio multiprocessing sys gc".split())
READERS = {"typing", "inspect"}  # they look at what they get and do not keep it
KEEPERS = RUNNERS | set("logging atexit codecs warnings weakref faulthandler builtins".split())


def shared(v):
    """Mark an object that other code can also get from the library."""
    v.shared = True
    return v


class Shared:
    """What earlier scripts of the same definition found out about loops."""

    def __init__(self):
        self.places, self.vague, self.dirty = {}, set(), False


class State:
    def __init__(self, world, script, shared, limits=None):
        Thing.clock = 0
        Thing.heap = []
        self.world, self.side, self.folders = world, world.side, set()
        self.script, self.shared = script, shared
        self.limits = {**LIMITS, **(limits or {})}
        self.steps = self.depth = 0
        self.where = self.site = None
        self.starting, self.binding = True, None
        self.tracked, self.answers, self.guess = {}, {}, False
        self.modules, self.outers, self.known = {}, {}, set()
        self.paths = {}  # loaded path -> module name
        self.entered, self.operations, self.distributions = {}, {}, {}
        self.opaques = {}
        self.imported = {}  # (outside module, name or None)
        self.assumed, self.inert = {}, []
        self.exposed, self.exposed_things, self.received = {}, {}, []
        self.handed = {}
        self.guards, self.handling, self.watching = [], [], []
        self.facts, self.opposite, self.nones = {}, {}, {}
        self.scopes, self.classes, self.making = [], {}, []
        self.decorations, self.abstracts, self.tainted = {}, {}, {}
        self.noted, self.hits, self.startup, self.effects, self.seen = {}, {}, [], [], {}
        self.version, self.row_start = 0, None
        self.reads, self.mentions, self.own = {}, {}, set()
        self.first, self.lost, self.during, self.active = {}, {}, {}, {}
        self.stirred = set()  # (owner, name) in the standard library that captured code changes
        self.carried, self.shared_steps, self.tried = {}, {}, set()
        self.outlets, self.late = {}, None
        self.running = False  # a thread or a hook of the process has changed code
        self.late_modules = set()  # initialized while the test runs
        self.waking, self.affected = [], set()  # those in progress and those that saw a patch
        self.starts = {}  # module -> names that its start read. None: it also ran outside code
        self.dropped = {}  # name -> module that the test took out of the module table
        self.lent = {}  # definitions that a documented rule keeps and runs itself
        self.loose = False  # a run that only collects what a test leaves behind
        self.altered = {}  # objects of the library that such a run changes
        self.wide = self.patcher = None  # step of a shared fixture, object that undoes a write
        Contents.machine = self
        self.moved_path = False
        self.reached = None
        self.teardown, self.verdicts, self.class_cleanups = None, {}, []
        self.setup()

    # Decisions ------------------------------------------------------------------------------

    def choose(self, count, why=""):
        if self.binding is not None:
            self.restless("depends on an undecided condition")
        return self.script.choose(count) if count > 1 else 0

    def sensitive(self):
        """Captured code can observe an exception of outside code from here."""
        return any(self.guards) or self.threatened()

    def threatened(self):
        """The code that runs after an early end could use the present state to reach the change."""
        if self.starting or self.teardown is None:
            return False
        left = [*self.teardown(), *(fn for fn, _, _ in self.cleanups.data["calls"])]
        if not left:
            return False
        known = self.verdicts.get("threat")
        if known is None or known[0] != (self.version, len(left)):
            found = Reach(self, quiet=True)
            for v in left:
                found.add(v)
            found.run()
            known = self.verdicts["threat"] = ((self.version, len(left)), found.problem)
        return known[1] is not None

    def fragile(self):
        """It matters whether the run ends here."""
        return self.sensitive() or self.loose and self.half_done()

    def half_done(self):
        """An early end leaves a changed place that the test would put back later."""
        if self.row_start is None or not self.first:
            return False
        state = frozenset(own for own, (_, old, now) in self.first.items() if not same(old, now()))
        if not state or state in self.tried:
            return False
        self.tried.add(state)
        return True

    def hazard(self, why):
        """Outside code or an operation on an undecided value may raise."""
        if self.binding is not None:
            self.restless(f"can fail: {why}")
        if self.fragile() and self.choose(2, why):
            raise Raised(Unknown("exception", why, wild=1 if self.exposed else 0))

    def error(self, cls, *args):
        """An exception that follows from tracked values. The test cannot end with it."""
        found = self.stated(cls, *args)
        self.tracked[found.value] = None
        return found

    def stated(self, cls, *args):
        """An exception of a statement, an outside operation or an undecided value."""
        return Raised(Instance(self.outer_of(cls), {"args": args}))

    def missing(self, cls, *args):
        """An entry is not there, for certain or because an undecided key was tried."""
        return (self.stated if self.guess else self.error)(cls, *args)

    # Written places -------------------------------------------------------------------------

    def note_read(self, place, born, own, weak=False):
        """The run depends on a place that existed before the row, unless the row set it."""
        if self.row_start is None or born > self.row_start:
            return
        if own not in self.own:
            (self.mentions if weak else self.reads)[place] = None
        for name in self.waking:
            if self.starts.get(name) is not None:
                self.starts[name].add(place[-1])
        if self.waking and any(place in places for places in self.active.values()):
            self.affected.update(self.waking)

    def lend(self, v):
        """Outside code can read a container and call what it finds there."""
        if isinstance(v, Contents) and not isinstance(v.site, FUNCTIONS):
            self.note_read(("items", v.site, v.kind), v.born, id(v), weak=True)

    def note_change(self, place, own, now):
        """A place from before the row gets another value. `now` tells the current one."""
        if self.wide is not None:
            self.during[self.wide, place] = None
        elif self.patcher is not None:
            places = self.active.setdefault(self.patcher, {})
            if place in places:
                self.own.discard(own)
                return
            places[place] = None
        elif own not in self.first:
            old = now()
            self.first[own] = place, old.copy() if isinstance(old, (list, dict)) else old, now
        if self.wide is None and place[0] != "items":
            self.own.add(own)

    def left(self):
        """Places that a later test finds in another state."""
        found = dict(self.lost)
        for place, old, now in self.first.values():
            if isinstance(old, Module) and old in self.dropped.values() and place[0] == "var":
                continue
            if not same(old, now()):
                new = now()
                values = list(new) if isinstance(new, (list, dict)) else [new]
                if isinstance(new, dict):
                    values += new.values()
                found[place] = found.get(place) or bool(self.wildness(values)) or new is None
        for places in self.active.values():
            found |= dict.fromkeys(places, True)
        for name, module in self.dropped.items():
            if not self.renewed(name, module):
                found["module", name, ""] = True
        for name in self.affected:
            found["module", name, ""] = True
            above, _, last = name.rpartition(".")
            if above in self.modules:
                found["var", self.modules[above].node, last] = True
        return found

    def renewed(self, name, module):
        """The next import gives a module like the old one, and nobody holds a part of that."""
        now = self.modules.get(name)
        if name not in self.late_modules or now is not None and not equal_state(module, now):
            return False
        parts = {id(v) for v in module.names.values() if isinstance(v, Thing)}
        parts -= {id(v) for v in module.names.values() if isinstance(v, (Module, Outer))}
        others = [m for m in self.modules.values() if m is not now and m is not module]
        return not any(id(v) in parts for m in others for v in m.names.values())

    def note_write(self, place, born, own=None, now=None):
        """Remember a write to a place that existed before a summarized loop or before the row."""
        self.version += 1
        if self.late is not None and born <= self.late[0] and place[:2] not in self.late[1]:
            raise Stop("a finalizer changes other state")
        if self.binding is not None and place[0] != "var" and born <= self.binding[1]:
            self.restless("changes shared state")
        if self.startup and born <= self.startup[-1][2]:
            _, fr, _, depth = self.startup[-1]
            if place[:2] != ("var", fr.node) or self.depth != depth:
                self.effect()
        for w in self.watching:
            if born <= w.born and place not in w.known:
                w.known.add(place)
                self.shared.dirty = True
        if self.row_start is not None and born <= self.row_start:
            if own is None:
                self.lost[place] = True
            else:
                self.note_change(place, own, now)

    def mutate(self, thing):
        """Contents of a container change."""
        site = getattr(thing, "site", None)
        place = ("items", site, getattr(thing, "kind", ""))
        self.note_write(place, thing.born, id(thing), lambda: thing.held)

    def remember(self, table, value):
        """A cache keeps a result, which only saves a later call unless a patch is active."""
        if self.active or self.wide is not None or self.first:
            self.mutate(table)
        else:
            self.version += 1
            self.age(value)

    def age(self, value):
        """The object lives on. A later change of it is a change of older state."""
        stack, seen = [value], set()
        while stack:
            v = stack.pop()
            if plain(v) or id(v) in seen or isinstance(v, (Class, Function, Module, Outer)):
                continue
            seen.add(id(v))
            if isinstance(v, Thing):
                v.born = 0
            stack += contents(v)

    def note_native(self, thing):
        """An object without a summary changes its state."""
        self.version += 1
        if self.late is not None and thing.born <= self.late[0] and thing is not self.late[2]:
            raise Stop("a finalizer changes other state")
        if self.startup and thing.born <= self.startup[-1][2]:
            self.effect()
        for w in self.watching:
            if thing.born <= w.born:
                raise Stop("a loop without a known length advances an outer iterator")
        if self.row_start is not None and thing.born <= self.row_start:
            if thing not in (self.cleanups, self.later):
                place = ("object", type(thing).__name__, getattr(thing, "kind", ""))
                self.reads[place] = self.lost[place] = True

    def forget(self, places):
        """Make every written place of a loop undecided."""
        for place in list(places):
            kind, key, name = place
            if kind == "var":
                for scope in self.scopes:
                    if scope.node is key:
                        scope.names[name] = Unknown(why=f"{name} after some turns", wild=2)
                for module in self.modules.values():
                    if module.node is key:
                        module.names[name] = Unknown(why=f"{name} after some turns", wild=2)
            else:
                for thing in list(Thing.heap):
                    if kind == "items" and isinstance(thing, Contents):
                        if thing.site is key and thing.kind == name:
                            thing.items, thing.wild, thing.more = None, 2, None
                    elif kind == "attr":
                        self.forget_attribute(thing, key, name)

    def forget_attribute(self, thing, key, name):
        if isinstance(thing, (Instance, Class, Function, Outer)):
            if self.holder_name(thing) == key:
                holder = thing.names if isinstance(thing, Class) else thing.attrs
                holder[name] = Unknown(why=f"{name} after some turns", wild=2)

    # Undecided values -----------------------------------------------------------------------

    def wildness(self, values):
        """How far these values can lead into captured code."""
        level, seen, stack = 0, set(), list(values)
        while stack:
            v = stack.pop()
            if plain(v) or id(v) in seen:
                continue
            seen.add(id(v))
            if isinstance(v, Unknown):
                level = max(level, v.wild)
            elif captured(v):
                level = max(level, 1 if v in self.exposed_things else 2)
            else:
                level = max(level, getattr(v, "wild", 0) or 0)
                stack += contents(v)
        return level

    # Outside modules ------------------------------------------------------------------------

    def outer_of(self, real, name=None):
        """The one object that stands for a real standard library object."""
        found = self.outers.get(id(real))
        if found is None:
            if name is None:
                name = f"{real.__module__}.{getattr(real, '__qualname__', real.__name__)}"
            found = self.outers[id(real)] = Outer(name, real)
            self.known.add(found)
        return found

    def outer_named(self, name):
        """A name of a distribution whose source is not captured."""
        found = self.outers.get(name)
        if found is None:
            found = self.outers[name] = Outer(name)
        return found

    def outer_module(self, name):
        real = MODULES.get(name, MISSING)
        if real is not MISSING:
            return self.outer_of(real, name)
        return self.outer_named(name)

    def outer_attribute(self, obj, name):
        self.note_read(("attr", obj.name, name), 0, (id(obj), name))
        if name == "__dict__":
            self.alter(f"{obj.name}.__dict__")
        if name in obj.attrs:
            return obj.attrs[name]
        full = f"{obj.name}.{name}"
        if obj.name == "decimal" and name in CONTEXT:
            self.stir(obj.name, name)
        renamed = self.renamed(full)
        if renamed is not None:
            return renamed
        if obj.real is MISSING:
            if name.startswith("__") and name.endswith("__"):
                self.hazard("attribute")
            return self.outer_named(full)
        if full in MERGED:
            return self.outer_of(MERGED[full], full)
        if full in SPECIAL:
            return self.process_value(full)
        if optional(full):
            self.available(full, AttributeError)
        real = member(obj.real, name)
        if real is MISSING:
            if name == "register" and isinstance(obj.real, abc.ABCMeta):
                raise Stop("registers a class for an outside abstract class")
            if hasattr(obj.real, name) and isinstance(obj.real, type):
                return Unknown(why=full)
            if optional(full):
                return self.outer_named(full)
            if obj.name in MODULES:
                # The name may exist in another release.
                self.hazard("attribute")
                return self.outer_named(full)
            if isinstance(obj.real, type) and name in ("__name__", "__qualname__", "__module__"):
                return getattr(obj.real, name)
            raise self.error(AttributeError, f"no attribute '{name}'")
        if plain(real):
            return self.fact(obj.name, full, real)
        if isinstance(real, type) or callable(real) or full in MODULES:
            return self.outer_of(real, full)
        if isinstance(real, (*CONTAINERS, decimal.Context)):
            self.stir(obj.name, name)
        return shared(Unknown(why=full))

    def stir(self, owner, name):
        """Captured code holds a table or a context of the library, and can change it."""
        self.stirred.add((owner, name))
        self.alter(f"{owner}.{name}")
        if self.row_start is not None:
            self.lost["attr", owner, name] = True

    def consult(self, function):
        """Whether captured code can have changed what a known result depends on."""
        if self.row_start is not None:
            self.reads["library", function, ""] = None
        return any(depends(function, *place) for place in self.stirred)

    def fact(self, module, full, real):
        """A constant. The build, the platform and the release are not known."""
        if module == "signal" and isinstance(real, signal.Signals) and real not in SIGNALS:
            return Unknown("int", full)
        if module not in VARIABLE or full in POSIX or isinstance(real, enum.Enum):
            return real
        return Unknown(type(real).__name__ if real is not None else None, full)

    # Imports --------------------------------------------------------------------------------

    def import_outside(self, name, how=None):
        top = name.split(".")[0]
        self.imported[name, how] = None
        if top in OUTSIDE:
            if optional(name) or name not in MODULES and "." in name:
                self.available(name, ModuleNotFoundError)
        else:
            if top in FINDERS:
                raise Broken(f"{top} finds project code by itself")
            self.distributions[top] = None
            self.available(top, ModuleNotFoundError)
            if name != top:
                self.available(name, ModuleNotFoundError)
        return self.outer_module(name)

    def available(self, name, cls):
        """An optional import succeeds or fails, in the same way along a whole script."""
        if name not in self.answers:
            if self.binding is not None and self.sensitive():
                self.restless("can fail: import")
            self.answers[name] = not (self.sensitive() and self.choose(2, "import"))
        if not self.answers[name]:
            raise self.stated(cls, f"'{name}' does not exist here")

    def locate_top(self, dotted):
        """Where the first part of a dotted name is captured, or None."""
        top = dotted.split(".")[0]
        return self.world.top(top, self.folders, self.moved_path, dotted)

    def load_module(self, dotted, whole=None):
        """Initialize a captured module and everything above it. None means outside."""
        place = ("module", dotted, "")
        self.note_read(place, 0, None)
        if self.row_start is not None and dotted not in self.modules:
            self.late_modules.add(dotted)
        if dotted in self.modules:
            return self.modules[dotted]
        parts, whole = dotted.split("."), whole or dotted
        if len(parts) == 1:
            where = self.locate_top(whole)
            if where is None:
                return None
            parent = None
        else:
            parent = yield from self.load_module(".".join(parts[:-1]), whole)
            if parent is None or parent is MISSING:
                return parent
            if dotted in self.modules:
                return self.modules[dotted]
            if parent.path is not None and not parent.path.endswith("__init__.py"):
                raise self.error(ModuleNotFoundError, f"No module named '{dotted}'")
            folder = parent.path[: -len("/__init__.py")] if parent.path else parent.folder
            if parent.path == "__init__.py":
                folder = ""
            where = self.world.inside(folder, parts[-1])
            if where is None:
                return MISSING
        module = yield from self.start(dotted, where)
        if parent is not None:
            parent.names[parts[-1]] = module
        return module

    def start(self, dotted, where):
        kind, path = where
        if kind == "space":
            module = Module(dotted, None, None)
            module.folder, module.ready = path, True
            self.modules[dotted] = module
            return module
        if path in self.side.files:
            raise Broken(f"{path} exists in one revision only")
        if self.paths.get(path, dotted) != dotted:
            raise Broken(f"{path} is imported under two names")
        self.paths[path] = dotted
        module = Module(dotted, path, self.world.trees[path])
        module.names.update(
            __name__=dotted,
            __file__=self.file_name(path),
            __doc__=None,
            __package__=dotted if kind == "package" else dotted.rpartition(".")[0],
            __spec__=Unknown(why="__spec__"),
            __builtins__=Unknown(why="__builtins__"),
        )
        if kind == "package":
            module.names["__path__"] = Unknown(why="__path__")
            module.names["__path__"].place = True
        module.names["__spec__"].place = True
        self.modules[dotted] = module
        if module.node.body and self.docstring(module) is not None:
            module.names["__doc__"] = self.docstring(module)
        if self.row_start is not None:
            self.waking.append(dotted)
            self.starts[dotted] = set()
        yield from self.run_module(module)
        if self.row_start is not None:
            self.waking.pop()
        return module

    def file_name(self, path):
        found = Unknown("str", f"path of {path}")
        found.place = path
        return found

    def run_module(self, module):
        """Every top level statement in order. Its bindings are startup, whenever it happens."""
        kept = self.starting, self.binding, self.watching, self.row_start
        self.starting, self.binding, self.watching = True, None, []
        if not self.loose:
            self.row_start = None
        guards, self.guards = self.guards, [any(self.guards)]
        scope = self.module_scope(module)
        try:
            signal = yield from self.block(module.node, "body", scope)
        except Raised:
            self.modules.pop(module.name, None)
            self.paths.pop(module.path, None)
            raise
        except Touch as touch:
            # The module stays half finished, so the import may not be tried again.
            how = "while a module starts" if touch.how == "startup" else touch.how
            raise Touch(touch.mark, how) from None
        finally:
            self.starting, self.binding, self.watching, self.row_start = kept
            self.guards = guards
        if signal is not None:
            raise Stop("control statement at module level")
        module.ready = True

    def resolve(self, module, level, name):
        """Absolute name of an import."""
        if not level:
            return name
        package = module.names.get("__package__")
        parts = package.split(".") if isinstance(package, str) and package else []
        if level > len(parts) > 0:
            raise Stop("import beyond the top package")  # the releases raise different errors
        if not parts:
            raise self.error(ImportError, "attempted relative import with no known parent package")
        base = parts[: len(parts) - level + 1]
        return ".".join([*base, name] if name else base)

    def import_module(self, dotted, how=None):
        """The module object of an absolute name, captured or outside. '' takes names from it."""
        found = yield from self.load_module(dotted)
        if found is MISSING and dotted.rpartition(".")[2] in GENERATED:
            # Build tools write such a module. It is outside like a distribution.
            self.distributions[dotted] = None
            self.imported[dotted, how] = None
            self.available(dotted, ModuleNotFoundError)
            return self.outer_named(dotted)
        if found is MISSING:
            raise Broken(f"module {dotted} is not captured")
        if found is None:
            return self.import_outside(dotted, how)
        return found

    def s_Import(self, s, fr):
        for a in s.names:
            mark = self.side.after.get(a) or self.side.before.get(a)
            if mark is not None:
                self.touch(mark)
            leaf = yield from self.import_module(a.name)
            if a.asname:
                self.store(a.asname, leaf, fr)
            else:
                top = a.name.split(".")[0]
                self.store(top, self.modules.get(top) or self.outer_module(top), fr)

    def s_ImportFrom(self, s, fr):
        if s.module == "__future__":
            return
        dotted = self.resolve(fr.module, s.level, s.module)
        source = yield from self.import_module(dotted, "")
        for a in s.names:
            mark = self.side.after.get(a) or self.side.before.get(a)
            if mark is not None:
                self.touch(mark)
            if a.name == "*":
                self.star(source, fr)
                continue
            name = a.asname or a.name
            if isinstance(source, Outer):
                self.imported[source.name, a.name] = None
                if not self.lasting(source, a.name):
                    self.available(f"{source.name}.{a.name}", ImportError)
                self.store(name, self.outer_attribute(source, a.name), fr)
                continue
            taint = self.changed_name(source.node, a.name)
            if a.name not in source.names:
                value = yield from self.load_submodule(source, a.name, taint)
            else:
                self.visible(source, a.name)
                value = source.names[a.name]
            if taint is not None and (fr.kind != "module" or not self.starting):
                self.touch(taint)
            self.store(name, value, fr)
            if taint is not None:
                # The import only passes the changed binding on. Reading it later counts.
                self.tainted[fr.node, name] = taint

    def lasting(self, source, name):
        """The name exists in every supported release of the standard library."""
        real = source.real
        if real is MISSING or source.name not in MODULES or optional(f"{source.name}.{name}"):
            return False
        return member(real, name) is not MISSING

    def load_submodule(self, source, name, taint):
        value = MISSING
        if source.path is None or source.path.endswith("__init__.py"):
            value = yield from self.load_module(f"{source.name}.{name}")
        if value is MISSING or value is None:
            if taint is not None:
                self.touch(taint)
            if source.stars:
                return Unknown(why=name)
            hook = source.names.get("__getattr__")
            if isinstance(hook, Function):
                return (yield from self.call(hook, [name], {}))
            if source.path is None or source.path.endswith("__init__.py"):
                if name in GENERATED:
                    return (yield from self.import_module(f"{source.name}.{name}"))
                raise Broken(f"module {source.name}.{name} is not captured")
            raise self.error(ImportError, f"cannot import name '{name}'")
        return value

    def star(self, source, fr):
        if fr.kind != "module":
            raise self.error(SyntaxError, "import * only allowed at module level")
        if isinstance(source, Outer):
            self.imported[source.name, "*"] = None
            if source.real is MISSING:
                fr.module.stars.append(source.name)
                hidden = {n for n in fr.module.names if not n.startswith("__")}
                fr.module.hidden |= hidden
                return
            names = getattr(source.real, "__all__", None)
            names = names or [n for n in vars(source.real) if not n.startswith("_")]
            for name in names:
                self.store(name, self.outer_attribute(source, name), fr)
            return
        listed = source.names.get("__all__")
        changed = dict(self.changed_names(source.node))
        if "__all__" in changed or "*" in changed:
            self.touch(changed.get("__all__") or changed["*"])
        if listed is not None:
            names = list(contents(listed))
            if not names or not all(isinstance(n, str) for n in names):
                raise Stop("undecided __all__")
        else:
            names = [n for n in source.names if not n.startswith("_")]
            for name, mark in changed.items():
                if name not in source.names and not name.startswith("_"):
                    self.tainted[fr.node, name] = mark
        for name in names:
            if name not in source.names:
                raise self.error(AttributeError, f"module has no attribute '{name}'")
            self.visible(source, name)
            self.store(name, source.names[name], fr)
            if name in changed:
                self.tainted[fr.node, name] = changed[name]
        if source.stars and listed is None:
            fr.module.hidden |= {n for n in fr.module.names if not n.startswith("__")}
        fr.module.stars += source.stars

    def visible(self, module, name):
        """An outside star import may have replaced the earlier binding of a name."""
        if name in module.hidden:
            raise Stop("a name that an outside star import may replace")

    # Contact with outside code --------------------------------------------------------------

    def operation(self, name, values, vague=False):
        """An operation of code that is not captured takes part in the run."""
        self.restless(f"calls {name}")
        self.effect()
        self.starts.update(dict.fromkeys(self.waking))
        if self.waking and self.active:
            self.affected.update(self.waking)
        (self.opaques if vague else self.operations)[name] = None
        for v in values:
            self.reject_names(name, v)

    def opaque(self, name, values=()):
        """An operation on an undecided value may run outside code that created the value."""
        self.restless(f"calls {name}")
        self.effect()
        self.starts.update(dict.fromkeys(self.waking))
        if self.waking and self.active:
            self.affected.update(self.waking)
        self.opaques[name] = None
        for v in values:
            self.reject_names(name, v)
        self.pulse()

    def carry(self, found, values):
        """The result of an operation on the path of captured code is such a path as well."""
        if isinstance(found, Unknown) and found.kind in ("str", None) and not found.place:
            found.place = placed(values)
        return found

    def reject_names(self, name, value):
        """Outside code could start captured code from a module name or a path."""
        stack, seen = [value], set()
        while stack:
            v = stack.pop()
            if isinstance(v, str):
                if v and (self.world.named(v) or self.world.named(v.replace(":", "."))):
                    raise Broken(f"{name} receives the name of captured code: {v[:60]}")
                continue
            if plain(v) and not isinstance(v, tuple) or id(v) in seen:
                continue
            seen.add(id(v))
            if isinstance(v, (Unknown, Native)) and v.place:
                if v.place is True or self.world.named(v.place):
                    raise Broken(f"{name} receives a path of captured code")
            if isinstance(v, Class):
                stack += [x for k, x in v.names.items() if k not in LABELS and isinstance(x, str)]
            elif not isinstance(v, (Function, Module, Generator)):
                stack += contents(v)

    def outside(self, name, args, named, vague=False):
        """Call something that is not captured. It may keep, call and change what it gets."""
        values = [*args, *(named or {}).values()]
        if name.rpartition(".")[2] in LOADERS:
            raise Broken(f"{name} finds project code by its name")
        if name.rpartition(".")[2] == "setLoggerClass":
            raise Stop("another class for loggers")
        self.operation(name, values, vague)
        self.current_exception()
        for v in values:
            self.expose(v)
        if self.loose:
            self.keep(name, values)
            for v in values:
                if isinstance(v, Instance) and isinstance(v.cls, Outer) and self.old(v):
                    self.alter(v)
        self.scramble([*values, *self.exposed_things])
        self.pulse()
        self.hazard(name)
        return Unknown(why=name, wild=1 if self.exposed else 0)

    def old(self, v):
        return v.born <= (self.row_start or 0)

    def alter(self, what):
        """The run changes a part of the library or an object of it that the project holds."""
        if not self.loose or self.row_start is None:
            return
        if isinstance(what, str):
            self.altered[what] = None
            return
        self.lost |= dict.fromkeys(holders(self, what), True)
        if getattr(what, "shared", False):
            self.altered[what.why] = None

    def keep(self, name, values):
        """Only a registry of the standard library holds code of one test for another one."""
        if name.rpartition(".")[2] in CHANGERS or name.startswith("copyreg."):
            self.alter(name)
        top = name.removeprefix("assignment to ").partition(".")[0]
        known = top in sys.stdlib_module_names and top not in READERS
        if top in KEEPERS or known or top == "logger":
            found = Reach(self, whole=True)
            for v in values:
                found.root(v)
            found.run()
            if found.met and (top not in KEEPERS or top == "weakref"):
                self.alter(f"what {name} keeps")
            self.carried |= found.met
            self.running = self.running or bool(found.met) and top in RUNNERS

    def current_exception(self):
        """Inside a handler outside code can read the exception. It need not be listed."""
        if self.handling:
            known = dict(self.exposed)
            self.expose(self.handling[-1])
            self.exposed = known

    def outlet(self, name):
        """A documented operation that a replaced stream or an added handler of the process sees."""
        self.restless(f"calls {name}")
        self.outlets[name] = None

    def inspect(self, value, why):
        """A documented operation calls methods of this object. None of them may be changed."""
        found = Reach(self, whole=self.loose)
        found.root(value)
        if found.run() is not None:
            raise Broken(f"{why} may enter {found.problem}")
        found.scramble()

    def expose(self, value):
        """Outside code receives a value and everything that can be reached from it."""
        stack, fresh = [value], False
        while stack:
            v = stack.pop()
            if plain(v) or v is None or isinstance(v, Unknown):
                if isinstance(v, Unknown) and v.wild > 1:
                    raise Stop("outside code receives an undecided value that may be captured")
                continue
            if v in self.exposed_things if isinstance(v, Thing) else False:
                continue
            if isinstance(v, Thing):
                self.exposed_things[v] = None
            self.lend(v)
            if captured(v):
                fresh = True
                self.received.append(v)
                self.exposed[self.label(v)] = None
            if isinstance(v, Module):
                raise Broken("outside code receives a captured module")
            if isinstance(v, Class):
                continue
            stack += contents(v)
        if fresh:
            self.reached = None
            self.reach()

    def label(self, value):
        if isinstance(value, Instance):
            return value.cls.symbol
        if isinstance(value, Module):
            return f"{value.path}::<module>"
        function = value.function if hasattr(value, "function") else value
        return function.symbol if function is not None else "<generator>"

    def reach(self):
        """What the received definitions could run or read. It may not touch the change."""
        if self.reached is None or self.reached[0] != self.version:
            found = Reach(self, whole=self.loose)
            for v in self.received:
                found.root(v)
            found.run()
            self.reached = (self.version, found)
            for what in foreign(self, found):
                if self.loose:
                    self.alter(what)
                elif not isinstance(what, Unknown):
                    raise Stop("outside code may change an object of the library")
        found = self.reached[1]
        if found.problem is not None:
            raise Broken(f"outside code may enter {found.problem}")
        return found

    def pulse(self):
        """Outside code runs. Everything that it received earlier may be called now."""
        if self.received:
            self.reach().scramble()

    def scramble(self, values):
        """Outside code may change the objects that it receives."""
        stack, seen = list(values), set()
        while stack:
            v = stack.pop()
            if plain(v) or id(v) in seen:
                continue
            seen.add(id(v))
            more = contents(v)
            if isinstance(v, (Listing, Table, Group)) and not getattr(v, "frozen", False):
                if v.held is not None:
                    self.mutate(v)
                    self.blur(v, [])
                    v.wild = max(v.wild, 1)
            elif isinstance(v, Instance) and isinstance(v.cls, Class):
                for name in list(v.attrs):
                    old = v.attrs[name]
                    if not (isinstance(old, Unknown) and old.why == OUTSIDE_VALUE):
                        self.write_attribute(v, name, Unknown(why=OUTSIDE_VALUE, wild=1))
                v.open = True
            elif isinstance(v, Native) and v.kind == "mock":
                # Outside code may call and configure the mock.
                v.lost = True
            elif isinstance(v, (Method, Iterator, Native, tuple, list, dict)):
                pass
            else:
                continue
            stack += more


def folder_of(path):
    return posixpath.dirname(path)

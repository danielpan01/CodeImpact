"""State of one script: budgets, decisions, assumptions, call chains, arrivals and modules."""

import ast
import types

from scripts.reach_check_align import Op
from scripts.reach_check_builtins import builtin_names
from scripts.reach_check_calm import SETTLED, accepts
from scripts.reach_check_limits import LIMITS
from scripts.reach_check_source import PYTHON2, load
from scripts.reach_check_values import (
    MISSING,
    Arrived,
    Cls,
    Dct,
    Env,
    Frame,
    Inst,
    Mod,
    Native,
    Out,
    Raised,
    Stop,
    Tup,
    native,
)

GENERATED = ("_version", "version", "__version__", "_scm_version")


class Event:
    """A difference that this script reached, the calls that were active and what it leans on."""

    __slots__ = ("assumptions", "calls", "op")

    def __init__(self, op, calls, assumptions):
        self.op, self.calls, self.assumptions = op, calls, dict(assumptions)


class State:
    """Everything that one script of one revision changes."""

    def __init__(self, snapshot, marks, roots, script=()):
        self.snapshot, self.marks, self.roots, self.script = snapshot, marks, roots, script
        self.trail, self.live, self.frame, self.handled = [], False, None, []
        self.assumptions, self.event, self.expects_failure = {}, None, False
        self.expecting = []  # the exception classes of the open pytest.raises blocks
        self.modules, self.outer_names, self.loaded = Dct(), {}, 0
        self.modules.open = True
        self.steps, self.depth, self.inner = LIMITS["steps"], 0, 0
        self.releases, self.patched, self.stream = [8, 99], {}, 0  # minor releases of Python 3
        self.wanted = {}
        self.classes = []  # the classes of the project
        self.handed = False  # outside code received something that the project defines
        # The coroutines that an event loop runs right now, and whether this is another thread.
        self.loops, self.threaded = 0, False
        self.later = {}  # changes by received code to modules that are not loaded yet
        # `lean` takes guarded imports as found. `fresh` asks the same question again. The hints
        # tell which of them makes a difference.
        self.lean, self.fresh, self.hints, self.answers = True, False, set(), {}
        self.weak, self.showing, self.paths, self.library_codes = {}, set(), {}, {}
        self.writes, self.unbounded, self.guards, self.starred = [], 0, [], {}
        # Where the program stored something outside, and which of it can raise by itself.
        self.stored, self.placed = set(), set()
        self.noted, self.listening = [], []  # outside calls in blocks that expect a warning
        self.disturbed = set()  # data of library modules that captured code changed
        self.kept, self.building, self.origins, self.path_changed = [], [], {}, False
        self.noted, self.derived, self.constants, self.passed = [], {}, set(), []
        self.builtins, self.mixins, self.rows_found = builtin_names(), None, None

    # Budgets, decisions and assumptions.

    def tick(self, cost=1):
        self.steps -= cost
        if self.steps < 0:
            raise Stop("the step limit is exhausted")

    def choose(self, count, why):
        """Follow the script, then the first alternative."""
        at = len(self.trail)
        if at >= LIMITS["choices"]:
            raise Stop(f"too many undecided conditions, last {why}")
        pick = self.script[at] if at < len(self.script) else 0
        self.trail.append((pick, count, why))
        return pick

    def decide(self, value):
        """The truth of an undecided value. The same value keeps its truth."""
        if value.truth is None:
            if value.fact is not None:
                value.truth = getattr(self, f"fact_{value.fact[0]}")(*value.fact[1:])
            elif self.certain(value):
                value.truth = True
            else:
                value.truth = self.choose(2, value.label) == 0
        return value.truth

    def imply(self, value, answer):
        """Fix the truth of an undecided value, and of the value that it negates."""
        value.truth = answer
        if value.fact is not None and value.fact[0] == "not" and type(value.fact[1]) is Out:
            if value.fact[1].truth is None:
                self.imply(value.fact[1], not answer)

    def frame_is_library(self):
        """Whether library text runs. It restores what it stores in outside objects."""
        return self.frame is not None and self.frame.library

    def certain(self, value):
        """Whether the class of an undecided value makes it true."""
        if ("is", "module") in value.seen:
            return True
        if value.host is not MISSING:
            return callable(value.host) or isinstance(value.host, types.ModuleType)
        kind = value.type
        if type(kind) is not Native or kind.host is object:
            return False
        return not any(hasattr(kind.host, n) for n in ("__bool__", "__len__"))

    def fact_not(self, other):
        return not self.decide(other)

    def fact_same(self, other):
        return self.truth(other)

    def fact_equals(self, value, known):
        """An undecided value that equals one constant equals no other."""
        if "equals" in value.seen:
            return value.seen["equals"] == known
        same = self.choose(2, f"{value.label} == {known!r:.40}") == 0
        if same:
            value.seen["equals"] = known
        return same

    def fact_release(self, operator, minor):
        """Compare the undecided minor release of Python 3 and remember the answer."""
        low, high = self.releases
        flip = operator in ("<", "<=")
        edge = minor if operator in (">=", "<") else minor + 1
        if low >= edge:
            newer = True
        elif high < edge:
            newer = False
        else:
            newer = self.choose(2, f"Python 3.{edge}") == (1 if flip else 0)
            self.releases[0 if newer else 1] = edge if newer else edge - 1
        return newer != flip

    def takes(self, path, args, kwargs):
        """Whether the documentation surely accepts these operands. Rejected ones end here."""
        fine = accepts(self, path, args, kwargs)
        if fine is False:
            raise Stop(f"{path} does not accept these operands")
        return fine

    def assume(self, kind, detail, path=None, given=None):
        """Lean on an assumption. `path` names the operation when the detail does not.

        `given` has the operands of a call: a list and a dict.
        """
        path = path or detail
        if self.listening:
            self.noted.append((path, given))
        fine = given is None or self.takes(path, *given)
        if fine and given is not None and path in SETTLED:
            return
        self.assumptions.setdefault((kind, detail), None)
        if not self.handed and kind in ("external", "opaque"):
            self.handed = self.shown(detail, given)
        if self.expecting and self.live and kind in ("external", "opaque", "assertion"):
            self.may_fail(kind, path, fine)

    def outcome(self, label, kind=None, weak=False, fact=None):
        """A value that nothing captured determines."""
        return Out(label, native(kind) if isinstance(kind, type) else kind, MISSING, weak, fact)

    def opaque(self, label, *operands, kind=None):
        """An operation on an undecided value succeeds with an undecided result."""
        weak = any(type(o) is Out and o.weak for o in operands)
        self.assume("opaque", label)
        return self.outcome(label, kind, weak)

    def touch(self, *values):
        """An operation that can change an undecided object ends what is known about it."""
        for value in values:
            if type(value) is Out and value.host is MISSING:
                self.path_changed = self.path_changed or value.path == "sys.path"
                kind = value.type
                if type(kind) is not Native or kind.host not in (str, int, float, bool, bytes):
                    value.truth = None
                    value.seen = {k: v for k, v in value.seen.items() if k[0] == "is"}

    # Call chains and arrivals.

    def captured(self):
        """The innermost running frame of captured source."""
        frame = self.frame
        while frame is not None and frame.library:
            frame = frame.back
        return frame

    def link(self, symbol):
        """The call that is about to happen: caller, place and callee."""
        frame = self.captured()
        return ("", None, symbol) if frame is None else (frame.symbol, frame.site, symbol)

    def active(self):
        """How each active captured function was called, outermost first.

        A suspended activation keeps the call that created it. A class body and a generator
        expression belong to the function around them.
        """
        calls, frame = [], self.frame
        while frame is not None:
            if not frame.library and frame.call is not None:
                if not calls or calls[-1] is not frame.call:
                    calls.append(frame.call)
            frame = frame.back
        return calls[::-1]

    def arrive(self, op):
        if op is None:
            return
        if not self.live:
            self.noted.append(op)
            return
        if op.strict:
            self.event = Event(op, self.active(), self.assumptions)
            raise Arrived
        if op.optional:
            self.passed.append(Event(op, self.active(), self.assumptions))

    # Exceptions of the evaluated program.

    def inherited(self, frame):
        """The first difference that the running namespace statement met while initializing.

        Whatever that statement binds depends on it. A later read is then a `binding` arrival.
        """
        if self.live or len(self.noted) <= frame.noted:
            return None
        op = self.noted[frame.noted]
        if op not in self.derived:
            forms = tuple(dict.fromkeys(("binding", symbol, span) for _, symbol, span in op.forms))
            self.derived[op] = Op(op.hunk, op.home, forms, True, op.node)
        return self.derived[op]

    def exception(self, kind, *args):
        """An instance of a native exception class."""
        value = Inst(native(kind), {"args": Tup(args)})
        if kind is StopIteration:
            value.attrs["value"] = args[0] if args else None
        if issubclass(kind, SystemExit):
            value.attrs["code"] = args[0] if args else None
        return value

    def fail(self, kind, *args):
        value = self.exception(kind, *args)
        if self.handled:
            value.attrs["__context__"] = self.handled[-1]
        raise Raised(value)

    def reject(self, what):
        """A TypeError whose wording depends on the release."""
        self.fail(TypeError, self.outcome(f"the message about {what}", str))

    # Modules.

    def module(self, name):
        """Import a module and its parents once. Return a captured, modeled or outside module."""
        entry = self.modules.data.get(name)
        if entry is not None:
            if entry[1] is None:
                self.fail(ModuleNotFoundError, f"import of {name} halted; None in sys.modules")
            return entry[1]
        above, _, leaf = name.rpartition(".")
        parent = self.module(above) if above else None
        entry = self.modules.data.get(name)
        if entry is not None:
            return entry[1]
        if type(parent) is Out:
            value = self.part(name)
        elif type(parent) is Mod and parent.library:
            value = self.modeled(name) or self.part(name)
        else:
            value = self.owned(name, parent)
        if type(value) is Out:
            # An import statement binds a module, never None or something false.
            value.seen.update({("is", None): False, ("is", "module"): True})
        self.modules.data[name] = (name, value)
        if type(parent) is Mod:
            parent.ns.setdefault(leaf, value)
        return value

    def owned(self, name, parent):
        owner = self.snapshot.owner(name, self.roots, self.path_changed)
        if isinstance(owner, str):
            raise Stop(owner)
        if owner == ():
            return self.uncaptured(name)
        if owner is None and name == "builtins":
            module = Mod(name, None, None, True)
            module.ns = self.builtins
            return module
        if owner is None:
            model = self.modeled(name)
            if model is not None:
                return model
            if name in PYTHON2:
                self.absent_module(name)
            return self.distribution(name)
        path, folder = owner
        return self.load_file(name, path, folder, parent)

    def load_file(self, name, path, folder, parent):
        """Create a captured module and run its statements."""
        if path is not None and self.origins.setdefault(path, name) != name:
            raise Stop(f"{path} is imported under two names")
        self.loaded += 1
        if self.loaded > LIMITS["modules"]:
            raise Stop("too many modules")
        module = Mod(name, path, folder)
        module.ns.update(__name__=name, __doc__=None, __spec__=self.outcome("a module spec"))
        module.ns["__package__"] = name if folder is not None else name.rpartition(".")[0]
        if folder is not None:
            module.ns["__path__"] = self.outcome("a package path", list)
        self.modules.data[name] = (name, module)
        if path is not None:
            module.ns["__file__"] = self.outcome("a module file", str)
            try:
                self.initialize(module, self.snapshot.sources[path])
                self.receive(*self.belated(module))
            except Raised:
                self.modules.data.pop(name, None)
                raise
        module.ready = True
        if type(parent) is Mod:
            parent.ns[name.rpartition(".")[2]] = module
        return module

    def initialize(self, module, source):
        """Run the module level statements. Nothing they evaluate is an arrival."""
        frame = Frame(source.module, Env(source.module, None, module.ns), module, module.library)
        live, outer, handled, noted = self.live, self.frame, self.handled, self.noted
        frame.back, self.frame, self.live, self.handled = outer, frame, False, []
        self.noted, frame.body = [], source.tree.body
        try:
            module.ns["__doc__"] = self.docstring(ast.get_docstring(source.tree, clean=False))
            self.block_of(source.tree.body, frame)
        finally:
            self.live, self.frame, self.handled, self.noted = live, outer, handled, noted

    def library_module(self, name, text, prims):
        """A module of the library text that stands for a standard one."""
        source = load(f"<{name}>", text)
        self.library_codes[source.path] = source.codes
        module = Mod(name, source.path, None, True)
        module.ns.update(__name__=name, __doc__=None, **prims)
        self.modules.data[name] = (name, module)
        self.initialize(module, source)
        self.constants.update(id(v) for v in module.ns.values() if type(v) is Inst)
        module.ready = True
        return module

    def uncaptured(self, name):
        """A submodule that a captured package lacks. It can be generated or compiled."""
        if name.rpartition(".")[2] not in GENERATED and not self.installed(name):
            self.absent_module(name)
        self.assume("dependency", name)
        return self.named(name)

    def absent_module(self, name):
        self.fail(ModuleNotFoundError, f"No module named '{name}'")

    def path_of(self, value):
        """The file of a captured class or module."""
        if type(value) is Cls:
            return None if value.library or value.code is None else value.code.path
        return None if value.library else value.path

"""Values and signals of the abstract run. Plain immutable Python values stand for themselves."""

import ast
import collections
import datetime
import decimal
import enum
import fractions
import ipaddress
import pathlib
import posixpath
import re
import types
import uuid


class Stop(Exception):
    """The program cannot be followed from here."""


class Broken(Stop):
    """An obligation of the claim does not hold."""


class Touch(Exception):
    """A changed operation is reached."""

    def __init__(self, mark, how=""):
        super().__init__(mark.text())
        self.mark, self.how = mark, how


class Raised(Exception):
    """An exception of the analyzed program that is on its way to a handler."""

    def __init__(self, value):
        super().__init__("raised")
        self.value = value


class Merged(Exception):
    """This script is covered by the summary of a loop."""


class Again(Exception):
    """A loop writes a place that its summary did not forget yet."""


# Immutable objects of the standard library that are used directly.
SCALARS = (int, float, complex, str, bytes, bool, type(None), type(...), type(NotImplemented))
PLAIN = (
    *SCALARS,
    range,
    datetime.date,
    datetime.time,
    datetime.timedelta,
    datetime.tzinfo,
    decimal.Decimal,
    fractions.Fraction,
    uuid.UUID,
    pathlib.PurePath,
    re.Pattern,
    re.Match,
    ipaddress.IPv4Address,
    ipaddress.IPv6Address,
    ipaddress.IPv4Network,
    ipaddress.IPv6Network,
    enum.Enum,
)
MISSING = type("Missing", (), {"__repr__": lambda self: "<missing>"})()
END = type("End", (), {"__repr__": lambda self: "<end>"})()


class Thing:
    """An object with an identity. `born` orders the creation within one script."""

    clock = 0
    heap = []

    def __init__(self):
        Thing.clock += 1
        self.born = Thing.clock
        Thing.heap.append(self)


class Unknown(Thing):
    """An undecided value. `kind` names its builtin type when that is certain.

    `wild` tells how far it can lead into captured code: 0 not at all, 1 to objects that outside
    code received, 2 to any object."""

    def __init__(self, kind=None, why="", wild=0):
        super().__init__()
        self.kind, self.why, self.wild = kind, why, wild
        self.maybe = False  # the attribute that holds it may be missing
        self.calm = False  # a documented library object that never calls back
        self.shared = False  # other code can get the same object from the library
        self.place = None  # path of captured code: from the root, or True when it is not known
        self.item = None  # creates the members of an undecided iterator

    def __repr__(self):
        return f"<undecided {self.kind or 'value'} {self.wild}: {self.why}>"


class Outer(Thing):
    """A name of a module that is not captured. `real` is the standard library object."""

    def __init__(self, name, real=MISSING):
        super().__init__()
        self.name, self.real = name, real
        self.attrs = {}

    def __repr__(self):
        return f"<outside {self.name}>"


class Contents(Thing):
    """A container. The machine learns when the program reads contents from before the row.

    `more` lists what undecided contents may hold apart from values of outside code."""

    machine = None
    more = None

    @property
    def items(self):
        m = Contents.machine
        if m is not None and m.row_start is not None and self.born <= m.row_start:
            m.note_read(("items", self.site, self.kind), self.born, id(self))
        return self.held

    @items.setter
    def items(self, value):
        self.held = value


class Listing(Contents):
    """A list or a deque. Unknown contents are None."""

    def __init__(self, items=(), site=None, kind="list"):
        super().__init__()
        self.items = None if items is None else list(items)
        self.site, self.kind, self.wild = site, kind, 0
        self.limit = None


class Table(Contents):
    """A dictionary in insertion order. `factory` belongs to a defaultdict."""

    def __init__(self, items=(), site=None, kind="dict", factory=None):
        super().__init__()
        self.items = None if items is None else dict(items)
        self.site, self.kind, self.wild, self.factory = site, kind, 0, factory


class Group(Contents):
    """A set. The dictionary keeps a repeatable order."""

    def __init__(self, items=(), site=None, frozen=False):
        super().__init__()
        self.items = None if items is None else dict.fromkeys(items)
        self.site, self.frozen, self.wild = site, frozen, 0

    @property
    def kind(self):
        return "frozenset" if self.frozen else "set"


class Module(Thing):
    def __init__(self, name, path, tree):
        super().__init__()
        self.name, self.path, self.node = name, path, tree
        self.names, self.ready = {}, False
        self.stars, self.hidden = [], set()  # outside star imports and what they may replace


class Scope:
    """Activation of a function, a class body, a comprehension or a module."""

    __slots__ = ("kind", "node", "module", "names", "outer", "info", "function", "born")

    def __init__(self, kind, node, module, names, outer, info, function=None):
        self.kind, self.node, self.module, self.names = kind, node, module, names
        self.outer, self.info, self.function = outer, info, function
        Thing.clock += 1
        self.born = Thing.clock


class Function(Thing):
    def __init__(self, node, module, outer, info, symbol):
        super().__init__()
        self.node, self.module, self.outer, self.info = node, module, outer, info
        self.symbol, self.defaults, self.attrs = symbol, {}, {}
        self.owner = None  # class whose body holds the definition, for super()
        self.name = getattr(node, "name", "<lambda>")

    def __repr__(self):
        return f"<function {self.symbol}>"


class Method(Thing):
    """A function bound to its first argument."""

    def __init__(self, function, receiver):
        super().__init__()
        self.function, self.receiver = function, receiver


class Class(Thing):
    def __init__(self, name, node, module, bases, names, symbol):
        super().__init__()
        self.name, self.node, self.module, self.bases = name, node, module, bases
        self.names, self.symbol, self.order = names, symbol, [self]
        self.meta = None
        self.record = None  # generated dataclass or named tuple description
        self.members = None  # enum members by name
        self.opaque = False  # an unknown outside class takes part
        self.kept = {}

    def __repr__(self):
        return f"<class {self.symbol}>"


class Instance(Thing):
    """An object of a captured class, or of an outside class with captured state."""

    def __init__(self, cls, attrs=None, payload=MISSING):
        super().__init__()
        self.cls, self.attrs, self.payload = cls, attrs if attrs is not None else {}, payload
        self.open = False  # outside code may have changed the attributes

    def __repr__(self):
        return f"<object of {self.cls!r}>"


class Generator(Thing):
    """A generator, a coroutine or an asynchronous generator with its suspended body."""

    def __init__(self, body, function, kind, scope):
        super().__init__()
        self.body, self.function, self.kind, self.scope = body, function, kind, scope
        self.state = "new"
        self.result = MISSING
        self.guards, self.handling = [], []  # open try statements while it is suspended


class Iterator(Thing):
    """A builtin iterator. `step` returns a generator that yields the next value or END."""

    def __init__(self, step, parts=(), kind="iterator"):
        super().__init__()
        self.step, self.parts, self.kind, self.done = step, parts, kind, False


class Native(Thing):
    """An object whose behavior the library rules describe."""

    def __init__(self, kind, **data):
        super().__init__()
        self.kind, self.data, self.place = kind, data, None

    def __repr__(self):
        return f"<{self.kind}>"


class Bound(Thing):
    """A builtin function or method with a rule. `parts` are the captured values it holds."""

    def __init__(self, name, run, parts=()):
        super().__init__()
        self.name, self.run, self.parts = name, run, parts

    def __repr__(self):
        return f"<rule {self.name}>"


class Descriptor(Thing):
    """property, classmethod, staticmethod, cached_property and similar wrappers."""

    def __init__(self, kind, function, setter=None, deleter=None):
        super().__init__()
        self.kind, self.function, self.setter, self.deleter = kind, function, setter, deleter
        self.name = None


class Super(Thing):
    def __init__(self, cls, receiver):
        super().__init__()
        self.cls, self.receiver = cls, receiver


class Key:
    """A dictionary key whose equality differs from the identity of its object."""

    __slots__ = ("value", "token")

    def __init__(self, value, token):
        self.value, self.token = value, token

    def __hash__(self):
        return hash(self.token)

    def __eq__(self, other):
        return self.token == (other.token if isinstance(other, Key) else other)


def bare(key):
    return key.value if isinstance(key, Key) else key


def plain(value):
    """The value is a complete immutable Python value."""
    if type(value) is tuple:
        return all(plain(v) for v in value)
    return isinstance(value, PLAIN)


def contents(value):
    """Values that can be obtained from a value without running captured code."""
    if isinstance(value, (tuple, Listing, Group)):
        items = value if isinstance(value, tuple) else value.held or value.more
        return [bare(v) for v in items or ()]
    if isinstance(value, Table):
        if value.held is None:
            return [*(value.more or ()), value.factory]
        items = value.held
        return [*map(bare, items), *items.values(), value.factory]
    if isinstance(value, Instance):
        return [value.cls, value.payload, *value.attrs.values()]
    if isinstance(value, Method):
        return [value.function, value.receiver]
    if isinstance(value, Descriptor):
        return [value.function, value.setter, value.deleter]
    if isinstance(value, Super):
        return [value.cls, value.receiver]
    if isinstance(value, Native):
        return list(value.data.values())
    if isinstance(value, (Bound, Iterator)):
        return list(value.parts)
    if isinstance(value, Generator):
        return [value.function, *(value.scope.names.values() if value.scope else ())]
    if isinstance(value, (Function, Outer)):
        extra = list(value.attrs.values())
        return extra + list(value.defaults.values()) if isinstance(value, Function) else extra
    if isinstance(value, dict):
        return [*value.keys(), *value.values()]
    if isinstance(value, list):
        return value
    return []


def same(old, now):
    """The place holds its old value again."""
    if old is now:
        return True
    if isinstance(old, dict) and isinstance(now, dict):
        return same(list(old), list(now)) and same(list(old.values()), list(now.values()))
    if isinstance(old, list) and isinstance(now, list):
        return len(old) == len(now) and all(map(same, old, now))
    return plain(old) and plain(now) and type(old) is type(now) and repr(old) == repr(now)


def equal_state(old, now, seen=None):
    """Two objects from the same source statement with equal contents."""
    seen = set() if seen is None else seen
    if old is now or (id(old), id(now)) in seen:
        return True
    seen.add((id(old), id(now)))
    if type(old) is not type(now):
        return False
    if isinstance(old, Unknown):
        return (old.kind, old.why, old.wild) == (now.kind, now.why, now.wild)
    if plain(old):
        return same(old, now)
    if isinstance(old, (Module, Class, Function)) and old.node is not now.node:
        return False
    if isinstance(old, (Module, Class)):
        parts = [(list(v.names), list(v.names.values())) for v in (old, now)]
        extra = [(v.meta, *v.bases) if isinstance(v, Class) else () for v in (old, now)]
    elif isinstance(old, (tuple, Function, Instance, Listing, Table, Group)):
        parts = [
            (list(getattr(v, "attrs", ())), [getattr(v, "kind", None), *contents(v)])
            for v in (old, now)
        ]
        extra = [(), ()]
    else:
        return False
    if parts[0][0] != parts[1][0] or len(parts[0][1]) != len(parts[1][1]):
        return False
    pairs = [*zip(parts[0][1], parts[1][1], strict=True), *zip(*extra, strict=False)]
    return all(equal_state(x, y, seen) for x, y in pairs)


def immutable(value):
    """No later code can change the value itself."""
    if isinstance(value, (tuple, Group)):
        frozen = isinstance(value, tuple) or value.frozen
        return frozen and all(immutable(v) for v in contents(value))
    if isinstance(value, Unknown):
        return value.kind not in ("list", "dict", "set") and value.wild < 2
    return plain(value) or isinstance(value, (Function, Class, Outer, Module))


def captured(value):
    """The value is a definition or an object of the captured source."""
    if isinstance(value, Instance):
        return isinstance(value.cls, Class)
    return isinstance(value, (Function, Class, Module, Generator))


def placed(values, step=None):
    """The place of a path that is made from others: `step` is joined, or '' keeps it."""
    places = [v.place for v in values if isinstance(v, (Unknown, Native)) and v.place]
    if not places:
        return None
    if len(places) > 1 or places[0] is True or not isinstance(step, str) or step[:1] == "/":
        return True
    found = posixpath.normpath(posixpath.join(places[0], step))
    return True if found.startswith("..") else found


def position(node):
    if isinstance(node, ast.AST) and hasattr(node, "lineno"):
        return f"{node.lineno}:{node.col_offset}"
    return "?"


CLASSES = {
    "list": list,
    "deque": collections.deque,
    "dict": dict,
    "defaultdict": collections.defaultdict,
    "OrderedDict": collections.OrderedDict,
    "Counter": collections.Counter,
    "set": set,
    "frozenset": frozenset,
    "generator": types.GeneratorType,
    "coroutine": types.CoroutineType,
    "async_generator": types.AsyncGeneratorType,
    "function": types.FunctionType,
    "method": types.MethodType,
    "module": types.ModuleType,
}

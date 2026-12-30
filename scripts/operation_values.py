"""Narrow abstract values for the operation-reach producer. Unknown stays explicit."""

import ast
import builtins
import collections.abc
import itertools
import operator
import types

from scripts.operation_contract import LIMITS


class Stop(Exception):
    """The producer abstains. The message names the first unsupported transition."""


class Reached(Exception):
    def __init__(self, mark, chain):
        super().__init__(mark.hunk)
        self.mark = mark
        self.chain = chain


class Raised(Exception):
    """An exception inside the traced program, never one of ours."""

    def __init__(self, value, node, path, modeled=False):
        super().__init__("raised")
        self.value = value
        self.node = node
        self.path = path
        self.modeled = modeled  # raised by a rule of the evaluator, not by a raise statement


# Creation order of mutable values. Only comparisons matter, so runs stay deterministic.
CLOCK = itertools.count()


class Unknown:
    """`kind` is an optional external or builtin type name. `known` holds decided facts."""

    __slots__ = ("kind", "known", "link")

    def __init__(self, kind=None, link=None):
        self.kind = kind
        self.known = {}
        self.link = link and (link[0], link[0].known, *link[1:])

    def renew(self):
        """The object may have changed. Tests from before the change keep what they knew."""
        self.known = {k: x for k, x in self.known.items() if k != "truth"}


def foreign(kind=None):
    """A value that an outside operation produced."""
    out = Unknown(kind)
    out.known["outside"] = True
    return out


def content(kind):
    """A key that names the same classes for every equal spelling of a class test."""
    if type(kind) is Seq:
        return tuple(content(k) for k in kind.items)
    return kind.name if type(kind) is Extern else kind


def either(a, b):
    """One of two values, without saying which."""
    if a is b:
        return a
    kind = typename(a) if typename(a) == typename(b) else None
    return foreign(kind) if plain(a) and plain(b) else Unknown()


def derived(kind, *operands):
    """A result of outside operators. It is foreign unless an operand may be a project object."""
    if any(type(v) is Unknown and not plain(v) for v in operands):
        return Unknown(kind)
    return foreign(kind)


# How a tracked container became open. Bit one means that project values may hide in it. Bit two
# alone means that an outside operation filled it after every reference it received was recorded.
OUTSIDE = 2


class Const:
    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value


class Seq:
    """`source` is the dictionary behind a view and the part that the view shows."""

    __slots__ = ("kind", "items", "open", "source", "born")

    def __init__(self, kind, items=(), open=False, source=None):
        self.kind = kind
        self.items = list(items)
        self.open = open
        self.source = source
        self.born = next(CLOCK)


class Map:
    """Insertion ordered. Keys are normalized by `key`, original key values are retained."""

    __slots__ = ("items", "open", "factory", "kind", "born")

    def __init__(self, items=(), open=False, factory=None, kind="dict"):
        self.items = dict(items)
        self.open = open
        self.factory = factory
        self.kind = kind
        self.born = next(CLOCK)


class Func:
    __slots__ = (
        "node",
        "outer",
        "module",
        "qual",
        "defaults",
        "tainted",
        "owner",
        "fields",
        "name",
    )

    def __init__(self, node, outer, module, qual, owner=None):
        self.node = node
        self.outer = outer
        self.module = module
        self.qual = qual
        self.owner = owner
        self.defaults = {}
        self.tainted = {}
        self.fields = {}
        self.name = getattr(node, "name", "<lambda>")


class Method:
    __slots__ = ("func", "self")

    def __init__(self, func, receiver):
        self.func = func
        self.self = receiver


class Klass:
    __slots__ = (
        "name",
        "qual",
        "module",
        "bases",
        "mro",
        "ns",
        "taint",
        "absent",
        "native",
        "node",
        "style",
        "opaque",
        "meta",
    )

    def __init__(self, name, bases=(), *, module=None, qual=None, native=None, node=None):
        self.name = name
        self.qual = qual or name
        self.module = module
        self.bases = list(bases)
        self.ns = {}
        self.taint = {}
        self.absent = {}
        self.native = native
        self.node = node
        self.style = None
        self.meta = {}
        self.mro = [self]
        self.opaque = False


class Inst:
    __slots__ = ("cls", "fields", "open", "data", "born")

    def __init__(self, cls, data=None):
        self.cls = cls
        self.fields = {}
        self.open = False
        self.data = data
        self.born = next(CLOCK)


class Mod:
    __slots__ = ("path", "name", "ns", "taint", "absent", "open", "ready")

    def __init__(self, path, name):
        self.path = path
        self.name = name
        self.ns = {}
        self.taint = {}
        self.absent = {}
        self.open = False
        self.ready = False


class Extern:
    __slots__ = ("name",)

    def __init__(self, name):
        self.name = name


class Native:
    """A builtin method attached to a tracked receiver."""

    __slots__ = ("self", "name")

    def __init__(self, receiver, name):
        self.self = receiver
        self.name = name


class Wrapper:
    """A recognized descriptor, decorator, context or library object."""

    __slots__ = ("kind", "parts")

    def __init__(self, kind, **parts):
        self.kind = kind
        self.parts = parts


class Mock:
    __slots__ = ("calls", "fields", "kind", "name", "signature", "spec")

    def __init__(self, name="mock", kind="MagicMock"):
        self.calls = []
        self.fields = {}
        self.kind = kind
        self.name = name
        self.signature = None
        self.spec = None


class Host:
    """An inert syntax node parsed from tracked text. It is data and is never compiled."""

    __slots__ = ("node",)

    def __init__(self, node):
        self.node = node


class Super:
    __slots__ = ("start", "self")

    def __init__(self, start, receiver):
        self.start = start
        self.self = receiver


class Gen:
    __slots__ = ("it", "frames", "done", "started", "kind", "source", "born", "home")

    def __init__(self, it, kind="generator", source=None):
        self.home = None  # the call around a generator expression
        self.born = next(CLOCK)
        self.it = it
        self.source = source
        self.frames = []
        self.done = False
        self.started = False
        self.kind = kind


class Iter:
    """A lazily pulled builtin iterator. `pull` returns END at exhaustion."""

    __slots__ = ("pull", "source", "born")

    def __init__(self, pull, source=None):
        self.pull = pull
        self.source = source
        self.born = next(CLOCK)


class Vague:
    """Iteration over an untracked collection."""

    __slots__ = ("kind", "outside", "place")

    def __init__(self, kind=None, outside=False, place=None):
        self.kind = kind
        self.outside = outside
        self.place = place

    def element(self):
        out = foreign(self.kind) if self.outside else Unknown(self.kind)
        if self.place:
            out.known["file"] = self.place
        return out


# Results of these kinds hold no path.
PLACELESS = frozenset("bool int float complex bytes NoneType file".split())


def located(out, used, near=False):
    """A path that starts from the project's own location still leads to project code.

    The mark is "own" for a source file and "near" for its surroundings.
    """
    if type(out) is Unknown and out.kind not in PLACELESS:
        for v in used:
            place = v.known.get("file") if type(v) is Unknown else None
            if type(v) is Seq and place is None:
                place = next((x.known["file"] for x in v.items if "file" in facts(x)), None)
            if place:
                if len(used) > 1 and facts(used[-1]).get("file") == "source":
                    near, place, used = False, "source", used[-1:]  # one file of a listing
                out.known["file"] = "near" if near or len(used) > 1 else place
                break
    return out


def facts(v):
    return v.known if type(v) is Unknown else {}


# An undecided container of these kinds may still hold project objects.
BOXES = frozenset("list tuple set frozenset dict type".split())


def plain(v, depth=0):
    """Has no project behavior, now or later. Mutable containers never qualify."""
    if type(v) is Unknown:
        return "outside" in v.known or v.kind is not None and v.kind not in BOXES
    if type(v) is Seq and v.kind in ("tuple", "frozenset") and depth < 4:
        return v.open != 1 and all(plain(x, depth + 1) for x in v.items)
    return type(v) in (Const, Extern) or type(v) is Klass and v.node is None


def members(box):
    """Known members of a container, keys included."""
    return box.items if type(box) is Seq else [x for pair in box.items.values() for x in pair]


def drawn(items, open=0):
    """One undecided member of these, or of whatever opened their container."""
    return Unknown() if open & 1 or not all(plain(x) for x in items) else foreign()


def current(v):
    """A dictionary view follows its dictionary."""
    if type(v) is Seq and v.source:
        box, part = v.source
        v.items, v.open = [part(*entry) for entry in box.items.values()], box.open
    return v


def mixed(kind, *boxes):
    """An undecided selection of what these containers hold."""
    clear = all(
        plain(drawn(members(b), b.open)) if type(b) in (Seq, Map) else plain(b) for b in boxes
    )
    return foreign(kind) if clear else Unknown(kind)


def loose(*boxes):
    """Iteration over containers whose members are no longer all known."""
    return Vague(None, all("outside" in drawn(members(b), b.open).known for b in boxes))


def forget(box, *extra):
    """Drop the known members and keep how surprising the remaining ones can be."""
    box.open |= OUTSIDE if all(plain(x) for x in (*members(box), *extra)) else 1
    box.items = [] if type(box) is Seq else {}


class Args(list):
    """Positional values. `loose` records an untracked star argument."""

    loose = False

    def __getitem__(self, i):
        if type(i) is int and not -len(self) <= i < len(self):
            raise Stop("missing call argument")
        return list.__getitem__(self, i)


END = object()
MISSING = object()
NONE = Const(None)
TRUE = Const(True)
FALSE = Const(False)
EMPTY = Const("")

# Immutable standard-library value classes that a Const may hold. Filled by the folding module.
tracked = []

TYPES = {name: v for name, v in vars(builtins).items() if isinstance(v, type)} | {
    "function": types.FunctionType,
    "method": types.MethodType,
    "generator": types.GeneratorType,
    "coroutine": types.CoroutineType,
    "module": types.ModuleType,
    "NoneType": type(None),
    "ellipsis": type(...),
}
NATIVE = {}


VIEWS = {type(x).__name__: type(x) for x in ({}.keys(), {}.values(), {}.items())}
# One value of every type whose operators and attributes are exact.
SAMPLES = {type(x).__name__: x for x in (1, True, 1.0, 1j, "a", b"a", None, [1], (1,), {1: 1}, {1})}
SAMPLES["frozenset"] = frozenset({1})
SAMPLES |= {
    f"collections.{type(x).__name__}": x
    for x in (
        collections.deque([1]),
        collections.Counter([1]),
        collections.OrderedDict({1: 1}),
        collections.defaultdict(int),
    )
}
SAMPLES |= {type(x).__name__: x for x in ({1: 1}.keys(), {1: 1}.values(), {1: 1}.items())}
UNHASHABLE = frozenset(k for k, x in SAMPLES.items() if type(x).__hash__ is None)


def provided(kind, name):
    """What objects of a builtin type find under a name. The type itself may offer more."""
    order = (VIEWS if kind in VIEWS else TYPES)[kind].__mro__
    return next((vars(c)[name] for c in order if name in vars(c)), MISSING)


def native(name):
    if name not in NATIVE:
        host = TYPES[name]
        if host.__name__ != name and host.__name__ in TYPES:
            NATIVE[name] = native(host.__name__)
            return NATIVE[name]
        cls = NATIVE[name] = Klass(host.__name__, native=host.__name__)
        names = {id(v): k for k, v in TYPES.items() if v.__name__ == k}
        cls.mro = [cls, *(native(names[id(b)]) for b in host.__mro__[1:])]
        cls.bases = [native(names[id(b)]) for b in host.__bases__]
    return NATIVE[name]


for _name in sorted(TYPES):
    native(_name)

PROTOCOLS = {
    name: {k for k, v in TYPES.items() if issubclass(v, value)}
    for name, value in vars(collections.abc).items()
    if isinstance(value, type) and name[0].isupper()
}
PROTOCOLS["Number"] = {"int", "float", "bool", "complex"}
PROTOCOLS["Integral"] = {"int", "bool"}
PROTOCOLS["Real"] = {"int", "float", "bool"}

# Only standard-library facts that matter for exact type tests.
EXTERNAL_BASES = {
    "datetime.datetime": ("datetime.date",),
    "collections.OrderedDict": ("dict",),
    "collections.defaultdict": ("dict",),
    "collections.Counter": ("dict",),
    "collections.deque": (),
    "dict_keys": (),
    "dict_values": (),
    "dict_items": (),
    "enum.IntEnum": ("int", "enum.Enum"),
    "enum.Enum": (),
    "datetime.date": (),
    "datetime.time": (),
    "datetime.timedelta": (),
    "datetime.timezone": ("datetime.tzinfo",),
    "decimal.Decimal": (),
    "fractions.Fraction": (),
    "re.Pattern": (),
    "re.Match": (),
    "urllib.parse.ParseResult": ("tuple",),
    "urllib.parse.SplitResult": ("tuple",),
    "pathlib.Path": ("pathlib.PurePath", "os.PathLike"),
    "pathlib.PosixPath": ("pathlib.Path", "pathlib.PurePath", "os.PathLike"),
    "unittest.mock.MagicMock": ("unittest.mock.Mock",),
    "io.StringIO": ("io.TextIOBase", "io.IOBase"),
    "io.BytesIO": ("io.BufferedIOBase", "io.IOBase"),
    "json.JSONDecodeError": ("ValueError",),
    "binascii.Error": ("ValueError",),
    "decimal.InvalidOperation": ("decimal.DecimalException", "ArithmeticError"),
    "decimal.DivisionByZero": ("decimal.DecimalException", "ArithmeticError", "ZeroDivisionError"),
}
ALIASES = {
    "socket.error": "OSError",
    "socket.timeout": "socket.timeout",
    "os.error": "OSError",
    "select.error": "OSError",
    "asyncio.TimeoutError": "asyncio.TimeoutError",
    "concurrent.futures.TimeoutError": "concurrent.futures.TimeoutError",
    "types.FunctionType": "function",
    "types.LambdaType": "function",
    "types.MethodType": "method",
    "types.GeneratorType": "generator",
    "types.ModuleType": "module",
    "types.NoneType": "NoneType",
}
# Python 3.10 and 3.11 made these classes other names of `TimeoutError`.
TIMEOUTS = [NATIVE["TimeoutError"]]
for _name in ("socket.timeout", "asyncio.TimeoutError", "concurrent.futures.TimeoutError"):
    _class = NATIVE[_name] = Klass("TimeoutError", native="TimeoutError")
    _class.bases, _class.mro = TIMEOUTS[0].bases, [_class, *TIMEOUTS[0].mro[1:]]
    TIMEOUTS.append(_class)

# Every test and change in a process shares these classes. Python refuses to change a builtin class,
# so their tables are read-only and nothing can leave a mark for a later proof.
for _class in NATIVE.values():
    _class.ns = _class.taint = _class.absent = _class.meta = types.MappingProxyType({})


def united(cls, kind):
    """Is this subclass question answered differently before the timeouts became one class?"""
    own = next((c for c in cls.mro if c in TIMEOUTS), None)
    if own is None or own is kind:
        return False
    return kind in TIMEOUTS or kind is NATIVE["OSError"] and own in TIMEOUTS[2:]


ARITHMETIC = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.LShift: operator.lshift,
    ast.RShift: operator.rshift,
    ast.BitAnd: operator.and_,
    ast.BitOr: operator.or_,
    ast.BitXor: operator.xor,
    ast.MatMult: operator.matmul,
}
SPECIAL = {
    ast.Add: "add",
    ast.Sub: "sub",
    ast.Mult: "mul",
    ast.Div: "truediv",
    ast.FloorDiv: "floordiv",
    ast.Mod: "mod",
    ast.Pow: "pow",
    ast.LShift: "lshift",
    ast.RShift: "rshift",
    ast.BitAnd: "and",
    ast.BitOr: "or",
    ast.BitXor: "xor",
    ast.MatMult: "matmul",
}
COMPARISON = {
    ast.Eq: (operator.eq, "__eq__", "__eq__"),
    ast.NotEq: (operator.ne, "__ne__", "__ne__"),
    ast.Lt: (operator.lt, "__lt__", "__gt__"),
    ast.LtE: (operator.le, "__le__", "__ge__"),
    ast.Gt: (operator.gt, "__gt__", "__lt__"),
    ast.GtE: (operator.ge, "__ge__", "__le__"),
}


def bounded(value):
    """Refuse a literal result that would exceed the tracked size."""
    if isinstance(value, (str, bytes)):
        return len(value) <= LIMITS["text"]
    if isinstance(value, int):
        return value.bit_length() <= 4096
    return True


def arithmetic(op, a, b):
    """Evaluate one operator on two literals. Returns None when the size guard refuses."""
    whole = type(a) is type(b) is int and 0 <= b <= 4096
    if (
        op is ast.Pow
        and not (whole and a.bit_length() * b <= 4096)
        and not (
            isinstance(a, (int, float))
            and isinstance(b, (int, float))
            and abs(b) <= 64
            and abs(a) <= 10**6
        )
    ):
        if type(a) is not float and isinstance(a, (int, float)) and isinstance(b, (int, float)):
            raise Stop("large number")
    if op is ast.Pow and type(a).__name__ == "Fraction" and not (abs(b) <= 64):
        raise Stop("large number")
    if op is ast.LShift and isinstance(b, int) and b > 512:
        return None
    if op is ast.Mult:
        for x, y in ((a, b), (b, a)):
            if isinstance(x, (str, bytes)) and isinstance(y, int) and len(x) * y > LIMITS["text"]:
                return None
    if op is ast.Mod and isinstance(a, (str, bytes)):
        return None
    result = ARITHMETIC[op](a, b)
    return result if bounded(result) else None


def python(v):
    """A plain host value for closed literals, or raise ValueError."""
    if type(v) is Const:
        return v.value
    if type(v) is Seq and not v.open and v.kind in ("list", "tuple", "set", "frozenset"):
        return {"list": list, "tuple": tuple, "set": set, "frozenset": frozenset}[v.kind](
            python(x) for x in v.items
        )
    if type(v) is Map and not v.open and v.kind == "dict":
        return {python(k): python(x) for k, x in v.items.values()}
    raise ValueError("not literal")


def unordered(v):
    """A set gives another text in another process."""
    if type(v) is Map:
        return any(unordered(x) for pair in v.items.values() for x in pair)
    return type(v) is Seq and (v.kind in ("set", "frozenset") or any(map(unordered, v.items)))


def lift(value):
    """Turn a host literal back into a tracked value."""
    if isinstance(value, tuple(tracked)):
        return Const(value)
    if isinstance(value, (list, tuple, set, frozenset)):
        if len(value) > LIMITS["items"]:
            return Unknown(type(value).__name__)
        items = list(value) if isinstance(value, (list, tuple)) else sorted(value, key=repr)
        return Seq(type(value).__name__, [lift(x) for x in items])
    if isinstance(value, dict):
        out = Map()
        for k, x in value.items():
            k = lift(k)
            out.items[key(k)] = (k, lift(x))
        return out
    if value is None or isinstance(value, (bool, int, float, complex, str, bytes, type(...))):
        return Const(value) if bounded(value) else Unknown(type(value).__name__)
    raise ValueError("not literal")


def key(v):
    """Hash identity of a tracked value, or None when equality cannot be decided."""
    if type(v) is Const:
        return ("literal", v.value) if v.value == v.value else None
    if type(v) is Seq and v.kind in ("tuple", "frozenset") and not v.open:
        parts = [key(x) for x in v.items]
        if None in parts:
            return None
        return (v.kind, *parts) if v.kind == "tuple" else (v.kind, frozenset(parts))
    if type(v) in (Func, Klass, Mod):
        return ("object", id(v))
    if type(v) is Extern:
        return ("extern", v.name)
    if type(v) is Method:
        return ("method", id(v.func), id(v.self))
    if type(v) is Inst:
        order = [c for c in v.cls.mro if type(c) is Klass]
        if {"__eq__", "__hash__"} & {n for c in order for n in c.ns}:
            return None
        if v.data is not None:
            return key(v.data)
        owner = next((c for c in order if c.style == "dataclass" and c.meta["eq"]), None)
        if owner is not None:
            if v.open or not owner.meta.get("frozen"):
                return None
            parts = [key(v.fields.get(f[0])) for f in owner.meta["fields"] if f[7]]
            return None if None in parts else ("fields", id(v.cls), *parts)
        if v.cls.style == "enum" or not v.cls.opaque:
            return ("object", id(v))
    return None


def typename(v):
    """The builtin or external type name when it is certain."""
    t = type(v)
    if t is Const:
        kind = type(v.value)
        name = kind.__name__
        return name if kind.__module__ == "builtins" else f"{kind.__module__}.{name}"
    if t is Seq:
        return v.kind
    if t is Map:
        return v.kind
    if t is Func:
        return "function"
    if t is Method:
        return "method"
    if t is Klass:
        return "type"
    if t is Mod:
        return "module"
    if t is Gen:
        return v.kind
    if t is Unknown:
        return v.kind
    return None

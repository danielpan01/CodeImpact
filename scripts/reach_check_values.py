"""Values and signals of the checker's evaluator. Known scalars are plain Python objects."""

import types


class Sentinel:
    __slots__ = ("name",)

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return self.name


MISSING, END = Sentinel("MISSING"), Sentinel("END")
BREAK, CONTINUE = Sentinel("BREAK"), Sentinel("CONTINUE")
PLAIN = frozenset(
    {
        type(None),
        bool,
        int,
        float,
        complex,
        str,
        bytes,
        type(Ellipsis),
        type(NotImplemented),
        range,
    }
)


class Stop(Exception):
    """The evaluator cannot follow the program from here."""


class Subsumed(Exception):
    """Whatever follows here follows from another script as well."""


class Skipped(Exception):
    """The runner does not run this row."""


class Raised(Exception):
    """An exception of the evaluated program."""

    def __init__(self, value):
        super().__init__()
        self.value = value


class Arrived(Exception):
    """This script has reached a difference."""


class Return:
    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value


class Native:
    """A class of the interpreter or the standard library. Only its description is used."""

    __slots__ = ("host", "module", "name")
    known = {}

    def __init__(self, host):
        self.host, self.name, self.module = host, host.__name__, host.__module__

    def __repr__(self):
        return f"<{self.module}.{self.name}>"


def native(host):
    found = Native.known.get(host)
    if found is None:
        found = Native.known[host] = Native(host)
    return found


class Lst:
    """A list. An open one has members that nothing captured determines."""

    __slots__ = ("items", "open")

    def __init__(self, items=(), loose=False):
        self.items, self.open = list(items), loose


class Tup:
    __slots__ = ("items",)

    def __init__(self, items=()):
        self.items = tuple(items)


class Dct:
    """A dict from host keys to (key, value). An open one can hold anything besides."""

    __slots__ = ("data", "open")

    def __init__(self):
        self.data, self.open = {}, False


class St:
    __slots__ = ("data", "frozen", "open")

    def __init__(self, frozen=False):
        self.data, self.frozen, self.open = {}, frozen, False


class Buf:
    """A bytearray. Nothing can be read from it any more once outside code has it."""

    __slots__ = ("held",)

    def __init__(self, data=b""):
        self.held = bytearray(data)

    @property
    def data(self):
        if self.held is None:
            raise Stop("a bytearray that outside code received is used")
        return self.held

    @data.setter
    def data(self, value):
        self.held = value


class Slc:
    __slots__ = ("lower", "step", "upper")

    def __init__(self, lower=None, upper=None, step=None):
        self.lower, self.upper, self.step = lower, upper, step


class Env:
    """The variables of one activation and the scope around it."""

    __slots__ = ("code", "up", "vars")

    def __init__(self, code, up, variables):
        self.code, self.up, self.vars = code, up, variables


class Func:
    """A function or lambda of the captured source or of the library text."""

    __slots__ = ("attrs", "code", "defaults", "env", "keywords", "module", "name", "node", "owner")

    def __init__(self, node, code, env, module, name, defaults, keywords):
        self.node, self.code, self.env, self.module, self.name = node, code, env, module, name
        self.defaults, self.keywords, self.owner, self.attrs = defaults, keywords, None, {}


class Method:
    __slots__ = ("func", "self")

    def __init__(self, func, owner):
        self.func, self.self = func, owner


class Prim:
    """A modeled operation of the interpreter or the library."""

    __slots__ = ("attrs", "binds", "name", "run")

    def __init__(self, name, run, binds=False):
        self.name, self.run, self.binds, self.attrs = name, run, binds, {}


class Slot:
    """An unbound method of a native class."""

    __slots__ = ("name", "owner")

    def __init__(self, owner, name):
        self.owner, self.name = owner, name


class Bound:
    """A native method with its receiver."""

    __slots__ = ("name", "owner", "self")

    def __init__(self, owner, name, receiver):
        self.owner, self.name, self.self = owner, name, receiver


class Cls:
    """A class of the captured source or of the library text."""

    __slots__ = (
        "abstract",
        "bases",
        "children",
        "code",
        "extra",
        "library",
        "meta",
        "module",
        "mro",
        "name",
        "ns",
        "qual",
        "slots",
        "tags",
    )

    def __init__(self, name, qual, module, bases, ns):
        self.name, self.qual, self.module, self.bases, self.ns = name, qual, module, bases, ns
        self.mro, self.meta, self.code, self.library = [], None, None, False
        self.tags, self.extra, self.children = {}, {}, []
        self.slots, self.abstract = None, frozenset()

    def __repr__(self):
        return f"<class {self.name}>"


class Inst:
    """An instance. The payload holds the value of a native base such as dict."""

    __slots__ = ("attrs", "cls", "payload")

    def __init__(self, cls, attrs=None, payload=None):
        self.cls, self.attrs, self.payload = cls, {} if attrs is None else attrs, payload


class Mod:
    """A captured module, a folder without a file, or a module of the library text."""

    __slots__ = ("alias", "folder", "library", "name", "ns", "path", "ready", "tags")

    def __init__(self, name, path, folder, library=False):
        self.name, self.path, self.folder, self.library = name, path, folder, library
        self.ns, self.tags, self.alias, self.ready = {}, {}, {}, False


class Out:
    """Something outside the snapshot, or a value that nothing captured determines.

    `host` describes a standard library object, `type` the class of an undecided value and
    `path` the dotted name of something that an outside module defines. A `weak` value is one
    that this checker could have known.
    """

    __slots__ = ("fact", "host", "label", "own", "path", "seen", "truth", "type", "weak")

    def __init__(self, label, kind=None, host=MISSING, weak=False, fact=None, path=None):
        self.label, self.type, self.host, self.weak, self.fact = label, kind, host, weak, fact
        self.truth, self.own, self.seen, self.path = None, {}, {}, path

    def __repr__(self):
        return f"<outside {self.label}>"


class Host:
    """An immutable standard library value such as a date, a decimal or a pattern."""

    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value


class Iter:
    """An iterator of the interpreter over modeled values. `held` is what it takes them from."""

    __slots__ = ("held", "kind", "source")

    def __init__(self, source, kind="iterator", held=()):
        self.source, self.kind, self.held = source, kind, held


class Gen:
    """A generator or coroutine. Its frame keeps the call that created it."""

    __slots__ = ("frame", "handled", "host", "kind", "name", "result", "state")

    def __init__(self, host, frame, kind, name):
        self.host, self.frame, self.kind, self.name = host, frame, kind, name
        self.state, self.handled, self.result = "new", [], None


class Prop:
    __slots__ = ("attrs", "delete", "get", "set")

    def __init__(self, get=None, put=None, delete=None):
        self.get, self.set, self.delete, self.attrs = get, put, delete, {}


class Static:
    __slots__ = ("func",)

    def __init__(self, func):
        self.func = func


class ClassMethod:
    __slots__ = ("func",)

    def __init__(self, func):
        self.func = func


class Cached:
    """functools.cached_property."""

    __slots__ = ("func", "name")

    def __init__(self, func):
        self.func, self.name = func, None


class Member:
    """A named position of a tuple class or a declared slot."""

    __slots__ = ("index", "name")

    def __init__(self, name, index=None):
        self.name, self.index = name, index


class Super:
    __slots__ = ("start", "target")

    def __init__(self, start, target):
        self.start, self.target = start, target


class View:
    """keys(), values() or items() of a dict."""

    __slots__ = ("kind", "table")

    def __init__(self, table, kind):
        self.table, self.kind = table, kind


class Digest:
    """hash() of a value. Two are equal when the values are."""

    __slots__ = ("key",)

    def __init__(self, key):
        self.key = key


class Space:
    """The live dictionary of a module, class or instance."""

    __slots__ = ("ns", "owner")

    def __init__(self, ns, owner=None):
        self.ns, self.owner = ns, owner


class Generic:
    """A subscripted class or typing form. It behaves like its origin."""

    __slots__ = ("args", "origin")

    def __init__(self, origin, args):
        self.origin, self.args = origin, args


class Frame:
    """One activation. `site` is the expression or statement that is running now."""

    __slots__ = (
        "back",
        "body",
        "call",
        "code",
        "env",
        "first",
        "library",
        "module",
        "noted",
        "owner",
        "pre",
        "site",
        "stmt",
        "symbol",
        "tags",
        "touched",
    )

    def __init__(self, code, env, module, library=False, owner=None):
        self.code, self.env, self.module = code, env, module
        self.library, self.owner = library, owner
        self.symbol, self.back, self.call, self.first = code.symbol, None, None, MISSING
        self.pre = self.site = self.stmt = self.tags = self.touched = self.body = None
        self.noted = 0


KINDS = {
    Lst: list,
    Tup: tuple,
    Dct: dict,
    Space: dict,
    Digest: int,
    Buf: bytearray,
    Slc: slice,
    Func: types.FunctionType,
    Method: types.MethodType,
    Prim: types.BuiltinFunctionType,
    Bound: types.BuiltinFunctionType,
    Slot: types.WrapperDescriptorType,
    Mod: types.ModuleType,
    Prop: property,
    Static: staticmethod,
    ClassMethod: classmethod,
    Super: super,
    Generic: types.GenericAlias,
    Member: types.MemberDescriptorType,
}
GENERATORS = {
    "generator": types.GeneratorType,
    "coroutine": types.CoroutineType,
    "async": types.AsyncGeneratorType,
}
ITERATORS = {
    "iterator": type(iter([])),
    "map": map,
    "filter": filter,
    "zip": zip,
    "enumerate": enumerate,
    "reversed": reversed,
}
VIEWS = {"keys": type({}.keys()), "values": type({}.values()), "items": type({}.items())}


def own(*values):
    """Whether these values give access to something that the project defines."""
    met, work = set(), list(values)
    while work:
        value = work.pop()
        kind = type(value)
        if kind in PLAIN or kind in (Out, Native, Host) or id(value) in met:
            continue
        met.add(id(value))
        if kind in (Lst, Tup):
            work.extend(value.items)
        elif kind is Dct:
            work.extend(part for row in value.data.values() for part in row)
        elif kind is Inst and (type(value.cls) in (Native, Out) or value.cls.library):
            work.extend((*value.attrs.values(), value.payload, value.cls))
        elif kind is Cls and value.library:
            work.extend(v for v in value.ns.values() if type(v) not in (Func, Static, Prop))
        elif kind is Func and value.module.library:
            scope = value.env
            while scope is not None and scope.code.kind != "module":
                work.extend(scope.vars.values())  # what a function of the library text closes over
                scope = scope.up
            work.extend((*value.attrs.values(), *value.defaults, *value.keywords.values()))
        else:
            return True
    return False


def class_of(value):
    """The class of a value, or None when it is undecided."""
    kind = type(value)
    if kind in PLAIN:
        return native(kind)
    if kind is Inst:
        return value.cls
    if kind in KINDS:
        return native(KINDS[kind])
    if kind is St:
        return native(frozenset if value.frozen else set)
    if kind is Cls:
        return value.meta or native(type)
    if kind is Native:
        return native(type(value.host))
    if kind is Host:
        return native(type(value.value))
    if kind is Gen:
        return native(GENERATORS[value.kind])
    if kind is Iter:
        return native(ITERATORS.get(value.kind, ITERATORS["iterator"]))
    if kind is View:
        return native(VIEWS[value.kind])
    if kind is Out:
        if value.type is None and value.host is not MISSING:
            return native(type(value.host))
        return value.type
    return native(object)

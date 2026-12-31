"""Builtin functions, constructors and the methods of builtin values."""

import builtins
import types

from scripts.avoid_check_arity import refused_method
from scripts.avoid_check_object import REGISTRY, SLOT, partially
from scripts.avoid_check_optional import optional
from scripts.avoid_check_protocol import KINDS as REAL
from scripts.avoid_check_protocol import NUMBERS, concrete
from scripts.avoid_check_state import shared
from scripts.avoid_check_values import (
    CLASSES,
    END,
    MISSING,
    Bound,
    Class,
    Contents,
    Descriptor,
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
    Unknown,
    bare,
    captured,
    plain,
)

RULES = {}


def rule(*names):
    """Register the rule of a library function under its qualified names."""

    def keep(fn):
        for name in names:
            RULES[name] = fn
        return fn

    return keep


def one(args, named, name, default=MISSING, at=0):
    """An argument by position or by keyword."""
    if len(args) > at:
        return args[at]
    if name in named:
        return named[name]
    return default


# Inspection -----------------------------------------------------------------------------------


def check_kinds(m, kind):
    """Python refuses a check against a type with members, and older releases one of a union."""
    for k in kind if isinstance(kind, tuple) else (kind,):
        if isinstance(k, tuple):
            check_kinds(m, k)
        if isinstance(k, Native) and k.kind == "alias":
            if not k.data.get("union"):
                raise Stop("a check against a type with members")
            m.available("a check against a union", TypeError)
            check_kinds(m, tuple(k.data["args"]))


@rule("builtins.isinstance")
def is_instance(m, args, named):
    check_kinds(m, args[1])
    verdict = yield from m.is_kind(args[0], args[1])
    return Unknown("bool", "isinstance") if verdict is None else verdict


@rule("builtins.issubclass")
def is_subclass(m, args, named):
    check_kinds(m, args[1])
    kinds = args[1] if isinstance(args[1], tuple) else (args[1],)
    found = False
    for kind in kinds:
        if isinstance(kind, Class) and kind.meta is not None:
            hook = m.find(kind.meta, "__subclasscheck__")
            if hook is not None and hook[0] is not SLOT:
                raise Stop("metaclass with __subclasscheck__")
        verdict = NotImplemented
        if isinstance(kind, Class) and m.abstract_class(kind):
            cls = args[0] if isinstance(args[0], (Class, Outer)) else None
            verdict = yield from m.subclass_hook(cls, kind)
        if verdict is NotImplemented:
            verdict = m.inherits(args[0], kind)
        if verdict:
            return True
        found = None if verdict is None else found
    return Unknown("bool", "issubclass") if found is None else False


@rule("builtins.callable")
def is_callable(m, args, named):
    v = args[0]
    if isinstance(v, (Function, Method, Class, Bound)):
        return True
    if isinstance(v, Instance) and isinstance(v.cls, Class):
        return m.find(v.cls, "__call__") is not None
    if isinstance(v, Outer) and v.real is not MISSING:
        return callable(v.real)
    if isinstance(v, (Unknown, Outer, Native)):
        return True if getattr(v, "kind", "") == "function" else Unknown("bool", "callable")
    return isinstance(v, Descriptor) and v.kind == "staticmethod"
    yield


@rule("builtins.getattr")
def get_attribute(m, args, named):
    obj, name = args[0], args[1]
    if not isinstance(name, str):
        raise Stop("getattr with a computed name")
    if len(args) < 3:
        return (yield from m.attribute(obj, name))
    m.guards.append(True)
    try:
        return (yield from m.attribute(obj, name))
    except Raised as error:
        if m.matches(error.value, m.outer_of(AttributeError)):
            return args[2]
        raise
    finally:
        m.guards.pop()


@rule("builtins.hasattr")
def has_attribute(m, args, named):
    if not isinstance(args[1], str):
        raise Stop("hasattr with a computed name")
    m.guards.append(True)
    try:
        yield from m.attribute(args[0], args[1])
        return True
    except Raised as error:
        if m.matches(error.value, m.outer_of(AttributeError)):
            return False
        raise
    finally:
        m.guards.pop()


@rule("builtins.setattr")
def change_attribute(m, args, named):
    if not isinstance(args[1], str):
        raise Stop("setattr with a computed name")
    yield from m.set_attribute(args[0], args[1], args[2])


@rule("builtins.delattr")
def drop_attribute(m, args, named):
    if not isinstance(args[1], str):
        raise Stop("delattr with a computed name")
    yield from m.delete_attribute(args[0], args[1])


@rule("builtins.vars")
def attributes_of(m, args, named):
    if isinstance(args[0], (Instance, Class, Module)):
        try:
            return (yield from m.attribute(args[0], "__dict__"))
        except Raised as error:
            if not m.matches(error.value, m.outer_of(AttributeError)):
                raise
        raise m.error(TypeError, "vars() argument must have __dict__ attribute")
    raise Stop("vars of another object")


@rule("builtins.dir", "builtins.globals", "builtins.locals")
def listing_of_names(m, args, named):
    raise Stop("list of all names")
    yield


@rule("builtins.eval", "builtins.exec", "builtins.compile", "builtins.__import__")
def dynamic_code(m, args, named):
    raise Stop("dynamic code")
    yield


@rule("builtins.id")
def identity(m, args, named):
    return Unknown("int", "id")
    yield


@rule("builtins.hash")
def hash_of(m, args, named):
    v = args[0]
    if isinstance(v, Instance):
        found = yield from m.call_special(v, "__hash__", [])
        if found is not MISSING:
            return found
    key = yield from m.key(v)
    if type(key) in (int, bool, type(None)) or type(key) is tuple and all_numbers(key):
        return hash(key) if key is not None else Unknown("int", "hash")
    return Unknown("int", "hash")


def all_numbers(key):
    return all(type(x) is int for x in key)


@rule("builtins.type")
def type_of(m, args, named):
    if len(args) == 3:
        raise Stop("class created by type()")
    v = args[0]
    if isinstance(v, Instance):
        return v.cls
    if isinstance(v, Class):
        return v.meta or m.outer_of(m.python_class(v))
    if isinstance(v, Unknown):
        found = REAL.get(v.kind) if v.kind not in ("exception", "iterator") else None
        return m.outer_of(found) if found else shared(Unknown(why="class of an undecided value"))
    real = None if isinstance(v, Native) else m.python_class(v)
    return shared(Unknown(why="class of a library object")) if real is None else m.outer_of(real)
    yield


@rule("builtins.object")
def new_object(m, args, named):
    return Instance(m.outer_of(object))
    yield


@rule("builtins.super")
def super_with_arguments(m, args, named):
    if len(args) != 2 or not isinstance(args[0], Class):
        raise Stop("super() with other arguments")
    return m.super_of(args[0], args[1])
    yield


@rule("builtins.property")
def new_property(m, args, named):
    parts = [one(args, named, n, None, k) for k, n in enumerate(("fget", "fset", "fdel"))]
    return Descriptor("property", *parts)
    yield


@rule("builtins.classmethod")
def new_class_method(m, args, named):
    return Descriptor("classmethod", args[0])
    yield


@rule("builtins.staticmethod")
def new_static_method(m, args, named):
    return Descriptor("staticmethod", args[0])
    yield


# Text and numbers -------------------------------------------------------------------------------


@rule("builtins.str")
def to_text(m, args, named):
    if not args:
        return ""
    if len(args) > 1 or named:
        return (yield from decode(m, args[0], args[1:], named))
    return (yield from m.text(args[0]))


def decode(m, value, args, named):
    whole = [concrete(v) for v in [value, *args, *named.values()]]
    if MISSING in whole:
        m.hazard("decode")
        return Unknown("str", "decoded text")
    return m.native(bytes.decode, whole[0], *whole[1 : 1 + len(args)], **dict(named))
    yield


@rule("builtins.repr")
def to_repr(m, args, named):
    return (yield from m.text(args[0], "__repr__"))


@rule("builtins.ascii")
def to_ascii(m, args, named):
    found = yield from m.text(args[0], "__repr__")
    if isinstance(found, str):
        return found.encode("ascii", "backslashreplace").decode("ascii")
    return found


@rule("builtins.format")
def to_format(m, args, named):
    return (yield from m.format(args[0], args[1] if len(args) > 1 else ""))


@rule("builtins.print")
def write_line(m, args, named):
    m.outlet("print")
    for v in args:
        yield from m.text(v)
    for v in (named.get("sep"), named.get("end")):
        if plain(v) and not isinstance(v, (str, type(None))):
            raise m.error(TypeError, "sep and end must be texts")
    target = named.get("file")
    if plain(target) and target is not None or isinstance(target, Contents):
        raise Stop("prints to an object that is no file")
    if captured(target) or isinstance(target, Unknown) and target.wild:
        m.outside("print", [target], {})


@rule("builtins.input")
def read_line(m, args, named):
    m.hazard("input")
    return Unknown("str", "input")
    yield


@rule("builtins.bool")
def to_bool(m, args, named):
    return (yield from m.truth(args[0], fork=False)) if args else False


def to_number(kind, *specials):
    def run(m, args, named):
        if not args and not named:
            return kind()
        v = args[0] if args else MISSING
        if any(isinstance(x, Instance) for x in [*args[1:], *named.values()]):
            raise Stop("part of a number from an object")
        if isinstance(v, Instance):
            for name in specials:
                if name == "__trunc__" and m.redefines(v, name):
                    # Releases before 3.14 ask for it.
                    if not (yield from m.truth(m.release(("trunc",), "bool"))):
                        break
                found = yield from m.call_special(v, name, [])
                if found is not MISSING:
                    return found
            v = v.payload
            if v is MISSING:
                raise m.error(TypeError, "argument must be a string or a number")
        whole = [concrete(x) for x in [v, *args[1:], *named.values()]]
        if any(x is MISSING for x in whole):
            if not (isinstance(v, Unknown) and v.kind in NUMBERS):
                m.hazard(kind.__name__)
            return Unknown(kind.__name__, "number")
        if isinstance(whole[0], (str, bytes)) and len(whole[0]) > 4_000:
            raise Stop("number limit")
        return m.native(kind, *whole[: 1 + len(args[1:])], **named)

    return run


for real, methods in (
    (int, ("__int__", "__index__", "__trunc__")),
    (float, ("__float__", "__index__")),
    (complex, ("__complex__", "__float__", "__index__")),
):
    RULES[f"builtins.{real.__name__}"] = to_number(real, *methods)


@rule("builtins.abs")
def absolute(m, args, named):
    return (yield from m.sign("__abs__", abs, args[0]))


@rule("builtins.round")
def rounded(m, args, named):
    v = args[0]
    if isinstance(v, Instance):
        found = yield from m.call_special(v, "__round__", args[1:])
        if found is not MISSING:
            return found
    return (yield from m.pure("round", round, args, named, "int" if len(args) < 2 else "number"))


@rule("builtins.pow")
def power(m, args, named):
    if len(args) == 2:
        return (yield from m.combine("pow", lambda a, b: a**b, *args))
    return (yield from m.pure("pow", pow, args, named, "int"))


@rule("builtins.divmod")
def both_parts(m, args, named):
    first = yield from m.combine("floordiv", lambda a, b: a // b, *args)
    second = yield from m.combine("mod", lambda a, b: a % b, *args)
    return first, second


@rule("builtins.bytes", "builtins.bytearray")
def to_bytes(m, args, named):
    if args and isinstance(args[0], Listing):
        args = [concrete(args[0]), *args[1:]]
    return (yield from m.pure("bytes", bytes, args, named, "bytes"))


@rule("builtins.slice")
def new_slice(m, args, named):
    parts = {1: (None, args[0], None), 2: (*args, None)}.get(len(args), tuple(args))
    known = all(p is None or type(p) in (int, bool) for p in parts)
    return Native("slice", parts=parts if known else None, bounds=parts)
    yield


# Collections ------------------------------------------------------------------------------------


@rule("builtins.len")
def length(m, args, named):
    return (yield from size(m, args[0]))


def size(m, v):
    if isinstance(v, (Listing, Table, Group)):
        return Unknown("int", "undecided length") if v.items is None else len(v.items)
    if isinstance(v, Instance):
        found = yield from m.length_of(v)
        if found is not MISSING:
            return found
        if v.payload is not MISSING:
            return (yield from size(m, v.payload))
    if isinstance(v, Class):
        found = yield from m.length_of(v)
        if found is not MISSING:
            return found
        if v.members is not None:
            m.members_of(v)
            return len(v.members) - len(v.kept.get("aliases", ()))
    if isinstance(v, Unknown):
        if v.wild > 1 and v.kind is None:
            m.by_name("__len__")
        m.hazard("len")
        return Unknown("int", "length")
    if isinstance(v, Native):
        return m.kind_of(v).size(m, v)
    if isinstance(v, (str, bytes, tuple, range)):
        return len(v)
    if isinstance(v, Outer) and v.real is MISSING:
        return m.outside("len", [v], {})
    raise m.error(TypeError, "object has no len()")


def constructor(kind):
    def run(m, args, named):
        site = m.site
        if not args:
            return tuple() if kind == "tuple" else make(kind, [], site)
        items = yield from m.unpack(args[0], hint=kind in ("list", "tuple"))
        if items is None:
            level = m.wildness([args[0]])
            if kind == "tuple":
                return Unknown("tuple", "undecided members", level)
            found = make(kind, None, site)
            found.wild = level
            return found
        if kind == "tuple":
            return tuple(items)
        if kind == "list":
            return Listing(items, site=site)
        found = make(kind, [], site)
        for v in items:
            yield from m.add_member(found, v)
        return found

    return run


def make(kind, items, site):
    if kind in ("set", "frozenset"):
        return Group(items, site=site, frozen=kind == "frozenset")
    return Listing(items, site=site)


for name in ("list", "tuple", "set", "frozenset"):
    RULES[f"builtins.{name}"] = constructor(name)


@rule("builtins.dict", "collections.OrderedDict")
def new_table(m, args, named):
    return (yield from fill(m, Table((), site=m.site), args, named))


def fill(m, table, args, named):
    for a in args:
        yield from m.merge(table, a)
    for k, v in named.items():
        if k == "**":
            table.items, table.wild = None, 2
            break
        yield from m.put(table, k, v)
    return table


@rule("builtins.range")
def new_range(m, args, named):
    whole = []
    for v in args:
        whole.append(concrete((yield from m.whole_number(v))))
    if any(v is MISSING for v in whole):
        return Unknown("iterator", "undecided range")
    return m.native(range, *whole) if all(type(v) is int for v in whole) else bad_range(m)


def bad_range(m):
    raise m.error(TypeError, "object cannot be interpreted as an integer")


@rule("builtins.enumerate")
def numbered(m, args, named):
    source = yield from m.iterate(args[0])
    start = one(args, named, "start", 0, 1)
    if m.unbounded(source):
        return undecided(m, source, lambda item: (Unknown("int", "index"), item))
    count = [start]

    def step(machine):
        item = yield from machine.advance(source)
        if item is END:
            return END
        count[0] += 1
        return (count[0] - 1, item)

    return Iterator(step, (source,))


def undecided(m, source, each):
    """An iterator over an undecided source. Its items have a known form."""
    del each
    return Unknown("iterator", "undecided source", m.wildness([source]))


@rule("builtins.zip")
def zipped(m, args, named):
    strict = named.get("strict", False)
    if named:
        m.hazard("a newer argument")
    sources = []
    for a in args:
        sources.append((yield from m.iterate(a)))
    if any(m.unbounded(s) for s in sources):
        return Unknown("iterator", "undecided source", m.wildness(sources))

    def step(machine):
        row = []
        for k, s in enumerate(sources):
            item = yield from machine.advance(s)
            if item is END:
                if strict:
                    late = False
                    if k == 0:
                        for other in sources[1:]:
                            late = late or (yield from machine.advance(other)) is not END
                    if k or late:
                        raise machine.error(ValueError, "zip() arguments differ in length")
                return END
            row.append(item)
        return tuple(row) if row else END

    return Iterator(step, sources)


@rule("builtins.map")
def mapped(m, args, named):
    fn, sources = args[0], []
    for a in args[1:]:
        sources.append((yield from m.iterate(a)))
    if any(m.unbounded(s) for s in sources):
        items = [m.unknown_item(s) for s in sources]
        value = yield from some_call(m, fn, items)
        return Unknown("iterator", "undecided source", m.wildness([value, *sources]))

    def step(machine):
        row = []
        for s in sources:
            item = yield from machine.advance(s)
            if item is END:
                return END
            row.append(item)
        return (yield from machine.call(fn, row))

    return Iterator(step, (fn, *sources))


def some_call(m, fn, items):
    """An undecided number of calls of one function: none, or one that stands for all."""
    if isinstance(fn, Outer) or not m.wildness([fn]):
        return (yield from m.call(fn, items))
    raise Stop("callback over an undecided source")


@rule("builtins.filter")
def filtered(m, args, named):
    fn, source = args[0], (yield from m.iterate(args[1]))
    if m.unbounded(source):
        if fn is not None:
            yield from some_call(m, fn, [m.unknown_item(source)])
        return Unknown("iterator", "undecided source", m.wildness([source]))

    def step(machine):
        while True:
            item = yield from machine.advance(source)
            if item is END:
                return END
            value = item if fn is None else (yield from machine.call(fn, [item]))
            if (yield from machine.truth(value)):
                return item

    return Iterator(step, (fn, source))


@rule("builtins.reversed")
def backwards(m, args, named):
    v = args[0]
    found = yield from m.call_special(v, "__reversed__", [])
    if found is not MISSING:
        return (yield from m.iterate(found))
    if isinstance(v, (Generator, Iterator)):
        raise m.error(TypeError, "object is not reversible")
    items = yield from m.unpack(v)
    if items is None:
        return Unknown("iterator", "undecided source", m.wildness([v]))
    return m.sequence_iterator(items[::-1], items)


@rule("builtins.iter")
def new_iterator(m, args, named):
    if len(args) == 2:
        fn, last = args

        def step(machine):
            value = yield from machine.call(fn, [])
            if (yield from machine.truth((yield from machine.equal(value, last)))):
                return END
            return value

        return Iterator(step, args)
    v = args[0]
    if isinstance(v, Instance):
        found = yield from m.call_special(v, "__iter__", [])
        if found is not MISSING:
            return found
    return (yield from m.iterate(v))


@rule("builtins.next")
def next_item(m, args, named):
    source = args[0]
    try:
        if isinstance(source, Instance):
            found = yield from m.call_special(source, "__next__", [])
            if found is not MISSING:
                return found
        if not isinstance(source, (Generator, Iterator, Unknown, Instance, Native)):
            raise m.error(TypeError, "object is not an iterator")
        if isinstance(source, Unknown):
            if len(args) > 1:
                return args[1] if m.choose(2, "next") else m.unknown_item(source)
            m.hazard("next")
            return m.unknown_item(source)
        item = yield from m.advance(source)
    except Raised as error:
        if len(args) > 1 and m.matches(error.value, m.outer_of(StopIteration)):
            return args[1]
        raise
    if item is END:
        if len(args) > 1:
            return args[1]
        result = source.result if isinstance(source, Generator) else None
        raise m.error(StopIteration, *([] if result in (None, MISSING) else [result]))
    return item


def quantifier(stop):
    def run(m, args, named):
        source = yield from m.iterate(args[0])
        if m.unbounded(source):
            yield from m.truth(m.unknown_item(source), fork=False)
            return Unknown("bool", "any or all")
        vague, turns = None, 0
        while True:
            item = yield from m.advance(source)
            if item is END:
                return vague if vague is not None else not stop
            if isinstance(source, Iterator) or not isinstance(args[0], (Generator, Iterator)):
                verdict = yield from m.truth(item, fork=isinstance(args[0], (Generator, Iterator)))
            else:
                verdict = yield from m.truth(item)
            if isinstance(verdict, Unknown):
                vague = Unknown("bool", "any or all")
            elif verdict is stop:
                return stop
            turns += 1
            if turns > m.limits["loop"]:
                raise Stop("loop limit")

    return run


RULES["builtins.any"], RULES["builtins.all"] = quantifier(True), quantifier(False)


@rule("builtins.sum")
def total(m, args, named):
    value = one(args, named, "start", 0, 1)
    items = yield from m.unpack(args[0])
    if isinstance(value, (str, bytes)):
        raise m.error(TypeError, "sum() can't sum texts")
    if items is None:
        m.hazard("sum")
        return Unknown(why="sum", wild=m.wildness([args[0], value]))
    numbers = [value, *items]
    for v in items:
        value = yield from m.combine("add", lambda a, b: a + b, value, v)
    if type(value) is float and all(type(v) in (int, float, bool) for v in numbers):
        if sum(numbers[1:], numbers[0]) != value:
            return Unknown("float", "sum")  # newer releases lose less precision
    return value


def extreme(name, mirrored, fn):
    def run(m, args, named):
        key = named.get("key")
        items = list(args) if len(args) > 1 else (yield from m.unpack(args[0]))
        if items is None:
            if key is not None:
                yield from some_call(m, key, [Unknown(why="item", wild=m.wildness(args))])
            m.hazard("empty sequence")
            return Unknown(why="extreme value", wild=m.wildness(args))
        if not items:
            if "default" in named:
                return named["default"]
            raise m.error(ValueError, "iterable argument is empty")
        best = weight = None
        for k, v in enumerate(items):
            w = v if key is None else (yield from m.call(key, [v]))
            if k == 0:
                best, weight = v, w
                continue
            verdict = yield from m.truth((yield from m.order(name, mirrored, fn, w, weight)), False)
            if isinstance(verdict, Unknown):
                if not all(isinstance(x, Unknown) or plain(x) for x in items):
                    verdict = yield from m.truth(verdict)
                else:
                    kinds = {x.kind if isinstance(x, Unknown) else type(x).__name__ for x in items}
                    kind = kinds.pop() if len(kinds) == 1 else None
                    return Unknown(kind if kind in REAL else None, "extreme value")
            if verdict:
                best, weight = v, w
        return best

    return run


RULES["builtins.max"] = extreme("__gt__", "__lt__", lambda a, b: a > b)
RULES["builtins.min"] = extreme("__lt__", "__gt__", lambda a, b: a < b)


@rule("builtins.sorted")
def in_order(m, args, named):
    items = yield from m.unpack(args[0], hint=True)
    found = Listing(items, site=m.site)
    if items is None:
        found.wild = m.wildness([args[0]])
    yield from arrange(m, found, named)
    return found


def arrange(m, listing, named):
    """list.sort with the comparisons of the interpreter."""
    key, reverse = named.get("key"), named.get("reverse", False)
    if listing.items is None:
        if key is not None:
            yield from some_call(m, key, [Unknown(why="item", wild=listing.wild)])
        m.hazard("sort")
        return
    weights = []
    for v in listing.items:
        weights.append(v if key is None else (yield from m.call(key, [v])))
    backwards = yield from m.truth(reverse)
    m.mutate(listing)
    if len(weights) < 2:
        return
    if any(not decided(w) for w in weights):
        if any(m.wildness([w]) for w in weights):
            raise Stop("order of undecided and captured values")
        m.hazard("sort")
        listing.wild, listing.items = max(listing.wild, m.wildness(listing.items)), None
        return

    class Weight:
        __slots__ = ("value",)

        def __init__(self, value):
            self.value = value

        def __lt__(self, other):
            verdict = m.drive(
                m.order("__lt__", "__gt__", lambda a, b: a < b, self.value, other.value)
            )
            return m.drive(m.truth(verdict))

    pairs = [(Weight(w), v) for w, v in zip(weights, listing.items, strict=True)]
    pairs.sort(key=lambda p: p[0], reverse=backwards)
    listing.items = [v for _, v in pairs]


def decided(v):
    if isinstance(v, Unknown):
        return False
    return all(decided(x) for x in v) if isinstance(v, tuple) else True


# Methods of lists ---------------------------------------------------------------------------------


def list_append(m, v, args, named):
    m.append(v, args[0])
    return
    yield


def list_extend(m, v, args, named):
    yield from m.extend(v, args[0])


def list_insert(m, v, args, named):
    at = yield from m.whole_number(args[0])
    if not isinstance(at, int):
        raise Stop("undecided position")
    m.append(v, args[1], at)


def list_pop(m, v, args, named):
    m.mutate(v)
    if v.items is None:
        m.hazard("pop")
        return Unknown(why="undecided member", wild=v.wild)
    if not v.items:
        raise m.error(IndexError, "pop from empty list")
    at = (yield from m.whole_number(args[0])) if args else -1
    if not isinstance(at, int):
        raise Stop("undecided position")
    try:
        return v.items.pop(at)
    except IndexError:
        raise m.error(IndexError, "pop index out of range") from None


def list_pop_left(m, v, args, named):
    m.mutate(v)
    if v.items is None:
        m.hazard("pop")
        return Unknown(why="undecided member", wild=v.wild)
    if not v.items:
        raise m.error(IndexError, "pop from an empty deque")
    return v.items.pop(0)
    yield


def list_append_left(m, v, args, named):
    m.append(v, args[0], 0)
    return
    yield


def list_extend_left(m, v, args, named):
    for x in (yield from m.unpack(args[0])) or stop("undecided members"):
        m.append(v, x, 0)


def stop(why):
    raise Stop(why)


def list_locate(m, v, args, named):
    """Position of the first equal member, or None. -1 stands for undecided contents."""
    if v.items is None:
        return -1
    for k, x in enumerate(v.items):
        if x is args[0] and not isinstance(x, Unknown):
            return k
        if (yield from m.truth((yield from m.equal(x, args[0])))):
            return k
    return None


def list_remove(m, v, args, named):
    at = yield from list_locate(m, v, args, named)
    m.mutate(v)
    if at is None:
        raise m.error(ValueError, "list.remove(x): x not in list")
    if at < 0:
        m.hazard("remove")
    else:
        del v.items[at]


def list_index(m, v, args, named):
    if len(args) > 1:
        raise Stop("index with bounds")
    at = yield from list_locate(m, v, args, named)
    if at is None:
        raise m.error(ValueError, "value is not in list")
    if at < 0:
        m.hazard("index")
        return Unknown("int", "position")
    return at


def list_count(m, v, args, named):
    if v.items is None:
        return Unknown("int", "count")
    found, vague = 0, False
    for x in v.items:
        verdict = yield from m.truth((yield from m.equal(x, args[0])), fork=False)
        vague = vague or isinstance(verdict, Unknown)
        found += verdict is True
    return Unknown("int", "count") if vague else found


def clear(m, v, args, named):
    m.mutate(v)
    v.items = {} if isinstance(v, (Table, Group)) else []
    v.wild = 0
    return
    yield


def list_sort(m, v, args, named):
    yield from arrange(m, v, named)


def list_reverse(m, v, args, named):
    m.mutate(v)
    if v.items is not None:
        v.items.reverse()
    return
    yield


def list_rotate(m, v, args, named):
    by = args[0] if args else 1
    m.mutate(v)
    if v.items and isinstance(by, int):
        by %= len(v.items)
        v.items = v.items[-by:] + v.items[:-by] if by else v.items
    elif not isinstance(by, int):
        raise Stop("undecided rotation")
    return
    yield


def copy_of(m, v):
    """A shallow copy of a container."""
    if isinstance(v, Table):
        found = Table(v.items, site=m.site, kind=v.kind, factory=v.factory)
    elif isinstance(v, Group):
        found = Group(v.items, site=m.site, frozen=v.frozen)
    else:
        found = Listing(v.items, site=m.site, kind=v.kind)
        found.limit = v.limit
    found.wild = v.wild
    return found


def copied(m, v, args, named):
    return copy_of(m, v)
    yield


LISTS = {
    "append": list_append,
    "extend": list_extend,
    "insert": list_insert,
    "pop": list_pop,
    "remove": list_remove,
    "index": list_index,
    "count": list_count,
    "clear": clear,
    "sort": list_sort,
    "reverse": list_reverse,
    "copy": copied,
    "__copy__": copied,
}
DEQUES = {
    **{k: v for k, v in LISTS.items() if k != "sort"},
    "popleft": list_pop_left,
    "appendleft": list_append_left,
    "extendleft": list_extend_left,
    "rotate": list_rotate,
}

# Methods of dictionaries ----------------------------------------------------------------------


def table_get(m, v, args, named):
    default = one(args, named, "default", None, 1)
    found = yield from m.fetch(v, args[0])
    if found is MISSING:
        return default
    if isinstance(found, Unknown) and found.maybe:
        return default if m.choose(2, "undecided key") else settled(found)
    return found


def settled(v):
    return Unknown(v.kind, v.why, v.wild)


def table_setdefault(m, v, args, named):
    default = args[1] if len(args) > 1 else None
    found = yield from m.fetch(v, args[0])
    if isinstance(found, Unknown) and found.maybe:
        yield from m.put(v, args[0], default)
        return default if m.choose(2, "undecided key") else settled(found)
    if found is MISSING:
        yield from m.put(v, args[0], default)
        return default
    return found


def table_pop(m, v, args, named):
    found = yield from m.fetch(v, args[0])
    m.mutate(v)
    maybe = isinstance(found, Unknown) and found.maybe
    if maybe and len(args) > 1:
        return args[1] if m.choose(2, "undecided key") else settled(found)
    if found is MISSING:
        if len(args) > 1:
            return args[1]
        raise m.missing(KeyError, args[0])
    if maybe:
        m.hazard("undecided key")
        return settled(found)
    k = yield from m.key(args[0])
    if k is MISSING:
        v.wild, v.items = m.wildness([v]), None
    else:
        del v.items[k]
    return found


def table_pop_item(m, v, args, named):
    m.mutate(v)
    if v.items is None:
        m.hazard("popitem")
        return Unknown(why="key", wild=v.wild), Unknown(why="entry", wild=v.wild)
    if not v.items:
        raise m.error(KeyError, "dictionary is empty")
    last = one(args, named, "last", True)
    k = list(v.items)[-1 if last else 0]
    return bare(k), v.items.pop(k)
    yield


def table_update(m, v, args, named):
    yield from fill(m, v, args, named)


def table_move(m, v, args, named):
    k = yield from m.key(args[0])
    m.mutate(v)
    if v.items is None or k is MISSING:
        raise Stop("undecided key")
    if k not in v.items:
        raise m.error(KeyError, args[0])
    value = v.items.pop(k)
    last = one(args, named, "last", True, 1)
    v.items = {**v.items, k: value} if last else {k: value, **v.items}


def view(part):
    def run(m, v, args, named):
        return Native("view", table=v, part=part)
        yield

    return run


TABLES = {
    "get": table_get,
    "setdefault": table_setdefault,
    "pop": table_pop,
    "popitem": table_pop_item,
    "update": table_update,
    "clear": clear,
    "copy": copied,
    "keys": view("keys"),
    "values": view("values"),
    "items": view("items"),
    "move_to_end": table_move,
}


def counter_common(m, v, args, named):
    if v.items is None:
        return Listing(None, site=m.site)
    pairs = [(bare(k), n) for k, n in v.items.items()]
    if not all(isinstance(n, int) for _, n in pairs):
        raise Stop("undecided counts")
    pairs.sort(key=lambda p: -p[1])
    count = one(args, named, "n", None)
    if isinstance(count, Unknown):
        raise Stop("undecided number of results")
    return Listing(pairs if count is None else pairs[:count], site=m.site)
    yield


def counter_update(m, v, args, named):
    for a in args:
        yield from count_into(m, v, a)
    if named:
        yield from count_into(m, v, Table(named))


def count_into(m, table, value, sign=1):
    if isinstance(value, Table):
        pairs = yield from m.pairs(value)
    else:
        items = yield from m.unpack(value)
        pairs = None if items is None else [(x, 1) for x in items]
    if pairs is None:
        m.mutate(table)
        table.wild, table.items = m.wildness([table, value]), None
        return
    for k, n in pairs:
        old = yield from m.fetch(table, k)
        old = 0 if old is MISSING else old
        known = isinstance(old, (int, float)) and isinstance(n, (int, float))
        yield from m.put(table, k, old + sign * n if known else Unknown("int", "count"))


COUNTERS = {
    **TABLES,
    "most_common": counter_common,
    "update": counter_update,
}

# Methods of sets ------------------------------------------------------------------------------


def set_add(m, v, args, named):
    yield from m.add_member(v, args[0])


def set_discard(m, v, args, named, strict=False):
    k = yield from m.key(args[0])
    m.mutate(v)
    if v.items is None or k is MISSING:
        if strict:
            m.hazard("remove")
        v.wild, v.items = m.wildness([v]), None
    elif k in v.items:
        del v.items[k]
    elif strict:
        raise m.error(KeyError, args[0])


def set_remove(m, v, args, named):
    yield from set_discard(m, v, args, named, strict=True)


def set_pop(m, v, args, named):
    m.mutate(v)
    if v.items is None:
        m.hazard("pop")
        return Unknown(why="undecided member", wild=v.wild)
    if not v.items:
        raise m.error(KeyError, "pop from an empty set")
    order = m.ordered(v)
    if order is None:
        order = [bare(k) for k in v.items]
        order = [order[m.choose(len(order), "order of a set")]]
    k = yield from m.key(order[0])
    del v.items[k]
    return order[0]


def set_operation(name, inplace=False):
    def run(m, v, args, named):
        found = v if inplace else copy_of(m, v)
        for a in args:
            other = a
            if not isinstance(a, Group):
                other = yield from RULES["builtins.set"](m, [a], {})
            found = yield from m.combine_tables(name, found, other, inplace)
        return None if inplace else found

    return run


def set_comparison(test):
    def run(m, v, args, named):
        other = args[0]
        if not isinstance(other, Group):
            other = yield from RULES["builtins.set"](m, [other], {})
        if v.items is None or other.items is None:
            return Unknown("bool", "comparison of sets")
        return test(v.items.keys(), other.items.keys())

    return run


GROUPS = {
    "add": set_add,
    "discard": set_discard,
    "remove": set_remove,
    "pop": set_pop,
    "clear": clear,
    "copy": copied,
    "union": set_operation("or"),
    "intersection": set_operation("and"),
    "difference": set_operation("sub"),
    "symmetric_difference": set_operation("xor"),
    "update": set_operation("or", True),
    "intersection_update": set_operation("and", True),
    "difference_update": set_operation("sub", True),
    "issubset": set_comparison(lambda a, b: a <= b),
    "issuperset": set_comparison(lambda a, b: a >= b),
    "isdisjoint": set_comparison(lambda a, b: not a & b),
}
FROZEN = {
    k: v
    for k, v in GROUPS.items()
    if k not in ("add", "discard", "remove", "pop", "clear") and "update" not in k
}


def counted(rule, obj, name):
    def run(machine, args, named):
        why = refused_method(CLASSES[obj.kind], name, args, named)
        if why:
            raise Stop(f"{obj.kind}.{name}: {why}")
        return (yield from rule(machine, obj, args, named))

    return run


METHODS = {
    "list": LISTS,
    "deque": DEQUES,
    "dict": TABLES,
    "defaultdict": TABLES,
    "OrderedDict": TABLES,
    "Counter": COUNTERS,
    "set": GROUPS,
    "frozenset": FROZEN,
}

# Methods of text and other immutable values ----------------------------------------------------

RESULTS = {
    "str": """capitalize casefold center expandtabs format format_map join ljust lower lstrip
    removeprefix removesuffix replace rjust rstrip strip swapcase title translate upper zfill
    decode hex isoformat strftime ctime group""",
    "bool": """endswith isalnum isalpha isascii isdecimal isdigit isidentifier islower isnumeric
    isprintable isspace istitle isupper startswith is_integer""",
    "int": """count find index rfind rindex bit_length weekday isoweekday toordinal start end
    bit_count""",
    "float": "timestamp total_seconds",
    "bytes": "encode to_bytes",
}
RESULT = {name: kind for kind, names in RESULTS.items() for name in names.split()}
LISTED = {"split", "rsplit", "splitlines", "findall"}
SURE = set(
    """capitalize casefold lower upper strip lstrip rstrip title swapcase splitlines isalnum
    isalpha isascii isdecimal isdigit isidentifier islower isnumeric isprintable isspace istitle
    isupper bit_length is_integer hex isoformat""".split()
)
LOCAL = {"astimezone", "timestamp", "strftime", "ctime"}  # depend on the zone or the locale
PATHS = set(
    """joinpath name parent parents stem suffix suffixes parts with_name with_suffix with_stem
    as_posix relative_to is_relative_to match drive root anchor""".split()
)


def text_join(m, v, args, named):
    if len(args) != 1 or named:
        raise m.error(TypeError, "join() takes exactly one argument")
    items = yield from m.unpack(args[0], hint=True)
    if items is None or any(isinstance(x, Unknown) for x in items):
        if items is None or any(
            x.kind != type(v).__name__ for x in items if isinstance(x, Unknown)
        ):
            m.hazard("join")
        return Unknown(type(v).__name__, "joined text")
    items = [x.payload if isinstance(x, Instance) else x for x in items]
    if not all(isinstance(x, type(v)) for x in items):
        raise m.error(TypeError, "sequence item: expected str instance")
    return m.small(v.join(items))


def text_format(m, v, args, named):
    whole = [concrete(x) for x in [*args, *named.values()]]
    if MISSING not in whole and "__" not in v:
        if any(len(d) > 3 for d in "".join(c if c.isdigit() else " " for c in v).split()):
            raise Stop("format width")
        return m.native(
            v.format, *whole[: len(args)], **dict(zip(named, whole[len(args) :], strict=True))
        )
    if any(c in v for c in ".[") and any(m.wildness([x]) for x in [*args, *named.values()]):
        raise Stop("format string that reads attributes")
    for x in [*args, *named.values()]:
        yield from m.text(x)
    m.hazard("format")
    return Unknown("str", "formatted text")


class Builtins:
    """Lookup of builtin names and of the members of builtin values."""

    def builtin(self, name):
        real = vars(builtins).get(name, MISSING)
        if real is MISSING or name in ("exit", "quit", "copyright", "credits", "license", "_"):
            return Unknown(why=name) if name in ("exit", "quit") else MISSING
        if plain(real):
            return real
        return self.outer_of(real, f"builtins.{name}")

    def pure(self, name, fn, args, named, kind=None):
        """A documented function without callbacks, on complete or on undecided operands."""
        whole = [concrete(v) for v in args]
        extra = {k: concrete(v) for k, v in named.items()}
        if MISSING in extra.values() or any(v is MISSING for v in whole):
            if self.wildness([*args, *named.values()]):
                return self.outside(name, args, named)
            self.hazard(name)
            found = Unknown(kind, name)
            found.calm = True
            return found
        return self.native(fn, *whole, **extra)
        yield

    def value_attribute(self, obj, name):
        """Members of containers and of immutable values."""
        real = self.python_class(obj)
        if real is not None and optional(f"builtins.{real.__name__}.{name}"):
            self.available(f"builtins.{real.__name__}.{name}", AttributeError)
        if isinstance(obj, (Listing, Table, Group)):
            found = METHODS[obj.kind].get(name)
            if found is not None:
                return Bound(f"{obj.kind}.{name}", counted(found, obj, name), (obj,))
            if name == "default_factory" and isinstance(obj, Table):
                return obj.factory
            if name == "maxlen" and isinstance(obj, Listing):
                return obj.limit
            return self.dunder(obj, CLASSES[obj.kind], name)
        if isinstance(obj, tuple):
            if name in ("index", "count"):
                return Bound(f"tuple.{name}", partially(LISTS[name], Listing(obj)), obj)
            return self.dunder(obj, tuple, name)
        if name == "join" and isinstance(obj, (str, bytes)):
            return Bound("str.join", partially(text_join, obj))
        if name == "format" and isinstance(obj, str):
            return Bound("str.format", partially(text_format, obj))
        if isinstance(obj, (bool, type(None))) and not hasattr(obj, name):
            raise self.error(AttributeError, f"object has no attribute '{name}'")
        return self.immutable_member(obj, name)

    def immutable_member(self, obj, name):
        real = type(obj)
        if not hasattr(obj, name):
            raise self.error(AttributeError, f"'{real.__name__}' object has no attribute '{name}'")
        if name.startswith("__"):
            return self.dunder(obj, real, name)
        if "pathlib" in real.__module__ and name not in PATHS:
            raise Stop(f"path method {name}")
        found = getattr(obj, name)
        if not callable(found) or plain(found):
            return found if plain(found) else Unknown(why=name)

        def run(m, args, named):
            whole = [concrete(v) for v in args]
            extra = {k: concrete(v) for k, v in named.items()}
            if name in LOCAL or any(v is MISSING for v in [*whole, *extra.values()]):
                if name == "sub" and args and captured(args[0]):
                    raise Stop("replacement function")
                if m.wildness([*args, *named.values()]):
                    return m.outside(f"{real.__name__}.{name}", args, named)
                m.hazard(name)
                return m.carry(m.result_of(name, isinstance(obj, bytes)), [*args, *named.values()])
            if name == "replace" and not obj and len(whole) > 2:
                return Unknown(real.__name__, name)  # the releases disagree
            if name in ("ljust", "rjust", "center", "zfill") and whole and type(whole[0]) is int:
                if whole[0] > m.limits["text"]:
                    raise Stop("text limit")
            return m.native(found, *whole, **extra)
            yield

        return Bound(f"{real.__name__}.{name}", run)

    def result_of(self, name, binary=False):
        """An undecided result of a documented method."""
        kind = RESULT.get(name)
        if binary and kind == "str" and name not in ("decode", "hex"):
            kind = "bytes"
        if name in LISTED:
            return Listing(None, site=self.site)
        found = Unknown(kind, name)
        found.calm = True
        return found

    def dunder(self, obj, real, name):
        """A special method that is called by name."""
        if name == "__class__":
            return self.outer_of(real)
        if name == "__doc__":
            return Unknown("str", "documentation")
        if not hasattr(real, name) or name == "__dict__" and not real.__dictoffset__:
            raise self.error(AttributeError, f"'{real.__name__}' object has no attribute '{name}'")
        rule = SPECIALS.get(name)
        if rule is None:
            raise Stop(f"{real.__name__}.{name}")
        return Bound(f"{real.__name__}.{name}", partially(rule, obj), (obj,))

    def unknown_attribute(self, obj, name):
        """An attribute of an undecided value."""
        real = REAL.get(obj.kind) if obj.kind not in ("exception", "iterator", "function") else None
        if real is not None:
            return self.known_member(obj, real, name)
        if obj.wild > 1:
            self.every_member(name)
        if name == "__class__":
            return shared(Unknown(why="class of an undecided value", wild=obj.wild))
        calm = getattr(obj, "calm", False)
        if not calm:
            self.opaque("attribute")
        self.hazard("attribute")
        kind = "tuple" if obj.kind == "exception" and name == "args" else None
        found = Unknown(kind, f"{obj.why}.{name}", obj.wild)
        found.calm, found.shared = calm, obj.shared
        return self.carry(found, [obj])

    def known_member(self, obj, real, name):
        if not hasattr(real, name):
            raise self.error(AttributeError, f"'{real.__name__}' object has no attribute '{name}'")
        if name in ("sub", "subn"):
            raise Stop("undecided pattern")
        if not callable(getattr(real, name)) or name.startswith("__") and name != "__class__":
            return Unknown(why=f"{real.__name__}.{name}")
        if name == "__class__":
            return self.outer_of(real)

        def run(m, args, named):
            values = [*args, *named.values()]
            if name in ("append", "add", "update", "extend", "insert", "setdefault"):
                obj.wild = max(obj.wild, m.wildness(values))
            elif m.wildness(values) and name not in ("get", "pop"):
                for v in values:
                    if isinstance(v, Instance) and name in ("join", "format"):
                        yield from m.text(v)
                    elif captured(v) or m.wildness([v]) > 1:
                        raise Stop(f"{real.__name__}.{name} with a captured value")
            if name not in SURE:
                m.hazard(name)
            if real is str or real is bytes:
                return m.carry(m.result_of(name, real is bytes), [obj, *values])
            if name in ("items", "keys", "values"):
                return Unknown("iterator", name, obj.wild)
            return Unknown(RESULT.get(name) if real in (int, float) else None, name, obj.wild)

        return Bound(f"{real.__name__}.{name}", run, (obj,))

    def every_member(self, name):
        """An undecided object may be any captured one. Its member may do nothing on access."""
        for module in self.modules.values():
            mark = self.changed_name(module.node, name)
            if mark is not None:
                raise Stop(f"{name} of an undecided captured object")
        for cls in self.classes.values():
            if self.changed_name(cls.node, name) is not None:
                raise Stop(f"{name} of an undecided captured object")
            for hook in ("__getattr__", "__getattribute__"):
                if hook in cls.names:
                    raise Stop("undecided captured object with computed attributes")
            member = cls.names.get(name)
            if isinstance(member, Descriptor) or isinstance(member, Instance):
                raise Stop(f"{name} of an undecided captured object")

    def inherits(self, cls, kind):
        """issubclass(). None means undecided."""
        if isinstance(cls, Unknown) or isinstance(kind, (Unknown, Native)):
            return None
        if isinstance(cls, Native):
            return None
        order = cls.order if isinstance(cls, Class) else [cls]
        if kind in order:
            return True
        if isinstance(kind, Class):
            if self.virtual(kind):
                self.note_read(REGISTRY, 0, None)
            if kind.kept.get("registered") or self.structural(kind):
                return None
            return None if isinstance(cls, Outer) and cls.real is MISSING else False
        if kind.real is MISSING:
            return None if any(isinstance(c, Outer) and c.real is MISSING for c in order) else False
        if not isinstance(kind.real, type):
            return None
        verdict = False
        for c in order:
            if isinstance(c, Outer):
                if c.real is MISSING:
                    verdict = None
                elif not isinstance(c.real, type):
                    if isinstance(cls, Outer):
                        raise self.error(TypeError, "issubclass() arg 1 must be a class")
                elif verdict is not None and self.subclass(c.real, kind.real) is None:
                    verdict = None
                elif self.subclass(c.real, kind.real):
                    return True
        if isinstance(cls, Class) and kind.real.__module__ == "collections.abc":
            return None if verdict is False else verdict
        return verdict


# Special methods called by name ---------------------------------------------------------------


def special_get(m, v, args, named):
    return (yield from m.item(v, args[0]))


def special_set(m, v, args, named):
    yield from m.set_item(v, args[0], args[1])


def special_delete(m, v, args, named):
    yield from m.delete_item(v, args[0])


def special_contains(m, v, args, named):
    return (yield from m.contains(v, args[0]))


def special_iterate(m, v, args, named):
    return (yield from m.iterate(v))


def special_length(m, v, args, named):
    return (yield from size(m, v))


def special_equal(m, v, args, named):
    return (yield from m.equal(v, args[0]))


def special_unequal(m, v, args, named):
    return (yield from m.unequal(v, args[0]))


def special_text(how):
    def run(m, v, args, named):
        return (yield from m.text(v, how))

    return run


def special_add(m, v, args, named):
    return (yield from m.combine("add", lambda a, b: a + b, v, args[0]))


def special_hash(m, v, args, named):
    return (yield from hash_of(m, [v], {}))


def special_format(m, v, args, named):
    return (yield from m.format(v, *args))


def special_bool(m, v, args, named):
    return (yield from m.truth(v, fork=False))


SPECIALS = {
    "__getitem__": special_get,
    "__setitem__": special_set,
    "__delitem__": special_delete,
    "__contains__": special_contains,
    "__iter__": special_iterate,
    "__len__": special_length,
    "__eq__": special_equal,
    "__ne__": special_unequal,
    "__str__": special_text("__str__"),
    "__repr__": special_text("__repr__"),
    "__add__": special_add,
    "__hash__": special_hash,
    "__format__": special_format,
    "__bool__": special_bool,
}


def class_member(real):
    """Rules for methods that are called through a builtin class, as in str.lower(x)."""
    return isinstance(real, (types.MethodDescriptorType, types.WrapperDescriptorType))

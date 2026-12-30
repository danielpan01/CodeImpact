"""Operators, comparisons, keys, subscripts, iteration and text over modeled values."""

import decimal
import operator
import re
import struct
import zlib

from scripts.reach_check_limits import LIMITS
from scripts.reach_check_values import (
    MISSING,
    PLAIN,
    Bound,
    Buf,
    Cls,
    Dct,
    Digest,
    Generic,
    Host,
    Inst,
    Lst,
    Method,
    Native,
    Out,
    Raised,
    Slc,
    Space,
    St,
    Stop,
    Tup,
    View,
    class_of,
    native,
)

BINARY = {
    "+": (operator.add, "add"),
    "-": (operator.sub, "sub"),
    "*": (operator.mul, "mul"),
    "/": (operator.truediv, "truediv"),
    "//": (operator.floordiv, "floordiv"),
    "%": (operator.mod, "mod"),
    "**": (operator.pow, "pow"),
    "<<": (operator.lshift, "lshift"),
    ">>": (operator.rshift, "rshift"),
    "&": (operator.and_, "and"),
    "|": (operator.or_, "or"),
    "^": (operator.xor, "xor"),
    "@": (operator.matmul, "matmul"),
}
RICH = {
    "==": (operator.eq, "__eq__", "__eq__"),
    "!=": (operator.ne, "__ne__", "__ne__"),
    "<": (operator.lt, "__lt__", "__gt__"),
    "<=": (operator.le, "__le__", "__ge__"),
    ">": (operator.gt, "__gt__", "__lt__"),
    ">=": (operator.ge, "__ge__", "__le__"),
}
TURNED = {"<": ">", "<=": ">=", ">": "<", ">=": "<="}
VERSIONS = ("sys.version_info", "sys.version_info[:2]", "sys.version_info.minor")
# What a documented pure operation can raise.
RAISED = (
    TypeError,
    ValueError,
    ArithmeticError,
    LookupError,
    SyntaxError,
    AttributeError,
    re.error,
    struct.error,
    zlib.error,
)
SAMPLES = {Lst: [], Tup: (), Dct: {}, Space: {}, Buf: bytearray()}
NUMBERS = (bool, int, float, complex)
SEQUENCES = (str, bytes, range)


class UserKey:
    """A dict key whose class defines equality in captured or library text."""

    __slots__ = ("machine", "number", "value")

    def __init__(self, machine, value, number):
        self.machine, self.value, self.number = machine, value, number

    def __hash__(self):
        return self.number

    def __eq__(self, other):
        value = other.value if isinstance(other, UserKey) else other
        return self.value is value or self.machine.truth(self.machine.equal(self.value, value))


class Undecided(Exception):
    """A key that nothing captured determines."""


class Operators:
    """What the operators of the language do."""

    # Truth and identity.

    def truth(self, value):
        if value is NotImplemented:
            raise Stop("the truth of NotImplemented differs between releases")
        kind = type(value)
        if kind in PLAIN:
            return bool(value)
        if kind is Out:
            return self.decide(value)
        if kind in (Lst, Dct, St):
            size = len(value.items if kind is Lst else value.data)
            if size or not value.open:
                return bool(size)
            return self.choose(2, "an undecided container is not empty") == 0
        if kind is Tup:
            return bool(value.items)
        if kind is Inst:
            for name in ("__bool__", "__len__"):
                custom = self.special(value, name)
                if type(custom) is Out:  # an undecided base class can define it
                    return self.decide(self.outcome(f"the truth of a {value.cls.name}", bool))
                if custom is not MISSING:
                    return self.truth(self.measured(name, self.call(custom, [], {})))
            if value.payload is not None:
                return self.truth(value.payload)
            if self.vague(value.cls):
                return self.decide(self.outcome(f"the truth of a {value.cls.name}", bool))
            return True
        if kind is Host:
            return bool(value.value)
        if kind in (Buf, Space):
            return bool(value.data if kind is Buf else value.ns)
        if kind is View:
            return self.truth(value.table)
        return True

    def identical(self, a, b):
        if a is b:
            return True
        kinds = type(a), type(b)
        if Out in kinds:
            return self.identity_of_undecided(a, b)
        if kinds[0] in PLAIN and kinds[0] is kinds[1]:
            if kinds[0] in (bool, type(None), type(Ellipsis), type(NotImplemented)):
                return a is b
            if a == b:
                return True if kinds[0] is int and -5 <= a <= 256 else self.weakly("identity")
        if Host in kinds and kinds[0] is kinds[1]:
            return a.value is b.value or (a.value == b.value and self.weakly("identity"))
        return False

    def identity_of_undecided(self, a, b):
        """`x is None` keeps its answer while nothing can change x."""
        value, other = (a, b) if type(a) is Out else (b, a)
        if value.host is not MISSING:
            return type(other) is Out and other.host is value.host
        if id(other) in self.constants:
            return False  # a private marker of the library text never leaves it
        cls, theirs = class_of(value), class_of(other)
        if cls is not None and theirs is not None and type(other) is not Out:
            if self.is_subclass(theirs, cls) is False:
                return False
        if type(other) in (type(None), bool):
            key = ("is", other)
            if key not in value.seen:
                fact = ("equals", value, other) if other is None else None
                value.seen[key] = self.outcome(f"{value.label} is {other}", bool, fact=fact)
            return value.seen[key]
        return self.outcome(f"{value.label} is another object", bool)

    # Keys of dicts and sets.

    def key(self, value):
        """A host key with Python's equality. Undecided values have none."""
        kind = type(value)
        if kind in PLAIN:
            return value
        if kind is Tup:
            return ("t", *map(self.key, value.items))
        if kind is Out:
            if value.host is not MISSING:
                return value
            self.assume("opaque", "hash")
            raise Undecided
        if kind is Inst:
            return self.instance_key(value)
        if kind is Host:
            return value.value
        if kind is Digest:
            return ("h", value.key)
        if kind is St and value.frozen and not value.open:
            return ("f", frozenset(value.data))
        if kind in (Lst, Dct, St, Buf, Space, Slc):
            self.fail(TypeError, f"unhashable type: '{class_of(value).name}'")
        if kind is Method:
            return ("m", value.func, id(value.self))
        if kind is Bound:
            return ("b", value.owner, value.name, id(value.self))
        if kind is Generic:
            origin = value.origin if isinstance(value.origin, str) else self.key(value.origin)
            return ("g", origin, *map(self.key, value.args))
        return value

    def instance_key(self, value):
        cls = value.cls
        if type(cls) is not Cls:
            return value if value.payload is None else self.key(value.payload)
        raw, owner, op = self.lookup(cls, "__hash__")
        self.arrive(op)
        if raw is None:
            self.fail(TypeError, f"unhashable type: '{cls.name}'")
        if type(owner) is Cls:
            number = self.call(self.bound(raw, value, cls), [], {})
            number = self.returned("__hash__", number, int, bool, Digest)
            if type(number) is Digest:
                return UserKey(self, value, hash(number.key))
            return UserKey(self, value, hash(number) if type(number) is int else 0)
        return value if value.payload is None else self.key(value.payload)

    def entry(self, table, key):
        """The stored (key, value) of a dict, None, or an undecided marker."""
        try:
            found = table.data.get(self.key(key))
        except Undecided:
            if not table.data and not table.open:
                return None
            return MISSING
        if found is None and table.open:
            return MISSING
        return found

    def store(self, table, key, value):
        """d[key] = value"""
        try:
            place = self.key(key)
        except Undecided:
            for k, (name, _) in list(table.data.items()):
                table.data[k] = (name, self.outcome("a value that may be replaced"))
            table.open = True
            self.assume("opaque", "subscript")
            return
        if len(table.data) > LIMITS["items"]:
            raise Stop("a dict is too large")
        old = table.data.get(place)
        table.data[place] = (old[0] if old else key, value)

    def include(self, group, value):
        try:
            group.data.setdefault(self.key(value), value)
        except Undecided:
            group.open = True
            self.assume("opaque", "method")
        if len(group.data) > LIMITS["items"]:
            raise Stop("a set is too large")

    # Comparison. The result is a bool, an undecided value or what a method returned.

    def equal(self, a, b):
        return self.rich("==", a, b)

    def same(self, a, b):
        """Element comparison: identity first."""
        return a is b or self.rich("==", a, b)

    def rich(self, sign, a, b):
        apply, left, right = RICH[sign]
        kinds = type(a), type(b)
        if kinds[0] in PLAIN and kinds[1] in PLAIN:
            return self.host_operation(apply, a, b)
        if Out in kinds:
            return self.compare_undecided(sign, a, b)
        if Inst in kinds:
            return self.compare_instances(sign, a, b, left, right)
        if Host in kinds and all(k is Host or k in PLAIN for k in kinds):
            raw = [x.value if type(x) is Host else x for x in (a, b)]
            return self.host_operation(apply, *raw)
        if kinds[0] is kinds[1] and kinds[0] in (Lst, Tup):
            return self.compare_rows(sign, a, b)
        tables = self.table(a), self.table(b)
        if tables[0] is not None and tables[1] is not None and sign in ("==", "!="):
            return self.negate(sign, self.compare_tables(*tables))
        groups = self.group(a), self.group(b)
        if groups[0] is not None and groups[1] is not None:
            return self.compare_groups(sign, *groups)
        if Buf in kinds and all(k in (Buf, bytes) for k in kinds):
            return apply(*(bytes(x.data) if type(x) is Buf else x for x in (a, b)))
        if sign in ("==", "!="):
            same = a is b or self.structural(a, b)
            return same if sign == "==" else not same
        shown = [class_of(x).name for x in (a, b)]
        text = f"'{sign}' not supported between instances of '{shown[0]}' and '{shown[1]}'"
        return self.fail(TypeError, text)

    def structural(self, a, b):
        if type(a) is not type(b):
            return False
        if type(a) in (Method, Bound, Generic, Digest):
            try:
                return self.key(a) == self.key(b)
            except Undecided:
                return False
        if type(a) is Slc:
            pairs = zip((a.lower, a.upper, a.step), (b.lower, b.upper, b.step), strict=True)
            return all(self.truth(self.same(x, y)) for x, y in pairs)
        return False

    def negate(self, sign, answer):
        if sign == "==":
            return answer
        if type(answer) is Out:
            return self.outcome(f"not {answer.label}", bool, answer.weak, ("not", answer))
        return not answer

    def compare_undecided(self, sign, a, b):
        if a is b and type(a) is Out and sign in ("==", "!="):
            kind = a.type.host if type(a.type) is Native else None
            if kind in (str, int, bool, bytes) or a.host is not MISSING:
                return sign == "=="
        value, other = (a, b) if type(a) is Out else (b, a)
        if value.path in VERSIONS:
            turned = sign if value is a else TURNED.get(sign, sign)
            answer = self.compare_version(turned, value, other)
            if answer is not None:
                return answer
        if sign in ("==", "!=") and type(other) in PLAIN:
            if value.host is MISSING:
                kind = value.type.host if type(value.type) is Native else None
                scalar = kind in (str, bytes, list, dict, tuple, set, type(None))
                if scalar and not isinstance(other, kind):
                    return sign == "!="
                key = ("==", type(other), other)
                if key not in value.seen:
                    self.assume("opaque", "comparison")
                    label = f"{value.label} == {other!r:.40}"
                    fact = ("equals", value, other)
                    value.seen[key] = self.outcome(label, bool, value.weak, fact)
                return self.negate(sign, value.seen[key])
        if type(other) is Inst and value is b:
            name = RICH[sign][1]
            custom = self.special(other, name)
            if custom is not MISSING:
                return self.call(custom, [value], {})
        return self.opaque("comparison", a, b, kind=bool)

    def compare_instances(self, sign, a, b, left, right):
        order = [(a, left, b), (b, right, a)]
        first, second = class_of(a), class_of(b)
        if first is not second and type(second) is Cls and first in second.mro:
            order.reverse()
        for value, name, other in order:
            custom = self.special(value, name)
            if custom is MISSING and sign == "!=":
                custom = self.special(value, "__eq__")
                if custom is not MISSING:
                    answer = self.call(custom, [other], {})
                    if answer is not NotImplemented:
                        if type(answer) is Out:
                            return self.negate("!=", answer)
                        return not self.truth(answer)
                    continue
            if custom is not MISSING and custom is not None:
                answer = self.call(custom, [other], {})
                if answer is not NotImplemented:
                    return answer
        parts = self.core(a), self.core(b)
        if parts[0] is not a or parts[1] is not b:
            if type(parts[0]) is not Inst and type(parts[1]) is not Inst:
                return self.rich(sign, *parts)
        if sign in ("==", "!="):
            return (a is b) == (sign == "==")
        shown = [class_of(x).name for x in (a, b)]
        text = f"'{sign}' not supported between instances of '{shown[0]}' and '{shown[1]}'"
        return self.fail(TypeError, text)

    def core(self, value):
        """The native value that an instance carries, or the value itself."""
        if type(value) is Inst and value.payload is not None:
            return value.payload
        return value

    def compare_rows(self, sign, a, b):
        loose = any(type(x) is Lst and x.open for x in (a, b))
        if sign in ("==", "!=") and not loose and len(a.items) != len(b.items):
            return sign == "!="
        unknown = None
        for x, y in zip(a.items, b.items, strict=False):
            answer = self.same(x, y)
            if type(answer) is not bool:
                if type(answer) is Out and sign in ("==", "!="):
                    unknown = answer
                    continue
                answer = self.truth(answer)
            if not answer:
                return sign == "!=" if sign in ("==", "!=") else self.rich(sign, x, y)
        if loose:
            unknown = self.outcome("an open list ==", bool)
        if unknown is not None:
            return self.negate(sign, self.outcome("undecided members ==", bool, unknown.weak))
        if sign in ("==", "!="):
            return sign == "=="
        return RICH[sign][0](len(a.items), len(b.items))

    def compare_tables(self, a, b):
        if not a.open and not b.open and len(a.data) != len(b.data):
            return False
        unknown = a.open or b.open
        for key, (_, value) in a.data.items():
            other = b.data.get(key)
            if other is None:
                if b.open:
                    continue
                return False
            answer = self.same(value, other[1])
            if type(answer) is Out:
                unknown = True
            elif not self.truth(answer):
                return False
        return self.outcome("undecided dicts ==", bool) if unknown else True

    def group(self, value):
        if type(value) is St:
            return value
        if type(value) is Inst and type(value.payload) is St:
            return value.payload
        if type(value) is View and value.kind != "values":
            group = St()
            for item in self.rows(value):
                self.include(group, item)
            return group
        return None

    def compare_groups(self, sign, a, b):
        if a.open or b.open:
            return self.outcome("undecided sets", bool)
        return RICH[sign][0](a.data.keys(), b.data.keys())

    def contains(self, value, holder):
        """`value in holder`"""
        kind = type(holder)
        if kind is Inst:
            custom = self.special(holder, "__contains__")
            if custom is not MISSING and custom is not None:
                answer = self.call(custom, [value], {})
                return answer if type(answer) is Out else self.truth(answer)
            if holder.payload is not None:
                return self.contains(value, holder.payload)
            if self.special(holder, "__iter__") is MISSING and self.vague(holder.cls):
                return self.opaque("operator", kind=bool)
        elif kind is Out:
            return self.contains_undecided(value, holder)
        elif kind in (str, bytes):
            if type(value) is Out:
                return self.opaque("operator", value, kind=bool)
            return self.host_operation(operator.contains, holder, self.core(value))
        elif kind is range or kind is Host:
            if type(value) is Out:
                return self.opaque("operator", value, kind=bool)
            raw = value.value if type(value) is Host else self.core(value)
            holder = holder.value if kind is Host else holder
            return self.host_operation(operator.contains, holder, raw)
        table = holder.table if kind is View and holder.kind == "keys" else holder
        table = self.table(table) if self.table(table) is not None else self.group(table)
        if table is not None:
            found = self.entry(table, value)
            if found is MISSING:
                return self.outcome("an undecided key in a container", bool)
            return found is not None or (type(table) is St and self.key(value) in table.data)
        if kind is Cls and "enum" in holder.extra:
            return type(value) is Inst and value.cls is holder
        unknown = None
        for item in self.rows(holder):
            answer = self.same(value, item)
            if type(answer) is Out:
                unknown = answer
            elif self.truth(answer):
                return True
        if unknown is not None:
            return self.outcome("undecided members in", bool, unknown.weak)
        return False

    def contains_undecided(self, value, holder):
        try:
            key = ("in", self.key(value))
        except Undecided:
            return self.opaque("operator", value, holder, kind=bool)
        if key in holder.seen:
            self.hints.add("fresh")
        if key not in holder.seen or self.fresh:
            self.assume("opaque", "operator")
            holder.seen[key] = self.outcome(f"in {holder.label}", bool, holder.weak)
        return holder.seen[key]

    # Arithmetic.

    def host_operation(self, apply, *operands):
        """One operation of the interpreter over known scalars."""
        if self.disturbed and any(isinstance(x, decimal.Decimal) for x in operands):
            self.undisturbed("decimal")
        try:
            result = apply(*operands)
        except RAISED as error:
            raise Raised(self.host_error(error)) from None
        return self.lift(result)

    def guard(self, sign, a, b):
        """Refuse results that would not fit the limits."""
        if sign == "*":
            for x, y in ((a, b), (b, a)):
                if type(x) in (str, bytes) and type(y) in (int, bool):
                    if len(x) * max(y, 0) > LIMITS["text"]:
                        raise Stop("a string is too large")
            if type(a) is int and type(b) is int and a.bit_length() + b.bit_length() > 200_000:
                raise Stop("a number is too large")
        elif sign == "**" and type(a) is int and type(b) is int:
            if b > 0 and a.bit_length() * b > 200_000:
                raise Stop("a number is too large")
        elif sign == "<<" and type(b) is int and b > 100_000:
            raise Stop("a number is too large")
        elif sign == "+" and type(a) is type(b) and type(a) in (str, bytes):
            if len(a) + len(b) > LIMITS["text"]:
                raise Stop("a string is too large")

    def binary(self, sign, a, b, inplace=False):
        apply, name = BINARY[sign]
        kinds = type(a), type(b)
        if sign == "%" and kinds[0] in (str, bytes):
            own = self.lookup(b.cls, "__rmod__")[1] if kinds[1] is Inst else None
            if type(own) is not Cls or native(kinds[0]) not in self.mro(b.cls):
                return self.percent(a, b)
        if kinds[0] in PLAIN and kinds[1] in PLAIN and not (sign == "|" and None in (a, b)):
            self.guard(sign, a, b)
            return self.host_operation(apply, a, b)
        if Inst in kinds:
            return self.instance_operation(sign, name, a, b, inplace)
        if Out in kinds:
            return self.undecided_operation(sign, a, b)
        if Host in kinds and all(k is Host or k in PLAIN for k in kinds):
            raw = [x.value if type(x) is Host else x for x in (a, b)]
            return self.host_operation(apply, *raw)
        if inplace and kinds[0] is Lst and sign == "+":
            self.extend(a, b)
            return a
        if kinds[0] is kinds[1] and kinds[0] in (Lst, Tup) and sign == "+":
            if kinds[0] is Tup:
                return Tup((*a.items, *b.items))
            return Lst(a.items if a.open else a.items + b.items, a.open or b.open)
        if sign == "*" and {Lst, Tup} & set(kinds) and {int, bool} & set(kinds):
            row, count = (a, b) if kinds[0] in (Lst, Tup) else (b, a)
            if len(row.items) * max(count, 0) > LIMITS["items"]:
                raise Stop("a list is too large")
            if type(row) is Tup:
                return Tup(row.items * count)
            if inplace:
                row.items *= count
                return row
            return Lst(row.items * count, row.open)
        tables = self.table(a), self.table(b)
        if sign == "|" and None not in tables:
            self.since("dict.__or__", TypeError) or self.fail(TypeError, "unsupported operands")
            target = tables[0] if inplace and type(a) is Dct else Dct()
            for table in tables:
                self.merge(target, table)
            return target
        groups = self.group(a), self.group(b)
        if sign in ("|", "&", "-", "^") and None not in groups:
            return self.set_operation(sign, *groups, inplace and type(a) is St)
        if sign == "|" and all(self.is_type_form(x) for x in (a, b)):
            if not self.since("type.__or__", TypeError):
                self.fail(TypeError, "unsupported operand type(s) for |")
            return Generic("union", (a, b))
        if Buf in kinds and sign == "+":
            joined = Buf(bytes(a.data if kinds[0] is Buf else a))
            joined.data += bytes(b.data if kinds[1] is Buf else b)
            if inplace and kinds[0] is Buf:
                a.data[:] = joined.data
                return a
            return joined
        return self.unsupported(sign, apply, a, b)

    def unsupported(self, sign, apply, a, b):
        """The TypeError text comes from empty stand-ins of the same kinds."""
        shown = [class_of(x) for x in (a, b)]
        samples = []
        for value in (a, b):
            if type(value) in PLAIN:
                samples.append(value)
            elif type(value) in SAMPLES:
                samples.append(SAMPLES[type(value)])
            elif type(value) is St:
                samples.append(frozenset() if value.frozen else set())
        if len(samples) == 2:
            try:
                apply(*samples)
            except TypeError as error:
                self.fail(TypeError, str(error))
            raise Stop(f"{sign} is not modeled for {shown[0].name} and {shown[1].name}")
        names = " and ".join(f"'{c.name if c else 'object'}'" for c in shown)
        return self.fail(TypeError, f"unsupported operand type(s) for {sign}: {names}")

    def is_type_form(self, value):
        if value is None or type(value) in (Cls, Native, Generic):
            return True
        return type(value) is Out and value.label.startswith("typing.")

    def undecided_operation(self, sign, a, b):
        if sign == "|" and any(type(x) is Out and x.path == "os.environ" for x in (a, b)):
            self.needs_release(9, "the union with os.environ")
        kinds = class_of(a), class_of(b)
        kind = None
        if kinds[0] is kinds[1] and type(kinds[0]) is Native and sign != "/":
            kind = kinds[0].host if kinds[0].host in (str, int, float, bytes, list) else None
        return self.opaque("arithmetic", a, b, kind=kind)

    def instance_operation(self, sign, name, a, b, inplace):
        if inplace:
            custom = self.special(a, f"__i{name}__")
            if custom is not MISSING:
                answer = self.call(custom, [b], {})
                if answer is not NotImplemented:
                    return answer
        order = [(a, f"__{name}__", b), (b, f"__r{name}__", a)]
        first, second = class_of(a), class_of(b)
        if first is not second and type(second) is Cls and first in second.mro:
            if self.lookup(second, order[1][1])[0] is not self.lookup(first, order[1][1])[0]:
                order.reverse()
        for value, method, other in order:
            custom = self.special(value, method)
            if custom is not MISSING and custom is not None:
                answer = self.call(custom, [other], {})
                if answer is not NotImplemented:
                    return answer
        flags = self.flag_operation(sign, a, b)
        if flags is not MISSING:
            return flags
        parts = self.core(a), self.core(b)
        if parts[0] is not a or parts[1] is not b:
            if type(parts[0]) is not Inst and type(parts[1]) is not Inst:
                return self.binary(sign, *parts, inplace)
        if Out in (type(a), type(b)) or any(type(x) is Inst and self.vague(x.cls) for x in (a, b)):
            return self.opaque("arithmetic")
        shown = " and ".join(f"'{c.name if c else 'object'}'" for c in (first, second))
        return self.fail(TypeError, f"unsupported operand type(s) for {sign}: {shown}")

    def unary(self, sign, value):
        if sign == "not":
            return not self.truth(value)
        name, apply = {
            "-": ("__neg__", operator.neg),
            "+": ("__pos__", operator.pos),
            "~": ("__invert__", operator.invert),
        }[sign]
        custom = self.special(value, name)
        if custom is not MISSING:
            return self.call(custom, [], {})
        if sign == "~" and type(value) is Inst and self.is_flag(value.cls):
            return self.flag_inverse(value)
        value = self.core(value)
        if type(value) is Out:
            return self.opaque("arithmetic", value, kind=value.type)
        if type(value) in PLAIN or type(value) is Host:
            return self.host_operation(apply, value.value if type(value) is Host else value)
        return self.fail(TypeError, f"bad operand type for unary {sign}")

    def set_operation(self, sign, a, b, inplace):
        if a.open or b.open:
            result = St(a.frozen)
            result.open = True
        else:
            keys = BINARY[sign][0](a.data.keys(), b.data.keys())
            result = St(a.frozen)
            for table in (a.data, b.data):
                result.data.update((k, v) for k, v in table.items() if k in keys)
        if inplace and not a.frozen:
            a.data, a.open = result.data, result.open
            return a
        return result

    def merge(self, target, table):
        if table.open:
            for key, (name, _) in list(target.data.items()):
                target.data[key] = (name, self.outcome("a value that may be replaced"))
            target.open = True
        for key, (name, value) in table.data.items():
            old = target.data.get(key)
            target.data[key] = (old[0] if old else name, value)

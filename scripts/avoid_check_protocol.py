"""Truth, comparison, containers, iteration and text of the abstract run."""

import contextlib
import decimal
import re
import types

from scripts.avoid_check_object import REGISTRY, SLOT
from scripts.avoid_check_optional import later
from scripts.avoid_check_values import (
    CLASSES,
    END,
    MISSING,
    Bound,
    Class,
    Descriptor,
    Function,
    Generator,
    Group,
    Instance,
    Iterator,
    Key,
    Listing,
    Method,
    Module,
    Native,
    Outer,
    Raised,
    Stop,
    Super,
    Table,
    Thing,
    Unknown,
    bare,
    captured,
    contents,
    plain,
)

ERRORS = (
    TypeError,
    ValueError,
    ArithmeticError,
    LookupError,
    AttributeError,
    decimal.DecimalException,
)
KINDS = {
    "str": str,
    "int": int,
    "float": float,
    "bool": bool,
    "bytes": bytes,
    "tuple": tuple,
    "list": list,
    "dict": dict,
    "set": set,
    "complex": complex,
    "exception": BaseException,
    "iterator": types.GeneratorType,
    "function": types.FunctionType,
}
NUMBERS = ("int", "float", "bool", "number")


def concrete(value):
    """The complete Python value, or MISSING."""
    if type(value) is tuple:
        parts = [concrete(v) for v in value]
        return MISSING if any(p is MISSING for p in parts) else tuple(parts)
    if plain(value):
        return value
    if isinstance(value, (Listing, Group)) and value.items is not None:
        parts = [concrete(bare(v)) for v in value.items]
        if any(p is MISSING for p in parts):
            return MISSING
        return CLASSES[value.kind](parts)
    if (
        isinstance(value, Table)
        and value.items is not None
        and value.kind in ("dict", "OrderedDict")
    ):
        parts = {}
        for k, v in value.items.items():
            k, v = concrete(bare(k)), concrete(v)
            if k is MISSING or v is MISSING:
                return MISSING
            parts[k] = v
        return CLASSES[value.kind](parts)
    if isinstance(value, Native) and value.kind == "slice" and value.data["parts"] is not None:
        return slice(*value.data["parts"])
    return MISSING


def abstract(value, site=None):
    """The value of the machine for a complete Python value."""
    if type(value) is tuple:
        return tuple(abstract(v, site) for v in value)
    if plain(value):
        return value
    if isinstance(value, list):
        return Listing([abstract(v, site) for v in value], site=site)
    if isinstance(value, dict):
        return Table({k: abstract(v, site) for k, v in value.items()}, site=site)
    if isinstance(value, (set, frozenset)):
        items = sorted(value, key=repr)
        return Group(items, site=site, frozen=isinstance(value, frozenset))
    return Unknown(
        type(value).__name__ if type(value).__name__ in KINDS else None, "library result"
    )


class Protocols:
    def small(self, value):
        """Bound the size of a computed value."""
        if isinstance(value, (str, bytes)) and len(value) > self.limits["text"]:
            raise Stop("text limit")
        if isinstance(value, int) and value.bit_length() > 20_000:
            raise Stop("number limit")
        return value

    def native(self, fn, *args, **named):
        """Run a pure rule of Python on complete values."""
        cheap = getattr(fn, "__module__", "") == "_operator" and all(
            type(v) in (int, float, bool) for v in args
        )
        for v in [*args, *named.values()]:
            if type(v) is int and abs(v) > 10**7 and fn not in SAFE and not cheap:
                return Unknown(why="large number")
        owners = [*args, getattr(fn, "__self__", None)]
        if any(type(v) is decimal.Decimal for v in owners) and self.consult("decimal.Decimal"):
            self.hazard("decimal")
            return self.calm_value(None, "decimal")
        try:
            found = fn(*args, **named)
        except ERRORS as error:
            kind = type(error)
            if kind is LookupError:
                self.outlet("codecs")  # every registered search function was asked
            raise self.error(kind, *[a if plain(a) else str(a) for a in error.args]) from None
        except (RecursionError, MemoryError, ImportError, NotImplementedError) as error:
            raise Stop(f"library rule failed: {type(error).__name__}") from None
        return self.small(abstract(found, self.site))

    def by_name(self, *names):
        """An arbitrary captured object may run its own definition of these names."""
        for module in self.modules.values():
            for name in names:
                self.touch_names(module, name)
        for cls in self.classes.values():
            for name in names:
                if name in cls.names or self.changed_name(cls.node, name) is not None:
                    raise Stop(f"{name} of an undecided captured object")

    def touch_names(self, module, name):
        if name in module.names and captured(module.names[name]):
            raise Stop(f"{name} of an undecided captured object")

    # Truth ----------------------------------------------------------------------------------

    def truth(self, v, fork=True):
        """Truth value. Without `fork` an undecided condition is returned as it is."""
        if isinstance(v, Unknown):
            return self.fork(v, fork)
        if isinstance(v, tuple):
            return bool(v)
        if v is NotImplemented:
            self.hazard("truth value of NotImplemented")
            return True
        if plain(v):
            return bool(v)
        if isinstance(v, (Listing, Table, Group)):
            if v.items is None:
                return self.fork(Unknown("bool", "undecided contents"), fork)
            return bool(v.items)
        if isinstance(v, Instance):
            found = yield from self.call_special(v, "__bool__", [])
            if found is MISSING:
                found = yield from self.length_of(v)
            elif isinstance(found, Unknown):
                if found.kind != "bool":
                    self.hazard("truth")
            elif not isinstance(found, bool):
                raise self.error(TypeError, "__bool__ should return bool")
            if found is not MISSING:
                return (yield from self.truth(found, fork))
            if v.payload is not MISSING:
                return (yield from self.truth(v.payload, fork))
            if isinstance(v.cls, Outer) and v.cls.real is MISSING:
                return self.fork(Unknown("bool", "outside object"), fork)
            return True
        if isinstance(v, Outer) and v.real is MISSING:
            return self.fork(Unknown("bool", v.name), fork)
        if isinstance(v, Native):
            verdict = self.native_truth(v)
            if verdict is None:
                return self.fork(Unknown("bool", v.kind), fork)
            return verdict
        return True

    def fork(self, v, fork=True):
        """Choose the truth of an undecided value, and keep the choice."""
        if v in self.facts:
            return self.facts[v]
        if v.wild > 1 and v.kind is None:
            self.by_name("__bool__", "__len__")
        if v.kind in ("function", "exception"):
            return True
        if not fork:
            if v.kind == "bool":
                return v
            found = self.nones.get(("truth", v))
            if found is None:
                found = self.nones["truth", v] = Unknown("bool", v.why)
            return found
        inner = self.nones.get(("truth", v))
        if inner is not None and inner in self.facts:
            return self.facts[inner]
        verdict = not self.choose(2, v.why)
        self.facts[v] = verdict
        for known in (inner, self.opposite.get(v)):
            if known is not None:
                self.facts[known] = verdict if known is inner else not verdict
        return verdict

    # Identity and equality ------------------------------------------------------------------

    def same(self, a, b):
        if isinstance(a, Thing) and a is b:
            return True
        singles = (None, True, False, ..., NotImplemented)
        for x, y in ((a, b), (b, a)):
            if any(x is s for s in singles):
                if isinstance(y, Unknown):
                    if x is None and y.kind is not None:
                        return False
                    if y.kind not in (None, "bool"):
                        return False
                    found = self.nones.get((repr(x), y))
                    if found is None:
                        found = self.nones[repr(x), y] = Unknown("bool", f"{y.why} is {x}")
                    return found
                return x is y
        if isinstance(a, Unknown) or isinstance(b, Unknown):
            for x, y in ((a, b), (b, a)):
                if captured(x) and isinstance(y, Unknown) and not y.wild:
                    return False
            return Unknown("bool", "identity")
        if isinstance(a, Thing) or isinstance(b, Thing):
            if isinstance(a, Outer) and isinstance(b, Outer):
                if MISSING in (a.real, b.real) or later(a.real) is later(b.real):
                    return Unknown("bool", "identity of outside objects")
            if isinstance(a, Method) and isinstance(b, Method):
                return False
            return False
        if type(a) is type(b) and a == b:
            return True if isinstance(a, int) and -5 <= a <= 256 else Unknown("bool", "identity")
        return False

    def identical(self, a, b):
        verdict = self.same(a, b)
        return self.fork(verdict) if isinstance(verdict, Unknown) else verdict

    def refines(self, b, a):
        """The class of b is a proper subclass of the class of a. Its methods then run first."""
        if not isinstance(b, Instance) or not isinstance(b.cls, Class):
            return False
        if isinstance(a, Instance):
            return a.cls in b.cls.order[1:]
        real = None if isinstance(a, (Unknown, Native, Outer, Class)) else self.python_class(a)
        return real is not None and self.outer_of(real) in b.cls.order

    def turns(self, a, b):
        """Both operands in the order in which a comparison asks them."""
        return ((b, a), (a, b)) if self.refines(b, a) else ((a, b), (b, a))

    def equal(self, a, b, asked=False):
        """The == operator. An undecided result is an undecided bool."""
        if isinstance(a, Unknown) or isinstance(b, Unknown):
            return (yield from self.equal_undecided(a, b))
        if plain(a) and plain(b):
            return bool(a == b)
        if isinstance(a, tuple) and isinstance(b, tuple):
            return (yield from self.equal_items(list(a), list(b)))
        if isinstance(a, Listing) and isinstance(b, Listing) and a.kind == b.kind:
            if a is b:
                return True
            if a.items is None or b.items is None:
                return Unknown("bool", "undecided contents")
            return (yield from self.equal_items(a.items, b.items))
        if isinstance(a, Table) and isinstance(b, Table):
            return (yield from self.equal_tables(a, b))
        if isinstance(a, Group) and isinstance(b, Group):
            if a.items is None or b.items is None:
                return Unknown("bool", "undecided contents")
            return a.items.keys() == b.items.keys()
        for x, y in self.turns(a, b):
            found = MISSING if asked else (yield from self.call_special(x, "__eq__", [y]))
            if found is not MISSING and found is not NotImplemented:
                return found
            if isinstance(x, Instance):
                special = yield from self.equal_record(x, y)
                if special is not MISSING:
                    return special
        if isinstance(a, Native) or isinstance(b, Native):
            return self.equal_native(a, b)
        if isinstance(a, Method) and isinstance(b, Method):
            return a.receiver is b.receiver and a.function is b.function
        if isinstance(a, Outer) and isinstance(b, Outer) and MISSING in (a.real, b.real):
            return True if a is b else Unknown("bool", "outside objects")
        for x in (a, b):
            if isinstance(x, Outer) and x.real is MISSING:
                return Unknown("bool", "outside object")
        return a is b

    def equal_undecided(self, a, b):
        if a is b and a.kind != "float" and a.kind is not None:
            return True
        for x, y in ((a, b), (b, a)):
            if isinstance(x, Instance):
                yield from self.call_special(x, "__eq__", [y])
            elif isinstance(x, Unknown) and x.wild > 1 and x.kind is None:
                self.by_name("__eq__")
        for x, y in ((a, b), (b, a)):
            if x is None and y.kind is not None:
                return False
            if isinstance(x, Unknown) and x.kind is not None and not isinstance(y, Unknown):
                if plain(y) and not self.comparable(x.kind, y):
                    return False
        return Unknown("bool", "comparison")

    def comparable(self, kind, value):
        if kind in NUMBERS:
            return isinstance(value, (int, float, complex, decimal.Decimal))
        return kind not in KINDS or isinstance(value, KINDS[kind])

    def equal_items(self, left, right):
        if len(left) != len(right):
            return False
        vague = None
        for x, y in zip(left, right, strict=True):
            if self.same_item(x, y):
                continue
            if x != x and isinstance(x, float) and isinstance(y, float):
                vague = Unknown("bool", "not a number")
                continue
            verdict = yield from self.truth((yield from self.equal(x, y)), fork=False)
            if verdict is False:
                return False
            if verdict is not True:
                vague = verdict
        return vague or True

    def same_item(self, x, y):
        """Containers do not compare an object with itself."""
        return isinstance(x, Thing) and x is y and not isinstance(x, Unknown)

    def equal_fields(self, left, right):
        """Data classes compared tuples up to 3.12. Since then they compare each field."""
        own = [
            x
            for x, y in zip(left, right, strict=True)
            if x != x or self.same_item(x, y) and self.compares(x)
        ]
        if not own or self.choose(2, "release"):
            return (yield from self.equal_items(left, right))
        verdict = True
        for x, y in zip(left, right, strict=True):
            verdict = yield from self.truth((yield from self.equal(x, y)), fork=False)
            if verdict is False:
                return False
            if verdict is not True:
                return Unknown("bool", "comparison")
        return verdict

    def compares(self, x):
        """The object has its own equality."""
        cls = x.cls if isinstance(x, Instance) else x.meta if isinstance(x, Class) else None
        found = self.find(cls, "__eq__") if isinstance(cls, Class) else None
        return found is not None and found[0] is not SLOT

    def equal_tables(self, a, b):
        if a is b:
            return True
        if a.items is None or b.items is None:
            return Unknown("bool", "undecided contents")
        if a.items.keys() != b.items.keys():
            return False
        keys = list(a.items)
        if a.kind == b.kind == "OrderedDict" and keys != list(b.items):
            return False
        return (yield from self.equal_items([a.items[k] for k in keys], [b.items[k] for k in keys]))

    def equal_record(self, a, b):
        """Generated and inherited equality of an object."""
        if a is b:
            return True
        cls = a.cls
        if isinstance(cls, Class) and cls.record is not None and cls.record.get("eq"):
            if isinstance(b, Instance) and b.cls is cls:
                names = [f["name"] for f in cls.record["fields"] if f.get("compare", True)]
                left = [a.attrs.get(n, MISSING) for n in names]
                right = [b.attrs.get(n, MISSING) for n in names]
                if MISSING in left or MISSING in right:
                    raise Stop("comparison of an unfinished object")
                return (yield from self.equal_fields(left, right))
            return MISSING if isinstance(b, Instance) else False
        if a.payload is not MISSING:
            other = b.payload if isinstance(b, Instance) else b
            return (yield from self.equal(a.payload, other)) if other is not MISSING else False
        return MISSING

    def unequal(self, a, b):
        """The != operator. Without an own method it negates the equality of the same side."""
        for x, y in self.turns(a, b):
            if isinstance(x, (Instance, Class)):
                found = yield from self.call_special(x, "__ne__", [y])
                if found is not MISSING and found is not NotImplemented:
                    return found
                if found is MISSING:
                    found = yield from self.call_special(x, "__eq__", [y])
                    if found is not MISSING and found is not NotImplemented:
                        verdict = yield from self.truth(found, fork=False)
                        return (
                            self.negation(verdict) if isinstance(verdict, Unknown) else not verdict
                        )
        return (yield from self.denied((yield from self.equal(a, b, asked=True))))

    def denied(self, value):
        verdict = yield from self.truth(value, fork=False)
        return self.negation(verdict) if isinstance(verdict, Unknown) else not verdict

    def order(self, name, mirrored, fn, a, b):
        if plain(a) and plain(b):
            return self.native(fn, a, b)
        for x, y in self.turns(a, b):
            if isinstance(x, (Instance, Class)):
                special = name if x is a else mirrored
                found = yield from self.call_special(x, special, [y])
                if found is not MISSING and found is not NotImplemented:
                    return found
        pair = [
            v.payload if isinstance(v, Instance) and v.payload is not MISSING else v for v in (a, b)
        ]
        if pair != [a, b]:
            return (yield from self.order(name, mirrored, fn, *pair))
        if isinstance(a, Unknown) or isinstance(b, Unknown):
            for v in (a, b):
                if isinstance(v, Unknown) and v.wild > 1 and v.kind is None:
                    self.by_name(name, mirrored)
            if not all(isinstance(v, Unknown) and v.kind in NUMBERS or plain(v) for v in (a, b)):
                self.hazard("comparison")
            return Unknown("bool", "comparison")
        if isinstance(a, (tuple, Listing)) and type(a) is type(b):
            left, right = (v if isinstance(v, tuple) else v.items for v in (a, b))
            if left is None or right is None:
                return Unknown("bool", "undecided contents")
            for x, y in zip(left, right, strict=False):
                if self.same_item(x, y):
                    continue
                verdict = yield from self.truth((yield from self.equal(x, y)), fork=False)
                if isinstance(verdict, Unknown) or x != x:
                    return Unknown("bool", "comparison")
                if not verdict:
                    return (yield from self.order(name, mirrored, fn, x, y))
            return self.native(fn, len(left), len(right))
        if isinstance(a, Group) and isinstance(b, Group):
            if a.items is None or b.items is None:
                return Unknown("bool", "undecided contents")
            return self.native(fn, a.items.keys(), b.items.keys())
        if isinstance(a, Native) or isinstance(b, Native):
            return self.order_native(fn, a, b)
        records = [
            v.cls.record for v in (a, b) if isinstance(v, Instance) and isinstance(v.cls, Class)
        ]
        if len(records) == 2 and all(r and r.get("order") for r in records) and a.cls is b.cls:
            names = [f["name"] for f in a.cls.record["fields"] if f.get("compare", True)]
            pair = [tuple(v.attrs[n] for n in names) for v in (a, b)]
            return (yield from self.order(name, mirrored, fn, *pair))
        if any(isinstance(v, Outer) and v.real is MISSING for v in (a, b)):
            self.hazard("comparison")
            return Unknown("bool", "comparison")
        raise self.error(TypeError, "comparison is not supported")

    # Operators ------------------------------------------------------------------------------

    def combine(self, name, fn, a, b, inplace=False):
        if plain(a) and plain(b) and not isinstance(a, str) | (name != "mod"):
            return self.native(fn, a, b)
        if isinstance(a, str) and name == "mod":
            return (yield from self.percent(a, b))
        if plain(a) and plain(b):
            return self.arithmetic(name, fn, a, b)
        steps = [(a, f"__i{name}__", b)] if inplace else []
        back = (b, f"__r{name}__", a)
        steps += [back, (a, f"__{name}__", b)] if self.refines(b, a) else [(a, f"__{name}__", b)]
        if back not in steps and not (isinstance(b, Instance) and self.same_class(a, b)):
            steps.append(back)
        for x, special, y in steps:
            found = yield from self.call_special(x, special, [y])
            if found is not MISSING and found is not NotImplemented:
                return found
        payloads = [
            v.payload if isinstance(v, Instance) and v.payload is not MISSING else v for v in (a, b)
        ]
        if payloads != [a, b]:
            return (yield from self.combine(name, fn, *payloads, inplace))
        if isinstance(a, (Listing, tuple)) or isinstance(b, (Listing, tuple)):
            found = yield from self.combine_items(name, a, b, inplace)
            if found is not MISSING:
                return found
        if isinstance(a, (Group, Table)) and isinstance(b, (Group, Table)):
            return (yield from self.combine_tables(name, a, b, inplace))
        for v in (a, b):
            if isinstance(v, Unknown):
                return self.combine_undecided(name, a, b)
        for v in (a, b):
            if isinstance(v, (Native, Class, Outer)):
                return self.combine_native(name, fn, a, b)
        raise self.error(TypeError, f"unsupported operand for {name}")

    def same_class(self, a, b):
        return isinstance(a, Instance) and a.cls is b.cls

    def arithmetic(self, name, fn, a, b):
        if name in ("pow", "lshift") and isinstance(a, int) and isinstance(b, int):
            if b > 4_000 or a.bit_length() * max(b, 1) > 20_000 and name == "pow":
                raise Stop("number limit")
        if name == "mul":
            for x, y in ((a, b), (b, a)):
                if isinstance(x, (str, bytes, tuple)) and isinstance(y, int):
                    if len(x) * max(y, 0) > self.limits["text"]:
                        raise Stop("text limit")
        return self.native(fn, a, b)

    def combine_items(self, name, a, b, inplace):
        if name == "add":
            if inplace and isinstance(a, Listing):
                yield from self.extend(a, b)
                return a
            if isinstance(a, tuple) and isinstance(b, tuple):
                return a + b
            if isinstance(a, Listing) and isinstance(b, Listing):
                known = a.items is not None and b.items is not None
                found = Listing(
                    [*a.items, *b.items] if known else None, site=self.where, kind=a.kind
                )
                found.wild = max(a.wild, b.wild) if known else self.wildness([a, b])
                return found
        if name == "mul":
            for x, y in ((a, b), (b, a)):
                if isinstance(x, (Listing, tuple)) and isinstance(y, (int, Unknown)):
                    items = x if isinstance(x, tuple) else x.items
                    if isinstance(y, Unknown) or items is None:
                        found = Listing(None, site=self.where)
                        found.wild = self.wildness([x])
                        return (
                            found
                            if isinstance(x, Listing)
                            else Unknown("tuple", "repeated", found.wild)
                        )
                    if len(items) * max(y, 0) > self.limits["items"]:
                        raise Stop("item limit")
                    return x * y if isinstance(x, tuple) else Listing(items * y, site=self.where)
        return MISSING

    def combine_tables(self, name, a, b, inplace):
        if isinstance(a, Table) and isinstance(b, Table) and name == "or":
            self.available("dict |", TypeError)
            found = (
                a if inplace else Table(a.items, site=self.where, kind=a.kind, factory=a.factory)
            )
            found.wild = max(a.wild, b.wild)
            yield from self.merge(found, b)
            return found
        if isinstance(a, Group) and isinstance(b, Group) and name in ("or", "and", "sub", "xor"):
            if a.items is None or b.items is None:
                items = None
            elif name == "or":
                items = [*a.items, *b.items]
            elif name == "and":
                items = [k for k in a.items if k in b.items]
            else:
                items = [k for k in a.items if k not in b.items]
                if name == "xor":
                    items += [k for k in b.items if k not in a.items]
            if inplace and not a.frozen:
                self.mutate(a)
                a.items = None if items is None else dict.fromkeys(items)
                a.wild = max(a.wild, b.wild) if items is not None else self.wildness([a, b])
                return a
            found = Group(items, site=self.where, frozen=a.frozen)
            found.wild = max(a.wild, b.wild) if items is not None else self.wildness([a, b])
            return found
        raise self.error(TypeError, f"unsupported operand for {name}")

    def combine_undecided(self, name, a, b):
        kinds = [v.kind if isinstance(v, Unknown) else type(v).__name__ for v in (a, b)]
        level = self.wildness([a, b])
        if any(isinstance(v, Unknown) and v.kind is None and v.wild > 1 for v in (a, b)):
            self.by_name(f"__{name}__", f"__r{name}__")
        if all(k in NUMBERS for k in kinds):
            if name in ("truediv", "floordiv", "mod", "pow", "lshift", "rshift"):
                self.hazard("arithmetic")
            whole = all(k in ("int", "bool") for k in kinds) and name != "truediv"
            return Unknown(
                "int" if whole and name != "pow" else "float" if "float" in kinds else None, name
            )
        if name == "add" and "str" in kinds or name == "mod" and kinds[0] == "str":
            if kinds[0] != kinds[1]:
                self.hazard("text operation")
            return Unknown("str", "text")
        self.hazard("operator")
        if not all(k in KINDS or k in NUMBERS for k in kinds):
            self.opaque("operator")
        return Unknown(why=f"result of {name}", wild=min(level, 2))

    def sign(self, name, fn, value):
        if plain(value):
            return self.native(fn, value)
        found = yield from self.call_special(value, name, [])
        if found is not MISSING:
            return found
        if isinstance(value, Instance) and value.payload is not MISSING:
            return (yield from self.sign(name, fn, value.payload))
        if isinstance(value, Unknown):
            if value.kind in NUMBERS:
                return Unknown("int" if value.kind == "bool" else value.kind, name)
            self.hazard("operator")
            return Unknown(why=name, wild=value.wild)
        raise self.error(TypeError, f"bad operand type for {name}")

    # Containers -----------------------------------------------------------------------------

    def compare_keys(self, table, v):
        """An own __eq__ may be asked for every key, because the hashes are not known."""
        if isinstance(v, Instance) and self.redefines(v, "__eq__"):
            for k in list(table.items or ()):
                if bare(k) is not v:
                    yield from self.equal(v, bare(k))

    def key(self, v):
        """A dictionary key, or MISSING for an undecided one."""
        if isinstance(v, Unknown):
            return MISSING
        if plain(v):
            try:
                hash(v)
            except TypeError:
                raise self.error(TypeError, "unhashable type") from None
            return v
        if isinstance(v, tuple):
            parts = []
            for x in v:
                parts.append((yield from self.key(x)))
            if any(p is MISSING for p in parts):
                return MISSING
            return Key(v, tuple(parts)) if any(isinstance(p, Key) for p in parts) else v
        if isinstance(v, (Listing, Table)) or isinstance(v, Group) and not v.frozen:
            raise self.error(TypeError, "unhashable type")
        if isinstance(v, Native) and v.kind == "slice":
            self.hazard("hash of a slice")
        if isinstance(v, Group):
            return MISSING if v.items is None else Key(v, ("frozenset", frozenset(v.items)))
        if isinstance(v, Instance) and isinstance(v.cls, Class):
            found = self.find(v.cls, "__hash__")
            if found is not None and found[0] is None:
                raise self.error(TypeError, "unhashable type")
            record = v.cls.record
            if record is not None and record.get("eq") and (found is None or found[0] is SLOT):
                if not (record.get("frozen") or record.get("unsafe_hash") or record.get("tuple")):
                    raise self.error(TypeError, "unhashable type")
                parts = yield from self.key(tuple(v.attrs[f["name"]] for f in record["fields"]))
                return MISSING if parts is MISSING else Key(v, (v.cls, parts))
            if found is not None and found[0] is SLOT:
                return v if v.payload is MISSING else Key(v, v.payload)
            code = yield from self.call_special(v, "__hash__", [])
            if not isinstance(code, int):
                return MISSING
            for known in self.hashed.setdefault((v.cls, code), []):
                verdict = yield from self.truth((yield from self.equal(known, v)))
                if verdict:
                    return Key(v, ("hash", code, known.born))
            self.hashed[v.cls, code].append(v)
            return Key(v, ("hash", code, v.born))
        return v

    def fetch(self, t, v):
        """The value under a key, MISSING, or an undecided value with `maybe` set."""
        k = yield from self.key(v)
        self.guess = t.items is None or k is MISSING and bool(t.items)
        if t.items is None:
            found = Unknown(why="undecided entry", wild=t.wild)
            found.maybe = True
            return found
        if k is not MISSING:
            return t.items.get(k, MISSING)
        if not t.items:
            return MISSING
        values = list(t.items.values())
        if len(values) <= self.limits["samples"]:
            return [*values, MISSING][self.choose(len(values) + 1, "undecided key")]
        found = Unknown(why="undecided key", wild=self.wildness(values))
        found.maybe = True
        return found

    def put(self, t, v, value):
        k = yield from self.key(v)
        self.mutate(t)
        if t.held is None or k is MISSING:
            self.blur(t, [value, v])
        else:
            if len(t.held) >= self.limits["items"]:
                raise Stop("item limit")
            t.held[k] = value
        if t in self.exposed_things:
            self.expose(value)

    def blur(self, thing, values):
        """The contents become undecided, but these values and the present ones may be there."""
        known = thing.held is not None or thing.more is not None
        thing.wild = max(self.wildness([thing]), self.wildness(values))
        thing.more = [*contents(thing), *values] if known else None
        thing.items = None

    def add_member(self, group, v):
        k = yield from self.key(v)
        self.mutate(group)
        if group.held is None or k is MISSING:
            self.blur(group, [v])
        else:
            group.held.setdefault(k)

    def append(self, listing, value, at=None):
        self.mutate(listing)
        held = listing.held
        if held is None:
            self.blur(listing, [value])
        else:
            if len(held) >= self.limits["items"]:
                raise Stop("item limit")
            held.insert(len(held) if at is None else at, value)
            if listing.limit is not None and len(held) > listing.limit:
                del held[0 if at is None else -1]
        if listing in self.exposed_things:
            self.expose(value)

    def extend(self, listing, value):
        more = yield from self.unpack(value, hint=True)
        if more is None:
            self.mutate(listing)
            self.blur(listing, [value])
            return
        for v in more:
            self.append(listing, v)

    def merge(self, t, other):
        """dict.update."""
        pairs = yield from self.pairs(other)
        if pairs is None:
            self.mutate(t)
            t.wild = max(self.wildness([t]), self.wildness([other]))
            t.items = None
            return
        for k, v in pairs:
            yield from self.put(t, k, v)

    def pairs(self, value):
        """Items of a mapping or of a list of pairs. None when they are undecided."""
        if isinstance(value, Instance) and isinstance(value.payload, Table):
            if self.find(value.cls, "keys")[0] is SLOT:
                value = value.payload
        if isinstance(value, Table):
            if value.items is None:
                return None
            return [(bare(k), v) for k, v in value.items.items()]
        if isinstance(value, Unknown):
            self.hazard("mapping")
            return None
        if isinstance(value, Native):
            return self.native_pairs(value)
        if isinstance(value, Instance) and self.find(value.cls, "keys") is not None:
            keys = yield from self.call((yield from self.attribute(value, "keys")), [])
            found = []
            for k in (yield from self.unpack(keys)) or ():
                found.append((k, (yield from self.item(value, k))))
            return found
        found = []
        items = yield from self.unpack(value)
        if items is None:
            return None
        for pair in items:
            both = yield from self.unpack(pair)
            if both is None:
                return None
            if len(both) != 2:
                raise self.error(
                    ValueError, "dictionary update sequence element has a wrong length"
                )
            found.append(tuple(both))
        return found

    def item(self, obj, index):
        """obj[index]"""
        if isinstance(obj, Table):
            found = yield from self.fetch(obj, index)
            if found is MISSING:
                if obj.factory is not None:
                    value = yield from self.call(obj.factory, [])
                    yield from self.put(obj, index, value)
                    return value
                if obj.kind == "Counter":
                    return 0
                raise self.missing(KeyError, index)
            if isinstance(found, Unknown) and found.maybe:
                self.hazard("undecided key")
            return found
        if isinstance(obj, (Listing, tuple)):
            return self.position(obj, (yield from self.whole_number(index)))
        if isinstance(obj, Instance):
            found = yield from self.call_special(obj, "__getitem__", [index])
            if found is not MISSING:
                return found
            if obj.payload is not MISSING:
                missing = None
                if isinstance(obj.payload, Table) and isinstance(obj.cls, Class):
                    missing = self.find(obj.cls, "__missing__")
                if missing is not None and missing[0] not in (SLOT, MISSING):
                    value = yield from self.fetch(obj.payload, index)
                    if value is MISSING:
                        return (yield from self.call_special(obj, "__missing__", [index]))
                return (yield from self.item(obj.payload, index))
            if isinstance(obj.cls, Outer) and obj.cls.real is MISSING or obj.open:
                return self.outside("subscript", [obj, index], {})
            raise self.error(TypeError, "object is not subscriptable")
        if isinstance(obj, Class):
            return (yield from self.class_item(obj, index))
        if isinstance(obj, Unknown):
            if obj.wild > 1 and obj.kind is None:
                self.by_name("__getitem__")
            if obj.kind in ("str", "bytes"):
                self.hazard("subscript")
                return Unknown(
                    obj.kind if not isinstance(index, int) or obj.kind == "str" else "int", "part"
                )
            if self.wildness([index]):
                return self.outside("subscript", [index], {})
            self.hazard("subscript")
            if obj.kind is None and not obj.calm:
                self.opaque("subscript", [index])
            found = Unknown(why=f"{obj.why}[]", wild=obj.wild)
            found.calm = obj.calm
            return self.carry(found, [obj])
        if isinstance(obj, (Native, Outer)):
            return (yield from self.native_item(obj, index))
        if plain(obj):
            whole = concrete((yield from self.whole_number(index)))
            if whole is not MISSING:
                return self.native(lambda o, i: o[i], obj, whole)
            if isinstance(index, (Unknown, Native)) and isinstance(obj, (str, bytes, range)):
                self.hazard("subscript")
                return Unknown("str" if isinstance(obj, str) else None, "part")
        raise self.error(TypeError, "object is not subscriptable")

    def whole_number(self, v):
        """The number that __index__ gives for an object. Other values stay as they are."""
        if isinstance(v, Native) and v.kind == "slice" and v.data["parts"] is None:
            parts = []
            for p in v.data.get("bounds") or ():
                parts.append((yield from self.whole_number(p)))
            if all(p is None or type(p) in (int, bool) for p in parts):
                return Native("slice", parts=tuple(parts))
            return v
        if not isinstance(v, Instance):
            return v
        found = yield from self.call_special(v, "__index__", [])
        if found is not MISSING:
            return found
        if isinstance(v.payload, int):
            return v.payload
        raise self.error(TypeError, "object cannot be interpreted as an integer")

    def position(self, obj, index):
        items = obj if isinstance(obj, tuple) else obj.items
        if isinstance(index, Native) and index.kind == "slice":
            part = index.data["parts"]
            if items is None or part is None:
                level = self.wildness([obj])
                if isinstance(obj, tuple):
                    return Unknown("tuple", "part", level)
                found = Listing(None, site=self.where, kind=obj.kind)
                found.wild = level
                return found
            try:
                chosen = items[slice(*part)]
            except (TypeError, ValueError) as error:
                raise self.error(type(error), str(error)) from None
            return (
                chosen
                if isinstance(obj, tuple)
                else Listing(chosen, site=self.where, kind=obj.kind)
            )
        if items is None:
            self.hazard("undecided contents")
            return Unknown(why="undecided member", wild=obj.wild)
        if isinstance(index, Unknown):
            if not items:
                raise self.error(IndexError, "index out of range")
            if len(items) <= self.limits["samples"]:
                pick = self.choose(len(items) + 1, "undecided index")
                if pick < len(items):
                    return items[pick]
                raise self.stated(IndexError, "index out of range")
            self.hazard("undecided index")
            return Unknown(why="undecided index", wild=self.wildness(items))
        if not isinstance(index, int):
            raise self.error(TypeError, "indices must be integers or slices")
        try:
            return items[index]
        except IndexError:
            raise self.error(IndexError, "index out of range") from None

    def set_item(self, obj, index, value):
        if isinstance(obj, Instance):
            found = yield from self.call_special(obj, "__setitem__", [index, value])
            if found is not MISSING:
                return
            if obj.payload is not MISSING:
                yield from self.set_item(obj.payload, index, value)
                return
        if isinstance(obj, Table):
            yield from self.put(obj, index, value)
            return
        if isinstance(obj, Listing):
            yield from self.set_position(obj, index, value)
            return
        if isinstance(obj, Unknown):
            if obj.wild > 1:
                self.by_name("__setitem__")
            self.alter(obj)
            self.outside(f"{obj.why}[]", [index, value], {})
            return
        if isinstance(obj, (Native, Outer)):
            yield from self.set_native_item(obj, index, value)
            return
        raise self.error(TypeError, "object does not support item assignment")

    def set_position(self, obj, index, value):
        index = yield from self.whole_number(index)
        self.mutate(obj)
        if isinstance(index, Native) and index.kind == "slice":
            more = yield from self.unpack(value)
            if more is None or obj.items is None or index.data["parts"] is None:
                obj.wild = max(self.wildness([obj]), self.wildness([value]))
                obj.items = None
                return
            if obj.kind == "deque":
                raise self.error(TypeError, "sequence index must be integer, not 'slice'")
            try:
                obj.items[slice(*index.data["parts"])] = more
            except (TypeError, ValueError) as error:
                raise self.error(type(error), str(error)) from None
            return
        if obj.items is None or isinstance(index, Unknown):
            obj.wild = max(self.wildness([obj]), self.wildness([value]))
            obj.items = None
            return
        try:
            obj.items[index] = value
        except (IndexError, TypeError) as error:
            raise self.error(type(error), str(error)) from None

    def delete_item(self, obj, index):
        if isinstance(obj, Instance):
            found = yield from self.call_special(obj, "__delitem__", [index])
            if found is not MISSING:
                return
            if obj.payload is not MISSING:
                yield from self.delete_item(obj.payload, index)
                return
        if isinstance(obj, Table):
            k = yield from self.key(index)
            self.mutate(obj)
            if obj.items is None or k is MISSING:
                self.hazard("undecided key")
                obj.wild, obj.items = self.wildness([obj]), None
            elif k in obj.items:
                del obj.items[k]
            else:
                raise self.error(KeyError, index)
            return
        if isinstance(obj, Listing):
            index = yield from self.whole_number(index)
            self.mutate(obj)
            if obj.items is None or isinstance(index, Unknown):
                self.hazard("undecided index")
                obj.wild, obj.items = self.wildness([obj]), None
                return
            whole = concrete(index)
            try:
                del obj.items[whole]
            except (IndexError, TypeError) as error:
                raise self.error(type(error), str(error)) from None
            return
        if isinstance(obj, Native) and obj.kind == "module table":
            self.kind_of(obj).drop(self, index)
            return
        if isinstance(obj, (Unknown, Native, Outer)):
            self.outside("deletion", [obj, index], {})
            return
        raise self.error(TypeError, "object doesn't support item deletion")

    def contains(self, obj, v):
        """v in obj"""
        if isinstance(obj, Instance):
            found = yield from self.call_special(obj, "__contains__", [v])
            if found is not MISSING:
                return (yield from self.truth(found, fork=False))
            if obj.payload is not MISSING and not self.redefines(obj, "__iter__", "__getitem__"):
                return (yield from self.contains(obj.payload, v))
        if isinstance(obj, (Table, Group)):
            yield from self.compare_keys(obj, v)
            k = yield from self.key(v)
            if obj.items is None or k is MISSING:
                return Unknown("bool", "membership") if obj.items != {} else False
            return k in obj.items
        if plain(obj) and not isinstance(obj, tuple):
            whole = concrete(v)
            if whole is MISSING:
                self.hazard("membership")
                return Unknown("bool", "membership")
            return self.native(lambda o, x: x in o, obj, whole)
        if isinstance(obj, Unknown):
            if obj.wild > 1 and obj.kind is None:
                self.by_name("__contains__", "__iter__")
            self.hazard("membership")
            return Unknown("bool", "membership")
        if isinstance(obj, (Native, Outer)):
            return self.native_contains(obj, v)
        if isinstance(obj, Listing) and obj.items is None:
            return Unknown("bool", "membership")
        if isinstance(obj, Class) and obj.members is not None:
            kind = v.cls if isinstance(v, Instance) else None
            if not isinstance(kind, Class) or kind.members is None:
                raise Stop("a value that is not a member, looked up in an enumeration")
        if not isinstance(obj, (Listing, tuple)):
            return (yield from self.search(obj, v))
        items = yield from self.unpack(obj)
        if items is None:
            return Unknown("bool", "membership")
        vague = False
        for x in items:
            if isinstance(x, Thing) and x is v and not isinstance(x, Unknown):
                return True
            verdict = yield from self.truth((yield from self.equal(x, v)), fork=False)
            if verdict is True:
                return True
            vague = vague or verdict
        return vague

    def search(self, obj, v):
        """A search in an iterator stops behind the first equal item."""
        source = yield from self.iterate(obj)
        if self.unbounded(source):
            self.hazard("membership")
            return Unknown("bool", "membership")
        for _ in range(self.limits["loop"]):
            x = yield from self.advance(source)
            if x is END:
                return False
            if isinstance(x, Thing) and x is v and not isinstance(x, Unknown):
                return True
            if (yield from self.truth((yield from self.equal(x, v)))):
                return True
        raise Stop("long search in an iterator")

    def redefines(self, obj, *names):
        if not isinstance(obj.cls, Class):
            return False
        for name in names:
            found = self.find(obj.cls, name)
            if found is not None and found[0] is not SLOT:
                return True
        return False

    # Iteration ------------------------------------------------------------------------------

    def unbounded(self, source):
        return isinstance(source, Unknown) or getattr(source, "kind", "") == "unordered"

    def unknown_item(self, source):
        if isinstance(source, Unknown):
            return Unknown(source.kind if source.kind == "str" else None, "item", source.wild)
        return Unknown(why="item", wild=self.wildness(source.parts))

    def sequence_iterator(self, items, parts=()):
        """An iterator over a live list or over a fixed sequence."""
        state = [0]

        def step(machine):
            found = items() if callable(items) else items
            if found is None:
                raise Stop("a sequence became undecided while it is read")
            if state[0] >= len(found):
                return END
            state[0] += 1
            return found[state[0] - 1]
            yield

        return Iterator(step, parts)

    def iterate(self, v):
        """The iterator of a value."""
        if isinstance(v, (Generator, Iterator)):
            if isinstance(v, Generator) and v.kind != "generator":
                raise self.error(TypeError, f"'{v.kind}' object is not iterable")
            return v
        if isinstance(v, (tuple, str, bytes, range)):
            return self.sequence_iterator(v, v if isinstance(v, tuple) else ())
        if isinstance(v, Listing):
            if v.items is None:
                return Unknown("iterator", "undecided list", v.wild)
            return self.sequence_iterator(lambda: v.items, (v,))
        if isinstance(v, Table):
            if v.items is None:
                return Unknown("iterator", "undecided dictionary", v.wild)
            return self.table_iterator(v, lambda: [bare(k) for k in v.items])
        if isinstance(v, Group):
            return self.group_iterator(v)
        if isinstance(v, Unknown):
            if v.kind in ("int", "float", "bool", "function"):
                raise self.error(TypeError, "object is not iterable")
            if v.wild > 1 and v.kind is None:
                self.by_name("__iter__", "__next__", "__getitem__")
            if v.kind is None:
                self.opaque("iteration")
            self.hazard("iteration")
            return v
        if isinstance(v, Instance):
            return (yield from self.iterate_object(v))
        if isinstance(v, Class):
            found = yield from self.call_special(v, "__iter__", [])
            if found is not MISSING:
                return (yield from self.iterate(found))
            if v.members is not None:
                members = self.members_of(v)
                members = [m for n, m in members.items() if n not in v.kept.get("aliases", ())]
                return self.sequence_iterator(members, members)
            if v.opaque:
                return self.outside("iteration", [v], {})
        if isinstance(v, (Native, Outer)):
            return (yield from self.iterate_native(v))
        raise self.error(TypeError, "object is not iterable")

    def iterate_object(self, v):
        found = yield from self.call_special(v, "__iter__", [])
        if found is not MISSING:
            if isinstance(found, Instance):
                return self.protocol_iterator(found)
            return (yield from self.iterate(found))
        if v.payload is not MISSING:
            return (yield from self.iterate(v.payload))
        if isinstance(v.cls, Class) and v.cls.record is not None and v.cls.record.get("tuple"):
            items = [v.attrs[f["name"]] for f in v.cls.record["fields"]]
            return self.sequence_iterator(items, items)
        if isinstance(v.cls, Class) and self.redefines(v, "__getitem__"):
            state = [0]

            def step(machine):
                state[0] += 1
                try:
                    return (yield from self.call_special(v, "__getitem__", [state[0] - 1]))
                except Raised as error:
                    if self.belongs(error.value, self.outer_of(IndexError)) is True:
                        return END
                    raise

            return Iterator(step, (v,), "sequence")
        if isinstance(v.cls, Outer) and v.cls.real is MISSING or v.open:
            return self.outside("iteration", [v], {})
        raise self.error(TypeError, "object is not iterable")

    def protocol_iterator(self, v):
        def step(machine):
            try:
                item = yield from self.call_special(v, "__next__", [])
            except Raised as error:
                if self.belongs(error.value, self.outer_of(StopIteration)) is True:
                    return END
                raise
            if item is MISSING:
                raise self.error(TypeError, "iter() returned a non-iterator")
            return item

        return Iterator(step, (v,))

    def table_iterator(self, t, view):
        state, size = [0], len(t.items)

        def step(machine):
            if t.items is None:
                raise Stop("a dictionary became undecided while it is read")
            if len(t.items) != size:
                raise self.error(RuntimeError, "dictionary changed size during iteration")
            found = view()
            if state[0] >= len(found):
                return END
            state[0] += 1
            return found[state[0] - 1]
            yield

        return Iterator(step, (t,))

    def ordered(self, group):
        """Members in their real order, or None when the order is not decided."""
        items = [bare(k) for k in group.items]
        if len(items) < 2:
            return items
        if all(type(v) is int for v in items):
            return list(set(items))
        return None

    def group_iterator(self, group):
        if group.items is None:
            return Unknown("iterator", "undecided set", group.wild)
        items = self.ordered(group)
        if items is not None:
            return self.sequence_iterator(items, items)
        left = [bare(k) for k in group.items]

        def step(machine):
            if not left:
                return END
            return left.pop(self.choose(len(left), "order of a set") if len(left) < 4 else 0)
            yield

        return Iterator(step, list(left), "unordered" if len(left) > 3 else "iterator")

    def advance(self, source):
        """The next item or END."""
        self.tick()
        if isinstance(source, Generator):
            return (yield from self.resume(source))
        if isinstance(source, Iterator):
            if source.done:
                return END
            self.note_native(source)
            item = yield from source.step(self)
            source.done = item is END
            return item
        if isinstance(source, Instance):
            return (yield from self.advance(self.protocol_iterator(source)))
        if isinstance(source, Unknown):
            self.hazard("iteration")
            return self.unknown_item(source)
        raise self.error(TypeError, "object is not an iterator")

    def quiet(self, body):
        """Run a step whose exceptions are handled by the library."""
        self.guards.append(True)
        try:
            return (yield from body)
        except Raised:
            return MISSING
        finally:
            self.guards.pop()

    def length_of(self, v):
        """The result of __len__, or MISSING. Only a number from zero on is a length."""
        found = yield from self.call_special(v, "__len__", [])
        if found is MISSING:
            return found
        if isinstance(found, Unknown):
            if found.kind != "int" or "length" not in str(found.why):
                self.hazard("len")
            return Unknown("int", "length")
        if isinstance(found, Thing):
            raise Stop("length that is an object")
        if not isinstance(found, int):
            raise self.error(TypeError, "a length must be a whole number")
        if found < 0:
            raise self.error(ValueError, "__len__() should return >= 0")
        return int(found)

    def hint(self, v):
        """list() and tuple() ask an object how many items to expect."""
        if isinstance(v, (Instance, Class)):
            found = yield from self.quiet(self.length_of(v))
            if found is MISSING:
                yield from self.quiet(self.call_special(v, "__length_hint__", []))
        elif isinstance(v, Iterator):
            for source in v.parts if v.kind == "sequence" else ():
                yield from self.hint(source)

    def unpack(self, v, expected=None, hint=False):
        """All items of an iterable, or None when they are undecided."""
        if isinstance(v, tuple):
            return list(v)
        if isinstance(v, Listing):
            return None if v.items is None else list(v.items)
        source = yield from self.iterate(v)
        if hint:
            yield from self.hint(v)
        if self.unbounded(source):
            return None
        items = []
        while True:
            item = yield from self.advance(source)
            if item is END:
                return items
            items.append(item)
            if len(items) > self.limits["items"]:
                raise Stop("item limit")
            if expected is not None and len(items) > expected + 1:
                return items

    # Text -----------------------------------------------------------------------------------

    def text(self, v, how="__str__"):
        """str() and repr()."""
        if isinstance(v, str) and how == "__str__":
            return v
        if isinstance(v, Unknown):
            if v.kind == "str" and how == "__str__":
                return v
            if v.wild > 1 and v.kind is None:
                self.by_name("__str__", "__repr__")
            return Unknown("str", "text")
        if plain(v):
            return self.small(repr(v) if how == "__repr__" else str(v))
        if isinstance(v, Instance):
            return (yield from self.object_text(v, how))
        if isinstance(v, (tuple, Listing, Table, Group)):
            return (yield from self.container_text(v))
        if isinstance(v, Method):
            yield from self.text(v.receiver, "__repr__")
            return Unknown("str", "text of a method")
        if isinstance(v, Class):
            found = yield from self.call_special(v, how, [])
            if found is MISSING and how == "__str__":
                found = yield from self.call_special(v, "__repr__", [])
            return (
                f"<class '{v.module.name}.{v.names['__qualname__']}'>"
                if found is MISSING
                else found
            )
        if isinstance(v, Outer) and isinstance(v.real, type):
            return repr(v.real)
        if isinstance(v, Native):
            return (yield from self.native_text(v, how))
        return Unknown("str", "text")

    def object_text(self, v, how):
        for name in ("__str__", "__repr__") if how == "__str__" else ("__repr__",):
            found = yield from self.call_special(v, name, [])
            if found is not MISSING:
                if not isinstance(found, (str, Unknown)):
                    raise self.error(TypeError, f"{name} returned non-string")
                return found
            if name == "__str__" and v.payload is not MISSING and isinstance(v.payload, str):
                return v.payload
            if name == "__repr__" and "args" in v.attrs and self.exceptional(v):
                for x in contents(v.attrs["args"]):
                    yield from self.text(x, "__repr__")
                return Unknown("str", "text of an exception")
            if name == "__str__" and "args" in v.attrs and self.exceptional(v):
                args = v.attrs["args"]
                if isinstance(args, tuple) and len(args) < 2:
                    if self.belongs(v, self.outer_of(KeyError)) is True and args:
                        return (yield from self.text(args[0], "__repr__"))
                    return (yield from self.text(args[0])) if args else ""
                if isinstance(args, tuple) and not self.belongs(v, self.outer_of(OSError)):
                    return (yield from self.text(args, "__repr__"))
                for x in contents(args):
                    yield from self.text(x)
                    yield from self.text(x, "__repr__")
                return Unknown("str", "text of an exception")
        cls = v.cls
        if isinstance(cls, Class) and cls.members is not None:
            return self.member_text(v, how)
        if isinstance(cls, Class) and cls.record is not None and cls.record.get("repr"):
            return (yield from self.record_text(v))
        if v.payload is not MISSING:
            return (yield from self.text(v.payload, how))
        return Unknown("str", "text of an object")

    def exceptional(self, v):
        order = v.cls.order if isinstance(v.cls, Class) else [v.cls]
        return any(
            isinstance(c, Outer) and isinstance(c.real, type) and issubclass(c.real, BaseException)
            for c in order
        )

    def container_text(self, v):
        if isinstance(v, (Listing, Table, Group)) and (
            v.items is None or v.kind not in ("list", "dict")
        ):
            for x in contents(v):
                yield from self.text(x, "__repr__")
            return Unknown("str", "text")
        parts = []
        if isinstance(v, Table):
            for k, x in v.items.items():
                name = yield from self.text(bare(k), "__repr__")
                parts.append((name, (yield from self.text(x, "__repr__"))))
            if all(isinstance(p, str) for pair in parts for p in pair):
                return self.small("{" + ", ".join(f"{k}: {x}" for k, x in parts) + "}")
            return Unknown("str", "text")
        for x in v if isinstance(v, tuple) else v.items:
            parts.append((yield from self.text(x, "__repr__")))
        if not all(isinstance(p, str) for p in parts):
            return Unknown("str", "text")
        if isinstance(v, tuple):
            return self.small("(" + ", ".join(parts) + (",)" if len(parts) == 1 else ")"))
        return self.small("[" + ", ".join(parts) + "]")

    def format(self, v, spec=""):
        if isinstance(v, Instance):
            found = yield from self.call_special(v, "__format__", [spec])
            if found is not MISSING:
                return found
            if v.payload is not MISSING and not self.redefines(v, "__str__"):
                return (yield from self.format(v.payload, spec))
        if isinstance(spec, Unknown):
            self.hazard("format")
            return Unknown("str", "formatted text")
        if spec == "":
            return (yield from self.text(v))
        if isinstance(v, Unknown):
            self.hazard("format")
            return Unknown("str", "formatted text")
        if plain(v):
            digits = "".join(c if c.isdigit() else " " for c in spec).split()
            if any(int(d) > 2_000 for d in digits):
                raise Stop("format width")
            return self.native(format, v, spec)
        raise self.error(TypeError, "unsupported format string")

    def percent(self, pattern, value):
        """The % operator of text."""
        whole = concrete(value)
        if whole is not MISSING:
            if any(len(d) > 3 for d in "".join(c if c.isdigit() else " " for c in pattern).split()):
                raise Stop("format width")
            return self.native(lambda p, v: p % v, pattern, whole)
        values = iter(value if isinstance(value, tuple) else [value])
        for key, star, letter in CONVERSION.findall(pattern):
            if letter == "%":
                continue
            if star:
                raise Stop("computed width of a text pattern")
            if key:
                v = yield from self.item(value, key[1:-1])
            else:
                v = next(values, MISSING)
            if v is MISSING:
                raise self.error(TypeError, "not enough arguments for format string")
            yield from self.converted(v, letter)
        self.hazard("format")
        return Unknown("str", "formatted text")

    def converted(self, v, letter):
        """What one conversion of a text pattern asks a value."""
        if letter in "sra":
            yield from self.text(v, "__str__" if letter == "s" else "__repr__")
        elif isinstance(v, Instance):
            names = {"c": ["__index__"], "x": ["__index__"], "X": ["__index__"], "o": ["__index__"]}
            number = ["__int__", "__index__"] if letter in "diu" else ["__float__", "__index__"]
            for name in names.get(letter, number):
                if (yield from self.call_special(v, name, [])) is not MISSING:
                    return
            if v.payload is MISSING:
                raise self.error(TypeError, "a number is required")

    # Context managers -----------------------------------------------------------------------

    def open_manager(self, manager, asynchronous=False):
        """Enter a context manager. Returns its value, its exit and whether it sees exceptions."""
        first, last = ("__aenter__", "__aexit__") if asynchronous else ("__enter__", "__exit__")
        if isinstance(manager, Instance) and isinstance(manager.cls, Class):
            enter, leave = (self.find(manager.cls, n) for n in (first, last))
            if enter is None or leave is None:
                raise self.no_manager(first)
            if enter[0] in (SLOT, MISSING) and leave[0] in (SLOT, MISSING):
                return (yield from self.open_outside(manager, asynchronous))
            value = yield from self.call((yield from self.attribute(manager, first)), [])
            if asynchronous:
                value = yield from self.wait(value)

            def close(failure):
                fn = yield from self.attribute(manager, last)
                parts = self.triple(failure)
                found = yield from self.call(fn, parts)
                if asynchronous:
                    found = yield from self.wait(found)
                return failure is not None and (yield from self.truth(found))

            return value, close, True
        if isinstance(manager, Native):
            return (yield from self.open_native(manager, asynchronous))
        if isinstance(manager, (Unknown, Outer)):
            return (yield from self.open_outside(manager, asynchronous))
        raise self.no_manager(first)

    def no_manager(self, name):
        """The error of a wrong object in a `with` statement, which another release changed."""
        return self.error((AttributeError, TypeError)[self.choose(2, "release")], name)

    def triple(self, failure):
        if failure is None:
            return [None, None, None]
        kind = failure.cls if isinstance(failure, Instance) else Unknown(why="exception class")
        return [kind, failure, Unknown(why="traceback")]

    def open_outside(self, manager, asynchronous):
        if isinstance(manager, Unknown) and manager.wild > 1:
            self.by_name("__enter__", "__exit__", "__aenter__", "__aexit__")
        name = manager.why if isinstance(manager, Unknown) else getattr(manager, "name", "manager")
        extra = [manager] if captured(manager) else []
        value = self.outside(f"with {name}", extra, {})
        if asynchronous:
            yield from self.pause()

        def close(failure):
            self.outside(f"end of with {name}", extra, {})
            if asynchronous:
                yield from self.pause()
            return failure is not None and bool(self.choose(2, "outside context manager"))

        return value, close, True
        yield

    # Classes of values ----------------------------------------------------------------------

    def belongs(self, v, kind):
        """isinstance(). None means undecided."""
        if isinstance(kind, tuple):
            verdicts = [self.belongs(v, k) for k in kind]
            return True if True in verdicts else None if None in verdicts else False
        if isinstance(kind, Native) and kind.kind == "alias":
            parts = kind.data["args"] if kind.data["union"] else (kind.data["origin"],)
            return self.belongs(v, tuple(parts))
        if kind is None:
            return self.belongs(v, self.outer_of(type(None)))
        if isinstance(kind, Class):
            return self.belongs_class(v, kind)
        if isinstance(kind, Unknown) or isinstance(kind, Outer) and kind.real is MISSING:
            if isinstance(v, Instance) and isinstance(v.cls, Class) and kind in v.cls.order:
                return True
            return None
        if not isinstance(kind, Outer):
            if isinstance(kind, Native):
                return None
            raise self.error(TypeError, "isinstance() arg 2 must be a type")
        if not isinstance(kind.real, type):
            if isinstance(kind.real, types.UnionType):
                return None
            return None
        return self.belongs_outer(v, kind)

    def is_kind(self, v, kind):
        """isinstance() with the hooks of the object and of an abstract class."""
        if isinstance(kind, tuple):
            vague = False
            for k in kind:
                verdict = yield from self.is_kind(v, k)
                if verdict:
                    return True
                vague = None if verdict is None else vague
            return vague
        if isinstance(v, Instance) and v.cls is kind:
            return True
        if isinstance(v, Instance) and self.redefines(v, "__class__", "__getattribute__"):
            found = yield from self.quiet(self.attribute(v, "__class__"))
            if self.belongs(v, kind) is not True and found is not v.cls:
                return self.inherits(found, kind) if isinstance(found, (Class, Outer)) else None
        if isinstance(kind, Class) and self.abstract_class(kind):
            cls = v.cls if isinstance(v, Instance) else self.python_class(v)
            cls = cls if isinstance(cls, (Class, Outer, type(None))) else self.outer_of(cls)
            verdict = yield from self.subclass_hook(cls, kind)
            if verdict is not NotImplemented:
                return verdict
        return self.belongs(v, kind)

    def abstract_class(self, kind):
        """Some class around this one has its own __subclasshook__."""
        related = [c for c in self.classes.values() if kind in c.order]
        return any(
            "__subclasshook__" in c.names
            for k in [kind, *related]
            for c in k.order
            if isinstance(c, Class)
        )

    def subclass_hook(self, cls, kind):
        """Abstract classes ask their own hook and the hooks of their subclasses."""
        if cls is None:
            raise Stop("__subclasshook__ with an undecided class")
        related = [c for c in self.classes.values() if kind in c.order and c is not kind]
        answer = NotImplemented
        for k in [kind, *related]:
            found = self.find(k, "__subclasshook__")
            if found is not None and found[0] not in (SLOT, MISSING):
                fn = yield from self.bind_member(found[0], None, k)
                value = yield from self.call(fn, [cls])
                if value is not NotImplemented and answer is NotImplemented:
                    verdict = yield from self.truth(value, fork=False)
                    answer = None if isinstance(verdict, Unknown) else verdict
        return answer

    def belongs_class(self, v, kind):
        if kind.meta is not None:
            found = self.find(kind.meta, "__instancecheck__")
            if found is not None and found[0] is not SLOT:
                raise Stop("metaclass with __instancecheck__")
        if self.virtual(kind):
            self.note_read(REGISTRY, 0, None)
        if kind.kept.get("registered"):
            return None
        if self.structural(kind):
            return None if isinstance(v, (Unknown, Native)) else self.fulfills(v, kind)
        if isinstance(v, Unknown):
            return None if v.wild and v.kind in (None, "exception") else False
        if isinstance(v, Class):
            return v.meta is not None and kind in v.meta.order
        return isinstance(v, Instance) and isinstance(v.cls, Class) and kind in v.cls.order

    def structural(self, kind):
        return bool(kind.kept.get("runtime protocol"))

    def fulfills(self, v, kind):
        """A runtime checkable protocol looks for the names of its members."""
        names = [n for c in kind.order if isinstance(c, Class) for n in c.names]
        names = [
            n for n in names if not n.startswith("__") or n in ("__call__", "__len__", "__iter__")
        ]
        for name in names:
            if isinstance(v, Instance) and isinstance(v.cls, Class):
                if name not in v.attrs and self.find(v.cls, name) is None:
                    return False
            else:
                return None
        return True

    def belongs_outer(self, v, kind):
        real = kind.real
        if real is object:
            return True
        if isinstance(v, Unknown):
            known = KINDS.get(v.kind)
            if known is None:
                return None
            if v.kind == "exception":
                return True if real is BaseException else None if issubclass(real, known) else False
            if v.kind in ("iterator", "function"):
                return None
            return True if issubclass(known, real) else None if issubclass(real, known) else False
        if isinstance(v, Instance):
            order = v.cls.order if isinstance(v.cls, Class) else [v.cls]
            return self.belongs_order(v, order, real)
        if isinstance(v, Native):
            return self.native_belongs(v, real)
        found = self.python_class(v)
        if found is None:
            return None
        return self.subclass(found, real)

    def subclass(self, found, real):
        with contextlib.suppress(TypeError):
            if issubclass(found, real):
                return True
            return None if issubclass(later(found), later(real)) else False
        return None

    def python_class(self, v):
        """The real class of a value that is not an object of a captured class."""
        if plain(v) or isinstance(v, tuple):
            return type(v)
        if isinstance(v, (Listing, Table, Group)):
            return CLASSES[v.kind]
        if isinstance(v, Generator):
            return CLASSES[v.kind]
        if isinstance(v, Function):
            return types.FunctionType
        if isinstance(v, Method):
            return types.MethodType
        if isinstance(v, Module):
            return types.ModuleType
        if isinstance(v, Class):
            for c in v.order:
                if isinstance(c, Outer) and isinstance(c.real, type) and type(c.real) is not type:
                    return type(c.real)
            return type
        if isinstance(v, Outer):
            return type(v.real) if v.real is not MISSING else None
        if isinstance(v, Descriptor):
            return {
                "property": property,
                "classmethod": classmethod,
                "staticmethod": staticmethod,
            }.get(v.kind)
        if isinstance(v, Super):
            return super
        if isinstance(v, Iterator):
            return types.GeneratorType if v.kind == "generator" else type(iter(()))
        return types.BuiltinFunctionType if isinstance(v, Bound) else None

    def belongs_order(self, v, order, real):
        verdict = False
        for c in order:
            if isinstance(c, Outer):
                if c.real is MISSING:
                    verdict = None
                elif isinstance(c.real, type):
                    found = self.subclass(c.real, real)
                    if found:
                        return True
                    verdict = None if found is None else verdict
        hooks = STRUCTURAL.get(real.__name__) if real.__module__ == "collections.abc" else None
        if hooks and isinstance(v.cls, Class):
            if all((f := self.find(v.cls, n)) is not None and f[0] is not None for n in hooks):
                return True
        return verdict


STRUCTURAL = {
    "Hashable": ("__hash__",),
    "Iterable": ("__iter__",),
    "Iterator": ("__iter__", "__next__"),
    "Sized": ("__len__",),
    "Container": ("__contains__",),
    "Callable": ("__call__",),
    "Collection": ("__len__", "__iter__", "__contains__"),
    "Awaitable": ("__await__",),
    "AsyncIterable": ("__aiter__",),
    "AsyncIterator": ("__aiter__", "__anext__"),
}
SAFE = {int, float, str, repr, hash}
CONVERSION = re.compile(r"%(\([^)]*\))?[#0\- +]*(\*)?\d*(?:\.(?:\*|\d*))?[hlL]?(.)", re.S)

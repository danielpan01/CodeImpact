"""Generated classes: dataclasses, enumerations, named tuples, typed dictionaries, decorators."""

import ast
import copy
import enum
import keyword
import typing

from scripts.avoid_check_builtin import RULES, one, rule
from scripts.avoid_check_kinds import KINDS, Kind
from scripts.avoid_check_object import SLOT, value_of
from scripts.avoid_check_values import (
    MISSING,
    Bound,
    Class,
    Descriptor,
    Function,
    Instance,
    Listing,
    Method,
    Native,
    Outer,
    Stop,
    Table,
    Unknown,
    captured,
    plain,
)

OPTIONS = {
    "init": True,
    "repr": True,
    "eq": True,
    "order": False,
    "unsafe_hash": False,
    "frozen": False,
    "kw_only": False,
    "slots": False,
    "match_args": True,
    "weakref_slot": False,
}
FIELD = {
    "default": MISSING,
    "default_factory": MISSING,
    "init": True,
    "repr": True,
    "hash": None,
    "compare": True,
    "metadata": None,
    "kw_only": MISSING,
}


class FieldKind(Kind):
    """dataclasses.field"""

    def attribute(self, m, v, name):
        if name in v.data:
            return v.data[name]
        raise Stop(f"{name} of a dataclass field")
        yield


class AutoKind(Kind):
    """enum.auto"""


class OptionsKind(Kind):
    """dataclass(frozen=True) before it receives the class."""

    def call(self, m, v, args, named):
        return (yield from m.make_record(args[0], v.data["options"]))


KINDS["field"], KINDS["auto"], KINDS["options"] = FieldKind(), AutoKind(), OptionsKind()


@rule("dataclasses.dataclass")
def dataclass_rule(m, args, named):
    unknown = [k for k in named if k not in OPTIONS]
    if unknown or not all(isinstance(v, bool) for v in named.values()):
        raise Stop("dataclass option")
    if args and args[0] is not None:
        return (yield from m.make_record(args[0], named))
    return Native("options", options=dict(named))


@rule("dataclasses.field")
def field_rule(m, args, named):
    if args or any(k not in FIELD for k in named):
        raise Stop("dataclass field option")
    if "default" in named and "default_factory" in named:
        raise Stop("a dataclass field with two defaults")
    return Native("field", **{**FIELD, **named})
    yield


@rule("enum.auto")
def auto_rule(m, args, named):
    return Native("auto")
    yield


@rule("enum.unique", "typing.final", "typing.no_type_check", "enum.global_enum")
def same_rule(m, args, named):
    return args[0]
    yield


@rule("typing.runtime_checkable")
def runtime_rule(m, args, named):
    args[0].kept["runtime protocol"] = True
    return args[0]
    yield


@rule("functools.total_ordering")
def ordering_rule(m, args, named):
    cls = args[0]
    if not isinstance(cls, Class):
        raise Stop("total_ordering of another object")
    m.consumed(cls)
    roots = [n for n in ("__lt__", "__le__", "__gt__", "__ge__") if n in cls.names]
    if not roots:
        raise m.error(ValueError, "must define at least one ordering operation")
    cls.kept["ordering"] = roots[0]
    for name in ("__lt__", "__le__", "__gt__", "__ge__"):
        if name not in cls.names:
            cls.names[name] = derived(name, roots[0])
    return cls
    yield


# How total_ordering computes the other comparisons: (negate the root, then combine with equality).
DERIVED = {
    "__lt__": {"__gt__": (True, "ne"), "__le__": (False, "eq"), "__ge__": (True, "")},
    "__le__": {"__ge__": (True, "eq"), "__lt__": (False, "ne"), "__gt__": (True, "")},
    "__gt__": {"__lt__": (True, "ne"), "__ge__": (False, "eq"), "__le__": (True, "")},
    "__ge__": {"__le__": (True, "eq"), "__gt__": (False, "ne"), "__lt__": (True, "")},
}


def derived(name, root):
    negate, join = DERIVED[root][name]

    def run(m, args, named):
        a, b = args
        value = yield from m.call_special(a, root, [b])
        if value is NotImplemented or value is MISSING:
            return NotImplemented
        verdict = (yield from m.truth(value)) is not negate
        if join == "ne" and verdict:
            return (yield from m.unequal(a, b))
        if join == "eq" and not verdict:
            return (yield from m.equal(a, b))
        return verdict

    return Bound(name, run)


@rule("abc.abstractmethod")
def abstract_rule(m, args, named):
    m.abstracts[args[0]] = None
    return args[0]
    yield


@rule("typing.overload")
def overload_rule(m, args, named):
    return Unknown("function", "overload")
    yield


@rule("typing.override", "typing.type_check_only")
def marker_rule(m, args, named):
    return args[0]
    yield


@rule("typing.cast")
def cast_rule(m, args, named):
    return args[1]
    yield


@rule("typing.NewType")
def new_type_rule(m, args, named):
    return Native("typing", name="NewType")
    yield


@rule("typing.TypeVar", "typing.ParamSpec", "typing.TypeVarTuple")
def type_variable_rule(m, args, named):
    return Native("typing", name="TypeVar")
    yield


@rule("collections.namedtuple", "typing.NamedTuple")
def named_tuple_rule(m, args, named):
    title, fields = args[0], one(args, named, "field_names", MISSING, 1)
    if fields is MISSING:
        fields = named.get("fields", MISSING)
    if isinstance(fields, str):
        names = fields.replace(",", " ").split()
    else:
        names = yield from m.unpack(fields)
        if names is None:
            raise Stop("undecided fields of a named tuple")
        names = [n[0] if isinstance(n, tuple) else n for n in names]
    defaults = named.get("defaults") or ()
    if not isinstance(defaults, tuple):
        defaults = yield from m.unpack(defaults)
    if not all(isinstance(n, str) for n in names) or not isinstance(title, str):
        raise Stop("undecided fields of a named tuple")
    for n in [title, *names]:
        if not n.isidentifier() or keyword.iskeyword(n) or n[0] == "_" and n is not title:
            raise m.error(ValueError, f"invalid name in a named tuple: {n}")
    if len(set(names)) < len(names) or len(defaults) > len(names):
        raise m.error(ValueError, "wrong fields of a named tuple")
    if named.get("rename"):
        raise Stop("renamed fields of a named tuple")
    module = m.current_module()
    space = {"__module__": module.name, "__qualname__": title}
    cls = Class(title, None, module, [m.outer_of(tuple)], space, None)
    cls.order = [cls, m.outer_of(tuple), m.outer_of(object)]
    missing = [MISSING] * (len(names) - len(defaults)) + list(defaults)
    fields = [dict(FIELD, name=n, default=d) for n, d in zip(names, missing, strict=True)]
    cls.record = {"tuple": True, "fields": fields, "eq": False, "repr": True}
    return cls


@rule("dataclasses.fields")
def fields_rule(m, args, named):
    cls = args[0].cls if isinstance(args[0], Instance) else args[0]
    record = m.record_of(cls)
    return tuple(Native("field", **f) for f in record["fields"])
    yield


@rule("dataclasses.is_dataclass")
def is_record_rule(m, args, named):
    cls = args[0].cls if isinstance(args[0], Instance) else args[0]
    if isinstance(cls, Unknown):
        return Unknown("bool", "is_dataclass")
    if not isinstance(cls, Class):
        return False
    return any(isinstance(c, Class) and c.record and "tuple" not in c.record for c in cls.order)
    yield


@rule("dataclasses.replace")
def replace_rule(m, args, named):
    obj = args[0]
    record = m.record_of(obj.cls if isinstance(obj, Instance) else None)
    values = dict(named)
    for f in record["fields"]:
        if f["init"] and f["name"] not in values:
            values[f["name"]] = yield from m.attribute(obj, f["name"])
    return (yield from m.call(obj.cls, [], values))


@rule("dataclasses.asdict", "dataclasses.astuple")
def as_dictionary(m, args, named):
    if "dict_factory" in named or len(args) > 1:
        raise Stop("asdict with a factory")
    return (yield from m.deep_record(args[0]))


class Records:
    def current_module(self):
        for scope in reversed(self.scopes):
            if scope.module is not None:
                return scope.module
        return next(iter(self.modules.values()))

    def record_of(self, cls):
        """The description of a generated class. A changed field makes it unusable."""
        found = None
        if isinstance(cls, Class):
            for c in cls.order:
                if isinstance(c, Class) and c.record is not None:
                    found = c.record
                    break
        if found is None:
            raise Stop("fields of another object")
        self.fresh(found)
        return found

    def fresh(self, record):
        if record.get("mark") is not None:
            self.touch(record["mark"])

    def deep_record(self, v, depth=0):
        """dataclasses.asdict"""
        if depth > 20:
            raise Stop("depth limit")
        if isinstance(v, Instance) and isinstance(v.cls, Class) and v.cls.record is not None:
            if v.cls.record.get("tuple"):
                raise Stop("named tuple inside of a dataclass")
            found = Table((), site=self.site)
            for f in self.record_of(v.cls)["fields"]:
                value = yield from self.attribute(v, f["name"])
                found.items[f["name"]] = yield from self.deep_record(value, depth + 1)
            return found
        if isinstance(v, Listing) and v.items is not None:
            items = []
            for x in v.items:
                items.append((yield from self.deep_record(x, depth + 1)))
            return Listing(items, site=self.site)
        if isinstance(v, Table) and v.items is not None:
            found = Table((), site=self.site, kind=v.kind)
            for k, x in v.items.items():
                found.items[k] = yield from self.deep_record(x, depth + 1)
            return found
        if isinstance(v, tuple):
            items = []
            for x in v:
                items.append((yield from self.deep_record(x, depth + 1)))
            return tuple(items)
        if plain(v) or isinstance(v, Unknown):
            return v
        return (yield from self.call(self.outer_of(copy.deepcopy), [v]))

    # Classes ----------------------------------------------------------------------------------

    def unhashable(self, value):
        cls = value.cls if isinstance(value, Instance) else value.meta
        found = self.find(cls, "__hash__") if isinstance(cls, Class) else None
        return found is not None and found[0] is not SLOT

    def special_class(self, cls, named):
        """Outside bases that generate members."""
        real = [c.real for c in cls.order if isinstance(c, Outer) and c.real is not MISSING]
        if any(isinstance(r, type) and issubclass(r, enum.Enum) for r in real):
            named.clear()
            yield from self.make_enum(cls)
        elif typing.NamedTuple in real and typing.NamedTuple in direct(cls):
            fields = yield from self.own_fields(cls)
            cls.record = {"tuple": True, "fields": fields, "eq": False, "repr": True}
            cls.record["mark"] = self.changed_field(cls)
            cls.order.insert(-1, self.outer_of(tuple))
        elif typing.TypedDict in real:
            named.clear()
            cls.kept["typed dictionary"] = True
        elif typing.Generic in real or typing.Protocol in real:
            named.pop("total", None)
            cls.kept["protocol"] = typing.Protocol in direct(cls)

    def changed_field(self, cls):
        """A mark of a changed name that is or was a field."""
        notes = cls.names.get("__annotations__")
        for name, mark in self.changed_names(cls.node):
            if not name.startswith("__"):
                value = cls.names.get(name)
                if notes is not None and name in notes.items or name not in cls.names:
                    return mark
                if not isinstance(value, (Function, Descriptor)):
                    return mark
        if cls.node in self.side.notes:
            return self.side.notes[cls.node]
        if cls.node in self.noted and notes is not None:
            # The generated methods only depend on the markers among the annotations.
            for value in (notes.items or {}).values():
                origin = value.data.get("origin") if isinstance(value, Native) else value
                if isinstance(origin, Unknown) or getattr(origin, "name", "") in MARKERS:
                    return self.noted[cls.node]
        return None

    def own_fields(self, cls, keyword=False):
        """Fields that the annotations of one class body declare, in order."""
        notes = cls.names.get("__annotations__")
        found = []
        for name, note in (notes.items if notes is not None else {}).items():
            text = self.note_text(cls, name, note)
            if "ClassVar" in text:
                continue
            if text.split("[")[0].endswith("KW_ONLY"):
                keyword = True
                continue
            value = cls.names.get(name, MISSING)
            f = dict(FIELD, name=name, kw_only=keyword, variable="InitVar" in text)
            if isinstance(value, Native) and value.kind == "field":
                f.update(value.data)
                if f["kw_only"] is MISSING:
                    f["kw_only"] = keyword
                if f["default"] is MISSING:
                    cls.names.pop(name, None)
                else:
                    cls.names[name] = f["default"]
            elif value is not MISSING:
                if isinstance(value, (Listing, Table)):
                    raise self.error(ValueError, f"mutable default for field {name}")
                if isinstance(value, (Instance, Class)) and self.unhashable(value):
                    raise Stop("default without a hash")  # refused by newer releases only
                f["default"] = value
            found.append(f)
        return found
        yield

    def note_text(self, cls, name, note):
        """Source text of an annotation, enough to see ClassVar, InitVar and KW_ONLY."""
        if cls.node is None:
            return ""
        for s in cls.node.body:
            target = getattr(s, "target", None)
            if getattr(target, "id", None) == name and hasattr(s, "annotation"):
                return ast.unparse(s.annotation)
        return repr(note)

    def make_record(self, cls, named):
        """The dataclass decorator."""
        if not isinstance(cls, Class):
            raise Stop("dataclass of another object")
        options = {**OPTIONS, **named}
        fields = {}
        for c in cls.order[:0:-1]:
            if isinstance(c, Class) and c.record is not None and "tuple" not in c.record:
                fields.update({f["name"]: f for f in c.record["fields"]})
                options["mark"] = options.get("mark") or c.record.get("mark")
            elif isinstance(c, Outer) and c.real is MISSING:
                options["foreign"] = True
        for f in (yield from self.own_fields(cls, options["kw_only"])):
            fields[f["name"]] = f
        options["mark"] = options.get("mark") or self.changed_field(cls)
        cls.record = {**options, "fields": list(fields.values())}
        optional = False
        for f in fields.values():
            if options["init"] and f.get("init", True) and not f.get("kw_only"):
                given = (
                    f["default"] is not MISSING or f.get("default_factory", MISSING) is not MISSING
                )
                if optional and not given:
                    raise self.error(TypeError, "a required field follows one with a default")
                optional = given
        if options["eq"] and "__eq__" not in cls.names and "__hash__" not in cls.names:
            if not options["frozen"] and not options["unsafe_hash"]:
                cls.names["__hash__"] = None
        return cls

    def generated(self, cls, name):
        """A generated method wins over definitions of the classes behind it."""
        for c in cls.order:
            if isinstance(c, Class):
                if name in c.names:
                    return None
                if c.record is not None and "tuple" not in c.record:
                    key = {"__init__": "init", "__repr__": "repr", "__eq__": "eq"}[name]
                    if c.record.get(key):
                        return c.record
        return None

    def special_create(self, cls, args, named):
        """Constructors of generated classes. MISSING leaves the call to the usual protocol."""
        if cls.members is not None:
            return (yield from self.enum_member(cls, args, named))
        if cls.kept.get("typed dictionary"):
            return (yield from RULES["builtins.dict"](self, args, named))
        record = cls.record or next(
            (c.record for c in cls.order if isinstance(c, Class) and c.record), None
        )
        if record is None:
            return MISSING
        if record.get("tuple"):
            found = self.find(cls, "__new__")
            if found is not None and found[0] not in (SLOT, MISSING):
                return MISSING
            obj = Instance(cls)
            yield from self.fill_fields(obj, record, args, named)
            obj.payload = tuple(obj.attrs[f["name"]] for f in record["fields"])
            found = self.find(cls, "__init__")
            if found is not None and found[0] not in (SLOT, MISSING):
                yield from self.initialize(obj, args, named)
            return obj
        if self.generated(cls, "__init__") is None:
            return MISSING
        found = self.find(cls, "__new__")
        if found is not None and found[0] is not SLOT:
            raise Stop("dataclass with __new__")
        obj = self.blank(cls)
        yield from self.record_init(obj, args, named)
        return obj

    def record_init(self, obj, args, named):
        """The generated __init__ and __post_init__."""
        record = self.generated(obj.cls, "__init__")
        extra = yield from self.fill_fields(obj, record, args, named)
        found = self.find(obj.cls, "__post_init__")
        if found is not None and found[0] not in (SLOT, MISSING):
            fn = yield from self.bind_member(found[0], obj, obj.cls)
            yield from self.call(fn, extra)

    def fill_fields(self, obj, record, args, named):
        """Bind arguments to fields. Returns the values of InitVar fields."""
        self.fresh(record)
        if any(isinstance(v, Native) and v.kind == "rest" for v in [*args, *named.values()]):
            raise Stop("undecided number of arguments")
        args, named, extra = list(args), dict(named), []
        fields = [f for f in record["fields"] if f["init"]]
        order = [f for f in fields if f.get("kw_only") is not True]
        values = {}
        if len(args) > len(order):
            raise self.error(TypeError, "too many positional arguments")
        for f, v in zip(order, args, strict=False):
            values[f["name"]] = v
        for name, v in named.items():
            if name in values or name not in [f["name"] for f in fields]:
                raise self.error(TypeError, f"unexpected argument '{name}'")
            values[name] = v
        for f in record["fields"]:
            name = f["name"]
            if name in values:
                value = values[name]
            elif f["default_factory"] is not MISSING:
                value = yield from self.call(f["default_factory"], [])
            elif f["default"] is not MISSING:
                value = f["default"]
            elif f["init"]:
                raise self.error(TypeError, f"missing required argument: '{name}'")
            else:
                continue
            if f.get("variable"):
                extra.append(value)
            elif record.get("tuple") or record.get("frozen") or "__setattr__" not in obj.cls.names:
                yield from self.store_field(obj, name, value, record)
            else:
                yield from self.set_attribute(obj, name, value)
        return extra

    def store_field(self, obj, name, value, record):
        found = self.find(obj.cls, name) if not record.get("tuple") else None
        if found is not None and isinstance(found[0], (Descriptor, Instance)):
            if not record.get("frozen"):
                yield from self.set_attribute(obj, name, value)
                return
        self.write_attribute(obj, name, value)

    # Enumerations -----------------------------------------------------------------------------

    def make_enum(self, cls):
        """Members in the order of their definition."""
        if any(n.startswith(f"_{cls.name.lstrip('_')}__") for n in cls.names):
            raise Stop("a private name in an enumeration")
        names = {
            n: v
            for n, v in cls.names.items()
            if not (n.startswith("_") and n.endswith("_"))
            and not isinstance(v, (Function, Descriptor, Bound, Class, Method))
            and not (isinstance(v, Native) and v.kind not in ("auto", "slice"))
        }
        changed = list(self.changed_names(cls.node))
        if changed:
            cls.kept["mark"] = changed[0][1]
        real = {c.real for c in cls.order if isinstance(c, Outer)}
        for name in ("_generate_next_value_", "__new__", "_ignore_"):
            if any(isinstance(c, Class) and name in c.names for c in cls.order):
                raise Stop(f"enumeration with {name}")
        if not names:
            return
        cls.members, values = {}, []
        flag, last = enum.Flag in real, 0
        for name, value in names.items():
            if isinstance(value, Native) and value.kind == "auto":
                if changed:
                    raise Stop("computed values of a changed enumeration")
                if enum.StrEnum in real:
                    value = name.lower()
                elif not isinstance(last, int):
                    raise Stop("computed value of an enumeration")
                else:
                    value = 1 << last.bit_length() if flag else last + 1
            last = value
            twin = None
            for known, other in values:
                verdict = yield from self.equal(known, value)
                if isinstance(verdict, Unknown):
                    raise Stop("undecided value of an enumeration")
                if verdict:
                    twin = other
            if twin is not None:
                if changed:
                    raise Stop("alias in a changed enumeration")
                cls.members[name] = cls.names[name] = twin
                cls.kept.setdefault("aliases", []).append(name)
                continue
            member = Instance(cls, {"_name_": name, "_value_": value})
            for kind in (str, int, float):
                if any(isinstance(r, type) and issubclass(r, kind) for r in real):
                    member.payload = value
            if self.find(cls, "__init__")[0] is not SLOT:
                args = list(value) if isinstance(value, tuple) else [value]
                yield from self.initialize(member, args, {})
            values.append((value, member))
            cls.members[name] = cls.names[name] = member

    def members_of(self, cls):
        """All members are looked at. A changed member is then part of the result."""
        if cls.kept.get("mark") is not None:
            self.touch(cls.kept["mark"])
        return cls.members

    def enum_member(self, cls, args, named):
        """Color(value)"""
        if len(args) != 1 or named:
            raise Stop("functional enumeration")
        if isinstance(args[0], Instance) and args[0].cls is cls:
            return args[0]
        members = {id(v): v for v in self.members_of(cls).values()}
        for v in members.values():
            verdict = yield from self.truth((yield from self.equal(v.attrs["_value_"], args[0])))
            if verdict:
                return v
        found = self.find(cls, "_missing_")
        if found is not None and found[0] not in (SLOT, MISSING):
            fn = yield from self.bind_member(found[0], None, cls)
            value = yield from self.call(fn, args)
            if value is not None:
                return value
        if any(isinstance(c, Outer) and c.real is enum.Flag for c in cls.order):
            raise Stop("combined flags")
        raise self.error(ValueError, f"not a valid {cls.name}")

    def record_attribute(self, obj, name):
        """Members that generated classes have besides their fields."""
        cls = obj.cls if isinstance(obj, Instance) else obj
        if cls.members is not None and isinstance(obj, Instance):
            if name in ("name", "value"):
                return obj.attrs[f"_{name}_"]
        if name == "__members__" and cls.members is not None:
            return Table(self.members_of(cls))
        for c in cls.order:
            record = c.record if isinstance(c, Class) else None
            if record is None:
                continue
            if record.get("tuple"):
                return self.tuple_attribute(obj, record, name)
            if name == "__dataclass_fields__":
                self.fresh(record)
                return Table({f["name"]: Native("field", **f) for f in record["fields"]})
            if name == "__match_args__":
                self.fresh(record)
                return tuple(f["name"] for f in record["fields"])
        return MISSING

    def tuple_attribute(self, obj, record, name):
        names = [f["name"] for f in record["fields"]]
        if name == "_fields":
            self.fresh(record)
            return tuple(names)
        if name == "_asdict" and isinstance(obj, Instance):
            return Bound("_asdict", lambda m, a, k: value_of(Table(dict(obj.attrs))), (obj,))
        if name == "_replace" and isinstance(obj, Instance):

            def replace(m, args, named):
                return (yield from m.create(obj.cls, [], {**obj.attrs, **named}))

            return Bound("_replace", replace, (obj,))
        if name == "_make" and isinstance(obj, Class):

            def make(m, args, named):
                items = yield from m.unpack(args[0])
                if items is None:
                    raise Stop("undecided members of a named tuple")
                return (yield from m.create(obj, items, {}))

            return Bound("_make", make, (obj,))
        if isinstance(obj, Class) and name in names:
            return Unknown(why="field descriptor")
        return MISSING

    def record_text(self, obj):
        record = obj.cls.record
        self.fresh(record)
        for f in record["fields"]:
            if f["repr"] and f["name"] in obj.attrs:
                yield from self.text(obj.attrs[f["name"]], "__repr__")
        return Unknown("str", "generated text")

    def member_text(self, obj, how):
        name, real = obj.attrs["_name_"], {c.real for c in obj.cls.order if isinstance(c, Outer)}
        if how == "__str__" and (enum.StrEnum in real or enum.IntEnum in real):
            return str(obj.payload) if plain(obj.payload) else Unknown("str", "member")
        if how == "__str__":
            return f"{obj.cls.name}.{name}"
        return Unknown("str", "text of a member")

    def class_item(self, cls, index):
        """Class[index]: an enumeration member or a generic alias."""
        found = yield from self.call_special(cls, "__getitem__", [index])
        if found is not MISSING:
            return found
        if cls.members is not None:
            if not isinstance(index, str):
                raise Stop("undecided name of a member")
            self.visit(cls, index)
            if index not in cls.members:
                raise self.error(KeyError, index)
            return cls.members[index]
        found = self.find(cls, "__class_getitem__")
        if found is not None and found[0] not in (SLOT, MISSING):
            fn = found[0].function if isinstance(found[0], Descriptor) else found[0]
            return (yield from self.call(Method(fn, cls), [index]))
        if self.parameters(cls) != len(self.listed(index)):
            raise Stop("members of a generic class")
        return Native("alias", origin=cls, args=self.listed(index), union=False)

    def parameters(self, cls):
        """The number of type parameters of a class. None: not a plain list of variables."""
        if cls.node is None:
            return None
        if cls.node.type_params:
            plainly = all(isinstance(p, ast.TypeVar) for p in cls.node.type_params)
            return len(cls.node.type_params) if plainly else None
        for b in cls.node.bases:
            if isinstance(b, ast.Subscript):
                name = getattr(b.value, "attr", getattr(b.value, "id", ""))
                items = b.slice.elts if isinstance(b.slice, ast.Tuple) else [b.slice]
                if name in ("Generic", "Protocol"):
                    return len(items)
        known = [c for c in cls.bases if isinstance(c, Class)]
        return self.parameters(known[0]) if len(cls.bases) == 1 == len(known) else None

    # Decorators -------------------------------------------------------------------------------

    def decorate_class(self, d, value, cls):
        if isinstance(d, Native) and d.kind == "mark":
            marks = cls.names.get("pytestmark", MISSING)
            old = [] if marks is MISSING else (yield from self.unpack(marks))
            cls.names["pytestmark"] = Listing([*old, d])
            return value
        return (yield from self.call(d, [value]))

    def decorate(self, d, value, fn):
        """Apply a decorator to a function."""
        if isinstance(d, (Outer, Unknown)) and self.collected(fn) and value is not MISSING:
            known = isinstance(d, Outer) and d.real is not MISSING or self.has_rule(d)
            if not known:
                name = d.name if isinstance(d, Outer) else d.why
                self.restless("applies an outside decorator")
                self.assumed["decorator", name] = None
                self.expose(value)
                return Native("wrapped", function=value, name=name)
        found = yield from self.call(d, [value])
        if found is value or not self.collected(fn):
            return found
        if isinstance(found, Unknown) and not captured(found):
            self.assumed["decorator", found.why] = None
            return Native("wrapped", function=value, name=found.why)
        return found

    def collected(self, fn):
        """The runner itself calls this function."""
        return isinstance(fn, Function) and fn.name.startswith("test") and not fn.name == "test"


MARKERS = {"typing.ClassVar", "dataclasses.InitVar", "dataclasses.KW_ONLY"}


def direct(cls):
    return [b.real for b in cls.bases if isinstance(b, Outer)]

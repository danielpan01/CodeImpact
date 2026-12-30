"""Creation of classes: metaclasses, slots, abstract methods, enums and tuple classes."""

import abc
import ast
import enum
import keyword

from scripts.reach_check_source import mangled
from scripts.reach_check_values import (
    MISSING,
    Cached,
    ClassMethod,
    Cls,
    Digest,
    Func,
    Generic,
    Inst,
    Lst,
    Member,
    Native,
    Out,
    Prim,
    Prop,
    Slot,
    Static,
    Stop,
    Tup,
    native,
)

OBJECT = native(object)
OPEN_BASES = ("object", "ABC", "Generic", "Protocol")
EXTENDABLE = (int, float, complex, str, bytes, bytearray, list, dict, set, frozenset, tuple)
SOLID = (*EXTENDABLE, BaseException)  # no class can have two of these as bases
SUBCLASSED = 1 << 10  # the flag of types that can be a base class
HIDDEN = ("__module__", "__qualname__", "__doc__", "__annotations__")


class Kinds:
    """What `class` statements and type() create."""

    def resolve_bases(self, bases, ns):
        """Subscripted bases stand for their origins. Generic and Protocol add no attribute."""
        made = []
        for base in bases:
            if type(base) is Generic:
                base = base.origin
            if type(base) is Out and base.path in ("typing.Generic", "typing.Protocol"):
                continue
            if base not in made or type(base) is Cls:
                made.append(base)
        return made or [OBJECT]

    def create_class(self, name, code, module, bases, ns, keywords, extra, tags):
        """Everything between the end of a class body and its decorators."""
        info = {"code": code, "module": module, "extra": extra, "tags": tags or {}}
        shapes = [b.path for b in bases if type(b) is Out and b.path in SHAPES]
        if shapes:
            return self.shaped_class(shapes[0], name, bases, ns, info)
        given = keywords.pop("metaclass", None)
        if type(given) is Native and issubclass(given.host, abc.ABCMeta):
            extra["abc"] = True
        meta = self.metaclass(given, bases)
        if type(meta) is not Cls:
            return self.make_class(name, bases, ns, keywords, info, None)
        raw, owner, _ = self.lookup(meta, "__prepare__")
        if type(owner) is Cls:
            raise Stop("a metaclass prepares its own namespace")
        self.building.append((name, info))
        try:
            table = self.dictionary({"__module__": module.name, "__qualname__": code.title, **ns})
            return self.call(meta, [name, Tup(bases), table], keywords)
        finally:
            self.building.pop()

    def undecided_bases(self, bases):
        """A class over a base that an outside call returned leans on that call alone.

        Inside an expected failure the statement can be the one that fails.
        """
        if self.expecting and self.live:
            if any(type(b) is Out and b.path is None and b.host is MISSING for b in bases):
                self.may_fail("opaque", "class", True)

    def metaclass(self, given, bases):
        """The most derived metaclass of the captured source, or None."""
        found = [given] if given is not None else []
        found += [b.meta for b in bases if type(b) is Cls and b.meta is not None]
        best = None
        for meta in found:
            if type(meta) in (Native, Out):
                self.handed = self.handed or type(meta) is Out  # it sees the new class
                continue
            if type(meta) is not Cls:
                raise Stop("a metaclass that is not a class")
            if best is None or best in meta.mro:
                best = meta
        return best

    def new_class(self, meta, args, kwargs):
        """type.__new__ with a name, bases and a namespace."""
        if len(args) != 3:
            self.reject("type.__new__()")
        name, bases, table = args
        name, table = self.attribute_name(name), self.table(table)
        if type(bases) is not Tup or table is None or table.open:
            raise Stop("a class with undecided parts")
        ns = {k: v for k, (_, v) in table.data.items()}
        info = {**self.plain_info(), "qual": ns.get("__qualname__", name)}
        if self.building and self.building[-1][0] == name:
            info.update(self.building[-1][1])
        for hidden in HIDDEN:
            ns.pop(hidden, None)
        bases = self.resolve_bases(bases.items, ns)
        return self.make_class(name, bases, ns, kwargs, info, meta if type(meta) is Cls else None)

    def sound(self, cls, ns):
        """Where the program handles a failing class statement, only plain classes are followed."""
        natives = [k.host for k in cls.mro if type(k) is Native]
        body = cls.code.node.body if cls.code is not None else ()
        rows = [t for s in body if isinstance(s, ast.Assign) for t in s.targets]
        names = [t.id for t in rows if isinstance(t, ast.Name)]
        members = any(issubclass(host, enum.Enum) for host in natives)
        if members and len(set(names)) < len(names):
            raise Stop("an enum that binds a name twice")
        if not (self.caught(TypeError) or self.caught(ValueError)):
            return
        extended = [h for h in natives if h not in (object, abc.ABC)]
        errors = all(issubclass(h, BaseException) for h in extended)
        plain = errors or (len(extended) == 1 and extended[0] in EXTENDABLE)
        if not plain or cls.meta is not None or "__slots__" in ns:
            raise Stop("a class statement that can fail")

    def plain_info(self):
        """The origin of a class that no class statement defines."""
        frame = self.captured() or self.frame
        return {"code": None, "module": frame.module, "extra": {"doc": None}, "tags": {}}

    def make_class(self, name, bases, ns, keywords, info, meta):
        if "__subclasshook__" in ns and not self.frame_is_library():
            raise Stop("a class decides with its own code which classes belong to it")
        code, module = info["code"], info["module"]
        qual = code.qual if code is not None else info.get("qual", name)
        cls = Cls(name, qual, module, tuple(bases) or (OBJECT,), ns)
        self.classes.append(cls)
        for base in cls.bases:
            if type(base) not in (Cls, Native, Out):
                self.reject("the bases of a class")
            if type(base) is Native and not base.host.__flags__ & SUBCLASSED:
                self.fail(TypeError, f"type '{base.name}' is not an acceptable base type")
        cls.mro, cls.meta, cls.code = self.linearize(cls), meta, code
        if sum(type(k) is Native and k.host in SOLID for k in cls.mro) > 1:
            raise Stop("built-in base classes with different layouts")
        cls.library, cls.tags, cls.extra = module.library, info["tags"], info["extra"]
        if not module.library:
            self.sound(cls, ns)
        for special in ("__init_subclass__", "__class_getitem__"):
            if type(ns.get(special)) is Func:
                ns[special] = ClassMethod(ns[special])
        if type(ns.get("__new__")) is Func:
            ns["__new__"] = Static(ns["__new__"])
        if "__eq__" in ns and "__hash__" not in ns:
            ns["__hash__"] = None
        self.declare_slots(cls)
        self.declare_protocol(cls)
        if any(type(k) is Native and issubclass(k.host, enum.Enum) for k in cls.mro):
            self.declare_enum(cls)
        cls.abstract = self.abstract_names(cls)
        for base in cls.bases:
            if type(base) is Cls:
                base.children.append(cls)
        for key, value in list(ns.items()):
            if type(value) is Cached:
                value.name = key
            elif type(value) is Inst:
                found = self.special(value, "__set_name__")
                if found is not MISSING and type(found) is not Out:
                    self.call(found, [cls, key], {})
        raw, owner, op = self.search(cls.mro[1:], "__init_subclass__")
        if type(owner) is Cls:
            self.arrive(op)
            self.call(self.bound(raw, None, cls), [], keywords)
        elif keywords and owner is OBJECT:
            self.reject(f"the keywords of class {name}")
        return cls

    def declare_slots(self, cls):
        names = cls.ns.get("__slots__")
        if names is None:
            return
        items = [names] if type(names) is str else self.collect(names)[0]
        for name in items:
            if type(name) is str and name not in ("__dict__", "__weakref__"):
                name = mangled(name, cls.name)
                cls.ns.setdefault(name, Member(name))
        others = [k for k in cls.mro[1:] if not self.has_no_dict(k)]
        cls.extra["closed"] = not others and "__dict__" not in items

    def has_no_dict(self, cls):
        if type(cls) is Cls:
            return cls.extra.get("closed", False)
        return type(cls) is Native and cls.name in OPEN_BASES

    def declare_protocol(self, cls):
        if any(type(b) is Native and b.name == "Protocol" for b in cls.bases):
            names = [n for n in cls.ns if n not in HIDDEN and not n.startswith("_abc_")]
            names += [n for n, _, _ in cls.extra.get("annotations", ())]
            skipped = ("__slots__", "__hash__", "__init__")
            cls.extra["protocol"] = [n for n in dict.fromkeys(names) if n not in skipped]

    def abstract_names(self, cls):
        """The names that keep a class of an ABCMeta hierarchy from being instantiated."""
        native_bases = [k for k in cls.mro if type(k) is Native and isinstance(k.host, abc.ABCMeta)]
        metas = self.mro(cls.meta) if cls.meta is not None else ()
        if not native_bases and not any(type(k) is Native and k.name == "ABCMeta" for k in metas):
            if not any(type(k) is Cls and k.extra.get("abc") for k in cls.mro):
                return frozenset()
        cls.extra["abc"] = True
        names = {n for n, v in cls.ns.items() if self.is_abstract(v)}
        for base in cls.mro[1:]:
            if type(base) is Cls:
                names |= base.abstract
            elif type(base) is Native:
                names |= getattr(base.host, "__abstractmethods__", frozenset())
        return frozenset(n for n in names if self.is_abstract(self.lookup(cls, n)[0]))

    def is_abstract(self, raw):
        kind = type(raw)
        if kind in (Func, Prim):
            return raw.attrs.get("__isabstractmethod__") is True
        if kind is Prop:
            return any(self.is_abstract(x) for x in (raw.get, raw.set, raw.delete))
        if kind in (Static, ClassMethod, Cached):
            return self.is_abstract(raw.func)
        if kind is Slot:
            return bool(getattr(vars(raw.owner.host)[raw.name], "__isabstractmethod__", False))
        return False

    # Enumerations.

    def declare_enum(self, cls):
        members, last = {}, []
        for base in cls.mro[1:]:
            if type(base) is Cls and base.extra.get("enum"):
                self.fail(TypeError, f"{cls.name} cannot extend {base.name}")
        ignored = cls.ns.get("_ignore_", ())
        ignored = ignored.split() if type(ignored) is str else getattr(ignored, "items", ())
        cls.extra["enum"] = members
        for name, value in list(cls.ns.items()):
            dunder = name.startswith("_") and name.endswith("_")
            private = name.startswith(f"_{cls.name.lstrip('_')}__")
            if dunder or private or name in ignored or self.is_descriptor(value):
                continue
            value = self.next_value(cls, name, value, last)
            member = self.enum_member(cls, name, value)
            for other in members.values():
                same = self.same(other.attrs["_value_"], member.attrs["_value_"])
                if type(same) is not Out and self.truth(same):
                    member = other
                    break
            members[name] = cls.ns[name] = member
            last.append(member.attrs["_value_"])

    def x_unique(self, args, kwargs):
        """enum.unique()"""
        cls = args[0]
        if type(cls) is Cls and len({id(m) for m in cls.extra.get("enum", {}).values()}) < len(
            cls.extra.get("enum", {})
        ):
            self.fail(ValueError, f"duplicate values found in {cls.name}")
        return cls

    def is_descriptor(self, value):
        if type(value) in (Func, Prop, Static, ClassMethod, Cached, Member, Prim):
            return True
        return type(value) is Inst and self.lookup(value.cls, "__get__")[0] is not MISSING

    def next_value(self, cls, name, value, last):
        """Replace enum.auto() by the generated value."""
        if type(value) is Tup and any(self.is_auto(x) for x in value.items):
            return Tup(self.next_value(cls, name, x, last) for x in value.items)
        if not self.is_auto(value):
            return value
        raw, owner, _ = self.lookup(cls, "_generate_next_value_")
        if type(owner) is Cls:
            function = raw.func if type(raw) is Static else raw
            return self.call(function, [name, 1, len(last), Lst(last)], {})
        kinds = [k.host for k in cls.mro if type(k) is Native]
        numbers = [v for v in last if type(v) is int]
        if any(issubclass(k, enum.Flag) for k in kinds):
            return 1 << max(numbers, default=0).bit_length()
        if any(k.__name__ == "StrEnum" for k in kinds):
            return name.lower()
        return max(numbers) + 1 if numbers else 1

    def is_auto(self, value):
        return type(value) is Inst and type(value.cls) is Native and value.cls.host is enum.auto

    def enum_member(self, cls, name, value):
        args = list(value.items) if type(value) is Tup else [value]
        raw, owner, _ = self.lookup(cls, "__new__")
        base = self.layout(cls)
        if type(owner) is Cls:
            member = self.call(raw.func if type(raw) is Static else raw, [cls, *args], {})
            if type(member) is not Inst:
                raise Stop("an enum member of another class")
            known = member.attrs.get("_value_", MISSING)
            if known is MISSING:
                known = value if base is None else member.payload
        elif base is not None:
            member = Inst(cls, payload=self.build(native(base), args, {}))
            known = member.payload
        else:
            member, known = Inst(cls), value
        member.attrs.update(_name_=name, _value_=known, name=name, value=known)
        raw, owner, _ = self.lookup(cls, "__init__")
        if type(owner) is Cls:
            self.call(self.bound(raw, member, cls), args, {})
            member.attrs["value"] = member.attrs["_value_"]
        return member

    def enum_call(self, cls, args, kwargs):
        """Look a member up by its value."""
        members = cls.extra["enum"]
        if not members:
            return self.functional_enum(cls, args, kwargs)
        value = self.named_argument(args, kwargs, 0, "value", MISSING)
        if len(args) > 1:
            value = Tup(args)
        if type(value) is Inst and value.cls is cls:
            return value
        if type(value) is Out:
            self.assume("opaque", "call")
            return self.outcome(f"{cls.name}()", cls)
        for member in members.values():
            if self.truth(self.same(member.attrs["_value_"], value)):
                return member
        if self.is_flag(cls) and type(value) is int:
            return self.flag_member(cls, value)
        raw, owner, op = self.lookup(cls, "_missing_")
        self.arrive(op)
        if type(owner) is Cls:
            found = self.call(self.bound(raw, None, cls), [value], {})
            if found is not None:
                return found
        shown = self.show(value)
        text = f"{shown} is not a valid {cls.qual}" if type(shown) is str else shown
        return self.fail(ValueError, text)

    def functional_enum(self, cls, args, kwargs):
        """Color = Enum("Color", "RED GREEN")"""
        name, names = args[0], self.named_argument(args, kwargs, 1, "names")
        if type(name) is not str or names is None:
            self.reject("an enum without members")
        if type(names) is str:
            names = Lst(names.replace(",", " ").split())
        ns, start, table = {}, kwargs.get("start", 1), self.table(names)
        rows = [Tup(p) for p in table.data.values()] if table else self.collect(names)[0]
        for index, row in enumerate(rows):
            if type(row) in (Tup, Lst):
                ns[row.items[0]] = row.items[1]
            else:
                ns[row] = index + start
        bases = [cls] if kwargs.get("type") is None else [kwargs["type"], cls]
        return self.make_class(name, bases, ns, {}, self.plain_info(), None)

    def is_member(self, value):
        return type(value.cls) is Cls and "enum" in value.cls.extra

    def is_flag(self, cls):
        return any(type(k) is Native and issubclass(k.host, enum.Flag) for k in self.mro(cls))

    def flag_member(self, cls, value):
        """One object for every combination of flags."""
        for member in cls.extra["enum"].values():
            if member.attrs["_value_"] == value:
                return member
        known = cls.extra.setdefault("flags", {})
        if value not in known:
            names = [
                n
                for n, m in cls.extra["enum"].items()
                if type(m.attrs["_value_"]) is int and m.attrs["_value_"] & value
            ]
            name = "|".join(names) or None
            made = Inst(cls, payload=value if self.layout(cls) is int else None)
            made.attrs.update(_name_=name, _value_=value, name=name, value=value)
            known[value] = made
        return known[value]

    def flag_operation(self, sign, a, b):
        """Combine two flags of one class, or return MISSING."""
        cls = a.cls if type(a) is Inst and self.is_flag(a.cls) else getattr(b, "cls", None)
        if type(cls) is not Cls or "enum" not in cls.extra or not self.is_flag(cls):
            return MISSING
        row = [x.attrs["_value_"] if type(x) is Inst and x.cls is cls else x for x in (a, b)]
        if sign not in ("|", "&", "^") or not all(type(x) is int for x in row):
            return MISSING
        value = {"|": row[0] | row[1], "&": row[0] & row[1], "^": row[0] ^ row[1]}[sign]
        return self.flag_member(cls, value)

    def flag_inverse(self, value):
        every = 0
        for member in value.cls.extra["enum"].values():
            if type(member.attrs["_value_"]) is int:
                every |= member.attrs["_value_"]
        return self.flag_member(value.cls, every & ~value.attrs["_value_"])

    def enum_text(self, value):
        """str() of a member. Mixed-in numbers changed their text between releases."""
        cls, name = value.cls, value.attrs["_name_"]
        kinds = {k.host.__name__ for k in cls.mro if type(k) is Native}
        if "StrEnum" in kinds:
            return value.attrs["_value_"]
        if kinds & {"IntEnum", "IntFlag"}:
            return self.outcome(f"str({cls.name}.{name})", str)
        return f"{cls.name}.{name}"

    def enum_method(self, name, receiver, args, kwargs):
        if name == "__str__":
            return self.enum_text(receiver)
        if name == "__repr__":
            shown = self.show(receiver.attrs["_value_"])
            if type(shown) is Out:
                return shown
            return f"<{receiver.cls.name}.{receiver.attrs['_name_']}: {shown}>"
        if name == "__hash__":
            return Digest(("id", id(receiver)))
        if name == "__format__":
            return self.format_value(receiver, args[0])
        if name in ("__or__", "__and__", "__xor__", "__ror__", "__rand__", "__rxor__"):
            sign = {"or": "|", "and": "&", "xor": "^"}[name.strip("_").removeprefix("r")]
            return self.flag_operation(sign, receiver, args[0])
        if name == "__contains__":
            mine, other = receiver.attrs["_value_"], args[0].attrs["_value_"]
            return mine & other == other
        return self.object_call(name, receiver, args, kwargs)

    # Tuple classes.

    def b_namedtuple(self, args, kwargs):
        """collections.namedtuple"""
        name = self.attribute_name(self.named_argument(args, kwargs, 0, "typename"))
        fields = self.named_argument(args, kwargs, 1, "field_names")
        if type(fields) is str:
            names = fields.replace(",", " ").split()
        else:
            names = [self.attribute_name(self.text(x)) for x in self.collect(fields)[0]]
        if self.truth(kwargs.get("rename", False)):
            seen = set()
            for index, field in enumerate(names):
                bad = not field.isidentifier() or keyword.iskeyword(field) or field[0] == "_"
                names[index] = f"_{index}" if bad or field in seen else field
                seen.add(field)
        given = kwargs.get("defaults")
        items = self.collect(given)[0] if given is not None else []
        defaults = dict(zip(names[len(names) - len(items) :], items, strict=True))
        return self.tuple_class(name, names, defaults, {}, [], self.plain_info())

    def tuple_class(self, name, names, defaults, ns, bases, info):
        for field in names:
            if not field.isidentifier() or keyword.iskeyword(field):
                self.fail(ValueError, self.outcome(f"the field name {field}", str))
        if len(set(names)) != len(names):
            self.fail(ValueError, "Encountered duplicate field name")

        def create(machine, args, kwargs):
            cls, args, row = args[0], args[1:], {}
            if len(args) > len(names):
                machine.reject(f"too many arguments for {name}()")
            row.update(zip(names, args, strict=False))
            for key, value in kwargs.items():
                if key not in names or key in row:
                    machine.reject(f"the keyword {key} of {name}()")
                row[key] = value
            for key in names:
                if key not in row:
                    machine.arrive(info["tags"].get(key))
                    if key not in defaults:
                        machine.reject(f"a missing argument of {name}()")
                    row[key] = defaults[key]
            return Inst(cls, payload=Tup(row[key] for key in names))

        def make(machine, args, kwargs):
            items, loose = machine.collect(args[1])
            if loose:
                raise Stop(f"undecided items for {name}._make()")
            return create(machine, [args[0], *items], {})

        def replace(machine, args, kwargs):
            row = dict(zip(names, args[0].payload.items, strict=True))
            for key in kwargs:
                if key not in row:
                    machine.fail(ValueError, f"Got unexpected field names: [{key!r}]")
            row.update(kwargs)
            return Inst(args[0].cls, payload=Tup(row.values()))

        def show(machine, args, kwargs):
            parts = [machine.show(x) for x in args[0].payload.items]
            if any(type(p) is Out for p in parts):
                return machine.outcome(f"repr({name})", str)
            pairs = ", ".join(f"{n}={p}" for n, p in zip(names, parts, strict=True))
            return f"{args[0].cls.name}({pairs})"

        def as_dict(machine, args, kwargs):
            return machine.dictionary(dict(zip(names, args[0].payload.items, strict=True)))

        own = {
            "__slots__": Tup(),
            "_fields": Tup(names),
            "_field_defaults": self.dictionary(defaults),
            "__match_args__": Tup(names),
            "__new__": Static(Prim("__new__", create)),
            "_make": ClassMethod(Prim("_make", make)),
            "_replace": Prim("_replace", replace, True),
            "__repr__": Prim("__repr__", show, True),
            "_asdict": Prim("_asdict", as_dict, True),
            **{field: Member(field, index) for index, field in enumerate(names)},
        }
        ns = {**own, **{k: v for k, v in ns.items() if k not in names}}
        return self.make_class(name, [native(tuple), *bases], ns, {}, info, None)

    def shaped_class(self, shape, name, bases, ns, info):
        """class P(NamedTuple) and class D(TypedDict)"""
        if not self.frame_is_library() and (self.caught(TypeError) or self.caught(ValueError)):
            raise Stop("a class statement that can fail")
        if shape.endswith("TypedDict"):
            return self.make_class(name, [native(dict)], {}, {}, info, None)
        names = [n for n, _, _ in info["extra"].get("annotations", ())]
        defaults = {n: ns[n] for n in names if n in ns}
        rest = [b for b in bases if not (type(b) is Out and b.path in SHAPES)]
        return self.tuple_class(name, names, defaults, ns, rest, info)

    def typed_tuple(self, args, kwargs):
        """typing.NamedTuple("P", [("x", int)])"""
        rows = self.collect(self.named_argument(args, kwargs, 1, "fields", Lst()))[0]
        names = [self.collect(row)[0][0] for row in rows]
        return self.b_namedtuple([args[0], Lst(names)], {})

    def typed_dict(self, args, kwargs):
        return self.make_class(args[0], [native(dict)], {}, {}, self.plain_info(), None)


SHAPES = {
    "typing.NamedTuple": Kinds.typed_tuple,
    "typing.TypedDict": Kinds.typed_dict,
    "typing_extensions.NamedTuple": Kinds.typed_tuple,
    "typing_extensions.TypedDict": Kinds.typed_dict,
}

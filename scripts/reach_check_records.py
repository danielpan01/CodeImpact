"""Dataclasses and copies of modeled objects."""

import ast
import dataclasses

from scripts.reach_check_values import (
    MISSING,
    PLAIN,
    Cls,
    Dct,
    Digest,
    Gen,
    Host,
    Inst,
    Lst,
    Mod,
    Native,
    Out,
    Prim,
    Raised,
    St,
    Stop,
    Tup,
    native,
)

FIELD = native(dataclasses.Field)
ORDER = {"__lt__": "<", "__le__": "<=", "__gt__": ">", "__ge__": ">="}


class Records:
    """The functions of the dataclasses and copy modules."""

    def b_dataclass(self, args, kwargs):
        options = {k: self.truth(v) for k, v in kwargs.items() if k != "cls"}
        if args and args[0] is not None:
            return self.process_dataclass(args[0], options)
        return Prim("dataclass", lambda m, a, k: m.process_dataclass(a[0], options))

    def b_field(self, args, kwargs):
        none = self.standard("dataclasses.MISSING")
        value = Inst(FIELD, {"name": None, "type": None, "default": none, "default_factory": none})
        value.attrs.update(init=True, repr=True, hash=None, compare=True, metadata=Dct())
        value.attrs["kw_only"] = none
        for name, item in kwargs.items():
            if name not in value.attrs:
                self.reject(f"the keyword {name} of field()")
            value.attrs[name] = item
        if {"default", "default_factory"} <= kwargs.keys():
            self.fail(ValueError, "cannot specify both default and default_factory")
        return value

    def process_dataclass(self, cls, options):
        if type(cls) is not Cls:
            return cls
        none, fields = self.standard("dataclasses.MISSING"), {}
        for base in reversed(cls.mro[1:]):
            if type(base) is Cls:
                fields.update(base.extra.get("fields", {}))
        only = options.get("kw_only", False)
        for name, node, frame in cls.extra.get("annotations", ()):
            kind = self.field_kind(node)
            only = only or kind == "KW_ONLY"
            if kind in ("KW_ONLY", "ClassVar"):
                continue
            default = cls.ns.get(name, none)
            if type(default) is Inst and default.cls is FIELD:
                item = default
                if item.attrs["default"] is none:
                    del cls.ns[name]
                else:
                    cls.ns[name] = item.attrs["default"]
            else:
                item = self.b_field([], {"default": default})
            plain = item.attrs["default"]
            if type(plain) in (Lst, Dct, St) and not getattr(plain, "frozen", False):
                shown = {Lst: "list", Dct: "dict", St: "set"}[type(item.attrs["default"])]
                text = f"mutable default <class '{shown}'> for field {name} is not allowed: "
                self.fail(ValueError, text + "use default_factory")
            if type(plain) is Inst and self.lookup(plain.cls, "__hash__")[0] is None:
                raise Stop("an unhashable default of a data class differs between releases")
            if item.attrs["kw_only"] is none:
                item.attrs["kw_only"] = only
            item.attrs.update({"name": name, "type": self.annotation(node, frame)})
            item.attrs.update({" owner": cls, " kind": kind})
            fields[name] = item
        cls.extra["fields"] = fields
        given = None
        for item in fields.values():
            if not self.truth(item.attrs["init"]) or self.truth(item.attrs["kw_only"]):
                continue
            if self.has_default(item):
                given = item
            elif given is not None:
                text = f"non-default argument '{item.attrs['name']}' follows default argument"
                self.fail(TypeError, text)
        self.add_methods(cls, fields, options)
        return cls

    def field_kind(self, node):
        """ClassVar, InitVar, KW_ONLY or an ordinary field."""
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            try:
                node = ast.parse(node.value, mode="eval").body
            except SyntaxError:
                return "field"
        if isinstance(node, ast.Subscript):
            node = node.value
        name = getattr(node, "attr", None) or getattr(node, "id", None)
        return name if name in ("ClassVar", "InitVar", "KW_ONLY") else "field"

    def has_default(self, item):
        none = self.standard("dataclasses.MISSING")
        return item.attrs["default"] is not none or item.attrs["default_factory"] is not none

    def compares_itself(self, value):
        """Whether `value == value` runs code or can be false. Up to 3.12 `==` leaves it out."""
        if type(value) is Inst:
            return self.special(value, "__eq__") is not MISSING
        return type(value) is Out or (type(value) is float and value != value)

    def add_methods(self, cls, fields, options):
        plain = [f for f in fields.values() if f.attrs[" kind"] == "field"]
        frozen, equal = options.get("frozen", False), options.get("eq", True)
        cls.extra["frozen"] = frozen is True

        def add(name, run):
            if name not in cls.ns:
                cls.ns[name] = Prim(name, run, True)

        def compared(machine, value):
            names = [f.attrs["name"] for f in plain if machine.truth(f.attrs["compare"])]
            return Tup(machine.get(value, n) for n in names)

        def show(machine, args, kwargs):
            names = [f.attrs["name"] for f in plain if machine.truth(f.attrs["repr"])]
            parts = [machine.show(machine.get(args[0], n)) for n in names]
            if any(type(p) is Out for p in parts):
                return machine.outcome(f"repr({cls.name})", str)
            pairs = ", ".join(f"{n}={p}" for n, p in zip(names, parts, strict=True))
            return f"{machine.class_data(args[0].cls, '__qualname__')}({pairs})"

        def equals(machine, args, kwargs):
            if type(args[1]) is not Inst or args[0].cls is not args[1].cls:
                return NotImplemented
            one, two = (compared(machine, a) for a in args)
            same = [x for x, y in zip(one.items, two.items, strict=True) if x is y]
            if any(machine.compares_itself(x) for x in same):
                raise Stop("the comparison of a data class differs between releases")
            return machine.compare_rows("==", one, two)

        def number(machine, args, kwargs):
            chosen = [
                f.attrs["name"]
                for f in plain
                if machine.truth(f.attrs["compare" if f.attrs["hash"] is None else "hash"])
            ]
            return Digest(machine.key(Tup(machine.get(args[0], n) for n in chosen)))

        def refuse(verb, name):
            def run(machine, args, kwargs):
                if args[0].cls is cls or args[1] in fields:
                    text = f"cannot {verb} field {args[1]!r}"
                    raise Raised(machine.exception(dataclasses.FrozenInstanceError, text))
                return machine.object_call(name, args[0], args[1:], kwargs)

            return run

        def ordered(sign):
            def run(machine, args, kwargs):
                if type(args[1]) is not Inst or args[0].cls is not args[1].cls:
                    return NotImplemented
                return machine.compare_rows(sign, *(compared(machine, a) for a in args))

            return run

        if options.get("init", True):
            add("__init__", lambda m, a, k: m.initialize_fields(cls, fields, frozen, a, k))
        if options.get("repr", True):
            add("__repr__", show)
        explicit = cls.ns.get("__hash__", MISSING)
        explicit = explicit is not MISSING and not (explicit is None and "__eq__" in cls.ns)
        if equal:
            add("__eq__", equals)
        for name, sign in ORDER.items() if options.get("order") else ():
            add(name, ordered(sign))
        if frozen:
            add("__setattr__", refuse("assign to", "__setattr__"))
            add("__delattr__", refuse("delete", "__delattr__"))
        if options.get("unsafe_hash") or (equal and frozen):
            if not explicit:
                cls.ns["__hash__"] = Prim("__hash__", number, True)
        elif equal and not explicit:
            cls.ns["__hash__"] = None
        if options.get("match_args", True):
            names = [f.attrs["name"] for f in fields.values() if self.truth(f.attrs["init"])]
            cls.ns.setdefault("__match_args__", Tup(names))
        cls.ns["__dataclass_fields__"] = self.dictionary(fields)

    def initialize_fields(self, cls, fields, frozen, args, kwargs):
        """The generated __init__. A changed default counts when it is used."""
        value, args = args[0], args[1:]
        taken = [f for f in fields.values() if self.truth(f.attrs["init"])]
        plain = [f.attrs["name"] for f in taken if not self.truth(f.attrs["kw_only"])]
        named = {f.attrs["name"] for f in taken}
        if len(args) > len(plain):
            self.reject(f"too many arguments for {cls.name}()")
        row = dict(zip(plain, args, strict=False))
        for name, item in kwargs.items():
            if name not in named or name in row:
                self.reject(f"the keyword {name} of {cls.name}()")
            row[name] = item
        for item in taken:
            name = item.attrs["name"]
            if name not in row:
                self.arrive(item.attrs[" owner"].tags.get(name))
                if not self.has_default(item):
                    self.reject(f"a missing argument of {cls.name}()")
        none, late = self.standard("dataclasses.MISSING"), []
        for item in fields.values():
            name, factory = item.attrs["name"], item.attrs["default_factory"]
            if name in row:
                found = row[name]
            elif factory is not none:
                found = self.call(factory, [], {})
            elif self.truth(item.attrs["init"]):
                found = item.attrs["default"]
            else:
                continue
            if item.attrs[" kind"] == "InitVar":
                late.append(found)
            elif frozen:
                value.attrs[name] = found
            else:
                self.put(value, name, found)
        after = self.find(value, "__post_init__")
        if after is not MISSING:
            self.call(after, late, {})

    def fields_of(self, value):
        cls = value if type(value) is Cls else getattr(value, "cls", None)
        for base in self.mro(cls) if type(cls) is Cls else ():
            if type(base) is Cls and "fields" in base.extra:
                return base.extra["fields"]
        return None

    def b_fields(self, args, kwargs):
        if type(args[0]) is Out:
            return self.outcome("fields()", tuple)
        found = self.fields_of(args[0])
        if found is None:
            self.fail(TypeError, "must be called with a dataclass type or instance")
        return Tup(f for f in found.values() if f.attrs[" kind"] == "field")

    def b_is_dataclass(self, args, kwargs):
        if type(args[0]) is Out:
            return self.outcome("is_dataclass()", bool)
        return self.fields_of(args[0]) is not None

    def b_replace(self, args, kwargs):
        """dataclasses.replace"""
        value, changes = args[0], dict(kwargs)
        if type(value) in (Cls, Native) or self.fields_of(value) is None:
            self.fail(TypeError, "replace() should be called on dataclass instances")
        for item in (self.fields_of(value) or {}).values():
            name = item.attrs["name"]
            if not self.truth(item.attrs["init"]):
                if name in changes:
                    self.fail(ValueError, self.outcome(f"field {name} has init=False", str))
            elif name not in changes and item.attrs[" kind"] == "field":
                changes[name] = self.get(value, name)
        return self.call(value.cls, [], changes)

    def b_asdict(self, args, kwargs):
        if self.fields_of(args[0]) is None or type(args[0]) is not Inst:
            self.fail(TypeError, "asdict() should be called on dataclass instances")
        factory = self.named_argument(args, kwargs, 1, "dict_factory")
        return self.unfolded(args[0], factory, True)

    def b_astuple(self, args, kwargs):
        return self.unfolded(args[0], self.named_argument(args, kwargs, 1, "tuple_factory"), False)

    def unfolded(self, value, factory, named):
        kind = type(value)
        if kind is Inst and self.fields_of(value) is not None:
            names = [f.attrs["name"] for f in self.b_fields([value], {}).items]
            rows = [(n, self.unfolded(self.get(value, n), factory, named)) for n in names]
            if factory is not None:
                return self.call(factory, [Lst(Tup(r) if named else r[1] for r in rows)], {})
            return self.dictionary(dict(rows)) if named else Tup(v for _, v in rows)
        if kind in (Lst, Tup):
            made = [self.unfolded(x, factory, named) for x in value.items]
            return Lst(made, value.open) if kind is Lst else Tup(made)
        if kind is Dct:
            made = Dct()
            made.open = value.open
            for key, (name, item) in value.data.items():
                made.data[key] = (name, self.unfolded(item, factory, named))
            return made
        return self.b_deepcopy([value], {})

    # Copies.

    def b_copy(self, args, kwargs):
        value, kind = args[0], type(args[0])
        if kind in (Gen, Mod):
            self.fail(TypeError, "cannot pickle this object")
        if kind is Lst:
            return Lst(value.items, value.open)
        if kind is Dct:
            return self.dict_copy(value, (), {})
        if kind is St:
            return value if value.frozen else self.set_copy(value, (), {})
        if kind is Out:
            self.assume("opaque", "call")
            return self.outcome(f"copy({value.label})", value.type)
        if kind is not Inst or self.is_shared(value):
            return value
        custom = self.special(value, "__copy__")
        if custom is not MISSING:
            return self.call(custom, [], {})
        self.standard_reduction(value)
        payload = value.payload
        payload = self.b_copy([payload], {}) if type(payload) in (Lst, Dct, St) else payload
        return Inst(value.cls, dict(value.attrs), payload)

    def is_shared(self, value):
        """Enumeration members are their own copies."""
        return type(value.cls) is Cls and "enum" in value.cls.extra

    def standard_reduction(self, value):
        for name in ("__getstate__", "__setstate__", "__reduce__", "__reduce_ex__"):
            if self.special(value, name) is not MISSING:
                raise Stop(f"a copy that uses {name}")

    def b_deepcopy(self, args, kwargs):
        memo = self.named_argument(args, kwargs, 1, "memo")
        return self.deep(args[0], {}, memo if memo is not None else Dct())

    def deep(self, value, seen, memo):
        kind = type(value)
        if kind in (Gen, Mod):
            self.fail(TypeError, "cannot pickle this object")
        if kind in PLAIN or kind is Host:
            return value
        if id(value) in seen:
            return seen[id(value)]
        if kind is Out:
            if value.host is not MISSING:
                return value
            self.assume("opaque", "call")
            if value.path is not None:
                return value
            made = seen[id(value)] = self.outcome(f"deepcopy({value.label})", value.type)
            return made
        if kind is Lst:
            made = seen[id(value)] = Lst((), value.open)
            made.items.extend(self.deep(x, seen, memo) for x in value.items)
            return made
        if kind is Tup:
            made = Tup(self.deep(x, seen, memo) for x in value.items)
            same = all(a is b for a, b in zip(made.items, value.items, strict=True))
            return value if same else made
        if kind is Dct:
            made = seen[id(value)] = Dct()
            made.open = value.open
            for name, item in list(value.data.values()):
                self.store(made, self.deep(name, seen, memo), self.deep(item, seen, memo))
            return made
        if kind is St:
            made = seen[id(value)] = St(value.frozen)
            made.open = value.open
            for item in value.data.values():
                self.include(made, self.deep(item, seen, memo))
            return made
        if kind is not Inst or self.is_shared(value):
            return value
        custom = self.special(value, "__deepcopy__")
        if custom is not MISSING:
            made = seen[id(value)] = self.call(custom, [memo], {})
            return made
        self.standard_reduction(value)
        made = seen[id(value)] = Inst(value.cls)
        made.payload = None if value.payload is None else self.deep(value.payload, seen, memo)
        for name, item in list(value.attrs.items()):
            made.attrs[name] = self.deep(item, seen, memo)
        return made

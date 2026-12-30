"""A class that a project metaclass built, used as an object (section 3 of the contract)."""

import abc
import ast
import collections.abc
import types

from scripts.metaclass_reach_check_build import (
    ABSTRACT,
    CELL,
    REFUSED,
    counts_abstract,
    is_built,
    is_metaclass,
)
from scripts.reach_check_escape import parts_of
from scripts.reach_check_ops import BINARY, RICH
from scripts.reach_check_records import FIELD
from scripts.reach_check_values import (
    MISSING,
    Bound,
    ClassMethod,
    Cls,
    Func,
    Inst,
    Member,
    Native,
    Out,
    Prop,
    Raised,
    Slot,
    Space,
    St,
    Static,
    Stop,
    Super,
    Tup,
    class_of,
    native,
)

GETSET, PROXY = native(types.GetSetDescriptorType), native(types.MappingProxyType)
LATE = ("__bases__", "__mro__")  # not settled while a metaclass works


class Contents(collections.abc.Mapping):
    """The live dictionary of a class with the entries that `type.__new__` adds to it."""

    def __init__(self, cls, first, more):
        self.ns, self.first, self.more = cls.ns, first, more

    def __getitem__(self, name):
        return self.ns[name] if name in self.ns else (self.first | self.more)[name]

    def __iter__(self):
        return iter(dict.fromkeys((*self.first, *self.ns, *self.more)))

    def __len__(self):
        return len({*self.first, *self.ns, *self.more})


class ClassObjects:
    """Attributes, calls and special methods of class objects."""

    # Reading.

    def find_cls(self, cls, name):
        if not is_built(cls):
            return self.find_ordinary(cls, name)
        if name in LATE and any(s.made is cls for s in self.statements):
            raise Stop(f"{name} of a class that its metaclass still builds")
        if name == "__abstractmethods__":
            raise Stop("the abstract members of a class are read")
        raw, owner, op = self.lookup(cls.meta, name)
        if type(owner) is Cls and self.only_stores(raw):
            return self.behind_store(cls, name, raw, op)
        data = type(owner) is Cls and self.is_data(raw)
        if not data:
            held = self.lookup(cls, name)[0]
            if op is not None and held is not MISSING:
                raise Stop(f"another revision can answer {name} in the metaclass")
            if name == "__dict__":
                return Space(self.contents(cls), cls)
            if held is MISSING and type(owner) is not Cls:
                for missed in (self.lookup(cls, name)[2], op):
                    self.arrive(missed)
                if name == "register" and ABSTRACT not in cls.meta.mro:
                    return MISSING
        found = super().find_cls(cls, name)
        known = abc.ABCMeta if ABSTRACT in cls.meta.mro else type
        if found is MISSING and hasattr(known, name):
            raise Stop(f"{name} of a class")
        return found

    def find_ordinary(self, cls, name):
        """An attribute of a class whose metaclass comes from the library."""
        if cls.library or self.frame_is_library():
            return super().find_cls(cls, name)
        if name == "__class__" and self.is_open(cls):
            return self.outcome(f"type({cls.name})", type)
        if name == "__dict__":
            if "enum" in cls.extra:
                raise Stop("the dictionary of an enumeration")
            return Space(self.contents(cls), cls)
        abstract = counts_abstract(cls)
        if name == "__abstractmethods__":
            if self.is_open(cls):
                raise Stop("the abstract members of a class with an outside base")
            names = St(frozen=True)
            names.data = {n: n for n in sorted(cls.abstract)}
            return names if abstract else MISSING
        held, _, op = self.lookup(cls, name)
        if name == "register" and held is MISSING and not abstract:
            self.arrive(op)
            return MISSING
        found = super().find_cls(cls, name)
        if found is MISSING and hasattr(class_of(cls).host, name):
            raise Stop(f"{name} of a class")
        return found

    def is_open(self, cls):
        """Whether an outside base or metaclass decides the type of a captured class."""
        return not is_built(cls) and (
            "foreign" in cls.extra or any(type(k) is Out for k in cls.mro)
        )

    def only_stores(self, raw):
        """Whether an object has `__set__` or `__delete__` but no `__get__`: it takes no read."""
        return (
            type(raw) is Inst
            and self.is_data(raw)
            and self.lookup(raw.cls, "__get__")[0] is MISSING
        )

    def behind_store(self, cls, name, raw, op):
        """Read a name whose object in the metaclass only takes writes."""
        found, owner, passed = self.lookup(cls, name)
        if op is not None and found is not MISSING:
            raise Stop(f"another revision can answer {name} in the metaclass")
        self.arrive(passed)
        if found is MISSING:
            self.arrive(op)
            return raw
        if type(owner) is not Cls:
            raise Stop(f"{name} of a class")
        return self.bound(found, None, cls)

    def contents(self, cls):
        """What `cls.__dict__` shows. The annotations stay undecided, as in the namespace."""
        first, more = {}, {}
        if not is_built(cls):
            first["__module__"] = self.class_data(cls, "__module__")
            doc = cls.extra.get("doc")
            if type(doc) is str:
                first["__doc__"] = self.documented(doc)
            else:
                more["__doc__"] = doc
        if "fields" in cls.extra:
            more["__dataclass_params__"] = self.outcome("the options of a data class", None, True)
        if cls.extra.get("annotations"):
            more["__annotations__"] = self.outcome("the annotations of a class", dict, True)
        if "__slots__" not in cls.ns and all(map(self.has_no_dict, cls.mro[1:])):
            more.update({"__dict__": Inst(GETSET), "__weakref__": Inst(GETSET)})
        if counts_abstract(cls):
            for name in ("__abstractmethods__", "_abc_impl"):
                more[name] = self.outcome(f"{name} of a class", None, True)
        return Contents(cls, first, more)

    def vague(self, cls):
        return cls not in (CELL, GETSET) and super().vague(cls)

    def plain_attribute(self, value, name):
        if value.cls in (CELL, GETSET) and hasattr(value.cls.host, name):
            raise Stop(f"{name} of an object of the interpreter")
        if type(value.cls) is Cls:
            if name == "__abstractmethods__":
                raise Stop("the abstract members of a class are read")
            raw, _, op = self.lookup(value.cls, name)
            if name in value.attrs and self.only_stores(raw):
                if op is not None:
                    raise Stop(f"another revision can answer {name} in the class")
                return value.attrs[name]
        return super().plain_attribute(value, name)

    def load_name(self, name, f):
        """The name `__class__` in a method is the class around it."""
        if name == "__class__":
            frame = f
            while frame is not None and frame.owner is None:
                frame = frame.back
            made = frame.owner[0] if frame is not None else None
            if type(made) is Cls and not made.library:
                return made
        return super().load_name(name, f)

    # super() in the methods of a metaclass.

    def build(self, cls, args, kwargs):
        if cls.host is super and len(args) == 2 and self.continues(*args):
            return Super(*args)
        if cls.host is type and len(args) == 1:
            if is_proxy(args[0]):
                return PROXY
            if type(args[0]) is Cls and self.is_open(args[0]):
                return self.outcome(f"type({args[0].name})", type)
        return super().build(cls, args, kwargs)

    def is_instance(self, value, cls):
        if is_proxy(value):
            return self.is_subclass(PROXY, cls)
        answer = super().is_instance(value, cls)
        if answer is False and type(value) is Cls and self.is_open(value) and is_kind(cls):
            return None
        return answer

    def continues(self, start, target):
        """Whether super(start, target) goes on in the method order of the type of a class."""
        return is_built(target) and start in target.meta.mro and start not in target.mro

    def find_super(self, value, name):
        start, target = value.start, value.target
        if is_metaclass(target) and start in target.mro:
            order, kind, receiver = target.mro, target, None  # the first argument of __new__
        elif type(target) is Cls and self.continues(start, target):
            order, kind, receiver = target.meta.mro, target.meta, target
        else:
            return super().find_super(value, name)
        raw, owner, op = self.search(order[order.index(start) + 1 :], name)
        self.arrive(op)
        if raw is MISSING or (type(raw) is Slot and name == "__new__"):
            return raw
        if type(raw) is not Slot:
            return self.bound(raw, receiver, kind)
        if receiver is None or not callable(vars(owner.host)[name]):
            raise Stop(f"{name} of super() in a metaclass")
        return Bound(owner, name, target)

    def type_init(self, cls, args, kwargs):
        if is_built(cls) and (len(args) not in (1, 3) or (len(args) == 1 and kwargs)):
            self.reject("type.__init__()")
        return super().type_init(cls, args, kwargs)

    # Writing.

    def put(self, target, name, value):
        if is_metaclass(target) and name in REFUSED:
            raise Stop(f"{name} of a metaclass is replaced")
        if is_built(target):
            if self.passes_metaclass(target, name, "__set__", [value]):
                return
            if name == "__qualname__" and value == target.code.title:
                return
            if name in ("__module__", "__doc__"):
                target.ns[name] = value
            if name == "__doc__":
                return
        super().put(target, name, value)

    def plain_put(self, target, name, value):
        """An object that has only `__delete__` stops an assignment too."""
        raw, _, op = self.lookup(target.cls, name)
        if type(raw) is Inst and self.is_data(raw) and self.special(raw, "__set__") is MISSING:
            self.arrive(op)
            self.fail(AttributeError, "__set__")
        super().plain_put(target, name, value)

    def drop(self, target, name):
        if type(target) is Inst and self.special(target, "__delattr__") is MISSING:
            raw, _, op = self.lookup(target.cls, name)
            if type(raw) is Inst and self.is_data(raw):
                self.arrive(op)
                function = self.special(raw, "__delete__")
                if function is MISSING:
                    self.fail(AttributeError, "__delete__")
                self.call(function, [target], {})
                return
        if is_built(target):
            if self.passes_metaclass(target, name, "__delete__", []):
                return
            if name[:2] == name[-2:] == "__":
                raise Stop(f"{name} of a class is deleted")
        super().drop(target, name)

    def type_setattr(self, cls, args, kwargs):
        if is_built(cls) or is_metaclass(cls):
            name = self.attribute_name(args[0])
            self.writes.append((cls, name))
            return self.put(cls, name, args[1])
        return super().type_setattr(cls, args, kwargs)

    def passes_metaclass(self, cls, name, method, args):
        """Let a data descriptor of the metaclass store or delete. Return whether it did."""
        raw, owner, op = self.lookup(cls.meta, name)
        if type(owner) is not Cls or not self.is_data(raw):
            if op is not None:
                raise Stop(f"another revision can answer {name} in the metaclass")
            return False
        self.arrive(op)
        if type(raw) is Prop:
            function = raw.set if method == "__set__" else raw.delete
            if function is None:
                self.fail(AttributeError, self.outcome(f"no {method} for {name}", str))
            self.call(function, [cls, *args], {})
        elif type(raw) is Inst:
            function = self.special(raw, method)
            if function is MISSING:
                self.fail(AttributeError, method)
            self.call(function, [cls, *args], {})
        else:
            raise Stop("a slot of a metaclass")
        return True

    # Special methods. Those of the class itself are for its instances.

    def rich(self, sign, a, b):
        ordered = sign not in ("==", "!=") and Out not in (type(a), type(b))
        if ordered and (is_built(a) or is_built(b)):
            return self.compare_instances(sign, a, b, *RICH[sign][1:])
        return super().rich(sign, a, b)

    def binary(self, sign, a, b, inplace=False):
        if inplace and is_proxy(a) and sign == "|":
            self.keep_proxy(a, "'|=' is not supported by mappingproxy; use '|' instead")
        name = BINARY[sign][1]
        names = [f"__{side}{name}__" for side in ("i", "", "r")]
        for value in (a, b):
            found = [self.lookup(value.meta, n) for n in names] if is_built(value) else ()
            if any(type(owner) is Cls or op is not None for _, owner, op in found):
                if Out in (type(a), type(b)):
                    raise Stop("an operator between a class and an undecided value")
                return self.instance_operation(sign, name, a, b, inplace)
        return super().binary(sign, a, b, inplace)

    def text(self, value):
        custom = self.special(value, "__str__") if is_built(value) else MISSING
        if custom is not MISSING:
            return self.returned_text(self.call(custom, [], {}), "__str__")
        return super().text(value)

    def format_value(self, value, spec):
        if is_built(value) and type(spec) is not Out:
            custom = self.special(value, "__format__")
            if custom is not MISSING:
                return self.returned_text(self.call(custom, [spec], {}), "__format__")
            if spec:
                self.fail(TypeError, "unsupported format string passed to type.__format__")
            return self.text(value)
        return super().format_value(value, spec)

    def put_item(self, holder, index, value):
        custom = self.special(holder, "__setitem__") if is_built(holder) else MISSING
        if custom is not MISSING:
            self.call(custom, [index, value], {})
            return
        super().put_item(holder, index, value)

    def drop_item(self, holder, index):
        custom = self.special(holder, "__delitem__") if is_built(holder) else MISSING
        if custom is not MISSING:
            self.call(custom, [index], {})
            return
        self.keep_proxy(holder, "'mappingproxy' object doesn't support item deletion")
        super().drop_item(holder, index)

    def class_item(self, cls, index):
        if type(cls) is Cls and not cls.library and "enum" not in cls.extra:
            if self.lookup(cls, "__class_getitem__")[0] is MISSING:
                self.fail(TypeError, f"type '{cls.name}' is not subscriptable")
        return super().class_item(cls, index)

    def manager_method(self, manager, name):
        if type(manager) is Cls and self.special(manager, name) is MISSING:
            if self.is_open(manager):
                raise Stop("a with statement on a class with an outside base")
            self.needs_release(11, "a with statement on a class")
            self.fail(TypeError, "the class does not support the context manager protocol")
        return super().manager_method(manager, name)

    # The dictionary of a class is read only.

    def find(self, value, name):
        if is_proxy(value) and not self.frame_is_library():
            if name == "__class__":
                return PROXY
            if not hasattr(types.MappingProxyType, name):
                return MISSING
        return super().find(value, name)

    def put_space(self, holder, index, value):
        self.keep_proxy(holder, "'mappingproxy' object does not support item assignment")
        super().put_space(holder, index, value)

    def keep_proxy(self, holder, text):
        """Nobody can write to the dictionary of a class. The library text sometimes stands
        for code that can, so there it stays possible on the plain dictionary only.
        """
        if is_proxy(holder):
            if not self.frame_is_library():
                self.fail(TypeError, text)
            if type(holder.ns) is Contents:
                raise Stop("library code changes the dictionary of a class")

    def show(self, value):
        """The text of a class names the functions around it."""
        if type(value) is Cls and value.code is not None and "enum" not in value.extra:
            if self.special(value, "__repr__") is MISSING:
                module, title = (self.class_data(value, f"__{n}__") for n in ("module", "qualname"))
                return f"<class '{module}.{title}'>"
        return super().show(value)

    def type_repr(self, cls, args, kwargs):
        if type(cls) is not Cls or cls.code is None:
            return super().type_repr(cls, args, kwargs)
        return f"<class '{self.class_data(cls, '__module__')}.{cls.code.title}'>"

    # Data classes and outside code.

    def process_dataclass(self, cls, options):
        if type(cls) is not Cls:
            return super().process_dataclass(cls, options)
        if is_built(cls) and (options.get("slots") or options.get("weakref_slot")):
            raise Stop("a data class with slots calls the metaclass again")
        own = {name: cls.ns.get(name, MISSING) for name in self.read_defaults(cls)}
        try:
            super().process_dataclass(cls, options)
        finally:
            for name, raw in own.items():
                if raw is MISSING:
                    cls.ns.pop(name, None)
                else:
                    cls.ns[name] = raw
        if self.open_names(cls) != cls.abstract:
            raise Stop("a data class counts its abstract members again since 3.10")
        return cls

    def read_defaults(self, cls):
        """Put what getattr(cls, name) finds for a field in its place. Yield the replaced names.

        A plain value of the class itself stays, also when the field is changed.
        """
        for name, node, _ in cls.extra.get("annotations", ()):
            raw, owner, _ = self.lookup(cls, name)
            if self.field_kind(node) in ("KW_ONLY", "ClassVar") or type(owner) is Out:
                continue
            above = self.lookup(cls.meta, name) if is_built(cls) else (MISSING, None, None)
            hidden = type(above[1]) is Cls and self.is_data(above[0])
            active = type(raw) in (Static, ClassMethod, Member) or self.has_getter(raw)
            if owner is cls and not hidden and not active:
                continue
            value = self.quiet_find(cls, name)
            value = MISSING if type(value) is Member else value
            if value is cls.ns.get(name, MISSING):
                continue
            if type(value) is Inst and value.cls is FIELD:
                raise Stop("a data class takes a field from another class")
            yield name
            if value is MISSING:
                del cls.ns[name]
            else:
                cls.ns[name] = value

    def has_getter(self, raw):
        return type(raw) is Inst and self.lookup(raw.cls, "__get__")[0] is not MISSING

    def quiet_find(self, value, name):
        """getattr(value, name, MISSING)"""
        try:
            return self.find(value, name)
        except Raised as error:
            if not self.matches(error.value, AttributeError):
                raise
            return MISSING

    def loosen(self, value):
        """Outside code that has a class can also run the methods of its metaclass."""
        held = super().loosen(value)
        if not is_built(value):
            return held
        parts = [k for k in value.meta.mro if type(k) is Cls]
        functions = [item for k in parts for name, item in k.ns.items() if name not in MAKING]
        while functions:
            item = functions.pop()
            functions.extend(p for p in parts_of(item) if p is not None)
            if type(item) is Func:
                for name in stored(item.node):
                    self.forget_attribute(name)
        return [*held, *parts]


MAKING = ("__new__", "__init__")


def is_proxy(value):
    """Whether a value is the `__dict__` of a class."""
    return type(value) is Space and type(value.owner) is Cls


def is_kind(cls):
    """Whether an unknown metaclass can make a class an instance of this one."""
    if type(cls) is Tup:
        return any(map(is_kind, cls.items))
    if type(cls) is Native:
        always = ("Callable", "Hashable")
        return issubclass(cls.host, type) or (
            cls.module == "collections.abc" and cls.name not in always
        )
    return is_metaclass(cls)


def stored(node):
    """The attributes that a function stores in its first argument."""
    args = (*node.args.posonlyargs, *node.args.args)
    return [
        part.attr
        for part in ast.walk(node)
        if isinstance(part, ast.Attribute) and not isinstance(part.ctx, ast.Load)
        if args and isinstance(part.value, ast.Name) and part.value.id == args[0].arg
    ]

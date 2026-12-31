"""Classes, attributes, argument binding and calls."""

import types

from scripts.reach_check_escape import ALIASES
from scripts.reach_check_source import undocumented
from scripts.reach_check_values import (
    MISSING,
    Bound,
    Cached,
    ClassMethod,
    Cls,
    Dct,
    Frame,
    Func,
    Generic,
    Inst,
    Lst,
    Member,
    Method,
    Mod,
    Native,
    Out,
    Prim,
    Prop,
    Raised,
    Slc,
    Slot,
    Space,
    Static,
    Stop,
    Super,
    Tup,
    class_of,
    native,
)

OBJECT, TYPE = native(object), native(type)
ROUTINES = (
    types.FunctionType,
    types.BuiltinFunctionType,
    types.MethodDescriptorType,
    types.WrapperDescriptorType,
    types.ClassMethodDescriptorType,
    classmethod,
    staticmethod,
)
# Native bases whose instances carry nothing that this evaluator does not model.
TRANSPARENT = frozenset(
    "object dict list tuple set frozenset str int float complex bytes bytearray type ABC Generic "
    "Protocol Enum IntEnum StrEnum Flag IntFlag ReprEnum property OrderedDict defaultdict "
    "Hashable Iterable Iterator Sized Container Callable Collection Mapping MutableMapping "
    "Sequence MutableSequence Set MutableSet Awaitable Coroutine AsyncIterable AsyncIterator "
    "Generator Reversible Number Real Integral".split()
)


class Objects:
    """The object protocol over captured, modeled and outside values."""

    # Class structure.

    def mro(self, cls):
        if type(cls) is Cls:
            return cls.mro
        if type(cls) is Native:
            return [native(k) for k in cls.host.__mro__]
        return [cls, OBJECT]

    def linearize(self, cls):
        rows = [list(self.mro(b)) for b in cls.bases] + [list(cls.bases)]
        result = [cls]
        while rows := [r for r in rows if r]:
            for row in rows:
                if not any(row[0] in other[1:] for other in rows):
                    break
            else:
                self.fail(TypeError, "Cannot create a consistent method resolution order (MRO)")
            result.append(row[0])
            for other in rows:
                if other[0] is result[-1]:
                    del other[0]
        return result

    def search(self, mro, name):
        """Find a class attribute. Return it with its owner and the first difference on the way."""
        passed = None
        for cls in mro:
            if type(cls) is Cls:
                if name in cls.ns:
                    return cls.ns[name], cls, passed or cls.tags.get(name)
                if passed is None and not cls.library:
                    path = self.path_of(cls)
                    passed = self.marks.absent.get((path, cls.qual, name))
            elif type(cls) is Native:
                if (cls, name) in self.patched:
                    return self.patched[cls, name], cls, passed
                if name in vars(cls.host):
                    if cls.module == "collections.abc":
                        found = self.mixin(cls, name)
                        if found is not MISSING:
                            return found, cls, passed
                    return Slot(cls, name), cls, passed
            else:
                if name in HOOKS and name not in cls.own:
                    continue
                return self.find_out(cls, name, True), cls, passed
        return MISSING, None, passed

    def lookup(self, cls, name):
        return self.search(self.mro(cls), name)

    def special(self, value, name):
        """A dunder method that captured or library text gives to the class of a value."""
        cls = class_of(value)
        if type(cls) is not Cls:
            return MISSING
        raw, owner, op = self.lookup(cls, name)
        self.arrive(op)
        if raw is MISSING or (type(owner) is Native and type(raw) is Slot):
            return MISSING
        return self.bound(raw, value, cls)

    def is_data(self, raw):
        kind = type(raw)
        if kind in (Prop, Member):
            return True
        if kind is Inst:
            return any(self.lookup(raw.cls, n)[0] is not MISSING for n in ("__set__", "__delete__"))
        return False

    def bound(self, raw, value, cls):
        """The descriptor protocol. The value is None for access through the class."""
        kind = type(raw)
        if kind is Func or (kind is Prim and raw.binds):
            return raw if value is None else Method(raw, value)
        if kind is Static:
            return raw.func
        if kind is ClassMethod:
            return Method(raw.func, cls)
        if kind is Prop:
            if value is None:
                return raw
            if raw.get is None:
                self.fail(AttributeError, "unreadable attribute")
            return self.call(raw.get, [value], {})
        if kind is Slot:
            return self.slot(raw, value, cls)
        if kind is Member:
            return raw if value is None else self.member(raw, value)
        if kind is Cached:
            if value is None:
                return raw
            result = value.attrs[raw.name] = self.call(raw.func, [value], {})
            return result
        if kind is Inst:
            getter, owner, _ = self.lookup(raw.cls, "__get__")
            if getter is not MISSING and type(owner) is Cls:
                return self.call(self.bound(getter, raw, raw.cls), [value, cls], {})
        if kind is Out and type(value) is Inst:
            raw.own[" self"] = (value,)  # an undecided function gets the instance
        return raw

    def slot(self, raw, value, cls):
        attribute = vars(raw.owner.host)[raw.name]
        if isinstance(attribute, (classmethod, types.ClassMethodDescriptorType)):
            return Bound(raw.owner, raw.name, cls)
        if isinstance(attribute, staticmethod) or raw.name == "__new__":
            return raw
        if isinstance(attribute, ROUTINES):
            return raw if value is None else Bound(raw.owner, raw.name, value)
        if value is not None and callable(getattr(type(attribute), "__get__", None)):
            return self.native_data(raw.owner, raw.name, value)
        return self.describe(attribute, f"{raw.owner.name}.{raw.name}")

    def member(self, raw, value):
        if raw.index is not None:
            return value.payload.items[raw.index]
        if raw.name in value.attrs:
            return value.attrs[raw.name]
        self.fail(AttributeError, raw.name)

    def vague(self, cls):
        """Whether instances can have attributes that nothing captured shows."""
        return any(
            type(k) is Out
            or type(k) is Cls
            and "decorated" in k.extra
            or type(k) is Native
            and k.name not in TRANSPARENT
            and not issubclass(k.host, BaseException)
            for k in self.mro(cls)
        )

    # Reading attributes. find() returns MISSING where Python raises AttributeError.

    def get(self, value, name):
        found = self.find(value, name)
        if found is MISSING:
            kind = class_of(value)
            shown = kind.name if kind is not None and type(kind) is not Out else "object"
            if type(value) in (Cls, Native):
                text = f"type object '{value.name}' has no attribute '{name}'"
            elif type(value) is Mod:
                text = f"module '{value.name}' has no attribute '{name}'"
            else:
                text = f"'{shown}' object has no attribute '{name}'"
            error = self.exception(AttributeError, text)
            error.attrs.update(name=name, obj=value)
            raise Raised(error)
        return found

    def find(self, value, name):
        kind = type(value)
        if kind is Inst:
            return self.find_inst(value, name)
        if kind is Mod:
            return self.find_mod(value, name)
        if kind is Cls:
            return self.find_cls(value, name)
        if kind is Out:
            return self.find_out(value, name)
        if kind is Super:
            return self.find_super(value, name)
        if kind in (Func, Method, Prim):
            return self.find_func(value, name)
        if kind is Native:
            return self.find_native(value, name) if self.dated(value, name) else MISSING
        if kind is Generic:
            return self.find_generic(value, name)
        cls = class_of(value)
        if type(cls) is Native and not self.dated(cls, name):
            return MISSING
        return self.find_plain(value, name)

    def find_generic(self, value, name):
        if name == "__args__":
            return Tup(value.args)
        if value.origin == "union":
            return self.standard("typing.Union") if name == "__origin__" else MISSING
        return value.origin if name == "__origin__" else self.find(value.origin, name)

    def find_inst(self, value, name):
        cls = value.cls
        if type(cls) is Cls:
            custom = self.special(value, "__getattribute__")
            if custom is not MISSING:
                return self.guarded(custom, value, name)
        return self.plain_attribute(value, name)

    def guarded(self, custom, value, name):
        try:
            return self.call(custom, [name], {})
        except Raised as error:
            if not self.matches(error.value, AttributeError):
                raise
            return self.fallback(value, name, error)

    def plain_attribute(self, value, name):
        cls = value.cls
        raw, owner, op = self.lookup(cls, name)
        if raw is not MISSING and self.is_data(raw):
            self.arrive(op)
            try:
                return self.bound(raw, value, cls)
            except Raised as error:
                if not self.matches(error.value, AttributeError):
                    raise
                return self.fallback(value, name, error)
        if name in value.attrs:
            return value.attrs[name]
        self.arrive(op)
        if raw is not MISSING:
            if type(raw) is Slot and name in ("__class__", "__dict__", "__doc__", "__module__"):
                return self.instance_data(value, name)
            self.from_outside(raw, owner)
            return self.bound(raw, value, cls)
        if name in ("__class__", "__dict__", "__module__"):
            return self.instance_data(value, name)
        return self.fallback(value, name)

    def from_outside(self, raw, owner):
        """An attribute is read and an undecided base class answers."""
        if type(raw) is Out and type(owner) is Out and raw.path is None:
            self.assume("opaque", "attribute")

    def instance_data(self, value, name):
        if name == "__class__":
            return value.cls
        if name == "__dict__":
            if not self.has_dictionary(value.cls):
                return self.fallback(value, name)
            return Space(value.attrs, value)
        return self.find(value.cls, name)

    def has_dictionary(self, cls):
        """Whether the instances of a class have a `__dict__`: one class of its order gives it."""
        order = cls.mro if type(cls) is Cls else [cls]
        for part in order:
            if type(part) is Native and part.host.__dictoffset__:
                return True
            if type(part) is Cls:
                slots = part.ns.get("__slots__", MISSING)
                if slots is MISSING or slots == "__dict__":
                    return True
                if type(slots) in (Tup, Lst) and "__dict__" in slots.items:
                    return True
        if any(type(part) is Out for part in order):
            raise Stop("an undecided base class may give a __dict__")
        return False

    def fallback(self, value, name, error=None):
        if type(value.cls) is Cls:
            custom = self.special(value, "__getattr__")
            if custom is not MISSING:
                return self.call(custom, [name], {})
        if error is not None:
            raise error
        if self.vague(value.cls) and not (name.startswith("__") and name.endswith("__")):
            found = self.opaque("attribute")
            found.own[" self"] = (value,)
            return found
        return MISSING

    def find_mod(self, module, name):
        if name in module.ns:
            self.arrive(module.tags.get(name))
            return module.ns[name]
        if name == "__dict__":
            raise Stop("the dictionary of a module is read")
        if module.library:
            host = self.standard(f"{module.name}.{name}")
            return MISSING if host is MISSING else host
        self.arrive(self.marks.absent.get((module.path, "", name)))
        custom = module.ns.get("__getattr__")
        if custom is not None:
            return self.call(custom, [name], {})
        return MISSING

    def find_cls(self, cls, name):
        meta = cls.meta
        if meta is not None:
            raw, owner, op = self.lookup(meta, name)
            if raw is not MISSING and type(owner) is Cls and self.is_data(raw):
                self.arrive(op)
                return self.bound(raw, cls, meta)
        if name in ("__dict__", "__class__", "__mro__", "__bases__", "__name__", "__qualname__"):
            return self.class_data(cls, name)
        raw, owner, op = self.lookup(cls, name)
        if raw is not MISSING and not (type(raw) is Slot and name in CLASS_DATA):
            self.arrive(op)
            self.from_outside(raw, owner)
            return self.bound(raw, None, cls)
        self.arrive(op)
        if meta is not None:
            raw, owner, op = self.lookup(meta, name)
            if raw is not MISSING and type(owner) is Cls:
                self.arrive(op)
                return self.bound(raw, cls, meta)
            custom = self.special(cls, "__getattr__")
            if custom is not MISSING and type(custom) is not Out:
                return self.call(custom, [name], {})
        return self.class_data(cls, name)

    def docstring(self, text):
        """Since 3.13 the compiler strips the common margin of a docstring."""
        clean = stripped(text) if type(text) is str else text
        if clean == text:
            return text
        if self.frame_is_library():
            return self.outcome("a docstring", str)
        return clean if self.fact_release(">=", 13) else text

    def class_data(self, cls, name):
        if name == "__name__":
            return cls.name
        if name == "__qualname__":
            return cls.code.title if cls.code is not None else cls.qual or cls.name
        if name == "__module__":
            if "module" in cls.extra:
                return cls.extra["module"]  # the program stored it
            return cls.module.name if cls.module else "builtins"
        if name == "__doc__":
            return self.docstring(cls.extra.get("doc"))
        if name == "__mro__":
            return Tup(cls.mro)
        if name == "__bases__":
            return Tup(cls.bases)
        if name == "__class__":
            return class_of(cls)
        if name == "__dict__":
            return Space(cls.ns, cls)
        if name == "__annotations__":
            return self.annotations(cls)
        if name == "mro":
            return Prim("mro", lambda m, args, kwargs: Lst(cls.mro))
        if name == "__subclasses__":
            return Prim(name, lambda m, args, kwargs: Lst(cls.children))
        if name == "register":
            return Prim(name, lambda m, args, kwargs: self.register(cls, args[0]))
        if name == "__members__" and "enum" in cls.extra:
            return self.dictionary(cls.extra["enum"])
        if name == "__call__":
            return cls
        return MISSING

    def register(self, cls, other):
        cls.extra.setdefault("registered", []).append(other)
        return other

    def annotations(self, holder):
        """Names with annotations. Their values stay unevaluated unless they are simple."""
        table = Dct()
        for name, node, frame in holder.extra.get("annotations", ()):
            table.data[name] = (name, self.annotation(node, frame))
        return table

    def annotation(self, node, frame):
        if "annotations" in frame.module.ns.get("__future__ names", ()):
            return self.source_text(node)
        live, saved, noted = self.live, self.frame, len(self.noted)
        self.live, self.frame = False, frame
        try:
            return self.ev(node, frame)
        except Raised:
            return self.outcome("an annotation", None, True)
        finally:
            self.live, self.frame = live, saved
            del self.noted[noted:]  # later releases evaluate it at another time or never

    def find_super(self, value, name):
        target = value.target
        cls = target if type(target) is Cls else class_of(target)
        mro = self.mro(cls)
        if value.start not in mro:
            self.fail(TypeError, "super(type, obj): obj must be an instance or subtype of type")
        raw, owner, op = self.search(mro[mro.index(value.start) + 1 :], name)
        self.arrive(op)
        if raw is MISSING:
            if name == "__class__":
                return native(super)
            return MISSING
        if type(target) is Cls:
            if type(owner) is Native and issubclass(owner.host, type):
                return Bound(owner, name, target)
            return self.bound(raw, None, cls) if type(raw) is not Func else raw
        return self.bound(raw, target, cls)

    def find_func(self, value, name):
        if type(value) is Method:
            if name == "__self__":
                return value.self
            if name == "__func__":
                return value.func
            if name == "__call__":
                return value
            return self.find(value.func, name)
        if name in value.attrs:
            return value.attrs[name]
        if name == "__name__":
            return value.name
        if name == "__dict__":
            return Space(value.attrs, value)
        if name == "__call__":
            return value
        if name == "__get__":
            return Prim(
                name,
                lambda m, a, k: self.bound(value, a[0], a[1] if len(a) > 1 else None),
            )
        if type(value) is Prim:
            return MISSING if name in ("__wrapped__", "__code__", "__self__") else self.weakly(name)
        return self.function_data(value, name)

    def function_data(self, value, name):
        node, code = value.node, value.code
        if name == "__qualname__":
            return code.title
        if name == "__module__":
            return value.module.name
        if name == "__doc__":
            body = getattr(node, "body", None)
            if isinstance(body, list) and len(body) > len(undocumented(body)):
                return self.docstring(body[0].value.value)
            return None
        if name == "__defaults__":
            return Tup(value.defaults) if value.defaults else None
        if name == "__kwdefaults__":
            if value.keywords:
                raise Stop("the keyword defaults of a function are read")
            return None
        if name == "__globals__":
            raise Stop("the globals of a function are read")
        if name == "__annotations__":
            table = Dct()
            a = node.args
            frame = Frame(value.env.code, value.env, value.module, value.module.library)
            for arg in (*a.posonlyargs, *a.args, a.vararg, *a.kwonlyargs, a.kwarg):
                if arg is not None and arg.annotation is not None:
                    table.data[arg.arg] = (arg.arg, self.annotation(arg.annotation, frame))
            if getattr(node, "returns", None) is not None:
                table.data["return"] = ("return", self.annotation(node.returns, frame))
            return table
        if name == "__code__":
            a = node.args
            names = [x.arg for x in (*a.posonlyargs, *a.args)]
            data = dict(co_argcount=len(names), co_name=value.name)
            data["co_kwonlyargcount"] = len(a.kwonlyargs)
            data["co_posonlyargcount"] = len(a.posonlyargs)
            return Inst(native(types.CodeType), data)
        if name == "__closure__":
            raise Stop("the closure of a function is read")
        if name in ("__type_params__", "__builtins__"):
            return self.weakly(name)
        return MISSING

    def weakly(self, label):
        """A value that this checker does not model although it is fixed."""
        return self.outcome(label, None, True)

    def find_native(self, cls, name):
        if name == "__name__":
            return cls.name
        if name == "__qualname__":
            return cls.host.__qualname__
        if name == "__module__":
            return cls.ns.get(name, cls.module)
        if name == "__mro__":
            return Tup(self.mro(cls))
        if name == "__class__":
            return class_of(cls)
        raw, _, _ = self.lookup(cls, name)
        if raw is not MISSING:
            return self.bound(raw, None, cls)
        meta = type(cls.host)
        if meta is not type and name == "register":
            raise Stop("a class is registered with an abstract class of the library")
        if meta is not type and hasattr(meta, name):
            return self.describe(getattr(cls.host, name), f"{cls.name}.{name}")
        if hasattr(type, name):
            return self.weakly(f"{cls.name}.{name}")
        return MISSING

    def find_plain(self, value, name):
        """Attributes of known scalars, containers and other native objects."""
        cls = class_of(value)
        if name == "__class__":
            return cls
        if type(value) is Slc and name in ("start", "stop", "step"):
            return getattr(value, {"start": "lower", "stop": "upper"}.get(name, name))
        raw, owner, _ = self.lookup(cls, name)
        if raw is MISSING:
            return MISSING
        return self.bound(raw, value, cls)

    # Writing attributes.

    def put(self, target, name, value):
        kind = type(target)
        away = kind in (Out, Native) or kind in (Mod, Cls) and target.library
        if away and not self.frame_is_library():
            if kind is Out and (target.path or "").partition(".")[0] in ALIASES:
                raise Stop("another name of a module is changed")
            self.place(target, value)
        if kind is Inst:
            if type(target.cls) is Cls:
                custom = self.special(target, "__setattr__")
                if custom is not MISSING and type(custom) is not Out:
                    self.call(custom, [name, value], {})
                    return
            self.plain_put(target, name, value)
        elif kind is Mod:
            if target.name == "builtins" and name == "__import__":
                raise Stop("the import function is replaced")
            target.ns[name] = value
            target.tags.pop(name, None)
        elif kind is Cls:
            if name in target.extra.get("enum", ()):
                self.fail(AttributeError, f"cannot reassign member '{name}'")
            if name in FIXED:
                raise Stop(f"the {name} of a class is replaced")
            if name == "__module__":
                target.extra["module"] = value
                return
            if target.meta is not None:
                custom = self.special(target, "__setattr__")
                if custom is not MISSING and type(custom) is not Out:
                    self.call(custom, [name, value], {})
                    return
            target.ns[name] = value
            target.tags.pop(name, None)
        elif kind in (Func, Prim):
            if name in ("__code__", "__defaults__", "__kwdefaults__"):
                raise Stop(f"the {name} of a function is replaced")
            if name == "__name__" and kind is Func:
                target.name = value
            target.attrs[name] = value
        elif kind is Prop:
            target.attrs[name] = value
        elif kind is Out:
            if target.path is None:
                self.assume("opaque", "attribute", target.seen.get(("is", "made by")))
            self.touch(target)
            if not callable(getattr(target.host, name, None)):
                self.disturbed.add(f"{target.path}.{name}")
            self.path_changed = self.path_changed or (target.path, name) == ("sys", "path")
            target.own[name] = value
        elif kind is Native:
            if target.module == "builtins":
                self.fail(
                    TypeError, f"cannot set '{name}' attribute of immutable type '{target.name}'"
                )
            self.patched[target, name] = value
        else:
            shown = class_of(target)
            self.fail(AttributeError, f"'{shown.name}' object has no attribute '{name}'")

    def plain_put(self, target, name, value):
        """object.__setattr__"""
        raw, _, op = self.lookup(target.cls, name)
        kind = type(raw)
        if kind is Prop:
            self.arrive(op)
            if raw.set is None:
                self.fail(AttributeError, f"can't set attribute '{name}'")
            self.call(raw.set, [target, value], {})
            return
        if kind is Inst:
            setter, owner, _ = self.lookup(raw.cls, "__set__")
            if setter is not MISSING and type(owner) is Cls:
                self.arrive(op)
                self.call(self.bound(setter, raw, raw.cls), [target, value], {})
                return
        if kind is Member and raw.index is not None:
            self.fail(AttributeError, "can't set attribute")
        if name in ("name", "value") and self.is_member(target):
            self.fail(AttributeError, f"<enum '{target.cls.name}'> cannot set attribute '{name}'")
        if name == "__class__":
            target.cls = value
            return
        if name == "__dict__":
            raise Stop("the __dict__ of an instance is replaced")
        if type(target.cls) is Cls and target.cls.extra.get("closed") and kind is not Member:
            self.fail(AttributeError, f"'{target.cls.name}' object has no attribute '{name}'")
        target.attrs[name] = value

    def drop(self, target, name):
        kind = type(target)
        if kind is Cls and name in target.extra.get("enum", ()):
            self.fail(AttributeError, f"'{target.name}' cannot delete member '{name}'.")
        if kind is Inst:
            custom = self.special(target, "__delattr__")
            if custom is not MISSING and type(custom) is not Out:
                self.call(custom, [name], {})
                return
            if name in ("name", "value") and self.is_member(target):
                self.fail(AttributeError, f"can't delete attribute '{name}'")
            raw, _, op = self.lookup(target.cls, name)
            if type(raw) is Prop:
                self.arrive(op)
                if raw.delete is None:
                    self.fail(AttributeError, f"can't delete attribute '{name}'")
                self.call(raw.delete, [target], {})
                return
            if name not in target.attrs:
                self.fail(AttributeError, name)
            del target.attrs[name]
        elif kind in (Mod, Cls):
            if name not in target.ns:
                self.fail(AttributeError, name)
            del target.ns[name]
            target.tags.pop(name, None)
        elif kind is Out:
            if target.path is None:
                self.assume("opaque", "attribute", target.seen.get(("is", "made by")))
            self.touch(target)
            target.own[name] = MISSING
        elif kind in (Func, Prim) and name in target.attrs:
            del target.attrs[name]
        else:
            self.fail(AttributeError, name)

    # Conversions that several mixins need.

    def dictionary(self, pairs):
        table = Dct()
        for name, value in pairs.items():
            table.data[name] = (name, value)
        return table

    def table(self, value):
        """The dict behind a value, or None."""
        if type(value) is Dct:
            return value
        if type(value) is Inst and type(value.payload) is Dct:
            return value.payload
        if type(value) is Space:
            return self.dictionary(value.ns)
        return None

    def is_callable(self, value):
        kind = type(value)
        if kind in (Func, Method, Prim, Bound, Slot, Cls, Native, Static):
            return True
        if kind is Inst:
            found = self.lookup(value.cls, "__call__")[0]
            return found is not MISSING and found is not None
        if kind is Out:
            if value.host is not MISSING:
                return callable(value.host)
            if type(value.type) is Native and value.type.host is not object:
                return any("__call__" in vars(k) for k in value.type.host.__mro__)
            return None
        return kind is Generic and self.is_callable(value.origin)


# Names of a class that the interpreter keeps or reads by itself.
FIXED = frozenset(
    "__name__ __qualname__ __doc__ __bases__ __mro__ __class__ __dict__ "
    "__annotations__ __abstractmethods__ __subclasshook__ __subclasses__ mro".split()
)
HOOKS = frozenset({"__getattr__", "__getattribute__", "__setattr__", "__set_name__"})
CLASS_DATA = frozenset({"__module__", "__doc__", "__annotations__", "__call__"})


def stripped(text):
    """What the compiler of 3.13 makes of a docstring."""
    first, *others = text.expandtabs().split("\n")
    margins = [len(line) - len(line.lstrip(" ")) for line in others]
    cut = min((m for m, line in zip(margins, others, strict=True) if line.strip(" ")), default=0)
    rows = [line[min(m, cut) :] for m, line in zip(margins, others, strict=True)]
    return "\n".join([first.lstrip(" "), *rows])

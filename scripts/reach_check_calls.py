"""Argument binding, calls, instances and class membership."""

import types

from scripts.reach_check_arity import misfit
from scripts.reach_check_limits import LIMITS
from scripts.reach_check_source import mangled
from scripts.reach_check_values import (
    MISSING,
    Bound,
    Cls,
    Dct,
    Env,
    Frame,
    Func,
    Gen,
    Generic,
    Inst,
    Method,
    Mod,
    Native,
    Out,
    Prim,
    Raised,
    Slot,
    Static,
    Stop,
    Tup,
    class_of,
    native,
)

OBJECT = native(object)
HOOKS = {
    "Iterable": ("__iter__",),
    "Iterator": ("__iter__", "__next__"),
    "Hashable": ("__hash__",),
    "Sized": ("__len__",),
    "Container": ("__contains__",),
    "Callable": ("__call__",),
    "Collection": ("__len__", "__iter__", "__contains__"),
    "Reversible": ("__reversed__", "__iter__"),
    "Awaitable": ("__await__",),
    "AsyncIterable": ("__aiter__",),
    "AsyncIterator": ("__aiter__", "__anext__"),
}


class Calls:
    """What happens when something is called."""

    def call(self, fn, args, kwargs):
        self.tick()
        kind = type(fn)
        if kind is Func:
            if self.stored and fn.module.library:
                self.beside(f"{fn.module.name}.{fn.name}")
            return self.invoke(fn, args, kwargs)
        if kind is Method:
            return self.call(fn.func, [fn.self, *args], kwargs)
        if kind is Prim:
            self.beside(fn.name)
            self.fitting(fn.name, args, kwargs)
            return fn.run(self, args, kwargs)
        if kind is Cls:
            if self.stored and fn.library:
                self.beside(f"{fn.module}.{fn.name}")
            return self.construct(fn, args, kwargs)
        if kind is Bound:
            if self.stored and fn.owner.module != "builtins":
                self.beside(f"{fn.owner.module}.{fn.name}")
            return self.native_call(fn.owner, fn.name, fn.self, args, kwargs)
        if kind is Native:
            if self.stored and fn.module != "builtins":
                self.beside(f"{fn.module}.{fn.name}")
            return self.build(fn, args, kwargs)
        if kind is Out:
            return self.outside(fn, args, kwargs)
        if kind is Slot:
            if fn.name == "__new__":
                return self.allocate_native(fn, args, kwargs)
            if not args:
                self.reject("an unbound method")
            if fn.name in ("__setattr__", "__delattr__") and type(args[0]) in (Out, Native, Mod):
                raise Stop("an attribute is changed through an unbound method")
            if self.is_subclass(class_of(args[0]), fn.owner) is False:
                self.fail(TypeError, f"{fn.name} of {fn.owner.name} needs another object")
            return self.native_call(fn.owner, fn.name, args[0], args[1:], kwargs)
        if kind is Inst:
            custom = self.special(fn, "__call__")
            if custom is not MISSING:
                return self.call(custom, args, kwargs)
            if self.vague(fn.cls):
                return self.outside(self.outcome(f"a {fn.cls.name} instance"), args, kwargs)
        if kind is Static:
            self.needs_release(10, "a call of a static method object")
            return self.call(fn.func, args, kwargs)
        if kind is Generic:
            return self.call(fn.origin, args, kwargs)
        shown = class_of(fn)
        return self.fail(TypeError, f"'{shown.name}' object is not callable")

    def invoke(self, fn, args, kwargs):
        """Bind the arguments, then run the body or create a suspended activation."""
        code, library = fn.code, fn.module.library
        variables = self.bind(fn, args, kwargs)
        frame = Frame(code, Env(code, fn.env, variables), fn.module, library, fn.owner)
        frame.back = self.frame
        if args:
            frame.first = args[0]
        if not library:
            frame.call = self.link(code.symbol)
        if code.generator or code.coroutine:
            kind = "coroutine" if code.coroutine else "generator"
            kind = "async" if code.generator and code.coroutine else kind
            return Gen(self.block(fn.node.body, frame), frame, kind, fn.name)
        limit = "library" if library else "depth"
        self.depth, self.inner = self.depth + (not library), self.inner + library
        if self.depth > LIMITS["depth"] or self.inner > LIMITS["library"]:
            raise Stop(f"calls are nested deeper than the {limit} limit")
        outer, self.frame = self.frame, frame
        try:
            if fn.name == "<lambda>" and not isinstance(fn.node.body, list):
                return self.ev(fn.node.body, frame)
            return self.block_of(fn.node.body, frame)
        finally:
            self.frame = outer
            self.depth, self.inner = self.depth - (not library), self.inner - library

    def bind(self, fn, args, kwargs):
        """Python's binding rules over the declared parameters."""
        a, private = fn.node.args, fn.code.mangle
        only = [mangled(p.arg, private) for p in a.posonlyargs]
        plain = only + [mangled(p.arg, private) for p in a.args]
        raw = [p.arg for p in (*a.posonlyargs, *a.args)]
        shown = f"{fn.name}()"
        result = dict(zip(plain, args, strict=False))
        rest = args[len(plain) :]
        if a.vararg is not None:
            result[mangled(a.vararg.arg, private)] = Tup(rest)
        elif rest:
            self.reject(f"too many arguments for {shown}")
        named = {mangled(p.arg, private) for p in (*a.args, *a.kwonlyargs)}
        extra = Dct()
        for name, value in kwargs.items():
            if name in named:
                if name in result:
                    self.reject(f"two values for {name} of {shown}")
                result[name] = value
            elif a.kwarg is not None:
                extra.data[name] = (name, value)
            else:
                self.reject(f"the keyword {name} of {shown}")
        if a.kwarg is not None:
            result[mangled(a.kwarg.arg, private)] = extra
        start = len(plain) - len(fn.defaults)
        missing = False
        for i, name in enumerate(plain):
            if name not in result:
                self.arrive(self.marks.defaults.get((id(fn.node), raw[i])))
                if i < start:
                    missing = True
                else:
                    result[name] = fn.defaults[i - start]
        for p in a.kwonlyargs:
            name = mangled(p.arg, private)
            if name not in result:
                self.arrive(self.marks.defaults.get((id(fn.node), p.arg)))
                if p.arg in fn.keywords:
                    result[name] = fn.keywords[p.arg]
                else:
                    missing = True
        if missing:
            self.reject(f"a missing argument of {shown}")
        return result

    # Instances.

    def construct(self, cls, args, kwargs):
        if cls.meta is not None:
            custom = self.special(cls, "__call__")
            if custom is not MISSING:
                return self.call(custom, args, kwargs)
        return self.instantiate(cls, args, kwargs)

    def instantiate(self, cls, args, kwargs):
        """type.__call__"""
        if "enum" in cls.extra:
            return self.enum_call(cls, args, kwargs)
        raw, owner, op = self.lookup(cls, "__new__")
        self.arrive(op)
        maker, starter = owner, None
        if type(owner) is Cls:
            value = self.call(raw.func if type(raw) is Static else raw, [cls, *args], kwargs)
            if type(value) is Out:
                return value
            if self.is_subclass(class_of(value), cls) is not True:
                return value
        else:
            value = self.allocate(cls, args, kwargs)
        kind = value.cls if type(value) is Inst else cls
        raw, starter, op = self.lookup(kind, "__init__")
        self.arrive(op)
        if type(kind) is Cls and "protocol" in kind.extra:
            if type(starter) is Cls:
                raise Stop("an instance of a protocol with its own __init__")
            self.fail(TypeError, "Protocols cannot be instantiated")
        if type(starter) is Native:
            if starter is OBJECT and maker is OBJECT and (args or kwargs):
                if self.vague(cls):
                    self.assume("external", "a constructor that a decorator adds")
                    self.receive(value, *args, *kwargs.values())
                    return value
                self.fail(TypeError, f"{cls.name}() takes no arguments")
            if starter is not OBJECT:
                self.native_call(starter, "__init__", value, args, kwargs)
            return value
        result = self.call(self.bound(raw, value, kind), args, kwargs)
        if result is not None and type(result) is not Out:
            self.fail(TypeError, f"__init__() should return None, not '{class_of(result).name}'")
        return value

    def allocate(self, cls, args, kwargs):
        """The native part of a new instance."""
        if cls.abstract:
            names = ", ".join(sorted(cls.abstract))
            self.fail(TypeError, self.outcome(f"abstract methods {names}", str))
        base = self.layout(cls)
        if base is None:
            return Inst(cls)
        if issubclass(base, BaseException):
            made = self.exception(base, *args)
            return Inst(cls, made.attrs)
        if issubclass(base, type):
            return self.new_class(cls, args, kwargs)
        if base in (dict, list, set, bytearray):
            return Inst(cls, payload=self.build(native(base), [], {}))
        return Inst(cls, payload=self.build(native(base), args, kwargs))

    def fitting(self, path, args, kwargs):
        """Refuse operands that a name of the standard library does not take."""
        if misfit(path, args, kwargs):
            raise Stop(f"{path} does not take these operands")

    def allocate_native(self, fn, args, kwargs):
        """An explicit call of a native __new__."""
        if not args or type(args[0]) not in (Cls, Native):
            self.reject("__new__")
        cls, args = args[0], args[1:]
        held = self.layout(cls)
        if self.is_subclass(cls, fn.owner) is False or fn.owner is OBJECT and held is not None:
            self.fail(TypeError, f"__new__ of {fn.owner.name} cannot make a {cls.name}")
        if type(cls) is Native:
            return self.build(cls, args, kwargs)
        if self.layout(cls) is None:
            args, kwargs = [], {}
        return self.allocate(cls, args, kwargs)

    def layout(self, cls):
        """The native type whose value an instance carries."""
        for k in self.mro(cls):
            if type(k) is Native and k.host is not object:
                if issubclass(k.host, (BaseException, type)):
                    return k.host
                for host in (dict, list, set, frozenset, tuple, str, bytes, bytearray, float, int):
                    if k.host is host:
                        return host
        return None

    # Class membership.

    def is_instance(self, value, cls):
        """True, False or None when it is undecided."""
        kind = class_of(value)
        if type(cls) is Cls and cls.meta is not None:
            custom = self.special(cls, "__instancecheck__")
            if custom is not MISSING and type(custom) is not Out:
                return self.truth(self.call(custom, [value], {}))
        if type(cls) is Cls and "protocol" in cls.extra and cls.extra.get("checkable"):
            names = [n for k in cls.mro if type(k) is Cls for n in k.extra.get("protocol", ())]
            return all(self.present(value, n) for n in names)
        answer = self.is_subclass(kind, cls)
        if answer is False and type(value) is Inst and value.attrs.get("_spec_class") is not None:
            return self.is_subclass(value.attrs["_spec_class"], cls)
        return answer

    def is_subclass(self, kind, cls):
        if type(cls) is Tup:
            answers = [self.is_subclass(kind, c) for c in cls.items]
            return True if True in answers else None if None in answers else False
        if type(cls) is Generic:
            if cls.origin == "union":
                return self.is_subclass(kind, Tup(cls.args))
            if cls.args:
                raise Stop("a class test against a subscripted class")
            return self.is_subclass(kind, cls.origin)
        if cls is None:
            cls = native(type(None))
        if cls is OBJECT:
            return True
        if kind is None or type(cls) not in (Cls, Native, Out):
            return None if type(cls) in (Cls, Native, Out) else self.not_a_class()
        line = self.mro(kind)
        if cls in line:
            return True
        if any(type(k) is Out for k in line) and type(cls) is not Cls:
            return None
        if type(cls) is Cls:
            registered = cls.extra.get("registered", ())
            return any(self.is_subclass(kind, r) for r in registered)
        if type(cls) is Out:
            if type(kind) is not Cls and getattr(kind, "module", "builtins") == "builtins":
                return None  # it can be another name of a built-in type
            self.assume("external", "an outside class is a different one")
            return False
        if any(type(k) is Native and issubclass(k.host, cls.host) for k in line):
            return True
        names = HOOKS.get(cls.name) if cls.module == "collections.abc" else None
        if names and type(kind) is Cls:
            found = [self.lookup(kind, n)[0] for n in names]
            return all(f is not MISSING and f is not None for f in found)
        return False

    def not_a_class(self):
        self.fail(TypeError, "isinstance() arg 2 must be a type, a tuple of types, or a union")

    def matches(self, value, host):
        return self.is_subclass(class_of(value), native(host)) is True

    def present(self, value, name):
        """hasattr(), which can be undecided."""
        if type(value) is Out and name not in value.own:
            if isinstance(value.host, types.ModuleType):
                return self.find(value, name) is not MISSING
            if value.host is not MISSING:
                return hasattr(value.host, name)
            if type(value.type) is Native and value.type.module == "builtins":
                return hasattr(value.type.host, name) and self.dated(value.type, name)
            key = ("hasattr", name)
            if key not in value.seen:
                value.seen[key] = self.outcome(f"hasattr({value.label}, {name})", bool)
            return self.decide(value.seen[key])
        try:
            found = self.find(value, name)
        except Raised as error:
            if not self.matches(error.value, AttributeError):
                raise
            return False
        if type(value) is Inst and type(found) is Out and self.vague(value.cls):
            if name not in value.attrs and self.lookup(value.cls, name)[0] is MISSING:
                return self.choose(2, f"hasattr({value.cls.name}, {name})") == 0
        return found is not MISSING

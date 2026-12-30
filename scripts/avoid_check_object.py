"""Attributes, calls and classes of the abstract run."""

import abc
import ast
import types
from abc import ABC
from dataclasses import dataclass
from unittest import TestCase

from scripts.avoid_check_diff import FUNCTIONS, own_name, parameters, private
from scripts.avoid_check_optional import optional
from scripts.avoid_check_values import (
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
    Listing,
    Method,
    Module,
    Native,
    Outer,
    Raised,
    Scope,
    Stop,
    Super,
    Table,
    Thing,
    Unknown,
    plain,
)

SLOT = type("Slot", (), {"__repr__": lambda self: "<slot>"})()
BINDING = {"cached", "manager function", "dispatch", "wrapper"}  # library results that bind self
ORDERINGS = {"__lt__", "__le__", "__gt__", "__ge__"}  # made by functools.total_ordering
# A replaced one changes what the object is or what a call of it runs.
FIXED = set("__dict__ __class__ __bases__ __code__ __defaults__ __kwdefaults__".split())
FIXED |= set("__abstractmethods__ __mro__ __subclasshook__".split())
REGISTRY = ("object", "abstract classes", "registry")
# Built-in classes that a program can extend in every release.
EXTENDABLE = {int, float, complex, str, bytes, bytearray, list, tuple, dict, set, frozenset}
EXTENDABLE.add(TestCase)
CREATED = ("__module__", "__qualname__", "__doc__", "__annotations__", "__slots__")


class Objects:
    # Calls ----------------------------------------------------------------------------------

    def call(self, fn, args, named=None):
        named = named or {}
        self.tick()
        if isinstance(fn, Method):
            return (yield from self.call(fn.function, [fn.receiver, *args], named))
        if isinstance(fn, Function):
            return (yield from self.invoke(fn, args, named))
        if isinstance(fn, Bound):
            return (yield from fn.run(self, args, named))
        if isinstance(fn, Class):
            return (yield from self.construct(fn, args, named))
        if isinstance(fn, Outer):
            return (yield from self.call_outer(fn, args, named))
        if isinstance(fn, Unknown):
            if fn.wild > 1:
                raise Stop("call of an undecided value that may be captured code")
            if fn.kind is not None and fn.kind != "function":
                raise self.error(TypeError, "object is not callable")
            return self.outside(fn.why or "undecided value", args, named, vague=True)
        if isinstance(fn, Native):
            return (yield from self.call_native(fn, args, named))
        if isinstance(fn, Descriptor) and fn.kind == "staticmethod":
            self.available("a callable static method", TypeError)
            return (yield from self.call(fn.function, args, named))
        if isinstance(fn, Instance):
            found = yield from self.call_special(fn, "__call__", args, named)
            if found is not MISSING:
                return found
        raise self.error(TypeError, "object is not callable")

    def call_special(self, obj, name, args, named=None):
        """Call a special method through the type of an object. MISSING when none is captured."""
        cls = obj.cls if isinstance(obj, Instance) else obj.meta if isinstance(obj, Class) else None
        if not isinstance(cls, Class):
            return MISSING
        found = self.find(cls, name)
        if found is None or found[0] is SLOT:
            return MISSING
        if found[0] is MISSING:
            return self.outside(f"{found[1].name}.{name}", [obj, *args], named)
        if found[0] is None:
            raise self.error(TypeError, f"{name} is not supported")
        fn = yield from self.bind_member(found[0], obj, cls)
        return (yield from self.call(fn, args, named))

    def invoke(self, fn, args, named):
        node = fn.node
        mark = self.side.calls.get(node)
        if mark is not None:
            self.touch(mark)
        self.restless("calls captured code")
        names = self.bind(fn, args, named)
        scope = Scope("function", node, fn.module, names, fn.outer, fn.info, function=fn)
        self.scopes.append(scope)
        self.enter(fn)
        if isinstance(node, ast.AsyncFunctionDef):
            kind = "async_generator" if fn.info.generator else "coroutine"
            return Generator(self.body(fn, scope), fn, kind, scope)
        if fn.info.generator:
            return Generator(self.body(fn, scope), fn, "generator", scope)
        return (yield from self.body(fn, scope))

    def body(self, fn, scope):
        """Run the body of a function that has its arguments."""
        self.depth += 1
        if self.depth > self.limits["depth"]:
            raise Stop("depth limit")
        try:
            if isinstance(fn.node, ast.Lambda):
                return (yield from self.ev(fn.node.body, scope))
            signal = yield from self.block(fn.node, "body", scope)
        finally:
            self.depth -= 1
        return signal[1] if signal is not None else None

    def bind(self, fn, args, named):
        """Match arguments with parameters as Python does."""
        a = fn.node.args
        if any(isinstance(v, Native) and v.kind == "rest" for v in [*args, *named.values()]):
            raise Stop("undecided number of arguments")
        names, args, named = {}, list(args), dict(named)
        order = [x.arg for x in [*a.posonlyargs, *a.args]]
        for name in order[: len(args)]:
            names[name] = args.pop(0)
        if a.vararg:
            names[a.vararg.arg] = tuple(args)
        elif args:
            raise self.error(TypeError, "too many positional arguments")
        closed = {x.arg for x in a.posonlyargs}
        for name in [*order, *(x.arg for x in a.kwonlyargs)]:
            if name in named and name not in closed:
                if name in names:
                    raise self.error(TypeError, "multiple values for an argument")
                names[name] = named.pop(name)
            elif name not in names:
                mark = self.side.defaults.get((fn.node, name))
                if mark is not None:
                    self.touch(mark)
                if name not in fn.defaults:
                    raise self.error(TypeError, "missing an argument")
                names[name] = fn.defaults[name]
        if a.kwarg:
            names[a.kwarg.arg] = Table(named, site=fn.node)
        elif named:
            raise self.error(TypeError, "unexpected keyword argument")
        return names

    def drive(self, body):
        """Run a generator of the machine that may not be suspended here."""
        try:
            token = body.send(None)
        except StopIteration as finished:
            return finished.value
        raise Stop(f"suspension outside of a loop: {token[0]}")

    # Generators -----------------------------------------------------------------------------

    def resume(self, g, sent=None, failure=None):
        """Run a suspended body until it yields. END means that it has finished."""
        if g.state == "running":
            raise self.error(ValueError, "generator already executing")
        if g.state == "done":
            if failure is not None:
                raise failure
            return END
        self.note_native(g)
        fresh, g.state, depth = g.state == "new", "running", self.depth
        guards, handling = len(self.guards), len(self.handling)
        self.guards += g.guards
        self.handling += g.handling
        try:
            if failure is not None:
                if fresh:
                    g.state = "done"
                    g.body.close()
                    raise failure
                token = g.body.throw(failure)
            else:
                token = g.body.send(None if fresh else sent)
            while token[0] == "wait":
                try:
                    answer = yield token
                except Raised as error:
                    token = g.body.throw(error)
                else:
                    token = g.body.send(answer)
        except StopIteration as finished:
            g.state, g.result = "done", finished.value
            return END
        except Raised as error:
            g.state = "done"
            if self.belongs(error.value, self.outer_of(StopIteration)) is True:
                raise self.error(RuntimeError, "generator raised StopIteration") from None
            raise
        finally:
            self.depth = depth
            g.guards, g.handling = self.guards[guards:], self.handling[handling:]
            del self.guards[guards:], self.handling[handling:]
        g.state = "suspended"
        return token[1]

    def close(self, g):
        """Finish a suspended generator like the interpreter does when it is released."""
        if g.state == "suspended":
            try:
                item = yield from self.resume(g, failure=self.error(GeneratorExit))
            except Raised as error:
                if self.belongs(error.value, self.outer_of(GeneratorExit)) is True:
                    return None
                raise
            if item is not END:
                raise self.error(RuntimeError, "generator ignored GeneratorExit")
        elif g.state == "new":
            g.state = "done"
            g.body.close()
        return None

    # Lookup ---------------------------------------------------------------------------------

    def visit(self, cls, name):
        """A lookup passes this class."""
        mark = self.changed_name(cls.node, name)
        if mark is not None:
            self.touch(mark)

    def find(self, cls, name, after=None):
        """First definition in the method resolution order as (value, class).

        SLOT stands for a member of a known outside class, MISSING for an unknown one."""
        order = cls.order
        if after is not None:
            order = order[order.index(after) + 1 :]
        for c in order:
            if isinstance(c, Class):
                if self.row_start is not None and c.born <= self.row_start:
                    self.note_read(("attr", c.symbol, name), c.born, (id(c.names), name))
                self.visit(c, name)
                if name in c.names:
                    return c.names[name], c
            elif c.real is MISSING:
                return MISSING, c
            elif name in vars(c.real):
                return SLOT, c
        return None

    def bind_member(self, value, obj, cls):
        """Apply the descriptor protocol to a class member. `obj` is None for class access."""
        if isinstance(value, Function) or isinstance(value, Native) and value.kind in BINDING:
            return value if obj is None else Method(value, obj)
        if isinstance(value, Bound) and value.name in ORDERINGS:
            return value if obj is None else Method(value, obj)
        if isinstance(value, Native) and value.kind == "partial" and obj is not None:
            raise Stop("partial object in a class")  # newer releases bind the instance
        if isinstance(value, Descriptor):
            if value.kind == "staticmethod":
                return value.function
            if value.kind == "classmethod":
                inner = value.function
                if isinstance(inner, (Function, Bound)):
                    return Method(inner, cls)
                return Method(inner, cls)
            if obj is None:
                return value
            if value.function is None:
                raise self.error(AttributeError, "unreadable attribute")
            if value.kind == "property":
                return (yield from self.call(value.function, [obj]))
            if value.kind == "cached_property":
                found = yield from self.call(value.function, [obj])
                self.write_attribute(obj, value.name, found, cache=value.name)
                return found
            raise Stop(f"{value.kind} descriptor")
        if isinstance(value, Instance) and isinstance(value.cls, Class):
            found = self.find(value.cls, "__get__")
            if found is not None and found[0] is MISSING:
                return self.outside("descriptor of an outside class", [value, obj, cls], {})
            if found is not None and found[0] is not SLOT:
                get = yield from self.bind_member(found[0], value, value.cls)
                return (yield from self.call(get, [obj, cls]))
        return value

    def overriding(self, value):
        """A data descriptor wins over the attributes of the instance."""
        if isinstance(value, Descriptor):
            return value.kind == "property"
        if isinstance(value, Instance) and isinstance(value.cls, Class):
            for name in ("__set__", "__delete__"):
                found = self.find(value.cls, name)
                if found is not None and found[0] is not SLOT:
                    return True
        return False

    def attribute(self, obj, name):
        """Read an attribute. Everything that Python runs for it runs here as well."""
        if isinstance(obj, Instance):
            return (yield from self.instance_attribute(obj, name))
        if isinstance(obj, Module):
            return (yield from self.module_attribute(obj, name))
        if isinstance(obj, Class):
            return (yield from self.class_attribute(obj, name))
        if isinstance(obj, Unknown):
            return self.unknown_attribute(obj, name)
        if isinstance(obj, Outer):
            return self.outer_attribute(obj, name)
        if isinstance(obj, Super):
            return (yield from self.super_attribute(obj, name))
        if isinstance(obj, Native):
            return (yield from self.native_attribute(obj, name))
        if isinstance(obj, (Function, Method)):
            return (yield from self.function_attribute(obj, name))
        if isinstance(obj, Descriptor):
            return (yield from self.descriptor_attribute(obj, name))
        if isinstance(obj, (Generator, Iterator)):
            return self.iterator_attribute(obj, name)
        return self.value_attribute(obj, name)

    def instance_attribute(self, obj, name, plainly=False):
        cls = obj.cls
        if isinstance(cls, Outer):
            if name == "__class__":
                return cls
            if name in obj.attrs:
                return obj.attrs[name]
            if cls.real is MISSING:
                return self.unknown_member(obj, cls, name)
            if name == "__dict__" and not self.holds_table(cls):
                raise self.error(AttributeError, f"no attribute '{name}'")
            if name in ("add_note", "__dict__"):
                raise Stop(f"{name} of an object of the library")
            self.note_read(("attr", self.holder_name(obj), name), obj.born, (id(obj.attrs), name))
            for c in cls.real.__mro__ if isinstance(cls.real, type) else ():
                if optional(f"{c.__module__}.{c.__qualname__}.{name}"):
                    self.available(f"{cls.name}.{name}", AttributeError)
                    return Unknown(why=name)
            if hasattr(cls.real, name) or name in ("__cause__", "__context__", "__traceback__"):
                return self.slot(cls.real, name, obj)
            raise self.error(AttributeError, f"no attribute '{name}'")
        if not plainly:
            hook = self.find(cls, "__getattribute__")
            if hook is not None and hook[0] is not SLOT and hook[0] is not MISSING:
                fn = yield from self.bind_member(hook[0], obj, cls)
                return (yield from self.call(fn, [name]))
        if name == "__dict__":
            if not self.holds_table(cls):
                raise self.error(AttributeError, f"'{cls.name}' object has no attribute '{name}'")
            return Native("attributes", owner=obj)
        found = self.find(cls, name)
        if found is not None and found[0] is not SLOT and found[0] is not MISSING:
            if self.overriding(found[0]):
                return (yield from self.bind_member(found[0], obj, cls))
        if name == "__class__" and found[0] is SLOT:
            return cls
        place = ("attr", self.holder_name(obj), name)
        self.note_read(place, obj.born, (id(obj.attrs), name))
        if name in obj.attrs:
            return obj.attrs[name]
        if obj.open:
            return Unknown(why=f"attribute {name}", wild=2)
        if found is not None:
            if found[0] is MISSING:
                return self.unknown_member(obj, found[1], name)
            if found[0] is SLOT:
                return self.slot(found[1].real, name, obj)
            return (yield from self.bind_member(found[0], obj, cls))
        if cls.record is not None or cls.members is not None:
            special = self.record_attribute(obj, name)
            if special is not MISSING:
                return special
        if not plainly:
            hook = self.find(cls, "__getattr__")
            if hook is not None and hook[0] is not SLOT:
                fn = yield from self.bind_member(hook[0], obj, cls)
                return (yield from self.call(fn, [name]))
        raise self.error(AttributeError, f"'{cls.name}' object has no attribute '{name}'")

    def holds_table(self, cls):
        """Whether an object of the class has a `__dict__`."""
        for c in cls.order if isinstance(cls, Class) else [cls]:
            if isinstance(c, Outer):
                if c.real is MISSING:
                    self.hazard("attribute")
                    return True
                if isinstance(c.real, type) and c.real.__dictoffset__:
                    return True
                continue
            record, slots = c.record or {}, c.names.get("__slots__", MISSING)
            if record.get("slots") or record.get("tuple") and "__slots__" not in c.names:
                continue
            if slots is MISSING:
                return True
            texts = (slots,) if isinstance(slots, str) else getattr(slots, "items", slots)
            if not isinstance(texts, (tuple, list)) or not all(isinstance(t, str) for t in texts):
                raise Stop("undecided slots")
            if "__dict__" in texts:
                return True
        return False

    def unknown_member(self, obj, owner, name):
        """An attribute that an unknown base class may provide. Its code receives the object."""
        self.expose(obj)
        self.hazard("attribute")
        return Unknown(why=f"{owner.name}.{name}", wild=1)

    def module_attribute(self, module, name):
        self.note_read(("var", module.node, name), module.born, (id(module.names), name))
        if name == "__dict__":
            return Native("namespace", module=module)
        mark = self.changed_name(module.node, name)
        if mark is not None:
            self.touch(mark)
        if name in module.names:
            self.visible(module, name)
            return module.names[name]
        for hook in ("__getattr__",):
            fn = module.names.get(hook)
            if isinstance(fn, Function):
                return (yield from self.call(fn, [name]))
        if module.stars or self.side.names.get((module.node, "*")):
            raise Stop("name of an outside star import")
        raise self.error(AttributeError, f"module '{module.name}' has no attribute '{name}'")

    def virtual(self, cls):
        """An abstract class, for which other classes can be registered."""
        kinds = [*cls.order, *(c.meta for c in cls.order if isinstance(c, Class) and c.meta)]
        kinds += [x for c in kinds if isinstance(c, Class) for x in c.order]
        real = [c.real for c in kinds if isinstance(c, Outer) and isinstance(c.real, type)]
        return any(isinstance(c, abc.ABCMeta) or issubclass(c, abc.ABCMeta) for c in real)

    def register(self, cls):
        def run(m, args, named):
            m.note_write(REGISTRY, 0)
            for c in cls.order:
                if isinstance(c, Class):
                    c.kept["registered"] = True
            return args[0]
            yield

        return Bound("ABCMeta.register", run, (cls,))

    def class_attribute(self, cls, name):
        if name == "register" and self.virtual(cls) and self.find(cls, name) is None:
            return self.register(cls)
        if name == "__class__":
            return cls.meta or self.outer_of(type)
        if name in ("__name__", "__qualname__"):
            self.note_read(("attr", self.holder_name(cls), name), cls.born, (id(cls.names), name))
            if cls.kept.get("renamed"):
                return Unknown("str", name)
        if name == "__name__":
            return cls.name
        if name == "__qualname__":
            return cls.symbol.split("::")[1]
        if name == "__mro__":
            return tuple(cls.order)
        if name == "__bases__":
            return tuple(cls.bases) or (self.outer_of(object),)
        if name == "__dict__":
            return Native("attributes", owner=cls)
        if name == "__members__" and cls.members is not None:
            return Table(self.members_of(cls), site=cls.node)
        if cls.meta is not None:
            hook = self.find(cls.meta, "__getattribute__")
            if hook is not None and hook[0] is not SLOT:
                raise Stop("metaclass with __getattribute__")
            found = self.find(cls.meta, name)
            if found is not None and found[0] not in (SLOT, MISSING):
                if self.overriding(found[0]):
                    return (yield from self.bind_member(found[0], cls, cls.meta))
        found = self.find(cls, name)
        if found is not None:
            if found[0] is MISSING:
                self.expose(cls)
                self.hazard("attribute")
                return Unknown(why=f"{found[1].name}.{name}", wild=1)
            if found[0] is SLOT:
                if name == "__doc__":
                    return self.docstring(cls)
                return self.class_slot(found[1].real, name, cls)
            return (yield from self.bind_member(found[0], None, cls))
        if cls.meta is not None:
            found = self.find(cls.meta, name)
            if found is not None and found[0] not in (SLOT, MISSING):
                return (yield from self.bind_member(found[0], cls, cls.meta))
            hook = self.find(cls.meta, "__getattr__")
            if hook is not None and hook[0] is not SLOT:
                fn = yield from self.bind_member(hook[0], cls, cls.meta)
                return (yield from self.call(fn, [name]))
        if name == "mro":
            return Bound("type.mro", lambda m, a, k: value_of(Listing(cls.order)))
        if name == "__subclasses__":
            raise Stop("__subclasses__()")
        special = self.record_attribute(cls, name)
        if special is not MISSING:
            return special
        raise self.error(AttributeError, f"type object '{cls.name}' has no attribute '{name}'")

    def super_of(self, cls, receiver):
        return Super(cls, receiver)

    def super_attribute(self, obj, name):
        receiver = obj.receiver
        if isinstance(receiver, Class):
            cls, target = receiver, None
            if obj.cls not in cls.order and receiver.meta is not None:
                cls, target = receiver.meta, receiver
        elif isinstance(receiver, Instance) and isinstance(receiver.cls, Class):
            cls, target = receiver.cls, receiver
        else:
            raise Stop("super() of an undecided object")
        if obj.cls not in cls.order:
            raise self.error(TypeError, "obj must be an instance or subtype of type")
        found = self.find(cls, name, after=obj.cls)
        if found is None:
            raise self.error(AttributeError, f"'super' object has no attribute '{name}'")
        value, owner = found
        if value is MISSING:
            self.expose(receiver)
            return Unknown(why=f"{owner.name}.{name}", wild=1)
        if value is SLOT:
            if target is None:
                return self.class_slot(owner.real, name, cls)
            return self.slot(owner.real, name, target)
        if target is None and isinstance(value, Descriptor) and value.kind == "classmethod":
            return Method(value.function, receiver)
        return (yield from self.bind_member(value, target, cls))

    def function_attribute(self, obj, name):
        fn = obj
        if isinstance(obj, Method):
            if name == "__self__":
                return obj.receiver
            if name == "__func__":
                return obj.function
            fn = obj.function
            if not isinstance(fn, Function):
                return (yield from self.attribute(fn, name))
        self.note_read(("attr", self.holder_name(fn), name), fn.born, (id(fn.attrs), name))
        if name in fn.attrs:
            mark = self.changed_note(fn.node)
            if name in ("__annotations__", "__wrapped__") and mark is not None:
                self.touch(mark)
            return fn.attrs[name]
        if name in ("__name__", "__qualname__"):
            return fn.name if name == "__name__" else fn.symbol.split("::")[1]
        if name == "__module__":
            return fn.module.name
        if name == "__doc__":
            return self.docstring(fn)
        if name == "__dict__":
            return Native("attributes", owner=fn)
        if name == "__annotations__":
            if self.changed_note(fn.node) is not None:
                self.touch(self.changed_note(fn.node))
            return Unknown("dict", "annotations", wild=2)
        if name == "__defaults__":
            names = [x.arg for x in [*fn.node.args.posonlyargs, *fn.node.args.args]]
            for key in names:
                if (fn.node, key) in self.side.defaults:
                    self.touch(self.side.defaults[fn.node, key])
            return tuple(fn.defaults[n] for n in names if n in fn.defaults) or None
        if name in ("__code__", "__globals__", "__closure__", "__kwdefaults__"):
            raise Stop(f"function attribute {name}")
        if name == "__call__":
            return obj
        if name == "__get__":
            return Bound("function.__get__", lambda m, a, k: value_of(self.rebound(fn, a)))
        if hasattr(types.FunctionType, name):
            raise Stop(f"function attribute {name}")
        raise self.error(AttributeError, f"'function' object has no attribute '{name}'")

    def rebound(self, fn, args):
        return fn if args[0] is None else Method(fn, args[0])

    def docstring(self, owner):
        if owner.node in self.side.docs:
            raise Stop("reads a changed docstring")
        if owner.node is None or not isinstance(owner.node, (*FUNCTIONS, ast.ClassDef, ast.Module)):
            return None
        text = ast.get_docstring(owner.node, clean=False)
        if text and any(line[:1] in (" ", "\t") for line in text.split("\n")):
            return Unknown("str", "docstring")  # newer releases remove the indentation
        return text

    def descriptor_attribute(self, obj, name):
        if obj.kind == "property" and name in ("setter", "getter", "deleter"):

            def change(machine, args, named):
                parts = [obj.function, obj.setter, obj.deleter]
                parts[("getter", "setter", "deleter").index(name)] = args[0]
                return Descriptor("property", *parts)
                yield

            return Bound(f"property.{name}", change, (obj,))
        if name in ("fget", "__wrapped__", "__func__", "func"):
            return obj.function
        if name == "fset":
            return obj.setter
        if name == "__isabstractmethod__":
            return self.abstract(obj)
        if name in ("__doc__", "__name__") and obj.function is not None:
            return (yield from self.attribute(obj.function, name))
        if obj.kind == "staticmethod":
            return (yield from self.attribute(obj.function, name))
        raise Stop(f"attribute {name} of a {obj.kind}")

    def iterator_attribute(self, obj, name):
        """Methods of generators and of builtin iterators."""

        def run(machine, args, named):
            if name in ("__iter__", "__await__", "__aiter__"):
                return obj
            if name in ("__next__", "send"):
                if isinstance(obj, Generator):
                    item = yield from self.resume(obj, *(args if name == "send" else ()))
                else:
                    item = yield from self.advance(obj)
                if item is END:
                    result = obj.result if isinstance(obj, Generator) else None
                    raise self.error(
                        StopIteration, *([result] if result not in (None, MISSING) else [])
                    )
                return item
            if name == "throw":
                value = args[1] if len(args) > 1 and args[1] is not None else args[0]
                if isinstance(value, (Class, Outer)):
                    value = yield from self.call(value, [])
                item = yield from self.resume(obj, failure=Raised(value))
                if item is END:
                    raise self.error(StopIteration)
                return item
            if name == "close":
                return (yield from self.close(obj))
            raise Stop(f"generator method {name}")

        if isinstance(obj, Generator) and obj.kind == "async_generator":
            return self.async_generator_attribute(obj, name)
        known = ("__iter__", "__next__", "send", "throw", "close", "__await__")
        if name in (known if isinstance(obj, Generator) else known[:2]):
            return Bound(f"generator.{name}", run, (obj,))
        if name in ("__name__", "__qualname__") and isinstance(obj, Generator) and obj.function:
            return obj.function.name
        if name.startswith(("gi_", "cr_")):
            return Unknown(why=name)
        raise self.error(AttributeError, f"no attribute '{name}'")

    # Writing --------------------------------------------------------------------------------

    def holder_name(self, obj):
        """The name under which summaries keep the attributes of an object."""
        label = obj.cls if isinstance(obj, Instance) else obj
        name = getattr(label, "symbol", None) or getattr(label, "name", "")
        return f"{name} object" if isinstance(obj, Instance) else name

    def write_attribute(self, obj, name, value, cache=None):
        """Store into the attributes of an object without any hook."""
        if isinstance(obj, Class) and name in ("__name__", "__qualname__"):
            obj.kept["renamed"] = True
        holder = obj.names if isinstance(obj, Class) else obj.attrs
        born = 0 if isinstance(obj, Outer) else obj.born
        place, now = ("attr", self.holder_name(obj), name), lambda: holder.get(name, MISSING)
        if name == cache and not (self.active or self.first or self.wide):
            self.version += 1
            if obj.born <= (self.row_start or 0):
                self.age(value)
        else:
            self.note_write(place, born, (id(holder), name), now)
        holder[name] = value
        if isinstance(obj, Outer):
            self.stirred.add((obj.name, name))
        if obj in self.exposed_things:
            self.expose(value)

    def set_attribute(self, obj, name, value):
        if name in FIXED:
            raise Stop(f"replaces {name}")
        if isinstance(obj, Instance):
            if isinstance(obj.cls, Class):
                hook = self.find(obj.cls, "__setattr__")
                if hook is not None and hook[0] is MISSING:
                    self.expose(obj)
                    self.expose(value)
                    self.write_attribute(obj, name, Unknown(why=name, wild=1))
                    return
                if hook is not None and hook[0] is not SLOT:
                    fn = yield from self.bind_member(hook[0], obj, obj.cls)
                    yield from self.call(fn, [name, value])
                    return
            yield from self.set_plainly(obj, name, value)
        elif isinstance(obj, Class):
            if obj.meta is not None:
                hook = self.find(obj.meta, "__setattr__")
                if hook is not None and hook[0] not in (SLOT, MISSING):
                    fn = yield from self.bind_member(hook[0], obj, obj.meta)
                    yield from self.call(fn, [name, value])
                    return
            self.visit(obj, name)
            self.write_attribute(obj, name, value)
        elif isinstance(obj, Module):
            self.write_global(obj, name, value)
        elif isinstance(obj, (Function, Outer)):
            if isinstance(obj, Outer):
                self.restless("changes an outside module")
                self.operation(f"assignment to {obj.name}.{name}", [value])
                self.expose(value)
                if self.loose:
                    self.keep(f"assignment to {obj.name}.{name}", [value])
            self.write_attribute(obj, name, value)
        elif isinstance(obj, Method):
            raise self.error(AttributeError, "'method' object has no attribute")
        elif isinstance(obj, Native):
            yield from self.set_native(obj, name, value)
        elif isinstance(obj, Unknown):
            if obj.wild > 1:
                raise Stop("assignment to an attribute of an undecided object")
            self.alter(obj)
            self.outside(f"{obj.why}.{name}", [value], {})
        elif isinstance(obj, Table) and name == "default_factory":
            raise Stop("replaces the factory of a dictionary")
        else:
            raise self.error(AttributeError, f"no attribute '{name}'")

    def set_plainly(self, obj, name, value):
        """object.__setattr__ with descriptors."""
        cls = obj.cls
        if isinstance(cls, Class):
            found = self.find(cls, name)
            if found is not None and found[0] not in (SLOT, MISSING):
                member = found[0]
                if isinstance(member, Descriptor) and member.kind == "property":
                    if member.setter is None:
                        raise self.error(AttributeError, "can't set attribute")
                    yield from self.call(member.setter, [obj, value])
                    return
                if isinstance(member, Instance) and isinstance(member.cls, Class):
                    hook = self.find(member.cls, "__set__")
                    if hook is not None and hook[0] is not SLOT:
                        fn = yield from self.bind_member(hook[0], member, member.cls)
                        yield from self.call(fn, [obj, value])
                        return
            fixed = cls.members is not None and name in ("name", "value")
            if cls.record is not None and cls.record.get("frozen") or fixed:
                raise self.error(AttributeError, f"cannot assign to field '{name}'")
            slots = [c for c in cls.order if isinstance(c, Class) and "__slots__" in c.names]
            if slots and all(isinstance(c, Outer) or c in slots for c in cls.order):
                allowed = []
                for c in slots:
                    more = yield from self.unpack(c.names["__slots__"])
                    text = isinstance(c.names["__slots__"], str)
                    texts = [c.names["__slots__"]] if text else more or [name]
                    owner = c.name.lstrip("_")
                    allowed += [f"_{owner}{t}" if owner and private(t) else t for t in texts]
                if name not in allowed and "__dict__" not in allowed:
                    raise self.error(AttributeError, f"no attribute '{name}'")
        self.write_attribute(obj, name, value)

    def delete_member(self, obj, name):
        """The class decides what a deletion does. True when that was all."""
        for c in obj.cls.order:
            record = c.record if isinstance(c, Class) else None
            if record and (record.get("frozen") or record.get("tuple")):
                if c is obj.cls or name in record["fields"]:
                    raise self.error(AttributeError, f"cannot delete field '{name}'")
        found = self.find(obj.cls, name)
        member = found[0] if found is not None else None
        if isinstance(member, Descriptor) and member.kind == "property":
            if member.deleter is None:
                raise self.error(AttributeError, "can't delete attribute")
            yield from self.call(member.deleter, [obj])
            return True
        if isinstance(member, Instance) and isinstance(member.cls, Class):
            hook = self.find(member.cls, "__delete__")
            if hook is not None and hook[0] is not SLOT:
                fn = yield from self.bind_member(hook[0], member, member.cls)
                yield from self.call(fn, [obj])
                return True
        elif isinstance(member, (Unknown, Native)) and name not in obj.attrs:
            raise Stop("deletion of an undecided member")
        return False

    def delete_attribute(self, obj, name):
        self.restless("deletes an attribute")
        if isinstance(obj, (Outer, Unknown, Native)):
            self.alter(f"{obj.name}.{name}" if isinstance(obj, Outer) else obj)
        if name in FIXED:
            raise Stop(f"replaces {name}")
        if isinstance(obj, Module):
            self.note_read(("var", obj.node, name), obj.born, (id(obj.names), name))
        elif isinstance(obj, (Instance, Class, Function, Outer)):
            holder = obj.names if isinstance(obj, Class) else obj.attrs
            born = 0 if isinstance(obj, Outer) else obj.born
            self.note_read(("attr", self.holder_name(obj), name), born, (id(holder), name))
        if isinstance(obj, Instance):
            if isinstance(obj.cls, Class):
                hook = yield from self.call_special(obj, "__delattr__", [name])
                if hook is not MISSING:
                    return
                if (yield from self.delete_member(obj, name)):
                    return
            if name in obj.attrs:
                self.write_attribute(obj, name, None)
                del obj.attrs[name]
                return
            if obj.open:
                return
        elif isinstance(obj, Class) and name in obj.names:
            if obj.members is not None:
                raise Stop("deletion in an enumeration")
            self.visit(obj, name)
            self.write_attribute(obj, name, None)
            del obj.names[name]
            return
        elif isinstance(obj, Module) and name in obj.names:
            self.write_global(obj, name, None)
            del obj.names[name]
            return
        elif isinstance(obj, (Unknown, Native)):
            self.outside(f"deletion of {name}", [obj], {})
            return
        elif isinstance(obj, (Function, Outer)) and name in obj.attrs:
            del obj.attrs[name]
            return
        raise self.error(AttributeError, f"no attribute '{name}'")

    # Classes --------------------------------------------------------------------------------

    def s_ClassDef(self, s, fr):
        decorators = []
        for d in s.decorator_list:
            decorators.append((yield from self.ev(d, fr)))
        given = []
        for b in s.bases:
            value = yield from self.ev(b, fr)
            if isinstance(value, Native) and value.kind == "alias":
                value = value.data["origin"]
            given.append(value)
        named = {}
        for k in s.keywords:
            value = yield from self.ev(k.value, fr)
            if k.arg is None:
                raise Stop("class keywords from a mapping")
            named[k.arg] = value
        names = {"__module__": fr.module.name, "__qualname__": s.name}
        scope = Scope("class", s, fr.module, names, fr, self.world.info(s), function=fr.function)
        self.scopes.append(scope)
        yield from self.block(s, "body", scope)
        cls = yield from self.build_class(s, fr, given, named, names, scope)
        value = cls
        for d in decorators[::-1]:
            value = yield from self.decorate_class(d, value, cls)
        if not self.certain(cls, s, decorators):
            self.hazard("class statement")
        self.store(own_name(s), value, fr)

    def certain(self, cls, s, decorators):
        """A class statement that cannot fail. Python refuses many others when they run."""
        if s.keywords or cls.opaque or cls.members is not None or "__slots__" in cls.names:
            return False
        if not isinstance(cls.names.get("__qualname__"), str):
            return False
        real = [c.real for c in cls.order if isinstance(c, Outer) and c.real not in (object, ABC)]
        if not all(isinstance(r, type) for r in real):
            return False
        last = [r for r in real if not any(q is not r and issubclass(q, r) for q in real)]
        if len(last) > 1 or not all(r in EXTENDABLE or issubclass(r, BaseException) for r in last):
            return False
        if not decorators:
            return True
        if len(decorators) > 1 or getattr(decorators[0], "real", None) is not dataclass:
            return False
        inherited = any(isinstance(c, Class) and c.record for c in cls.order[1:])
        return not inherited and all(
            f["default"] is MISSING or plain(f["default"]) for f in cls.record["fields"]
        )

    def build_class(self, s, fr, given, named, names, scope):
        symbol = self.world.symbols.get(s, f"{fr.module.path}::{s.name}")
        bases = []
        for b in given:
            if isinstance(b, (Class, Outer)):
                bases.append(b)
            elif isinstance(b, Unknown):
                bases.append(Outer(b.why or "undecided base"))
            elif isinstance(b, Native) and b.kind == "named tuple":
                bases.append(b.data["cls"])
            else:
                raise Stop("unsupported base class")
        cls = Class(s.name, s, fr.module, bases, names, symbol)
        self.classes[scope] = cls
        meta = named.pop("metaclass", None)
        for b in bases:
            if meta is None and isinstance(b, Class) and b.meta is not None:
                meta = b.meta
        cls.order = self.resolution(cls, bases)
        cls.opaque = any(isinstance(c, Outer) and c.real is MISSING for c in cls.order)
        if isinstance(meta, Class):
            yield from self.run_metaclass(cls, meta, named)
        elif isinstance(meta, Unknown) or isinstance(meta, Outer) and meta.real is MISSING:
            self.consumed(cls)
            cls.opaque = True
            cls.order.append(Outer("metaclass"))
            self.outside("metaclass", [cls], named)
        if cls.opaque:
            self.consumed(cls)
            known = dict(self.exposed)
            self.outside(
                f"subclass of {next(c for c in cls.order if c not in self.known).name}", [cls], {}
            )
            self.handed |= dict.fromkeys(self.exposed.keys() - known.keys())
        cls.kept["abstract"] = self.unfinished(cls)
        yield from self.finish_class(cls, named)
        return cls

    def consumed(self, cls):
        """Outside code reads the whole namespace of a class while it is created."""
        for _, mark in self.changed_names(cls.node):
            self.restless("a changed name takes part in the creation of a class")
            self.touch(mark)

    def resolution(self, cls, bases):
        """C3 linearization. Known outside classes bring their own order."""
        lines = []
        for b in bases:
            if isinstance(b, Class):
                lines.append(list(b.order))
            elif isinstance(b.real, type):
                lines.append([self.outer_of(c) for c in b.real.__mro__])
            else:
                lines.append([b, self.outer_of(object)])
        lines.append(list(bases))
        order = [cls]
        while lines := [x for x in lines if x]:
            for line in lines:
                head = line[0]
                if not any(head in other[1:] for other in lines):
                    break
            else:
                raise self.error(TypeError, "cannot create a consistent method resolution order")
            order.append(head)
            for line in lines:
                if line[0] is head:
                    del line[0]
        root = self.outer_of(object)
        if root not in order:
            order.append(root)
        return order

    def finish_class(self, cls, named):
        for name, value in list(cls.names.items()):
            if isinstance(value, Descriptor) and value.kind == "cached_property":
                value.name = name
            if isinstance(value, Instance) and isinstance(value.cls, Class):
                yield from self.call_special(value, "__set_name__", [cls, name])
            if name in ("__init_subclass__", "__class_getitem__") and isinstance(value, Function):
                cls.names[name] = Descriptor("classmethod", value)
            if name == "__new__" and isinstance(value, Function):
                cls.names[name] = Descriptor("staticmethod", value)
        if "__eq__" in cls.names and "__hash__" not in cls.names:
            cls.names["__hash__"] = None
        yield from self.special_class(cls, named)
        found = self.find(cls, "__init_subclass__", after=cls)
        if found is not None and found[0] not in (SLOT, MISSING):
            fn = found[0].function if isinstance(found[0], Descriptor) else found[0]
            yield from self.call(Method(fn, cls), [], named)

    def run_metaclass(self, cls, meta, named):
        """A captured metaclass may replace __new__, __init__ and __call__."""
        cls.meta = meta
        self.consumed(cls)
        for name in ("__prepare__", "__new__"):
            found = self.find(meta, name)
            if found is not None and found[0] not in (SLOT, MISSING):
                if name == "__prepare__":
                    raise Stop("metaclass with __prepare__")
                self.making.append(cls)
                table = Table(cls.names)
                fn = found[0].function if isinstance(found[0], Descriptor) else found[0]
                made = yield from self.call(fn, [meta, cls.name, tuple(cls.bases), table], named)
                self.making.pop()
                if made is not cls:
                    raise Stop("metaclass returns another object")
        found = self.find(meta, "__init__")
        if found is not None and found[0] not in (SLOT, MISSING):
            table = Table(cls.names)
            args = [cls, cls.name, tuple(cls.bases), table]
            yield from self.call(found[0], args, named)

    def abstract(self, value):
        """The member carries the abstract flag."""
        if isinstance(value, Descriptor):
            return any(self.abstract(v) for v in (value.function, value.setter, value.deleter))
        return isinstance(value, (Function, Native)) and value in self.abstracts

    def unfinished(self, cls):
        """Names of abstract members without an implementation, when the class enforces them."""
        import abc

        enforced = any(isinstance(c, Outer) and isinstance(c.real, abc.ABCMeta) for c in cls.order)
        if not enforced and not (cls.meta and self.outer_of(abc.ABCMeta) in cls.meta.order):
            return []
        left = {name for name, value in cls.names.items() if self.abstract(value)}
        for b in cls.bases:
            for name in b.kept.get("abstract", ()) if isinstance(b, Class) else ():
                found = self.find(cls, name)
                if found is not None and self.abstract(found[0]):
                    left.add(name)
        return sorted(left)

    def construct(self, cls, args, named):
        """Call a class."""
        self.restless("calls a class")
        if cls.meta is not None:
            found = yield from self.call_special(cls, "__call__", args, named)
            if found is not MISSING:
                return found
        return (yield from self.create(cls, args, named))

    def create(self, cls, args, named):
        """type.__call__: __new__ and then __init__."""
        special = yield from self.special_create(cls, args, named)
        if special is not MISSING:
            return special
        found = self.find(cls, "__new__")
        if found is not None and found[0] not in (SLOT, MISSING):
            fn = found[0].function if isinstance(found[0], Descriptor) else found[0]
            obj = yield from self.call(fn, [cls, *args], named)
            if not (
                isinstance(obj, Instance) and isinstance(obj.cls, Class) and cls in obj.cls.order
            ):
                if isinstance(obj, Unknown):
                    raise Stop("undecided result of __new__")
                return obj
        else:
            if found is not None and found[0] is MISSING:
                self.outside(f"{found[1].name}.__new__", [cls, *args], named)
            obj = self.blank(cls, args)
            yield from self.fixed_value(obj, args, named)
        if cls.kept.get("protocol"):
            own = self.find(cls, "__init__")
            if own is not None and isinstance(own[0], (Function, Descriptor)):
                raise Stop("protocol with a constructor")  # refused by some releases only
            raise self.error(TypeError, "Protocols cannot be instantiated")
        yield from self.initialize(obj, args, named)
        return obj

    def fixed_value(self, obj, args, named):
        """An object of a class that extends a number, a text or a tuple gets its value at once."""
        real = [c.real for c in obj.cls.order if isinstance(c, Outer)]
        real = next((r for r in real if r in (int, float, complex, str, bytes, tuple)), None)
        if real is None:
            return
        if named or len(args) > 1:
            raise Stop(f"constructor of a class that extends {real.__name__}")
        if real is tuple:
            items = (yield from self.unpack(args[0])) if args else ()
            if items is None:
                raise Stop("undecided items of a class that extends tuple")
            obj.payload = tuple(items)
        elif all(type(a) in (int, float, bool, str, bytes) for a in args):
            obj.payload = self.native(real, *args)
        else:
            raise Stop(f"undecided value of a class that extends {real.__name__}")

    def blank(self, cls, args=()):
        """object.__new__ and the constructors of builtin bases."""
        left = cls.kept.get("abstract")
        if left and cls.record and any(n.startswith("__") for n in left):
            raise Stop("a data class with abstract special methods")
        if left:
            raise self.error(TypeError, f"abstract class {cls.name}: {', '.join(left)}")
        obj = Instance(cls)
        for c in cls.order:
            if isinstance(c, Outer) and isinstance(c.real, type):
                if issubclass(c.real, BaseException):
                    obj.attrs["args"] = tuple(args)
                    break
                if c.real in self.payloads:
                    obj.payload = self.payloads[c.real]()
                    break
        if cls.opaque:
            self.expose(obj)
        return obj

    def initialize(self, obj, args, named):
        found = self.find(obj.cls, "__init__")
        if found is None:
            return
        value, owner = found
        if value is MISSING:
            self.outside(f"{owner.name}.__init__", [obj, *args], named)
        elif value is SLOT:
            yield from self.call(self.slot(owner.real, "__init__", obj), args, named)
        else:
            fn = yield from self.bind_member(value, obj, obj.cls)
            result = yield from self.call(fn, args, named)
            if result is not None and not isinstance(result, Unknown):
                raise self.error(TypeError, "__init__() should return None")

    # Slots of outside classes ---------------------------------------------------------------

    def slot(self, real, name, obj):
        """A member of a known outside base class, bound to an object."""
        rule = self.slot_rule(real, name)
        if rule is not None:
            if rule[0] == "value":
                return rule[1](self, obj)
            return Bound(f"{real.__name__}.{name}", partially(rule[1], obj), (obj,))
        if isinstance(obj, Instance) and obj.payload is not MISSING:
            return self.value_attribute(obj.payload, name)
        label = f"{real.__module__}.{real.__qualname__}.{name}"

        def run(machine, args, named):
            return self.outside(label, [obj, *args], named)
            yield

        return Bound(label, run, (obj,))

    def class_slot(self, real, name, cls):
        """The same member through the class. Methods then expect the object first."""

        def run(machine, args, named):
            if name == "__new__":
                target = args[0]
                if target in self.making:
                    return target
                if isinstance(target, Class):
                    if self.making and issubclass(real, type):
                        return self.making[-1]
                    return self.blank(target, args[1:])
                raise Stop("__new__ of an outside class")
            if name in ("__init_subclass__", "__subclasshook__"):
                return None
            if name == "__call__" and args and isinstance(args[0], Class):
                return (yield from self.create(args[0], args[1:], named))
            if not args:
                raise self.error(TypeError, "missing an argument")
            return (yield from self.call(self.slot(real, name, args[0]), args[1:], named))

        value = vars(real).get(name)
        if plain(value) and not name.startswith("__"):
            return value
        rule = self.slot_rule(real, name) if isinstance(value, classmethod) else None
        if rule is not None and rule[0] == "call":
            return Bound(f"{real.__name__}.{name}", partially(rule[1], cls), (cls,))
        return Bound(f"{real.__name__}.{name}", run, (cls,))

    def layout(self, node):
        """Parameter names, defaults and annotations of a function node."""
        return parameters(node.args)


def value_of(value):
    """A finished generator with this result."""
    return value
    yield


def partially(rule, obj):
    def run(machine, args, named):
        return (yield from rule(machine, obj, args, named))

    return run


__all__ = ["SLOT", "Objects", "Group", "Thing", "value_of"]

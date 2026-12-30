"""Library objects of the abstract run. One small class describes each kind."""

import types

from scripts.avoid_check_arity import wrong_members
from scripts.avoid_check_object import value_of
from scripts.avoid_check_reach import STATELESS
from scripts.avoid_check_values import (
    END,
    MISSING,
    Bound,
    Broken,
    Class,
    Function,
    Generator,
    Instance,
    Iterator,
    Listing,
    Method,
    Native,
    Outer,
    Raised,
    Stop,
    Table,
    Unknown,
    bare,
    immutable,
)


class Kind:
    """Operations of one kind of object. Whatever is not described stops the run."""

    def attribute(self, m, v, name):
        raise Stop(f"{name} of {v.kind}")
        yield

    def assign(self, m, v, name, value):
        raise Stop(f"assignment to {name} of {v.kind}")
        yield

    def call(self, m, v, args, named):
        raise Stop(f"call of {v.kind}")
        yield

    def item(self, m, v, index):
        raise Stop(f"subscript of {v.kind}")
        yield

    def set_item(self, m, v, index, value):
        raise Stop(f"item assignment to {v.kind}")
        yield

    def iterate(self, m, v):
        raise Stop(f"iteration over {v.kind}")
        yield

    def enter(self, m, v, asynchronous):
        raise Stop(f"with statement of {v.kind}")
        yield

    def text(self, m, v, how):
        return Unknown("str", v.kind)
        yield

    def wait(self, m, v):
        raise Stop(f"await of {v.kind}")
        yield

    def pairs(self, m, v):
        raise Stop(f"mapping {v.kind}")

    def contains(self, m, v, x):
        raise Stop(f"membership in {v.kind}")

    def size(self, m, v):
        raise Stop(f"length of {v.kind}")

    def truth(self, m, v):
        return True

    def equal(self, m, a, b):
        return a is b

    def belongs(self, m, v, real):
        return None


class SliceKind(Kind):
    def attribute(self, m, v, name):
        if name in ("start", "stop", "step"):
            parts = v.data["parts"] or v.data["bounds"]
            return parts[("start", "stop", "step").index(name)]
        raise Stop(f"{name} of slice")
        yield

    def belongs(self, m, v, real):
        return real in (slice, object)


class AliasKind(Kind):
    """list[int], Optional[X], X | None."""

    def attribute(self, m, v, name):
        if name == "__origin__":
            return v.data["origin"]
        if name == "__args__":
            return tuple(v.data["args"])
        return (yield from m.attribute(v.data["origin"], name))

    def call(self, m, v, args, named):
        return (yield from m.call(v.data["origin"], args, named))

    def item(self, m, v, index):
        return v
        yield

    def equal(self, m, a, b):
        return True if a is b else Unknown("bool", "generic alias")


class TypingKind(Kind):
    """TypeVar, ParamSpec, NewType and similar objects without behavior."""

    def attribute(self, m, v, name):
        if name in ("args", "kwargs"):
            return v
        return Unknown(why=f"{name} of a type variable")
        yield

    def call(self, m, v, args, named):
        if v.data["name"] != "NewType" or len(args) != 1:
            raise Stop("call of a type variable")
        return args[0]
        yield


class NoteKind(Kind):
    """An annotation that is kept as text."""


class AttributesKind(Kind):
    """obj.__dict__"""

    def table(self, m, v):
        owner = v.data["owner"]
        if isinstance(owner, Class):
            m.consumed(owner)
            raise Stop("namespace of a class")
        if getattr(owner, "open", False):
            raise Stop("attributes that outside code may have changed")
        return owner.attrs

    def attribute(self, m, v, name):
        owner = v.data["owner"]
        if name == "update":

            def update(machine, args, named):
                pairs = []
                for a in args:
                    more = yield from machine.pairs(a)
                    if more is None:
                        raise Stop("undecided attributes")
                    pairs += more
                for k, x in [*pairs, *named.items()]:
                    if not isinstance(k, str):
                        raise Stop("undecided attribute name")
                    machine.write_attribute(owner, k, x)

            return Bound("__dict__.update", update, (v,))
        if name in ("get", "pop", "setdefault") and isinstance(owner, Class):
            raise Stop("namespace of a class")
        if name == "pop":

            def pop(machine, args, named):
                found = owner.attrs.get(args[0], args[1] if len(args) > 1 else MISSING)
                if found is MISSING:
                    raise machine.error(KeyError, args[0])
                if args[0] in owner.attrs:
                    machine.write_attribute(owner, args[0], None)
                    del owner.attrs[args[0]]
                return found
                yield

            return Bound("__dict__.pop", pop, (v,))
        if name in ("get", "items", "keys", "values", "copy"):
            return m.value_attribute(Table(self.table(m, v)), name)
        raise Stop(f"{name} of __dict__")
        yield

    def item(self, m, v, index):
        if not isinstance(index, str):
            raise Stop("undecided attribute name")
        owner = v.data["owner"]
        if isinstance(owner, Class):
            m.visit(owner, index)
            found = owner.names.get(index, MISSING)
        else:
            found = self.table(m, v).get(index, MISSING)
        if found is MISSING:
            raise m.error(KeyError, index)
        return found
        yield

    def set_item(self, m, v, index, value):
        if not isinstance(index, str):
            raise Stop("undecided attribute name")
        m.write_attribute(v.data["owner"], index, value)
        return
        yield

    def iterate(self, m, v):
        return (yield from m.iterate(Table(self.table(m, v))))

    def pairs(self, m, v):
        return list(self.table(m, v).items())

    def contains(self, m, v, x):
        if not isinstance(x, str):
            raise Stop("undecided attribute name")
        owner = v.data["owner"]
        if isinstance(owner, Class):
            m.visit(owner, x)
            return x in owner.names
        return x in self.table(m, v)

    def size(self, m, v):
        return len(self.table(m, v))

    def truth(self, m, v):
        return bool(self.table(m, v))

    def equal(self, m, a, b):
        raise Stop("comparison of attribute tables")


class NamespaceKind(Kind):
    """globals() or module.__dict__"""

    def attribute(self, m, v, name):
        if name == "get":

            def get(machine, args, named):
                if not isinstance(args[0], str):
                    raise Stop("undecided global name")
                try:
                    return (yield from machine.module_attribute(v.data["module"], args[0]))
                except Raised:
                    return args[1] if len(args) > 1 else None

            return Bound("globals.get", get, (v,))
        raise Stop(f"{name} of a module namespace")
        yield

    def item(self, m, v, index):
        if not isinstance(index, str):
            raise Stop("undecided global name")
        return m.read_global(v.data["module"], index, builtin=False)
        yield

    def set_item(self, m, v, index, value):
        if not isinstance(index, str):
            raise Stop("undecided global name")
        m.write_global(v.data["module"], index, value)
        return
        yield

    def contains(self, m, v, x):
        module = v.data["module"]
        if not isinstance(x, str):
            raise Stop("undecided global name")
        mark = m.changed_name(module.node, x)
        if mark is not None:
            m.touch(mark)
        if x not in module.names and module.stars:
            raise Stop("name of an outside star import")
        return x in module.names


class ViewKind(Kind):
    """keys(), values() and items() of a dictionary."""

    def members(self, v):
        t, part = v.data["table"], v.data["part"]
        if t.items is None:
            return None
        if part == "keys":
            return [bare(k) for k in t.items]
        if part == "values":
            return list(t.items.values())
        return [(bare(k), x) for k, x in t.items.items()]

    def iterate(self, m, v):
        t = v.data["table"]
        if t.items is None:
            return Unknown("iterator", "undecided dictionary", t.wild)
        return m.table_iterator(t, lambda: self.members(v))
        yield

    def size(self, m, v):
        t = v.data["table"]
        return Unknown("int", "undecided size") if t.items is None else len(t.items)

    def truth(self, m, v):
        t = v.data["table"]
        return None if t.items is None else bool(t.items)

    def contains(self, m, v, x):
        if v.data["part"] == "keys":
            return m.drive(m.contains(v.data["table"], x))
        members = self.members(v)
        if members is None:
            return Unknown("bool", "membership")
        return m.drive(m.contains(Listing(members), x))

    def equal(self, m, a, b):
        left, right = a, b
        groups = []
        for x in (left, right):
            if isinstance(x, Native) and x.kind == "view":
                members = self.members(x)
                if members is None or x.data["part"] == "values":
                    return Unknown("bool", "comparison of views")
                groups.append(m.drive(m.call(m.outer_of(set), [Listing(members)])))
            else:
                groups.append(x)
        return m.drive(m.equal(*groups))

    def text(self, m, v, how):
        for x in self.members(v) or ():
            yield from m.text(x, "__repr__")
        return Unknown("str", "text of a view")

    def attribute(self, m, v, name):
        members = self.members(v)
        if name in ("isdisjoint",) and members is not None:
            group = yield from m.call(m.outer_of(set), [Listing(members)])
            return m.value_attribute(group, name)
        raise Stop(f"{name} of a dictionary view")


class PartialKind(Kind):
    def call(self, m, v, args, named):
        d = v.data
        return (yield from m.call(d["function"], [*d["args"], *args], {**d["named"], **named}))

    def attribute(self, m, v, name):
        inner = v.data["function"]
        if isinstance(inner, Native) and inner.kind == "partial":
            raise Stop("a partial object of a partial object, which Python merges")
        if name == "func":
            return v.data["function"]
        if name == "args":
            return tuple(v.data["args"])
        if name == "keywords":
            return Table(v.data["named"])
        if name in ("__name__", "__qualname__"):
            raise m.error(AttributeError, "'functools.partial' object has no attribute")
        raise Stop(f"{name} of a partial object")
        yield


class CachedKind(Kind):
    """functools.lru_cache and functools.cache."""

    def call(self, m, v, args, named):
        table, function = v.data["table"], v.data["function"]
        key = yield from m.key((tuple(args), tuple(sorted(named.items()))))
        if key is MISSING or table.items is None:
            if table.items or v.data.get("vague"):
                raise Stop("undecided key of a cache")
            v.data["vague"] = True
            return (yield from m.call(function, args, named))
        if v.data.get("vague"):
            raise Stop("undecided key of a cache")
        if key not in table.items:
            value = yield from m.call(function, args, named)
            m.remember(table, value)
            table.items[key] = value
        if not immutable(table.items[key]):
            m.note_read(("object", "Native", "cached"), v.born, id(v))
        return table.items[key]

    def attribute(self, m, v, name):
        if name == "cache_clear":

            def clear(machine, args, named):
                machine.mutate(v.data["table"])
                v.data["table"].items = {}
                v.data["vague"] = False
                return None
                yield

            return Bound("cache_clear", clear, (v,))
        if name == "cache_info":
            return Bound("cache_info", lambda k, a, n: value_of(Unknown(why="cache_info")), (v,))
        if name == "__wrapped__":
            return v.data["function"]
        return (yield from m.attribute(v.data["function"], name))


class ManagerFunctionKind(Kind):
    """The result of contextlib.contextmanager."""

    def call(self, m, v, args, named):
        g = yield from m.call(v.data["function"], args, named)
        if not isinstance(g, Generator):
            raise Stop("contextmanager around another callable")
        return Native("manager", generator=g, source=v, args=tuple(args), named=dict(named))

    def attribute(self, m, v, name):
        return (yield from m.attribute(v.data["function"], name))


class ManagerKind(Kind):
    """An active or fresh generator based context manager."""

    def enter(self, m, v, asynchronous):
        g = v.data["generator"]
        if (g.kind == "async_generator") is not asynchronous:
            raise m.no_manager("__enter__")

        def step(failure=None):
            if asynchronous:
                return (yield from m.advance_async(g, failure))
            return (yield from m.resume(g, failure=failure))

        value = yield from step()
        if value is END:
            raise m.error(RuntimeError, "generator didn't yield")

        def leave(failure):
            if failure is None:
                if (yield from step()) is not END:
                    raise m.error(RuntimeError, "generator didn't stop")
                return False
            try:
                item = yield from step(Raised(failure))
            except Raised as error:
                if error.value is failure:
                    return False
                raise
            if item is not END:
                raise m.error(RuntimeError, "generator didn't stop after throw()")
            return True

        return value, leave, True

    def call(self, m, v, args, named):
        """The manager decorates a function and is created again for each call."""
        if len(args) != 1 or named:
            raise Stop("call of a context manager")
        return Native("managed", manager=v, function=args[0])
        yield


class ManagedKind(Kind):
    """A function that runs inside a context manager."""

    def call(self, m, v, args, named):
        manager = v.data["manager"]
        if manager.kind == "manager":
            d = manager.data
            manager = yield from m.call(d["source"], list(d["args"]), d["named"])
        return (yield from m.run_inside(manager, v.data["function"], args, named))

    def attribute(self, m, v, name):
        return (yield from m.attribute(v.data["function"], name))


class NullKind(Kind):
    """contextlib.nullcontext, suppress and closing."""

    def enter(self, m, v, asynchronous):
        d = v.data
        if d["name"] == "closing":

            def leave(failure):
                yield from m.call((yield from m.attribute(d["value"], "close")), [])
                return False

            return d["value"], leave, True
        if d["name"] == "suppress":

            def judge(failure):
                return failure is not None and m.matches(failure, tuple(d["value"]))
                yield

            return None, judge, True
        return d["value"], lambda failure: value_of(False), False
        yield


class DispatchKind(Kind):
    """functools.singledispatch and singledispatchmethod."""

    def call(self, m, v, args, named):
        at = 1 if v.data["method"] else 0
        if len(args) <= at:
            raise m.error(TypeError, "requires at least 1 positional argument")
        subject, registry = args[at], v.data["registry"]
        if isinstance(subject, Instance) and isinstance(subject.cls, Class):
            order = subject.cls.order
        else:
            real = None if isinstance(subject, (Unknown, Native)) else m.python_class(subject)
            if real is None:
                raise Stop("dispatch on an undecided class")
            order = [m.outer_of(c) for c in real.__mro__]
        for c in order:
            if c in registry:
                return (yield from m.call(registry[c], args, named))
        if any(isinstance(c, Native) or not isinstance(c, Class | Outer) for c in registry):
            raise Stop("dispatch on a generic type")
        abstract = [c for c in registry if isinstance(c, Outer) and c.real.__module__ != "builtins"]
        if abstract:
            raise Stop("dispatch on an abstract class")
        return (yield from m.call(v.data["function"], args, named))

    def attribute(self, m, v, name):
        if name != "register":
            return (yield from m.attribute(v.data["function"], name))

        def register(machine, args, named):
            machine.note_native(v)
            if len(args) == 2:
                v.data["registry"][args[0]] = args[1]
                return args[1]
            if isinstance(args[0], Function):
                notes = args[0].node.args
                first = [*notes.posonlyargs, *notes.args][1 if v.data["method"] else 0]
                kind = machine.peek(first.annotation, machine.module_scope(args[0].module))
                if kind is None and hasattr(first.annotation, "id"):
                    kind = machine.builtin(first.annotation.id)
                if not isinstance(kind, (Class, Outer)):
                    raise Stop("dispatch on a computed annotation")
                v.data["registry"][kind] = args[0]
                return args[0]
            kind = args[0]

            def attach(k, more, options):
                v.data["registry"][kind] = more[0]
                return more[0]
                yield

            return Bound("singledispatch.register", attach, (v,))
            yield

        return Bound("singledispatch.register", register, (v,))


class ModuleTableKind(Kind):
    """sys.modules in a test that is only followed for what it leaves behind."""

    def drop(self, m, name):
        """Later imports of the name initialize the module again."""
        names = [name] if isinstance(name, str) else list(m.modules)
        for n in names:
            if n not in m.modules:
                continue
            if not isinstance(name, str):
                m.note_write(("module", n, ""), 0)
            elif n not in m.late_modules:
                m.dropped[n] = m.modules[n]
            above, _, last = n.rpartition(".")
            if above in m.modules:
                m.note_write(("var", m.modules[above].node, last), 0)
        return m.modules.pop(name, MISSING) if isinstance(name, str) else Unknown(wild=2)

    def look(self, m, name):
        if isinstance(name, str) and name in m.modules:
            return m.modules[name]
        return Unknown(why="module", wild=2)

    def attribute(self, m, v, name):
        def get(machine, args, named):
            return self.look(machine, args[0])
            yield

        def pop(machine, args, named):
            found = self.drop(machine, args[0])
            return found if found is not MISSING else Unknown(why="module", wild=2)
            yield

        def names(machine, args, named):
            return Unknown(why="names of modules", wild=2 if name in ("values", "items") else 0)
            yield

        if name in ("get", "pop"):
            return Bound(f"sys.modules.{name}", get if name == "get" else pop, (v,))
        if name in ("keys", "values", "items", "copy"):
            return Bound(f"sys.modules.{name}", names, (v,))
        raise Stop(f"{name} of sys.modules")
        yield

    def contains(self, m, v, x):
        return True if isinstance(x, str) and x in m.modules else Unknown("bool", "module")

    def item(self, m, v, index):
        return self.look(m, index)
        yield

    def delete(self, m, v, index):
        self.drop(m, index)


def typelike(v):
    if isinstance(v, Native):
        return v.kind in ("alias", "typing")
    return v is None or isinstance(v, (Class, Outer))


class EnvironKind(Kind):
    """os.environ. Every read of one name sees the same undecided value."""

    def texts(self, m, *values):
        """Names and values are texts."""
        for v in values:
            if isinstance(v, Unknown):
                if v.kind != "str":
                    m.hazard("a value of the environment")
            elif not isinstance(getattr(v, "payload", v), str):
                raise m.error(TypeError, "str expected")

    def read(self, m, v, name):
        self.texts(m, name)
        known = v.data["known"]
        if not isinstance(name, str):
            return Unknown(why="environment")
        if name not in known:
            known[name] = Unknown(why=f"environment {name}")
        return known[name]

    def attribute(self, m, v, name):
        def get(machine, args, named):
            found = self.read(machine, v, args[0])
            default = args[1] if len(args) > 1 else named.get("default")
            if isinstance(found, Unknown):
                if machine.choose(2, "environment"):
                    return default
                return Unknown("str", "environment")
            return default if found is MISSING else found
            yield

        def change(machine, args, named):
            machine.note_native(v)
            if name == "pop":
                found = yield from get(machine, args, named)
                if isinstance(args[0], str):
                    v.data["known"][args[0]] = MISSING
                return found
            if name == "setdefault":
                found = yield from get(machine, args, named)
                self.texts(machine, found)
                if isinstance(args[0], str):
                    v.data["known"][args[0]] = found
                return found
            if name == "clear":
                raise Stop("environment is cleared")
            for a in args:
                for k, x in (yield from machine.pairs(a)) or ():
                    yield from self.set_item(machine, v, k, x)
            for k, x in named.items():
                yield from self.set_item(machine, v, k, x)

        if name in ("get",):
            return Bound("os.environ.get", get, (v,))
        if name in ("pop", "setdefault", "update", "clear"):
            return Bound(f"os.environ.{name}", change, (v,))
        if name in ("copy", "items", "keys", "values"):
            return Bound(
                f"os.environ.{name}", lambda k, a, n: value_of(Unknown(why="environment")), (v,)
            )
        raise Stop(f"{name} of the environment")
        yield

    def item(self, m, v, index):
        found = self.read(m, v, index)
        if isinstance(found, Unknown):
            m.hazard("environment")
            return Unknown("str", "environment")
        if found is MISSING:
            raise m.error(KeyError, index)
        return found
        yield

    def set_item(self, m, v, index, value):
        m.note_native(v)
        m.restless("changes the environment")
        self.texts(m, index, value)
        if not isinstance(index, str):
            raise Stop("undecided environment name")
        v.data["known"][index] = value if isinstance(value, str) else Unknown("str", "environment")
        return
        yield

    def contains(self, m, v, x):
        found = self.read(m, v, x)
        return (
            Unknown("bool", "environment") if isinstance(found, Unknown) else found is not MISSING
        )

    def pairs(self, m, v):
        return None

    def iterate(self, m, v):
        return Unknown("iterator", "environment")
        yield


class SearchPathKind(Kind):
    """sys.path. Changes only matter for names that the snapshot could supply."""

    def attribute(self, m, v, name):
        def change(machine, args, named):
            machine.restless("changes the module search path")
            machine.moved_path = True
            return None
            yield

        if name in ("insert", "append", "extend", "remove", "pop"):
            return Bound(f"sys.path.{name}", change, (v,))
        raise Stop(f"{name} of sys.path")
        yield

    def contains(self, m, v, x):
        return Unknown("bool", "sys.path")

    def iterate(self, m, v):
        return Unknown("iterator", "sys.path")
        yield

    def item(self, m, v, index):
        return Unknown("str", "sys.path")
        yield

    def set_item(self, m, v, index, value):
        m.restless("changes the module search path")
        m.moved_path = True
        return
        yield


KINDS = {
    "slice": SliceKind(),
    "alias": AliasKind(),
    "typing": TypingKind(),
    "note": NoteKind(),
    "attributes": AttributesKind(),
    "namespace": NamespaceKind(),
    "view": ViewKind(),
    "partial": PartialKind(),
    "cached": CachedKind(),
    "manager function": ManagerFunctionKind(),
    "manager": ManagerKind(),
    "managed": ManagedKind(),
    "null": NullKind(),
    "dispatch": DispatchKind(),
    "environ": EnvironKind(),
    "module table": ModuleTableKind(),
    "search path": SearchPathKind(),
}


class Natives:
    """Route the operations of library objects to their kind."""

    def kind_of(self, v):
        found = KINDS.get(v.kind)
        if found is None:
            raise Stop(f"object of kind {v.kind}")
        if getattr(v, "lost", False):
            raise Broken(f"{v.kind} that outside code may have changed")
        if v.kind != "environ" and v.kind not in STATELESS:
            self.note_read(("object", type(v).__name__, v.kind), v.born, id(v))
        return found

    def opaque(self, v):
        return isinstance(v, Outer)

    def native_attribute(self, v, name):
        return (yield from self.kind_of(v).attribute(self, v, name))

    def set_native(self, v, name, value):
        yield from self.kind_of(v).assign(self, v, name, value)

    def call_native(self, v, args, named):
        return (yield from self.kind_of(v).call(self, v, args, named))

    def native_truth(self, v):
        return self.kind_of(v).truth(self, v)

    def equal_native(self, a, b):
        first = a if isinstance(a, Native) else b
        return self.kind_of(first).equal(self, a, b)

    def order_native(self, fn, a, b):
        self.hazard("comparison")
        return Unknown("bool", "comparison of library objects")

    def combine_native(self, name, fn, a, b):
        """X | Y of types builds a union. Everything else is not described."""
        for v in (a, b):
            if isinstance(v, Native) and hasattr(KINDS.get(v.kind), "combine"):
                return KINDS[v.kind].combine(self, v, name, a, b)
        if name == "or" and all(typelike(v) for v in (a, b)):
            self.available("operator | of classes", TypeError)
            return Native("alias", origin=None, args=(a, b), union=True)
        for v in (a, b):
            if isinstance(v, Outer) and v.real is MISSING:
                return self.outside(f"operator {name}", [a, b], {})
        raise Stop(f"operator {name} of a library object")

    def native_pairs(self, v):
        return self.kind_of(v).pairs(self, v)

    def native_item(self, v, index):
        if isinstance(v, Outer):
            if isinstance(v.real, types.BuiltinFunctionType | types.FunctionType):
                raise self.error(TypeError, "object is not subscriptable")
            if isinstance(v.real, type) and v.real.__module__ != "typing":
                if not hasattr(v.real, "__class_getitem__") and type(v.real) is type:
                    if v.real is not type:
                        raise self.error(TypeError, "type is not subscriptable")
                self.hazard("a newer generic type")
            top, _, last = v.name.rpartition(".")
            if top in ("typing", "typing_extensions") or last == "Callable":
                if wrong_members(last, self.listed(index)):
                    raise Stop(f"{v.name} with other members")
            if isinstance(v.real, type) or v.real is not MISSING:
                return Native("alias", origin=v, args=self.listed(index), union=self.unites(v))
            if v.name.split(".")[0] in self.type_modules:
                return Native("alias", origin=v, args=self.listed(index), union=False)
            return self.outside(f"{v.name}[]", [index], {})
        return (yield from self.kind_of(v).item(self, v, index))

    def listed(self, index):
        return index if isinstance(index, tuple) else (index,)

    def unites(self, v):
        return v.name in ("typing.Optional", "typing.Union")

    def set_native_item(self, v, index, value):
        if isinstance(v, Outer):
            self.outside(f"{v.name}[]", [index, value], {})
            return
        yield from self.kind_of(v).set_item(self, v, index, value)

    def native_contains(self, v, x):
        if isinstance(v, Outer):
            self.outside(f"membership in {v.name}", [x], {})
            return Unknown("bool", "membership")
        return self.kind_of(v).contains(self, v, x)

    def iterate_native(self, v):
        if isinstance(v, Outer):
            if v.real is not MISSING:
                raise Stop(f"iteration over {v.name}")
            return self.outside(f"iteration over {v.name}", [], {})
        return (yield from self.kind_of(v).iterate(self, v))

    def native_text(self, v, how):
        return (yield from self.kind_of(v).text(self, v, how))

    def native_belongs(self, v, real):
        return self.kind_of(v).belongs(self, v, real)

    def open_native(self, v, asynchronous):
        return (yield from self.kind_of(v).enter(self, v, asynchronous))

    def run_inside(self, manager, function, args, named):
        """Call a function inside of a context manager."""
        value, leave, alert = yield from self.open_manager(manager)
        del value
        self.guards.append(alert)
        failure = found = None
        try:
            found = yield from self.call(function, args, named)
        except Raised as error:
            failure = error
        self.guards.pop()
        swallowed = yield from leave(None if failure is None else failure.value)
        if failure is not None and not swallowed:
            raise failure
        return found


__all__ = ["KINDS", "Iterator", "Kind", "Method", "Natives"]

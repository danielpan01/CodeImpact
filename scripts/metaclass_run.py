"""Follow classes that a captured metaclass builds. Extends the operation producer for milestone 98.

The rules are in `datasets/metaclass-flow-v1/CONTRACT.md`. `extended()` puts the classes of this
module in the place of the ones that they extend. Until a run defines a project metaclass every
step is the parent's own, except for the parent errors that section 7 of the contract lists.
"""

import ast
import builtins
import contextlib
from dataclasses import dataclass

from scripts import operation_bypass, operation_harness, operation_library
from scripts.operation_engine import VALUES, Frame, Run, contents
from scripts.operation_targets import title
from scripts.operation_values import (
    NATIVE,
    NONE,
    Args,
    Const,
    Extern,
    Func,
    Gen,
    Inst,
    Iter,
    Klass,
    Map,
    Method,
    Mock,
    Mod,
    Native,
    Raised,
    Seq,
    Stop,
    Super,
    Unknown,
    Wrapper,
    key,
)

TYPE = NATIVE["type"]
ABSTRACT = "abc.ABCMeta"
# What a supported metaclass may define with two underscores. Any other hook is refused.
HOOKS = frozenset("__new__ __init__ __call__".split())
# Python stores a plain function of these names as a static or class method.
WRAPPED = ("__new__", "__init_subclass__", "__class_getitem__")
FACTS = frozenset("__module__ __qualname__ __doc__ __annotations__".split())
OUTSIDE = frozenset(("abc.ABC", "typing.Generic"))
# Answers of `type` itself. No attribute of the class or of a supported metaclass hides them.
FIXED = frozenset(
    "__name__ __qualname__ __module__ __mro__ __bases__ __dict__ __doc__ __annotations__".split()
)
# Outside functions that make a class from its bases, or count its abstract members again.
MAKERS = frozenset(
    """types.new_class types.prepare_class dataclasses.make_dataclass
    abc.update_abstractmethods""".split()
)
DESCRIPTORS = frozenset(("types.DynamicClassAttribute", "enum.property"))
BUILTIN = frozenset(dir(builtins))
OUTER = frozenset((ABSTRACT, "enum.EnumMeta", "enum.EnumType"))
CELL = Klass("cell", [NATIVE["object"]])
CELL.mro = [CELL, NATIVE["object"]]


@dataclass
class Site:
    """One class statement whose metaclass is running."""

    cls: Klass
    meta: Klass
    node: ast.ClassDef
    body: dict
    cell: object = None
    notes: object = None
    done: bool = False


def special(name):
    return type(name) is str and name[:2] == name[-2:] == "__"


def metaclass(v):
    """Is this a captured class that derives from `type`?"""
    return type(v) is Klass and v.native is None and TYPE in v.mro


def maker(v):
    """The project metaclass of a class, or None."""
    return v.meta.get("maker") if type(v) is Klass else None


def level(cls):
    """The metaclass of a base: a captured one, `abc.ABCMeta` by its name, or None for `type`."""
    if type(cls) is Extern:
        return ABSTRACT if cls.name == "abc.ABC" else None
    if maker(cls) is not None:
        return maker(cls)
    abstract = any(
        c.name == "abc.ABC" if type(c) is Extern else c.meta.get("abc")
        for c in getattr(cls, "mro", ())
    )
    return ABSTRACT if abstract else None


def typed(cls):
    """Is `type` itself the type of this class? The parent says so for every captured class."""
    if type(cls) is not Klass or cls.native is not None:
        return True
    if maker(cls) is not None or cls.opaque or cls.style == "enum" or level(cls) is not None:
        return False
    return all(type(c) is Klass or c.name == "typing.Generic" for c in cls.mro)


def derives(a, b):
    if b is None or a is b:
        return True
    if b == ABSTRACT:
        return type(a) is Klass and bool(a.meta.get("abstract"))
    return type(a) is Klass and b in a.mro


def celled(node):
    """Does a method use `super` or `__class__`? Then the namespace carries a cell."""
    pending = [(x, False) for x in node.body]
    while pending:
        x, inside = pending.pop()
        if inside and isinstance(x, ast.Name) and x.id in ("super", "__class__"):
            return True
        if isinstance(x, ast.ClassDef):
            outer = [*x.decorator_list, *x.bases, *x.keywords]
            pending += [(c, inside) for c in outer]
            continue
        inside |= isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
        pending += [(c, inside) for c in ast.iter_child_nodes(x)]
    return False


def plain(raw):
    """The function behind `__new__`, or None for the builtin one."""
    if type(raw) is Wrapper and raw.kind == "staticmethod":
        raw = raw.parts["fn"]
    if type(raw) is Native:
        return None
    if type(raw) is not Func:
        raise Stop("decorated metaclass method")
    return raw


def abstract(v):
    """Is this member marked by `abc.abstractmethod`, also below a property or class method?"""
    table = v.fields if type(v) is Func else v.parts if type(v) is Wrapper else {}
    return "abstract" in table or any(
        abstract(table[k]) for k in ("fn", "fget", "fset", "fdel") if k in table
    )


def given(value):
    """A step that is done at once."""
    return value
    yield


def undecided(raw):
    """Can this class attribute be a data descriptor of outside code?"""
    kind = raw.name if type(raw) is Extern else raw.kind if type(raw) is Unknown else "str"
    outside = (kind or "?").partition(".")[0] not in operation_library.STDLIB
    if type(raw) is Unknown and not raw.known and raw.kind is None:
        return False
    if type(raw) is Unknown and "decorated" in raw.known or kind in DESCRIPTORS:
        return True
    return type(raw) is Mock or "mock." in (kind or "") or outside and kind not in BUILTIN


def crowded(cls, names):
    """May a slot have the name of a class attribute? Python refuses such a class."""
    slots = names.get("__slots__")
    if slots is None:
        return False
    listed = slots.items if type(slots) is Seq else [slots]
    if type(slots) not in (Const, Seq) or any(type(x) is not Const for x in listed):
        return True
    private = f"_{cls.name.lstrip('_')}"
    words = [x.value for x in listed]
    if FACTS & set(words):
        return True  # The class body also binds some of these.
    return any({x, f"{private}{x}"} & names.keys() for x in words)


def held(values):
    """Classes among some arguments, also inside plain containers."""
    pending, out = list(values), []
    while pending:
        v = pending.pop()
        if type(v) is Seq:
            pending += v.items
        elif type(v) is Klass:
            out.append(v)
    return out


class MetaRun(Run):
    """The steps that a metaclass changes.

    An override returns the parent's own generator where it has nothing to add. A level of its own
    would use up the stack of a deep run and end a proof that the parent completes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.metas = False  # a project metaclass exists
        self.sites = []
        self.makers = {}  # class statement -> its metaclass
        self.notes = []  # what stands for the annotations in these namespaces
        self.tables = {}  # namespaces that a metaclass received, each with its class
        self.proxies = {}  # what `cls.__dict__` gave

    # Making a class

    def linearize(self, cls):
        """`abc.ABCMeta` leaves the order of a metaclass. The flag `abstract` stands for it."""
        given = cls.bases
        abstract = any(type(b) is Extern and b.name == ABSTRACT for b in given)
        if abstract:
            kinds = [TYPE if type(b) is Extern and b.name == ABSTRACT else b for b in given]
            cls.bases = [b for i, b in enumerate(kinds) if b not in kinds[:i]]
        try:
            super().linearize(cls)
        finally:
            cls.bases = given
        if TYPE in cls.mro:
            self.metas = True
            inherited = any(type(b) is Klass and b.meta.get("abstract") for b in given)
            cls.meta["abstract"] = abstract or inherited

    def s_ClassDef(self, s, f):
        return self.define(s, f) if self.metas else super().s_ClassDef(s, f)

    def define(self, s, f):
        """One class statement while a project metaclass exists."""
        decorators = []
        for d in s.decorator_list:
            decorators.append((yield from self.ev(d, f)))
        cls, given, options = yield from self.header(s, f)
        meta = self.chosen(given, cls, s)
        self.linearize(cls)
        if type(meta) is Klass:
            self.vet(cls, meta, s)
        frame = yield from self.classbody(cls, s, f)
        value = cls
        if type(meta) is Klass:
            value = yield from self.manufacture(cls, meta, options, frame, s, f)
        else:
            cls.ns = frame.names
            yield from self.finish(cls, options, s, f)
        for d, node in zip(reversed(decorators), reversed(s.decorator_list), strict=True):
            value = yield from self.decorate(d, value, node, f)
        if f.kind == "class":
            f.names[s.name] = value
        else:
            self.store(s.name, value, f)
        return None

    def header(self, s, f):
        """The class before its body, the given metaclass and the other keywords."""
        bases = Args()
        for b in s.bases:
            if isinstance(b, ast.Starred):
                raise Stop("dynamic class bases")
            bases.append((yield from self.ev(b, f)))
            if type(bases[-1]) not in (Klass, Extern, Unknown):
                raise Stop("class base that is no class")
        kept = [b for i, b in enumerate(bases) if not self.implied(i, bases, s.bases)]
        prefix = {"class": f.cls, "function": f.func}.get(f.kind)
        prefix = f"{prefix.qual}." if prefix is not None else ""
        cls = Klass(title(s), Args(kept), module=f.module, qual=prefix + title(s), node=s)
        given, options = None, {}
        for k in s.keywords:
            value = yield from self.ev(k.value, f)
            if k.arg is None:
                raise Stop("dynamic class keywords")
            if k.arg != "metaclass":
                options[k.arg] = value
            elif metaclass(value):
                given = value
            elif type(value) is Extern and value.name in (ABSTRACT, "enum.EnumMeta"):
                cls.meta["abc"] = value.name == ABSTRACT
                given = ABSTRACT if cls.meta["abc"] else None
            elif type(value) in (Extern, Unknown):
                cls.opaque = True
            elif value is not TYPE:
                raise Stop("project metaclass")
        return cls, given, options

    def chosen(self, given, cls, node):
        """The most derived metaclass."""
        best = given
        for other in map(level, cls.bases):
            if derives(best, other):
                continue
            if not derives(other, best):
                self.throw("TypeError", node)
            best = other
        return best

    def vet(self, cls, meta, node):
        """Stop at every form that the contract refuses."""
        for c in meta.mro:
            if c.native is not None:
                continue
            if type(c) is not Klass or c.opaque or maker(c) is not None:
                raise Stop("metaclass with an outside base")
            for name in c.ns:
                if name == "mro" or special(name) and name not in HOOKS | FACTS:
                    raise Stop(f"metaclass with {name}")
        if TYPE in cls.mro:
            raise Stop("metaclass of a metaclass")
        outside = {c.name for c in cls.mro if type(c) is Extern}
        builtin = {c.native for c in cls.mro if type(c) is Klass and c.native}
        if cls.opaque or not outside <= OUTSIDE or builtin != {"object"}:
            raise Stop("project metaclass with an outside base")
        plain_generic = any(type(b) is Extern and b.name == "typing.Generic" for b in cls.bases)
        if plain_generic or any(isinstance(b, ast.Subscript) for b in node.bases):
            raise Stop("project metaclass with a generic base")

    def classbody(self, cls, s, f):
        """Run the class body."""
        cls.absent = self.side.absent.get((f.module.path, cls.qual), {})
        outer = f if f.kind != "class" else f.outer
        frame = Frame("class", outer, f.module, scope=self.world.scope(s), cls=cls)
        frame.names["__module__"] = Const(f.module.name)
        local = outer.kind != "module"
        frame.names["__qualname__"] = Unknown("str") if local else Const(cls.qual)
        if ast.get_docstring(s, clean=False) is not None:
            frame.names["__doc__"] = Const(ast.get_docstring(s, clean=False))
        self.told(cls, s)
        saved = self.dirty
        sig = yield from self.toplevel(s.body, frame)
        self.dirty = saved or self.dirty
        if sig is not None:
            raise Stop("class control flow")
        return frame

    def finish(self, cls, options, s, f, strict=False):
        """What `type.__new__` does once the class has its attributes."""
        yield from operation_library.finish_class(self, cls, s)
        for name, value in list(cls.ns.items()):
            if type(value) is Inst:
                try:
                    yield from self.ask(value, "__set_name__", [cls, Const(name)], s)
                except Raised:
                    if strict:  # Python 3.12 stopped wrapping it in another exception
                        raise Stop("exception in __set_name__") from None
                    raise
        if "__del__" in cls.ns:
            entry = ("function", cls.module.path, f"{cls.qual}.__del__")
            self.leave(entry, "object release", getattr(cls.ns["__del__"], "node", s))
        for c in cls.mro[1:]:
            if type(c) is not Klass and not (
                type(c) is Extern and c.name.partition(".")[0] in operation_library.STDLIB
            ):
                self.expose(cls, "outside base class")
                break
        for c in cls.mro[1:]:
            if type(c) is Klass and "__init_subclass__" in c.ns:
                hook = c.ns["__init_subclass__"]
                if type(hook) is Wrapper:
                    hook = hook.parts["fn"]
                yield from self.call(hook, Args([cls]), options, s, f)
                return
        if options and strict:
            self.throw("TypeError", s)

    def manufacture(self, cls, meta, options, frame, s, f):
        """Call the metaclass with the finished namespace. Returns what the statement binds."""
        for mark in (self.side.shaped.get(id(s)), *cls.taint.values(), *cls.absent.values()):
            self.observe(mark)
        site = Site(cls, meta, s, frame.names)
        names = dict(frame.names)
        if cls.meta.get("annotations"):
            site.notes = Unknown("dict")
            self.notes.append(site.notes)
            first = {name: names.pop(name) for name in ("__module__", "__qualname__")}
            names = first | {"__annotations__": site.notes} | names
        if celled(s):
            site.cell = names["__classcell__"] = Inst(CELL)
        self.makers[id(s)] = meta
        space = Map({key(Const(name)): (Const(name), v) for name, v in names.items()})
        self.tables[id(space)] = space, cls, frame.names
        args = Args([Const(cls.name), Seq("tuple", cls.bases), space])
        self.sites.append(site)
        try:
            new = plain(self.find(meta, "__new__")[0])
            if new is None:
                out = yield from self.create(meta, args, options, s, f)
            else:
                out = yield from self.call(new, Args([meta, *args]), options, s, f)
            if type(out) is Klass and out is not cls or type(out) is Unknown:
                raise Stop("metaclass gives another class")
            if out is cls:
                init = self.find(meta, "__init__")[0]
                if type(init) is Func:
                    done = yield from self.call(Method(init, cls), args, options, s, f)
                    if type(done) in VALUES and done is not NONE:
                        if type(done) is not Const or done.value is not None:
                            self.throw("TypeError", s)
                elif type(init) is not Native:
                    raise Stop("decorated metaclass method")
        finally:
            self.sites.pop()
        return out

    def create(self, meta, args, options, node, f):
        """`type.__new__(meta, name, bases, namespace, **options)` for the statement that runs."""
        site = self.sites[-1] if self.sites else None
        if site is None or site.done or meta is not site.meta or len(args) != 3:
            raise Stop("class made outside a class statement")
        cls, (name, bases, space) = site.cls, args
        if type(name) is not Const or name.value != cls.name:
            raise Stop("class under another name")
        if type(bases) is not Seq or bases.kind != "tuple" or bases.open:
            raise Stop("undecided class bases")
        if len(bases.items) != len(cls.bases) or any(
            a is not b for a, b in zip(bases.items, cls.bases, strict=True)
        ):
            raise Stop("class with other bases")
        if type(space) is not Map or space.open:
            raise Stop("dynamic class namespace")
        names = {k.value if type(k) is Const else None: v for k, v in space.items.values()}
        if not all(type(name) is str for name in names):
            raise Stop("dynamic class namespace")
        if names.pop("__classcell__", None) is not site.cell:
            raise Stop("class cell lost")
        if names.pop("__annotations__", None) is not site.notes:
            raise Stop("annotations made by a metaclass")
        site.done, body = True, site.body
        for name in [name for name in names if names[name] is not body.get(name)]:
            if self.wary:
                self.placed.setdefault(id(cls), []).append(names[name])
            else:
                cls.taint.pop(name, None)
        cls.ns = names
        cls.meta["maker"] = meta
        cls.meta["abc"] = bool(meta.meta.get("abstract"))
        if names.get("__slots__") is not body.get("__slots__") or crowded(cls, names):
            raise Stop("slots beside attributes")
        yield from self.finish(cls, options, site.node, f, strict=True)
        if cls.meta["abc"]:
            for name in {name for b in cls.bases for name in self.owed(b)}:
                if self.governing(cls, name) is not None:
                    raise Stop("abstract member below a metaclass attribute")
        cls.meta["owed"] = self.owed(cls)
        return cls

    def owed(self, cls):
        """The abstract members that `abc.ABCMeta` counts: own ones and what its bases still owe."""
        if type(cls) is not Klass or level(cls) is None:
            return frozenset()
        if maker(cls) is not None and not maker(cls).meta.get("abstract"):
            return frozenset()
        if "owed" in cls.meta:
            return cls.meta["owed"]
        own = {name for name, v in cls.ns.items() if abstract(v)}
        for name in {name for b in cls.bases for name in self.owed(b)}:
            if any(type(c) is Klass and name in c.ns and c.ns[name] for c in cls.mro):
                seen = next(c.ns[name] for c in cls.mro if type(c) is Klass and name in c.ns)
                own |= {name} if abstract(seen) else set()
        return frozenset(own)

    def looked(self, table, index):
        """A lookup of one name in a namespace reads what the class body bound there."""
        if type(table) is not Map or type(index) is not Const or type(index.value) is not str:
            return
        if index.value == "__annotations__":
            _, notes = table.items.get(key(index), (None, None))
            if notes is not None and any(notes is x for x in self.notes):
                raise Stop("annotations read by a metaclass")
        _, cls, body = self.tables.get(id(table), (None, None, None))
        if cls is None:
            return
        now, was = table.items.get(key(index)), body.get(index.value)
        if now is None and was is None:
            mark = cls.absent.get(index.value)
        else:
            mark = cls.taint.get(index.value) if now is not None and now[1] is was else None
        if mark is not None:
            self.hit(mark)

    def getitem(self, v, index, node):
        if id(v) in self.proxies and type(index) is Const and index.value in WRAPPED:
            raise Stop("special name in the namespace of a class")
        self.looked(v, index)
        return super().getitem(v, index, node)

    def contains(self, v, item, node):
        if id(v) in self.proxies and type(item) is Const and special(item.value):
            raise Stop("special name in the namespace of a class")
        if type(item) is Const and item.value == "__annotations__":
            self.looked(v, item)
        return super().contains(v, item, node)

    def setitem(self, v, *rest):
        if id(v) in self.proxies:
            raise Stop("write to the namespace of a class")
        return super().setitem(v, *rest)

    def native(self, v, name, args, kw, node, f):
        if id(v) in self.proxies and name not in ("get", "items", "keys", "values", "copy"):
            raise Stop("namespace of a class")
        if name in ("get", "pop", "setdefault", "__getitem__", "__contains__") and args:
            self.looked(v, args[0])
        return super().native(v, name, args, kw, node, f)

    # A class as an object

    def type(self, v):
        if id(v) in self.proxies:
            raise Stop("namespace of a class")
        if maker(v) is None and not typed(v):
            raise Stop("type of a class with an outside metaclass")
        return maker(v) or super().type(v)

    def instance(self, v, kind):
        if maker(v) is None or type(kind) is Seq:
            if type(kind) is Extern and kind.name in OUTER and not typed(v):
                raise Stop("type of a class with an outside metaclass")
            return super().instance(v, kind)
        if type(kind) is Inst:
            raise Stop("class test against an object")
        return self.subclass(maker(v), kind)

    def subclass(self, cls, kind):
        if type(kind) is Extern and kind.name == ABSTRACT and metaclass(cls):
            return bool(cls.meta.get("abstract"))
        return super().subclass(cls, kind)

    def peek(self, cls, name):
        """The definition of a name alone. A look at it is no read of its value."""
        self.glancing = True
        found, _ = self.locate(cls, name)
        self.glancing = False
        return found and found[0]

    def writable(self, raw):
        """Does this object take a write to the attribute that holds it?"""
        if self.peek(raw.cls, "__set__") is not None:
            return True
        if self.peek(raw.cls, "__delete__") is not None:
            raise Stop("descriptor that can only delete")
        return False

    def readable(self, raw):
        return self.peek(raw.cls, "__get__") is not None

    def overriding(self, v, name):
        """The parent asks for `__set__` alone. Without `__get__` a stored value wins a read."""
        raw = super().overriding(v, name)
        found = self.peek(v.cls, name)
        if undecided(found):
            raise Stop("class attribute that may be a descriptor")
        if type(found) is Inst:
            self.writable(found)
            if raw is not None and name in v.fields and not self.readable(raw):
                return None
        return raw

    def governing(self, v, name, reading=True):
        """The descriptor of the metaclass that answers before the class does.

        A read passes an object without `__get__`. A write or a deletion does not.
        """
        self.glancing = True
        found, marks = self.locate(maker(v), name)
        self.glancing = False
        raw = found and found[0]
        if type(raw) in (Unknown, Extern):
            raise Stop("undecided attribute of a metaclass")
        if type(raw) is Inst:
            if not self.writable(raw) or reading and not self.readable(raw):
                return None
        elif type(raw) is not Wrapper or raw.kind != "property":
            return None
        for mark in marks:
            self.hit(mark)
        return raw

    def class_attribute(self, v, name, node):
        meta, parent = maker(v), super().class_attribute
        if name == "__module__" and name in v.ns:
            return given(v.ns[name])
        if name == "__class__" and not typed(v) and meta is None:
            raise Stop("type of a class with an outside metaclass")
        if name in ("__mro__", "__bases__", "__base__"):
            if any(site.cls is v for site in self.sites) or metaclass(v):
                raise Stop("class read while it is built")
        if name == "__dict__" and (meta is None or name not in meta.ns):
            return self.proxy(v, parent(v, name, node))
        if name == "__abstractmethods__" and (meta is not None or metaclass(v)):
            raise Stop("abstract members read")
        if meta is None:
            if metaclass(v) and v.meta.get("abstract") and self.find(v, name) is None:
                raise Stop("attribute of abc.ABCMeta")
            return parent(v, name, node)
        if name == "__class__":
            return given(meta)
        raw = self.governing(v, name)
        if raw is not None:
            return self.attach(raw, v, meta, node)
        if name == "__bases__" and not v.bases:
            return given(Seq("tuple", [NATIVE["object"]]))
        if name in FIXED or self.find(v, name) is not None:
            return parent(v, name, node)
        found = self.find(meta, name)
        if found is None or type(found[0]) is Native:
            return parent(v, name, node)
        return self.bound(found[0], v, meta, node)

    def proxy(self, v, steps):
        """`cls.__dict__` can be read and not written. Python gives a live view, this is a copy."""
        out = yield from steps
        self.proxies[id(out)] = out, v
        return out

    def super_attribute(self, v, name, node):
        """In a method of the metaclass `super()` follows the order of the metaclass."""
        cls = v.self
        meta = maker(cls)
        if meta is None or v.start in cls.mro or v.start not in meta.mro:
            return super().super_attribute(v, name, node)
        raw, owner = self.find(meta, name, v.start) or (None, None)
        if raw is None and meta.meta.get("abstract"):
            raise Stop("attribute of abc.ABCMeta")
        if raw is None:
            self.throw("AttributeError", node)
        if type(raw) is Native:
            return given(Wrapper("unbound", cls=owner, name=name, receiver=cls))
        if name == "__new__":
            return given(plain(raw))
        return self.bound(raw, cls, meta, node)

    def bound(self, raw, cls, meta, node):
        if type(raw) is Wrapper and raw.kind not in ("property", "classmethod", "staticmethod"):
            raise Stop("wrapped attribute of a metaclass")
        return self.attach(raw, cls, meta, node)

    def setattr(self, v, name, value, node, custom=True):
        if type(v) is Inst:
            found, own = self.peek(v.cls, name), self.peek(v.cls, "__setattr__")
            if type(found) in (Wrapper, Inst) and v.cls.meta.get("frozen") and custom:
                raise Stop("write to a frozen data class")
            if type(found) is Inst and self.writable(found):
                if not custom or own is None or type(own) is Native:
                    return self.hand(super().overriding(v, name), v, value, node)
        if metaclass(v) and (special(name) or name == "mro"):
            raise Stop("metaclass changed later")
        if type(v) is Klass and name == "__abstractmethods__":
            raise Stop("abstract members changed later")
        if type(v) is Klass and any(seen is v for _, seen in self.proxies.values()):
            raise Stop("class changed after a look at its namespace")
        if maker(v) is not None:
            if special(name) and name in FIXED | {"__abstractmethods__", "__class__"}:
                raise Stop("class identity changed")
            raw = self.governing(v, name, reading=False)
            if type(raw) is Wrapper and raw.parts.get("fset") is None:
                self.throw("AttributeError", node)
            if raw is not None:
                return self.hand(raw, v, value, node)
        return super().setattr(v, name, value, node, custom)

    def hand(self, raw, v, value, node):
        """A property or another descriptor takes the value."""
        self.wrote(v)
        self.changed(v)
        self.effects += 1
        if type(raw) is Wrapper:
            yield from self.call(raw.parts["fset"], Args([v, value]), {}, node, None)
        else:
            yield from self.ask(raw, "__set__", [v, value], node)

    def delattr(self, v, name, node, custom=True):
        made = maker(v) is not None
        if type(v) is Inst and v.cls.meta.get("frozen") and custom:
            raise Stop("write to a frozen data class")
        found = self.peek(v.cls, name) if type(v) is Inst else None
        if type(found) is Inst and self.writable(found):
            if self.peek(found.cls, "__delete__") is None:
                raise Stop("deletion through a descriptor that only writes")
        if metaclass(v) or made and self.governing(v, name, reading=False) is not None:
            raise Stop("deleted metaclass attribute")
        return super().delattr(v, name, node, custom)

    # Calls

    def call(self, fn, args, kw, node, f):
        if type(fn) is Wrapper and fn.kind == "unbound" and fn.parts["cls"] is TYPE:
            answer = self.builtin(fn.parts["name"], fn.parts.get("receiver"), args, kw, node, f)
        elif type(fn) is Extern and fn.name.startswith(ABSTRACT + "."):
            name = fn.name[len(ABSTRACT) + 1 :]
            answer = self.builtin(name, None, args, kw, node, f)
        else:
            answer = None
        if answer is not None:
            return answer
        if type(fn) is Wrapper and fn.kind == "unbound" and fn.parts["name"] == "__new__":
            target = args[0] if args else fn.parts.get("receiver")
            if type(target) is Klass and self.open_members(target):
                self.throw("TypeError", node)
        if type(fn) in (Extern, Wrapper) and self.metas:
            if "slots" in kw and any(map(maker, held(args))):
                raise Stop("class made by outside code")
        if type(fn) is Extern and fn.name in MAKERS:
            if any(c.node is not None for c in held((*args, *kw.values()))):
                raise Stop("class made by outside code")
        return super().call(fn, args, kw, node, f)

    def builtin(self, name, receiver, args, kw, node, f):
        """A method of `type` for a project metaclass or one of its classes. None for others."""
        if name == "__new__" or receiver is None:
            receiver, args = (args[0], Args(args[1:])) if args else (None, args)
        if maker(receiver) is None and not metaclass(receiver):
            return None
        if getattr(args, "loose", False):
            raise Stop("dynamic call arguments")
        return self.answer(name, receiver, args, kw, node, f)

    def answer(self, name, cls, args, kw, node, f):
        if name == "__new__" and metaclass(cls):
            return (yield from self.create(cls, args, kw, node, f))
        if name == "__init__" and maker(cls) is not None:
            if len(args) != 3 or type(args[1]) is not Seq or type(args[2]) is not Map:
                raise Stop("dynamic class arguments")
            return NONE
        if name == "__call__" and maker(cls) is not None:
            return (yield from self.build(cls, args, kw, node, f))
        raise Stop(f"type.{name} of a project metaclass")
        yield

    def build(self, cls, args, kw, node, f):
        """`type.__call__`. A constructor of the project runs first, then the count matters."""
        if type((self.find(cls, "__new__") or [None])[0]) is Native and self.open_members(cls):
            self.throw("TypeError", node)
        return super().construct(cls, args, kw, node, f)

    def open_members(self, cls):
        """Does `object.__new__` refuse this class? The count is made with the class."""
        if maker(cls) is not None and "owed" not in cls.meta:
            raise Stop("class called while it is built")
        owed = bool(self.owed(cls))
        if owed and any(c.native not in (None, "object") for c in cls.mro if type(c) is Klass):
            raise Stop("abstract members beside a builtin base")
        if owed != operation_library.unfinished(cls) and (maker(cls) is None or not owed):
            raise Stop("abstract members changed later")
        return owed

    def construct(self, cls, args, kw, node, f):
        if metaclass(cls):
            raise Stop("class made outside a class statement")
        if cls is TYPE and len(args) == 3:
            bases = args[1].items if type(args[1]) is Seq else ()
            if any(maker(b) is not None for b in bases) or type(args[1]) is not Seq and self.metas:
                raise Stop("class made outside a class statement")
        meta = maker(cls)
        found = self.find(meta, "__call__") if meta is not None else None
        if found is None or type(found[0]) is Native:
            return self.build(cls, args, kw, node, f)
        if type(found[0]) is not Func:
            raise Stop("decorated metaclass method")
        return self.call(Method(found[0], cls), args, kw, node, f)

    # Complete paths

    def escape(self, *values):
        """Outside code that holds a class can also run and change what its metaclass uses."""
        super().escape(*values, *(self.founders(values) if self.makers else ()))

    def founders(self, values):
        """The metaclasses behind everything that these values lead to."""
        pending, seen, out = list(values), set(), []
        while pending:
            v = pending.pop()
            if v is None or id(v) in seen:
                continue
            seen.add(id(v))
            self.tick()
            t = type(v)
            if t is Klass and v.node is not None:
                if maker(v) is not None:
                    out.append(maker(v))
                    pending.append(maker(v))
                pending += [*v.mro[1:], *v.ns.values()]
            elif t is Func:
                pending += [*v.defaults.values(), *v.fields.values(), *self.mentioned(v, [])]
            elif t is Inst:
                pending += [v.cls, v.data, *v.fields.values()]
            elif t is Method:
                pending += [v.func, v.self]
            elif t is Mod:
                pending += v.ns.values()
            elif t in (Native, Super):
                pending.append(v.self)
            elif t in (Seq, Map, Wrapper, Mock):
                parts = {Seq: "items", Map: "items", Wrapper: "parts", Mock: "fields"}[t]
                pending += contents(getattr(v, parts))
                pending.append(getattr(v, "factory", None))
            elif t in (Gen, Iter):
                pending += v.source or ()
        return out

    def leave(self, entry, via, node=None):
        """Whoever holds a class also holds its metaclass."""
        super().leave(entry, via, node)
        meta = self.makers.get(id(node)) if entry[0] == "class" else None
        if meta is not None and ("class", meta.module.path, meta.qual) not in self.exposed:
            self.reveal(meta, via)


class MetaDelivery(operation_harness.Delivery):
    def collected(self, name, cls):
        """The runner makes the instance of a test class by a call of the class."""
        made = maker(cls)
        if made is not None and any("__call__" in c.ns for c in made.mro if c.native is None):
            raise Stop("test class made by a metaclass call")
        return super().collected(name, cls)


class MetaMemory(operation_harness.Memory):
    def look(self, entry):
        """The state of a metaclass belongs to the state of its classes."""
        out = super().look(entry)
        if maker(entry[0]) is not None:
            out.append((maker(entry[0]), entry[1]))
        return out


class MetaCompany(operation_bypass.Company):
    """What other tests of the file can change, when nobody follows them.

    Any class statement and any use of a class may run its metaclass, whatever names it mentions.
    """

    known = None

    def methods(self):
        """Every function in the body of a metaclass or of a base of one, by its node."""
        if "metaclasses" not in self.world.shared:
            self.world.shared["metaclasses"] = builders(self.world.side.trees.values())
        if self.known is None:
            classes = [v for v, *_ in self.out.memory.known.values() if type(v) is Klass]
            metas = [v for v in classes if metaclass(v)] + [*filter(None, map(maker, classes))]
            nodes = [c.node for m in metas for c in m.mro if c.node is not None]
            self.known = {
                id(s): s
                for c in (*self.world.shared["metaclasses"], *nodes)
                for s in ast.walk(c)
                if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
        return self.known

    def reached(self, roots):
        roots = list(roots)
        return super().reached([*roots, *self.methods().values()] if roots else roots)

    def changes(self, node, path, e, caches=True):
        """A method of a metaclass writes on classes, although its receiver looks like `self`."""
        for name, _, _ in e.stores if id(node) in self.methods() else ():
            if name is None or name in self.read:
                return name or "an attribute"
        return super().changes(node, path, e, caches)

    @staticmethod
    def fresh(value):
        made = maker(value)
        if made is not None and any("__call__" in c.ns for c in made.mro if c.native is None):
            return False
        return COMPANY.fresh(value)


def word(node):
    return getattr(node, "id", getattr(node, "attr", None))


def builders(trees):
    """Class statements that may define a metaclass or a base of one, by names alone."""
    known, classes, aliases = {"type", "ABCMeta"}, {}, []
    for x in (x for tree in trees for x in ast.walk(tree)):
        if isinstance(x, ast.ClassDef):
            classes.setdefault(x.name, []).append(x)
        elif isinstance(x, ast.Assign):
            aliases += [(word(t), word(x.value)) for t in x.targets]
        elif isinstance(x, ast.ImportFrom):
            aliases += [(a.asname, a.name) for a in x.names if a.asname]
    links = [(name, {*map(word, c.bases)}) for name, cs in classes.items() for c in cs]
    links += [(name, {source}) for name, source in aliases if name and source]
    size = 0
    while size != len(known):
        size = len(known)
        known |= {name for name, sources in links if sources & known}
    size = 0
    while size != len(known):  # the other bases of a metaclass, such as a plain mixin
        size = len(known)
        known |= {x for name, sources in links if name in known for x in sources if x in classes}
    return [c for name in sorted(known & classes.keys()) for c in classes[name]]


def replace(run, owner, name, value, node):
    """A patch writes like an assignment. The parent only follows one that changes a namespace."""
    if maker(owner) is not None and run.governing(owner, name, reading=False) is not None:
        raise Stop("patched metaclass attribute")
    if type(owner) is Inst:
        found = run.peek(owner.cls, name)
        closed = owner.cls.meta.get("frozen") or not run.storable(owner.cls, name)
        if closed or type(found) is Inst and run.writable(found):
            raise Stop("patched attribute that takes no plain write")
        if any(run.peek(owner.cls, hook) is not None for hook in ("__setattr__", "__delattr__")):
            raise Stop("patch through an attribute hook")
        if run.overriding(owner, name) is not None:
            raise Stop("patched property")
        if found is None and name not in owner.fields:
            raise Stop("patch of a missing attribute")
    if type(owner) is Func and name not in owner.fields and not special(name):
        raise Stop("patch of a missing attribute")
    if type(owner) is Klass and run.peek(owner, name) is None:
        raise Stop("patch of a missing attribute")
    if type(owner) is Klass and name == "__abstractmethods__":
        raise Stop("abstract members changed later")
    if type(owner) is Klass and owner.style == "enum":
        raise Stop("patched enumeration")
    if metaclass(owner) and (special(name) or name == "mro"):
        raise Stop("metaclass changed later")
    return PATCH(run, owner, name, value, node)


def dataclass_fields(run, cls, kw):
    """`dataclasses.dataclass` reads each default from the class object and counts again."""
    names = [name for name, _ in cls.meta.get("annotations", []) if name]
    if maker(cls) is not None and any(run.peek(maker(cls), x) is not None for x in names):
        raise Stop("data class field on a metaclass")
    if any(x not in cls.ns and run.peek(cls, x) is not None for x in names):
        raise Stop("data class default of a base")
    if any(x not in cls.ns and hasattr(type, x) for x in names):
        raise Stop("data class field with a name of `type`")
    defaults = [cls.ns[x] for x in names if x in cls.ns]
    if any(type(x) is Inst and (run.writable(x) or run.readable(x)) for x in defaults):
        raise Stop("data class with a descriptor as default")
    if run.owed(cls):
        raise Stop("data class with abstract members")
    return FIELDS(run, cls, kw)


COMPANY = operation_bypass.Company
PATCH, FIELDS = operation_library.replace, operation_library.dataclass
FINISH = operation_library.finish_class


def finish_class(run, cls, node):
    """The abstract members are counted with the class. A later assignment does not change that."""
    yield from FINISH(run, cls, node)
    if crowded(cls, cls.ns):
        raise Stop("slots beside attributes")
    if maker(cls) is None:
        cls.meta["owed"] = run.owed(cls)


@contextlib.contextmanager
def extended():
    """Use the extended producer for every world that is made and followed inside this block."""
    places = [
        (operation_harness, "Run", MetaRun),
        (operation_harness, "Memory", MetaMemory),
        (operation_harness, "Delivery", MetaDelivery),
        (operation_bypass, "Company", MetaCompany),
        (operation_library, "replace", replace),
        (operation_library, "dataclass", dataclass_fields),
        (operation_library, "finish_class", finish_class),
    ]
    saved = [getattr(module, name) for module, name, _ in places]
    for module, name, value in places:
        setattr(module, name, value)
    try:
        yield
    finally:
        for (module, name, _), value in zip(places, saved, strict=True):
            setattr(module, name, value)

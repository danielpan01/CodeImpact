"""The abstract machine with classes that a project metaclass builds."""

import abc
import ast
import dataclasses
import types
import typing

from scripts.avoid_check_builtin import class_member
from scripts.avoid_check_diff import COMPREHENSIONS, FUNCTIONS, documented, own_name, private
from scripts.avoid_check_kinds import AttributesKind, Kind
from scripts.avoid_check_machine import Machine
from scripts.avoid_check_object import SLOT
from scripts.avoid_check_share import Changes
from scripts.avoid_check_tests import Runner
from scripts.avoid_check_values import (
    MISSING,
    Bound,
    Class,
    Descriptor,
    Function,
    Instance,
    Method,
    Native,
    Outer,
    Raised,
    Scope,
    Stop,
    Table,
    Unknown,
)
from scripts.metaclass_avoid_check_patch import BuiltPatching, property_mock

ROOTS = (type, abc.ABCMeta)
NOTES = "__annotations__"
LABELS = {"__module__", "__qualname__", "__doc__", NOTES}
# Special methods of a metaclass that this machine follows. Any other one is refused.
KNOWN = LABELS | {"__new__", "__init__", "__call__", "__repr__", "__str__", "__init_subclass__"}
# What ABCMeta stores in a class.
HIDDEN = {"__abstractmethods__", "_abc_impl"}
ORDER = {"__base__", "__bases__", "__mro__", "__subclasses__", "mro"}
# Data descriptors of `type` for which the parent rules have an answer.
FACTS = {"__name__", "__qualname__", "__mro__", "__bases__", "__dict__", "__class__"}
CREATORS = (abc.ABCMeta, types.new_class, types.prepare_class, dataclasses.make_dataclass)
CREATORS += (abc.update_abstractmethods,)
CONVERTED = {
    "__new__": "staticmethod",
    "__init_subclass__": "classmethod",
    "__class_getitem__": "classmethod",
}
ACTIONS = ("__setattr__", "__delattr__")
# BaseException may inherit these wrappers from object (including on CPython 3.12.16).
# Only inspect trusted builtins. A missing slot must never match an unknown outside value.
ACTION_SLOTS = tuple(
    slot
    for base in (object, BaseException)
    for name in ACTIONS
    if isinstance(slot := getattr(base, name, None), types.WrapperDescriptorType)
)
DATA = (types.MemberDescriptorType, types.GetSetDescriptorType, property)
# What the runner asks a test class for. The metaclass could answer.
ASKED = ("__call__", "__test__", "pytestmark", "setup_class", "teardown_class")
ASKED += ("setup_method", "teardown_method")


def special(name):
    return name.startswith("__") and name.endswith("__")


def generic(value):
    return isinstance(value, Native) and value.kind == "alias"


def is_metaclass(value):
    """The value is a class whose objects are classes."""
    order = value.order if isinstance(value, Class) else [value]
    return any(
        isinstance(c, Outer) and isinstance(c.real, type) and issubclass(c.real, type)
        for c in order
    )


def derives(a, b):
    """Metaclass `a` is `b` or extends it."""
    order = a.order if isinstance(a, Class) else [a]
    if b in order:
        return True
    return isinstance(b, Outer) and any(
        isinstance(c, Outer) and isinstance(c.real, type) and issubclass(c.real, b.real)
        for c in order
    )


def captured_member(found):
    """`Machine.find` met a definition of the project."""
    return found is not None and found[0] is not SLOT and found[0] is not MISSING


def annotates(s):
    """Python creates the annotations of a class before its body runs, whatever runs later."""
    stack = list(s.body)
    while stack:
        n = stack.pop()
        if isinstance(n, ast.AnnAssign):
            return True
        if isinstance(n, (ast.stmt, ast.ExceptHandler, ast.match_case)):
            if not isinstance(n, (*FUNCTIONS, ast.ClassDef)):
                stack += ast.iter_child_nodes(n)
    return False


def needs_cell(s):
    """A function of the class body names `super` or `__class__`."""
    stack = [(n, "body") for n in s.body]
    while stack:
        n, where = stack.pop()
        if isinstance(n, ast.Name) and n.id in ("super", "__class__"):
            if where == "function":
                return True
            if n.id == "__class__":
                raise Stop("__class__ outside of a method")
        if isinstance(n, ast.ClassDef):
            outer = [*n.decorator_list, *n.bases, *n.keywords]
            stack += [(x, where) for x in outer] + [(x, "inner") for x in n.body]
        elif isinstance(n, (*FUNCTIONS, ast.Lambda)):
            a = n.args
            outer = [*getattr(n, "decorator_list", ()), *a.defaults, *a.kw_defaults]
            stack += [(x, where) for x in outer if x is not None]
            if where != "inner":  # the methods of an inner class have the cell of that class
                body = n.body if isinstance(n.body, list) else [n.body]
                stack += [(x, "function") for x in body]
        elif isinstance(n, COMPREHENSIONS) and where == "body":
            stack += [(x, "function") for x in ast.walk(n) if isinstance(x, ast.Name)]
        else:
            stack += [(x, where) for x in ast.iter_child_nodes(n)]
    return False


def slot_names(cls):
    """The names that `__slots__` or a generated class with slots declares, or None."""
    if (cls.record or {}).get("slots"):
        return [f["name"] for f in cls.record["fields"]]
    if "__slots__" not in cls.names:
        return None
    slots = cls.names["__slots__"]
    texts = (slots,) if isinstance(slots, str) else getattr(slots, "items", slots)
    if texts is None or not all(isinstance(x, str) for x in texts):
        raise Stop("undecided slots")
    owner = cls.name.lstrip("_")
    return [f"_{owner}{x}" if owner and private(x) else x for x in texts]


def qualified(s, fr):
    """The qualified name that the compiler gives to a class or a function."""
    name = getattr(s, "name", "<lambda>")
    if name != "<lambda>" and fr.info is not None and own_name(s) in fr.info.shared:
        return name
    parts, scope = [name], fr
    while scope is not None and scope.kind != "module":
        if scope.kind == "function":
            parts.append("<locals>")
        if scope.kind in ("function", "class"):
            parts.append(getattr(scope.node, "name", "<lambda>"))
        scope = scope.outer
    return ".".join(parts[::-1])


def complete(made, decorators):
    """Every step of a class statement with a project metaclass was followed, so it cannot fail.

    Only slots and decorators of the library have reasons to fail that are not modeled."""
    order = made.order if isinstance(made, Class) else ()
    slots = any("__slots__" in c.names for c in order if isinstance(c, Class))
    return not slots and all(isinstance(d, Function) for d in decorators)


class CellKind(Kind):
    """The cell through which the methods of a class find it."""

    def attribute(self, m, v, name):
        if hasattr(types.CellType, name):
            raise Stop(f"{name} of a class cell")
        raise m.error(AttributeError, f"'cell' object has no attribute '{name}'")
        yield

    def belongs(self, m, v, real):
        return issubclass(types.CellType, real)


class ClassDictKind(AttributesKind):
    """The __dict__ of an object. That of a class has entries which no source names."""

    def visible(self, v, index):
        owner = v.data["owner"]
        if isinstance(owner, Class) and isinstance(index, str) and index not in owner.names:
            if special(index) or index in HIDDEN or owner.record is not None:
                raise Stop(f"{index} in the namespace of a class")

    def item(self, m, v, index):
        self.visible(v, index)
        return (yield from super().item(m, v, index))

    def contains(self, m, v, x):
        self.visible(v, x)
        return super().contains(m, v, x)

    def attribute(self, m, v, name):
        if isinstance(v.data["owner"], Class) and not hasattr(types.MappingProxyType, name):
            raise m.error(AttributeError, f"'mappingproxy' object has no attribute '{name}'")
        return (yield from super().attribute(m, v, name))

    def set_item(self, m, v, index, value):
        if isinstance(v.data["owner"], Class):
            raise m.error(TypeError, "'mappingproxy' object does not support item assignment")
        yield from super().set_item(m, v, index, value)

    def belongs(self, m, v, real):
        if isinstance(v.data["owner"], Class):
            return issubclass(types.MappingProxyType, real)
        return super().belongs(m, v, real)


CELL, ATTRIBUTES = CellKind(), ClassDictKind()


class Notes(Unknown):
    """Stands for the annotations in a namespace. Newer releases do not keep them there."""

    def __init__(self, table):
        super().__init__("dict", "annotations of a namespace", wild=2)
        self.table = table


class Statement:
    """One class statement while its metaclass runs."""

    def __init__(self, node, fr, scope, meta, bases, names):
        self.node, self.fr, self.scope, self.meta, self.bases = node, fr, scope, meta, bases
        self.cell, self.notes = names.get("__classcell__"), names.get(NOTES)
        self.labels = {k: names.get(k) for k in ("__module__", "__qualname__")}
        self.made = None


class BuiltMachine(BuiltPatching, Machine):
    def setup(self):
        super().setup()
        self.statements = []  # class statements in progress, the innermost one last
        self.old_pytest = None  # see older_pytest

    def kind_of(self, v):
        if v.kind == "attributes":
            return ATTRIBUTES
        return CELL if v.kind == "cell" else super().kind_of(v)

    def find(self, cls, name, after=None):
        if name in HIDDEN:  # instances see them as well
            raise Stop("reads the abstract members of a class")
        return super().find(cls, name, after)

    # The class statement ----------------------------------------------------------------------

    def s_ClassDef(self, s, fr):
        decorators, written, named = [], [], {}
        for d in s.decorator_list:
            decorators.append((yield from self.ev(d, fr)))
        for b in s.bases:
            if isinstance(b, ast.Starred):
                raise Stop("unpacked base classes")
            written.append((yield from self.ev(b, fr)))
        for k in s.keywords:
            value = yield from self.ev(k.value, fr)
            if k.arg is None:
                raise Stop("class keywords from a mapping")
            named[k.arg] = value
        given = [v.data["origin"] if generic(v) else v for v in written]
        meta = self.winner(given, named.get("metaclass", MISSING))
        names = {"__module__": fr.module.name, "__qualname__": qualified(s, fr)}
        if meta is not None:
            self.supported(s, meta, written)
            self.first_names(s, names)
        scope = Scope("class", s, fr.module, names, fr, self.world.info(s), function=fr.function)
        self.scopes.append(scope)
        yield from self.block(s, "body", scope)
        if meta is None:
            cls = yield from self.build_class(s, fr, given, dict(named), names, scope)
            self.finish_plain(cls, named.get("metaclass", MISSING))
        else:
            named.pop("metaclass", None)
            cls = yield from self.build(s, fr, tuple(given), named, names, scope, meta)
        value = cls
        for d in decorators[::-1]:
            if isinstance(d, Native) and not isinstance(value, Class):
                raise Stop("a decorator of a class receives another object")
            value = yield from self.decorate_class(d, value, cls)
        if not (self.certain(cls, s, decorators) if meta is None else complete(cls, decorators)):
            self.hazard("class statement")
        self.store(own_name(s), value, fr)

    def first_names(self, s, names):
        """What the namespace holds before the first statement of the body runs."""
        if annotates(s):
            names[NOTES] = Table()
        if documented(s.body):
            text = ast.get_docstring(s, clean=False)
            shifted = any(line[:1] in (" ", "\t") for line in text.split("\n"))
            if shifted or s in self.side.docs:  # newer releases remove the indentation
                text = Unknown("str", "docstring")
            names["__doc__"] = text
        elif s in self.side.docs:
            raise Stop("a metaclass receives a class that lost its docstring")

    def winner(self, bases, given):
        """The most derived metaclass. None leaves the class to the parent rules."""
        if given is not MISSING and not isinstance(given, (Class, Outer, Unknown)):
            raise Stop("a metaclass that is no class")
        if isinstance(given, Outer) and given.real is not MISSING:
            if not isinstance(given.real, type):
                raise Stop("a metaclass that is no class")
        metas = [] if given is MISSING else [given]
        metas += [self.meta_of(b) for b in bases]
        if not any(isinstance(m, Class) for m in metas):
            return None
        for m in metas:
            if not isinstance(m, Class) and not isinstance(getattr(m, "real", None), type):
                raise Stop("a project metaclass beside an undecided one")
        best = metas[0]
        for m in metas[1:]:
            if derives(best, m):
                continue
            if not derives(m, best):
                raise self.error(TypeError, "metaclass conflict")
            best = m
        return best

    def meta_of(self, cls):
        """The class of a class. None when it is not known."""
        if isinstance(cls, Class) and cls.meta is not None:
            return cls.meta
        if not isinstance(cls, (Class, Outer)):
            return None
        best = type
        for c in cls.order if isinstance(cls, Class) else [cls]:
            if isinstance(c, Outer) and not isinstance(c.real, type):
                return None
            real = type(c.real) if isinstance(c, Outer) else c.kept.get("outside metaclass", type)
            best = real if issubclass(real, best) else best
        return self.outer_of(best)

    def supported(self, s, meta, bases):
        """Refuse what the contract leaves out."""
        for c in meta.order:
            if isinstance(c, Outer):
                if c.real not in (*ROOTS, object):
                    raise Stop("a metaclass with an outside base class")
                continue
            for name in c.names:
                if name == "mro" or special(name) and name not in KNOWN:
                    raise Stop(f"metaclass with {name}")
            if c.record is not None or c.kept.get("ordering"):
                raise Stop("a metaclass with generated methods")
        if getattr(self.meta_of(meta), "real", None) is not type:
            raise Stop("a metaclass that another metaclass builds")
        if any(is_metaclass(b) for b in bases):
            raise Stop("a metaclass that another metaclass builds")
        if s.type_params:
            raise Stop("a class with type parameters and a project metaclass")
        for b in bases:
            if not isinstance(b, (Class, Outer)):
                raise Stop("a subscripted or generated base class beside a project metaclass")
            if isinstance(b, Outer) and b.real is typing.Generic:
                raise Stop("a base class that is plain Generic")  # its hook refuses that
            for c in b.order if isinstance(b, Class) else [b]:
                if isinstance(c, Outer) and c.real not in (object, abc.ABC, typing.Generic):
                    raise Stop("an outside base class beside a project metaclass")

    def build(self, s, fr, bases, named, names, scope, meta):
        """Call the metaclass with the finished namespace."""
        if needs_cell(s):
            names["__classcell__"] = Native("cell")
        if NOTES in names:
            if not isinstance(names[NOTES], Table):
                raise Stop("a class body that replaces its annotations")
            names[NOTES] = Notes(names[NOTES])
        self.receives(s)
        statement = Statement(s, fr, scope, meta, bases, names)
        self.statements.append(statement)
        depth = len(self.statements)
        try:
            return (yield from self.call_metaclass(statement, Table(names, site=s), named))
        finally:
            del self.statements[depth - 1 :]

    def receives(self, s):
        """Every changed name of the class body counts as read, and so does an annotation."""
        marks = [mark for _, mark in self.changed_names(s)]
        marks += [self.changed_note(s), self.changed_annotation(s)]
        for mark in marks:
            if mark is not None:
                self.restless("a metaclass receives a changed name")
                self.touch(mark)

    def changed_annotation(self, s):
        """The mark of a changed annotation of the class body, also of one that stays a text."""
        stack = list(s.body)
        while stack:
            n = stack.pop()
            if isinstance(n, ast.AnnAssign):
                for x in [n, *ast.walk(n.annotation)]:
                    mark = self.side.before.get(x) or self.side.after.get(x)
                    if mark is not None:
                        return mark
            elif not isinstance(n, (*FUNCTIONS, ast.ClassDef, ast.expr)):
                stack += ast.iter_child_nodes(n)
        return None

    def call_metaclass(self, statement, space, named):
        """type.__call__ of the metaclass: __new__, and __init__ for a class of its own."""
        meta, name, bases = statement.meta, statement.node.name, statement.bases
        found = self.find(meta, "__new__")
        if captured_member(found):
            fn = found[0]
            if isinstance(fn, Descriptor) and fn.kind == "staticmethod":
                fn = fn.function
            if not isinstance(fn, Function):
                raise Stop("a metaclass with another kind of __new__")
            made = yield from self.call(fn, [meta, name, bases, space], dict(named))
        else:
            made = yield from self.new_class(found[1].real, [meta, name, bases, space], named)
        if isinstance(made, (Outer, Unknown)):
            raise Stop("a metaclass returns an undecided object")
        if not isinstance(made, Class):
            return made
        if made is not statement.made:
            raise Stop("a metaclass returns another class")
        found = self.find(meta, "__init__")
        if captured_member(found):
            fn = yield from self.bind_member(found[0], made, meta)
            result = yield from self.call(fn, [name, bases, space], dict(named))
            if isinstance(result, Unknown):
                raise Stop("undecided result of __init__")
            if result is not None:
                raise self.error(TypeError, "__init__() should return None")
        return made

    # The namespace ----------------------------------------------------------------------------

    def guards_notes(self, table, key):
        """Newer releases have no annotations in a namespace, so a program may not ask for them."""
        if isinstance(key, str) and key == NOTES and isinstance(table, Table):
            if self.statements or isinstance((table.held or {}).get(NOTES), Notes):
                raise Stop("annotations of a namespace")

    def fetch(self, t, v):
        self.guards_notes(t, v)
        return (yield from super().fetch(t, v))

    def contains(self, obj, v):
        self.guards_notes(obj, v)
        return (yield from super().contains(obj, v))

    def delete_item(self, obj, index):
        self.guards_notes(obj, index)
        if isinstance(obj, Native) and obj.kind == "attributes":
            if isinstance(obj.data["owner"], Class):
                raise self.error(TypeError, "'mappingproxy' object doesn't support item deletion")
            raise Stop("deletion from __dict__")
        yield from super().delete_item(obj, index)

    def put(self, t, v, value):
        if not isinstance(value, Notes):  # a copy of the whole namespace is no question about them
            self.guards_notes(t, v)
        yield from super().put(t, v, value)

    # type.__new__ -----------------------------------------------------------------------------

    def new_class(self, real, args, named):
        """type.__new__ or ABCMeta.__new__ for the class statement in progress."""
        statement = self.statements[-1] if self.statements else None
        if statement is None or len(args) != 4 or args[0] is not statement.meta:
            raise Stop("a class that no class statement creates")
        meta, name, bases, space = args
        if statement.made is not None:
            raise Stop("a metaclass creates two classes for one statement")
        if not isinstance(name, str) or name != statement.node.name:
            raise Stop("a metaclass changes the name of the class")
        if type(bases) is not tuple or len(bases) != len(statement.bases):
            raise Stop("a metaclass changes the base classes")
        if any(a is not b for a, b in zip(bases, statement.bases, strict=True)):
            raise Stop("a metaclass changes the base classes")
        if real is type and self.outer_of(abc.ABCMeta) in meta.order:
            raise Stop("a metaclass passes over ABCMeta.__new__")
        names = self.own_names(statement, space)
        s = statement.node
        symbol = self.world.symbols.get(s, f"{statement.fr.module.path}::{s.name}")
        cls = Class(name, s, statement.fr.module, list(bases), names, symbol)
        cls.meta = meta
        cls.order = self.resolution(cls, bases)
        statement.made = self.classes[statement.scope] = cls
        yield from self.set_names(cls)
        yield from self.initialize_subclass(cls, named)
        cls.kept["abstract"] = []
        if real is abc.ABCMeta:
            cls.kept["abstract"] = self.open_members(cls)
        return cls

    def own_names(self, statement, space):
        """The attributes of the new class: a copy of the namespace at this moment."""
        if not isinstance(space, Table) or space.items is None:
            raise Stop("a class from an undecided namespace")
        names = dict(space.items)
        if not all(isinstance(k, str) for k in names):
            raise Stop("a class from an undecided namespace")
        if any(isinstance(v, Unknown) and v.maybe for v in names.values()):
            raise Stop("a class from an undecided namespace")
        if names.pop("__classcell__", None) is not statement.cell:
            raise Stop("a metaclass loses the cell of the class")
        for name, value in statement.labels.items():
            if not isinstance(value, str) or names.get(name) != value:
                raise Stop(f"a class with another {name}")
        if names.get(NOTES) is not statement.notes:
            raise Stop("a class with other annotations")
        if statement.notes is not None:
            names[NOTES] = statement.notes.table
        names.setdefault("__doc__", None)
        if "__slots__" in names:
            slots = names["__slots__"]
            texts = (slots,) if isinstance(slots, str) else getattr(slots, "items", slots)
            if not isinstance(texts, (tuple, list)) or not all(isinstance(t, str) for t in texts):
                raise Stop("undecided slots")
            if names.keys() & set(texts):
                raise Stop("a slot with the name of a class attribute")
        for name, kind in CONVERTED.items():
            if isinstance(names.get(name), Function):
                names[name] = Descriptor(kind, names[name])
            elif isinstance(names.get(name), Unknown):
                raise Stop(f"undecided {name}")
        if "__eq__" in names and "__hash__" not in names:
            names["__hash__"] = None
        return names

    def set_names(self, cls):
        """__set_name__ of every value whose class defines it."""
        for name, value in list(cls.names.items()):
            if isinstance(value, Descriptor) and value.kind == "cached_property":
                if value.name not in (None, name):
                    raise Stop("a cached property with two names")
                value.name = name
            elif isinstance(value, Instance) and isinstance(value.cls, Class):
                try:
                    yield from self.call_special(value, "__set_name__", [cls, name])
                except Raised:  # older releases replace the exception
                    raise Stop("__set_name__ fails") from None
            elif isinstance(value, Unknown) and value.kind is None and not value.calm:
                # An object of outside code can have this method and then receives the class.
                if value.wild > 1:
                    raise Stop("an undecided class attribute may be captured")
                known = dict(self.exposed)
                self.outside(f"{value.why}.__set_name__", [cls], {})
                self.handed |= dict.fromkeys(self.exposed.keys() - known.keys())

    def initialize_subclass(self, cls, named):
        found = self.find(cls, "__init_subclass__", after=cls)
        if not captured_member(found):
            if named:
                raise self.error(TypeError, "__init_subclass__() takes no keyword arguments")
            return
        fn = found[0]
        if not isinstance(fn, Descriptor) or fn.kind not in ("classmethod", "staticmethod"):
            raise Stop("another kind of __init_subclass__")
        fn = fn.function if fn.kind == "staticmethod" else Method(fn.function, cls)
        yield from self.call(fn, [], dict(named))

    # Abstract members -------------------------------------------------------------------------

    def abstract(self, value):
        if isinstance(value, Descriptor) and value.kind == "cached_property":
            return False  # it does not pass the flag on
        if isinstance(value, Function) and "__isabstractmethod__" in value.attrs:
            raise Stop("a function with an abstract flag of its own")
        return super().abstract(value)

    def unfinished(self, cls):
        """ABCMeta sets the members only when `type.__new__` is done, see `count_open`."""
        return []

    def finish_plain(self, cls, given):
        """What an outside metaclass does after `type.__new__`."""
        if isinstance(given, Outer) and given.real is not MISSING:
            if given.real not in ROOTS:
                raise Stop("an outside metaclass")
            cls.kept["outside metaclass"] = given.real
        if self.counts(cls):
            cls.kept["abstract"] = self.open_members(cls)

    def counts(self, cls):
        """ABCMeta creates the class."""
        return issubclass(self.python_class(cls) or type, abc.ABCMeta)

    def open_members(self, cls):
        """Names of abstract members without an implementation, as ABCMeta finds them."""
        left = set()
        for name, value in cls.names.items():
            if isinstance(value, (Class, Instance)):
                kind = value if isinstance(value, Class) else value.cls
                hooks = ("__getattribute__", "__getattr__", "__isabstractmethod__")
                found = [self.find(kind, x) for x in hooks if isinstance(kind, Class)]
                if any(captured_member(f) or f and f[0] is MISSING for f in found):
                    raise Stop("an attribute that computes whether it is abstract")
            if isinstance(value, Native):
                if any(isinstance(x, Function) and self.abstract(x) for x in value.data.values()):
                    raise Stop("an attribute that computes whether it is abstract")
            if self.abstract(value):
                left.add(name)
        for b in cls.bases:
            known = getattr(b, "real", None) if isinstance(b, Outer) else None
            names = b.kept.get("abstract", ()) if isinstance(b, Class) else ()
            for name in names or getattr(known, "__abstractmethods__", ()):
                if self.inherits_open(cls, name):
                    left.add(name)
        return sorted(left)

    def inherits_open(self, cls, name):
        """ABCMeta reads the member from the class, so its own metaclass can answer first."""
        if isinstance(cls.meta, Class) and captured_member(self.find(cls.meta, name)):
            raise Stop("a metaclass with the name of an abstract member")
        found = self.find(cls, name)
        if found is None:
            return False
        value, owner = found
        if value is SLOT:
            return getattr(vars(owner.real)[name], "__isabstractmethod__", False)
        if value is MISSING or isinstance(value, (Instance, Unknown)):
            raise Stop("an undecided implementation of an abstract member")
        return self.abstract(value)

    # Calls ------------------------------------------------------------------------------------

    def no_metaclass(self, cls):
        if is_metaclass(cls):
            raise Stop("an explicit call of a metaclass")

    def construct(self, cls, args, named):
        self.no_metaclass(cls)
        return (yield from super().construct(cls, args, named))

    def create(self, cls, args, named):
        self.no_metaclass(cls)
        return (yield from super().create(cls, args, named))

    def blank(self, cls, args=()):
        self.no_metaclass(cls)
        if cls.kept.get("abstract"):
            real = [c.real for c in cls.order if isinstance(c, Outer) and isinstance(c.real, type)]
            if any(r.__new__ is not object.__new__ for r in real):
                raise Stop("an abstract class with a builtin base")  # only object.__new__ refuses
        return super().blank(cls, args)

    def call_outer(self, fn, args, named):
        if fn.real is not MISSING and any(fn.real is x for x in CREATORS):
            raise Stop("outside code creates a class or counts its abstract members")
        if any(fn.real is slot for slot in ACTION_SLOTS) and args and isinstance(args[0], Instance):
            if isinstance(args[0].cls, Class):
                action = self.plain_action(fn.real.__name__, args[0])
                return (yield from self.call(action, args[1:], named))
        if class_member(fn.real) and args and isinstance(args[0], Class):
            raise Stop(
                f"{fn.name} of a class"
            )  # the parent rule would take the member of the class
        return (yield from super().call_outer(fn, args, named))

    def make_record(self, cls, named):
        built = isinstance(cls, Class) and isinstance(cls.meta, Class)
        if built and (named.get("slots") or named.get("weakref_slot")):
            raise Stop("a data class that is created twice")
        if isinstance(cls, Class):
            self.plain_defaults(cls)
        result = yield from super().make_record(cls, named)
        if self.counts(cls):  # from 3.10 on the decorator counts the abstract members again
            old = cls.kept["abstract"]
            if any(special(name) for name in old) or old != self.open_members(cls):
                raise Stop("a data class counts its abstract members")
        return result

    def plain_defaults(self, cls):
        """The decorator reads a default with getattr(), which can find more than the body names."""
        notes = cls.names.get(NOTES)
        for name, note in (notes.items or {}).items() if isinstance(notes, Table) else ():
            if "ClassVar" in self.note_text(cls, name, note):
                continue
            own = cls.names.get(name, MISSING)
            above = self.find(cls.meta, name) if isinstance(cls.meta, Class) else None
            if own is MISSING:
                found = self.find(cls, name)
                if captured_member(found) or found and found[0] is SLOT or hasattr(type, name):
                    raise Stop("a data class with an inherited default")
            if own is MISSING and above is not None or above and self.overriding(above[0]):
                raise Stop("a data class with a default from its metaclass")
            if isinstance(own, Instance) and isinstance(own.cls, Class):
                if self.find(own.cls, "__get__") is not None:
                    raise Stop("a data class with a descriptor as default")

    # The members of type ----------------------------------------------------------------------

    def root_member(self, real, name, *first):
        """A member of `type` or `ABCMeta`, bound to the class in `first` if there is one."""

        def begin(m, args, named):
            count = len([*first, *args])
            if count not in (2, 4) or count == 2 and named:
                raise m.error(TypeError, "type.__init__() takes 1 or 3 arguments")
            return None
            yield

        def run(m, args, named):
            target, *rest = [*first, *args] or [None]
            if not isinstance(target, Class):
                raise Stop("type.__call__ of another object")
            return (yield from m.create(target, rest, named))

        def show(m, args, named):
            if len([*first, *args]) != 1:
                raise Stop("type.__repr__ of another object")
            return Unknown("str", "text of a class")
            yield

        if name == "__new__":
            return Bound("type.__new__", lambda m, a, k: m.new_class(real, a, k))
        rules = {"__init__": begin, "__call__": run, "__repr__": show}
        if name not in rules:
            raise Stop(f"{name} of {real.__name__}")
        return Bound(f"type.{name}", rules[name], first)

    def slot(self, real, name, obj):
        if name in ACTIONS and real in (object, BaseException) and isinstance(obj, Instance):
            if isinstance(obj.cls, Class):
                return self.plain_action(name, obj)
        if isinstance(obj, Class):
            if real in ROOTS:
                return self.root_member(real, name, obj)
            if real is object and name not in ("__str__", "__format__", "__eq__", "__ne__"):
                raise Stop(f"object.{name} of a class")
        return super().slot(real, name, obj)

    def class_slot(self, real, name, cls):
        if real in ROOTS and special(name) and name not in LABELS:
            return self.root_member(real, name)
        if name == "__init_subclass__" and real in (object, typing.Generic):

            def begin(m, args, named):
                if args or named:
                    raise m.error(TypeError, "__init_subclass__() takes no arguments")
                return None
                yield

            return Bound("object.__init_subclass__", begin, (cls,))
        return super().class_slot(real, name, cls)

    def outer_attribute(self, obj, name):
        if obj.real is not MISSING and obj.real in ROOTS and name not in LABELS | {"__name__"}:
            return self.root_member(obj.real, name)
        return super().outer_attribute(obj, name)

    # The class as an object -------------------------------------------------------------------

    def python_class(self, v):
        if isinstance(v, Class):
            found = self.meta_of(v)
            if found is None:
                return None
            for c in found.order if isinstance(found, Class) else [found]:
                if isinstance(c, Outer) and isinstance(c.real, type):
                    return c.real
        return super().python_class(v)

    def class_attribute(self, cls, name):
        if name in HIDDEN:
            raise Stop("reads the abstract members of a class")
        if name in ORDER and any(cls is x.made for x in self.statements):
            raise Stop(f"reads {name} of a class that is not finished")
        if name == "__class__" and cls.meta is None:
            if self.python_class(cls) is None:
                raise Stop("the class of a class with an undecided base")
            return self.outer_of(self.python_class(cls))
        if name == NOTES and cls.meta is not None and name not in cls.names:
            raise Stop("annotations of a class that has none")
        if isinstance(cls.meta, Class) and name not in LABELS:
            found = self.find(cls.meta, name)
            if captured_member(found):
                if name in FACTS:
                    raise Stop(f"a metaclass with {name}")
                if self.overriding(found[0]) or self.find(cls, name) is None:
                    return (yield from self.bind_member(found[0], cls, cls.meta))
        if name == "__call__" and self.find(cls, name) is None:
            return self.root_member(type, name, cls)
        if hasattr(type, name) and name not in FACTS | {"mro"} and self.find(cls, name) is None:
            raise Stop(f"{name} of a class")
        found = yield from super().class_attribute(cls, name)
        if name == "__qualname__" and isinstance(found, str):
            found = cls.names.get(name, found)
        return found

    def takes_writes(self, value):
        """The value defines `__set__` or `__delete__`."""
        return super().overriding(value)

    def overriding(self, value):
        """A data descriptor wins a read only if it has `__get__`. It always takes a write."""
        if property_mock(value):
            return True
        if not super().overriding(value) or isinstance(value, Descriptor):
            return super().overriding(value)
        found = self.find(value.cls, "__get__")
        if found is not None and found[0] is MISSING:
            raise Stop("an undecided descriptor")
        return found is not None

    def function_attribute(self, obj, name):
        found = yield from super().function_attribute(obj, name)
        fn = obj.function if isinstance(obj, Method) else obj
        if name == "__qualname__" and isinstance(fn, Function) and name not in fn.attrs:
            return qualified(fn.node, fn.outer)
        return found

    def bind_member(self, value, obj, cls):
        if isinstance(value, Descriptor) and value.kind == "cached_property" and obj is not None:
            if isinstance(obj, Class) or value.name is None:
                raise Stop("a cached property that cannot store its value")
        if property_mock(value):
            return (yield from self.call(value, []))
        return (yield from super().bind_member(value, obj, cls))

    def text(self, v, how="__str__"):
        found = yield from super().text(v, how)
        if isinstance(v, Class) and not isinstance(found, (str, Unknown)):
            raise self.error(TypeError, "__repr__ returned non-string")
        return found

    def is_kind(self, v, kind):
        if isinstance(v, Class) and isinstance(v.meta, Class) and isinstance(kind, Class):
            if self.abstract_class(kind):
                raise Stop("__subclasshook__ with a project metaclass")
        return (yield from super().is_kind(v, kind))

    # Writing ----------------------------------------------------------------------------------

    def class_descriptor(self, cls, name):
        """The data descriptor of the metaclass that decides about a write, or None."""
        if not isinstance(cls.meta, Class) or name in LABELS:
            return None
        found = self.find(cls.meta, name)
        if not captured_member(found):
            return None
        if isinstance(found[0], Unknown) or property_mock(found[0]):
            raise Stop("an undecided attribute of a metaclass")
        return found[0] if super().overriding(found[0]) else None

    def set_attribute(self, obj, name, value):
        if isinstance(obj, Class):
            if name in CONVERTED or name in ("__slots__", "__set_name__", "__abstractmethods__"):
                raise Stop(f"replaces {name}")
            self.keeps_member(obj, name)
            member = self.class_descriptor(obj, name)
            if isinstance(member, Descriptor):
                if member.setter is None:
                    raise self.error(AttributeError, "can't set attribute")
                yield from self.call(member.setter, [obj, value])
                return
            if member is not None:
                yield from self.use_descriptor(member, "__set__", [obj, value])
                return
        elif isinstance(obj, Instance) and isinstance(obj.cls, Class):
            self.frozen(obj, name, "__setattr__")
        yield from super().set_attribute(obj, name, value)

    def delete_attribute(self, obj, name):
        if isinstance(obj, Class):
            if name == "__abstractmethods__":
                raise Stop(f"deletes {name}")
            self.keeps_member(obj, name)
            member = self.class_descriptor(obj, name)
            if isinstance(member, Descriptor):
                self.restless("deletes an attribute")
                if member.deleter is None:
                    raise self.error(AttributeError, "can't delete attribute")
                yield from self.call(member.deleter, [obj])
                return
            if member is not None:
                yield from self.use_descriptor(member, "__delete__", [obj])
                return
        elif isinstance(obj, Instance) and isinstance(obj.cls, Class):
            self.frozen(obj, name, "__delattr__")
        yield from super().delete_attribute(obj, name)

    def keeps_member(self, cls, name):
        """An enumeration refuses to replace or delete a member."""
        if cls.members is not None:
            self.visit(cls, name)
            if name in cls.members:
                raise self.error(AttributeError, f"cannot reassign member '{name}'")

    def frozen(self, obj, name, action):
        """The method that a frozen data class generates, up to a written one."""
        for c in obj.cls.order:
            if isinstance(c, Class):
                if action in c.names:
                    return
                if self.fixes(c, obj, name, "frozen"):
                    raise self.error(AttributeError, f"cannot assign to field '{name}'")

    def fixes(self, c, obj, name, kind):
        """The generated class `c` protects this field of the object."""
        if not (c.record or {}).get(kind):
            return False
        return c is obj.cls or any(f["name"] == name for f in c.record["fields"])

    def hooks(self, obj, *names):
        """The class of the object defines one of these methods."""
        return any(captured_member(self.find(obj.cls, name)) for name in names)

    def reacts(self, target, name):
        """An assignment or a deletion runs code of the project."""
        if isinstance(target, Class):
            return self.class_descriptor(target, name) is not None
        found = self.find(target.cls, name)
        if self.hooks(target, "__setattr__", "__delattr__"):
            return True
        return captured_member(found) and (property_mock(found[0]) or super().overriding(found[0]))

    def set_plainly(self, obj, name, value):
        """object.__setattr__"""
        cls = obj.cls
        if not isinstance(cls, Class):
            yield from super().set_plainly(obj, name, value)
            return
        self.one_sided(obj, name, "__set__")
        found = self.find(cls, name)
        member = found[0] if captured_member(found) else None
        if isinstance(member, Descriptor) and member.kind == "property":
            if member.setter is None:
                raise self.error(AttributeError, "can't set attribute")
            yield from self.call(member.setter, [obj, value])
        elif isinstance(member, Instance) and super().overriding(member):
            yield from self.call_special(member, "__set__", [obj, value])
        elif property_mock(member):
            yield from self.call(member, [value])
        else:
            self.storable(obj, name)
            self.write_attribute(obj, name, value)

    def storable(self, obj, name):
        """The object has a place for this name. Others cannot be assigned."""
        cls = obj.cls
        if cls.members is not None and name in ("name", "value"):
            raise self.error(AttributeError, f"cannot set '{name}'")
        if any(isinstance(c, Class) and self.fixes(c, obj, name, "tuple") for c in cls.order):
            raise self.error(AttributeError, "can't set attribute")
        for c in cls.order:
            if isinstance(c, Class) and slot_names(c) is None and not (c.record or {}).get("tuple"):
                return
        if not self.holds_table(cls) and not self.slotted(cls, name):
            raise self.error(AttributeError, f"'{cls.name}' object has no attribute '{name}'")

    def slotted(self, cls, name):
        """A lookup of the name in the class ends at a slot."""
        for c in cls.order:
            if isinstance(c, Class):
                if name in (slot_names(c) or ()):
                    return True
                if name in c.names:
                    return False
            elif c.real is not MISSING and name in vars(c.real):
                return isinstance(vars(c.real)[name], DATA)
        return False

    def delete_member(self, obj, name):
        self.one_sided(obj, name, "__delete__")
        found = self.find(obj.cls, name)
        if found is not None and property_mock(found[0]):
            raise Stop("deletion through a mock")
        if any(isinstance(c, Class) and self.fixes(c, obj, name, "tuple") for c in obj.cls.order):
            raise self.error(AttributeError, "can't delete attribute")
        return (yield from super().delete_member(obj, name))

    def one_sided(self, obj, name, action):
        """A descriptor with only one of `__set__` and `__delete__` refuses the other action."""
        found = self.find(obj.cls, name) if isinstance(obj.cls, Class) else None
        member = found[0] if captured_member(found) else None
        if isinstance(member, Instance) and super().overriding(member):
            hook = self.find(member.cls, action)
            if hook is None:
                raise self.error(AttributeError, action)
            if hook[0] is MISSING:
                raise Stop("an undecided descriptor")

    def store_field(self, obj, name, value, record):
        """The generated __init__ assigns. That of a frozen class uses object.__setattr__."""
        if record.get("tuple"):
            yield from super().store_field(obj, name, value, record)
        elif record.get("frozen"):
            yield from self.set_plainly(obj, name, value)
        else:
            yield from self.set_attribute(obj, name, value)

    def plain_action(self, name, obj):
        """object.__setattr__ or object.__delattr__ of an object of a captured class."""

        def write(m, args, named):
            if len(args) != 2 or named or not isinstance(args[0], str) or args[0] in FACTS:
                raise Stop(f"arguments of {name}")
            m.restless("sets an attribute")
            yield from m.set_plainly(obj, args[0], args[1])

        def delete(m, args, named):
            if len(args) != 1 or named or not isinstance(args[0], str):
                raise Stop(f"arguments of {name}")
            m.restless("deletes an attribute")
            if any(isinstance(c, Class) and (c.record or {}).get("frozen") for c in obj.cls.order):
                raise Stop(f"{name} below a frozen data class")
            if not (yield from m.delete_member(obj, args[0])):
                if args[0] not in obj.attrs:
                    raise m.error(AttributeError, args[0])
                m.write_attribute(obj, args[0], None)
                del obj.attrs[args[0]]

        return Bound(f"object.{name}", write if name == "__setattr__" else delete, (obj,))

    def super_attribute(self, obj, name):
        """The method that a frozen data class generates is no part of this model as a value."""
        receiver = obj.receiver
        if name in ACTIONS and isinstance(receiver, Instance) and isinstance(receiver.cls, Class):
            order = receiver.cls.order
            behind = order[order.index(obj.cls) + 1 :] if obj.cls in order else order
            if any(isinstance(c, Class) and (c.record or {}).get("frozen") for c in behind):
                raise Stop(f"super().{name} of a frozen data class")
        return (yield from super().super_attribute(obj, name))

    def instance_attribute(self, obj, name, plainly=False):
        if name in ACTIONS and isinstance(obj.cls, Class):
            if any(isinstance(c, Class) and (c.record or {}).get("frozen") for c in obj.cls.order):
                raise Stop(f"{name} of a frozen data class")
        return (yield from super().instance_attribute(obj, name, plainly))

    def use_descriptor(self, member, name, args):
        """A descriptor may define only one of the two methods."""
        if (yield from self.call_special(member, name, args)) is MISSING:
            raise self.error(AttributeError, name)

    def write_attribute(self, obj, name, value, cache=None):
        if isinstance(obj, Class) and is_metaclass(obj):
            if name == "mro" or special(name) and name not in LABELS:
                raise Stop(f"replaces {name} of a metaclass")
        super().write_attribute(obj, name, value, cache)


class BuiltRunner(Runner):
    def collects(self, name, cls):
        """The runner calls the class and reads some attributes through its metaclass."""
        answer = super().collects(name, cls)
        if answer and isinstance(cls.meta, Class):
            for asked in ASKED:
                if captured_member(self.m.find(cls.meta, asked)):
                    raise Stop(f"a test class whose metaclass has {asked}")
        return answer


class BuiltChanges(Changes):
    """In a method of a metaclass the first argument is a class. What it stores stays there."""

    def collect(self):
        super().collect()
        reached = [v for v in self.found.things if isinstance(v, Class)]
        built = [c for c in self.m.classes.values() if isinstance(c.meta, Class)]
        for v in dict.fromkeys([*reached, *built]):
            if not isinstance(v.meta, Class) and not is_metaclass(v):
                continue
            for name in [*self.found.stores, *self.uses.vague, *self.uses.owned]:
                self.left.places["attr", v.symbol, name] = True
            if self.uses.gives_self:
                for x in list(v.names.values()):
                    self.whole(x)

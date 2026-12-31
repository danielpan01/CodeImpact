"""Class statements that call a project metaclass, and what `type.__new__` makes for them."""

import abc
import ast
import types
import typing

from scripts.reach_check_escape import parts_of
from scripts.reach_check_host import LIBRARY
from scripts.reach_check_objects import stripped
from scripts.reach_check_source import header, undocumented
from scripts.reach_check_values import (
    MISSING,
    Cached,
    ClassMethod,
    Cls,
    Dct,
    Env,
    Frame,
    Func,
    Generic,
    Inst,
    Lst,
    Native,
    Out,
    Prim,
    Raised,
    Static,
    Stop,
    Tup,
    class_of,
    native,
)

OBJECT, TYPE, ABSTRACT = native(object), native(type), native(abc.ABCMeta)
CELL = native(types.CellType)
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
OUTSIDE_BASES = (object, abc.ABC, typing.Generic)
REFUSED = frozenset(
    "__prepare__ __getattribute__ __getattr__ __setattr__ __delattr__ __instancecheck__ "
    "__subclasscheck__ __eq__ __ne__ __hash__ __bool__ __len__ __iter__ __next__ __contains__ "
    "__getitem__ __dir__ mro __subclasses__".split()
)
SIGNS = "add sub mul truediv floordiv mod pow matmul and or xor lshift rshift".split()
# The other special methods of a metaclass that this checker calls for a class object.
FOLLOWED = frozenset(
    "__new__ __init__ __call__ __init_subclass__ __class_getitem__ __set_name__ __repr__ __str__ "
    "__format__ __enter__ __exit__ __setitem__ __delitem__ __lt__ __le__ __gt__ __ge__ __neg__ "
    "__pos__ __invert__ __module__ __doc__ __qualname__ __annotations__".split()
) | {f"__{side}{sign}__" for sign in SIGNS for side in ("", "r", "i")}

MAKERS = frozenset(("types.new_class", "dataclasses.make_dataclass", "abc.update_abstractmethods"))
CONFLICT = (
    "metaclass conflict: the metaclass of a derived class must be a (non-strict) subclass of the "
    "metaclasses of all its bases"
)


def is_metaclass(cls):
    """Whether a captured class derives from `type`."""
    return type(cls) is Cls and TYPE in cls.mro


def is_built(cls):
    """Whether a project metaclass made this class."""
    return type(cls) is Cls and is_metaclass(cls.meta)


def counts_abstract(cls):
    """Whether abc.ABCMeta or a metaclass from it made this class."""
    if type(cls.meta) is Native:
        return issubclass(cls.meta.host, abc.ABCMeta)
    return type(cls.meta) is Cls and ABSTRACT in cls.meta.mro


def dunder(name):
    return name[:2] == name[-2:] == "__"


def needs_cell(st):
    """Whether a function of this class body uses `super` or `__class__`."""
    work = [(part, False) for part in st.body]
    while work:
        node, inside = work.pop()
        if isinstance(node, ast.Name):
            if inside and node.id in ("super", "__class__") and isinstance(node.ctx, ast.Load):
                return True
        elif isinstance(node, ast.ClassDef):
            work.extend((part, inside) for part in header(node))  # its methods have their own
        elif isinstance(node, FUNCTIONS):
            work.extend((part, inside) for part in header(node))
            body = [node.body] if isinstance(node, ast.Lambda) else node.body
            work.extend((part, True) for part in body)
        else:
            work.extend((part, inside) for part in ast.iter_child_nodes(node))
    return False


class Statement:
    """One class statement while its metaclass runs."""

    __slots__ = ("bases", "calls", "cell", "code", "extra", "kept", "made", "meta", "module")
    __slots__ += ("name", "tags", "values")

    def __init__(self, name, code, module, meta, bases):
        self.name, self.code, self.module, self.meta, self.bases = name, code, module, meta, bases
        self.calls, self.made, self.cell, self.extra = 0, None, [None], {}
        # What the namespace holds at first, the differences of its names and the hidden entries.
        self.values, self.tags, self.kept = {}, {}, {}


class Building:
    """Sections 1, 2 and 4 of the contract."""

    # The statement.

    def define_class(self, st, f, bases, keywords):
        given = keywords.get("metaclass", MISSING)
        if f.library or not (is_metaclass(given) or any(map(self.brings_metaclass, bases))):
            return super().define_class(st, f, bases, keywords)
        meta = self.chosen(given, bases)
        keywords = {k: v for k, v in keywords.items() if k != "metaclass"}
        code = self.snapshot.sources[f.code.path].codes[id(st)]
        statement = Statement(st.name, code, f.module, meta, tuple(bases))
        table = self.dictionary(self.namespace(st, f, statement))
        self.spaces[id(table)] = statement, table
        self.statements.append(statement)
        try:
            return self.run_metaclass(statement, [st.name, Tup(bases), table], keywords)
        finally:
            self.statements.pop()

    def brings_metaclass(self, base):
        base = base.origin if type(base) is Generic else base
        return type(base) is Cls and any(is_built(k) for k in base.mro)

    def chosen(self, given, bases):
        """The metaclass of a statement in which a project metaclass takes part."""
        for base in bases:
            if type(base) is Generic or base is native(typing.Generic):
                raise Stop("typing.Generic as a base below a project metaclass")
            if type(base) not in (Cls, Native) or not all(map(self.is_plain, self.mro(base))):
                raise Stop("an outside base below a project metaclass")
        kinds = [self.kind_of(base) for base in bases]
        rows = kinds if given is MISSING else [given, *kinds]
        if any(type(k) not in (Cls, Native) or TYPE not in self.mro(k) for k in rows):
            raise Stop("a metaclass that is not a class of classes")
        for meta in rows:
            if type(meta) is Cls:
                self.check_metaclass(meta)
        best = rows[0]
        for kind in kinds:
            if kind in self.mro(best):
                continue
            if best not in self.mro(kind):
                if any(all(r in self.mro(k) for r in rows) for k in rows):
                    raise Stop("a metaclass conflict that a later base would resolve")
                self.fail(TypeError, CONFLICT)
            best = kind
        return best

    def is_plain(self, cls):
        """Whether a base class is captured or one of the few outside classes without a body."""
        if type(cls) is Cls:
            return not cls.library
        return type(cls) is Native and cls.host in OUTSIDE_BASES

    def kind_of(self, base):
        """The type of a base class."""
        if type(base) is Native:
            return native(type(base.host))
        return base.meta or TYPE

    def check_metaclass(self, meta):
        """Refuse the metaclasses of section 4 and special methods that are not followed."""
        *own, last, _ = meta.mro
        if last is not TYPE or meta.meta is not None:
            raise Stop("a metaclass with a metaclass or with a class behind type")
        for cls in own:
            if cls is ABSTRACT:
                continue
            if type(cls) is not Cls or cls.library or cls.meta or "decorated" in cls.extra:
                raise Stop("a metaclass that derives from an outside class")
            for name in cls.ns:
                if name in REFUSED or (dunder(name) and name not in FOLLOWED):
                    raise Stop(f"a metaclass that defines {name}")

    def namespace(self, st, f, statement):
        """Run the class body in a new namespace and return what it holds."""
        code, ns = statement.code, {}
        body = Frame(code, Env(code, f.env, ns), f.module, False, statement.cell)
        body.back, body.call, body.tags = f, f.call, {}
        body.symbol = f.symbol if f.code.kind == "function" else code.symbol
        text, doc = undocumented(st.body), None
        kept = statement.kept = {"__module__": f.module.name, "__qualname__": code.title}
        if annotates(st.body):
            kept["__annotations__"] = self.outcome("the annotations of a body", dict, True)
        if len(text) < len(st.body):
            doc = st.body[0].value.value
        ns.update(kept)
        if doc is not None:
            ns["__doc__"] = self.documented(doc)
        self.frame, body.body, mark = body, st.body, len(self.noted)
        try:
            self.block_of(st.body, body)
        finally:
            self.frame = f
            del self.noted[mark:]
        if any(ns.get(name, MISSING) != value for name, value in kept.items()):
            raise Stop("a class body that replaces its name, module or annotations")
        if "__classcell__" in ns or "__orig_bases__" in ns:
            raise Stop("a class body that binds a name of the interpreter")
        if needs_cell(st):
            ns["__classcell__"] = kept["__classcell__"] = Inst(CELL)
        statement.values, statement.tags = dict(ns), body.tags
        statement.extra = {"doc": doc, "annotations": body.touched or [], "node": st}
        return ns

    def documented(self, text):
        """Since 3.13 the compiler strips the margin of a docstring."""
        if stripped(text) == text:
            return text
        value = self.outcome("a docstring", str, True)
        if text.strip():
            value.truth = True
        return value

    def run_metaclass(self, statement, args, keywords):
        """Meta(name, bases, namespace, **keywords)"""
        meta = statement.meta
        raw, owner, op = self.lookup(meta, "__new__")
        self.arrive(op)
        if type(owner) is Cls:
            maker = raw.func if type(raw) is Static else raw
            made = self.call(maker, [meta, *args], keywords)
        else:
            made = self.new_class(meta, args, keywords)
        if type(made) is Out:
            raise Stop("a metaclass that returns an undecided value")
        if type(made) in (Cls, Native) and made is not statement.made:
            raise Stop("a metaclass that returns another class than the one of the statement")
        kind = class_of(made)
        if self.is_subclass(kind, meta) is not True:
            return made
        raw, owner, op = self.lookup(kind, "__init__")
        self.arrive(op)
        if type(owner) is Cls:
            answer = self.call(self.bound(raw, made, kind), args, keywords)
            if answer is not None and type(answer) is not Out:
                self.reject("a result of __init__()")
        return made

    # type.__new__

    def allocate_native(self, fn, args, kwargs):
        if args and is_metaclass(args[0]) and fn.owner is TYPE and ABSTRACT in args[0].mro:
            raise Stop("type.__new__() for a class of abc.ABCMeta")
        return super().allocate_native(fn, args, kwargs)

    def new_class(self, meta, args, kwargs):
        if not is_metaclass(meta):
            bases = args[1].items if len(args) == 3 and type(args[1]) is Tup else ()
            if any(map(self.brings_metaclass, bases)):
                raise Stop("type() with a base of a project metaclass")
            return super().new_class(meta, args, kwargs)
        statement = self.statements[-1] if self.statements else None
        if statement is None or statement.meta is not meta:
            raise Stop("a class that no class statement asks for")
        if len(args) != 3:
            self.reject("type.__new__()")
        statement.calls += 1
        if statement.calls > 1:
            raise Stop("a metaclass that makes two classes for one statement")
        name, bases, space = args[0], args[1], self.table(args[2])
        if type(name) is not str or name != statement.name:
            raise Stop("a metaclass that gives the class another name")
        same = type(bases) is Tup and len(bases.items) == len(statement.bases)
        if not same or any(a is not b for a, b in zip(bases.items, statement.bases, strict=True)):
            raise Stop("a metaclass that gives the class other bases")
        if space is None or space.open or not all(type(k) is str for k in space.data):
            raise Stop("a namespace with undecided names")
        ns = {name: value for name, (_, value) in space.data.items()}
        return self.build_class(statement, ns, kwargs)

    def build_class(self, statement, ns, keywords):
        """Create the class from a copy of the namespace, then run the hooks."""
        if statement.code.title == statement.name:
            ns.setdefault("__qualname__", statement.name)  # type.__new__ takes the name for it
        for name in ("__module__", "__qualname__", "__annotations__", "__classcell__"):
            if ns.get(name, MISSING) != statement.kept.get(name, MISSING):
                raise Stop(f"a metaclass that changes {name}")
        if "__subclasshook__" in ns:
            raise Stop("a class decides with its own code which classes belong to it")
        if "__slots__" in ns and (self.caught(TypeError) or self.caught(ValueError)):
            raise Stop("a class statement that can fail")
        for name in ("__qualname__", "__annotations__", "__classcell__"):
            ns.pop(name, None)
        ns.setdefault("__doc__", None)
        code, tags = statement.code, statement.tags
        cls = Cls(statement.name, code.qual, statement.module, statement.bases or (OBJECT,), ns)
        cls.mro, cls.meta, cls.code = self.linearize(cls), statement.meta, code
        kept = statement.values
        cls.tags = {n: op for n, op in tags.items() if n in ns and ns[n] is kept.get(n)}
        cls.extra = statement.extra
        for special in ("__init_subclass__", "__class_getitem__"):
            if type(ns.get(special)) is Func:
                ns[special] = ClassMethod(ns[special])
        if type(ns.get("__new__")) is Func:
            ns["__new__"] = Static(ns["__new__"])
        if "__eq__" in ns and "__hash__" not in ns:
            ns["__hash__"] = None
        self.declare_slots(cls)
        self.classes.append(cls)
        for base in cls.bases:
            if type(base) is Cls:
                base.children.append(cls)
        statement.made = statement.cell[0] = cls
        self.run_hooks(cls, keywords)
        cls.abstract = self.open_names(cls)
        return cls

    def run_hooks(self, cls, keywords):
        for key, value in list(cls.ns.items()):
            if type(value) is Cached:
                value.name = key
                continue
            found = self.special(value, "__set_name__") if type(value) in (Inst, Cls) else MISSING
            if found is MISSING or type(found) is Out:
                continue
            self.call(found, [cls, key], {})
        raw, owner, op = self.search(cls.mro[1:], "__init_subclass__")
        self.arrive(op)
        if type(owner) is Cls:
            self.call(self.bound(raw, None, cls), [], keywords)
        elif keywords:
            self.reject(f"the keywords of class {cls.name}")

    # Every class: its type, its cell, its hooks and its abstract members.

    def create_class(self, name, code, module, bases, ns, keywords, extra, tags):
        given = keywords.get("metaclass")
        if given is not None and given not in (TYPE, ABSTRACT):
            extra["foreign"] = True
        return super().create_class(name, code, module, bases, ns, keywords, extra, tags)

    def make_class(self, name, bases, ns, keywords, info, meta):
        cls = super().make_class(name, bases, ns, keywords, info, meta)
        cls.abstract = self.open_names(cls)
        return cls

    def declare_slots(self, cls):
        if cls.meta is None:
            kind = self.outside_kind(cls)
            cls.meta = None if kind is type else native(kind)
        for value in cls.ns.values():
            for part in (value, *parts_of(value)):
                if type(part) is Func and cls.code is not None and part.owner:
                    home = part.code.path, part.code.qual.rpartition(".")[0]
                    if home == (cls.code.path, cls.code.qual) and part.owner[0] is None:
                        part.owner[0] = cls  # type.__new__ fills the cell before the hooks run
        super().declare_slots(cls)

    def outside_kind(self, cls):
        """The type of a class without a project metaclass, taken from its outside bases."""
        best = abc.ABCMeta if cls.extra.get("abc") else type
        for part in cls.mro:
            if type(part) is Native:
                kind = type(part.host)
            elif type(part) is Cls and part.library:
                host = getattr(LIBRARY.get(part.module.name), part.name, None)
                kind = type(host) if isinstance(host, type) else type
            else:
                kind = part.meta.host if type(part) is Cls and part.meta else type
            if not issubclass(best, kind):
                if not issubclass(kind, best):
                    raise Stop("a metaclass conflict between outside bases")
                best = kind
        return best

    def special(self, value, name):
        found = super().special(value, name)
        if name != "__set_name__" or found is MISSING or type(found) is Out:
            return found

        def run(machine, args, kwargs):
            try:
                return machine.call(found, args, kwargs)
            except Raised:
                raise Stop("an error in __set_name__ differs between releases") from None

        return Prim(name, run)

    def abstract_names(self, cls):
        """The parent asks before the hooks run. ABCMeta counts after them."""
        if counts_abstract(cls):
            cls.extra["abc"] = True
        return frozenset()

    def open_names(self, cls):
        """The abstract members that ABCMeta finds: its own ones and those of its bases."""
        if not counts_abstract(cls):
            return frozenset()
        names = {n for n, value in list(cls.ns.items()) if self.is_abstract(value)}
        for base in cls.bases:
            if type(base) is Native:
                inherited = getattr(base.host, "__abstractmethods__", ())
            else:
                inherited = base.abstract if type(base) is Cls else ()
            for name in sorted(names.symmetric_difference(inherited) - names):
                raw, owner, _ = self.lookup(cls.meta, name)
                if type(owner) is Cls and self.is_data(raw) and not self.only_stores(raw):
                    value = self.quiet_find(cls, name)
                else:
                    value = self.lookup(cls, name)[0]
                if self.is_abstract(value):
                    names.add(name)
        return frozenset(names)

    def is_abstract(self, raw):
        if type(raw) is Inst and type(raw.cls) is Cls:
            found = self.quiet_find(raw, "__isabstractmethod__")
            return found is not MISSING and self.truth(found)
        return super().is_abstract(raw)

    def allocate(self, cls, args, kwargs):
        """Only object.__new__ refuses open abstract members, not the one of dict or an error."""
        if not cls.abstract or self.layout(cls) is None:
            return super().allocate(cls, args, kwargs)
        names, cls.abstract = cls.abstract, frozenset()
        try:
            return super().allocate(cls, args, kwargs)
        finally:
            cls.abstract = names

    # Calls that no class statement makes.

    def construct(self, cls, args, kwargs):
        if is_metaclass(cls):
            raise Stop("an explicit call of a project metaclass")
        return super().construct(cls, args, kwargs)

    def instantiate(self, cls, args, kwargs):
        if is_metaclass(cls):
            raise Stop("an explicit call of a project metaclass")
        return super().instantiate(cls, args, kwargs)

    def outside(self, out, args, kwargs):
        """Outside code that gets a metaclass, or one of MAKERS that gets a class, makes a class."""
        met, work = set(), [*args, *kwargs.values()]
        while work:
            value = work.pop()
            if is_metaclass(value) or (is_built(value) and out.path in MAKERS):
                raise Stop("outside code makes a class with a project metaclass")
            if type(value) in (Tup, Lst, Dct) and id(value) not in met:
                met.add(id(value))
                rows = value.data.values() if type(value) is Dct else (value.items,)
                work.extend(part for row in rows for part in row)
        return super().outside(out, args, kwargs)

    # Reading the namespace.

    def entry(self, table, key):
        found = super().entry(table, key)
        statement = self.spaces.get(id(table), (None,))[0]
        if statement is not None and type(key) is str:
            if key == "__annotations__":
                raise Stop("the annotations of a namespace are read")
            if found is None:
                path = statement.code.path, statement.code.qual, key
                self.arrive(self.marks.absent.get(path))
            elif found is not MISSING and found[1] is statement.values.get(key, MISSING):
                self.arrive(statement.tags.get(key))
        return found

    def store(self, table, key, value):
        if type(key) is str and key == "__annotations__" and id(table) in self.spaces:
            raise Stop("the annotations of a namespace are replaced")
        super().store(table, key, value)


def annotates(body):
    """Whether a class body has an annotated assignment outside its functions and classes."""
    work = list(body)
    while work:
        node = work.pop()
        if isinstance(node, ast.AnnAssign):
            return True
        if isinstance(node, ast.stmt) and not isinstance(node, (*FUNCTIONS, ast.ClassDef)):
            work.extend(ast.iter_child_nodes(node))
        elif isinstance(node, (ast.ExceptHandler, ast.match_case)):
            work.extend(ast.iter_child_nodes(node))
    return False

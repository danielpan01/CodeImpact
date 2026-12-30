"""What becomes undecided when outside code receives an object.

Outside code can change every mutable object that it gets, directly or inside another object, and
it can run the project code behind it. What was known before about these objects, and about the
names and objects that such code changes, supports no arrival afterwards.
"""

import ast
import dataclasses
import functools
import re
import sys

from scripts.reach_check_source import mangled
from scripts.reach_check_values import (
    MISSING,
    PLAIN,
    Bound,
    Buf,
    Cached,
    ClassMethod,
    Cls,
    Dct,
    Func,
    Gen,
    Inst,
    Iter,
    Lst,
    Method,
    Mod,
    Native,
    Out,
    Prim,
    Prop,
    Space,
    St,
    Static,
    Stop,
    Super,
    Tup,
    View,
    own,
)

# Standard modules whose functions read their operands and keep nothing, apart from KEEPS.
READERS = frozenset(
    "ast base64 binascii bz2 calendar codecs colorsys copy datetime decimal difflib email.utils "
    "fnmatch fractions getpass glob gzip hashlib hmac html inspect ipaddress json keyword locale "
    "logging lzma math mimetypes operator os os.path pathlib pickle platform pprint random re "
    "secrets shlex shutil socket stat statistics string struct subprocess tarfile tempfile "
    "textwrap time tokenize traceback types typing unicodedata urllib.parse uuid warnings zipfile "
    "zlib".split()
)
KEEPS = frozenset(
    "logging.basicConfig logging.setLoggerClass logging.Filter random.shuffle shutil.copyfileobj "
    "subprocess.Popen types.SimpleNamespace types.MethodType".split()
)
READING = frozenset(
    "abs all any bool bytes float hash int isinstance len print repr str sum".split()
)
WRITERS = frozenset("setattr delattr vars globals locals exec eval".split())
HIDDEN = frozenset(
    "__setattr__ __delattr__ __dict__ __globals__ _getframe f_globals f_locals f_builtins "
    "builtins __builtins__".split()
)
# The operands of `mock.patch` and its variants. Outside code can start a patch, or keep a
# function running inside one.
PATCHES = {
    "patch": ("target", "new"),
    "object": ("target", "attribute"),
    "context_manager": ("target", "attribute"),
    "dict": ("in_dict", "values"),
    "multiple": ("target", "spec"),
}
SHAPING = frozenset("spec create spec_set autospec new_callable".split())
ALIASES = frozenset(("posixpath", "ntpath", "genericpath", "posix", "nt"))
# Modules whose functions run no replaceable function of another module.
LEAVES = frozenset(
    "time math itertools operator functools types typing enum abc dataclasses contextlib "
    "collections unittest mock pytest _pytest".split()
)
# Modules that many other modules of the library use.
BASIS = frozenset("re os string codecs copy copyreg io enum types abc math operator".split())
SPEAKING = ("print", "input", "open", "breakpoint", "__import__")  # they use the sys module
RECORDING = ("append", "add", "extend", "update", "insert", "setdefault")
DOTTED = re.compile(r"[^\W\d]\w*(\.[^\W\d]\w*)+")
ANY = "*"  # an attribute whose name the code computes
LOOKING = frozenset("copy count get index isdisjoint issubset issuperset items keys values".split())
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
# Special methods that no operation on a finished object runs.
BUILDING = frozenset({"__init__", "__new__", "__init_subclass__", "__set_name__", "__post_init__"})
OWNER = "the first argument"


class Escape:
    """The objects, names and attributes that outside code can change."""

    def receive(self, *values):
        """Outside code gets these values. What they held before is undecided from now on."""
        met, work = {}, list(values)
        while work:
            value = work.pop()
            if type(value) not in PLAIN and id(value) not in met:
                met[id(value)] = value
                self.handed = self.handed or defined(value)
                work.extend(self.loosen(value))

    def place(self, target, value):
        """The program stores this in an outside object, where every later call can run it.

        An outside call is taken to return normally. That does not hold for code of the program.
        """
        path = getattr(target, "path", None) or getattr(target, "module", None)
        path = path if type(path) is str else getattr(target, "label", None) or target.name
        if type(value) not in PLAIN:
            self.stored.add(path.partition(".")[0])
        if self.can_raise(value):
            self.placed.add(path.partition(".")[0])
        table = getattr(value, "attrs", {}) if type(value) is Inst else {}
        kept = {k: table[k] for k in ("side_effect", "_wraps") if k in table}
        if kept.get("_wraps") is not None:
            kept["_result"] = table["_result"]
        self.receive(value)
        table.update(kept)  # calling a mock does not change what it does

    def can_raise(self, value):
        """Whether a call of this value can raise by itself."""
        kind = type(value)
        if kind is Method:
            return self.can_raise(value.func)
        if kind is Func and not value.module.library:
            return not harmless(value.node)
        if kind is Inst and type(value.cls) is Cls and value.cls.library:
            parts = [value.attrs.get(k) for k in ("side_effect", "_wraps")]
            return any(p is not None and (type(p) is not Func or self.can_raise(p)) for p in parts)
        return own(value)

    def beside(self, path, known=True):
        """A later outside or library call can run what the program placed there.

        A function whose answer is known gives another answer when it uses a replaced part.
        """
        if not self.stored or self.frame_is_library():
            return
        root, dot, _ = path.partition(".")
        if root in ALIASES:
            raise Stop("another name of a module that the program changed")
        if root in LEAVES or not dot and path not in SPEAKING:
            return
        if known and (root in self.stored or self.stored & BASIS):
            raise Stop("a library function whose module the program changed")
        standard = not dot or root in sys.stdlib_module_names
        if any(not standard or r in sys.stdlib_module_names for r in self.placed):
            raise Stop("outside code can run a function that the program placed there")

    def reads_only(self, path):
        """Whether a documented function only reads what it receives."""
        module = path.rpartition(".")[0] if path else ""
        return module in READERS and path not in KEEPS

    def loosen(self, value):
        """Forget what a mutable object holds. Return everything that it gives access to."""
        kind = type(value)
        if kind is Lst:
            held, value.items, value.open = value.items, [], True
            return held
        if kind is Dct:
            held = [part for row in value.data.values() for part in row]
            value.data, value.open = {}, True
            return held
        if kind is St:
            held = list(value.data.values())
            if not value.frozen:
                value.data, value.open = {}, True
            return held
        if kind is Tup:
            return value.items
        if kind is Inst:
            return self.loosen_object(value)
        if kind is Func:
            patches = value.attrs.get("patchings") if value.module.library else None
            held = patches.items if type(patches) is Lst else ()
            return [*held, *self.behind(value.code, value.env, value.module)]
        if kind is Prim and value.name in WRITERS:
            raise Stop("outside code runs a function that changes names by their text")
        if kind is Gen and value.frame is not None:
            frame = value.frame
            return [*frame.env.vars.values(), *self.behind(frame.code, frame.env.up, frame.module)]
        if kind in (Cls, Mod):
            # Outside code does not itself rebind an attribute of a captured class or module.
            return () if value.library else list(value.ns.values())
        if kind is Iter:
            value.source = lost()
            return value.held
        elif kind is Buf:
            value.held = None
        elif kind is Space and type(value.owner) is not Inst:
            raise Stop("outside code receives a namespace")
        elif kind is Out:
            self.touch(value)
        return parts_of(value)

    def inspected(self, *values):
        """A library function reads these values. It can run the special methods of objects."""
        met, work = {}, list(values)
        while work:
            value = work.pop()
            kind = type(value)
            if kind in PLAIN or id(value) in met:
                continue
            met[id(value)] = value
            if kind in (Lst, Tup):
                work.extend(value.items)
            elif kind is Dct:
                work.extend(part for row in value.data.values() for part in row)
            elif kind is St:
                work.extend(value.data.values())
            elif kind is Inst and type(value.cls) is Cls and not value.cls.library:
                self.receive(*self.by_methods(value, False))

    def by_methods(self, value, every):
        """Everything that the special methods of an object, or all its methods, can change."""
        found = []
        for cls in value.cls.mro if type(value.cls) is Cls else ():
            if type(cls) is not Cls or cls.library:
                continue
            for name, item in cls.ns.items():
                special = name[:2] == name[-2:] == "__" and name not in BUILDING
                if type(item) is Func and (every or special):
                    found.extend(self.behind(item.code, item.env, item.module, value))
        return found

    def in_handler(self):
        """Outside code can read the exceptions that are being handled."""
        for error in self.handled:
            if type(error) is Inst and type(error.cls) is Cls:
                held = [v for v in error.attrs.values() if type(v) in (Func, Method)]
                self.receive(*self.by_methods(error, True), *held)

    def loosen_object(self, value):
        cls = value.cls
        if type(cls) is Cls and ("enum" in cls.extra or cls.extra.get("frozen")):
            return list(value.attrs.values())
        if type(cls) is Native and cls.host is dataclasses.Field:
            return list(value.attrs.values())  # it describes a class, which keeps its attributes
        if id(value) in self.constants:
            return ()
        held = [*value.attrs.values(), value.payload]
        own = self.lookup(cls, "_received")[0] if type(cls) is Cls else MISSING
        if type(own) is Func and own.module.library:
            return self.call(own, [value], {}).items
        if type(cls) is not Cls or cls.library:
            for name, item in value.attrs.items():
                if type(item) in (bool, int, float, str, bytes):
                    value.attrs[name] = self.outcome(f"{cls.name}.{name}", type(item))
            return held
        plain = {
            name
            for k in cls.mro
            if type(k) is Cls and not k.library
            for name, item in k.ns.items()
            if name[:2] != "__" and type(item) in (*PLAIN, Lst, Dct, St, Tup)
        }
        for name in (*value.attrs, *plain.difference(value.attrs)):
            if name[:2] != "__":
                value.attrs[name] = self.outcome(f"{cls.name}.{name}")
        return [*held, cls, *(k for k in cls.mro if type(k) is Cls)]

    # Received code.

    def behind(self, code, env, module, owner=MISSING):
        """Forget the names that this code can rebind. Return the objects that it can change.

        `owner` is the first argument of a method when it is known.
        """
        if module.library:
            held = []
            while env is not None and env.code.kind != "module":
                held.extend(env.vars.values())
                env = env.up
            return held
        found = []
        source = self.snapshot.sources.get(code.path)
        known = owner is not MISSING
        for action, chain in footprint(source, code, known) if source is not None else ():
            if action == "all":
                raise Stop("outside code runs a function that changes names by their text")
            if action == "bind":
                self.forget_name(chain[0], env, module)
            elif action == "attr":
                self.forget_attribute(chain[0])
            elif action == "text":
                found.extend(self.in_text(*chain))
            elif action == "patch":
                self.may_patch(chain, env, module)
            elif action == "part":
                for cls in [c for c in self.classes if chain[0] in c.ns and not c.library]:
                    found.extend(self.changed("put", cls, chain))
            elif type(chain[0]) is tuple:
                found.extend(self.in_module(action, self.absolute(*chain[0], module), chain[1:]))
            elif chain[0] == OWNER:
                found.extend(self.changed(action, owner, chain[1:]))
            else:
                scope = self.binder_of(chain[0], env)
                value = (module.ns if scope is None else scope.vars).get(chain[0], MISSING)
                found.extend(self.changed(action, value, chain[1:]))
        return found

    def in_text(self, action, text):
        """What code changes in the object that a dotted text names."""
        parts = text.split(".")
        for cut in range(len(parts) - (action == "put"), 0, -1):
            name = ".".join(parts[:cut])
            entry = self.modules.data.get(name)
            if name == "builtins" or entry is not None and library_module(entry[1]):
                raise Stop("outside code runs a function that patches a library module")
            if entry is not None or self.snapshot.owner(name, self.roots) not in (None, ()):
                return self.in_module(action, name, parts[cut:])
        return ()

    def may_patch(self, chain, env, module):
        """Received code calls something named `patch` with a computed first operand."""
        scope = self.binder_of(chain[0], env) if chain and type(chain[0]) is str else None
        value = (module.ns if scope is None else scope.vars).get(chain[0]) if chain else None
        if value is not None:
            value = self.follow(value, chain[1:], False)[0]
        outside = type(value) is Out or defined(value)
        if not outside and "unittest.mock" in self.modules.data:
            raise Stop("outside code runs a function that patches a name by its text")

    def absolute(self, name, level, module):
        """The name of a module in an import statement of this module."""
        if not level:
            return name
        above = module.ns.get("__package__")
        if type(above) is not str or level > above.count(".") + 1:
            raise Stop("a relative import without a package")
        base = ".".join(above.split(".")[: above.count(".") + 2 - level])
        return f"{base}.{name}" if name else base

    def in_module(self, action, name, rest):
        """What code changes in a module that it imports itself."""
        entry = self.modules.data.get(name)
        if entry is not None:
            return self.changed(action, entry[1], rest)
        self.later.setdefault(name, []).append((action, rest))
        return ()

    def belated(self, module):
        """Apply the changes that code made in a module before our run loads it."""
        rows = self.later.pop(module.name, ())
        return [value for action, rest in rows for value in self.changed(action, module, rest)]

    def changed(self, action, value, rest):
        """What outside code can change through a dotted name that starts at this value."""
        value, rest, inside = self.follow(value, rest, action == "put")
        if value is MISSING:
            return ()
        if type(value) is Prim and value.name in WRITERS or patcher(value) or patcher(inside):
            raise Stop("outside code runs a function that changes names by their text")
        if action == "put" and len(rest) == 1 and type(value) in (Cls, Mod):
            names = [n for n in value.ns if n[:2] != "__"] if rest[0] == ANY else rest
            for name in names if not value.library else ():
                value.ns[name] = self.outcome(name)
                value.tags.pop(name, None)
            return ()
        if rest and rest[-1] in LOOKING and type(value) in (Lst, Dct, St):
            rows = value.items if type(value) is Lst else value.data.values()
            return [Tup(Tup(r) if type(r) is tuple else r for r in rows)]
        return [value] if inside is None else [value, inside]

    def forget_attribute(self, name):
        """Code stores this attribute in an object that nobody can name, perhaps in a class."""
        modules = [m for _, m in self.modules.data.values() if type(m) is Mod]
        for owner in (*self.classes, *modules):
            if name in owner.ns and not owner.library:
                owner.ns[name] = self.outcome(f"{owner.name}.{name}")
                owner.tags.pop(name, None)

    def binder_of(self, name, env):
        """The function scope that binds a free name, or None for the module."""
        while env is not None and env.code.kind != "module":
            if env.code.kind != "class" and name in env.code.names:
                return env
            env = env.up
        return None

    def forget_name(self, name, env, module):
        scope = self.binder_of(name, env)
        table = module.ns if scope is None else scope.vars
        if name in table:
            table[name] = self.outcome(name)
            if scope is None:
                module.tags.pop(name, None)

    def follow(self, value, rest, storing):
        """Follow names through modules, classes and objects.

        Return the last value, the names that are left and the object whose class holds the value.
        A stored name stays in the rest.
        """
        inside = None
        while len(rest) > storing and type(value) in (Mod, Cls, Inst):
            if type(value) is Mod:
                found = value.ns.get(rest[0], MISSING)
            elif type(value) is Cls:
                found = self.lookup(value, rest[0])[0]
            else:
                found = value.attrs.get(rest[0], MISSING)
                if found is MISSING:
                    found = self.lookup(value.cls, rest[0])[0]
                    if found is not MISSING and type(found) not in PLAIN:
                        inside = value
            if found is MISSING:
                return (value, rest, inside) if type(value) is Inst else (MISSING, rest, inside)
            value, rest = found, rest[1:]
        return value, rest, inside


def harmless(node):
    """Whether a function only returns or records something."""
    if isinstance(node, ast.Lambda):
        return plain(node.body)
    for st in node.body:
        value = getattr(st, "value", None)
        kinds = (ast.Pass, ast.Global, ast.Nonlocal, ast.Return, ast.Expr, ast.Assign)
        if not isinstance(st, kinds) or value is not None and not plain(value):
            return False
        if isinstance(st, ast.Assign) and not all(isinstance(t, ast.Name) for t in st.targets):
            return False
    return True


def plain(node):
    """Whether an expression only names, builds or records values."""
    if isinstance(node, ast.Call):
        func = node.func
        if not (isinstance(func, ast.Attribute) and func.attr in RECORDING):
            return False
        return all(plain(part) for part in (func.value, *node.args))
    if isinstance(node, (ast.Tuple, ast.List, ast.Dict, ast.Attribute)):
        return all(plain(n) for n in ast.iter_child_nodes(node) if isinstance(n, ast.expr))
    return isinstance(node, (ast.Constant, ast.Name, ast.Lambda))


def defined(value):
    """Whether a value is or has a class, a function or a module of the project."""
    kind = type(value)
    if kind is Func:
        return not value.module.library
    if kind is Inst:
        return type(value.cls) is Cls and not value.cls.library
    return kind in (Cls, Mod) and not value.library


def library_module(value):
    return type(value) is Mod and value.library


def patcher(value):
    """Whether a value is `mock.patch`, `mocker.patch` or one of their variants."""
    value = value.self if type(value) is Method else value
    library = type(value) is Inst and type(value.cls) is Cls and value.cls.library
    return library and value.cls.name in ("_Patcher", "_MockerPatch")


def lost():
    raise Stop("outside code can advance an iterator")
    yield


def parts_of(value):
    """What a wrapper gives access to."""
    kind = type(value)
    if kind is Method:
        return (value.func, value.self)
    if kind is Bound:
        return (value.self,)
    if kind is Prop:
        return tuple(p for p in (value.get, value.set, value.delete) if p is not None)
    if kind in (Static, ClassMethod, Cached):
        return (value.func,)
    if kind is View:
        return (value.table,)
    if kind is Space:
        return (value.owner,)
    if kind is Super:
        return (value.target,)
    return ()


def trailing(node):
    """The names at the end of a dotted expression."""
    names = []
    while isinstance(node, ast.Attribute):
        names.insert(0, node.attr)
        node = node.value
    return [node.id, *names] if isinstance(node, ast.Name) else names


@functools.lru_cache(maxsize=4096)
def footprint(source, code, owned=False):
    """The names and dotted names of other scopes that a function can rebind, change or call.

    Entries are ("bind", (name,)), ("put", chain) for a stored attribute, ("attr", (name,)) for
    an attribute that is stored in an unknown object, ("part", names) for one in an attribute of
    the class of a class method and ("use", chain) for an object that the code may change, pass
    on or call. A chain can start with an imported module, given as (name,
    level), or with OWNER for the first argument of a method. The entry ("all", ()) stands for
    changes that cannot be named.
    """
    found = {}
    reader = Reader(source, code, found)
    if owned and code.node.args.args:
        reader.owner = mangled(code.node.args.args[0].arg, code.mangle)
    reader.body(code.node)
    return tuple(found)


def first_parameter(source, code):
    """The first parameter of a method: the name of the instance, then the name of the class."""
    node, none = code.node, (None, None)
    if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) or not node.args.args:
        return none
    if node.name in ("__new__", "__init_subclass__", "__class_getitem__"):
        return none
    owners = [c.node for c in source.codes.values() if c.kind == "class"]
    home = next((c for c in owners if any(part is node for part in c.body)), None)
    if home is None or any(isinstance(b, ast.Name) and b.id == "type" for b in home.bases):
        return none
    name = node.args.args[0].arg
    for part in ast.walk(node):
        if isinstance(part, ast.Name) and part.id == name and not isinstance(part.ctx, ast.Load):
            return none
    if any(isinstance(d, ast.Name) and d.id == "classmethod" for d in node.decorator_list):
        return None, name
    return name, None


class Reader:
    """Collect the footprint of one scope. Names that the scope binds itself are its own."""

    def __init__(self, source, code, found, around=frozenset()):
        self.source, self.code, self.found = source, code, found
        own = set() if code.kind == "class" else code.names
        self.own = (around | own) - code.outer
        self.owner, self.imported = None, {}
        self.instance, self.kind = first_parameter(source, code)

    def note(self, action, chain):
        self.found[action, tuple(chain)] = None

    def body(self, node):
        parts = [node.body] if isinstance(node, ast.Lambda) else node.body
        for part in ast.walk(node):
            if isinstance(part, ast.Import):
                for alias in part.names:
                    whole = alias.name if alias.asname else alias.name.partition(".")[0]
                    self.imported[alias.asname or whole] = [(whole, 0)]
            elif isinstance(part, ast.ImportFrom):
                for alias in part.names:
                    start = [(part.module or "", part.level), alias.name]
                    self.imported[alias.asname or alias.name] = start
        for part in parts:
            self.visit(part, isinstance(part, ast.expr) and not isinstance(node, ast.Lambda))

    def chain(self, node):
        """The dotted name at the root of an attribute or subscript chain that is not ours."""
        names = []
        while isinstance(node, (ast.Attribute, ast.Subscript, ast.Starred)):
            if isinstance(node, ast.Attribute) and node.attr in WRITERS | HIDDEN:
                self.note("all", ())
            if isinstance(node, ast.Attribute):
                names.append(mangled(node.attr, self.code.mangle))
            else:
                names.clear()
            node = node.value
        return self.root(node, reversed(names))

    def root(self, node, names=()):
        """The chain that starts at a name, or None for a value of this scope."""
        if not isinstance(node, ast.Name):
            return None
        name = mangled(node.id, self.code.mangle)
        if name in HIDDEN:
            self.note("all", ())
        if name == self.owner:
            return [OWNER, *names]
        if name in self.own:
            return [*self.imported[name], *names] if name in self.imported else None
        if name == "globals" or name == "sys" and "modules" in names:
            self.note("all", ())
        return [name, *names]

    def visit(self, node, reading):
        """`reading` tells that the value of an expression is only looked at."""
        method = getattr(self, f"on_{type(node).__name__}", None)
        if method is not None:
            method(node, reading)
        elif isinstance(node, SCOPES):
            self.scope(node)
        else:
            for part in ast.iter_child_nodes(node):
                self.visit(part, reading and isinstance(node, ast.expr))

    def scope(self, node):
        for part in ast.iter_child_nodes(node):
            if part not in ([node.body] if isinstance(node, ast.Lambda) else node.body):
                self.visit(part, False)
        inner = Reader(self.source, self.source.codes[id(node)], self.found, self.own)
        inner.imported.update(self.imported)
        inner.owner = None if self.owner in inner.code.names else self.owner
        inner.body(node)

    def on_Name(self, node, reading):
        if node.id in WRITERS and node.id not in self.own:
            self.note("all", ())
        if isinstance(node.ctx, ast.Load):
            chain = self.root(node)
            if not reading and chain is not None:
                self.note("use", chain)

    def on_Global(self, node, reading):
        for name in node.names:
            self.note("bind", (mangled(name, self.code.mangle),))

    on_Nonlocal = on_Global

    def on_Yield(self, node, reading):
        if node.value is not None:
            self.visit(node.value, False)

    on_YieldFrom = on_Await = on_NamedExpr = on_Yield

    def on_Attribute(self, node, reading):
        if node.attr in WRITERS or node.attr in HIDDEN:
            self.note("all", ())
        chain = self.chain(node)
        if chain is None:
            self.visit(node.value, reading)
            if not isinstance(node.ctx, ast.Load):
                self.stored(node.value, mangled(node.attr, self.code.mangle))
        elif not isinstance(node.ctx, ast.Load):
            self.note("put", chain)
        elif not reading:
            self.note("use", chain)
        self.indexes(node.value)

    def on_Subscript(self, node, reading):
        chain = self.chain(node)
        if chain is None:
            self.visit(node.value, reading)
        elif not reading or not isinstance(node.ctx, ast.Load):
            self.note("use", chain)
        self.visit(node.slice, True)
        self.indexes(node.value)

    def indexes(self, node):
        """Indexes further inside a chain are evaluated too."""
        while isinstance(node, (ast.Attribute, ast.Subscript)):
            if isinstance(node, ast.Subscript):
                self.visit(node.slice, True)
            node = node.value

    def stored(self, holder, name):
        """An attribute of a local object changes. Only the instance itself is surely no class."""
        if not (isinstance(holder, ast.Name) and holder.id == self.instance):
            self.note("attr", (name,))

    def computed(self, holder):
        """An attribute with a computed name changes, for instance in what a class holds."""
        names = []
        while isinstance(holder, ast.Attribute):
            names.append(mangled(holder.attr, self.code.mangle))
            holder = holder.value
        inside = names and isinstance(holder, ast.Name) and holder.id == self.kind
        self.note("part", [*reversed(names), ANY]) if inside else self.note("all", ())

    def on_Call(self, node, reading):
        names = trailing(node.func)
        if isinstance(node.func, ast.Name) and node.func.id in ("setattr", "delattr"):
            self.assigned(*(*node.args, None, None)[:2])
        elif names[-1:] == ["patch"] or names[-2:-1] == ["patch"] and names[-1] in PATCHES:
            self.patched(names[-1], node)
        else:
            self.visit(node.func, False)
        plain = isinstance(node.func, ast.Name) and node.func.id in READING
        for part in (*node.args, *node.keywords):
            self.visit(part.value if isinstance(part, ast.keyword) else part, plain)

    def assigned(self, holder, name):
        """`setattr` and its relatives: an attribute with this name changes in the holder."""
        chain = None if holder is None else self.chain(ast.Attribute(holder, "", ast.Store()))
        known = isinstance(name, ast.Constant) and isinstance(name.value, str)
        own = isinstance(holder, ast.Name) and holder.id == self.instance
        if chain is not None:
            self.note("put", [*chain[:-1], name.value if known else ANY])
        elif not own:
            self.note("attr", (name.value,)) if known else self.computed(holder)

    def patched(self, kind, node):
        """`mock.patch(...)` and its variants change what they name."""
        keys = [k.arg for k in node.keywords]
        given = dict(zip(PATCHES[kind], node.args, strict=False))
        given.update((k.arg, k.value) for k in node.keywords)
        first, second = (given.get(name) for name in PATCHES[kind])
        text = first.value if isinstance(first, ast.Constant) else None
        if None in keys or any(isinstance(a, ast.Starred) for a in node.args):
            self.note("all", ())
        elif kind == "patch" and type(text) is str:
            if DOTTED.fullmatch(text):
                self.note("text", ("put", text))
        elif kind == "patch":
            self.note("patch", self.chain(node.func) or ())
        elif first is None:
            self.note("all", ())
        elif kind == "dict":
            self.note("text", ("use", text)) if type(text) is str else self.visit(first, False)
        else:
            changed = [second]
            if kind == "multiple":
                changed = [ast.Constant(k) for k in keys if k != "target" and k not in SHAPING]
            for name in changed:
                if type(text) is str:
                    self.note("text", ("put", f"{text}.{name.value}"))
                else:
                    self.assigned(first, name)

    def on_Compare(self, node, reading):
        for part in (node.left, *node.comparators):
            self.visit(part, True)

    def on_BinOp(self, node, reading):
        self.visit(node.left, True)
        self.visit(node.right, True)

    def on_UnaryOp(self, node, reading):
        self.visit(node.operand, True)

    def on_JoinedStr(self, node, reading):
        for part in node.values:
            self.visit(part, True)

    def on_Expr(self, node, reading):
        self.visit(node.value, True)

    def on_If(self, node, reading):
        self.visit(node.test, True)
        for part in (*node.body, *node.orelse):
            self.visit(part, False)

    on_While = on_If

    def on_IfExp(self, node, reading):
        self.visit(node.test, True)
        self.visit(node.body, reading)
        self.visit(node.orelse, reading)

    def on_AugAssign(self, node, reading):
        self.visit(node.target, False)
        self.visit(node.value, True)

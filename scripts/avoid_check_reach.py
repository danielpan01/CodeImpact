"""Conservative closure: everything that some definitions could run or read, by name."""

import ast
import builtins

from scripts.avoid_check_digest import WINDOWS
from scripts.avoid_check_names import Uses
from scripts.avoid_check_values import (
    MISSING,
    PLAIN,
    Bound,
    Class,
    Function,
    Generator,
    Group,
    Instance,
    Listing,
    Module,
    Native,
    Outer,
    Raised,
    Stop,
    Table,
    Thing,
    Unknown,
    contents,
)


class Reach:
    """Closure over the current objects of a machine."""

    def __init__(self, machine, loading=False, quiet=False, whole=False):
        self.machine, self.world, self.loading = machine, machine.world, loading
        self.all, self.met, self.unknown = whole, {}, None  # follow everything, note problems
        self.quiet = quiet  # only a question about captured code that the run enters later
        self.uses, self.finds = Uses(), {}  # for a neighbour: how names are used, what finds others
        self.side = machine.side
        self.codes, self.things, self.scopes = {}, {}, {}
        self.classes, self.modules, self.mentions = {}, {}, {}
        self.queue, self.problem, self.mark = [], None, None
        self.whole = {}  # classes of which outside code can call every member
        self.stores, self.direct, self.items, self.words = {}, {}, False, {}
        self.used = {}  # every name and attribute in the code

    def fail(self, text, mark=None):
        if self.all:
            self.met[text] = None
            if mark is None:
                self.unknown = self.unknown or text
        elif self.problem is None:
            self.problem, self.mark = text, mark

    def root(self, value):
        """Outside code holds this object. It can call every member."""
        self.add(value)

    def entire(self, c):
        """Outside code can get the class or an object of it, and call every member."""
        if c in self.whole:
            return
        self.whole[c] = None
        for name, mark in self.machine.changed_names(c.node):
            self.fail(f"{c.symbol}.{name}, which differs", mark)
        for name, v in list(c.names.items()):
            if name not in LABELS:
                self.add(v)
        if c.node is not None:
            for s in c.node.body:
                if isinstance(s, ast.AnnAssign):
                    self.note(s.annotation, c.module)

    def note(self, node, module):
        """Outside code can evaluate an annotation, also one that is kept as text."""
        stack = [node]
        while stack:
            n = stack.pop()
            for x in ast.walk(n) if n is not None else ():
                if isinstance(x, ast.Name):
                    self.module_name(module, x.id)
                elif isinstance(x, ast.Attribute):
                    self.mention(x.attr)
                elif isinstance(x, ast.Constant) and isinstance(x.value, str) and x is not n:
                    self.text_note(x.value, stack)
                elif isinstance(x, ast.Constant) and isinstance(x.value, str):
                    self.text_note(x.value, stack)

    def text_note(self, text, stack):
        try:
            stack.append(ast.parse(text.strip(), mode="eval").body)
        except (SyntaxError, ValueError, RecursionError):
            return

    def word(self, text):
        """A text that names captured code may start that code when outside code gets it."""
        if text not in self.words:
            self.words[text] = None
            if text and (self.world.named(text) or self.world.named(text.replace(":", "."))):
                self.fail(f"captured code by its name: {text[:60]}")

    def run(self):
        while self.queue and self.problem is None:
            self.machine.tick()
            self.queue.pop()()
        return self.problem

    def symbols(self):
        """Symbols of everything that can be entered."""
        known = self.world.symbols
        return {known[node]: None for node, _ in self.codes if node in known}

    # Objects --------------------------------------------------------------------------------

    def add(self, value):
        if isinstance(value, PLAIN) or value is MISSING:
            if isinstance(value, str) and not self.quiet:
                self.word(value)
            return
        if isinstance(value, (tuple, list, dict)):
            for v in contents(value) if isinstance(value, dict) else value:
                self.add(v)
            return
        if value in self.things:
            return
        self.things[value] = None
        if isinstance(value, (Outer, Bound)):
            word = str(value.name).rpartition(".")[2]
            if word in WRITERS:
                self.fail(f"a stored {word}")
        if isinstance(value, Unknown):
            if value.wild > 1:
                self.fail("an undecided value that may be captured")
            return
        if isinstance(value, (Listing, Table, Group)):
            self.machine.lend(value)
            if value.held is None and value.wild > 1 and value.more is None:
                self.fail("undecided contents that may be captured")
                return
        if isinstance(value, Function):
            self.code(value.node, value.module, value.outer)
            if not self.quiet and not isinstance(value.node, ast.Lambda):
                a = value.node.args
                every = [*a.posonlyargs, *a.args, a.vararg, *a.kwonlyargs, a.kwarg]
                for n in [value.node.returns, *(x.annotation for x in every if x is not None)]:
                    self.note(n, value.module)
            if self.machine.changed_note(value.node) is not None:
                self.mentions.setdefault("__annotations__", None)
        elif isinstance(value, Class):
            self.queue.append(lambda: self.add_class(value))
        elif isinstance(value, Module):
            self.queue.append(lambda: self.add_module(value))
        elif isinstance(value, Instance) and isinstance(value.cls, Class):
            self.add(value.cls)
        elif isinstance(value, Generator) and value.function is not None:
            self.code(value.function.node, value.function.module, value.function.outer)
        for v in contents(value):
            self.add(v)

    def add_class(self, cls):
        if cls in self.classes:
            return
        for c in cls.order:
            if isinstance(c, Class) and c not in self.classes:
                self.classes[c] = None
                if c.meta is not None:
                    self.add(c.meta)
                self.members(c)
        outer = [c for c in cls.order if isinstance(c, Outer) and not benign(c)]
        if outer or not self.quiet:
            # Outside code can call every method that the class defines or overrides.
            for c in cls.order:
                if isinstance(c, Class):
                    self.entire(c)

    def members(self, c):
        for name, mark in self.machine.changed_names(c.node):
            if name.startswith("__") or name in self.mentions:
                self.fail(f"{c.symbol}.{name}, which differs", mark)
        for name, v in list(c.names.items()):
            special = name.startswith("__") and name.endswith("__") and name not in LABELS
            if special or name in self.mentions:
                self.add(v)

    def add_module(self, module):
        if module in self.modules:
            return
        self.modules[module] = None
        for name in list(self.mentions):
            self.module_name(module, name)

    def module_name(self, module, name):
        mark = self.machine.changed_name(module.node, name)
        if mark is not None:
            self.fail(f"{module.path}::{name}, which differs", mark)
        place = ("var", module.node, name)
        self.machine.note_read(place, module.born, (id(module.names), name), weak=True)
        if name in module.names:
            if name in module.hidden:
                self.fail("a name that an outside star import may replace")
            if name not in LABELS:
                self.add(module.names[name])

    def mention(self, name):
        if name in self.mentions:
            return
        self.mentions[name] = None
        for c in list(self.classes):
            mark = self.machine.changed_name(c.node, name)
            if mark is not None:
                self.fail(f"{c.symbol}.{name}, which differs", mark)
            if name in c.names:
                self.add(c.names[name])
        for m in list(self.modules):
            self.module_name(m, name)

    # Code -----------------------------------------------------------------------------------

    def code(self, node, module, outer):
        if (node, outer) in self.codes:
            return
        self.codes[node, outer] = None
        self.queue.append(lambda: self.read(node, module, outer))

    def read(self, node, module, outer):
        digest = self.world.digest(node)
        label = self.world.symbols.get(node, f"{module.path}::<module>")
        self.used |= digest.names
        self.used |= digest.attrs
        if digest.marks:
            self.fail(label, digest.marks[0])
        self.uses.add(self.world.uses(node))
        if self.all:
            self.dynamic(label, digest)
        elif digest.dynamic is not None:
            self.fail(f"{label}, which uses {digest.dynamic}")
        elif words := REBINDING & (digest.names.keys() | digest.attrs.keys()):
            self.fail(f"{label}, which uses {min(words)}")
        if not self.quiet:
            for text in digest.texts:
                self.word(text)
        self.stores |= digest.stores
        self.direct |= digest.direct
        self.items = self.items or digest.items
        for name in digest.shared:
            self.scopes[module, name] = None
        for name in [*digest.names, *digest.outer]:
            self.name(name, module, outer)
        for name in digest.outer:
            scope = outer
            while scope is not None and name not in scope.names:
                scope = scope.outer
            if scope is not None:
                self.scopes[scope, name] = None
        for name in digest.attrs:
            self.mention(name)
        for n in digest.imports:
            self.imports(n, module)

    def dynamic(self, label, digest):
        """Finding objects is harmless. Changing one that the text does not name is not."""
        uses = self.uses
        for word, finds in digest.dynamics.items():
            if finds and word in WINDOWS:
                finds = not any(word in t for t in (uses.leaks, uses.changed, uses.member))
            if finds:
                self.finds[word] = None
            else:
                self.fail(f"{label}, which uses {word}")

    def name(self, name, module, outer):
        scope = outer
        while scope is not None and scope.kind != "module":
            if name in scope.names:
                self.add(scope.names[name])
                if scope.kind != "class":
                    return
            scope = scope.outer
        self.module_name(module, name)
        if name not in module.names:
            star = self.side.names.get((module.node, "*"))
            if star is not None:
                self.fail(f"{module.path}::{name}, which differs", star)
            if module.stars and not hasattr(builtins, name):
                self.fail("a name of an outside star import")

    def imports(self, node, module):
        m = self.machine
        try:
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            else:
                if node.module == "__future__":
                    return
                names = [m.resolve(module, node.level, node.module)]
            for dotted in names:
                found = self.module(dotted)
                parts = dotted.split(".")
                for k in range(1, len(parts)):
                    self.module(".".join(parts[:k]))
                if found is None or isinstance(node, ast.Import):
                    continue
                for a in node.names:
                    if a.name == "*":
                        self.fail("a star import inside a function")
                    elif a.name in found.names or m.changed_name(found.node, a.name) is not None:
                        self.module_name(found, a.name)
                    else:
                        self.module(f"{dotted}.{a.name}")
        except Raised:
            self.fail("an import that fails")
        except Stop as stop:
            self.fail(str(stop))

    def module(self, dotted):
        """The captured module of an import inside live code, or None when it is outside."""
        m = self.machine
        if dotted not in m.modules:
            if m.locate_top(dotted) is None:
                if not self.quiet:
                    m.import_outside(dotted)
                return None
            if not self.loading:
                raise Stop(f"a callback that imports {dotted}")
            found = m.drive(m.load_module(dotted))
            if found is MISSING:
                raise Stop(f"module {dotted} is not captured")
            if found is None:
                return None
        self.add(m.modules[dotted])
        return m.modules[dotted]

    # Effects --------------------------------------------------------------------------------

    def scramble(self):
        """Everything that the reached code can write is undecided from now on."""
        m = self.machine
        for scope, name in self.scopes:
            if name in scope.names:
                old = scope.names[name]
                if not (isinstance(old, Unknown) and old.why == "changed by outside code"):
                    m.note_write(("var", scope.node, name), scope.born)
                    scope.names[name] = Unknown(why="changed by outside code", wild=1)
        self.redefine()
        for v in list(self.things):
            if self.stores and isinstance(v, Instance):
                for name in self.stores:
                    old = v.attrs.get(name)
                    if not (isinstance(old, Unknown) and old.why == "changed by outside code"):
                        m.note_write(("attr", m.holder_name(v), name), v.born)
                        value = Unknown(why="changed by outside code", wild=1)
                        value.maybe = old is None or getattr(old, "maybe", False)
                        v.attrs[name] = value
            if self.items and isinstance(v, (Listing, Table, Group)):
                if v.held is not None and not getattr(v, "frozen", False):
                    m.mutate(v)
                    m.blur(v, [])
                    v.wild = max(v.wild, 1)
            elif self.items and isinstance(v, (Native, Generator)):
                if not getattr(v, "lost", False) and v.kind not in STATELESS:
                    m.version += 1
                    v.lost = True

    def redefine(self):
        """Attributes of classes, modules and functions that the text sets are undecided."""
        m, uses = self.machine, self.uses
        if not (uses.named or uses.vague or uses.owned or self.stores):
            return
        words = self.labels()
        for v in list(self.things):
            if not isinstance(v, (Class, Module, Function, Outer)):
                continue
            found = {a for word, a in uses.named if word in words.get(id(v), ())}
            found |= {a for a in uses.vague if not isinstance(v, Outer) or hasattr(v.real, a)}
            if isinstance(v, Class):
                found |= uses.owned.keys() | (self.stores.keys() if v.meta is not None else set())
            for name in sorted(found):
                table = v.names if isinstance(v, (Class, Module)) else v.attrs
                old = table.get(name)
                if isinstance(old, Unknown) and old.why == "changed by outside code":
                    continue
                if name.startswith("__"):
                    raise Stop(f"outside code can set {name}")
                place = ("var", v.node, name)
                if not isinstance(v, Module):
                    place = ("attr", m.holder_name(v), name)
                m.note_write(place, v.born)
                table[name] = Unknown(why="changed by outside code", wild=1)
                table[name].maybe = old is None or getattr(old, "maybe", False)

    def labels(self):
        """The words that lead to an object: names of modules and classes, attributes."""
        found = {}
        spaces = [v.names for v in [*self.machine.modules.values(), *self.classes]]
        spaces += [v.attrs for v in self.things if isinstance(v, (Instance, Function, Outer))]
        for space in spaces:
            for word, v in list(space.items()):
                if isinstance(v, Thing):
                    found.setdefault(id(v), set()).add(word)
        for v in self.things:
            if isinstance(v, (Class, Module, Outer)):
                found.setdefault(id(v), set()).add(str(v.name).rpartition(".")[2])
        return found


# With these a function that outside code runs can change what any name means.
REBINDING = set("patch monkeypatch mocker MonkeyPatch builtins getmodule _getframe".split())
FRAMES = set("__globals__ currentframe f_globals f_locals f_builtins _getframe".split())
REBINDING |= FRAMES
WRITERS = {"setattr", "delattr", "__setattr__", "__delattr__", "exec", "eval", "vars", "globals"}
LABELS = {"__module__", "__qualname__", "__name__", "__file__", "__package__", "__doc__"}
STATELESS = {
    "logger",
    "alias",
    "slice",
    "note",
    "attributes",
    "namespace",
    "cached",
    "typing",
    "raises",
}
STATELESS |= {
    "patched",
    "wrapped",
    "manager function",
    "partial",
    "field",
    "mark",
    "parameter",
    "wrapper",
}


def benign(outer):
    """The outside base class runs no captured method on its own."""
    real = outer.real
    if real is MISSING:
        return False
    if isinstance(real, type) and issubclass(real, BaseException):
        return True
    return real.__module__ in ("builtins", "abc", "typing", "enum") or real.__name__ == "TestCase"

"""Compare the tests of other files by names alone with what one test reads.

The rules are in datasets/cross-file-state-v1/CONTRACT.md, sections 6 and 8. Every function that a
mentioned name can lead to counts, whether it runs or not. The rules for a single function are the
ones of the avoidance proofs. This file adds patches, which the proofs take as undone, and other
spellings of a write that those rules leave to a complete path.
"""

import ast
import posixpath
import re
import unittest
from collections.abc import Iterator
from typing import Any

from scripts import operation_bypass
from scripts.cross_file_faults import SessionDelivery
from scripts.cross_file_refusals import (
    DEFS,
    HARMLESS,
    IMPORTERS,
    IMPORTS,
    PATCHERS,
    READS,
    SETTERS,
    last,
    outside,
    text,
)
from scripts.operation_bypass import HOOKS, PATCHED
from scripts.operation_values import (
    Extern,
    Func,
    Gen,
    Inst,
    Iter,
    Klass,
    Map,
    Method,
    Mod,
    Native,
    Seq,
    Unknown,
    Wrapper,
)

COLLECTION = "<collection>"  # stands for code that the runner calls before the first test
CHANGING = frozenset(
    """append appendleft add clear discard extend insert pop popitem popleft remove reverse
    setdefault sort update register cache_clear""".split()
)
# Hooks that only some runners call, and methods that unittest calls when a class replaces them.
UNTRACED = frozenset(dir(unittest.IsolatedAsyncioTestCase)) - HOOKS
UNTRACED |= {"setup", "teardown", "runTest", "__call__", "__new__"}
# The runner asks modules, classes and row values for attributes, texts and truth.
PROBED = "__getattr__ __getattribute__ __get__ __str__ __repr__ __eq__ __hash__ __bool__".split()


def given(call: ast.Call, place: int, name: str) -> Any:
    if len(call.args) > place:
        return call.args[place]
    return next((k.value for k in call.keywords if k.arg == name), None)


class Names:
    """The tests of one collected file and the code around them."""

    def __init__(self, side: Any, path: str):
        self.side, self.world, self.path = side, side.world, path
        self.run = side.imports
        self.module = self.run.modules[path]
        folders = [posixpath.dirname(path)]
        while folders[-1]:
            folders.append(posixpath.dirname(folders[-1]))
        confs = [posixpath.join(f, "conftest.py") for f in reversed(folders)]
        self.confs = [self.run.modules[c] for c in confs if c in self.run.modules]
        self.listed: list[tuple[str, list[Any]]] | None = None
        self.found: dict[Any, tuple[list[Any], tuple[str, bool] | None]] = {}

    def spaces(self) -> Iterator[tuple[Any, str]]:
        """The modules and classes whose functions the runner uses, with the name of a class."""
        delivery = SessionDelivery(self.run, self.path, "", 0)
        delivery.sources = [*self.confs, self.module]
        yield from ((mod, "") for mod in self.confs)
        yield self.module, ""
        for chain in delivery.classes(self.module):
            qual = ".".join(name for _, name, _ in chain)
            for c in chain[-1][2].mro:
                if type(c) is Klass:
                    yield c, qual

    def tests(self) -> list[tuple[str, list[Any]]]:
        """Every test with the code that it can start: itself, fixtures and hooks."""
        if self.listed is not None:
            return self.listed
        tests: dict[str, Any] = {}
        hooks: dict[int, Any] = {}
        collects, words = self.path in self.side.tests, self.mentioned()
        for space, qual in self.spaces():
            for name, value in space.ns.items():
                node = operation_bypass.code(value)
                fixture = type(value) is Wrapper and value.kind == "fixture"
                own = space is self.module or qual
                if collects and own and (name.startswith("test") or qual and name == "runTest"):
                    vague = type(value) is Unknown and "outside" not in value.known
                    if node is not None or vague:
                        tests.setdefault(f"{qual}.{name}".lstrip("."), node)
                elif node is None:
                    continue
                elif name in HOOKS or name.startswith("pytest_") or qual and name in UNTRACED:
                    hooks[id(node)] = node
                elif fixture and (
                    name in words or not {"autouse", "name"}.isdisjoint(value.parts["options"])
                ):
                    hooks[id(node)] = node
        around = list(hooks.values())
        self.listed = [(name, [*around, node]) for name, node in sorted(tests.items())]
        self.listed.insert(0, (COLLECTION, [*self.chosen(), *self.probed()]))
        return self.listed

    def probed(self) -> list[Any]:
        """Code that runs when the runner only looks at the objects of this file."""
        table = operation_bypass.names(self.world).defs
        found = [n for name in PROBED for n in table.get(name, ()) if isinstance(n, DEFS)]
        for space, qual in self.spaces():
            for value in space.ns.values() if qual else ():
                if type(value) is Wrapper and value.kind in ("property", "cached_property"):
                    nodes = map(operation_bypass.code, value.parts.values())
                    found += [node for node in nodes if node is not None]
        return found

    def mentioned(self) -> set[str]:
        """Fixtures that some mark asks for. A base class or a star import can carry a mark."""
        if "marks" not in self.world.shared:
            self.world.shared["marks"] = {
                str(text(a))
                for path in self.side.collection
                for x in ast.walk(self.world.side.trees[path])
                if isinstance(x, ast.Call) and last(x.func) == "usefixtures"
                for a in x.args
            }
        found: set[str] = self.world.shared["marks"]
        return found

    def chosen(self) -> list[Any]:
        """Functions that the runner calls to name rows while it collects this file."""
        found: dict[int, Any] = {}
        for path in [*(c.path for c in self.confs), self.path]:
            for x in ast.walk(self.world.side.trees[path]):
                if isinstance(x, ast.Call) and last(x.func) in ("parametrize", "fixture"):
                    for k in x.keywords:
                        value = k.value if k.arg == "ids" else None
                        if isinstance(value, ast.Lambda):
                            found[id(value)] = value
                        elif isinstance(value, ast.Name):
                            defs = self.side.refusals.functions(value.id)
                            found |= {id(n): n for n in defs}
        return list(found.values())

    # What one test can change

    def touches(self, companies: list[Any], qual: str, roots: list[Any]) -> tuple[str, bool] | None:
        """A name behind which this test can change something that one of the runs read.

        The flag says that a complete path would not show what happens to it.
        """
        key = qual, tuple(map(id, companies))
        if key not in self.found:
            found = next(filter(None, (self.search(c, roots) for c in companies)), None)
            if found is None and qual == COLLECTION:
                looks = (look(c) for c in companies for look in (self.rows, self.built))
                found = next(filter(None, looks), None)
            own = [n for n in roots if getattr(n, "name", "") in UNTRACED]
            if found is not None and own:  # no path shows what these do
                hidden = next(filter(None, (self.search(c, own) for c in companies)), None)
                found = (hidden[0], True) if hidden else found
            self.found[key] = companies, found  # an address stays taken while its object lives
        return self.found[key][1]

    def rows(self, company: Any) -> tuple[str, bool] | None:
        """A shared container that the runner hands to a test as the value of a row."""
        asked = {number for number, _ in company.keys}
        known = company.out.memory.known
        for path in [*(c.path for c in self.confs), self.path]:
            for x in outside(self.world.side.trees[path]):
                if isinstance(x, ast.Call) and last(x.func) in ("parametrize", "fixture", "param"):
                    for a in ast.walk(x):
                        if isinstance(a, (ast.Name, ast.Attribute)):
                            if not isinstance(root(a), ast.Name):
                                continue
                            value = company.resolve(a, path)
                            if type(value) in (Seq, Map, Inst, Iter, Gen) and id(value) in known:
                                if known[id(value)][3] in asked:
                                    return f"{last(a)} as a row", True
        return None

    def search(self, company: Any, roots: list[Any]) -> tuple[str, bool] | None:
        if any(node is None for node in roots):
            return "anything, because its code is not known", True
        roots = list(roots)
        nodes, found = self.enter(company, roots)
        if found is not None:
            return found, True
        for node in nodes:
            path = self.world.places.get(id(node), self.path)
            for late in self.late(node, path):
                return f"{late} by a late import", True
            for found in self.handed(company, node, path):
                return found, True
        found = company.may(roots)
        if found is not None and found != PATCHED:
            return str(found), False
        words, items, moving = self.words(company)
        for node in nodes:
            path = self.world.places.get(id(node), self.path)
            for name in sorted(self.patched(node), key=str):
                if name is None or name in words or name == "" and items:
                    return name or "a patched name", False
            if outer := self.replaced(company, node, path):
                return outer, False
            mentioned = company.table.facts(node)[1]
            if used := mentioned & moving:
                return min(used), False
        return None

    def enter(self, company: Any, roots: list[Any]) -> tuple[list[Any], str | None]:
        """All code that a test can start, also a function that a global name only holds.

        The roots grow by such functions. A held method of a shared container is a hit.
        """
        nodes, seen, asked = [], set(), {number for number, _ in company.keys}
        known, pending = company.out.memory.known, roots
        while pending:
            fresh, pending = list(company.reached(pending)), []
            for node in fresh:
                if id(node) in seen:
                    continue
                seen.add(id(node))
                nodes.append(node)
                path = self.world.places.get(id(node), self.path)
                pending += self.written(node)
                if self.copies(node):
                    pending += self.getters()
                for a in self.dotted(node):
                    for value, bound in behind(company.resolve(a, path)):
                        if type(value) is Func and id(value.node) not in seen:
                            pending.append(value.node)
                        elif bound and id(value) in known and known[id(value)][3] in asked:
                            return nodes, f"what {last(a)} holds"
            pending = [n for n in pending if id(n) not in seen]
            roots += pending
        return nodes, None

    def copies(self, node: Any) -> bool:
        """Does a mock read every attribute of the original here?"""
        return any(
            isinstance(x, ast.keyword)
            and x.arg in ("autospec", "spec", "spec_set")
            and getattr(x.value, "value", True) not in (None, False)
            for x in ast.walk(node)
        )

    def getters(self) -> list[Any]:
        """Every function that runs when an attribute is read."""
        if "getters" not in self.world.shared:
            self.world.shared["getters"] = [
                x
                for tree in self.world.side.trees.values()
                for x in ast.walk(tree)
                if isinstance(x, DEFS)
                and any("property" in (last(d) or "") for d in x.decorator_list)
            ]
        found: list[Any] = self.world.shared["getters"]
        return found

    def written(self, node: Any) -> list[Any]:
        """Functions whose name stands in a text with a dot, such as `lib.run` or `{0.run}`."""
        table = self.world.shared.setdefault("written", {})
        if id(node) not in table:
            words = {
                w
                for x in ast.walk(node)
                if (t := text(x)) and "." in t and not any(c.isspace() for c in t)
                for w in re.findall(r"[^\W\d]\w*", t)
            }
            table[id(node)] = [n for w in sorted(words) for n in self.side.refusals.functions(w)]
        return table[id(node)]

    def dotted(self, node: Any) -> list[Any]:
        """Every name with its attributes that this code mentions."""
        table = self.world.shared.setdefault("dotted", {})
        if id(node) not in table:
            found = {
                ast.dump(x): x
                for x in ast.walk(node)
                if isinstance(x, (ast.Name, ast.Attribute)) and isinstance(root(x), ast.Name)
            }
            table[id(node)] = list(found.values())
        return table[id(node)]

    def words(self, company: Any) -> tuple[set[str], bool, set[str]]:
        """Names of the places that a run read, whether they hold items, and shared iterators."""
        if not hasattr(company, "session_words"):
            known = {number: v for v, _, _, number in company.out.memory.known.values()}
            words, items, asked = set(), False, {number for number, _ in company.keys}
            for number, name in company.keys:
                if type(name) is str:
                    words.add(name.rpartition(".")[2])
                elif type(known.get(number)) not in (Mod, Klass):
                    items = True
            numbers = {i: n for i, (_, _, _, n) in company.out.memory.known.items()}
            moving = {
                name
                for name, held in company.out.memory.names.items()
                for _, value in held
                if type(value) in (Gen, Iter) and numbers.get(id(value)) in asked
            }
            company.session_words = words, items, moving
        found: tuple[set[str], bool, set[str]] = company.session_words
        return found

    def patched(self, node: Any) -> frozenset[str | None]:
        """Names that a patch in this function can replace for a while.

        None stands for an unknown name and an empty text for the items of some container.
        """
        table = self.world.shared.setdefault("patched", {})
        if id(node) not in table:
            _, cls, _ = self.world.functions.get(id(node), (None, None, None))
            parts = [node, *(cls.decorator_list if cls is not None else ())]
            table[id(node)] = frozenset(
                name for part in parts for x in ast.walk(part) for name in self.target(x)
            )
        return table[id(node)]

    def target(self, x: Any) -> Iterator[str | None]:
        holders = operation_bypass.patchers(self.world) - PATCHERS
        if isinstance(x, (ast.Name, ast.Attribute)) and last(x) in holders:
            yield from self.stored()
        if not isinstance(x, ast.Call):
            return
        name, own = last(x.func), isinstance(x.func, ast.Attribute)
        owner = last(getattr(x.func, "value", None))
        if own and name in SETTERS:
            first, second = given(x, 0, "target"), given(x, 1, "name")
            if name in ("setitem", "delitem"):
                yield ""
            elif text(first) is not None:
                yield str(text(first)).rpartition(".")[2]
            else:
                yield text(second)
        elif name == "patch" or own and name in PATCHERS and owner == "patch":
            first = given(x, 0, "target")
            if name == "patch":
                full = text(first)
                yield full.rpartition(".")[2] if full else None
            elif name == "object":
                yield text(given(x, 1, "attribute"))
            elif name == "dict":
                yield ""
            else:
                yield from (k.arg for k in x.keywords)

    def stored(self) -> frozenset[str | None]:
        """Targets of every patch that is made somewhere and kept under a name."""
        if "stored" not in self.world.shared:
            self.world.shared["stored"] = frozenset()  # a patch of a patch gives nothing new
            self.world.shared["stored"] = frozenset(
                name
                for tree in self.world.side.trees.values()
                for x in ast.walk(tree)
                if isinstance(x, ast.Call)
                for name in self.target(x)
            )
        return self.world.shared["stored"]

    @staticmethod
    def replaced(company: Any, node: Any, path: str) -> str | None:
        """An assignment to a name of an outside module. It counts whoever reads it."""
        for name, kind, about in company.effects(node).stores:
            if kind == "named" and type(target := company.resolve(about, path)) is Extern:
                return f"{target.name}.{name}"
        return None

    def late(self, node: Any, path: str) -> Iterator[str]:
        """A captured module that nothing has imported before this test starts."""
        table = self.world.shared.setdefault("late", {})
        if id(node) not in table:
            parts = list(ast.walk(node))
            table[id(node)] = {
                found
                for x in [*parts, *self.spelled(parts)]
                if isinstance(x, IMPORTS)
                for found in self.side.modules(x, path)
            }
        yield from sorted(table[id(node)] - self.side.behind(self.path))

    @staticmethod
    def spelled(parts: list[Any]) -> Iterator[Any]:
        """The import that a call makes for a text, as a statement."""
        for x in parts:
            if not isinstance(x, ast.Call) or last(x.func) not in TEXTS:
                continue
            for a in (*x.args[:1], *(k.value for k in x.keywords if k.arg in ("target", "name"))):
                full = text(a) or ""
                names = [full.rsplit(".", n)[0] for n in range(full.count(".") + 1)]
                if all(part.isidentifier() for part in full.split(".")):
                    yield ast.Import([ast.alias(name) for name in names])

    def handed(self, company: Any, node: Any, path: str) -> Iterator[str]:
        """A module, class or older instance that outside code receives and can change."""
        for x, dotted, results in self.calls(node):
            if self.inside(company, x, path):
                continue
            for a in dotted:
                if self.asked(company, a, path, SHARED) or self.asked(
                    company, bare(a), path, ITEMS
                ):
                    yield f"{last(a)} through {last(x.func)}()"
            for a in results:
                value = company.resolve(a, path)
                if type(value) is Func:
                    home = self.world.places.get(id(value.node), path)
                    if any(self.asked(company, r, home, ITEMS) for r in results_of(value.node)):
                        yield f"the result of {last(a)} through {last(x.func)}()"
                elif self.asked(company, a, path, ITEMS):
                    yield f"{last(a)} as a result for {last(x.func)}()"

    @staticmethod
    def asked(company: Any, node: Any, path: str, kinds: tuple[Any, ...]) -> bool:
        """Is this the name of an older object with a place that one of the runs read?"""
        value, known = company.resolve(node, path), company.out.memory.known
        if type(value) not in kinds or id(value) not in known:
            return False
        return any(known[id(value)][3] == number for number, _ in company.keys)

    def built(self, company: Any) -> tuple[str, bool] | None:
        """A shared container that some import has given to outside code."""
        for path in self.side.collection:
            tree = self.world.side.trees[path]
            for x, dotted, results in self.calls(tree):
                if self.inside(company, x, path):
                    continue
                found = [a for a in dotted if self.asked(company, bare(a), path, ITEMS)]
                for a in results:
                    value, home = company.resolve(a, path), path
                    names = [a]
                    if type(value) is Func:
                        home = self.world.places.get(id(value.node), path)
                        names = results_of(value.node)
                    found += [a for n in names if self.asked(company, n, home, ITEMS)]
                if found:
                    return f"{last(found[0])} that {last(x.func)}() keeps", True
        return None

    def calls(self, node: Any) -> list[tuple[Any, list[Any], list[Any]]]:
        """Every call, the dotted names that it receives, and those that a function returns to it.

        A name counts through one local name at most.
        """
        table = self.world.shared.setdefault("calls", {})
        if id(node) not in table:
            parts = list(outside(node) if isinstance(node, ast.Module) else ast.walk(node))
            names = {
                x.targets[0].id: x.value
                for x in parts
                if isinstance(x, ast.Assign)
                and isinstance(x.targets[0], ast.Name)
                and isinstance(x.value, (ast.Name, ast.Attribute))
            }
            table[id(node)] = found = []
            for x in parts:
                if not isinstance(x, ast.Call):
                    continue
                given = [*x.args, *(k.value for k in x.keywords)]
                given = [names.get(a.id, a) if isinstance(a, ast.Name) else a for a in given]
                results = [r for a in given if isinstance(a, ast.Lambda) for r in kept(a.body)]
                dotted = [a for a in given if isinstance(root(a), ast.Name)]
                if last(x.func) in KEEPERS:  # these call the function or hand the value back
                    results += dotted
                if harmless(x):
                    dotted = []
                if dotted or results:
                    found.append((x, dotted, results))
        return table[id(node)]

    def inside(self, company: Any, call: Any, path: str) -> bool:
        """Is this a call of captured code, or of outside code that only looks at its input?"""
        if isinstance(root(call.func), ast.Name):
            value = company.resolve(call.func, path)
            if type(value) is Extern or type(value) is Unknown and "outside" in value.known:
                return False
        return bool(self.side.refusals.functions(last(call.func)))

    def writes(self, company: Any, roots: list[Any]) -> bool:
        """Can this test change any older object at all, whether somebody reads it or not?"""
        for node in company.reached([n for n in roots if n is not None]):
            e = company.effects(node)
            kinds = {kind for _, kind, _ in e.stores}
            if e.binds or kinds - {"made"} or self.patched(node):
                return True
            for x in ast.walk(node):
                if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute):
                    if x.func.attr in CHANGING:
                        return True
                if isinstance(x, ast.Subscript) and not isinstance(x.ctx, ast.Load):
                    return True
        return False

    # What nobody compares

    def barred(self, company: Any, allowed: set[str]) -> Iterator[str]:
        """Reasons why no comparison covers this file, apart from its state."""
        if "pytest_plugins" in self.module.ns:
            yield "it names plugins"
        tree = self.world.side.trees[self.path]
        if posixpath.basename(self.path) == "conftest.py":
            hooks = sorted(n for n in self.module.ns if n.startswith("pytest_"))
            if hooks:
                yield f"{hooks[0]} acts on every test"
        refusals = self.side.refusals
        yield from refusals.of(tree, self.path, True, allowed)
        roots: dict[int, Any] = {}
        for _, nodes in self.tests():
            roots |= {id(n): n for n in nodes if n is not None}
        for value in self.module.ns.values():
            node = operation_bypass.code(value)
            if node is not None and type(value) is Wrapper and value.kind == "fixture":
                roots[id(node)] = node
        for node in company.reached(list(roots.values())):
            path = self.world.places.get(id(node), self.path)
            for reason in refusals.of(node, path, False, allowed):
                yield f"{reason} in {path}::{getattr(node, 'name', 'lambda')}"


TEXTS = IMPORTERS | SETTERS | PATCHERS
ITEMS = (Seq, Map, Iter, Gen)
SHARED = (Mod, Klass, Func, Inst, *ITEMS)
KEEPERS = frozenset(
    """field Field Factory attrib ib defaultdict Mock MagicMock AsyncMock NonCallableMock
    PropertyMock partial property cached_property lru_cache cache""".split()
)


def harmless(call: Any) -> bool:
    """Outside code that only looks at what it gets, or a write that has its own rule."""
    name = last(call.func) or ""
    return name in HARMLESS or name.startswith("assert") or name in SETTERS


def behind(value: Any) -> Iterator[tuple[Any, bool]]:
    """Every function that a value holds, and every object to which it binds a call."""
    pending, seen = [(value, False, 0)], set()
    while pending:
        value, bound, depth = pending.pop()
        if id(value) in seen or depth > 4:
            continue
        seen.add(id(value))
        yield value, bound
        parts: list[tuple[Any, bool]] = []
        if type(value) is Method:
            parts = [(value.func, False), (value.self, False)]
        elif type(value) is Native:
            parts = [(value.self, value.name not in READS)]
        elif type(value) is Wrapper:
            flat = [v for p in value.parts.values() for v in (p if type(p) is list else [p])]
            parts = [(v, value.kind != "fixture") for v in flat]
        elif type(value) is Map:
            parts = [(value.factory, True)] if value.factory is not None else []
        elif type(value) is Unknown and "decorated" in value.known:
            parts = [(value.known["decorated"][0], False)]
        elif type(value) is Inst and depth:
            continue
        pending += [(v, bound or b, depth + 1) for v, b in parts]


def bare(node: Any) -> Any:
    """The container behind one of its methods that can change it."""
    if isinstance(node, ast.Attribute) and node.attr in CHANGING:
        return node.value
    return node


def kept(node: Any) -> Iterator[Any]:
    """The dotted names whose object a result can be or contain."""
    if isinstance(node, (ast.Name, ast.Attribute)):
        yield from (node,) if isinstance(root(node), ast.Name) else ()
    elif isinstance(node, ast.IfExp):
        yield from kept(node.body)
        yield from kept(node.orelse)
    elif isinstance(node, (ast.BoolOp, ast.List, ast.Tuple, ast.Set, ast.Dict)):
        parts = node.elts if hasattr(node, "elts") else node.values
        for part in parts:
            yield from kept(part)
    elif isinstance(node, (ast.NamedExpr, ast.Starred, ast.Subscript, ast.Await)):
        yield from kept(node.value)
    elif isinstance(node, ast.Lambda):
        yield from kept(node.body)
    elif isinstance(node, ast.Call) and not harmless(node):
        for part in (*node.args, *(k.value for k in node.keywords)):
            yield from kept(part)


def results_of(node: Any) -> list[Any]:
    """The same for every result of a function."""
    if isinstance(node, ast.Lambda):
        return list(kept(node.body))
    found = [x.value for x in ast.walk(node) if isinstance(x, (ast.Return, ast.Yield))]
    return [a for value in found if value is not None for a in kept(value)]


def root(node: Any) -> Any:
    while isinstance(node, ast.Attribute):
        node = node.value
    return node


__all__ = ["COLLECTION", "DEFS", "Names", "outside"]

"""Align two inert revisions and name the operations that differ.

The result is a set of marks on each side. A pair of marks with the same hunk describes the
same edit seen from both revisions. Comments, docstrings and pure reordering leave no mark.
"""

import ast
import re
from collections import Counter
from dataclasses import dataclass, field
from difflib import SequenceMatcher

DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
IMPORTS = (ast.Import, ast.ImportFrom)
COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
SCOPES = (*FUNCS, ast.Lambda, ast.ClassDef)
PRIVATE = re.compile(r"\b__\w*[^\W_]_?\b")
# Fields that hold a name. Python takes the keywords of a call as they are.
WRITTEN = {
    ast.Name: ("id",),
    ast.Attribute: ("attr",),
    ast.arg: ("arg",),
    ast.alias: ("name", "asname"),
    ast.ExceptHandler: ("name",),
    ast.MatchAs: ("name",),
    ast.MatchStar: ("name",),
    ast.MatchMapping: ("rest",),
}


@dataclass(frozen=True)
class Mark:
    hunk: str
    kind: str
    path: str
    symbol: str
    span: tuple


@dataclass
class Side:
    """Marks for one revision. Node keys are identities of the retained syntax tree."""

    trees: dict = field(default_factory=dict)
    nodes: dict = field(default_factory=dict)  # reached before evaluating the node
    after: dict = field(default_factory=dict)  # reached once unchanged operands are evaluated
    gaps: dict = field(default_factory=dict)  # (list identity, index)
    bindings: dict = field(default_factory=dict)  # (path, scope) -> name -> mark
    binders: dict = field(default_factory=dict)  # (statement identity, name) -> mark
    partial: set = field(default_factory=set)  # an edited part may not be the one that ran
    absent: dict = field(default_factory=dict)
    # list identity -> name, "break" or "raise" -> what only the other revision runs in this block
    others: dict = field(default_factory=dict)
    defaults: dict = field(default_factory=dict)  # (function identity, parameter)
    startup: dict = field(default_factory=dict)  # changed namespace statements, by node identity
    shaped: dict = field(default_factory=dict)  # classes whose namespace statements changed
    signed: dict = field(default_factory=dict)  # functions with another parameter list
    described: dict = field(default_factory=dict)  # changed annotations or documentation
    ordered: dict = field(default_factory=dict)  # files whose startup statements were reordered
    files: set = field(default_factory=set)  # paths missing from the other revision
    modes: set = field(default_factory=set)  # paths with another annotation mode


CHOICES = (ast.Try, ast.TryStar, ast.Match)
# The operands of an expression that can have any number of them
PARTS = {
    ast.List: "elts",
    ast.Tuple: "elts",
    ast.Set: "elts",
    ast.JoinedStr: "values",
    ast.BoolOp: "values",
    ast.Compare: "ops",
    ast.comprehension: "ifs",
    ast.With: "items",
    ast.AsyncWith: "items",
    ast.Delete: "targets",
}


def dump(node):
    return ast.dump(node) if isinstance(node, ast.AST) else repr(node)


def span(node):
    return (node.lineno, node.col_offset, node.end_lineno, node.end_col_offset)


def point(stmts, index, owner):
    if index < len(stmts):
        line, col = stmts[index].lineno, stmts[index].col_offset
    elif stmts:
        line, col = stmts[-1].end_lineno, stmts[-1].end_col_offset
    else:
        line, col = getattr(owner, "end_lineno", 1), getattr(owner, "end_col_offset", 0)
    return (line, col, line, col)


def carrier(node):
    """The first expression that is evaluated for a syntax wrapper."""
    while isinstance(node, (ast.keyword, ast.comprehension, ast.Starred)):
        node = node.iter if isinstance(node, ast.comprehension) else node.value
    return node


def bound(target):
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, (ast.Tuple, ast.List)):
        return [n for x in target.elts for n in bound(x)]
    return bound(target.value) if isinstance(target, ast.Starred) else []


def inline(node):
    """Names bound inside an expression or a pattern. Nested functions keep their own."""
    out, pending = [], [node]
    while pending:
        x = pending.pop()
        if isinstance(x, ast.NamedExpr):
            out.append(x.target.id)
        elif isinstance(x, (ast.MatchAs, ast.MatchStar)) and x.name:
            out.append(x.name)
        elif isinstance(x, ast.MatchMapping) and x.rest:
            out.append(x.rest)
        if not isinstance(x, (ast.Lambda, ast.stmt)):
            pending += ast.iter_child_nodes(x)
    return out


def names(stmt):
    """Names a statement can bind in its own namespace, including nested control flow."""
    out = [
        n
        for value in vars(stmt).values()
        for x in (value if isinstance(value, list) else [value])
        if isinstance(x, (ast.expr, ast.keyword, ast.withitem, ast.arguments))
        for n in inline(x)
    ]
    if isinstance(stmt, DEFS):
        return [stmt.name, *out]
    if isinstance(stmt, IMPORTS):
        return [(a.asname or a.name.partition(".")[0]) for a in stmt.names]
    if isinstance(stmt, ast.Assign):
        return [n for t in stmt.targets for n in bound(t)] + out
    if isinstance(stmt, (ast.AnnAssign, ast.AugAssign)):
        return bound(stmt.target) + out
    if isinstance(stmt, ast.TypeAlias):
        return [stmt.name.id]
    for case in getattr(stmt, "cases", ()):
        out += [n for x in (case.pattern, case.guard) if x is not None for n in inline(x)]
        for child in case.body:
            out += names(child)
    if isinstance(stmt, (ast.For, ast.AsyncFor)):
        out += bound(stmt.target)
    if isinstance(stmt, (ast.With, ast.AsyncWith)):
        out += [n for i in stmt.items if i.optional_vars for n in bound(i.optional_vars)]
    for key in ("body", "orelse", "finalbody"):
        for child in getattr(stmt, key, ()) or ():
            out += names(child)
    for handler in getattr(stmt, "handlers", ()):
        out += [handler.name] if handler.name else []
        for child in handler.body:
            out += names(child)
    return out


def blocks(stmt):
    """The statement lists of a compound statement by a key that both revisions share."""
    if isinstance(stmt, DEFS):
        return {}
    out = {k: getattr(stmt, k) for k in ("body", "orelse", "finalbody") if hasattr(stmt, k)}
    out |= {("case", i): c.body for i, c in enumerate(getattr(stmt, "cases", ()))}
    return out | {("handler", i): h.body for i, h in enumerate(getattr(stmt, "handlers", ()))}


def header(stmt):
    """Everything in a compound statement that decides which of its blocks run."""
    out = [type(stmt).__name__]
    for key, value in ast.iter_fields(stmt):
        if key == "handlers":
            out += [(dump(h.type), h.name) for h in value]
        elif key == "cases":
            out += [(dump(c.pattern), dump(c.guard)) for c in value]
        elif key not in ("body", "orelse", "finalbody"):
            out.append([dump(x) for x in value] if isinstance(value, list) else dump(value))
    return repr(out)


def composite(case):
    """An earlier part of such a pattern can decide before the edited one is tried."""
    return sum(isinstance(x, ast.pattern) for x in ast.walk(case.pattern)) > 1


def stored(stmt):
    """What an assignment stores and where. An annotation changes neither."""
    if not isinstance(stmt, (ast.Assign, ast.AnnAssign)) or stmt.value is None:
        return None
    targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
    return (*map(dump, targets), dump(stmt.value))


def leaves(stmt):
    """Can this statement end a round of the loop around it?"""
    return any(isinstance(x, (ast.Break, ast.Continue)) for x in ast.walk(stmt))


def docstring(stmt):
    return (
        isinstance(stmt, ast.Expr)
        and isinstance(stmt.value, ast.Constant)
        and isinstance(stmt.value.value, (str, type(...)))
    )


def imports(stmt):
    if isinstance(stmt, ast.Import):
        for a in stmt.names:
            yield a.asname or a.name.partition(".")[0], ("import", a.name, a.asname)
    else:
        for a in stmt.names:
            yield a.asname or a.name, ("from", stmt.level, stmt.module, a.name)


def operands(a):
    """The defaults of a parameter list and everything else about it."""
    groups = [a.posonlyargs, a.args, a.kwonlyargs, [a.vararg, a.kwarg]]
    shape = [dump(p) for group in groups for p in group], list(map(len, groups))
    empty = [d is None for d in a.kw_defaults]
    return [*a.defaults, *(d for d in a.kw_defaults if d)], (shape, len(a.defaults), empty)


def private(name, cls):
    """The name under which Python stores an identifier that stands in the body of a class."""
    hidden = cls and name.startswith("__") and not name.endswith("__") and "." not in name
    return f"_{cls}{name}" if hidden else name


def spell(tree):
    """Replace private names by their stored form. A definition keeps its own name as `title`."""
    pending = [(tree, "")]
    while pending:
        node, cls = pending.pop()
        body = ()
        if isinstance(node, DEFS):
            node.title, node.name = node.name, private(node.name, cls)
            body = {id(s) for s in node.body} if isinstance(node, ast.ClassDef) else ()
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            node.names = [private(name, cls) for name in node.names]
        else:
            for field in WRITTEN.get(type(node), ()):
                if getattr(node, field):
                    setattr(node, field, private(getattr(node, field), cls))
        for x in ast.iter_child_nodes(node):
            pending.append((x, node.title.lstrip("_") if id(x) in body else cls))


def title(node):
    """The name that a definition has in the source."""
    return getattr(node, "title", node.name)


class Scope:
    """Static name ownership of one function or class body."""

    __slots__ = ("local", "globals", "nonlocal_", "generator")

    def __init__(self, node):
        self.local, self.globals, self.nonlocal_ = set(), set(), set()
        self.generator = False
        a = (
            ast.arguments([], [], None, [], [], None, [])
            if isinstance(node, ast.ClassDef)
            else node.args
        )
        for p in (*a.posonlyargs, *a.args, *a.kwonlyargs, a.vararg, a.kwarg):
            if p is not None:
                self.local.add(p.arg)
        pending = list(node.body) if isinstance(node.body, list) else [node.body]
        while pending:
            n = pending.pop()
            if isinstance(n, SCOPES):
                if not isinstance(n, ast.Lambda):
                    self.local.add(n.name)
                    pending += n.decorator_list
                if isinstance(n, ast.ClassDef):
                    pending += [*n.bases, *n.keywords]
                else:
                    pending += [*n.args.defaults, *(d for d in n.args.kw_defaults if d)]
                continue
            if isinstance(n, COMPREHENSIONS):
                pending.append(n.generators[0].iter)
                for x in ast.walk(n):
                    if isinstance(x, ast.NamedExpr):
                        self.local.add(x.target.id)
                continue
            if isinstance(n, (ast.Yield, ast.YieldFrom)):
                self.generator = True
            elif isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
                self.local.add(n.id)
            elif isinstance(n, ast.Global):
                self.globals |= set(n.names)
            elif isinstance(n, ast.Nonlocal):
                self.nonlocal_ |= set(n.names)
            elif isinstance(n, ast.ExceptHandler) and n.name:
                self.local.add(n.name)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                self.local |= {a.asname or a.name.partition(".")[0] for a in n.names}
            elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
                self.local.add(n.name)
            elif isinstance(n, ast.MatchMapping) and n.rest:
                self.local.add(n.rest)
            pending += ast.iter_child_nodes(n)
        self.local -= self.globals | self.nonlocal_


def mentioned(node):
    """Every name that a function uses or binds, nested functions included."""
    out = set()
    for x in ast.walk(node):
        if isinstance(x, (ast.Global, ast.Nonlocal)):
            out.update(x.names)
        elif isinstance(x, ast.alias):
            out.add(x.asname or x.name.partition(".")[0])
        elif isinstance(x, (*DEFS, ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            out.add(x.name)
        elif isinstance(x, (ast.Name, ast.arg, ast.MatchMapping)):
            out.add(next(getattr(x, k) for k in ("id", "arg", "rest") if hasattr(x, k)))
    return out


def alike(b, h):
    """Do both bodies make the same kind of function and agree on the owner of each shared name?"""
    left, right, shared = Scope(b), Scope(h), mentioned(b) & mentioned(h)
    return left.generator == right.generator and all(
        getattr(left, key) & shared == getattr(right, key) & shared
        for key in ("local", "globals", "nonlocal_")
    )


def unannotated(node):
    """The parameters of a function without their annotations."""
    a = node.args
    groups = (a.posonlyargs, a.args, a.kwonlyargs, [a.vararg, a.kwarg])
    shape = [[p and p.arg for p in group] for group in groups]
    empty = [d is None for d in a.kw_defaults]
    return shape, len(a.defaults), empty, list(map(dump, node.type_params))


class Aligner:
    def __init__(self, base, head):
        self.base, self.head = Side(), Side()
        self.count = Counter()
        self.shaped = set()
        for side, files in ((self.base, base), (self.head, head)):
            for path in sorted(files):
                if path.endswith(".py"):
                    tree = side.trees[path] = ast.parse(files[path])
                    if PRIVATE.search(files[path]):
                        spell(tree)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Constant):
                            node.kind = None  # `u"x"` is the same value as `"x"`
        paths = sorted(self.base.trees.keys() | self.head.trees.keys())
        self.tops = {part for path in paths for part in path[:-3].split("/")}
        for path in paths:
            b, h = self.base.trees.get(path), self.head.trees.get(path)
            if b is None or h is None:
                (self.base if h is None else self.head).files.add(path)
            elif base[path] != head[path]:
                self.path = path
                self.documented(b, h, "")
                if self.postponed(b) != self.postponed(h):
                    self.annotated(b, h)
                self.scope(b.body, h.body, "", (b, h))
                if (path, "") in self.shaped:
                    for side, tree in ((self.base, b), (self.head, h)):
                        side.shaped[id(tree)] = self.mark(
                            "binding", "", (1, 0, 1, 0), f"{path}::<module>#namespace"
                        )

    @staticmethod
    def postponed(tree):
        return any(
            isinstance(s, ast.ImportFrom)
            and s.module == "__future__"
            and any(a.name == "annotations" for a in s.names)
            for s in tree.body
        )

    def annotated(self, b, h):
        """Postponed evaluation changes what a reader of annotations receives."""
        for side, tree in ((self.base, b), (self.head, h)):
            side.modes.add(self.path)
            for node in ast.walk(tree):
                if isinstance(node, DEFS):
                    side.described[id(node)] = self.mark(
                        "annotation", title(node), span(node), f"{self.path}::<module>#annotations"
                    )

    def documented(self, b, h, qual):
        if ast.get_docstring(b, clean=False) != ast.get_docstring(h, clean=False):
            for side, node in ((self.base, b), (self.head, h)):
                where = (1, 0, 1, 0) if isinstance(node, ast.Module) else span(node)
                side.described[id(node)] = self.mark(
                    "documentation", qual, where, f"{self.path}::{qual or '<module>'}#documentation"
                )

    def hunk(self, qual):
        self.count[self.path, qual] += 1
        return f"{self.path}::{qual or '<module>'}#{self.count[self.path, qual]}"

    def mark(self, kind, qual, where, hunk):
        return Mark(hunk, kind, self.path, f"{self.path}::{qual or '<module>'}", tuple(where))

    # Namespace bodies. Definitions pair by name. Other statements bind names at startup.
    def scope(self, bl, hl, qual, owners):
        counts = [Counter(n for s in body for n in names(s)) for body in (bl, hl)]
        self.space(bl, hl, (self.path, qual), counts, owners, (bl, hl))

    def space(self, bl, hl, key, counts, owners, bodies):
        """One block of a namespace. `bodies` is the whole namespace that it belongs to."""
        qual, done = key[1], set()
        for b, h in self.couples(bl, hl):
            self.definition(b, h, key, f"{qual}.{title(b)}" if qual else title(b))
            done |= {id(b), id(h)}
        rest = [[s for s in body if id(s) not in done and not docstring(s)] for body in (bl, hl)]
        self.sequence(bl, hl, done, key, counts, owners)
        self.moved(bl, hl, done, key)
        tables = [[(s, p) for s in r if isinstance(s, IMPORTS) for p in imports(s)] for r in rest]
        last = [{p[0]: p for _, p in table} for table in tables]
        for i, side in enumerate((self.base, self.head)):
            left = Counter(p for _, p in tables[1 - i])
            final = {p[0]: n for n, (_, p) in enumerate(tables[i])}
            for n, (stmt, entry) in enumerate(tables[i]):
                name, known = entry[0], left[entry] > 0
                left[entry] -= known
                if known and (final[name] != n or last[1 - i][name] == entry):
                    continue
                self.rebind(side, name, key, stmt, counts[1 - i], owners[1 - i], *bodies)
                self.begin(side, stmt, key, name)
        rest = [[s for s in r if not isinstance(s, IMPORTS)] for r in rest]
        self.loose(rest, key, counts, owners, bodies)
        self.elsewhere(self.base, bl, self.head, hl, key, owners[0])
        self.elsewhere(self.head, hl, self.base, bl, key, owners[1])

    def elsewhere(self, side, own, other, stmts, key, owner):
        """What changed statements of the other revision bind in this block or do to its course."""
        found, where = {}, point(own, len(own), owner)
        for s in stmts:
            mark = other.startup.get(id(s))
            if mark is None:
                continue
            found["raise"] = mark.hunk
            if leaves(s):
                found["break"] = mark.hunk
            for name in names(s):
                if (id(s), name) in other.binders:
                    found[name] = other.binders[id(s), name].hunk
        if found:
            side.others[id(own)] = {
                name: self.mark("absent", key[1], where, hunk) for name, hunk in found.items()
            }

    @staticmethod
    def couples(bl, hl):
        """Pair definitions of one name by their decorators, starting from the one in use."""
        groups = [{}, {}]
        for table, body in zip(groups, (bl, hl), strict=True):
            for s in reversed(body):
                if isinstance(s, DEFS):
                    table.setdefault(s.name, []).append(s)
        for name in sorted(groups[0].keys() & groups[1].keys()):
            pair = groups[0][name], groups[1][name]
            keys = [[(type(s), tuple(map(dump, s.decorator_list))) for s in side] for side in pair]
            for op, i1, i2, j1, j2 in SequenceMatcher(None, *keys, autojunk=False).get_opcodes():
                if op == "equal" or op == "replace" and i2 - i1 == j2 - j1:
                    for b, h in zip(pair[0][i1:i2], pair[1][j1:j2], strict=True):
                        if type(b) is type(h):
                            yield b, h

    def begin(self, side, stmt, key, name=""):
        """A changed statement that runs whenever its namespace is initialized."""
        hunk = f"{self.path}::{key[1]}#startup"
        side.startup[id(stmt)] = self.mark("startup", key[1], span(stmt), hunk)
        self.shaped.add(key)

    def sequence(self, bl, hl, paired, key, counts, owners):
        """Record a changed relative order of namespace statements that both revisions keep.

        Imports are often sorted anew. Their place counts when another statement binds the name.
        """
        shared = {n for count in counts for n, k in count.items() if k > 1 or n == "*"}
        lines = [
            [
                ("definition", s.name) if id(s) in paired else stored(s) or dump(s)
                for s in body
                if not docstring(s)
                and (not isinstance(s, IMPORTS) or not shared.isdisjoint(names(s)))
            ]
            for body in (bl, hl)
        ]
        common = Counter(lines[0]) & Counter(lines[1])
        kept = []
        for body in lines:
            left, out = Counter(common), []
            for entry in body:
                if left[entry]:
                    left[entry] -= 1
                    out.append(entry)
            kept.append(out)
        if kept[0] != kept[1]:
            hunk = f"{self.path}::{key[1]}#order"
            for side, owner in zip((self.base, self.head), owners, strict=True):
                where = (1, 0, 1, 0) if isinstance(owner, ast.Module) else span(owner)
                side.ordered[key] = self.mark("order", key[1], where, hunk)

    def captured(self, stmt):
        """Can this import start a module of the snapshot?"""
        if isinstance(stmt, ast.ImportFrom):
            return stmt.level > 0 or stmt.module.partition(".")[0] in self.tops
        return any(a.name.partition(".")[0] in self.tops for a in stmt.names)

    def starts(self, stmt):
        """What an import can initialize, in order. Plain names of one module have none."""
        if isinstance(stmt, ast.Import):
            return [("import", a.name) for a in stmt.names]
        first = "from", stmt.level, stmt.module
        return [first, *((*first, a.name) for a in stmt.names if a.name in self.tops)]

    def moved(self, bl, hl, paired, key):
        """Statements that both revisions run in another order, captured imports included.

        That only matters when one of them has an effect, and the evaluator finds out.
        """
        lines = []
        for body in (bl, hl):
            lines.append([])
            for s in body:
                if isinstance(s, IMPORTS):
                    if self.captured(s):
                        lines[-1] += [(s, entry) for entry in self.starts(s)]
                elif not docstring(s):
                    lines[-1].append((s, s.name if id(s) in paired else stored(s) or dump(s)))
        keys = [[entry for _, entry in line] for line in lines]
        if keys[0] == keys[1]:
            return
        both = keys[0] and set(keys[0]) & set(keys[1])
        same = SequenceMatcher(None, *keys, autojunk=False).get_matching_blocks()
        for i, side in enumerate((self.base, self.head)):
            kept = {x for block in same for x in range(block[i], block[i] + block.size)}
            for n, (stmt, entry) in enumerate(lines[i]):
                if n not in kept and entry in both:
                    hunk = f"{self.path}::{key[1]}#order"
                    mark = self.mark("startup", key[1], span(stmt), hunk)
                    side.startup.setdefault(id(stmt), mark)

    def rebind(self, side, name, key, stmt, other_names, other_owner, bl, hl):
        hunk = f"{self.path}::{key[1] + '.' if key[1] else ''}{name}#name"
        table = side.bindings.setdefault(key, {})
        table[name] = side.binders[id(stmt), name] = self.mark("binding", key[1], span(stmt), hunk)
        if not other_names[name]:
            other = self.head if side is self.base else self.base
            own, body = (bl, hl) if side is self.base else (hl, bl)
            where = point(body, self.place(stmt, own, body), other_owner)
            other.absent.setdefault(key, {})[name] = self.mark("absent", key[1], where, hunk)

    @staticmethod
    def place(stmt, own, body):
        """The index in the other block of the next statement that both revisions have."""
        keys = [
            [(type(s), s.name) if isinstance(s, DEFS) else dump(s) for s in b] for b in (own, body)
        ]
        begin = stmt.lineno, stmt.col_offset
        after = 1 + next(i for i, s in enumerate(own) if (s.end_lineno, s.end_col_offset) > begin)
        for i, j, n in SequenceMatcher(None, *keys, autojunk=False).get_matching_blocks():
            if i + n > after:
                return j + max(after - i, 0)
        return len(body)

    def loose(self, rest, key, counts, owners, bodies):
        texts = [[dump(s) for s in r] for r in rest]
        moved = Counter(texts[0]) & Counter(texts[1])
        alone = []
        for r, lines in zip(rest, texts, strict=True):
            left = Counter(moved)
            alone.append([])
            for stmt, text in zip(r, lines, strict=True):
                if left[text]:
                    left[text] -= 1
                else:
                    alone[-1].append(stmt)
        inner = set()
        heads = [[header(s) if blocks(s) else id(s) for s in r] for r in alone]
        for i, j, n in SequenceMatcher(None, *heads, autojunk=False).get_matching_blocks():
            for b, h in zip(alone[0][i : i + n], alone[1][j : j + n], strict=True):
                inner |= {id(b), id(h)}
                left, right = blocks(b), blocks(h)
                for part in left:
                    self.space(left[part], right[part], key, counts, owners, bodies)
        same = [Counter(map(stored, r)) for r in alone]
        for i, side in enumerate((self.base, self.head)):
            for stmt in alone[i]:
                if id(stmt) in inner:
                    continue
                self.begin(side, stmt, key)
                value = stored(stmt)
                if value and same[1 - i][value] > 0:  # another annotation
                    same[1 - i][value] -= 1
                    side.partial.add(id(stmt))
                if isinstance(stmt, CHOICES) and any(type(s) is type(stmt) for s in alone[1 - i]):
                    side.partial.add(id(stmt))
                for name in dict.fromkeys(names(stmt)):
                    self.rebind(side, name, key, stmt, counts[1 - i], owners[1 - i], *bodies)

    def definition(self, b, h, key, qual):
        if dump(b) == dump(h):
            return
        hunk = f"{self.path}::{qual}#definition"
        self.documented(b, h, qual)
        header = [list(map(dump, n.decorator_list)) for n in (b, h)]
        if isinstance(b, ast.ClassDef):
            header = [
                (d, *(list(map(dump, x)) for x in (n.bases, n.keywords, n.type_params)))
                for d, n in zip(header, (b, h), strict=True)
            ]
        if header[0] != header[1]:
            for side, node in ((self.base, b), (self.head, h)):
                mark = self.mark("binding", key[1], span(node), hunk)
                side.bindings.setdefault(key, {})[node.name] = mark
                side.binders[id(node), node.name] = mark
                self.begin(side, node, key)
        if isinstance(b, ast.ClassDef):
            self.scope(b.body, h.body, qual, (b, h))
            if (self.path, qual) in self.shaped:
                for side, node in ((self.base, b), (self.head, h)):
                    side.shaped[id(node)] = self.mark(
                        "binding", key[1], span(node), f"{self.path}::{qual}#namespace"
                    )
            return
        self.signature(b, h, qual, hunk)
        if self.evaluated(self.base, b) != self.evaluated(self.head, h):
            for side, node in ((self.base, b), (self.head, h)):
                mark = self.mark("startup", key[1], span(node), hunk)
                side.startup.setdefault(id(node), mark)
        self.owned(b, h, qual)
        self.block(b.body, h.body, qual, (b, h))

    def evaluated(self, side, node):
        """What runs when a `def` statement does, in order. A file can postpone its annotations."""
        a, notes = node.args, []
        if not self.postponed(side.trees[self.path]):
            params = [*a.posonlyargs, *a.args, a.vararg, *a.kwonlyargs, a.kwarg]
            notes = [(p.arg, dump(p.annotation)) for p in params if p and p.annotation]
            notes.append(dump(node.returns))
        return [*map(dump, [*node.decorator_list, *a.defaults, *a.kw_defaults]), *notes]

    def owned(self, b, h, qual):
        """The whole body decides about names and generators before any statement of it runs."""
        if not alike(b, h):
            hunk = f"{self.path}::{qual}#definition"
            for side, node in ((self.base, b), (self.head, h)):
                side.signed.setdefault(id(node), self.mark("signature", qual, span(node), hunk))

    def signature(self, b, h, qual, hunk):
        tables = []
        for node in (b, h):
            a = node.args
            params = [*a.posonlyargs, *a.args]
            pairs = zip(params[len(params) - len(a.defaults) :], a.defaults, strict=True)
            table = {p.arg: d for p, d in pairs}
            table |= {p.arg: d for p, d in zip(a.kwonlyargs, a.kw_defaults, strict=True) if d}
            tables.append(
                (
                    table,
                    len(a.posonlyargs),
                    [p.arg for p in params],
                    [p.arg for p in a.kwonlyargs],
                    [v and v.arg for v in (a.vararg, a.kwarg)],
                    list(map(dump, node.type_params)),
                )
            )
        if tables[0][1:] != tables[1][1:] or tables[0][0].keys() != tables[1][0].keys():
            for side, node in ((self.base, b), (self.head, h)):
                mark = self.mark("signature", qual, span(node), hunk)
                side.signed[id(node)] = side.described[id(node)] = mark
        elif dump(b.args) != dump(h.args) or dump(b.returns) != dump(h.returns):
            for side, node in ((self.base, b), (self.head, h)):
                mark = self.mark("annotation", qual, span(node), hunk)
                side.described[id(node)] = mark
        for name, left in tables[0][0].items():
            right = tables[1][0].get(name)
            if right is not None and dump(left) != dump(right):
                for side, node, value in ((self.base, b, left), (self.head, h, right)):
                    side.defaults[id(node), name] = self.mark(
                        "default", qual, span(value), f"{hunk}:{name}"
                    )

    # Executable bodies. Statements align in order, then differences narrow to operands.
    def block(self, bl, hl, qual, owners):
        left, right = ([dump(s) for s in body if not docstring(s)] for body in (bl, hl))
        if left == right:
            return
        shift = [sum(1 for s in body if docstring(s) and body.index(s) == 0) for body in (bl, hl)]
        texts = [[dump(s) for s in body[d:]] for body, d in zip((bl, hl), shift, strict=True)]
        for op, i1, i2, j1, j2 in SequenceMatcher(None, *texts, autojunk=False).get_opcodes():
            if op != "equal":
                i1, i2, j1, j2 = i1 + shift[0], i2 + shift[0], j1 + shift[1], j2 + shift[1]
                self.pairs(bl, hl, (i1, i2), (j1, j2), qual, owners)

    @staticmethod
    def shape(s):
        if isinstance(s, DEFS):
            return (type(s).__name__, s.name)
        if isinstance(s, ast.Assign):
            return ("Assign", dump(s.targets[0]))
        if isinstance(s, (ast.AnnAssign, ast.AugAssign)):
            return ("Assign" if isinstance(s, ast.AnnAssign) else "Aug", dump(s.target))
        if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call):
            return ("Call", dump(s.value.func))
        return (type(s).__name__, "")

    def pairs(self, bl, hl, bs, hs, qual, owners):
        shapes = [[self.shape(s) for s in body[a:b]] for body, (a, b) in ((bl, bs), (hl, hs))]
        for op, i1, i2, j1, j2 in SequenceMatcher(None, *shapes, autojunk=False).get_opcodes():
            i1, i2, j1, j2 = i1 + bs[0], i2 + bs[0], j1 + hs[0], j2 + hs[0]
            if op == "equal":
                for i, j in zip(range(i1, i2), range(j1, j2), strict=True):
                    self.statement(bl[i], hl[j], qual)
                continue
            if i2 - i1 == j2 - j1 == 1 and self.stored(bl[i1], hl[j1], qual):
                continue
            hunk = self.hunk(qual)
            for side, body, a, b, owner in (
                (self.base, bl, i1, i2, owners[0]),
                (self.head, hl, j1, j2, owners[1]),
            ):
                if a == b:
                    mark = self.mark("gap", qual, point(body, a, owner), hunk)
                    side.gaps.setdefault((id(body), a), mark)
                for stmt in body[a:b]:
                    side.nodes[id(stmt)] = self.mark("operation", qual, span(stmt), hunk)

    def stored(self, b, h, qual):
        """Two stores of one value differ only after Python has evaluated that value."""
        if not type(b) is type(h) is ast.Assign or dump(b.value) != dump(h.value):
            return False
        hunk = self.hunk(qual)
        for side, node in ((self.base, b), (self.head, h)):
            side.after[id(node)] = self.mark("operation", qual, span(node), hunk)
        return True

    def whole(self, b, h, qual):
        hunk = self.hunk(qual)
        for side, node in ((self.base, carrier(b)), (self.head, carrier(h))):
            side.nodes[id(node)] = self.mark("operation", qual, span(node), hunk)

    def statement(self, b, h, qual):
        if dump(b) == dump(h):
            return
        if type(b) is not type(h):
            if {type(b), type(h)} == {ast.Assign, ast.AnnAssign} and b.value and h.value:
                self.expression(b.value, h.value, qual)
                return
            self.whole(b, h, qual)
            return
        if isinstance(b, FUNCS):
            (left, own), (right, other) = operands(b.args), operands(h.args)
            left, right = [*b.decorator_list, *left], [*h.decorator_list, *right]
            own = [own, dump(b.returns), *map(dump, b.type_params)]
            other = [other, dump(h.returns), *map(dump, h.type_params)]
            if own != other or len(left) != len(right):
                self.whole(b, h, qual)
            if unannotated(b) == unannotated(h) and len(left) == len(right):
                if own != other:  # not every release evaluates these annotations
                    self.base.partial.add(id(b))
                    self.head.partial.add(id(h))
                for x, y in zip(left, right, strict=True):
                    self.expression(x, y, qual)
            self.owned(b, h, f"{qual}.{title(b)}")
            self.block(b.body, h.body, f"{qual}.{title(b)}", (b, h))
            return
        if isinstance(b, ast.ClassDef) and header(b) == header(h):
            self.block(b.body, h.body, f"{qual}.{title(b)}", (b, h))
            return
        if isinstance(b, (ast.ClassDef, *IMPORTS, ast.Global, ast.Nonlocal)):
            self.whole(b, h, qual)
            return
        if isinstance(b, ast.Match):
            self.cases(b, h, qual)
            return
        if isinstance(b, (ast.Try, ast.TryStar)):
            self.handlers(b, h, qual)
        if isinstance(b, ast.Assert) and dump(b.test) == dump(h.test) and not (b.msg and h.msg):
            self.whole(b, h, qual)  # only a failing assertion evaluates its message
            self.base.partial.add(id(b))
            self.head.partial.add(id(h))
            return
        if isinstance(b, ast.Raise) and b.exc and dump(b.exc) == dump(h.exc):
            if not (b.cause and h.cause):
                self.applied(b, h, qual)
                return
        if isinstance(b, ast.Assign) and len(b.targets) != len(h.targets):
            self.applied(b, h, qual)
            self.expression(b.value, h.value, qual)
            return
        for key in b._fields:
            left, right = getattr(b, key), getattr(h, key)
            if key == "handlers" or dump(left) == dump(right) and not isinstance(left, list):
                continue
            if isinstance(left, list) and (left or right):
                if isinstance((left or right)[0], ast.stmt):
                    self.block(left, right, qual, (b, h))
                elif len(left) != len(right):
                    if type(b) not in PARTS or not self.longer(b, h, qual):
                        self.whole(b, h, qual)
                elif isinstance(left[0], ast.withitem):
                    for x, y in zip(left, right, strict=True):
                        self.expression(x.context_expr, y.context_expr, qual)
                        if x.optional_vars and y.optional_vars:
                            self.target(x.optional_vars, y.optional_vars, qual)
                        elif x.optional_vars or y.optional_vars:
                            hunk = self.hunk(qual)
                            for side, node, item in ((self.base, b, x), (self.head, h, y)):
                                mark = self.mark("operation", qual, span(node), hunk)
                                side.after[id(item)] = mark
                else:
                    for x, y in zip(left, right, strict=True):
                        (self.target if key == "targets" else self.expression)(x, y, qual)
            elif isinstance(left, ast.expr) and isinstance(right, ast.expr):
                (self.target if key == "target" else self.expression)(left, right, qual)
            elif isinstance(left, ast.operator):
                self.applied(b, h, qual)
            elif not isinstance(left, list):
                self.whole(b, h, qual)

    def applied(self, b, h, qual):
        """A difference that takes effect once every operand is there."""
        hunk = self.hunk(qual)
        for side, node in ((self.base, b), (self.head, h)):
            side.after[id(node)] = self.mark("operation", qual, span(node), hunk)

    def target(self, b, h, qual):
        """Two places that receive a value. They count when the value arrives there."""
        if dump(b) == dump(h):
            return
        if type(b) is type(h) and isinstance(b, (ast.Tuple, ast.List)):
            stars = [[isinstance(x, ast.Starred) for x in t.elts] for t in (b, h)]
            if stars[0] == stars[1]:
                for x, y in zip(b.elts, h.elts, strict=True):
                    self.target(carrier(x), carrier(y), qual)
                return
        if type(b) is type(h) and isinstance(b, (ast.Attribute, ast.Subscript)):
            self.expression(b, h, qual)
        else:
            self.whole(b, h, qual)

    def cases(self, b, h, qual):
        """Pair cases by their patterns. An edited one counts when no earlier one matches."""
        self.expression(b.subject, h.subject, qual)
        left, right = b.cases, h.cases
        keys = [[dump(c.pattern) for c in cases] for cases in (left, right)]
        for op, i1, i2, j1, j2 in SequenceMatcher(None, *keys, autojunk=False).get_opcodes():
            if op == "equal":
                for x, y in zip(left[i1:i2], right[j1:j2], strict=True):
                    self.guard(x, y, qual, (b, h))
                    self.block(x.body, y.body, qual, (b, h))
                continue
            if i2 - i1 == j2 - j1 == 1 and self.operand(left[i1].pattern, right[j1].pattern, qual):
                continue
            hunk = self.hunk(qual)
            changed = [*left[i1:i2], *right[j1:j2]]
            mixed = i1 < i2 and j1 < j2 and any(map(composite, changed))
            for side, cases, a, z, owner in (
                (self.base, left, i1, i2, b),
                (self.head, right, j1, j2, h),
            ):
                for case in cases[a:z]:
                    side.nodes[id(case)] = self.mark("operation", qual, span(case.pattern), hunk)
                    if mixed:
                        side.partial.add(id(case))
                if a == z:
                    line, col, *end = span(cases[a].pattern if a < len(cases) else owner)
                    where = (line, col) * 2 if a < len(cases) else (*end, *end)
                    side.gaps[id(cases), a] = self.mark("gap", qual, where, hunk)

    def operand(self, b, h, qual):
        """Two patterns that differ in the one expression that each of them evaluates."""
        if type(b) is type(h) is ast.MatchValue:
            self.expression(b.value, h.value, qual)
            return True
        return False

    def guard(self, x, y, qual, owners):
        """A guard that only one revision has faces the start of the other body."""
        if x.guard and y.guard:
            self.expression(x.guard, y.guard, qual)
        elif x.guard or y.guard:
            hunk = self.hunk(qual)
            for side, case, owner in zip((self.base, self.head), (x, y), owners, strict=True):
                if case.guard:
                    node = carrier(case.guard)
                    side.nodes[id(node)] = self.mark("operation", qual, span(node), hunk)
                else:
                    where = point(case.body, 0, owner)
                    side.gaps[id(case.body), 0] = self.mark("gap", qual, where, hunk)

    def handlers(self, b, h, qual):
        left, right = b.handlers, h.handlers
        keys = [[dump(x.type) for x in side] for side in (left, right)]
        for op, i1, i2, j1, j2 in SequenceMatcher(None, *keys, autojunk=False).get_opcodes():
            if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
                for i, j in zip(range(i1, i2), range(j1, j2), strict=True):
                    if keys[0][i] != keys[1][j]:
                        self.whole(left[i], right[j], qual)
                    elif left[i].name != right[j].name:
                        self.applied(left[i], right[j], qual)
                    self.block(left[i].body, right[j].body, qual, (left[i], right[j]))
                continue
            hunk = self.hunk(qual)
            for side, body, a, z, owner in (
                (self.base, left, i1, i2, b),
                (self.head, right, j1, j2, h),
            ):
                for handler in body[a:z]:
                    side.nodes[id(handler)] = self.mark("operation", qual, span(handler), hunk)
                if a == z:
                    where = body[a] if a < len(body) else owner
                    line = where.lineno if a < len(body) else where.end_lineno
                    col = where.col_offset if a < len(body) else where.end_col_offset
                    side.gaps[id(body), a] = self.mark("gap", qual, (line, col, line, col), hunk)

    def longer(self, b, h, qual):
        """An operand that one revision lacks changes the whole expression.

        It counts once the equal operands are there, because one of them can raise first. The
        place where the revisions part can be earlier. It blocks a proof of avoidance.
        """
        table = {ast.Call: ("args", "keywords"), ast.Dict: ("values",)}
        keys = table.get(type(b)) or (PARTS.get(type(b)),)
        lists = [(getattr(b, key), getattr(h, key)) for key in keys]
        if all(len(left) == len(right) for left, right in lists):
            return False
        hunk = self.hunk(qual)
        for left, right in lists:
            if len(left) == len(right):
                for x, y in zip(left, right, strict=True):
                    self.expression(x, y, qual)
                continue
            lines = [[*map(dump, x)] for x in (left, right)]
            beside = {ast.Dict: "keys", ast.Compare: "comparators"}.get(type(b))
            if beside:
                lines = [
                    [*zip(map(dump, getattr(x, beside)), line, strict=True)]
                    for x, line in zip((b, h), lines, strict=True)
                ]
            pairs = enumerate(zip(*lines, strict=False))
            shorter = min(len(left), len(right))
            place = next((i for i, (x, y) in pairs if x != y), shorter)
            late = place < shorter
            if isinstance(b, ast.Call) and left is b.args:
                late |= bool(b.keywords or h.keywords)
            for side, node, items in ((self.base, b, left), (self.head, h, right)):
                part = isinstance(b, ast.comprehension)
                where = items[place] if part and place < len(items) else carrier(node)
                mark = self.mark("operation", qual, span(where), hunk)
                side.gaps[id(items), place] = mark
                last = node.keywords if isinstance(b, ast.Call) else items
                if late and not part:
                    side.partial.add((id(items), place))
                    side.gaps[id(last), len(last)] = mark
        return True

    def comparison(self, b, h, qual):
        """A changed operator of a chain counts once both of its operands are there."""
        ops = [list(map(dump, x.ops)) for x in (b, h)]
        if ops[0] != ops[1]:
            place = 1 + next(i for i, (x, y) in enumerate(zip(*ops, strict=True)) if x != y)
            hunk = self.hunk(qual)
            for side, node in ((self.base, b), (self.head, h)):
                mark = self.mark("operation", qual, span(node), hunk)
                side.gaps[id(node.comparators), place] = mark
        for x, y in zip([b.left, *b.comparators], [h.left, *h.comparators], strict=True):
            self.expression(x, y, qual)

    def expression(self, b, h, qual):
        if dump(b) == dump(h):
            return
        if type(b) is not type(h):
            self.whole(b, h, qual)
            return
        if isinstance(b, ast.comprehension):
            self.target(b.target, h.target, qual)
        if isinstance(b, ast.Compare) and len(b.ops) == len(h.ops):
            self.comparison(b, h, qual)
            return
        if isinstance(b, ast.keyword):
            self.expression(b.value, h.value, qual)
            return
        if isinstance(b, ast.Call) and len(b.keywords) == len(h.keywords):
            if [k.arg for k in b.keywords] != [k.arg for k in h.keywords]:
                hunk = self.hunk(qual)  # another name counts once all operands are there
                for side, node in ((self.base, b), (self.head, h)):
                    mark = self.mark("operation", qual, span(node), hunk)
                    side.gaps[id(node.keywords), len(node.keywords)] = mark
        if isinstance(b, ast.BoolOp) and type(b.op) is not type(h.op):
            if len(b.values) != len(h.values):
                self.applied(b, h, qual)
                return
        same = not isinstance(b, ast.comprehension) or b.is_async == h.is_async
        if same and type(b) in (ast.Call, ast.Dict, *PARTS) and self.longer(b, h, qual):
            first = {ast.Call: "func", ast.Compare: "left", ast.comprehension: "iter"}
            if type(b) in first:
                left, right = (getattr(x, first[type(b)]) for x in (b, h))
                self.expression(left, right, qual)
            return
        children = []
        own = False
        inner = f"{qual}.<lambda>" if isinstance(b, ast.Lambda) else qual
        for key in b._fields:
            left, right = getattr(b, key), getattr(h, key)
            if key == "ctx" or dump(left) == dump(right) and not isinstance(left, list):
                continue
            if key == "target" and isinstance(b, ast.comprehension):
                continue
            if isinstance(left, list):
                if list(map(dump, left)) == list(map(dump, right)):
                    continue
                if len(left) != len(right):
                    self.whole(b, h, qual)
                    return
                for x, y in zip(left, right, strict=True):
                    if isinstance(x, (ast.expr, ast.keyword, ast.comprehension)):
                        children.append((x, y))
                    else:
                        own |= dump(x) != dump(y)
            elif isinstance(b, ast.Lambda) and key == "body":
                self.owned(b, h, inner)
                self.expression(left, right, inner)
            elif isinstance(left, ast.expr) and isinstance(right, ast.expr) and key != "target":
                children.append((left, right))
            elif isinstance(left, ast.arguments) and operands(left)[1] == operands(right)[1]:
                children += zip(operands(left)[0], operands(right)[0], strict=True)
            elif isinstance(b, (ast.NamedExpr, ast.FormattedValue, ast.Slice)):
                own = True
            elif isinstance(left, (ast.expr, ast.arguments)) or isinstance(right, ast.expr):
                self.whole(b, h, qual)
                return
            else:
                own = True
        if own:
            if carrier(b) is not b:
                self.whole(b, h, qual)
            else:
                self.applied(b, h, qual)
        for x, y in children:
            self.expression(x, y, qual)


def align(base, head):
    """Return (base marks, head marks). Raises SyntaxError for an unparsable snapshot."""
    result = Aligner(base, head)
    return result.base, result.head

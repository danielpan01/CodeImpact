"""The checker's own alignment of two revisions: where an evaluation meets a difference."""

import ast
from collections import Counter

from scripts.reach_check_source import COMPREHENSIONS, SCOPES, span, undocumented

DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
IGNORED = frozenset({"ctx", "type_comment", "kind", "type_ignores", "type_params"})
DOCUMENTED = (ast.Module, *DEFINITIONS)
MAX_CELLS = 400_000
# The part of a statement that tells what it is about.
HEADS = {
    ast.Assign: "targets",
    ast.AugAssign: "target",
    ast.AnnAssign: "target",
    ast.If: "test",
    ast.While: "test",
    ast.For: "target",
    ast.Expr: "value",
    ast.FunctionDef: "name",
    ast.AsyncFunctionDef: "name",
    ast.ClassDef: "name",
}


class Op:
    """One side of a difference. A loose one starts to evaluate around a smaller, strict one."""

    __slots__ = ("binders", "forms", "home", "hunk", "node", "optional", "strict")

    def __init__(self, hunk, home, forms, strict=True, node=None, binders=None):
        self.hunk, self.home, self.forms, self.strict = hunk, home, forms, strict
        self.optional = False  # an arrival only when these statements are paired in another way
        # For a name with several bindings: the statements after which it differs.
        self.node, self.binders = node, binders

    def bound_by(self, stmt):
        return self.binders is None or id(stmt) in self.binders


class Marks:
    """The places of one revision where a difference is reached."""

    def __init__(self):
        self.start = {}  # node: its evaluation begins
        self.finish = {}  # node: its operands are evaluated
        self.after = {}  # (node, index): control passes this position inside the node
        self.gaps = {}  # statement list: {index: the other revision has a statement here}
        self.names = {}  # (path, scope, name): the definition differs
        self.absent = {}  # (path, scope, name): only the other revision defines it
        self.defaults = {}  # (function, parameter): the default differs


def beginning(node):
    """The empty span at the start of a node. Only what lies around a node contains it."""
    return (node.lineno, node.col_offset) * 2


def boundary(stmts, index, outer=None):
    """Empty span before a statement, or after the last one."""
    if index < len(stmts):
        stmt = stmts[index]
        return (stmt.lineno, stmt.col_offset) * 2
    node = stmts[-1] if stmts else outer
    return (node.end_lineno, node.end_col_offset) * 2 if hasattr(node, "end_lineno") else (1, 0) * 2


def common(left, right, late=False):
    """Matched index pairs of a longest common subsequence. Ties go to the earliest left member."""
    if late:
        return [(i, j) for j, i in common(right, left)]
    low, m, n = 0, len(left), len(right)
    while low < m and low < n and left[low] == right[low]:
        low += 1
    while m > low and n > low and left[m - 1] == right[n - 1]:
        m, n = m - 1, n - 1
    head = [(i, i) for i in range(low)]
    tail = [(m + i, n + i) for i in range(len(left) - m)]
    rows, columns = m - low, n - low
    if rows * columns > MAX_CELLS:
        return head + tail
    table = [[0] * (columns + 1) for _ in range(rows + 1)]
    for i in range(rows - 1, -1, -1):
        for j in range(columns - 1, -1, -1):
            if left[low + i] == right[low + j]:
                table[i][j] = table[i + 1][j + 1] + 1
            else:
                table[i][j] = max(table[i + 1][j], table[i][j + 1])
    middle, i, j = [], 0, 0
    while i < rows and j < columns:
        if left[low + i] == right[low + j]:
            middle.append((low + i, low + j))
            i, j = i + 1, j + 1
        elif table[i + 1][j] >= table[i][j + 1]:
            i += 1
        else:
            j += 1
    return head + middle + tail


class Binder:
    """One statement of a namespace that binds a name."""

    __slots__ = ("definition", "guard", "item", "stmt", "text", "top")

    def __init__(self, text, item, guard, top, stmt, definition=False):
        self.text, self.item, self.guard, self.top = text, item, guard, top
        self.stmt, self.definition = stmt, definition


def later(pairs, left, right):
    """The statements of each side after which a name with several bindings differs.

    A binding with an equal partner counts only when the other side binds the name again before
    its next partner.
    """
    found = []
    for side, (mine, theirs) in enumerate(((left, right), (right, left))):
        partner = {p[side]: p[1 - side] for p in pairs}
        taken = set(partner.values())
        changed = set()
        for i, binder in enumerate(mine):
            at = partner.get(i)
            if at is None or (at + 1 < len(theirs) and at + 1 not in taken):
                changed.add(id(binder.stmt))
        found.append(frozenset(changed))
    return tuple(found)


class Aligner:
    """Compares every file that both revisions have."""

    def __init__(self, base, head, late=False):
        self.sides, self.late = (Marks(), Marks()), late
        self.created = ([], [])
        self.hunks = 0
        self.home, self.symbols, self.compared = None, None, set()
        self.running = False  # inside a function, where a definition is an operation
        self.numbers, self.memo, self.bags = {}, {}, {}
        self.revisions = (base, head)
        for path in sorted(set(base.sources) & set(head.sources)):
            sources = (base.sources[path], head.sources[path])
            if sources[0].text != sources[1].text:
                self.path, self.codes = path, tuple(s.codes for s in sources)
                self.namespace(tuple(s.tree for s in sources), "")

    def places(self):
        """Every form of every difference, to tell whether two alignments are the same."""
        return tuple(tuple(op.forms for op in side) for side in self.created)

    # Structure without positions, docstrings and contexts.

    def shape(self, node):
        if isinstance(node, ast.AST):
            known = self.memo.get(id(node))
            if known is not None:
                return known
            parts = [type(node).__name__]
            for field, value in ast.iter_fields(node):
                if field in IGNORED:
                    continue
                if field == "body" and isinstance(node, DOCUMENTED):
                    value = undocumented(value)
                parts.append(self.shape(value))
            result = self.memo[id(node)] = self.number(tuple(parts))
            return result
        if isinstance(node, list):
            return self.number(("[]", *map(self.shape, node)))
        if type(node) is int:
            return self.number(("int", hex(node)))
        return self.number((type(node).__name__, repr(node)))

    def number(self, key):
        return self.numbers.setdefault(key, len(self.numbers))

    def same(self, b, h):
        return self.shape(b) == self.shape(h)

    def bag(self, node):
        found = self.bags.get(id(node))
        if found is None:
            found = self.bags[id(node)] = Counter(
                self.shape(n) for n in ast.walk(node) if not isinstance(n, ast.expr_context)
            )
        return found

    def likeness(self, b, h):
        if type(b) is not type(h):
            return 0.0
        left, right = self.bag(b), self.bag(h)
        return 0.1 + (left & right).total() / max(left.total(), right.total())

    # Recording.

    def fresh(self):
        self.hunks += 1
        return self.hunks

    def add(self, side, table, key, op):
        getattr(self.sides[side], table).setdefault(key, op)
        self.created[side].append(op)

    def forms(self, side, kind, *spans):
        return tuple((kind, self.symbols[side], s) for s in spans)

    def mark(self, side, node, hunk, strict=True, table="start", whole=None):
        forms = self.forms(side, "operation", span(node))
        if whole is not None:
            forms += self.forms(side, "operation", span(whole))
        op = Op(hunk, self.home, forms, strict, node)
        if table == "start":
            self.sides[side].start.setdefault(id(node), []).append(op)
            self.created[side].append(op)
        else:
            self.add(side, table, id(node), op)

    def past(self, side, node, index, hunk, shown=None):
        op = Op(hunk, self.home, self.forms(side, "operation", span(shown or node)), True, node)
        self.add(side, "after", (id(node), index), op)

    def enlarged(self, side, node, hunk, order, extras):
        """One side of an expression in which a part exists in one revision only.

        The whole expression is the change. It is reached once all equal parts are evaluated:
        where the first part behind them starts, or at the end.
        """
        self.mark(side, node, hunk, strict=False)
        extra = {id(part) for part in extras}
        last = max((i for i, part in enumerate(order) if id(part) not in extra), default=-1)
        if last + 1 < len(order):
            self.mark(side, order[last + 1], hunk, whole=node)
        self.mark(side, node, hunk, table="finish")

    def links(self, b, h, rows, start):
        """A chain that can stop early and in which one revision has an additional part.

        `start` stands for the state before the first member of a chain.
        """
        pairs, hunk = self.matched(*rows), self.fresh()
        for side, node in enumerate((b, h)):
            last = max((p[side] for p in pairs), default=start)
            if last is None:
                self.mark(side, node, hunk)
            else:
                self.past(side, node, ("part", last), hunk)

    def differ(self, b, h):
        hunk = self.fresh()
        self.mark(0, b, hunk)
        self.mark(1, h, hunk)

    # Namespaces: definitions correspond by name, other names by what binds them.

    def namespace(self, nodes, qual):
        path = self.path
        home = f"{path}::{qual or '<module>'}"
        symbols = (home, home)
        outer = self.home, self.symbols
        self.home, self.symbols = home, symbols
        bodies = tuple(node.body for node in nodes)
        found = tuple({} for _ in nodes)
        for body, table in zip(bodies, found, strict=True):
            self.binders(body, (), table, None)
        order = self.neighbours(bodies, found)
        for name in sorted(set(found[0]) | set(found[1])):
            left, right = (table.get(name, []) for table in found)
            self.home, self.symbols = home, symbols
            if len(left) == len(right) == 1 and left[0].definition and right[0].definition:
                b, h = left[0].item, right[0].item
                if type(b) is type(h):
                    changed = self.header(b, h, qual, name)
                    if not changed and left[0].guard != right[0].guard:
                        self.rename(name, qual, ((span(b),), (span(h),)), False)
                    self.inside(b, h, qual)
                    continue
            if [(x.text, x.guard) for x in left] == [(x.text, x.guard) for x in right]:
                continue
            if not left or not right:
                self.missing(name, qual, left, right, order)
                continue
            self.rebound(name, qual, left, right)
        self.home, self.symbols = outer

    def inside(self, b, h, qual):
        if isinstance(b, ast.ClassDef):
            self.namespace((b, h), f"{qual}.{b.name}" if qual else b.name)
        else:
            self.function(b, h)

    def binders(self, stmts, guard, table, top):
        """Every binding of a namespace name, with the conditions around it."""

        def bind(name, text, item, definition=False):
            table.setdefault(name, []).append(
                Binder(text, item, guard, top or stmt, stmt, definition)
            )

        for stmt in stmts:
            kind = type(stmt)
            place = top or stmt
            if kind in DEFINITIONS:
                if not _is_stub(stmt):
                    bind(stmt.name, self.shape(stmt), stmt, True)
            elif kind is ast.Import:
                for alias in stmt.names:
                    first = alias.name.split(".")[0]
                    text = ("import", alias.name) if alias.asname else ("import", first)
                    bind(alias.asname or first, text, alias)
            elif kind is ast.ImportFrom:
                for alias in stmt.names:
                    text = ("from", stmt.level, stmt.module, alias.name)
                    name = alias.asname or alias.name
                    bind(f"* {stmt.level} {stmt.module}" if name == "*" else name, text, alias)
            elif kind in (ast.Assign, ast.AugAssign, ast.AnnAssign):
                if kind is ast.AnnAssign and stmt.value is None:
                    continue
                parts = stmt.targets if kind is ast.Assign else [stmt.target]
                if kind is ast.AnnAssign:
                    text = ("assign", *map(self.shape, parts), self.shape(stmt.value))
                else:
                    text = self.shape(stmt)
                for name in _stored(parts):
                    bind(name, text, stmt)
            elif kind in (ast.If, ast.While):
                test = self.shape(stmt.test)
                self.binders(stmt.body, (*guard, (kind.__name__, test)), table, place)
                self.binders(stmt.orelse, (*guard, ("else", test)), table, place)
            elif kind in (ast.For, ast.AsyncFor):
                text = ("for", self.shape(stmt.target), self.shape(stmt.iter))
                for name in _stored([stmt.target]):
                    bind(name, text, stmt)
                self.binders(stmt.body, (*guard, text), table, place)
                self.binders(stmt.orelse, guard, table, place)
            elif kind in (ast.With, ast.AsyncWith):
                text = ("with", *map(self.shape, stmt.items))
                for name in _stored([i.optional_vars for i in stmt.items if i.optional_vars]):
                    bind(name, text, stmt)
                self.binders(stmt.body, (*guard, text), table, place)
            elif kind in (ast.Try, ast.TryStar):
                self.binders(stmt.body, (*guard, ("try",)), table, place)
                for handler in stmt.handlers:
                    text = ("except", self.shape(handler.type) if handler.type else None)
                    self.binders(handler.body, (*guard, text), table, place)
                self.binders(stmt.orelse, (*guard, ("clean",)), table, place)
                self.binders(stmt.finalbody, guard, table, place)
            elif kind is ast.Match:
                for name in _stored([stmt]):
                    bind(name, self.shape(stmt), stmt)
            else:
                for name in _stored([stmt]):
                    bind(name, self.shape(stmt), stmt)

    def neighbours(self, bodies, found):
        """Tokens of both statement lists and their common subsequence, for missing places."""
        tokens = []
        for body in bodies:
            row = []
            for stmt in body:
                name = getattr(stmt, "name", None) if isinstance(stmt, DEFINITIONS) else None
                unique = name and all(len(table.get(name, ())) == 1 for table in found)
                row.append(("def", type(stmt), name) if unique else self.shape(stmt))
            tokens.append(row)
        return bodies, self.matched(*tokens)

    def matched(self, left, right):
        return common(left, right, self.late)

    def rename(self, name, qual, spans, strict=True, binders=(None, None)):
        hunk = self.fresh()
        for side in (0, 1):
            forms = self.forms(side, "binding", *spans[side])
            op = Op(hunk, self.home, forms, strict, None, binders[side])
            self.add(side, "names", (self.path, qual, name), op)

    def header(self, b, h, qual, name):
        """Changed decorators, bases or keywords belong to the name of the definition."""
        fields = ["decorator_list"]
        fields += ["bases", "keywords"] if isinstance(b, ast.ClassDef) else []
        spans = ([], [])
        for field in fields:
            parts = getattr(b, field), getattr(h, field)
            pairs = self.matched(
                [self.shape(x) for x in parts[0]], [self.shape(x) for x in parts[1]]
            )
            for side, items in enumerate(parts):
                kept = {pair[side] for pair in pairs}
                spans[side].extend(
                    span(getattr(x, "value", x) if isinstance(x, ast.keyword) else x)
                    for i, x in enumerate(items)
                    if i not in kept
                )
        if not any(spans):
            return False
        self.rename(name, qual, ((*spans[0], beginning(b)), (*spans[1], beginning(h))))
        return True

    def missing(self, name, qual, left, right, order):
        """Only one revision defines the name."""
        have, lack = (0, 1) if left else (1, 0)
        binders = left or right
        hunk, key = self.fresh(), (self.path, qual, name)
        op = Op(hunk, self.home, self.forms(have, "binding", *(span(x.item) for x in binders)))
        self.add(have, "names", key, op)
        bodies, pairs = order
        places = []
        for binder in binders:
            at = next(i for i, stmt in enumerate(bodies[have]) if stmt is binder.top)
            before = [p[lack] for p in pairs if p[have] < at]
            behind = [p[lack] for p in pairs if p[have] > at]
            low = max(before) + 1 if before else 0
            high = min(behind) if behind else len(bodies[lack])
            places += [boundary(bodies[lack], i) for i in range(high, low - 1, -1)]
            if low:
                places.append(boundary(bodies[lack][:low], low))
        op = Op(hunk, self.home, self.forms(lack, "absent", *dict.fromkeys(places)))
        self.add(lack, "absent", key, op)

    def rebound(self, name, qual, left, right):
        """Both revisions bind the name, but not in the same way."""
        rows = [[(x.text, x.guard) for x in side] for side in (left, right)]
        pairs = self.matched(*rows)
        rest = tuple(
            [x for i, x in enumerate(side) if i not in {p[k] for p in pairs}]
            for k, side in enumerate((left, right))
        )
        spans, strict = ([], []), len(rest[0]) != len(rest[1])
        for b, h in zip(*rest, strict=False):
            kinds = type(b.item) is type(h.item)
            if b.definition and h.definition and kinds:
                # Accessors and overloads share a name. Compare them one by one, but keep the name.
                if self.shape(b.item.decorator_list) == self.shape(h.item.decorator_list):
                    self.inside(b.item, h.item, qual)
                    continue
            strict = True
            seen = tuple(len(made) for made in self.created)
            if kinds and isinstance(b.item, ast.stmt) and not b.definition:
                self.pair(b.item, h.item)
            for side, item in enumerate((b.item, h.item)):
                inner = [f[2] for op in self.created[side][seen[side] :] for f in op.forms]
                spans[side].extend(inner or [span(item) if not kinds else beginning(item)])
        shared = min(map(len, rest))
        for side, items in enumerate(rest):
            spans[side].extend(span(x.item) for x in items[shared:])
            # The other revision binds the name once more. Here the definition itself is equal.
            if not spans[side]:
                spans[side].extend(beginning(x.item) for x in (left, right)[side])
        self.rename(name, qual, spans, strict, later(pairs, left, right))

    # Functions and statement lists.

    def function(self, b, h):
        if (id(b), id(h)) in self.compared:
            return
        self.compared.add((id(b), id(h)))
        outer, running = (self.home, self.symbols), self.running
        self.symbols = tuple(c[id(n)].symbol for c, n in zip(self.codes, (b, h), strict=True))
        self.home, self.running = self.symbols[0], True
        defaults = self.parameters(b, h)
        if isinstance(b, ast.Lambda):
            self.pair(b.body, h.body)
        else:
            unique = tuple(_single(n) for n in (b, h))
            self.block(b.body, h.body, (b, h), unique[0] & unique[1])
        (self.home, self.symbols), self.running = outer, running
        # An enclosing function evaluates the default expressions as part of its own body.
        for left, right in defaults if running else ():
            self.pair(left, right)

    def parameters(self, b, h):
        """A changed default is reached where a call leaves the argument out."""
        tables, changed = [_defaults(n) for n in (b, h)], []
        places = [_parameters(n) for n in (b, h)]
        for name in tables[0].keys() & tables[1].keys():
            left, right = tables[0][name], tables[1][name]
            if (left is None and right is None) or (left and right and self.same(left, right)):
                continue
            hunk = self.fresh()
            for side, (node, default) in enumerate(((b, left), (h, right))):
                known = default is not None
                place = span(default) if known else beginning(places[side][name])
                op = Op(hunk, self.home, self.forms(side, "default", place))
                self.add(side, "defaults", (id(node), name), op)
            if left and right:
                changed.append((left, right))
        return changed

    def block(self, bs, hs, outer, unique=frozenset()):
        """Align two statement lists in order and narrow what differs."""
        lists = bs, hs
        skip = [
            len(x) - len(undocumented(x)) if isinstance(o, DEFINITIONS) else 0
            for x, o in zip(lists, outer, strict=True)
        ]
        rows = [
            [
                ("def", type(s), s.name)
                if isinstance(s, DEFINITIONS) and s.name in unique
                else self.shape(s)
                for s in stmts[start:]
            ]
            for stmts, start in zip(lists, skip, strict=True)
        ]
        anchors = [(i + skip[0], j + skip[1]) for i, j in self.matched(*rows)]
        low = tuple(skip)
        for i, j in [*anchors, (len(bs), len(hs))]:
            if (i, j) != low and (i > low[0] or j > low[1]):
                self.region(lists, (low[0], i), (low[1], j), outer, unique)
            if i < len(bs) and j < len(hs) and isinstance(bs[i], DEFINITIONS):
                if not self.same(bs[i], hs[j]):
                    self.local(bs[i], hs[j], unique)
            low = (i + 1, j + 1)

    def region(self, lists, left, right, outer, unique):
        """A run of statements without an equal partner."""
        bs, hs = lists[0][slice(*left)], lists[1][slice(*right)]
        pairs = self.partners(bs, hs)
        i = j = 0
        for x, y in [*pairs, (len(bs), len(hs))]:
            if x > i and y > j:
                # A replaced run: both sides start it at the same place.
                self.replaced(
                    lists, (left[0] + i, left[0] + x), (right[0] + j, right[0] + y), outer
                )
            elif x > i:
                rows = range(left[0] + i, left[0] + x)
                self.extra(0, lists, rows, right[0] + j, outer, y < len(hs))
            elif y > j:
                rows = range(right[0] + j, right[0] + y)
                self.extra(1, lists, rows, left[0] + i, outer, x < len(bs))
            if x < len(bs) and y < len(hs):
                if (x, y) == (i, j):
                    self.other_partner(lists, (left[0], x, bs), (right[0], y, hs), pairs)
                self.pair(bs[x], hs[y], unique)
            i, j = x + 1, y + 1

    def other_partner(self, lists, left, right, pairs):
        """Two similar statements may also be no pair, when a later one fits as well.

        The later partner turns the first statement of its side into an extra one.
        """
        rows = left, right
        x = left[1]
        after = next((p for p in pairs if p[0] > x), (len(left[2]), len(right[2])))
        for side in (0, 1):
            (_, at, mine), (_, start, theirs) = rows[side], rows[1 - side]
            if not any(self.kin(mine[at], s) for s in theirs[start + 1 : after[1 - side]]):
                continue
            hunk = self.fresh()
            for k in (0, 1):
                first, index, stmts = rows[k]
                forms = self.forms(k, "operation", span(stmts[index]))
                forms += self.forms(k, "gap", boundary(lists[k], first + index))
                op = Op(hunk, self.home, forms, False, stmts[index])
                op.optional = True
                self.sides[k].start.setdefault(id(stmts[index]), []).append(op)
                self.created[k].append(op)

    def kin(self, b, h):
        """Whether two statements can be versions of each other: equal target, test or call."""
        if type(b) is not type(h):
            return False
        name = HEADS.get(type(b))
        if name is None:
            return self.likeness(b, h) >= 0.5
        heads = [getattr(s, name) for s in (b, h)]
        if name == "value" and all(isinstance(x, ast.Call) for x in heads):
            heads = [x.func for x in heads]
        return self.same(*heads) if type(heads[0]) is type(heads[1]) else False

    def partners(self, bs, hs):
        """The most similar order-preserving pairing of statements of one kind."""
        if len(bs) == len(hs) and all(type(b) is type(h) for b, h in zip(bs, hs, strict=True)):
            return [(i, i) for i in range(len(bs))]
        if len(bs) * len(hs) > 10_000:
            return []
        table = [[0.0] * (len(hs) + 1) for _ in range(len(bs) + 1)]
        for i in range(len(bs) - 1, -1, -1):
            for j in range(len(hs) - 1, -1, -1):
                like = self.likeness(bs[i], hs[j])
                table[i][j] = max(
                    table[i + 1][j], table[i][j + 1], like + table[i + 1][j + 1] if like else 0.0
                )
        pairs, i, j = [], 0, 0
        while i < len(bs) and j < len(hs):
            like = self.likeness(bs[i], hs[j])
            if like and table[i][j] == like + table[i + 1][j + 1]:
                pairs.append((i, j))
                i, j = i + 1, j + 1
            elif table[i][j] == table[i + 1][j]:
                i += 1
            else:
                j += 1
        return pairs

    def replaced(self, lists, left, right, outer):
        hunk = self.fresh()
        for side, (low, high) in enumerate((left, right)):
            first = lists[side][low]
            for stmt in lists[side][low:high]:
                forms = self.forms(side, "operation", span(stmt))
                if stmt is first:
                    forms += self.forms(side, "gap", boundary(lists[side], low))
                op = Op(hunk, self.home, forms, True, stmt)
                self.sides[side].start.setdefault(id(stmt), []).append(op)
                self.created[side].append(op)

    def extra(self, side, lists, indexes, at, outer, unequal):
        """Statements of one side and the place where the other side lacks them.

        When the statement behind that place differs as well, both can be called replaced.
        """
        hunk, other = self.fresh(), 1 - side
        for index in indexes:
            stmt = lists[side][index]
            forms = self.forms(side, "operation", span(stmt))
            if unequal and index == indexes[0]:
                forms += self.forms(side, "gap", boundary(lists[side], index))
            op = Op(hunk, self.home, forms, True, stmt)
            self.sides[side].start.setdefault(id(stmt), []).append(op)
            self.created[side].append(op)
        place = boundary(lists[other], at, outer[other])
        forms = self.forms(other, "gap", place)
        if unequal:
            forms += self.forms(other, "operation", span(lists[other][at]))
        if not lists[other]:
            forms += self.forms(other, "gap", boundary([outer[other]], 0))
        table = self.sides[other].gaps.setdefault(id(lists[other]), {})
        op = Op(hunk, self.home, forms)
        table.setdefault(at, op)
        self.created[other].append(op)

    def local(self, b, h, unique):
        """A definition statement inside a function. Its header runs with the function."""
        if type(b) is not type(h) or b.name != h.name:
            self.differ(b, h)
            return
        self.children(b, h, b.decorator_list, h.decorator_list)
        if isinstance(b, ast.ClassDef):
            self.arguments(b, h, b.bases, h.bases)
            self.namespace((b, h), self.codes[0][id(b)].qual)
            self.block(b.body, h.body, (b, h), _names(b) & _names(h))
        else:
            self.function(b, h)

    # Smaller operands. Statements and expressions share these rules.

    def pair(self, b, h, unique=frozenset()):
        if self.same(b, h):
            return
        if type(b) is not type(h):
            self.differ(b, h)
        elif isinstance(b, DEFINITIONS):
            self.local(b, h, unique)
        else:
            getattr(self, f"on_{type(b).__name__}", self.generic)(b, h)

    def generic(self, b, h):
        """Equal operands with a different operator, name or constant, or different operands."""
        own, nodes = [], []
        for field in b._fields:
            if field in IGNORED or field == "annotation":
                continue
            x, y = getattr(b, field), getattr(h, field)
            if any(isinstance(v, ast.AST | list) for v in (x, y)):
                operator = isinstance(x, ast.operator | ast.unaryop | ast.boolop)
                (own if operator else nodes).append((x, y))
            else:
                own.append((x, y))
        differs = any(not self.same(x, y) for x, y in own)
        if not nodes:
            self.differ(b, h)
            return
        for x, y in nodes:
            if isinstance(x, list) and isinstance(y, list):
                self.children(b, h, x, y)
            elif x is None or y is None:
                self.optional(b, h, x, y)
            else:
                self.pair(x, y)
        if differs:
            hunk = self.fresh()
            for side, node in enumerate((b, h)):
                self.mark(side, node, hunk, table="finish")

    def optional(self, b, h, x, y):
        """An operand that only one side has."""
        if x is None and y is None:
            return
        hunk = self.fresh()
        for side, (node, part) in enumerate(((b, x), (h, y))):
            order = [n for n in ast.iter_child_nodes(node) if isinstance(n, ast.expr)]
            self.enlarged(side, node, hunk, order, [] if part is None else [part])

    def partnered(self, xs, ys):
        """Pair operands of two lists by equal shape, and between those by similarity."""
        matched = self.matched([self.shape(x) for x in xs], [self.shape(y) for y in ys])
        pairs, low = [], (0, 0)
        for i, j in [*matched, (len(xs), len(ys))]:
            inner = self.partners(xs[low[0] : i], ys[low[1] : j])
            pairs += [(low[0] + p, low[1] + q) for p, q in inner]
            pairs.append((i, j))
            low = (i + 1, j + 1)
        pairs.pop()
        return pairs

    def children(self, b, h, xs, ys):
        """Pair two operand lists. An unpaired operand belongs to the enclosing node."""
        if len(xs) == len(ys):
            for x, y in zip(xs, ys, strict=True):
                self.pair(x, y)
            return
        pairs, hunk = self.partnered(xs, ys), self.fresh()
        for side, (node, items) in enumerate(((b, xs), (h, ys))):
            taken = {p[side] for p in pairs}
            extras = [n for i, n in enumerate(items) if i not in taken]
            self.enlarged(side, node, hunk, items, extras)
        for i, j in pairs:
            self.pair(xs[i], ys[j])

    def arguments(self, b, h, xs, ys):
        """Arguments pair by position and by keyword.

        An operand that only changes its keyword or its place in the list is an equal operand.
        """
        names = [[k.arg for k in n.keywords] for n in (b, h)]
        given = [[k.value for k in n.keywords] for n in (b, h)]
        if len(xs) == len(ys):
            pairs = list(zip(xs, ys, strict=True))
        else:
            pairs = [(xs[i], ys[j]) for i, j in self.partnered(xs, ys)]
        if names[0] == names[1]:
            pairs += zip(*given, strict=True)
        else:
            pairs += [
                (given[0][i], given[1][names[1].index(name)])
                for i, name in enumerate(names[0])
                if name is not None and name in names[1]
            ]
        if len(xs) != len(ys) or names[0] != names[1]:
            rest = []
            for side, items in enumerate((xs, ys)):
                taken = {id(p[side]) for p in pairs}
                rest.append([x for x in (*items, *given[side]) if id(x) not in taken])
            moved = self.matched(*([self.shape(x) for x in part] for part in rest))
            hunk = self.fresh()
            for side, (node, items) in enumerate(((b, xs), (h, ys))):
                kept = {p[side] for p in moved}
                extras = [x for i, x in enumerate(rest[side]) if i not in kept]
                self.enlarged(side, node, hunk, [*items, *given[side]], extras)
        for x, y in pairs:
            self.pair(x, y)

    def on_Name(self, b, h):
        self.differ(b, h)

    on_Constant = on_Import = on_ImportFrom = on_Global = on_Nonlocal = on_Name

    def on_Call(self, b, h):
        self.pair(b.func, h.func)
        self.arguments(b, h, b.args, h.args)

    def on_Lambda(self, b, h):
        if [a.arg for a in ast.walk(b.args) if isinstance(a, ast.arg)] != [
            a.arg for a in ast.walk(h.args) if isinstance(a, ast.arg)
        ] or len(b.args.defaults) != len(h.args.defaults):
            self.differ(b, h)
        else:
            self.function(b, h)

    def on_BoolOp(self, b, h):
        if type(b.op) is not type(h.op):
            hunk = self.fresh()
            for side, node in enumerate((b, h)):
                self.mark(side, node, hunk, strict=False)
                self.past(side, node, "operator", hunk)
            self.pair(b.values[0], h.values[0])
            return
        if len(b.values) == len(h.values):
            for x, y in zip(b.values, h.values, strict=True):
                self.pair(x, y)
        else:
            self.links(b, h, [[self.shape(x) for x in n.values] for n in (b, h)], None)

    def sequence(self, b, h, xs, ys, start=lambda x: x, shown=(None, None)):
        """Lists whose evaluation can stop between members."""
        if len(xs) == len(ys):
            for x, y in zip(xs, ys, strict=True):
                self.pair(x, y)
            return
        pairs = self.matched([self.shape(x) for x in xs], [self.shape(y) for y in ys])
        hunk = self.fresh()
        for side, node in enumerate((b, h)):
            if isinstance(shown[side] or node, ast.expr):
                self.mark(side, shown[side] or node, hunk, strict=False)
        low = (0, 0)
        for i, j in [*pairs, (len(xs), len(ys))]:
            for side, (node, items, at, end) in enumerate(((b, xs, low[0], i), (h, ys, low[1], j))):
                for item in items[at:end]:
                    self.mark(side, start(item), hunk)
                if at == end and (low[0] < i or low[1] < j):
                    self.past(side, node, at, hunk, shown[side])
            low = (i + 1, j + 1)

    def on_Compare(self, b, h):
        self.pair(b.left, h.left)
        if len(b.ops) != len(h.ops):
            links = [list(zip(n.ops, n.comparators, strict=True)) for n in (b, h)]
            rows = [[(type(op).__name__, self.shape(x)) for op, x in row] for row in links]
            self.links(b, h, rows, -1)
            return
        for i, (x, y) in enumerate(zip(b.comparators, h.comparators, strict=True)):
            self.pair(x, y)
            if type(b.ops[i]) is not type(h.ops[i]):
                hunk = self.fresh()
                self.past(0, b, i, hunk)
                self.past(1, h, i, hunk)

    def on_Dict(self, b, h):
        rows = [
            [(self.shape(k), self.shape(v)) for k, v in zip(n.keys, n.values, strict=True)]
            for n in (b, h)
        ]
        keys = [[row[0] for row in side] for side in rows]
        if keys[0] == keys[1]:
            for x, y in zip(b.values, h.values, strict=True):
                self.pair(x, y)
            return
        pairs = self.matched(*keys)
        hunk = self.fresh()
        for side, node in enumerate((b, h)):
            taken = {p[side] for p in pairs}
            order, extras = [], []
            for i, item in enumerate(zip(node.keys, node.values, strict=True)):
                parts = [part for part in item if part is not None]
                order += parts
                extras += [] if i in taken else parts
            self.enlarged(side, node, hunk, order, extras)
        for i, j in pairs:
            self.pair(b.values[i], h.values[j])

    def comprehension(self, b, h):
        if len(b.generators) != len(h.generators):
            self.differ(b, h)
            return
        for x, y in zip(b.generators, h.generators, strict=True):
            self.pair(x.target, y.target)
            self.pair(x.iter, y.iter)
            self.sequence(x, y, x.ifs, y.ifs, shown=(b, h))
        for field in ("key", "value") if isinstance(b, ast.DictComp) else ("elt",):
            self.pair(getattr(b, field), getattr(h, field))

    on_ListComp = on_SetComp = on_DictComp = on_GeneratorExp = comprehension

    def on_Tuple(self, b, h):
        if isinstance(b.ctx, ast.Load):
            self.children(b, h, b.elts, h.elts)
        else:
            self.differ(b, h)

    on_List = on_Tuple

    def on_If(self, b, h):
        self.pair(b.test, h.test)
        self.block(b.body, h.body, (b, h))
        self.block(b.orelse, h.orelse, (b, h))

    on_While = on_If

    def on_For(self, b, h):
        self.pair(b.target, h.target)
        self.pair(b.iter, h.iter)
        self.block(b.body, h.body, (b, h))
        self.block(b.orelse, h.orelse, (b, h))

    on_AsyncFor = on_For

    def on_With(self, b, h):
        if len(b.items) != len(h.items):
            hunk = self.fresh()
            pairs = self.matched([self.shape(x) for x in b.items], [self.shape(x) for x in h.items])
            for side, node in enumerate((b, h)):
                taken = {p[side] for p in pairs}
                order = [item.context_expr for item in node.items]
                extras = [x for i, x in enumerate(order) if i not in taken]
                self.enlarged(side, node, hunk, order, extras)
        else:
            for x, y in zip(b.items, h.items, strict=True):
                self.pair(x.context_expr, y.context_expr)
                if x.optional_vars and y.optional_vars:
                    self.pair(x.optional_vars, y.optional_vars)
                elif x.optional_vars or y.optional_vars:
                    hunk = self.fresh()
                    for side, node in enumerate((b, h)):
                        self.mark(side, node, hunk, strict=False)
                        self.mark(side, node, hunk, table="finish")
        self.block(b.body, h.body, (b, h))

    on_AsyncWith = on_With

    def on_Try(self, b, h):
        self.block(b.body, h.body, (b, h))
        rows = [[self.shape(x.type) if x.type else None for x in n.handlers] for n in (b, h)]
        pairs = self.matched(*rows)
        if len(b.handlers) == len(h.handlers) and len(pairs) < len(rows[0]):
            pairs = [(i, i) for i in range(len(rows[0]))]
        low = (0, 0)
        for i, j in [*pairs, (len(rows[0]), len(rows[1]))]:
            if low[0] < i or low[1] < j:
                hunk = self.fresh()
                for side, (node, at, end) in enumerate(((b, low[0], i), (h, low[1], j))):
                    for item in node.handlers[at:end]:
                        self.mark(side, item, hunk)
                    if at == end:
                        self.past(side, node, at, hunk)
            if i < len(rows[0]) and j < len(rows[1]):
                x, y = b.handlers[i], h.handlers[j]
                if x.type and y.type:
                    self.pair(x.type, y.type)
                if bool(x.type) != bool(y.type) or x.name != y.name:
                    self.differ(x, y)
                self.block(x.body, y.body, (x, y))
            low = (i + 1, j + 1)
        self.block(b.orelse, h.orelse, (b, h))
        self.block(b.finalbody, h.finalbody, (b, h))

    on_TryStar = on_Try

    def on_Match(self, b, h):
        self.pair(b.subject, h.subject)
        if len(b.cases) != len(h.cases):
            self.sequence(b, h, b.cases, h.cases, lambda case: case.pattern)
            return
        for x, y in zip(b.cases, h.cases, strict=True):
            if not self.same(x.pattern, y.pattern):
                self.differ(x.pattern, y.pattern)
            if x.guard and y.guard:
                self.pair(x.guard, y.guard)
            elif x.guard or y.guard:
                hunk = self.fresh()
                for side, case in enumerate((x, y)):
                    if case.guard:
                        self.mark(side, case.guard, hunk)
                    else:
                        self.past(side, case.pattern, 0, hunk)
            self.block(x.body, y.body, (x.pattern, y.pattern))


def _is_stub(node):
    """Whether typing.overload discards the definition."""
    return any(
        (getattr(d, "id", None) or getattr(d, "attr", None)) == "overload"
        for d in node.decorator_list
    )


def _stored(nodes):
    """Names that these nodes bind in their own scope, in order and without repeats."""
    found, stack = [], [*reversed(nodes)]
    while stack:
        node = stack.pop()
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store | ast.Del):
            found.append(node.id)
        elif isinstance(node, ast.MatchAs | ast.MatchStar) and node.name:
            found.append(node.name)
        if isinstance(node, (*SCOPES, *COMPREHENSIONS)):
            found += [n.target.id for n in ast.walk(node) if isinstance(n, ast.NamedExpr)]
            continue
        stack.extend(reversed(list(ast.iter_child_nodes(node))))
    return list(dict.fromkeys(found))


def _single(function):
    """Definitions inside a function whose names are bound once in it."""
    bound, nested, stack = Counter(), set(), list(function.body)
    while stack:
        node = stack.pop()
        if isinstance(node, DEFINITIONS):
            bound[node.name] += 1
            nested.add(node.name)
            continue
        if isinstance(node, ast.Lambda):
            continue
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            bound[node.id] += 1
        elif isinstance(node, ast.alias):
            bound[node.asname or node.name.split(".")[0]] += 1
        stack.extend(ast.iter_child_nodes(node))
    a = function.args
    bound.update(x.arg for x in (*a.posonlyargs, *a.args, *a.kwonlyargs, a.vararg, a.kwarg) if x)
    return frozenset(name for name in nested if bound[name] == 1)


def _names(node):
    counts = Counter(s.name for s in node.body if isinstance(s, DEFINITIONS))
    return frozenset(name for name, count in counts.items() if count == 1)


def _parameters(node):
    a = node.args
    return {arg.arg: arg for arg in (*a.posonlyargs, *a.args, *a.kwonlyargs)}


def _defaults(node):
    """Each parameter with its default expression, or None without one."""
    a = node.args
    plain = [*a.posonlyargs, *a.args]
    values = [None] * (len(plain) - len(a.defaults)) + list(a.defaults)
    table = {arg.arg: value for arg, value in zip(plain, values, strict=True)}
    table.update((arg.arg, value) for arg, value in zip(a.kwonlyargs, a.kw_defaults, strict=True))
    return table

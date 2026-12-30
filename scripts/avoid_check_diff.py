"""Align two revisions of the captured trees and mark every place where they differ."""

import ast
import warnings
from dataclasses import dataclass, field, replace

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
DEFINITIONS = (*FUNCTIONS, ast.ClassDef)
COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
IMPORTS = (ast.Import, ast.ImportFrom)
BLOCKS = ("body", "handlers", "orelse", "finalbody", "cases")
SILENT = {"kind", "type_comment", "ctx", "type_ignores"}


@dataclass(frozen=True)
class Mark:
    kind: str
    path: str
    symbol: str
    span: tuple
    extra: tuple = ()  # statements that only the other revision has here
    moved: bool = False  # only the position differs, another alignment may keep it

    def text(self):
        line, column = self.span[:2]
        return f"{self.kind} at {self.symbol} {line}:{column}"


@dataclass
class Side:
    """Everything of one revision that differs from the other one, keyed by syntax node."""

    before: dict = field(default_factory=dict)  # starts to evaluate
    after: dict = field(default_factory=dict)  # its operands are done
    ended: dict = field(default_factory=dict)  # the last common operand of an expression is done
    gaps: dict = field(default_factory=dict)  # control arrives in front of this statement
    ends: dict = field(default_factory=dict)  # control arrives at the end of (owner, field)
    names: dict = field(default_factory=dict)  # (module or class node, name)
    calls: dict = field(default_factory=dict)  # the parameters of this function differ
    defaults: dict = field(default_factory=dict)  # (function node, parameter)
    notes: dict = field(default_factory=dict)  # annotations of this function or class differ
    docs: set = field(default_factory=set)  # docstring differs
    files: set = field(default_factory=set)  # paths that only this revision has
    moved: set = field(default_factory=set)  # imports that stand at another place


def span(node):
    if isinstance(node, ast.match_case):
        return (*span(node.pattern)[:2], *span(node.body[-1])[2:])
    return (node.lineno, node.col_offset, node.end_lineno, node.end_col_offset)


def documented(body):
    first = body[0] if body else None
    return (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    )


def statements(owner, name="body"):
    """Statements of one block without the docstring."""
    body = getattr(owner, name)
    if name == "body" and isinstance(owner, (ast.Module, *DEFINITIONS)) and documented(body):
        return body[1:]
    return body


def shape(node, memo):
    """Canonical text of a node without positions and docstrings."""
    if isinstance(node, ast.AST):
        known = memo.get(node)
        if known is None:
            parts = [type(node).__name__]
            for name, value in ast.iter_fields(node):
                if name in SILENT:
                    continue
                if name == "body" and isinstance(value, list):
                    value = statements(node)
                parts.append(shape(value, memo))
            known = memo[node] = "(" + " ".join(parts) + ")"
        return known
    if isinstance(node, list):
        return "[" + " ".join(shape(n, memo) for n in node) + "]"
    return f"{type(node).__name__}:{node!r}"


def common(left, right):
    """Longest common subsequence as index pairs, preferring early matches."""
    start = 0
    while start < min(len(left), len(right)) and left[start] == right[start]:
        start += 1
    i, j = len(left), len(right)
    tail = []
    while i > start and j > start and left[i - 1] == right[j - 1]:
        i, j = i - 1, j - 1
        tail.append((i, j))
    a, b = left[start:i], right[start:j]
    table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for m in range(len(a) - 1, -1, -1):
        for n in range(len(b) - 1, -1, -1):
            table[m][n] = (
                table[m + 1][n + 1] + 1 if a[m] == b[n] else max(table[m + 1][n], table[m][n + 1])
            )
    middle, m, n = [], 0, 0
    while m < len(a) and n < len(b):
        if a[m] == b[n]:
            middle.append((start + m, start + n))
            m, n = m + 1, n + 1
        elif table[m + 1][n] >= table[m][n + 1]:
            m += 1
        else:
            n += 1
    return [(k, k) for k in range(start)] + middle + tail[::-1]


def tokens(node):
    found = {}
    for n in ast.walk(node):
        for key in ("id", "attr", "arg", "name", "value"):
            v = getattr(n, key, None)
            if isinstance(v, (str, int, float, bytes)):
                found[v] = found.get(v, 0) + 1
    return found


def imports(statement):
    """What an import statement binds, or None for other statements and star imports."""
    if isinstance(statement, ast.Import):
        return {(a.name, a.asname) for a in statement.names}
    if isinstance(statement, ast.ImportFrom) and statement.names[0].name != "*":
        return {(statement.level, statement.module, a.name, a.asname) for a in statement.names}
    return None


def stubs(body):
    """Signatures for a type checker. The definition that follows replaces them."""
    found, later = set(), set()
    for s in reversed(body):
        if isinstance(s, FUNCTIONS):
            names = [getattr(d, "id", getattr(d, "attr", "")) for d in s.decorator_list]
            if "overload" in names and s.name in later:
                found.add(s)
            later.add(s.name)
    return found


def alike(a, b):
    """How much two statements of one kind share, between zero and one."""
    if type(a) is not type(b):
        return 0
    if isinstance(a, DEFINITIONS):
        return 1 if a.name == b.name else 0
    x, y = tokens(a), tokens(b)
    total = sum(x.values()) + sum(y.values())
    shared = sum(min(n, y.get(k, 0)) for k, n in x.items())
    return 2 * shared / total if total else 1


def targets(node):
    """Names that an assignment target or a pattern binds."""
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            yield n.id
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            yield n.name
        elif isinstance(n, ast.MatchMapping) and n.rest:
            yield n.rest


def parameters(args):
    """Names by kind, then the default and annotation nodes by parameter name."""
    plain = [*args.posonlyargs, *args.args]
    names = (
        tuple(a.arg for a in args.posonlyargs),
        tuple(a.arg for a in args.args),
        args.vararg.arg if args.vararg else None,
        tuple(a.arg for a in args.kwonlyargs),
        args.kwarg.arg if args.kwarg else None,
    )
    cut = len(plain) - len(args.defaults)
    defaults = {a.arg: d for a, d in zip(plain[cut:], args.defaults, strict=True)}
    defaults |= {
        a.arg: d for a, d in zip(args.kwonlyargs, args.kw_defaults, strict=True) if d is not None
    }
    every = [*plain, args.vararg, *args.kwonlyargs, args.kwarg]
    notes = {a.arg: a.annotation for a in every if a is not None and a.annotation is not None}
    return names, defaults, notes


class Aligner:
    """Walk two corresponding trees and record marks for both sides."""

    def __init__(self, path, memo, sides):
        self.path, self.memo, self.sides = path, memo, sides
        self.scope = []  # (qualified name, is a function)
        self.space = None  # both nodes of the module or class whose body is compared

    def shape(self, node):
        return shape(node, self.memo)

    def mark(self, kind, where, extra=()):
        name, code = self.scope[-1] if self.scope else ("", False)
        symbol = f"{self.path}::{name if code else '<module>'}"
        return Mark(kind, self.path, symbol, where, tuple(extra))

    def differ(self, a, b, table="before"):
        for side, node in zip(self.sides, (a, b), strict=True):
            getattr(side, table).setdefault(node, self.mark("operation", span(node)))
        return True

    def enter(self, name, code):
        outer = self.scope[-1][0] + "." if self.scope else ""
        self.scope.append((outer + name, code))

    # Namespaces -----------------------------------------------------------------------------

    def events(self, body, stable, context=""):
        """Yield every binding of a namespace body with a text that identifies its definition."""
        unused = stubs(body)
        for s in body:
            if s in unused:
                continue
            if isinstance(s, DEFINITIONS):
                head = [type(s).__name__, self.shape(s.decorator_list), self.shape(s.type_params)]
                if isinstance(s, ast.ClassDef):
                    head += [self.shape(s.bases), self.shape(s.keywords)]
                if stable is not None and own_name(s) not in stable:
                    head.append(self.shape(s))
                yield own_name(s), context + " ".join(head)
            elif isinstance(s, ast.Import):
                for a in s.names:
                    yield a.asname or a.name.split(".")[0], f"{context}import {a.name} {a.asname}"
            elif isinstance(s, ast.ImportFrom):
                for a in s.names:
                    text = f"{context}from {s.level} {s.module} {a.name}"
                    yield (a.asname or a.name), text
            elif isinstance(s, ast.If):
                yield from ((n, context + self.shape(s)) for n in targets(s.test))
                test = context + "if " + self.shape(s.test)
                yield from self.events(s.body, stable, test + "+")
                yield from self.events(s.orelse, stable, test + "-")
            elif isinstance(s, (ast.Try, ast.TryStar)):
                inner = context + "try " + self.shape(s.body)
                yield from self.events(s.body, stable, inner)
                for h in s.handlers:
                    caught = inner + self.shape(h.type)
                    if h.name:
                        yield h.name, caught
                    yield from self.events(h.body, stable, caught)
                yield from self.events(s.orelse, stable, inner + "else")
                yield from self.events(s.finalbody, stable, inner + "finally")
            elif isinstance(s, (ast.With, ast.AsyncWith)):
                items = context + "with " + self.shape(s.items)
                for item in s.items:
                    yield from ((n, items) for n in targets(item))
                yield from self.events(s.body, stable, items)
            elif isinstance(s, (ast.For, ast.AsyncFor, ast.While, ast.Match)):
                whole = context + self.shape(s)
                yield from ((n, whole) for n in dict.fromkeys(self.anywhere(s)))
            else:
                yield from ((n, context + self.shape(s)) for n in dict.fromkeys(targets(s)))

    def anywhere(self, loop):
        yield from targets(loop)
        for n in ast.walk(loop):
            if isinstance(n, DEFINITIONS):
                yield own_name(n)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                yield from (a.asname or a.name.split(".")[0] for a in n.names)

    def bindings(self, body, stable):
        found = {}
        for name, text in self.events(body, stable):
            found.setdefault(name, []).append(text)
        return found

    def namespace(self, a, b):
        """Align the body of two modules or of two classes."""
        bodies = [statements(n) for n in (a, b)]
        heads = [self.bindings(body, None) for body in bodies]
        own = [{}, {}]
        for table, body in zip(own, bodies, strict=True):
            unused = stubs(body)
            for s in body:
                if isinstance(s, DEFINITIONS) and s not in unused:
                    table.setdefault(own_name(s), []).append(s)
        # Corresponding definitions have equal headers in order, or a single binding of one kind.
        stable, pairs = set(), {}
        for name in heads[0].keys() & heads[1].keys():
            one, two = own[0].get(name, []), own[1].get(name, [])
            counts = {len(one), len(two), len(heads[0][name]), len(heads[1][name])}
            if len(counts) == 1 and (heads[0][name] == heads[1][name] or counts == {1}):
                if all(type(x) is type(y) for x, y in zip(one, two, strict=True)):
                    stable.add(name)
                    pairs.update(zip(one, two, strict=True))
            elif len(heads[0][name]) == len(heads[1][name]) == 1:
                stable.add(name)
        left, right = (self.bindings(body, stable) for body in bodies)
        changed = {n for n in left.keys() | right.keys() if left.get(n) != right.get(n)}
        if ("__eq__" in left) != ("__eq__" in right):
            changed |= {"__hash__"} - left.keys() - right.keys()
        for side, node, found in ((self.sides[0], a, left), (self.sides[1], b, right)):
            for name in sorted(changed):
                kind = "binding" if name in found else "absent"
                where = span(node) if isinstance(node, ast.ClassDef) else (1, 0, 1, 0)
                side.names[node, name] = self.mark(kind, where)
        outer, self.space = self.space, (a, b)
        for x, y in pairs.items():
            self.definition(x, y)
        self.sequence((a, "body"), (b, "body"), pairs)
        self.space = outer

    # Statement lists ------------------------------------------------------------------------

    def sequence(self, one, two, known=None):
        """Align two statement lists in order. `known` holds definitions paired by name."""
        lists = [statements(*one), statements(*two)]
        partner = dict(known or {})
        reverse = {y: x for x, y in partner.items()}
        # An import without a name of its own is no change, wherever it stands in the block.
        bound = [{s: imports(s) for s in body} for body in lists]
        every = [set().union(*(k for k in table.values() if k)) for table in bound]
        same = [{s for s, k in bound[i].items() if k and k <= every[1 - i]} for i in (0, 1)]
        for side, mine, theirs, kept in zip(self.sides, lists, lists[::-1], same, strict=True):
            side.moved |= self.crossing(mine, theirs, kept)
        rest = [
            [s for s in lists[0] if s not in partner and s not in same[0]],
            [s for s in lists[1] if s not in reverse and s not in same[1]],
        ]
        shapes = [[self.shape(s) for s in body] for body in rest]
        i = j = 0
        for m, n in [*common(*shapes), (len(rest[0]), len(rest[1]))]:
            for x, y in self.similar(rest[0][i:m], rest[1][j:n]):
                partner[x], reverse[y] = y, x
            if m < len(rest[0]):
                partner[rest[0][m]], reverse[rest[1][n]] = rest[1][n], rest[0][m]
            i, j = m + 1, n + 1
        for s in rest[0]:
            if s in partner:
                self.pair(s, partner[s])
        order = [{s: k for k, s in enumerate(body)} for body in lists]
        theirs = [[s for s in body if s not in same[i]] for i, body in enumerate(lists)]
        self.missing(self.sides[0], one, lists[0], order[0], theirs[1], reverse)
        self.missing(self.sides[1], two, lists[1], order[1], theirs[0], partner)
        for side, body, table in (
            (self.sides[0], theirs[0], partner),
            (self.sides[1], theirs[1], reverse),
        ):
            for s in body:
                if s not in table:
                    self.lone(side, s)

    def lone(self, side, statement):
        """A statement that only one revision has, together with every function in it."""
        mark = self.mark("operation", span(statement))
        side.before.setdefault(statement, mark)
        for n in ast.walk(statement):
            if isinstance(n, (*FUNCTIONS, ast.Lambda)):
                side.calls.setdefault(n, mark)
        if self.space is not None and not isinstance(statement, (*DEFINITIONS, *IMPORTS)):
            # The binding looks the same in both revisions, but it happens at another time.
            late = replace(mark, kind="binding", moved=True)
            for name in dict.fromkeys(self.anywhere(statement)):
                for other, node in zip(self.sides, self.space, strict=True):
                    other.names.setdefault((node, name), late)

    def missing(self, side, place, mine, order, theirs, table):
        """Mark the positions of `mine` where `theirs` has statements without a partner."""
        at = 0
        gaps = {}
        for s in theirs:
            if s in table:
                at = order[table[s]] + 1
            else:
                gaps.setdefault(at, []).append(s)
        owner, name = place
        for index, extra in gaps.items():
            if index < len(mine):
                s = mine[index]
                where = span(s)[:2] * 2
                side.gaps[s] = self.mark("gap", where, extra)
            else:
                last = (getattr(owner, name) or [owner])[-1]
                end = (1, 0, 1, 0)
                if hasattr(last, "end_lineno") or isinstance(last, ast.match_case):
                    end = span(last)[2:] * 2
                side.ends[owner, name] = self.mark("gap", end, extra)

    def similar(self, left, right):
        """Pair the statements between two exact matches when they look like one edit."""
        if len(left) == len(right) == 1:
            named = isinstance(left[0], DEFINITIONS) and not alike(left[0], right[0])
            same = type(left[0]) is type(right[0]) and not named
            return [(left[0], right[0])] if same else []
        if not left or not right or len(left) * len(right) > 4_000:
            return []
        score = [[alike(x, y) for y in right] for x in left]
        best = [[0.0] * (len(right) + 1) for _ in range(len(left) + 1)]
        for i in range(len(left) - 1, -1, -1):
            for j in range(len(right) - 1, -1, -1):
                skip = max(best[i + 1][j], best[i][j + 1])
                take = best[i + 1][j + 1] + score[i][j] if score[i][j] >= 0.4 else 0
                best[i][j] = max(skip, take)
        found, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            if score[i][j] >= 0.4 and best[i][j] == best[i + 1][j + 1] + score[i][j]:
                found.append((left[i], right[j]))
                i, j = i + 1, j + 1
            elif best[i][j] == best[i + 1][j]:
                i += 1
            else:
                j += 1
        return found

    # Pairs ----------------------------------------------------------------------------------

    def definition(self, a, b):
        if self.shape(a.decorator_list) != self.shape(b.decorator_list):
            self.elements(a, b, a.decorator_list, b.decorator_list)
        if self.shape(a.type_params) != self.shape(b.type_params):
            self.differ(a, b)
        if ast.get_docstring(a, False) != ast.get_docstring(b, False):
            for side, node in zip(self.sides, (a, b), strict=True):
                side.docs.add(node)
        if isinstance(a, ast.ClassDef):
            for x, y in ((a.bases, b.bases), (a.keywords, b.keywords)):
                if self.shape(x) != self.shape(y):
                    self.elements(a, b, x, y)
            self.enter(a.name, False)
            self.namespace(a, b)
        else:
            self.signature(a, b)
            self.enter(a.name, True)
            outer, self.space = self.space, None
            self.sequence((a, "body"), (b, "body"))
            self.space = outer
        self.scope.pop()

    def signature(self, a, b):
        first, second = parameters(a.args), parameters(b.args)
        for side, node in zip(self.sides, (a, b), strict=True):
            if first[0] != second[0]:
                side.calls.setdefault(node, self.mark("default", span(node)))
        for name in sorted(first[1].keys() | second[1].keys()):
            x, y = first[1].get(name), second[1].get(name)
            if self.shape(x) != self.shape(y):
                for side, node in zip(self.sides, (a, b), strict=True):
                    side.defaults[node, name] = self.mark("default", span(node))
                self.optional(x, y)
        notes = [{**p[2], "return": n.returns} for p, n in ((first, a), (second, b))]
        for name in sorted(notes[0].keys() | notes[1].keys()):
            x, y = notes[0].get(name), notes[1].get(name)
            if self.shape(x) != self.shape(y):
                for side, node in zip(self.sides, (a, b), strict=True):
                    side.notes[node] = self.mark("operation", span(node))
                self.optional(x, y)

    def optional(self, x, y):
        """Two operands of a definition, of which one may be missing."""
        if x is not None and y is not None:
            self.pair(x, y)
            return
        for side, node in ((self.sides[0], x), (self.sides[1], y)):
            if node is not None:
                side.before.setdefault(node, self.mark("operation", span(node)))

    def elements(self, a, b, left, right):
        """Operand lists. Without a common length the whole node differs."""
        if len(left) != len(right):
            return self.differ(a, b)
        for x, y in zip(left, right, strict=True):
            if self.shape(x) != self.shape(y) and not self.pair(x, y):
                self.differ(a, b)
        return True

    def pair(self, a, b):
        """Narrow two differing nodes to the smallest differing operands.

        False means that the nodes have no position of their own and the parent differs."""
        if self.shape(a) == self.shape(b):
            self.strings(a, b)
            return True
        placed = hasattr(a, "lineno") and hasattr(b, "lineno")
        if type(a) is not type(b):
            return placed and self.differ(a, b)
        if isinstance(a, DEFINITIONS):
            if a.name != b.name:
                return self.differ(a, b)
            self.definition(a, b)
            return True
        if isinstance(a, ast.Lambda):
            if self.shape(a.args) != self.shape(b.args):
                for side, node in zip(self.sides, (a, b), strict=True):
                    side.calls[node] = self.mark("default", span(node))
                return self.differ(a, b)
            self.enter("<lambda>", True)
            self.pair(a.body, b.body)
            self.scope.pop()
            return True
        if isinstance(a, ast.match_case):
            return self.case(a, b)
        if isinstance(a, ast.Match):
            return self.compound(a, b)
        if isinstance(a, (ast.stmt, ast.ExceptHandler)) and hasattr(a, "body"):
            return self.compound(a, b)
        if (
            isinstance(a, ast.BoolOp)
            and type(a.op) is type(b.op)
            and len(a.values) != len(b.values)
        ):
            return self.operands(a, b, a.values, b.values)
        if isinstance(a, ast.Compare) and len(a.ops) != len(b.ops) and self.continues(a, b):
            return self.operands(a, b, a.comparators, b.comparators)
        return self.fields(a, b)

    def continues(self, a, b):
        """One chain of comparisons is the start of the other."""
        if self.shape(a.left) != self.shape(b.left):
            return False
        ops = zip(a.ops, b.ops, strict=False)
        values = zip(a.comparators, b.comparators, strict=False)
        return all(self.shape(x) == self.shape(y) for x, y in [*ops, *values])

    def operands(self, a, b, left, right):
        """Operands that only one revision has. The common ones come first or end the expression."""
        shapes = [[self.shape(x) for x in part] for part in (left, right)]
        short, long = sorted(shapes, key=len)
        rest = iter(long)
        if not short or not all(any(x == y for y in rest) for x in short):
            return self.differ(a, b)
        for side, node, part in zip(self.sides, (a, b), (left, right), strict=True):
            mark, common = self.mark("operation", span(node)), list(short)
            for x in part:
                if common and self.shape(x) == common[0]:
                    del common[0]
                    if not common:
                        side.ended[x] = mark
                else:
                    side.before.setdefault(x, mark)
        return True

    def crossing(self, mine, theirs, kept):
        """Imports without an equal statement on the other side, or in another order there."""
        places = {self.shape(s): k for k, s in enumerate(theirs)}
        found, equal = set(), [(k, places.get(self.shape(s))) for k, s in enumerate(mine)]
        for (k, at), s in zip(equal, mine, strict=True):
            if s in kept:
                if at is None or any(
                    n is not None and (n < at) is not (i < k) for i, n in equal if i != k
                ):
                    found.add(s)
        return found

    def case(self, a, b):
        """Two cases of a match statement: the pattern, then the guard, then the body."""
        if self.shape(a.pattern) != self.shape(b.pattern):
            return self.differ(a, b)
        if self.shape(a.guard) != self.shape(b.guard):
            if a.guard is None or b.guard is None or not self.pair(a.guard, b.guard):
                self.differ(a, b, "after")
        self.sequence((a, "body"), (b, "body"))
        return True

    def strings(self, a, b):
        """Equal definitions can still differ in their docstrings."""
        both = [[n for n in ast.walk(t) if isinstance(n, DEFINITIONS)] for t in (a, b)]
        for x, y in zip(*both, strict=True):
            if ast.get_docstring(x, False) != ast.get_docstring(y, False):
                self.sides[0].docs.add(x)
                self.sides[1].docs.add(y)

    def compound(self, a, b):
        for name, x in ast.iter_fields(a):
            y = getattr(b, name)
            if name in SILENT or name in BLOCKS or self.shape(x) == self.shape(y):
                continue
            if isinstance(x, list):
                self.elements(a, b, x, y)
            elif not (isinstance(x, ast.AST) and isinstance(y, ast.AST)) or not self.pair(x, y):
                self.differ(a, b)
        for name in BLOCKS:
            if hasattr(a, name):
                self.sequence((a, name), (b, name))
        return True

    def fields(self, a, b):
        operands, own, whole = [], False, False
        for name, x in ast.iter_fields(a):
            y = getattr(b, name)
            if name in SILENT or self.shape(x) == self.shape(y):
                continue
            if isinstance(x, (ast.operator, ast.unaryop)):
                own = True
            elif isinstance(x, ast.boolop):
                whole = True
            elif isinstance(x, ast.AST) and isinstance(y, ast.AST):
                operands.append((x, y))
            elif isinstance(x, list) and isinstance(y, list):
                both = [] if len(x) != len(y) else list(zip(x, y, strict=True))
                trees = [
                    (m, n) for m, n in both if isinstance(m, ast.AST) and isinstance(n, ast.AST)
                ]
                if name == "ops":
                    own, whole = True, whole or len(both) != 1
                elif not both or any(m != n for m, n in both if (m, n) not in trees):
                    whole = True
                else:
                    operands += trees
            elif isinstance(x, ast.AST) or isinstance(y, ast.AST):
                whole = True
            else:
                own = True
        placed = hasattr(a, "lineno")
        if own and isinstance(a, ast.stmt) and not isinstance(a, ast.AugAssign):
            whole = True
        if whole or (own and not placed):
            return placed and self.differ(a, b)
        if own:
            self.differ(a, b, "after")
        for x, y in operands:
            if self.shape(x) != self.shape(y) and not self.pair(x, y):
                return placed and self.differ(a, b)
        return True


def private(name):
    return isinstance(name, str) and name.startswith("__") and not name.endswith("__")


def mangle(tree):
    """Inside a class Python puts the name of the class before a private name."""
    waiting = [(tree, "")]
    while waiting:
        node, owner = waiting.pop()
        inner = ast.iter_child_nodes(node)
        if isinstance(node, ast.ClassDef):
            waiting += [(n, node.name.lstrip("_")) for n in node.body]
            inner = [*node.bases, *node.keywords, *node.decorator_list, *node.type_params]
        waiting += [(n, owner) for n in inner]
        if not owner or isinstance(node, ast.keyword):
            continue
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            node.names = [f"_{owner}{n}" if private(n) else n for n in node.names]
        elif isinstance(node, ast.alias):
            if private(node.asname or node.name) and "." not in node.name:
                node.asname = f"_{owner}{node.asname or node.name}"
        else:
            for field in ("id", "attr", "arg", "rest", "name"):
                name = getattr(node, field, None)
                if private(name):
                    definition = isinstance(node, DEFINITIONS)
                    setattr(node, "bound" if definition else field, f"_{owner}{name}")
    return tree


def own_name(node):
    """The name that a definition binds. The definition itself keeps the name of the source."""
    return getattr(node, "bound", node.name)


def parse(files):
    """Trees of all Python paths, or None when one of them cannot be read."""
    trees = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for path, text in files.items():
            if path.endswith(".py"):
                try:
                    trees[path] = mangle(ast.parse(text))
                except (SyntaxError, ValueError, RecursionError, MemoryError):
                    return None
    return trees


def scoped(node):
    """Child nodes with a flag that tells whether they belong to the scope of the definition."""
    body = set(node.body) if isinstance(node, DEFINITIONS) else {getattr(node, "body", None)}
    for n in ast.iter_child_nodes(node):
        if isinstance(n, ast.arguments):
            outer = [*n.defaults, *n.kw_defaults]
            every = [*n.posonlyargs, *n.args, n.vararg, *n.kwonlyargs, n.kwarg]
            outer += [x.annotation for x in every if x is not None]
            yield from ((x, False) for x in outer if x is not None)
        else:
            yield n, n in body


def definitions(node, prefix=""):
    """Every definition below a node with its qualified name."""
    for n in ast.iter_child_nodes(node):
        yield from define(n, prefix)


def define(n, prefix):
    if isinstance(n, (*DEFINITIONS, ast.Lambda)):
        qualified = prefix + getattr(n, "name", "<lambda>")
        yield n, qualified
        for inner, mine in scoped(n):
            yield from define(inner, qualified + "." if mine else prefix)
    else:
        yield from definitions(n, prefix)


def align(base, head):
    """Return the marks of the base and of the head trees."""
    sides = Side(), Side()
    memo = {}
    sides[0].files |= base.keys() - head.keys()
    sides[1].files |= head.keys() - base.keys()
    for path in sorted(base.keys() & head.keys()):
        aligner = Aligner(path, memo, sides)
        if shape(base[path], memo) == shape(head[path], memo):
            aligner.strings(base[path], head[path])
        else:
            aligner.namespace(base[path], head[path])
        first, second = (ast.get_docstring(t[path], False) for t in (base, head))
        if first != second:
            sides[0].docs.add(base[path])
            sides[1].docs.add(head[path])
    return sides

"""Shrink one analyzed change to a small inert example that keeps a stated property.

python -m scripts.scenario_reduce CASE TEST_ID --predicate NAME [--cases DIR | --report FILE]

Every edit is applied to both revisions wherever they agree, so the change itself stays the only
difference. The text is parsed and printed, never run.
"""

import argparse
import ast
import difflib
import json
import warnings
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from scripts.scenario_transform import (
    BREAKERS,
    DEFS,
    FAMILIES,
    LEAVERS,
    PROBES,
    SEEDS,
    Refused,
    Triple,
    absolute,
    alone,
    authenticated,
    cached,
    compare,
    digest,
    failure,
    observe,
    parsed,
    respell,
    shape,
    vocabulary,
)

INNER = ("body", "orelse", "finalbody", "handlers", "cases")
FEWEST = {"values": 2, "targets": 1, "items": 1, "names": 1, "generators": 1, "ops": 9}


class Spent(Exception):
    """The agreed number of evaluations is used up."""


@dataclass
class Search:
    """Evaluates the property within a fixed budget and remembers the smallest pair so far."""

    holds: object
    steps: int
    used: int = 0
    seen: dict = field(default_factory=dict)
    best: Triple = None

    def __call__(self, triple):
        parts = [triple.base, triple.head, triple.test, triple.more]
        key = digest(json.dumps(parts, sort_keys=True))
        if key not in self.seen:
            if self.used == self.steps:
                raise Spent
            self.used += 1
            self.seen[key] = bool(self.holds(triple))
        if self.seen[key]:
            self.best = triple
        return self.seen[key]


def size(triple):
    texts = [t for s in triple.sides for t in s.values()]
    statements = sum(isinstance(n, ast.stmt) for t in texts for n in ast.walk(parsed(t).tree))
    return dict(files=len(texts), statements=statements, bytes=sum(len(t) for t in texts))


# Statements with a key that both revisions share


def header(stmt):
    """The statement without its inner blocks, but with what selects each of them."""
    parts = []
    for name, value in ast.iter_fields(stmt):
        if name == "handlers":
            value = [x for h in value for x in (h.type or ast.Pass(), ast.Name(h.name or ""))]
        elif name == "cases":
            value = [x for c in value for x in (c.pattern, c.guard or ast.Pass())]
        elif name in INNER:
            continue
        parts.append((name, shape(value)))
    return json.dumps([type(stmt).__name__, parts])


def statements(tree):
    """(key, owner node, field, statement). Equal statements of one scope count upwards."""
    out, seen = [], Counter()

    def visit(node, scope):
        for name in INNER:
            for child in getattr(node, name, None) or ():
                if isinstance(child, ast.stmt):
                    key = (scope, header(child))
                    out.append(((*key, seen[key]), node, name, child))
                    seen[key] += 1
                inner = f"{scope}.{child.name}" if isinstance(child, DEFS) else scope
                visit(child, inner)

    visit(tree, "")
    return out


def own(stmt):
    """Nodes of one statement outside its inner statements, in a fixed order."""
    out, pending = [], [stmt]
    while pending:
        node = pending.pop()
        out.append(node)
        pending += [x for x in ast.iter_child_nodes(node) if not isinstance(x, ast.stmt)]
    return out


def rebuilt(triple, units, edit):
    """Apply `edit(tree, units of this file)` wherever a unit names the file."""
    paths = {u[0] for u in units}

    def change(path, text):
        if path not in paths:
            return text
        tree = ast.parse(text)
        edit(tree, [u[1:] for u in units if u[0] == path])
        for node in ast.walk(tree):
            if isinstance(node, (*DEFS, ast.If, ast.For, ast.AsyncFor, ast.While, ast.With)):
                node.body = node.body or [ast.Pass()]
            elif isinstance(node, (ast.ExceptHandler, ast.match_case, ast.AsyncWith)):
                node.body = node.body or [ast.Pass()]
        return ast.unparse(tree)

    return triple.each(change)


# Stages. Each lists its units for a pair and removes a chosen set of them.


def files(triple):
    keep = {t.partition("::")[0] for t in (triple.test, *triple.more)}
    return sorted((p,) for p in triple.base.keys() | triple.head.keys() if p not in keep)


def drop_files(triple, units):
    gone = {u[0] for u in units}
    sides = [{p: t for p, t in s.items() if p not in gone} for s in triple.sides]
    return Triple(*sides, triple.test, triple.more)


def folders(triple):
    return sorted({(f,) for s in triple.sides for p in s for f in p.split("/")[:-1]})


def drop_folders(triple, units):
    """Move files up. An import loses the same part, and a package file goes with its folder."""
    gone = {u[0] for u in units}

    def place(path):
        *parts, last = path.split("/")
        return "/".join([*(p for p in parts if p not in gone), last])

    def edit(files, path):
        tree = ast.parse(files[path])
        for _, owner, name, stmt in statements(tree):
            body = getattr(owner, name)
            if isinstance(stmt, ast.Import):
                for a in stmt.names:
                    a.name = ".".join(p for p in a.name.split(".") if p not in gone) or a.name
            elif isinstance(stmt, ast.ImportFrom):
                module = absolute(files, path, stmt) or stmt.module or ""
                rest = ".".join(p for p in module.split(".") if p not in gone)
                new = ast.ImportFrom(rest, stmt.names, 0) if rest else ast.Import(stmt.names)
                body[body.index(stmt)] = new
        return ast.unparse(tree)

    sides = []
    for files in triple.sides:
        kept = [p for p in files if p.rpartition("/")[2] != "__init__.py" or place(p) == p]
        if len({place(p) for p in kept}) != len(kept):
            raise Refused("two files would share one path")
        sides.append({place(p): edit(files, p) for p in kept})
    return Triple(*sides, place(triple.test), tuple(place(t) for t in triple.more))


def keyed(triple, wanted):
    out = {}
    for side in triple.sides:
        for path, text in sorted(side.items()):
            for key, _, _, stmt in statements(parsed(text).tree):
                for detail in wanted(stmt):
                    out[path, key, *detail] = None
    return list(out)


def definitions(triple):
    return keyed(triple, lambda s: [()] if isinstance(s, DEFS) else [])


def every_statement(triple):
    return keyed(triple, lambda s: [] if isinstance(s, ast.Pass) else [()])


def drop_statements(triple, units):
    def edit(tree, keys):
        keys = {k for (k,) in keys}
        for key, owner, name, stmt in statements(tree):
            if key in keys:
                getattr(owner, name).remove(stmt)

    return rebuilt(triple, units, edit)


def blocks(triple):
    """Replace a compound statement by one of its blocks."""

    def wanted(stmt):
        if isinstance(stmt, DEFS):
            return []
        return [(n,) for n in ("body", "orelse", "finalbody") if getattr(stmt, n, None)]

    return keyed(triple, wanted)


def unwrap(triple, units):
    def edit(tree, keys):
        chosen = dict(keys)
        for key, owner, name, stmt in reversed(statements(tree)):
            if key in chosen:
                body = getattr(owner, name)
                i = body.index(stmt)
                body[i : i + 1] = getattr(stmt, chosen[key])

    return rebuilt(triple, units, edit)


def hoisted(node):
    """Smaller expressions that may stand for this one."""
    inner = [x for x in ast.iter_child_nodes(node) if isinstance(x, ast.expr)]
    if isinstance(node, ast.Constant) or not isinstance(getattr(node, "ctx", ast.Load()), ast.Load):
        return []
    if isinstance(node, ast.Lambda):
        inner = []
    return [*inner[:3], ast.Constant(None)]


def elements(triple):
    """Members of a call, container, signature, import or header."""

    def wanted(stmt):
        out = []
        for i, node in enumerate(own(stmt)):
            if isinstance(node, ast.arguments):
                out += [(i, "drop", "args", j) for j in range(len(positional(node)))]
                out += [(i, "drop", "kwonlyargs", j) for j in range(len(node.kwonlyargs))]
                out += [(i, "clear", n, 0) for n in ("vararg", "kwarg") if getattr(node, n)]
                out += [(i, "default", "defaults", 0)] if node.defaults else []
                continue
            if isinstance(node, ast.Dict):
                out += [(i, "drop", "keys", j) for j in range(len(node.keys))]
            if isinstance(node, (ast.Dict, ast.Compare)):
                continue
            typed = ("returns", "annotation") if not isinstance(node, ast.AnnAssign) else ()
            for name, value in ast.iter_fields(node):
                if name in typed and value:
                    out.append((i, "clear", name, 0))
                elif isinstance(value, list) and len(value) > FEWEST.get(name, 0):
                    if name not in INNER or name in ("handlers", "cases"):
                        out += [(i, "drop", name, j) for j in range(len(value))]
        return out

    return keyed(triple, wanted)


def expressions(triple):
    """Smaller expressions in place of larger ones."""

    def wanted(stmt):
        out = []
        for i, node in enumerate(own(stmt)):
            for name, value in ast.iter_fields(node):
                values = value if isinstance(value, list) else [value]
                for j, x in enumerate(values):
                    if isinstance(x, ast.expr):
                        out += [(i, f"swap{k}", name, j) for k in range(len(hoisted(x)))]
        return out

    return keyed(triple, wanted)


def positional(args):
    return [*args.posonlyargs, *args.args]


def shrink_parts(triple, units):
    def edit(tree, wanted):
        rows = {}
        for key, *action in wanted:
            rows.setdefault(key, []).append(action)
        for key, _, _, stmt in statements(tree):
            nodes = own(stmt) if key in rows else []
            # Later elements go first, so that earlier positions stay valid.
            for i, action, name, j in sorted(rows.get(key, ()), key=lambda r: (r[0], -r[3], r[1])):
                change(nodes[i], action, name, j)

    return rebuilt(triple, units, edit)


def change(node, action, name, j):
    if action == "clear":
        setattr(node, name, None)
    elif action == "default":
        del node.defaults[:1]
    elif action == "drop" and isinstance(node, ast.arguments) and name == "args":
        names = positional(node)
        k = j - (len(names) - len(node.defaults))
        if k >= 0:
            node.defaults.pop(k)
        (node.posonlyargs if j < len(node.posonlyargs) else node.args).remove(names[j])
    elif action == "drop":
        getattr(node, name).pop(j)
        if isinstance(node, ast.Dict):
            node.values.pop(j)
        elif isinstance(node, ast.arguments):
            node.kw_defaults.pop(j)
    else:
        value = getattr(node, name)
        old = value[j] if isinstance(value, list) else value
        choices = hoisted(old) if isinstance(old, ast.expr) else []
        if len(choices) > int(action[4:]):
            new = choices[int(action[4:])]
            if isinstance(value, list):
                value[j] = new
            else:
                setattr(node, name, new)


def literals(triple):
    """Every spelled value. One unit stands for all its occurrences in both revisions."""
    out = {}
    for side in triple.sides:
        for _, text in sorted(side.items()):
            for node in ast.walk(parsed(text).tree):
                if isinstance(node, ast.Constant) and smaller(node.value) is not None:
                    out[repr(node.value),] = None
    return sorted(out)


def smaller(value):
    if isinstance(value, str) and len(value) > 1:
        return value[0] if value[0].isalnum() else "a"
    if type(value) in (int, float) and value not in (0, 1, 2):
        return 2
    return b"a" if isinstance(value, bytes) and len(value) > 1 else None


def shrink_literals(triple, units):
    chosen = {u[0] for u in units}

    def edit(path, text):
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and repr(node.value) in chosen:
                node.value = smaller(node.value)
        return ast.unparse(tree)

    return triple.each(edit)


def long_names(triple):
    """Identifiers and path parts of the project that could be shorter."""
    out = set()
    for side in triple.sides:
        for path, text in side.items():
            tree = parsed(text).tree
            out |= {p for p in path.removesuffix(".py").split("/") if not p.startswith("_")}
            for node in ast.walk(tree):
                if isinstance(node, DEFS):
                    out.add(node.name)
                elif isinstance(node, ast.arg):
                    out.add(node.arg)
                elif isinstance(node, (ast.Name, ast.Attribute)):
                    if not isinstance(node.ctx, ast.Load):
                        out.add(getattr(node, "id", getattr(node, "attr", None)))
                elif isinstance(node, ast.alias) and node.asname:
                    out.add(node.asname)
    fixed = vocabulary() | {"conftest", "tests", "test", "src", "lib", "self", "cls"}
    return sorted((n,) for n in out - fixed if len(n) > len(leading(n)) + 1 and n.isascii())


def leading(name):
    """The part of a name that the runner reads."""
    return next((x for x in ("test_", "Test", "test") if name.startswith(x)), "")


def shorten_names(triple, units):
    used = {w for s in triple.sides for t in s.values() for w, _ in parsed(t).names}
    used |= {x for s in triple.sides for p in s for x in p.removesuffix(".py").split("/")}
    pool = [*"abcdefghijklmnopqrstuvwxyz", *(a + b for a in "abcdefgh" for b in "abcdefgh")]
    words = {}
    for (name,) in units:
        lead = leading(name)
        upper = name.removeprefix(lead).lstrip("_")[:1].isupper()
        for word in (lead + (x.capitalize() if upper else x) for x in pool):
            if len(word) >= len(name):
                break
            if word not in used:
                words[name] = word
                used.add(word)
                break

    def path_of(path):
        inner = "/".join(words.get(p, p) for p in path.removesuffix(".py").split("/"))
        return inner + path[len(path.removesuffix(".py")) :]

    def place(test):
        path, _, qual = test.partition("::")
        return f"{path_of(path)}::{'.'.join(words.get(p, p) for p in qual.split('.'))}"

    sides = [{path_of(p): respell(parsed(t), words) for p, t in s.items()} for s in triple.sides]
    return triple.next(*sides, place)


STAGES = (
    ("files", files, drop_files),
    ("definitions", definitions, drop_statements),
    ("statements", every_statement, drop_statements),
    ("blocks", blocks, unwrap),
    ("elements", elements, shrink_parts),
    ("expressions", expressions, shrink_parts),
    ("literals", literals, shrink_literals),
    ("folders", folders, drop_folders),
    ("names", long_names, shorten_names),
)


def attempt(search, triple, remove, units):
    """The smaller pair when it still parses and keeps the property, or None."""
    try:
        new = remove(triple, units)
        if new.sides == triple.sides:
            return None
        for side in new.sides:
            for text in side.values():
                parsed(text)
        return new if search(new) else None
    except (Refused, SyntaxError, ValueError, RecursionError):
        return None


def sweep(search, triple, listed, remove):
    """Remove large groups of units first, then halves, down to single units."""
    units = listed(triple)
    width = max(len(units), 1)
    while units:
        at = 0
        while at < len(units):
            new = attempt(search, triple, remove, units[at : at + width])
            if new is None:
                at += width
            else:
                triple, units = new, listed(new)
        if width == 1:
            break
        width = max(min(width, len(units)) // 2, 1)
    return triple


def reduce(triple, holds, steps=4000):
    """(smallest pair found, log of sizes). The property has to hold at the start.

    `holds` maps a pair to a truth value. The result is one-minimal for the listed edits unless
    the last log entry says that the budget ended the search.
    """
    search = Search(holds, steps)
    if not search(triple):
        raise Refused("the property does not hold for the original pair")
    log = [dict(stage="original", evaluations=search.used, **size(triple))]
    plain = attempt(search, triple, lambda t, _: t.each(lambda p, x: ast.unparse(ast.parse(x))), ())
    triple = plain or triple
    try:
        before = None
        while before != triple.sides:
            before = triple.sides
            for name, listed, remove in STAGES:
                units = triple.sides
                triple = sweep(search, triple, listed, remove)
                if triple.sides != units:
                    log.append(dict(stage=name, evaluations=search.used, **size(triple)))
    except Spent:
        log.append(dict(stage="budget", evaluations=search.used, **size(search.best)))
    return search.best, log


# Named properties


def contradiction(triple):
    """`clear` succeeds although `prove` also succeeds."""
    outcome = observe(triple, [triple.test])[triple.test]
    return bool(outcome.reach and outcome.avoid)


def cause(outcome):
    """Verdict, kind of reason and open obligation, without any name of the input."""
    return *outcome.verdict, outcome.why.partition(" ")[0], outcome.open.partition(":")[0]


def verdict_after(rewrite):
    """The outcome differs after a rewrite, as and for the reason that it does originally."""

    def bind(original):
        def both(triple):
            new = rewrite(triple)
            one = observe(triple, [triple.test])[triple.test]
            return one, observe(new, [new.test])[new.test]

        wanted = [cause(o) for o in both(original)]

        def holds(triple):
            pair = both(triple)
            return compare(*pair) == "differs" and [cause(o) for o in pair] == wanted

        return holds

    return bind


def surviving(rewrite, kind):
    """A proof survives a rewrite that breaks its premise.

    The rewrite may run a second test. That one has to reach the change, or nothing is broken.
    """

    def holds(triple):
        for other in triple.more[:1]:
            seen = observe(triple, [other])[other]
            if seen.reach != "confirmed" or not alone(seen, other):
                return False
        new = rewrite(triple, *triple.more[:1])
        return all(observe(t, [t.test])[t.test].holds(kind, t.test) for t in (triple, new))

    return lambda original: holds


def answered(probe, wrong):
    """The producer gives the wrong answer for a changed call that is put at a known place."""

    def holds(triple):
        new = probe(Triple(triple.head, triple.head, triple.test))
        outcome = observe(new, [new.test])[new.test]
        return bool(outcome.avoid if wrong == "avoid" else outcome.reach and not outcome.assumed)

    return lambda original: holds


def kept(kind):
    """The pair keeps one proof."""
    return lambda original: lambda t: observe(t, [t.test])[t.test].holds(kind, t.test)


def failing(original):
    """The producer fails with the same error of its own."""

    def reason(triple):
        return failure(observe(triple, [triple.test])[triple.test])

    wanted = reason(original)
    return lambda triple: bool(wanted) and reason(triple) == wanted


PREDICATES = {
    "contradiction": lambda original: contradiction,
    "failure": failing,
    "reach": kept("reach"),
    "avoid": kept("avoid"),
    **{f"differs:{name}": verdict_after(f) for name, f in FAMILIES.items()},
    **{f"survives:{name}": surviving(f, "avoid") for name, f in BREAKERS.items()},
    **{f"survives:{name}": surviving(f, "entry") for name, f in LEAVERS.items()},
    **{f"survives:{f.__name__}": answered(f, wrong) for f, wrong in PROBES.items()},
}


def describe(triple):
    """The base files and the change, ready to read."""
    out = []
    for path in sorted(triple.base):
        out += [f"## {path}", triple.base[path]]
    for path in sorted(triple.base.keys() | triple.head.keys()):
        old, new = (s.get(path, "").splitlines() for s in triple.sides)
        out += difflib.unified_diff(old, new, f"base/{path}", f"head/{path}", lineterm="", n=1)
    return "\n".join(line.rstrip("\n") for line in out)


def find(case, test, folder=None, report=None):
    """The two snapshots of a finding, an authored seed or a historical change."""
    if report:
        data = json.loads(report.read_text())
        for row in data["findings"]:
            before = row["before"]
            if (row["case"], before["test"]) == (case, test):
                # The study may have rewritten this pair before the step that differs.
                sides = (before["base"], before["head"])
                return [{path: data["texts"][key] for path, key in s.items()} for s in sides]
        raise SystemExit(f"no finding for {case} {test}")
    for seed in SEEDS:
        if seed.name == case:
            return seed.triple().sides
    for name, base, head, _ in cached(folder) if folder else authenticated():
        if name == case:
            return base, head
    raise SystemExit(f"unknown case {case}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    parser.add_argument("case", help="a historical change or an authored seed")
    parser.add_argument("test")
    parser.add_argument("--predicate", required=True, choices=PREDICATES)
    parser.add_argument("--other", action="append", default=[], help="a second test to keep")
    parser.add_argument("--cases", type=Path, help="scratch copy of the authenticated panel")
    parser.add_argument("--report", type=Path, help="take the pair of a finding from this study")
    parser.add_argument("--steps", type=int, default=4000)
    parser.add_argument("--output", type=Path, help="also write the pair and its log as JSON")
    args = parser.parse_args(argv)
    warnings.simplefilter("ignore")
    sides = find(args.case, args.test, args.cases, args.report)
    triple = Triple(*sides, args.test, tuple(args.other))
    try:
        small, log = reduce(triple, PREDICATES[args.predicate](triple), args.steps)
    except Refused as reason:
        raise SystemExit(str(reason)) from None
    for row in log:
        print(" ".join(f"{k} {v}" for k, v in row.items()))
    print(small.test)
    print(describe(small))
    if args.output:
        data = dict(base=small.base, head=small.head, test=small.test, more=small.more, log=log)
        args.output.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()

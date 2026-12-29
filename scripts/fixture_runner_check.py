"""Independent reconstruction from authenticated snapshots, without calling the producer."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import fixture_runner_syntax as g
from scripts import prism_guard
from scripts.atlas_core import DECLINE, SIDES, body, only, span
from scripts.fixture_runner_commands import Program
from scripts.logging_syntax import ident, literal, location, same, shape


def bindings(s, test):
    """Solve the requested subgraph by readiness, rejecting cycles and overrides."""
    requested = g.parameters(test)
    pending = set(requested) - g.BUILTIN
    fixtures = {}
    while pending:
        name = min(pending)
        pending.remove(name)
        f = g.Fixture(s, s.fixtures[name])
        fixtures[name] = f
        pending.update(set(f.deps) - g.BUILTIN - fixtures.keys())
    depth = {}
    for _ in range(9):
        for name, f in sorted(fixtures.items()):
            if name not in depth and set(f.deps) <= depth.keys() | g.BUILTIN:
                depth[name] = max([depth.get(d, 0) + 1 for d in f.deps], default=0)
    require(
        fixtures.keys() == depth.keys() and max(depth.values(), default=0) <= 8,
        "Incomplete fixture graph",
    )
    return fixtures


class Reconstruction:
    def at(self, node, role, **facts):
        return location(self.s.check, node, role, **facts)

    def __init__(self, s, sid):
        self.s = s
        self.fn = s.tests[sid]
        self.args = set(g.parameters(self.fn))
        self.values = {}
        self.fixtures = {}
        self.home = g.AMBIENT
        self.prefix = ""
        graph = bindings(s, self.fn)
        self.f = only(f for f in graph.values() if f.kind == "runner")
        only(f for f in graph.values() if f.kind == "lookup")
        require(self.f.fn.name in self.args, "Indirect callable")
        for name, f in graph.items():
            sites = g.registration(s, f)
            rows = body(f.fn)
            if f.kind == "list":
                values = g.words([g.string(e) for e in only(rows).value.elts])
                if name in self.args:
                    self.values[name] = values
            elif f.kind == "cwd":
                require(
                    self.home == g.AMBIENT
                    and ident(rows[-1].value) == "tmp_path"
                    and ident(only(rows[0].value.args)) == "tmp_path",
                    "Cwd identity",
                )
                self.home = g.TEMP
                if name in self.args:
                    self.values[name] = g.TEMP
                sites.append(self.at(rows[0], "chdir"))
            elif f.kind == "lookup":
                inner = rows[0]
                patch = rows[-2].value
                require(
                    ident(only(body(inner)).value) == inner.args.args[0].arg
                    and ident(patch.args[0]) == "shutil"
                    and literal(patch.args[1]) == "which"
                    and ident(patch.args[2]) == ident(rows[-1].value) == inner.name,
                    "Lookup ownership",
                )
                sites.append(self.at(inner, "identity"))
                if self.fn.decorator_list:
                    dec = only(self.fn.decorator_list)
                    require(
                        len(rows) == 5
                        and literal(only(rows[1].value.args)) == dec.func.value.attr
                        and "Path" in s.names,
                        "Marker registration",
                    )
                    lam = only(dec.args)
                    h = shape(lam, "lambda V_param: str(Path(X_root)/V_param)")
                    self.prefix = literal(h["root"])
                    require(
                        type(self.prefix) is str
                        and self.prefix[:1] == "/"
                        and not any(not g.SEGMENT.fullmatch(x) for x in self.prefix.split("/")[1:])
                        and h["param"] not in ("str", "Path"),
                        "Bad marker return",
                    )
                    sites.append(self.at(dec, "marker", prefix=self.prefix))
                sites.append(
                    self.at(rows[-2], "patch-which", replacement=self.prefix or "identity")
                )
            else:
                require(rows[-2].name == ident(rows[-1].value), "Wrong return")
                called = ident(f.delivery.func)
                if len(rows) == 3:
                    require(
                        ident(only(rows[0].targets)) == called
                        and ident(rows[0].value) == s.alias
                        and called != s.alias,
                        "Wrong capture",
                    )
                    sites.append(self.at(rows[0], "capture", binding=called))
                else:
                    require(called == s.alias, "Wrong module binding")
                if f.setup:
                    _, ctor, callback, patch = f.setup
                    require(
                        ident(only(ctor.targets)) == ident(only(body(f.inner)[3].targets).value)
                        and ident(patch.value.args[-1]) == callback.name,
                        "Detached result",
                    )
                sites.append(self.at(rows[-2], "closure", target=called))
            sites.append(self.at(rows[-1], "return", kind=f.kind))
            self.fixtures[name] = sites

    def path(self, n):
        parts = []
        while type(n) is ast.BinOp:
            require(type(n.op) is ast.Div and len(parts) < 8, "Path syntax")
            step = literal(n.right)
            require(type(step) is str and g.SEGMENT.fullmatch(step), "Path component")
            parts.insert(0, step)
            n = n.left
        result = "/".join([self.values[ident(n)], *parts])
        require(
            result.split("/")[0] == g.TEMP and len(result) <= 256 and result.count("/") <= 8,
            "Path bound",
        )
        return result

    def vector(self, node):
        if type(node) is ast.Name:
            value = self.values[node.id]
            require(type(value) is list, "Not command words")
            return value
        require(type(node) is ast.List and len(node.elts) <= 32, "Unknown arguments")
        tokens = []
        for term in reversed(node.elts):
            if type(term) is ast.Starred:
                tokens = self.vector(term.value) + tokens
            elif type(term) is ast.Call:
                require(not term.keywords, "Unexpected keyword")
                arg = only(term.args)
                if type(term.func) is ast.Attribute:
                    require(
                        "shlex" in self.s.names
                        and term.func.attr == "join"
                        and ident(term.func.value) == "shlex",
                        "Unproven join",
                    )
                    seq = self.vector(arg)
                    require(
                        seq and all(len(w.split()) == 1 and g.WORD.fullmatch(w) for w in seq),
                        "Unsafe split",
                    )
                    tokens.insert(0, " ".join(seq))
                else:
                    require(ident(term.func) == "str", "Unknown conversion")
                    tokens.insert(0, self.path(arg))
            else:
                tokens.insert(0, g.string(term))
            g.words(tokens)
        return tokens

    def invocation(self, p):
        rows = body(self.fn)
        f = self.f
        i = next(
            i
            for i, r in enumerate(rows[:12])
            if isinstance(r, (ast.Assign, ast.Expr))
            and type(r.value) is ast.Call
            and type(r.value.func) is ast.Name
            and r.value.func.id == f.fn.name
        )
        call = rows[i].value
        assigned = [ident(only(r.targets)) for r in rows[: i + 1] if type(r) is ast.Assign]
        g.distinct(assigned)
        require(not self.args.intersection(assigned), "Fixture shadow")
        patched = None
        directories = {self.home}
        events = []
        for r in rows[:i]:
            if type(r) is ast.Assign:
                name = ident(r.targets[0])
                value = self.path(r.value) if type(r.value) is ast.BinOp else self.vector(r.value)
                self.values[name] = value
                events.append(self.at(r, "bind", name=name, value=value))
            elif type(r) is ast.Expr and r.value.func.attr == "setattr":
                require(
                    "monkeypatch" in self.args and "sys" in self.s.names and patched is None,
                    "Unbound argv patch",
                )
                shape(r, "monkeypatch.setattr(sys,'argv',X_vector)")
                vector = self.vector(r.value.args[-1])
                require(len(vector) > 0, "Empty patched sys.argv")
                patched = vector[1:]
                events.append(self.at(r, "patch-argv", argv=patched))
            else:
                shape(r, "V_path.mkdir(parents=True,exist_ok=True)")
                path = self.path(r.value.func.value)
                require(path != g.TEMP, "Missing created component")
                directories.add(path)
                events.append(self.at(r, "mkdir", directory=path))
        formal = f.inner.args
        actual = f.delivery
        arg = self.s.entry.args.args[0].arg
        if formal.vararg:
            require(
                ident(only(actual.args).value) == formal.vararg.arg
                and type(actual.args[0]) is ast.Starred
                and only(actual.keywords).arg is None
                and ident(actual.keywords[0].value) == formal.kwarg.arg,
                "Forwarding changed",
            )
            key = arg
        else:
            key = only(formal.args).arg
            require(len(actual.keywords) + len(actual.args) == 1, "Missing forwarding")
            if actual.keywords:
                require(
                    actual.keywords[0].arg == arg and ident(actual.keywords[0].value) == key,
                    "Replaced keyword",
                )
            else:
                require(ident(actual.args[0]) == key, "Replaced positional")
        default = not (call.keywords or call.args)
        if default:
            require(formal.vararg and patched is not None, "No default")
            argv = patched
        elif call.keywords:
            require(not call.args and only(call.keywords).arg == key, "Wrong parameter")
            argv = self.vector(call.keywords[0].value)
        else:
            argv = self.vector(only(call.args))
        events.extend(
            [
                self.at(call, "invoke", fixture=f.fn.name),
                *g.setup_sites(self.s, f),
                self.at(actual, "forward", binding=ident(actual.func), argv=argv),
            ]
        )
        return argv, default, directories, events

    def validate(self, p, sid):
        s = self.s
        argv, default, known, events = self.invocation(p)
        require(argv, "Empty command")
        first = argv[0]
        require(first not in ("-h", "--help"), "Help returns before the edit")
        offset = 2 if first.startswith("-") else 0
        require(offset < len(argv), "Missing command")
        raw = argv[offset]
        require(g.WORD.fullmatch(raw) and raw[0] != "-", "Unsupported command")
        parts = raw.split()
        mode = "cwd"
        directory = self.home
        if offset:
            require(p.level is not None, "Unsupported command option")
            branch = p.loop.body[0].orelse[0].orelse[0]
            if first in option_names(branch.test.comparators[0]):
                mode = "directory"
                directory = argv[1]
            else:
                require(
                    first in option_names(branch.orelse[0].test.comparators[0])
                    and len(argv[1]) == 1
                    and argv[1].isdigit()
                    and int(argv[1]) <= 7,
                    "Invalid option",
                )
                mode = "level"
                level = int(argv[1])
                if level:
                    require(len(argv) > 3 and argv[-1].split("/")[0] == g.TEMP, "Missing file")
                    relative = argv[-1].split("/")[1:]
                    parents = [
                        "/".join([g.TEMP, *relative[:j]]) for j in reversed(range(len(relative)))
                    ]
                    require(len(parents) - 1 >= level, "Shallow path")
                    directory = parents[-level - 1]
        require(directory in known, "Missing directory")
        token = parts[0]
        if self.prefix and token[0] == "/":
            require(
                not any(not g.SEGMENT.fullmatch(x) for x in token.split("/")[1:]),
                "Unsupported absolute marker path",
            )
        elif self.prefix:
            require(g.SEGMENT.fullmatch(token), "Uncertain lookup")
            token = "/".join((self.prefix, token))
        comp = p.iteration.value
        gen = only(comp.generators)
        require(
            ident(comp.elt.func) == s.local.name
            and ident(only(comp.elt.args)) == ident(gen.target)
            and ident(gen.iter.elts[0])
            == ident(only(p.lookup.value.args))
            == ident(only(p.found.body[0].targets)),
            "Wrong first call",
        )
        rhs = body(s.local)[0].value
        node = rhs if s.side == "head" else rhs.func.value
        require(
            ident(node.func) == "Path"
            and ident(only(node.args)) == only(s.local.args.args).arg
            and span(rhs) == span(p.operation)
            and span(node) == span(p.construction),
            "Wrong edit",
        )
        events.extend(g.guard_sites(s, p, mode, directory, token, parts, default))
        return g.testimony(s, sid, p, self.fixtures, self.f.fn.name, events, argv, token)


def option_names(node):
    return [literal(n) for n in node.elts]


def expected(pair, change, eligible, extra, revisions):
    claims = {}
    stops = {}
    try:
        require(0 < len(eligible) <= 64, "Caller limit")
        prism_guard.runner(pair, extra, revisions)
        sources = {k: g.Source(pair, change, k, v, extra[k], revisions[k]) for k, v in SIDES}
        programs = {k: Program(s) for k, s in sources.items()}
        base, head = sources.values()
        require(same(base.local.args, head.local.args), "Signature mismatch")
    except DECLINE:
        return g.report(eligible, {}), "Outside authenticated runner grammar or limits"
    for sid in sorted(eligible):
        try:
            require(same(base.tests[sid], head.tests[sid]), "Changed test")
            claims[sid] = {
                k: Reconstruction(s, sid).validate(programs[k], sid) for k, s in sources.items()
            }
        except DECLINE as exc:
            stops[sid] = str(exc)[:128] if type(exc) is ValueError else "Unresolved request or call"
    return g.report(eligible, claims), stops


def verify(pair, change, eligible, result, *, extra, revisions):
    try:
        claim, stops = expected(pair, change, eligible, extra, revisions)
        require(
            claim == result and canonical_hash(claim) == canonical_hash(result),
            "Runner evidence mismatch",
        )
        return stops
    except DECLINE as exc:
        raise ValueError("Invalid runner evidence") from exc

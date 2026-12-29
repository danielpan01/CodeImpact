"""Forward expansion of fixture requests and the reachable command prefix."""

import ast

from codeimpact.real_evaluate import require
from scripts import fixture_runner_syntax as g
from scripts import prism_effects
from scripts.atlas_core import DECLINE, SIDES, body, only
from scripts.fixture_runner_commands import Program
from scripts.logging_syntax import ident, literal, location, same, shape


class Invocation:
    def __init__(self, s, sid):
        self.s = s
        self.test = s.tests[sid]
        self.args = g.parameters(self.test)
        self.scope = {}
        self.known = set()
        self.home = g.AMBIENT
        self.override = None
        self.fixtures = {}
        self.depth = {}
        self.events = []
        self.runner = None
        self.lookup = None
        self.patched = None
        for name in self.args:
            self.request(name, ())
        require(
            self.runner and self.runner.fn.name in self.args and self.lookup,
            "Missing callable or active executable patch",
        )
        self.known.add(self.home)
        self.scope = {k: v for k, v in self.scope.items() if k in self.args}

    def at(self, node, role, **facts):
        return location(self.s.check, node, role, **facts)

    def request(self, name, stack):
        require(len(stack) <= 8 and name not in stack, "Cycle or fixture depth")
        if name in g.BUILTIN or name in self.fixtures:
            require(len(stack) + self.depth.get(name, 0) <= 8, "Shared dependency depth")
            return
        f = g.Fixture(self.s, self.s.fixtures[name])
        for dep in f.deps:
            self.request(dep, (*stack, name))
        self.depth[name] = max((self.depth.get(d, 0) + 1 for d in f.deps), default=0)
        sites = g.registration(self.s, f)
        if f.kind == "cwd":
            require(self.home == g.AMBIENT, "Repeated chdir")
            self.scope[name] = self.home = g.TEMP
            sites.append(self.at(body(f.fn)[0], "chdir"))
        elif f.kind == "list":
            self.scope[name] = g.words([g.string(e) for e in f.end.value.elts])
        elif f.kind == "lookup":
            require(not self.lookup, "Competing patch")
            self.lookup = f
            sites.append(self.at(f.inner, "identity"))
            if self.test.decorator_list:
                dec = only(self.test.decorator_list)
                h = shape(
                    dec,
                    "pytest.mark.V_key.with_args(lambda V_x: str(Path(X_dir) / V_x))",
                    key=f.marker,
                )
                root = literal(h["dir"])
                require(
                    h["x"] not in {"str", "Path"}
                    and "Path" in self.s.names
                    and type(root) is str
                    and root.startswith("/")
                    and all(g.SEGMENT.fullmatch(x) for x in root[1:].split("/")),
                    "Marker target",
                )
                self.override = root
                sites.append(self.at(dec, "marker", prefix=root))
            sites.append(self.at(f.patch, "patch-which", replacement=self.override or "identity"))
        else:
            require(not self.runner, "Ambiguous callable")
            self.runner = f
            if f.capture != self.s.alias:
                sites.append(self.at(body(f.fn)[0], "capture", binding=f.capture))
            sites.append(self.at(f.inner, "closure", target=f.capture))
        sites.append(self.at(f.end, "return", kind=f.kind))
        self.fixtures[name] = sites

    def path(self, n):
        if isinstance(n, ast.Name):
            value = self.scope[ident(n)]
            require(type(value) is str and value.startswith(g.TEMP), "Not a temporary path")
            return value
        h = shape(n, "X_parent / X_leaf")
        leaf = literal(h["leaf"])
        require(type(leaf) is str and g.SEGMENT.fullmatch(leaf), "Unknown path component")
        value = self.path(h["parent"]) + "/" + leaf
        require(len(value) <= 256 and value.count("/") <= 8, "Path bound")
        return value

    def sequence(self, n):
        if type(n) is ast.Name:
            value = self.scope[n.id]
            require(type(value) is list, "Not an argument vector")
            return value
        require(type(n) is ast.List and len(n.elts) <= 32, "Expected a small argument list")
        result = []
        for elt in n.elts:
            if type(elt) is ast.Starred:
                result.extend(self.sequence(elt.value))
            elif type(elt) is ast.Call:
                if type(elt.func) is ast.Name:
                    result.append(self.path(shape(elt, "str(X_path)")["path"]))
                else:
                    require("shlex" in self.s.names, "Missing shlex")
                    values = self.sequence(shape(elt, "shlex.join(X_items)")["items"])
                    require(
                        values and all(g.WORD.fullmatch(v) and " " not in v for v in values),
                        "Quoting not established",
                    )
                    result.append(" ".join(values))
            else:
                result.append(g.string(elt))
            g.words(result)
        return result

    def forward(self, node):
        f = self.runner
        require(
            not any(type(n) is ast.Starred for n in node.args)
            and len(node.args) + len(node.keywords) <= 1,
            "Multiple or unpacked parameters",
        )
        supplied = node.args or [k.value for k in node.keywords]
        if f.args:
            param = only(f.args)
            require(supplied, "Missing argument")
            if f.delivery.keywords:
                kw = only(f.delivery.keywords)
                require(
                    not f.delivery.args and kw.arg == self.program.arg and ident(kw.value) == param,
                    "Keyword misbinding",
                )
            else:
                require(ident(only(f.delivery.args)) == param, "Positional misbinding")
        else:
            param = self.program.arg
            a = f.inner.args
            shape(
                f.delivery,
                "V_entry(*V_pos,**V_kw)",
                entry=f.capture,
                pos=a.vararg.arg,
                kw=a.kwarg.arg,
            )
        require(not node.keywords or node.keywords[0].arg == param, "Wrong keyword")
        original = self.sequence(only(supplied)) if supplied else self.patched
        require(original is not None, "Ambient argv")
        self.events.extend(
            [
                self.at(node, "invoke", fixture=f.fn.name),
                *g.setup_sites(self.s, f),
                self.at(f.delivery, "forward", binding=f.capture, argv=original),
            ]
        )
        return original, not supplied

    def invoke(self, program):
        self.program = program
        for i, row in enumerate(body(self.test)):
            require(i < 12, "Prefix limit")
            require(type(row) in (ast.Assign, ast.Expr), "Unknown control before call")
            value = row.value
            if type(row) is ast.Assign:
                dest = ident(only(row.targets))
                require(dest not in self.scope and dest not in self.args, "Rebinding")
            if (
                type(value) is ast.Call
                and type(value.func) is ast.Name
                and value.func.id == self.runner.fn.name
            ):
                return self.forward(value)
            if type(row) is ast.Assign:
                self.scope[dest] = (
                    self.path(value) if type(value) is ast.BinOp else self.sequence(value)
                )
                self.events.append(self.at(row, "bind", name=dest, value=self.scope[dest]))
            elif type(value.func) is ast.Attribute and value.func.attr == "mkdir":
                d = shape(value, "V_d.mkdir(parents=True,exist_ok=True)")["d"]
                path = self.scope[d]
                require(type(path) is str and path.startswith(g.TEMP + "/"), "Unowned directory")
                self.known.add(path)
                self.events.append(self.at(row, "mkdir", directory=path))
            else:
                h = shape(row, "monkeypatch.setattr(sys,'argv',X_seq)")
                require(
                    "monkeypatch" in self.args and "sys" in self.s.names and self.patched is None,
                    "Inactive argv patch",
                )
                vector = self.sequence(h["seq"])
                require(vector, "Missing argv program name")
                self.patched = vector[1:]
                self.events.append(self.at(row, "patch-argv", argv=self.patched))
        raise ValueError("Missing invocation")

    def guards(self, p, argv, default):
        cmd = argv
        mode = "cwd"
        directory = self.home
        require(cmd, "Empty command")
        if cmd[0].startswith("-"):
            require(cmd[0] not in ("-h", "--help"), "Help returns before the edit")
            require(p.parser and len(cmd) > 2, "Unknown option")
            option, operand, *cmd = cmd
            if option in ("-d", "--directory"):
                mode = "directory"
                directory = operand
            else:
                require(
                    option in ("-l", "--level") and operand in tuple("01234567"),
                    "Unsupported option or level",
                )
                mode = "level"
                level = int(operand)
                if level:
                    require(len(cmd) > 1 and cmd[-1].startswith(g.TEMP + "/"), "Unproven last path")
                    path = cmd[-1].split("/")
                    require(len(path) - 2 >= level, "Not enough parents")
                    directory = "/".join(path[: level + 1])
        require(directory in self.known, "Directory not established")
        require(g.WORD.fullmatch(cmd[0]) and not cmd[0].startswith("-"), "Unresolved command")
        parts = cmd[0].split(" ")
        token = parts[0]
        if self.override and token.startswith("/"):
            require(
                all(g.SEGMENT.fullmatch(x) for x in token[1:].split("/")),
                "Unverified absolute marker result",
            )
        elif self.override:
            require(g.SEGMENT.fullmatch(token), "Noncanonical lookup")
            token = self.override + "/" + token
        self.events.extend(g.guard_sites(self.s, p, mode, directory, token, parts, default))
        return token


def infer(pair, change, eligible, *, extra, revisions):
    claims = {}
    try:
        require(0 < len(eligible) <= 64, "Caller limit")
        prism_effects.runner(pair, extra, revisions)
        sources = [
            g.Source(pair, change, side, key, extra[side], revisions[side]) for side, key in SIDES
        ]
        programs = [Program(s) for s in sources]
        require(same(sources[0].local.args, sources[1].local.args), "Changed signature")
        for sid in sorted(eligible):
            try:
                require(same(sources[0].tests[sid], sources[1].tests[sid]), "Changed test")
                proof = {}
                for s, p in zip(sources, programs, strict=True):
                    state = Invocation(s, sid)
                    argv, default = state.invoke(p)
                    token = state.guards(p, argv, default)
                    proof[s.side] = g.testimony(
                        s, sid, p, state.fixtures, state.runner.fn.name, state.events, argv, token
                    )
                claims[sid] = proof
            except DECLINE:
                continue
    except DECLINE:
        return g.report(eligible, {})
    return g.report(eligible, claims)

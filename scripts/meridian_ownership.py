"""Additional preconditions for accepted ancestor decisions, never selection by name."""

import ast
import re
from pathlib import PurePosixPath

from codeimpact.real_evaluate import require
from scripts import meridian_contract as spec
from scripts.atlas_core import DECLINE, SIDES


def source_text(source):
    """Only matching physical lines and an inert UTF-8 interpretation."""
    require(
        not any(c in source for c in "\v\f\x1c\x1d\x1e\x85\u2028\u2029"), "Source line ambiguity"
    )
    for line in source.replace("\r\n", "\n").replace("\r", "\n").split("\n", 2)[:2]:
        cookie = re.match(r"^[ \t]*#.*?coding[:=][ \t]*([-\w.]+)", line, re.ASCII)
        require(
            not cookie or cookie.group(1).lower() in ("utf-8", "utf8", "utf_8"),
            "Unsupported source encoding",
        )


def startup(tree):
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load):
            require(n.attr != "__debug__", "Forbidden attribute write")


class Inventory:
    """Private single-revision syntax. Every candidate gets a fresh use frontier."""

    def __init__(self, files):
        require(
            len(files) <= spec.MAX_FILES and sum(map(len, files.values())) <= spec.MAX_TEXT,
            "Inventory size",
        )
        self.files = dict(files)
        self.nodes = {}
        self.paths = {"Path", "PurePath", "tmp_path", "__file__"}
        total = 0
        for p, src in sorted(files.items()):
            source_text(src)
            tree = ast.parse(src)
            startup(tree)
            items = list(ast.walk(tree))
            total += len(items)
            require(total <= spec.MAX_NODES, "Inventory nodes")
            self.nodes[p] = items

        self.fields = self.constructor_fields()

    def constructor_fields(self):
        """Exclude writes that are structurally on a different, fresh object.

        Require a plain top-level class and an initializer containing
        nothing but copies of its arguments into undeclared fields.
        Explicit rebinding or multiple inheritance defeats separation.
        """
        fields = {}
        for nodes in self.nodes.values():
            for t in nodes:
                if isinstance(t, ast.Constant) and t.value == "__init__":
                    return {}
                if isinstance(t, ast.ClassDef) and (len(t.bases) > 1 or t.keywords):
                    return {}
                if isinstance(t, ast.Attribute) and t.attr in {"__init__", "__new__", "__bases__"}:
                    return {}
                if isinstance(t, ast.Name) and (
                    t.id in {"__init__", "__new__"}
                    or t.id == "object"
                    and isinstance(t.ctx, ast.Store)
                ):
                    return {}
                if isinstance(t, ast.alias) and (t.asname or t.name) == "object":
                    return {}
                if isinstance(t, (ast.FunctionDef, ast.ClassDef)) and t.name in {
                    "object",
                    "__new__",
                }:
                    return {}
        for nodes in self.nodes.values():
            for cls in nodes[0].body:
                if (
                    not isinstance(cls, ast.ClassDef)
                    or cls.decorator_list
                    or (cls.bases and getattr(cls.bases[0], "id", None) != "object")
                ):
                    continue
                methods = {f.name: f for f in cls.body if isinstance(f, ast.FunctionDef)}
                init = methods.get("__init__")
                if (
                    not init
                    or init.decorator_list
                    or init.args.posonlyargs
                    or not init.args.args
                    or spec.DYNAMIC.intersection(methods)
                ):
                    continue
                receiver, *args = [a.arg for a in init.args.args]
                for n in cls.body:
                    if not isinstance(n, ast.FunctionDef) and not (
                        isinstance(n, ast.Expr)
                        and isinstance(n.value, ast.Constant)
                        and type(n.value.value) is str
                    ):
                        break
                else:
                    for stmt in init.body:
                        if not (
                            isinstance(stmt, ast.Assign)
                            and len(stmt.targets) == 1
                            and isinstance(stmt.value, ast.Name)
                            and stmt.value.id in args
                            and isinstance(stmt.targets[0], ast.Attribute)
                            and isinstance(stmt.targets[0].value, ast.Name)
                            and stmt.targets[0].value.id == receiver
                        ):
                            break
                    else:
                        for stmt in init.body:
                            target = stmt.targets[0]
                            if target.attr not in methods and not target.attr.startswith("__"):
                                fields[target] = cls.name
        return fields

    def reads(self, out, active):
        # Over-approximate aliases across scopes and across assignments in either
        # direction. An overwritten name is never used to clear a possible alias.
        for path, nodes in self.nodes.items():
            if path not in active:
                continue
            links = []
            reads = []
            for n in nodes:
                if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value:
                    targets = n.targets if isinstance(n, ast.Assign) else [n.target]
                    for t in targets:
                        if isinstance(t, ast.Name):
                            origins = {v.id for v in ast.walk(n.value) if isinstance(v, ast.Name)}
                            links.append((t.id, origins))
                if isinstance(n, (ast.Name, ast.Attribute)):
                    field = n.id if isinstance(n, ast.Name) else n.attr
                    if field in spec.READ:
                        reads.append(spec.event(path, n, "reader", field))
            if not reads:
                continue
            out.extend(reads)
            aliases = set(self.paths)
            require(len(links) <= 1024, "Alias work bound")
            for _ in range(len(links) + 1):
                prior = len(aliases)
                aliases.update(name for name, inputs in links if inputs & aliases)
                if len(aliases) == prior:
                    break
            else:
                raise ValueError("Path alias limit")
            for n in nodes:
                if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load):
                    if isinstance(n.value, ast.Name) and n.value.id in aliases:
                        out.append(spec.event(path, n, "path alias", n.value.id))
        if not out:
            return
        reading = {r["path"] for r in out if r["role"] == "reader"}
        for path, nodes in self.nodes.items():
            for n in nodes:
                if isinstance(n, (ast.Attribute, ast.Name)):
                    field = n.attr if isinstance(n, ast.Attribute) else n.id
                    store = isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load)
                    # A variable spelling alone never proves receiver identity.
                    if (
                        field in spec.MUTATE
                        or store
                        and (
                            field in spec.PATH_SLOTS
                            or path in reading
                            and n not in self.fields
                            or getattr(n.value, "id", None) in self.paths
                        )
                    ):
                        out.append(spec.event(path, n, "path mutation", field))
                    elif store and n in self.fields and path in reading:
                        out.append(
                            spec.event(path, n, "separate field", self.fields[n] + "." + field)
                        )

    def companions(self, sid, names, out):
        file = sid.partition("::")[0]
        literal = {
            n.func
            for n in self.nodes[file]
            if isinstance(n, ast.Call)
            and len(n.args) == 2
            and not n.keywords
            and isinstance(n.args[1], ast.Constant)
            and type(n.args[1].value) is str
            and n.args[1].value not in names
        }
        for n in self.nodes[file]:
            if (
                isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and n.name in names
            ):
                out.append(spec.event(file, n, "companion", n.name))
            if isinstance(n, (ast.Name, ast.Attribute, ast.alias)):
                key = (
                    n.id
                    if isinstance(n, ast.Name)
                    else n.attr
                    if isinstance(n, ast.Attribute)
                    else n.asname or n.name
                )
                if (
                    key in names
                    or key in {"getattr", "hasattr"}
                    and n not in literal
                    or key in {"globals", "locals", "vars", "__dict__", "dir"}
                ):
                    out.append(spec.event(file, n, "companion observed", key))

    def lookup(self, path, methods, accesses, out):
        nodes = self.nodes[path]
        for n in nodes:
            if isinstance(n, ast.ClassDef):
                if n.keywords:
                    out.append(spec.event(path, n, "dynamic lookup", n.name))
                for method in n.body:
                    if not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        continue
                    if method.name in spec.DYNAMIC:
                        out.append(spec.event(path, method, "dynamic lookup", method.name))
                    if method.name in accesses and any(
                        isinstance(d, ast.Name) and d.id == "property"
                        for d in method.decorator_list
                    ):
                        out.append(spec.event(path, method, "descriptor conflict", method.name))
            if isinstance(n, ast.Attribute):
                name = n.attr
                if isinstance(n.ctx, ast.Load) and name in methods:
                    priority = name in spec.META
                    role = (
                        "descriptor conflict"
                        if priority
                        else "instance write"
                        if name in spec.TEST_FIELDS
                        else "member"
                    )
                    out.append(spec.event(path, n, role, name))
                elif not isinstance(n.ctx, ast.Load) and name in accesses and name in methods:
                    if n in self.fields:
                        out.append(
                            spec.event(path, n, "separate field", self.fields[n] + "." + name)
                        )
                    else:
                        out.append(spec.event(path, n, "instance write", name))
            if isinstance(n, (ast.Attribute, ast.Name)):
                name = n.attr if isinstance(n, ast.Attribute) else n.id
                if name in spec.MUTATE and not methods.isdisjoint(accesses):
                    out.append(spec.event(path, n, "dynamic lookup", name))

    def launch(self, target, out, tree):
        directory = PurePosixPath(target).parent
        roots = set(tree) | self.files.keys()
        require(len(roots) <= 10000, "Tree bound")
        for node in self.nodes[target]:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = (
                    [a.name for a in node.names]
                    if isinstance(node, ast.Import)
                    else [node.module or ""]
                )
                for name in names:
                    root = name.partition(".")[0]
                    matches = set()
                    prefix = str(directory / root).casefold() + "."
                    package = str(directory / root / "__init__").casefold() + "."
                    require(len(out) < spec.MAX_EVENTS, "Script evidence limit")
                    for path in roots:
                        value = path.casefold()
                        if value.endswith((".py", ".pyc", ".pyd", ".so")) and any(
                            value.startswith(pre) and "/" not in value[len(pre) :]
                            for pre in (prefix, package)
                        ):
                            matches.add(path)
                    out.append(spec.event(target, node, "script import", root))
                    for p in sorted(matches):
                        out.append(spec.event(target, node, "local module", p))

    def scan(self, sid, kind, target, names, steps, tree):
        out = []
        if kind in {"bypass", "isolation"}:
            # Only the closed Atlas sibling contract proves that other function
            # bodies are never entered. It has a distinct independent provider audit.
            active = (
                set(self.nodes)
                if kind == "bypass"
                else {sid.split("::")[0]}
                | {e["symbol"].partition("::")[0] for e in steps if e["phase"] == "binding"}
            )
            self.reads(out, active)
        elif kind == "closed-call":
            self.companions(sid, names, out)
        else:
            paths = {sid.partition("::")[0], target}
            paths.update(s["symbol"].partition("::")[0] for s in steps)
            methods = {
                n.name
                for p in paths
                for cls in self.nodes[p]
                if isinstance(cls, ast.ClassDef)
                for n in cls.body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
            accesses = {
                n.attr
                for p in paths
                for n in self.nodes[p]
                if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load)
            }
            for p in sorted(paths):
                self.lookup(p, methods, accesses, out)
            if kind == "script":
                self.launch(target, out, tree)
        require(len(out) <= spec.MAX_EVENTS, "Event bound")
        return spec.record(out)


def inspect(files, sid, kind, target, names, steps=(), *, prepared=None, tree=()):
    try:
        require(prepared is None or prepared.files == files, "Prepared syntax drift")
        return (prepared or Inventory(files)).scan(sid, kind, target, names, steps, tree)
    except DECLINE:
        return spec.limit()


def audit(pair, old, atlas, h, p, cold, revisions):
    rows = {}
    for sid, claim in atlas["decisions"].items():
        if sid in h["audits"] and sid not in h["decisions"] and sid not in p["vetoes"]:
            rows[sid] = claim
    rows.update({sid: h["decisions"][sid] for sid in p["safety"]})
    rows.update(p["decisions"])
    proofs = {sid: {} for sid in rows}
    vetoes = {}
    for key, side in SIDES:
        files = getattr(pair, key).files
        index = None
        if rows and not cold:
            try:
                index = Inventory(files)
            except DECLINE:
                pass
        for sid, claim in sorted(rows.items()):
            path = sid.partition("::")[0]
            names = {
                c["symbol"].rsplit(".", 1)[-1].split("::")[-1]
                for c in old.changes
                if c["path"] == path
                and c["symbol"] != sid
                and not c["symbol"].endswith("::<module>")
            }
            proof = claim[side]
            target = proof["target"].partition("::")[0]
            tree = []
            if claim["kind"] == "script":
                tree = [
                    t["path"]
                    for t in revisions[key]["receipt"]["tree"]["tree"]
                    if t["type"] == "blob"
                ]
            entry = inspect(
                files, sid, claim["kind"], target, names, proof["steps"], prepared=index, tree=tree
            )
            proofs[sid][key] = entry
            if entry["blocked"]:
                removed = claim["action"] in {"remove", "exclude"}
                require((sid in old.order) == removed, "Ambiguous ancestor")
                vetoes.setdefault(
                    sid,
                    dict(
                        action="restore" if removed else "decline",
                        reason=key + " · " + entry["blocked"],
                    ),
                )
    return proofs, vetoes

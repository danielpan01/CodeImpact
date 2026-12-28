"""Prism's revision-local binding timeline. An import fact alone grants no execution edge."""

import ast
from collections import defaultdict
from dataclasses import dataclass
from types import MappingProxyType

from codeimpact.analyzer import module_name
from codeimpact.real_evaluate import require
from scripts.lifecycle_ir import LIMITS


def groups(files):
    index = defaultdict(list)
    for path in sorted(files):
        # Canonical .py input is the common path. Keep PurePosixPath handling
        # for unusual spellings and hidden components.
        if (
            path.endswith(".py")
            and not path.startswith((".", "/"))
            and "/." not in path
            and "//" not in path
        ):
            key = path[:-3].split("/")
            if key[0] == "src":
                key.pop(0)
            if key and key[-1] == "__init__":
                key.pop()
            identity = ".".join(key)
        else:
            identity = module_name(path)
        index[identity].append(path)
    return index


def layout(pair):
    """Preflight the actual production identity rule, without losing any competitor."""
    return {
        side: collisions
        for side in ("base", "head")
        if (
            collisions := {
                key: paths
                for key, paths in groups(getattr(pair, side).files).items()
                if len(paths) > 1
            }
        )
    }


@dataclass(frozen=True)
class Event:
    revision: str
    owner: str
    site_file: str
    site: tuple[int, int, int, int]
    action: str
    key: str
    origin: str
    previous: str | None
    requires: tuple[int, ...]


@dataclass(frozen=True)
class Namespace:
    names: MappingProxyType
    events: tuple[Event, ...]


def private_bindings(text):
    """Make both the lexical spelling and runtime key visible. No rewriting source."""
    pending = [(ast.parse(text), None, 0)]
    seen = 0
    while pending:
        n, cls, depth = pending.pop()
        seen += 1
        require(seen <= LIMITS["nodes"] and depth <= 64, "Private scope bound")
        key = None
        if isinstance(n, ast.Name):
            key = n.id
        elif isinstance(n, ast.Attribute):
            key = n.attr
        elif isinstance(n, ast.arg):
            key = n.arg
        elif isinstance(n, ast.alias):
            key = n.asname or n.name.split(".")[0]
        elif isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            key = n.name
        if cls and key and key.startswith("__") and not key.endswith("__"):
            prefix = cls.lstrip("_")
            yield cls, key, ("_" + prefix if prefix else "") + key, n.lineno
        for child in ast.iter_child_nodes(n):
            nested = isinstance(n, ast.ClassDef) and isinstance(child, ast.stmt)
            pending.append((child, n.name if nested else cls, depth + 1))


class Timeline:
    """Finish the complete request (including transitive child writes) before IMPORT_FROM."""

    def __init__(self, files, revision):
        require(
            revision in {"base", "head"}
            and len(files) <= LIMITS["files"]
            and sum(map(len, files.values())) <= LIMITS["chars"],
            "Revision or file bound",
        )
        self.rev = revision
        self.files = files
        self.index = {}
        for name, paths in groups(files).items():
            require(len(paths) == 1, "Competing module paths")
            self.index[name] = paths[0]
        self.env = {}
        self.loading = set()
        self.public = {}
        self.events = []
        self.last = {}
        self.loads = self.nodes = 0

    def write(self, path, where, site, key, value, kind):
        require(
            len(self.events) < 512
            and key not in {"__getattr__", "__dir__", "__path__", "__all__", "__class__"},
            "Unsupported namespace write",
        )
        frame = self.env[path]
        edges = {self.last[k] for k in (path, value, (path, key)) if k in self.last}
        if self.events:
            edges.add(len(self.events) - 1)
        item = Event(
            self.rev,
            path,
            where,
            (site.lineno, site.col_offset, site.end_lineno, site.end_col_offset),
            kind,
            key,
            value,
            frame.get(key),
            tuple(sorted(edges)),
        )
        self.last[(path, key)] = self.last[path] = len(self.events)
        if kind == "define":
            self.last[value] = len(self.events)
        self.events.append(item)
        if kind == "delete":
            require(key in frame, "Deleting unavailable name")
            del frame[key]
        else:
            frame[key] = value

    def load(self, mod, where=None, site=None, depth=0):
        self.loads += 1
        require(depth < 12 and self.loads <= 256, "Import budget")
        path = self.index.get(mod)
        require(path and path not in self.loading, "Missing module or partial initialization")
        if path in self.env:
            return path
        parent, _, child = mod.rpartition(".")
        package = self.index.get(parent)
        if parent and package:
            require(package.endswith("/__init__.py"), "Non-package parent")
            if package not in self.env:
                self.load(parent, where, site, depth + 1)
            if path in self.env:
                return path
        elif parent:
            require(where is None, "Missing package initializer")
        self.env[path] = {}
        self.loading.add(path)
        tree = ast.parse(self.files[path])
        for item in ast.walk(tree):
            self.nodes += 1
            require(
                self.nodes <= LIMITS["nodes"]
                and not isinstance(item, (ast.Global, ast.Nonlocal, ast.NamedExpr)),
                "Unbounded or cross-scope write",
            )
        for n in tree.body:
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                self.request(mod, path, n, depth + 1)
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                require(n.name not in self.env[path], "Replaced definition")
                self.write(path, path, n, n.name, path + "::" + n.name, "define")
            elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                if isinstance(n, ast.Assign):
                    require(len(n.targets) == 1, "Multiple targets")
                    target = n.targets[0]
                else:
                    target = n.target
                require(isinstance(target, ast.Name) and n.value is not None, "Indirect assignment")
                key = target.id
                if key == "__all__":
                    require(
                        path not in self.public
                        and isinstance(n.value, (ast.Tuple, ast.List))
                        and len(n.value.elts) <= 64,
                        "Dynamic export list",
                    )
                    exports = []
                    for item in n.value.elts:
                        require(
                            isinstance(item, ast.Constant)
                            and type(item.value) is str
                            and item.value.isidentifier()
                            and item.value not in exports,
                            "Invalid export",
                        )
                        exports.append(item.value)
                    self.public[path] = exports
                elif isinstance(n.value, ast.Name):
                    require(n.value.id in self.env[path], "Unknown alias")
                    self.write(path, path, n, key, self.env[path][n.value.id], "alias")
                else:
                    require(
                        not any(
                            isinstance(x, ast.Name)
                            and x.id
                            in {"__all__", "globals", "locals", "__import__", "setattr", "delattr"}
                            for x in ast.walk(n.value)
                        ),
                        "Competing write",
                    )
                    self.write(path, path, n, key, "value:" + path + "::" + key, "store")
            elif isinstance(n, ast.Delete):
                for item in n.targets:
                    require(isinstance(item, ast.Name), "Indirect deletion")
                    self.write(path, path, n, item.id, "", "delete")
            elif not (
                isinstance(n, ast.Expr)
                and isinstance(n.value, ast.Constant)
                and type(n.value.value) is str
                or isinstance(n, ast.Pass)
            ):
                raise ValueError("Conditional or unsupported initialization")
        self.loading.remove(path)
        if parent and package and where is not None:
            self.write(package, where, site, child, path + "::<module>", "publish")
        return path

    def request(self, mod, path, n, depth):
        require(len(n.names) <= 64, "Request size")
        if isinstance(n, ast.Import):
            for a in n.names:
                root = a.name.partition(".")[0]
                take = a.name if a.asname else root
                value = "external:" + take
                if root in self.index:
                    self.load(a.name, path, n, depth)
                    value = self.index[take] + "::<module>"
                    if a.asname and "." in a.name:
                        prefix = root
                        for tail in a.name.split(".")[1:]:
                            next_name = prefix + "." + tail
                            require(
                                self.env[self.index[prefix]].get(tail)
                                == self.index[next_name] + "::<module>",
                                "Shadowed submodule",
                            )
                            prefix = next_name
                self.write(path, path, a, a.asname or root, value, "import")
            return
        origin = n.module or ""
        if n.level:
            package = mod if path.endswith("/__init__.py") else mod.rpartition(".")[0]
            parts = package.split(".")
            require(package and n.level <= len(parts), "Beyond package")
            origin = ".".join(parts[: len(parts) - n.level + 1] + ([origin] if origin else []))
        if origin.partition(".")[0] not in self.index:
            for a in n.names:
                require(not n.level and a.name != "*", "Missing local or unknown wildcard")
                self.write(
                    path, path, a, a.asname or a.name, "external:" + origin + "." + a.name, "import"
                )
            return
        source = self.load(origin, path, n, depth)
        provider = self.env[source]
        wildcard = n.names[0].name == "*"
        if wildcard:
            keys = self.public.get(source, [k for k in provider if not k.startswith("_")])
            require(len(keys) <= 64, "Wide wildcard")
            members = [(k, k, n) for k in keys]
        else:
            members = [(a.name, a.asname or a.name, a) for a in n.names]
        for key, _, _site in members:
            if key not in provider:
                require(source.endswith("/__init__.py"), "Missing export")
                self.load(origin + "." + key, path, n, depth)
        for key, local, token in members:
            require(key in provider, "Absent after package initialization")
            self.write(path, path, token, local, provider[key], "wildcard" if wildcard else "from")


def resolve(files, consumer_path, *, revision="head"):
    try:
        ctx = Timeline(files, revision)
        identity = module_name(consumer_path)
        # A direct submodule request has no in-repository importer. Do not
        # invent a publication site for it.
        if "." in identity and identity.rpartition(".")[0] in ctx.index:
            parent = identity.rpartition(".")[0]
            ctx.load(parent)
            if consumer_path not in ctx.env:
                ctx.load(identity)
        else:
            ctx.load(identity)
        require(ctx.index.get(identity) == consumer_path, "Mismatched path")
        return Namespace(MappingProxyType(ctx.env[consumer_path].copy()), tuple(ctx.events))
    except (RecursionError, SyntaxError, KeyError, TypeError, IndexError) as exc:
        raise ValueError("Unsupported import graph") from exc

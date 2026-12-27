"""Source-ordered namespace events. A binding fact is never a startup or execution claim.

Only the independently checked flat subset can authorize an inherited withdrawal.
All other shapes require the original recommendation, even if the final alias resolves.
"""

import ast
from dataclasses import dataclass
from types import SimpleNamespace

from codeimpact.real_evaluate import canonical_hash, require
from scripts import atlas_isolation as isolation
from scripts.atlas_core import DECLINE, SIDES, Context, Revision, module, span
from scripts.horizon_scope import block


@dataclass(frozen=True)
class Bindings:
    names: dict[str, str]
    events: tuple[dict, ...]


def transition(path, site, kind, name, local, origin):
    return dict(path=path, site=span(site), kind=kind, name=name, local=local, origin=origin)


def simple(path, stmt):
    if isinstance(stmt, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
        key = stmt.name
    elif (
        isinstance(stmt, ast.Assign)
        and len(stmt.targets) == 1
        and isinstance(stmt.targets[0], ast.Name)
    ):
        key = stmt.targets[0].id
    else:
        raise ValueError("Conditional or unsupported initialization")
    require(not key.startswith("__"), "Dynamic module attributes")
    return key, path + "::" + key


def external(stmt, alias):
    if isinstance(stmt, ast.Import) and alias.name in isolation.MODULES:
        return "external:" + alias.name
    if (
        isinstance(stmt, ast.ImportFrom)
        and not stmt.level
        and alias.name in isolation.EXPORTS.get(stmt.module, set())
    ):
        return "external:" + stmt.module + "." + alias.name
    return None


class Loader:
    def __init__(self, rev):
        self.rev = rev
        self.loading = set()
        self.loaded = {}
        self.public = {}
        self.events = []
        self.steps = 0

    def locate(self, name):
        root = name.replace(".", "/")
        matches = [p for p in (root + ".py", root + "/__init__.py") if p in self.rev.files]
        require(len(matches) == 1, "Missing or competing module")
        return matches[0]

    def put(self, path, site, kind, key, local, origin):
        require(
            len(self.events) < 512 and not local.startswith("__"), "Binding limit or reserved alias"
        )
        env = self.loaded[path]
        # Attribute assignment on successful child load is an implicit overwrite.
        require(kind == "child" or env.get(local, origin) == origin, "Competing bindings")
        env[local] = origin
        self.events.append(transition(path, site, kind, key, local, origin))

    def load(self, name, site=None):
        self.steps += 1
        require(self.steps <= 256 and len(self.loading) < 12, "Import limit")
        path = self.locate(name)
        require(path not in self.loading, "Partial module initialization")
        if path in self.loaded:
            return path
        parent, _, leaf = name.rpartition(".")
        if parent:
            package = self.locate(parent)
            require(package.endswith("/__init__.py"), "Namespace package")
            if package not in self.loaded:
                self.load(parent, site)
                if path in self.loaded:
                    return path
        self.loading.add(path)
        self.loaded[path] = {}
        components = name.split(".")
        if not path.endswith("/__init__.py"):
            components.pop()
        block(self.rev.tree(path))
        for stmt in self.rev.tree(path).body:
            if (
                isinstance(stmt, ast.Expr)
                and isinstance(stmt.value, ast.Constant)
                and isinstance(stmt.value.value, str)
            ):
                continue
            if (
                isinstance(stmt, ast.Assign)
                and len(stmt.targets) == 1
                and isinstance(stmt.targets[0], ast.Name)
                and stmt.targets[0].id == "__all__"
            ):
                require(
                    path not in self.public
                    and isinstance(stmt.value, (ast.List, ast.Tuple))
                    and len(stmt.value.elts) <= 64,
                    "Dynamic exports",
                )
                self.public[path] = []
                for x in stmt.value.elts:
                    require(
                        isinstance(x, ast.Constant)
                        and isinstance(x.value, str)
                        and x.value.isidentifier()
                        and x.value not in self.public[path],
                        "Conflicting exports",
                    )
                    self.public[path].append(x.value)
            elif isinstance(stmt, (ast.Import, ast.ImportFrom)):
                self.imports(path, stmt, components)
            else:
                key, origin = simple(path, stmt)
                require(key not in self.loaded[path], "Repeated or competing declaration")
                if isinstance(stmt, ast.Assign):
                    if isinstance(stmt.value, ast.Name):
                        origin = self.loaded[path][stmt.value.id]
                    else:
                        require(
                            isinstance(stmt.value, ast.Constant)
                            or ast.unparse(stmt.value) in {"TypeVar('T')", "ThreadPoolExecutor()"},
                            "Unsupported assignment",
                        )
                self.put(path, stmt, "declaration", key, key, origin)
        require(set(self.public.get(path, ())) <= self.loaded[path].keys(), "Unavailable export")
        self.loading.remove(path)
        if parent and site is not None:
            self.put(package, site, "child", leaf, leaf, module(path))
        return path

    def imports(self, path, stmt, components):
        for a in stmt.names:
            ext = external(stmt, a)
            if ext:
                require(
                    not any(
                        p.split("/")[0].removesuffix(".py") == ext.split(":")[1].split(".")[0]
                        for p in self.rev.files
                    ),
                    "External import shadow",
                )
                self.put(path, a, "import", a.name, a.asname or a.name, ext)
            elif isinstance(stmt, ast.Import):
                origin = self.load(a.name, a)
                root = a.name.partition(".")[0]
                self.put(
                    path,
                    a,
                    "import",
                    a.name,
                    a.asname or root,
                    module(origin if a.asname else self.locate(root)),
                )
            else:
                base = stmt.module or ""
                if stmt.level:
                    require(stmt.level <= len(components), "Beyond root")
                    base = ".".join(
                        components[: len(components) + 1 - stmt.level] + ([base] if base else [])
                    )
                if not stmt.module and self.locate(base) == path and a.name != "*":
                    if a.name not in self.loaded[path]:
                        self.load(base + "." + a.name, a)
                    origin = path
                else:
                    origin = self.load(base, a)
                env = self.loaded[origin]
                if a.name == "*":
                    require(origin != path, "Cycle")
                    for key in self.public.get(origin, [k for k in env if not k.startswith("_")]):
                        self.put(path, a, "star", key, key, env[key])
                else:
                    if a.name not in env:
                        self.load(base + "." + a.name, a)
                    self.put(path, a, "import", a.name, a.asname or a.name, env[a.name])


def resolve(files, path):
    try:
        loader = Loader(Revision(SimpleNamespace(files=files), {}, None))
        name = path.removesuffix(".py").removesuffix("/__init__").replace("/", ".")
        require(loader.load(name) == path, "Ambiguous root")
        return Bindings(loader.loaded[path], tuple(loader.events))
    except DECLINE as exc:
        raise ValueError(str(exc)) from exc


def certificate(ctx, sid, target):
    """Additional obligation on an authenticated Atlas isolation certificate."""
    out = {}
    path = sid.partition("::")[0]
    edited = target.partition("::")[0]
    init = edited.split("/")[0] + "/__init__.py"
    for key, side in SIDES:
        rev = getattr(ctx, key)
        result = resolve(rev.files, path)
        events = result.events
        children = {e["name"] for e in events if e["kind"] == "child" and e["path"] == init}
        providers = []
        for e in events:
            if e["path"] != path or e["kind"] != "import" or e["origin"].startswith("external:"):
                continue
            require(
                e["name"] not in children, "Implicit child binding competes with a package export"
            )
            origin = e["origin"]
            require(
                origin.partition("::")[0] != edited
                and isinstance(rev.node(origin), ast.FunctionDef),
                "Competing provider",
            )
            providers.append(e)
        require(providers and children and len(providers) <= 32, "Missing named providers or limit")
        out[side] = dict(events=list(events), providers=providers)
    return out


def flat(rev, path, edited):
    """Independent verifier. Enumerate the sealed flat grammar, without Loader.

    Build the complete provider relation, including implicit children *before*
    testing any alias. Reject all overlaps even where the last binding wins.
    """
    parent = edited.partition("/")[0]
    init = parent + "/__init__.py"
    siblings = {p for p in rev.files if p.startswith(parent + "/") and p != init}
    require(
        edited in siblings and len(siblings) <= 16, "Missing changed child or excessive package"
    )
    names = {p[len(parent) + 1 : -3] for p in siblings}
    events = []
    public = {}
    pending = set(siblings)
    providers = []
    loaded = False
    for p in sorted({path, init, *siblings}):
        block(rev.tree(p))
    for stmt in isolation.body(rev.tree(path)):
        if isinstance(stmt, ast.ClassDef):
            events.append(
                transition(path, stmt, "declaration", stmt.name, stmt.name, path + "::" + stmt.name)
            )
            continue
        if isinstance(stmt, ast.Import):
            for a in stmt.names:
                require(not a.asname and a.name in {"time", "unittest"}, "Unverified external")
                events.append(transition(path, a, "import", a.name, a.name, "external:" + a.name))
            continue
        require(
            isinstance(stmt, ast.ImportFrom) and stmt.module == parent and not stmt.level,
            "Unverified test binding",
        )
        for alias in stmt.names:
            require(alias.name not in names, "Implicit child conflict")
        if not loaded:
            loaded = True
            for star in isolation.body(rev.tree(init)):
                require(
                    isinstance(star, ast.ImportFrom)
                    and not star.level
                    and star.module
                    and len(star.names) == 1
                    and star.names[0].name == "*",
                    "Facade not closed",
                )
                source = star.module.replace(".", "/") + ".py"
                require(source in pending, "Incomplete or repeating wildcard")
                pending.remove(source)
                decls = isolation.declarations(rev.tree(source))
                for n, v in decls.items():
                    if isinstance(v, (ast.Import, ast.ImportFrom)):
                        alias = next(a for a in v.names if a.name == n)
                        origin = external(v, alias)
                        require(origin, "External provider")
                        event = transition(source, alias, "import", n, n, origin)
                    else:
                        event = transition(source, v, "declaration", n, n, source + "::" + n)
                    events.append(event)
                leaf = star.module.split(".")[-1]
                events.append(transition(init, star.names[0], "child", leaf, leaf, module(source)))
                for n, v in decls.items():
                    if n.startswith("_"):
                        continue
                    origin = source + "::" + n
                    if isinstance(v, (ast.Import, ast.ImportFrom)):
                        origin = external(v, next(a for a in v.names if a.name == n))
                    require(
                        n not in names and public.get(n, origin) == origin,
                        "Competing child or definition",
                    )
                    public[n] = origin
                    events.append(transition(init, star.names[0], "star", n, n, origin))
        for a in stmt.names:
            origin = public[a.name]
            require(
                not origin.startswith(("external:", edited + "::"))
                and isinstance(rev.node(origin), ast.FunctionDef),
                "Provider reaches changed namespace",
            )
            event = transition(path, a, "import", a.name, a.asname or a.name, origin)
            providers.append(event)
            events.append(event)
    require(
        not pending and providers and len(providers) <= 32 and len(events) <= 512,
        "Unclosed package",
    )
    return dict(events=events, providers=providers)


def validate(ctx, sid, target, proof):
    try:
        expected = {
            s: flat(getattr(ctx, k), sid.partition("::")[0], target.partition("::")[0])
            for k, s in SIDES
        }
        require(
            canonical_hash(proof) == canonical_hash(expected),
            "Detached namespace or incomplete provider set",
        )
    except DECLINE as exc:
        raise ValueError(f"Package veto: {exc}") from exc


def probe():
    from scripts import review_atlas as prior

    original = prior.reproduce()
    reasons = []
    for fn, args in ((certificate, ()), (validate, ({},))):
        try:
            fn(Context(prior.example()), prior.TEST, prior.TARGET, *args)
        except ValueError as exc:
            reasons.append(str(exc))
    require(len(reasons) == 2 and all("child" in s for s in reasons), "Unsafe package exclusion")
    return dict(prior=original, veto=True, reason=" / ".join(reasons))


if __name__ == "__main__":
    import json

    print(json.dumps(probe(), indent=2))

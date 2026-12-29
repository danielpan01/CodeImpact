"""Rebuild the bounded import request from source without using the forward loader."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import span


def plain_function(node, module):
    require(
        not node.args.defaults
        and not any(node.args.kw_defaults)
        and not node.returns
        and not getattr(node, "type_params", ())
        and all(not arg.annotation for arg in ast.walk(node.args) if isinstance(arg, ast.arg))
        and (
            not node.decorator_list
            or module
            and [ast.unparse(d) for d in node.decorator_list] == ["pytest.fixture"]
        ),
        "Active function definition",
    )


def reconstruct(files, entry, side):
    """Read each request twice for from-imports: load all children, then take exports."""
    require(
        side in ("base", "head")
        and entry in files
        and "/" not in entry
        and len(files) <= 32
        and sum(map(len, files.values())) <= 150000,
        "Unsupported entry or size",
    )
    routes = {}
    for path in sorted(files):
        parts = path.removesuffix(".py").split("/")
        require(
            path.endswith(".py") and all(p.isidentifier() for p in parts) and parts[0] != "src",
            "Unsupported module path",
        )
        if parts[-1] == "__init__":
            parts.pop()
        name = ".".join(parts)
        require(name and name not in routes, "Ambiguous module")
        routes[name] = path

    names = {}
    pending = set()
    steps = []
    nodes = 0

    def record(owner, path, node, action, **fields):
        require(len(steps) < 1024, "Event budget")
        steps.append(
            dict(
                step=len(steps),
                revision=side,
                owner=owner,
                site_file=path,
                site=span(node),
                action=action,
                **fields,
            )
        )

    def bind(owner, path, node, action, key, value):
        require(not key.startswith("__"), "Unsupported binding")
        record(owner, path, node, action, key=key, previous=names[owner].get(key), value=value)
        names[owner][key] = value

    def request(mod, owner, stmt):
        path = routes[mod]
        source = None
        if isinstance(stmt, ast.ImportFrom):
            source = "." * stmt.level + (stmt.module or "")
        require(
            len(stmt.names) <= 64 and all(a.name != "*" for a in stmt.names), "Unsupported request"
        )
        record(
            owner,
            path,
            stmt,
            "request",
            source=source,
            members=[[a.name, a.asname] for a in stmt.names],
        )
        if source is None:
            for a in stmt.names:
                root = a.name.split(".")[0]
                if a.name == "pytest" and root not in routes:
                    value = "external:pytest"
                else:
                    load(a.name, path, stmt)
                    chosen = root
                    if a.asname:
                        for suffix in a.name.split(".")[1:]:
                            child = chosen + "." + suffix
                            require(
                                names[routes[chosen]][suffix] == routes[child] + "::<module>",
                                "Dotted alias has a different provider",
                            )
                            chosen = child
                    value = routes[chosen] + "::<module>"
                bind(owner, path, a, "import", a.asname or root, value)
            return
        if stmt.level:
            base = mod.split(".")
            if not path.endswith("/__init__.py"):
                base.pop()
            require(len(base) >= stmt.level, "Outside package")
            for _ in range(stmt.level - 1):
                base.pop()
            if stmt.module:
                base.append(stmt.module)
            source = ".".join(base)
        provider = load(source, path, stmt)
        for a in stmt.names:
            if a.name not in names[provider]:
                require(provider.endswith("/__init__.py"), "Missing export")
                load(source + "." + a.name, path, stmt)
        for a in stmt.names:
            bind(owner, path, a, "from", a.asname or a.name, names[provider][a.name])

    def body(mod, scope, statements):
        path = routes[mod]
        for n in statements:
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                request(mod, scope, n)
            elif isinstance(n, ast.Pass) or (
                isinstance(n, ast.Expr)
                and isinstance(n.value, ast.Constant)
                and isinstance(n.value.value, str)
            ):
                continue
            elif isinstance(n, ast.ClassDef):
                require(
                    scope == path
                    and not (
                        n.bases or n.keywords or n.decorator_list or getattr(n, "type_params", ())
                    ),
                    "Unsupported class",
                )
                cls = path + "::" + n.name
                names[cls] = {}
                body(mod, cls, n.body)
                bind(path, path, n, "define", n.name, cls)
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                plain_function(n, scope == path)
                if scope == path:
                    bind(path, path, n, "define", n.name, path + "::" + n.name)
            elif scope == path and isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant):
                [target] = n.targets
                require(isinstance(target, ast.Name), "Indirect store")
                bind(path, path, n, "store", target.id, "value:" + path + "::" + target.id)
            else:
                raise ValueError("Unsupported initialization")

    def load(mod, caller=None, stmt=None):
        nonlocal nodes
        require(
            mod in routes and mod not in pending and len(pending) < 12, "Absent or partial module"
        )
        path = routes[mod]
        if path in names:
            return path
        parent, _, child = mod.rpartition(".")
        if parent:
            require(parent in routes and routes[parent].endswith("/__init__.py"), "Package layout")
            if routes[parent] not in names:
                load(parent, caller, stmt)
            if path in names:
                return path
        names[path] = {}
        pending.add(mod)
        tree = ast.parse(files[path])
        for part in ast.walk(tree):
            nodes += 1
            require(
                nodes <= 30000 and not isinstance(part, (ast.Global, ast.Nonlocal, ast.NamedExpr)),
                "Cross-scope write or syntax budget",
            )
        body(mod, path, tree.body)
        pending.remove(mod)
        if parent:
            bind(routes[parent], caller, stmt, "publish", child, path + "::<module>")
        return path

    load(entry[:-3])
    return steps, names


def verify_trace(files, entry, side, supplied):
    expected, names = reconstruct(files, entry, side)
    require(canonical_hash(supplied) == canonical_hash(expected), "Import event mismatch")
    return names


def _needs_events(files):
    """No import anywhere beneath a class means the frozen resolver suffices."""
    for text in files.values():
        todo = [(ast.parse(text), False)]
        while todo:
            n, inside = todo.pop()
            if inside and isinstance(n, (ast.Import, ast.ImportFrom)):
                return True
            todo.extend(
                (child, inside or isinstance(n, ast.ClassDef)) for child in ast.iter_child_nodes(n)
            )
    return False


def _binding(files, site, names):
    entry = site["entry"]
    [call] = [
        n
        for n in ast.walk(ast.parse(files[entry]))
        if isinstance(n, ast.Call) and span(n) == site["allocation"]
    ]
    fn = call.func
    if isinstance(fn, ast.Name):
        return names[entry][fn.id]
    require(isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name), "Unknown call")
    provider = names[entry][fn.value.id]
    require(provider.endswith("::<module>"), "Unknown owner")
    return names[provider.split("::")[0]][fn.attr]


def audit(pair, sid, row, proof, *, cut, bindings, revisions, extra):
    """Recheck a single claim from an already validated parent. No decision cache."""
    from scripts import horizon_callable, horizon_package, prism_guard, prism_verify
    from scripts.atlas_core import SIDES, Context, check_sites

    prism_guard.runner(pair, extra, revisions)
    expected = dict(test=sid, claim=canonical_hash(row), commits={})
    for key, _ in SIDES:
        files = getattr(pair, key).files
        require(len({prism_guard._module(p) for p in files}) == len(files), "Ambiguous layout")
        expected["commits"][key] = revisions[key]["receipt"]["commit"]["sha"]
    ctx = Context(pair)
    target = row["before"]["target"]
    details = {}
    if cut:
        require(row["kind"] == "isolation" and row["action"] == "exclude", "Wrong exclusion")
        check_sites(ctx, sid, row)
        for key, _ in SIDES:
            require(not _needs_events(getattr(pair, key).files), "Class import outside flat cut")
        horizon_package.validate(ctx, sid, target, bindings)
        expected["bindings"] = bindings
    else:
        horizon_callable.validate(ctx, sid, target, row)
        expected.update(sites={}, events={})
        for key, phase in SIDES:
            rev = getattr(ctx, key)
            site = prism_verify._receiver(rev, sid, row[phase])
            expected["sites"][key] = site
            observed = site["receiver"]
            if _needs_events(rev.files):
                steps, names = reconstruct(rev.files, site["entry"], key)
                expected["events"][key] = steps
                observed = _binding(rev.files, site, names)
            details[key] = dict(expected=site["receiver"], observed=observed)
    require(canonical_hash(proof) == canonical_hash(expected), "Missing or inconsistent proof")
    return details


def project(pair, old, order, categories, additions, cuts, proofs, *, revisions, extra):
    """Restrict a verified combined order. A veto cannot establish non-dependence."""
    from scripts.atlas_core import DECLINE

    require(
        len(order) == len(categories)
        and set(order) == set(categories)
        and additions.keys() == {s for s in order if categories[s] == "callable"}
        and cuts.keys() <= set(old.order) - set(order)
        and not additions.keys() & set(old.order),
        "Unrelated or missing claims",
    )
    retained = list(order)
    kinds = categories.copy()
    checks = {}
    for sid in sorted(additions.keys() | cuts.keys()):
        cut = sid in cuts
        try:
            row, bindings = cuts[sid] if cut else (additions[sid], None)
            details = audit(
                pair,
                sid,
                row,
                proofs.get(sid),
                cut=cut,
                bindings=bindings,
                revisions=revisions,
                extra=extra,
            )
            changed = any(v["observed"] != v["expected"] for v in details.values())
            result = dict(bindings=details, reason="replaced export" if changed else "verified")
        except DECLINE as exc:
            changed = True
            result = dict(reason="unsupported", detail=str(exc))
        checks[sid] = result
        if not changed:
            result["action"] = "keep"
        elif cut:
            result["action"] = "restore"
            earlier = set(old.order[: old.order.index(sid)])
            index = max((i + 1 for i, s in enumerate(retained) if s in earlier), default=0)
            retained.insert(index, sid)
            kinds[sid] = old.evidence[sid]
        else:
            result["action"] = "withhold"
            retained.remove(sid)
            del kinds[sid]
    return dict(order=retained, categories=kinds, checks=checks)

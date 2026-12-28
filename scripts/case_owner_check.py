"""Check case-owner-v1 from the use back. No inference imports or cached facts."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import case_owner_contract as spec
from scripts import prism_process_check
from scripts.atlas_core import DECLINE, span


def _name(owner, source):
    prefix = owner.name.strip("_")  # A class of only underscores disables mangling.
    if prefix and source[:2] == "__" and source[-2:] != "__":
        return "_" + owner.name.lstrip("_") + source
    return source


def _lineage(root, which):
    definitions = {}
    for key, stmt, alias in spec.bindings(root):
        if type(stmt) is ast.ClassDef and stmt.bases:
            # Establish the *earlier* source node required for this base,
            # never accepting a dotted import merely on string equality.
            base = stmt.bases[0]
            if type(base) is ast.Name:
                decl, item = definitions.get(base.id, (None, None))
                valid = (
                    base.id == "object"
                    or type(decl) is ast.ClassDef
                    or type(decl) is ast.ImportFrom
                    and decl.module == "unittest"
                    and item.name == "TestCase"
                )
            else:
                valid = False
                if type(base) is ast.Attribute and type(base.value) is ast.Name:
                    decl, item = definitions.get(base.value.id, (None, None))
                    valid = (
                        type(decl) is ast.Import
                        and item.name == "unittest"
                        and base.attr == "TestCase"
                    )
            require(valid, "Unresolved base")
        definitions[key] = stmt, alias
    current = definitions.get(which, (None, None))[0]
    require(type(current) is ast.ClassDef, "Missing receiver")
    mro = []
    while type(current) is ast.ClassDef:
        require(len(mro) < spec.DEPTH, "Inheritance bound")
        mro.append(current)
        if not current.bases:
            return mro, False
        base = current.bases[0]
        if type(base) is ast.Attribute:
            return mro, True
        if base.id == "object":
            return mro, False
        current = definitions[base.id][0]
    return mro, True


def _last_assignment(fn, owner, key):
    # Inspect assignment targets, not every attribute with Store context.
    # Only the authenticated stdlib bodies can have control flow here.
    limit = fn.end_lineno + 1
    if fn.name == "run":
        [limit] = [
            e.lineno
            for e in ast.walk(fn)
            if type(e) is ast.Expr
            and type(e.value) is ast.Call
            and ast.unparse(e.value.func) == "self._callTestMethod"
        ]
    return max(
        (
            a
            for s in ast.walk(fn)
            if type(s) is ast.Assign and s.lineno < limit
            for a in s.targets
            if type(a) is ast.Attribute
            and type(a.value) is ast.Name
            and a.value.id == fn.args.args[0].arg
            and _name(owner, a.attr) == key
        ),
        key=lambda a: (a.lineno, a.col_offset),
        default=None,
    )


def _members(cls):
    for node in cls.body:
        if type(node) is ast.FunctionDef:
            flavor = "method"
            if node.decorator_list:
                flavor = "class" if node.decorator_list[0].id == "classmethod" else "static"
            yield _name(cls, node.name), flavor, node
        elif type(node) is ast.Assign:
            target = node.targets[0]
            yield _name(cls, target.id), "value", target


def _nearest(classes, method):
    for owner in classes:
        for node in reversed(owner.body):
            if isinstance(node, ast.FunctionDef) and node.name == method:
                return owner, node
    return None


def _check(request, files, query, mro, library):
    framed = library is not None
    key = _name(mro[0], query.member)
    ancestry = list(reversed(mro))
    reserved = set()
    if framed:
        require(not spec.shadow(files), "Local unittest")
        [framework] = [c for c in library.body if type(c) is ast.ClassDef and c.name == "TestCase"]
        reserved = {
            m.name for m in framework.body if type(m) is ast.FunctionDef and m.name != "setUp"
        }
    definitions = []
    for cls in ancestry:
        for name, kind, node in _members(cls):
            if name in ("__init__", "__init_subclass__") or framed and name == "setUp":
                require(kind != "value", "Invalid setup")
                spec.simple_writer(node)
                if name == "setUp":
                    require(
                        not any(
                            type(s) is ast.Assign and s.targets[0].attr in reserved | {"setUp"}
                            for s in node.body
                        ),
                        "Setup replaces framework method",
                    )
            require(name not in reserved, "Framework override")
            if name == key:
                definitions.append([cls.name, kind, span(node)])

    # Reconstruct every applicable writer, even when an instance hit ends
    # the actual search early. Keep this audit trail in chronological order.
    hooks = []
    phases = []
    for i, cls in enumerate(mro):
        parents = mro[i + 1 :] + ([framework] if framed else [])
        active = _nearest(parents, "__init_subclass__")
        hooks.append(active)
        if active:
            owner, fn = active
            phases.insert(
                0, spec.phase(spec.CASE if framed else query.path, cls.name, owner.name, fn)
            )
    entry = []
    if query.instance:
        if framed:
            entry = [
                _nearest(mro + [framework], "setUp"),
                _nearest([framework], "run"),
                _nearest([framework], "__init__"),
            ]
        elif init := _nearest(mro, "__init__"):
            entry = [init]
        for owner, fn in reversed(entry):
            origin = spec.CASE if framed and owner is framework else query.path
            phases.append(spec.phase(origin, mro[0].name, owner.name, fn))

    def winner():
        # Only non-data descriptors and inert values are admitted. The last
        # instance store shadows every such descriptor, including inherited ones.
        for owner, fn in entry:
            site = _last_assignment(fn, owner, key)
            if site:
                return ("instance-write", query.receiver, owner.name + "." + fn.name, site)
        for cls, creation in zip(mro, hooks, strict=True):
            if creation:
                origin, fn = creation
                site = _last_assignment(fn, origin, key)
                if site:
                    return ("class-write", cls.name, origin.name + "." + fn.name, site)
            for name, kind, node in reversed(list(_members(cls))):
                if name == key:
                    return (kind, cls.name, cls.name + "." + key, node)
        return None

    return spec.record(request, key, ancestry, framed, definitions, phases, winner())


def _rebuild(files, side, query, root=None, pinned=None):
    request = spec.header(files, side, query)
    try:
        mro, framed = _lineage(root or spec.module(files, query.path), query.receiver)
    except DECLINE as exc:
        return spec.reject(request, str(exc))
    library = (pinned or spec.framework()) if framed else None
    try:
        return _check(request, files, query, mro, library)
    except ValueError as exc:
        return spec.reject(request, str(exc))


def verify_lookup(files, side, query, proof):
    require(
        canonical_hash(_rebuild(files, side, query)) == canonical_hash(proof),
        "Invalid lookup certificate",
    )


def _audit_side(files, rev, sid, details):
    # The prior independent checker has just reconstructed every step, including
    # the call arguments, the sole static helper and its class-qualified read.
    path, qual = sid.split("::")
    cls, test = qual.split(".")
    steps = details["steps"]
    try:
        root = spec.module(files, path, launcher=True)
    except DECLINE as exc:
        q = spec.Query(path, cls, test)
        return spec.reject(spec.header(files, rev, q), str(exc)), False
    [owner] = [c for c in root.body if type(c) is ast.ClassDef]
    [helper] = [f for f in owner.body if type(f) is ast.FunctionDef and f.decorator_list]
    [vector] = [
        a for a in owner.body if type(a) is ast.Assign and span(a.value) == steps[1]["site"]
    ]
    require(steps[4]["symbol"] == path + "::" + cls + "." + helper.name, "Wrong launcher")
    evidence = {"invocation": steps[3]["site"]}
    valid = True
    pinned = spec.framework()
    for role, name, kind, site in (
        ("helper", helper.name, "static", span(helper)),
        ("vector", vector.targets[0].id, "value", span(vector.targets[0])),
        ("test", test, "method", steps[0]["site"]),
    ):
        q = spec.Query(path, cls, name, role != "vector")
        row = _rebuild(files, rev, q, root, pinned)
        evidence[role] = row
        if (
            row["kind"] != kind
            or row["owner"] != cls
            or row["site"] != site
            or row["framework"] != spec.FRAMEWORK
        ):
            valid = False
    [body] = [f for f in owner.body if type(f) is ast.FunctionDef and f.name == test]
    names = {_name(owner, body.args.args[0].arg): body.args.args[0].arg}
    for token in ast.walk(body):
        if type(token) is ast.Name:
            if names.setdefault(_name(owner, token.id), token.id) != token.id:
                evidence["blocked"] = "Private name conflict"
    if _name(owner, cls) != cls:
        evidence["blocked"] = "Private name conflict"
    return evidence, valid and "blocked" not in evidence


def verify(pair, order, categories, claims, result):
    """Verify a projection over a separately authenticated Meridian parent."""
    try:
        require(len(order) == len(categories) and set(order) == categories.keys(), "Invalid parent")
        expected = {}
        rejected = set()
        for sid, kind in categories.items():
            if kind != "script":
                continue
            claim = claims[sid]
            require(
                set(claim) == {"action", "kind", "assumptions", "before", "after"}
                and claim["kind"] == "script"
                and claim["action"] == "add"
                and claim["assumptions"] == ["python-script-v1"],
                "Unverified assumption",
            )
            target = claim["before"]["target"]
            check = {"claim": canonical_hash(claim)}
            operations = []
            for rev, label in (("head", "after"), ("base", "before")):
                files = getattr(pair, rev).files
                details = claim[label]
                operations.append(
                    prism_process_check.side(files, None, sid, target, "script", details)
                )
                check[rev], ok = _audit_side(files, rev, sid, details)
                if not ok:
                    rejected.add(sid)
            require(operations[0] != operations[1], "No edit")
            check["retained"] = sid not in rejected
            expected[sid] = check
        remaining = [s for s in order if s not in rejected]
        wanted = dict(
            version=spec.VERSION,
            checks=expected,
            order=remaining,
            categories={s: categories[s] for s in remaining},
        )
        require(canonical_hash(wanted) == canonical_hash(result), "Invalid ownership projection")
    except DECLINE as exc:
        raise ValueError(f"Ownership proof: {exc}") from exc

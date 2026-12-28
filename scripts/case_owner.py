"""Offline correction for inherited script additions. Accumulate writes in time order."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import case_owner_contract as spec
from scripts.atlas_core import DECLINE, only, span


def _key(cls, name):
    if name.startswith("__") and not name.endswith("__") and cls.lstrip("_"):
        return "_" + cls.lstrip("_") + name
    return name


def _classes(tree, receiver):
    # Bind bases when the class statement is seen. A later declaration cannot
    # supply an earlier base. No mixins or application-defined metaclasses.
    names = {"object": None}
    parents = {}
    for name, value, alias in spec.bindings(tree):
        if isinstance(value, ast.Import):
            value = alias.name if "." not in alias.name else "<dotted import>"
        elif isinstance(value, ast.ImportFrom):
            value = value.module + "." + alias.name
        if isinstance(value, ast.ClassDef):
            parent = None
            if value.bases:
                base = only(value.bases)
                if isinstance(base, ast.Name):
                    require(base.id in names, "Unresolved base")
                    parent = names[base.id]
                else:
                    require(
                        isinstance(base, ast.Attribute)
                        and isinstance(base.value, ast.Name)
                        and names.get(base.value.id) == "unittest"
                        and base.attr == "TestCase",
                        "Unresolved base",
                    )
                    parent = "unittest.TestCase"
                require(
                    parent is None
                    or isinstance(parent, ast.ClassDef)
                    or parent == "unittest.TestCase",
                    "Unresolved base",
                )
            parents[value] = parent
        names[name] = value
    leaf = names.get(receiver)
    require(isinstance(leaf, ast.ClassDef), "Missing receiver")
    chain = []
    while isinstance(leaf, ast.ClassDef):
        require(len(chain) < spec.DEPTH, "Inheritance bound")
        chain.insert(0, leaf)
        leaf = parents[leaf]
    return chain, leaf == "unittest.TestCase"


def _writes(fn):
    """Direct receiver stores, including TestCase's successful method lookup arm."""
    param = fn.args.args[0].arg
    end = float("inf")
    if fn.name == "run":
        end = only(
            x
            for x in ast.walk(fn)
            if isinstance(x, ast.Call)
            and isinstance(x.func, ast.Attribute)
            and x.func.attr == "_callTestMethod"
        ).lineno
    return sorted(
        (
            x
            for x in ast.walk(fn)
            if isinstance(x, ast.Attribute)
            and isinstance(x.ctx, ast.Store)
            and isinstance(x.value, ast.Name)
            and x.value.id == param
            and x.lineno < end
        ),
        key=span,
    )


def _resolve(request, files, query, chain, library):
    runner = library is not None
    key = _key(query.receiver, query.member)
    hook = init = setup = None
    guarded = set()
    if runner:
        require(not spec.shadow(files), "Local unittest")
        cls = only(n for n in library.body if isinstance(n, ast.ClassDef) and n.name == "TestCase")
        methods = {f.name: f for f in cls.body if isinstance(f, ast.FunctionDef)}
        guarded = set(methods) - {"setUp"}
        hook = (cls.name, methods["__init_subclass__"])
    declarations = []
    phases = []
    winner = None
    for cls in chain:
        following = hook
        for node in cls.body:
            if isinstance(node, ast.FunctionDef):
                name = _key(cls.name, node.name)
                kind = "method"
                if node.decorator_list:
                    kind = {"staticmethod": "static", "classmethod": "class"}[
                        only(node.decorator_list).id
                    ]
                if name in ("__init__", "__init_subclass__") or runner and name == "setUp":
                    spec.simple_writer(node)
                    if name == "__init_subclass__":
                        following = (cls.name, node)
                    elif name == "__init__":
                        init = (cls.name, node)
                    else:
                        require(
                            not any(w.attr in methods for w in _writes(node)),
                            "Setup replaces framework method",
                        )
                        setup = (cls.name, node)
            elif isinstance(node, ast.Assign):
                node = only(node.targets)
                name = _key(cls.name, node.id)
                kind = "value"
                require(not (runner and name == "setUp"), "Invalid setup")
            else:
                continue
            require(name not in guarded, "Framework override")
            if name == key:
                declarations.append([cls.name, kind, span(node)])
                winner = (kind, cls.name, cls.name + "." + name, node)
        # A class's own hook only becomes active for a subsequent subclass.
        if hook:
            owner, writer = hook
            phases.append(spec.phase(spec.CASE if runner else query.path, cls.name, owner, writer))
            for site in _writes(writer):
                if _key(owner, site.attr) == key:
                    winner = ("class-write", cls.name, owner + "." + writer.name, site)
        hook = following
    if query.instance:
        before = []
        if runner:
            before = [("TestCase", methods["__init__"]), ("TestCase", methods["run"])]
            before.append(setup or ("TestCase", methods["setUp"]))
        elif init:
            before.append(init)
        for owner, fn in before:
            origin = spec.CASE if runner and fn is methods.get(fn.name) else query.path
            phases.append(spec.phase(origin, query.receiver, owner, fn))
            for site in _writes(fn):
                if _key(owner, site.attr) == key:
                    winner = ("instance-write", query.receiver, owner + "." + fn.name, site)
    return spec.record(request, key, chain, runner, declarations, phases, winner)


def _fact(files, side, query, tree, pinned=None):
    request = spec.header(files, side, query)
    try:
        chain, runner = _classes(tree, query.receiver)
    except ValueError as exc:
        return spec.reject(request, str(exc))
    library = (pinned or spec.framework()) if runner else None
    try:
        return _resolve(request, files, query, chain, library)
    except ValueError as exc:
        return spec.reject(request, str(exc))


def lookup(files, side, query):
    """Diagnostic for a fresh receiver. Establishes ownership only, never delivery."""
    try:
        tree = spec.module(files, query.path)
    except DECLINE as exc:
        return spec.reject(spec.header(files, side, query), str(exc))
    return _fact(files, side, query, tree)


def _launch(files, revision, sid, receipt):
    test = spec.selector(sid)
    try:
        tree = spec.module(files, test.path, launcher=True)
    except DECLINE as exc:
        return spec.reject(spec.header(files, revision, test), str(exc)), False
    owner = only(c for c in tree.body if isinstance(c, ast.ClassDef))
    steps = receipt["steps"]
    method = only(
        f for f in owner.body if isinstance(f, ast.FunctionDef) and span(f) == steps[0]["site"]
    )
    use = only(
        c for c in ast.walk(method) if isinstance(c, ast.Call) and span(c) == steps[3]["site"]
    )
    require(
        isinstance(use.func, ast.Attribute)
        and isinstance(use.func.value, ast.Name)
        and use.func.value.id == only(method.args.args).arg,
        "Detached receiver",
    )
    helper = spec.Query(test.path, owner.name, use.func.attr)
    fn = only(f for f in owner.body if isinstance(f, ast.FunctionDef) and f.name == helper.member)
    activation = only(
        c for c in ast.walk(fn) if isinstance(c, ast.Call) and span(c) == steps[4]["site"]
    )
    read = only(activation.args).left
    require(read.value.id == owner.name, "Detached class")
    vector = spec.Query(test.path, owner.name, read.attr, False)
    binding = only(
        a for a in owner.body if isinstance(a, ast.Assign) and span(a.value) == steps[1]["site"]
    )
    require(
        owner.name == test.receiver
        and method.name == test.member
        and only(binding.targets).id == vector.member
        and steps[4]["symbol"] == test.path + "::" + owner.name + "." + helper.member,
        "Detached launcher",
    )
    pinned = spec.framework()
    facts = {
        k: _fact(files, revision, q, tree, pinned)
        for k, q in (("test", test), ("helper", helper), ("vector", vector))
    }
    facts["invocation"] = span(use)
    # The parent checks distinct spellings. In a class, two different
    # locals can become one slot. The class reference in the static helper
    # must likewise still denote the module's class binding.
    local = {n.id for n in ast.walk(method) if isinstance(n, ast.Name)}
    local.add(use.func.value.id)
    if _key(owner.name, read.value.id) != owner.name or len(
        {_key(owner.name, word) for word in local}
    ) != len(local):
        facts["blocked"] = "Private name conflict"
        return facts, False
    accepted = all(
        facts[k]["kind"] == expected
        and facts[k]["site"] == span(site)
        and facts[k]["owner"] == test.receiver
        and facts[k]["framework"]
        for k, expected, site in (
            ("test", "method", method),
            ("helper", "static", fn),
            ("vector", "value", only(binding.targets)),
        )
    )
    return facts, accepted


def project(pair, order, categories, claims):
    """Apply only to verified Meridian combined and its verified Prism claims."""
    result = dict(version=spec.VERSION, order=[], categories={}, checks={})
    for sid in order:
        if categories[sid] == "script":
            claim = claims[sid]
            check = dict(claim=canonical_hash(claim))
            keep = True
            for rev, key in (("base", "before"), ("head", "after")):
                check[rev], valid = _launch(getattr(pair, rev).files, rev, sid, claim[key])
                keep &= valid
            check["retained"] = keep
            result["checks"][sid] = check
            if not keep:
                continue
        result["order"].append(sid)
        result["categories"][sid] = categories[sid]
    return result

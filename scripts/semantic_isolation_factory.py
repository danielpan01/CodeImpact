"""Bilateral ordered-factory and subclass diagnostics for compound setup.

This layer can establish an individual factory bypass. A setup or registration
effect outside that proof is independently sufficient to retain the test.
"""

import ast

from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit, dotted
from scripts import helper_factory as prior
from scripts.argument_syntax import body, one, site
from scripts.package_formatter import definition, syntax
from scripts.scope_companion import check
from scripts.semantic_isolation_collection import added_test, test_header


def hierarchy(tree, owner):
    """Collect distinct effective setups. A method override cuts just that inheritance."""
    classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
    check(len(classes) <= 12 and owner in classes, "Incomplete test hierarchy")
    found = {}
    for child in classes.values():
        parents = [dotted(b) for b in child.bases]
        if owner not in parents:
            continue
        check(
            parents == [owner]
            and child.lineno > classes[owner].lineno
            and not (child.decorator_list or child.type_params or child.keywords),
            "Multiple inheritance or eager subclass effects",
        )
        declarations = audit(child.body)
        check(all(v == 1 for v in declarations.counts.values()), "Ambiguous subclass method")
        found[child.name] = child
    check(
        not any(dotted(b) in found for cls in classes.values() for b in cls.bases),
        "Nested subclass discovery",
    )
    return found


def unregistered(strings, scope):
    """Resolve keys that might have registered through the metaclass or writer."""
    known = set()
    for tree in scope.trees.values():
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and any(dotted(v) == "name" for v in node.targets):
                if isinstance(node.value, ast.Constant):
                    known.add(node.value.value)
            if (
                isinstance(node, ast.Call)
                and (dotted(node.func) or "").split(".")[-1] == "register"
            ):
                known.add(node.args[0].value)
    return strings - known


def schema_slots(tree, parser):
    """Keep constructor defaults and adapting functions out of schema positions."""
    slots = {}
    for cls in body(tree):
        if not isinstance(cls, ast.ClassDef):
            continue
        slots[cls.name] = set()
        for fn in body(cls):
            if not isinstance(fn, ast.FunctionDef) or fn.name != "__init__":
                continue
            names = [a.arg for a in fn.args.args[1:]]
            for call in ast.walk(fn):
                if not isinstance(call, ast.Call):
                    continue
                if dotted(call.func) == parser.name and len(call.args) == 1:
                    key = dotted(call.args[0])
                    if key in names:
                        slots[cls.name].add(names.index(key))
                if (
                    fn.args.vararg
                    and dotted(call.func) in {"imap", "map"}
                    and [dotted(a) for a in call.args] == [parser.name, fn.args.vararg.arg]
                ):
                    slots[cls.name].add("*")
    return slots


def nested(node, types):
    """Enumerate finite *values*. A mapping key with a prefix is not a schema."""
    pending = [node]
    values = []
    for _ in range(96):
        if not pending:
            return values
        item = pending.pop()
        if isinstance(item, ast.Dict):
            check(None not in item.keys, "Unpacked schema")
            pending.extend(reversed(item.values))
        elif isinstance(item, (ast.Tuple, ast.List)):
            pending.extend(reversed(item.elts))
        elif isinstance(item, ast.Call):
            values.append(item)
            slots = types.get(getattr(item.func, "attr", None), ())
            pending.extend(
                reversed([arg for i, arg in enumerate(item.args) if i in slots or "*" in slots])
            )
        else:
            values.append(item)
    check(False, "Schema enumeration limit")


def policy(scope, base, provider, items, parser):
    """Link the mapping constructor's class-policy read to a dynamic writer."""
    _, _, owner, factory = one(item for item in items if item[0] == "mapping")
    creator = definition(owner, "__init__")
    incoming = {
        one(c.args).id
        for c in ast.walk(creator)
        if isinstance(c, ast.Call) and dotted(c.func) == parser.name
    }
    read = one(
        n
        for n in ast.walk(creator)
        if isinstance(n, ast.Assign)
        and dotted(one(n.targets)) in incoming
        and isinstance(n.value, ast.Attribute)
    )
    writer = one(
        n
        for n in ast.walk(scope.trees[base])
        if isinstance(n, ast.Call)
        and dotted(n.func) == "setattr"
        and len(n.args) == 3
        and dotted(n.args[0]) == owner.name
        and isinstance(n.args[1], ast.Name)
    )
    return dict(
        factory=site(provider, factory),
        reader=site(provider, read),
        writer=site(base, writer),
        policy=read.value.attr,
    )


def companion(edit, condition):
    """An added ordinary test binds a local partial inside its body, not in its header."""
    local, assign, loop = body(edit.method)
    check(
        isinstance(local, ast.FunctionDef)
        and not local.decorator_list
        and not (
            local.args.defaults or local.args.kw_defaults or local.returns or local.type_params
        )
        and not any(a.annotation for a in local.args.args),
        "Eager local function binding",
    )
    wrapped = assign.value
    check(
        isinstance(assign, ast.Assign)
        and isinstance(wrapped, ast.Call)
        and dotted(wrapped.func.func) == edit.imported
        and dotted(one(wrapped.func.args)) == local.name,
        "Unknown wrapper",
    )
    instance = one(wrapped.args)
    check(
        dotted(instance.func) == "partial"
        and dotted(one(instance.args)) == local.name
        and all(isinstance(kw.value, ast.Constant) for kw in instance.keywords),
        "Unknown partial binding",
    )
    value = one(assign.targets).id
    first, direct = loop.iter.elts
    check(
        isinstance(loop, ast.For)
        and dotted(first) == value
        and isinstance(direct, ast.Call)
        and direct.func.attr == condition.name
        and dotted(one(direct.args)) == value,
        "Unknown callable instance",
    )
    return dict(
        kind="wrapped partial",
        function=site(edit.path, local),
        partial=site(edit.path, instance),
        constructor=site(edit.path, direct),
    )


def schema_values(path, fn, helper, known, types, decorators):
    """Candidate schema values, not all constants in a test or its arguments."""
    result = {}
    for n in ast.walk(fn):
        if not isinstance(n, ast.Call) or not isinstance(n.func, ast.Attribute):
            continue
        values = []
        if n.func.attr == helper and n.args:
            values.append(n.args[0])
        if n.func.attr in decorators:
            values.extend(kw.value for kw in n.keywords)
        for root in values:
            for value in nested(root, types):
                if isinstance(value, ast.Constant) and isinstance(value.value, str):
                    kind = (
                        "registered"
                        if value.value in known
                        else "prefix"
                        if value.value.startswith(("+", "?"))
                        else "unknown text"
                    )
                elif isinstance(value, ast.Lambda):
                    kind = "lambda"
                elif isinstance(value, ast.Name) and value.id in {"int", "float", "str", "bool"}:
                    kind = "builtin class"
                elif isinstance(value, ast.Call) and getattr(value.func, "attr", None) in types:
                    kind = "constructed validator"
                else:
                    continue
                steps = result.setdefault(kind, [])
                if len(steps) < 12:
                    steps.append(site(path, value))
    return result


def setup(client, cls, parser, known, items, types):
    fixture = next(
        (n for n in body(cls) if isinstance(n, ast.FunctionDef) and n.name == "setUp"), None
    )
    if not fixture:
        return None
    test_header(fixture, True)
    result = dict(owner=cls.name, site=site(client, fixture), prefixes=[], calls=[])
    target = fixture.args.args[0].arg + "." + parser
    for n in ast.walk(fixture):
        if not isinstance(n, ast.Call) or dotted(n.func) != target:
            continue
        result["calls"].append(site(client, n))
        for value in nested(one(n.args), types):
            if (
                isinstance(value, ast.Constant)
                and isinstance(value.value, str)
                and (value.value.startswith(("+", "?")) and value.value not in known)
            ):
                tests = []
                for kind, fn, _, guard in items:
                    tests.append(dict(factory=fn.name, guard=guard.lineno, kind=kind))
                    if (kind == "required" and value.value.startswith("+")) or (
                        kind == "optional" and value.value.startswith("?")
                    ):
                        break
                result["prefixes"].append(
                    dict(value=value.value, site=site(client, value), ordered_tests=tests)
                )
    return result


def revision(scope, edit, ids, index):
    path = edit.path
    methods, alias, base, provider, parser, common = prior.driver(scope, path, edit.owner)
    labels = prior.search(scope, base, parser, common)
    register = prior.registration(scope, base, provider, labels, common)
    common["registrations"] = []
    items = prior.registry(scope, provider, labels["ROOT"], register, common)
    prior.stable(scope, base, provider, register, labels, common)
    cls = definition(scope.trees[path], edit.owner, ast.ClassDef)
    subclasses = hierarchy(scope.trees[path], edit.owner)
    predicate = one(item for item in items if item[0] in {"routine", "callable"})
    _, factory, condition, guard = predicate
    constructor = definition(condition, "__init__")
    # An ordered walk to an unregistered prefix comes after this test, even
    # when a different factory ultimately accepts the string.
    written = {
        n.attr
        for t in scope.trees.values()
        for n in ast.walk(t)
        if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load)
    }
    values = {
        v.value
        for v in ast.walk(scope.trees[path])
        if isinstance(v, ast.Constant) and isinstance(v.value, str)
    }
    known = values - unregistered(values, scope)
    classes = {edit.owner: cls, **subclasses}
    shared = policy(scope, base, provider, items, parser)
    companion_facts = companion(edit, condition) if index else None
    helper = one(
        n
        for n in methods.values()
        if not n.name.startswith("test_")
        and n.name != "setUp"
        and isinstance(body(n)[0], ast.Assign)
        and isinstance(body(n)[0].value, ast.Call)
        and dotted(body(n)[0].value.func) == n.args.args[0].arg + "." + alias
    )
    decorators = {
        f.name
        for f in scope.trees[base].body
        if isinstance(f, ast.FunctionDef)
        and f.args.kwarg
        and any(
            isinstance(n, ast.Call)
            and dotted(n.func) == parser.name
            and len(n.args) == 1
            and dotted(n.args[0]) == f.args.kwarg.arg
            for n in ast.walk(f)
        )
    }
    types = schema_slots(scope.trees[provider], parser)
    setups = {key: setup(path, t, alias, known, items, types) for key, t in classes.items()}
    definitions = {
        k: {f.name: f for f in body(c) if isinstance(f, ast.FunctionDef)}
        for k, c in classes.items()
    }
    rows = {}
    for sid in ids:
        file, _, qual = sid.partition("::")
        owner, _, method = qual.partition(".")
        if file != path or owner not in classes:
            continue
        fn = definitions[owner][method]
        effective = [owner]
        if owner == edit.owner:
            effective.extend(k for k, c in subclasses.items() if method not in definitions[k])
        applicable = [setups[k] for k in effective if setups[k]]
        markers = [
            site(path, fn),
            common["package_import"],
            *common["stars"],
            *common["exports"],
            common["binding"],
            common["parser_site"],
            common["insertion"],
            common["loop"],
            site(provider, guard.test),
            site(provider, constructor),
            shared["reader"],
            shared["writer"],
            site(path, helper),
            *edit.registration(index),
        ]
        markers.extend(row["site"] for row in applicable)
        markers.extend(m["site"] for row in applicable for m in row["prefixes"])
        evidence = dict(
            sites=markers,
            parser=common["parser"],
            receivers=effective,
            setups=applicable,
            shared_policy=shared,
            added_method=companion_facts,
            schema_values=schema_values(path, fn, helper.name, known, types, decorators),
            factory=provider + "::" + factory.name,
            order=[fn.name for _, fn, _, _ in items],
            direct=[],
            nested_functions=[],
        )
        for node in ast.walk(fn):
            if isinstance(node, ast.Attribute) and node.attr == condition.name:
                evidence["direct"].append(site(path, node))
            if isinstance(node, ast.Lambda):
                evidence["nested_functions"].append(site(path, node))
        if owner == edit.owner:
            try:
                arg = prior.caller(scope, path, owner, methods, alias, fn, written)
                result = prior.dispatch(provider, items, {**common, **arg})
                evidence.update(result)
                markers.extend(
                    [
                        result["helper_site"],
                        result["parse_call"],
                        result["constructor_guard"],
                        result["call"],
                    ]
                )
            except prior.DECLINE:
                pass
        rows[sid] = evidence
    return rows


def factory(projection):
    pair = projection.pair
    path = one(p for p in projection.edits if is_test_file(p))
    check(all(prior.eligible(s.files) for s in (pair.base, pair.head)), "Factory inventory bound")
    try:
        left, right = (syntax(s) for s in (pair.base, pair.head))
        edit = added_test(path, left.trees, right.trees)
        check(
            edit.owner
            and edit.imported == "wraps"
            and edit.imports[0].module == "functools"
            and "functools" not in left.modules,
            "Unsupported companion import",
        )
        before = revision(left, edit, projection.rows, 0)
        after = revision(right, edit, projection.rows, 1)
    except prior.DECLINE:
        check(False, "Ambiguous collection, ordered registration or setup")
    for sid, row in projection.rows.items():
        if sid not in before or sid not in after:
            continue
        a, b = before[sid], after[sid]
        row.update(before=a, after=b)
        if any(side.get("argument") == "function" for side in (a, b)):
            row["reason"] = "A local function selects the edited factory and constructor."
        elif any(side["direct"] for side in (a, b)):
            row["reason"] = "The method independently references the edited constructor."
        elif any(side["schema_values"].get("prefix") for side in (a, b)):
            row["reason"] = "A prefixed schema can pass the edited factory before prefix handling."
        elif any(side["schema_values"].get("lambda") for side in (a, b)):
            row["reason"] = "An embedded local function is a possible independent factory input."
        elif any(f["prefixes"] for side in (a, b) for f in side["setups"]):
            row["reason"] = (
                "Subclass setup supplies an unregistered prefix before the method. "
                "The ordered factory search passes the edited guard."
            )
        else:
            row["reason"] = (
                "The overridden test avoids the subclass setup. The shared composite "
                "setup, named registry and property policy still lack a closed proof."
            )

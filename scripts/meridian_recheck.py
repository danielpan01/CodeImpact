"""Independent consumer of ancestor obligations. No candidate indexes or decisions."""

import ast
import posixpath
import re
from collections import defaultdict

from codeimpact.real_evaluate import require
from scripts import meridian_contract as spec
from scripts.atlas_core import DECLINE


def decoding(source):
    require(not re.search(r"[\v\f\x1c-\x1e\x85\u2028\u2029]", source), "Physical lines")
    for line in re.split(r"\r\n|[\n\r]", source, maxsplit=2)[:2]:
        if line.lstrip(" \t").startswith("#"):
            match = re.search(r"coding[:=][ \t]*([A-Za-z0-9_.-]+)", line)
            if match:
                encoding = match[1].lower().replace("_", "-")
                require(encoding in {"utf8", "utf-8"}, "Untrusted encoding")


def declarations(tree):
    require(
        not any(
            isinstance(t, ast.Attribute)
            and t.attr == "__debug__"
            and isinstance(t.ctx, (ast.Store, ast.Del))
            for t in ast.walk(tree)
        ),
        "Illegal startup assignment",
    )


def _distinct(nodes):
    # Start at the assigned attribute. Verify its containing method,
    # fresh owner and immutable initialization prefix in this revision.
    parents = {}
    for items in nodes.values():
        for item in items:
            if getattr(item, "value", None) == "__init__" and isinstance(item, ast.Constant):
                return {}
            if isinstance(item, ast.ClassDef) and (item.keywords or len(item.bases) > 1):
                return {}
            if isinstance(item, ast.Attribute) and item.attr in (
                "__new__",
                "__bases__",
                "__init__",
            ):
                return {}
            if isinstance(item, ast.Name) and (
                item.id in ("__new__", "__init__")
                or isinstance(item.ctx, ast.Store)
                and item.id == "object"
            ):
                return {}
            if isinstance(item, ast.alias) and (item.asname or item.name) == "object":
                return {}
            if isinstance(item, (ast.ClassDef, ast.FunctionDef)) and item.name in (
                "object",
                "__new__",
            ):
                return {}
            for child in ast.iter_child_nodes(item):
                if isinstance(child, (ast.Assign, ast.Attribute, ast.FunctionDef, ast.ClassDef)):
                    parents[child] = item
    distinct = {}
    visited = set()
    for target, assignment in parents.items():
        if not isinstance(target, ast.Attribute) or not isinstance(assignment, ast.Assign):
            continue
        fn = parents.get(assignment)
        if not isinstance(fn, ast.FunctionDef) or fn.name != "__init__" or fn in visited:
            continue
        visited.add(fn)
        cls = parents[fn]
        if (
            fn.decorator_list
            or fn.args.posonlyargs
            or not fn.args.args
            or not isinstance(cls, ast.ClassDef)
            or not isinstance(parents[cls], ast.Module)
            or cls.decorator_list
            or any(not isinstance(b, ast.Name) or b.id != "object" for b in cls.bases)
        ):
            continue
        methods = [s for s in cls.body if isinstance(s, ast.FunctionDef)]
        if (
            any(
                not isinstance(s, ast.FunctionDef)
                and not (
                    isinstance(s, ast.Expr)
                    and isinstance(s.value, ast.Constant)
                    and isinstance(s.value.value, str)
                )
                for s in cls.body
            )
            or [m for m in methods if m.name == "__init__"][-1] is not fn
        ):
            continue
        declared = {m.name for m in methods}
        if not declared.isdisjoint(spec.DYNAMIC):
            continue
        key = fn.args.args[0].arg
        supplied = {arg.arg for arg in fn.args.args[1:]}
        rows = {}
        for s in fn.body:
            if (
                not isinstance(s, ast.Assign)
                or len(s.targets) != 1
                or getattr(s.value, "id", None) not in supplied
            ):
                break
            f = s.targets[0]
            if not isinstance(f, ast.Attribute) or getattr(f.value, "id", None) != key:
                break
            if not f.attr.startswith("__") and f.attr not in declared:
                rows[f] = cls.name + "." + f.attr
        else:
            distinct.update(rows)
    return distinct


def _uses(items, output, active, distinct):
    work = []
    roots = {"Path", "PurePath", "tmp_path", "__file__"}
    for file, tokens in items.items():
        here = False
        definitions = defaultdict(set)
        assignments = 0
        for node in tokens:
            field = getattr(node, "attr", getattr(node, "id", None))
            if field in spec.READ and file in active:
                output.append(spec.event(file, node, "reader", field))
                here = True
            if isinstance(node, (ast.AnnAssign, ast.Assign)) and node.value:
                for lhs in getattr(node, "targets", []) or [node.target]:
                    if isinstance(lhs, ast.Name):
                        assignments += 1
                        definitions[lhs.id].update(
                            t.id for t in ast.walk(node.value) if isinstance(t, ast.Name)
                        )
        require(not here or assignments <= 1024, "Alias verification limit")
        # Trace a written owner's origins rather than trusting the path produced
        # by the original reader. An unknown alias cannot make a write harmless.
        for t in tokens:
            field = getattr(t, "attr", getattr(t, "id", None))
            if field in spec.MUTATE:
                work.append(spec.event(file, t, "path mutation", field))
            if not isinstance(t, ast.Attribute) or isinstance(t.ctx, ast.Load):
                continue
            local = getattr(t.value, "id", None)
            if here and local:
                need = {local}
                seen = set()
                while need:
                    require(len(seen) <= spec.MAX_NODES, "Ancestor bound")
                    name = need.pop()
                    if name in roots:
                        output.append(spec.event(file, t, "path alias", local))
                        break
                    seen.add(name)
                    need.update(definitions.get(name, set()) - seen)
            if field in spec.PATH_SLOTS or here and t not in distinct or local in roots:
                work.append(spec.event(file, t, "path mutation", field))
            elif here and t in distinct:
                work.append(spec.event(file, t, "separate field", distinct[t]))
    if output:
        output.extend(work)


def _members(inputs, output, distinct):
    members = defaultdict(list)
    uses = defaultdict(list)
    writes = defaultdict(list)
    effects = []
    for file, items in inputs:
        for node in items:
            if isinstance(node, ast.ClassDef):
                if node.keywords:
                    output.append(spec.event(file, node, "dynamic lookup", node.name))
                for method in node.body:
                    if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        if method.name in spec.DYNAMIC:
                            output.append(spec.event(file, method, "dynamic lookup", method.name))
                        members[method.name].append((file, method))
            if isinstance(node, ast.Attribute):
                (uses if isinstance(node.ctx, ast.Load) else writes)[node.attr].append((file, node))
            key = getattr(node, "id", getattr(node, "attr", ""))
            if key in spec.MUTATE:
                effects.append(spec.event(file, node, "dynamic lookup", key))
    names = members.keys() & uses.keys()
    if names:
        output.extend(effects)
    for name in names:
        for file, decl in members[name]:
            if "property" in [getattr(d, "id", None) for d in decl.decorator_list]:
                output.append(spec.event(file, decl, "descriptor conflict", name))
        for file, node in writes[name]:
            if node in distinct:
                output.append(spec.event(file, node, "separate field", distinct[node]))
            else:
                output.append(spec.event(file, node, "instance write", name))
        for file, node in uses[name]:
            reason = "member"
            if name in spec.TEST_FIELDS:
                reason = "instance write"
            if name in spec.META:
                reason = "descriptor conflict"
            output.append(spec.event(file, node, reason, name))


def _precedence(target, items, tree, output):
    require(len(tree) <= 10000, "Tree limit")
    directory = posixpath.dirname(target).casefold()
    seen = defaultdict(list)
    for p in tree:
        parent, leaf = posixpath.split(p.casefold())
        if leaf.startswith("__init__."):
            parent, leaf = posixpath.split(parent)
        if directory == parent and p.casefold().endswith((".py", ".pyc", ".so", ".pyd")):
            seen[leaf.split(".")[0]].append(p)
    for stmt in items:
        if isinstance(stmt, ast.Import):
            names = [a.name for a in stmt.names]
        elif isinstance(stmt, ast.ImportFrom):
            names = [stmt.module or ""]
        else:
            continue
        for module in names:
            root = module.split(".")[0]
            output.append(spec.event(target, stmt, "script import", root))
            require(len(output) <= spec.MAX_EVENTS, "Launch events")
            for shadow in seen[root.casefold()]:
                output.append(spec.event(target, stmt, "local module", shadow))


def inspect(files, sid, kind, target, names, steps=(), *, tree=()):
    out = []
    try:
        require(
            len(files) <= spec.MAX_FILES and sum(len(v) for v in files.values()) <= spec.MAX_TEXT,
            "Input limit",
        )
        nodes = {}
        total = 0
        for file in sorted(files):
            decoding(files[file])
            parsed = ast.parse(files[file])
            declarations(parsed)
            nodes[file] = tuple(ast.walk(parsed))
            total += len(nodes[file])
            require(total <= spec.MAX_NODES, "Syntax limit")
        consumer = sid.split("::")[0]
        if kind in ("isolation", "bypass"):
            active = {consumer}
            if kind == "isolation":
                for event in steps:
                    if event["phase"] == "binding":
                        active.add(event["symbol"].split("::")[0])
            else:
                active.update(nodes)
            _uses(nodes, out, active, _distinct(nodes))
        elif kind == "closed-call":
            calls = {node.func: node for node in nodes[consumer] if isinstance(node, ast.Call)}
            for tok in nodes[consumer]:
                if (
                    isinstance(tok, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef))
                    and tok.name in names
                ):
                    out.append(spec.event(consumer, tok, "companion", tok.name))
                elif isinstance(tok, (ast.Name, ast.alias, ast.Attribute)):
                    key = (
                        tok.asname or tok.name
                        if isinstance(tok, ast.alias)
                        else getattr(tok, "attr", None) or tok.id
                    )
                    if key in ("getattr", "hasattr") and tok in calls and key not in names:
                        call = calls[tok]
                        if not call.keywords and len(call.args) == 2:
                            value = call.args[-1]
                            if (
                                isinstance(value, ast.Constant)
                                and isinstance(value.value, str)
                                and value.value not in names
                            ):
                                continue
                    if key in names or key in (
                        "dir",
                        "getattr",
                        "hasattr",
                        "locals",
                        "globals",
                        "vars",
                        "__dict__",
                    ):
                        out.append(spec.event(consumer, tok, "companion observed", key))
        else:
            context = {target, consumer}
            context.update(loc["symbol"].split("::")[0] for loc in steps)
            _members(((p, nodes[p]) for p in context), out, _distinct(nodes))
            if kind == "script":
                _precedence(target, nodes[target], set(tree).union(files), out)
        require(len(out) <= spec.MAX_EVENTS, "Witness bound")
        events = sorted(out, key=lambda t: (t["path"], t["site"], t["role"], t["name"]))
        # Whitelist the observations that cannot veto a decision. Do not ask
        # the producer which conflicts it recognized or which result it chose.
        neutral = {"separate field", "reader", "path alias", "member", "script import", "companion"}
        for entry in events:
            if entry["role"] not in neutral:
                return dict(events=events, blocked=entry["role"], limit=False)
        return dict(events=events, blocked=None, limit=False)
    except DECLINE:
        return dict(events=[], blocked="inventory limit", limit=True)


def validate(pair, old, atlas, h, p, result, revisions):
    obligations = {
        **{
            s: atlas["decisions"][s]
            for s in h["audits"]
            if s not in h["decisions"] and s not in p["vetoes"]
        },
        **{
            s: r
            for s, r in h["decisions"].items()
            if r["action"] != "restore" and s not in p["vetoes"]
        },
        **p["decisions"],
    }
    require(obligations.keys() == result["safety"].keys(), "Omitted ancestor decision")
    vetoes = {}
    for sid, row in sorted(obligations.items()):
        evidence = {}
        for key, claim in (("base", "before"), ("head", "after")):
            target = row[claim]["target"].split("::")[0]
            owner = sid.split("::")[0]
            names = []
            for c in old.changes:
                f, ident = c["symbol"].split("::", 1)
                if f == owner and ident != "<module>" and c["symbol"] != sid:
                    names.append(ident.split(".")[-1])
            tree = []
            if row["kind"] == "script":
                tree = [
                    x["path"]
                    for x in revisions[key]["receipt"]["tree"]["tree"]
                    if x["type"] == "blob"
                ]
            facts = inspect(
                getattr(pair, key).files,
                sid,
                row["kind"],
                target,
                names,
                row[claim]["steps"],
                tree=tree,
            )
            evidence[key] = facts
            if facts["blocked"]:
                restore = sid in old.order
                require(
                    restore == (row["action"] in ("remove", "exclude")),
                    "Altered historical evidence",
                )
                vetoes.setdefault(
                    sid,
                    dict(
                        action="restore" if restore else "decline",
                        reason=key + " · " + facts["blocked"],
                    ),
                )
        require(result["safety"][sid] == evidence, "Changed owner, use or event order")
    require(vetoes == result["vetoes"], "Unexplained prior omission or restoration")
    return vetoes

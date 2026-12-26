"""Finite input observations for an edited suffix operation, never a parser simulation."""

import ast

from codeimpact.analyzer import module_name
from codeimpact.partial_bindings import audit, dotted
from scripts.argument_syntax import DECLINE, body, one, site
from scripts.batch_paths import authenticate
from scripts.package_formatter import definition
from scripts.scope_companion import check


def edited(tree, upper):
    """Check both guards around a single operation. Derive the boundary from source."""
    matches = []
    for fn in body(tree):
        if not isinstance(fn, ast.FunctionDef) or fn.decorator_list or len(fn.args.args) != 1:
            continue
        value = fn.args.args[0].arg
        for stmt in body(fn):
            if not isinstance(stmt, ast.Try) or len(stmt.body) != 1:
                continue
            cond = stmt.body[0]
            if not isinstance(cond, ast.If) or not isinstance(cond.test, ast.Compare):
                continue
            test = cond.test
            if ast.unparse(test.left) != f"len({value})" or not isinstance(one(test.ops), ast.Gt):
                continue
            width = one(test.comparators).value
            check(type(width) is int and 1 <= width <= 256, "Unknown suffix width")
            decimal = one(cond.body)
            check(
                isinstance(decimal, ast.If)
                and ast.unparse(decimal.test) == f"{value}[{width}] == '.'",
                "Unknown decimal guard",
            )
            op = one(decimal.orelse)
            suffix = f"{value}[{width}:]" + (".upper()" if upper else "")
            check(
                isinstance(op, ast.Assign)
                and isinstance(op.value, ast.Call)
                and isinstance(op.value.func, ast.Name)
                and not op.value.keywords
                and ast.unparse(one(op.value.args)) == suffix,
                "Not a normalized suffix edit",
            )
            matches.append((fn, cond, decimal, op, width))
    return one(matches)


def values(text, width, fixture=None):
    """Assignment-shaped input lines, not a claim of successful decoding."""
    records = []
    if type(text) is not str or len(text) > 32768:
        return records
    for i, line in enumerate(text.splitlines(), 1):
        lhs, sep, rhs = line.partition("=")
        if not sep or not lhs.strip() or lhs.lstrip().startswith("#"):
            continue
        token = rhs.partition("#")[0].strip()
        if not token:
            continue
        if token[0] in {'"', "'"}:
            category = "quoted"
        elif token[0] in "[{":
            category = "composite"
        elif len(token) <= width:
            category = "short"
        elif token[width] == ".":
            category = "fraction"
        elif token[width:] in {"Z", "z"}:
            category = "utc"
        elif token[width] in {"+", "-"}:
            category = "offset"
        else:
            category = "long"
        rec = dict(category=category, line=i, width=len(token))
        if fixture:
            rec.update(fixture=fixture.path, blob=fixture.blob)
        records.append(rec)
        if len(records) == 64:
            break
    return records


def public_inputs(trees, source):
    package = module_name(source).rpartition(".")[0]
    init = one(p for p in trees if p.endswith("/__init__.py") and module_name(p) == package)
    module = module_name(source).split(".")[-1]
    exports = {}
    for n in body(trees[init]):
        if (
            isinstance(n, ast.Assign)
            and isinstance(n.value, ast.Attribute)
            and (dotted(n.value.value) == module and n.value.attr in {"load", "loads"})
        ):
            exports[one(n.targets).id] = (n.value.attr, site(init, n))
    check(len(exports) == 2, "No direct path and string reader pair")
    return package, exports


def diagnose(trees, sid, shared, data):
    path, _, name = sid.partition("::")
    fn = definition(trees[path], name)
    package, exports, locations, width = shared
    imported = one(
        n
        for n in body(trees[path])
        if isinstance(n, ast.Import) and any(a.name == package and not a.asname for a in n.names)
    )
    check(audit(trees[path].body).counts[package] == 1, "Competing package import")
    literals = {
        one(n.targets).id: n.value
        for n in body(trees[path])
        if isinstance(n, ast.Assign)
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and isinstance(n.value, ast.Constant)
    }
    observed = []
    sites = [site(path, fn), site(path, imported), *locations]
    uses = set()
    calls = sorted((n for n in ast.walk(fn) if isinstance(n, ast.Call)), key=lambda n: n.lineno)
    check(len(calls) <= 96, "Call observation limit")
    for call in calls:
        q = dotted(call.func)
        if q in {"os.walk", "open"}:
            uses.add("external")
        if q == "pytest.importorskip":
            uses.add("optional")
        if not q or not q.startswith(package + "."):
            continue
        local = call.func.attr
        if local in {"dumps", "dump"}:
            uses.add("encode")
        if local not in exports or not call.args:
            continue
        kind, link = exports[local]
        sites.extend([site(path, call), link])
        val = call.args[0]
        uses.add("file" if kind == "load" else "decode")
        if kind == "load":
            for arg in val.elts if isinstance(val, ast.List) else [val]:
                if not isinstance(arg, ast.Constant) or type(arg.value) is not str:
                    continue
                if arg.value in data:
                    text, proof = data[arg.value]
                    observed.extend(values(text, width, proof))
            continue
        if isinstance(val, ast.Name) and val.id in literals:
            val = literals[val.id]
            sites.append(site(path, val))
        if isinstance(val, ast.Constant):
            uses.add("literal" if isinstance(val.value, str) else "nonstring")
            observed.extend(values(val.value, width))
    return dict(sites=sites, inputs=sorted(uses), values=observed[:80], boundary=width)


def timestamps(projection, left, right, capture):
    p = one(projection.edits)
    data = [{}, {}]
    if capture is not None:
        for i, (side, proofs) in enumerate(authenticate(projection.pair, capture).items()):
            data[i] = {f.path: (capture["review_data"][side][f.path], f) for f in proofs}
    facts = []
    previous = None
    for i, trees in enumerate((left, right)):
        fn, guard, decimal, op, width = edited(trees[p], bool(i))
        calls = [
            site(p, n)
            for n in ast.walk(trees[p])
            if isinstance(n, ast.Call) and dotted(n.func) == fn.name
        ]
        check(len(calls) == 2, "Additional date helper callers")
        signature = (fn.name, width, dotted(op.value.func))
        check(previous is None or previous == signature, "Different suffix boundaries")
        previous = signature
        facts.append(
            (
                *public_inputs(trees, p),
                [site(p, guard.test), site(p, decimal.test), site(p, op), *calls],
                width,
            )
        )
    for sid, row in projection.rows.items():
        try:
            a, b = [
                diagnose(t, sid, shared, inputs)
                for t, shared, inputs in zip((left, right), facts, data, strict=True)
            ]
        except DECLINE:
            row["reason"] = "A public input binding or reader is ambiguous."
            continue
        row.update(before=a, after=b)
        inputs = set(a["inputs"] + b["inputs"])
        if "external" in inputs:
            reason = "The external directory of test inputs has no authenticated text."
        elif "optional" in inputs:
            reason = "An optional numeric formatter supplies the encoded width."
        elif any(v["category"] in {"offset", "utc"} for v in a["values"] + b["values"]):
            reason = "An offset or UTC suffix is present. The parser can select the changed branch."
        elif "encode" in inputs:
            reason = "An encoded value returns to the decoder. Exact token widths are unresolved."
        elif "file" in inputs:
            reason = "The file input, reader or earlier failure remains unresolved."
        else:
            reason = "The literal lacks an obvious suffix. Both parsing routes still need closure."
        row["reason"] = reason

"""Eligibility and observation evidence above the frozen Horizon claims."""

import ast
import collections
import re
from pathlib import PurePosixPath

from codeimpact.real_evaluate import require
from scripts import batch_paths
from scripts.atlas_core import DECLINE, Context, span
from scripts.prism_events import private_bindings, resolve
from scripts.safeconfig_policy import ORDER, _inventory


def runner(pair, extra, revisions):
    """The absence of runner evidence is never an empty runner configuration."""
    import base64

    try:
        require(set(revisions) == set(extra) == {"base", "head"}, "Missing runner revision")
        for key, record in revisions.items():
            require(
                set(record) == {"receipt", "raw_commit_base64"}
                and 0 < len(record["raw_commit_base64"]) <= 131072,
                "Invalid runner record",
            )
            source = getattr(pair, key).files
            require(not source.keys() & extra[key].keys(), "Runner overlap")
            _inventory(
                source,
                {p: t for p, t in extra[key].items() if PurePosixPath(p).name in ORDER},
                record,
            )
            headers, message = base64.b64decode(record["raw_commit_base64"], validate=True).split(
                b"\n\n", 1
            )
            meta = record["receipt"]["commit"]
            require(
                message.decode() == meta["message"]
                and [x[7:].decode() for x in headers.splitlines() if x.startswith(b"parent ")]
                == [p["sha"] for p in meta["parents"]],
                "Unowned commit",
            )
        batch_paths.authenticate(
            pair,
            dict(
                license=revisions["base"]["receipt"]["license"]["spdx"],
                revisions=revisions,
                review_data=extra,
            ),
        )
        return True
    except DECLINE as exc:
        raise ValueError("Runner capture missing or inconsistent") from exc


def strings(call):
    require(not call.keywords and len(call.args) <= 16, "Unknown keyword or argument count")
    result = []
    for item in call.args:
        if isinstance(item, ast.Starred):
            require(
                isinstance(item.value, (ast.List, ast.Tuple)) and len(item.value.elts) <= 16,
                "Unsupported expansion",
            )
            parts = item.value.elts
        else:
            parts = [item]
        for n in parts:
            require(
                isinstance(n, ast.Constant) and type(n.value) is str and len(n.value) <= 1024,
                "Unknown argument",
            )
            result.append(n.value)
    require(0 < len(result) <= 16, "Expansion budget")
    return result


def _data(n):
    return (
        isinstance(n, ast.Constant)
        and type(n.value) is str
        and len(n.value) <= 255
        and n.value.endswith((".toml", ".json", ".txt"))
        and ".." not in n.value.split("/")
        and not n.value.startswith(("/", "\\"))
    )


def _propagate(tree, parents, mentions):
    """Forward interpreter of path *shapes*, scoped to the declaring function."""
    scopes = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda, ast.Module)

    def owner(n):
        while not isinstance(n, scopes):
            n = parents[n]
        return n

    nodes = sorted(ast.walk(tree), key=lambda n: getattr(n, "lineno", 0))
    bindings = collections.Counter()
    for n in nodes:
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            bindings[owner(n), n.id] += 1
        if isinstance(n, ast.arg):
            bindings[owner(n), n.arg] += 1
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bindings[owner(parents[n]), n.name] += 1
        if isinstance(n, ast.alias):
            bindings[owner(n), n.asname or n.name.partition(".")[0]] += 1
    require(
        not any(k in {"tuple", "zip", "__file__"} for _, k in bindings),
        "Replaced collection constructor or path",
    )
    for n in nodes:
        if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load):
            require(
                n.attr
                not in {
                    "Path",
                    "glob",
                    "parent",
                    "with_suffix",
                    "TemporaryDirectory",
                    "mark",
                    "parametrize",
                    "open",
                    "tuple",
                    "zip",
                    "read_bytes",
                    "read_text",
                }
                and (not n.attr.startswith("__") or n.attr == "__module__"),
                "Mutated path protocol",
            )
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            require(
                n.name
                not in {
                    "__fspath__",
                    "__truediv__",
                    "__rtruediv__",
                    "tmp_path",
                    "pytest",
                    "tempfile",
                    "Path",
                },
                "Custom file protocol",
            )
        if isinstance(n, ast.alias) and (n.asname or n.name.partition(".")[0]) in {
            "Path",
            "pytest",
            "tempfile",
        }:
            require(
                ast.unparse(parents[n])
                in {"import pytest", "from pathlib import Path", "import tempfile"},
                "Unrecognized path or runner binding",
            )
        if isinstance(n, ast.Name) and n.id in {"Path", "tempfile", "pytest"}:
            require(
                isinstance(n.ctx, ast.Load)
                and isinstance(
                    parents[n], (ast.Call, ast.Attribute, ast.arg, ast.AnnAssign, ast.FunctionDef)
                ),
                "Path or runner escapes",
            )
        if isinstance(n, ast.arg):
            require(n.arg not in {"pytest", "Path", "tempfile"}, "Rebound path API")
    values = {}

    def bind(n, key, value):
        if bindings[n, key] == 1 and value:
            values[n, key] = value

    def lookup(n, key):
        scope = owner(n)
        if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            outer = owner(parents[scope])
            if isinstance(outer, ast.ClassDef):
                outer = owner(parents[outer])
            if outer != tree:
                return None
        return values.get((scope, key) if bindings[scope, key] else (tree, key))

    def tag(n, d=0):
        if d > 14:
            return None
        if _data(n):
            return "literal"
        if isinstance(n, ast.Name):
            return lookup(n, n.id)
        if isinstance(n, ast.Attribute) and n.attr == "parent" and tag(n.value, d + 1) == "path":
            return "path"
        if isinstance(n, ast.BinOp):
            if (
                isinstance(n.op, ast.Div)
                and isinstance(n.right, ast.Constant)
                and type(n.right.value) is str
                and tag(n.left, d + 1) == "path"
            ):
                return "data" if _data(n.right) else "path"
            if (
                isinstance(n.op, ast.Add)
                and tag(n.left, d + 1) == tag(n.right, d + 1) == "sequence"
            ):
                return "sequence"
        if isinstance(n, ast.Call) and not n.keywords and len(n.args) == 1:
            arg = n.args[0]
            if isinstance(n.func, ast.Name):
                if (
                    n.func.id == "tuple"
                    and not bindings[tree, "tuple"]
                    and not bindings[owner(n), "tuple"]
                    and tag(arg, d + 1) == "sequence"
                ):
                    return "sequence"
                if (
                    tag(n.func, d + 1) == "pathlib"
                    and isinstance(arg, ast.Name)
                    and (arg.id == "__file__" or tag(arg, d + 1) == "temp")
                ):
                    return "path"
            if isinstance(n.func, ast.Attribute) and _data(arg):
                if n.func.attr == "glob" and tag(n.func.value, d + 1) == "path":
                    return "sequence"
                if n.func.attr == "with_suffix" and tag(n.func.value, d + 1) == "data":
                    return "data"
        return None

    allowed = set()
    for n in nodes:
        scope = owner(n)
        if isinstance(n, ast.ImportFrom) and n.module == "pathlib" and not n.level:
            for a in n.names:
                if a.name == "Path":
                    bind(scope, a.asname or a.name, "pathlib")
        elif isinstance(n, ast.With):
            for spec in n.items:
                if (
                    isinstance(spec.optional_vars, ast.Name)
                    and ast.unparse(spec.context_expr) == "tempfile.TemporaryDirectory()"
                ):
                    bind(scope, spec.optional_vars.id, "temp")
        elif isinstance(n, ast.FunctionDef):
            if n not in tree.body or not n.name.startswith("test_") or mentions[n.name] != 1:
                continue
            if (
                n.name.startswith("test_")
                and not n.decorator_list
                and ast.unparse(n.args) == "tmp_path"
            ):
                bind(n, "tmp_path", "path")
            for dec in n.decorator_list:
                if (
                    isinstance(dec, ast.Call)
                    and len(n.decorator_list) == 1
                    and bindings[tree, "pytest"] == 1
                    and any(
                        isinstance(i, ast.Import)
                        and ast.unparse(i) == "import pytest"
                        and i.lineno < dec.lineno
                        for i in tree.body
                    )
                    and ast.unparse(dec.func) == "pytest.mark.parametrize"
                    and len(dec.args) == 2
                    and all(k.arg == "ids" for k in dec.keywords)
                    and isinstance(dec.args[0], ast.Constant)
                    and isinstance(dec.args[0].value, str)
                    and ast.unparse(n.args) == dec.args[0].value
                    and tag(dec.args[1]) == "sequence"
                ):
                    bind(n, dec.args[0].value, "data")
        elif (
            isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
        ):
            bind(scope, n.targets[0].id, tag(n.value))
        elif isinstance(n, ast.For):
            dest = n.target
            v = n.iter
            if (
                isinstance(dest, ast.Tuple)
                and isinstance(v, ast.Call)
                and isinstance(v.func, ast.Name)
                and v.func.id == "zip"
                and v.args
                and dest.elts
            ):
                dest = dest.elts[0]
                v = v.args[0]
            if isinstance(dest, ast.Name) and tag(v) == "sequence":
                bind(scope, dest.id, "data")
        if isinstance(n, (ast.Constant, ast.Name, ast.BinOp)) and tag(n) in {"literal", "data"}:
            allowed.add(n)
    return allowed


def observation(files):
    """A possible source consumer blocks a cut, regardless of a graph miss."""
    proof = []
    require(len(files) <= 32 and sum(map(len, files.values())) <= 150000, "Observation limit")
    mentions = collections.Counter(re.findall(r"\w+", "\n".join(files.values())))
    count = 0
    for path, text in sorted(files.items()):
        tree = ast.parse(text)
        parents = {c: n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
        count += len(parents)
        require(count <= 30000, "Syntax limit")
        known = _propagate(tree, parents, mentions)
        for n in ast.walk(tree):
            if not isinstance(n, (ast.Attribute, ast.Name, ast.alias)):
                continue
            name = (
                n.attr
                if isinstance(n, ast.Attribute)
                else n.id
                if isinstance(n, ast.Name)
                else n.name
            )
            require(
                name
                not in {
                    "setattr",
                    "delattr",
                    "getattr",
                    "__dict__",
                    "__fspath__",
                    "getsource",
                    "getsourcelines",
                    "get_source",
                    "get_data",
                    "getfile",
                    "linecache",
                    "__loader__",
                    "__spec__",
                    "__cached__",
                    "__code__",
                },
                "Source inspection",
            )
            require(
                name
                not in {
                    "stat",
                    "lstat",
                    "getsize",
                    "getmtime",
                    "getctime",
                    "symlink_to",
                    "hardlink_to",
                    "link_to",
                    "rename",
                    "symlink",
                    "link",
                    "readlink",
                    "sendfile",
                    "copyfile",
                    "copyfileobj",
                    "move",
                },
                "Metadata observer or path mutation",
            )
            if name == "replace":
                call = parents[n]
                require(
                    isinstance(call, ast.Call)
                    and len(call.args) == 2
                    and all(
                        isinstance(x, ast.Constant) and x.value in ("\r\n", "\n") for x in call.args
                    ),
                    "Potential path replacement",
                )
            if name == "__file__":
                parent = parents[n]
                container = parents.get(parent)
                require(
                    isinstance(parent, ast.Call)
                    and isinstance(parent.func, ast.Name)
                    and parent.func.id == "Path"
                    and isinstance(container, ast.Attribute)
                    and container.attr == "parent",
                    "Source path escapes",
                )
            if name not in {"open", "read_text", "read_bytes"}:
                continue
            call = parents.get(n)
            require(isinstance(call, ast.Call) and call.func is n, "Escaping file operation")
            if isinstance(n, ast.Name) and name == "open" and call.args:
                value = call.args[0]
            elif isinstance(n, ast.Attribute):
                value = n.value
            else:
                raise ValueError("Unknown path")
            require(len(proof) < 40 and value in known, "Source file or unknown read")
            proof.append([path, span(n), name])
    return dict(readers=proof)


def premise(pair, sid, row):
    ctx = Context(pair)
    proofs = {}
    for key, side in (("base", "before"), ("head", "after")):
        rev = getattr(ctx, key)
        claim = row[side]
        target = claim["target"]
        path, _, qual = target.partition("::")
        test = sid.partition("::")[0]
        if row["kind"] == "lookup":
            call = next(
                n
                for n in ast.walk(rev.node(sid))
                if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name)
                and n.func.id == qual
                and span(n) == next(x["site"] for x in claim["steps"] if x["phase"] == "invocation")
            )
            supplied = strings(call)
            fn = rev.node(target)
            require(len(fn.args.posonlyargs + fn.args.args) == len(supplied), "Binding mismatch")
            proofs[key] = {"supplied": supplied}
        elif row["kind"] == "callable":
            entry = next(
                e["symbol"].split("::")[0] for e in claim["steps"] if e["phase"] == "import"
            )
            owner = qual.partition(".")[0]
            expected = path + "::" + owner
            state = resolve(rev.files, entry, revision=key)
            allocation = next(e["site"] for e in claim["steps"] if e["phase"] == "allocation")
            expr = next(
                n
                for n in ast.walk(rev.tree(entry))
                if isinstance(n, ast.Call) and span(n) == allocation
            )
            if isinstance(expr.func, ast.Name):
                observed = state.names[expr.func.id]
            else:
                module = state.names[expr.func.value.id].split("::")[0]
                observed = next(
                    e.origin
                    for e in reversed(state.events)
                    if e.owner == module and e.key == expr.func.attr
                )
            require(observed == expected, "Receiver replaced by a different package export")
            proofs[key] = dict(receiver=expected, entry=entry, allocation=allocation)
        elif row["action"] == "remove":
            for p in (path, test):
                require(
                    not list(private_bindings(rev.files[p])), "Class-private normalization required"
                )
            proofs[key] = observation(rev.files)
    return proofs

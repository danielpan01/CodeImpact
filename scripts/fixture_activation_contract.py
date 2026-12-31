"""Bounds and evidence vocabulary for conditional, source-only fixture activation."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts.argument_syntax import body, match
from scripts.atlas_core import Revision, span

# Audited external startup and receiver context, excluding only the candidate
# dictionary. The other method changed too, so there are two surrounding texts.
CONTEXTS = {
    "34e85e78662378b1a01ced11f4770ea3d0779dc9df1b87014a9a839be05504bd",
    "096bea35b94ac7ed452318cf91d00c48f6836ff339dab9b2da580ab5761564c9",
}
FORMATTERS = "84348d9bbf2a62f0dfb66bbc5582b9230abff0f15bfc9a9bea75cbb032003554"
COMMON = (
    "The runner collects the test and starts its body in isolation.",
    "Standard file loading uses the captured source and fresh module object.",
)
EXTERNAL = (
    "The imported ROS dependencies are available and initialization succeeds.",
    "The external base allocates an ordinary instance and preserves tracked fields and methods.",
    "External calls return normally without callbacks or changes to tracked state.",
)


def prepare(pair, paths, extra):
    require(paths["status"] == "path-verified" and not paths["changes"], "Unstable requests")
    require(extra["base"] == extra["head"], "Changed settings")
    require(not extra["base"] or canonical_hash(extra["base"]) == FORMATTERS, "Open settings")
    left, right = (paths["revisions"][s] for s in ("base", "head"))
    require(
        left["client"] == right["client"]
        and left["files"] == right["files"]
        and left["requests"] == right["requests"]
        and len(left["requests"]) <= 32
        and pair.base.files[left["client"]] == pair.head.files[right["client"]],
        "Changed test or fixture inventory",
    )
    return {side: Revision(getattr(pair, side), {}, None) for side in ("base", "head")}


def providers(rev, path):
    return rev.files.keys() - path["files"].keys() - {path["client"]}


def audited(rev, path, file, mapping):
    """Replace exactly this AST dictionary span in a copy of the source bytes."""
    require(isinstance(mapping, ast.Dict), "Expected a dictionary")
    client = body(rev.tree(path["client"]))
    require(
        match(client[2:3], "from clingwrap.static_info import StaticInformation")
        and all(isinstance(n, ast.FunctionDef) for n in client[3:]),
        "Unexpected import before the loader",
    )
    sources = {p: rev.files[p] for p in providers(rev, path)}
    raw = sources[file].encode()
    require(b"\r" not in raw, "Unsupported physical newline")
    lines = raw.split(b"\n")
    first, col, last, end = span(mapping)
    start = sum(len(line) + 1 for line in lines[: first - 1]) + col
    stop = sum(len(line) + 1 for line in lines[: last - 1]) + end
    require(raw[start : start + 1] == b"{" and raw[stop - 1 : stop] == b"}", "Detached span")
    sources[file] = (raw[:start] + b"{}" + raw[stop:]).decode()
    digest = canonical_hash(sources)
    require(digest in CONTEXTS, "Unreviewed external context")
    return digest


def plain(rev, path, package, file, cls, method):
    """A passive, sole class with implicit object construction and one ordinary method."""
    require(
        providers(rev, path) == {package, file}
        and len(body(rev.tree(package))) == 1
        and body(rev.tree(file)) == [cls]
        and body(cls) == [method]
        and not (cls.bases or cls.keywords or cls.decorator_list or cls.type_params)
        and not (method.decorator_list or method.type_params or method.returns)
        and not method.name.startswith("__")
        and not cls.name.startswith("__")
        and all(a.annotation is None for a in (*method.args.args, *method.args.kwonlyargs))
        and all(v is None or scalar(v) for v in (*method.args.defaults, *method.args.kw_defaults)),
        "Open receiver or class creation",
    )
    require(
        match(body(rev.tree(path["client"]))[:2], "import importlib.util\nfrom pathlib import Path")
        and all(isinstance(n, ast.FunctionDef) for n in body(rev.tree(path["client"]))[2:]),
        "Extra test imports",
    )


def scalar(expr):
    return (
        isinstance(expr, ast.Constant)
        and type(expr.value) in (bool, int, str, type(None))
        and (not isinstance(expr.value, int) or expr.value.bit_length() <= 64)
        and (not isinstance(expr.value, str) or len(expr.value) <= 256)
    )


def binding_inputs(method, call):
    require(
        method.args.args
        and all(scalar(arg) for arg in call.args)
        and all(kw.arg and scalar(kw.value) for kw in call.keywords),
        "Need a receiver and literal arguments",
    )


def parameters(method, bound, external):
    receiver = method.args.args[0].arg
    values = {k: n for k, n in bound.items() if k != receiver}
    require(all(scalar(n) for n in values.values()), "Open value")
    if external:
        require(
            type(values["from_"].value) is str
            and type(values["to"].value) is str
            and type(values["lazy"].value) is bool,
            "Unknown relay prefix",
        )
    return values


def claim(sid, key, target, left, right):
    require(left["context"]["kind"] == right["context"]["kind"], "Different contexts")
    assumptions = COMMON + (EXTERNAL if left["context"]["kind"] == "container" else ())
    return dict(
        test=sid,
        kind="conditional",
        assumptions=list(assumptions),
        target=target,
        key=key,
        base=left,
        head=right,
    )


def origin(path, sid):
    request = path["requests"][sid]
    fixture = path["files"][request["path"]]
    return dict(
        identity=path["identity"],
        request=request,
        builder=path["builder"],
        loader=path["loader"],
        entry=fixture["entry"],
        definition=fixture["definition"],
        file_sha256=fixture["sha256"],
    )

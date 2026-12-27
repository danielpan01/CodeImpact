"""Tiny inert file declarations. No real file is accessed and no template is run."""

import ast
import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from codeimpact.partial_bindings import dotted
from scripts.argument_syntax import body, one
from scripts.atlas_core import name
from scripts.horizon_driver_scope import assign, keywords, literal, text
from scripts.lifecycle_fixtures import arguments
from scripts.scope_companion import check


@dataclass(frozen=True)
class Directory:
    """Abstract root relative to one fixture identity. No host paths."""

    tag: str
    path: PurePosixPath

    def child(self, key):
        check(
            0 < len(key) <= 64
            and key not in {".", ".."}
            and re.fullmatch(r"[A-Za-z0-9_.{} -]+", key),
            "Unverified file name",
        )
        return Directory(self.tag, self.path / key)


@dataclass
class Storage:
    folders: set = field(default_factory=set)
    shared: set = field(default_factory=set)

    def unique(self, item):
        if item.tag in self.shared and item.path != PurePosixPath("."):
            check(
                not any(
                    p.tag in self.shared and p.tag != item.tag and p.path == item.path
                    for p in (*self.folders, *self.written)
                ),
                "Shared temporary path collision",
            )

    written: dict = field(default_factory=dict)

    def folder(self, directory):
        check(
            directory not in self.folders
            and directory not in self.written
            and len(self.folders) < 16,
            "Conflicting directory",
        )
        self.unique(directory)
        self.folders.add(directory)
        return directory

    def empty(self, tag):
        return self.folder(Directory(tag, PurePosixPath(".")))

    def save(self, path, data, stmt):
        check(path not in self.folders and len(self.written) < 16, "Conflicting output")
        self.unique(path)
        self.written[path] = (data, stmt)

    def candidate(self, directory, prefix, suffixes):
        return one(
            (key, data)
            for key, data in self.written.items()
            if key.tag == directory.tag
            and key.path.parent == directory.path
            and eligible(key.path, prefix, suffixes)
        )


def eligible(key, prefix, suffixes):
    return key.name.startswith(prefix + ".") and key.suffix in suffixes


def mapping(rev, directory, prefix, suffixes):
    """The full pinned tree, not only the captured data, must select a single YAML file."""
    entries = rev.receipt["receipt"]["tree"]["tree"]
    entry = one(
        e
        for e in entries
        if PurePosixPath(e["path"]).parent == directory
        and eligible(PurePosixPath(e["path"]), prefix, suffixes)
    )
    raw = rev.extra[entry["path"]]
    keys = {}
    parent = None
    check(len(raw) <= 4096, "YAML limit")
    for line in raw.splitlines():
        m = re.fullmatch(r"(  )?([A-Za-z_]\w*):(?: ([A-Za-z][A-Za-z 0-9_-]*))?", line, re.ASCII)
        check(m, "Unsupported YAML mapping")
        indent, key, value = m.groups()
        check(
            not (
                {key.lower(), (value or "").lower()}
                & {"on", "off", "yes", "no", "true", "false", "null"}
            ),
            "Ambiguous YAML key",
        )
        dest = parent if indent else keys
        check(
            isinstance(dest, dict) and key not in dest and (not indent or value),
            "Ambiguous YAML nesting",
        )
        dest[key] = value or {}
        if not indent:
            parent = dest[key]
    return keys, entry["path"]


def _path(expr, env, local, tmp, storage):
    if isinstance(expr, ast.Name):
        check(isinstance(local[expr.id], Directory), "Unknown directory")
        return local[expr.id]
    if isinstance(expr, ast.Call):
        check(not keywords(expr), "Dynamic path options")
        if isinstance(expr.func, ast.Attribute) and expr.func.attr == "mktemp":
            check(name(expr.func.value) == tmp == "tmp_path_factory", "Unknown storage factory")
            check(
                re.fullmatch(r"[A-Za-z0-9_-]{1,64}", text(one(expr.args))),
                "Unknown temporary basename",
            )
            return storage.empty(tmp)
        check(env[name(expr.func)] == "pathlib.Path", "Path conversion")
        return _path(one(expr.args), env, local, tmp, storage)
    check(isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Div), "Unknown file path")
    root = _path(expr.left, env, local, tmp, storage)
    check(root in storage.folders, "Missing parent")
    return root.child(text(expr.right))


def payload(expr, local):
    if isinstance(expr, ast.Name):
        check(isinstance(local[expr.id], (dict, tuple, str)), "Invalid data value")
        return local[expr.id]
    if isinstance(expr, ast.Dict):
        keys = [text(k) for k in expr.keys]
        check(len(set(keys)) == len(keys) <= 24, "Ambiguous mapping")
        data = {}
        for k, v in zip(keys, expr.values, strict=True):
            if isinstance(v, ast.Call):
                check(
                    dotted(v.func) == "str"
                    and not keywords(v)
                    and isinstance(local[name(one(v.args))], Directory),
                    "Path conversion",
                )
                data[k] = "temporary"
            else:
                data[k] = literal(v)
        return data
    return literal(expr)


def provide(fn, env, symbol, storage):
    """A function-scoped isolated temporary resource or session literal/closure."""
    args = arguments(fn)
    *prefix, ret = body(fn)
    check(isinstance(ret, ast.Return), "Missing prerequisite result")
    if not args:
        if isinstance(ret.value, ast.Call):
            call = ret.value
            check(
                not prefix
                and not keywords(call)
                and isinstance(call.func, ast.Attribute)
                and call.func.attr == "join"
                and text(call.func.value) == r"\n",
                "Unknown join",
            )
            seq = literal(one(call.args))
            check(
                isinstance(seq, tuple) and all(re.fullmatch("[a-zA-Z0-9 =!:-]*", v) for v in seq),
                "Dynamic generated text",
            )
            return r"\n".join(seq)
        nested = one(prefix)
        check(
            isinstance(nested, ast.FunctionDef)
            and not nested.decorator_list
            and not nested.returns
            and not nested.type_params
            and name(ret.value) == nested.name
            and all(not a.annotation for a in nested.args.args),
            "Active nested function header",
        )
        arguments(nested)
        check(not nested.args.kwonlyargs, "Keyword-only closure")
        return None  # This opaque function is returned but never invoked on our prefix.
    tmp = one(args)
    check(tmp in {"tmp_path_factory", "tmp_path", "tmpdir"}, "Unknown setup request")
    if tmp in {"tmp_path", "tmpdir"}:
        storage.shared.add(symbol)
    local = {} if tmp == "tmp_path_factory" else {tmp: storage.empty(symbol)}
    check(len(prefix) <= 12, "Temporary file limit")
    for stmt in prefix:
        if isinstance(stmt, ast.Assign):
            key, value = assign(stmt)
            if isinstance(value, ast.Call):
                data = _path(value, env, local, tmp, storage)
            else:
                data = payload(value, local)
        else:
            check(
                isinstance(stmt, ast.Expr)
                and isinstance(stmt.value, ast.Call)
                and not keywords(stmt.value),
                "Unknown temporary operation",
            )
            call = stmt.value
            dest = call.func.value
            if call.func.attr == "mkdir":
                check(
                    not call.args
                    and isinstance(dest, ast.NamedExpr)
                    and isinstance(dest.value, ast.BinOp),
                    "Dynamic creation",
                )
                key = name(dest.target)
                data = storage.folder(_path(dest.value, env, local, tmp, storage))
            else:
                check(
                    call.func.attr == "write_text"
                    and len(call.args) in (1, 2)
                    and (len(call.args) == 1 or text(call.args[1]) == "utf-8"),
                    "Unsupported write",
                )
                value = call.args[0]
                key = None
                if isinstance(dest, ast.NamedExpr):
                    key = name(dest.target)
                    dest = dest.value
                path = _path(dest, env, local, tmp, storage)
                if isinstance(value, ast.Call):
                    check(
                        not keywords(value) and isinstance(value.func, ast.Attribute),
                        "Unknown serializer",
                    )
                    obj = payload(one(value.args), local)
                    if value.func.attr == "dump":
                        check(
                            env[name(value.func.value)] == "yaml" and isinstance(obj, dict),
                            "Unknown YAML provider",
                        )
                    else:
                        check(
                            value.func.attr == "join"
                            and text(value.func.value) == "\n"
                            and isinstance(obj, tuple),
                            "Unknown file contents",
                        )
                        obj = None
                else:
                    text(value)
                    obj = None
                storage.save(path, obj, stmt)
                if key is None:
                    continue
                data = path
        check(key not in local and key not in env and key != "str", "Rebound file alias")
        local[key] = data
    return local[name(ret.value)]

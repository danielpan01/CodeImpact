"""Source limits for one external parent. No resolver, network or installed packages."""

import ast
import re
from hashlib import sha256
from pathlib import Path

from codeimpact.real_evaluate import blob_hash, require
from scripts.argument_syntax import body, one
from scripts.atlas_core import name, span
from scripts.external_activation_contract import ENTRY, RESERVED
from scripts.fixture_activation_contract import providers, scalar
from scripts.fixture_identity_syntax import assignment, identifier
from scripts.horizon_driver_scope import runner_syntax, runner_tree

SIDES = ("base", "head")
MANIFEST = (
    Path(__file__).resolve().parents[1] / "datasets/dependency-lifecycle-v1/prism_157.package.xml"
)
MANIFEST_SHA256 = "cbea03c9c14f72c1e0999880fdc1a7cd02fc382559cc3729817ca5279ab4f5fb"
BLOB = "add69956912e32246b0d4c05d4b088dafd83580e"


def assumptions():
    return [item.copy() for item in ENTRY] + [
        ["resolution", "Each revision loads exactly the independently pinned source."]
    ]


def declaration(revision, root):
    """Match only this reviewed file. Never follow an XML schema, entity or document URL."""
    entries = revision["receipt"]["tree"]["tree"]
    if not any(e["path"] == "package.xml" and e["sha"] == BLOB for e in entries):
        return None
    entry = one(e for e in entries if e["path"] == "package.xml")
    require(MANIFEST.is_file() and not MANIFEST.is_symlink(), "Missing declaration")
    with MANIFEST.open("rb") as stream:
        raw = stream.read(4097)
    require(
        len(raw) == entry["size"] <= 4096
        and entry["type"] == "blob"
        and entry["mode"] == "100644"
        and sha256(raw).hexdigest() == MANIFEST_SHA256
        and blob_hash(raw) == entry["sha"],
        "Unbound manifest",
    )
    for line, text in enumerate(raw.decode("utf-8").splitlines(), 1):
        if text.strip() == f"<depend>{root}</depend>":
            return dict(
                path=entry["path"],
                blob=entry["sha"],
                sha256=MANIFEST_SHA256,
                line=line,
                name=root,
                version=None,
            )
    return None


def binding(side, identity, source):
    """Describe the supplied source. Only a separate caller pin can authorize this mapping."""
    if source is None:
        return None
    require(source.keys() == {"root", "version", "distribution", "files"}, "Source fields")
    root = identifier(source["root"])
    require(root not in RESERVED and len(root) <= 64, "Unsupported root")
    require(re.fullmatch(r"[a-z][a-z0-9-]{0,63}", source["distribution"]), "Distribution")
    require(re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,6}){2}", source["version"]), "Exact version")
    files = source["files"]
    require(isinstance(files, dict) and 1 <= len(files) <= 2, "Package bounds")
    hashes = {}
    for path, text in sorted(files.items()):
        require(
            isinstance(text, str) and len(text) <= 8192 and len(text.encode()) <= 8192,
            "Source size",
        )
        require(
            path == root + ".py" or re.fullmatch(root + r"/[A-Za-z_][A-Za-z0-9_]{0,63}\.py", path),
            "File outside root",
        )
        hashes[path] = sha256(text.encode()).hexdigest()
    return dict(
        side=side,
        identity=identity,
        root=root,
        version=source["version"],
        distribution=source["distribution"],
        files=hashes,
    )


def parse(text):
    tree = ast.parse(text)
    require(sum(1 for _ in ast.walk(tree)) <= 512, "Dependency syntax budget")
    runner_syntax(text, tree)
    return body(tree)


def calls(cls, stop, fields):
    """Syntax inventory only. These sites may never execute and field identity may change."""
    methods = [fn for fn in cls.body if isinstance(fn, ast.FunctionDef)]
    require(len(methods) <= 64, "Method budget")
    for fn in methods:
        if not fn.args.args:
            continue
        obj = fn.args.args[0].arg
        for stmt in body(fn):
            if fn.name == "__init__" and span(stmt)[:2] < stop[2:]:
                continue
            if not isinstance(stmt, (ast.Assign, ast.Return, ast.Expr)):
                continue
            call = stmt.value
            if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
                continue
            owner = call.func.value
            field = None
            if isinstance(owner, ast.Attribute) and owner.attr in fields:
                field = owner.attr
                owner = owner.value
            if isinstance(owner, ast.Name) and owner.id == obj:
                yield dict(caller=fn.name, field=field, member=call.func.attr, site=span(call))


def context(revision, previous, pin, cls):
    target = previous["base"]["target"]
    module, member = target.rsplit(".", 1)
    root = module.split(".")[0]
    require(pin is None or pin["root"] == module, "Unrelated provider")
    latest = {w["field"]: w["kind"] for w in previous["writes"]}
    fields = {field for field, kind in latest.items() if kind == "receiver"}
    stop = previous["blocker"]
    sites = []
    if fields and stop["reason"] == "receiver-exposed":
        sites = list(calls(cls, stop["site"], fields))
    require(len(sites) <= 64, "Call budget")
    meta = dict(
        target=target,
        identity=previous["identity"],
        declaration=declaration(revision, root),
        binding=pin,
        commit=revision["receipt"]["commit"]["sha"],
        provider=previous["provider"],
        base=previous["base"],
        prefix=previous["writes"],
        constructor=previous.get("initializer"),
        boundary=previous["blocker"],
        lookup=previous["lookup"],
    )
    return member, meta, sites


def frame(rev, path, file, cls, method, row):
    """A positive result requires one explicit base and a closed two-file client package."""
    require(
        providers(rev, path) == {file, row["package"]}
        and row["package"].split("/")[0] not in RESERVED
        and len(body(runner_tree(rev, row["package"]))) == 1,
        "Open project package",
    )
    for n in body(rev.tree(path["client"]))[2:]:
        require(
            isinstance(n, ast.FunctionDef)
            and n.returns is None
            and all(a.annotation is None for a in n.args.args),
            "Open test driver",
        )
    imp, entry = body(rev.tree(row["request"]["path"]))
    alias = one(imp.names)
    identifier(alias.asname or alias.name)
    create, _, *tail = body(entry)
    if tail:
        end = one(tail)
        require(
            isinstance(end, ast.Return) and name(end.value) == assignment(create), "Fixture tail"
        )
    imported, defined = body(runner_tree(rev, file))
    require(
        defined is cls and isinstance(imported, ast.ImportFrom) and not imported.level,
        "Open project startup",
    )
    parent = one(imported.names)
    require(
        (parent.asname or parent.name) == name(one(cls.bases))
        and identifier(parent.name)
        and identifier(parent.asname or parent.name) not in {cls.name, "super"}
        and identifier(cls.name) != "super"
        and not (cls.keywords or cls.decorator_list or cls.type_params),
        "Class creation",
    )
    require(
        not (method.decorator_list or method.type_params or method.returns)
        and identifier(method.name)
        and all(a.annotation is None for a in [*method.args.args, *method.args.kwonlyargs])
        and all(d is None or scalar(d) for d in [*method.args.defaults, *method.args.kw_defaults]),
        "Method hooks",
    )
    ctor = one(n for n in body(cls) if n is not method)
    require(isinstance(ctor, ast.FunctionDef) and ctor.name == "__init__", "Extra class members")
    return ctor

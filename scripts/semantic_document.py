"""A conditional diagnostic for returned section writers, never a graph edit."""

import ast
from hashlib import sha256
from pathlib import PurePosixPath

from codeimpact.analyzer import import_targets
from scripts.argument_syntax import DECLINE, body, guard, one, site
from scripts.batch_paths import authenticate
from scripts.semantic_core import SIDES, Context
from scripts.semantic_pattern import contract


def trace(rev, sid, target, review, receipt):
    path, qual = sid.split("::")
    owner, _ = qual.split(".")
    src, name = target.split("::")
    typ, method = name.split(".")
    caller = rev.definition(sid)
    cls = rev.definition(path + "::" + owner)
    guard(not cls.bases and not cls.decorator_list and not caller.decorator_list)
    guard(ast.unparse(caller.args) == "self")
    scope = rev.names(path)
    guard(
        not scope.wildcard
        and scope.blocked.isdisjoint(scope.counts)
        and all(v == 1 for v in scope.counts.values())
    )
    names = contract(
        body(caller),
        """
        for encoding in (ANY_CONSTANT,ANY_CONSTANT):
            with self.role_file.open('r',encoding=encoding) as f:
                role_result=role_pkg.role_alias(f)
            with self.role_file.open('r',encoding=encoding.upper()) as f:
                role_result=role_pkg.role_alias(f)
        import tempfile
        with tempfile.TemporaryFile(mode='w',encoding='utf_8') as f:
            with pytest.warns(UserWarning):
                role_result.role_writer(f)
    """,
        writer=method,
    )
    pkg = names["pkg"]
    guard(
        any(
            isinstance(i, ast.Import) and ast.unparse(i) == "import " + pkg
            for i in rev.tree(path).body
        )
    )
    encodings = [e.value for e in body(caller)[0].iter.elts]
    guard(
        all(
            type(x) is str and x.isascii() and x.lower().replace("-", "_") == "utf_8_sig"
            for x in encodings
        )
    )
    assign = body(cls)[0]
    folder = contract([assign], "role_field=Path(role_parent,ANY_CONSTANT)", field=names["file"])[
        "parent"
    ]
    origin = one(
        n for n in rev.tree(path).body if isinstance(n, ast.Assign) and one(n.targets).id == folder
    )
    contract([origin], "role_parent=Path(__file__).parent", parent=folder)
    filename = assign.value.args[1].value
    guard(
        type(filename) is str
        and PurePosixPath(filename).name == filename
        and filename not in (".", "..")
    )
    file = str(PurePosixPath(path).parent / filename)
    text = review[file]
    guard(text.startswith("\ufeff") and text[1:].isascii() and len(text) <= 16384)
    lines = text[1:].splitlines()
    guard(0 < len(lines) <= 256 and lines[0].startswith("[") and lines[0].endswith("]"))
    fixture = one(e for e in receipt["tree"]["tree"] if e["path"] == file)
    init = rev.modules[pkg]
    tree = rev.tree(init)
    store = one(
        n for n in body(tree) if isinstance(n, ast.Assign) and n.targets[0].id == names["alias"]
    )
    guard(isinstance(store.value, ast.Name))
    original = one(
        n for n in body(tree) if isinstance(n, ast.Assign) and n.targets[0].id == store.value.id
    )
    guard(original.lineno < store.lineno and original.value.value.attr == typ)
    mod = original.value.value.value.id
    guard(
        isinstance(body(tree)[0], ast.ImportFrom)
        and dict(import_targets(body(tree)[0], init, rev.modules)[0])[mod] == pkg + "." + mod
    )
    guard(rev.modules[pkg + "." + mod] == src)
    # All wildcard imports must precede both stores and expose a finite surface.
    for member in body(tree):
        if isinstance(member, ast.ImportFrom):
            guard(member.lineno < original.lineno and member.level == 1)
            if member.module:
                sibling = rev.tree(rev.modules[pkg + "." + member.module])
                exported = one(
                    n.value
                    for n in body(sibling)
                    if isinstance(n, ast.Assign) and n.targets[0].id == "__all__"
                )
                guard(all(type(v.value) is str and v.value != mod for v in exported.elts))
        else:
            guard(isinstance(member, ast.Assign))
    parser = src + "::" + typ + "." + original.value.attr
    factory = rev.definition(parser)
    guard(
        ast.unparse(one(factory.decorator_list)) == "classmethod"
        and ast.unparse(factory.args) == "cls, f"
    )
    begin, _, _, iteration, finish, save, end = body(factory)
    contract([begin, end], "role_item=cls()\nreturn role_item")
    guard(isinstance(iteration, ast.For) and ast.unparse(iteration.iter) == "enumerate(f)")
    guard(isinstance(finish, ast.For) and isinstance(save, ast.Assign))
    guard(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Return)) and n is not end
            for n in ast.walk(factory)
        )
    )
    constructor = rev.definition(src + "::" + typ + ".__init__")
    fields = one(body(constructor))
    guard(isinstance(fields.value, ast.Call) and isinstance(one(fields.value.args), ast.ListComp))
    writer = rev.definition(target)
    guard(not writer.decorator_list and ast.unparse(writer.args) == "self, f")
    encoding, warning, *prefix, loop = body(writer)
    guard(
        isinstance(loop, ast.For)
        and ast.unparse(loop.iter) == ast.unparse(fields.targets[0]) + ".values()"
    )
    guard(isinstance(warning, ast.If) and ast.unparse(encoding.value) == "getattr(f, 'encoding')")
    guard(len(prefix) <= 1 and all(ast.unparse(n) == "first = True" for n in prefix))
    return dict(
        factory=parser,
        writer=target,
        established=False,
        loop=site(src, loop),
        fixture=dict(
            path=file,
            blob=fixture["sha"],
            sha256=sha256(text.encode()).hexdigest(),
            bytes=fixture["size"],
            first_header=lines[0],
            commit=receipt["commit"]["sha"],
        ),
        decoders=[v for x in encodings for v in (x, x.upper())],
        conditions=[
            "normal file and context manager entry",
            "section constructors and typed line conversion",
            "normal warning handling and nonempty section mapping",
        ],
        sites=[
            site(path, assign),
            site(init, original),
            site(init, store),
            site(path, body(caller)[0]),
            *[site(src, n) for n in (factory, begin, fields, iteration, finish, save, end)],
            site(path, body(caller)[-1]),
            site(src, warning),
            site(src, loop),
        ],
    )


def inspect(pair, sid, target, capture, *, context=None):
    if not capture:
        return {}
    try:
        ctx = context or Context(pair, cold=False)
        authenticate(pair, capture)
        rows = {
            s: trace(
                ctx.revision(k),
                sid,
                target,
                capture["review_data"][k],
                capture["revisions"][k]["receipt"],
            )
            for s, k in SIDES
        }
        guard(rows["before"]["factory"] == rows["after"]["factory"])
        return dict(
            kind="receiver",
            action="retain",
            **rows,
            reason="Section construction or line parsing may fail before the writer.",
        )
    except DECLINE:
        return {}

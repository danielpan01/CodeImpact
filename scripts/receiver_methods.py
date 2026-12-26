"""Stored class methods. Recognize literal dispatch without loading the target."""

import ast

from codeimpact.analyzer import Index, import_targets
from codeimpact.call_arguments import Query
from scripts import package_exports
from scripts.argument_syntax import DECLINE, body, clean, expect, guard, one, site


def scan(text):
    """Trace the first compression, or prove a scalar returned for an earlier assert.

    Only ASCII text, a flat list and short decimal fields are supported.
    Never use a substring occurrence as evidence of dispatch.
    """
    unknown = {"kind": "unknown"}
    if type(text) is not str or not text.isascii() or len(text) > 256:
        return unknown
    pos = 0
    opened = False
    tokens = []
    while pos < len(text):
        if len(tokens) >= 32:
            return unknown
        start = pos
        c = text[pos]
        if c == "l":
            if pos:
                return unknown
            pos += 1
            opened = True
            kind = "list"
        elif c == "e":
            return dict(kind="list" if opened else "unmatched", offset=pos, tokens=tokens)
        elif c == "d":
            return unknown
        elif c == "i" or c.isdigit():
            integer = c == "i"
            pos += int(integer)
            end = text.find("e" if integer else ":", pos)
            if end == -1:
                return {"kind": "truncated"}
            number = text[pos:end]
            digits = number[1:] if integer and number.startswith("-") else number
            if not digits.isdigit() or len(digits) > 8:
                return unknown
            pos = end + 1
            if integer:
                value = int(number)
                kind = "integer"
            else:
                pos += int(number)
                if pos > len(text):
                    return {"kind": "truncated"}
                value = text[end + 1 : pos]
                kind = "string"
            if not opened and pos == len(text) and not tokens:
                return dict(kind="scalar", value=value)
        else:
            return dict(kind="invalid", offset=pos)
        tokens.append([kind, start, pos])
    return {"kind": "truncated" if opened else "unknown"}


def decoder(fn):
    """Match the cursor updates, stack discipline and exact operation on either side."""
    guard(ast.unparse(fn.args) == "cls, encoded: bytes, *, byte_keys: Set[str]=None")
    prefix = body(fn)
    guard(len(prefix) == 9)
    create, build, items, containers, compress, forward, loop, unwrap, result = prefix
    guard(
        create.name == "create_dict"
        and ast.unparse(create.args) == "items"
        and not create.decorator_list
        and ast.unparse(create.returns) == "dict"
    )
    expect(
        [build, items, containers],
        """
        def create_list(items) -> list:
            return list(items)
        stack_items=[]
        stack_containers=[]
    """,
    )
    expect(
        [compress, forward],
        """
        def compress_stack():
            target_container=stack_containers.pop()
            subitems=[]
            while True:
                subitem=stack_items.pop()
                subitems.append(subitem)
                if subitem is target_container: break
            container_creator=subitems.pop()
            container=container_creator(reversed(subitems))
            stack_items.append(container)
        def parse_forward(till_char: str, sequence: bytes) -> Tuple[int,int]:
            number=''
            char_sub_idx=0
            for char_sub_idx,char_sub in enumerate(sequence):
                char_sub=chr(char_sub)
                if char_sub == till_char: break
                number+=char_sub
            number=int(number or 0)
            char_sub_idx+=1
            return number,char_sub_idx
    """,
    )
    guard(isinstance(loop, ast.While) and not loop.orelse and loop.test.id == "encoded")
    first, second, branch = loop.body
    expect([first, second], "char=encoded[0]\nchar=chr(char)")
    for expr, contract in (
        (
            "char == 'd'",
            "stack_items.append(create_dict)\nstack_containers.append(create_dict)\nencoded=encoded[1:]",
        ),
        (
            "char == 'l'",
            "stack_items.append(create_list)\nstack_containers.append(create_list)\nencoded=encoded[1:]",
        ),
        (
            "char == 'i'",
            """
          number,char_sub_idx=parse_forward('e',encoded[1:])
          char_sub_idx+=1
          stack_items.append(number)
          encoded=encoded[char_sub_idx:]
        """,
        ),
        ("char.isdigit()", None),
    ):
        guard(isinstance(branch, ast.If) and ast.unparse(branch.test) == expr)
        if contract:
            expect(branch.body, contract)
        else:
            expect(
                branch.body[:3],
                """
              str_len,char_sub_idx=parse_forward(':',encoded)
              last_char_idx=char_sub_idx+str_len
              string=encoded[char_sub_idx:last_char_idx]
            """,
            )
            attempt, *advance = branch.body[3:]
            guard(isinstance(attempt, ast.Try) and not (attempt.finalbody or attempt.orelse))
            expect(attempt.body, "string=string.decode()")
            expect(advance, "stack_items.append(string)\nencoded=encoded[last_char_idx:]")
        branch = one(branch.orelse)
    guard(isinstance(branch, ast.If) and ast.unparse(branch.test) == "char == 'e'")
    op, step = branch.body
    expect([step], "encoded=encoded[1:]")
    expect(
        [unwrap, result],
        "if len(stack_items)==1: stack_items=stack_items.pop()\nreturn stack_items",
    )
    if isinstance(op, ast.Try):
        guard(not op.orelse and not op.finalbody and one(op.handlers).type.id == "IndexError")
        guard(isinstance(one(op.handlers[0].body), ast.Raise))
        actual = one(op.body)
    else:
        actual = op
    expect([actual], "compress_stack()")
    clean(fn, {"int", "len", "chr", "enumerate", "list", "reversed", "IndexError"})
    return branch, actual, op


def method(cls, name):
    node = one(n for n in body(cls) if n.name == name)
    guard(ast.unparse(one(node.decorator_list)) == "classmethod" and not node.type_params)
    guard(not (node.args.vararg or node.args.kwarg or node.args.posonlyargs))
    guard(node.args.args[0].arg == "cls")
    clean(node, {"cls"})
    return node


def resolve(rev, path, name, stack=(), before=None):
    guard(len(stack) < 6 and path not in stack and name not in rev.written)
    tree = rev.tree(path)
    scope = rev.scopes[path]
    guard(scope.counts[name] == 1 and name not in scope.blocked)
    guard(not {"__getattr__", "__dir__"} & scope.counts.keys())
    for n in body(tree):
        if before and n.lineno >= before:
            break
        if isinstance(n, ast.ClassDef) and n.name == name:
            guard(not (n.bases or n.keywords or n.decorator_list or n.type_params))
            guard(all(isinstance(v, ast.FunctionDef) for v in body(n)))
            guard(len({v.name for v in body(n)}) == len(body(n)))
            return path, n, [site(path, n)]
        if isinstance(n, ast.ImportFrom):
            bindings = dict(import_targets(n, path, rev.modules)[0])
            if name in bindings:
                mod, _, remote = bindings[name].rpartition(".")
                guard(mod and mod + "." + remote not in rev.modules)
                src, cls, links = resolve(rev, rev.modules[mod], remote, (*stack, path))
                return src, cls, [site(path, n), *links]
    guard(False)


def passive_header(fn):
    guard(not fn.type_params)
    guard(
        not any(
            isinstance(n, (ast.Call, ast.NamedExpr, ast.Lambda, ast.BinOp))
            for root in (fn.args, fn.returns)
            if root
            for n in ast.walk(root)
        )
    )
    guard(all(isinstance(x, ast.Constant) for x in [*fn.args.defaults, *fn.args.kw_defaults] if x))


def environment(rev):
    # Reject late writes, imports with hidden bindings and active test setup.
    for p, t in rev.parsed.items():
        if p.endswith("/__init__.py") and body(t):
            version, *rest = body(t)
            guard(isinstance(version, ast.Assign) and one(version.targets).id == "VERSION")
            guard(
                isinstance(version.value, ast.Tuple)
                and all(type(x.value) is int for x in version.value.elts)
            )
            expect(
                rest,
                """
                VERSION_STR='.'.join(map(str,VERSION))
                'Application version number string.'
            """,
            )
        if p.endswith("conftest.py"):
            for stmt in body(t):
                if isinstance(stmt, ast.Import):
                    expect([stmt], "import pytest")
                else:
                    guard(isinstance(stmt, ast.FunctionDef))
                    passive_header(stmt)
                    guard(
                        ast.unparse(one(stmt.decorator_list))
                        in {"pytest.fixture", "pytest.fixture(scope='session')"}
                    )
        if p == "setup.py":
            continue
        for n in ast.walk(t):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                guard(not n.name.startswith(("pytest_", "setup_", "__getattr__")))
            if isinstance(n, ast.Name):
                guard(n.id != "pytest_plugins")
            if isinstance(n, ast.ImportFrom):
                guard(not any(a.name == "*" for a in n.names))
    for k in ("codecs", "pathlib", "operator", "typing", "pytest"):
        guard(k not in rev.modules)


def locate(rev, sid, target):
    path, name = sid.split("::")
    tree = rev.tree(path)
    test = one(n for n in body(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    guard(not test.decorator_list and not ast.unparse(test.args) and not test.returns)
    first = body(test)[0]
    guard(isinstance(first, ast.Assert))
    expr = first.test
    call = expr.left if isinstance(expr, ast.Compare) else expr
    guard(isinstance(call, ast.Call) and isinstance(call.func, ast.Name))
    alias = call.func.id
    clean(test, {alias})
    scope = rev.scopes[path]
    guard(alias not in rev.written)
    guard(scope.counts[alias] == scope.counts[name] == 1 and alias not in scope.blocked)
    store = one(
        n
        for n in body(tree)
        if isinstance(n, ast.Assign)
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == alias
    )
    guard(isinstance(store.value, ast.Attribute) and isinstance(store.value.value, ast.Name))
    src, cls, links = resolve(rev, path, store.value.value.id, before=store.lineno)
    owner = src + "::" + cls.name
    guard(target.startswith(owner + "."))
    entry = method(cls, store.value.attr)
    inner = method(cls, target.split(".")[-1])
    guard(inner is not entry and not ({inner.name, entry.name, "classmethod"} & rev.written))
    guard(
        not (
            {
                "classmethod",
                "len",
                "int",
                "chr",
                "enumerate",
                "list",
                "bytes",
                "bytearray",
                "isinstance",
            }
            & rev.scopes[src].counts.keys()
        )
    )
    for file in {p for p, _, _ in links}:
        for stmt in body(rev.tree(file)):
            guard(
                isinstance(
                    stmt, (ast.Assign, ast.ImportFrom, ast.Import, ast.ClassDef, ast.FunctionDef)
                )
            )
            if isinstance(stmt, ast.FunctionDef):
                guard(not stmt.decorator_list)
                passive_header(stmt)
            if isinstance(stmt, ast.Import):
                expect([stmt], "import pytest")
            if isinstance(stmt, ast.ImportFrom):
                guard(
                    stmt.module in {"codecs", "operator", "typing", "pathlib"}
                    or any(
                        x in rev.modules
                        for x in [stmt.module, file.split("/")[0] + "." + str(stmt.module)]
                    )
                )
            if isinstance(stmt, ast.Assign):
                if isinstance(stmt.value, ast.Lambda):
                    expect([stmt], "enc=lambda v:v.encode()")
                else:
                    guard(not any(isinstance(n, ast.Call) for n in ast.walk(stmt)))
            if isinstance(stmt, ast.ClassDef):
                guard(stmt is cls)
    for fn in body(cls):
        guard(ast.unparse(one(fn.decorator_list)) == "classmethod")
        passive_header(fn)
    chain = [sid, owner + "." + entry.name, target]
    stmt = body(entry)[-1]
    guard(isinstance(stmt, ast.Return) and isinstance(stmt.value, ast.Call))
    follow = stmt.value
    guard(ast.unparse(follow.func) == "cls." + inner.name)
    simple = len(body(entry)) == len(body(inner)) == 1
    if simple:
        guard(isinstance(body(inner)[0], ast.Return))
        guard(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(inner)))
        guard(
            len(entry.args.args) == len(inner.args.args) == 2
            and not entry.args.kwonlyargs
            and not inner.args.kwonlyargs
        )
        expect([stmt], f"return cls.{inner.name}({entry.args.args[1].arg})")
        operation = guard_node = edited = body(inner)[0]
    else:
        guard(
            ast.unparse(entry.args) == "cls, string: Union[str, bytes], *, byte_keys: Set[str]=None"
        )
        expect(
            body(entry),
            """
            if not isinstance(string,(bytes,bytearray)): string=string.encode()
            return cls.decode(string,byte_keys=byte_keys)
        """,
        )
        guard(inner.name == "decode")
        guard_node, operation, edited = decoder(inner)
    binder = Query(Index(), set())
    previous = []
    for node in body(test)[:12]:
        guard(isinstance(node, ast.Assert) and node.msg is None)
        comparison = node.test if isinstance(node.test, ast.Compare) else None
        invoke = node.test if comparison is None else comparison.left
        guard(isinstance(invoke, ast.Call) and invoke.func.id == alias and not invoke.keywords)
        literal = one(invoke.args)
        guard(isinstance(literal, ast.Constant) and type(literal.value) is str)
        text = literal.value
        guard(len(text) <= 256)
        outer = binder.bind(chain[1], entry, [owner, text], {})
        kwargs = {} if simple else dict(byte_keys=outer["byte_keys"])
        bound = binder.bind(target, inner, [owner, text if simple else text.encode()], kwargs)
        row = {"kind": "return"} if simple else scan(text)
        if row["kind"] == "scalar":
            guard(comparison and isinstance(one(comparison.ops), ast.Eq))
            expected = one(comparison.comparators)
            if isinstance(expected, ast.UnaryOp) and isinstance(expected.op, ast.USub):
                guard(type(expected.operand.value) is int)
                value = -expected.operand.value
            else:
                guard(isinstance(expected, ast.Constant))
                value = expected.value
            guard(type(value) is type(row["value"]) and value == row["value"])
            previous.append(dict(call=site(path, invoke), input=text, value=value))
            continue
        guard(row["kind"] in ("list", "unmatched", "return"))
        return dict(
            **row,
            path=chain,
            receiver=owner,
            bindings=[site(path, store), *links],
            calls=[site(path, invoke), site(src, follow)],
            input=text,
            preceding=previous,
            parameter=inner.args.args[1].arg,
            byte_keys=bound.get("byte_keys"),
            guard=site(src, guard_node),
            operation=site(src, operation),
            edited=site(src, edited),
            shape=ast.dump(edited),
        )
    return {}


def trace(snapshot, sid, target, prepared=None):
    try:
        guard(len(snapshot.files) <= 32 and sum(map(len, snapshot.files.values())) <= 150000)
        if prepared is None:
            prepared = {}
        if "revision" not in prepared:
            rev = package_exports.Revision(snapshot)
            guard(sum(1 for t in rev.parsed.values() for _ in ast.walk(t)) <= 30000)
            environment(rev)
            prepared["revision"] = rev
        return locate(prepared["revision"], sid, target)
    except DECLINE:
        return {}

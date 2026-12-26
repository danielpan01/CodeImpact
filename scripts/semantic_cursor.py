"""Connect finite rows to source-backed cursor transitions.

The literal domain lives in semantic_literal. This adapter accepts a narrow
family of recursive descent drivers. Match roles from the actual calls, and
require complete cursor effects, including those inside skipped trivia.
"""

import ast
from copy import copy

from codeimpact.analyzer import module_name
from scripts.argument_syntax import body, expect, guard, one, site
from scripts.semantic_literal import scan
from scripts.semantic_pattern import contract


def params(fn):
    decorator = one(fn.decorator_list)
    guard(isinstance(decorator, ast.Call) and not decorator.keywords)
    guard(ast.unparse(decorator.func) == "pytest.mark.parametrize")
    args, table = decorator.args
    guard(isinstance(args, ast.Tuple) and isinstance(table, (ast.List, ast.Tuple)))
    names = [a.arg for a in fn.args.args]
    guard(0 < len(names) <= 4 and [v.value for v in args.elts] == names)
    guard(len(names) == len(set(names)) and 0 < len(table.elts) <= 32)
    rows = []
    for row in table.elts:
        guard(isinstance(row, ast.Tuple) and len(row.elts) == len(names))
        guard(
            all(
                isinstance(v, ast.Constant) and type(v.value) is str and len(v.value) <= 2048
                for v in row.elts
            )
        )
        rows.append([v.value for v in row.elts])
    return names, rows


def driver(rev, sid):
    path = sid.partition("::")[0]
    fn = rev.definition(sid)
    names, rows = params(fn)
    guard(
        any(
            isinstance(n, ast.Import) and ast.unparse(n) == "import pytest"
            for n in rev.tree(path).body
        )
    )
    calls = []
    for stmt in body(fn):
        guard(isinstance(stmt, ast.Assert) and not stmt.msg)
        compare = stmt.test
        guard(isinstance(one(compare.ops), ast.Eq) and one(compare.comparators).id in names)
        dump = compare.left
        guard(isinstance(dump, ast.Call) and not dump.args and not dump.keywords)
        inner = dump.func.value
        guard(isinstance(inner, ast.Call) and not inner.keywords)
        arg = one(inner.args)
        guard(isinstance(arg, ast.Name) and arg.id in names)
        guard(inner.func.value.id not in names and inner.func.attr.isidentifier())
        calls.append((inner.func.value.id, inner.func.attr, names.index(arg.id), dump.func.attr))
    guard(1 <= len(calls) <= 4 and len({c[:3] for c in calls}) == 1)
    module, entry, slot, _ = calls[0]
    guard(
        any(
            isinstance(n, ast.Import)
            and len(n.names) == 1
            and n.names[0].name == module
            and not n.names[0].asname
            for n in rev.tree(path).body
        )
    )
    src = rev.modules[module]
    guard(module_name(src) == module)
    guard(
        any(
            isinstance(n, ast.Import) and ast.unparse(n) == "import string"
            for n in rev.tree(src).body
        )
    )
    guard(
        any(
            isinstance(n, ast.ImportFrom)
            and n.module == "typing"
            and not n.level
            and any(a.name == "cast" and a.asname is None for a in n.names)
            for n in rev.tree(src).body
        )
    )
    public = rev.definition(src + "::" + entry)
    guard(not public.decorator_list and len(public.args.args) == 1)
    roles = contract(
        body(public), "return role_cls(role_arg).role_root()", arg=public.args.args[0].arg
    )
    cls = rev.definition(src + "::" + roles["cls"])
    guard(isinstance(cls, ast.ClassDef) and not cls.bases)
    return src, fn, public, cls, roles["root"], [r[slot] for r in rows], calls


def projected(nodes):
    """Ignore only terminal raises and annotation-only statements."""
    out = []
    for n in nodes:
        if isinstance(n, ast.AnnAssign) and not n.value:
            guard(
                isinstance(n.target, ast.Name)
                and n.simple
                and isinstance(n.annotation, ast.BinOp | ast.Name)
            )
            continue
        if isinstance(n, ast.Raise):
            guard(
                isinstance(n.exc, ast.Call)
                and isinstance(n.exc.func, ast.Name)
                and not n.cause
                and not any(isinstance(x, ast.Call) and x is not n.exc for x in ast.walk(n))
            )
            out.append(ast.Pass())
        elif isinstance(n, (ast.While, ast.If)):
            branch = copy(n)
            branch.body = projected(n.body)
            branch.orelse = projected(n.orelse)
            out.append(branch)
        else:
            out.append(n)
    return out


def transitions(cls, root):
    table = {n.name: n for n in body(cls)}
    guard(len(table) == len(body(cls)))
    roles = dict(root=root, init="__init__")

    def rule(key, pattern):
        fn = table[roles[key]]
        guard(isinstance(fn, ast.FunctionDef))
        if key == "end":
            guard(ast.unparse(one(fn.decorator_list)) == "property")
        else:
            guard(not fn.decorator_list)
        guard(
            [a.arg for a in fn.args.args]
            == ["self"]
            + {
                "init": ["source"],
                "take": ["chars"],
                "consume": ["char"],
                "quoted": ["quote_char"],
            }.get(key, [])
        )
        roles.update(contract(projected(body(fn)), pattern, **roles))

    rule("init", "self.source=source\nself.current=0")
    rule(
        "root",
        """
        role_lead=self.role_trivia()
        role_value=self.role_node()
        role_trail=self.role_trivia()
        if not self.role_end:
            role_token=self.role_read()
            pass
        return role_File(role_value,role_lead,role_trail)
    """,
    )
    rule("end", "return self.current>=len(self.source)")
    rule(
        "node",
        """
        if self.role_end:pass
        if self.role_take('['):return self.role_array()
        elif self.role_take('{'):return self.role_object()
        else:return self.role_scalar()
    """,
    )
    rule(
        "take",
        """
        if self.role_end:return False
        if self.source[self.current] in chars:
            self.role_step()
            return True
        return False
    """,
    )
    rule("step", "if self.role_end:return\nself.current+=1")
    rule("read", "char=self.role_peek()\nself.role_step()\nreturn char")
    rule("peek", "if self.role_end:return ''\nreturn self.source[self.current]")
    rule(
        "trivia",
        r"""
        trivia_nodes: list[role_Trivia]=[]
        while not self.role_end:
            if self.role_take('\n'):trivia_nodes.append(role_Newline())
            elif self.role_peek() in string.whitespace:
                whitespace_start=self.current
                while not self.role_end and self.role_peek() in string.whitespace:
                    self.role_step()
                whitespace=self.source[whitespace_start:self.current]
                trivia_nodes.append(role_Whitespace(whitespace))
            elif self.role_take('/'):
                comment_start=self.current-1
                self.role_consume('/')
                while not self.role_end and self.role_peek()!='\n':
                    self.role_step()
                comment=self.source[comment_start:self.current]
                trivia_nodes.append(role_Comment(comment))
            else:break
        return trivia_nodes
    """,
    )
    rule(
        "consume",
        "if self.role_end:pass\ncurrent_char=self.role_read()\nif current_char!=char:pass",
    )
    for key, typ, close, sub, container in [
        ("array", "role_Node", "]", "member", "Array"),
        ("object", "tuple[role_Key,role_Node]", "}", "entry", "Object"),
    ]:
        rule(
            key,
            f"""
            items:list[{typ}]=[]
            role_lead=self.role_trivia()
            while not self.role_end and not self.role_take('{close}'):
                items.append(self.role_{sub}())
            role_trail=self.role_trivia()
            return role_{container}(items,role_lead,role_trail)
        """,
        )
    rule(
        "member",
        """
        value=self.role_node()
        if self.role_peek()==']':pass
        else:
            self.role_consume(',')
            value.trailing_trivia_nodes.append(role_Comma())
        value.trailing_trivia_nodes.extend(self.role_trivia())
        return value
    """,
    )
    rule(
        "entry",
        r"""
        if self.role_peek().isalpha() or self.role_peek()=='_':
            source=self.role_identifier()
            trailing_trivia=self.role_trivia()
            key_value_node=role_Identifier(source,trailing_trivia)
        elif self.role_take(('"',"'")):
            quote_char=cast(Literal['"',"'"],self.role_previous())
            source,value=self.role_quoted(quote_char)
            trailing_trivia=self.role_trivia()
            key_value_node=role_String(source,value,trailing_trivia)
        else:pass
        self.role_consume(':')
        trivia_after_colon=self.role_trivia()
        key_node=role_Key(key_value_node,trivia_after_colon)
        value_node=self.role_node()
        if self.role_peek()=='}':pass
        else:
            self.role_consume(',')
            value_node.trailing_trivia_nodes.append(role_Comma())
        value_node.trailing_trivia_nodes.extend(self.role_trivia())
        return key_node,value_node
    """,
    )
    rule(
        "identifier",
        """
        start_index=self.current
        while not self.role_end and (self.role_peek().isalnum() or self.role_peek()=='_'):
            self.role_step()
        identifier=self.source[start_index:self.current]
        return identifier
    """,
    )
    rule("previous", "return self.source[self.current-1]")
    quoted = table[roles["quoted"]]
    guard(not quoted.decorator_list and [a.arg for a in quoted.args.args] == ["self", "quote_char"])
    start, init, loop, *tail = body(quoted)
    expect([start, init], "start_index=self.current\nunescaped_chars=[]")
    guard(isinstance(loop, ast.While) and not loop.orelse)
    contract([ast.Expr(loop.test)], "not self.role_end and self.role_peek()!=quote_char", **roles)
    read, ordinary, escape, *options, step = loop.body
    choices = ast.Module(body=options, type_ignores=[])
    contract(
        [read, ordinary, escape, step],
        r"""
        char=self.role_read()
        if char!='\\':
            unescaped_chars.append(char)
            continue
        next_char=self.role_peek()
        self.role_step()
    """,
        **roles,
    )
    # Escape outputs cannot read or mutate the cursor. Any failure terminates parsing.
    guard(
        all(
            isinstance(
                n,
                (
                    ast.Module,
                    ast.If,
                    ast.Compare,
                    ast.Eq,
                    ast.Name,
                    ast.Load,
                    ast.Constant,
                    ast.Expr,
                    ast.Call,
                    ast.Attribute,
                    ast.Pass,
                    ast.Raise,
                    ast.Assign,
                    ast.Store,
                    ast.BinOp,
                    ast.Add,
                    ast.keyword,
                    ast.JoinedStr,
                    ast.FormattedValue,
                ),
            )
            for n in ast.walk(choices)
        )
    )
    guard(
        all(
            n.attr in {"append", "current", "source"}
            for n in ast.walk(choices)
            if isinstance(n, ast.Attribute)
        )
    )
    guard(
        all(
            isinstance(n.ctx, ast.Load) or n.id == "escape"
            for n in ast.walk(choices)
            if isinstance(n, ast.Name)
        )
    )
    contract(
        tail,
        """
        self.role_consume(quote_char)
        value=''.join(unescaped_chars)
        content=quote_char+self.source[start_index:self.current]
        return content,value
    """,
        **roles,
    )
    scalar = table[roles["scalar"]]
    guard(not scalar.decorator_list and len(scalar.args.args) == 1)
    guard_node, *finish = projected(body(scalar))
    for word in ("null", "true", "false"):
        guard(isinstance(guard_node, ast.If))
        contract(
            [ast.Expr(guard_node.test)],
            f"self.source[self.current:self.current+{len(word)}]=={word!r}",
        )
        inc, build = guard_node.body
        expect([inc], f"self.current+={len(word)}")
        pattern = (
            "node=role_Null(trailing_trivia_nodes=[])"
            if word == "null"
            else (
                f"node=role_Boolean(source={word!r},value={word == 'true'},"
                "trailing_trivia_nodes=[])"
            )
        )
        roles.update(contract([build], pattern, **roles))
        guard_node = one(guard_node.orelse)
    contract(
        [ast.Expr(guard_node.test), *guard_node.body],
        r"""
        self.role_take(('"',"'"))
        quote_char=cast(Literal['"',"'"],self.role_previous())
        source,string_value=self.role_quoted(quote_char)
        node=role_String(source,string_value,trailing_trivia_nodes=[])
    """,
        **roles,
    )
    contract(
        finish,
        """
        trailing_trivia_nodes=self.role_trivia()
        node.trailing_trivia_nodes=trailing_trivia_nodes
        return node
    """,
        **roles,
    )
    branch = one(guard_node.orelse)
    signed = isinstance(branch.test, ast.BoolOp)
    contract(
        [ast.Expr(branch.test)],
        "self.role_peek() in string.digits"
        + (" or self.role_peek() in ('+','-')" if signed else ""),
        **roles,
    )
    guard(isinstance(branch, ast.If) and isinstance(one(branch.orelse), ast.Pass))
    number = contract(branch.body[:1], "source,float_value=self.role_number()")["number"]
    guard(number in table and number not in roles.values())
    return scalar, branch, table[number], signed, roles


def proof(rev, sid):
    src, fn, public, cls, root, values, calls = driver(rev, sid)
    scalar, branch, numeric, signed, roles = transitions(cls, root)
    names = {cls.name, public.name, numeric.name, scalar.name}
    imports = {
        a.name
        for n in rev.tree(src).body
        if isinstance(n, ast.ImportFrom) and n.module in rev.modules
        for a in n.names
    }
    for k, v in roles.items():
        if k[0].isupper():
            guard(v in imports)
            decl = rev.binding(src, v)
            guard(decl.file != src and isinstance(decl.definition, ast.ClassDef))
    # Escape handling must never call an unknown helper or rebind the receiver.
    quoted = rev.definition(src + "::" + cls.name + "." + roles["quoted"])
    for n in ast.walk(quoted):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            guard(isinstance(rev.definition(src + "::" + n.func.id), ast.ClassDef))
    for method in body(cls):
        guard(isinstance(method, ast.FunctionDef) and not method.args.defaults)
        if method.decorator_list:
            guard(method.name == roles["end"])
        guard(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(method)))
    # Validate both revisions against each other except for the exact two edited
    # operations. This comparison is structural and independent of location.
    projected_scalar = projected(body(scalar))
    node = projected_scalar[0]
    for _ in range(4):
        node = one(node.orelse)
    if signed:
        node.test = node.test.values[0]
    normalized = [ast.dump(s) for s in projected_scalar]
    numeric_body = body(numeric)
    if signed:
        contract(numeric_body[1:2], "if self.role_peek() in ('+','-'):self.role_step()", **roles)
        numeric_body = [numeric_body[0], *numeric_body[2:]]
    normalized.extend(ast.dump(s) for s in numeric_body)
    for path in rev.modules.values():
        if path in {src, sid.partition("::")[0]}:
            continue
        # Output nodes and traversal utilities cannot import or dispatch back.
        header = set(rev.tree(path).body)
        for stmt in rev.tree(path).body:
            if isinstance(stmt, ast.If):
                header.update(stmt.body + stmt.orelse)
        for n in rev.walk(path):
            if isinstance(n, (ast.ImportFrom, ast.Import)):
                guard(n in header and all(a.name not in names for a in n.names))
            if isinstance(n, ast.Name):
                guard(n.id not in names)
            if isinstance(n, ast.Attribute):
                guard(n.attr not in names)
            if isinstance(n, ast.ImportFrom):
                guard(not n.level and n.module != module_name(src))
            if isinstance(n, ast.Import):
                guard(all(a.name != module_name(src) for a in n.names))
    rows = [scan(v) for v in values]
    return dict(
        normalized=normalized,
        rows=rows,
        invocations=len(calls),
        signed=signed,
        fails=all(r["result"] == "bypass" for r in rows),
        provider=src + "::" + cls.name + "." + numeric.name,
        dispatch=src + "::" + cls.name + "." + scalar.name,
        sites=[
            site(sid.partition("::")[0], fn.decorator_list[0]),
            *[site(sid.partition("::")[0], n) for n in body(fn)],
            *[site(src, n) for n in (public, cls, scalar, branch.test, branch.body[0], numeric)],
        ],
        reason="Every parameter row stops before the numeric guard."
        if all(r["result"] == "bypass" for r in rows)
        else "A numeric or unknown token prevents exclusion.",
    )

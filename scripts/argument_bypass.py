"""Two independent, source-only negative proofs for captured file inputs.

The authenticated inventory comes from the parent experiment. A local
branch observation by itself is never sufficient for withholding.
"""

import ast
import hashlib
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from scripts.argument_syntax import DECLINE, body, expect, function, guard, one, revision, site


def plain(fn):
    guard(not fn.decorator_list and not fn.type_params and not fn.returns)
    guard(all(not arg.annotation for arg in ast.walk(fn.args) if isinstance(arg, ast.arg)))
    guard(all(isinstance(v, ast.Constant) for v in fn.args.defaults))
    guard(not fn.args.kwonlyargs)


def members(tree):
    result = {}
    for n in body(tree):
        if isinstance(n, ast.FunctionDef):
            plain(n)
            guard(n.name not in result)
            result[n.name] = n
    return result


def top(tree):
    return [n for n in body(tree) if not isinstance(n, (ast.FunctionDef, ast.ClassDef))]


def ordinary(entries, path):
    e = entries[path]
    guard(e["mode"] in ("100644", "100755") and e["type"] == "blob")
    return dict(path=path, mode=e["mode"], blob=e["sha"])


def closed(rev):
    # No extra test runner setup, dynamically addressed callbacks or class
    # replacement. Registration and fixture decorators are checked separately.
    for path, tree in rev.parsed.items():
        for n in ast.walk(tree):
            if isinstance(n, ast.FunctionDef):
                guard(
                    not n.name.startswith(
                        ("setup", "teardown", "pytest_", "__getattr", "__getattribute")
                    )
                )
            if isinstance(n, ast.Name):
                guard(
                    n.id
                    not in {
                        "getattr",
                        "hasattr",
                        "__builtins__",
                        "__loader__",
                        "importlib",
                        "inspect",
                    }
                )
            if isinstance(n, ast.Attribute):
                guard(not n.attr.startswith("__") or n.attr in {"__init__", "__name__"})
            if isinstance(n, (ast.AsyncFunctionDef, ast.Delete)):
                guard(False)
        if is_test_file(path):
            guard(not any(isinstance(n, ast.ClassDef) for n in tree.body))


def python_inputs(node, root, entries):
    guard(isinstance(node, ast.List) and 0 < len(node.elts) <= 8)
    paths = []
    for x in node.elts:
        guard(
            isinstance(x, ast.BinOp)
            and isinstance(x.op, ast.Add)
            and x.left.id == "DIR"
            and isinstance(x.right, ast.Constant)
        )
        leaf = x.right.value
        guard(
            type(leaf) is str
            and leaf.startswith("/")
            and leaf.count("/") == 1
            and leaf.endswith(".py")
        )
        paths.append(ordinary(entries, str(root / leaf[1:])))
    return paths


def no_escape(nodes, forbidden):
    for item in nodes:
        for n in ast.walk(item):
            guard(not isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)))
            if isinstance(n, (ast.Name, ast.Attribute)):
                guard((n.id if isinstance(n, ast.Name) else n.attr) not in forbidden)


def dispatch(tree):
    defs = members(tree)
    guard(
        set(defs)
        == set(
            "replace replace_part_of_string write_file read_file read_python_file "
            "read read_regexes command_line_file command_line".split()
        )
    )
    guard(not any(isinstance(n, ast.ClassDef) for n in tree.body))
    expect(
        top(tree),
        """
        import os
        import re
        from readsql.parse_args import parse_args
        from readsql.parse_args import validate
        DIR = os.path.dirname(__file__)
        if __name__ == '__main__': command_line()
    """,
    )
    no_escape(
        [
            defs[n]
            for n in ("replace", "replace_part_of_string", "read_python_file", "read_regexes")
        ],
        {"read_file", "command_line_file", "command_line", "args", "rsql", "readsql"},
    )
    run = function(tree, "command_line_file", "args")
    check, init, loop, end = body(run)
    expect([check, init], "validate(args)\naggregate = []")
    expect([end], "if args.nothing: return aggregate")
    guard(
        isinstance(loop, ast.For)
        and loop.target.id == "path"
        and ast.unparse(loop.iter) == "args.path"
        and not loop.orelse
    )
    ext, preview = loop.body
    guard(isinstance(ext, ast.If) and ast.unparse(ext.test) == "path.endswith('.py')")
    expect(ext.body, "lines = read_python_file(path,args.python_var,inplace=False)")
    guard(isinstance(preview, ast.If) and ast.unparse(preview.test) == "args.nothing")
    expect(
        preview.body,
        r"""
        print(f'{path} would be reformatted to:\n', lines)
        aggregate.append(lines)
    """,
    )
    # Even the alternative branches must have their original meaning and spans.
    if isinstance(one(ext.orelse), ast.If):
        expect(
            ext.orelse,
            """
            if path.endswith('.sql'): lines = read_file(path,inplace=False)
            else:
                print('No SQL or Python files were provided')
                return
        """,
        )
        expect(
            preview.orelse,
            r"""
            print(f'{path} has been reformatted to:\n', lines)
            write_file(path, lines)
        """,
        )
    else:
        expect(ext.orelse, "lines=read_file(path,inplace=False)")
        expect(
            preview.orelse,
            r"""
            print(f'{path} has been reformatted to:\n', lines)
            with open(path,'w') as out: out.write(lines)
        """,
        )
    return loop, ext, preview


def sql(rev, entries, data):
    guard(not rev.written)
    guard(
        {p for p in rev.files if is_test_file(p)}
        == {"tests/test_files.py", "tests/test_strings.py"}
    )
    expect(
        top(rev.tree("tests/test_strings.py")),
        "import argparse\nimport readsql.__main__ as rsql\nfrom tests.timing import timing",
    )
    for fn in body(rev.tree("tests/test_strings.py"))[3:]:
        guard(
            isinstance(fn, ast.FunctionDef)
            and fn.name.startswith("test_")
            and not ast.unparse(fn.args)
            and not fn.returns
            and [ast.unparse(d) for d in fn.decorator_list] in ([], ["timing"])
        )
    guard(
        not any(
            isinstance(n, ast.Name) and n.id in {"__import__", "pytest_plugins"}
            for tree in rev.parsed.values()
            for n in ast.walk(tree)
        )
    )
    path = "readsql/__main__.py"
    guard(not body(rev.tree("readsql/__init__.py")) and not body(rev.tree("tests/__init__.py")))
    tree = rev.tree(path)
    loop, ext, preview = dispatch(tree)
    validation = "readsql/parse_args.py"
    v = rev.tree(validation)
    guard(set(members(v)) == {"parse_args", "validate"} and len(body(v)) == 5)
    expect(top(v), "import argparse\nimport os\nimport sys")
    validator = function(v, "validate", "args")
    expect(
        body(validator),
        """
        paths=args.path
        for path in paths:
            if not os.path.isfile(path):
                print('The file path specified does not exist')
                sys.exit()
    """,
    )
    timing = "tests/timing.py"
    clock = rev.tree(timing)
    guard(set(members(clock)) == {"timing", "file_write_lines"} and len(body(clock)) == 5)
    expect(top(clock), "import os\nfrom functools import wraps\nfrom time import time")
    wrap, ret = body(function(clock, "timing", "f"))
    guard(
        isinstance(wrap, ast.FunctionDef)
        and wrap.name == "wrap"
        and ast.unparse(wrap.args) == "*args, **kw"
        and [ast.unparse(n) for n in wrap.decorator_list] == ["wraps(f)"]
    )
    expect([ret], "return wrap")
    expect(body(wrap)[:3], "ts=time()\nresult=f(*args,**kw)\nte=time()")
    no_escape(
        body(wrap)[3:] + [function(clock, "file_write_lines")],
        {"read_file", "command_line_file", "rsql", "readsql"},
    )
    test = "tests/test_files.py"
    client = rev.tree(test)
    expect(
        top(client),
        """
        import argparse
        import os
        import readsql.__main__ as rsql
        from tests.timing import timing
        DIR = os.path.dirname(__file__)
    """,
    )
    defs = members(client)
    guard(all(name.startswith("test_") for name in defs))
    guard(
        not any(
            m.split(".")[0] in {"argparse", "os", "sys", "re", "time", "functools"}
            for m in rev.modules
        )
    )
    for name, fn in defs.items():
        if not any(
            isinstance(n, ast.Attribute) and n.attr == "command_line_file" for n in ast.walk(fn)
        ):
            continue
        first, nested, call, compare, *tail = body(fn)
        guard(
            isinstance(first, ast.Assign)
            and one(first.targets).id == "args"
            and not ast.unparse(fn.args)
        )
        obj = first.value
        guard(
            isinstance(obj, ast.Call)
            and ast.unparse(obj.func) == "argparse.Namespace"
            and not obj.args
        )
        fields = {n.arg: n.value for n in obj.keywords}
        guard(
            len(obj.keywords) == 4
            and fields["nothing"].value is True
            and fields["string"].value is False
        )
        guard(ast.unparse(fields["python_var"]) == "['query']")
        paths = python_inputs(fields["path"], PurePosixPath(test).parent, entries)
        guard(
            isinstance(nested, ast.FunctionDef)
            and not ast.unparse(nested.args)
            and not nested.returns
            and [ast.unparse(n) for n in nested.decorator_list] == ["timing"]
        )
        expect(body(nested), "return rsql.command_line_file(args)")
        guard(
            isinstance(call, ast.Assign)
            and one(call.targets).id == "example"
            and ast.unparse(call.value) == nested.name + "()"
        )
        guard(isinstance(compare, ast.Assign) and one(compare.targets).id == "corrects")
        python_inputs(compare.value, PurePosixPath(test).parent, entries)
        expect(
            tail,
            """
            aggregate=[]
            for file in corrects:
                with open(file,'r') as inp: aggregate.append(inp.read())
            assert str(aggregate)==str(example)
        """,
        )
        sid = test + "::" + name
        inner = sid + "." + nested.name
        fact = dict(
            bypass=True,
            inputs=paths,
            namespace=site(test, first),
            invocation=site(test, call),
            wrapped=site(timing, body(wrap)[1]),
            call=site(test, body(nested)[0]),
            validation=site(validation, validator),
            loop=site(path, loop),
            extension=site(path, ext.test),
            preview=site(path, preview.test),
            nothing=True,
            avoided=[site(path, ext.orelse[0]), site(path, preview.orelse[-1])],
            siblings=[sid, inner],
        )
        return {sid: fact, inner: fact}
    return {}


def grammar(rev, path):
    """Prove a necessary header symbol. Never compile a supplied expression."""
    tree = rev.tree(path)
    expect(body(tree)[:1], "import re")
    values = {}
    for stmt in body(tree)[1:]:
        guard(isinstance(stmt, ast.Assign))
        key = one(stmt.targets).id
        guard(key not in values and key != "re")
        values[key] = stmt.value
        if isinstance(stmt.value, ast.Call):
            guard(ast.unparse(stmt.value.func) == "re.compile" and not stmt.value.keywords)
            guard(len(stmt.value.args) in {1, 2} and isinstance(stmt.value.args[0], ast.Name))
            if len(stmt.value.args) > 1:
                guard(ast.unparse(stmt.value.args[1]) == "re.MULTILINE")
        else:
            guard(
                all(
                    isinstance(n, (ast.Constant, ast.BinOp, ast.Add, ast.Name, ast.Load))
                    for n in ast.walk(stmt.value)
                )
            )

    count = 0

    def expand(n, depth=0):
        nonlocal count
        count += 1
        guard(count <= 96)
        guard(depth < 16)
        if isinstance(n, ast.Constant):
            guard(type(n.value) is str)
            return n.value
        if isinstance(n, ast.Name):
            return expand(values[n.id], depth + 1)
        guard(isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add))
        result = expand(n.left, depth + 1) + expand(n.right, depth + 1)
        guard(len(result) <= 2048)
        return result

    regex = values["MULTILINE_STR"]
    guard(ast.unparse(regex) == "re.compile(_MULTILINE_SECTION, re.MULTILINE)")
    guard(
        expand(values["_MULTILINE_SECTION"])
        == r"(?P<indent>^ *)(?P<variable>.+?)\s*: +(?P<blockstyle>[>|])"
        r"(?P<chomping>[+-]?)(?P<forceindent>\d*) *(?: +#.*)?$\n(?P<lines>(?:"
        r"(?P=indent) +((?:(?P<q2>['\"]).*?(?P=q2))|[^#]+?)$\n|^[ \t]*$\n)*)"
    )
    return site(path, regex)


def receiver(rev, path):
    tree = rev.tree(path)
    expect(
        top(tree),
        """
        import functools
        import logging
        from ._nodes import Root, Section, Simple
        from .exceptions import (NoMatchException, NoParentException,
            NoTypeException,
            IgnoredMatchException)
        from .patterns import (COMMENT, BLANK_LINE,
            DASHES,
            LIST,
            SIMPLE,
            SECTION,
            LIST_ITEM,
            NULL,
            TRUE,
            FALSE,
            FLOAT,
            INT,
            STR,
            MULTILINE_STR)
        logger = logging.getLogger(__name__)
    """,
    )
    guard(set(members(tree)) == {"log_callback", "parse_string"})
    guard(
        not any(
            isinstance(n, ast.Name)
            and isinstance(n.ctx, ast.Store)
            and n.id in {"MULTILINE_STR", "_Parser", "log_callback"}
            for n in ast.walk(tree)
        )
    )
    cls = one(n for n in tree.body if isinstance(n, ast.ClassDef))
    guard(
        cls.name == "_Parser"
        and not (cls.keywords or cls.decorator_list)
        and one(cls.bases).id == "object"
    )
    public = function(tree, "parse_string", "string")
    expect(body(public), "parser=_Parser(string)\nreturn parser()")
    init = function(cls, "__init__", "self source")
    expect(
        body(init),
        """
        self.pos=0
        self.source=source
        self.max_pos=len(self.source)
        self.root=Root()
        self.seen=[self.root]
        self.rules=((COMMENT,self.parse_comment),
            (BLANK_LINE,self.parse_blankline),(DASHES,self.parse_dashes),
            (LIST,self.parse_list),
            (MULTILINE_STR,self.parse_multiline_str),
            (SIMPLE,self.parse_simple),(SECTION,self.parse_section))
        self.tag_rules=((NULL,self.parse_null),(TRUE,self.parse_true),
            (FALSE,self.parse_false),(INT,self.parse_int),
            (FLOAT,self.parse_float),(STR,self.parse_str))
    """,
    )
    run = function(cls, "__call__", "self")
    expect(
        body(run),
        """
        while self.pos < self.max_pos:
            match=self.find_match()
            self.pos=match.end()
        return self.root()
    """,
    )
    find = function(cls, "find_match", "self")
    loop = body(find)[0]
    expect(
        [loop],
        """
        for pattern,callback in self.rules:
            match=pattern.match(self.source,pos=self.pos)
            if not match: continue
            try: node=callback(match)
            except IgnoredMatchException: pass
            else: self.seen.append(node)
            return match
    """,
    )
    target = "parse_multiline_str"
    methods = body(cls)
    guard(
        all(isinstance(m, ast.FunctionDef) for m in methods)
        and len({m.name for m in methods}) == len(methods)
    )
    for m in methods:
        if m.name.startswith("parse_"):
            guard([ast.unparse(n) for n in m.decorator_list] == ["log_callback"])
        else:
            plain(m)
    callback = one(m for m in methods if m.name == target)
    decorator = function(tree, "log_callback", "wrapped_function")
    debug, wrapper, ret = body(decorator)
    guard(
        isinstance(debug, ast.FunctionDef)
        and not debug.decorator_list
        and isinstance(wrapper, ast.FunctionDef)
    )
    guard([ast.unparse(n) for n in wrapper.decorator_list] == ["functools.wraps(wrapped_function)"])
    expect([ret], "return _wrapper")
    invoke = one(
        n
        for n in ast.walk(wrapper)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "wrapped_function"
    )
    guard(ast.unparse(invoke) == "wrapped_function(parser, match, **kwargs)")
    # The sole binding is in the checked table. Its only read is by find_match.
    refs = [n for t in rev.parsed.values() for n in ast.walk(t) if isinstance(n, ast.Attribute)]
    guard([n for n in refs if n.attr == target] == [body(init)[5].value.elts[4].elts[1]])
    for name, uses in (
        ("rules", [body(init)[5].targets[0], loop.iter]),
        (
            "source",
            [
                body(init)[1].targets[0],
                body(init)[2].value.args[0],
                loop.body[0].value.args[0],
                body(find)[1].exc.args[0].args[0].value,
            ],
        ),
    ):
        guard({n for n in refs if n.attr == name} == set(uses))
    guard(
        not any(
            n.id in {target, "globals", "getattr"}
            for t in rev.parsed.values()
            for n in ast.walk(t)
            if isinstance(n, ast.Name)
        )
    )
    return dict(
        construction=site(path, public),
        rules=site(path, body(init)[5]),
        pattern_order=[ast.unparse(n.elts[0]) for n in body(init)[5].value.elts],
        cursor=site(path, body(run)[0]),
        match=site(path, loop.body[0]),
        dispatch=site(path, loop.body[2].body[0]),
        wrapper=site(path, invoke),
        operation=site(path, body(callback)[10]),
    )


def poyo(rev, entries, data):
    provider = "src/poyo/parser.py"
    init = rev.tree("src/poyo/__init__.py")
    expect(
        body(init)[:3],
        "import logging\nfrom .exceptions import PoyoException\nfrom .parser import parse_string",
    )
    guard(
        all(
            isinstance(n, ast.Assign)
            and isinstance(n.value, ast.Constant)
            and one(n.targets).id in {"__author__", "__email__", "__version__"}
            for n in body(init)[3:-2]
        )
    )
    expect(
        body(init)[-2:],
        """logging.getLogger(__name__).addHandler(logging.NullHandler())
__all__=["parse_string","PoyoException"]""",
    )
    guard(
        not any(
            m.split(".")[0] in {"codecs", "logging", "functools", "pytest", "re"}
            for m in rev.modules
        )
    )
    guard(
        {p for p in rev.files if is_test_file(p)}
        == {"tests/test_parser.py", "tests/test_patterns.py"}
    )
    guard(not any(p in rev.files for p in ("tests/__init__.py", "src/__init__.py")))
    auxiliary = rev.tree("tests/test_patterns.py")
    expect(top(auxiliary), "import pytest\nfrom poyo import patterns")
    for fn in body(auxiliary)[2:]:
        guard(isinstance(fn, ast.FunctionDef) and fn.name.startswith("test_"))
        guard(not fn.args.defaults and not fn.returns)
        for dec in fn.decorator_list:
            guard(
                ast.unparse(dec.func) == "pytest.mark.parametrize"
                and not dec.keywords
                and all(
                    isinstance(item, (ast.List, ast.Constant, ast.Load))
                    for arg in dec.args
                    for item in ast.walk(arg)
                )
            )
    for module in ("src/poyo/_nodes.py", "src/poyo/exceptions.py"):
        seen = {"object", "Exception"}
        for cls in body(rev.tree(module)):
            guard(isinstance(cls, ast.ClassDef) and not (cls.keywords or cls.decorator_list))
            guard(all(b.id in seen for b in cls.bases))
            seen.add(cls.name)
            for method in body(cls):
                if isinstance(method, ast.Pass):
                    continue
                guard(isinstance(method, ast.FunctionDef))
                plain(method)
    guard(
        rev.written
        <= set(
            "pos source max_pos root seen rules tag_rules name level value parent _children".split()
        )
    )
    regex = grammar(rev, "src/poyo/patterns.py")
    parser = receiver(rev, provider)
    path = "tests/test_parser.py"
    tree = rev.tree(path)
    expect(top(tree), "import codecs\nimport pytest\nfrom poyo import parse_string")
    fixture = one(n for n in body(tree) if getattr(n, "name", None) == "string_data")
    guard(
        ast.unparse(fixture.args) == "ymlfile"
        and [ast.unparse(n) for n in fixture.decorator_list] == ["pytest.fixture"]
    )
    expect(
        body(fixture),
        """
        filename = "tests/{}.yml".format(ymlfile)
        with codecs.open(filename,encoding="utf-8") as fh: return fh.read()
    """,
    )
    rows = {}
    for fn in body(tree)[3:]:
        if fn is fixture:
            continue
        guard(
            isinstance(fn, ast.FunctionDef)
            and fn.name.startswith("test_")
            and ast.unparse(fn.args) == "string_data"
        )
        marks = fn.decorator_list
        if len(marks) == 2:
            guard(
                ast.unparse(marks[0].func) == "pytest.mark.xfail"
                and not marks[0].args
                and one(marks[0].keywords).arg == "reason"
                and isinstance(marks[0].keywords[0].value, ast.Constant)
            )
        guard(len(marks) in {1, 2})
        mark = marks[-1]
        key, names = mark.args
        guard(
            ast.unparse(mark.func) == "pytest.mark.parametrize"
            and not mark.keywords
            and key.value == "ymlfile"
            and isinstance(names, ast.List)
        )
        leaf = one(names.elts).value
        guard(type(leaf) is str and leaf.replace("-", "").isalnum())
        name = "tests/" + leaf + ".yml"
        text = data[name]
        guard(text and len(text) <= 32768 and "\x00" not in text)
        nodes = body(fn)
        if len(nodes) > 2:
            expect(nodes[:-2], "import logging\nlogging.basicConfig(level=logging.DEBUG)")
        assignment, assertion = nodes[-2:]
        guard(isinstance(assignment, ast.Assign) and one(assignment.targets).id == "expected")
        guard(
            all(
                isinstance(
                    n,
                    (
                        ast.Dict,
                        ast.List,
                        ast.Load,
                        ast.Constant,
                        ast.BinOp,
                        ast.Add,
                        ast.USub,
                        ast.UnaryOp,
                    ),
                )
                for n in ast.walk(assignment.value)
            )
        )
        expect([assertion], "assert parse_string(string_data)==expected")
        markers = [
            (i, line) for i, line in enumerate(text.splitlines(), 1) if "|" in line or ">" in line
        ]
        rows[path + "::" + fn.name] = dict(
            bypass=not markers,
            fixture=site(path, fixture),
            parameter=site(path, mark),
            call=site(path, assertion),
            file=ordinary(entries, name) | dict(sha256=hashlib.sha256(text.encode()).hexdigest()),
            pattern=regex,
            headers=[i for i, _ in markers],
            **parser,
        )
    return rows


def inspect(snapshot, kind, receipt, data):
    try:
        rev = revision(snapshot)
        closed(rev)
        for path, text in data.items():
            if path.endswith((".ini", ".cfg", ".toml")):
                guard(
                    not any(
                        v in text
                        for v in (
                            "addopts",
                            "pythonpath",
                            "pytest_plugins",
                            "[pytest]",
                            "tool.pytest",
                        )
                    )
                )
        guard(
            not any(
                p.endswith("/conftest.py") or p in {"pytest.ini", "conftest.py"} for p in rev.files
            )
        )
        entries = {e["path"]: e for e in receipt["tree"]["tree"]}
        return {"readsql": sql, "poyo": poyo}[kind](rev, entries, data)
    except DECLINE:
        return {}


def kind(pair, targets):
    sql = "readsql/__main__.py"
    yaml = "src/poyo/parser.py"
    if targets == {sql + "::read_file", sql + "::command_line_file"}:
        path, rule = sql, "readsql"
    elif targets == {yaml + "::_Parser", yaml + "::_Parser.parse_multiline_str"}:
        path, rule = yaml, "poyo"
    else:
        return None
    if {
        p
        for p in pair.base.files.keys() | pair.head.files.keys()
        if pair.base.files.get(p) != pair.head.files.get(p)
    } != {path}:
        return None
    # Only the named bodies may change. In particular, no initializer,
    # class registration, method signature or decorator can have changed.
    try:
        trees = []
        for snapshot in (pair.base, pair.head):
            guard(len(snapshot.files[path]) <= 50000)
            tree = ast.parse(snapshot.files[path])
            for fn in ast.walk(tree):
                if not isinstance(fn, ast.FunctionDef):
                    continue
                if rule == "readsql" and fn.name in ("read_file", "command_line_file"):
                    fn.body = []
                if rule == "poyo" and fn.name == "parse_multiline_str":
                    op = body(fn)[10]
                    guard(isinstance(op, ast.Assign))
                    comp = one(n for n in ast.walk(op) if isinstance(n, ast.ListComp))
                    var = one(comp.generators).target.id
                    guard(var in ("l", "line"))
                    expect(
                        [op],
                        f"value=self.join_lines([{var}[first_indent:] for {var} in lines],"
                        "keep_newlines)",
                    )
                    fn.body.remove(op)
            trees.append(ast.dump(tree))
        if trees[0] == trees[1]:
            return rule
    except DECLINE:
        pass
    return None

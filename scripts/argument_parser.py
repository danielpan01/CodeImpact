"""Offline argument proofs for a token fast path and a leading-space scanner.

The contract is intentionally narrow. Use the earliest eager invocation, or
cross one assertion only after proving its entire truncation result.
"""

import ast
from copy import copy
from pathlib import PurePosixPath

from codeimpact.analyzer import Index, module_name
from codeimpact.call_arguments import Query
from codeimpact.discovery import is_test_file
from scripts.argument_syntax import (
    DECLINE,
    body,
    calls,
    clean,
    entry,
    expect,
    function,
    guard,
    hop,
    one,
    revision,
    site,
)


def flags(tree):
    """Interpret the finite, positive IntFlag declaration in definition order."""
    imp, cls, *aliases, public = body(tree)
    expect([imp], "from enum import IntFlag, auto")
    guard(
        isinstance(cls, ast.ClassDef)
        and cls.name == "Allow"
        and not (cls.decorator_list or cls.keywords)
    )
    guard([ast.unparse(n) for n in cls.bases] == ["IntFlag"])
    values = {}
    bit = 1
    for n in body(cls):
        guard(isinstance(n, ast.Assign))
        name = one(n.targets).id
        guard(name not in values and len(values) < 16)
        if isinstance(n.value, ast.Call):
            expect([ast.Expr(n.value)], "auto()")
            value = bit
            bit *= 2
        else:
            value = mask(n.value, values)
        values[name] = value
    guard(
        set(values)
        == set(
            "STR NUM ARR OBJ NULL BOOL NAN INFINITY _INFINITY INF SPECIAL ATOM "
            "COLLECTION ALL".split()
        )
    )
    guard(values["ALL"] == bit - 1 and bit <= 1024)
    guard(len({values[n] for n in ("STR", "NUM", "OBJ", "ARR")}) == 4)
    guard(values["COLLECTION"] == values["OBJ"] | values["ARR"])
    guard(len(aliases) == len(values))
    for n, name in zip(aliases, values, strict=True):
        guard(
            isinstance(n, ast.Assign)
            and one(n.targets).id == name
            and isinstance(n.value, ast.Attribute)
            and n.value.value.id == "Allow"
            and n.value.attr == name
        )
    guard(
        isinstance(public, ast.Assign)
        and one(public.targets).id == "__all__"
        and isinstance(public.value, ast.List)
        and [n.value for n in public.value.elts] == ["Allow", *values]
    )
    return values


def mask(expr, values):
    if isinstance(expr, ast.Name):
        return values[expr.id]
    if (
        isinstance(expr, ast.Constant)
        and type(expr.value) is int
        and 0 <= expr.value <= values["ALL"]
    ):
        return expr.value
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.BitOr):
        return mask(expr.left, values) | mask(expr.right, values)
    guard(
        isinstance(expr, ast.UnaryOp)
        and isinstance(expr.op, ast.Invert)
        and isinstance(expr.operand, ast.Name)
    )
    return values["ALL"] ^ values[expr.operand.id]


def namespace(tree):
    result = []
    seen = set()
    for n in body(tree):
        if isinstance(n, ast.FunctionDef):
            guard(n.name not in seen and not n.decorator_list and not n.type_params)
            seen.add(n.name)
            guard(
                not any(
                    isinstance(t, ast.Call)
                    for root in [n.args, n.returns]
                    if root
                    for t in ast.walk(root)
                )
            )
        else:
            result.append(n)
    return result


def provider(rev, target):
    path, op = target.split("::")
    guard(op == "skip_blank")
    root = PurePosixPath(path).parent
    guard(root.name == "core" and (root / "__init__.py").as_posix() not in rev.files)
    pkg = module_name(path).rsplit(".", 2)[0]
    guard(
        pkg.isidentifier()
        and pkg not in {"typing", "enum", "timeit", "json", "hypothesis", "pytest", "re"}
    )
    guard(
        not {m.split(".")[0] for m in rev.modules}
        & {
            "typing",
            "enum",
            "timeit",
            "json",
            "hypothesis",
            "pytest",
            "re",
            "math",
            "functools",
            "itertools",
        }
    )
    paths = {
        name: str(root / (name + ".py"))
        for name in ("api", "options", "exceptions", "myelin", "complete")
    }
    paths["package"] = str(root.parent / "__init__.py")
    guard(paths["complete"] == path and not rev.written)
    trees = {k: rev.tree(p) for k, p in paths.items()}
    # The namespace package segment must have no competing module or initializer.
    guard(
        pkg + ".core" not in rev.modules
        and all(rev.modules[module_name(p)] == p for p in paths.values())
    )
    expect(
        body(trees["package"]),
        """
        from .core.api import JSON, ensure_json, parse_json
        from .core.complete import fix
        from .core.exceptions import *
        from .core.myelin import fix_fast
        from .core.options import *
        loads = decode = parse_json
    """,
    )
    expect(
        body(trees["exceptions"]),
        """
        class JSONDecodeError(ValueError): pass
        class PartialJSON(JSONDecodeError): pass
        class MalformedJSON(JSONDecodeError): pass
    """,
    )
    values = flags(trees["options"])
    guard(
        not (
            values.keys()
            & {"fix", "fix_fast", "parse_json", "_fix", "skip_blank", "Allow", "complete_any"}
        )
    )
    expect(
        namespace(trees["api"]),
        """
        from typing import Callable, Dict, List, Optional, Union
        from .complete import fix
        from .myelin import fix_fast
        from .options import *
        Number = Union[int, float]
        JSON = Union[str, bool, Number, List["JSON"], Dict[str, "JSON"], None]
    """,
    )
    expect(
        namespace(trees["complete"]),
        """
        from typing import TYPE_CHECKING, Tuple, Union
        from .exceptions import MalformedJSON, PartialJSON
        from .options import *
        if TYPE_CHECKING:
            from typing import Literal
        CompleteResult = Union[Tuple[int, Union[str, "Literal[True]"]], "Literal[False]"]
    """,
    )
    expect(
        namespace(trees["myelin"]),
        r"""
        from re import compile
        from typing import List, Tuple, Union
        from .complete import _fix
        from .exceptions import PartialJSON
        from .options import *
        finditer = compile(r'["\[\]{}]').finditer
    """,
    )
    for role in ("complete", "myelin", "api"):
        names = {n.name for n in body(trees[role]) if isinstance(n, ast.FunctionDef)}
        guard(
            not names
            & (
                set(values)
                | {
                    "Allow",
                    "range",
                    "len",
                    "enumerate",
                    "max",
                    "reversed",
                    "finditer",
                    "IndexError",
                    "__getattr__",
                    "__dir__",
                }
            )
        )
        guard(not (names & {"fix", "_fix", "complete_any", "skip_blank"}) or role == "complete")
        guard("fix_fast" not in names or role == "myelin")
    return pkg, paths, trees, values


def bind(fn, call, values):
    """Resolve named flag defaults only after their defining imports were checked."""

    def value(n):
        if isinstance(n, ast.Constant) and (type(n.value) in {str, bool} or n.value is None):
            return n.value
        return mask(n, values)

    node = copy(fn)
    node.args = copy(fn.args)
    node.args.defaults = [ast.Constant(value(n)) for n in fn.args.defaults]
    kw = {n.arg: value(n.value) for n in call.keywords}
    guard(None not in kw and len(kw) == len(call.keywords))
    env = Query(Index(), set()).bind(fn.name, node, [value(n) for n in call.args], kw)
    guard(type(env["json_string"]) is str and 0 < len(env["json_string"]) <= 256)
    guard(type(env["allow_partial"]) is int and env.get("parser") is None)
    guard(type(env.get("use_fast_fix", True)) is bool)
    return env


def common(tree, path):
    fix = function(tree, "fix", "json_string allow_partial")
    internal = function(tree, "_fix", "json_string allow is_top_level")
    any_fn = function(tree, "complete_any", "json_string allow is_top_level")
    blank = function(tree, "skip_blank", "text index")
    guard([ast.unparse(n) for n in fix.args.defaults] == ["ALL"])
    for fn in (internal, any_fn):
        guard([ast.unparse(n) for n in fn.args.defaults] == ["False"])
    for fn in (fix, internal, any_fn, blank):
        clean(fn, {"_fix", "Allow", "skip_blank", "complete_any", "IndexError"})
    expect(body(fix), "return _fix(json_string, Allow(allow_partial), True)")
    attempt = body(internal)[0]
    guard(isinstance(attempt, ast.Try))
    expect(attempt.body[:1], "result = complete_any(json_string.strip(), allow, is_top_level)")
    expect(body(any_fn)[:2], "i = skip_blank(json_string, 0)\nchar = json_string[i]")
    op = body(blank)[0]
    guard(isinstance(op, ast.Try) and not blank.args.defaults and not op.orelse)
    expect(op.body, "while text[index].isspace(): index += 1")
    if op.finalbody:
        guard(not op.handlers and len(body(blank)) == 1)
        expect(op.finalbody, "return index")
        mode = "finally"
    else:
        handler = one(op.handlers)
        guard(handler.type.id == "IndexError" and not handler.name)
        expect(handler.body, "pass")
        expect(body(blank)[1:], "return index")
        mode = "IndexError"
    tail = [
        hop(path, internal, calls(attempt.body[0], "complete_any")),
        hop(path, any_fn, calls(body(any_fn)[0], "skip_blank")),
    ]
    return fix, tail, site(path, op), mode


def end_probe(tree, path):
    fn = function(tree, "complete_any")
    expect(
        body(fn)[2:5],
        """
        if char == '"': return complete_str(json_string, allow)
        if char in "1234567890": return complete_num(json_string, allow, is_top_level)
        if char == "[": return complete_arr(json_string, allow)
    """,
    )
    arr = function(tree, "complete_arr", "json_string allow")
    clean(arr, {"skip_blank"})
    expect(
        body(arr)[:2],
        """assert json_string[0] == "["
i = j = 1""",
    )
    loop = body(arr)[2].body[0]
    guard(isinstance(loop, ast.While) and loop.test.value is True)
    expect(loop.body[:1], "j = skip_blank(json_string, j)")
    return dict(end_index=1, second_probe=[site(path, body(fn)[4]), site(path, loop.body[0])])


def tokens(fn, tree, text, bits, values):
    """Return (delegation call, argument, top-level) or a proved truncation."""
    b = body(fn)
    clean(fn, {"_fix", "Allow", "scan", "STR", "COLLECTION", "ARR", "OBJ", "join_closing_tokens"})
    expect(
        body(function(tree, "scan", "json_string")),
        "return [(match.start(), match.group()) for match in finditer(json_string)]",
    )
    expect(b[:1], "allow = Allow(allow_partial)")
    guard(
        isinstance(b[1], ast.FunctionDef)
        and b[1].name == "is_escaped"
        and ast.unparse(b[1].args) == "index: int"
        and not b[1].decorator_list
        and not b[1].returns
    )
    expect(
        b[2:8],
        """
        stack = []
        in_string = False
        last_string_start = -1
        last_string_end = -1
        tokens = scan(json_string)
        if not tokens or tokens[0][1] == '"':
            return _fix(json_string, allow, True)
    """,
    )
    items = [(i, c) for i, c in enumerate(text) if c in '"[]{}']
    if not items or items[0][1] == '"':
        return calls(b[7], "_fix"), text, True
    # Only one open container, an optional closed string, and a final open
    # quote. No escapes, nested containers or mismatched closing tokens.
    guard(
        "\\" not in text
        and items[0][0] == 0
        and "".join(c for _, c in items) in ('["', '["""', '{"""')
    )
    loop = b[8]
    guard(
        isinstance(loop, ast.For)
        and not loop.orelse
        and ast.unparse(loop.target) == "(i, char)"
        and loop.iter.id == "tokens"
    )
    branch = one(loop.body)
    guard(isinstance(branch, ast.If) and ast.unparse(branch.test) == """char == '"'""")
    expect(
        branch.body,
        """
        if not in_string:
            in_string = True
            last_string_start = i
        elif not is_escaped(i):
            in_string = False
            last_string_end = i
    """,
    )
    expect(
        body(b[1]),
        r"""
        text_before = json_string[:index]
        count = index - len(text_before.rstrip("\\"))
        return count % 2
    """,
    )
    other = one(branch.orelse)
    guard(ast.unparse(other.test) == "not in_string" and not other.orelse)
    first = one(other.body)
    second = one(first.orelse)
    guard(ast.unparse(first.test) == "char == '}'" and ast.unparse(second.test) == "char == ']'")
    expect(second.orelse, "stack.append((i, char))")
    expect(b[9:10], 'if not stack: return json_string, ""')
    guard(ast.unparse(b[10].test) == "STR | COLLECTION not in allow" and not b[10].orelse)
    trunc = one(b[10].body)
    guard(
        isinstance(trunc, ast.FunctionDef)
        and trunc.name == "truncate_before_last_key_start"
        and not trunc.decorator_list
    )
    guard(ast.unparse(b[11].test) == "COLLECTION not in allow" and not b[11].orelse)
    each = one(b[11].body)
    guard(
        isinstance(each, ast.For)
        and not each.orelse
        and ast.unparse(each.iter) == "enumerate(stack)"
        and ast.unparse(each.target) == "(index, [_i, _char])"
    )
    rule = one(each.body)
    guard(
        ast.unparse(rule.test)
        == "_char == '{' and OBJ not in allow or (_char == '[' and ARR not in allow)"
        and not rule.orelse
    )
    bracket = text[0] == "["
    guard(bits & values["ARR" if bracket else "OBJ"])
    cut = b[12]
    guard(ast.unparse(cut.test) == "STR not in allow and in_string" and not cut.orelse)
    pos = items[-1][0]
    previous = items[-2][0] if len(items) > 2 else -1
    if not bits & values["STR"]:
        a, comma, found, fallback = cut.body
        expect(
            [a],
            """if stack[-1][0] > last_string_end and stack[-1][1] == "{":
    return json_string[:stack[-1][0]+1], join_closing_tokens(stack)""",
        )
        expect(
            [comma, found, fallback],
            """
            last_comma = json_string.rfind(",", max(stack[-1][0], last_string_end) + 1,
                                        last_string_start)
            if last_comma != -1: return json_string[:last_comma], join_closing_tokens(stack)
            return truncate_before_last_key_start(stack[-1][0], last_string_end, stack)
        """,
        )
        expect(
            body(function(tree, "join_closing_tokens", "stack")),
            """return "".join("}" if char == "{" else "]" for _, char in reversed(stack))""",
        )
        idx = text.rfind(",", max(0, previous) + 1, pos)
        if idx >= 0:
            return found.body[0], text[:idx], False
        inner = one(n for n in trunc.body if isinstance(n, ast.While))
        guard(len(trunc.body) == 2 and inner.test.value is True)
        expect(trunc.body[:1], "last_key_start = last_string_end")
        expect(
            inner.body[:2],
            """
            last_key_start = json_string.rfind('"',container_start,last_key_start)
            if last_key_start == -1:
                return json_string[:container_start+1], join_closing_tokens(stack)
        """,
        )
        guard(text.rfind('"', 0, previous) == -1 or (not bracket and text[:previous] == '{"'))
        if not bracket:
            expect(
                inner.body[2].orelse[:2],
                """
                last_comma = json_string.rfind(",", container_start, last_key_start)
                if last_comma == -1:
                    return json_string[:container_start+1], join_closing_tokens(stack)
            """,
            )
            guard(ast.unparse(inner.body[2].test) == "is_escaped(last_key_start)")
        return fallback, text[0], False
    expect(b[13:14], "assert in_string == (last_string_end < last_string_start)")
    guard(b[14].test.id == "in_string")
    steps = b[14].body
    expect(
        steps[:1],
        """if stack[-1][1] == "[":
    head, tail = _fix(json_string[last_string_start:], allow)
    return json_string[:last_string_start] + head, tail + join_closing_tokens(stack)""",
    )
    if bracket:
        return calls(steps[0], "_fix"), text[pos:], False
    between = text[max(previous, 0) + 1 : pos]
    guard(":" in between and "," not in between)
    expect(
        steps[1:3],
        """
        assert stack[-1][1] == "{"
        start = max(last_string_end, stack[-1][0])
    """,
    )
    guard(
        ast.unparse(steps[3].test) == "',' in json_string[start + 1:last_string_start]"
        and not steps[3].orelse
    )
    guard(ast.unparse(steps[4].test) == "':' in json_string[start + 1:last_string_start]")
    expect(steps[4].body[:1], "head, tail = _fix(json_string[last_string_start:], allow)")
    return calls(steps[4], "_fix"), text[pos:], False


def client(rev, path, pkg):
    tree = rev.tree(path)
    outside = [n for n in body(tree) if not isinstance(n, ast.FunctionDef)]
    funcs = [n.name for n in body(tree) if isinstance(n, ast.FunctionDef)]
    guard(
        len(funcs) == len(set(funcs))
        and all(
            name.startswith("test_") or name in {"main", "consistent", "deep_json"}
            for name in funcs
        )
    )
    if any(
        isinstance(n, ast.ImportFrom) and n.module == pkg and n.names[0].name == "*"
        for n in outside
    ):
        # The second star supplies exactly the same checked IntFlag identities.
        expect(
            outside,
            f"""
            from itertools import accumulate
            from json import dumps
            from math import isnan
            from hypothesis import given, settings
            from hypothesis.strategies import integers
            from pytest import raises
            from test_hypotheses import json
            from {pkg} import *
            from {pkg}.core.options import *
        """,
        )
        return [site(path, n) for n in outside[-2:]]
    expect(
        outside,
        f"""
        from functools import partial
        from json import dumps
        from timeit import timeit
        from hypothesis import HealthCheck, given, settings
        from hypothesis import strategies as st
        from {pkg} import ALL, ARR, COLLECTION, OBJ, SPECIAL, STR, fix, fix_fast
        dumps = partial(dumps, ensure_ascii=False)
    """,
    )
    return [site(path, outside[-2])]


def cases(fn, tree, path, rev, pkg):
    """Prove the first iteration or all admitted values, without generating examples."""
    if fn.decorator_list:
        guard(
            [ast.unparse(n) for n in fn.decorator_list]
            == ["settings(deadline=None)", "given(json.map(dumps), integers(0, ALL).map(Allow))"]
        )
        guard(ast.unparse(fn.args) == "json_string, allow")
        strategy = rev.tree(str(PurePosixPath(path).parent / "test_hypotheses.py"))
        outside = [n for n in body(strategy) if not isinstance(n, ast.FunctionDef)]
        expect(
            outside[:6],
            f"""
            from json import dumps
            from hypothesis import given, settings
            from hypothesis import strategies as st
            from tqdm import tqdm
            from {pkg}.core.api import parse_json
            json = st.recursive(st.none() | st.booleans() | st.floats() | st.text(),
                lambda children: st.lists(children) | st.dictionaries(st.text(), children))
        """,
        )
        guard(
            rev.scopes[str(PurePosixPath(path).parent / "test_hypotheses.py")].counts["json"] == 1
        )
        loop = one(body(fn))
        guard(
            isinstance(loop, ast.For)
            and loop.target.id == "json_string"
            and ast.unparse(loop.iter) == "accumulate(json_string)"
        )
        source = "first character of a nonempty JSON serialization"
        allow = "Allow in [0, ALL]"
    else:
        guard(not ast.unparse(fn.args))
        first, second, d1, d2, outer = body(fn)
        guard(
            isinstance(first, ast.Assign)
            and one(first.targets).id == "dict_example"
            and isinstance(first.value, ast.Dict)
        )
        guard(all(isinstance(n, ast.Constant) and type(n.value) is str for n in first.value.keys))
        guard(
            all(
                isinstance(n, ast.Constant) and type(n.value) in (str, int)
                for n in first.value.values
            )
        )
        guard(
            isinstance(second, ast.Assign)
            and one(second.targets).id == "list_example"
            and isinstance(second.value, ast.List)
        )
        for n in second.value.elts:
            guard(
                isinstance(n, ast.Constant)
                and type(n.value) in (str, int, bool, type(None))
                or isinstance(n, ast.Name)
                and n.id == "dict_example"
                or isinstance(n, ast.Call)
                and ast.unparse(n) in {"float('inf')", "float('-inf')", "float('nan')"}
            )
        expect([d1, d2], "dict_json=dumps(dict_example)\nlist_json=dumps(list_example)")
        guard(
            isinstance(outer, ast.For)
            and outer.target.id == "json_string"
            and ast.unparse(outer.iter) == "(*accumulate(dict_json), *accumulate(list_json))"
        )
        loop = one(outer.body)
        guard(
            isinstance(loop, ast.For)
            and loop.target.id == "allow"
            and ast.unparse(loop.iter) == "range(ALL + 1)"
        )
        source, allow = "{", 0
    assertion = one(loop.body)
    guard(
        isinstance(assertion, ast.Assert)
        and ast.unparse(assertion.test) == "consistent(json_string, allow)"
    )
    helper = function(tree, "consistent", "json_string allow")
    clean(helper, {"fix"})
    guard(isinstance(body(helper)[0], ast.Try))
    initial = body(helper)[0].body[0]
    expect([initial], "res=fix(json_string,allow)")
    return (
        [hop(path, fn, assertion.test), hop(path, helper, initial.value)],
        source,
        allow,
        dict(iteration=site(path, loop)),
    )


def timed(fn, tree, path):
    guard(
        [ast.unparse(n) for n in fn.decorator_list]
        == [
            "settings(deadline=None, suppress_health_check={HealthCheck.data_too_large, "
            "HealthCheck.too_slow})",
            "given(deep_json(2).map(dumps))",
        ]
    )
    guard(ast.unparse(fn.args) == "json_string: str")
    source = function(tree, "deep_json", "depth")
    expect(
        body(source),
        """
        strategy: st.SearchStrategy = st.none() | st.booleans() | st.floats() | st.text()
        for _ in range(depth):
            strategy = (st.lists(strategy,min_size=5,max_size=20) |
                        st.dictionaries(st.text(),strategy,min_size=5,max_size=20))
        return strategy
    """,
    )
    stmt = body(fn)[0]
    guard(
        isinstance(stmt, ast.Assign)
        and isinstance(stmt.value, ast.BinOp)
        and isinstance(stmt.value.op, ast.Mult)
    )
    invocation = stmt.value.left
    guard(isinstance(invocation, ast.Call) and invocation.func.id == "timeit")
    number = one(invocation.keywords)
    guard(
        number.arg == "number"
        and isinstance(number.value, ast.Constant)
        and type(number.value.value) is int
        and 0 < number.value.value <= 10000
    )
    callback = one(invocation.args)
    guard(
        isinstance(callback, ast.Lambda)
        and not ast.unparse(callback.args)
        and ast.unparse(callback.body) == "fix(json_string, 0)"
    )
    return (
        [hop(path, fn, callback.body)],
        "nonempty dumps of depth-two collection",
        0,
        dict(
            number=number.value.value,
            callback=site(path, invocation),
            argument=site(path, fn.decorator_list[-1]),
            contract="timeit.timeit with a zero-argument callable, default setup/timer "
            "and positive literal count, per entered example",
        ),
    )


def literal(fn, path, trees, paths, flags):
    guard(not ast.unparse(fn.args) and not fn.decorator_list)
    api, fast = trees["api"], trees["myelin"]
    public = function(api, "parse_json", "json_string allow_partial parser use_fast_fix")
    ensure = function(api, "ensure_json", "json_string allow_partial use_fast_fix")
    quick = function(fast, "fix_fast", "json_string allow_partial")
    direct = function(trees["complete"], "fix")
    expect(
        body(public),
        """
        if parser is None: from json import loads as parser
        return parser(ensure_json(json_string, allow_partial, use_fast_fix))
    """,
    )
    expect(
        body(ensure),
        """
        if use_fast_fix: head, tail = fix_fast(json_string, allow_partial)
        else: head, tail = fix(json_string, allow_partial)
        return head + tail
    """,
    )
    guard([ast.unparse(n) for n in public.args.defaults] == ["ALL", "None", "True"])
    guard([ast.unparse(n) for n in quick.args.defaults] == ["ALL"])
    returns = []
    checks = []
    for stmt in body(fn)[:3]:
        comparison = None
        if isinstance(stmt, ast.With):
            guard(
                ast.unparse(one(stmt.items)) == "raises(MalformedJSON)"
                and isinstance(one(stmt.body), ast.Expr)
            )
            call = stmt.body[0].value
        else:
            guard(isinstance(stmt, ast.Assert) and isinstance(stmt.test, ast.Compare))
            comparison = stmt.test
            call = comparison.left
        guard(isinstance(call, ast.Call))
        name = call.func.id
        steps = [hop(path, fn, call)]
        env = bind({"fix": direct, "fix_fast": quick, "parse_json": public}[name], call, flags)
        text, bits = env["json_string"], env["allow_partial"]
        if name == "parse_json":
            steps.extend(
                [
                    hop(paths["api"], public, calls(body(public)[1], "ensure_json")),
                    hop(
                        paths["api"],
                        ensure,
                        calls(body(ensure)[0], "fix_fast" if env["use_fast_fix"] else "fix"),
                    ),
                ]
            )
        if name == "fix" or not env.get("use_fast_fix", True):
            return steps, text, bits, dict(preceding=checks)
        delegation, arg, top = tokens(quick, fast, text, bits, flags)
        if isinstance(delegation, ast.Call):
            steps.append(hop(paths["myelin"], quick, delegation))
            return (
                steps,
                text,
                bits,
                dict(
                    preceding=checks,
                    delegate=site(paths["myelin"], delegation),
                    delegated_input=arg,
                    top=top,
                ),
            )
        guard(comparison and isinstance(one(comparison.ops), ast.Eq))
        expected = one(comparison.comparators)
        if name == "parse_json":
            guard(arg in ("[", "{") and ast.unparse(expected) == ("[]" if arg == "[" else "{}"))
        else:
            guard(
                name == "fix_fast"
                and ast.unparse(expected) == repr((arg, "]" if text.startswith("[") else "}"))
            )
        returns.append(delegation.lineno)
        checks.append(
            dict(
                call=site(path, call),
                input=text,
                mask=bits,
                prefix=arg,
                exit=site(paths["myelin"], delegation),
            )
        )
    guard(len(checks) == len(body(fn)))
    return [], None, None, dict(returns=returns, preceding=checks)


def trace(snapshot, target):
    try:
        rev = revision(snapshot)
        pkg, paths, trees, values = provider(rev, target)
        complete = trees["complete"]
        fix, tail, operation, mode = common(complete, paths["complete"])
    except DECLINE:
        return {}
    rows = {}
    for path in sorted(rev.files):
        if not is_test_file(path):
            continue
        tree = rev.tree(path)
        try:
            links = client(rev, path, pkg)
        except DECLINE:
            continue
        for fn in body(tree):
            if not isinstance(fn, ast.FunctionDef) or not fn.name.startswith("test_"):
                continue
            sid = path + "::" + fn.name
            try:
                clean(
                    fn,
                    {
                        "fix",
                        "fix_fast",
                        "parse_json",
                        "consistent",
                        "raises",
                        "PartialJSON",
                        "MalformedJSON",
                        "accumulate",
                        "range",
                        "dumps",
                        "timeit",
                        "float",
                        *values,
                    },
                )
                if len(links) == 1:
                    steps, text, bits, extra = timed(fn, tree, path)
                elif isinstance(body(fn)[0], (ast.For, ast.Assign)):
                    steps, text, bits, extra = cases(fn, tree, path, rev, pkg)
                else:
                    steps, text, bits, extra = literal(fn, path, trees, paths, values)
                if not steps:
                    rows[sid] = dict(reach=False, **extra)
                    continue
                if "delegate" not in extra:
                    steps.append(hop(paths["complete"], fix, calls(body(fix)[0], "_fix")))
                    extra["top"] = True
                    if text == "[":
                        extra.update(end_probe(complete, paths["complete"]))
                links_used = [site(paths["package"], n) for n in body(trees["package"])[:5]]
                rows[sid] = entry(
                    steps + tail,
                    target,
                    input=text,
                    mask=bits,
                    bindings=links + links_used,
                    index=0,
                    guard=operation,
                    mode=mode,
                    **extra,
                )
            except DECLINE:
                continue
    return rows

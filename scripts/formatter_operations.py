"""Prove the executed prefix up to one formatting operation, never its result."""

import ast

from codeimpact.partial_bindings import audit, dotted
from scripts.formatter_bindings import BUILTINS, body, code, integer, names
from scripts.postponed_imports import require, span


def imports(context, path):
    return {
        ast.unparse(s): s
        for s in context["trees"][path].body
        if isinstance(s, (ast.Import, ast.ImportFrom))
    }


def translation(context, path, local, args, statements):
    links = context["links"][path]
    require(local in links)
    origin, fn, stmt = links[local]
    require(origin in context["providers"] and names(fn) == args and not fn.args.defaults)
    require(code(body(fn)) == statements)
    tree = context["trees"][origin]
    values = {ast.unparse(n) for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign))}
    require("_CURRENT = local()" in values)
    if args:
        getter = [
            n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "get_translation"
        ]
        require(len(getter) == 1 and not names(getter[0]))
        require(
            code(body(getter[0]))
            == [
                "try:\n    return _TRANSLATIONS[_CURRENT.locale]\n"
                "except (AttributeError, KeyError):\n    return _TRANSLATIONS[None]"
            ]
        )
        require(
            any(
                v.startswith("_TRANSLATIONS: ")
                and v.endswith(" = {None: gettext_module.NullTranslations()}")
                for v in values
            )
        )
    else:
        require(
            any(
                isinstance(n, ast.Assign)
                and dotted(n.targets[0]) == "_" + local.upper()
                and isinstance(n.value, ast.Dict)
                and all(
                    isinstance(v, ast.Constant) and type(v.value) is str
                    for v in n.value.keys + n.value.values
                )
                for n in tree.body
            )
        )
    return dict(module=origin, binding=span(stmt), definition=span(fn))


def duration(context, path, fn, stmts, value, proof):
    """A finite integer second count using the default unit and 365-day years."""
    require(
        names(fn) == ["value", "months", "minimum_unit"]
        and code(fn.args.defaults) == ["True", "'seconds'"]
    )
    require("import datetime as dt" in imports(context, path))
    require(
        any(isinstance(n, ast.ClassDef) and n.name == "Unit" for n in context["trees"][path].body)
    )
    require(
        len(stmts) == 11
        and code(stmts[:3:2]) == ["tmp = Unit[minimum_unit.upper()]", "min_unit = tmp"]
    )
    require(
        isinstance(stmts[1], ast.If)
        and not stmts[1].orelse
        and ast.unparse(stmts[1].test)
        == "tmp not in (Unit.SECONDS, Unit.MILLISECONDS, Unit.MICROSECONDS)"
    )
    check = stmts[3]
    require(
        isinstance(check, ast.If)
        and ast.unparse(check.test) == "isinstance(value, dt.timedelta)"
        and len(check.orelse) == 1
    )
    convert = check.orelse[0]
    require(isinstance(convert, ast.Try) and not convert.orelse and not convert.finalbody)
    require(
        code(convert.body)
        == ["int(value)", "value = float(value)", "delta = dt.timedelta(seconds=value)"]
    )
    require(
        code(stmts[4:9])
        == [
            "use_months = months",
            "delta = abs(delta)",
            "years = delta.days // 365",
            "days = delta.days % 365",
            "num_months = int(days // 30.5)",
        ]
    )
    days = value // 86400
    years = days // 365
    require(years > 1)
    branch = stmts[9]
    skipped = []
    for expected in ("not years and days < 1", "years == 0", "years == 1"):
        require(isinstance(branch, ast.If) and ast.unparse(branch.test) == expected)
        skipped.append(span(branch.test))
        if expected != "years == 1":
            require(len(branch.orelse) == 1)
            branch = branch.orelse[0]
    require(not branch.orelse)
    last = stmts[-1]
    require(
        isinstance(last, ast.Return)
        and isinstance(last.value, ast.BinOp)
        and isinstance(last.value.op, ast.Mod)
    )
    require(
        ast.unparse(last.value.left)
        == "_ngettext('%d year', '%d years', years).replace('%d', '%s')"
    )
    proof["plural"] = translation(
        context,
        path,
        "_ngettext",
        ["message", "plural", "num"],
        ["return get_translation().ngettext(message, plural, num)"],
    )
    proof.update(days=days, years=years, skipped=skipped)
    return last.value.right, years, "years"


def grouping(context, path, fn, stmts, proof):
    """For finite built-in integers neither string parsing nor rounding executes."""
    require(names(fn) == ["value", "ndigits"] and code(fn.args.defaults) == ["None"])
    require("import math" in imports(context, path))
    require(
        len(stmts) in {6, 7}
        and code(stmts[:2])
        == ["thousands_sep = thousands_separator()", "decimal_sep = decimal_separator()"]
    )
    for name, default in (("thousands_separator", ","), ("decimal_separator", ".")):
        proof[name] = translation(
            context,
            path,
            name,
            [],
            [
                f"try:\n    sep = _{name.upper()}[_CURRENT.locale]\n"
                f"except (AttributeError, KeyError):\n    sep = {default!r}",
                "return sep",
            ],
        )
    check = stmts[2]
    require(
        isinstance(check, ast.Try)
        and len(check.body) == 1
        and not check.orelse
        and not check.finalbody
    )
    choice = check.body[0]
    require(
        isinstance(choice, ast.If)
        and ast.unparse(choice.test) == "isinstance(value, str)"
        and len(choice.orelse) == 2
    )
    finite = choice.orelse[0]
    require(
        isinstance(finite, ast.If)
        and not finite.orelse
        and ast.unparse(finite.test) == "not math.isfinite(float(value))"
        and ast.unparse(choice.orelse[1]) == "float(value)"
    )
    rounding = stmts[3]
    require(
        isinstance(rounding, ast.If)
        and ast.unparse(rounding.test) == "ndigits is not None"
        and code(rounding.orelse) == ["orig = str(value)"]
    )
    require(ast.unparse(stmts[4]) == "orig = orig.replace('.', decimal_sep)")
    loop = stmts[-1]
    require(isinstance(loop, ast.While) and ast.unparse(loop.test) == "True")
    step = loop.body[0]
    require(isinstance(step, ast.Assign) and code(step.targets) == ["new"])
    call = step.value
    require(isinstance(call, ast.Call) and len(call.args) == 3 and dotted(call.args[-1]) == "orig")
    require(
        isinstance(call.args[1], ast.JoinedStr)
        and all(
            isinstance(n, (ast.JoinedStr, ast.FormattedValue, ast.Constant, ast.Name, ast.Load))
            for n in ast.walk(call.args[1])
        )
    )
    require([n.id for n in ast.walk(call.args[1]) if isinstance(n, ast.Name)] == ["thousands_sep"])
    return call, stmts[5:-1]


def terminal(context, path, fn, stmts, proof):
    if len(stmts) > 2:
        call, local = grouping(context, path, fn, stmts, proof)
    else:
        require(len(names(fn)) == 1 and not fn.args.defaults and isinstance(stmts[-1], ast.Return))
        name = names(fn)[0]
        require(name not in BUILTINS | {"re"})
        call = stmts[-1].value
        local = stmts[:-1]
        if isinstance(call, ast.BinOp) and isinstance(call.op, ast.Add):
            require(
                not local
                and isinstance(call.left, ast.Constant)
                and type(call.left.value) is str
                and ast.unparse(call.right) == f"str({name})"
            )
            return literal(stmts[-1])
        require(
            isinstance(call, ast.Call)
            and len(call.args) == 3
            and isinstance(call.args[1], ast.Constant)
            and ast.unparse(call.args[2]) == f"str({name})"
        )
    require(
        dotted(call.func) == "re.sub"
        and not call.keywords
        and isinstance(call.args[0], ast.Constant)
        and type(call.args[0].value) is str
    )
    binding = imports(context, path).get("import re")
    count = audit(fn.body, local=True).counts["re"]
    if local:
        require(code(local) == ["import re"] and count == 1 and not binding)
        binding = local[0]
    else:
        require(binding and not count)
    return dict(
        kind="substitution",
        scope="function" if local else "module",
        binding=span(binding),
        site=span(call),
        expression=ast.unparse(call),
    )


def literal(stmt):
    return dict(kind="return", scope="function", site=span(stmt), expression=ast.unparse(stmt))


def route(context, path, fn, proof):
    value = proof["value"]
    require(
        not audit(fn.body, local=True).counts.keys()
        & (BUILTINS | context["links"][path].keys() | {"Unit", "math", "dt"})
    )
    stmts = body(fn)
    require(stmts)
    proof["path"] = [path + "::" + fn.name]
    if len(stmts) == 3 and isinstance(stmts[0], ast.Assign):
        assign, branch, last = stmts
        require(
            len(names(fn)) == 1
            and not fn.args.defaults
            and len(assign.targets) == 1
            and isinstance(assign.targets[0], ast.Name)
        )
        name = assign.targets[0].id
        expr = assign.value
        require(
            isinstance(expr, ast.BinOp)
            and isinstance(expr.op, ast.FloorDiv)
            and dotted(expr.left) == names(fn)[0]
        )
        divisor = integer(expr.right)
        require(
            divisor > 0
            and isinstance(branch, ast.If)
            and not branch.orelse
            and isinstance(last, ast.Return)
        )
        check = branch.test
        require(
            isinstance(check, ast.Compare)
            and dotted(check.left) == name
            and len(check.ops) == 1
            and isinstance(check.ops[0], ast.LtE)
        )
        value //= divisor
        proof.update(quotient=value, condition=span(check))
        if value <= integer(check.comparators[0]):
            require(
                len(branch.body) == 1
                and isinstance(branch.body[0], ast.Return)
                and isinstance(branch.body[0].value, ast.Constant)
            )
            return literal(branch.body[0])
        call = last.value
    elif len(stmts) == 11:
        call, value, name = duration(context, path, fn, stmts, value, proof)
    else:
        return terminal(context, path, fn, stmts, proof)
    require(isinstance(call, ast.Call) and code(call.args) == [name] and not call.keywords)
    helper = dotted(call.func)
    require(helper in context["links"][path] and helper not in names(fn))
    target, leaf, source = context["links"][path][helper]
    proof.update(forward=span(call), sibling=span(source), helper=span(leaf), argument=value)
    proof["path"].append(target + "::" + leaf.name)
    require(
        not audit(leaf.body, local=True).counts.keys()
        & (BUILTINS | context["links"][target].keys() | {"math"})
    )
    tail = body(leaf)
    require(tail)
    return terminal(context, target, leaf, tail, proof)

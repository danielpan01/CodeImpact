"""Ordered plugin setup, followed where necessary by an explicit method call."""

import ast
import re
from pathlib import PurePosixPath

from codeimpact.partial_bindings import dotted
from scripts.argument_syntax import body, one
from scripts.atlas_core import method, name
from scripts.atlas_plugin_proxy import Roles
from scripts.atlas_plugin_scope import fresh_globals
from scripts.horizon_driver_files import Directory, mapping, payload
from scripts.horizon_driver_runner import _local
from scripts.horizon_driver_scope import assign, dataclass_fields, keywords, text
from scripts.lifecycle_fixtures import arguments
from scripts.scope_companion import check


def before_yield(run, fn, setting, mark):
    check(arguments(fn) == ["request"], "Unknown fixture request")
    marker, branch, *rest = body(fn)
    r = Roles()
    r.match([marker], 'R_mark = request.node.get_closest_marker("R_key")')
    check(
        r["key"] == setting and isinstance(branch, ast.If) and name(branch.test) == r["mark"],
        "Unrelated marker",
    )
    old = len(rest) == 3
    if old:
        update, setup, closing = rest
        r.match(branch.body[:1], 'R_list = R_mark.kwargs.pop("R_opt", [])')
        r.match(branch.orelse[2:], "R_list = []")
        check(
            isinstance(update, ast.AugAssign)
            and isinstance(update.op, ast.Add)
            and name(update.target) == r["list"]
            and isinstance(update.value, ast.Tuple)
            and all(text(item) for item in update.value.elts),
            "Unverified merge",
        )
    else:
        setup, closing = rest
    r.match(branch.body[int(old) :], "R_args = R_mark.args\nR_kwargs = R_mark.kwargs")
    r.match(branch.orelse[:2], "R_args = ()\nR_kwargs = {}")
    check(old or len(branch.orelse) == 2, "Extra marker effect")
    r.match(
        [setup],
        "R_value = R_lib.R_api(*R_args, R_opt=R_list, **R_kwargs)"
        if old
        else "R_value = R_lib.R_api(*R_args, **R_kwargs)",
    )
    r.distinct("mark args kwargs lib value" + (" list" if old else ""))
    check(
        "request" not in r.keys_for("mark args kwargs lib value" + (" list" if old else ""))
        and run.plugin.env[r["lib"]] == "freezegun"
        and r["api"] == "freeze_time",
        "Unknown callable identity",
    )
    fresh_globals(fn, [r["lib"]])
    check(
        isinstance(closing, ast.Try)
        and isinstance(one(closing.body).value, ast.Yield)
        and not closing.handlers
        and bool(closing.finalbody),
        "Missing yield boundary",
    )
    run.add(
        "guard",
        run.target,
        branch.test,
        "Forward one marker argument." if mark else "No marker. Use empty arguments.",
    )
    return setup.value


def fixture_site(run, root, setting, mark):
    """A single request may depend on an earlier provider. Never cross a later yield."""
    seen = set()
    while True:
        check(root not in seen and len(seen) < 8, "Fixture dependency cycle")
        seen.add(root)
        provider = run.providers[root]
        fn = run.rev.node(provider.symbol)
        check(provider.scope == "function", "Unsupported provider scope")
        if provider.symbol == run.target:
            run.add(
                "fixture",
                run.target,
                fn.decorator_list[0],
                f"Resolve {root} to its unique function-scoped provider.",
            )
            if arguments(fn):
                return before_yield(run, fn, setting, mark)
            row = one(body(fn))
            check(
                isinstance(row, ast.Return) and isinstance(row.value, ast.Constant),
                "Unknown first operation",
            )
            return row.value
        arg = one(fn.args.args)
        root = one(arguments(fn))
        run.add("request", provider.symbol, arg, f"First resolve the prerequisite {root}.")


def _allocation(run, provider, setting):
    symbol = provider.symbol
    fn = run.rev.node(symbol)
    request, tmp, config = arguments(fn)
    check(
        request == "request" and tmp == "tmp_path" and provider.scope == "function",
        "Unknown constructor prerequisites",
    )
    dep = run.providers[config]
    check(
        dep.scope == "function"
        and arguments(run.rev.node(dep.symbol)) == ["tmp_path_factory"]
        and isinstance(_local(run, dep), Directory),
        "Unverified configuration file",
    )
    rows = body(fn)
    r = Roles(cfg=config)
    r.match(rows[:1], "R_dir = R_path(request.config.option.R_opt)")
    r.external(run.plugin.env, path="pathlib.Path")
    check(setting[0] == r["opt"], "Different configured option")
    mkdir = rows[1].value
    check(
        isinstance(rows[1], ast.Expr)
        and mkdir.func.attr == "mkdir"
        and not mkdir.args
        and not keywords(mkdir),
        "Unproven temporary root",
    )
    dest = mkdir.func.value
    check(
        isinstance(dest, ast.NamedExpr)
        and isinstance(dest.value, ast.BinOp)
        and isinstance(dest.value.op, ast.Div)
        and name(dest.value.left) == tmp,
        "Unexpected constructor state",
    )
    # The local prerequisite and provider may share pytest's function-scoped root.
    if not run.generated:
        run.storage.shared.add(symbol)
    folder = run.storage.empty(symbol).child(text(dest.value.right))
    run.storage.folder(folder)
    r["out"] = name(dest.target)
    r.match(rows[2:3], "yield R_cls(R_dir, R_out, R_cfg)")
    r.distinct("path dir out cls cfg")
    check({tmp, request}.isdisjoint(r.keys_for("path dir out cls cfg")), "Rebound prerequisites")
    fresh_globals(fn, r.keys_for("path cls"))
    cls = run.plugin.env[r["cls"]]
    fields = dataclass_fields(cls, run.plugin.env)
    check(
        list(fields.values())[:3] == [None] * 3 and len(fields) == 4, "Constructor field mismatch"
    )
    src, dst, cfg, count = fields
    check(
        isinstance(fields[count], ast.Constant)
        and type(fields[count].value) is int
        and fields[count].value == 0,
        "Unknown initial count",
    )
    run.add("fixture", symbol, fn.decorator_list[0], "Set up the requested provider.")
    run.add(
        "constructor",
        symbol,
        rows[2].value.value,
        f"Construct {cls.name} with a fresh {dst} and initial counter 0.",
    )
    run.add("yield", symbol, rows[2].value, "Provide this receiver. Cleanup remains pending.")
    return cls, src, dst, count


def _consume(run, key, other, cls):
    local = {}
    fn = run.test
    env = run.unit.env
    if other:
        extra = one(other)
        local[extra] = _local(run, run.providers[extra])
    fresh_globals(fn, [k for k, v in env.items() if v == "pathlib.Path"] + ["__file__"])
    check(key in arguments(fn), "Provider never bound")
    for stmt in body(fn)[:6]:
        if isinstance(stmt, ast.Assign):
            lhs, value = assign(stmt)
            if isinstance(value, ast.Dict):
                check(lhs not in local and lhs != key, "Replaced value")
                local[lhs] = payload(value, local)
                continue
            if isinstance(value, ast.Attribute) and value.attr == "parent":
                r = Roles()
                r.match([stmt], "R_local = R_path(__file__).parent.parent")
                r.external(env, path="pathlib.Path")
                check(not run.generated and lhs not in local and lhs != key, "Unknown file root")
                local[lhs] = PurePosixPath(run.unit.path).parent.parent
                continue
        check(
            isinstance(stmt, (ast.Expr, ast.Assign)) and isinstance(stmt.value, ast.Call),
            "No immediate method invocation",
        )
        call = stmt.value
        check(not call.args and name(call.func.value) == key, "Different receiver")
        callee = method(cls, call.func.attr)
        check(
            not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(callee)),
            "Calling a generator does not enter its method body",
        )
        check(
            run.plugin.path + "::" + cls.name + "." + callee.name == run.target, "Different method"
        )
        values = keywords(call)
        obj, extra, source = [a.arg for a in callee.args.args]
        answers, default = callee.args.defaults
        check(
            isinstance(answers, ast.Dict)
            and not answers.keys
            and isinstance(default, ast.Constant)
            and default.value is None
            and values.keys() <= {extra, source},
            "Ambiguous method arguments",
        )
        if extra in values:
            check(isinstance(payload(values[extra], local), dict), "Unknown answer mapping")
        selected = None
        if source in values:
            expr = values[source]
            if isinstance(expr, ast.Name):
                selected = local[expr.id]
            else:
                check(
                    run.path_literal
                    and env[name(expr.func)] == "pathlib.Path"
                    and not keywords(expr)
                    and text(one(expr.args)) == "HORIZON_PATH",
                    "Unverified template path",
                )
                selected = run.path_literal
            check(isinstance(selected, (Directory, PurePosixPath)), "Not a literal directory")
        run.consumer("invocation", call, f"Invoke {cls.name}.{callee.name} on the yielded value.")
        return callee, selected, Roles(self=obj, extra=extra, src=source)
    raise ValueError("No receiver consumption")


def receiver_site(run, requested, setting):
    key, *other = requested
    cls, src, dst, count = _allocation(run, run.providers[key], setting)
    fn, selected, r = _consume(run, key, other, cls)
    directory = selected or setting[1]
    check(isinstance(directory, (Directory, PurePosixPath)), "Missing directory witness")
    r.update(default=src, dst=dst, count=count)
    choose, glob, search, mkdir, incr, worker = body(fn)
    r.match([choose], "R_src = R_src or R_self.R_default")
    files, pattern = assign(glob)
    check(dotted(pattern.func) == r["src"] + ".glob" and not keywords(pattern), "Unknown selection")
    prefix = text(one(pattern.args)).removesuffix(".*")
    check(
        text(one(pattern.args)) == prefix + ".*" and re.fullmatch(r"[a-zA-Z0-9_-]+", prefix),
        "Unsupported file pattern",
    )
    r["files"] = files
    check(
        isinstance(search, ast.Try)
        and not search.finalbody
        and not search.orelse
        and name(one(search.handlers).type) == "StopIteration",
        "Unknown search",
    )
    r.match(
        search.body,
        """
        R_yaml = next(R_item for R_item in R_files if R_item.suffix in [".yaml", ".yml"])
    """,
    )
    if isinstance(directory, PurePosixPath):
        keys, path = mapping(run.rev, directory, prefix, {".yaml", ".yml"})
        origin = path
    else:
        file, (keys, site) = run.storage.candidate(directory, prefix, {".yaml", ".yml"})
        check(isinstance(keys, dict), "Expected a literal YAML mapping")
        origin = str(file.path)
        run.add("storage", directory.tag, site, "Last complete mapping written to " + origin + ".")
    run.add(
        "iteration",
        run.target,
        one(search.body).value,
        "Exactly one eligible ordinary input, " + origin + ".",
    )
    expr = mkdir.value
    check(
        isinstance(mkdir, ast.Expr)
        and expr.func.attr == "mkdir"
        and not keywords(expr)
        and not expr.args
        and isinstance(expr.func.value, ast.NamedExpr),
        "Unknown output setup",
    )
    dest = expr.func.value
    r["output"] = name(dest.target)
    path = dest.value
    check(
        isinstance(path, ast.BinOp)
        and isinstance(path.op, ast.Div)
        and dotted(path.left) == r["self"] + "." + dst,
        "Unverified output root",
    )
    head, counter = path.right.values
    check(
        re.fullmatch("[A-Za-z0-9_-]{1,48}", text(head))
        and dotted(counter.value) == r["self"] + "." + count
        and counter.conversion == -1
        and text(one(counter.format_spec.values)) == "03d",
        "Unverified counter",
    )
    r.match([incr], "R_self.R_count += 1")
    check(isinstance(worker, ast.Try) and not worker.finalbody, "Unknown protected region")
    load, guard, operation = worker.body[:3]
    r.match([load], "R_map = R_reader.safe_load(R_yaml.read_text())")
    check(
        isinstance(guard, ast.If) and not guard.orelse and isinstance(one(guard.body), ast.Raise),
        "Unknown mapping guard",
    )
    r.match([ast.Expr(guard.test)], '"R_key" not in R_map')
    check(r["key"] in keys, "Required key missing")
    run.add("guard", run.target, guard.test, f"The selected mapping contains {r['key']!r}.")
    _, call = assign(operation)
    values = keywords(call)
    r["api"] = name(call.func)
    r.external(run.plugin.env, reader="yaml", api="copier.run_copy")
    r.distinct("self extra src files yaml output map reader api")
    fresh_globals(fn, r.keys_for("reader api") + ["next", "str"])
    check(
        not call.args
        and values.keys()
        <= {"src_path", "dst_path", "unsafe", "defaults", "user_defaults", "vcs_ref"}
        and name(values["user_defaults"]) == r["extra"],
        "Unknown worker arguments",
    )
    for key, value in [("src_path", r["src"]), ("dst_path", r["output"])]:
        node = values[key]
        check(
            dotted(node.func) == "str" and not keywords(node) and name(one(node.args)) == value,
            "Unresolved path conversion",
        )
    check(
        all(
            isinstance(values[k], ast.Constant) and type(values[k].value) in (bool, str)
            for k in values.keys() - {"src_path", "dst_path", "user_defaults"}
        ),
        "Dynamic option",
    )
    return call

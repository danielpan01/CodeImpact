"""Trace one failed await or one definite success. Never infer another attempt."""

import ast

from codeimpact.partial_bindings import audit
from scripts import policy_calls
from scripts.postponed_imports import require, span
from scripts.retry_contracts import FUNCTIONS, check, function, matches
from scripts.transfer_bindings import RESERVED, alias, decorator, instance, policy_header, safe


def clean(seq):
    local = audit(seq, local=True)
    require(not (local.wildcard or local.blocked - {"self"}))
    require(all(n == 1 for n in local.counts.values()) and not RESERVED & local.counts.keys())
    require(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for s in seq for n in ast.walk(s)))


def select_driver(seq, names, row):
    """One plain await of an undecorated helper. Its local scope replaces the test scope."""
    (stmt,) = seq
    require(isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Await))
    call = stmt.value.value
    require(isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and not call.keywords)
    helper = names[call.func.id]
    row.update(
        source_id=row["client"] + "::" + helper.name,
        outer=span(call),
        helper=span(helper),
    )
    row["path"] = [row["source_id"], *row["path"]]
    if not call.args:
        result = function(helper, "", coro=True)
        clean(result)
        return result
    (flag,) = call.args
    require(isinstance(flag, ast.Constant) and type(flag.value) is bool)
    (param,) = helper.args.args
    name = safe(param.arg)
    statements = function(helper, name + ": bool", coro=True)
    # The first target reads the length of an empty list. Nothing appends until
    # *after* the policy decision. Ignore later assertions but audit all bindings.
    init, branch, job, clock, driver, *tail = statements
    check([init, clock], "errors=[]\ncurrent=monotonic()")
    require(name not in {"errors", "current", "before_retry", job.name, "len", "monotonic"})
    require(isinstance(branch, ast.If) and ast.unparse(branch.test) == name)
    for nodes, coro in [(branch.body, True), (branch.orelse, False)]:
        (hook,) = nodes
        require(hook.name == "before_retry")
        check(function(hook, "info", coro=coro), "errors.append((info,monotonic()))")
    require(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for s in tail for n in ast.walk(s)))
    local = audit(tail, local=True)
    require(not (local.wildcard or local.blocked))
    require(not local.counts.keys() & (RESERVED | names.keys() | {name, "errors", job.name}))
    clean([init, job, clock, driver])
    row.update(
        hook_choice=flag.value,
        helper_param=name,
        hook_definition=span((branch.body if flag.value else branch.orelse)[0]),
        initial=span(init),
        condition=span(branch.test),
    )
    return [job, driver]


def target_and_policy(seq, names, extras, slices, row, version):
    *prefix, job, driver = seq
    dec, arg, hook = decorator(job)
    require(isinstance(arg, ast.Name) and safe(arg.id) != job.name)
    if isinstance(driver, ast.If):
        require("guard" in extras and "b" in slices)
        check([ast.Expr(value=driver.test)], "sys.version_info >= (3, 10)")
        require(version == (3, 10))
        check(driver.orelse, "return")
        row.update(version=list(version), guard=span(driver.test))
        (driver,) = driver.body
    call = policy_calls.driven(driver, job.name)
    require(not call.args)
    target = function(job, "", coro=True, decorators=[ast.unparse(dec)])
    row.update(
        job=row["source_id"] + "." + job.name,
        call=span(call),
        decorator=span(dec),
        binding="decorator",
    )
    if "hook_choice" in row:
        require(hook and ast.unparse(hook) == "before_retry" and "clock" in extras)
        require(
            arg.id not in {"errors", "current", "before_retry", row["helper_param"]}
            and job.name != "before_retry"
        )
        check(target, "length=len(errors)\nif length==4: return 1\nraise RuntimeError(f'{length}')")
        row["length"] = span(target[0])
        return names[arg.id], target[-1]
    (stmt,) = target
    if hook:
        require("b" in slices and isinstance(hook, ast.Name))
        callback = prefix.pop()
        require(callback.name == hook.id and hook.id != arg.id)
        (action,) = function(callback, "info", coro=isinstance(callback, ast.AsyncFunctionDef))
        if prefix:
            (flag,) = prefix
            check([flag], "fail=True")
            require(arg.id != "fail")
            for branch in (action, stmt):
                require(isinstance(branch, ast.If) and not branch.orelse)
                check([ast.Expr(value=branch.test)], "fail")
            (action,) = action.body
            (stmt,) = stmt.body
            row.update(captured=span(flag), condition=span(target[0].test))
        policy_calls.failure(action)
        row.update(hook_definition=span(callback))
    else:
        if prefix and isinstance(prefix[0], FUNCTIONS):
            candidate = prefix.pop(0)
            policy_header(candidate)
            names[candidate.name] = candidate
        if prefix:
            require("a" in slices)
            (assignment,) = prefix
            alias(assignment, names, row)
            require(arg.id == assignment.targets[0].id)
            row["binding"] = "alias"
        elif arg.id == extras.get("configured"):
            require("a" in slices)
            row.update(binding="partial", partial=extras["partial"], bind=extras["bind"])
        else:
            require("outer" in row)
    if isinstance(stmt, ast.Raise):
        policy_calls.failure(stmt)
    return names[arg.id], stmt


def decision(policy, names, lib, row, failure):
    """Reuse the existing tuple, coroutine and custom awaitable protocols."""
    ops = row["operations"]
    ops["invoke"] = lib["invoke"]
    modern = lib["modern"]
    # Narrow extensions for a constant malformed tuple, a zero first delay,
    # and an exception-specific first result. None calls arbitrary user code.
    special = None
    if isinstance(policy, ast.FunctionDef) and ast.unparse(policy.args) == "info":
        items = function(policy, "info")
        if matches(items, "return False, (info.fails - 1) * 0.1"):
            special = ([False, 0.0], items[0])
        elif matches(
            items, "if isinstance(info.exception,KeyError): return True,0\nreturn False,0.1"
        ):
            row["exception_test"] = span(items[0].test)
            key = ast.unparse(failure.exc.func) == "KeyError"
            special = ([True, 0], items[0].body[0]) if key else ([False, 0.1], items[1])
        elif (
            len(items) == 1
            and isinstance(items[0], ast.Return)
            and isinstance(items[0].value, ast.Tuple)
            and len(items[0].value.elts) < 2
            and all(isinstance(n, ast.Constant) for n in items[0].value.elts)
        ):
            special = (None, items[0])
    if special:
        pair, stmt = special
        if modern:
            ops["inspect"] = lib["inspect"]
        ops["unpack"] = lib["unpack"]
        source, outcome = {"return": span(stmt)}, "tuple"
    else:
        outcome, pair, source = policy_calls.result(policy, names, modern, ops, lib)
    if pair and not pair[0] and "hook_definition" in row:
        ops["hook"] = lib["hook"]
    return dict(row, outcome=outcome, pair=pair, unpacked=pair is not None, source=source)


def trace(scoped, sid, lib, slices, version):
    client, name = sid.split("::")
    globals_, imported, extras = scoped
    names = globals_.copy()
    test = names[name]
    seq = function(test, "", coro=True, decorators=["pytest.mark.asyncio"])
    clean(seq)
    row = dict(
        client=client,
        provider=lib["path"][-1].split("::")[0],
        source_id=sid,
        test=span(test),
        package_import=imported,
        operations={},
        **{
            k: lib[k]
            for k in (
                "path",
                "definition",
                "modern",
                "export",
                "factory",
                "target",
                "dispatch",
                "lookups",
                "lookup_definition",
                "attempt",
            )
        },
    )
    if len(seq) == 1:
        require("b" in slices)
        seq = select_driver(seq, names, row)
    # A local definition cannot borrow a custom awaitable class from globals.
    types = {name for name, obj in names.items() if isinstance(obj, ast.ClassDef)}
    if types:
        require(
            not any(
                isinstance(node, (*FUNCTIONS, ast.ClassDef)) and node.name in types for node in seq
            )
        )
    if any(isinstance(node, ast.ClassDef) for node in seq):
        require("a" in slices)
        policy, stmt = instance(seq, names, row)
    else:
        policy, stmt = target_and_policy(seq, names, extras, slices, row, version)
    policy_header(policy)
    row.update(policy=span(policy), policy_name=policy.name)
    if isinstance(stmt, ast.Return):
        require(isinstance(stmt.value, ast.Constant) or "class_id" in row)
        return dict(row, outcome="success", success=span(stmt))
    if "length" not in row:
        policy_calls.failure(stmt)
    row.update(failure=span(stmt), info=lib["info"])
    return decision(policy, names, lib, row, stmt)

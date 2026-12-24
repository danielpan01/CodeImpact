"""Bounded policy identities. Keep the selected instance distinct from its class."""

import ast
from copy import copy

from codeimpact import analyzer
from codeimpact.partial_bindings import PartialBindings, audit
from scripts import policy_calls
from scripts.postponed_imports import require, span
from scripts.retry_contracts import FUNCTIONS, body, check, function, matches

RESERVED = policy_calls.RESERVED | {"len", "sys", "isinstance", "self"}


def safe(name):
    require(name not in RESERVED and not name.startswith("__"))
    return name


def scope(snapshot, path, root):
    """The existing passive scope, optionally with a sys import or one module partial."""
    extras = {}
    text = snapshot.files[path]
    if "import sys" in text or "functools" in text:
        require(not any(ch in text for ch in "\r\f\v\x85\u2028\u2029"))
        tree = ast.parse(text)
        lines = text.splitlines(keepends=True)
        remove = []
        for node in body(tree):
            if matches([node], "import sys"):
                require("guard" not in extras)
                extras["guard"] = span(node)
            elif isinstance(node, ast.ImportFrom) and node.module == "functools":
                require("partial" not in extras and not node.level)
                (alias,) = node.names
                require(alias.name == "partial")
                factory = safe(alias.asname or alias.name)
                extras["partial"] = span(node)
            elif isinstance(node, ast.Assign):
                require("partial" in extras and "configured" not in extras)
                (target,) = node.targets
                require(isinstance(target, ast.Name) and isinstance(node.value, ast.Call))
                require(len(node.value.args) == 2 and not node.value.keywords)
                require(isinstance(node.value.args[1], ast.Constant))
                extras["configured"] = safe(target.id)
                extras["bind"] = span(node)
            else:
                continue
            # Never discard a compound line containing another statement.
            require(node.col_offset == 0 and node.lineno == node.end_lineno)
            line = lines[node.lineno - 1].encode()[node.end_col_offset :].strip()
            require(not line or line.startswith(b"#"))
            remove.append(node.lineno)
        require(remove)
        for i in remove:
            lines[i - 1] = "\n"
        snapshot = snapshot.model_copy(update={"files": snapshot.files | {path: "".join(lines)}})
    names, site = policy_calls.scope(snapshot, path, root)
    require(not (RESERVED & names.keys()))
    if text.startswith("import pytest\nfrom time import monotonic\n"):
        extras["clock"] = True
    if "partial" in extras:
        require(all("functools" not in p.removesuffix(".py").split("/") for p in snapshot.files))
        name = extras["configured"]
        require(factory not in names and name not in names and name != factory)
        resolver = PartialBindings(
            {path: tree}, {analyzer.module_name(path): path}, analyzer.import_targets
        )
        _, ident, _ = resolver.call_target(path, name, tree.body[-1], [], True)
        require(ident and ident.startswith(path + "::"))
        policy = names[ident.split("::")[1]]
        names[name] = bind_first(policy)
    return names, site, extras


def bind_first(policy):
    """Drop only a proven, unused leading argument. The next slot receives RetryInfo."""
    first, second = policy.args.args
    require(safe(second.arg) != first.arg and first.arg not in RESERVED - {"self"})
    function(policy, f"{first.arg}, {second.arg}", coro=isinstance(policy, ast.AsyncFunctionDef))
    require(not any(isinstance(n, ast.Name) and n.id == first.arg for n in ast.walk(policy)))
    bound = copy(policy)
    bound.args = copy(policy.args)
    bound.args.args = [second]
    return bound


def policy_header(node):
    require(isinstance(node, FUNCTIONS))
    safe(node.name)
    require(
        not (node.decorator_list or node.returns or node.type_params or node.args.defaults)
        and not node.args.kwonlyargs
        and all(n.annotation is None for n in ast.walk(node.args) if isinstance(n, ast.arg))
    )


def decorator(job):
    require(isinstance(job, ast.AsyncFunctionDef))
    safe(job.name)
    (dec,) = job.decorator_list
    require(isinstance(dec, ast.Call) and ast.unparse(dec.func) == "retry")
    if dec.keywords:
        (keyword,) = dec.keywords
        require(keyword.arg == "retry_policy" and not dec.args)
        return dec, keyword.value, None
    require(1 <= len(dec.args) <= 2)
    return dec, dec.args[0], dec.args[1] if len(dec.args) == 2 else None


def alias(node, names, row):
    (target,) = node.targets
    require(isinstance(target, ast.Name) and isinstance(node.value, ast.Name))
    require(safe(target.id) not in names and "alias" not in row)
    names[target.id] = names[node.value.id]
    policy_header(names[target.id])
    row["alias"] = span(node)


def first_attempt(target, call, state, row):
    """Fresh object, no writes between construction and the first awaited call."""
    if not call.args:
        if len(target) == 1:
            require(isinstance(target[0], ast.Raise) or isinstance(target[0].value, ast.Constant))
            return target[0]
        require(len(state) == 1)
        field = next(iter(state))
        value = state[field]
        require(type(value) is int)
        if len(target) == 2:
            check(target, f"assert self.{field} == {value}\nreturn self.{field}")
            return target[-1]
        inc, branch, ret = target
        check([inc, ret], f"self.{field} += 1\nreturn self.{field}")
        require(isinstance(branch, ast.If) and not branch.orelse)
        limit = branch.test.comparators[0]
        require(isinstance(limit, ast.Constant) and type(limit.value) is int)
        check([ast.Expr(value=branch.test)], f"self.{field} < {limit.value}")
        require(value + 1 < limit.value)
        row.update(increment=span(inc), condition=span(branch.test))
        (failure,) = branch.body
        return failure
    check([ast.Expr(value=call.args[0])], "True")
    require(len(call.args) == 1 and len(state) == 1)
    field = next(iter(state))
    require(state[field] is False)
    branch, fallback = target
    require(isinstance(branch, ast.If) and not branch.orelse and branch.test.id == "value_error")
    previous, write, failure = branch.body
    check([previous, write], f"if self.{field}: return 1\nself.{field}=True")
    policy_calls.failure(fallback)
    row.update(condition=span(branch.test), previous=span(previous.test), write=span(write))
    return failure


def instance(seq, names, row):
    """A local class with one decorated entry and at most two independently built objects."""
    while isinstance(seq[0], FUNCTIONS):
        policy = seq.pop(0)
        policy_header(policy)
        names[policy.name] = policy
    cls = seq.pop(0)
    require(isinstance(cls, ast.ClassDef) and not (cls.bases or cls.keywords or cls.decorator_list))
    require(not cls.type_params and safe(cls.name) not in names)
    *members, job = body(cls)
    dec, argument, hook = decorator(job)
    require(hook is None)
    local = audit(cls.body)
    require(not local.wildcard and all(c == 1 for c in local.counts.values()))
    require(not (local.counts.keys() & RESERVED))
    state = {}
    methods = {}
    slot = None
    for item in members:
        if isinstance(item, ast.Assign):
            (key,) = item.targets
            require(isinstance(key, ast.Name) and isinstance(item.value, ast.Constant))
            state[safe(key.id)] = item.value.value
        elif isinstance(item, ast.FunctionDef) and item.name == "__init__":
            require("constructor" not in row)
            args = item.args.args
            require(len(args) in {1, 2} and args[0].arg == "self")
            param = safe(args[1].arg) if len(args) == 2 else None
            (write,) = function(item, "self, " + param if param else "self")
            (attr,) = write.targets
            require(isinstance(attr, ast.Attribute) and ast.unparse(attr.value) == "self")
            require(safe(attr.attr) not in local.counts)
            if param:
                check([write], f"self.{attr.attr}={param}")
                slot = attr.attr
            else:
                require(isinstance(write.value, ast.Constant))
                state[attr.attr] = write.value.value
            row.update(constructor=span(item), store=span(write))
        else:
            policy_header(item)
            methods[item.name] = item
    row.update(
        class_id=row["source_id"] + "." + cls.name,
        class_range=span(cls),
        constructed=[],
        decorator=span(dec),
    )
    objects = {}

    def construct(expr):
        require(isinstance(expr, ast.Call) and ast.unparse(expr.func) == cls.name)
        require(not expr.keywords and len(row["constructed"]) < 2)
        row["constructed"].append(span(expr))
        if slot:
            (arg,) = expr.args
            require(isinstance(arg, ast.Name))
            policy_header(names[arg.id])
            return names[arg.id]
        require(not expr.args)
        return None

    while isinstance(seq[0], ast.Assign):
        stmt = seq.pop(0)
        if isinstance(stmt.value, ast.Name):
            alias(stmt, names, row)
        else:
            (dest,) = stmt.targets
            require(isinstance(dest, ast.Name) and safe(dest.id) not in names)
            objects[dest.id] = (construct(stmt.value), span(stmt.value))
    driver = seq.pop(0)
    require(not audit(seq, local=True).counts)
    if isinstance(driver, ast.Assert):
        require(isinstance(driver.test, ast.Compare))
        awaited = driver.test.left
    else:
        require(isinstance(driver, ast.Expr))
        awaited = driver.value
    require(isinstance(awaited, ast.Await) and isinstance(awaited.value, ast.Call))
    call = awaited.value
    require(
        isinstance(call.func, ast.Attribute) and call.func.attr == job.name and not call.keywords
    )
    receiver = call.func.value
    if isinstance(receiver, ast.Name):
        configured, selected = objects[receiver.id]
    else:
        configured, selected = construct(receiver), span(receiver)
    row.update(receiver=ast.unparse(receiver), selected=selected)
    if isinstance(argument, ast.Constant):
        key = argument.value
        require(isinstance(key, str) and key.isidentifier() and safe(key) != job.name)
        if key == slot:
            policy = configured
            row["binding"] = "constructor"
        else:
            require(key not in state)
            method = methods[key]
            require(method.args.args[0].arg == "self")
            policy = bind_first(method)
            row["binding"] = "bound"
    else:
        require(isinstance(argument, ast.Name) and argument.id not in local.counts)
        policy = names[argument.id]
        row["binding"] = "decorator"
    signature = "self, value_error: bool=False" if call.args else "self"
    target = function(job, signature, coro=True, decorators=[ast.unparse(dec)])
    row.update(job=row["class_id"] + "." + job.name, call=span(call))
    return policy, first_attempt(target, call, state, row)

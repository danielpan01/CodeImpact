"""A source grammar for first-request construction through eager and deferred proxies.

Only the prefix through a compression call with primitive arguments is eligible.
Patterns bind roles across ASTs. They contain no project or test identity.
"""

import ast
from functools import lru_cache
from textwrap import dedent

from codeimpact.partial_bindings import audit, dotted
from scripts.argument_syntax import body, one
from scripts.atlas_core import method, module, name
from scripts.atlas_plugin_scope import (
    fresh_globals,
    ordinary,
    parameters,
    signature,
)
from scripts.lifecycle_fixtures import arguments
from scripts.lifecycle_ir import scalar, valid_name
from scripts.safeproof_flow import mangled
from scripts.scope_companion import Blocked, check


@lru_cache(maxsize=32)
def pattern(text):
    # Only static analyzer-owned grammar fragments reach this cache.
    return ast.parse(dedent(text)).body


class Roles(dict):
    """Unify role variables across the statements of one scope, never source text."""

    def match(self, actual, source):
        self._unify(pattern(source), actual)

    def _unify(self, model, value):
        if isinstance(model, str) and model.startswith("R_"):
            check(valid_name(value) and self.setdefault(model[2:], value) == value, "Rebound role")
            return
        check(type(model) is type(value), "Unknown factory control flow")
        if isinstance(model, ast.AST):
            for key, field in ast.iter_fields(model):
                self._unify(field, getattr(value, key))
        elif isinstance(model, list):
            check(len(model) == len(value), "Unverified prefix length")
            for item, actual in zip(model, value, strict=True):
                self._unify(item, actual)
        else:
            check(model == value, "Unexpected factory binding")

    def keys_for(self, names):
        return [self[k] for k in names.split()]

    def distinct(self, names):
        values = self.keys_for(names)
        check(len(values) == len(set(values)), "Competing bindings")

    def external(self, env, **items):
        check(all(env[self[k]] == v for k, v in items.items()), "External binding conflict")


def encoder(programs, functions):
    """Only an mtime edit on an already resolved compression operation."""
    result = []
    for p, fn in zip(programs, functions, strict=True):
        ordinary(fn)
        check(not fn.args.kwonlyargs, "Encoder requires a positional argument")
        arg = one(arguments(fn))
        where = p.refs[fn].partition("::")[0]
        expr = one(body(fn))
        call = expr.value
        check(
            isinstance(expr, ast.Return) and isinstance(call, ast.Call) and len(call.keywords) <= 1,
            "Expected a direct encoding call",
        )
        roles = Roles(arg=arg)
        roles.match(
            [ast.Expr(ast.Call(call.func, call.args, []))],
            "R_archive.compress(R_serializer.dumps(R_arg))",
        )
        roles.external(p.env[where], archive="gzip", serializer="pickle")
        fresh_globals(fn, roles.keys_for("archive serializer"))
        if call.keywords:
            kw = one(call.keywords)
            check(
                kw.arg == "mtime"
                and isinstance(kw.value, ast.Constant)
                and type(kw.value.value) is int
                and 0 <= kw.value.value < 2**32,
                "Unknown encoding option",
            )
        result.append(call)
    check(
        ast.dump(result[0].func) == ast.dump(result[1].func)
        and ast.dump(one(result[0].args)) == ast.dump(one(result[1].args))
        and ast.dump(result[0]) != ast.dump(result[1]),
        "Unmatched compression edit",
    )
    return result


class Factory:
    """Bind the factory at its definition site, before choosing an allocation route."""

    def __init__(self, p, fn, target):
        ordinary(fn)
        self.p = p
        self.target = target
        self.symbol = p.refs[fn]
        self.path = self.symbol.partition("::")[0]
        self.env = p.env[self.path]
        r = self.roles = Roles()
        r.match(
            body(fn),
            """
            R_counter = R_it.count()
            if R_type.isfunction(R_make) or R_type.isbuiltin(R_make):
                R_make = R_bind(R_adapter, R_make)
                return R_proxy(R_mem, R_counter, R_make, R_lock, R_write, R_read, R_debug)
            return R_bind(R_proxy, R_mem, R_counter, R_make, R_lock, R_write, R_read, R_debug)
        """,
        )
        r.external(self.env, it="itertools", type="inspect", bind="functools.partial")
        fresh_globals(fn, r.keys_for("it type bind adapter proxy"))
        r.distinct("counter make mem lock write read debug")
        a = fn.args
        check(
            not (a.vararg or a.kwarg or a.posonlyargs or a.defaults)
            and one(a.args).arg == r["make"]
            and [x.arg for x in a.kwonlyargs] == r.keys_for("mem lock write read debug"),
            "Unknown factory arguments",
        )
        required, lock, write, read, debug = a.kw_defaults
        check(
            required is None
            and lock.value is True
            and debug.value is None
            and p.refs[self.env[name(write)]] == target
            and isinstance(self.env[name(read)], ast.FunctionDef),
            "Unverified encoder default",
        )
        self.fn = fn
        self.proxy = self.env[r["proxy"]]
        check(
            isinstance(self.proxy, ast.ClassDef)
            and not self.proxy.bases
            and isinstance(self.env[r["adapter"]], ast.ClassDef),
            "Unknown proxy class",
        )

    def dispatch(self, kind):
        counter, guard, partial = body(self.fn)
        self.p.add("factory", self.symbol, counter, "Allocate a fresh instance counter.")
        eager = kind in {"function", "builtin"}
        self.p.add(
            "guard", self.symbol, guard.test, "Function or built-in target is " + str(eager) + "."
        )
        if eager:
            self.p.add(
                "constructor",
                self.symbol,
                guard.body[-1].value,
                "Eager proxy construction with empty initial arguments.",
            )
        else:
            self.p.add(
                "return",
                self.symbol,
                partial.value,
                "Return a partial. No proxy has been allocated yet.",
            )

    def allocate(self, call, locked):
        p = self.p
        cls = self.proxy
        # A returned partial is not a receiver until it is invoked.
        arg_items = [] if call is None else call.args
        check(len(arg_items) <= 8 and (call is None or not call.keywords), "Unknown proxy input")
        for node in arg_items:
            scalar(node)
        fn = method(cls, "__init__")
        ordinary(fn)
        args = fn.args
        check(
            not (args.defaults or args.posonlyargs or args.kwonlyargs)
            and args.vararg
            and args.kwarg
            and len(args.args) == 8,
            "Unknown constructor parameters",
        )
        r = Roles(
            zip(
                "self mem counter make lock write read debug".split(),
                [v.arg for v in args.args],
                strict=True,
            )
        )
        r.update(args=args.vararg.arg, kwargs=args.kwarg.arg)
        rows = body(fn)
        r.match(
            rows[:7],
            """
            R_self.R_saved = R_mem
            R_self.R_index = next(R_counter)
            R_self.R_local = R_it.count()
            R_self.R_receiver = None
            R_self.R_locked = R_lock
            R_self.R_encoder = R_write
            R_self.R_decoder = R_read
        """,
        )
        r.external(self.env, it="itertools")
        fresh_globals(fn, ["next", r["it"]])
        prefix = rows[7:]
        if isinstance(prefix[0], ast.If):
            r.match(
                prefix[:1],
                """
                if R_debug == "pdb":
                    R_debug = R_self.R_breakpoint
            """,
            )
            prefix = prefix[1:]
        r.match(
            prefix[:2],
            """
            R_self.R_logger = R_debug
            R_call = R_self.R_builder("__init__", R_args, R_kwargs)
        """,
        )
        guard = r.keys_for("saved index local receiver locked encoder decoder logger")
        unique = {mangled(cls, k) for k in guard}
        check(
            len(unique) == len(guard)
            and unique.isdisjoint(mangled(cls, n) for n in audit(cls.body).counts)
            and all(not k.startswith("__") or not k.endswith("__") for k in guard),
            "Descriptor or field collision",
        )
        symbol = p.refs[cls] + ".__init__"
        p.add(
            "constructor",
            symbol,
            fn,
            f"Fresh proxy with locked={locked} and {len(arg_items)} initial positional arguments.",
        )
        p.add(
            "storage",
            symbol,
            rows[5],
            "Store the verified encoder on " + mangled(cls, r["encoder"]) + ".",
        )
        p.add(
            "invocation",
            symbol,
            prefix[1].value,
            "Build the initial request before any lookup or lock decision.",
        )
        helper = method(cls, r["builder"])
        ordinary(helper)
        check(not helper.args.kwonlyargs, "Builder requires positional arguments")
        owner, _, values, named = arguments(helper)
        h = Roles(owner=owner, values=values, named=named, encoder=r["encoder"])
        h.match(body(helper)[:1], "R_request = R_owner.R_encoder((R_values, R_named))")
        helper_id = p.refs[cls] + "." + helper.name
        p.add(
            "receiver", helper_id, body(helper)[0].value.func, "Read the same fresh proxy encoder."
        )
        p.add(
            "invocation",
            helper_id,
            body(helper)[0].value,
            "Pass the initial tuple and empty keyword mapping.",
        )


def _resolve(p, node):
    local = name(node)
    fresh_globals(p.test, [local])
    return p.env[p.path][local]


def _classify(p, node):
    if isinstance(node, ast.Name):
        value = _resolve(p, node)
        if isinstance(value, ast.ClassDef):
            return "class"
        if isinstance(value, ast.FunctionDef) and not value.decorator_list:
            return "function"
    if isinstance(node, ast.Attribute):
        cls = _resolve(p, node.value)
        check(isinstance(cls, ast.ClassDef) and not cls.bases, "Unknown static owner")
        item = method(cls, node.attr)
        check(
            dotted(one(item.decorator_list)) == "staticmethod" and not node.attr.startswith("__"),
            "Ambiguous descriptor",
        )
        return "function"
    raise Blocked("Unknown proxy target")


def _kwargs(call):
    check(isinstance(call, ast.Call) and all(k.arg for k in call.keywords), "Computed argument")
    out = {k.arg: k.value for k in call.keywords}
    check(len(out) == len(call.keywords), "Repeated argument")
    return out


def _test_prefix(p, defaults):
    """Only a short passive prefix. Never skip an unknown call to look for a later witness."""
    rows = body(p.test)
    known = {}
    for n in rows[:8]:
        if isinstance(n, ast.Assign) and isinstance(
            n.value, (ast.List, ast.Dict, ast.Constant, ast.Name)
        ):
            dest = name(one(n.targets))
            check(dest not in known and dest not in parameters(p.test), "Replaced local")
            value = n.value
            if isinstance(value, ast.Name):
                value = known.get(value.id) or _resolve(p, value)
            if isinstance(value, ast.List):
                check(not value.elts, "Unknown list")
            if isinstance(value, ast.Dict):
                check(not value.keys, "Unknown mapping")
            known[dest] = value
        elif isinstance(n, ast.FunctionDef):
            check(
                n.name not in known
                and n.name not in parameters(p.test)
                and not n.decorator_list
                and not n.args.defaults
                and not any(n.args.kw_defaults)
                and not n.returns
                and not any(
                    isinstance(arg, ast.arg) and arg.annotation for arg in ast.walk(n.args)
                ),
                "Unknown nested header",
            )
            signature(n, {})
            known[n.name] = n
        elif isinstance(n, ast.Assert):
            left = n.test.left
            check(
                name(left) in defaults
                and isinstance(one(n.test.ops), ast.Is)
                and one(n.test.comparators).value is False,
                "Unverified earlier assertion",
            )
        else:
            if isinstance(n, ast.With):
                context = one(n.items).context_expr
                if dotted(context.func) == "pytest.raises":
                    check(
                        not one(n.items).optional_vars
                        and not context.keywords
                        and p.env[p.path]["pytest"] == "pytest",
                        "Unknown raises context",
                    )
                    fresh_globals(p.test, ["pytest"])
                    exc = one(context.args)
                    if name(exc) == "RuntimeError":
                        fresh_globals(p.test, ["RuntimeError"])
                    else:
                        cls = _resolve(p, exc)
                        check(
                            isinstance(cls, ast.ClassDef) and name(one(cls.bases)) == "Exception",
                            "Unverified expected exception",
                        )
                    p.add(
                        "setup",
                        p.sid,
                        context,
                        "Enter expected-exception context before evaluating the body.",
                    )
                    rows = n.body
            return rows, known
        rows = rows[1:]
    raise Blocked("Missing explicit invocation")


def _expression(stmt):
    check(isinstance(stmt, (ast.Assign, ast.Expr, ast.Return)), "Unverified preceding statement")
    return stmt.value


def direct(p, target):
    rows, known = _test_prefix(p, set())
    root = _expression(rows[0])
    check(isinstance(root, ast.Call), "No factory invocation")
    call = root.func if isinstance(root.func, ast.Call) else root
    key = name(call.func)
    fn = known.get(key) or _resolve(p, call.func)
    factory = Factory(p, fn, target)
    kind = _classify(p, one(call.args))
    kw = _kwargs(call)
    mem, lock = factory.roles.keys_for("mem lock")
    check(
        mem in kw and kw.keys() <= {mem, lock} and isinstance(known[name(kw[mem])], ast.Dict),
        "Unknown storage or custom encoder",
    )
    locked = kw[lock].value if lock in kw else True
    check(type(locked) is bool, "Computed lock")
    if key not in known:
        p.add(
            "import",
            module(p.path),
            p.origins[p.path, key],
            "Unique package binding for the requested factory.",
        )
    p.add(
        "invocation",
        p.sid,
        call,
        "Invoke the factory with fresh empty memory and the default encoder.",
    )
    factory.dispatch(kind)
    if kind == "class":
        if call is root:
            alias = name(one(rows[0].targets))
            check(alias not in parameters(p.test), "Reassigned fixture")
            root = _expression(rows[1])
            check(
                isinstance(root, ast.Call) and name(root.func) == alias, "Uncalled factory partial"
            )
        p.add("invocation", p.sid, root, "Invoke this returned class partial.")
        factory.allocate(root, locked)
    else:
        factory.allocate(None, locked)

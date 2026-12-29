"""Lower a restricted set of call prefixes to ordered, source-located logging events."""

import ast

from codeimpact.real_evaluate import require
from scripts.atlas_core import body, only, span
from scripts.horizon_scope import bound_names
from scripts.logging_syntax import (
    bind,
    framework,
    ident,
    immediate,
    literal,
    location,
    mapping,
    method,
    owner,
    params,
    severity,
    shape,
    strings,
)


def visible(s, fn, extra=()):
    require(not bound_names(fn) & (s.table.keys() | set(extra)), "Local shadows provider binding")


def level(expr, s, env):
    if type(expr) is ast.Name and expr.id in env:
        return env[expr.id]
    if type(expr) is ast.Constant and type(expr.value) is str:
        return expr.value
    return severity(expr, s.imports)


def new_component(expr, s):
    require(type(expr) is ast.Call and not expr.args and not expr.keywords, "Unknown component")
    name = ident(expr.func)
    cls = s.defs[name]
    return name, owner(cls, s.imports)


class Route:
    def __init__(self, c, linked):
        self.s = c.source
        self.c = c
        self.steps = linked + c.steps
        if self.s.setup:
            self.steps.insert(
                0,
                dict(
                    role="package-map",
                    path="pyproject.toml",
                    module=self.s.module,
                    directory=".",
                    site=self.s.config_site,
                ),
            )
        self.assumptions = [
            "CPython-3.12-logging-v1",
            "isolated-test",
            "clean-logging-manager",
            "project-imports",
        ]
        self.env = {}
        self.writes = set()
        self.context = {}
        self.error = {}
        self.filter = None
        self.extra = {}
        self.exception = False
        self.record = []
        self.emit = None

    def step(self, n, role, **facts):
        self.steps.append(location(self.s.path, n, role, **facts))

    def event(self, n, op, receiver, **values):
        self.step(n, op, receiver=receiver, **values)

    def register(self, rows, depth=0):
        """SSA configuration prefix. Consumers must prove all recorded guards."""
        require(depth <= 2 and len(rows) <= 20, "Configuration bound")
        s = self.s
        for n in rows:
            if type(n) is ast.If:
                require(not n.orelse, "Alternative configuration")
                if type(n.test) is ast.Name:
                    flag = s.table[n.test.id]
                    require(type(flag.value) is ast.Compare, "Unknown condition")
                    self.assumptions.append("unset:" + literal(flag.value.left.args[0]))
                    self.step(n.test, "environment-unset", declaration=span(flag))
                    continue
                if type(n.test) is ast.UnaryOp:
                    guard = shape(n.test, "not V_log.V_group")
                else:
                    guard = shape(n.test, "len(V_log.V_group) == 0")
                require(guard["group"] in ("handlers", "filters"), "Unknown guard")
                self.event(n.test, "empty", guard["log"], group=guard["group"])
                self.register(n.body, depth + 1)
                continue
            if type(n) is ast.Assign:
                dest = only(n.targets)
                if type(dest) is ast.Attribute:
                    self.event(n, "local-only", shape(n, "V_log.propagate = False")["log"])
                    continue
                key = ident(dest)
                require(key not in self.writes | s.table.keys(), "Rebinding")
                self.writes.add(key)
                v = n.value
                if type(v) is ast.Constant:
                    self.env[key] = literal(v)
                    self.event(n, "constant", key, value=self.env[key])
                elif type(v) is ast.BinOp:
                    parts = shape(v, "V_left + X_right")
                    require(
                        type(self.env[parts["left"]]) is str
                        and type(literal(parts["right"])) is str,
                        "Unknown concatenation",
                    )
                    self.env[key] = self.env[parts["left"]] + literal(parts["right"])
                    self.event(n, "constant", key, value=self.env[key])
                elif type(v) is ast.Name:
                    if v.id in s.table:
                        init = s.table[v.id].value
                        require(
                            framework(init.func, s.imports) == "tempfile.gettempdir",
                            "Unknown directory",
                        )
                        self.assumptions.append("temporary-directory")
                        self.event(n, "directory", key, origin=span(init))
                    else:
                        self.event(n, "alias", key, source=v.id)
                elif type(v.func) is ast.Name and v.func.id in s.defs:
                    component, base = new_component(v, s)
                    require(component == s.cls, "Unknown constructor effects")
                    require(base in ("logging.Formatter", "logging.Filter"), "Unknown component")
                    self.event(n, "component", key, component=component)
                elif type(v.func) is ast.Attribute and v.func.attr == "join":
                    args = shape(v, "os.path.join(V_dir,V_file)")
                    require(
                        s.imports.get("os") == "os" and type(self.env[args["file"]]) is str,
                        "Unverified path",
                    )
                    self.event(n, "file", key, directory=args["dir"])
                else:
                    callee = framework(v.func, s.imports)
                    require(not v.keywords, "Unverified constructor")
                    if callee in ("logging.Logger", "logging.getLogger"):
                        [name, *levels] = v.args
                        require(len(levels) == int(callee == "logging.Logger"), "Unknown logger")
                        val = level(name, s, self.env) if type(name) is ast.Name else literal(name)
                        self.logger(
                            n, key, val, level(levels[0], s, self.env) if levels else None, callee
                        )
                    elif callee == "logging.StreamHandler":
                        require(not v.args, "Unknown stream")
                        self.event(n, "handler", key)
                    elif callee == "logging.FileHandler":
                        self.assumptions.append("file-handler-open")
                        self.event(n, "handler", key, file=ident(only(v.args)))
                    else:
                        raise ValueError("Dynamic configuration")
                continue
            require(
                type(n) is ast.Expr and type(n.value) is ast.Call and not n.value.keywords,
                "Unresolved control flow",
            )
            v = n.value
            key = ident(v.func.value)
            arg = only(v.args)
            if v.func.attr == "setLevel":
                self.event(n, "threshold", key, value=level(arg, s, self.env))
            elif v.func.attr == "addHandler":
                self.event(n, "attach", key, handler=ident(arg))
            elif v.func.attr in ("addFilter", "setFormatter"):
                op = "filter" if v.func.attr == "addFilter" else "format"
                if type(arg) is ast.Name:
                    self.event(n, op, key, reference=arg.id)
                elif (
                    type(arg.func) is ast.Attribute
                    and framework(arg.func, s.imports) == "logging.Formatter"
                ):
                    require(
                        op == "format"
                        and not arg.args
                        and [kw.arg for kw in arg.keywords] == ["fmt", "datefmt"],
                        "Format effects",
                    )
                    fmt, date = [self.env[ident(kw.value)] for kw in arg.keywords]
                    require(
                        type(fmt) is str and "%(message)s" in fmt and type(date) is str,
                        "Unknown formatter",
                    )
                    self.event(n, "standard-format", key)
                else:
                    cls, base = new_component(arg, s)
                    require(
                        cls == s.cls
                        or op == "filter"
                        and hasattr(self, "stack")
                        and cls == self.stack[0],
                        "Unknown registration effect",
                    )
                    require(
                        base == ("logging.Filter" if op == "filter" else "logging.Formatter"),
                        "Component type",
                    )
                    self.event(n, op, key, component=cls)
                    if op == "filter" and cls != s.cls:
                        self.filter = cls
            else:
                raise ValueError("Unknown configuration call")

    def logger(self, n, key, name, initial, source):
        require(
            type(name) is str and name and name != "root" and name not in self.s.ambient,
            "Unowned logger",
        )
        self.event(n, "logger", key, name=name, initial=initial, source=source)

    def emission(self, stmt, receiver=None, *, exception=False, wrapper=None):
        require(type(stmt) is ast.Expr and type(stmt.value) is ast.Call, "Unknown delivery")
        call = stmt.value
        key = ident(call.func.value)
        require(receiver is None or key == receiver, "Wrong logger receiver")
        verb = call.func.attr
        require(
            verb in ("debug", "info", "warning", "error", "critical", "exception")
            and exception == (verb == "exception"),
            "Unknown logging call",
        )
        msg = only(call.args)
        if wrapper:
            require(ident(msg) == wrapper, "Wrong message")
        else:
            require(type(literal(msg)) is str, "Nonliteral message")
        if call.keywords:
            kw = only(call.keywords)
            require(kw.arg == "extra" and type(kw.value) is ast.Dict, "Unknown extra")
            self.extra = mapping(kw.value)
        self.exception = exception
        self.emit = location(
            self.c.path if receiver else self.s.path,
            call,
            "emit",
            receiver=key,
            verb=verb,
            extra=self.extra,
        )

    def wrapper(self, fn, forced):
        s = self.s
        visible(s, fn, {"str", "len"})
        if not fn.args.vararg:
            immediate(fn)
            params(fn, 0)
            require(
                not forced and not self.c.call.args and not self.c.call.keywords, "Unbound function"
            )
            *prefix, last = body(fn)
            self.register(prefix)
            self.emission(last)
            return
        require(
            not fn.args.args
            and not fn.decorator_list
            and (forced or not self.c.call.keywords)
            and (forced or type(literal(only(self.c.call.args))) is str),
            "Wrapper arguments",
        )
        join, init, lookup, guard = body(fn)
        parts = shape(
            join,
            "V_msg = X_separator.join([str(V_item) for V_item in V_args])",
            args=fn.args.vararg.arg,
        )
        require(type(literal(parts["separator"])) is str, "Join delimiter")
        self.step(join, "message")
        start = s.defs[shape(init, "V_setup()")["setup"]]
        immediate(start)
        visible(s, start, {"len"})
        params(start, 0)
        check, *rows, store = body(start)
        require(
            type(check) is ast.If and not check.orelse and type(only(check.body)) is ast.Return,
            "Cache guard",
        )
        binding = shape(check.test, "V_cache[X_key] is not None")
        key = literal(binding["key"])
        cache = s.table[binding["cache"]]
        require(type(key) is str and mapping(cache.value)[key] is None, "Prior logger")
        self.step(init, "configure")
        self.step(check.test, "cache-empty", key=key, origin=span(cache))
        self.register(rows)
        log = shape(store, "V_cache[X_key] = V_log", **binding)["log"]
        dest = shape(lookup, "V_dest = V_cache[X_key]", **binding)["dest"]
        require(
            dest != parts["msg"]
            and type(guard) is ast.If
            and not guard.orelse
            and ident(guard.test) == dest,
            "Ambiguous cache read",
        )
        self.event(store, "store", log, key=key)
        self.event(lookup, "load", dest, key=key)
        self.event(guard.test, "truth", dest)
        self.emission(only(guard.body), wrapper=parts["msg"])
        require(self.emit["receiver"] == dest, "Wrong cached logger")

    def scoped(self, fn):
        s, c = self.s, self.c
        visible(s, fn)
        deco = only(fn.decorator_list)
        require(framework(deco, s.imports) == "contextlib.contextmanager", "Unverified entry")
        name, normal, error, stream, lvl = params(fn, 5, 4)
        log, ctx, err, output, level_node = bind(fn, c.call)
        shape(output, "sys.stderr")
        require(c.imports.get("sys") == "sys", "Unknown stream")
        self.context, self.error = mapping(ctx), mapping(err)
        self.steps.append(
            location(
                c.path,
                c.call,
                "context-arguments",
                arguments=[
                    dict(
                        name=arg,
                        site=span(value),
                        origin=s.path if value in fn.args.defaults else c.path,
                    )
                    for arg, value in zip(
                        (name, normal, error, stream, lvl),
                        (log, ctx, err, output, level_node),
                        strict=True,
                    )
                ],
            )
        )
        threshold = severity(level_node, s.imports if level_node in fn.args.defaults else c.imports)
        group = only(body(fn))
        require(
            type(group) is ast.Try and not group.handlers and not group.orelse and group.finalbody,
            "Unknown generator entry",
        )
        a, b, y = group.body
        left = shape(a, "V_cls.V_push(V_normal, V_cls.V_first)", normal=normal)
        right = shape(
            b,
            "V_cls.V_push(V_error, V_cls.V_second)",
            error=error,
            cls=left["cls"],
            push=left["push"],
        )
        self.stack = (left["cls"], left["push"], left["first"], right["second"])
        self.step(a, "push-normal", fields=self.context)
        self.step(b, "push-error", fields=self.error)
        route = shape(
            y,
            "yield V_factory(V_name,V_handler(V_stream),V_level)",
            name=name,
            stream=stream,
            level=lvl,
        )
        require(s.imports[route["handler"]] == "logging.StreamHandler", "Handler identity")
        factory = s.defs[route["factory"]]
        immediate(factory)
        visible(s, factory, {"len"})
        key, sink, degree = params(factory, 3, 1)
        self.writes.update((key, sink, degree))
        self.env.update({key: literal(log), degree: threshold})
        self.event(y.value.value.args[1], "handler", sink)
        *rows, ret = body(factory)
        self.register(rows)
        require(
            type(ret) is ast.Return and self.filter == left["cls"], "Missing context registration"
        )
        self.event(ret, "return", ident(ret.value))
        key = ident(only(c.entry.items).optional_vars)
        self.event(y, "yield", key)
        self.emission(c.entry.body[0], key)

    def instance(self, cls):
        s, c = self.s, self.c
        require(
            owner(cls, s.imports) == "logging.Logger"
            and len(body(cls)) in (2, 3)
            and all(
                type(m) is ast.FunctionDef
                and (
                    m.name in ("__init__", "_log")
                    or not m.name.startswith("_")
                    and m.name
                    not in (
                        "handle",
                        "filter",
                        "makeRecord",
                        "callHandlers",
                        "isEnabledFor",
                        "setLevel",
                        "addHandler",
                        "getEffectiveLevel",
                        "findCaller",
                        "debug",
                        "info",
                        "warning",
                        "error",
                        "critical",
                        "exception",
                    )
                )
                for m in body(cls)
            ),
            "Dynamic logger",
        )
        ctor = method(cls, "__init__")
        visible(s, ctor, {"super"})
        this, name, ctx, lvl = params(ctor, 4, 2)
        require(
            not c.call.keywords
            and 1 <= len(c.call.args) <= 2
            and literal(ctor.args.defaults[0]) is None,
            "Constructor arguments",
        )
        self.context = mapping(c.call.args[1] if len(c.call.args) == 2 else None)
        init, assign, *rows = body(ctor)
        shape(init, "super().__init__(V_name,V_level)", name=name, level=lvl)
        field = shape(
            assign, "V_self.V_field = V_ctx if V_ctx is not None else {}", self=this, ctx=ctx
        )["field"]
        require(
            field not in {f.name for f in body(cls)}
            and not field.startswith("_")
            and field
            not in (
                "level",
                "name",
                "disabled",
                "filters",
                "handlers",
                "manager",
                "parent",
                "propagate",
                "filter",
                "handle",
                "addHandler",
                "isEnabledFor",
                "info",
                "debug",
                "warning",
                "error",
                "critical",
                "exception",
                "makeRecord",
                "callHandlers",
                "findCaller",
                "getEffectiveLevel",
            ),
            "Logger shadow",
        )
        dest = ident(only(c.entry.targets))
        self.writes.update((this, name, ctx, lvl))
        self.logger(
            init,
            this,
            literal(c.call.args[0]),
            severity(ctor.args.defaults[-1], s.imports),
            "logging.Logger",
        )
        self.step(
            assign,
            "instance-context",
            fields=self.context,
            constructor=span(ctor),
            level_default=span(ctor.args.defaults[-1]),
        )
        self.register(rows)
        self.steps.append(location(c.path, c.entry, "construct", receiver=dest, source=this))
        current = c.rows[1]
        if type(current) is ast.Assign:
            parts = shape(current, "V_dest = V_log.V_child(X_extra)", log=dest)
            fn = method(cls, parts["child"])
            visible(s, fn)
            arg, extra = params(fn, 2)
            merge, create, ret = body(fn)
            merged = shape(
                merge, "V_new = {**V_arg.V_field, **V_extra}", arg=arg, field=field, extra=extra
            )["new"]
            make = shape(
                create,
                "V_result = V_arg.__class__(name=V_arg.name, level=V_arg.level, context=V_new)",
                arg=arg,
                new=merged,
            )
            require(
                (name, lvl, ctx) == ("name", "level", "context")
                and merged != arg
                and type(parts["extra"]) is ast.Dict,
                "Child keyword bindings",
            )
            shape(ret, "return V_result", result=make["result"])
            dest = parts["dest"]
            self.context.update(mapping(parts["extra"]))
            self.steps.append(location(c.path, current, "child-call"))
            self.step(merge, "merge-child", fields=self.context)
            self.event(
                create,
                "child",
                dest,
                source=parts["log"],
                constructor=span(ctor),
                handler=span(rows[0]),
            )
            self.step(ret, "return-child")
            current = c.rows[2]
        exception = type(current) is ast.Try
        if exception:
            shape(only(current.body), "raise TypeError(X_value)")
            require(type(literal(current.body[0].exc.args[0])) is str, "Unknown exception")
            h = only(current.handlers)
            require(ident(h.type) == "Exception" and not h.name, "Exception handler")
            self.steps.append(location(c.path, current.body[0], "raise"))
            current = h.body[0]
        self.emission(current, dest, exception=exception)
        override = method(cls, "_log")
        visible(s, override, {"super"})
        obj, lev, msg, args, exc, ext, stack = params(override, 7, 3)
        require(
            exc == "exc_info"
            and ext == "extra"
            and stack == "stack_info"
            and [literal(d) for d in override.args.defaults] == [None, None, False],
            "Forwarding signature",
        )
        a, b, d = body(override)
        shape(a, "if V_extra is None: V_extra = {}", extra=ext)
        shape(b, "V_extra.update(V_obj.V_field)", extra=ext, obj=obj, field=field)
        shape(
            d,
            "super()._log(V_level,V_msg,V_args,V_exc,V_extra,V_stack)",
            level=lev,
            msg=msg,
            args=args,
            exc=exc,
            extra=ext,
            stack=stack,
        )
        self.record = [
            location(s.path, b, "merge-instance", fields=self.context),
            location(s.path, d, "forward-record"),
        ]

    def context_filter(self):
        """Prove two distinct thread-local stacks and an accepting record update."""
        s = self.s
        name, push, normal, error = self.stack
        cls = s.defs[name]
        require(owner(cls, s.imports) == "logging.Filter" and len(body(cls)) <= 9, "Unknown filter")
        attrs = {}
        for n in body(cls):
            if type(n) is ast.Assign:
                key = ident(only(n.targets))
                require(not key.startswith("_"), "Dynamic filter attribute")
                attrs[key] = literal(n.value)
            else:
                require(n.name == "__init__" or not n.name.startswith("__"), "Filter override")
        require(
            type(attrs[normal]) is str
            and type(attrs[error]) is str
            and attrs[normal] != attrs[error]
            and not any(attrs[k].startswith("__") for k in (normal, error)),
            "Overlapping stacks",
        )
        init = method(cls, "__init__")
        [obj] = params(init, 1)
        shape(body(init), "super(V_name,V_obj).__init__()", name=name, obj=obj)

        def static(key):
            fn = only(f for f in body(cls) if getattr(f, "name", None) == key)
            require(
                ident(only(fn.decorator_list)) == "staticmethod"
                and not any(
                    isinstance(x, (ast.Yield, ast.YieldFrom, ast.Await)) for x in ast.walk(fn)
                ),
                "Deferred merge",
            )
            visible(s, fn, {"getattr", "setattr"})
            return fn

        writer = static(push)
        context, key = params(writer, 2)
        st = shape(
            body(writer),
            """V_items = getattr(V_store,V_key,[])
V_items.append(V_ctx if V_ctx else {})
setattr(V_store,V_key,V_items)""",
            ctx=context,
            key=key,
        )
        require(
            st["items"] not in (context, key)
            and framework(s.table[st["store"]].value.func, s.imports) == "threading.local",
            "Unknown storage",
        )
        filter_fn = method(cls, "filter")
        visible(s, filter_fn)
        receiver, record = params(filter_fn, 2)
        a, b, copy, guard, remove, update, accept = body(filter_fn)
        x = shape(a, "V_normal = V_cls.V_merge(V_r.V_key)", cls=name, r=receiver, key=normal)
        y = shape(
            b,
            "V_error = V_cls.V_merge(V_r.V_key)",
            cls=name,
            r=receiver,
            key=error,
            merge=x["merge"],
        )
        reader = static(x["merge"])
        [arg] = params(reader, 1)
        v = shape(
            body(reader),
            """V_seq=getattr(V_store,V_arg,None)
if V_seq is None: return {}
V_values={}
for V_one in V_seq: V_values.update(V_one)
return V_values""",
            store=st["store"],
            arg=arg,
        )
        require(len({v["seq"], v["values"], v["one"], arg}) == 4, "Stack alias")
        out = shape(copy, "V_out=V_normal.copy()", normal=x["normal"])["out"]
        require(len({receiver, record, x["normal"], y["error"], out}) == 5, "Context rebinding")
        shape(
            guard,
            "if V_record.levelname != 'INFO': V_out.update(V_error)",
            record=record,
            out=out,
            error=y["error"],
        )
        drop = shape(remove, "[V_out.pop(V_key,None) for V_key in V_reserved]", out=out)
        shape(update, "V_record.__dict__.update(V_out)", record=record, out=out)
        shape(accept, "return True")
        self.record.extend(
            [
                location(s.path, reader, "read-stacks", storage=span(writer)),
                location(s.path, guard.test, "non-info"),
                location(s.path, update, "update-record"),
                location(s.path, accept, "accept"),
            ]
        )
        return strings(s.table[drop["reserved"]].value)

    def finish(self):
        require(self.emit is not None, "No emission")
        if self.c.test_owner and any(x["role"] == "setup" for x in self.steps):
            self.assumptions.append("stdlib-patch-setup")
        self.steps.append(self.emit)
        self.drop = []
        if self.filter:
            self.assumptions.append("fresh-thread-local")
            self.drop = self.context_filter()
        self.steps.extend(self.record)
        require(len(self.steps) <= 64, "Trace bound")
        return self


def format_prefix(s):
    cls = s.defs[s.cls]
    entry = method(cls, "format")
    visible(s, entry)
    obj, record = params(entry, 2)
    first = body(entry)[0]
    if type(first) is ast.Return:
        call = first.value
    else:
        require(
            type(first) is ast.Assign and type(only(first.targets)) is ast.Name,
            "Unresolved formatter entry",
        )
        call = first.value
    shape(call, "V_self.V_member(V_record)", self=obj, member=s.member, record=record)
    visible(s, s.fn, {"isinstance", "dict", "len", "str", "hasattr"})
    self, record = params(s.fn, 2)
    items = body(s.fn)
    fields = shape(items[0], "V_fields=[]")["fields"]
    require(fields != record, "Field alias")
    loop = only(x for x in items if type(x) is ast.For)
    prefix = items[1 : items.index(loop)]
    if prefix:
        # Literal string messages with no formatting arguments. No dict branch.
        first, branch, severity, degree, time, error, host, pid = prefix

        def add(n, expr):
            shape(n, "V_fields.append((X_key," + expr + "))", fields=fields, record=record)
            require(type(literal(n.value.args[0].elts[0])) is str, "Unknown field name")

        add(first, "V_record.name")
        require(type(branch) is ast.If, "Message dispatch")
        shape(branch.test, "isinstance(V_record.msg,dict)", record=record)
        text, check, append = branch.orelse
        msg = shape(text, "V_msg=str(V_record.msg)", record=record)["msg"]
        require(
            msg not in (fields, record) and type(check) is ast.If and not check.orelse,
            "Message shadowing",
        )
        shape(check.test, "len(V_record.args)>0", record=record)
        v = shape(append, "V_fields.append((X_key,V_msg))", fields=fields, msg=msg)
        literal(v["key"])
        add(severity, "V_record.levelname")
        add(degree, "V_record.levelno + 10")
        require(
            s.imports.get("datetime") == "datetime.datetime"
            and s.imports.get("socket") == "socket"
            and s.imports.get("os") == "os",
            "Unverified prefix",
        )
        add(time, "datetime.utcnow().isoformat()")
        shape(error.test, "V_record.exc_info", record=record)
        require(type(error) is ast.If and not error.orelse, "Exception prefix")
        shape(
            only(error.body),
            "V_fields.append((X_err,{X_key:V_self.formatException(V_record.exc_info),"
            "X_other:V_self.formatStack(V_record.stack_info) if V_record.stack_info else None}))",
            fields=fields,
            self=self,
            record=record,
        )
        require(
            self not in (fields, msg)
            and all(
                type(literal(n)) is str
                for n in [
                    error.body[0].value.args[0].elts[0],
                    *error.body[0].value.args[0].elts[1].keys,
                ]
            ),
            "Exception dictionary",
        )
        add(host, "socket.gethostname()")
        add(pid, "os.getpid()")
    return call, fields, loop


def build(c, linked, fn, event):
    from scripts.logging_syntax import socket_handler

    r = Route(c, linked)
    if event:
        key, steps = socket_handler(c, fn, event)
        r.steps.extend(steps)
        r.assumptions.append("stdlib-mock-first-effect")
        fn = c.source.defs[key]
    if type(fn) is ast.ClassDef:
        require(not event and type(c.entry) is ast.Assign, "Unproven instance")
        r.instance(fn)
    elif type(c.entry) is ast.With and not event:
        r.scoped(fn)
    else:
        require(event or type(c.entry) is ast.Expr, "Unknown wrapper")
        r.wrapper(fn, event)
    return r.finish()

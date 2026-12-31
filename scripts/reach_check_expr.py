"""Expressions: names, calls, displays, comprehensions, text and suspension points."""

import ast

from scripts.reach_check_outer import SINCE
from scripts.reach_check_source import mangled, targets
from scripts.reach_check_values import (
    END,
    MISSING,
    Dct,
    Env,
    Frame,
    Func,
    Gen,
    Inst,
    Iter,
    Lst,
    Out,
    Raised,
    Slc,
    St,
    Stop,
    Subsumed,
    Super,
    Tup,
    class_of,
)

SIGNS = {
    ast.Add: "+",
    ast.Sub: "-",
    ast.Mult: "*",
    ast.Div: "/",
    ast.FloorDiv: "//",
    ast.Mod: "%",
    ast.Pow: "**",
    ast.LShift: "<<",
    ast.RShift: ">>",
    ast.BitAnd: "&",
    ast.BitOr: "|",
    ast.BitXor: "^",
    ast.MatMult: "@",
    ast.USub: "-",
    ast.UAdd: "+",
    ast.Invert: "~",
    ast.Not: "not",
    ast.Eq: "==",
    ast.NotEq: "!=",
    ast.Lt: "<",
    ast.LtE: "<=",
    ast.Gt: ">",
    ast.GtE: ">=",
}


class Inner:
    """The scope of a comprehension."""

    __slots__ = ("generator", "kind", "mangle", "names", "nonlocals", "outer")

    def __init__(self, names, mangle):
        self.kind, self.names, self.outer, self.nonlocals = "inner", names, (), ()
        self.mangle, self.generator = mangle, False


class Expressions:
    """Evaluation of one expression in the running frame."""

    def ev(self, node, f):
        self.steps -= 1
        if self.steps < 0:
            raise Stop("the step limit is exhausted")
        if f.pre:
            found = f.pre.pop(id(node), MISSING)
            if found is not MISSING:
                return found
        ops = self.marks.start.get(id(node))
        if ops is not None:
            for op in ops:
                self.arrive(op)
        return EVALUATORS[type(node)](self, node, f)

    def enters(self, node):
        """The evaluation of a part begins that has no value of its own."""
        for op in self.marks.start.get(id(node), ()):
            self.arrive(op)

    def done(self, node):
        """The operands of a node are evaluated."""
        op = self.marks.finish.get(id(node))
        if op is not None:
            self.arrive(op)

    def passes(self, node, index):
        op = self.marks.after.get((id(node), index))
        if op is not None:
            self.arrive(op)

    # Names.

    def e_Constant(self, node, f):
        return node.value

    def e_Name(self, node, f):
        value = f.env.vars.get(node.id, MISSING)
        if value is not MISSING and f.env.code.kind != "module":
            return value
        return self.load_name(mangled(node.id, f.env.code.mangle), f)

    def load_name(self, name, f):
        env = f.env
        first = True
        while env is not None and env.code.kind != "module":
            code = env.code
            if first or code.kind != "class":
                if name in env.vars:
                    return env.vars[name]
                if name in code.outer or (code.kind == "class" and name in code.names):
                    break  # a class body looks its own names up in the module, never in between
                if name in code.names and code.kind != "class":
                    if first:
                        text = f"cannot access local variable '{name}'"
                        self.fail(UnboundLocalError, text)
                    self.fail(NameError, f"cannot access free variable '{name}'")
            env, first = env.up, False
        return self.load_global(name, f.module)

    def load_global(self, name, module):
        if name in module.ns:
            self.arrive(module.tags.get(name))
            return module.ns[name]
        if not module.library:
            self.arrive(self.marks.absent.get((module.path, "", name)))
        found = self.builtins.get(name, MISSING)
        recent = f"builtins.{name}" in SINCE
        if recent and found is MISSING:
            raise Stop(f"{name} differs between releases")
        if found is not MISSING and (not recent or self.since(f"builtins.{name}", NameError)):
            return found
        if module.name in self.starred:
            found = module.ns[name] = self.find(self.starred[module.name][-1], name)
            return found
        error = self.exception(NameError, f"name '{name}' is not defined")
        error.attrs["name"] = name
        raise Raised(error)

    def store_name(self, name, value, f, tag=None):
        env = f.env
        name = mangled(name, env.code.mangle)
        while env.code.kind == "inner" and name not in env.code.names:
            env = env.up
        code = env.code
        if code.kind == "module" or name in code.outer:
            module = f.module
            module.ns[name] = value
            own = None
            if code.kind == "module" and not module.library:
                own = self.renamed((module.path, "", name), f) or tag or self.inherited(f)
            if own or tag:
                module.tags[name] = own or tag
            else:
                module.tags.pop(name, None)
            if code.kind != "module":
                self.writes.append((module, name))
            return
        if code.kind == "class":
            own = self.renamed((code.path, code.qual, name), f) or tag or self.inherited(f)
            env.vars[name] = value
            if own:
                f.tags[name] = own
            else:
                f.tags.pop(name, None)
            return
        if name in code.nonlocals:
            up = env.up
            while up is not None and (up.code.kind == "class" or name not in up.code.names):
                up = up.up
            if up is None:
                raise Stop(f"no scope binds {name}")
            up.vars[name] = value
            self.writes.append((up, name))
            return
        env.vars[name] = value

    def renamed(self, key, f):
        """The difference of a name, when the running statement is one that makes it differ."""
        op = self.marks.names.get(key)
        return op if op is not None and op.bound_by(f.stmt) else None

    def drop_name(self, name, f):
        env = f.env
        name = mangled(name, env.code.mangle)
        table = f.module.ns if name in env.code.outer else env.vars
        if name not in table:
            self.fail(NameError, f"name '{name}' is not defined")
        del table[name]
        if table is f.module.ns:
            f.module.tags.pop(name, None)

    # Attributes, subscripts and operators.

    def e_Attribute(self, node, f):
        value = self.ev(node.value, f)
        self.done(node)
        f.site = node
        return self.get(value, mangled(node.attr, f.code.mangle))

    def e_Subscript(self, node, f):
        value = self.ev(node.value, f)
        index = self.ev(node.slice, f)
        self.done(node)
        f.site = node
        return self.item(value, index)

    def e_Slice(self, node, f):
        parts = [None if p is None else self.ev(p, f) for p in (node.lower, node.upper, node.step)]
        self.done(node)
        return Slc(*parts)

    def e_BinOp(self, node, f):
        left = self.ev(node.left, f)
        right = self.ev(node.right, f)
        self.done(node)
        f.site = node
        return self.binary(SIGNS[type(node.op)], left, right)

    def e_UnaryOp(self, node, f):
        value = self.ev(node.operand, f)
        self.done(node)
        f.site = node
        if type(node.op) is ast.Not:
            return not self.settled(node.operand, value)
        return self.unary(SIGNS[type(node.op)], value)

    def e_BoolOp(self, node, f):
        stop = isinstance(node.op, ast.Or)
        value = None
        self.passes(node, 0)
        for index, part in enumerate(node.values):
            value = self.ev(part, f)
            self.passes(node, ("part", index))
            if index == 0:
                self.passes(node, "operator")
            if index == len(node.values) - 1:
                return value
            f.site = part
            if self.settled(part, value) == stop:
                return value
            self.passes(node, index + 1)
        return value

    def settled(self, node, value):
        """The truth of an operand. An undecided one has the truth that an assertion needs."""
        want = self.wanted.get(id(node))
        return self.truth(value) if want is None else self.holds(value, want)

    def e_IfExp(self, node, f):
        test = self.ev(node.test, f)
        f.site = node.test
        return self.ev(node.body if self.truth(test) else node.orelse, f)

    def e_Compare(self, node, f):
        left = self.ev(node.left, f)
        self.passes(node, ("part", -1))
        answer = True
        for index, (op, part) in enumerate(zip(node.ops, node.comparators, strict=True)):
            right = self.ev(part, f)
            self.passes(node, index)
            f.site = node
            answer = self.relate(type(op), left, right)
            self.passes(node, ("part", index))
            if index < len(node.ops) - 1:
                if not (self.holds(answer) if self.wanted.get(id(node)) else self.truth(answer)):
                    return answer
            left = right
        return answer

    def relate(self, op, left, right):
        if op is ast.Is or op is ast.IsNot:
            same = self.identical(left, right)
            if op is ast.Is:
                return same
            if type(same) is Out:
                return self.outcome(f"not {same.label}", bool, same.weak, ("not", same))
            return not same
        if op is ast.In or op is ast.NotIn:
            found = self.contains(left, right)
            if op is ast.In:
                return found
            if type(found) is Out:
                return self.outcome(f"not {found.label}", bool, found.weak, ("not", found))
            return not found
        return self.rich(SIGNS[op], left, right)

    def e_NamedExpr(self, node, f):
        value = self.ev(node.value, f)
        self.assign(node.target, value, f)
        return value

    # Calls.

    def e_Call(self, node, f):
        fn = self.ev(node.func, f)
        args, loose = self.arguments(node, f)
        kwargs = {}
        for item in node.keywords:
            value = self.ev(item.value, f)
            if item.arg is not None:
                if item.arg in kwargs:
                    self.reject(f"two values for {item.arg}")
                kwargs[item.arg] = value
            else:
                loose = self.spread(value, kwargs) or loose
        self.done(node)
        f.site = node
        if loose:
            return self.loose_call(fn, args, kwargs)
        return self.call(fn, args, kwargs)

    def arguments(self, node, f):
        args, loose = [], False
        for part in node.args:
            if type(part) is not ast.Starred:
                args.append(self.ev(part, f))
                continue
            self.enters(part)
            value = self.ev(part.value, f)
            f.site = part
            more, vague = self.collect(value)
            args.extend(more)
            loose = loose or vague
        return args, loose

    def spread(self, value, kwargs):
        """`**value`. Return whether undecided names remain."""
        table = self.table(value)
        if table is None and type(value) is Inst:
            table = Dct()
            for name in self.rows(self.call(self.get(value, "keys"), [], {})):
                self.store(table, name, self.item(value, name))
        if table is None:
            if type(value) is Out:
                self.assume("opaque", "iteration")
                return True
            self.reject("the argument after **")
        for name, item in table.data.values():
            if type(name) is not str:
                self.fail(TypeError, "keywords must be strings")
            if name in kwargs:
                self.reject(f"two values for {name}")
            kwargs[name] = item
        return table.open

    def loose_call(self, fn, args, kwargs):
        """A call whose argument list is undecided can only leave the captured source."""
        target = fn.func if hasattr(fn, "func") else fn
        if type(target) is Func and not target.module.library:
            a = target.node.args
            if a.vararg is not None or a.kwarg is not None:
                raise Stop(f"an undecided argument list for {fn.func.name}")
        if type(target) is Out:
            return self.call(fn, args, kwargs)
        raise Stop("an undecided argument list")

    def e_Lambda(self, node, f):
        return self.function(node, f, "<lambda>")

    def function(self, node, f, name):
        """Evaluate defaults in the enclosing scope and close over it."""
        a = node.args
        defaults = [self.ev(d, f) for d in a.defaults]
        keywords = {
            p.arg: self.ev(d, f)
            for p, d in zip(a.kwonlyargs, a.kw_defaults, strict=True)
            if d is not None
        }
        source = self.snapshot.sources.get(f.code.path) if not f.library else None
        codes = source.codes if source is not None else self.library_codes[f.code.path]
        fn = Func(node, codes[id(node)], f.env, f.module, name, defaults, keywords)
        fn.owner = f.owner
        return fn

    def zero_super(self, f):
        """super() without arguments uses the defining class and the first argument."""
        while f is not None and f.owner is None:
            f = f.back
        if f is None or f.owner[0] is None or f.first is MISSING:
            self.fail(RuntimeError, "super(): no arguments")
        first = f.first
        name = (*f.code.node.args.posonlyargs, *f.code.node.args.args)
        if name:
            first = f.env.vars.get(name[0].arg, first)
        return Super(f.owner[0], first)

    # Displays and text.

    def members(self, nodes, f):
        items, loose = [], False
        for part in nodes:
            if type(part) is ast.Starred:
                self.enters(part)
                value = self.ev(part.value, f)
                f.site = part
                more, vague = self.collect(value)
                items.extend(more)
                loose = loose or vague
            else:
                items.append(self.ev(part, f))
        return items, loose

    def e_List(self, node, f):
        items, loose = self.members(node.elts, f)
        self.done(node)
        return Lst([] if loose else items, loose)

    def e_Tuple(self, node, f):
        items, loose = self.members(node.elts, f)
        self.done(node)
        return self.outcome("a tuple of undecided items", tuple) if loose else Tup(items)

    def e_Set(self, node, f):
        items, loose = self.members(node.elts, f)
        self.done(node)
        group = St()
        group.open = loose
        for item in items:
            self.include(group, item)
        return group

    def e_Dict(self, node, f):
        table = Dct()
        for key, part in zip(node.keys, node.values, strict=True):
            if key is None:
                value = self.ev(part, f)
                inner = self.table(value)
                if inner is None:
                    if type(value) is not Out:
                        inner = Dct()
                        self.update_table(inner, value)
                    else:
                        inner = Dct()
                        inner.open = True
                        self.assume("opaque", "iteration")
                self.merge(table, inner)
                continue
            name = self.ev(key, f)
            value = self.ev(part, f)
            self.store(table, name, value)
        self.done(node)
        return table

    def e_JoinedStr(self, node, f):
        parts = [self.ev(part, f) for part in node.values]
        self.done(node)
        return self.join_text(parts)

    def join_text(self, parts):
        for part in parts:
            if type(part) is Out:
                return self.outcome("a text with undecided parts", str, part.weak)
        return "".join(parts)

    def e_FormattedValue(self, node, f):
        value = self.ev(node.value, f)
        spec = "" if node.format_spec is None else self.ev(node.format_spec, f)
        self.done(node)
        f.site = node
        if node.conversion in (ord("r"), ord("a")):
            value = self.show(value)
        elif node.conversion == ord("s"):
            value = self.text(value)
        return self.format_value(value, spec)

    def e_Starred(self, node, f):
        raise Stop("a starred expression outside a call or display")

    # Comprehensions.

    def inner_env(self, node, f):
        names = {n for g in node.generators for n in targets(g.target)}
        up = f.env
        while up is not None and up.code.kind == "class":
            up = up.up
        return Env(Inner(names, f.env.code.mangle), up, {})

    def comprehend(self, node, f, emit):
        """Run every turn. Return whether the number of turns is undecided."""
        first = self.ev(node.generators[0].iter, f)
        f.site = node.generators[0].iter
        source = self.iterator(first)
        outer, before = f.env, self.unbounded
        env = self.inner_env(node, f)
        f.env = env
        try:
            for _ in self.turns(node, 0, source, f):
                emit()
        finally:
            f.env = outer
        self.done(node)
        return self.unbounded != before

    def turns(self, node, index, source, f):
        """Bind the targets of each turn. An undecided source stands for one typical item."""
        part = node.generators[index]
        if type(source) is Out:
            self.assume("opaque", "iteration")
            source = Iter(self.undecided_items(source.label))
        while True:
            f.site = part.iter
            before, mark = self.unbounded, len(self.writes)
            item = self.advance(source)
            if item is END:
                return
            yield from self.turn(node, index, item, f)
            if self.unbounded != before and len(self.writes) > mark:
                self.widen(self.writes[mark:])
                if self.choose(2, "a later turn") == 1:
                    yield from self.turn(node, index, self.outcome("a later item"), f)
                    raise Subsumed

    def turn(self, node, index, item, f):
        part = node.generators[index]
        self.assign(part.target, item, f)
        self.passes(part, 0)
        for k, test in enumerate(part.ifs):
            value = self.ev(test, f)
            f.site = test
            if not self.truth(value):
                return
            self.passes(part, k + 1)
        if index + 1 == len(node.generators):
            yield
            return
        below = self.ev(node.generators[index + 1].iter, f)
        f.site = node.generators[index + 1].iter
        yield from self.turns(node, index + 1, self.iterator(below), f)

    def e_ListComp(self, node, f):
        row = Lst()
        if self.comprehend(node, f, lambda: row.items.append(self.ev(node.elt, f))):
            row.items, row.open = [], True
        return row

    def e_SetComp(self, node, f):
        group = St()
        if self.comprehend(node, f, lambda: self.include(group, self.ev(node.elt, f))):
            group.data, group.open = {}, True
        return group

    def e_DictComp(self, node, f):
        table = Dct()

        def emit():
            key = self.ev(node.key, f)
            self.store(table, key, self.ev(node.value, f))

        if self.comprehend(node, f, emit):
            table.data, table.open = {}, True
        return table

    def e_GeneratorExp(self, node, f):
        first = self.ev(node.generators[0].iter, f)
        f.site = node.generators[0].iter
        source = self.iterator(first)
        inner = Frame(f.code, self.inner_env(node, f), f.module, f.library, f.owner)
        inner.call, inner.first, inner.symbol = f.call, f.first, f.symbol
        inner.stmt = f.stmt

        def produce():
            for _ in self.turns(node, 0, source, inner):
                yield self.ev(node.elt, inner)

        return Gen(produce(), inner, "generator", "<genexpr>")

    # Suspension. The host generator of an activation yields what the program yields.

    def gev(self, node, f):
        """Evaluate an expression that contains a suspension point."""
        if id(node) not in f.code.suspends:
            return self.ev(node, f)
        self.tick()
        for op in self.marks.start.get(id(node), ()):
            self.arrive(op)
        kind = type(node)
        if kind is ast.Yield:
            value = None if node.value is None else (yield from self.gev(node.value, f))
            self.done(node)
            return (yield value)
        if kind is ast.YieldFrom:
            value = yield from self.gev(node.value, f)
            f.site = node
            return (yield from self.delegate(self.iterator(value)))
        if kind is ast.Await:
            value = yield from self.gev(node.value, f)
            f.site = node
            return (yield from self.wait(value))
        if kind is ast.BoolOp:
            stop, value = isinstance(node.op, ast.Or), None
            for index, part in enumerate(node.values):
                value = yield from self.gev(part, f)
                self.passes(node, ("part", index))
                if index == 0:
                    self.passes(node, "operator")
                f.site = part
                if index < len(node.values) - 1 and self.truth(value) == stop:
                    return value
                self.passes(node, index + 1)
            return value
        if kind is ast.IfExp:
            test = yield from self.gev(node.test, f)
            f.site = node.test
            part = node.body if self.truth(test) else node.orelse
            return (yield from self.gev(part, f))
        if kind in (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp):
            return (yield from self.waiting_comprehension(node, f))
        ready = {}
        for part in operands(node):
            ready[id(part)] = yield from self.gev(part, f)
        f.pre = {**(f.pre or {}), **ready}
        return EVALUATORS[kind](self, node, f)

    def waiting_comprehension(self, node, f):
        """A list comprehension that awaits, one generator deep."""
        if len(node.generators) != 1 or type(node) not in (ast.ListComp, ast.GeneratorExp):
            raise Stop("a suspended comprehension")
        part = node.generators[0]
        first = yield from self.gev(part.iter, f)
        source = self.async_iterator(first) if part.is_async else self.iterator(first)
        if type(source) is Out:
            raise Stop(f"the number of items in {source.label} is undecided")
        row, outer, env = Lst(), f.env, self.inner_env(node, f)
        while True:
            f.site = part.iter
            item = (yield from self.async_next(source)) if part.is_async else self.advance(source)
            if item is END:
                return row
            f.env = env
            self.assign(part.target, item, f)
            keep = True
            for test in part.ifs:
                keep = keep and self.truth((yield from self.gev(test, f)))
            if keep:
                row.items.append((yield from self.gev(node.elt, f)))
            f.env = outer

    def delegate(self, source):
        """`yield from`"""
        if type(source) is Out:
            yield from self.undecided_items(source.label)
            return self.outcome(f"the result of {source.label}")
        sent, error = None, None
        while True:
            if type(source) is Gen:
                done, value = self.resume(source, sent, error)
                if done:
                    return value
            else:
                value = self.advance(source)
                if value is END:
                    return None
            try:
                sent, error = (yield value), None
            except Raised as raised:
                if type(source) is not Gen:
                    raise
                sent, error = None, raised

    def wait(self, value):
        """`await`"""
        if type(value) is Gen and value.kind == "coroutine":
            if value.state != "new":
                self.fail(RuntimeError, "cannot reuse already awaited coroutine")
            return (yield from self.delegate(value))
        if type(value) is Out:
            self.assume("opaque", "await")
            self.touch(value)
            return self.outcome(f"await {value.label}")
        if type(value) is Inst:
            custom = self.special(value, "__await__")
            if custom is not MISSING:
                return (yield from self.delegate(self.iterator(self.call(custom, [], {}))))
            if self.vague(value.cls):
                return self.opaque("await")
        shown = class_of(value)
        return self.fail(TypeError, f"object {shown.name} can't be used in 'await' expression")

    def resume(self, gen, sent=None, error=None):
        """Run a suspended activation to its next yield. Return (finished, value)."""
        if gen.state == "running":
            self.fail(ValueError, "generator already executing")
        if gen.state == "done":
            if error is not None:
                raise error
            return True, None
        frame, outer, base = gen.frame, self.frame, len(self.handled)
        frame.back, self.frame = outer, frame
        self.handled.extend(gen.handled)
        fresh, gen.state = gen.state == "new", "running"
        self.inner += 1
        if self.inner > 60:
            raise Stop("generators are nested too deeply")
        try:
            if error is not None:
                value = gen.host.throw(error)
            else:
                value = next(gen.host) if fresh else gen.host.send(sent)
        except StopIteration as stop:
            gen.state = "done"
            signal = stop.value
            value = getattr(signal, "value", None) if signal is not None else None
            return True, value
        except Raised as raised:
            gen.state = "done"
            if self.matches(raised.value, StopIteration) and error is not raised:
                wrapped = self.exception(RuntimeError, f"{gen.kind} raised StopIteration")
                wrapped.attrs["__cause__"] = raised.value
                raise Raised(wrapped) from None
            raise
        finally:
            gen.handled = self.handled[base:]
            del self.handled[base:]
            self.frame = outer
            self.inner -= 1
        gen.state = "suspended"
        return False, value


def operands(node):
    """Child expressions in evaluation order."""
    if isinstance(node, ast.Call):
        parts = [node.func, *node.args, *(k.value for k in node.keywords)]
    elif isinstance(node, ast.Dict):
        parts = [p for pair in zip(node.keys, node.values, strict=True) for p in pair if p]
    elif isinstance(node, ast.JoinedStr):
        parts = [p.value for p in node.values if isinstance(p, ast.FormattedValue)]
    elif isinstance(node, ast.NamedExpr):
        parts = [node.value]
    else:
        parts = [n for n in ast.iter_child_nodes(node) if isinstance(n, ast.expr)]
    return [p.value if isinstance(p, ast.Starred) else p for p in parts]


EVALUATORS = {
    getattr(ast, name[2:]): function
    for name, function in vars(Expressions).items()
    if name.startswith("e_")
}

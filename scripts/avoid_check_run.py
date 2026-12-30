"""Statements and expressions of the abstract run.

Every method that can enter captured code is a generator, so that a captured generator or
coroutine can stay suspended inside it."""

import ast
import operator

from scripts.avoid_check_diff import own_name, statements
from scripts.avoid_check_optional import optional
from scripts.avoid_check_values import (
    END,
    MISSING,
    Again,
    Bound,
    Class,
    Function,
    Generator,
    Group,
    Instance,
    Iterator,
    Listing,
    Merged,
    Module,
    Native,
    Outer,
    Raised,
    Scope,
    Stop,
    Table,
    Thing,
    Unknown,
    contents,
    plain,
)

BREAK, CONTINUE = ("break",), ("continue",)
BINARY = {
    ast.Add: ("add", operator.add),
    ast.Sub: ("sub", operator.sub),
    ast.Mult: ("mul", operator.mul),
    ast.Div: ("truediv", operator.truediv),
    ast.FloorDiv: ("floordiv", operator.floordiv),
    ast.Mod: ("mod", operator.mod),
    ast.Pow: ("pow", operator.pow),
    ast.LShift: ("lshift", operator.lshift),
    ast.RShift: ("rshift", operator.rshift),
    ast.BitOr: ("or", operator.or_),
    ast.BitAnd: ("and", operator.and_),
    ast.BitXor: ("xor", operator.xor),
    ast.MatMult: ("matmul", operator.matmul),
}
UNARY = {
    ast.USub: ("__neg__", operator.neg),
    ast.UAdd: ("__pos__", operator.pos),
    ast.Invert: ("__invert__", operator.invert),
}
COMPARE = {
    ast.Lt: ("__lt__", "__gt__", operator.lt),
    ast.LtE: ("__le__", "__ge__", operator.le),
    ast.Gt: ("__gt__", "__lt__", operator.gt),
    ast.GtE: ("__ge__", "__le__", operator.ge),
}


class Watch:
    """One turn of a summarized loop, with the places that the summary forgot."""

    def __init__(self, key, known):
        self.key, self.known, self.born = key, known, Thing.clock


class Syntax:
    """Evaluation of syntax nodes. The machine supplies objects, calls and rules."""

    # Bookkeeping ----------------------------------------------------------------------------

    def tick(self, node=None):
        self.steps += 1
        if node is not None:
            self.where = node
        if self.steps > self.limits["steps"]:
            raise Stop("step limit")

    # Statement lists ------------------------------------------------------------------------

    def block(self, owner, name, fr):
        side = self.side
        for s in statements(owner, name):
            gap = side.gaps.get(s)
            if gap is not None:
                self.arrive(gap, fr)
            signal = yield from self.statement(s, fr)
            if signal is not None:
                return signal
        end = side.ends.get((owner, name))
        if end is not None:
            self.arrive(end, fr)
        return None

    # Simple statements ----------------------------------------------------------------------

    def s_Expr(self, s, fr):
        yield from self.ev(s.value, fr)

    def s_Pass(self, s, fr):
        return
        yield

    def s_Break(self, s, fr):
        return BREAK
        yield

    def s_Continue(self, s, fr):
        return CONTINUE
        yield

    def s_Global(self, s, fr):
        return
        yield

    def s_Return(self, s, fr):
        value = None
        if s.value is not None:
            value = yield from self.ev(s.value, fr)
        return ("return", value)

    def s_Assign(self, s, fr):
        value = yield from self.ev(s.value, fr)
        for t in s.targets:
            yield from self.assign(t, value, fr)

    def s_AnnAssign(self, s, fr):
        if s.value is not None:
            value = yield from self.ev(s.value, fr)
            yield from self.assign(s.target, value, fr)
        elif not isinstance(s.target, ast.Name) and fr.kind == "function":
            for n in ast.iter_child_nodes(s.target):
                if isinstance(n, ast.expr):
                    yield from self.ev(n, fr)
        if fr.kind != "function":
            note = Unknown(why="annotation")
            if not self.world.postponed[fr.module.path]:
                note = yield from self.note(s.annotation, fr, fr.node)
            elif isinstance(s.target, ast.Name):
                note = Native("note", node=s.annotation, scope=fr)
            if isinstance(s.target, ast.Name):
                fr.names.setdefault("__annotations__", Table()).items[s.target.id] = note

    def s_AugAssign(self, s, fr):
        name, fn = BINARY[type(s.op)]
        t = s.target
        if isinstance(t, ast.Name):
            old = yield from self.ev(ast.copy_location(ast.Name(t.id, ast.Load()), t), fr)
            put = None
        elif isinstance(t, ast.Attribute):
            holder = yield from self.ev(t.value, fr)
            old = yield from self.attribute(holder, t.attr)
            put = (holder, t.attr)
        else:
            holder = yield from self.ev(t.value, fr)
            index = yield from self.ev(t.slice, fr)
            old = yield from self.item(holder, index)
            put = (holder, index)
        value = yield from self.ev(s.value, fr)
        mark = self.side.after.get(s) or self.side.before.get(t) or self.side.after.get(t)
        if mark is not None:
            self.touch(mark)
        new = yield from self.combine(name, fn, old, value, inplace=True)
        if isinstance(t, ast.Name):
            self.store(t.id, new, fr)
        elif isinstance(t, ast.Attribute):
            yield from self.set_attribute(put[0], put[1], new)
        else:
            yield from self.set_item(put[0], put[1], new)

    def s_Delete(self, s, fr):
        for t in s.targets:
            if isinstance(t, ast.Name):
                self.unbind(t.id, fr)
            elif isinstance(t, ast.Attribute):
                holder = yield from self.ev(t.value, fr)
                yield from self.delete_attribute(holder, t.attr)
            elif isinstance(t, ast.Subscript):
                holder = yield from self.ev(t.value, fr)
                index = yield from self.ev(t.slice, fr)
                yield from self.delete_item(holder, index)
            else:
                inner = ast.copy_location(ast.Delete(t.elts), t)
                yield from self.s_Delete(inner, fr)

    def s_Assert(self, s, fr):
        value = yield from self.ev(s.test, fr)
        verdict = yield from self.truth(value, fork=False)
        failed = verdict is False
        if isinstance(verdict, Unknown):
            # A failure evaluates the message and ends the test early.
            speaks = s.msg is not None and not (
                isinstance(s.msg, ast.Constant) and s.msg not in self.side.before
            )
            failed = (speaks or self.sensitive()) and bool(self.choose(2, "assertion"))
            if not failed:
                self.facts[verdict] = True
                self.assumed["assertion", "undecided"] = None
        if failed:
            message = ()
            if s.msg is not None:
                message = ((yield from self.ev(s.msg, fr)),)
            raise self.stated(AssertionError, *message)

    def s_Raise(self, s, fr):
        if s.exc is None:
            if not self.handling:
                raise self.error(RuntimeError, "No active exception to reraise")
            raise Raised(self.handling[-1])
        value = yield from self.ev(s.exc, fr)
        if isinstance(value, Class) or (isinstance(value, Outer) and value.real is not MISSING):
            value = yield from self.call(value, [], {})
        if s.cause is not None:
            cause = yield from self.ev(s.cause, fr)
            if isinstance(cause, Class) or isinstance(cause, Outer) and cause.real is not MISSING:
                cause = yield from self.call(cause, [], {})
            if isinstance(value, Instance):
                value.attrs["__cause__"] = cause
        if isinstance(value, Outer):
            value = self.outside(value.name, [], {})
        if isinstance(value, Instance) and self.handling:
            value.attrs.setdefault("__context__", self.handling[-1])
        if plain(value) or isinstance(value, (Listing, Table, Function)):
            raise self.error(TypeError, "exceptions must derive from BaseException")
        raise Raised(value)

    # Compound statements --------------------------------------------------------------------

    def s_If(self, s, fr):
        value = yield from self.ev(s.test, fr)
        verdict = yield from self.truth(value)
        return (yield from self.block(s, "body" if verdict else "orelse", fr))

    def s_While(self, s, fr):
        turns = forks = 0
        vague = s in self.shared.vague
        while True:
            if vague:
                self.forget(self.shared.places.setdefault(s, set()))
            before = self.script.at
            value = yield from self.ev(s.test, fr)
            verdict = yield from self.truth(value)
            forks += self.script.at > before
            if not verdict:
                return (yield from self.block(s, "orelse", fr))
            watch = self.watch(s) if vague else None
            signal = yield from self.block(s, "body", fr)
            forks += self.script.at > before
            if signal is BREAK:
                self.unwatch(watch)
                return None
            if signal not in (None, CONTINUE):
                self.unwatch(watch)
                return signal
            if vague:
                raise Merged
            turns += 1
            self.turn(s, turns, forks)

    def turn(self, s, turns, forks):
        if turns > self.limits["loop"]:
            raise Stop("loop limit")
        if forks > self.limits["forks"]:
            self.shared.vague.add(s)
            raise Again

    def watch(self, s):
        found = Watch(s, self.shared.places.setdefault(s, set()))
        self.watching.append(found)
        return found

    def unwatch(self, watch):
        if watch is not None:
            self.watching.remove(watch)

    def s_For(self, s, fr):
        iterable = yield from self.ev(s.iter, fr)
        source = yield from self.iterate(iterable)
        if s in self.shared.vague or self.unbounded(source):
            return (yield from self.some_turn(s, source, fr))
        turns = forks = 0
        while True:
            before = self.script.at
            item = yield from self.advance(source)
            if item is END:
                return (yield from self.block(s, "orelse", fr))
            yield from self.assign(s.target, item, fr)
            signal = yield from self.block(s, "body", fr)
            if signal is BREAK:
                return None
            if signal not in (None, CONTINUE):
                return signal
            turns += 1
            forks += self.script.at > before
            self.turn(s, turns, forks)

    def some_turn(self, s, source, fr):
        """Summary of a loop without a known length: any turn, or the end."""
        self.forget(self.shared.places.setdefault(s, set()))
        items = yield from self.samples(source)
        pick = self.choose(len(items) + 1, "loop")
        if pick == len(items):
            return (yield from self.block(s, "orelse", fr))
        watch = self.watch(s)
        yield from self.assign(s.target, items[pick], fr)
        signal = yield from self.block(s, "body", fr)
        if signal in (None, CONTINUE):
            raise Merged
        self.unwatch(watch)
        return None if signal is BREAK else signal

    def samples(self, source):
        """Items that one turn of a summarized loop can receive."""
        if self.unbounded(source):
            self.hazard("iteration")
            return [self.unknown_item(source)]
        items = []
        while len(items) <= self.limits["samples"]:
            item = yield from self.advance(source)
            if item is END:
                return items
            items.append(item)
        return [Unknown(why="item of a long loop", wild=self.wildness(items))]

    def s_AsyncFor(self, s, fr):
        iterable = yield from self.ev(s.iter, fr)
        source = yield from self.call_special(iterable, "__aiter__", [])
        if source is MISSING:
            if not isinstance(iterable, (Unknown, Generator, Native)):
                raise self.error(TypeError, "'async for' requires an object with __aiter__")
            source = iterable
        if isinstance(source, Unknown):
            self.lonely()
            self.opaque("asynchronous iteration")
            return (yield from self.some_turn(s, source, fr))
        turns = 0
        while True:
            item = yield from self.advance_async(source)
            if item is END:
                return (yield from self.block(s, "orelse", fr))
            yield from self.assign(s.target, item, fr)
            signal = yield from self.block(s, "body", fr)
            if signal is BREAK:
                return None
            if signal not in (None, CONTINUE):
                return signal
            turns += 1
            self.turn(s, turns, 0)

    def s_With(self, s, fr, at=0, asynchronous=False):
        if at == len(s.items):
            return (yield from self.block(s, "body", fr))
        item = s.items[at]
        manager = yield from self.ev(item.context_expr, fr)
        value, leave, alert = yield from self.open_manager(manager, asynchronous)
        self.guards.append(alert)
        failure = signal = None
        try:
            if item.optional_vars is not None:
                yield from self.assign(item.optional_vars, value, fr)
            signal = yield from self.s_With(s, fr, at + 1, asynchronous)
        except Raised as error:
            failure = error
        self.guards.pop()
        if failure is None:
            yield from leave(None)
            return signal
        self.handling.append(failure.value)
        swallowed = yield from leave(failure.value)
        self.handling.pop()
        if swallowed:
            return None
        raise failure

    def s_AsyncWith(self, s, fr):
        return (yield from self.s_With(s, fr, asynchronous=True))

    def alert(self, s, fr):
        """An exception of outside code can be observed by this try statement."""
        if s.finalbody or (s, "finalbody") in self.side.ends:
            return True
        for h in s.handlers:
            nodes = h.type.elts if isinstance(h.type, ast.Tuple) else [h.type]
            for n in nodes:
                value = self.peek(n, fr)
                if not isinstance(value, Class) or value.opaque:
                    return True
        return any((h in self.side.gaps) for h in s.handlers)

    def peek(self, node, fr):
        """Value of a dotted name without any effect, or None."""
        if isinstance(node, ast.Name):
            scope = fr
            while scope is not None and scope.kind != "module":
                if node.id in scope.names:
                    return scope.names[node.id]
                scope = scope.outer
            return fr.module.names.get(node.id)
        if isinstance(node, ast.Attribute):
            holder = self.peek(node.value, fr)
            if isinstance(holder, (Module, Class)):
                return holder.names.get(node.attr)
        return None

    def s_Try(self, s, fr):
        self.guards.append(self.alert(s, fr))
        failure = signal = None
        try:
            signal = yield from self.block(s, "body", fr)
        except Raised as error:
            failure = error
        self.guards.pop()
        final = s.finalbody or (s, "finalbody") in self.side.ends
        if final:
            self.guards.append(True)
        try:
            if failure is not None:
                failure, signal = yield from self.handle(s, failure, fr)
            elif signal is None:
                signal = yield from self.block(s, "orelse", fr)
        except Raised as error:
            failure, signal = error, None
        if final:
            self.guards.pop()
            if failure is not None:
                self.handling.append(failure.value)
            late = yield from self.block(s, "finalbody", fr)
            if failure is not None:
                self.handling.pop()
            if late is not None:
                return late
        if failure is not None:
            raise failure
        return signal

    def handle(self, s, failure, fr):
        """Find the handler of an exception. Returns what is still pending."""
        for h in s.handlers:
            for mark in (self.side.gaps.get(h), self.side.before.get(h), self.side.after.get(h)):
                if mark is not None:
                    self.touch(mark)
            if h.type is not None:
                kinds = yield from self.ev(h.type, fr)
                if not self.matches(failure.value, kinds):
                    continue
            if h.name:
                self.store(h.name, failure.value, fr)
            self.handling.append(failure.value)
            depth = len(self.handling)
            try:
                signal = yield from self.block(h, "body", fr)
            finally:
                del self.handling[depth - 1 :]
            if h.name and h.name in fr.names:
                self.unbind(h.name, fr)
            return None, signal
        end = self.side.ends.get((s, "handlers"))
        if end is not None:
            self.touch(end)
        return failure, None

    def matches(self, value, kinds):
        """Whether an exception belongs to the classes of a handler."""
        for kind in kinds if isinstance(kinds, tuple) else [kinds]:
            verdict = self.belongs(value, kind)
            if verdict is None:
                verdict = not self.choose(2, "handler")
            if verdict:
                return True
        return False

    def s_FunctionDef(self, s, fr):
        fn = yield from self.define(s, fr)
        value = fn
        for d in self.decorations.pop(fn):
            value = yield from self.decorate(d, value, fn)
        self.store(own_name(s), value, fr)

    def define(self, s, fr):
        """Evaluate decorators, defaults and annotations, then create the function."""
        decorators = []
        for d in s.decorator_list:
            decorators.append((yield from self.ev(d, fr)))
        fn = yield from self.function(s, fr)
        if not self.world.postponed[fr.module.path]:
            a = s.args
            every = [*a.posonlyargs, *a.args, a.vararg, *a.kwonlyargs, a.kwarg]
            notes = {x.arg: x.annotation for x in every if x is not None and x.annotation}
            if s.returns is not None:
                notes["return"] = s.returns
            for name, n in notes.items():
                notes[name] = yield from self.note(n, fr, s)
            fn.attrs["__annotations__"] = Table(notes, site=s)
        self.decorations[fn] = decorators[::-1]
        return fn

    def function(self, node, fr):
        """Create a function object. Defaults are evaluated now."""
        symbol = self.world.symbols.get(node, f"{fr.module.path}::<lambda>")
        fn = Function(node, fr.module, fr, self.world.info(node), symbol)
        a = node.args
        both = [*a.posonlyargs, *a.args]
        for x, d in zip(both[len(both) - len(a.defaults) :], a.defaults, strict=True):
            fn.defaults[x.arg] = yield from self.ev(d, fr)
        for x, d in zip(a.kwonlyargs, a.kw_defaults, strict=True):
            if d is not None:
                fn.defaults[x.arg] = yield from self.ev(d, fr)
        if fr.kind == "class":
            fn.owner = fr
        elif fr.function is not None:
            fn.owner = fr.function.owner
        return fn

    def s_Match(self, s, fr):
        subject = yield from self.ev(s.subject, fr)
        side = self.side
        for case in s.cases:
            for mark in (side.gaps.get(case), side.before.get(case)):
                if mark is not None:
                    self.touch(mark)
            verdict = yield from self.fits(case.pattern, subject, fr)
            if verdict and case in side.after:
                self.touch(side.after[case])
            if verdict and case.guard is not None:
                verdict = yield from self.truth((yield from self.ev(case.guard, fr)))
            if verdict:
                return (yield from self.block(case, "body", fr))
        if (s, "cases") in side.ends:
            self.touch(side.ends[s, "cases"])
        return None

    def fits(self, p, value, fr):
        """Whether a pattern accepts a value. Undecided comparisons are followed both ways."""
        if isinstance(p, ast.MatchValue):
            other = yield from self.ev(p.value, fr)
            return (yield from self.truth((yield from self.equal(value, other))))
        if isinstance(p, ast.MatchSingleton):
            return self.identical(value, p.value)
        if isinstance(p, ast.MatchAs):
            if p.pattern is not None and not (yield from self.fits(p.pattern, value, fr)):
                return False
            if p.name:
                self.store(p.name, value, fr)
            return True
        if isinstance(p, ast.MatchOr):
            for q in p.patterns:
                if (yield from self.fits(q, value, fr)):
                    return True
            return False
        if isinstance(p, ast.MatchClass):
            kind = yield from self.ev(p.cls, fr)
            verdict = yield from self.is_kind(value, kind)
            if verdict is None:
                verdict = not self.choose(2, "pattern")
            if not verdict:
                return False
            if p.patterns and isinstance(kind, Class) and kind.record is not None:
                names = [f["name"] for f in kind.record["fields"]]
            elif len(p.patterns) == 1 and isinstance(kind, Outer) and kind.real in PLAIN_KINDS:
                return (yield from self.fits(p.patterns[0], value, fr))
            elif p.patterns:
                raise Stop("positional class pattern")
            else:
                names = []
            for name, q in [
                *zip(names, p.patterns, strict=False),
                *zip(p.kwd_attrs, p.kwd_patterns, strict=True),
            ]:
                part = yield from self.attribute(value, name)
                if not (yield from self.fits(q, part, fr)):
                    return False
            return True
        raise Stop(f"{type(p).__name__} pattern")

    # Assignment -----------------------------------------------------------------------------

    def assign(self, t, value, fr):
        mark = self.side.before.get(t) or self.side.after.get(t)
        if mark is not None:
            self.touch(mark)
        if isinstance(t, ast.Name):
            self.store(t.id, value, fr)
        elif isinstance(t, ast.Attribute):
            holder = yield from self.ev(t.value, fr)
            yield from self.set_attribute(holder, t.attr, value)
        elif isinstance(t, ast.Subscript):
            holder = yield from self.ev(t.value, fr)
            index = yield from self.ev(t.slice, fr)
            yield from self.set_item(holder, index, value)
        elif isinstance(t, ast.Starred):
            yield from self.assign(t.value, value, fr)
        else:
            star = [k for k, e in enumerate(t.elts) if isinstance(e, ast.Starred)]
            items = yield from self.unpack(value, len(t.elts) - len(star))
            if items is None:
                self.hazard("unpacking")
                wild = self.wildness([value])
                items = [Unknown(why="unpacked", wild=wild) for _ in t.elts]
                if star:
                    items[star[0]] = Listing(None, site=t)
                    items[star[0]].wild = wild
            elif star:
                k, rest = star[0], len(t.elts) - 1
                if len(items) < rest:
                    raise self.error(ValueError, "not enough values to unpack")
                cut = len(items) - (rest - k)
                items = [*items[:k], Listing(items[k:cut], site=t), *items[cut:]]
            elif len(items) != len(t.elts):
                raise self.error(ValueError, "wrong number of values to unpack")
            for e, v in zip(t.elts, items, strict=True):
                yield from self.assign(e, v, fr)

    def store(self, name, value, fr):
        """Bind a name in the scope that owns it."""
        info = fr.info
        if fr.kind != "module" and info is not None:
            if name in info.shared:
                self.write_global(fr.module, name, value)
                return
            if name in info.outer:
                scope = self.holder(name, fr.outer)
                self.note_binding(scope, name)
                scope.names[name] = value
                return
            if fr.kind == "comprehension" and name not in info.local:
                self.store(name, value, fr.outer)
                return
        if fr.kind == "module":
            self.write_global(fr.module, name, value)
            return
        self.note_binding(fr, name)
        fr.names[name] = value

    def note_binding(self, holder, name):
        """A variable of a module, a class body or a function gets another value."""
        now = holder.names
        place = ("var", holder.node, name)
        self.note_write(place, holder.born, (id(now), name), lambda: now.get(name, MISSING))

    def write_global(self, module, name, value):
        self.note_binding(module, name)
        module.names[name] = value
        module.hidden.discard(name)
        self.tainted.pop((module.node, name), None)

    def holder(self, name, scope):
        while scope is not None:
            if scope.kind == "function" and name in scope.info.local:
                return scope
            scope = scope.outer
        raise Stop(f"no enclosing binding of {name}")

    def unbind(self, name, fr):
        self.restless("deletes a name")
        holder = fr.module if fr.kind == "module" else fr
        if fr.kind != "module" and fr.info is not None:
            if name in fr.info.shared:
                holder = fr.module
            elif name in fr.info.outer:
                holder = self.holder(name, fr.outer)
        names = holder.names
        self.note_read(("var", holder.node, name), holder.born, (id(names), name))
        if name not in names:
            raise self.error(NameError, f"name '{name}' is not defined")
        self.note_binding(holder, name)
        del names[name]

    # Expressions ----------------------------------------------------------------------------

    def ev(self, n, fr):
        self.tick()
        mark = self.side.before.get(n)
        if mark is not None:
            self.touch(mark)
        kind = type(n)
        if kind is ast.Constant:
            value = n.value
        elif kind is ast.Name:
            value = self.load(n.id, fr)
        else:
            value = yield from self.actions[kind](n, fr)
            return value
        mark = self.side.after.get(n)
        if mark is not None:
            self.touch(mark)
        return value

    def done(self, n):
        """The operands of this node are evaluated."""
        mark = self.side.after.get(n)
        if mark is not None:
            self.touch(mark)

    def ended(self, v):
        """The last operand is evaluated that both revisions of an expression have."""
        mark = self.side.ended.get(v)
        if mark is not None:
            self.touch(mark)

    def load(self, name, fr):
        scope, direct = fr, True
        while scope is not None and scope.kind != "module":
            if scope.kind == "class":
                if direct:
                    mark = self.changed_name(scope.node, name)
                    if mark is not None:
                        self.touch(mark)
                    if name in scope.names:
                        return scope.names[name]
            elif name in scope.info.shared:
                break
            elif name in scope.names:
                if not direct:
                    place = ("var", scope.node, name)
                    self.note_read(place, scope.born, (id(scope.names), name))
                return scope.names[name]
            elif name in scope.info.local:
                raise self.error(UnboundLocalError, f"local variable '{name}' has no value")
            direct = direct and scope.kind == "comprehension" and scope.outer is None
            scope = scope.outer
        return self.read_global(fr.module, name)

    def read_global(self, module, name, builtin=True):
        self.note_read(("var", module.node, name), module.born, (id(module.names), name))
        mark = self.changed_name(module.node, name)
        if mark is not None:
            self.touch(mark)
        if name in module.names:
            self.visible(module, name)
            return module.names[name]
        star = self.side.names.get((module.node, "*"))
        if star is not None:
            self.touch(star)
        if module.stars:
            raise Stop("name of an outside star import")
        if builtin and optional(f"builtins.{name}"):
            self.available(f"builtins.{name}", NameError)
        value = self.builtin(name) if builtin else MISSING
        if value is MISSING and builtin and optional(f"builtins.{name}"):
            return self.outer_named(f"builtins.{name}")
        if value is MISSING:
            raise self.error(NameError, f"name '{name}' is not defined")
        return value

    def e_Tuple(self, n, fr):
        return tuple((yield from self.elements(n.elts, fr, "tuple")))

    def e_List(self, n, fr):
        items = yield from self.elements(n.elts, fr, "list")
        return Listing(items, site=n)

    def e_Set(self, n, fr):
        items = yield from self.elements(n.elts, fr, "set")
        found = Group((), site=n)
        for v in items:
            yield from self.add_member(found, v)
        return found

    def elements(self, nodes, fr, what):
        items = []
        for e in nodes:
            if isinstance(e, ast.Starred):
                value = yield from self.ev(e.value, fr)
                more = yield from self.unpack(value, hint=what != "set")
                if more is None:
                    raise Stop(f"undecided number of members in a {what}")
                items += more
            else:
                items.append((yield from self.ev(e, fr)))
        return items

    def e_Dict(self, n, fr):
        found = Table((), site=n)
        for k, v in zip(n.keys, n.values, strict=True):
            if k is None:
                other = yield from self.ev(v, fr)
                yield from self.merge(found, other)
            else:
                key = yield from self.ev(k, fr)
                value = yield from self.ev(v, fr)
                yield from self.put(found, key, value)
        return found

    def e_JoinedStr(self, n, fr):
        parts = []
        for v in n.values:
            parts.append((yield from self.ev(v, fr)))
        if all(isinstance(p, str) for p in parts):
            return self.small("".join(parts))
        return Unknown("str", "formatted text")

    def e_FormattedValue(self, n, fr):
        value = yield from self.ev(n.value, fr)
        spec = ""
        if n.format_spec is not None:
            spec = yield from self.ev(n.format_spec, fr)
        self.done(n)
        if n.conversion == ord("r"):
            value = yield from self.text(value, "__repr__")
        elif n.conversion == ord("s"):
            value = yield from self.text(value, "__str__")
        elif n.conversion == ord("a"):
            yield from self.text(value, "__repr__")
            value = Unknown("str", "ascii")
        return (yield from self.format(value, spec))

    def e_BinOp(self, n, fr):
        left = yield from self.ev(n.left, fr)
        right = yield from self.ev(n.right, fr)
        self.done(n)
        name, fn = BINARY[type(n.op)]
        return (yield from self.combine(name, fn, left, right))

    def e_UnaryOp(self, n, fr):
        value = yield from self.ev(n.operand, fr)
        self.done(n)
        if isinstance(n.op, ast.Not):
            verdict = yield from self.truth(value, fork=False)
            if isinstance(verdict, Unknown):
                return self.negation(verdict)
            return not verdict
        name, fn = UNARY[type(n.op)]
        return (yield from self.sign(name, fn, value))

    def negation(self, verdict):
        """Both truth values of one undecided condition stay consistent."""
        if verdict in self.facts:
            return not self.facts[verdict]
        found = self.opposite.get(verdict)
        if found is None:
            found = Unknown("bool", f"not {verdict.why}")
            self.opposite[verdict], self.opposite[found] = found, verdict
        return found

    def e_BoolOp(self, n, fr):
        stop = isinstance(n.op, ast.Or)
        value = None
        for k, v in enumerate(n.values):
            value = yield from self.ev(v, fr)
            self.ended(v)
            if k + 1 < len(n.values):
                verdict = yield from self.truth(value)
                if verdict is stop:
                    return self.settled(value, verdict)
        self.done(n)
        return value

    def settled(self, value, verdict):
        """An undecided operand whose truth was just chosen."""
        if isinstance(value, Unknown) and value.kind == "bool":
            return verdict
        return value

    def e_Compare(self, n, fr):
        left = yield from self.ev(n.left, fr)
        result = True
        for k, (op, c) in enumerate(zip(n.ops, n.comparators, strict=True)):
            right = yield from self.ev(c, fr)
            self.done(n)
            self.ended(c)
            result = yield from self.compare(op, left, right)
            if k + 1 < len(n.ops):
                if not (yield from self.truth(result)):
                    return result
            left = right
        return result

    def compare(self, op, a, b):
        kind = type(op)
        if kind in (ast.Is, ast.IsNot):
            verdict = self.same(a, b)
            if isinstance(verdict, Unknown):
                return verdict if kind is ast.Is else self.negation(verdict)
            return verdict is (kind is ast.Is)
        if kind in (ast.Eq, ast.NotEq):
            if kind is ast.NotEq:
                return (yield from self.unequal(a, b))
            return (yield from self.equal(a, b))
        if kind in (ast.In, ast.NotIn):
            verdict = yield from self.contains(b, a)
            if kind is ast.In:
                return verdict
            return self.negation(verdict) if isinstance(verdict, Unknown) else not verdict
        return (yield from self.order(*COMPARE[kind], a, b))

    def e_IfExp(self, n, fr):
        verdict = yield from self.truth((yield from self.ev(n.test, fr)))
        return (yield from self.ev(n.body if verdict else n.orelse, fr))

    def e_Attribute(self, n, fr):
        holder = yield from self.ev(n.value, fr)
        self.done(n)
        return (yield from self.attribute(holder, n.attr))

    def e_Subscript(self, n, fr):
        holder = yield from self.ev(n.value, fr)
        index = yield from self.ev(n.slice, fr)
        self.done(n)
        return (yield from self.item(holder, index))

    def e_Slice(self, n, fr):
        parts = []
        for v in (n.lower, n.upper, n.step):
            parts.append(None if v is None else (yield from self.ev(v, fr)))
        if all(p is None or type(p) in (int, bool) for p in parts):
            return Native("slice", parts=tuple(parts))
        return Native("slice", parts=None, bounds=tuple(parts))

    def e_NamedExpr(self, n, fr):
        value = yield from self.ev(n.value, fr)
        yield from self.assign(n.target, value, fr)
        return value

    def e_Lambda(self, n, fr):
        return (yield from self.function(n, fr))

    def e_Await(self, n, fr):
        value = yield from self.ev(n.value, fr)
        return (yield from self.wait(value))

    def e_Yield(self, n, fr):
        value = None
        if n.value is not None:
            value = yield from self.ev(n.value, fr)
        return (yield ("yield", value))

    def e_YieldFrom(self, n, fr):
        value = yield from self.ev(n.value, fr)
        source = yield from self.iterate(value)
        if self.unbounded(source):
            raise Stop("yield from an undecided source")
        sent, failure = None, None
        while True:
            if isinstance(source, Generator):
                item = yield from self.resume(source, sent, failure)
            elif failure is not None:
                raise failure
            else:
                item = yield from self.advance(source)
            if item is END:
                found = source.result if isinstance(source, Generator) else None
                return None if found is MISSING else found
            sent, failure = None, None
            try:
                sent = yield ("yield", item)
            except Raised as error:
                failure = error

    def e_Call(self, n, fr):
        if isinstance(n.func, ast.Name) and n.func.id in ("super", "locals", "globals", "vars"):
            special = self.load(n.func.id, fr)
            if isinstance(special, Outer) and special.name == f"builtins.{n.func.id}":
                found = yield from self.frame_call(n, fr)
                if found is not MISSING:
                    return found
        fn = yield from self.ev(n.func, fr)
        args, named = yield from self.arguments(n, fr)
        self.done(n)
        self.site = n
        return (yield from self.call(fn, args, named))

    def arguments(self, n, fr):
        args, named = [], {}
        for a in n.args:
            if isinstance(a, ast.Starred):
                value = yield from self.ev(a.value, fr)
                more = yield from self.unpack(value, hint=True)
                if more is None:
                    more = [Native("rest", wild=self.wildness([value]))]
                args += more
            else:
                args.append((yield from self.ev(a, fr)))
        for k in n.keywords:
            value = yield from self.ev(k.value, fr)
            self.done(k)
            if k.arg is not None:
                if k.arg in named:
                    raise self.error(TypeError, "repeated keyword argument")
                named[k.arg] = value
                continue
            pairs = yield from self.pairs(value)
            if pairs is None:
                named["**"] = Native("rest", wild=self.wildness([value]))
                continue
            for key, v in pairs:
                if not isinstance(key, str):
                    if isinstance(key, Unknown):
                        named["**"] = Native("rest", wild=self.wildness([value]))
                        continue
                    raise self.error(TypeError, "keywords must be strings")
                if key in named:
                    raise self.error(TypeError, "repeated keyword argument")
                named[key] = v
        return args, named

    def frame_call(self, n, fr):
        """Builtins that look at the calling scope."""
        name = n.func.id
        if name == "super":
            if n.args:
                return MISSING
            scope = fr
            while scope.kind == "comprehension":
                scope = scope.outer
            while scope is not None and (scope.function is None or scope.function.owner is None):
                scope = scope.outer
            if scope is None or not isinstance(scope.function.owner, (Scope, Class)):
                raise Stop("super() outside of a method")
            fn = scope.function
            a = fn.node.args
            first = [*a.posonlyargs, *a.args][:1]
            receiver = scope.names.get(first[0].arg) if first else MISSING
            if receiver is MISSING and a.vararg:
                receiver = scope.names[a.vararg.arg][0]
            cls = self.classes.get(fn.owner)
            if cls is None or receiver is None:
                raise Stop("super() before the class exists")
            return self.super_of(cls, receiver)
        if n.args or n.keywords:
            return MISSING
        if name == "globals":
            return Native("namespace", module=fr.module)
        if fr.kind == "module":
            return Native("namespace", module=fr.module)
        return Table(dict(fr.names), site=n)
        yield

    # Comprehensions -------------------------------------------------------------------------

    def comprehension(self, n, fr, each):
        """Run the clauses. False means that the number of results is not known."""
        first = yield from self.ev(n.generators[0].iter, fr)
        outer = fr
        scope = Scope(
            "comprehension", n, fr.module, {}, outer, self.world.info(n), function=fr.function
        )
        return (yield from self.clause(n, 0, first, scope, each))

    def clause(self, n, at, iterable, scope, each):
        g = n.generators[at]
        if g.is_async:
            raise Stop("asynchronous comprehension")
        source = yield from self.iterate(iterable)
        key = (n, at)
        whole = True
        if self.unbounded(source) or key in self.shared.vague:
            self.forget(self.shared.places.setdefault(key, set()))
            items = yield from self.samples(source)
            pick = self.choose(len(items) + 1, "loop")
            if pick == len(items):
                return False
            self.watch(key)
            yield from self.assign(g.target, items[pick], scope)
            if (yield from self.conditions(g, scope)):
                yield from self.next_clause(n, at, scope, each)
            raise Merged
        turns = forks = 0
        while True:
            before = self.script.at
            item = yield from self.advance(source)
            if item is END:
                return whole
            yield from self.assign(g.target, item, scope)
            if (yield from self.conditions(g, scope)):
                whole = (yield from self.next_clause(n, at, scope, each)) and whole
            turns += 1
            forks += self.script.at > before
            self.turn(key, turns, forks)

    def conditions(self, g, scope):
        for test in g.ifs:
            if not (yield from self.truth((yield from self.ev(test, scope)))):
                return False
        return True

    def next_clause(self, n, at, scope, each):
        if at + 1 < len(n.generators):
            iterable = yield from self.ev(n.generators[at + 1].iter, scope)
            return (yield from self.clause(n, at + 1, iterable, scope, each))
        yield from each(scope)
        return True

    def e_ListComp(self, n, fr):
        items = []

        def each(scope):
            items.append((yield from self.ev(n.elt, scope)))

        whole = yield from self.comprehension(n, fr, each)
        found = Listing(items if whole else None, site=n)
        found.wild = 0 if whole else 2
        return found

    def e_SetComp(self, n, fr):
        found = Group((), site=n)

        def each(scope):
            yield from self.add_member(found, (yield from self.ev(n.elt, scope)))

        if not (yield from self.comprehension(n, fr, each)):
            found.items, found.wild = None, 2
        return found

    def e_DictComp(self, n, fr):
        found = Table((), site=n)

        def each(scope):
            key = yield from self.ev(n.key, scope)
            yield from self.put(found, key, (yield from self.ev(n.value, scope)))

        if not (yield from self.comprehension(n, fr, each)):
            found.items, found.wild = None, 2
        return found

    def e_GeneratorExp(self, n, fr):
        """The first source is evaluated now, everything else on demand."""
        first = yield from self.ev(n.generators[0].iter, fr)
        scope = Scope(
            "comprehension", n, fr.module, {}, fr, self.world.info(n), function=fr.function
        )

        def each(inner):
            yield ("yield", (yield from self.ev(n.elt, inner)))

        def body():
            whole = yield from self.clause(n, 0, first, scope, each)
            if not whole:
                raise Stop("generator over an undecided source")

        if isinstance(first, Unknown) or getattr(first, "items", ()) is None:
            return (yield from self.vague_generator(n, first, scope))
        return Generator(body(), None, "generator", scope)

    def vague_generator(self, n, first, scope):
        """Consume an undecided source now. The results are undecided as well."""
        items = []

        def each(inner):
            items.append((yield from self.ev(n.elt, inner)))

        yield from self.clause(n, 0, first, scope, each)
        return Unknown("iterator", "generator over an undecided source", wild=2)


PLAIN_KINDS = (bool, bytearray, bytes, dict, float, frozenset, int, list, set, str, tuple)

__all__ = ["BREAK", "CONTINUE", "Bound", "Iterator", "Syntax", "contents"]

"""Statements, definitions, exception delivery, context managers and patterns."""

import ast
import functools

from scripts.reach_check_expr import SIGNS
from scripts.reach_check_limits import LIMITS
from scripts.reach_check_source import mangled, targets, undocumented
from scripts.reach_check_values import (
    BREAK,
    CONTINUE,
    END,
    MISSING,
    PLAIN,
    Cls,
    Dct,
    Env,
    Frame,
    Func,
    Gen,
    Inst,
    Iter,
    Lst,
    Mod,
    Native,
    Out,
    Raised,
    Return,
    St,
    Stop,
    Subsumed,
    Tup,
    class_of,
)


class Statements:
    """Statement lists run as host generators, so that a body can be suspended."""

    def block_of(self, stmts, f):
        """Run a body that has no suspension point and return its value."""
        try:
            next(self.block(stmts, f))
        except StopIteration as stop:
            signal = stop.value
            return signal.value if type(signal) is Return else None
        raise Stop("a suspension outside a generator")

    def block(self, stmts, f):
        """Run statements. Return None, BREAK, CONTINUE or a Return."""
        gaps = self.marks.gaps.get(id(stmts))
        suspends, namespace = f.code.suspends, f.body is stmts
        for index, st in enumerate(stmts):
            if namespace:
                f.noted = len(self.noted)
            if gaps is not None and index in gaps:
                self.arrive(gaps[index])
            self.steps -= 1
            if self.steps < 0:
                raise Stop("the step limit is exhausted")
            f.stmt = f.site = st
            ops = self.marks.start.get(id(st))
            if ops is not None:
                for op in ops:
                    self.arrive(op)
            kind = type(st)
            simple = SIMPLE.get(kind)
            if simple is None:
                signal = yield from COMPOUND[kind](self, st, f)
            else:
                if id(st) in suspends:
                    ready = {}
                    for part in reversed(list(ast.iter_child_nodes(st))):
                        if id(part) in suspends:
                            ready[id(part)] = yield from self.gev(part, f)
                    f.pre = {**(f.pre or {}), **ready}
                    f.stmt = st
                signal = simple(self, st, f)
            if signal is not None:
                return signal
        if gaps is not None and len(stmts) in gaps:
            self.arrive(gaps[len(stmts)])
        return None

    # Simple statements.

    def s_Expr(self, st, f):
        self.ev(st.value, f)

    def s_Pass(self, st, f):
        return None

    s_Global = s_Nonlocal = s_Pass

    def s_Break(self, st, f):
        return BREAK

    def s_Continue(self, st, f):
        return CONTINUE

    def s_Return(self, st, f):
        value = None if st.value is None else self.ev(st.value, f)
        self.done(st)
        return Return(value)

    def s_Assign(self, st, f):
        value = self.ev(st.value, f)
        for target in st.targets:
            self.assign(target, value, f)
        self.done(st)

    def s_AnnAssign(self, st, f):
        if st.value is not None:
            self.assign(st.target, self.ev(st.value, f), f)
        elif not isinstance(st.target, ast.Name):
            self.ev(st.target.value, f)
            if isinstance(st.target, ast.Subscript):
                self.ev(st.target.slice, f)
        if f.code.kind == "class" and isinstance(st.target, ast.Name):
            name = mangled(st.target.id, f.code.mangle)
            f.touched = [*(f.touched or ()), (name, st.annotation, f)]
        self.done(st)

    def s_AugAssign(self, st, f):
        target, sign = st.target, SIGNS[type(st.op)]
        if isinstance(target, ast.Name):
            old = self.load_name(mangled(target.id, f.code.mangle), f)
            value = self.ev(st.value, f)
            self.done(st)
            f.site = st
            self.assign(target, self.binary(sign, old, value, True), f)
        elif isinstance(target, ast.Attribute):
            holder, name = self.ev(target.value, f), mangled(target.attr, f.code.mangle)
            f.site = target
            old = self.get(holder, name)
            value = self.ev(st.value, f)
            self.done(st)
            f.site = st
            value = self.binary(sign, old, value, True)
            self.writes.append((holder, name))
            self.put(holder, name, value)
        else:
            holder, index = self.ev(target.value, f), self.ev(target.slice, f)
            f.site = target
            old = self.item(holder, index)
            value = self.ev(st.value, f)
            self.done(st)
            f.site = st
            value = self.binary(sign, old, value, True)
            self.writes.append((holder, None))
            self.put_item(holder, index, value)

    def assign(self, target, value, f, tag=None):
        ops = self.marks.start.get(id(target))
        if ops is not None:
            for op in ops:
                self.arrive(op)
        kind = type(target)
        if kind is ast.Name:
            self.store_name(target.id, value, f, tag)
        elif kind is ast.Attribute:
            holder = self.ev(target.value, f)
            self.done(target)
            f.site = target
            name = mangled(target.attr, f.code.mangle)
            self.writes.append((holder, name))
            self.put(holder, name, value)
        elif kind is ast.Subscript:
            holder, index = self.ev(target.value, f), self.ev(target.slice, f)
            self.done(target)
            f.site = target
            self.writes.append((holder, None))
            self.put_item(holder, index, value)
        elif kind is ast.Starred:
            self.assign(target.value, value, f)
        else:
            self.unpack(target.elts, value, f)

    def unpack(self, parts, value, f):
        """Tuple targets. The items of an undecided value are undecided."""
        source = self.iterator(value)
        if type(source) is Out or (type(value) in (Lst, Dct, St) and value.open):
            self.assume("opaque", "iteration")
            for part in parts:
                starred = isinstance(part, ast.Starred)
                self.assign(part, Lst([], True) if starred else self.outcome("an item"), f)
            return
        star = next((i for i, p in enumerate(parts) if isinstance(p, ast.Starred)), None)
        items = []
        for item in self.drain(source):
            items.append(item)
            if star is None and len(items) > len(parts):
                self.fail(ValueError, f"too many values to unpack (expected {len(parts)})")
        need = len(parts) - (star is not None)
        if len(items) < need:
            word = "at least " if star is not None else ""
            text = f"not enough values to unpack (expected {word}{need}, got {len(items)})"
            self.fail(ValueError, text)
        if star is not None:
            behind = len(parts) - star - 1
            middle = Lst(items[star : len(items) - behind])
            items = [*items[:star], middle, *items[len(items) - behind :]]
        for part, item in zip(parts, items, strict=True):
            self.assign(part, item, f)

    def s_Delete(self, st, f):
        for target in st.targets:
            self.enters(target)
            if isinstance(target, ast.Name):
                self.drop_name(target.id, f)
            elif isinstance(target, ast.Attribute):
                holder = self.ev(target.value, f)
                self.done(target)
                f.site = target
                name = mangled(target.attr, f.code.mangle)
                self.writes.append((holder, name))
                self.drop(holder, name)
            elif isinstance(target, ast.Subscript):
                holder, index = self.ev(target.value, f), self.ev(target.slice, f)
                self.done(target)
                f.site = target
                self.writes.append((holder, None))
                self.drop_item(holder, index)
            else:
                raise Stop("del of a tuple")
        self.done(st)

    def s_Assert(self, st, f):
        if id(st.test) not in self.wanted:
            self.expect(st.test, True)
        value = self.ev(st.test, f)
        f.site = st.test
        self.done(st)
        if self.holds(value):
            return
        args = () if st.msg is None else (self.ev(st.msg, f),)
        self.fail(AssertionError, *args)

    def expect(self, node, want):
        """Note the truth that the operands of an assertion need for it to hold."""
        self.wanted[id(node)] = want
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            self.expect(node.operand, not want)
        elif isinstance(node, ast.BoolOp):
            every = isinstance(node.op, ast.And) == want
            for part in node.values if every else node.values[-1:]:
                self.expect(part, want)
        elif isinstance(node, ast.IfExp):
            self.expect(node.body, want)
            self.expect(node.orelse, want)

    def holds(self, value, want=True):
        """The truth of an asserted value. An undecided one is assumed to be as wanted."""
        if type(value) is Out and value.truth is None and not self.certain(value):
            if value.fact is not None and value.fact[0] == "release":
                return self.truth(value)
            self.assume("assertion", "undecided")
            self.imply(value, want)
            return want
        if type(value) in (Lst, Dct, St) and value.open and not self.known_size(value):
            self.assume("assertion", "undecided")
            return want
        return self.truth(value)

    def known_size(self, value):
        return len(value.items if type(value) is Lst else value.data)

    def s_Raise(self, st, f):
        if st.exc is None:
            self.done(st)
            if not self.handled:
                self.fail(RuntimeError, "No active exception to reraise")
            raise Raised(self.handled[-1])
        value = self.ev(st.exc, f)
        cause = MISSING if st.cause is None else self.ev(st.cause, f)
        self.done(st)
        f.site = st
        raise Raised(self.thrown(value, cause))

    def thrown(self, value, cause=MISSING):
        """The exception object of a raise statement."""
        if type(value) in (Cls, Native):
            value = self.call(value, [], {})
        if type(value) is Out:
            if value.host is not MISSING or value.type is None:
                value = Inst(value if value.host is MISSING else class_of(value), {"args": Tup()})
        elif type(value) is not Inst or not self.is_exception(value):
            self.fail(TypeError, "exceptions must derive from BaseException")
        if type(value) is Inst:
            if cause is not MISSING:
                if type(cause) in (Cls, Native):
                    cause = self.call(cause, [], {})
                value.attrs["__cause__"] = cause
                value.attrs["__suppress_context__"] = True
            if self.handled and self.handled[-1] is not value:
                value.attrs["__context__"] = self.handled[-1]
        return value

    def is_exception(self, value):
        line = self.mro(value.cls)
        return any(
            type(k) is Out or (type(k) is Native and issubclass(k.host, BaseException))
            for k in line
        )

    # Imports.

    def s_Import(self, st, f):
        for alias in st.names:
            f.noted = len(self.noted)
            module = self.module(alias.name)
            self.import_expected(module, alias.name)
            first, *rest = alias.name.split(".")
            if alias.asname is None:
                self.store_name(first, self.module(first), f)
                continue
            value, tag, name = self.module(first), None, first
            for part in rest:
                # The new name stands for the attribute of the package, not for the module.
                if type(value) is not Mod or value.library:
                    value, tag = module, None
                    break
                value, tag = self.imported(value, name, part)
                name = f"{name}.{part}"
            self.store_name(alias.asname, value, f, tag)

    def s_ImportFrom(self, st, f):
        name = st.module or ""
        if st.level:
            package = f.module.ns.get("__package__") or ""
            parts = package.split(".") if package else []
            if len(parts) < st.level:
                self.fail(ImportError, "attempted relative import with no known parent package")
            base = parts[: len(parts) - st.level + 1]
            name = ".".join([*base, *([name] if name else [])])
        if name == "__future__":
            f.module.ns["__future__ names"] = tuple(a.name for a in st.names)
            for alias in st.names:
                self.store_name(alias.asname or alias.name, self.weakly(alias.name), f)
            return
        module = self.module(name)
        self.import_expected(module, name)
        for alias in st.names:
            if alias.name == "*":
                self.import_all(module, f)
                continue
            f.noted = len(self.noted)  # each name is looked up and bound on its own
            value, tag = self.imported(module, name, alias.name)
            self.store_name(alias.asname or alias.name, value, f, tag)

    def imported(self, module, name, wanted):
        """An attribute of a module or its submodule, with the difference that it carries."""
        tag = module.tags.get(wanted) if type(module) is Mod else None
        value = self.find(module, wanted)
        if value is not MISSING:
            return value, tag
        if type(module) is Mod and module.folder is not None:
            full = f"{module.name}.{wanted}"
            if full in self.modules.data or self.snapshot.owner(full, self.roots) != ():
                return self.module(full), None
            value = self.uncaptured(full)
            if value is not None:
                return value, None
        text = f"cannot import name '{wanted}' from '{name}'"
        self.fail(ImportError, self.outcome(text, str))

    def import_all(self, module, f):
        if type(module) is not Mod:
            self.import_all_outside(module, f)
            return
        listed = module.ns.get("__all__")
        if listed is not None:
            names, loose = self.collect(listed)
            if loose or any(type(n) is not str for n in names):
                raise Stop("an undecided name in __all__")
        else:
            names = [n for n in module.ns if not n.startswith("_") and " " not in n]
        for name in names:
            f.noted = len(self.noted)
            value, tag = self.imported(module, module.name, name)
            self.store_name(name, value, f, tag)

    def import_all_outside(self, module, f):
        """A star import from outside can bind any name, also one that is bound already."""
        if module.host is not MISSING:
            host = module.host
            names = getattr(host, "__all__", None) or [n for n in vars(host) if n[0] != "_"]
            for name in names:
                self.store_name(name, self.get(module, name), f)
            return
        for name in list(f.module.ns):
            if not name.startswith("__"):
                f.module.ns[name] = self.outcome(f"{name} after a star import")
        self.starred.setdefault(f.module.name, []).append(module)

    # Conditions and loops.

    def c_If(self, st, f):
        test = (yield from self.gev(st.test, f)) if st.test is not None else None
        f.site = st.test
        return (yield from self.block(st.body if self.truth(test) else st.orelse, f))

    def c_While(self, st, f):
        turns, loose, known = 0, 0, None
        while True:
            at, mark = len(self.trail), len(self.writes)
            test = yield from self.gev(st.test, f)
            f.stmt, f.site = st, st.test
            if not self.truth(test):
                break
            turns += 1
            if turns > LIMITS["loop"]:
                raise Stop("a loop has too many turns")
            signal = yield from self.block(st.body, f)
            if signal is BREAK:
                return None
            if type(signal) is Return:
                return signal
            loose += len(self.trail) > at
            if loose > EXACT_TURNS:
                known = self.settle(st, mark, known, f)
        return (yield from self.block(st.orelse, f))

    def settle(self, st, mark, known, f):
        """Forget what a turn changed. End the script once turns change nothing new."""
        writes = self.writes[mark:]
        found = {(id(self.core(t)), n) for t, n in writes} | set(_stored(st))
        self.kept.extend(t for t, _ in writes)
        self.widen(writes)
        f.stmt = st
        for name in sorted(_stored(st)):
            self.store_name(name, self.outcome(f"{name} after a loop"), f)
        if known is not None and found <= known:
            raise Subsumed
        return found | (known or set())

    def c_For(self, st, f):
        value = yield from self.gev(st.iter, f)
        f.site = st.iter
        source = self.iterator(value)
        if type(source) is Out:
            self.assume("opaque", "iteration")
            source = Iter(self.undecided_items(source.label))
        turns, before = 0, self.unbounded
        while True:
            f.stmt, f.site = st, st.iter
            item, mark = self.advance(source), len(self.writes)
            if item is END:
                break
            turns += 1
            if turns > LIMITS["loop"]:
                raise Stop("a loop has too many turns")
            self.assign(st.target, item, f)
            signal = yield from self.block(st.body, f)
            if signal is BREAK:
                return None
            if type(signal) is Return:
                return signal
            if self.unbounded != before and type(source) is not Gen:
                signal = yield from self.later_turns(st, mark, f)
                if signal is not None:
                    return None if signal is BREAK else signal
                break
        return (yield from self.block(st.orelse, f))

    def later_turns(self, st, mark, f):
        """After one typical turn: leave the loop, or look at what a later turn does."""
        if len(self.writes) == mark and _stored(st) <= set(targets(st.target)):
            return None
        known = self.settle(st, mark, None, f)
        if self.choose(2, "a later turn") == 0:
            return None
        while True:
            mark, f.stmt = len(self.writes), st
            self.assign(st.target, self.outcome("a later item"), f)
            signal = yield from self.block(st.body, f)
            if signal is BREAK or type(signal) is Return:
                return signal
            known = self.settle(st, mark, known, f)

    def c_AsyncFor(self, st, f):
        value = yield from self.gev(st.iter, f)
        f.site = st.iter
        source = self.async_iterator(value)
        if type(source) is Out:
            self.assume("opaque", "iteration")
            for item in self.undecided_items(source.label):
                mark, f.stmt = len(self.writes), st
                self.assign(st.target, item, f)
                signal = yield from self.block(st.body, f)
                signal = signal or (yield from self.later_turns(st, mark, f))
                if signal is BREAK or type(signal) is Return:
                    return None if signal is BREAK else signal
            return (yield from self.block(st.orelse, f))
        for _ in range(LIMITS["loop"]):
            f.stmt, f.site = st, st.iter
            item = yield from self.async_next(source)
            if item is END:
                return (yield from self.block(st.orelse, f))
            self.assign(st.target, item, f)
            signal = yield from self.block(st.body, f)
            if signal is BREAK:
                return None
            if type(signal) is Return:
                return signal
        raise Stop("a loop has too many turns")

    def async_iterator(self, value):
        if type(value) in (Gen, Out):
            return value
        custom = self.special(value, "__aiter__")
        if custom is MISSING:
            shown = class_of(value).name
            self.fail(TypeError, f"'async for' requires an object with __aiter__, got {shown}")
        return self.call(custom, [], {})

    def async_next(self, source):
        if type(source) is Gen:
            done, value = self.resume(source)
            return END if done else value
        if type(source) is Out:
            raise Stop(f"the number of items in {source.label} is undecided")
        custom = self.special(source, "__anext__")
        if custom is MISSING:
            self.fail(TypeError, "an asynchronous iterator has no __anext__")
        try:
            return (yield from self.wait(self.call(custom, [], {})))
        except Raised as error:
            if not self.matches(error.value, StopAsyncIteration):
                raise
            return END

    # Exceptions.

    def c_Try(self, st, f):
        signal = pending = None
        failed = False
        self.guards.append(self.accepted(st, f))
        try:
            signal = yield from self.block(st.body, f)
        except Raised as error:
            failed, pending = True, error
        finally:
            self.guards.pop()
        if failed:
            try:
                handler = self.handler(st, pending.value, f)
                if handler is not None:
                    value, pending = pending.value, None
                    signal = yield from self.handle(handler, value, f)
            except Raised as error:
                pending = error
        elif signal is None and st.orelse is not None:
            try:
                signal = yield from self.block(st.orelse, f)
            except Raised as error:
                pending = error
        last = yield from self.block(st.finalbody, f)
        if last is not None:
            return last
        if pending is not None:
            raise pending
        return signal

    def handler(self, st, value, f):
        """The first handler that accepts the exception object."""
        for index, handler in enumerate(st.handlers):
            self.passes(st, index)
            for op in self.marks.start.get(id(handler), ()):
                self.arrive(op)
            if handler.type is None:
                return handler
            wanted = self.ev(handler.type, f)
            f.site = handler
            if self.catches(value, wanted):
                return handler
        self.passes(st, len(st.handlers))
        return None

    def catches(self, value, wanted):
        if type(wanted) not in (Tup, Cls, Native, Out):
            self.fail(TypeError, "catching classes that do not inherit from BaseException")
        answer = self.is_subclass(class_of(value), wanted)
        if answer is None:
            return self.choose(2, "an undecided exception class") == 0
        return answer

    def handle(self, handler, value, f):
        self.handled.append(value)
        depth = len(self.handled)
        if handler.name:
            self.store_name(handler.name, value, f)
        try:
            signal = yield from self.block(handler.body, f)
        except Raised:
            del self.handled[depth - 1 :]
            raise
        del self.handled[depth - 1 :]
        if handler.name:
            name = mangled(handler.name, f.code.mangle)
            table = f.module.ns if name in f.code.outer else f.env.vars
            table.pop(name, None)
        return signal

    def c_TryStar(self, st, f):
        raise Stop("except* is not modeled")
        yield

    # Context managers.

    def c_With(self, st, f):
        return (yield from self.managed(st, 0, f, False))

    def c_AsyncWith(self, st, f):
        return (yield from self.managed(st, 0, f, True))

    def accepted(self, st, f):
        """The built-in errors that the handlers of a try statement take. None stands for any."""
        found, rest = [], [h.type for h in st.handlers]
        while rest:
            value = rest.pop()
            if isinstance(value, ast.Tuple):
                rest += value.elts
            elif isinstance(value, ast.Name) and value.id in f.env.vars:
                rest.append(f.env.vars[value.id])
            elif isinstance(value, ast.Name):
                rest.append(f.module.ns.get(value.id, self.builtins.get(value.id)))
            elif type(value) is Tup:
                rest += value.items
            elif type(value) is Native:
                found.append(value)
            elif type(value) is not Cls:
                return None
        return found

    def swallowed(self, manager):
        """The built-in errors that leaving this block can handle. None stands for any."""
        if type(manager) is Out:
            return [] if ("is", "keeper") in manager.seen else None
        if type(manager) is not Inst or type(manager.cls) is not Cls:
            return []
        if manager.cls.library:
            suppress = manager.cls.name == "suppress"
            return [manager.attrs["_exceptions"]] if suppress else []
        leave = self.lookup(manager.cls, "__exit__")[0]
        parts = ast.walk(leave.code.node) if type(leave) is Func else ()
        keeps = not any(isinstance(p, ast.Return) and p.value is not None for p in parts)
        return [] if keeps else None

    def managed(self, st, index, f, waits):
        if index == len(st.items):
            self.done(st)
            return (yield from self.block(st.body, f))
        item = st.items[index]
        manager = yield from self.gev(item.context_expr, f)
        f.stmt, f.site = st, item.context_expr
        names = ("__aenter__", "__aexit__") if waits else ("__enter__", "__exit__")
        enter, leave = (self.manager_method(manager, n) for n in names)
        entered = self.call(enter, [], {})
        if waits:
            entered = yield from self.wait(entered)
        self.guards.append(self.swallowed(manager))
        try:
            try:
                if item.optional_vars is not None:
                    self.assign(item.optional_vars, entered, f)
                signal = yield from self.managed(st, index + 1, f, waits)
            finally:
                self.guards.pop()
        except Raised as error:
            f.stmt, f.site = st, item.context_expr
            value = error.value
            self.handled.append(value)
            depth = len(self.handled)
            try:
                trace = self.outcome("a traceback")
                answer = self.call(leave, [class_of(value), value, trace], {})
                if waits:
                    answer = yield from self.wait(answer)
                keeps = type(manager) is Out and ("is", "keeper") in manager.seen
                swallowed = not keeps and self.truth(answer)
            finally:
                del self.handled[depth - 1 :]
            if not swallowed:
                raise
            return None
        f.stmt, f.site = st, item.context_expr
        answer = self.call(leave, [None, None, None], {})
        if waits:
            yield from self.wait(answer)
        return signal

    def manager_method(self, manager, name):
        if type(manager) is Out:
            return self.find(manager, name)
        custom = self.special(manager, name)
        if custom is MISSING:
            found = self.find(manager, name) if type(manager) is not Inst else MISSING
            if found is MISSING and type(manager) is Inst and self.vague(manager.cls):
                return self.outcome(f"{manager.cls.name}.{name}")
            if found is MISSING:
                shown = class_of(manager).name
                self.needs_release(11, f"a with statement on a {shown}")
                text = f"'{shown}' object does not support the context manager protocol"
                self.fail(TypeError, text)
            return found
        return custom

    # Definitions.

    def s_FunctionDef(self, st, f):
        decorators = [(self.ev(d, f), d) for d in st.decorator_list]
        value = self.function(st, f, st.name)
        for decorator, node in reversed(decorators):
            f.site = node
            made = self.call(decorator, [value], {})
            if type(made) is Out and type(decorator) is Out:
                made.own.update({" wraps": value, " decorator": ast.unparse(node)[:80]})
            value = made
        self.store_name(st.name, value, f)

    s_AsyncFunctionDef = s_FunctionDef

    def s_ClassDef(self, st, f):
        decorators = [(self.ev(d, f), d) for d in st.decorator_list]
        bases, loose = self.members(st.bases, f)
        keywords = {}
        for item in st.keywords:
            value = self.ev(item.value, f)
            if item.arg is None:
                loose = self.spread(value, keywords) or loose
            else:
                keywords[item.arg] = value
        if loose:
            raise Stop("a class with undecided bases")
        f.site = st
        value = self.define_class(st, f, bases, keywords)
        for decorator, node in reversed(decorators):
            f.site = node
            if type(value) is Cls and type(decorator) is Out and decorator.host is MISSING:
                self.assume("external", decorator.path or "a class decorator")
                self.touch(decorator)
                self.pass_on(False, value)
                value.extra["decorated"] = True  # the same class, perhaps with more attributes
            else:
                value = self.call(decorator, [value], {})
        self.store_name(st.name, value, f)

    def define_class(self, st, f, bases, keywords):
        """Run the class body, then create the class."""
        codes = (
            self.library_codes[f.code.path]
            if f.library
            else self.snapshot.sources[f.code.path].codes
        )
        code, ns, cell = codes[id(st)], {}, [None]
        body = Frame(code, Env(code, f.env, ns), f.module, f.library, cell)
        body.back, body.call, body.tags, body.first = f, f.call, {}, MISSING
        if not f.library:
            body.symbol = f.symbol if f.code.kind == "function" else code.symbol
        ns["__module__"] = f.module.name
        ns["__qualname__"] = code.title
        self.frame, body.body, mark = body, st.body, len(self.noted)
        try:
            self.block_of(st.body, body)
        finally:
            self.frame = f
            del self.noted[mark:]
        for name, given in (("__module__", f.module.name), ("__qualname__", code.title)):
            if ns.pop(name, given) != given and not f.library:
                raise Stop("a class body gives the class another name")
        bases = self.resolve_bases(bases, ns)
        text = undocumented(st.body)
        doc = st.body[0].value.value if len(text) < len(st.body) else None
        extra = {"doc": doc, "annotations": body.touched or [], "node": st}
        self.undecided_bases(bases)
        cls = self.create_class(st.name, code, f.module, bases, ns, keywords, extra, body.tags)
        cell[0] = cls
        return cls

    # Patterns.

    def c_Match(self, st, f):
        value = yield from self.gev(st.subject, f)
        for index, case in enumerate(st.cases):
            self.passes(st, index)
            f.site = st.subject
            if not self.fits(case.pattern, value, f):
                continue
            if case.guard is None:
                self.passes(case.pattern, 0)
            elif not self.truth((yield from self.gev(case.guard, f))):
                continue
            return (yield from self.block(case.body, f))
        self.passes(st, len(st.cases))
        return None

    def fits(self, pattern, value, f):
        for op in self.marks.start.get(id(pattern), ()):
            self.arrive(op)
        return getattr(self, f"p_{type(pattern).__name__}")(pattern, value, f)

    def p_MatchValue(self, pattern, value, f):
        return self.truth(self.equal(value, self.ev(pattern.value, f)))

    def p_MatchSingleton(self, pattern, value, f):
        return self.truth(self.identical(value, pattern.value))

    def p_MatchAs(self, pattern, value, f):
        if pattern.pattern is not None and not self.fits(pattern.pattern, value, f):
            return False
        if pattern.name is not None:
            self.store_name(pattern.name, value, f)
        return True

    def p_MatchOr(self, pattern, value, f):
        return any(self.fits(p, value, f) for p in pattern.patterns)

    def p_MatchSequence(self, pattern, value, f):
        holder = self.core(value)
        if type(holder) is Out:
            raise Stop("a sequence pattern over an undecided value")
        if type(holder) not in (Lst, Tup):
            return False
        items, parts = list(holder.items), pattern.patterns
        star = next((i for i, p in enumerate(parts) if isinstance(p, ast.MatchStar)), None)
        if star is None:
            pairs = zip(parts, items, strict=False)
            return len(items) == len(parts) and all(self.fits(p, v, f) for p, v in pairs)
        behind = len(parts) - star - 1
        if len(items) < len(parts) - 1:
            return False
        middle = Lst(items[star : len(items) - behind])
        items = [*items[:star], middle, *items[len(items) - behind :]]
        for part, item in zip(parts, items, strict=True):
            if isinstance(part, ast.MatchStar):
                if part.name is not None:
                    self.store_name(part.name, item, f)
            elif not self.fits(part, item, f):
                return False
        return True

    def p_MatchMapping(self, pattern, value, f):
        table = self.table(value)
        if table is None or table.open:
            if type(value) is Out or table is not None:
                raise Stop("a mapping pattern over an undecided value")
            return False
        used = set()
        for key, part in zip(pattern.keys, pattern.patterns, strict=True):
            name = self.key(self.ev(key, f))
            if name not in table.data or not self.fits(part, table.data[name][1], f):
                return False
            used.add(name)
        if pattern.rest is not None:
            rest = Dct()
            rest.data = {k: v for k, v in table.data.items() if k not in used}
            self.store_name(pattern.rest, rest, f)
        return True

    def p_MatchClass(self, pattern, value, f):
        cls = self.ev(pattern.cls, f)
        answer = self.is_instance(value, cls)
        if answer is None:
            answer = self.choose(2, "an undecided class pattern") == 0
        if not answer:
            return False
        names = list(pattern.kwd_attrs)
        parts = list(pattern.kwd_patterns)
        if pattern.patterns:
            if type(cls) is Native and cls.host in (*PLAIN, list, tuple, dict, set):
                if not self.fits(pattern.patterns[0], value, f):
                    return False
            else:
                listed = self.find(cls, "__match_args__")
                if type(listed) is not Tup or len(listed.items) < len(pattern.patterns):
                    self.fail(TypeError, "too many positional patterns")
                names = [*listed.items[: len(pattern.patterns)], *names]
                parts = [*pattern.patterns, *parts]
        for name, part in zip(names, parts, strict=True):
            found = self.find(value, name)
            if found is MISSING or not self.fits(part, found, f):
                return False
        return True


@functools.lru_cache(4096)
def _stored(st):
    """Names that a loop assigns in its own scope."""
    found, stack = set(), [*([st.target] if hasattr(st, "target") else ()), *st.body]
    while stack:
        node = stack.pop()
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            found.add(node.id)
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            stack.extend(ast.iter_child_nodes(node))
    return frozenset(found)


# Turns with undecided conditions that are followed exactly before a loop is widened.
EXACT_TURNS = 3
SIMPLE = {getattr(ast, n[2:]): fn for n, fn in vars(Statements).items() if n.startswith("s_")}
COMPOUND = {getattr(ast, n[2:]): fn for n, fn in vars(Statements).items() if n.startswith("c_")}

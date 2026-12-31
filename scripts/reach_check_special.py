"""Library operations that need the evaluator: introspection, patching, coroutines and JSON.

`SPECIAL` replaces names of standard modules, `PRIMS` completes the modules of library text.
Every function takes the machine, a list and a dict of arguments.
"""

import ast
import asyncio
import collections.abc
import enum
import inspect
import json
import re

from scripts import reach_check_prelude, reach_check_prelude_io, reach_check_prelude_test
from scripts.reach_check_kinds import Kinds
from scripts.reach_check_ops import Undecided
from scripts.reach_check_outer import SPECIAL, Unknown
from scripts.reach_check_records import Records
from scripts.reach_check_values import (
    MISSING,
    Cached,
    ClassMethod,
    Cls,
    Dct,
    Digest,
    Func,
    Gen,
    Generic,
    Host,
    Inst,
    Lst,
    Method,
    Mod,
    Native,
    Out,
    Prim,
    Prop,
    Raised,
    Skipped,
    Static,
    Stop,
    Tup,
    class_of,
    native,
)

ASYNC_FIXTURES = "from pytest import fixture\n"
TEXTS = {
    "pytest_asyncio": ASYNC_FIXTURES,
    **reach_check_prelude.TEXTS,
    **reach_check_prelude_io.TEXTS,
    **reach_check_prelude_test.TEXTS,
}
MIXINS = TEXTS.pop("collections.abc")
ALIASES = {"json.encoder": "json", "json.decoder": "json"}
DISTRIBUTIONS = ("pytest", "mock", "pytest_asyncio")
NOTHING = Inst(native(object))
KINDS = inspect.Parameter
SIGNATURE, PARAMETER = native(inspect.Signature), native(inspect.Parameter)
EMPTY = native(inspect.Parameter.empty)


class Special:
    """Helpers of the library text and of documented standard functions."""

    # Library text.

    def modeled(self, name):
        """The module of library text for a name, or None."""
        name = ALIASES.get(name, name)
        if name in self.modules.data:
            return self.modules.data[name][1]
        if name not in TEXTS:
            return None
        if name in DISTRIBUTIONS:
            self.assume("dependency", name)
        prims = {n: Prim(n, run) if callable(run) else run for n, run in PRIMS[name].items()}
        return self.library_module(name, TEXTS[name], prims)

    def mixin(self, cls, name):
        """A method that an abstract collection class derives from the others, or MISSING."""
        if self.mixins is None:
            prims = {"Mapping": native(collections.abc.Mapping)}
            self.mixins = self.library_module("abstract collections", MIXINS, prims)
        found = self.mixins.ns.get(f"{cls.name}_{name}", MISSING)
        return ClassMethod(found) if name == "_from_iterable" and found is not MISSING else found

    def source_text(self, node):
        """The text of a postponed annotation."""
        return ast.unparse(node)

    # functools and contextlib.

    def x_update_wrapper(self, args, kwargs):
        wrapper, wrapped, assigned = args
        for name in self.collect(assigned)[0]:
            try:
                value = self.find(wrapped, name)
            except Raised as error:
                if not self.matches(error.value, AttributeError):
                    raise
                continue
            if value is not MISSING:
                self.put(wrapper, name, value)
        inner = wrapped.func if type(wrapped) is Method else wrapped
        if type(inner) in (Func, Prim, Inst) and hasattr(wrapper, "attrs"):
            for name, value in inner.attrs.items():
                if name not in ("__wrapped__", "__name__"):
                    wrapper.attrs[name] = value
        self.put(wrapper, "__wrapped__", wrapped)

    def x_cache_key(self, args, kwargs):
        """A hashable stand-in for the arguments, or None when they are undecided."""
        row, table = args
        try:
            pairs = Tup(Tup(p) for p in table.data.values())
            return Digest(self.key(Tup((row, pairs))))
        except Undecided:
            return None

    def x_defines(self, args, kwargs):
        owner = self.lookup(args[0], args[1])[1]
        return owner is not None and owner is not native(object)

    def x_annotations(self, args, kwargs):
        table = self.find(args[0], "__annotations__")
        if type(table) is not Dct:
            raise Stop("undecided annotations")
        table.data.pop("return", None)
        return table

    def x_union_members(self, args, kwargs):
        value = args[0]
        if type(value) is Generic:
            return Lst(value.args) if value.origin == "union" else Lst([value.origin])
        return Lst([value])

    def x_certain_instance(self, args, kwargs):
        """An outside object can be an instance too, but then both ways do the same."""
        return self.is_instance(args[0], args[1]) is True

    def x_throw(self, args, kwargs):
        return self.gen_throw(args[0], args[1:], {})

    def x_type_variable(self, args, kwargs):
        if not args or type(args[0]) is not str:
            raise Stop("a type variable without a plain name")
        return self.outcome("a type variable")

    def x_cached_property(self, args, kwargs):
        if len(args) != 1 or kwargs:
            raise Stop("a cached property with other operands than a function")
        return Cached(args[0])

    # Coroutines.

    def x_drive(self, args, kwargs):
        """Run an awaitable to its end."""
        if type(args[0]) is Out:
            return self.outcome(f"await {args[0].label}")
        waiting = self.wait(args[0])
        self.loops += 1
        try:
            next(waiting)
        except StopIteration as stop:
            return stop.value
        finally:
            self.loops -= 1
        raise Stop("a coroutine waits for something outside")

    def x_no_loop(self, args, kwargs):
        """Since 3.14 get_event_loop() makes no loop. Without a handler this shows the release."""
        if self.releases[0] >= 14 or self.caught(RuntimeError):
            return self.fact_release(">=", 14)
        self.releases[1] = min(self.releases[1], 13)
        return False

    def x_loop_state(self, args, kwargs):
        """Whether the current thread runs an event loop."""
        if "nest_asyncio" in self.modules.data:
            raise Stop("nest_asyncio lets loops run inside each other")
        return "running" if self.loops else "thread" if self.threaded else "plain"

    def x_in_thread(self, args, kwargs):
        """Call a function in another thread, which runs no event loop."""
        before = self.loops, self.threaded
        self.loops, self.threaded = 0, True
        try:
            return self.call(args[0], args[1:], kwargs)
        finally:
            self.loops, self.threaded = before

    def x_suspend(self, args, kwargs):
        raise Stop(f"a coroutine waits for {args[0]}")

    def x_iscoroutine(self, args, kwargs):
        value = args[0]
        if type(value) is Out:
            return self.member_answer(None, value, native(collections.abc.Coroutine))
        return type(value) is Gen and value.kind == "coroutine"

    def x_iscoroutinefunction(self, args, kwargs):
        value = args[0]
        while type(value) in (Method, Static):
            value = value.func
        if type(value) is Func:
            if value.attrs.get(" coroutine") is True:  # the call of an AsyncMock
                return True
            return value.code.coroutine and not value.code.generator
        if type(value) is Inst:
            return self.x_iscoroutinefunction([self.lookup(value.cls, "__call__")[0]], {})
        return self.lasting(value, "iscoroutinefunction") if type(value) is Out else False

    def lasting(self, value, name):
        """An undecided yes or no about what an outside value is. The answer never changes."""
        key = ("is", name)
        if key not in value.seen:
            value.seen[key] = self.outcome(f"{name}({value.label})", bool)
        return value.seen[key]

    def x_undecided(self, args, kwargs):
        kind = args[1] if len(args) > 1 else None
        return self.outcome(args[0], kind.host if type(kind) is Native else None)

    def x_forget(self, args, kwargs):
        """Outside code holds a patch and can start it. Return the objects that it changes."""
        target, name = args
        if name is not None:  # the function that finds the target knows it as an outer name
            names = target.env.vars
            target = names.get("path", names.get("target"))
        action = "use" if name is None else "put"
        if type(target) is not str:
            return Lst(list(self.changed(action, target, [name] if name else [])))
        return Lst(list(self.in_text(action, f"{target}.{name}" if name else target)))

    def x_differs(self, args, kwargs):
        raise Stop(f"{args[0]} differs between releases")

    # Names, patches and marks.

    def x_import(self, args, kwargs):
        return self.module(self.attribute_name(args[0]))

    def x_import_module(self, args, kwargs):
        name = self.attribute_name(args[0])
        if name.startswith("."):
            package = self.attribute_name(self.named_argument(args, kwargs, 1, "package"))
            level = len(name) - len(name.lstrip("."))
            parts = package.split(".")
            name = ".".join([*parts[: len(parts) - level + 1], name.lstrip(".")]).rstrip(".")
        module = self.module(name)
        self.import_expected(module, name)
        return module

    def x_resolve(self, args, kwargs):
        """The object behind a dotted path, imported as far as needed."""
        first, *rest = self.attribute_name(args[0]).split(".")
        value, path = self.module(first), first
        for name in rest:
            path = f"{path}.{name}"
            found = self.quietly(lambda v=value, n=name: self.find(v, n))
            if found is MISSING:
                self.module(path)
                found = self.get(value, name)
            value = found
        return value

    def quietly(self, action):
        """A lookup by the test framework itself reads nothing for the program."""
        live, noted = self.live, self.noted
        self.live, self.noted = False, []
        try:
            return action()
        finally:
            self.live, self.noted = live, noted

    def x_holds(self, args, kwargs):
        """Whether a replaced attribute exists. Outside objects have what a patch names."""
        value, name = args
        if type(value) is Out and value.host is not MISSING:
            return self.present(value, name)
        try:
            return self.quietly(lambda: self.find(value, name)) is not MISSING
        except Raised as error:
            if not self.matches(error.value, AttributeError):
                raise
            return False

    def x_replace_attribute(self, args, kwargs):
        """Set or delete an attribute and return the function that restores it."""
        target, name, value = args
        if name in ("__abstractmethods__", "__module__") and type(target) is Cls:
            raise Stop(f"the {name} of a class is replaced")
        if type(target) is Native:
            table, tags, name = self.patched, {}, (target, name)
        else:
            table, tags = getattr(target, "ns", None), getattr(target, "tags", {})
            if table is None:
                table = target.own if type(target) is Out else getattr(target, "attrs", None)
        if table is None:
            raise Stop("an attribute of a built-in object is patched")
        if type(target) in (Out, Native) or type(target) in (Mod, Cls) and target.library:
            self.place(target, value)
        old, tag = table.get(name, MISSING), tags.get(name)
        if value is NOTHING:
            table.pop(name, None)
            if type(target) is Out:
                table[name] = MISSING
        elif type(target) is Native:
            table[name] = value
        else:
            self.put(target, name, value)

        def restore(machine, args, kwargs):
            if old is MISSING:
                table.pop(name, None)
            else:
                table[name] = old
            if tag is not None:
                tags[name] = tag

        return Prim("restore", restore)

    def x_can_mark(self, args, kwargs):
        value = args[0]
        if type(value) is Func:
            return value.name != "<lambda>"
        return type(value) in (Cls, Static, ClassMethod, Prim, Out)

    def x_store_mark(self, args, kwargs):
        value, mark = args
        table = self.mark_table(value)
        own = table.get("pytestmark", MISSING)
        items = list(own.items) if type(own) in (Lst, Tup) else [] if own is MISSING else [own]
        table["pytestmark"] = Lst([*items, mark])

    def mark_table(self, value):
        if type(value) is Cls:
            return value.ns
        if type(value) is Out:
            return value.own
        return value.func.attrs if type(value) in (Static, ClassMethod) else value.attrs

    def x_store_skip(self, args, kwargs):
        """A skip condition of unittest, decided when its test is about to run."""
        value, condition, negated = args
        table = value.extra if type(value) is Cls else self.mark_table(value)
        table.setdefault(" skips", []).append((condition, negated))

    def x_skip_row(self, args, kwargs):
        raise Skipped

    def x_own_class(self, args, kwargs):
        """The class that each mock has for itself."""
        made = self.new_class(native(type), args, {})
        made.module, made.library = self.frame.module, True
        return made

    def x_shape_of(self, args, kwargs):
        """What a mock specification is. Nothing is asked about an outside one."""
        value = args[0]
        if value is None or type(value) is bool:
            return "true" if value else "none"
        if type(value) is Out and value.host is MISSING:
            return "outside"
        if type(value) in (Cls, Native) or (type(value) is Out and isinstance(value.host, type)):
            return "class"
        return "list" if type(value) in (Lst, Tup) else "object"

    def x_is_mock(self, args, kwargs):
        cls = class_of(args[0])
        return type(cls) is Cls and any(self.is_text_class(k, "NonCallableMock") for k in cls.mro)

    def x_behind(self, args, kwargs):
        """The mock behind a function that create_autospec made."""
        found = args[0].attrs.get("mock") if type(args[0]) is Func else None
        return found if type(found) is Inst and self.x_is_mock([found], {}) else args[0]

    def member_of(self, value, name):
        """What a mock specification holds under a name, and how many arguments are bound."""
        if type(value) is Mod or (type(value) is Inst and name in value.attrs):
            return (value.ns if type(value) is Mod else value.attrs).get(name, MISSING), 0
        cls = value if type(value) is Cls else class_of(value)
        found = self.lookup(cls, name)[0] if type(cls) is Cls else MISSING
        if type(found) is Static:
            return found.func, 0
        return (found.func if type(found) is ClassMethod else found), 1

    def x_is_async(self, args, kwargs):
        """Whether a mock specification has a coroutine function under a name."""
        found = self.x_unwrap([self.member_of(*args)[0]], {})
        return type(found) is Func and self.x_iscoroutinefunction([found], {})

    def x_signature_in(self, args, kwargs):
        """The signature of a captured method as its caller sees it, or None."""
        found, bound = self.member_of(*args)
        found = self.x_unwrap([found], {})
        return self.signature_of(found, bound) if type(found) is Func else None

    def x_names_of(self, args, kwargs):
        """The attribute names that a mock specification allows. None allows every name."""
        value = args[0]
        if type(value) in (Lst, Tup):
            return value
        if type(value) is Out or self.vague(value if type(value) is Cls else class_of(value)):
            return None
        return self.b_dir([value], {})

    # JSON.

    def x_json_value(self, args, kwargs):
        self.undisturbed("json")
        value = self.core(args[0])
        if type(value) is Out:
            self.assume("external", "json.loads")
            return self.outcome("json.loads()", None, value.weak)
        try:
            return self.host_operation(json.loads, self.lower(value))
        except Unknown:
            return self.reject("json.loads()")

    def x_json_text(self, args, kwargs):
        self.undisturbed("json")
        plain, encoder = args
        names = ("ensure_ascii", "allow_nan", "indent", "item_separator", "key_separator")
        try:
            row = [self.lower(self.get(encoder, name)) for name in names]
            data = self.lower(plain)
        except Unknown:
            self.assume("external", "json.dumps")
            return self.outcome("json.dumps()", str)
        options = {"ensure_ascii": row[0], "allow_nan": row[1], "indent": row[2]}
        return self.host_operation(lambda: json.dumps(data, separators=(row[3], row[4]), **options))

    # Regular expressions with a captured replacement.

    def x_sub(self, args, kwargs):
        names = ("pattern", "repl", "string", "count", "flags")
        row = [self.named_argument(args, kwargs, i, n, 0) for i, n in enumerate(names)]
        return self.substitute(row, "re.sub")

    def substitute(self, row, path):
        pattern, function, text, count, flags = row
        if type(function) not in (Func, Method, Inst, Prim):
            return self.outside(self.named_function(path), row, {})
        try:
            known = [self.lower(x) for x in (pattern, text, count, flags)]
        except Unknown:
            return self.outside(self.named_function(path), row, {})
        found = self.host_operation(lambda: tuple(re.finditer(known[0], known[1], known[3])))
        parts, at = [], 0
        for index, match in enumerate(found.items):
            if known[2] and index == known[2]:
                break
            hit = match.value
            parts += [known[1][at : hit.start()], self.call(function, [match], {})]
            at = hit.end()
        return self.join_text([*parts, known[1][at:]])

    def named_function(self, path):
        """The outside function that a modeled one falls back to."""
        return Out(path, None, getattr(re, path.rpartition(".")[2]), path=path)

    # inspect and typing.

    def x_signature(self, args, kwargs):
        value = args[0]
        while type(value) in (Func, Prim) and "__wrapped__" in value.attrs:
            value = value.attrs["__wrapped__"]
        skip = 0
        if type(value) is Cls:
            raw, owner, _ = self.lookup(value, "__init__")
            if type(owner) is not Cls or type(raw) is not Func:
                raise Stop("the signature of a class without __init__")
            value, skip = raw, 1
        elif type(value) is Method:
            value, skip = value.func, 1
        elif type(value) is Inst:
            value, skip = self.lookup(value.cls, "__call__")[0], 1
        if type(value) is Method:
            value = value.func
        if type(value) is Out:
            self.assume("external", "inspect.signature")
            return self.outcome("inspect.signature()", inspect.Signature)
        if type(value) is not Func:
            raise Stop("the signature of a built-in function")
        return self.signature_of(value, skip)

    def signature_of(self, fn, skip):
        a, table = fn.node.args, Dct()
        hints = self.find(fn, "__annotations__")
        plain = [*a.posonlyargs, *a.args]
        rows = [(p.arg, KINDS.POSITIONAL_ONLY) for p in a.posonlyargs]
        rows += [(p.arg, KINDS.POSITIONAL_OR_KEYWORD) for p in a.args]
        rows = rows[skip:]
        rows += [(a.vararg.arg, KINDS.VAR_POSITIONAL)] if a.vararg else []
        rows += [(p.arg, KINDS.KEYWORD_ONLY) for p in a.kwonlyargs]
        rows += [(a.kwarg.arg, KINDS.VAR_KEYWORD)] if a.kwarg else []
        names = [p.arg for p in plain][len(plain) - len(fn.defaults) :]
        defaults = {**dict(zip(names, fn.defaults, strict=True)), **fn.keywords}
        for name, kind in rows:
            data = {"name": name, "kind": Host(kind), "default": defaults.get(name, EMPTY)}
            data["annotation"] = hints.data.get(name, (None, EMPTY))[1]
            table.data[name] = (name, Inst(PARAMETER, data))
        back = hints.data.get("return", (None, EMPTY))[1]
        data = {"parameters": table, "return_annotation": back}

        def bind(machine, args, kwargs):
            """Binding reads no default value and leaves omitted parameters out."""
            bound = machine.quietly(lambda: machine.bind(fn, [None] * skip + list(args), kwargs))
            plain = [n for n, kind in rows if kind < KINDS.VAR_POSITIONAL]
            given = {*plain[: len(args)], *kwargs}
            return bound_arguments(machine, rows, bound, given)

        data["bind"] = Prim("bind", bind)
        return Inst(SIGNATURE, data)

    def x_getmembers(self, args, kwargs):
        value, rows = args[0], []
        chosen = self.named_argument(args, kwargs, 1, "predicate")
        for name in self.collect(self.b_dir([value], {}))[0]:
            found = self.quietly(lambda n=name: self.find(value, n))
            if found is not MISSING:
                if chosen is None or self.truth(self.call(chosen, [found], {})):
                    rows.append(Tup((name, found)))
        return Lst(rows)

    def x_unwrap(self, args, kwargs):
        value = args[0]
        while type(value) in (Func, Prim) and "__wrapped__" in value.attrs:
            value = value.attrs["__wrapped__"]
        return value

    def x_get_type_hints(self, args, kwargs):
        value, made = args[0], Dct()
        holders = [value]
        if type(value) is Cls:
            holders = [k for k in reversed(value.mro) if type(k) is Cls]
        for holder in holders:
            table = self.find(holder, "__annotations__")
            if type(table) is not Dct:
                raise Stop("undecided annotations")
            module = getattr(holder, "module", None)
            for name, hint in table.data.values():
                if type(hint) is str and type(module) is Mod:
                    hint = self.evaluated_hint(hint, module)
                made.data[name] = (name, native(type(None)) if hint is None else hint)
        return made

    def evaluated_hint(self, text, module):
        raise Stop(f"the postponed annotation {text}")

    def x_runtime_checkable(self, args, kwargs):
        if type(args[0]) is Cls:
            args[0].extra["checkable"] = True
        if self.caught(TypeError):
            raise Stop("a decorator that only accepts protocols")
        return args[0]

    def x_get_origin(self, args, kwargs):
        value = args[0]
        if type(value) is not Generic:
            return None
        return self.standard("typing.Union") if value.origin == "union" else value.origin

    def x_get_args(self, args, kwargs):
        value = args[0]
        if type(value) is not Generic:
            return Tup()
        return Tup(native(type(None)) if a is None else a for a in value.args)

    def x_new_type(self, args, kwargs):
        made = Prim(args[0], lambda m, a, k: a[0])
        made.attrs.update(__name__=args[0], __supertype__=args[1])
        return made

    # abc, enum, sys, os and copy.

    def x_abstractmethod(self, args, kwargs):
        value = args[0]
        holder = value.func if type(value) in (Static, ClassMethod, Cached) else value
        if type(holder) is Prop:
            holder = holder.get
        if hasattr(holder, "attrs"):
            holder.attrs["__isabstractmethod__"] = True
        return value

    def x_auto(self, args, kwargs):
        return Inst(native(enum.auto))

    def x_exit(self, args, kwargs):
        self.fail(SystemExit, *args)

    def x_exc_info(self, args, kwargs):
        if not self.handled:
            return Tup((None, None, None))
        value = self.handled[-1]
        return Tup((class_of(value), value, self.outcome("a traceback")))

    def x_accept(self, args, kwargs):
        """The library text of a constructor asks whether it takes these operands."""
        if not self.takes(args[0], args[1:], kwargs) and self.expecting and self.live:
            raise Stop(f"{args[0]} in an expected failure, with operands that are not certain")

    def x_getenv(self, args, kwargs):
        self.assume("external", "os.getenv", None, (args, kwargs))
        return self.env_get(*self.lookup_arguments(args, kwargs))

    def lookup_arguments(self, args, kwargs):
        names = enumerate(("key", "default"))
        return [self.named_argument(args, kwargs, place, name) for place, name in names]

    def env_get(self, name, default):
        """A variable keeps its value until the program sets or removes it."""
        environ = self.standard("os.environ")
        try:
            key = self.key(name)
            stored = environ.own.get(("[]", key), None)
            if stored is not None:
                return default if stored is MISSING else stored
            place = ("get", key, self.key(default))
        except (Undecided, TypeError):
            return self.outcome("os.environ.get()")
        if place not in environ.seen:
            environ.seen[place] = self.outcome(f"os.environ.get({name!r:.60})")
        return environ.seen[place]

    def environment(self):
        """os.environ remembers what the program writes."""
        environ = Out("os.environ", None, path="os.environ")

        def get(machine, args, kwargs):
            machine.assume("external", "os.environ.get", None, (args, kwargs))
            return machine.env_get(*machine.lookup_arguments(args, kwargs))

        def pop(machine, args, kwargs):
            machine.assume("external", "os.environ.pop")
            found = machine.env_get(args[0], args[1] if len(args) > 1 else None)
            machine.put_item(environ, args[0], MISSING)
            return found

        def setdefault(machine, args, kwargs):
            machine.assume("external", "os.environ.setdefault")
            found = machine.env_get(args[0], args[1])
            machine.put_item(environ, args[0], found)
            return found

        def update(machine, args, kwargs):
            table = machine.t_dict(args, kwargs)
            if table.open:
                environ.own = {n: v for n, v in environ.own.items() if type(n) is str}
                environ.seen.clear()
            for name, value in table.data.values():
                machine.put_item(environ, name, value)

        def clear(machine, args, kwargs):
            raise Stop("the environment is cleared")

        rows = dict(get=get, pop=pop, setdefault=setdefault, update=update, clear=clear)
        environ.own.update({name: Prim(name, run) for name, run in rows.items()})
        return environ


def bound_arguments(machine, rows, bound, given):
    """inspect.BoundArguments: positional arguments up to the first one that was left out."""
    table, row, named, gap = {}, [], {}, False
    for name, kind in rows:
        value = bound.get(name)
        if kind is KINDS.VAR_POSITIONAL and value.items:
            table[name] = value
            row.extend(value.items)
        elif kind is KINDS.VAR_KEYWORD and value.data:
            table[name] = value
            named.update((n, v) for n, v in value.data.values())
        elif name in given:
            table[name] = value
            if gap or kind is KINDS.KEYWORD_ONLY:
                named[name] = value
            else:
                row.append(value)
        gap = gap or name not in table
    attrs = {"arguments": machine.dictionary(table), "args": Tup(row)}
    attrs["kwargs"] = machine.dictionary(named)
    return Inst(native(inspect.BoundArguments), attrs)


def identity(machine, args, kwargs):
    return args[0]


def same_decorator(machine, args, kwargs):
    """A decorator with options that returns its function."""
    return args[0] if args and type(args[0]) is not str else Prim("decorate", identity)


def refuse_overload(machine, args, kwargs):
    machine.fail(NotImplementedError, machine.outcome("the message of an overload", str))


def kind_test(predicate, *kinds):
    """An inspect predicate over modeled kinds."""

    def test(machine, args, kwargs):
        value = args[0]
        if type(value) is Out:
            if value.host is not MISSING:
                return predicate(value.host)
            return machine.lasting(value, predicate.__name__)
        return type(value) in kinds

    return test


def generator_test(machine, args, kwargs):
    value = args[0].func if type(args[0]) is Method else args[0]
    return type(value) is Func and value.code.generator and not value.code.coroutine


def suspended_test(*kinds):
    return lambda machine, args, kwargs: type(args[0]) is Gen and args[0].kind in kinds


SPECIAL |= {
    "abc.abstractmethod": Special.x_abstractmethod,
    "abc.abstractproperty": lambda m, a, k: m.t_property([m.x_abstractmethod(a, k)], {}),
    "asyncio.iscoroutinefunction": Special.x_iscoroutinefunction,
    "copy.copy": Records.b_copy,
    "copy.deepcopy": Records.b_deepcopy,
    "dataclasses.asdict": Records.b_asdict,
    "dataclasses.astuple": Records.b_astuple,
    "dataclasses.dataclass": Records.b_dataclass,
    "dataclasses.field": Records.b_field,
    "dataclasses.fields": Records.b_fields,
    "dataclasses.is_dataclass": Records.b_is_dataclass,
    "dataclasses.replace": Records.b_replace,
    "enum.auto": Special.x_auto,
    "enum.unique": Kinds.x_unique,
    "importlib.import_module": Special.x_import_module,
    "inspect.getmembers": Special.x_getmembers,
    "inspect.isasyncgenfunction": lambda m, a, k: (
        type(a[0]) is Func and a[0].code.generator and a[0].code.coroutine
    ),
    "inspect.isawaitable": suspended_test("coroutine"),
    "inspect.isclass": kind_test(inspect.isclass, Cls, Native),
    "inspect.iscoroutine": Special.x_iscoroutine,
    "inspect.iscoroutinefunction": Special.x_iscoroutinefunction,
    "inspect.isfunction": kind_test(inspect.isfunction, Func),
    "inspect.isgenerator": suspended_test("generator"),
    "inspect.isgeneratorfunction": generator_test,
    "inspect.ismethod": kind_test(inspect.ismethod, Method),
    "inspect.ismodule": kind_test(inspect.ismodule, Mod),
    "inspect.signature": Special.x_signature,
    "inspect.unwrap": Special.x_unwrap,
    "os.getenv": Special.x_getenv,
    "re.sub": Special.x_sub,
    "sys.exc_info": Special.x_exc_info,
    "sys.exit": Special.x_exit,
    "typing.NewType": Special.x_new_type,
    "typing.ParamSpec": Special.x_type_variable,
    "typing.TypeVar": Special.x_type_variable,
    "typing.cast": lambda m, a, k: m.named_argument(a, k, 1, "val"),
    "typing.final": identity,
    "typing.get_args": Special.x_get_args,
    "typing.get_origin": Special.x_get_origin,
    "typing.get_type_hints": Special.x_get_type_hints,
    "typing.no_type_check": identity,
    "typing.overload": lambda m, a, k: Prim("overload", refuse_overload),
    "typing.override": identity,
    "typing.runtime_checkable": Special.x_runtime_checkable,
}
_BLOCKS = {
    "_differs": Special.x_differs,
    "_expect": lambda m, a, k: m.expect_failure(*a),
    "_heard": lambda m, a, k: m.heard(*a),
    "_listen": lambda m, a, k: m.listen(),
    "_since": lambda m, a, k: m.needs_release(*a),
    "_unlisten": lambda m, a, k: m.listening.pop() and None,
}
_FRAMEWORK = {
    **_BLOCKS,
    "_MISSING": NOTHING,
    "_holds": Special.x_holds,
    "_replace_attribute": Special.x_replace_attribute,
    "_resolve": Special.x_resolve,
    "_undecided": Special.x_undecided,
}
_MOCK = {
    **_FRAMEWORK,
    "_behind": Special.x_behind,
    "_defines": Special.x_defines,
    "_forget": Special.x_forget,
    "_is_async": Special.x_is_async,
    "_is_mock": Special.x_is_mock,
    "_names_of": Special.x_names_of,
    "_own_class": Special.x_own_class,
    "_shape_of": Special.x_shape_of,
    "_signature_in": Special.x_signature_in,
}
PRIMS = {
    **{name: {} for name in TEXTS},
    "functools": {
        "_annotations": Special.x_annotations,
        "_cache_key": Special.x_cache_key,
        "_certain_instance": Special.x_certain_instance,
        "_defines": Special.x_defines,
        "_differs": Special.x_differs,
        "_union_members": Special.x_union_members,
        "_update_wrapper": Special.x_update_wrapper,
        "cached_property": Special.x_cached_property,
    },
    "contextlib": {"_throw": Special.x_throw},
    "collections": {"namedtuple": Kinds.b_namedtuple},
    "ast": {
        "AST": native(ast.AST),
        "Constant": native(ast.Constant),
        "Expr": native(ast.Expr),
        "_cleandoc": lambda m, a, k: inspect.cleandoc(a[0]),
    },
    "json": {"_json_text": Special.x_json_text, "_json_value": Special.x_json_value},
    "asyncio": {
        "CancelledError": native(asyncio.CancelledError),
        "InvalidStateError": native(asyncio.InvalidStateError),
        "QueueEmpty": native(asyncio.QueueEmpty),
        "QueueFull": native(asyncio.QueueFull),
        "_drive": Special.x_drive,
        "_in_thread": Special.x_in_thread,
        "_state": Special.x_loop_state,
        "_no_loop": Special.x_no_loop,
        "_suspend": Special.x_suspend,
        "_undecided": Special.x_undecided,
        "iscoroutine": Special.x_iscoroutine,
    },
    "io": {"_accept": Special.x_accept},
    "pytest": {
        **_FRAMEWORK,
        "_abs": lambda m, a, k: m.b_abs(a, k),
        "_add_finalizer": lambda m, a, k: m.add_finalizer(*a),
        "_can_mark": Special.x_can_mark,
        "_fixture_value": lambda m, a, k: m.requested(m.attribute_name(a[0])),
        "_import": Special.x_import,
        "_skip_row": Special.x_skip_row,
        "_store_mark": Special.x_store_mark,
    },
    "unittest": {
        **_BLOCKS,
        "_drive": Special.x_drive,
        "_skip_row": Special.x_skip_row,
        "_store_skip": Special.x_store_skip,
        "_undecided": Special.x_undecided,
    },
    "unittest.mock": _MOCK,
    "mock": _MOCK,
}

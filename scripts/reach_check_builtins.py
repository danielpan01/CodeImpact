"""Built-in functions and the constructors of built-in types."""

import collections
import enum
import functools
import types

from scripts.reach_check_arity import refuses
from scripts.reach_check_outer import Unknown
from scripts.reach_check_values import (
    END,
    MISSING,
    PLAIN,
    Buf,
    ClassMethod,
    Cls,
    Dct,
    Digest,
    Gen,
    Host,
    Inst,
    Iter,
    Lst,
    Method,
    Mod,
    Native,
    Out,
    Prim,
    Prop,
    Raised,
    Slc,
    Space,
    St,
    Static,
    Stop,
    Super,
    Tup,
    View,
    class_of,
    native,
)


class Builtins:
    """Functions are named b_, constructors t_. Both take a list and a dict of arguments."""

    # Helpers.

    def collect(self, value):
        """The items of an iterable and whether their number is undecided."""
        if type(value) in (Lst, Dct, St) and value.open:
            return [], True
        before = self.unbounded
        source = self.iterator(value)
        if type(source) is Out:
            self.assume("opaque", "iteration")
            return [], True
        items = list(self.drain(source))
        return items, self.unbounded != before

    def host_function(self, function, name, args, kwargs, kind=None):
        """A pure built-in function over scalars."""
        row = [self.core(a) for a in args]
        if any(type(a) is Out for a in row):
            return self.opaque("call", *row, kind=kind)
        try:
            row = [self.lower(a) for a in row]
            named = {k: self.lower(v) for k, v in kwargs.items()}
        except Unknown:
            shown = class_of(row[0]).name if row else "nothing"
            self.reject(f"{name}() of {shown}")
        return self.host_operation(functools.partial(function, **named), *row)

    def dunder(self, value, name, args=()):
        """The result of a user-defined method, or MISSING."""
        custom = self.special(value, name)
        if custom is MISSING or custom is None:
            return MISSING
        return self.call(custom, list(args), {})

    def named_argument(self, args, kwargs, index, name, default=None):
        if index < len(args):
            return args[index]
        return kwargs.get(name, default)

    # Functions.

    def b_abs(self, args, kwargs):
        found = self.dunder(args[0], "__abs__")
        if found is not MISSING:
            return found
        kind = args[0].type.host if type(args[0]) is Out and args[0].type else None
        return self.host_function(abs, "abs", args, kwargs, kind if kind in (int, float) else None)

    def b_all(self, args, kwargs):
        return self.quantify(args[0], False)

    def b_any(self, args, kwargs):
        return self.quantify(args[0], True)

    def quantify(self, value, wanted):
        source = self.iterator(value)
        if type(source) is Out or (type(value) in (Lst, St, Dct) and value.open):
            self.assume("opaque", "iteration")
            return self.outcome("any() or all() of undecided items", bool)
        for item in self.drain(source):
            if self.truth(item) == wanted:
                return wanted
        return not wanted

    def b_ascii(self, args, kwargs):
        shown = self.show(args[0])
        return shown if type(shown) is Out else ascii(shown)[1:-1]

    def b_bin(self, args, kwargs):
        return self.host_function(bin, "bin", args, kwargs, str)

    def b_hex(self, args, kwargs):
        return self.host_function(hex, "hex", args, kwargs, str)

    def b_oct(self, args, kwargs):
        return self.host_function(oct, "oct", args, kwargs, str)

    def b_chr(self, args, kwargs):
        return self.host_function(chr, "chr", args, kwargs, str)

    def b_ord(self, args, kwargs):
        return self.host_function(ord, "ord", args, kwargs, int)

    def b_callable(self, args, kwargs):
        found = self.is_callable(args[0])
        if found is None:
            value = args[0]
            if self.frame_is_library() and value.path is not None:
                self.assume("external", value.path)  # the library call returns normally
                return True
            if "callable" not in value.seen:
                value.seen["callable"] = self.outcome(f"callable({value.label})", bool)
            return value.seen["callable"]
        return found

    def b_delattr(self, args, kwargs):
        self.writes.append((args[0], self.attribute_name(args[1])))
        self.drop(args[0], self.attribute_name(args[1]))

    def attribute_name(self, value):
        value = self.core(value)
        if type(value) is Out:
            raise Stop(f"an undecided attribute name from {value.label}")
        if type(value) is not str:
            self.fail(TypeError, "attribute name must be string")
        return value

    def b_dir(self, args, kwargs):
        if not args:
            return Lst(sorted(self.captured().env.vars))
        value, names = args[0], set()
        if type(value) is Out:
            self.assume("opaque", "attribute")
            return self.outcome(f"dir({value.label})", list)
        if type(value) is Mod:
            names.update(n for n in value.ns if " " not in n)
        else:
            if type(value) is Inst:
                names.update(value.attrs)
            start = value if type(value) in (Cls, Native) else class_of(value)
            for cls in self.mro(start):
                names.update(cls.ns if type(cls) is Cls else dir(getattr(cls, "host", object)))
        return Lst(sorted(names))

    def b_divmod(self, args, kwargs):
        if any(type(a) is Inst for a in args):
            return Tup((self.binary("//", *args), self.binary("%", *args)))
        return self.host_function(divmod, "divmod", args, kwargs, tuple)

    def b_eval(self, args, kwargs):
        raise Stop("eval of a text")

    def b_exec(self, args, kwargs):
        raise Stop("exec of a text")

    def b_compile(self, args, kwargs):
        raise Stop("compile of a text")

    def b_format(self, args, kwargs):
        return self.format_value(args[0], args[1] if len(args) > 1 else "")

    def b_getattr(self, args, kwargs):
        value, name = args[0], self.attribute_name(args[1])
        if len(args) < 3:
            return self.get(value, name)
        if self.unlisted(value, name) and not self.b_hasattr(args[:2], {}):
            return args[2]
        if type(value) is Out and value.host is MISSING and name not in value.own:
            if not self.present(value, name):
                return args[2]
        try:
            found = self.find(value, name)
        except Raised as error:
            if not self.matches(error.value, AttributeError):
                raise
            return args[2]
        return args[2] if found is MISSING else found

    def b_hasattr(self, args, kwargs):
        value = args[0]
        if type(value) is Out and value.path is None and not self.frame_is_library():
            self.assume("opaque", "attribute")
        self.guards.append([native(AttributeError)])
        try:
            return self.present(value, self.attribute_name(args[1]))
        finally:
            self.guards.pop()

    def b_setattr(self, args, kwargs):
        name = self.attribute_name(args[1])
        self.writes.append((args[0], name))
        self.put(args[0], name, args[2])

    def b_globals(self, args, kwargs):
        module = self.captured().module
        return Space(module.ns, module)

    def b_locals(self, args, kwargs):
        frame = self.captured()
        if frame.code.kind == "module":
            return Space(frame.module.ns, frame.module)
        if frame.code.kind == "class":
            return Space(frame.env.vars)
        return self.dictionary(dict(frame.env.vars))

    def b_vars(self, args, kwargs):
        if not args:
            return self.b_locals(args, kwargs)
        value = args[0]
        if type(value) is Out:
            return self.opaque("attribute", value)
        found = self.find(value, "__dict__")
        if found is MISSING:
            self.fail(TypeError, "vars() argument must have __dict__ attribute")
        return found

    def b_hash(self, args, kwargs):
        value = args[0]
        found = self.dunder(value, "__hash__")
        if found is not MISSING:
            return self.returned("__hash__", found, int, bool, Digest)
        if type(value) in (int, bool, float, type(None)):
            return hash(value) if value is not None else Digest(None)
        if type(value) is Out and value.host is MISSING:
            if "hash" not in value.seen:
                value.seen["hash"] = self.opaque("call", value, kind=int)
            return value.seen["hash"]
        return Digest(self.key(value))

    def b_id(self, args, kwargs):
        self.kept.append(args[0])
        return Digest(("id", id(args[0])))

    def b_input(self, args, kwargs):
        self.assume("external", "input")
        return self.outcome("input()", str)

    def b_open(self, args, kwargs):
        self.assume("external", "open")
        return self.keeping(self.outcome("open()"), "builtins.open")

    def b_help(self, args, kwargs):
        self.assume("external", "help")

    b_breakpoint = b_help

    def b_isinstance(self, args, kwargs):
        value, cls = args
        answer = self.is_instance(value, cls)
        self.class_test(answer, cls)
        return self.member_answer(answer, value, cls)

    def class_test(self, answer, cls):
        """A test against an undecided class. Against a known one it needs no assumption.

        That a named outside class is a different one is part of `external`.
        """
        rows = [c for c in (cls.items if type(cls) is Tup else (cls,)) if type(c) is Out]
        if any(answer is None or c.path is None for c in rows):
            self.assume("opaque", "class test")

    def b_issubclass(self, args, kwargs):
        value, cls = args
        if type(value) not in (Cls, Native, Out):
            self.fail(TypeError, "issubclass() arg 1 must be a class")
        if type(cls) is Cls and cls.meta is not None:
            custom = self.special(cls, "__subclasscheck__")
            if custom is not MISSING and type(custom) is not Out:
                return self.truth(self.call(custom, [value], {}))
        kind = value if type(value) is not Out or value.path else None
        answer = self.is_subclass(kind, cls)
        self.class_test(answer, value if kind is None else cls)  # an instance is no class
        return self.member_answer(answer, value, cls)

    def member_answer(self, answer, value, cls):
        if answer is not None:
            return answer
        if type(value) is not Out:
            return self.outcome("an undecided class test", bool)
        rows = cls.items if type(cls) is Tup else (cls,)
        key = ("isinstance", *map(id, rows))
        if key not in value.seen:
            self.kept.append(cls)
            value.seen[key] = self.outcome(f"isinstance({value.label})", bool)
        return value.seen[key]

    def b_iter(self, args, kwargs):
        if len(args) == 1:
            found = self.iterator(args[0])
            if type(found) is Out:
                self.assume("opaque", "iteration")
            return found

        def until(function, last):
            while True:
                value = self.call(function, [], {})
                if self.truth(self.same(value, last)):
                    return
                yield value

        return Iter(until(*args), "iterator", tuple(args))

    def b_next(self, args, kwargs):
        source = args[0]
        if type(source) is Out:
            self.touch(source)
            return self.opaque("iteration", source)
        value = self.advance(source)
        if value is not END:
            return value
        if len(args) > 1:
            return args[1]
        result = source.result if type(source) is Gen else None
        return self.fail(StopIteration, *(() if result is None else (result,)))

    def b_len(self, args, kwargs):
        if len(args) != 1:
            self.reject("the arguments of len()")
        found = self.size(args[0])
        if type(found) is int and found < 0:
            self.fail(ValueError, "__len__() should return >= 0")
        return found

    def b_max(self, args, kwargs):
        return self.extreme("max", ">", args, kwargs)

    def b_min(self, args, kwargs):
        return self.extreme("min", "<", args, kwargs)

    def extreme(self, name, sign, args, kwargs):
        if len(args) > 1 and "default" in kwargs:
            self.reject(f"a default for {name}() with several arguments")
        items, loose = (args, False) if len(args) > 1 else self.collect(args[0])
        key = kwargs.get("key")
        if loose:
            return self.opaque("call")
        if not items:
            if "default" in kwargs:
                return kwargs["default"]
            self.fail(ValueError, f"{name}() iterable argument is empty")
        best = weight = MISSING
        for item in items:
            rank = item if key is None else self.call(key, [item], {})
            if best is MISSING:
                best, weight = item, rank
                continue
            answer = self.rich(sign, rank, weight)
            if type(answer) is Out:
                kinds = {class_of(x) for x in items}
                kind = kinds.pop() if len(kinds) == 1 else None
                return self.opaque("comparison", kind=kind)
            if self.truth(answer):
                best, weight = item, rank
        return best

    def b_pow(self, args, kwargs):
        if len(args) == 2 and not kwargs:
            return self.binary("**", *args)
        return self.host_function(pow, "pow", args, kwargs, int)

    def b_print(self, args, kwargs):
        for name in ("sep", "end"):
            if type(self.core(kwargs.get(name))) not in (str, type(None), Out):
                self.reject(f"{name} of print()")
        parts = [self.text(a) for a in args]
        target = kwargs.get("file")
        if target is None:
            return None
        sep = " " if kwargs.get("sep") is None else kwargs["sep"]
        end = "\n" if kwargs.get("end") is None else kwargs["end"]
        row = [p for part in parts for p in (sep, part)][1:]
        if type(target) is Out:
            self.touch(target)
            self.assume("opaque", "method", "print", ((), {"file": target}))
        else:
            self.call(self.get(target, "write"), [self.join_text([*row, end])], {})
        return None

    def b_repr(self, args, kwargs):
        return self.show(args[0])

    def b_round(self, args, kwargs):
        found = self.dunder(args[0], "__round__", args[1:])
        if found is not MISSING:
            return found
        whole = len(args) < 2 and not kwargs
        return self.host_function(round, "round", args, kwargs, int if whole else float)

    def b_sorted(self, args, kwargs):
        items, loose = self.collect(args[0])
        if loose:
            return Lst([], True)
        return self.arranged(items, kwargs)

    def arranged(self, items, kwargs):
        """A stable sort that uses the modeled `<`."""
        key = kwargs.get("key")
        rows = [(x if key is None else self.call(key, [x], {}), x) for x in items]
        unknown = []

        def order(a, b):
            for x, y, answer in ((a, b, -1), (b, a, 1)):
                less = self.rich("<", x[0], y[0])
                if type(less) is Out:
                    unknown.append(less)
                    return 0
                if self.truth(less):
                    return answer
            return 0

        reverse = self.truth(kwargs.get("reverse", False))
        rows = sorted(rows, key=functools.cmp_to_key(order), reverse=reverse)
        if unknown:
            self.assume("opaque", "comparison")
            return Lst([], True)
        return Lst(x for _, x in rows)

    def b_sum(self, args, kwargs):
        items, loose = self.collect(args[0])
        total = self.named_argument(args, kwargs, 1, "start", 0)
        if type(total) is str:
            self.fail(TypeError, "sum() can't sum strings [use ''.join(seq) instead]")
        if loose:
            return self.opaque("arithmetic")
        for item in items:
            total = self.binary("+", total, item)
        return total

    def b___import__(self, args, kwargs):
        name = self.attribute_name(args[0])
        self.import_expected(self.module(name), name)
        return self.module(name.partition(".")[0])

    def b___build_class__(self, args, kwargs):
        raise Stop("__build_class__ is called")

    # Constructors.

    def build(self, cls, args, kwargs):
        """A call of a native class."""
        if refuses(cls.host, None, args, kwargs):
            self.reject(f"{cls.name}()")
        maker = MAKERS.get(cls.host)
        if maker is not None:
            return maker(self, args, kwargs)
        if cls.module == "enum" and issubclass(cls.host, enum.Enum):
            return self.functional_enum(cls, args, kwargs)
        if issubclass(cls.host, BaseException):
            return self.new_error(cls, args, kwargs)
        return self.build_library(cls, args, kwargs)

    def new_error(self, cls, args, kwargs):
        value = self.exception(cls.host, *args)
        for name, item in kwargs.items():
            value.attrs[name] = item
        return value

    def t_object(self, args, kwargs):
        if args or kwargs:
            self.fail(TypeError, "object() takes no arguments")
        return Inst(native(object))

    def t_str(self, args, kwargs):
        if not args and not kwargs:
            return ""
        value = self.named_argument(args, kwargs, 0, "object", "")
        if len(args) > 1 or "encoding" in kwargs or "errors" in kwargs:
            core = self.core(value)
            if type(core) not in (bytes, Buf, Host, Out):
                shown = class_of(value).name
                self.fail(TypeError, f"decoding to str: need a bytes-like object, {shown} found")
            rest = {k: v for k, v in kwargs.items() if k != "object"}
            return self.native_call(native(bytes), "decode", value, args[1:], rest)
        return self.text(value)

    def t_bytes(self, args, kwargs):
        if not args:
            return b""
        value = self.core(args[0])
        found = self.dunder(value, "__bytes__")
        if found is not MISSING:
            return found
        if type(value) is Out:
            return self.opaque("call", value, kind=bytes)
        if type(value) in (Lst, Tup, Iter, Gen, St):
            items, loose = self.collect(value)
            if loose or any(type(x) is Out for x in items):
                return self.opaque("call", kind=bytes)
            return self.host_operation(bytes, items)
        if type(value) is int and value > 200_000:
            raise Stop("a bytes object is too large")
        return self.host_function(bytes, "bytes", [value, *args[1:]], kwargs, bytes)

    def t_bytearray(self, args, kwargs):
        value = self.t_bytes(args, kwargs)
        return value if type(value) is Out else Buf(value)

    def t_int(self, args, kwargs):
        if not args:
            return 0
        value = args[0]
        for name in ("__int__", "__index__"):
            found = self.dunder(value, name)
            if found is not MISSING:
                found = self.returned(name, found, int, bool)
                return int(found) if type(found) is bool else found
        if self.dunder(value, "__trunc__") is not MISSING:
            raise Stop("int() with a __trunc__ method differs between releases")
        if type(value) is Inst and value.payload is None and not self.vague(value.cls):
            self.reject("int()")
        return self.host_function(int, "int", args, kwargs, int)

    def t_float(self, args, kwargs):
        if not args:
            return 0.0
        for name, kind in (("__float__", float), ("__index__", int)):
            found = self.dunder(args[0], name)
            if found is not MISSING:
                found = self.returned(name, found, kind)
                return found if type(found) is Out else float(found)
        return self.host_function(float, "float", args, kwargs, float)

    def t_complex(self, args, kwargs):
        return self.host_function(complex, "complex", args, kwargs, complex)

    def t_bool(self, args, kwargs):
        if not args:
            return False
        value = args[0]
        if type(value) is Out and value.truth is None and not self.certain(value):
            return self.outcome(f"bool({value.label})", bool, value.weak, ("same", value))
        return self.truth(value)

    def t_list(self, args, kwargs):
        if not args:
            return Lst()
        items, loose = self.collect(args[0])
        return Lst([] if loose else items, loose)

    def t_tuple(self, args, kwargs):
        if not args:
            return Tup()
        if type(args[0]) is Tup:
            return args[0]
        items, loose = self.collect(args[0])
        return self.outcome("tuple()", tuple) if loose else Tup(items)

    def t_set(self, args, kwargs, frozen=False):
        group = St(frozen)
        if args:
            source = self.group(args[0])
            if source is not None and type(args[0]) is not Out:
                group.data, group.open = dict(source.data), source.open
                return group
            items, group.open = self.collect(args[0])
            for item in items:
                self.include(group, item)
        return group

    def t_frozenset(self, args, kwargs):
        return self.t_set(args, kwargs, True)

    def t_dict(self, args, kwargs):
        table = Dct()
        self.fill(table, args, kwargs)
        return table

    def fill(self, table, args, kwargs):
        """dict.update"""
        if args:
            self.update_table(table, args[0])
        for name, value in kwargs.items():
            self.store(table, name, value)

    def update_table(self, table, value):
        source = self.table(value)
        if source is not None:
            self.merge(table, source)
            return
        if type(value) is Out:
            self.assume("opaque", "iteration")
            widened = Dct()
            widened.open = True
            self.merge(table, widened)
            return
        if type(value) is Inst and self.find(value, "keys") is not MISSING:
            for name in self.rows(self.call(self.get(value, "keys"), [], {})):
                self.store(table, name, self.item(value, name))
            return
        items, loose = self.collect(value)
        table.open = table.open or loose
        for item in items:
            pair, vague = self.collect(item)
            if vague:
                table.open = True
            elif len(pair) != 2:
                text = f"dictionary update sequence element has length {len(pair)}; 2 is required"
                self.fail(ValueError, self.outcome(text, str))
            else:
                self.store(table, *pair)

    def t_ordered(self, args, kwargs):
        return Inst(native(collections.OrderedDict), payload=self.t_dict(args, kwargs))

    def t_defaultdict(self, args, kwargs):
        factory = args[0] if args else None
        if factory is not None and self.is_callable(factory) is False:
            self.fail(TypeError, "first argument must be callable or None")
        value = Inst(native(collections.defaultdict), {"default_factory": factory})
        value.payload = self.t_dict(args[1:], kwargs)
        return value

    def t_type(self, args, kwargs):
        if len(args) == 1:
            kind = class_of(args[0])
            return self.outcome(f"type({args[0].label})") if kind is None else kind
        if len(args) == 3 and type(args[1]) is Tup:
            self.undecided_bases(args[1].items)
        return self.new_class(None, args, kwargs)

    def t_range(self, args, kwargs):
        return self.host_function(range, "range", args, kwargs)

    def t_slice(self, args, kwargs):
        return Slc(None, args[0], None) if len(args) == 1 else Slc(*args)

    def t_enumerate(self, args, kwargs):
        start = self.named_argument(args, kwargs, 1, "start", 0)
        source = self.iterator(args[0])
        if type(source) is Out:
            self.assume("opaque", "iteration")
            return self.outcome("enumerate()")

        def numbered():
            index = start
            for item in self.drain(source):
                yield Tup((index, item))
                index = self.binary("+", index, 1)

        return Iter(numbered(), "enumerate", (source,))

    def t_zip(self, args, kwargs):
        sources = [self.iterator(a) for a in args]
        if "strict" in kwargs:
            error = TypeError if self.caught(TypeError) else ValueError
            if not self.since("zip(strict=)", error):
                self.fail(TypeError, "zip() takes no keyword arguments")
        if any(type(s) is Out for s in sources):
            self.assume("opaque", "iteration")
            return self.outcome("zip()")
        strict = self.truth(kwargs.get("strict", False))

        def joined():
            while sources:
                row = []
                for index, source in enumerate(sources):
                    item = self.advance(source)
                    if item is END:
                        ends = [self.advance(s) is END for s in sources[index + 1 :]]
                        if strict and (index or not all(ends)):
                            self.fail(ValueError, self.outcome("zip() arguments differ", str))
                        return
                    row.append(item)
                yield Tup(row)

        return Iter(joined(), "zip", tuple(sources))

    def t_map(self, args, kwargs):
        function, sources = args[0], [self.iterator(a) for a in args[1:]]
        if any(type(s) is Out for s in sources):
            self.assume("opaque", "iteration")
            if self.choose(2, "an item of map()") == 0:
                self.call(function, [self.outcome("an item") for _ in sources], {})
            return self.outcome("map()")

        def applied():
            while True:
                row = []
                for source in sources:
                    item = self.advance(source)
                    if item is END:
                        return
                    row.append(item)
                yield self.call(function, row, {})

        return Iter(applied(), "map", (function, *sources))

    def t_filter(self, args, kwargs):
        function, source = args[0], self.iterator(args[1])
        if type(source) is Out:
            self.assume("opaque", "iteration")
            if function is not None and self.choose(2, "an item of filter()") == 0:
                self.truth(self.call(function, [self.outcome("an item")], {}))
            return self.outcome("filter()")

        def kept():
            for item in self.drain(source):
                if self.truth(item if function is None else self.call(function, [item], {})):
                    yield item

        return Iter(kept(), "filter", (function, source))

    def t_reversed(self, args, kwargs):
        value = args[0]
        if type(value) is Cls and "enum" in value.extra:
            return Iter(iter(list(self.rows(value))[::-1]), "reversed")
        found = self.dunder(value, "__reversed__")
        if found is not MISSING:
            return found
        core = self.core(value)
        if type(core) is Out:
            self.assume("opaque", "iteration")
            return self.outcome("reversed()")
        if type(core) in (Lst, Tup, Dct, View, str, bytes, range):
            items, loose = self.collect(core)
            if loose:
                return self.outcome("reversed()")
            return Iter(iter(items[::-1]), "reversed", (core,))
        if type(core) is Inst and self.special(core, "__getitem__") is not MISSING:
            size = self.size(core)
            if type(size) is not int:
                return self.outcome("reversed()")
            rows = (self.item(core, i) for i in reversed(range(size)))
            return Iter(rows, "reversed", (core,))
        return self.fail(TypeError, f"'{class_of(value).name}' object is not reversible")

    def t_property(self, args, kwargs):
        names = ("fget", "fset", "fdel")
        value = Prop(*(self.named_argument(args, kwargs, i, n) for i, n in enumerate(names)))
        if "doc" in kwargs:
            value.attrs["__doc__"] = kwargs["doc"]
        return value

    def t_staticmethod(self, args, kwargs):
        return Static(args[0])

    def t_classmethod(self, args, kwargs):
        return ClassMethod(args[0])

    def t_super(self, args, kwargs):
        if len(args) != 2:
            return self.outcome("super()") if args else self.zero_super(self.frame)
        start, target = args
        cls = target if type(target) is Cls else class_of(target)
        if type(start) is Cls and type(cls) in (Cls, Native) and start not in self.mro(cls):
            self.fail(TypeError, "super(type, obj): obj must be an instance or subtype of type")
        return Super(start, target)

    def t_none(self, args, kwargs):
        return None

    def t_method(self, args, kwargs):
        return Method(args[0], args[1])

    def t_module(self, args, kwargs):
        module = Mod(self.attribute_name(args[0]), None, None)
        module.ns.update(__name__=module.name, __doc__=args[1] if len(args) > 1 else None)
        module.ready = True
        return module

    def t_simple(self, args, kwargs):
        value = Inst(native(types.SimpleNamespace), dict(kwargs))
        if args:
            self.needs_release(13, "a positional operand of SimpleNamespace")
            table = self.table(args[0]) if len(args) == 1 else None
            if table is None or table.open:
                raise Stop("the operands of SimpleNamespace are undecided")
            for name, (_, item) in table.data.items():
                value.attrs.setdefault(name, item)
        return value

    def t_proxy(self, args, kwargs):
        table = self.table(args[0])
        if table is None:
            return self.outcome("a mapping proxy")
        return Inst(native(types.MappingProxyType), payload=table)


MAKERS = {
    object: Builtins.t_object,
    str: Builtins.t_str,
    bytes: Builtins.t_bytes,
    bytearray: Builtins.t_bytearray,
    int: Builtins.t_int,
    float: Builtins.t_float,
    complex: Builtins.t_complex,
    bool: Builtins.t_bool,
    list: Builtins.t_list,
    tuple: Builtins.t_tuple,
    set: Builtins.t_set,
    frozenset: Builtins.t_frozenset,
    dict: Builtins.t_dict,
    collections.OrderedDict: Builtins.t_ordered,
    collections.defaultdict: Builtins.t_defaultdict,
    type: Builtins.t_type,
    range: Builtins.t_range,
    slice: Builtins.t_slice,
    enumerate: Builtins.t_enumerate,
    zip: Builtins.t_zip,
    map: Builtins.t_map,
    filter: Builtins.t_filter,
    reversed: Builtins.t_reversed,
    property: Builtins.t_property,
    staticmethod: Builtins.t_staticmethod,
    classmethod: Builtins.t_classmethod,
    super: Builtins.t_super,
    type(None): Builtins.t_none,
    types.MethodType: Builtins.t_method,
    types.ModuleType: Builtins.t_module,
    types.SimpleNamespace: Builtins.t_simple,
    types.MappingProxyType: Builtins.t_proxy,
}


def checked(name, run):
    def call(machine, args, kwargs):
        if refuses(None, name, args, kwargs):
            machine.reject(f"{name}()")
        return run(machine, args, kwargs)

    return call


def builtin_names():
    """The namespace of the builtins module."""
    names = {
        name[2:]: Prim(name[2:], checked(name[2:], function))
        for name, function in vars(Builtins).items()
        if name.startswith("b_")
    }
    host = __builtins__ if isinstance(__builtins__, dict) else vars(__builtins__)
    for name, value in host.items():
        if isinstance(value, type):
            names[name] = native(value)
        elif type(value) in PLAIN and not name.startswith("__"):
            names[name] = value
    names.update({"__debug__": True, "__name__": "builtins"})
    return names

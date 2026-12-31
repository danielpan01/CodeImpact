"""Subscripts, iteration and sizes of modeled values."""

import operator

from scripts.reach_check_arity import PARAMETERS
from scripts.reach_check_limits import LIMITS
from scripts.reach_check_ops import SEQUENCES, Undecided
from scripts.reach_check_outer import SINCE
from scripts.reach_check_values import (
    END,
    MISSING,
    PLAIN,
    Buf,
    Cls,
    Dct,
    Gen,
    Generic,
    Host,
    Inst,
    Iter,
    Lst,
    Mod,
    Native,
    Out,
    Raised,
    Slc,
    Space,
    St,
    Stop,
    Tup,
    View,
    class_of,
    own,
)

NUMBERS = (bool, int, float, complex)


# How many types some special forms of typing take.
FORMS = dict.fromkeys(("Optional", "ClassVar", "Final", "Required", "NotRequired", "TypeGuard"), 1)


class Items:
    """What subscripts, loops and len() do."""

    # Subscripts.

    def item(self, holder, index):
        kind = type(holder)
        if kind is Inst:
            custom = self.special(holder, "__getitem__")
            if custom is not MISSING:
                return self.call(custom, [index], {})
            if holder.payload is not None:
                if type(holder.payload) is Dct:
                    return self.dict_item(holder.payload, index, holder)
                return self.item(holder.payload, index)
            if self.vague(holder.cls):
                return self.opaque("subscript")
        elif kind in (Lst, Tup):
            return self.row_item(holder, index)
        elif kind in (Dct, Space):
            return self.dict_item(self.table(holder), index, None)
        elif kind in SEQUENCES or kind is Buf:
            return self.text_item(holder, index)
        elif kind is Out:
            return self.undecided_item(holder, index)
        elif kind is Host:
            raw = index.value if type(index) is Host else index
            if type(raw) in PLAIN:
                return self.host_operation(operator.getitem, holder.value, raw)
        elif kind in (Cls, Native, Generic):
            return self.class_item(holder, index)
        shown = class_of(holder)
        return self.fail(TypeError, f"'{shown.name}' object is not subscriptable")

    def undecided_item(self, holder, index):
        if holder.path == "sys.version_info":
            return self.version_item(index)
        if holder.label.startswith(("typing.", "typing_extensions.")):
            args = index.items if type(index) is Tup else (index,)
            form = holder.label.rpartition(".")[2]
            if not args and form == "Union" or len(args) != FORMS.get(form, len(args)):
                raise Stop(f"{holder.label} does not take these types")
            if holder.label in ("typing.Union", "typing.Optional"):
                more = (None,) if holder.label == "typing.Optional" else ()
                return Generic("union", (*args, *more))
            return Generic(holder, args)
        if type(holder.type) is Native and holder.type.host in (int, float, bool, type(None)):
            self.fail(TypeError, f"'{holder.type.name}' object is not subscriptable")
        try:
            key = ("[]", self.key(index))
        except (Undecided, Raised):
            return self.opaque("subscript", holder)  # its own __getitem__ can accept any index
        if key in holder.own:
            if holder.own[key] is MISSING:
                self.fail(KeyError, index)
            return holder.own[key]
        if key not in holder.seen:
            kind = holder.type.host if type(holder.type) is Native else None
            kind = kind if kind in (str,) or type(index) is Slc else None
            self.handed = self.handed or own(index)
            holder.seen[key] = self.opaque("item", holder, kind=kind)
        return holder.seen[key]

    def dict_item(self, table, index, holder):
        found = self.entry(table, index)
        if found is MISSING:
            return self.opaque("subscript")
        if found is not None:
            return found[1]
        if holder is not None:
            custom = self.special(holder, "__missing__")
            if custom is not MISSING:
                return self.call(custom, [index], {})
            factory = holder.attrs.get("default_factory")
            if factory is not None:
                value = self.call(factory, [], {})
                self.store(table, index, value)
                return value
        return self.fail(KeyError, index)

    def position(self, value):
        """What stands for a position: the native value or the answer of __index__."""
        if type(value) is Inst and value.payload is None:
            custom = self.special(value, "__index__")
            if custom is not MISSING:
                value = self.call(custom, [], {})
                if type(value) not in (int, bool, Out):
                    self.reject("a result of __index__ that is no integer")
        return self.core(value)

    def slice_of(self, index):
        """A host slice, or None when a bound is undecided."""
        parts = []
        for part in (index.lower, index.upper, index.step):
            part = self.position(part)
            if type(part) is Out:
                self.assume("opaque", "subscript")
                return None
            if type(part) not in (int, bool, type(None)):
                self.fail(TypeError, "slice indices must be integers or None or have __index__")
            parts.append(part)
        if parts[2] == 0:
            self.fail(ValueError, "slice step cannot be zero")
        return slice(*parts)

    def row_item(self, row, index):
        index = self.position(index)
        name = "list" if type(row) is Lst else "tuple"
        loose = type(row) is Lst and row.open
        if type(index) is Slc:
            cut = self.slice_of(index)
            if cut is None or loose:
                if type(row) is Tup:
                    return self.opaque("subscript", kind=tuple)
                return Lst([], True)
            return (Lst if type(row) is Lst else Tup)(row.items[cut])
        if type(index) is Out:
            if not row.items and not loose:
                self.fail(IndexError, f"{name} index out of range")
            return self.opaque("subscript", index)
        if type(index) not in (int, bool):
            shown = class_of(index).name
            self.fail(TypeError, f"{name} indices must be integers or slices, not {shown}")
        if loose and not 0 <= index < len(row.items):
            return self.opaque("subscript")
        if not -len(row.items) <= index < len(row.items):
            self.fail(IndexError, f"{name} index out of range")
        return row.items[index]

    def text_item(self, text, index):
        index, buffer = self.position(index), type(text) is Buf
        text = bytes(text.data) if buffer else text
        if type(index) is Slc:
            cut = self.slice_of(index)
            if cut is None:
                return self.opaque("subscript", kind=type(text))
            return Buf(text[cut]) if buffer else text[cut]
        if type(index) is Out:
            kind = str if type(text) is str else int
            return self.opaque("subscript", index, kind=kind)
        return self.host_operation(operator.getitem, text, index)

    def class_item(self, cls, index):
        if type(cls) is Cls:
            if "enum" in cls.extra:
                found = cls.extra["enum"].get(index) if type(index) is str else None
                return found if found is not None else self.fail(KeyError, index)
            custom = self.special(cls, "__getitem__")
            if custom is not MISSING and type(custom) is not Out:
                return self.call(custom, [index], {})
            raw, owner, _ = self.lookup(cls, "__class_getitem__")
            if type(owner) is Cls:
                func = raw.func if hasattr(raw, "func") else raw
                return self.call(func, [cls, index], {})
            if cls.library:
                self.needs_release(9, f"{cls.name}[...]")
        form = f"{getattr(cls, 'name', None)}.__class_getitem__"
        if type(cls) is Native and form in SINCE and not self.since(form, TypeError):
            self.fail(TypeError, "'type' object is not subscriptable")
        args = index.items if type(index) is Tup else (index,)
        origin = cls.origin if type(cls) is Generic else cls
        if type(cls) is Generic and not cls.args and type(origin) is Native:
            if len(args) != PARAMETERS.get(origin.host, len(args)):
                raise Stop(f"the typing name for {origin.name} does not take these types")
        return Generic(origin, args)

    def put_item(self, holder, index, value):
        kind = type(holder)
        if kind is Inst:
            custom = self.special(holder, "__setitem__")
            if custom is not MISSING:
                self.call(custom, [index, value], {})
                return
            if holder.payload is not None:
                self.put_item(holder.payload, index, value)
                return
            if self.vague(holder.cls):
                self.assume("opaque", "subscript")
                return
        elif kind is Dct:
            self.store(holder, index, value)
            return
        elif kind is Lst:
            self.put_row(holder, index, value)
            return
        elif kind is Space:
            self.put_space(holder, index, value)
            return
        elif kind is Out:
            self.handed = self.handed or own(index, value)
            self.assume("opaque", "stored item")
            self.touch(holder)
            if type(value) not in PLAIN:
                self.place(holder, value)
            try:
                holder.own["[]", self.key(index)] = value
            except (Undecided, Raised):
                holder.own.clear()
            return
        elif kind is Buf and type(index) is int and type(value) is int:
            self.host_operation(operator.setitem, holder.data, index, value)
            return
        shown = class_of(holder)
        self.fail(TypeError, f"'{shown.name}' object does not support item assignment")

    def put_space(self, holder, index, value):
        if type(index) is not str:
            raise Stop("an undecided name in a namespace")
        holder.ns[index] = value
        if type(holder.owner) in (Mod, Cls):
            holder.owner.tags.pop(index, None)

    def put_row(self, row, index, value):
        index = self.position(index)
        if type(index) is Slc:
            cut = self.slice_of(index)
            values = list(self.rows(value))
            if cut is None or row.open:
                row.items, row.open = [], True
            else:
                self.host_operation(operator.setitem, row.items, cut, values)
            return
        if type(index) is Out or (row.open and not 0 <= index < len(row.items)):
            row.items = [] if type(index) is Out else row.items
            row.open = True
            self.assume("opaque", "subscript")
            return
        if type(index) not in (int, bool):
            self.fail(TypeError, "list indices must be integers or slices")
        if not -len(row.items) <= index < len(row.items):
            self.fail(IndexError, "list assignment index out of range")
        row.items[index] = value

    def drop_item(self, holder, index):
        kind = type(holder)
        if kind is Inst:
            custom = self.special(holder, "__delitem__")
            if custom is not MISSING:
                self.call(custom, [index], {})
                return
            holder = self.core(holder)
            kind = type(holder)
        if kind is Dct:
            found = self.entry(holder, index)
            if found is None:
                self.fail(KeyError, index)
            if found is MISSING:
                holder.data.clear()
                holder.open = True
            else:
                del holder.data[self.key(index)]
        elif kind is Lst and not holder.open:
            index = self.slice_of(index) if type(index) is Slc else self.position(index)
            if index is None or type(index) is Out:
                holder.items, holder.open = [], True
                return
            self.host_operation(operator.delitem, holder.items, index)
        elif kind is Space and type(index) is str:
            if index not in holder.ns:
                self.fail(KeyError, index)
            del holder.ns[index]
        elif kind in (Out, Lst):
            self.assume("opaque", "subscript")
            self.touch(holder)
        else:
            self.fail(TypeError, f"'{class_of(holder).name}' object doesn't support item deletion")

    def extend(self, row, values):
        items, loose = self.collect(values)
        if not row.open:
            row.items.extend(items)
        row.open = row.open or loose
        if len(row.items) > LIMITS["items"]:
            raise Stop("a list is too large")

    # Iteration. An iterator over an undecided value stays undecided.

    def iterator(self, value):
        kind = type(value)
        if kind in (Iter, Gen):
            return value
        if kind is Inst:
            custom = self.special(value, "__iter__")
            if custom is None:
                self.fail(TypeError, f"'{value.cls.name}' object is not iterable")
            if custom is not MISSING:
                return self.call(custom, [], {})
            if value.payload is not None:
                return self.iterator(value.payload)
            if self.special(value, "__getitem__") is not MISSING:
                return Iter(self.by_index(value), "iterator", (value,))
            if self.vague(value.cls):
                return self.outcome(f"a {value.cls.name}")
        elif kind is Out:
            host = value.type.host if type(value.type) is Native else None
            if host in (int, float, bool, type(None)):
                self.fail(TypeError, f"'{host.__name__}' object is not iterable")
            if value.host is MISSING or not callable(value.host):
                return value
        elif kind is Lst:
            return Iter(self.list_items(value), "iterator", (value,))
        elif kind is Tup:
            return Iter(iter(value.items), "iterator", (value,))
        elif kind in SEQUENCES:
            return Iter(iter(value))
        elif kind is Buf:
            return Iter(iter(bytes(value.data)))
        elif kind in (Dct, Space, View, St):
            return Iter(self.table_items(value), "iterator", (value,))
        elif kind is Cls and "enum" in value.extra:
            members = value.extra["enum"].items()
            rows = [m for name, m in members if m.attrs["_name_"] == name]
            return Iter(iter(rows), "iterator", (value,))
        elif kind is Cls:
            custom = self.special(value, "__iter__")
            if custom is not MISSING:
                return self.call(custom, [], {})
        elif kind is Host and hasattr(value.value, "__iter__"):
            return Iter(iter([self.lift(x) for x in value.value]))
        shown = class_of(value)
        return self.fail(TypeError, f"'{shown.name}' object is not iterable")

    def by_index(self, value):
        index = 0
        while True:
            try:
                yield self.item(value, index)
            except Raised as error:
                if not self.matches(error.value, IndexError):
                    raise
                return
            index += 1

    def list_items(self, row):
        index = 0
        while index < len(row.items):
            yield row.items[index]
            index += 1
        if row.open:
            yield from self.undecided_items("an open list")

    def table_items(self, value):
        """Items of a dict, view or set in insertion order."""
        kind = value.kind if type(value) is View else "keys"
        table = value.table if type(value) is View else value
        table = self.table(table) if self.table(table) is not None else table
        names = list(table.data)
        rows = self.set_items(table) if type(table) is St else self.entries(table, names, kind)
        for row in rows:
            yield row
            if not table.open and len(table.data) != len(names):
                word = "Set" if type(table) is St else "dictionary"
                self.fail(RuntimeError, f"{word} changed size during iteration")
        if table.open:
            yield from self.undecided_items("an open container")
        elif list(table.data) != names:
            raise Stop("a container exchanges its members during a loop")

    def entries(self, table, names, kind):
        for name in names:
            if name not in table.data:
                return
            key, stored = table.data[name]
            yield key if kind == "keys" else stored if kind == "values" else Tup((key, stored))

    def set_items(self, group):
        """Members without a fixed order are followed in every order while they are few."""
        members = list(group.data.values())
        fixed = all(type(m) in NUMBERS or m is None for m in members)
        if len(members) < 2 or fixed:
            yield from members
            return
        if len(members) > 4:
            yield from members
            self.weak.setdefault("the order of a set", None)
            return
        while members:
            yield members.pop(self.choose(len(members), "the order of a set"))

    def undecided_items(self, label):
        """No item or one that stands for every item. `unbounded` tells the consumer."""
        self.unbounded += 1
        if self.choose(2, f"an item of {label}") == 0:
            yield self.outcome(f"an item of {label}")

    def advance(self, source):
        """The next item of an iterator, or END."""
        kind = type(source)
        self.tick()
        if kind is Iter:
            return next(source.source, END)
        if kind is Gen:
            done, value = self.resume(source)
            return END if done else value
        if kind is Inst:
            custom = self.special(source, "__next__")
            if custom is not MISSING:
                return self.until_stop(custom)
        if kind is Out:
            self.assume("opaque", "iteration")
            return next(self.undecided_items(source.label), END)
        return self.fail(TypeError, f"'{class_of(source).name}' object is not an iterator")

    def until_stop(self, custom):
        try:
            return self.call(custom, [], {})
        except Raised as error:
            if not self.matches(error.value, StopIteration):
                raise
            return END

    def drain(self, source):
        """All remaining items of an iterator."""
        if type(source) is Out:
            self.assume("opaque", "iteration")
            yield from self.undecided_items(source.label)
            return
        turns = 0
        while (item := self.advance(source)) is not END:
            turns += 1
            if turns > LIMITS["items"]:
                raise Stop("an iterator is too long")
            yield item

    def rows(self, value):
        return self.drain(self.iterator(value))

    def returned(self, name, answer, *kinds):
        """The result of a special method, which Python accepts only from these types."""
        if type(answer) is Out:
            if type(answer.type) is Native and answer.type.host not in kinds:
                raise Stop(f"an undecided result of {name} with a wrong type")
        elif type(answer) not in kinds:
            if type(answer) not in (*PLAIN, Lst, Dct, St, Tup):
                raise Stop(f"{name} returns an object")
            self.fail(TypeError, f"{name} returned a value of a wrong type")
        return answer

    def measured(self, name, answer):
        """The result of `__bool__` or `__len__`."""
        answer = self.returned(name, answer, *((bool,) if name == "__bool__" else (int, bool)))
        if name == "__bool__" or type(answer) is Out:
            return answer
        if answer < 0:
            self.fail(ValueError, "__len__() should return >= 0")
        return int(answer)

    def size(self, value):
        kind = type(value)
        if kind is Inst:
            custom = self.special(value, "__len__")
            if custom is not MISSING:
                return self.measured("__len__", self.call(custom, [], {}))
            if value.payload is not None:
                return self.size(value.payload)
            if self.vague(value.cls):
                return self.opaque("call", kind=int)
        elif kind in (Lst, Dct, St):
            if value.open:
                return self.outcome("the size of an open container", int)
            return len(value.items if kind is Lst else value.data)
        elif kind is Tup:
            return len(value.items)
        elif kind in SEQUENCES:
            return len(value)
        elif kind is Buf:
            return len(value.data)
        elif kind is Space:
            return len(value.ns)
        elif kind is View:
            return self.size(value.table)
        elif kind is Cls and "enum" in value.extra:
            return len(list(self.rows(value)))
        elif kind is Host and hasattr(value.value, "__len__"):
            return len(value.value)
        elif kind is Out and (
            type(value.type) is not Native or hasattr(value.type.host, "__len__")
        ):
            if "len" not in value.seen:
                value.seen["len"] = self.opaque("call", value, kind=int)
            return value.seen["len"]
        shown = class_of(value)
        name = shown.name if shown is not None else "object"
        return self.fail(TypeError, f"object of type '{name}' has no len()")

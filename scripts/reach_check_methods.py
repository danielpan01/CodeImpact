"""Methods of built-in types on modeled values."""

import enum
import functools

from scripts.reach_check_arity import refuses
from scripts.reach_check_host import BUILDABLE
from scripts.reach_check_limits import LIMITS
from scripts.reach_check_outer import SCALAR_RESULTS, Unknown
from scripts.reach_check_values import (
    END,
    MISSING,
    PLAIN,
    Buf,
    Cls,
    Dct,
    Digest,
    Frame,
    Func,
    Gen,
    Generic,
    Host,
    Inst,
    Iter,
    Lst,
    Native,
    Out,
    Prop,
    Raised,
    Return,
    Space,
    St,
    Stop,
    Tup,
    View,
    class_of,
    native,
)

FAMILIES = {
    Lst: "list",
    Tup: "tuple",
    Dct: "dict",
    St: "set",
    Buf: "buffer",
    str: "str",
    bytes: "bytes",
    Gen: "gen",
    Iter: "iter",
    Prop: "prop",
    View: "view",
}
MUTATORS = frozenset(
    "append extend insert remove pop clear sort reverse add discard update setdefault popitem "
    "difference_update intersection_update symmetric_difference_update move_to_end __setitem__ "
    "__delitem__ __iadd__ __ior__ __iand__ __isub__ __init__".split()
)
SIGNS = {
    "__add__": "+",
    "__sub__": "-",
    "__mul__": "*",
    "__truediv__": "/",
    "__floordiv__": "//",
    "__mod__": "%",
    "__pow__": "**",
    "__and__": "&",
    "__or__": "|",
    "__xor__": "^",
    "__lshift__": "<<",
    "__rshift__": ">>",
}
ORDER = {
    "__eq__": "==",
    "__ne__": "!=",
    "__lt__": "<",
    "__le__": "<=",
    "__gt__": ">",
    "__ge__": ">=",
}


class Methods:
    """Methods are named by family. Each takes the native value, a list and a dict."""

    def native_call(self, owner, name, receiver, args, kwargs):
        """A method that a native class defines."""
        if type(receiver) is Out:
            return self.undecided_method(owner, name, receiver, args, kwargs)
        host = owner.host
        if isinstance(vars(host).get(name), (classmethod, staticmethod)) or (
            type(receiver) in (Cls, Native) and not issubclass(host, type)
        ):
            if host is not object:
                return self.class_method(owner, name, receiver, args, kwargs)
        if type(receiver) in (Cls, Native) and hasattr(self, f"type_{name.strip('_')}"):
            return getattr(self, f"type_{name.strip('_')}")(receiver, args, kwargs)
        if host is object:
            return self.object_call(name, receiver, args, kwargs)
        if issubclass(host, BaseException):
            return self.error_call(owner, name, receiver, args, kwargs)
        if issubclass(host, enum.Enum) and type(receiver) is Inst:
            return self.enum_method(name, receiver, args, kwargs)
        core = self.core(receiver)
        if refuses(host, name, args, kwargs):
            self.reject(f"{owner.name}.{name}()")
        if type(core) is Space and hasattr(self, f"dict_{name}"):
            return self.space_method(core, name, args, kwargs)
        if name in MUTATORS:
            self.writes.append((core, None))
        family = FAMILIES.get(type(core))
        method = getattr(self, f"{family}_{name}", None) if family else None
        if method is not None:
            return method(core, args, kwargs)
        found = self.common(name, core, receiver, args, kwargs)
        if found is not MISSING:
            return found
        if type(core) in PLAIN:
            return self.scalar_method(owner, name, core, args, kwargs)
        if type(core) is Host:
            return self.host_method(owner, name, core, args, kwargs)
        return self.base_method(owner, name, receiver, args, kwargs)

    def space_method(self, space, name, args, kwargs):
        """A dict method on the live namespace of an object."""
        table = self.dictionary(space.ns)
        answer = getattr(self, f"dict_{name}")(table, args, kwargs)
        if name in MUTATORS:
            if table.open or any(type(k) is not str for k in table.data):
                raise Stop("undecided names in a namespace")
            for key in [k for k in space.ns if k not in table.data]:
                self.drop_item(space, key)
            for key, (_, value) in table.data.items():
                if space.ns.get(key, MISSING) is not value:
                    self.put_space(space, key, value)
        return answer

    def base_method(self, owner, name, receiver, args, kwargs):
        """A method that a library base class gives to a captured class."""
        path = self.paths.get(owner.host, f"{owner.module}.{owner.name}")
        self.receive(receiver, *args, *kwargs.values())
        if name == "__init__":
            self.assume("external", "base constructor", path, (args, kwargs))
            return None
        self.assume("external", f"{path}.{name}", None, (args, kwargs))
        if name == "__enter__":
            return receiver
        return self.outcome(f"{path}.{name}()")

    def common(self, name, core, receiver, args, kwargs):
        """Operators spelled as methods."""
        if name in ORDER:
            return self.rich(ORDER[name], core, self.core(args[0]))
        if name in SIGNS:
            return self.binary(SIGNS[name], core, self.core(args[0]))
        plain = "__" + name[3:] if name.startswith(("__r", "__i")) else ""
        if plain in SIGNS and name not in ("__rshift__", "__repr__"):
            if name[2] == "r":
                return self.binary(SIGNS[plain], self.core(args[0]), core)
            answer = self.binary(SIGNS[plain], core, self.core(args[0]), True)
            return receiver if answer is core else answer
        simple = {
            "__len__": lambda: self.size(core),
            "__iter__": lambda: self.iterator(core),
            "__contains__": lambda: self.contains(args[0], core),
            "__setitem__": lambda: self.put_item(core, *args),
            "__delitem__": lambda: self.drop_item(core, *args),
            "__repr__": lambda: self.show(core),
            "__str__": lambda: self.text(core),
            "__format__": lambda: self.format_value(core, *args),
            "__hash__": lambda: Digest(self.key(core)),
            "__bool__": lambda: self.truth(core),
            "__reversed__": lambda: self.t_reversed([core], {}),
            "__call__": lambda: self.call(core, args, kwargs),
            "__next__": lambda: self.b_next([core], {}),
            "__init__": lambda: None,
            "__get__": lambda: self.bound(core, args[0], args[1] if len(args) > 1 else None),
        }.get(name)
        if name == "__getitem__":
            if type(core) is Dct:
                return self.dict_item(core, args[0], receiver if type(receiver) is Inst else None)
            return self.item(core, args[0])
        return MISSING if simple is None else simple()

    def scalar_method(self, owner, name, core, args, kwargs):
        """A method of a number or a text, computed when the operands are known."""
        if name == "replace" and len(args) == 3 and core in ("", b"") and args[0] == core:
            raise Stop("replace() in an empty text differs between releases")
        method = getattr(core, name)
        try:
            row = [self.lower(a) for a in args]
            named = {k: self.lower(v) for k, v in kwargs.items()}
        except Unknown:
            if not any(type(a) is Out for a in (*args, *kwargs.values())):
                if all(type(a) not in (Lst, Tup, Dct, St) for a in args):
                    self.reject(f"{owner.name}.{name}()")
            self.assume("opaque", "method")
            kind = SCALAR_RESULTS.get(owner.host, {}).get(name)
            return self.outcome(f"{owner.name}.{name}()", kind)
        if any(type(a) is int and a > LIMITS["text"] for a in row):
            raise Stop("a text is too large")
        return self.host_operation(functools.partial(method, **named), *row)

    def class_method(self, owner, name, cls, args, kwargs):
        """A class or static method of a native class."""
        host = owner.host
        if name == "fromkeys":
            table, value = Dct(), args[1] if len(args) > 1 else None
            items, table.open = self.collect(args[0])
            for item in items:
                self.store(table, item, value)
            if type(cls) is Native and cls.host is dict:
                return table
            made = self.call(cls, [], {})
            self.update_table(self.core(made), table)
            return made
        if name in ("__init_subclass__", "__subclasshook__", "__prepare__"):
            return {"__prepare__": Dct(), "__subclasshook__": NotImplemented}.get(name)
        if name == "__class_getitem__":
            return self.class_item(cls, args[0])
        if type(cls) is Cls or name in CLOCKS or not issubclass(host, PURE_CLASSES):
            path = self.paths.get(host, f"{owner.module}.{owner.name}")
            self.assume("external", f"{path}.{name}", None, (args, kwargs))
            return self.outcome(f"{path}.{name}()", cls if name in CLOCKS else None)
        try:
            row = [self.lower(a) for a in args]
            named = {k: self.lower(v) for k, v in kwargs.items()}
        except Unknown:
            self.assume("opaque", "call")
            return self.outcome(f"{owner.name}.{name}()", cls)
        method = getattr(cls.host, name)
        return self.host_operation(functools.partial(method, **named), *row)

    # object and type.

    def object_call(self, name, value, args, kwargs):
        if name == "__init__":
            if args or kwargs:
                text = "object.__init__() takes exactly one argument (the instance to initialize)"
                self.fail(TypeError, text)
            return None
        if name == "__setattr__":
            self.writes.append((value, args[0]))
            if type(value) is Inst:
                return self.plain_put(value, self.attribute_name(args[0]), args[1])
            return self.put(value, self.attribute_name(args[0]), args[1])
        if name == "__getattribute__":
            name = self.attribute_name(args[0])
            raw, _, _ = self.lookup(class_of(value), name)
            found = MISSING
            if type(value) is Inst and (raw is not MISSING or name in value.attrs):
                found = self.plain_attribute(value, name)
            elif type(value) is not Inst or name in ("__class__", "__dict__"):
                found = self.find(value, name)
            if found is MISSING:
                shown = class_of(value).name
                self.fail(AttributeError, f"'{shown}' object has no attribute '{name}'")
            return found
        if name == "__delattr__":
            return self.drop(value, self.attribute_name(args[0]))
        if name in ("__eq__", "__ne__"):
            same = value is args[0]
            return (same if name == "__eq__" else False) if same else NotImplemented
        if name in ("__lt__", "__le__", "__gt__", "__ge__", "__subclasshook__"):
            return NotImplemented
        if name == "__hash__":
            return Digest(("id", id(value)))
        if name == "__init_subclass__":
            if kwargs:
                self.reject("__init_subclass__()")
            return None
        if name == "__repr__":
            return self.outcome(f"repr({class_of(value).name})", str)
        if name in ("__str__", "__format__"):
            return self.show(value)
        if name == "__dir__":
            return self.b_dir([value], {})
        return self.weakly(f"object.{name}")

    def type_call(self, cls, args, kwargs):
        if type(cls) is Cls:
            return self.instantiate(cls, args, kwargs)
        return self.call(cls, args, kwargs)

    def type_init(self, cls, args, kwargs):
        return None

    def type_mro(self, cls, args, kwargs):
        return Lst(self.mro(cls))

    def type_subclasses(self, cls, args, kwargs):
        return Lst(cls.children) if type(cls) is Cls else self.weakly("__subclasses__()")

    def type_instancecheck(self, cls, args, kwargs):
        answer = self.is_subclass(class_of(args[0]), cls)
        return self.member_answer(answer, args[0], cls)

    def type_subclasscheck(self, cls, args, kwargs):
        return self.member_answer(self.is_subclass(args[0], cls), args[0], cls)

    def type_setattr(self, cls, args, kwargs):
        name = self.attribute_name(args[0])
        self.writes.append((cls, name))
        if type(cls) is not Cls:
            return self.put(cls, name, args[1])
        cls.ns[name] = args[1]
        cls.tags.pop(name, None)
        return None

    def type_getattribute(self, cls, args, kwargs):
        return self.get(cls, self.attribute_name(args[0]))

    def type_register(self, cls, args, kwargs):
        return self.register(cls, args[0]) if type(cls) is Cls else args[0]

    def type_repr(self, cls, args, kwargs):
        return f"<class '{self.class_data(cls, '__module__')}.{cls.qual or cls.name}'>"

    def type_hash(self, cls, args, kwargs):
        return Digest(cls)

    def type_eq(self, cls, args, kwargs):
        return True if cls is args[0] else NotImplemented

    def type_prepare(self, cls, args, kwargs):
        return Dct()

    def type_or(self, cls, args, kwargs):
        return Generic("union", (cls, args[0]))

    # Exceptions.

    def error_call(self, owner, name, value, args, kwargs):
        if name == "__init__":
            if kwargs and not issubclass(owner.host, (ImportError, NameError, AttributeError)):
                self.reject(f"{owner.name}()")
            value.attrs["args"] = Tup(args)
            value.attrs.update(kwargs)
            if issubclass(owner.host, (StopIteration, SystemExit)):
                place = "value" if issubclass(owner.host, StopIteration) else "code"
                value.attrs[place] = args[0] if args else None
            return None
        if name == "with_traceback":
            return value
        if name == "add_note":
            notes = value.attrs.setdefault("__notes__", Lst())
            notes.items.append(args[0])
            return None
        if name == "__str__":
            return self.error_text(value)
        if name == "__repr__":
            return self.show_instance(value)
        return self.object_call(name, value, args, kwargs)

    # Lists and tuples.

    def grown(self, row):
        if len(row.items) > LIMITS["items"]:
            raise Stop("a list is too large")

    def list_append(self, row, args, kwargs):
        if len(args) != 1 or kwargs:
            self.reject("list.append()")
        if not row.open:
            row.items.append(args[0])
            self.grown(row)

    def list_extend(self, row, args, kwargs):
        self.extend(row, args[0])

    def list_insert(self, row, args, kwargs):
        args = [self.position(args[0]), args[1]]
        if row.open or type(args[0]) is Out:
            row.items, row.open = [], True
            return
        self.host_operation(row.items.insert, args[0], args[1])

    def list_pop(self, row, args, kwargs):
        if row.open or (args and type(args[0]) is Out):
            row.items, row.open = [], True
            return self.opaque("method")
        if not row.items:
            self.fail(IndexError, "pop from empty list")
        index = self.position(args[0]) if args else -1
        if type(index) not in (int, bool):
            self.reject("list.pop()")
        if not -len(row.items) <= index < len(row.items):
            self.fail(IndexError, "pop index out of range")
        return row.items.pop(index)

    def list_remove(self, row, args, kwargs):
        place = self.place_of(row, args[0])
        if place is None:
            row.items, row.open = [], True
            self.assume("opaque", "method")
        elif place < 0:
            self.fail(ValueError, "list.remove(x): x not in list")
        else:
            del row.items[place]

    def place_of(self, row, value):
        """The first index of an equal member, -1, or None when that is undecided."""
        if getattr(row, "open", False):
            return None
        for index, item in enumerate(list(row.items)):
            answer = self.same(item, value)
            if type(answer) is Out:
                return None
            if self.truth(answer):
                return index
        return -1

    def list_index(self, row, args, kwargs):
        rest = Lst(row.items[args[1] :]) if len(args) == 2 and type(args[1]) is int else row
        if len(args) > 2:
            raise Stop("index() with an end")
        place = self.place_of(rest, args[0])
        if place is None:
            return self.opaque("method", kind=int)
        if place < 0:
            self.fail(ValueError, self.outcome("x is not in list", str))
        return place + (args[1] if len(args) == 2 else 0)

    tuple_index = list_index

    def list_count(self, row, args, kwargs):
        if getattr(row, "open", False):
            return self.opaque("method", kind=int)
        answers = [self.same(x, args[0]) for x in row.items]
        if any(type(a) is Out for a in answers):
            return self.opaque("method", kind=int)
        return sum(self.truth(a) for a in answers)

    tuple_count = list_count

    def list_clear(self, row, args, kwargs):
        row.items, row.open = [], False

    def list_copy(self, row, args, kwargs):
        return Lst(row.items, row.open)

    def list_reverse(self, row, args, kwargs):
        row.items = [] if row.open else row.items[::-1]

    def list_sort(self, row, args, kwargs):
        if not row.open:
            made = self.arranged(row.items, kwargs)
            row.items, row.open = made.items, made.open

    def list___init__(self, row, args, kwargs):
        made = self.t_list(args, kwargs)
        row.items, row.open = made.items, made.open

    def tuple___getnewargs__(self, row, args, kwargs):
        return Tup((row,))

    # Dicts.

    def dict_get(self, table, args, kwargs):
        if not 1 <= len(args) <= 2 or kwargs:
            self.reject("dict.get()")
        found = self.entry(table, args[0])
        if found is MISSING:
            return self.opaque("method")
        return found[1] if found is not None else args[1] if len(args) > 1 else None

    def dict_setdefault(self, table, args, kwargs):
        found = self.entry(table, args[0])
        if found is MISSING:
            return self.opaque("method")
        if found is not None:
            return found[1]
        value = args[1] if len(args) > 1 else None
        self.store(table, args[0], value)
        return value

    def dict_pop(self, table, args, kwargs):
        found = self.entry(table, args[0])
        if found is MISSING:
            if type(args[0]) is Out:
                self.assume("opaque", "method")
                self.widen_container(table)
            return self.opaque("method")
        if found is None:
            default = self.named_argument(args, kwargs, 1, "default", MISSING)
            return self.fail(KeyError, args[0]) if default is MISSING else default
        del table.data[self.key(args[0])]
        return found[1]

    def dict_popitem(self, table, args, kwargs):
        if table.open:
            self.widen_container(table)
            return self.opaque("method", kind=tuple)
        if not table.data:
            self.fail(KeyError, "popitem(): dictionary is empty")
        last = self.truth(self.named_argument(args, kwargs, 0, "last", True))
        key = list(table.data)[-1 if last else 0]
        return Tup(table.data.pop(key))

    def dict_move_to_end(self, table, args, kwargs):
        found = self.entry(table, args[0])
        if found is None:
            self.fail(KeyError, args[0])
        if found is MISSING:
            return
        key = self.key(args[0])
        del table.data[key]
        if self.truth(self.named_argument(args, kwargs, 1, "last", True)):
            table.data[key] = found
        else:
            table.data = {key: found, **table.data}

    def dict_keys(self, table, args, kwargs):
        return View(table, "keys")

    def dict_values(self, table, args, kwargs):
        return View(table, "values")

    def dict_items(self, table, args, kwargs):
        return View(table, "items")

    def dict_update(self, table, args, kwargs):
        self.fill(table, args, kwargs)

    dict___init__ = dict_update

    def dict_clear(self, table, args, kwargs):
        table.data, table.open = {}, False

    def dict_copy(self, table, args, kwargs):
        made = Dct()
        made.data, made.open = dict(table.data), table.open
        return made

    def dict___missing__(self, table, args, kwargs):
        self.fail(KeyError, args[0])

    # Sets.

    def groups(self, args):
        """The arguments of a set method as sets."""
        made = []
        for value in args:
            found = self.group(value)
            made.append(found if found is not None else self.t_set([value], {}))
        return made

    def set_add(self, group, args, kwargs):
        self.include(group, args[0])

    def set_discard(self, group, args, kwargs):
        if type(args[0]) is Out:
            self.assume("opaque", "hash")
            self.widen_container(group)
        else:
            group.data.pop(self.key(args[0]), None)

    def set_remove(self, group, args, kwargs):
        if type(args[0]) is Out:
            self.assume("opaque", "method")
            self.widen_container(group)
            return
        key = self.key(args[0])
        if key not in group.data and not group.open:
            self.fail(KeyError, args[0])
        group.data.pop(key, None)

    def set_pop(self, group, args, kwargs):
        if group.open:
            self.widen_container(group)
            return self.opaque("method")
        if not group.data:
            self.fail(KeyError, "pop from an empty set")
        keys = list(group.data)
        index = self.choose(len(keys), "the order of a set") if len(keys) > 1 else 0
        return group.data.pop(keys[index])

    def set_clear(self, group, args, kwargs):
        group.data, group.open = {}, False

    def set_copy(self, group, args, kwargs):
        made = St(group.frozen)
        made.data, made.open = dict(group.data), group.open
        return made

    def fold(self, sign, group, args, inplace=False):
        result = group if inplace else self.set_copy(group, (), {})
        for other in self.groups(args):
            result = self.set_operation(sign, result, other, inplace)
        return None if inplace else result

    def set_union(self, group, args, kwargs):
        return self.fold("|", group, args)

    def set_intersection(self, group, args, kwargs):
        return self.fold("&", group, args)

    def set_difference(self, group, args, kwargs):
        return self.fold("-", group, args)

    def set_symmetric_difference(self, group, args, kwargs):
        return self.fold("^", group, args)

    def set_update(self, group, args, kwargs):
        self.fold("|", group, args, True)

    def set_intersection_update(self, group, args, kwargs):
        self.fold("&", group, args, True)

    def set_difference_update(self, group, args, kwargs):
        self.fold("-", group, args, True)

    def set_symmetric_difference_update(self, group, args, kwargs):
        self.fold("^", group, args, True)

    def set_issubset(self, group, args, kwargs):
        return self.compare_groups("<=", group, *self.groups(args))

    def set_issuperset(self, group, args, kwargs):
        return self.compare_groups(">=", group, *self.groups(args))

    def set_isdisjoint(self, group, args, kwargs):
        other = self.groups(args)[0]
        if group.open or other.open:
            return self.outcome("isdisjoint()", bool)
        return group.data.keys().isdisjoint(other.data.keys())

    def set___init__(self, group, args, kwargs):
        if not group.frozen:
            made = self.t_set(args, kwargs)
            group.data, group.open = made.data, made.open

    def view_isdisjoint(self, view, args, kwargs):
        return self.set_isdisjoint(self.group(view), args, kwargs)

    # Texts and buffers.

    def str_join(self, text, args, kwargs):
        items, loose = self.collect(args[0])
        parts = []
        for index, item in enumerate(items):
            part = self.core(item)
            if type(part) is Out:
                kind = part.type.host if type(part.type) is Native else None
                loose = loose or kind in (None, str, object)
            elif type(part) is not str:
                shown = class_of(item).name
                message = f"sequence item {index}: expected str instance, {shown} found"
                self.fail(TypeError, message)
            parts.append(part)
        if loose:
            return self.opaque("method", kind=str)
        if sum(map(len, parts)) + len(text) * len(parts) > LIMITS["text"]:
            raise Stop("a text is too large")
        return text.join(parts)

    def str_format(self, text, args, kwargs):
        return self.brace(text, args, self.dictionary(kwargs))

    def str_format_map(self, text, args, kwargs):
        return self.brace(text, (), args[0])

    def bytes_join(self, data, args, kwargs):
        items, loose = self.collect(args[0])
        items = [bytes(x.data) if type(x) is Buf else x for x in items]
        if loose or any(type(x) is Out for x in items):
            return self.opaque("method", kind=bytes)
        return self.host_operation(data.join, items)

    def buffer_append(self, buffer, args, kwargs):
        self.host_operation(buffer.data.append, args[0])

    def buffer_extend(self, buffer, args, kwargs):
        value = self.t_bytes(args, kwargs)
        if type(value) is Out:
            raise Stop("an undecided bytearray")
        buffer.data.extend(value)

    def buffer_clear(self, buffer, args, kwargs):
        buffer.data.clear()

    def buffer_decode(self, buffer, args, kwargs):
        return self.scalar_method(native(bytes), "decode", bytes(buffer.data), args, kwargs)

    # Generators, iterators and properties.

    def gen_send(self, gen, args, kwargs):
        if gen.state == "new" and args[0] is not None:
            if type(args[0]) is Out:
                raise Stop("an undecided value starts a generator")
            self.fail(TypeError, "can't send non-None value to a just-started generator")
        return self.finished(gen, *self.resume(gen, args[0]))

    def gen___next__(self, gen, args, kwargs):
        return self.finished(gen, *self.resume(gen))

    def finished(self, gen, done, value):
        if not done:
            return value
        gen.result = value
        return self.fail(StopIteration, *(() if value is None else (value,)))

    def gen_throw(self, gen, args, kwargs):
        value = args[1] if len(args) > 1 and args[1] is not None else args[0]
        value = self.thrown(value)
        return self.finished(gen, *self.resume(gen, None, Raised(value)))

    def gen_close(self, gen, args, kwargs):
        if gen.state in ("new", "done"):
            gen.state = "done"
            return
        try:
            done, _ = self.resume(gen, None, Raised(self.exception(GeneratorExit)))
        except Raised as error:
            if self.matches(error.value, GeneratorExit) or self.matches(error.value, StopIteration):
                return
            raise
        if not done:
            self.fail(RuntimeError, "generator ignored GeneratorExit")

    def gen___iter__(self, gen, args, kwargs):
        return gen

    gen___await__ = gen___aiter__ = gen___iter__

    def gen___anext__(self, gen, args, kwargs):
        def step():
            value = yield from self.async_next(gen)
            if value is END:
                self.fail(StopAsyncIteration)
            return Return(value)

        return self.awaitable(step())

    def gen_aclose(self, gen, args, kwargs):
        def step():
            self.gen_close(gen, (), {})
            return None
            yield

        return self.awaitable(step())

    def awaitable(self, host):
        """A coroutine object of the interpreter."""
        outer = self.frame
        frame = Frame(outer.code, outer.env, outer.module, True, outer.owner)
        frame.call, frame.stmt, frame.site = outer.call, outer.stmt, outer.site
        return Gen(host, frame, "coroutine", "awaitable")

    def iter___iter__(self, source, args, kwargs):
        return source

    def prop_getter(self, prop, args, kwargs):
        return self.replaced(prop, args[0], prop.set, prop.delete)

    def prop_setter(self, prop, args, kwargs):
        return self.replaced(prop, prop.get, args[0], prop.delete)

    def prop_deleter(self, prop, args, kwargs):
        return self.replaced(prop, prop.get, prop.set, args[0])

    def replaced(self, prop, get, put, delete):
        made = Prop(get, put, delete)
        made.attrs = dict(prop.attrs)
        return made

    # Widening after an undecided number of turns.

    def widen_container(self, value):
        """Forget the members of a container."""
        if type(value) is Lst:
            value.items, value.open = [], True
        elif type(value) is Dct:
            for key, (name, _) in list(value.data.items()):
                value.data[key] = (name, self.outcome("a value that may be replaced"))
            value.open = True
        elif type(value) is St:
            value.open = True
        elif type(value) is Buf:
            raise Stop("an undecided bytearray")

    def widen(self, writes):
        """Forget everything that the given writes changed."""
        for target, name in writes:
            core = self.core(target)
            if type(core) in (Lst, Dct, St, Buf):
                self.widen_container(core)
            elif name is None:
                continue
            elif type(target) is Inst and name in target.attrs:
                target.attrs[name] = self.outcome(f"{name} after a loop")
            elif hasattr(target, "ns") and name in target.ns:
                target.ns[name] = self.outcome(f"{name} after a loop")
            elif hasattr(target, "vars") and name in target.vars:
                target.vars[name] = self.outcome(f"{name} after a loop")
            elif type(target) is Func and name in target.attrs:
                target.attrs[name] = self.outcome(f"{name} after a loop")


CLOCKS = frozenset("now today utcnow fromtimestamp utcfromtimestamp cwd home".split())
PURE_CLASSES = (*BUILDABLE, str, bytes, int, float, dict, bytearray)

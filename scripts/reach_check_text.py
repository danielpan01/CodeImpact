"""str(), repr() and the three kinds of formatting over modeled values."""

import re
import string

from scripts.reach_check_limits import LIMITS
from scripts.reach_check_values import (
    MISSING,
    PLAIN,
    Buf,
    Cls,
    Dct,
    Host,
    Inst,
    Lst,
    Native,
    Out,
    Space,
    St,
    Stop,
    Tup,
    View,
    class_of,
    native,
)

PERCENT = re.compile(
    r"%(?:\((?P<key>[^()]*)\))?(?P<flags>[-#0 +]*)(?P<width>\*|\d*)"
    r"(?:\.(?P<precision>\*|\d*))?[hlL]?(?P<kind>.)",
    re.S,
)
SWITCH = "cannot switch from {} field {} to {} field"
FIELD = re.compile(r"\.([^.\[]+)|\[([^\]]+)\]")


class Texts:
    """A text is a host string or an undecided value."""

    def unknown_text(self, label, weak=False):
        return self.outcome(label, str, weak)

    def text(self, value):
        """str(value)"""
        kind = type(value)
        if kind is str:
            return value
        if kind in PLAIN:
            return str(value)
        if kind is Out:
            return self.unknown_text(f"str({value.label})", value.weak)
        if kind is Host:
            return str(value.value)
        if kind is not Inst:
            return self.show(value)
        custom = self.special(value, "__str__")
        if custom is not MISSING:
            return self.returned_text(self.call(custom, [], {}), "__str__")
        if self.is_exception(value):
            return self.error_text(value)
        if self.is_member(value):
            return self.enum_text(value)
        if type(value.payload) is str:
            return value.payload
        return self.show(value)

    def returned_text(self, answer, name):
        if type(answer) is Out:
            return self.unknown_text(answer.label, answer.weak)
        answer = self.core(answer)
        if type(answer) is not str:
            shown = class_of(answer).name
            self.fail(TypeError, f"{name} returned non-string (type {shown})")
        return answer

    def error_text(self, value):
        """BaseException.__str__ and its overrides."""
        args = value.attrs.get("args", Tup())
        if type(args) is not Tup:
            return self.unknown_text("str(exception)")
        items = args.items
        if any(type(k) is Out for k in self.mro(value.cls)):
            return self.unknown_text("str(exception)")
        if self.matches(value, KeyError) and len(items) == 1:
            return self.show(items[0])
        if self.matches(value, OSError) and len(items) >= 2:
            number, reason = self.text(items[0]), self.text(items[1])
            if Out in (type(number), type(reason)):
                return self.unknown_text("str(OSError)")
            tail = ""
            if len(items) > 2 and items[2] is not None:
                shown = self.show(items[2])
                if type(shown) is Out:
                    return self.unknown_text("str(OSError)")
                tail = f": {shown}"
            return f"[Errno {number}] {reason}{tail}"
        if self.matches(value, UnicodeError) and len(items) == 5:
            return self.unknown_text("str(UnicodeError)", True)
        if self.matches(value, SyntaxError) and len(items) > 1:
            return self.unknown_text("str(SyntaxError)", True)
        if not items:
            return ""
        return self.text(items[0]) if len(items) == 1 else self.show(args)

    def show(self, value):
        """repr(value)"""
        kind = type(value)
        if kind in PLAIN:
            return repr(value)
        if kind is Out:
            return self.unknown_text(f"repr({value.label})", value.weak)
        if kind is Host:
            return repr(value.value)
        if kind is Buf:
            return repr(value.data)
        if kind in (Lst, Tup, Dct, St, View, Space):
            return self.show_container(value)
        if kind is Native:
            shown = value.host.__qualname__
            module = "" if value.module == "builtins" else f"{value.module}."
            return f"<class '{module}{shown}'>"
        if kind is Cls:
            custom = self.special(value, "__repr__")
            if custom is not MISSING and type(custom) is not Out:
                return self.returned_text(self.call(custom, [], {}), "__repr__")
            if "enum" in value.extra:
                return self.unknown_text("repr(enum)")
            return f"<class '{self.class_data(value, '__module__')}.{value.qual or value.name}'>"
        if kind is Inst:
            return self.show_instance(value)
        return self.unknown_text(f"repr of a {kind.__name__}")

    def show_instance(self, value):
        custom = self.special(value, "__repr__")
        if custom is not MISSING:
            return self.returned_text(self.call(custom, [], {}), "__repr__")
        name = value.cls.name
        if self.is_member(value):
            return self.enum_method("__repr__", value, [], {})
        if self.is_exception(value):
            args = value.attrs.get("args", Tup())
            if type(args) is not Tup:
                return self.unknown_text("repr(exception)")
            parts = [self.show(a) for a in args.items]
            if any(type(p) is Out for p in parts):
                return self.unknown_text("repr(exception)")
            return f"{name}({', '.join(parts)})"
        if type(value.cls) is Native and value.payload is not None:
            return self.unknown_text(f"repr({name})", True)
        if value.payload is not None:
            inner = self.show(value.payload)
            if type(value.payload) is St and type(inner) is str:
                return f"{name}()" if not value.payload.data else f"{name}({inner})"
            return inner
        return self.unknown_text(f"repr({name})")

    def show_container(self, value):
        if id(value) in self.showing:
            return {Lst: "[...]", Tup: "(...)"}.get(type(value), "{...}")
        self.showing.add(id(value))
        try:
            return self.show_members(value)
        finally:
            self.showing.discard(id(value))

    def show_members(self, value):
        kind = type(value)
        if getattr(value, "open", False):
            return self.unknown_text("repr of an open container")
        if kind is View:
            parts = [self.show(x) for x in self.rows(value)]
            around = (f"dict_{value.kind}([", "])")
        elif kind in (Dct, Space):
            pairs = [(self.show(k), self.show(v)) for k, v in self.table(value).data.values()]
            loose = any(type(x) is Out for p in pairs for x in p)
            parts = [None if loose else f"{k}: {v}" for k, v in pairs]
            if loose:
                return self.unknown_text("repr of undecided members")
            around = "{", "}"
        elif kind is St:
            if not value.data:
                return "frozenset()" if value.frozen else "set()"
            parts = [self.show(x) for x in value.data.values()]
            if len(parts) > 1:
                return self.unknown_text("repr of a set")
            around = ("frozenset({", "})") if value.frozen else ("{", "}")
        else:
            parts = [self.show(x) for x in value.items]
            around = ("[", "]") if kind is Lst else ("(", ",)" if len(parts) == 1 else ")")
        if any(type(p) is Out for p in parts):
            return self.unknown_text("repr of undecided members")
        if sum(map(len, parts)) > LIMITS["text"]:
            raise Stop("a text is too large")
        return around[0] + ", ".join(parts) + around[1]

    # Formatting.

    def format_value(self, value, spec):
        """format(value, spec)"""
        if type(spec) is Out:
            self.assume("opaque", "format")
            return self.unknown_text("an undecided format", spec.weak)
        kind = type(value)
        if kind is Inst:
            custom = self.special(value, "__format__")
            if custom is not MISSING:
                return self.returned_text(self.call(custom, [spec], {}), "__format__")
            if self.is_member(value):
                value = self.enum_text(value)
            elif type(value.payload) in (str, int, float) and self.plain_text(value.cls):
                value = value.payload
            else:
                value = self.text(value)
                if spec and type(value) is str:
                    self.fail(TypeError, "unsupported format string passed to object.__format__")
            kind = type(value)
        if kind is Out:
            if spec and value.type is native(str):
                self.host_operation(format, "a", spec)  # it does not depend on the text
                self.assume("opaque", "str")
            elif spec:
                self.assume("opaque", "format")
            return self.unknown_text(f"format({value.label})", value.weak)
        if kind is Host:
            value, kind = value.value, None
        elif kind not in PLAIN:
            if spec:
                shown = class_of(value).name
                text = f"unsupported format string passed to {shown}.__format__"
                self.fail(TypeError, text)
            return self.text(value)
        digits = re.findall(r"\d+", spec)
        if any(len(d) > 5 or int(d) > LIMITS["text"] for d in digits):
            raise Stop("a text is too large")
        return self.host_operation(format, value, spec)

    def plain_text(self, cls):
        """Whether a subclass of a scalar keeps the text of its value."""
        return all(self.lookup(cls, n)[1] is not cls for n in ("__str__", "__repr__"))

    def brace(self, template, args, kwargs, depth=2):
        """str.format"""
        if depth < 0:
            self.fail(ValueError, "Max string recursion exceeded")
        state = {"next": 0}
        return self.join_text(self.brace_parts(template, args, kwargs, depth, state))

    def brace_parts(self, template, args, kwargs, depth, state):
        try:
            pieces = list(string.Formatter().parse(template))
        except ValueError as error:
            self.fail(ValueError, str(error))
        parts = []
        for literal, field, spec, conversion in pieces:
            if literal:
                parts.append(literal)
            if field is None:
                continue
            value = self.brace_field(field, args, kwargs, state)
            if conversion in ("r", "a"):
                value = self.show(value)
            elif conversion == "s":
                value = self.text(value)
            elif conversion is not None:
                self.fail(ValueError, f"Unknown conversion specifier {conversion!r}")
            if "{" in spec or "}" in spec:
                if depth == 0:
                    self.fail(ValueError, "Max string recursion exceeded")
                spec = self.join_text(self.brace_parts(spec, args, kwargs, depth - 1, state))
            parts.append(self.format_value(value, spec))
        return parts

    def brace_field(self, field, args, kwargs, state):
        """The value that a replacement field names."""
        first = re.match(r"[^.\[]*", field).group()
        rest = field[len(first) :]
        if first.isdecimal() or not first:
            if not first:
                if state["next"] is None:
                    text = (
                        "cannot switch from manual field specification to automatic field numbering"
                    )
                    self.fail(ValueError, text)
                index, state["next"] = state["next"], state["next"] + 1
            else:
                if state["next"]:
                    text = (
                        "cannot switch from automatic field numbering to manual field specification"
                    )
                    self.fail(ValueError, text)
                index, state["next"] = int(first), None
            if index >= len(args):
                text = f"Replacement index {index} out of range for positional args tuple"
                self.fail(IndexError, text)
            value = args[index]
        else:
            value = self.item(kwargs, first)
        while rest:
            step = FIELD.match(rest)
            if step is None:
                self.fail(ValueError, "Empty attribute in format string")
            rest = rest[step.end() :]
            name, key = step.groups()
            if name is not None:
                value = self.get(value, name)
            else:
                value = self.item(value, int(key) if key.isdecimal() else key)
        return value

    def percent(self, template, args):
        """The % operator of str and bytes."""
        if type(template) is bytes:
            return self.percent_bytes(template, args)
        table = self.table(args)
        row = list(args.items) if type(args) is Tup else [args]
        parts, at, used, named = [], 0, 0, False
        while True:
            found = template.find("%", at)
            if found < 0:
                parts.append(template[at:])
                break
            parts.append(template[at:found])
            spec = PERCENT.match(template, found)
            if spec is None:
                self.fail(ValueError, "incomplete format")
            at = spec.end()
            if spec["kind"] == "%":
                parts.append("%")
                continue
            sizes = []
            for part in (spec["width"], spec["precision"]):
                if part == "*":
                    if used >= len(row):
                        self.fail(TypeError, "not enough arguments for format string")
                    sizes.append(row[used])
                    used += 1
                elif part and int(part) > LIMITS["text"]:
                    raise Stop("a text is too large")
            if spec["key"] is not None:
                if table is None:
                    if type(args) is not Out:
                        self.fail(TypeError, "format requires a mapping")
                    value = self.undecided_item(args, spec["key"])
                else:
                    value = self.item(args, spec["key"])
                named = True
            else:
                if used >= len(row):
                    if len(row) == 1 and type(row[0]) is Out:
                        self.assume("opaque", "format")
                        return self.unknown_text("an undecided % format")
                    self.fail(TypeError, "not enough arguments for format string")
                value = row[used]
                used += 1
            parts.append(self.percent_part(spec, sizes, value))
        if used < len(row) and not named and table is None:
            if not (len(row) == 1 and type(row[0]) is Out and row[0].type is None):
                self.fail(TypeError, "not all arguments converted during string formatting")
            self.assume("opaque", "format")
        return self.join_text(parts)

    def percent_part(self, spec, sizes, value):
        kind = spec["kind"]
        if kind in "sra":
            value = self.text(value) if kind == "s" else self.show(value)
            kind = "s"
        value = self.core(value)
        if any(type(x) is Out for x in (*sizes, value)):
            self.assume("opaque", "format")
            return self.unknown_text("an undecided % format")
        if type(value) is Host:
            value = value.value
        if type(value) not in PLAIN and not isinstance(value, (int, float)):
            shown = class_of(value).name if type(value) in (Lst, Dct, Tup, Inst) else "object"
            self.fail(TypeError, f"%{kind} format: a real number is required, not {shown}")
        precision = "" if spec["precision"] is None else f".{spec['precision']}"
        rule = f"%{spec['flags']}{spec['width']}{precision}{kind}"
        return self.host_operation(lambda *v: rule % v, *sizes, value)

    def percent_bytes(self, template, args):
        row = args.items if type(args) is Tup else (args,)
        if any(type(x) is Out for x in row):
            self.assume("opaque", "format")
            return self.outcome("an undecided % format", bytes)
        if not all(type(x) in PLAIN for x in row):
            raise Stop("a bytes format over an object")
        return self.host_operation(lambda *v: template % v, *row)

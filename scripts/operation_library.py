"""Documented builtin and standard-library contracts used by the operation-reach producer.

Each entry is a small transfer rule over tracked values. Everything else is an external call
that returns an untracked value and records an assumption. No rule reads a project name.
"""

import argparse
import ast
import builtins
import collections.abc
import contextlib
import dataclasses
import datetime
import encodings.aliases
import enum
import errno
import html.parser
import inspect
import itertools
import json
import logging
import math
import os
import re
import string
import sys
import threading
import typing
import unittest
import unittest.mock
from functools import lru_cache, partial
from keyword import iskeyword

from scripts import operation_folding
from scripts.operation_contract import LIMITS
from scripts.operation_targets import private
from scripts.operation_values import (
    CLOCK,
    EMPTY,
    END,
    FALSE,
    MISSING,
    NATIVE,
    NONE,
    OUTSIDE,
    SAMPLES,
    TRUE,
    TYPES,
    UNHASHABLE,
    Args,
    Const,
    Extern,
    Func,
    Gen,
    Host,
    Inst,
    Iter,
    Klass,
    Map,
    Method,
    Mock,
    Mod,
    Native,
    Raised,
    Seq,
    Stop,
    Unknown,
    Vague,
    Wrapper,
    content,
    current,
    drawn,
    facts,
    foreign,
    forget,
    key,
    lift,
    loose,
    members,
    mixed,
    plain,
    provided,
    python,
    tracked,
    typename,
)

# Python 3.12 removed the last five. Earlier supported releases have them.
STDLIB = frozenset((*sys.stdlib_module_names, *"asynchat asyncore distutils imp smtpd".split()))
CODECS = frozenset((*encodings.aliases.aliases, *encodings.aliases.aliases.values()))


@lru_cache(None)
def sought(name):
    """Methods that a type test against this outside class looks for. None when nobody knows."""
    top, _, last = name.rpartition(".")
    if top.partition(".")[0] not in STDLIB | {"typing_extensions"} or top.startswith("importlib"):
        return None
    hosts = {"collections.abc": collections.abc, "typing": typing, "typing_extensions": typing}
    kind = getattr((hosts | {"contextlib": contextlib, "os": os}).get(top), last, None)
    kind = typing.get_origin(kind) or kind
    if not isinstance(kind, type) or "__subclasshook__" not in vars(kind):
        return ()
    return {n for c in kind.__mro__[:-1] for n in vars(c)}


def fixed(name):
    """A module or a standard library name, which keeps one known object. Others may be aliases."""
    top, dot, _ = name.partition(".")
    return not dot or top in STDLIB and top != "sys"


MISSING_MODULES = frozenset(
    """urllib2 StringIO cStringIO ConfigParser Queue httplib urlparse cPickle __builtin__ Tkinter
    HTMLParser SocketServer BaseHTTPServer SimpleHTTPServer commands thread dummy_thread copy_reg
    itertools.izip __pypy__ xmlrpclib cookielib Cookie htmlentitydefs exceptions sets md5""".split()
)
HOST_BASES = {
    "unittest.TestCase": unittest.TestCase,
    "unittest.IsolatedAsyncioTestCase": unittest.IsolatedAsyncioTestCase,
    "json.JSONEncoder": json.JSONEncoder,
    "json.JSONDecoder": json.JSONDecoder,
    "ast.NodeVisitor": ast.NodeVisitor,
    "ast.NodeTransformer": ast.NodeTransformer,
    "threading.Thread": threading.Thread,
    "logging.Handler": logging.Handler,
    "logging.StreamHandler": logging.StreamHandler,
    "logging.Formatter": logging.Formatter,
    "logging.Filter": logging.Filter,
    "logging.Logger": logging.Logger,
    "logging.LoggerAdapter": logging.LoggerAdapter,
    "argparse.Action": argparse.Action,
    "argparse.ArgumentParser": argparse.ArgumentParser,
    "html.parser.HTMLParser": html.parser.HTMLParser,
    "collections.UserDict": collections.UserDict,
    "collections.UserList": collections.UserList,
    "contextlib.ContextDecorator": contextlib.ContextDecorator,
    "contextlib.AbstractContextManager": contextlib.AbstractContextManager,
    "string.Formatter": string.Formatter,
    "string.Template": string.Template,
}
ENUMS = {"enum.Enum", "enum.IntEnum", "enum.Flag", "enum.IntFlag", "enum.StrEnum"}
GENERATED = {"typing.NamedTuple", "typing.TypedDict", "typing_extensions.TypedDict"}
INERT_BASES = {
    "abc.ABC",
    "typing.Generic",
    "typing.Protocol",
    "typing.NamedTuple",
    "typing.TypedDict",
    "typing_extensions.Protocol",
    "typing_extensions.TypedDict",
}
CLEAR_BASES = HOST_BASES.keys() | ENUMS | INERT_BASES
# Methods that the constructor of a standard class calls on the new object.
BUILDING = {
    "logging.Handler": "createLock",
    "logging.StreamHandler": "createLock",
    "html.parser.HTMLParser": "reset",
    "collections.UserDict": "update __setitem__",
    "argparse.ArgumentParser": """register add_argument add_argument_group _add_action
        _get_formatter _get_optional_kwargs _pop_action_class _registry_get _check_conflict
        _get_handler""",
}
CANONICAL = {
    "unittest.case.TestCase": "unittest.TestCase",
    "unittest2.TestCase": "unittest.TestCase",
    "mock.patch": "unittest.mock.patch",
    "mock.Mock": "unittest.mock.Mock",
    "mock.MagicMock": "unittest.mock.MagicMock",
    "mock.call": "unittest.mock.call",
    "mock.ANY": "unittest.mock.ANY",
    "mock.mock_open": "unittest.mock.mock_open",
    "mock.sentinel": "unittest.mock.sentinel",
    "mock.patch.object": "unittest.mock.patch.object",
    "mock.patch.dict": "unittest.mock.patch.dict",
    "asyncio.iscoroutinefunction": "inspect.iscoroutinefunction",
    "collections.Mapping": "collections.abc.Mapping",
    "typing.OrderedDict": "collections.OrderedDict",
    "six.moves.range": "builtins.range",
    "six.moves.zip": "builtins.zip",
    "six.moves.map": "builtins.map",
    "six.moves.input": "builtins.input",
    "io.open": "builtins.open",
    "cached_property.cached_property": "functools.cached_property",
    "typing_extensions.TYPE_CHECKING": "typing.TYPE_CHECKING",
}
# These find project code through settings, folders or installed names, not through an argument.
FRAMEWORKS = frozenset(
    """airflow alembic behave buildbot celery dagster django django_celery_beat fabric frappe
    hydra invoke kedro luigi mkdocs nox odoo papermill pluggy prefect pyramid pytest_django
    rest_framework robot scrapy sphinx stevedore streamlit trac wagtail zope""".split()
)
INSTANCES = {
    "datetime.datetime": "datetime.datetime",
    "datetime.date": "datetime.date",
    "datetime.time": "datetime.time",
    "datetime.timedelta": "datetime.timedelta",
    "datetime.datetime.now": "datetime.datetime",
    "datetime.datetime.utcnow": "datetime.datetime",
    "datetime.datetime.today": "datetime.datetime",
    "datetime.datetime.fromtimestamp": "datetime.datetime",
    "datetime.datetime.strptime": "datetime.datetime",
    "datetime.datetime.combine": "datetime.datetime",
    "datetime.date.today": "datetime.date",
    "decimal.Decimal": "decimal.Decimal",
    "fractions.Fraction": "fractions.Fraction",
    "uuid.uuid4": "uuid.UUID",
    "uuid.uuid1": "uuid.UUID",
    "uuid.UUID": "uuid.UUID",
    "pathlib.Path": "pathlib.PosixPath",
    "pathlib.Path.cwd": "pathlib.PosixPath",
    "pathlib.Path.home": "pathlib.PosixPath",
    "io.StringIO": "io.StringIO",
    "io.BytesIO": "io.BytesIO",
    "threading.Lock": "threading.Lock",
    "threading.RLock": "threading.Lock",
    "threading.Event": "threading.Event",
    "builtins.open": "file",
    "codecs.open": "file",
    "logging.getLogger": "logging.Logger",
    "re.compile": "re.Pattern",
    "time.time": "float",
    "time.monotonic": "float",
    "time.perf_counter": "float",
    "random.random": "float",
    "random.uniform": "float",
    "random.randint": "int",
    "random.randrange": "int",
    "os.getcwd": "str",
    "os.path.exists": "bool",
    "os.path.isfile": "bool",
    "os.path.isdir": "bool",
    "os.getpid": "int",
    "os.listdir": "list",
    "tempfile.mkdtemp": "str",
    "inspect.getsource": "str",
}


def constant(name):
    """Values that the documented CPython 3.12 POSIX scenario fixes."""
    top, _, last = name.rpartition(".")
    if top == "builtins":
        return builtin(last)
    if name in ("typing.TYPE_CHECKING", "six.PY2"):
        return FALSE
    if name == "six.PY3":
        return TRUE
    if name in ("six.string_types", "six.text_type"):
        return Seq("tuple", [NATIVE["str"]]) if last == "string_types" else NATIVE["str"]
    if name == "six.integer_types":
        return Seq("tuple", [NATIVE["int"]])
    if top == "string" and isinstance(getattr(string, last, None), str):
        return Const(getattr(string, last))
    if top == "math" and isinstance(getattr(math, last, None), float):
        return Const(getattr(math, last))
    if top == "re" and isinstance(getattr(re, last, None), re.RegexFlag):
        return Const(int(getattr(re, last)))
    if name == "datetime.timezone.utc":
        return Const(datetime.UTC)
    if top == "logging" and isinstance(getattr(logging, last, None), int):
        return Const(getattr(logging, last))
    if name == "sys.argv":
        return foreign("list")
    return None


BUILTINS = {}


def builtin(name):
    if name not in vars(builtins):
        return None
    if name not in BUILTINS:
        if name in TYPES:
            BUILTINS[name] = NATIVE[name]
        elif name in ("Ellipsis", "__debug__"):
            BUILTINS[name] = Const(getattr(builtins, name))
        elif name.startswith("__") and name not in ("__import__", "__build_class__"):
            return None
        else:
            BUILTINS[name] = Extern("builtins." + name)
    return BUILTINS[name]


def built(run, inst, given):
    """A standard constructor may call methods that the project overrides."""
    for c in inst.cls.mro:
        names = BUILDING.get(c.name, "") if type(c) is Extern else ""
        if c.name == "collections.UserDict" and not given:
            continue
        for name in names.split():
            found, marks = run.locate(inst.cls, name)
            if marks or found is not None and type(found[0]) not in (Native, Extern):
                raise Stop("method called by a base constructor")


def external_member(base, name):
    host = HOST_BASES.get(base) or (unittest.TestCase if base.endswith("TestCase") else None)
    return host is not None and hasattr(host, name) and not hasattr(object, name)


# Calls that cannot be the one an expected failure waits for.
TOTAL = (
    "logging.",
    "os.path.exists",
    "os.path.isfile",
    "os.path.isdir",
    "os.path.join",
    "os.path.dirname",
    "os.path.basename",
    "os.path.abspath",
    "os.path.expanduser",
    "os.path.normpath",
    "os.path.splitext",
    "os.getcwd",
    "os.getpid",
    "os.getenv",
    "os.environ.get",
    "time.time",
    "time.monotonic",
    "time.perf_counter",
    "datetime.datetime.now",
    "datetime.datetime.utcnow",
    "uuid.uuid",
    "random.random",
    "random.uniform",
    "threading.",
    "io.StringIO",
    "io.BytesIO",
    "pathlib.Path",
    "unittest.mock",
    "warnings.",
    "argparse.ArgumentParser",
    "builtins.print",
    "builtins.str",
    "builtins.repr",
    "builtins.bool",
    "builtins.type",
)
PARTIAL = (
    "logging.config",
    "logging.handlers",
    "logging.FileHandler",
    "warnings.warn",
    "pathlib.Path.",
)
# Modeled operations that fail for some values of an undecided operand.
FAILING = frozenset(
    """json.loads builtins.chr builtins.ord builtins.min builtins.max method.index method.pop
    method.popitem method.remove method.decode method.encode method.format""".split()
)


# Functions that depend on nothing but their operands.
DETERMINED = tuple(
    """ast.literal_eval base64. binascii. codecs. collections. datetime. decimal. fractions. html.
    ipaddress. itertools. json. math. operator. re. shlex. statistics. string. struct. textwrap.
    time.strptime unicodedata. urllib.parse. uuid.UUID zlib. method. builtins.""".split()
)


# Operand types that these calls refuse, whatever the machine looks like.
REFUSED = {
    "io.StringIO": ("bytes", "int", "list", "dict"),
    "io.BytesIO": ("str", "int", "dict"),
    "os.path.exists": ("NoneType", "list", "dict"),
    "os.path.isfile": ("NoneType", "list", "dict"),
    "os.path.isdir": ("NoneType", "list", "dict"),
}


def determined(name):
    if total(name) or name in LASTING or name in ("builtins.hash", "builtins.dir"):
        return False
    return name.startswith(DETERMINED)


def total(detail):
    return detail.startswith(TOTAL) and not detail.startswith(PARTIAL)


# Facts about the machine. A complete path has to hold for either answer.
ENVIRONMENT = {"sys.maxsize": "int"} | dict.fromkeys(
    ("os.name", "os.sep", "os.path.sep", "os.pathsep", "os.linesep", "sys.platform"), "str"
)
# The sources parse as Python 3. Which minor release runs them is not recorded anywhere.
RELEASES = [(3, minor, micro, "final", 0) for minor in range(8, 40) for micro in (0, 50)]


def released(run, host, a, b, node):
    """Compare the running release with a literal. One run has one release."""

    def answer(release):
        left, right = (release[v.parts["cut"]] if type(v) is Wrapper else python(v) for v in (a, b))
        return host(left, right)

    try:
        answers = {answer(x) for x in run.releases}
    except (TypeError, ValueError):
        raise Stop("unsupported release check") from None
    if len(answers) == 1:
        return Const(answers.pop())
    out = foreign("bool")
    out.known["release"] = answer
    return out


# Methods that change a tracked container in place.
MUTATORS = frozenset(
    """append extend insert remove pop clear sort reverse add discard update setdefault popitem
    intersection_update difference_update symmetric_difference_update move_to_end __setitem__
    __delitem__ __iadd__ appendleft popleft extendleft rotate subtract""".split()
)


# Methods that only move their operands or whose rule asks for every special method itself.
EXACT = frozenset(
    """append appendleft extend extendleft clear reverse copy values items keys popitem sort join
    format send throw close __init__ __new__ __setattr__ __getattribute__ __next__""".split()
)
KEYED = frozenset("insert get setdefault pop __setitem__".split())  # the others are only stored
CONVERTED = frozenset(
    "int float complex bytes bytearray memoryview set frozenset dict range slice".split()
)
# Special methods that only a visible construct of the language runs.
EXPLICIT = frozenset(
    f"__{n}__"
    for n in """init new call post_init init_subclass set_name class_getitem prepare enter exit
    aenter aexit await aiter anext del main name file doc all version dict slots""".split()
)


def expected(kinds):
    """One exception an outside call could raise to satisfy the active expectation."""
    for kind in kinds.items if type(kinds) is Seq else [kinds]:
        if type(kind) is Klass and kind.node is None:
            value = Inst(kind)
            value.fields["args"] = Seq("tuple")
            return value
        if type(kind) is not Klass:
            return Unknown(kind.name if type(kind) is Extern else None)
    return None


def warned(kinds):
    """Can a warning that a filter turns into an exception satisfy this expectation?"""
    kinds = kinds.items if type(kinds) is Seq else [kinds]
    return any(
        type(kind) is not Klass or any(getattr(c, "native", None) == "Warning" for c in kind.mro)
        for kind in kinds
    )


def sequence(items):
    state = [0, list(items)]
    held = state[1]

    def pull():
        i, values = state
        if i >= len(values):
            return END
        state[0] += 1
        return values[i]
        yield

    return Iter(pull, held)


def counted(numbers):
    """Members of a range, made one at a time because a range may be very long."""
    state = iter(numbers)

    def pull():
        for i in state:
            return Const(i)
        return END
        yield

    return Iter(pull)


def make_set(kind, items, vague=False):
    out, seen = [], set()
    for x in items:
        k = key(x)
        if k is None or k not in seen:
            out.append(x)
            seen.add(k)
    # Members that may equal each other leave the size undecided.
    return Seq(kind, out, vague or int(None in seen and len(out) > 1))


# Class finishing and construction


def finish_class(run, cls, node):
    natives = {c.native for c in cls.mro if type(c) is Klass and c.native}
    names = {c.name for c in cls.mro if type(c) is Extern}
    cls.ns.setdefault("__doc__", NONE)
    if names & (ENUMS | GENERATED):
        run.inspect(cls)
    if "BaseException" in natives:
        cls.style = "exception"
    elif names & ENUMS:
        cls.style = "enum"
        cls.meta["flag"] = bool(names & {"enum.Flag", "enum.IntFlag"})
        cls.opaque |= cls.meta["flag"]  # combined members and their operators stay outside
        yield from enumerate_members(run, cls, names, natives, node)
    elif any(type(b) is Extern and b.name == "typing.NamedTuple" for b in cls.bases):
        fields = [(n, cls.ns.get(n)) for n, _ in cls.meta.get("annotations", []) if n]
        name_fields(cls, fields)
    elif names & {"typing.TypedDict", "typing_extensions.TypedDict"}:
        cls.style = "typeddict"
    elif any(name.endswith("TestCase") for name in names):
        cls.style = "testcase"


def enumerate_members(run, cls, names, natives, node):
    """Create the members in order, with the project hooks that Python runs for each of them."""
    members = cls.meta["members"] = []
    values = []
    mixed_in = names & {"enum.IntEnum", "enum.StrEnum", "enum.IntFlag"} or natives & {"int", "str"}
    for name, value in list(cls.ns.items()):
        hidden = name.startswith("__") or name.startswith("_") and name.endswith("_")
        if hidden or type(value) in (Func, Wrapper, Klass, Method):
            continue
        if type(value) is Unknown and value.kind == "enum.auto":
            value = yield from automatic(run, cls, name, values, names, node)
        values.append(value)
        args = Args(value.items if type(value) is Seq and value.kind == "tuple" else [value])
        new, init = run.find(cls, "__new__"), run.find(cls, "__init__")
        if new is not None and type(new[0]) is not Native:
            fn = new[0].parts["fn"] if type(new[0]) is Wrapper else new[0]
            member = yield from run.call(fn, Args([cls, *args]), {}, node, None)
            if type(member) is not Inst:
                raise Stop("untracked enum member")
        else:
            member = Inst(cls, (value if len(args) == 1 else Unknown()) if mixed_in else None)
        member.fields.setdefault("_value_", value)
        member.fields |= dict(name=Const(name), _name_=Const(name), value=member.fields["_value_"])
        if init is not None and type(init[0]) is Func:
            yield from run.call(Method(init[0], member), args, {}, node, None)
        value = member.fields["value"] = member.fields["_value_"]
        twin = [m for m in members if key(value) and key(m.fields["value"]) == key(value)]
        cls.ns[name] = twin[0] if twin else member
        single = type(value) is Const and type(value.value) is int and value.value.bit_count() == 1
        if not twin and (single or not cls.meta["flag"]):
            members.append(member)


def automatic(run, cls, name, values, names, node):
    """The value of `auto()`: a project hook or one of the three documented rules."""
    hook = run.find(cls, "_generate_next_value_")
    if hook is not None:
        fn = hook[0].parts["fn"] if type(hook[0]) is Wrapper else hook[0]
        args = Args([Const(name), Const(1), Const(len(values)), Seq("list", values)])
        return (yield from run.call(fn, args, {}, node, None))
    if "enum.StrEnum" in names:
        return Const(name.lower())
    if not all(type(v) is Const and type(v.value) is int for v in values):
        return Unknown()
    last = max((v.value for v in values), default=0)
    return Const(1 << last.bit_length() if cls.meta["flag"] else last + 1)


def name_fields(cls, fields):
    """Members that every generated tuple class has."""
    cls.style = "namedtuple"
    cls.meta["fields"] = fields
    cls.meta["frozen"] = True
    if cls.ns.get("__doc__", NONE) is NONE:
        cls.ns["__doc__"] = foreign("str")
    cls.ns["_fields"] = Seq("tuple", [Const(n) for n, _ in fields])
    for name in ("_replace", "_asdict"):
        cls.ns[name] = Wrapper("unbound", cls=cls, name=name)
    cls.ns["_make"] = Wrapper("classmethod", fn=Wrapper("unbound", cls=cls, name="_make"))


def dataclass(run, cls, kw):
    run.observe(run.side.shaped.get(id(cls.node)))
    fields = {}
    late = truthy(kw.get("kw_only"))
    for c in reversed(cls.mro):
        if type(c) is Klass and "fields" in c.meta and c is not cls:
            fields |= {f[0]: f for f in c.meta["fields"]}
    for name, stmt in cls.meta.get("annotations", []):
        note = ast.unparse(stmt.annotation) if name else ""
        if note.rpartition(".")[2] == "KW_ONLY":
            late = True
            continue
        if name is None or "ClassVar" in note:
            continue
        default = cls.ns.get(name)
        init, factory, named_only, compared = True, None, late, True
        if type(default) is Wrapper and default.kind == "field":
            options = default.parts["kw"]
            init = truthy(options.get("init", TRUE))
            named_only = truthy(options.get("kw_only", Const(late)))
            compared = truthy(options.get("compare", TRUE))
            factory = options.get("default_factory")
            default = options.get("default")
            if default is None:
                cls.ns.pop(name, None)
            else:
                cls.ns[name] = default
        mark = cls.taint.get(name)
        only = "InitVar" in note
        fields[name] = (name, default, factory, init, mark, only, named_only, compared and not only)
    cls.style = "dataclass"
    cls.meta["fields"] = sorted(fields.values(), key=lambda x: x[6])
    if truthy(kw.get("slots")):
        cls.ns["__slots__"] = Seq("tuple", [Const(n) for n in fields])
    if cls.ns.get("__doc__", NONE) is NONE:
        cls.ns["__doc__"] = foreign("str")
    cls.meta["init"] = truthy(kw.get("init", TRUE))
    cls.meta["eq"] = truthy(kw.get("eq", TRUE))
    cls.meta["frozen"] = truthy(kw.get("frozen"))
    cls.meta["order"] = truthy(kw.get("order", FALSE))
    return cls


# Names that the runtime gives to a class, a member or an instance of any project class.
RUNTIME = frozenset(
    """__weakref__ __annotations__ __annotate__ __annotate_func__ __firstlineno__ __origin__
    __args__ __static_attributes__ __type_params__ __orig_bases__ __orig_class__ __objclass__
    __replace__ _name_ _value_ _sort_order_""".split()
)
# One class of each generator, whose other names need no line of source either.
MADE = {
    "dataclass": dataclasses.make_dataclass("Made", ()),
    "enum": enum.Enum("Made", "_"),
    "namedtuple": collections.namedtuple("Made", ()),
    "typeddict": typing.TypedDict("Made", {}),
}
# Library objects with a fixed set of names.
PLAINLY = {"partial": partial(len), "property": property(), "range": range(0)}
CACHED = lru_cache(len)


def places(cls):
    """Names that a class answers with a descriptor of its slots or tuple members."""
    if cls.style == "namedtuple":
        return {name for name, _ in cls.meta["fields"]}
    try:
        slots = python(cls.ns.get("__slots__", EMPTY))
    except ValueError:
        raise Stop("untracked slots") from None
    slots = [slots] if isinstance(slots, str) else slots
    return {private(name, cls.name.lstrip("_")) for name in slots}


def provides(v, name):
    """Can the runtime or a class generator give this name without a line of source?"""
    cls = v if type(v) is Klass else v.cls
    hosts = [MADE[c.style] for c in cls.mro if type(c) is Klass and c.style in MADE]
    if any(type(c) is Extern for c in cls.mro):
        hosts.append(typing.SupportsAbs)
    return name in RUNTIME or any(
        hasattr(host, name) and (cls is v or not hasattr(type(host), name)) for host in hosts
    )


def truthy(option):
    """A literal class option. Anything computed is refused."""
    if option is not None and type(option) is not Const:
        raise Stop("dynamic class option")
    return option is not None and bool(option.value)


def generated(run, cls):
    """The class whose generated constructor runs. None when an ordinary one comes first."""
    for c in cls.mro:
        if type(c) is not Klass:
            if c.name not in CLEAR_BASES or external_member(c.name, "__init__"):
                return None
            continue
        if "__init__" in c.ns:
            return None
        if c.style in ("dataclass", "namedtuple") and c.meta.get("init", True) and c.meta["fields"]:
            return c
    return None


def bare(cls):
    """Has the constructor of `object`, which takes no arguments."""
    return all(
        c.native in (None, "object") if type(c) is Klass else c.name in INERT_BASES for c in cls.mro
    )


def prepare(run, inst, args, kw, node):
    """What the `__new__` of a builtin base stores. The `__init__` of a mutable one fills it."""
    kind = next((c.native for c in inst.cls.mro if type(c) is Klass and c.native), "object")
    if inst.cls.style == "exception":
        inst.fields["args"] = Seq("tuple", args)
    elif kind in ("dict", "list", "set"):
        inst.data = Map() if kind == "dict" else Seq(kind)
    elif kind in ("tuple", "frozenset", "str", "bytes", "int", "float", "complex"):
        inst.data = yield from convert(run, NATIVE[kind], args, kw, node, None)
    elif kind != "object":
        raise Stop(f"subclass of {kind}")


def construct(run, cls, args, kw, node, f):
    """Documented constructors with generated bodies. None means the ordinary protocol."""
    if cls.style == "enum":
        if len(args) != 1 or kw or getattr(args, "loose", False):
            raise Stop("dynamic enum class")
        wanted = args[0]
        if type(wanted) is Inst and wanted.cls is cls:
            return wanted
        open_ended = cls.meta["flag"]
        for m in cls.meta["members"]:
            out = yield from run.compare(ast.Eq(), m.fields["value"], wanted, node)
            truth = yield from run.truth(out, node)
            if truth:
                return m
            open_ended |= truth is None
        if open_ended:
            run.expose(cls, "undecided enum value")
            run.assume("opaque", "enum lookup", node)
            return Unknown()
        hook = run.find(cls, "_missing_")
        out = NONE
        if hook is not None:
            fn = hook[0].parts["fn"] if type(hook[0]) is Wrapper else hook[0]
            out = yield from run.call(fn, Args([cls, wanted]), {}, node, f)
        if type(out) is Const:
            run.throw("ValueError" if out.value is None else "TypeError", node)
        return out
    if cls.style == "typeddict":
        return (yield from convert(run, NATIVE["dict"], args, kw, node, f))
    owner = generated(run, cls)
    if owner is None:
        return None
    if getattr(args, "loose", False):
        raise Stop("dynamic call arguments")
    inst = Inst(cls)
    fields = owner.meta["fields"]
    if owner.style == "namedtuple":
        values = list(args)
        for name, default in fields[len(args) :]:
            if name in kw:
                values.append(kw[name])
            elif default is not None:
                values.append(default)
            else:
                run.throw("TypeError", node)
        if len(values) != len(fields) or not kw.keys() <= {n for n, _ in fields[len(args) :]}:
            run.throw("TypeError", node)
        inst.fields = dict(zip([n for n, _ in fields], values, strict=True))
        inst.data = Seq("tuple", values)
        return inst
    pending = list(args)
    kw = dict(kw)
    late = []
    for name, default, factory, init, mark, only, named_only, _ in fields:
        if init and pending and not named_only:
            value = pending.pop(0)
            if name in kw:
                run.throw("TypeError", node)
        elif init and name in kw:
            value = kw.pop(name)
        elif factory is not None:
            if mark is not None:
                run.hit(mark)
            value = yield from run.call(factory, Args(), {}, node, f)
        elif default is not None:
            if mark is not None:
                run.hit(mark)
            value = default
        elif not init:
            continue
        else:
            run.throw("TypeError", node)
        if only:
            late.append(value)
        else:
            inst.fields[name] = value
    if pending or kw:
        run.throw("TypeError", node)
    yield from run.ask(inst, "__post_init__", late, node)
    return inst


# Builtin type calls


def number(run, cls, args, node):
    host = TYPES[cls.native]
    if cls.native == "int" and len(args) > 1:
        args = [args[0], (yield from integer(run, args[1], node))]
    v = args[0] if args else Const(host())
    if type(v) is Inst:
        hooks = dict(int=("__int__",), float=("__float__",)).get(
            cls.native, ("__complex__", "__float__")
        )
        for name in (*hooks, "__index__"):
            out = yield from run.ask(v, name, [], node)
            if out is not MISSING:
                return out if name == hooks[0] else (yield from number(run, cls, [out], node))
        if v.data is None and not (v.cls.opaque or v.open):
            run.throw("TypeError", node)
        v = run.data(v)
    if type(v) is Const and all(type(x) is Const for x in args[1:]):
        if isinstance(v.value, (str, bytes)) and len(v.value) > 300:
            return Unknown(cls.native)
        if isinstance(v.value, int) and v.value.bit_length() > 1000:
            raise Stop("large number")
        try:
            return lift(host(v.value, *[x.value for x in args[1:]]))
        except (TypeError, ValueError, OverflowError) as exc:
            run.throw(type(exc).__name__, node)
    if typename(v) in ("list", "tuple", "dict", "set", "function", "NoneType"):
        run.throw("TypeError", node)
    if typename(v) not in ("int", "bool", cls.native):
        run.unsure(v, "__int__", "__float__", "__index__")
        if type(v) is Inst:
            run.expose(v, "number")
        run.assume("opaque", f"builtins.{cls.native}", node)
    return Unknown(cls.native)


def shuffled(items):
    """A set gives its members in an order that the source does not decide."""
    if type(items) is Seq and items.kind in ("set", "frozenset") and len(items.items) > 1:
        kinds = {typename(x) for x in items.items}
        kind = kinds.pop() if len(kinds) == 1 else None
        make = foreign if plain(drawn(items.items)) else Unknown
        return [make(kind) for _ in items.items]
    return items.items


def integer(run, v, node):
    """What operator.index gives for a project object. Other values stay as they are."""
    if type(v) is Inst:
        out = yield from run.ask(v, "__index__", [], node)
        if out is not MISSING:
            return out
        if v.data is None and not (v.cls.opaque or v.open):
            run.throw("TypeError", node)
    return run.data(v)


def hinted(run, v, node):
    """Collect like list(), which asks a project object for its iterator and then its length."""
    if type(v) is Inst:
        it = v if v.data is not None else (yield from run.iter(v, node))
        for name in ("__len__", "__length_hint__"):
            if (yield from run.hint(v, name, node)) is not MISSING:
                break
        v = it
    return (yield from run.collect(v, node))


def hashing(run, v, node):
    """Call what hash() calls. Mutable containers fail and a tuple hashes its members."""
    if type(v) is Inst:
        out = yield from run.ask(v, "__hash__", [], node)
        if out is not MISSING:
            return out
        owner = next((c for c in v.cls.mro if type(c) is Klass and c.style == "dataclass"), None)
        if owner is not None and owner.meta.get("frozen"):
            for x in v.fields.values():
                yield from hashing(run, x, node)
        elif owner is not None or any(type(c) is Klass and "__eq__" in c.ns for c in v.cls.mro):
            run.throw("TypeError", node)
        v = run.data(v)
    if typename(v) in UNHASHABLE:
        run.throw("TypeError", node)
    for x in v.items if type(v) is Seq else ():
        yield from hashing(run, x, node)
    run.unsure(v, "__hash__")
    return Unknown("int")


def platform_error(code):
    """OSError picks the subclass that belongs to its error number."""
    if type(code) is Extern and code.name.startswith("errno."):
        code = Const(getattr(errno, code.name[6:], None))
    if type(code) is not Const:
        raise Stop("undecided error number")
    return NATIVE[type(OSError(code.value, "")).__name__]


def convert(run, cls, args, kw, node, f):
    name = cls.native
    if getattr(args, "loose", False) and "BaseException" not in [c.native for c in cls.mro]:
        raise Stop("dynamic call arguments")
    if "BaseException" in [c.native for c in cls.mro]:
        if name == "OSError" and 2 <= len(args) <= 5:
            cls = platform_error(args[0])
        inst = Inst(cls)
        inst.fields["args"] = Seq("tuple", args, int(getattr(args, "loose", False)))
        for k, v in kw.items():
            inst.fields[k] = v
        return inst
    if name == "object":
        if args or kw:
            run.throw("TypeError", node)
        return Inst(cls)
    if name == "bool":
        if not args:
            return FALSE
        truth = yield from run.truth(args[0], node)
        if truth is None:
            link = (args[0], "truth", True) if type(args[0]) is Unknown else None
            return Unknown("bool", link)
        return Const(truth)
    if name in ("int", "float", "complex"):
        if kw and name == "complex":
            return Unknown(name)
        if kw and (name == "float" or not args or kw.keys() != {"base"}):
            run.throw("TypeError", node)
        return (yield from number(run, cls, [*args, *kw.values()], node))
    if name == "str":
        if len(args) == 1 and not kw:
            return (yield from run.text(args[0], "__str__", node))
        if args and type(args[0]) is Const:
            if not isinstance(args[0].value, bytes):
                run.throw("TypeError", node)
            return (yield from run.native(args[0], "decode", Args(args[1:]), kw, node, f))
        return Unknown("str") if args or kw else Const("")
    if name == "bytes" and len(args) == 1 and not kw and operation_folding.constant(args):
        value = python(args[0])
        if not isinstance(value, (set, frozenset)) and (type(value) is not int or value < 1000):
            try:
                return lift(bytes(value))
            except (TypeError, ValueError) as exc:
                run.throw(type(exc).__name__, node)
    if name in ("bytes", "bytearray", "memoryview"):
        if args and type(args[0]) is Inst:
            out = yield from run.ask(args[0], "__bytes__", [], node)
            if out is not MISSING:
                return out
            run.expose(args[0], name)
        elif args and type(args[0]) in (Seq, Gen, Iter):
            items = yield from run.collect(args[0], node)
            if not all(type(x) is Const and x.value in range(256) for x in items.items):
                run.assume("opaque", f"builtins.{name}", node)
        elif args and not (type(args[0]) is Const and isinstance(args[0].value, (int, bytes))):
            if type(args[0]) is Const and len(args) == 1 and not kw:
                run.throw("TypeError", node)
            run.assume("opaque", f"builtins.{name}", node)
        return Unknown(name)
    if name == "type":
        if len(args) == 1:
            return run.type(args[0])
        if len(args) == 3 and type(args[0]) is Const and type(args[1]) is Seq:
            out = Klass(args[0].value, args[1].items, module=f.module if f else None)
            run.linearize(out)
            if type(args[2]) is not Map or args[2].open:
                raise Stop("dynamic class namespace")
            out.ns = {k.value: v for k, v in args[2].items.values() if type(k) is Const}
            hooks = any(type(c) is Klass and "__init_subclass__" in c.ns for c in out.mro[1:])
            if hooks or any(type(v) is Inst for v in out.ns.values()):
                raise Stop("dynamic class hooks")
            yield from finish_class(run, out, node)
            return out
        raise Stop("dynamic class creation")
    if name in ("list", "tuple", "set", "frozenset"):
        if not args:
            return Seq(name)
        v = args[0]
        if type(v) is Unknown and v.kind in ("int", "float", "bool", "NoneType"):
            run.throw("TypeError", node)
        if name in ("set", "frozenset"):
            items = yield from run.collect(v, node)
            for x in items.items:
                yield from hashing(run, x, node)
            run.hashed(*items.items)
            return make_set(name, items.items, items.open)
        items = yield from hinted(run, v, node)
        return Seq(name, shuffled(items), items.open)
    if name == "dict":
        out = Map()
        yield from update(run, out, args, kw, node)
        return out
    if name == "range":
        bounds = []
        for x in args:
            bounds.append((yield from integer(run, x, node)))
        args = bounds
        if all(type(x) is Const and isinstance(x.value, int) for x in args) and args:
            try:
                return Wrapper("range", range=range(*[x.value for x in args]))
            except ValueError:
                run.throw("ValueError", node)
        if any(typename(x) in ("str", "float", "NoneType", "list") for x in args):
            run.throw("TypeError", node)
        return Vague("int")
    if name in ("staticmethod", "classmethod"):
        return Wrapper(name, fn=args[0])
    if name == "property":
        names = ("fget", "fset", "fdel")
        parts = dict(zip(names, args, strict=False)) | {k: v for k, v in kw.items() if k in names}
        return Wrapper("property", **parts)
    if name == "enumerate":
        start = args[1] if len(args) > 1 else kw.get("start", Const(0))
        start = yield from integer(run, start, node)
        it = yield from run.iter(args[0], node)
        if type(it) is Vague:
            return Vague(None, it.outside)
        state, mark = [start.value if type(start) is Const else None], next(CLOCK)

        def pull():
            v = yield from run.pull(it, node)
            if v is END:
                return END
            if run.open_since(mark):
                state[0] = None
            i = Unknown("int") if state[0] is None else Const(state[0])
            if state[0] is not None:
                state[0] += 1
            return Seq("tuple", [i, v])

        return Iter(pull, [it])
    if name == "zip":
        its = []
        for a in args:
            its.append((yield from run.iter(a, node)))
        if any(type(i) is Vague for i in its):
            return Vague(None, all(type(i) is Vague and i.outside for i in its))

        if "strict" in kw:
            run.since("zip(strict=)", "TypeError", node)
        strict = yield from run.truth(kw.get("strict", FALSE), node)
        if strict is None:
            raise Stop("undecided strict pairing")

        def pull():
            out = []
            for i in its:
                v = yield from run.next(i, node)
                if v is END and strict:
                    for other in its[1:] if not out else ():
                        out.append((yield from run.next(other, node)))
                    if any(x is not END for x in out):
                        run.throw("ValueError", node)
                if v is END:
                    return END
                out.append(v)
            return Seq("tuple", out) if its else END

        return Iter(pull, its)
    if name in ("map", "filter"):
        if len(args) < 2:
            run.throw("TypeError", node)
        fn = args[0]
        its = []
        for a in args[1:]:
            its.append((yield from run.iter(a, node)))
        if any(type(i) is Vague for i in its):
            if type(fn) in (Func, Method):
                raise Stop("untracked callback iteration")
            return Vague(None, plain(fn) and all(type(i) is Vague and i.outside for i in its))

        def pull():
            while True:
                values = Args()
                for i in its:
                    v = yield from (run.pull if len(its) == 1 else run.next)(i, node)
                    if v is END:
                        return END
                    values.append(v)
                if name == "map":
                    return (yield from run.call(fn, values, {}, node, f))
                out = values[0]
                if not (type(fn) is Const and fn.value is None):
                    out = yield from run.call(fn, values, {}, node, f)
                truth = yield from run.truth(out, node)
                if truth is None:
                    truth = run.choose("filter") == 0
                if truth:
                    return values[0]

        return Iter(pull, [fn, *its])
    if name == "reversed":
        v = run.data(args[0])
        if type(v) in (Gen, Iter, Func) or type(v) is Seq and v.kind in ("set", "frozenset"):
            run.throw("TypeError", node)
        if type(v) is Inst:
            if run.find(v.cls, "__getitem__") and not run.find(v.cls, "__reversed__"):
                raise Stop("legacy sequence iteration")
            return (yield from run.special(v, "__reversed__", [], node))
        if type(v) is Wrapper and v.kind == "range":
            return counted(v.parts["range"][::-1])
        items = yield from run.collect(v, node)
        return loose(items) if items.open else sequence(items.items[::-1])
    if name == "super":
        if len(args) != 2 or type(args[1]) not in (Inst, Klass) or type(args[0]) is not Klass:
            raise Stop("unresolved super receiver")
        from scripts.operation_values import Super

        return Super(args[0], args[1])
    if name == "slice" and not args:
        run.throw("TypeError", node)
    if name == "slice":
        items = [NONE, args[0], NONE] if len(args) == 1 else [*args, NONE][:3]
        return Wrapper("slice", items=items)
    return Unknown(name)


def update(run, out, args, kw, node):
    if args:
        v = run.data(args[0])
        if type(v) is Map:
            out.items |= v.items
            out.open |= v.open
        elif type(v) is Inst and run.find(v.cls, "keys") is not None:
            names = yield from run.special(v, "keys", [], node)
            names = yield from run.collect(names, node)
            out.open |= names.open
            for k in names.items:
                setitem(run, out, k, (yield from run.getitem(v, k, node)), node)
        elif type(v) is Inst and v.cls.opaque:
            run.expose(v, "mapping")
            run.assume("opaque", "iteration", node)
            forget(out, Unknown())
        elif type(v) is Unknown:
            run.unsure(v, "keys", "__iter__", "__getitem__")
            out.open |= OUTSIDE if plain(v) else 1
            forget(out) if out.items else None
        else:
            pairs = yield from run.collect(v, node)
            out.open |= pairs.open
            for p in pairs.items:
                p = yield from run.collect(p, node)
                if p.open:
                    forget(out, *p.items) if p.open == OUTSIDE else forget(out, Unknown())
                elif len(p.items) != 2:
                    run.throw("ValueError", node)
                else:
                    yield from hashing(run, p.items[0], node)
                    setitem(run, out, p.items[0], p.items[1], node)
    for k, v in kw.items():
        setitem(run, out, Const(k), v, node)


# Container access


def doubtful(run, kind, node):
    """A lookup that may miss. Where the project catches errors, a reach proof tries both ways."""
    run.assume("opaque", "undecided member", node)
    if not run.wary and (run.catching or run.expecting) and run.choose("missing member") == 1:
        run.throw(kind, node)


def misplaced(index):
    """No list or deque takes this as a position."""
    return typename(index) in SAMPLES.keys() - {"int", "bool"}


def getitem(run, v, index, node):
    t = type(v)
    if t is Wrapper and v.kind == "version":
        try:
            if type(index) is Wrapper and index.kind == "slice":
                bounds = slice(*[python(x) for x in index.parts["items"]])
                if v.parts["cut"] == slice(None):
                    return Wrapper("version", cut=bounds)
            elif v.parts["cut"] == slice(None):
                found = {x[python(index)] for x in run.releases}
                return Const(3) if found == {3} else Wrapper("version", cut=python(index))
        except (ValueError, TypeError, IndexError):
            pass
        return foreign()
    if t is Map:
        k = key(index)
        if k is not None and k in v.items:
            return v.items[k][1]
        run.hashed(index)
        if v.factory is not None and (v.open or k is None):
            run.expose(v.factory, "undecided key")
        if v.open:
            run.assume("opaque", "subscript", node)
            if v.factory is None and v.kind != "collections.Counter":
                doubtful(run, "KeyError", node)
            return drawn(() if k is not None else members(v), v.open)
        if k is None:
            present = yield from run.contains(v, index, node)
            if present is None and type(index) is Unknown:
                # A reach proof lets operations on undecided values succeed.
                present = not (run.wary or run.catching or run.expecting) or None
            if present is None:
                present = run.choose("missing key") == 0
            if present:
                return drawn(members(v))
            if v.factory is None and v.kind != "collections.Counter":
                run.throw("KeyError", node, index)
            return Unknown()
        if v.factory is not None:
            run.wrote(v)
            value = yield from run.call(v.factory, Args(), {}, node, None)
            v.items[k] = (index, value)
            return value
        if v.kind == "collections.Counter":
            return Const(0)
        run.throw("KeyError", node, index)
    host = None
    if t is Const and isinstance(v.value, re.Match):
        out = operation_folding.method(run, v, "__getitem__", [index], {}, node)
        return foreign() if out is None else out
    if t is Const and isinstance(v.value, tuple):
        v, t = lift(tuple(v.value)), Seq
    if t is Seq:
        cut = type(index) is Wrapper and index.kind == "slice"
        if v.kind not in ("list", "tuple") and (v.kind != "collections.deque" or cut):
            run.throw("TypeError", node)
        host = v.items
    elif t is Const and isinstance(v.value, (str, bytes)):
        host = v.value
    elif t is Wrapper and v.kind == "range":
        host = v.parts["range"]
    if host is not None:
        if type(index) is Inst:
            index = yield from integer(run, index, node)
        if type(index) is Wrapper and index.kind == "slice":
            bounds = []
            for x in index.parts["items"]:
                bounds.append((yield from integer(run, x, node)))
            try:
                cut = slice(*[python(x) for x in bounds])
            except ValueError:
                return mixed(typename(v) or "list", v)
            if t is Seq and v.open:
                return mixed(v.kind, v)
            try:
                out = host[cut]
            except (TypeError, ValueError) as exc:
                run.throw(type(exc).__name__, node)
            if t is Wrapper:
                return Wrapper("range", range=out)
            return Const(out) if t is Const else Seq(v.kind, out)
        if type(index) is Const and isinstance(index.value, int):
            if t is Seq and v.open:
                run.assume("opaque", "subscript", node)
                return drawn(v.items, v.open)
            try:
                out = host[index.value]
            except IndexError:
                run.throw("IndexError", node)
            return out if t is Seq else Const(out)
        if typename(index) in ("str", "NoneType", "tuple", "list", "float"):
            run.throw("TypeError", node)
        run.assume("opaque", "subscript", node)
        if t is Const and isinstance(v.value, str):
            return Unknown("str")
        return drawn(host, v.open) if t is Seq else foreign()
    if t is Extern and v.name == "os.environ":
        run.assume("external", "environment lookup", node)
        run.assume("opaque", "subscript", node)
        return foreign("str")
    if t is Extern:
        return v
    if t is Host:
        return Unknown()
    if t is Mock:
        return special(run, v, "__getitem__", node)
    if t is Wrapper and v.kind == "unbound":
        return v
    if t in (Const, Func, Method):
        run.throw("TypeError", node)
    if t is Unknown and v.kind in ("int", "float", "bool", "NoneType"):
        run.throw("TypeError", node)
    run.unsure(v, "__getitem__", "__missing__", "__class_getitem__")
    run.expose(index, "subscript")
    run.assume("opaque", "subscript", node)
    if t is Unknown and v.kind == "str":
        return Unknown("str")
    return foreign() if plain(v) else Unknown()


def setitem(run, v, index, value, node):
    if type(v) is Map:
        run.hashed(index)
        k = key(index)
        if k is None:
            if typename(index) in ("list", "dict", "set"):
                run.throw("TypeError", node)
            forget(v, index, value)  # it may have replaced any of them
            return
        if len(v.items) >= LIMITS["items"] and k not in v.items:
            raise Stop("container limit")
        v.items[k] = (v.items[k][0] if k in v.items else index, value)
    elif type(v) is Seq and v.kind in ("list", "collections.deque"):
        if misplaced(index) or type(index) is Wrapper and v.kind != "list":
            run.throw("TypeError", node)
        if type(index) is Const and isinstance(index.value, int) and not v.open:
            try:
                v.items[index.value] = value
            except IndexError:
                run.throw("IndexError", node)
        else:
            forget(v, value)
    elif type(v) in (Const, Seq):
        run.throw("TypeError", node)


# Methods of builtin values

TEXT_METHODS = frozenset(
    """upper lower strip lstrip rstrip split rsplit splitlines join replace startswith endswith find
    rfind index rindex count title capitalize casefold swapcase isdigit isalpha isalnum isspace
    isupper islower isnumeric isidentifier isdecimal istitle partition rpartition removeprefix
    removesuffix encode decode zfill ljust rjust center hex bit_length is_integer conjugate
    as_integer_ratio __len__ __contains__ __eq__ __add__ expandtabs""".split()
)
RESULTS = {
    "str": dict.fromkeys(
        """upper lower strip lstrip rstrip join replace title capitalize casefold swapcase zfill
        ljust rjust center removeprefix removesuffix format expandtabs translate""".split(),
        "str",
    )
    | dict.fromkeys(
        """startswith endswith isdigit isalpha isalnum isspace isupper islower isnumeric
        isidentifier isdecimal istitle""".split(),
        "bool",
    )
    | dict.fromkeys(("find", "rfind", "index", "rindex", "count"), "int")
    | dict(encode="bytes"),
    "bytes": dict(decode="str", hex="str"),
    "io.StringIO": dict(getvalue="str", read="str"),
    "datetime.datetime": dict(isoformat="str", strftime="str", timestamp="float"),
    "datetime.date": dict(isoformat="str", strftime="str"),
    "dict": dict(copy="dict"),
    "pathlib.PosixPath": dict.fromkeys(
        """absolute resolve expanduser joinpath with_suffix with_name with_stem relative_to
        rename replace readlink""".split(),
        "pathlib.PosixPath",
    )
    | dict.fromkeys("exists is_file is_dir is_absolute is_symlink match samefile".split(), "bool")
    | dict(read_text="str", read_bytes="bytes", as_posix="str", open="file", write_text="int"),
}
DATA = {
    "pathlib.PosixPath": dict(
        parent="pathlib.PosixPath", name="str", stem="str", suffix="str", parts="tuple"
    ),
    "datetime.datetime": dict.fromkeys(
        "year month day hour minute second microsecond".split(), "int"
    ),
    "datetime.date": dict.fromkeys("year month day".split(), "int"),
    "datetime.timedelta": dict.fromkeys("days seconds microseconds".split(), "int"),
}
COMMON_CODECS = {"utf-8", "utf8", "ascii", "latin-1", "latin1", "iso-8859-1", "UTF-8", "utf-16"}


def result(v, name):
    """The certain type of a method result on an undecided value."""
    if typename(v) == "re.Pattern" and name == "sub" and type(v) is Const:
        return type(v.value.pattern).__name__
    if v.kind == "file" if type(v) is Unknown else False:
        return v.known.get("reads") if name in ("read", "readline") else None
    return RESULTS.get(typename(v), {}).get(name)


def literal(run, v, name, args, kw, node):
    """A side-effect-free method on a bounded literal. Host text is data, not code."""
    try:
        values = [python(a) for a in args]
        options = {k: python(x) for k, x in kw.items()}
    except ValueError:
        for a in (*args, *kw.values()):
            if type(a) is Inst:
                run.expose(a, name)
        return Unknown(RESULTS.get(typename(v), {}).get(name))
    if name in ("zfill", "ljust", "rjust", "center", "expandtabs"):
        if any(isinstance(x, int) and x > 1000 for x in [*values, *options.values()]):
            return Unknown("str")
    if name in ("encode", "decode"):
        codecs = {x for x in [*values, *options.values()] if x not in ("strict", "ignore")}
        if not codecs <= COMMON_CODECS:
            return Unknown("bytes" if name == "encode" else "str")
    if (
        name in ("replace", "join")
        and sum(len(x) for x in [v.value, *values] if hasattr(x, "__len__")) > LIMITS["text"] // 4
    ):
        return Unknown("str")
    try:
        return lift(getattr(v.value, name)(*values, **options))
    except (TypeError, ValueError, UnicodeError, IndexError, KeyError) as exc:
        kind = type(exc).__name__
        run.throw(kind if kind in NATIVE else "ValueError", node)


COMPARED = dict(
    __eq__=ast.Eq, __ne__=ast.NotEq, __lt__=ast.Lt, __le__=ast.LtE, __gt__=ast.Gt, __ge__=ast.GtE
)


INPLACE = dict(
    __iadd__=ast.Add,
    __isub__=ast.Sub,
    __imul__=ast.Mult,
    __ior__=ast.BitOr,
    __iand__=ast.BitAnd,
    __ixor__=ast.BitXor,
)
# Methods of tracked containers without a rule. Every other one may change its container.
READERS = frozenset(
    """index count get copy keys values items most_common elements total fromkeys union difference
    intersection symmetric_difference isdisjoint issubset issuperset __add__ __radd__ __mul__
    __rmul__ __or__ __ror__ __and__ __rand__ __sub__ __rsub__ __xor__ __rxor__ __repr__ __str__
    __format__ __hash__ __reversed__ __sizeof__ __dir__ __reduce__ __reduce_ex__""".split()
)


def unmodeled(name):
    if name not in READERS:
        raise Stop(f"unmodeled method {name}")
    return Unknown()


def native(run, v, name, args, kw, node, f):
    if type(v) is Inst:
        return (yield from instance_native(run, v, name, args, kw, node, f))
    t = type(v)
    if t in (Seq, Map) and name in INPLACE:
        if len(args) != 1 or typename(args[0]) != typename(v):
            raise Stop(f"unmodeled method {name}")
        return (yield from run.augment(v, INPLACE[name](), args[0], node))
    if name in ("__iter__", "__next__", "__len__", "__contains__", "__getitem__", "__setitem__"):
        if name == "__iter__":
            return (yield from run.iter(v, node))
        if name == "__next__":
            out = yield from run.once(v, node)
            if out is END:
                run.throw("StopIteration", node)
            return out
        if name == "__getitem__":
            return (yield from run.getitem(v, args[0], node))
        if name == "__setitem__":
            yield from run.setitem(v, args[0], args[1], node)
            return NONE
        if name == "__contains__":
            found = yield from run.contains(v, args[0], node)
            return Unknown("bool") if found is None else Const(found)
        return length(run, v, node)
    if name in COMPARED and len(args) == 1 and t in (Const, Seq, Map):
        if typename(args[0]) != typename(v):
            return Unknown()
        return (yield from run.compare(COMPARED[name](), v, args[0], node))
    if t is Const:
        if name in ("format", "format_map") and isinstance(v.value, str):
            box = args[0] if name == "format_map" else None
            return (yield from format_text(run, v.value, args, kw, box, node))
        if name in ("join", "extend") and args:
            items = yield from run.collect(args[0], node)
            if items.open:
                return Unknown(typename(v))
            for x in items.items:
                if typename(x) in ("int", "float", "NoneType", "list", "dict", "bool", "tuple"):
                    run.throw("TypeError", node)
            args = Args([Seq("list", shuffled(items))])
        if isinstance(v.value, tuple(tracked)):
            out = operation_folding.method(run, v, name, args, kw, node)
            if out is not None:
                return out
            run.assume("opaque", "method", node)
        elif name in TEXT_METHODS:
            return literal(run, v, name, args, kw, node)
        return foreign(result(v, name))
    if t is Seq:
        return (yield from sequence_method(run, v, name, args, kw, node, f))
    if t is Map:
        return (yield from mapping_method(run, v, name, args, kw, node, f))
    if t is Gen:
        return (yield from generator_method(run, v, name, args, node))
    run.escape(*args, *kw.values())
    if t is Unknown:
        run.unsure(v, name)
        run.changed(v)
        for a in (*args, *kw.values()):
            run.expose(a, f"untracked {name}")
        run.assume("opaque", "method", node)
        if v.kind not in SCALARS:
            run.stir()
        kind = result(v, name)
        return foreign(kind) if plain(v) else mixed(kind, v)
    return Unknown()


def instance_native(run, v, name, args, kw, node, f):
    if name == "__init__":
        if v.cls.style == "exception":
            v.fields["args"] = Seq("tuple", args)
        elif type(v.data) is Map:
            yield from update(run, v.data, args, kw, node)
        elif type(v.data) is Seq and v.data.kind in ("list", "set") and args:
            items = yield from convert(run, NATIVE[v.data.kind], args, kw, node, f)
            v.data.items, v.data.open = items.items, items.open
        return NONE
    if name in ("__setattr__", "__delattr__"):
        if type(args[0]) is not Const:
            raise Stop("dynamic attribute name")
        if name == "__setattr__":
            yield from run.setattr(v, args[0].value, args[1], node, custom=False)
        else:
            yield from run.delattr(v, args[0].value, node, custom=False)
        return NONE
    if name == "__getattribute__":
        return (yield from run.getattr(v, args[0].value, node))
    if name in ("__str__", "__repr__", "__format__"):
        own = v.cls.style == "exception" if v.data is None else typename(v.data) == "str"
        hook = "__str__" if name == "__format__" else "__repr__"
        out = (
            MISSING
            if name == "__repr__" or name == "__str__" and own
            else (yield from run.ask(v, hook, [], node))
        )
        if out is not MISSING:
            return out
        if v.data is None:
            return Unknown("str")
        return (yield from run.text(v.data, "__str__" if own else "__repr__", node))
    if name in ("__eq__", "__ne__") and v.data is None:
        return Extern("builtins.NotImplemented") if args and args[0] is not v else TRUE
    if name == "__hash__":
        return Unknown("int")
    if name == "_replace" and v.cls.style == "namedtuple":
        merged = v.fields | kw
        return (yield from run.construct(v.cls, Args(merged.values()), {}, node, f))
    if name == "_asdict" and v.cls.style == "namedtuple":
        return Map({key(Const(k)): (Const(k), x) for k, x in v.fields.items()})
    if v.data is not None:
        out = yield from native(run, v.data, name, args, kw, node, f)
        return v if out is v.data else out
    if name in ("with_traceback", "add_note"):
        return v
    return Unknown()


def length(run, v, node):
    if type(v) is Const:
        try:
            return Const(len(v.value))
        except TypeError:
            run.throw("TypeError", node)
    if type(v) in (Seq, Map):
        return Unknown("int") if v.open else Const(len(v.items))
    if type(v) is Wrapper and v.kind == "range":
        try:
            return Const(len(v.parts["range"]))
        except OverflowError:
            run.throw("OverflowError", node)
    if type(v) is Klass and v.style == "enum":
        return Const(len(v.meta["members"]))
    if type(v) is Mock:
        return special(run, v, "__len__", node, Const(0))
    if type(v) in (Func, Method, Klass, Gen, Iter) or typename(v) in ("int", "float", "NoneType"):
        run.throw("TypeError", node)
    return Unknown("int")


def ordering(run, items, kw, node, f):
    """The sort key of each member. Project key functions run once per member."""
    fn = kw.get("key", NONE)
    keys = []
    for x in items:
        plain_order = type(fn) is Const and fn.value is None
        keys.append(x if plain_order else (yield from run.call(fn, Args([x]), {}, node, f)))
    return keys


def sequence_method(run, v, name, args, kw, node, f):
    if v.kind in ("list", "collections.deque"):
        if name in ("appendleft", "extendleft", "popleft", "rotate"):
            return (yield from left_end(run, v, name, args, node))
        if name == "append":
            v.items.append(args[0])
            if len(v.items) > LIMITS["items"]:
                raise Stop("container limit")
            return NONE
        if name == "extend":
            items = yield from hinted(run, args[0], node)
            v.items += shuffled(items)
            v.open |= items.open
            return NONE
        if name == "clear":
            v.items, v.open = [], False
            return NONE
        if name in ("insert", "pop", "__delitem__") and args:
            args = Args([(yield from integer(run, args[0], node)), *args[1:]])
        if name in ("insert", "remove", "pop", "sort", "reverse", "__delitem__") and v.open:
            if type(kw.get("key")) not in (Const, type(None)):
                run.expose(kw["key"], "undecided order")
            out = drawn(v.items, v.open)
            if name == "insert":
                v.items.append(args[1])
            elif name not in ("sort", "reverse"):
                forget(v)
            return out if name == "pop" else NONE
        if name == "insert":
            if type(args[0]) is not Const:
                forget(v, args[1])
            else:
                v.items.insert(args[0].value, args[1])
            return NONE
        if name in ("pop", "__delitem__"):
            index = args[0] if args else Const(-1)
            if misplaced(index):
                run.throw("TypeError", node)
            if type(index) is not Const:
                doubtful(run, "IndexError", node)
                out = drawn(v.items, v.open)
                forget(v)
                return out
            try:
                out = v.items.pop(index.value)
            except (IndexError, TypeError) as exc:
                run.throw(type(exc).__name__, node)
            return out if name == "pop" else NONE
        if name == "remove":
            for i, x in enumerate(v.items):
                truth = yield from run.same(x, args[0], node)
                if truth is None:
                    doubtful(run, "ValueError", node)
                    forget(v)
                    return NONE
                if truth:
                    del v.items[i]
                    return NONE
            run.throw("ValueError", node)
        if name == "reverse":
            v.items.reverse()
            return NONE
        if name == "sort" and args:
            run.throw("TypeError", node)
        if name == "sort":
            out = yield from sort(run, v.items, kw, node, f)
            v.items = out
            return NONE
    if v.kind in ("set", "frozenset"):
        run.hashed(*args)
        for x in args if name in ("add", "discard", "remove") else ():
            if name == "add" or typename(x) != "set":
                yield from hashing(run, x, node)
        if name == "add":
            out = make_set("set", [*v.items, args[0]], v.open)
            v.items, v.open = out.items, out.open
            return NONE
        if name.removesuffix("_update") in SETS or name in ("update", *SUBSETS):
            return (yield from combine(run, v, name, args, node))
        if name in ("discard", "remove"):
            k, keys = key(args[0]), [key(x) for x in v.items]
            if k is None or None in keys:
                if name == "remove":
                    doubtful(run, "KeyError", node)
                forget(v)
            elif k in keys:
                del v.items[keys.index(k)]
            elif name == "remove" and not v.open:
                run.throw("KeyError", node, args[0])
            return NONE
        if name == "pop":
            if not v.items and not v.open:
                run.throw("KeyError", node)
            if len(v.items) == 1 and not v.open:
                return v.items.pop()
            out = drawn(v.items, v.open)
            forget(v)
            return out
        if name == "clear":
            v.items, v.open = [], False
            return NONE
    if name == "copy":
        return Seq(v.kind, v.items, v.open)
    if name in ("index", "count") and not v.open:
        total = 0
        if not all(type(a) is Const and isinstance(a.value, int) for a in args[1:]):
            return Unknown("int")
        bounds = [*(a.value for a in args[1:]), None][:2] if len(args) > 1 else [None, None]
        for i in range(*slice(*bounds).indices(len(v.items))):
            x = v.items[i]
            truth = yield from run.same(x, args[0], node)
            if truth is None:
                return Unknown("int")
            if truth and name == "index":
                return Const(i)
            total += bool(truth)
        if name == "index":
            run.throw("ValueError", node)
        return Const(total)
    if v.kind in TYPES and provided(v.kind, name) is MISSING:
        run.throw("AttributeError", node)
    return unmodeled(name)


SETS = ("union", "intersection", "difference", "symmetric_difference")
SUBSETS = ("issubset", "issuperset", "isdisjoint")


def combine(run, v, name, args, node):
    """Set operations. An undecidable member makes the result undecided."""
    base = "union" if name == "update" else name.removesuffix("_update")
    out = Seq(v.kind, v.items, v.open)
    for a in args:
        other = yield from run.collect(a, node)
        run.hashed(*other.items)
        mine, theirs = {key(x): x for x in out.items}, {key(x): x for x in other.items}
        vague = out.open or other.open or None in mine or None in theirs
        if name in SUBSETS:
            if vague:
                return Unknown("bool")
            if name == "isdisjoint":
                return Const(not mine.keys() & theirs.keys())
            small, large = (mine, theirs) if name == "issubset" else (theirs, mine)
            return Const(small.keys() <= large.keys())
        if base == "union":
            out = make_set(v.kind, [*out.items, *other.items], out.open | other.open)
        elif vague:
            out.open |= other.open
            forget(out, *other.items)
        else:
            both = mine | theirs
            keep = {
                "intersection": mine.keys() & theirs.keys(),
                "difference": mine.keys() - theirs.keys(),
                "symmetric_difference": mine.keys() ^ theirs.keys(),
            }[base]
            out = Seq(v.kind, [x for k, x in both.items() if k in keep])
    if name == base:
        return out
    v.items, v.open = out.items, out.open
    return NONE


def left_end(run, v, name, args, node):
    """Methods that only a deque has."""
    if v.kind == "list":
        run.throw("AttributeError", node)
    if name == "appendleft":
        v.items.insert(0, args[0])
    elif name == "extendleft":
        items = yield from run.collect(args[0], node)
        v.items[:0] = reversed(shuffled(items))
        v.open |= items.open
    elif name == "popleft" and v.open:
        out = drawn(v.items, v.open)
        forget(v)
        return out
    elif name == "popleft":
        if not v.items:
            run.throw("IndexError", node)
        return v.items.pop(0)
    else:
        v.items = [drawn(v.items, v.open) for _ in v.items]
    return NONE


def known(run, kw, names, node):
    """A builtin refuses a keyword that it does not have."""
    if not kw.keys() <= names:
        run.throw("TypeError", node)


def sort(run, items, kw, node, f):
    known(run, kw, {"key", "reverse"}, node)
    backwards = yield from run.truth(kw.get("reverse", FALSE), node)
    keys = yield from ordering(run, items, kw, node, f)
    if backwards is not None and all(type(k) is Const for k in keys):
        try:
            order = sorted(range(len(keys)), key=lambda i: keys[i].value, reverse=backwards)
        except TypeError:
            run.throw("TypeError", node)
        return [items[i] for i in order]
    if len(items) < 2:
        return list(items)
    try:
        hosts = [python(k) for k in keys]
    except ValueError:
        hosts = None
    if hosts is not None and backwards is not None:
        try:
            order = sorted(range(len(hosts)), key=lambda i: hosts[i], reverse=backwards)
        except TypeError:
            run.throw("TypeError", node)
        return [items[i] for i in order]
    later, earlier = (keys[0], keys[1]) if backwards else (keys[1], keys[0])
    out = yield from run.compare(ast.Lt(), later, earlier, node)
    truth = yield from run.truth(out, node)
    if len(items) == 2 and truth is not None and backwards is not None:
        return [items[1], items[0]] if truth else list(items)
    for x in keys:
        run.unsure(x, "__lt__", "__gt__")
        if type(x) is not Const:
            run.expose(x, "ordering")
    return [drawn(items) for _ in items]


PARTS = {
    "keys": lambda k, _: k,
    "values": lambda _, x: x,
    "items": lambda k, x: Seq("tuple", [k, x]),
}


def mapping_method(run, v, name, args, kw, node, f):
    if name in PARTS:
        return loose(v) if v.open else current(Seq(f"dict_{name}", source=(v, PARTS[name])))
    if name in ("get", "pop", "setdefault"):
        k = key(args[0])
        if name != "pop" or v.items:  # an empty dict answers before it needs the hash
            yield from hashing(run, args[0], node)
        run.hashed(args[0])
        default = args[1] if len(args) > 1 else kw.get("default")
        if k is not None and k in v.items:
            out = v.items[k][1]
            if name == "pop":
                del v.items[k]
            return out
        if k is None or v.open:
            if name == "pop" and default is None:
                doubtful(run, "KeyError", node)
            others = [*(() if k is not None else members(v)), *([default] if default else ())]
            out = drawn(others, v.open)
            if name == "setdefault" and k is not None:
                v.items[k] = (args[0], out)
            elif name != "get" and k is None:
                forget(v, *others)
            return out
        if name == "pop" and default is None:
            run.throw("KeyError", node, args[0])
        if name == "setdefault":
            v.items[k] = (args[0], default or NONE)
        return default if default is not None else NONE
    if v.kind == "collections.Counter" and name in ("update", "subtract"):
        yield from tally(run, v, name, args, kw, node)
        return NONE
    if name == "update":
        yield from update(run, v, args, kw, node)
        return NONE
    if name == "copy":
        return Map(v.items, v.open, v.factory, v.kind)
    if name == "clear":
        v.items, v.open = {}, False
        return NONE
    if name == "__delitem__":
        k = key(args[0])
        yield from hashing(run, args[0], node)
        run.hashed(args[0])
        if k in v.items:
            del v.items[k]
        elif k is None or v.open:
            doubtful(run, "KeyError", node)
            if k is None:
                forget(v)
        elif not v.open and v.kind != "collections.Counter":
            run.throw("KeyError", node, args[0])
        return NONE
    if name == "popitem":
        if not v.items:
            if v.open:
                return drawn((), v.open)
            run.throw("KeyError", node)
        if v.open:
            out = mixed("tuple", v)
            forget(v)
            return out
        k = list(v.items)[-1 if truthy((args or [kw.get("last", TRUE)])[0]) else 0]
        return Seq("tuple", v.items.pop(k))
    if name == "most_common":
        if v.open or args or not all(type(n) is Const for _, n in v.items.values()):
            return mixed("list", v)
        ranked = sorted(v.items.values(), key=lambda pair: pair[1].value, reverse=True)
        return Seq("list", [Seq("tuple", pair) for pair in ranked])
    if name == "move_to_end":
        k = key(args[0])
        if k is None or v.open:
            forget(v)
        elif k not in v.items:
            run.throw("KeyError", node, args[0])
        elif truthy((args[1:] or [kw.get("last", TRUE)])[0]):
            v.items[k] = v.items.pop(k)
        else:
            v.items = {k: v.items.pop(k)} | v.items
        return NONE
    return unmodeled(name)


def tally(run, v, name, args, kw, node):
    """Counter(), update() and subtract() change counts. They never replace them."""
    pairs, vague = [], 0
    if args and not (type(args[0]) is Const and args[0].value is None):
        box = run.data(args[0])
        if type(box) is Map:
            pairs, vague = list(box.items.values()), box.open
        else:
            box = yield from run.collect(box, node)
            pairs, vague = [(x, Const(1)) for x in box.items], box.open
    op = ast.Sub() if name == "subtract" else ast.Add()
    for k, n in [*pairs, *((Const(k), x) for k, x in kw.items())]:
        yield from hashing(run, k, node)
        run.hashed(k)
        if key(k) is None:
            forget(v, k)
            continue
        old = v.items.get(key(k), (k, Unknown("int") if v.open else Const(0)))[1]
        v.items[key(k)] = (k, (yield from run.binary(old, op, n, node)))
    if vague:
        v.open |= vague
        forget(v)


def generator_method(run, v, name, args, node):
    if name in ("send", "__next__", "asend", "__anext__"):
        if args and not v.started and not v.done and run.identical(args[0], NONE) is not True:
            if run.identical(args[0], NONE) is None:
                raise Stop("first value sent to a generator")
            run.throw("TypeError", node)
        state, value = run.resume(v, node, args[0] if args and v.started else None)
        if state == "return":
            run.throw("StopIteration", node, value)
        return value
    if name in ("close", "aclose"):
        run.close(v, node)
        return NONE
    if name == "throw":
        value = args[0]
        if type(value) is Klass:
            value = yield from run.call(value, Args(), {}, node, None)
        state, value = run.resume(v, node, error=Raised(value, node, run.path))
        if state == "return":
            run.throw("StopIteration", node, value)
        return value
    return Unknown()


# Text formatting on bounded literals

PERCENT = re.compile(r"%(?:\((.*?)\))?([-0 +#]*(?:\*|\d*)(?:\.(?:\*|\d*))?)[hlL]?(.?)", re.DOTALL)
STEP = re.compile(r"\.(\w+)|\[([^\]]+)\]")


def percent(run, a, b, node):
    """`template % values`. Every conversion calls the hook that Python calls, in order."""
    if type(b) is Wrapper:
        return Unknown(typename(a))
    single = type(b) is not Seq or b.kind != "tuple"
    items = [b] if single else list(b.items)
    text = a.value if type(a) is Const and isinstance(a.value, str) else None
    marks = list(PERCENT.finditer(text)) if text is not None else []
    if text is None or not single and b.open or any(re.search(r"\*|\d{4}", m[2]) for m in marks):
        for x in items:
            run.expose(x, "text formatting")
        run.assume("opaque", "text formatting", node)
        return Unknown(typename(a))
    values, named = [], False
    for m in marks:
        if m[3] == "%":
            continue
        if m[1] is not None:
            x, named = (yield from run.getitem(b, Const(m[1]), node)), True
        elif not items:
            run.throw("TypeError", node)
        else:
            x = items.pop(0)
        if m[3] in ("s", "r", "a"):
            hook = {"s": "__str__", "a": "__ascii__"}.get(m[3], "__repr__")
            x = yield from run.text(x, hook, node)
        elif m[3] != "c" and type(x) is not Const:
            host = "float" if m[3] in "eEfFgG" else "int"
            x = yield from number(run, NATIVE[host], [x], node)
        elif m[3] != "c" and isinstance(x.value, (str, bytes, type(None))):
            run.throw("TypeError", node)
        values.append(x)
    spare = not single or type(b) is Const or type(b) is Inst and not _has(run, b, "__getitem__")
    if items and not named and spare:
        run.throw("TypeError", node)
    if not all(type(x) is Const for x in values):
        return Unknown("str")
    kinds = dict.fromkeys("sra", "s")
    template = PERCENT.sub(
        lambda m: "%%" if m[3] == "%" else f"%{m[2]}{kinds.get(m[3], m[3])}", text
    )
    try:
        out = template % tuple(x.value for x in values)
    except (TypeError, ValueError, OverflowError) as exc:
        run.throw(type(exc).__name__, node)
    return Const(out) if len(out) <= LIMITS["text"] else Unknown("str")


def format_text(run, template, args, kw, box, node):
    """str.format and str.format_map. Fields are read, converted and formatted in order."""
    try:
        fields = list(string.Formatter().parse(template))
    except ValueError:
        run.throw("ValueError", node)
    out, count = [], 0
    firsts = [re.match(r"[^.\[]*", name)[0] for _, name, _, _ in fields if name is not None]
    if "" in firsts and any(x.isdigit() for x in firsts):
        raise Stop("mixed format fields")
    for before, name, spec, conversion in fields:
        out.append(Const(before))
        if name is None:
            continue
        first = re.match(r"[^.\[]*", name)[0]
        rest = STEP.findall(name[len(first) :])
        if (
            "{" in spec
            or "".join(f".{a}" if a else f"[{b}]" for a, b in rest) != name[len(first) :]
        ):
            raise Stop("nested format field")
        if box is not None:
            value = yield from run.getitem(box, Const(first), node)
        elif first == "" or first.isdigit():
            place = int(first) if first else count
            count += not first
            if place >= len(args):
                run.throw("IndexError", node)
            value = args[place]
        elif first not in kw:
            run.throw("KeyError", node, Const(first))
        else:
            value = kw[first]
        for attr, item in rest:
            if attr:
                value = yield from run.getattr(value, attr, node)
            else:
                item = Const(int(item) if item.isdigit() else item)
                value = yield from run.getitem(value, item, node)
        if conversion:
            hook = {"s": "__str__", "a": "__ascii__"}.get(conversion, "__repr__")
            value = yield from run.text(value, hook, node)
        out.append((yield from field_text(run, value, Const(spec), node)))
    if not all(type(x) is Const and isinstance(x.value, str) for x in out):
        return Unknown("str")
    text = "".join(x.value for x in out)
    return Const(text) if len(text) <= LIMITS["text"] else Unknown("str")


def field_text(run, value, spec, node):
    """format(value, spec)"""
    if type(value) is Const and type(spec) is Const and spec.value:
        return formatted(run, value, spec.value, node)
    run.unsure(value, "__format__", "__str__", "__repr__")
    if type(value) in (Seq, Map, Func, Klass, Mod) and type(spec) is Const and spec.value:
        run.throw("TypeError", node)
    if type(value) is Inst:
        out = yield from run.ask(value, "__format__", [spec], node)
        if out is not MISSING:
            return out
        if type(spec) is Const and spec.value and value.data is None and not value.cls.opaque:
            run.throw("TypeError", node)
    out = yield from run.text(value, "__str__", node)
    return out if type(spec) is Const and not spec.value else Unknown("str")


def formatted(run, value, spec, node):
    if re.search(r"\d{4}", spec) or len(spec) > 12:
        return Unknown("str")
    try:
        return Const(format(value.value, spec))
    except (ValueError, TypeError) as exc:
        run.throw(type(exc).__name__, node)


# Descriptors, contexts and mocks


def descriptor(run, w, inst, cls, node):
    if w.kind == "staticmethod":
        return w.parts["fn"]
    if w.kind == "classmethod":
        fn = w.parts["fn"]
        if getattr(fn, "kind", "") in ("property", "cached_property"):
            raise Stop("class property")  # its body runs only from Python 3.9 to 3.12
        return Method(fn, cls)
    if w.kind == "property":
        if inst is None:
            return w
        return (yield from run.call(w.parts["fget"], Args([inst]), {}, node, None))
    if w.kind == "cached_property":
        if inst is None:
            return w
        value = yield from run.call(w.parts["fn"], Args([inst]), {}, node, None)
        name = getattr(w.parts["fn"], "name", None)
        if name:
            run.wrote(inst)
            inst.fields[name] = value
        return value
    if w.kind in ("cached", "manager", "patched", "singledispatch") and inst is not None:
        return Method(w, inst)
    if w.kind == "unbound" and inst is not None and "receiver" not in w.parts:
        return Method(w, inst)
    if w.kind == "partialmethod" and inst is not None:
        inner = Wrapper(
            "partial", fn=w.parts["fn"], args=[inst, *w.parts["args"]], kw=w.parts["kw"]
        )
        return inner
    return w


def wrapper_attribute(run, w, name, node):
    fields = w.parts.get("fields", {})
    if name in fields:
        return fields[name]
    if w.kind in PLAINLY and not hasattr(PLAINLY[w.kind], name):
        run.throw("AttributeError", node)
    if w.kind == "cached" and not hasattr(CACHED, name):
        raise Stop("attribute of a decorated function")
    if w.kind == "property":
        if name in ("setter", "getter", "deleter"):
            return Wrapper(
                "accessor", owner=w, slot={"s": "fset", "g": "fget", "d": "fdel"}[name[0]]
            )
        return w.parts.get(name, NONE)
    if w.kind in ("staticmethod", "classmethod") and name in ("__func__", "__wrapped__"):
        return w.parts["fn"]
    if w.kind in ("cached", "manager", "patched") and name == "__wrapped__":
        return w.parts["fn"]
    if w.kind == "cached" and name == "cache_clear":
        return Wrapper("cache_clear", owner=w)
    if w.kind == "partial":
        if name in ("func", "args"):
            return w.parts["fn"] if name == "func" else Seq("tuple", w.parts["args"])
        if name == "keywords":  # the calls use this very dictionary
            pairs = {key(Const(k)): (Const(k), x) for k, x in w.parts["kw"].items()}
            return w.parts.setdefault("live", Map(pairs))
    if w.kind in ("cached", "patched", "manager", "fixture") and name in ("__name__", "__doc__"):
        return (yield from run.getattr(w.parts["fn"], name, node))
    if w.kind == "singledispatch" and name in ("register", "dispatch"):
        return Wrapper("dispatch" if name == "dispatch" else "dispatch_register", owner=w)
    if w.kind == "patch_dict" and name == "start":
        raise Stop("dictionary patch without an end")
    if w.kind == "patcher" and name in ("start", "stop"):
        return Wrapper("patch_control", owner=w, action=name)
    if w.kind == "raises_info" and name in ("value", "type", "typename"):
        exc = w.parts.get("exc")
        if exc is None:
            raise Stop("exception info before the exception")
        return exc if name == "value" else run.type(exc) if name == "type" else Unknown("str")
    if w.kind == "raises" and name in ("exception", "value"):
        return w.parts["info"].parts.get("exc") or Unknown()
    if w.kind in ("monkeypatch", "mocker"):
        return Wrapper(f"{w.kind}_method", name=name, owner=w)
    if w.kind == "loop":
        return Wrapper("loop_method", name=name)
    if w.kind == "mocker_method" and w.parts["name"] == "patch":
        return Wrapper("mocker_method", name=f"patch.{name}", owner=w.parts["owner"])
    if w.kind == "request":
        if name == "param":
            if "param" not in w.parts:
                run.throw("AttributeError", node)
            return w.parts["param"]
        if name == "addfinalizer":
            return Wrapper("getter", fn=partial(finalizer, run, w.parts["finalizers"]))
        if name == "getfixturevalue" and "provide" in w.parts:
            return Wrapper("getter", fn=w.parts["provide"])
        if name in ("cls", "instance", "module"):
            if name not in w.parts:
                raise Stop("request of a wider scope")
            return w.parts[name]
        if run.wary and name in ("function", "node", "session"):
            raise Stop("test definition read through a request")
        return foreign()
    if w.kind == "opaque_attribute":
        return foreign()
    if w.kind == "version":
        place = {"major": 0, "minor": 1, "micro": 2}.get(name)
        return foreign() if place is None else (yield from run.getitem(w, Const(place), node))
    if w.kind == "range":
        return Unknown("int")
    if w.kind in ("external_method", "mark"):
        return foreign()
    if w.kind == "param":
        return Unknown()
    return Unknown()
    yield


def unchanged(v):
    return v
    yield


def finalizer(run, actions, fn):
    if run.loops:
        raise Stop("cleanup in a repeated body")
    actions.append((fn, Args(), {}))
    return NONE
    yield


def child(mock, name):
    if name not in mock.fields:
        mock.fields[name] = Mock(f"{mock.name}.{name}", mock.kind)
    return mock.fields[name]


# Special methods that a MagicMock has and a plain Mock lacks.
SPECIAL = frozenset(
    f"__{n}__"
    for n in """enter exit aenter aexit aiter anext iter len getitem setitem delitem contains bool
    int float index fspath""".split()
)


def special(run, mock, name, node, default=None):
    """The configured or the documented result of a special method."""
    hook = mock.fields.get(name)
    if hook is None and mock.kind == "Mock" and name != "__bool__":
        run.throw("TypeError", node)
    if hook is None and default is not None:
        return default
    hook = child(mock, name)
    if type(hook) is not Mock or hook.fields.keys() - {"return_value"}:
        raise Stop("configured special method of a mock")
    return child(hook, "return_value")


def configure(mock, values):
    """Keyword configuration. A dotted name configures a child."""
    for name, value in sorted(values.items(), key=lambda pair: pair[0].count(".")):
        *path, last = name.split(".")
        owner = mock
        for part in path:
            owner = child(owner, part) if type(owner) is Mock else None
        if type(owner) is not Mock:
            raise Stop("configured child of a mock")
        owner.fields[last] = value


def replacement(run, owner, name):
    """patch() creates an AsyncMock for a coroutine function."""
    if type(owner) is Mod:
        found = owner.ns.get(name)
    else:
        cls = owner.cls if type(owner) is Inst else owner
        found = (run.find(cls, name) or [None])[0] if type(cls) is Klass else None
    while type(found) is Wrapper and "fn" in found.parts:
        found = found.parts["fn"]
    if type(found) is Func:
        awaited = isinstance(found.node, ast.AsyncFunctionDef)
        return "AsyncMock" if awaited else "MagicMock"
    return "MagicMock" if type(found) is Klass else "undecided"


def parameters(node):
    """The parameters of a captured function as the inspect module describes them."""
    a, kind, none = node.args, inspect.Parameter, inspect.Parameter.empty
    plain = [(p, kind.POSITIONAL_ONLY) for p in a.posonlyargs]
    plain += [(p, kind.POSITIONAL_OR_KEYWORD) for p in a.args]
    late = len(plain) - len(a.defaults)
    out = [kind(p.arg, k, default=none if i < late else 0) for i, (p, k) in enumerate(plain)]
    out += [kind(a.vararg.arg, kind.VAR_POSITIONAL)] if a.vararg else []
    for p, default in zip(a.kwonlyargs, a.kw_defaults, strict=True):
        out.append(kind(p.arg, kind.KEYWORD_ONLY, default=none if default is None else 0))
    out += [kind(a.kwarg.arg, kind.VAR_KEYWORD)] if a.kwarg else []
    return inspect.Signature(out)


def specification(run, owner, name):
    """The signature that `autospec` copies from a function. None for an outside original."""
    if type(owner) is Mod:
        found = owner.ns.get(name)
        if type(found) is Func:
            if id(found.node) in run.side.signed or id(found.node) in run.side.described:
                raise Stop("specification of a changed function")
            return parameters(found.node)
        if type(found) in (Extern, Unknown, type(None)):
            return None
    elif type(owner) in (Extern, Unknown):
        return None
    raise Stop("automatic specification")


def mock_attribute(run, mock, name, node):
    if name in mock.fields:
        return mock.fields[name]
    if name == "return_value":
        return child(mock, name)
    if name == "side_effect":
        return NONE
    if name in (
        "called",
        "call_count",
        "call_args",
        "call_args_list",
        "mock_calls",
        "method_calls",
    ):
        return Unknown({"called": "bool", "call_count": "int"}.get(name))
    if name in ("await_count", "await_args", "await_args_list") and mock.kind != "MagicMock":
        return Unknown("int" if name == "await_count" else None)
    known = dir(unittest.mock.AsyncMock)
    if name.startswith("assert_") and name in known:
        return Wrapper("mock_assertion", owner=mock)
    # Python refuses a misspelled assertion, and since 3.12 also one without its prefix.
    wrong = name.startswith(("assert", "assret", "asert", "aseert", "assrt"))
    if wrong or f"assert_{name}" in known and name not in known:
        raise Stop("unknown assertion of a mock")
    if name == "__call__":
        return mock
    if name in ("reset_mock", "configure_mock", "attach_mock", "mock_add_spec"):
        return Wrapper("mock_setup", owner=mock, name=name)
    if name[:2] == "__" == name[-2:]:
        if mock.kind == "undecided" or name in vars(object) or name in ("__dict__", "__module__"):
            return Unknown()
        if name not in SPECIAL and name not in ("__name__", "__qualname__", "__wrapped__"):
            raise Stop("special attribute of a mock")
        if name not in SPECIAL or mock.kind == "Mock":
            run.throw("AttributeError", node)
    if mock.signature is not None:
        raise Stop("attribute of a specified mock")
    out = child(mock, name)
    if mock.spec is not None:
        out.kind = specified(run, mock.spec, name, node)
    if mock.fields.get("wraps", NONE) is not NONE:
        out.fields["wraps"] = yield from run.getattr(mock.fields["wraps"], name, node)
    return out


def specified(run, spec, name, node):
    """The kind of a child. A name outside the specification has no child."""
    cls = spec if type(spec) is Klass else spec.cls if type(spec) is Inst else None
    if type(spec) is Seq and not spec.open and all(type(x) is Const for x in spec.items):
        if name not in [x.value for x in spec.items]:
            run.throw("AttributeError", node)
        return "MagicMock"
    if cls is None:
        run.assume("external", "mock specification", node)
    elif run.find(cls, name) is None and run.choose("mock specification") == 0:
        run.throw("AttributeError", node)
    return "undecided" if cls is None else replacement(run, cls, name)


def failing(run, v):
    """Whether a configured side effect is an exception. None when undecided."""
    kind = v if type(v) in (Klass, Extern) else run.type(v) if type(v) in (Inst, Unknown) else None
    if type(v) is Extern and v.name.startswith("unittest.mock.sentinel."):
        return False
    return False if kind is None else run.subclass(kind, NATIVE["BaseException"])


def deliver(run, value, node, f):
    """A configured exception is raised. An outside value may be one."""
    raised = failing(run, value)
    if raised is None:
        raised = run.choose("mock behavior") == 0
    if raised:
        if type(value) in (Klass, Extern):
            value = yield from run.call(value, Args(), {}, node, f)
        raise Raised(value, node, run.path)
    return value


def mocked(run, mock, args, kw, node, f):
    """Call a mock. An AsyncMock does nothing more before its result is awaited."""
    mock.calls += [*args, *kw.values()]
    if mock.signature is not None:
        if getattr(args, "loose", False):
            raise Stop("dynamic call arguments")
        try:
            mock.signature.bind(*args, **kw)
        except TypeError:
            run.throw("TypeError", node)
    start = partial(behave, run, mock, args, kw, node, f)
    if mock.kind == "AsyncMock":
        return Wrapper("ready", start=start, held=[mock, *args, *kw.values()])
    return (yield from start())


def behave(run, mock, args, kw, node, f):
    effect, wrapped, out = (
        mock.fields.get("side_effect", NONE),
        mock.fields.get("wraps", NONE),
        None,
    )
    if type(effect) in (Seq, Iter, Gen, Vague):
        if type(effect) is Seq:
            effect = mock.fields["side_effect"] = yield from run.iter(effect, node)
        value = Unknown() if type(effect) is Vague else (yield from run.next(effect, node))
        if value is END:
            run.throw("StopAsyncIteration" if mock.kind == "AsyncMock" else "StopIteration", node)
        out = yield from deliver(run, value, node, f)
    elif effect is not NONE and not (type(effect) is Const and effect.value is None):
        yield from deliver(run, effect, node, f)
        out = yield from run.call(effect, args, kw, node, f)
        if type(out) is Extern and out.name == "unittest.mock.DEFAULT":
            out = None
    if out is None and "return_value" not in mock.fields and wrapped is not NONE:
        out = yield from run.call(wrapped, args, kw, node, f)
    if out is None:
        out = child(mock, "return_value")
    return out


def replace(run, owner, name, value, node):
    """Set an attribute for a bounded period. Returns the undo action."""
    run.wrote(owner)
    if type(owner) is Mod:
        had = owner.ns.get(name)
        mark = owner.taint.get(name)
        if had is None and not owner.open:
            path = owner.path
            if path.endswith("__init__.py"):
                raise Stop("patched package member")
            run.throw("AttributeError", node)
        run.placed.setdefault(id(owner), []).append(value)
        owner.ns[name] = value
        owner.taint.pop(name, None)

        def undo():
            owner.ns[name] = had
            if mark is not None:
                owner.taint[name] = mark

        return undo
    if type(owner) is Klass:
        if owner.native:
            raise Stop("patched builtin class")
        had = owner.ns.get(name)
        mark = owner.taint.get(name)
        run.placed.setdefault(id(owner), []).append(value)
        owner.ns[name] = value
        owner.taint.pop(name, None)

        def undo():
            if had is None:
                owner.ns.pop(name, None)
            else:
                owner.ns[name] = had
            if mark is not None:
                owner.taint[name] = mark

        return undo
    if type(owner) in (Inst, Mock, Func):
        had = owner.fields.get(name)
        owner.fields[name] = value

        def undo():
            if had is None:
                owner.fields.pop(name, None)
            else:
                owner.fields[name] = had

        return undo
    if type(owner) is Extern:
        full = CANONICAL.get(f"{owner.name}.{name}", f"{owner.name}.{name}")
        had = run.overrides.get(full)
        run.overrides[full] = value
        run.expose(value, f"replaces {full}")

        def undo():
            if had is None:
                run.overrides.pop(full, None)
            else:
                run.overrides[full] = had

        return undo
    raise Stop("unsupported patch target")


def locate(run, target, node):
    """Resolve the owner and attribute of a dotted patch target."""
    if type(target) is not Const or not isinstance(target.value, str):
        raise Stop("dynamic patch target")
    parts = target.value.split(".")
    for i in range(len(parts) - 1, 0, -1):
        name = ".".join(parts[:i])
        path = run.find_module(name)
        if path is None:
            continue
        owner = run.load_module(name, run.path, node)
        for attr in parts[i:-1]:
            owner = yield from run.getattr(owner, attr, node)
        return owner, parts[-1]
    return Extern(".".join(parts[:-1])), parts[-1]


def patch(run, args, kw, node, dotted):
    parts = dict(kw=kw)
    if dotted:
        parts |= dict(target=args[0], rest=args[1:])
    else:
        if len(args) < 2 or type(args[1]) is not Const:
            raise Stop("dynamic patch target")
        parts |= dict(owner=args[0], name=args[1].value, rest=args[2:])
    return Wrapper("patcher", **parts)


def portable(k):
    """Is this hash identity the same in every run? Others hold the address of an object."""
    if type(k) not in (tuple, frozenset) or k and type(k) is tuple and k[0] == "literal":
        return True
    return not any(type(x) is int for x in k) and all(portable(x) for x in k)


def activate(run, w, node, f):
    parts = w.parts
    if "target" in parts:
        owner, name = yield from locate(run, parts["target"], node)
    else:
        owner, name = parts["owner"], parts["name"]
    kw = dict(parts["kw"])
    new = parts["rest"][0] if parts["rest"] else kw.pop("new", None)
    factory = kw.pop("new_callable", None)
    known = replacement(run, owner, name)
    auto = kw.pop("autospec", NONE)
    copied = type(auto) is not Const or bool(auto.value)
    specs = [kw.pop(k) for k in ("spec", "spec_set") if k in kw]
    kw.pop("create", None)
    created = new is None
    if created:
        if factory is not None:
            new = yield from run.call(factory, Args(), kw, node, f)
        else:
            new = Mock(name, "undecided" if specs else known)
            new.signature = specification(run, owner, name) if copied else None
            configure(new, kw)
    parts["undo"] = replace(run, owner, name, new, node)
    parts["created"] = created
    parts["value"] = new
    return new


def enter(run, w, node, f):
    kind = w.kind
    if kind == "cm":
        state, value = run.resume(w.parts["gen"], node)
        if state == "return":
            run.throw("RuntimeError", node)
        return value
    if kind == "raises":
        run.expecting.append(w.parts["kinds"])
        return w.parts["info"] if not w.parts.get("unittest") else w
    if kind == "patcher":
        return (yield from activate(run, w, node, f))
    if kind == "patch_dict":
        box = run.data(w.parts["box"])
        if type(box) is Map:
            w.parts["saved"] = (dict(box.items), box.open)
            if w.parts["clear"]:
                box.items, box.open = {}, False
            yield from update(run, box, w.parts["values"], w.parts["kw"], node)
        return NONE
    if kind in ("suppress", "null", "closing", "subtest", "monkeypatch"):
        return w.parts.get("value", NONE) if kind != "monkeypatch" else w
    if kind == "external_method":
        run.assume("external", "context manager")
        return foreign()
    if kind == "opaque_attribute":
        run.assume("opaque", "context manager")
        return foreign()
    raise Stop("unsupported context manager")


def refill(run, w):
    """Give a patched dictionary its earlier content back."""
    box = run.data(w.parts["box"])
    if type(box) is Map:
        box.items, box.open = w.parts["saved"]


def leave(run, w, exc, node, f):
    kind = w.kind
    if kind == "cm":
        gen = w.parts["gen"]
        if exc is None:
            state, _ = run.resume(gen, node)
            if state != "return":
                raise Stop("context generator did not stop")
            return False
        try:
            state, _ = run.resume(gen, node, error=exc)
        except Raised as out:
            if out is exc or out.value is exc.value:
                return False
            if run.matches(exc.value, NATIVE["StopIteration"]) is not False:
                raise Stop("end of an iterator raised under a context manager") from None
            raise
        if state != "return":
            raise Stop("context generator did not stop")
        return True
    if kind == "raises":
        run.expecting.pop()
        if exc is None:
            run.assume("assertion", "expected exception")
            if w.parts.get("unittest"):
                run.throw("AssertionError", node)
            raise Raised(Unknown("_pytest.outcomes.Failed"), node, run.path)
        match = run.matches(exc.value, w.parts["kinds"])
        if match is None:
            run.assume("assertion", "expected exception type")
            match = True
        w.parts["info"].parts["exc"] = exc.value
        pattern = w.parts["pattern"]
        if match and not (type(pattern) is Const and pattern.value is None):
            shown = yield from run.text(exc.value, "__str__", node)
            settle_assertion(run, matching(run, pattern, shown, node), node)
        return match
    if kind == "patcher":
        w.parts.pop("undo")()
        return False
    if kind == "monkeypatch":
        restore(w)
        return False
    if kind == "patch_dict":
        refill(run, w)
        return False
    if kind == "suppress":
        if exc is None:
            return False
        match = run.matches(exc.value, Seq("tuple", w.parts["kinds"]))
        if match is None:
            match = run.choose("suppressed") == 0
        return match
    if kind == "closing":
        close = yield from run.getattr(w.parts["value"], "close", node)
        yield from run.call(close, Args(), {}, node, f)
        return False
    if exc is not None and kind not in ("null", "subtest"):
        return run.choose("suppressed exception") == 1
    return False


def registers(cls):
    """An abstract class can adopt others, which decides later class tests."""
    return any(c.name == "abc.ABC" if type(c) is Extern else c.meta.get("abc") for c in cls.mro)


def apply(run, w, args, kw, node, f):
    """Call a recognized library object."""
    kind, parts = w.kind, w.parts
    if kind == "register":
        for c in parts["cls"].mro:  # a base class accepts what one of its subclasses adopted
            if type(c) is Klass and not c.native:
                c.meta["registered"] = True
        return args[0]
    if kind == "staticmethod":
        return (yield from run.call(parts["fn"], args, kw, node, f))
    if kind == "partial":
        inner = Args([*parts["args"], *args])
        inner.loose = getattr(args, "loose", False)
        given = parts["kw"]
        if "live" in parts:
            pairs = parts["live"].items.values()
            if parts["live"].open or not all(type(k) is Const for k, _ in pairs):
                raise Stop("changed keywords")
            given = {k.value: x for k, x in pairs}
        return (yield from run.call(parts["fn"], inner, given | kw, node, f))
    if kind == "wraps":
        fn = args[0]
        if type(fn) is Func:
            source = parts["fn"]
            if type(source) is Method:
                source = source.func
            for name in ("__name__", "__qualname__", "__module__", "__doc__"):
                known = type(source) is Func
                value = (yield from run.getattr(source, name, node)) if known else Unknown()
                fn.fields[name] = value
            if type(source) is Func:
                fn.fields |= source.fields
            fn.fields["__wrapped__"] = parts["fn"]
        return fn
    if kind == "manager":
        gen = yield from run.call(parts["fn"], args, kw, node, f)
        if type(gen) is not Gen:
            raise Stop("context factory without a generator")
        return Wrapper("cm", gen=gen)
    if kind == "cm":
        return Wrapper("managed", fn=args[0], cm=w)
    if kind == "cached":
        for x in (*args, *kw.values()):
            yield from hashing(run, x, node)
        names = [key(x) for x in args] + [(k, key(v)) for k, v in sorted(kw.items())]
        known = None not in names and all(not isinstance(n, tuple) or None not in n for n in names)
        slot, limit = tuple(names), parts["limit"]
        memo, seen = parts.setdefault("memo", {}), parts.setdefault("types", {})
        types = tuple(typename(x) for x in (*args, *(v for _, v in sorted(kw.items()))))
        if parts.get("typed"):
            slot += types
        elif known and seen.setdefault(slot, types) != types:
            raise Stop("cache key of another type")
        place = slot if known and portable(slot) else None
        run.consult(w, None if place is None else ("memo", place))
        if known and slot in memo:
            memo[slot] = memo.pop(slot)  # the latest use goes last
            return memo[slot]
        if parts.get("stale") and (not known or None in memo):
            return Unknown()
        out = yield from run.call(parts["fn"], args, kw, node, f)
        if run.memory is not None:
            run.memory.keep(run, w, place, out)
        parts["vague"] = parts.get("vague", 0) + (not known)
        full = limit is not None and len(memo) + parts["vague"] >= limit
        if full and parts["vague"]:
            raise Stop("cache eviction")
        if known and slot not in memo and limit != 0:
            if full:
                del memo[next(iter(memo))]
            memo[slot] = out
            if run.memory is not None:
                run.memory.add(out, "a cached result")
        return out
    if kind == "cache_factory":
        return Wrapper("cached", fn=args[0], limit=parts["limit"], typed=parts["typed"])
    if kind == "cache_clear":
        parts["owner"].parts.pop("memo", None)
        for name in ("types", "stale", "kept"):
            parts["owner"].parts.pop(name, None)
        return NONE
    if kind == "dataclass_factory":
        return dataclass(run, args[0], parts["kw"])
    if kind == "accessor":
        merged = {k: v for k, v in parts["owner"].parts.items() if k in ("fget", "fset", "fdel")}
        return Wrapper("property", **(merged | {parts["slot"]: args[0]}))
    if kind == "mark":
        return attach_mark(args[0], w)
    if kind == "fixture_factory":
        return Wrapper("fixture", fn=args[0], options=parts["options"])
    if kind == "patcher":
        fn = args[0]
        if type(fn) is Klass:
            for name, value in list(fn.ns.items()):
                if name.startswith("test") and type(value) in (Func, Wrapper):
                    fn.ns[name] = Wrapper("patched", fn=value, patchers=[w])
            return fn
        if type(fn) is Wrapper and fn.kind == "patched":
            fn.parts["patchers"].append(w)
            return fn
        return Wrapper("patched", fn=fn, patchers=[w])
    if kind == "patched":
        inner = parts["fn"]
        while type(inner) is Wrapper and "fn" in inner.parts:
            inner = inner.parts["fn"]
        if type(inner) is Func and isinstance(inner.node, ast.AsyncFunctionDef):
            return Gen(patched(run, parts, args, kw, node, f, True), "coroutine", [w, *args])
        return (yield from patched(run, parts, args, kw, node, f, False))
    if kind == "mock_assertion":
        for v in (*args, *kw.values(), *parts["owner"].calls):
            run.expose(v, "mock assertion")
        return settle_assertion(run, None, node)
    if kind == "mock_setup":
        if parts["name"] == "configure_mock":
            configure(parts["owner"], kw)
        elif args or kw:
            raise Stop("unsupported mock operation")
        return NONE
    if kind == "patch_control":
        owner = parts["owner"]
        if parts["action"] == "start":
            return (yield from activate(run, owner, node, f))
        if "undo" in owner.parts:
            owner.parts.pop("undo")()
        return NONE
    if kind == "monkeypatch_method":
        return (yield from monkeypatch(run, parts["owner"], parts["name"], args, node))
    if kind == "loop_method":
        return (yield from looped(run, parts["name"], args, kw, node, f))
    if kind == "mocker_method":
        return (yield from mocker(run, parts["owner"], parts["name"], args, kw, node, f))
    if kind == "unbound":
        return (yield from unbound(run, w, args, kw, node, f))
    if kind == "external_method":
        return (
            yield from external_method(run, parts["name"], parts["receiver"], args, kw, node, f)
        )
    if kind == "opaque_attribute":
        owner = parts["owner"]
        known = (owner.kind or "").partition(".")[0] in STDLIB
        via = f"{owner.kind}.{parts['name']}" if known else f"untracked {parts['name']}"
        for a in (*args, *kw.values()):
            run.expose(a, via)
        if known and facts(owner).get("file"):
            run.reveal(owner, via)
        run.assume("opaque", "method", node)
        if owner.kind not in SCALARS:
            run.stir()
        run.escape(*args, *kw.values())
        out = foreign(result(owner, parts["name"]))
        return out if parts["name"].startswith("read") else run.trail(out, owner, *args)
    if kind == "getter":
        return (yield from parts["fn"](args[0]))
    if kind == "singledispatch":
        if not args:
            run.throw("TypeError", node)
        run.consult(w, "register()")
        return (yield from run.call(dispatched(run, w, run.type(args[0])), args, kw, node, f))
    if kind == "dispatch":
        run.consult(parts["owner"], "register()")
        return dispatched(run, parts["owner"], args[0])
    if kind == "total_ordering":
        raise Stop("generated ordering method")
    if kind == "dispatch_register":
        owner = parts["owner"]
        if type(args[0]) in (Klass, Extern) and len(args) == 1:
            return Wrapper("dispatch_register", owner=owner, cls=args[0])
        fn = args[-1]
        cls = parts.get("cls") or (args[0] if len(args) == 2 else None)
        if cls is None:
            raise Stop("annotated single dispatch")
        owner.parts["table"].append((cls, fn))
        return fn
    if kind == "managed":
        value = parts["cm"]
        raise Stop(f"reused {value.kind} decorator")
    raise Stop(f"unsupported {kind} call")


def patched(run, parts, args, kw, node, f, awaited):
    """Run a function while its patches are active."""
    extra, done = [], []
    try:
        for p in parts["patchers"]:
            fresh = Wrapper(p.kind, **p.parts)
            value = yield from enter(run, fresh, node, f)
            done.append(fresh)
            if fresh.parts.get("created"):
                extra.append(value)
        out = yield from run.call(parts["fn"], Args([*args, *extra]), kw, node, f)
        return (yield from run.await_(out, node)) if awaited else out
    finally:
        for p in reversed(done):
            yield from leave(run, p, None, node, f)


def dispatched(run, w, cls):
    """The implementation of the most specific registered class."""
    found = {}
    for kind, fn in w.parts["table"]:
        match = run.subclass(cls, kind)
        if match is None:
            raise Stop("undecided single dispatch")
        if match:
            found[id(kind)] = kind, fn
    order = [c for c in getattr(cls, "mro", ()) if id(c) in found]
    if len(order) != len(found):
        raise Stop("undecided single dispatch")
    return found[id(order[0])][1] if order else w.parts["fn"]


def restore(w):
    """Undo what a patching fixture or context changed, the last change first."""
    while w.parts["undo"]:
        w.parts["undo"].pop()()


def monkeypatch(run, owner, name, args, node):
    undo = owner.parts["undo"]
    if name in ("setattr", "delattr"):
        if type(args[0]) is Const:
            target, attr = yield from locate(run, args[0], node)
            value = args[1] if len(args) > 1 else None
        else:
            if type(args[1]) is not Const:
                raise Stop("dynamic patch target")
            target, attr, value = args[0], args[1].value, args[2] if len(args) > 2 else None
        if name == "delattr" or value is None:
            raise Stop("deleted patch target")
        undo.append(replace(run, target, attr, value, node))
        return NONE
    if name == "setitem":
        box, k = run.data(args[0]), key(args[1])
        if type(box) is Map:
            if k is None and run.wary:
                raise Stop("untracked key of a patched item")
            undo.append(partial(put, box, k, box.items.get(k)))
        yield from run.setitem(args[0], args[1], args[2], node)
        return NONE
    if name in ("setenv", "delenv", "chdir", "syspath_prepend"):
        run.assume("external", "process environment")
        return NONE
    if name == "undo":
        restore(owner)
        return NONE
    if name == "context":
        return Wrapper("monkeypatch", undo=[])
    raise Stop("unsupported monkeypatch operation")


def put(box, k, pair):
    """Give one key of a dictionary its earlier value back."""
    if pair is None:
        box.items.pop(k, None)
    else:
        box.items[k] = pair


def looped(run, name, args, kw, node, f):
    """An event loop that runs one tracked coroutine to completion."""
    if name == "run_until_complete":
        return (yield from run.await_(args[0], node))
    if name in ("create_task", "create_future"):
        for v in args:
            run.expose(v, "event loop")
        return args[0] if args else foreign()
    if name == "run_in_executor":
        value = yield from run.call(args[1], Args(args[2:]), kw, node, f)
        return Wrapper("ready", value=value)
    if name in ("close", "set_debug", "stop", "shutdown_asyncgens"):
        return NONE
    if name == "time":
        return Unknown("float")
    for v in (*args, *kw.values()):
        run.expose(v, "event loop")
    run.assume("opaque", "event loop", node)
    return foreign()


def mocker(run, owner, name, args, kw, node, f):
    """pytest-mock applies its patches at once and restores them after the test."""
    undo = owner.parts["undo"]
    if name in ("patch", "patch.object"):
        w = patch(run, args, kw, node, name == "patch")
        value = yield from activate(run, w, node, f)
        undo.append(w.parts.pop("undo"))
        return value
    if name == "patch.dict":
        out = yield from call(run, "unittest.mock.patch.dict", args, kw, node, f)
        yield from enter(run, out, node, f)
        undo.append(partial(refill, run, out))
        return NONE
    if name == "stopall":
        restore(owner)
        return NONE
    if name in ("Mock", "MagicMock", "AsyncMock", "stub"):
        kind = "MagicMock" if name == "stub" else name
        return (yield from call(run, f"unittest.mock.{kind}", args, kw, node, f))
    if name == "resetall" or name.startswith("patch."):
        raise Stop("unsupported mocker operation")
    run.assume("external", f"pytest_mock.{name}", node)
    return foreign()


def unbound(run, w, args, kw, node, f):
    """`dict.get(x, k)`, `object.__new__(cls)` or a builtin method reached through super."""
    name = w.parts["name"]
    cls = w.parts["cls"]
    receiver = w.parts.get("receiver")
    if name == "__new__":
        target = args[0] if args else receiver
        if type(target) is not Klass:
            return Unknown()
        inst = Inst(target)
        yield from prepare(run, inst, Args(args[1:]), kw, node)
        return inst
    if name in ("__init_subclass__", "__prepare__", "__subclasshook__"):
        return NONE
    if receiver is None:
        if name == "fromkeys":
            items = yield from run.collect(args[0], node)
            out = Map(open=items.open)
            for x in items.items:
                yield from hashing(run, x, node)
                setitem(run, out, x, args[1] if len(args) > 1 else NONE, node)
            return out
        if name in ("maketrans", "fromhex", "from_bytes", "register"):
            for v in args:
                run.expose(v, name)
            seen, out = run.offers, foreign()
            run.undecided(seen, out, args, f"method.{name}", node)
            return out
        if not args:
            run.throw("TypeError", node)
        receiver, args = args[0], Args(args[1:])
    if name == "_make" and args:
        items = yield from run.collect(args[0], node)
        if items.open:
            return Unknown()
        return (yield from run.construct(receiver, Args(items.items), {}, node, f))
    if type(receiver) is Inst and cls.native == "object" and name == "__init__":
        built(run, receiver, args or kw)
        return NONE
    if type(receiver) in (Klass, Mod, Func) and name in ("__setattr__", "__delattr__"):
        return (yield from instance_native(run, receiver, name, args, kw, node, f))
    return (yield from native(run, receiver, name, args, kw, node, f))


# unittest and other external receivers

ASSERTS = {
    "assertEqual": ast.Eq,
    "assertEquals": ast.Eq,
    "assertListEqual": ast.Eq,
    "assertDictEqual": ast.Eq,
    "assertTupleEqual": ast.Eq,
    "assertSetEqual": ast.Eq,
    "assertSequenceEqual": ast.Eq,
    "assertMultiLineEqual": ast.Eq,
    "assertNotEqual": ast.NotEq,
    "assertIs": ast.Is,
    "assertIsNot": ast.IsNot,
    "assertIn": ast.In,
    "assertNotIn": ast.NotIn,
    "assertLess": ast.Lt,
    "assertLessEqual": ast.LtE,
    "assertGreater": ast.Gt,
    "assertGreaterEqual": ast.GtE,
}


def external_method(run, name, receiver, args, kw, node, f):
    base, _, last = name.rpartition(".")
    if base.endswith("TestCase") or last in ASSERTS:
        return (yield from testcase(run, last, receiver, args, kw, node, f))
    for v in (receiver, *args, *kw.values()):
        run.expose(v, name)
    if last == "__init__":
        if type(receiver) is Inst:
            receiver.open |= OUTSIDE
        run.assume("external", "base constructor")
        run.escape(*args, *kw.values())
        return NONE
    if base in ("json.JSONEncoder", "?") and last == "default":
        run.throw("TypeError", node)
    if base == "json.JSONEncoder" and last in ("encode", "iterencode"):
        yield from encode(run, args[0], receiver, None, node)
        return Unknown("str")
    if base in ("ast.NodeVisitor", "ast.NodeTransformer") and args and type(args[0]) is Host:
        if last == "visit":
            method = "visit_" + type(args[0].node).__name__
            fn = (
                yield from run.getattr(receiver, method, node)
                if _has(run, receiver, method)
                else (run.getattr(receiver, "generic_visit", node))
            )
            return (yield from run.call(fn, Args([args[0]]), {}, node, f))
        if last == "generic_visit":
            for x in ast.iter_child_nodes(args[0].node):
                fn = yield from run.getattr(receiver, "visit", node)
                out = yield from run.call(fn, Args([Host(x)]), {}, node, f)
                if "Transformer" in base and (type(out) is not Host or out.node is not x):
                    raise Stop("changed syntax tree")
            return args[0] if "Transformer" in base else NONE
    run.assume("external", name)
    run.escape(receiver, *args, *kw.values())
    return foreign()


def _has(run, inst, name):
    return name in inst.fields or run.find(inst.cls, name) is not None


# TestCase looks these up on the instance while it compares values or reports a failure.
TEST_HOOKS = """assertSequenceEqual assertListEqual assertTupleEqual assertSetEqual assertDictEqual
    assertMultiLineEqual assertIsInstance failureException fail _formatMessage _truncateMessage
    _getAssertEqualityFunc _baseAssertEqual""".split()


def testcase(run, name, receiver, args, kw, node, f):
    if type(receiver) is Inst and name.startswith(("assert", "fail")):
        for hook in TEST_HOOKS:
            found, marks = run.locate(receiver.cls, hook)
            if marks or found is not None and type(found[0]) not in (Native, Extern):
                raise Stop("overridden TestCase method")
    if name == "addTypeEqualityFunc":
        raise Stop("registered equality function")
    if name in ASSERTS:
        out = yield from run.compare(ASSERTS[name](), args[0], args[1], node)
        return (yield from expect(run, out, node))
    if name in ("assertTrue", "assertFalse", "assert_"):
        truth = yield from run.truth(args[0], node)
        if truth is not None:
            truth = truth is (name != "assertFalse")
        return settle_assertion(run, truth, node)
    if name in ("assertIsNone", "assertIsNotNone"):
        out = yield from run.compare(ast.Is(), args[0], NONE, node)
        truth = yield from run.truth(out, node)
        if truth is not None:
            truth = truth is (name == "assertIsNone")
        return settle_assertion(run, truth, node)
    if name in ("assertIsInstance", "assertNotIsInstance"):
        truth = run.instance(args[0], args[1])
        if truth is not None:
            truth = truth is (name == "assertIsInstance")
        return settle_assertion(run, truth, node)
    if name in ("assertRaises", "assertRaisesRegex", "assertRaisesRegexp", "assertWarns"):
        skip = 2 if "Regex" in name else 1
        if name == "assertWarns":
            if len(args) <= skip:
                return Wrapper("null", value=foreign())
            yield from run.call(args[skip], Args(args[skip + 1 :]), kw, node, f)
            return NONE
        w = Wrapper("raises", kinds=args[0], info=Wrapper("raises_info"), unittest=True)
        w.parts["pattern"] = args[1] if skip == 2 else NONE
        if len(args) <= skip:
            return w
        return (yield from attempt(run, w, args[skip], Args(args[skip + 1 :]), kw, node, f))
    if name == "subTest":
        return Wrapper("subtest")
    if name in ("assertLogs", "assertNoLogs"):
        return Wrapper("null", value=foreign())
    if name == "fail":
        run.throw("AssertionError", node)
    if name == "skipTest":
        raise Stop("skipped test")
    if name in ("addCleanup", "addAsyncCleanup") and args:
        if run.loops:
            raise Stop("cleanup in a repeated body")
        run.cleanups.append((args[0], Args(args[1:]), kw))
        return NONE
    for v in (*args, *kw.values()):
        run.expose(v, f"TestCase.{name}")
    if name in (
        "setUp",
        "tearDown",
        "setUpClass",
        "tearDownClass",
        "addCleanup",
        "id",
        "asyncSetUp",
        "asyncTearDown",
        "shortDescription",
        "doCleanups",
    ):
        return NONE
    if name == "assertAlmostEqual" or name.startswith("assert"):
        run.assume("assertion", name)
        return settle_assertion(run, None, node)
    run.assume("opaque", f"TestCase.{name}", node)
    return foreign()


def attempt(run, w, fn, args, kw, node, f):
    """The callable form of an expected failure."""
    yield from enter(run, w, node, f)
    caught = None
    try:
        yield from run.call(fn, args, kw, node, f)
    except Raised as exc:
        caught = exc
    if not (yield from leave(run, w, caught, node, f)):
        raise caught
    return w.parts["info"]


def expect(run, out, node):
    truth = yield from run.truth(out, node)
    return settle_assertion(run, truth, node)


def matching(run, pattern, text, node):
    """Whether an expected error has the expected text. None when one of them is unknown."""
    if type(pattern) is not Const or type(text) is not Const:
        return None
    out = operation_folding.expression(run, "search", None, Args([pattern, text]), {}, node)
    if out is None or type(out) is Unknown:
        return None
    return type(out) is not Const or out.value is not None


def settle_assertion(run, truth, node):
    if truth is None and (run.catching or run.expects("AssertionError")):
        truth = run.choose("assertion") == 0
    if truth is None:
        run.assume("assertion", "undecided")
    elif not truth:
        run.rendered("AssertionError")
        run.throw("AssertionError", node)
    return NONE


def encode(run, v, encoder, default, node, depth=0):
    """Visit values the JSON encoder visits and deliver unsupported ones to the hook."""
    run.tick()
    if depth > 24:
        raise Stop("encoding depth")
    data = run.data(v)
    if getattr(data, "open", False) and type(data) in (Seq, Map):
        for hook in (encoder, default):
            if hook is not None:
                run.expose(hook, "undecided encoding")
    if type(data) is Map:
        for _, x in list(data.items.values()):
            yield from encode(run, x, encoder, default, node, depth + 1)
        return
    if type(data) is Seq and data.kind in ("list", "tuple"):
        for x in list(data.items):
            yield from encode(run, x, encoder, default, node, depth + 1)
        return
    if type(data) is Const and isinstance(data.value, (str, int, float, bool, type(None))):
        return
    if (
        type(data) is Extern
        or type(data) is Unknown
        and data.kind in (None, "list", "dict", "tuple")
    ):
        for hook in (encoder, default):
            if hook is not None:
                run.expose(hook, "undecided encoding")
        return
    if type(data) is Unknown and data.kind in ("str", "int", "float", "bool", "NoneType"):
        return
    fn = None
    if encoder is not None:
        fn = yield from run.getattr(encoder, "default", node)
    elif default is not None:
        fn = default
    if fn is None:
        run.throw("TypeError", node)
    out = yield from run.call(fn, Args([data if v is data else v]), {}, node, None)
    yield from encode(run, out, encoder, default, node, depth + 1)


# Syntax nodes held as inert data


def host_value(value):
    if isinstance(value, ast.AST):
        return Host(value)
    if isinstance(value, list):
        return Seq("list", [host_value(x) for x in value])
    return lift(value)


def host_attribute(run, v, name, node):
    if name == "__class__":
        return Extern(f"ast.{type(v.node).__name__}")
    if not hasattr(v.node, name) or name.startswith("__"):
        run.throw("AttributeError", node)
    return host_value(getattr(v.node, name))


def host_iter(run, v, node):
    run.throw("TypeError", node)


# Calls to named functions

# Outside operations that can start project code from a name, a path or a process.
LOADERS = (
    "subprocess.",
    "os.system",
    "os.popen",
    "os.exec",
    "os.spawn",
    "os.posix_spawn",
    "os.fork",
    "runpy.",
    "importlib.",
    "importlib_metadata.",
    "importlib_resources.",
    "pluggy.",
    "stevedore.",
    "catalogue.",
    "imp.",
    "pkgutil.",
    "pkg_resources.",
    "multiprocessing.",
    "concurrent.futures.ProcessPoolExecutor",
    "pytest.main",
    "unittest.main",
    "unittest.TestLoader",
    "unittest.defaultTestLoader",
    "unittest.loader.",
    "trace.",
    "pdb.",
    "bdb.",
    "unittest.TextTestRunner",
    "doctest.",
    "code.",
    "pickle.",
    "shelve.",
    "marshal.",
    "copyreg.",
    "site.",
    "zipimport.",
    "timeit.",
    "profile.",
    "cProfile.",
    "pydoc.",
    "asyncio.create_subprocess",
    "asyncio.subprocess.",
    "logging.config.",
    # These read the running code or its source text.
    "sys._getframe",
    "inspect.currentframe",
    "inspect.stack",
    "inspect.getsource",
    "gc.get_",
    "linecache.",
    "tokenize.",
)
QUERIES = {
    "git": frozenset(
        "branch config describe log ls-files rev-list rev-parse show status symbolic-ref".split()
    ),
    "hg": frozenset("branch id identify log parents root status".split()),
}


def repository_query(name, args):
    """A constant command line that only reads version control data starts no project code."""
    if not name.startswith("subprocess.") or not args or type(args[0]) is not Seq or args[0].open:
        return False
    words = [x.value if type(x) is Const else None for x in args[0].items[:2]]
    if len(words) < 2 or not all(isinstance(w, str) for w in words):
        return False
    return words[1] in QUERIES.get(words[0].removesuffix(".exe").removesuffix(".cmd"), ())


METADATA = tuple(
    f"{top}.{n}"
    for top in ("importlib.metadata", "importlib_metadata")
    for n in ("version", "metadata", "requires", "files", "Package")
) + ("pluggy.HookimplMarker", "pluggy.HookspecMarker")
# Evaluating one of these leaves nothing behind except its result.
SILENT = (
    "builtins.",
    "typing.",
    "typing_extensions.",
    "types.",
    "abc.",
    "enum.",
    "dataclasses.",
    "collections.",
    "functools.",
    "itertools.",
    "operator.",
    "contextlib.",
    "re.",
    "string.",
    "textwrap.",
    "math.",
    "decimal.",
    "fractions.",
    "datetime.",
    "pathlib.",
    "os.path.",
    "urllib.parse.",
    "struct.Struct",
    "uuid.UUID",
    "logging.getLogger",
    "copy.",
    "json.dumps",
    "json.loads",
    "pytest.mark.",
    "pytest.fixture",
    "pytest.param",
    "pytest_asyncio.fixture",
    "unittest.mock.Mock",
    "unittest.mock.MagicMock",
    "unittest.skip",
)
LASTING = frozenset(
    f"builtins.{n}"
    for n in "print open input exec eval compile setattr delattr next __import__ breakpoint".split()
)
# Rules that call a project callback themselves or only read the definition they receive.
TRACED = frozenset(
    f"builtins.{n}"
    for n in """isinstance issubclass callable hasattr getattr type id super property staticmethod
    classmethod map filter enumerate zip iter next list tuple set frozenset dict sorted min max any
    all sum len str repr reversed""".split()
) | frozenset(
    """functools.partial functools.partialmethod functools.wraps functools.update_wrapper
    functools.lru_cache functools.cache functools.cached_property functools.reduce
    functools.singledispatch functools.total_ordering abc.abstractmethod contextlib.contextmanager
    contextlib.asynccontextmanager dataclasses.dataclass dataclasses.field typing.cast
    typing.overload typing.final typing.runtime_checkable pytest.fixture pytest_asyncio.fixture
    pytest.yield_fixture pytest.param pytest.raises unittest.mock.patch.object unittest.skip
    unittest.skipIf unittest.skipUnless asyncio.run copy.copy copy.deepcopy
    collections.defaultdict collections.OrderedDict collections.deque itertools.accumulate
    itertools.chain itertools.chain.from_iterable itertools.cycle itertools.dropwhile
    itertools.filterfalse itertools.islice itertools.repeat itertools.takewhile
    itertools.zip_longest
    operator.itemgetter operator.attrgetter""".split()
)
OPERATED = frozenset(
    f"builtins.{n}" for n in "abs bin chr divmod hash hex oct ord pow round".split()
)
READS = frozenset(
    f"builtins.{n}"
    for n in "isinstance issubclass callable hasattr getattr type id super property".split()
)
# Standard library calls that change or keep an argument although their module is otherwise pure.
CHANGING = ("heapq.", "bisect.insort", "random.shuffle", "operator.", "collections.ChainMap")
PURE = STDLIB - {"subprocess", "multiprocessing", "threading", "concurrent", "asyncio", "atexit"}
RULES = {}


def rule(*names):
    def bind(fn):
        for n in names:
            RULES[n] = fn
        return fn

    return bind


SCALARS = frozenset("int float complex bool str bytes NoneType".split())


def stamped(name):
    """A version module that a build writes into its package. It only binds constants."""
    package, _, last = name.rpartition(".")
    return package != "" and last in ("_version", "version", "__version__", "_scm_version")


def silent(name):
    return name.startswith(SILENT) and name not in LASTING


def callback(v):
    return type(v) in (Func, Method, Wrapper, Gen, Iter) or (
        type(v) is Inst and "__call__" in {n for c in v.cls.mro if type(c) is Klass for n in c.ns}
    )


def call(run, name, args, kw, node, f):
    """Call a named outside function. A wary run also records what it could do unseen."""
    seen, start = run.offers, next(CLOCK)
    used = (*args, *kw.values()) if name in OPERATED else ()
    try:
        out = yield from named(run, name, args, kw, node, f)
    except Raised:
        run.unasked(start, used, name)
        raise
    run.unasked(start, used, name)
    if run.wary and name not in READS:
        if type(out) is Unknown and out.kind is None and name.startswith(SILENT):
            for v in (*args, *kw.values()):
                run.hold(v, name)  # the result may still refer to its operands
        run.lost(out, (*args, *kw.values()), name)
        if run.handed:
            run.stir()
    if name not in READS:
        run.undecided(seen, out, (*args, *kw.values()), name, node)
    return out


def named(run, name, args, kw, node, f):
    name = CANONICAL.get(name, name)
    if run.wary and name.startswith("pytest.mark."):
        for v in kw.values():
            if callback(v):
                run.expose(v, name)
    elif run.wary:
        if not name.startswith(SILENT) or name in LASTING:
            run.effects += 1
        loader = name.startswith(LOADERS) and not name.startswith(METADATA)
        if loader and not repository_query(name, args):
            run.leave(("loader", name, ""), name)
        imports = loader or name.partition(".")[0] not in STDLIB
        if name not in TRACED:
            for v in (*args, *kw.values()):
                if name not in RULES or callback(v) or type(v) is Inst:
                    keeps = callback(v) or not name.startswith(SILENT) or name in LASTING
                    (run.expose if keeps else run.reveal)(v, name, imports)
    if name in RULES:
        if getattr(args, "loose", False) and name != "builtins.print":
            raise Stop("dynamic call arguments")
        out = RULES[name](run, name, args, kw, node, f)
        if hasattr(out, "send"):
            out = yield from out
        return out
    if name in ("sys.path.insert", "sys.path.append"):
        added = ancestors(run, node)
        if added is not None:
            run.bases, run.moved = run.bases | added, run.settled
    if name.startswith("pytest.mark."):
        mark = Wrapper("mark", name=name[len("pytest.mark.") :], args=list(args), kw=kw)
        if len(args) == 1 and not kw and type(args[0]) in (Func, Klass, Wrapper):
            if type(args[0]) is not Wrapper or args[0].kind != "param":
                mark.parts["args"] = []
                return attach_mark(args[0], mark)
        return mark
    if name in ("pathlib.Path", "pathlib.PosixPath"):
        out = operation_folding.path(run, args, kw, node)
    else:
        out = operation_folding.fold(run, name, args, kw, node)
    if out is not None:
        return out
    top = name.partition(".")[0]
    if args and typename(args[0]) in REFUSED.get(name, ()):
        run.throw("TypeError", node)
    run.assume("external", name, node)
    if top not in PURE or name.startswith(CHANGING) or run.wary and not name.startswith(SILENT):
        run.escape(*args, *kw.values())
    else:
        run.voiced((*args, *kw.values()))
    last = name.rpartition(".")[2]
    out = foreign(INSTANCES.get(name) or (name if last[:1].isupper() else None))
    if name in ("os.path.join", "os.path.dirname", "os.path.basename", "os.path.abspath"):
        out.kind = "str" if "str" in map(typename, args) else None
    elif name == "builtins.open":
        mode = args[1] if len(args) > 1 else kw.get("mode", Const("r"))
        if type(mode) is Const and isinstance(mode.value, str):
            out.known["reads"] = "bytes" if "b" in mode.value else "str"
    return out


UPWARD = frozenset(
    """Path abspath append curdir cwd dirname getcwd insert join normpath os pardir parent parents
    path pathlib realpath resolve str sys __file__""".split()
)


def ancestors(run, node):
    """The folders that `sys.path.insert(0, ...)` can add when it only walks up from its file."""
    names = {}
    for s in run.side.trees[run.path].body:
        for t in s.targets if isinstance(s, ast.Assign) else ():
            if isinstance(t, ast.Name):
                names.setdefault(t.id, []).append(s.value)
    pending, seen = [node], set()
    while pending:
        for x in ast.walk(pending.pop()):
            word = x.id if isinstance(x, ast.Name) else getattr(x, "attr", None)
            if word in names and len(names[word]) == 1 and isinstance(x, ast.Name):
                pending += names[word] if word not in seen else []
                seen.add(word)
            elif word is not None and word not in UPWARD:
                return None
            if isinstance(x, ast.Constant) and isinstance(x.value, str):
                if set(re.split(r"[/\\\\]", x.value)) - {"", ".", "..", "src", "lib", "python"}:
                    return None
    parts = run.path.split("/")[:-1]
    above = ["/".join(parts[:i]) for i in range(len(parts) + 1)]
    return frozenset(f"{a}/{s}".strip("/") for a in above for s in ("", "src", "lib", "python"))


def attach_mark(target, mark):
    if type(target) is Func:
        target.fields.setdefault("pytestmark", Seq("list")).items.append(mark)
    elif type(target) is Klass:
        own = target.ns.get("pytestmark")
        items = own.items if type(own) is Seq else [own] if own is not None else []
        target.ns["pytestmark"] = Seq("list", [*items, mark])
    elif type(target) is Wrapper:
        target.parts.setdefault("marks", []).append(mark)
    else:
        raise Stop("mark on an untracked definition")
    return target


@rule("builtins.len")
def _len(run, name, args, kw, node, f):
    v = args[0]
    if type(v) is Inst and v.data is None:
        return (yield from run.special(v, "__len__", [], node))
    if type(v) is Inst:
        out = yield from run.ask(v, "__len__", [], node)
        if out is not MISSING:
            return out
    if type(v) is Unknown and not run.wary:
        run.assume("opaque", "call", node)
    return length(run, run.data(v), node)


@rule("builtins.isinstance", "builtins.issubclass")
def _isinstance(run, name, args, kw, node, f):
    v, kind = args
    if type(kind) is Seq and kind.kind != "tuple":
        run.throw("TypeError", node)
    if name.endswith("issubclass"):
        if type(v) not in (Klass, Extern, Unknown):
            run.throw("TypeError", node)
        out = run.subclass(v, kind)
    else:
        out = run.instance(v, kind)
    if out is not True:
        for x in kind.items if type(kind) is Seq and kind.kind == "tuple" else [kind]:
            if type(x) in (Const, Map, Func) or type(x) is Seq and x.kind != "tuple":
                run.throw("TypeError", node)
    if out is None:
        link = (v, ("is", content(kind)), True) if type(v) is Unknown else None
        return Unknown("bool", link)
    return Const(out)


@rule("builtins.getattr", "builtins.hasattr")
def _getattr(run, name, args, kw, node, f):
    if type(args[1]) is not Const or not isinstance(args[1].value, str):
        raise Stop("dynamic attribute name")
    present = name.endswith("hasattr")
    handled = present or len(args) > 2
    run.catching += handled
    run.tries.append((AttributeError,) if handled else ())
    try:
        value = yield from run.getattr(args[0], args[1].value, node)
    except Raised as exc:
        value = exc
    finally:
        run.catching -= handled
        run.tries.pop()
    if type(value) is Raised:
        if not handled or not run.accepts(value, "AttributeError"):
            raise value
        return FALSE if present else args[2]
    unsure = type(args[0]) in (Unknown, Extern, Wrapper) and type(value) in (
        Unknown,
        Extern,
        Wrapper,
    )
    unsure |= type(value) is Wrapper and value.kind == "opaque_attribute"
    if present:
        return Unknown("bool") if unsure or type(value) is Unknown else TRUE
    if len(args) > 2 and unsure:
        return drawn([value, args[2]])
    return value


@rule("builtins.setattr")
def _setattr(run, name, args, kw, node, f):
    if type(args[1]) is not Const:
        raise Stop("dynamic attribute name")
    yield from run.setattr(args[0], args[1].value, args[2], node)
    return NONE


@rule("builtins.delattr")
def _delattr(run, name, args, kw, node, f):
    if len(args) != 2 or type(args[1]) is not Const:
        raise Stop("dynamic attribute name")
    yield from run.delattr(args[0], args[1].value, node)
    return NONE


@rule("codecs.lookup", "codecs.getencoder", "codecs.getdecoder")
def codec(run, name, args, kw, node, f):
    word = args[0].value if len(args) == 1 and type(args[0]) is Const else None
    if not isinstance(word, str):
        run.assume("external", name, node)
    elif encodings.normalize_encoding(word.lower()) not in CODECS:
        run.throw("LookupError", node)
    out = foreign()
    out.known["sure"] = True  # it does not fail
    return out


@rule("builtins.callable")
def _callable(run, name, args, kw, node, f):
    v = args[0]
    if type(v) in (Func, Method, Klass, Mock, Native):
        return TRUE
    if type(v) is Inst:
        found = run.find(v.cls, "__call__")
        return Unknown("bool") if found is None and v.cls.opaque else Const(found is not None)
    if type(v) in (Const, Seq, Map, Mod):
        return FALSE
    if type(v) is Unknown and v.kind in ("str", "int", "float", "bool", "list", "dict", "tuple"):
        return FALSE
    if type(v) is Wrapper and v.kind in ("partial", "cached", "manager", "external_method"):
        return TRUE
    return Unknown("bool")


@rule("builtins.iter")
def _iter(run, name, args, kw, node, f):
    if len(args) != 1:
        raise Stop("sentinel iterator")
    if type(args[0]) is Seq and shuffled(args[0]) is not args[0].items:
        return sequence(shuffled(args[0]))
    return (yield from run.iter(args[0], node))


@rule("builtins.next", "builtins.anext")
def _next(run, name, args, kw, node, f):
    if type(args[0]) in (Vague, Unknown):
        run.unsure(args[0], "__next__")
        vague = type(args[0]) is Vague
        one = args[0].element() if vague else foreign() if plain(args[0]) else Unknown()
        if len(args) > 1:
            return drawn([one, args[1]])
        if run.ending and not run.wary and run.choose("exhausted") == 1:
            run.throw("StopIteration", node)
        run.assume("opaque", "next", node)
        return one
    out = yield from run.once(args[0], node)
    if out is END:
        if len(args) > 1:
            return args[1]
        run.throw("StopIteration", node)
    return out


@rule("builtins.repr", "builtins.ascii")
def _repr(run, name, args, kw, node, f):
    hook = "__ascii__" if name == "builtins.ascii" else "__repr__"
    return (yield from run.text(args[0], hook, node))


@rule("builtins.format")
def _format(run, name, args, kw, node, f):
    return (yield from field_text(run, args[0], args[1] if len(args) > 1 else EMPTY, node))


@rule("builtins.print")
def _print(run, name, args, kw, node, f):
    known(run, kw, {"sep", "end", "file", "flush"}, node)
    if type(kw.get("file")) is Inst:
        run.escape(kw["file"])
    for x in args:
        yield from run.text(x, "__str__", node)
    return NONE


@rule("builtins.sorted")
def _sorted(run, name, args, kw, node, f):
    if len(args) != 1:
        run.throw("TypeError", node)
    items = yield from hinted(run, args[0], node)
    if items.open:
        return mixed("list", items)
    return Seq("list", (yield from sort(run, items.items, kw, node, f)))


@rule("builtins.min", "builtins.max")
def _extreme(run, name, args, kw, node, f):
    known(run, kw, {"key", "default"}, node)
    if len(args) > 1 and "default" in kw:
        run.throw("TypeError", node)
    items = args if len(args) > 1 else (yield from run.collect(args[0], node))
    if type(items) is Seq:
        if items.open:
            for x in (*items.items, kw.get("key", NONE)):
                run.expose(x, "ordering")
            return drawn([*items.items, *([kw["default"]] if "default" in kw else [])], items.open)
        items = items.items
    if not items:
        if "default" in kw:
            return kw["default"]
        run.throw("ValueError", node)
    keys = yield from ordering(run, items, kw, node, f)
    op, best, vague = ast.Lt() if name.endswith("min") else ast.Gt(), 0, False
    for i in range(1, len(items)):
        out = yield from run.compare(op, keys[i], keys[best], node)
        truth = yield from run.truth(out, node)
        vague |= truth is None
        best = i if truth else best
    return drawn(items) if vague else items[best]


@rule("builtins.sum")
def _sum(run, name, args, kw, node, f):
    total = args[1] if len(args) > 1 else kw.get("start", Const(0))
    if typename(total) in ("str", "bytes", "bytearray"):
        yield from run.iter(args[0], node)
        run.throw("TypeError", node)
    items = yield from run.collect(args[0], node)
    if items.open:
        for x in (total, *items.items):
            run.expose(x, "sum")
        run.assume("opaque", "sum", node)
        return drawn([*items.items, total], items.open)
    parts = [total, *items.items]
    for x in items.items:
        total = yield from run.binary(total, ast.Add(), x, node)
    if type(total) is Const and type(total.value) is float and all(type(x) is Const for x in parts):
        # Since Python 3.12 a sum of floats is more exact than adding one by one.
        values = [x.value for x in parts]
        try:
            exact = {sum(values), math.fsum(values)}
        except (OverflowError, ValueError):
            exact = set()
        if exact != {total.value}:
            return Unknown("float")
    return total


@rule("builtins.any", "builtins.all")
def _any(run, name, args, kw, node, f):
    wanted = name.endswith("any")
    it = yield from run.iter(args[0], node)
    if type(it) is Vague:
        return Unknown("bool")
    vague, mark = False, next(CLOCK)
    while True:
        v = yield from run.pull(it, node)
        if v is END:
            return Unknown("bool") if vague else Const(not wanted)
        vague |= bool(run.open_since(mark))
        truth = yield from run.truth(v, node)
        if truth is None:
            vague = True
            if run.choose("short circuit") == 1:
                return Const(wanted)
        elif truth is wanted:
            return Unknown("bool") if vague else Const(wanted)


@rule("builtins.abs", "builtins.round", "builtins.ord", "builtins.chr", "builtins.divmod")
def _numeric(run, name, args, kw, node, f):
    name = name.rpartition(".")[2]
    v = args[0]
    if type(v) is Inst and name in ("abs", "round"):
        return (yield from run.special(v, f"__{name}__", args[1:], node))
    if kw:
        return foreign()
    try:
        values = [python(x) for x in args]
    except ValueError:
        if name == "abs" and typename(v) in ("int", "float"):
            return foreign(typename(v))
        return foreign({"ord": "int", "chr": "str", "divmod": "tuple"}.get(name))
    if name == "round" and isinstance(values[-1], int) and values[1:] and abs(values[1]) > 4096:
        raise Stop("large number")
    try:
        return lift(getattr(builtins, name)(*values))
    except (TypeError, ValueError, ZeroDivisionError, OverflowError) as exc:
        run.throw(type(exc).__name__, node)


@rule("builtins.hash", "builtins.id")
def _hash(run, name, args, kw, node, f):
    if name.endswith("hash"):
        return (yield from hashing(run, args[0], node))
    return Unknown("int")
    yield


@rule("builtins.vars", "builtins.globals", "builtins.locals", "builtins.dir")
def _vars(run, name, args, kw, node, f):
    if args and type(args[0]) is Inst and name.endswith("vars"):
        return (yield from run.getattr(args[0], "__dict__", node))
    raise Stop("dynamic namespace")


@rule("builtins.eval", "builtins.exec", "builtins.compile", "builtins.__import__")
def _dynamic(run, name, args, kw, node, f):
    raise Stop("dynamic code")


@rule("importlib.import_module", "importlib.reload", "runpy.run_path", "runpy.run_module")
def _import(run, name, args, kw, node, f):
    if len(args) == 1 and type(args[0]) is Const and isinstance(args[0].value, str):
        if args[0].value.startswith("."):
            raise Stop("dynamic import")
        return run.load_module(args[0].value, run.path, node)
    raise Stop("dynamic import")


@rule("functools.partial")
def _partial(run, name, args, kw, node, f):
    if getattr(args, "loose", False):
        raise Stop("dynamic call arguments")
    if type(args[0]) in (Const, Seq, Map):
        run.throw("TypeError", node)
    return Wrapper("partial", fn=args[0], args=list(args[1:]), kw=kw)


@rule("functools.partialmethod")
def _partialmethod(run, name, args, kw, node, f):
    return Wrapper("partialmethod", fn=args[0], args=list(args[1:]), kw=kw)


@rule("functools.wraps", "functools.update_wrapper")
def _wraps(run, name, args, kw, node, f):
    if len(args) == 2:
        return apply(run, Wrapper("wraps", fn=args[1]), Args([args[0]]), {}, node, f)
    return Wrapper("wraps", fn=args[0])


@rule("functools.lru_cache", "functools.cache")
def _cache(run, name, args, kw, node, f):
    if len(args) == 1 and type(args[0]) in (Func, Method, Klass, Wrapper):
        return Wrapper("cached", fn=args[0], limit=None if name.endswith(".cache") else 128)
    size = args[0] if args else kw.get("maxsize", Const(128))
    typed = args[1] if len(args) > 1 else kw.get("typed", FALSE)
    if type(size) is not Const or type(typed) is not Const:
        raise Stop("dynamic cache size")
    return Wrapper("cache_factory", limit=size.value, typed=bool(typed.value))


@rule("functools.cached_property")
def _cached_property(run, name, args, kw, node, f):
    return Wrapper("cached_property", fn=args[0])


@rule("functools.reduce")
def _reduce(run, name, args, kw, node, f):
    it = yield from run.iter(args[1], node)
    if type(it) is Vague:
        return Unknown()
    total = args[2] if len(args) > 2 else (yield from run.next(it, node))
    if total is END:
        run.throw("TypeError", node)
    while True:
        v = yield from run.next(it, node)
        if v is END:
            return total
        total = yield from run.call(args[0], Args([total, v]), {}, node, f)


@rule("functools.singledispatch")
def _singledispatch(run, name, args, kw, node, f):
    return Wrapper("singledispatch", fn=args[0], table=[])


@rule("abc.abstractmethod")
def _abstract(run, name, args, kw, node, f):
    if type(args[0]) in (Func, Wrapper):
        table = args[0].fields if type(args[0]) is Func else args[0].parts
        table["abstract"] = TRUE
    return args[0]


def unfinished(cls):
    """A visible abstract member of a class that checks them at construction."""

    def abstract(v):
        table = v.fields if type(v) is Func else v.parts if type(v) is Wrapper else {}
        return "abstract" in table or any(
            abstract(table[k]) for k in ("fn", "fget", "fset", "fdel") if k in table
        )

    if not any(
        c.name in ("abc.ABC", "typing.Protocol") if type(c) is Extern else c.meta.get("abc")
        for c in cls.mro
    ):
        return False
    seen = {}
    for c in cls.mro:
        for name, value in c.ns.items() if type(c) is Klass else ():
            seen.setdefault(name, value)
    return any(abstract(v) for v in seen.values())


@rule(
    "typing.final",
    "typing.no_type_check",
    "typing.runtime_checkable",
    "typing_extensions.final",
    "typing_extensions.runtime_checkable",
    "types.coroutine",
    "enum.unique",
    "unittest.expectedFailure",
)
def _transparent(run, name, args, kw, node, f):
    return args[0]


@rule("functools.total_ordering")
def _total_ordering(run, name, args, kw, node, f):
    for method in ("__lt__", "__le__", "__gt__", "__ge__"):
        found = run.find(args[0], method) if type(args[0]) is Klass else None
        if found is not None and type(found[0]) is Native:
            args[0].ns[method] = Wrapper("total_ordering")
    return args[0]


@rule(
    "pytest.MonkeyPatch",
    "pytest.MonkeyPatch.context",
    "_pytest.monkeypatch.MonkeyPatch",
    "_pytest.monkeypatch.MonkeyPatch.context",
)
def _monkeypatch(run, name, args, kw, node, f):
    return Wrapper("monkeypatch", undo=[])


@rule("typing.overload")
def _overload(run, name, args, kw, node, f):
    return Extern("typing.overload")  # a stub that keeps nothing of the function


@rule("typing.cast")
def _cast(run, name, args, kw, node, f):
    return args[1]


@rule("typing.TypeVar", "typing.NewType", "typing_extensions.TypeVar", "typing.ParamSpec")
def _typevar(run, name, args, kw, node, f):
    if name.endswith("NewType"):
        return Wrapper("getter", fn=unchanged)
    return Extern("typing.TypeVar")


@rule("contextlib.contextmanager", "contextlib.asynccontextmanager")
def _manager(run, name, args, kw, node, f):
    return Wrapper("manager", fn=args[0])


@rule("contextlib.suppress")
def _suppress(run, name, args, kw, node, f):
    return Wrapper("suppress", kinds=list(args))


@rule("contextlib.nullcontext")
def _nullcontext(run, name, args, kw, node, f):
    return Wrapper("null", value=args[0] if args else kw.get("enter_result", NONE))


@rule("contextlib.redirect_stdout", "contextlib.redirect_stderr", "contextlib.closing")
def _redirect(run, name, args, kw, node, f):
    if not name.endswith("closing") and type(args[0]) in (Inst, Mock):
        raise Stop("redirected output")
    return Wrapper("closing" if name.endswith("closing") else "null", value=args[0])


@rule("dataclasses.dataclass")
def _dataclass(run, name, args, kw, node, f):
    for option in kw:
        run.since(f"dataclass({option}=)", "TypeError", node)
    if args and type(args[0]) is Klass:
        return dataclass(run, args[0], kw)
    return Wrapper("dataclass_factory", kw=kw)


@rule("dataclasses.field")
def _field(run, name, args, kw, node, f):
    return Wrapper("field", kw=kw)


@rule("dataclasses.asdict")
def _asdict(run, name, args, kw, node, f):
    v = args[0]
    if type(v) is Inst and v.cls.style == "dataclass" and not v.open and not kw:
        names = [x[0] for x in v.cls.meta["fields"] if not x[5]]
        if all(n in v.fields and type(v.fields[n]) is Const for n in names):
            return Map({key(Const(n)): (Const(n), v.fields[n]) for n in names})
    for x in kw.values():
        run.expose(x, name)
    return mixed("dict", *(v.fields.values() if type(v) is Inst else [v]))


@rule("dataclasses.replace")
def _replace(run, name, args, kw, node, f):
    v = args[0]
    if type(v) is not Inst or v.open:
        return Unknown()
    fields = v.cls.meta.get("fields", ())
    if any(x[0] in kw and not x[3] for x in fields):
        run.throw("ValueError", node)
    names = {x[0] for x in fields if x[3]}
    merged = {k: x for k, x in v.fields.items() if k in names} | kw
    return (yield from run.construct(v.cls, Args(), merged, node, f))


@rule("enum.auto")
def _auto(run, name, args, kw, node, f):
    return Unknown("enum.auto")


@rule("collections.namedtuple")
def _namedtuple(run, name, args, kw, node, f):
    if type(args[0]) is not Const:
        raise Stop("dynamic tuple type")
    try:
        names = python(args[1])
    except ValueError:
        raise Stop("dynamic tuple type") from None
    names = names.replace(",", " ").split() if isinstance(names, str) else [*map(str, names)]
    if "rename" in kw:
        raise Stop("renamed tuple fields")
    valid = all(n.isidentifier() and not iskeyword(n) for n in [str(args[0].value), *names])
    if not valid or len({*names}) < len(names) or any(n.startswith("_") for n in names):
        run.throw("ValueError", node)
    cls = Klass(args[0].value, [NATIVE["tuple"]], module=f.module if f else None)
    cls.mro = [cls, NATIVE["tuple"], NATIVE["object"]]
    defaults = kw.get("defaults")
    values = [None] * len(names)
    if type(defaults) is Seq and defaults.items:
        if len(defaults.items) > len(names):
            run.throw("TypeError", node)
        values[-len(defaults.items) :] = defaults.items
    name_fields(cls, list(zip(names, values, strict=True)))
    return cls


@rule("collections.OrderedDict", "collections.Counter")
def _ordered(run, name, args, kw, node, f):
    kind = name.rpartition(".")[2]
    out = Map(kind="collections.Counter" if kind == "Counter" else "collections.OrderedDict")
    if kind == "Counter":
        yield from tally(run, out, "update", args, kw, node)
        return out
    yield from update(run, out, args, kw, node)
    return out


@rule("collections.defaultdict")
def _defaultdict(run, name, args, kw, node, f):
    factory = args[0] if args else None
    if type(factory) in (Seq, Map) or type(factory) is Const and factory.value is not None:
        run.throw("TypeError", node)
    if type(factory) is Const:
        factory = None
    out = Map(kind="collections.defaultdict", factory=factory)
    yield from update(run, out, args[1:], kw, node)
    return out


@rule("collections.deque")
def _deque(run, name, args, kw, node, f):
    items = yield from run.collect(args[0], node) if args else iter(())
    if "maxlen" in kw or len(args) > 1:
        run.expose(items, name)
        return Unknown()
    return Seq("collections.deque", shuffled(items) if items else [], items.open if items else 0)


COPYING = """__deepcopy__ __copy__ __reduce__ __reduce_ex__ __getstate__ __setstate__ __getnewargs__
    __getnewargs_ex__ __new__ __getattr__""".split()
FILLING = "__iter__ __setitem__ append extend items".split()  # of a subclass of a builtin container


@rule("copy.copy", "copy.deepcopy")
def _copy(run, name, args, kw, node, f):
    v = args[0]
    deep = name.endswith("deepcopy")
    pending, seen = [v], set()
    while pending:
        x = pending.pop()
        if id(x) in seen:
            continue
        seen.add(id(x))
        if type(x) is Inst:
            run.consult(x, None)
            hooks = COPYING if x.data is None else (*COPYING, *FILLING)
            for hook in hooks if x.cls.style != "exception" else (*COPYING, "__init__"):
                if hook == ("__copy__" if deep else "__deepcopy__"):
                    continue  # never asked for by the other function
                found = run.find(x.cls, hook)
                if found is not None and type(found[0]) is not Native:
                    raise Stop("custom copy protocol")
            pending += [*x.fields.values(), x.data] if deep else []
        elif deep and type(x) is Seq:
            pending += x.items
        elif deep and type(x) is Map:
            pending += [b for _, b in x.items.values()]
    return duplicate(v, deep, {})


def duplicate(v, deep, seen, depth=0):
    if id(v) in seen:
        return seen[id(v)]
    if depth > 20:
        return Unknown()
    if type(v) is Seq:
        out = seen[id(v)] = Seq(v.kind, v.items, v.open)
        if deep:
            out.items = [duplicate(x, deep, seen, depth + 1) for x in v.items]
        return out
    if type(v) is Map:
        out = seen[id(v)] = Map(v.items, v.open, v.factory, v.kind)
        if deep:
            out.items = {
                k: (a, duplicate(b, deep, seen, depth + 1)) for k, (a, b) in v.items.items()
            }
        return out
    if type(v) is Inst and v.cls.style != "enum":
        out = seen[id(v)] = Inst(v.cls)
        out.open = v.open
        out.fields = {
            k: duplicate(x, deep, seen, depth + 1) if deep else x for k, x in v.fields.items()
        }
        out.data = duplicate(v.data, deep, seen, depth + 1) if v.data is not None else None
        return out
    return v


@rule("itertools.chain", "itertools.chain.from_iterable")
def _chain(run, name, args, kw, node, f):
    parts = Seq("tuple", args) if name.endswith("chain") else args[0]
    if type(parts) is Seq and not parts.open and all(type(a) in (Seq, Map) for a in parts.items):
        if any(a.open for a in parts.items):
            return loose(*parts.items)
    outer = yield from run.iter(parts, node)
    if type(outer) is Vague:
        return outer
    inner = [None]

    def pull():
        while True:
            if inner[0] is None:
                box = yield from run.next(outer, node)
                if box is END:
                    return END
                inner[0] = yield from run.iter(box, node)
                if type(inner[0]) is Vague:
                    raise Stop("undecided member of a chain")
            value = yield from run.pull(inner[0], node)
            if value is not END:
                return value
            inner[0] = None

    return Iter(pull, [outer, *args])


@rule("itertools.count")
def _count(run, name, args, kw, node, f):
    start = args[0] if args else kw.get("start", Const(0))
    step = args[1] if len(args) > 1 else kw.get("step", Const(1))
    if type(start) is not Const or type(step) is not Const:
        return Vague()
    state = [start.value]

    def pull():
        state[0] += step.value
        return Const(state[0] - step.value)
        yield

    return Iter(pull, [])


@rule("itertools.repeat", "itertools.cycle")
def _repeat(run, name, args, kw, node, f):
    if name.endswith("cycle"):
        it = yield from run.iter(args[0], node)
        if type(it) is Vague:
            return it
        saved, place = [], [None]

        def turn():
            if place[0] is None:
                value = yield from run.next(it, node)
                if value is not END:
                    saved.append(value)
                    return value
                place[0] = 0
            if not saved:
                return END
            place[0] += 1
            return saved[(place[0] - 1) % len(saved)]

        return Iter(turn, [it])
    times = args[1] if len(args) > 1 else kw.get("times")
    if times is not None:
        if type(times) is not Const:
            return loose(Seq("tuple", args[:1]))
        if type(times.value) is not int or times.value > LIMITS["items"]:
            raise Stop("container limit")
        return sequence([args[0]] * times.value)

    def pull():
        return args[0]
        yield

    return Iter(pull, args)


@rule("itertools.product", "itertools.combinations", "itertools.permutations")
def _product(run, name, args, kw, node, f):
    pools = []
    for a in args[:1] if not name.endswith("product") else args:
        pools.append((yield from run.collect(a, node)))
    width = args[1] if len(args) > 1 else None
    if kw or any(p.open for p in pools):
        return loose(*pools)
    if name.endswith("product"):
        made = itertools.product(*[p.items for p in pools])
    elif type(width) is Const and isinstance(width.value, int):
        made = getattr(itertools, name.rpartition(".")[2])(pools[0].items, width.value)
    else:
        return Vague()
    out = [Seq("tuple", x) for x in itertools.islice(made, LIMITS["items"] + 1)]
    if len(out) > LIMITS["items"]:
        raise Stop("container limit")
    return sequence(out)


@rule("itertools.islice")
def _islice(run, name, args, kw, node, f):
    it = yield from run.iter(args[0], node)
    bounds = []
    for a in args[1:]:
        bounds.append((yield from integer(run, a, node)))
    try:
        bounds = [python(a) for a in bounds]
        if any(type(x) is int and x < 0 for x in bounds) or bounds[2:] == [0]:
            run.throw("ValueError", node)
        cut = slice(*bounds)
        low, high, step = cut.start or 0, cut.stop, cut.step or 1
    except (ValueError, TypeError):
        return Vague()
    if type(it) is Vague:
        return it
    state = [0]

    def pull():
        while high is None or state[0] < high:
            value = yield from run.next(it, node)
            if value is END:
                return END
            state[0] += 1
            if state[0] > low and (state[0] - 1 - low) % step == 0:
                return value
        return END

    return Iter(pull, [it])


@rule("itertools.zip_longest")
def _zip_longest(run, name, args, kw, node, f):
    its, fill = [], kw.get("fillvalue", NONE)
    for a in args:
        its.append((yield from run.iter(a, node)))
    if any(type(i) is Vague for i in its):
        return Vague(None, all(type(i) is Vague and i.outside for i in its) and plain(fill))
    ended = set()

    def pull():
        row = []
        for n, i in enumerate(its):
            value = END if n in ended else (yield from run.next(i, node))
            if value is END:
                ended.add(n)
            row.append(fill if value is END else value)
        return END if len(ended) == len(its) else Seq("tuple", row)

    return Iter(pull, its)


@rule("itertools.takewhile", "itertools.dropwhile", "itertools.filterfalse")
def _while(run, name, args, kw, node, f):
    it = yield from run.iter(args[1], node)
    if type(it) is Vague:
        run.expose(args[0], name)
        return it
    kind, active = name.rpartition(".")[2], [True]

    def pull():
        while active[0] or kind != "takewhile":
            x = yield from run.next(it, node)
            if x is END or not active[0]:
                return x
            out = (
                x
                if type(args[0]) is Const
                else (yield from run.call(args[0], Args([x]), {}, node, f))
            )
            truth = yield from run.truth(out, node)
            if truth is None:
                raise Stop(f"undecided {kind}")
            active[0] = kind == "filterfalse" or truth
            if truth is (kind == "takewhile"):
                return x
        return END

    return Iter(pull, [args[0], it])


@rule("itertools.accumulate")
def _accumulate(run, name, args, kw, node, f):
    it = yield from run.iter(args[0], node)
    fn = args[1] if len(args) > 1 else kw.get("func", NONE)
    if type(it) is Vague or "initial" in kw:
        run.expose(fn, name)
        return Vague()
    total = [None]

    def pull():
        x = yield from run.next(it, node)
        if x is not END and total[0] is not None and type(fn) is Const:
            x = yield from run.binary(total[0], ast.Add(), x, node)
        elif x is not END and total[0] is not None:
            x = yield from run.call(fn, Args([total[0], x]), {}, node, f)
        total[0] = x
        return x

    return Iter(pull, [fn, it])


@rule("operator.itemgetter", "operator.attrgetter")
def _getter(run, name, args, kw, node, f):
    by_item = name.endswith("itemgetter")

    def one(v, wanted):
        if by_item:
            return (yield from run.getitem(v, wanted, node))
        if type(wanted) is not Const:
            raise Stop("dynamic attribute name")
        for part in str(wanted.value).split("."):
            v = yield from run.getattr(v, part, node)
        return v

    def get(v):
        if len(args) == 1:
            return (yield from one(v, args[0]))
        out = []
        for wanted in args:
            out.append((yield from one(v, wanted)))
        return Seq("tuple", out)

    return Wrapper("getter", fn=get)


@rule(*[f"operator.{n}" for n in [*operation_folding.OPERATORS, *operation_folding.BINARY]])
def _operator(run, name, args, kw, node, f):
    last = name.rpartition(".")[2]
    if last in operation_folding.OPERATORS:
        op = getattr(ast, operation_folding.OPERATORS[last])()
        return (yield from run.compare(op, args[0], args[1], node))
    return (
        yield from run.binary(
            args[0], getattr(ast, operation_folding.BINARY[last])(), args[1], node
        )
    )


@rule("json.dumps", "json.dump")
def _dumps(run, name, args, kw, node, f):
    encoder = None
    if name == "json.dumps" and kw.keys() <= {"indent", "sort_keys", "ensure_ascii", "separators"}:
        if operation_folding.constant([*args, *kw.values()]):
            values, options = operation_folding.closed(args, kw)
            if options.get("indent") in (None, *range(9)):
                out = operation_folding.attempt(run, json.dumps, values, options, node)
                return out or Unknown("str")
    if type(kw.get("cls", NONE)) not in (Klass, Const):
        for v in (*args, *kw.values()):
            run.expose(v, name)
        run.assume("external", name, node)
        return Unknown("str")
    if type(kw.get("cls")) is Klass:
        encoder = Inst(kw["cls"])
        encoder.open = True
        for name in ("encode", "iterencode", "__init__"):
            found = run.find(kw["cls"], name)
            if found is not None and type(found[0]) is Func:
                raise Stop("custom encoder protocol")
    default = kw.get("default")
    if type(default) is Const:
        default = None
    value = args[0] if args else kw.get("obj")
    if value is None:
        raise Stop("dynamic call arguments")
    yield from encode(run, value, encoder, default, node)
    return Unknown("str")


@rule("json.loads")
def _loads(run, name, args, kw, node, f):
    if kw:
        for v in kw.values():
            run.expose(v, name)
        run.escape(*kw.values())
        return foreign() if all(map(plain, kw.values())) else Unknown()
    if not args or type(args[0]) is not Const:
        return foreign()
    if not isinstance(args[0].value, (str, bytes)) or len(args[0].value) > LIMITS["text"]:
        return foreign()
    try:
        return lift(json.loads(args[0].value))
    except (ValueError, RecursionError):
        raise Raised(foreign("json.JSONDecodeError"), node, run.path) from None


@rule("ast.parse")
def _parse(run, name, args, kw, node, f):
    if len(args) != 1 or kw or type(args[0]) is not Const or not isinstance(args[0].value, str):
        return foreign()
    try:
        tree = ast.parse(args[0].value)
    except (SyntaxError, ValueError, RecursionError):
        run.throw("SyntaxError", node)
    return Host(tree)


@rule("ast.walk", "ast.iter_child_nodes")
def _walk(run, name, args, kw, node, f):
    if type(args[0]) is not Host:
        return Vague(None, plain(args[0]))
    walk = ast.walk if name.endswith("walk") else ast.iter_child_nodes
    out = [Host(x) for x in walk(args[0].node)]
    if len(out) > LIMITS["items"]:
        raise Stop("container limit")
    return sequence(out)


@rule("textwrap.dedent", "inspect.cleandoc")
def _dedent(run, name, args, kw, node, f):
    import inspect
    import textwrap

    if type(args[0]) is not Const or not isinstance(args[0].value, str):
        return Unknown("str")
    fn = inspect.cleandoc if name.endswith("cleandoc") else textwrap.dedent
    return Const(fn(args[0].value))


@rule("inspect.iscoroutinefunction", "inspect.isgeneratorfunction", "inspect.isfunction")
def _inspect(run, name, args, kw, node, f):
    v = args[0]
    v = v.func if type(v) is Method else v
    name = name.rpartition(".")[2]
    if type(v) is not Func:
        return Unknown("bool") if type(v) in (Unknown, Wrapper, Extern, Mock) else FALSE
    if name == "isfunction":
        return Const(type(args[0]) is Func)
    awaited = isinstance(v.node, ast.AsyncFunctionDef)
    yields = run.world.scope(v.node).generator
    return Const(
        yields and not awaited if name == "isgeneratorfunction" else awaited and not yields
    )


@rule("asyncio.run")
def _asyncio_run(run, name, args, kw, node, f):
    return (yield from run.await_(args[0], node))


@rule("asyncio.gather")
def _gather(run, name, args, kw, node, f):
    if kw:
        raise Stop("gathered exceptions")
    out = []
    for a in args:
        try:
            out.append((yield from run.await_(a, node)))
        except Raised:
            if len(args) > 1:
                raise Stop("failure among gathered awaitables") from None
            raise
    return Wrapper("ready", value=Seq("list", out))


@rule("asyncio.get_event_loop", "asyncio.new_event_loop", "asyncio.get_running_loop")
def _loop(run, name, args, kw, node, f):
    if name.endswith("running_loop"):
        run.fallible(name, node)
    return Wrapper("loop")


@rule("asyncio.create_task", "asyncio.ensure_future", "asyncio.wait_for", "asyncio.shield")
def _task(run, name, args, kw, node, f):
    if name.endswith("wait_for"):
        run.fallible(name, node)
    return args[0]


@rule("asyncio.sleep")
def _sleep(run, name, args, kw, node, f):
    run.assume("external", name, node)
    return Wrapper("ready", value=args[1] if len(args) > 1 else kw.get("result", NONE))


@rule("warnings.catch_warnings")
def _catch(run, name, args, kw, node, f):
    return Wrapper("null", value=foreign("list"))


@rule("time.sleep")
def _pause(run, name, args, kw, node, f):
    run.assume("external", name, node)
    return NONE


@rule("warnings.warn", "warnings.simplefilter", "warnings.filterwarnings")
def _quiet(run, name, args, kw, node, f):
    if name.endswith("warn"):
        kind = args[1] if len(args) > 1 else kw.get("category")
        if type(kind) is Klass and kind.node is not None and args and type(args[0]) is not Inst:
            made = yield from run.call(kind, Args(args[:1]), {}, node, f)
            run.expose(made, name)
        kinds = run.expecting[-1] if run.expecting else Seq("tuple")
        if warned(kinds) and expected(kinds) is None:
            raise Stop("project warning that is expected as an error")
        run.assume("external", name, node)  # a filter can turn it into an exception
    return NONE


@rule("sys.exit", "builtins.exit", "builtins.quit")
def _exit(run, name, args, kw, node, f):
    run.throw("SystemExit", node, *args)


@rule("sys.exc_info")
def _exc_info(run, name, args, kw, node, f):
    if f is not None and f.handling is not None:
        value = f.handling.value
        return Seq("tuple", [run.type(value), value, Unknown("traceback")])
    return foreign("tuple")


# Test tools


@rule("pytest.raises")
def _raises(run, name, args, kw, node, f):
    w = Wrapper("raises", kinds=args[0], info=Wrapper("raises_info"), pattern=NONE)
    if len(args) < 2:
        w.parts["pattern"] = kw.get("match", NONE)
        return w
    return (yield from attempt(run, w, args[1], Args(args[2:]), kw, node, f))
    yield


@rule("pytest.warns", "pytest.deprecated_call")
def _warns(run, name, args, kw, node, f):
    if len(args) > 1:
        yield from run.call(args[1], Args(args[2:]), kw, node, f)
        return foreign("list")
    return Wrapper("null", value=foreign("list"))


@rule("pytest.approx")
def _approx(run, name, args, kw, node, f):
    return foreign()


@rule("pytest.fail")
def _fail(run, name, args, kw, node, f):
    raise Raised(Unknown("_pytest.outcomes.Failed"), node, run.path)


@rule("pytest.skip", "pytest.xfail", "pytest.exit")
def _skip(run, name, args, kw, node, f):
    raise Stop("skipped test")


@rule("pytest.importorskip")
def _importorskip(run, name, args, kw, node, f):
    if type(args[0]) is not Const:
        raise Stop("dynamic import")
    return run.load_module(args[0].value, run.path, node)


@rule("pytest.param")
def _param(run, name, args, kw, node, f):
    return Wrapper("param", args=list(args), marks=kw.get("marks"))


@rule("pytest.fixture", "pytest_asyncio.fixture", "pytest.yield_fixture")
def _fixture(run, name, args, kw, node, f):
    if len(args) == 1 and type(args[0]) in (Func, Wrapper):
        return Wrapper("fixture", fn=args[0], options=kw)
    if args:
        kw = {"scope": args[0]} | kw
    return Wrapper("fixture_factory", options=kw)


@rule("unittest.skip", "unittest.skipIf", "unittest.skipUnless")
def _unittest_skip(run, name, args, kw, node, f):
    name = name.rpartition(".")[2]
    if name == "skip":
        return Wrapper("mark", name="skip", args=list(args), kw=kw)
    truth = yield from run.truth(args[0], node)
    if truth is None:
        return Wrapper("mark", name="skipif", args=[Unknown("bool")], kw={})
    hidden = truth is (name == "skipIf")
    return Wrapper("mark", name="skip" if hidden else "ran", args=[], kw={})


@rule("unittest.mock.patch")
def _patch(run, name, args, kw, node, f):
    return patch(run, args, kw, node, True)


@rule("unittest.mock.patch.object")
def _patch_object(run, name, args, kw, node, f):
    return patch(run, args, kw, node, False)


@rule("unittest.mock.patch.dict")
def _patch_dict(run, name, args, kw, node, f):
    clear = kw.pop("clear", FALSE)
    values = args[1:] or ([kw.pop("values")] if "values" in kw else [])
    box = args[0]
    if type(box) is Const:
        owner, name = yield from locate(run, box, node)
        box = yield from run.getattr(owner, name, node)
    return Wrapper(
        "patch_dict",
        box=box,
        values=values,
        kw=kw,
        clear=type(clear) is Const and bool(clear.value),
    )


@rule("unittest.mock.Mock", "unittest.mock.MagicMock", "unittest.mock.AsyncMock")
def _mock(run, name, args, kw, node, f):
    out = Mock(kind=name.rpartition(".")[2])
    specs = [*args, *(kw[k] for k in ("spec", "spec_set") if k in kw)]
    if specs and not (type(specs[0]) is Const and specs[0].value is None):
        out.spec = specs[0]
    configure(out, {k: v for k, v in kw.items() if k not in ("spec", "spec_set", "name", "unsafe")})
    return out


@rule("unittest.mock.patch.multiple", "unittest.mock.seal")
def _patch_multiple(run, name, args, kw, node, f):
    raise Stop("unsupported mock operation")


@rule("unittest.mock.call")
def _mock_assertion(run, name, args, kw, node, f):
    return foreign()


@rule("unittest.main", "pytest.main")
def _main(run, name, args, kw, node, f):
    return foreign()

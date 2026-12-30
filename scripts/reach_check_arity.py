"""Argument checks for the operations of the interpreter that the evaluator models itself."""

import builtins
import functools
import inspect
import typing

from scripts.reach_check_host import LIBRARY

ANY = 1_000
# (fewest, most positional arguments, allowed keywords). None allows every keyword.
TYPES = {
    "bool": (0, 1, ()),
    "bytearray": (0, 3, ("source", "encoding", "errors")),
    "bytes": (0, 3, ("source", "encoding", "errors")),
    "classmethod": (1, 1, ()),
    "complex": (0, 2, ("real", "imag")),
    "dict": (0, 1, None),
    "enumerate": (0, 2, ("iterable", "start")),
    "filter": (2, 2, ()),
    "float": (0, 1, ()),
    "frozenset": (0, 1, ()),
    "int": (0, 2, ("base",)),
    "list": (0, 1, ()),
    "map": (2, ANY, ("strict",)),
    "object": (0, 0, ()),
    "property": (0, 4, ("fget", "fset", "fdel", "doc")),
    "range": (1, 3, ()),
    "reversed": (1, 1, ()),
    "set": (0, 1, ()),
    "slice": (1, 3, ()),
    "staticmethod": (1, 1, ()),
    "str": (0, 3, ("object", "encoding", "errors")),
    "super": (0, 2, ()),
    "tuple": (0, 1, ()),
    "type": (1, 3, None),
    "zip": (0, ANY, ("strict",)),
}
FUNCTIONS = {
    "anext": (1, 2, ()),
    "dir": (0, 1, ()),
    "getattr": (2, 3, ()),
    "iter": (1, 2, ()),
    "max": (1, ANY, ("key", "default")),
    "min": (1, ANY, ("key", "default")),
    "next": (1, 2, ()),
    "vars": (0, 1, ()),
}
ERRORS = {
    "AttributeError": (0, ANY, ("name", "obj")),
    "BaseExceptionGroup": (2, 2, ()),
    "ExceptionGroup": (2, 2, ()),
    "ImportError": (0, ANY, ("name", "path")),
    "ModuleNotFoundError": (0, ANY, ("name", "path")),
    "NameError": (0, ANY, ("name",)),
    "UnboundLocalError": (0, ANY, ("name",)),
    "UnicodeDecodeError": (5, 5, ()),
    "UnicodeEncodeError": (5, 5, ()),
    "UnicodeTranslateError": (4, 4, ()),
}
METHODS = {
    (owner, name): (low, high, keywords)
    for owner, low, high, keywords, names in (
        ("dict", 1, 2, (), "pop"),
        ("dict", 0, 0, (), "keys items values clear copy"),
        ("dict", 0, 1, None, "update"),
        ("set", 1, 1, (), "add discard remove isdisjoint issubset issuperset"),
        ("set", 1, 1, (), "symmetric_difference symmetric_difference_update"),
        ("set", 0, 0, (), "clear copy pop"),
        ("set", 0, ANY, (), "difference difference_update intersection intersection_update"),
        ("set", 0, ANY, (), "union update"),
        ("frozenset", 1, 1, (), "isdisjoint issubset issuperset symmetric_difference"),
        ("frozenset", 0, 0, (), "copy"),
        ("frozenset", 0, ANY, (), "difference intersection union"),
        ("str", 1, 3, (), "count find index rfind rindex startswith endswith"),
        ("str", 1, 1, (), "format_map"),
        ("bytes", 1, 3, (), "count find index rfind rindex startswith endswith"),
        ("bytes", 0, 0, (), "capitalize isalnum isalpha isascii isdigit islower isspace istitle"),
        ("bytes", 0, 0, (), "isupper lower swapcase title upper"),
    )
    for name in names.split()
}


VARIABLE = ("bound", "covariant", "contravariant", "infer_variance", "default")
# Functions and classes of the standard library without a readable signature.
NAMES = {
    name: (low, high, keywords)
    for low, high, keywords, names in (
        (0, 0, (), "time.time time.time_ns time.monotonic time.monotonic_ns time.perf_counter"),
        (0, 0, (), "time.perf_counter_ns time.process_time time.tzset socket.gethostname"),
        (0, 0, (), "threading.Lock threading.get_ident os.getpid os.getcwd"),
        (0, 1, (), "time.localtime time.gmtime time.ctime time.asctime socket.gethostbyname"),
        (1, 1, (), "time.sleep time.mktime socket.inet_aton"),
        (1, 2, (), "time.strftime time.strptime"),
        (1, 2, None, "csv.reader csv.writer"),
        (1, ANY, VARIABLE, "typing.TypeVar"),
        (1, 1, VARIABLE, "typing.ParamSpec"),
        (1, 1, (), "functools.cached_property"),
        (1, ANY, None, "functools.partial"),
    )
    for name in names.split()
}
# These pass their operands on, but the command itself is needed.
COMMANDS = ("subprocess.run", "subprocess.call", "subprocess.check_call", "subprocess.check_output")
# How many types the generic names of typing take, by the class that they stand for.
PARAMETERS = {
    form.__origin__: form._nparams
    for form in vars(typing).values()
    if getattr(form, "_nparams", -1) > 0 and hasattr(form, "__origin__")
}


@functools.lru_cache(maxsize=4096)
def named_signature(path):
    module, _, name = path.rpartition(".")
    if path in COMMANDS:
        return inspect.signature(lambda args, *more, **options: None)
    try:
        return inspect.signature(getattr(LIBRARY[module], name))
    except (KeyError, AttributeError, TypeError, ValueError):
        return None


def misfit(path, args, kwargs):
    """Whether a name of the standard library cannot take these operands in this release."""
    if path in NAMES:
        low, high, keywords = NAMES[path]
        unknown = keywords is not None and any(k not in keywords for k in kwargs)
        return unknown or not low <= len(args) <= high
    signature = named_signature(path)
    try:
        return signature is not None and signature.bind(*args, **kwargs) is None
    except TypeError:
        return True


def refuses(owner, name, args, kwargs):
    """Whether a call raises TypeError because of the number or names of its arguments.

    The owner is None for a function of the builtins module. The name is None for a constructor.
    """
    if owner is None:
        rule = FUNCTIONS.get(name)
    elif name is None and owner.__module__ != "builtins":
        rule = (0, ANY, None)
    elif name is None and issubclass(owner, BaseException):
        rule = ERRORS.get(owner.__name__, (0, ANY, ()))
    elif name is None:
        rule = TYPES.get(owner.__name__)
    else:
        rule = METHODS.get((owner.__name__, name))
    if rule is not None:
        low, high, keywords = rule
        unknown = keywords is not None and any(k not in keywords for k in kwargs)
        return unknown or not low <= len(args) <= high
    signature = signature_of(owner, name)
    if signature is None:
        return False
    try:
        signature.bind(*(() if owner is None else (None,)), *args, **kwargs)
    except TypeError:
        return True
    return False


@functools.lru_cache(maxsize=4096)
def signature_of(owner, name):
    if name is None:
        return None
    host = getattr(builtins, name, None) if owner is None else vars(owner).get(name)
    if host is None or not callable(host):
        return None
    try:
        return inspect.signature(host)
    except (TypeError, ValueError):
        return None

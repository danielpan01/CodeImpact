"""Outside calls that return normally inside an expected failure too (contract, section 4).

This holds only for known operands and keywords that the documentation accepts. `RULES` has the
parameters of the usual calls. A call that the documentation rejects supports no claim anywhere.
Inside an expected failure a call without a sure answer supports none either.
"""

import datetime
import functools
import io
import logging
import numbers
import pathlib
import re
import uuid

from scripts.reach_check_values import MISSING, PLAIN, Cls, Dct, Lst, Native, Out, Tup, class_of

# Whole modules of the list and the names in them that can fail.
MODULES = {
    "threading": (),
    "_thread": (),  # the locks of threading
    "unittest.mock": (),
    "logging": ("config", "handlers", "FileHandler"),
    "warnings": ("warn", "warn_explicit"),
}
MESSAGE = "msg:any *:any / exc_info?:any stack_info?:flag stacklevel?:whole extra?:unsure"
LEVELS = "critical fatal error warning info debug exception".split()
LOCK = {
    "acquire": "blocking?:flag timeout?:number",
    "release": "",
    "locked": "",
    "__enter__": "",
    "__exit__": "*:any",
}
SEMAPHORE = {
    **LOCK,
    "acquire": "blocking?:flag timeout?:number|none",
    "release": "n?:positive",
}
HANDLER = {
    "setLevel": "level:level",
    "setFormatter": "fmt:unsure",
    "flush": "",
    "close": "",
    "acquire": "",
    "release": "",
}
LOGGER = {
    **dict.fromkeys(LEVELS, MESSAGE),
    "log": f"level:whole {MESSAGE}",
    "setLevel": "level:level",
    "isEnabledFor": "level:whole",
    "getEffectiveLevel": "",
    "hasHandlers": "",
    "getChild": "suffix:text",
    "addHandler": "hdlr:handler",
    "removeHandler": "hdlr:handler",
}
PATHS = "dirname basename abspath expanduser normpath splitext".split()
# name:kinds is needed, name?:kinds can be left out, *:kinds takes the rest by position.
# What follows a slash goes by name only. "_" has no usable name.
RULES = {
    "time.time": "",
    "time.monotonic": "",
    "time.perf_counter": "",
    "datetime.datetime.now": "tz?:zone|none",
    "datetime.datetime.utcnow": "",
    "uuid.uuid1": "node?:whole|none clock_seq?:whole|none",
    "uuid.uuid3": "namespace:uuid name:text",
    "uuid.uuid4": "",
    "uuid.uuid5": "namespace:uuid name:text",
    "random.random": "",
    "random.uniform": "a:number b:number",
    "os.getcwd": "",
    "os.getpid": "",
    "os.getenv": "key:text default?:any",
    "os.environ.get": "key:text default?:any",
    "io.StringIO": "initial_value?:text|none newline?:newline",
    "io.BytesIO": "initial_bytes?:data|none",
    "pathlib.Path": "*:path",
    "pathlib.PosixPath": "*:path",
    "argparse.ArgumentParser": "prog?:text|none usage?:text|none description?:text|none "
    "epilog?:text|none parents?:unsure formatter_class?:unsure prefix_chars?:unsure "
    "fromfile_prefix_chars?:unsure argument_default?:unsure conflict_handler?:unsure "
    "add_help?:flag allow_abbrev?:flag exit_on_error?:flag",
    "print": "*:any / sep?:text|none end?:text|none file?:stream|none flush?:flag",
    **dict.fromkeys(("str", "repr", "bool", "type"), "*:any"),
    **{
        f"{module}.{name}": rule
        for module in ("os.path", "posixpath")
        for name, rule in {
            "join": "_:path *:path",
            **dict.fromkeys(("exists", "isfile", "isdir"), "_:path|whole"),
            **dict.fromkeys(PATHS, "_:path"),
        }.items()
    },
    **{
        f"threading.{name}": ""
        for name in "Lock RLock Event local current_thread main_thread active_count enumerate "
        "get_ident get_native_id".split()
    },
    "threading.Condition": "lock?:none|unsure",
    "threading.Semaphore": "value?:count",
    "threading.BoundedSemaphore": "value?:count",
    "threading.Thread": "group?:none target?:any name?:text|none args?:row kwargs?:table|none "
    "/ daemon?:flag|none",
    "threading.Timer": "interval:number function:any args?:row|none kwargs?:table|none",
    "threading.Thread.start": "",
    "threading.Thread.run": "",
    "threading.Thread.is_alive": "",
    "threading.Thread.join": "timeout?:number|none",
    "threading.Event.set": "",
    "threading.Event.clear": "",
    "threading.Event.is_set": "",
    "threading.Event.wait": "timeout?:number|none",
    **{f"threading.{k}.{n}": r for k in ("Lock", "RLock", "Condition") for n, r in LOCK.items()},
    **{f"threading.Semaphore.{n}": r for n, r in SEMAPHORE.items()},
    **{f"threading.BoundedSemaphore.{n}": r for n, r in SEMAPHORE.items()},
    "threading.Condition.wait": "timeout?:number|none",
    "threading.Condition.notify": "n?:count",
    "threading.Condition.notify_all": "",
    "logging.getLogger": "name?:text|none",
    "logging.Logger": "name:text level?:level",
    "logging.basicConfig": "/ filename?:unsure filemode?:unsure format?:format datefmt?:text|none "
    "style?:style level?:level|none stream?:stream|none handlers?:unsure force?:flag "
    "encoding?:unsure errors?:unsure",
    "logging.disable": "level?:level",
    "logging.captureWarnings": "capture:flag",
    "logging.getLevelName": "level:whole|text",
    "logging.addLevelName": "level:whole levelName:text",
    "logging.Formatter": "fmt?:format|none datefmt?:text|none style?:style validate?:unsure "
    "/ defaults?:unsure",
    "logging.StreamHandler": "stream?:stream|none",
    "logging.NullHandler": "level?:level",
    "logging.log": f"level:whole {MESSAGE}",
    **{f"logging.{name}": MESSAGE for name in LEVELS},
    **{f"logging.Logger.{name}": rule for name, rule in LOGGER.items()},
    **{
        f"logging.{kind}.{name}": rule
        for kind in ("Handler", "StreamHandler", "NullHandler")
        for name, rule in HANDLER.items()
    },
    "warnings.simplefilter": "action:action category?:warning lineno?:count append?:flag",
    "warnings.filterwarnings": "action:action message?:pattern category?:warning "
    "module?:pattern lineno?:count append?:flag",
    "warnings.resetwarnings": "",
    "warnings.catch_warnings.__enter__": "",
    "warnings.catch_warnings.__exit__": "*:any",
    "warnings.catch_warnings": "/ record?:flag module?:unsure action?:unsure category?:unsure "
    "lineno?:unsure append?:unsure",
    "warnings.warn": "message:text|notice|unsure category?:warning|none stacklevel?:whole "
    "source?:any / skip_file_prefixes?:unsure",
}
# These change nothing that an arrival leans on. With accepted operands they need no `external`.
SETTLED = (
    "warnings.simplefilter",
    "warnings.filterwarnings",
    "warnings.resetwarnings",
    "warnings.catch_warnings",
    "warnings.catch_warnings.__enter__",
    "warnings.catch_warnings.__exit__",
)
STREAMS = ("sys.stdout", "sys.stderr", "sys.__stdout__", "sys.__stderr__")
ACTIONS = ("error", "ignore", "always", "default", "module", "once")
# The classes of a kind and the special method with which another object can stand in for one.
HOSTS = {
    "text": (str, None),
    "data": ((bytes, bytearray, memoryview), "__buffer__"),
    "path": ((str, pathlib.PurePath), "__fspath__"),
    "whole": (int, "__index__"),
    "number": (numbers.Real, "__float__"),
    "zone": (datetime.tzinfo, None),
    "uuid": (uuid.UUID, None),
    "notice": (Warning, None),
    "handler": (logging.Handler, None),
}


def listed(path):
    """Whether section 4 names this call as one that is never the failing operation."""
    for module, others in MODULES.items():
        if path.startswith(f"{module}."):
            return path[len(module) + 1 :].partition(".")[0] not in others
    return path in RULES or path.startswith("uuid.uuid")


def accepts(machine, path, args, kwargs):
    """Whether the documentation accepts these operands. None when that is not sure."""
    rule = parameters(path)
    if rule is None:
        return None
    kinds, placed, needed, rest = rule
    given = dict(zip(placed, args, strict=False))
    if any(name in given or name == "_" for name in kwargs):
        return False
    given.update(kwargs)
    if not needed <= given.keys() <= kinds.keys() or (len(args) > len(placed) and not rest):
        return False
    style = given.get("style", "%")
    answers = [
        is_format(value, style) if kinds[name][0] == "format" else fits(machine, value, kinds[name])
        for name, value in given.items()
    ]
    answers += [fits(machine, value, rest) for value in args[len(placed) :]]
    return False if False in answers else None if None in answers else True


@functools.lru_cache(maxsize=512)
def parameters(path):
    """The kinds by name, the names with a place, the needed names and the kinds of the rest."""
    if path not in RULES:
        return None
    kinds, placed, needed, rest, by_place = {}, [], set(), (), True
    for part in RULES[path].split():
        name, _, text = part.partition(":")
        if part == "/":
            by_place = False
        elif name == "*":
            rest = tuple(text.split("|"))
        else:
            kinds[name.rstrip("?")] = tuple(text.split("|"))
            if by_place:
                placed.append(name.rstrip("?"))
            if not name.endswith("?"):
                needed.add(name)
    return kinds, placed, needed, rest


def fits(machine, value, kinds):
    answers = [fits_one(machine, value, kind) for kind in kinds]
    return True if True in answers else None if None in answers else False


def fits_one(machine, value, kind):
    if kind in ("any", "unsure"):
        return True if kind == "any" else None
    if kind in HOSTS:
        return instance_of(machine, class_of(value), *HOSTS[kind])
    if kind == "warning":
        if type(value) in (Cls, Native):
            return instance_of(machine, value, Warning, None)
        return None if type(value) is Out else False
    if kind == "stream" and type(value) is Out and value.path in STREAMS:
        return True
    if kind == "stream" and type(value) not in PLAIN:
        return instance_of(machine, class_of(value), io.IOBase, "write")
    if kind in ("row", "table"):
        return True if type(value) in ((Lst, Tup) if kind == "row" else (Dct,)) else None
    if type(value) is Out:
        cls = value.type
        wrong = kind == "none" and type(cls) is Native and cls.host is not type(None)
        return False if wrong else None
    return type(value) in PLAIN and CONSTANTS.get(kind, lambda value: False)(value)


def instance_of(machine, cls, hosts, hook):
    """Whether a class is below one of these. Another one can stand in with a special method."""
    if type(cls) not in (Cls, Native):
        return None
    row = machine.mro(cls)
    if any(type(k) is Native and issubclass(k.host, hosts) for k in row):
        return True
    if any(type(k) not in (Cls, Native) for k in row):
        return None
    if hook is not None and machine.lookup(cls, hook)[0] is not MISSING:
        return None
    return None if hosts is HOSTS["path"][0] and cls.name == "bytes" else False


def is_format(value, style):
    """Whether logging takes a text as the format of its messages."""
    if value is None:
        return True
    if type(value) is Out or type(style) is not str:
        return None
    try:
        return type(value) is str and bool(logging.Formatter(value, None, style))
    except ValueError:
        return False


def is_pattern(value):
    if type(value) is str and len(value) > 200:
        return None
    try:
        return type(value) is str and bool(re.compile(value))
    except re.error:
        return False


CONSTANTS = {
    "none": lambda value: value is None,
    "flag": lambda value: isinstance(value, int) or None,
    "count": lambda value: type(value) is int and value >= 0,
    "positive": lambda value: type(value) is int and value > 0,
    "level": lambda value: (
        type(value) is int or (type(value) is str and type(logging.getLevelName(value)) is int)
    ),
    "action": lambda value: value in ACTIONS,
    "style": lambda value: value in ("%", "{", "$"),
    "newline": lambda value: value in (None, "", "\n", "\r", "\r\n"),
    "pattern": is_pattern,
}

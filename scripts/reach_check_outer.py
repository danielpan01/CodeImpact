"""Names, attributes and calls that lead out of the captured source."""

import ast
import collections.abc
import functools
import os
import sys
import types

from scripts.reach_check_host import (
    BUILDABLE,
    CONSTRUCTED,
    KEEPERS,
    LIBRARY,
    PURE,
    RETURNS,
    STANDARD,
    costly,
    impure,
    keepable,
    returned,
)
from scripts.reach_check_kinds import SHAPES
from scripts.reach_check_release import ADDED, MEMBERS, REMOVED
from scripts.reach_check_values import (
    MISSING,
    PLAIN,
    Buf,
    Cls,
    Dct,
    Generic,
    Host,
    Inst,
    Iter,
    Lst,
    Mod,
    Native,
    Out,
    Prim,
    Slc,
    St,
    Stop,
    Tup,
    native,
    own,
)

# Constants that depend on the machine or the process, with their classes.
LOCAL = {
    "sys.platform": str,
    "sys.argv": list,
    "sys.path": list,
    "sys.executable": str,
    "sys.version": str,
    "sys.prefix": str,
    "sys.base_prefix": str,
    "sys.exec_prefix": str,
    "sys.byteorder": str,
    "sys.maxsize": int,
    "sys.hexversion": int,
    "sys.flags": None,
    "sys.implementation": None,
    "sys.path_hooks": list,
    "sys.meta_path": list,
    "sys.warnoptions": list,
    "sys.stdout": None,
    "sys.stderr": None,
    "sys.stdin": None,
    "os.name": str,
    "os.linesep": str,
    "os.environ": None,
    "os.environb": None,
    "time.timezone": int,
    "time.altzone": int,
    "time.daylight": int,
    "time.tzname": tuple,
    "tempfile.tempdir": str,
}
# Names that a later release added, with their first minor release where it is known exactly.
SINCE = ADDED | {
    "tomllib": 11,
    "zoneinfo": 9,
    "graphlib": 9,
    "importlib.metadata": 8,
    "importlib.resources": 7,
    "enum.StrEnum": 11,
    "enum.verify": 11,
    "enum.member": 11,
    "typing.Self": 11,
    "typing.LiteralString": 11,
    "typing.Never": 11,
    "typing.Required": 11,
    "typing.NotRequired": 11,
    "typing.assert_never": 11,
    "typing.reveal_type": 11,
    "typing.override": 12,
    "typing.TypeAliasType": 12,
    "typing.ParamSpec": 10,
    "typing.TypeAlias": 10,
    "typing.TypeGuard": 10,
    "typing.Concatenate": 10,
    "typing.Annotated": 9,
    "typing.Literal": 8,
    "typing.Final": 8,
    "typing.Protocol": 8,
    "typing.TypedDict": 8,
    "typing.final": 8,
    "typing.runtime_checkable": 8,
    "datetime.UTC": 11,
    "asyncio.TaskGroup": 11,
    "asyncio.timeout": 11,
    "asyncio.Runner": 11,
    "asyncio.to_thread": 9,
    "asyncio.run": 7,
    "functools.cache": 9,
    "functools.cached_property": 8,
    "functools.singledispatchmethod": 8,
    "itertools.pairwise": 10,
    "itertools.batched": 12,
    "types.NoneType": 10,
    "types.UnionType": 10,
    "types.EllipsisType": 10,
    "contextlib.chdir": 11,
    "contextlib.aclosing": 10,
    "unittest.mock.AsyncMock": 8,
    "unittest.IsolatedAsyncioTestCase": 8,
    "math.prod": 8,
    "math.lcm": 9,
    "math.cbrt": 11,
    "math.exp2": 11,
    "collections.abc.Buffer": 12,
    "zip(strict=)": 10,
}


# Standard modules and names that some platform or some build of Python lacks.
PLATFORM = frozenset(
    "winreg msvcrt winsound _winapi nt fcntl termios tty pty pwd grp spwd resource syslog posix "
    "crypt nis ossaudiodev curses readline tkinter turtle idlelib dbm.gnu dbm.ndbm sqlite3 ssl bz2 "
    "lzma zlib ctypes ensurepip distutils imp asyncore asynchat smtpd cgi cgitb telnetlib pipes "
    "os.fork os.forkpty os.getuid os.geteuid os.getgid os.getegid os.getpgid os.setsid os.killpg "
    "os.uname os.chown os.getloadavg os.sched_getaffinity os.wait os.waitpid os.startfile "
    "os.posix_spawn os.sendfile os.nice os.mkfifo signal.SIGALRM signal.SIGKILL signal.alarm "
    "signal.setitimer socket.AF_UNIX time.tzset time.clock_gettime select.epoll select.kqueue "
    "select.poll ctypes.windll ctypes.WinDLL ctypes.wintypes subprocess.STARTUPINFO".split()
)
# Names of the compatibility package `six` with their values on Python 3.
SIX = {
    "PY2": False,
    "PY3": True,
    "integer_types": Tup((native(int),)),
    "string_types": Tup((native(str),)),
    "text_type": native(str),
}

# Modeled replacements of library functions. `reach_check_special` fills this table.
SPECIAL = {}


# Modules of standard packages that have no file of their own.
NO_FILE = ("os.path", "xml.parsers.expat.model", "xml.parsers.expat.errors")
# Calls that change what known operations of a module return, or give access to it.
STATEFUL = {
    "decimal.getcontext": "decimal.context",
    "decimal.localcontext": "decimal.context",
    "decimal.setcontext": "decimal.context",
    "locale.setlocale": "datetime.locale",
}


TRACERS = frozenset(
    "sys.settrace sys.setprofile sys.addaudithook threading.settrace threading.setprofile".split()
)
GENTLE = ("ignore", "always", "default", "module", "once")  # they never make a warning an error


@functools.cache
def submodule(name):
    """Whether a package of the standard library has this module. Nothing is imported for it."""
    root = name.partition(".")[0]
    if {name, root} & (PLATFORM | REMOVED.keys()) or root not in sys.stdlib_module_names:
        return True
    place = os.path.join(os.path.dirname(os.__file__), *name.split("."))
    return name in NO_FILE or os.path.isdir(place) or os.path.isfile(f"{place}.py")


class Unknown(Exception):
    """A value that has no complete host counterpart."""


class Outer:
    """The boundary between captured source and everything else."""

    # Names.

    def distribution(self, name):
        """The module object for something that the snapshot does not hold."""
        if name in SINCE:
            self.since(name)
        elif name not in LIBRARY and name.partition(".")[0] not in STANDARD:
            if not self.installed(name.partition(".")[0]):
                self.absent_module(name)
        elif name in PLATFORM and self.caught(ImportError) and not self.installed(name):
            self.absent_module(name)
        return self.named(name)

    def part(self, name):
        """A module inside an outside package."""
        if name not in LIBRARY and not submodule(name):
            raise Stop(f"the module {name} is not in this release")
        return self.named(name)

    def unlisted(self, module, name):
        """Whether a library module has this name in no listed release. Others can set it."""
        path = module.path if type(module) is Out else None
        if type(module) is Mod and module.library:
            path = module.name
        if path not in LIBRARY or hasattr(LIBRARY[path], name):
            return False
        old = path == "collections" and hasattr(collections.abc, name)
        return not old and not {f"{path}.{name}"} & (SINCE.keys() | REMOVED.keys() | PLATFORM)

    def installed(self, name):
        """Whether something is there that not every machine has. A guarded import can fail.

        The answer for one name stays the same along a script.
        """
        if self.caught(self.missing(name)):
            self.hints.add("both")
            if not self.lean:
                if name not in self.answers:
                    self.answers[name] = self.choose(2, f"import {name}") == 0
                return self.answers[name]
        self.assume("dependency", name)
        return True

    def since(self, dotted, error=None):
        """A guarded import fails on an older release. An unguarded one shows the release."""
        minor, caught = SINCE[dotted], self.caught(error or self.missing(dotted))
        if caught:
            self.hints.add("both")
        if caught and self.lean and self.releases[0] < minor <= self.releases[1]:
            self.assume("dependency", dotted)
            self.releases[0] = minor
        elif not caught:
            self.releases[0] = max(self.releases[0], min(minor, self.releases[1]))
        elif not self.fact_release(">=", minor):
            if dotted in LIBRARY or "." not in dotted:
                self.absent_module(dotted)
            return False
        return True

    def before(self, dotted):
        """A name that a later release removed is there. Read without a guard it shows that."""
        minor, caught = REMOVED[dotted], self.caught(self.missing(dotted))
        last = 11 if minor == 10 else minor - 1  # it left with 3.10, 3.11 or 3.12
        if not caught:
            self.releases[1] = max(self.releases[0], min(self.releases[1], last))
            return True
        self.hints.add("both")
        if self.lean and self.releases[0] < minor <= self.releases[1]:
            self.assume("dependency", dotted)
            self.releases[1] = minor - 1
            return True
        return self.fact_release("<", minor)

    def missing(self, dotted):
        """What a missing name raises: an import fails in another way than an attribute."""
        stmt = getattr(self.frame, "stmt", None)
        module = dotted in LIBRARY or "." not in dotted
        importing = module or isinstance(stmt, (ast.Import, ast.ImportFrom))
        return ImportError if importing else AttributeError

    def caught(self, error):
        """Whether a handler, suppress() or raises() around this place can take this error."""
        taken = [kinds for kinds in self.guards if kinds is not None]
        if len(taken) < len(self.guards):
            return True
        taken = [kind for kinds in taken for kind in kinds] + self.expecting
        return any(self.is_subclass(native(error), kind) is not False for kind in taken)

    def dated(self, cls, name):
        """Whether this release has a method of a built-in or library class."""
        for host in cls.host.__mro__ if name in MEMBERS else ():
            dotted = f"{host.__name__}.{name}"
            if host.__module__ != "builtins":
                dotted = f"{host.__module__}.{dotted}"
            if dotted in SINCE:
                return self.since(dotted)
            if dotted in REMOVED:
                return self.before(dotted)
        return True

    def named(self, dotted):
        """One value for one dotted name."""
        found = self.outer_names.get(dotted, MISSING)
        if found is MISSING:
            host = LIBRARY.get(dotted, MISSING)
            kind = native(types.ModuleType) if host is not MISSING else None
            weak = host is MISSING and dotted.partition(".")[0] in STANDARD
            found = self.outer_names[dotted] = Out(dotted, kind, host, weak, None, dotted)
        return found

    def standard(self, dotted):
        """A name of a standard library module, or MISSING."""
        found = self.outer_names.get(dotted, MISSING)
        if found is not MISSING:
            return found
        if dotted in SPECIAL:
            found = self.outer_names[dotted] = Prim(dotted, SPECIAL[dotted])
            return found
        if dotted == "os.environ":
            found = self.outer_names[dotted] = self.environment()
            return found
        module, _, name = dotted.rpartition(".")
        holder = LIBRARY.get(module)
        if holder is None:
            return self.named(dotted)
        if dotted in SINCE and not self.since(dotted):
            return MISSING
        if dotted in REMOVED and not self.before(dotted):
            return MISSING
        caught = self.caught(self.missing(dotted))
        if caught and dotted in PLATFORM and not self.installed(dotted):
            return MISSING
        host = getattr(holder, name, MISSING)
        if host is MISSING:
            if name.startswith("__"):
                return MISSING
            if module == "collections" and hasattr(collections.abc, name):
                # The aliases of the abstract classes left with release 3.10.
                self.releases[1] = min(self.releases[1], 9) if not caught else self.releases[1]
                if not caught or self.fact_release("<", 10):
                    return self.standard(f"collections.abc.{name}")
                return MISSING
            if not caught and not {dotted} & (SINCE.keys() | REMOVED.keys() | PLATFORM):
                raise Stop(f"{dotted} is not in this release")
            if not caught or self.choose(2, f"{dotted} in this release") == 0:
                return self.outer_names.setdefault(
                    dotted, Out(dotted, None, MISSING, True, None, dotted)
                )
            return MISSING
        found = self.describe(host, dotted)
        self.outer_names[dotted] = found
        return found

    def describe(self, host, label):
        """The value for an object of the standard library."""
        if label in LOCAL:
            kind = LOCAL[label]
            return Out(label, native(kind) if kind else None, path=label)
        if label == "sys.version_info":
            return Out(label, native(tuple), path=label)
        if label == "sys.modules":
            raise Stop("sys.modules is read")
        if label.startswith("typing."):
            origin = getattr(host, "__origin__", None)
            if isinstance(origin, type) and not isinstance(host, type):
                return Generic(native(origin), ())
        if isinstance(host, type):
            self.paths.setdefault(host, label)
            return native(host)
        if type(host) in PLAIN:
            return host
        if isinstance(host, types.ModuleType):
            return self.module(label) if label in LIBRARY else Out(label, None, host, path=label)
        if keepable(host):
            return Host(host)
        if type(host) in (list, tuple, dict, set, frozenset):
            return self.lift(host)
        return Out(label, native(type(host)), host, path=label)

    # Attributes of outside objects and undecided values.

    def find_out(self, out, name, implicit=False):
        """An attribute. The interpreter looks up special names without an operation."""
        if name in out.own:
            return out.own[name]
        if out.path == "six" and name in SIX:
            return SIX[name]
        if out.host is not MISSING:
            if not self.frame_is_library():
                table = isinstance(getattr(out.host, name, None), (dict, list, set))
                if name == "__dict__" or table and name[0] == "_" and name != "__all__":
                    raise Stop(
                        "a table of the library is read, where a store changes its functions"
                    )
            return self.host_attribute(out, name)
        if out.path == "sys.version_info":
            return self.version_part(name)
        kind = out.type
        if type(kind) is Native and kind.host is not object:
            found = self.typed_attribute(out, kind, name)
            if found is not None:
                return found
        elif type(kind) is Cls:
            raw, _, op = self.lookup(kind, name)
            if raw is not MISSING:
                self.arrive(op)
                return self.bound(raw, out, kind)
        if name == "__class__":
            return self.outcome(f"type({out.label})") if kind is None else kind
        if name not in out.seen:
            text = str if name in ("__name__", "__qualname__", "__module__") else None
            child = self.outcome(f"{out.label}.{name}", text, out.weak)
            if out.path is not None and kind is None:
                child.path = f"{out.path}.{name}"
            if ("is", "made by") in out.seen:
                child.seen["is", "made by"] = f"{out.seen['is', 'made by']}.{name}"
            out.seen[name] = child
        if out.path is None and not implicit:
            self.assume("opaque", "attribute", out.seen[name].seen.get(("is", "made by")))
        return out.seen[name]

    def host_attribute(self, out, name):
        """An attribute of a module, function or constant of the standard library."""
        if isinstance(out.host, types.ModuleType):
            return self.standard(f"{out.path}.{name}")
        if name == "__class__":
            return native(type(out.host))
        host = getattr(out.host, name, MISSING)
        if host is MISSING:
            if type(out.host) in (types.FunctionType, types.BuiltinFunctionType):
                return MISSING
            return self.outcome(f"{out.label}.{name}", None, True)
        if type(host) is str or host is None:
            return host
        label = f"{out.label}.{name}"
        kind = type(host)
        return Out(label, native(kind) if kind in (int, bool, float) else None, path=label)

    def typed_attribute(self, out, kind, name):
        """An attribute of an undecided value whose class is known, or None."""
        if not self.dated(kind, name):
            return MISSING
        raw, owner, _ = self.lookup(kind, name)
        if raw is not MISSING:
            if type(owner) is Native and name in vars(owner.host):
                attribute = vars(owner.host)[name]
                if callable(attribute) or isinstance(attribute, (classmethod, staticmethod)):
                    return self.bound(raw, out, kind)
            if name in ("__dict__", "__class__"):
                return kind if name == "__class__" else self.outcome(f"{out.label}.__dict__")
            result = returned(kind.host, name)
            if name not in out.seen:
                self.assume("opaque", "attribute")
                known = result if isinstance(result, type) else None
                out.seen[name] = self.outcome(f"{out.label}.{name}", known, out.weak)
            return out.seen[name]
        if kind.module == "builtins" and not issubclass(kind.host, BaseException):
            return MISSING
        return None

    # The undecided release of Python 3.

    def version_part(self, name):
        if name == "major":
            return 3
        if name == "minor":
            return Out("sys.version_info.minor", native(int), path="sys.version_info.minor")
        return self.outcome(f"sys.version_info.{name}")

    def version_item(self, index):
        if index == 0:
            return 3
        if index == 1:
            return self.version_part("minor")
        if type(index) is Slc and index.lower in (None, 0) and index.upper == 2:
            return Out("sys.version_info[:2]", native(tuple), path="sys.version_info[:2]")
        if type(index) is Slc and index.lower in (None, 0) and index.upper == 1:
            return Tup((3,))
        return self.outcome("sys.version_info[]")

    def compare_version(self, sign, value, other):
        """Compare (3, minor, ...) with a constant. None when that is not possible."""
        if value.path == "sys.version_info.minor":
            if type(other) is not int:
                return None
            wanted, exact = other, True
        else:
            if type(other) is not Tup or not all(type(x) is int for x in other.items):
                return None
            row = other.items
            if not row or row[0] != 3:
                return self.host_operation(SIGNS[sign], 3, row[0] if row else 0)
            if len(row) == 1:
                return sign in (">", ">=", "!=")
            wanted, exact = row[1], value.path.endswith("[:2]") and len(row) == 2
            if sign in ("==", "!=") and not exact:
                return sign == "!="
        if sign in ("==", "!="):
            low, high = self.releases
            if not low <= wanted <= high:
                return sign == "!="
            same = self.fact_release(">=", wanted) and self.fact_release("<=", wanted)
            return same == (sign == "==")
        if not exact:
            sign = {">": ">=", "<=": "<"}.get(sign, sign)
        return self.fact_release(sign, wanted)

    # Calls.

    def outside(self, out, args, kwargs):
        """A call that leaves the captured source."""
        self.loop_call(out.path or out.label, args or kwargs)
        self.beside(out.path or f"{out.label}.()", out.host is not MISSING and out.path in PURE)
        if (out.path or out.label).endswith(("__setattr__", "__delattr__")):
            raise Stop("an attribute is changed through a method")
        shape = SHAPES.get(out.path)
        if shape is not None:
            return shape(self, args, kwargs)
        kind = out.type.host if type(out.type) is Native else None
        if out.host is MISSING and kind in (*PLAIN, list, dict, set, frozenset, tuple):
            self.fail(TypeError, f"'{kind.__name__}' object is not callable")
        if out.host is not MISSING and out.path in PURE:
            answer = self.pure(out.host, out.path, args, kwargs)
            if answer is not MISSING:
                return answer
        self.leave(out, args, kwargs)
        self.touch(out)
        self.pass_on(self.reads_only(out.path), *args, *kwargs.values(), *out.own.get(" self", ()))
        label = out.path or out.label
        kind = RETURNS.get(out.path, ...)
        if kind is None:
            return None
        if out.path in CONSTRUCTED:
            kind = CONSTRUCTED[out.path]
        value = self.outcome(f"{label}()", None if kind is ... else kind, out.weak)
        return self.keeping(value, out.path)

    def loop_call(self, path, given):
        """A call that needs a running event loop, or one that no other may run around."""
        if path in ("asyncio.current_task", "asyncio.all_tasks") and not (given or self.loops):
            self.fail(RuntimeError, "no running event loop")
        starts = ("run_until_complete", "run_forever")
        if self.loops and (path.rpartition(".")[2] in starts or path.endswith("Runner.run")):
            raise Stop("an event loop starts inside a running one")

    def pass_on(self, reads, *values):
        """Hand operands to outside code, which may only read them."""
        self.in_handler()
        if reads:
            for value in values:
                self.touch(value)
            self.inspected(*values)
        else:
            self.receive(*values)

    def keeping(self, value, path):
        """Note that a file or a lock never swallows an exception that leaves its block.

        An object of the threading module keeps the name of the call that made it.
        """
        if path in KEEPERS:
            value.seen["is", "keeper"] = True
        if path is not None and path.startswith("threading."):
            value.seen["is", "made by"] = path
        return value

    def prepared(self, out, args, kwargs):
        """The program arranges that later calls raise or run a function of its own."""
        if out.path in TRACERS and own(*args, *kwargs.values()):
            raise Stop("a function of the program watches every call")
        if out.path == "signal.signal":
            for value in (*args[1:], *kwargs.values()):
                self.place(out, value)
        if out.path in ("warnings.simplefilter", "warnings.filterwarnings"):
            if [*args[:1], kwargs.get("action")][0] not in GENTLE:
                self.stored.add("warnings")
                self.placed.add("warnings")

    def leave(self, out, args, kwargs):
        given = (args, kwargs)
        if out.path == "sys.set_int_max_str_digits":
            raise Stop("captured code changes the limit of int()")
        self.fitting(out.path or "", args, kwargs)
        self.prepared(out, args, kwargs)
        if out.path in STATEFUL:
            self.disturbed.add(STATEFUL[out.path])
        if out.path is not None:
            self.assume("external", out.path, None, given)
        else:
            self.assume("opaque", "call", out.seen.get(("is", "made by")), given)

    def undisturbed(self, module):
        """Known results of a library module end when captured code changes its data."""
        inside = f"{module}."
        for dotted, value in self.outer_names.items():
            if dotted.startswith(inside) and type(value) in (Lst, Dct, St):
                holder, _, name = dotted.rpartition(".")
                try:
                    same = self.lower(value) == getattr(LIBRARY[holder], name)
                except Unknown:
                    same = False
                if not same:
                    self.disturbed.add(dotted)
        if any(name.startswith(inside) for name in self.disturbed):
            raise Stop(f"captured code changed data of the module {module}")

    def pure(self, function, path, args, kwargs):
        """Compute a documented operation when every operand is known."""
        self.undisturbed(path.rpartition(".")[0])
        try:
            row = [self.lower(a) for a in args]
            named = {k: self.lower(v) for k, v in kwargs.items()}
        except Unknown:
            return MISSING
        if path.startswith("re.") and row:
            pattern = getattr(row[0], "pattern", row[0])
            if self.expensive(pattern, row[1:]):
                return MISSING
        if any(isinstance(x, (str, bytes)) and len(x) > 50_000 for x in row):
            return MISSING
        return self.host_operation(functools.partial(function, **named), *row)

    def expensive(self, pattern, operands):
        long = any(isinstance(x, (str, bytes)) and len(x) > 60 for x in operands)
        return isinstance(pattern, (str, bytes)) and long and costly(pattern)

    def undecided_method(self, owner, name, receiver, args, kwargs):
        """A method of a known class on an undecided value."""
        path, given = f"{owner.module}.{owner.name}.{name}", (args, kwargs)
        self.loop_call(path, True)
        if type(receiver) is Out and receiver.path is not None:
            self.assume("external", f"{receiver.path}.{name}", path, given)
        else:
            self.assume("opaque", "method", path, given)
        self.touch(receiver)
        own = receiver.type if type(receiver) is Out and type(receiver.type) is Native else owner
        kind = returned(own.host if issubclass(own.host, owner.host) else owner.host, name)
        reads = kind is not ... and name[:3] not in ("add", "set")
        reads = reads or self.reads_only(owner.module) or owner.host in PLAIN
        if owner.host in (list, dict, set):
            whole = name in ("append", "add", "insert", "setdefault")
            args = args if whole else [Tup(self.collect(a)[0]) for a in args]
        self.pass_on(reads, *args, *kwargs.values())
        if kind is ...:
            kind = SCALAR_RESULTS.get(owner.host, {}).get(name, ...)
        if kind is None:
            return None
        label = getattr(receiver, "label", owner.name)
        value = self.outcome(f"{label}.{name}()", None if kind is ... else kind)
        return self.keeping(value, f"{owner.module}.{owner.name}.{name}")

    def host_method(self, owner, name, receiver, args, kwargs):
        """A method of an immutable library value."""
        host = receiver.value
        self.undisturbed(type(host).__module__)
        if not impure(host, name):
            method = getattr(host, name)
            try:
                row = [self.lower(a) for a in args]
                named = {k: self.lower(v) for k, v in kwargs.items()}
            except Unknown:
                pass
            else:
                if not self.expensive(getattr(host, "pattern", None), row):
                    return self.host_operation(functools.partial(method, **named), *row)
        kind = returned(type(host), name)
        self.assume("external", f"{owner.module}.{owner.name}.{name}")
        if kind is None:
            return None
        value = self.outcome(f"{owner.name}.{name}()", None if kind is ... else kind)
        return self.keeping(value, f"{owner.module}.{owner.name}.{name}")

    def build_library(self, cls, args, kwargs):
        """An instance of a standard library class."""
        host = cls.host
        self.fitting(self.paths.get(host, f"{cls.module}.{cls.name}"), args, kwargs)
        if issubclass(host, BUILDABLE):
            try:
                row = [self.lower(a) for a in args]
                named = {k: self.lower(v) for k, v in kwargs.items()}
            except Unknown:
                pass
            else:
                return self.host_operation(functools.partial(host, **named), *row)
        path = self.paths.get(host, f"{cls.module}.{cls.name}")
        self.assume("external", path, None, (args, kwargs))
        self.pass_on(self.reads_only(path), *args, *kwargs.values())
        return self.keeping(self.outcome(f"{path}()", cls), path)

    # Conversion between host values and modeled ones.

    def lower(self, value):
        """The host value of a completely known value."""
        kind = type(value)
        if kind in PLAIN:
            return value
        if kind is Host:
            return value.value
        if kind in (Lst, Tup):
            if kind is Lst and value.open:
                raise Unknown
            return (list if kind is Lst else tuple)(self.lower(x) for x in value.items)
        if kind is Dct and not value.open:
            return {self.lower(k): self.lower(v) for k, v in value.data.values()}
        if kind is St and not value.open:
            return (frozenset if value.frozen else set)(map(self.lower, value.data.values()))
        if kind is Buf:
            return bytearray(value.data)
        if kind is Native:
            return value.host
        if kind is Slc:
            return slice(self.lower(value.lower), self.lower(value.upper), self.lower(value.step))
        if kind is Inst and type(value.cls) is Native and issubclass(value.cls.host, ast.AST):
            return value.cls.host(**{k: self.lower(v) for k, v in value.attrs.items()})
        if kind is Inst and value.payload is not None:
            plain = type(value.cls) is Native or not any(
                n.startswith("__") and n not in ("__new__", "__init__", "__slots__", "__doc__")
                for k in value.cls.mro
                if type(k) is Cls and not k.library
                for n in k.ns
            )
            if plain:
                return self.lower(value.payload)
        if kind is Out and value.host is not MISSING and value.path not in LOCAL:
            return value.host
        raise Unknown

    def lift(self, host):
        """The modeled value of a host value that a pure operation returned."""
        kind = type(host)
        if kind in PLAIN:
            return host
        if kind is list:
            return Lst(map(self.lift, host))
        if kind is tuple:
            return Tup(map(self.lift, host))
        if kind is dict:
            table = Dct()
            for name, value in host.items():
                self.store(table, self.lift(name), self.lift(value))
            return table
        if kind in (set, frozenset):
            group = St(kind is frozenset)
            for item in host:
                self.include(group, self.lift(item))
            return group
        if kind is bytearray:
            return Buf(host)
        if isinstance(host, type):
            return native(host)
        if keepable(host):
            return Host(host)
        if isinstance(host, ast.AST):
            return self.lift_tree(host)
        if isinstance(host, tuple):
            return Inst(native(kind), payload=Tup(map(self.lift, host)))
        if hasattr(host, "__next__"):
            return Iter(map(self.lift, host))
        return Out(kind.__name__, native(kind), weak=True)

    def lift_tree(self, node):
        """A syntax tree as ordinary mutable objects."""
        data = {name: self.lift(value) for name, value in ast.iter_fields(node)}
        for name in ("lineno", "col_offset", "end_lineno", "end_col_offset"):
            if hasattr(node, name):
                data[name] = getattr(node, name)
        return Inst(native(type(node)), data)

    def host_error(self, error):
        """The modeled exception for one that a pure operation raised."""
        value = self.exception(type(error), *(self.lift(a) for a in error.args))
        for name in ("msg", "doc", "pos", "lineno", "colno", "offset", "text", "reason"):
            if hasattr(error, name):
                value.attrs[name] = self.lift(getattr(error, name))
        return value

    def native_data(self, owner, name, value):
        """A data attribute that a native class defines."""
        core = self.core(value)
        if type(core) in PLAIN and type(core) in (int, float, bool, complex, range):
            return getattr(core, name)
        if type(core) is Host:
            host = core.value
            if impure(host, name) and not isinstance(host, os.PathLike):
                return self.outcome(f"{owner.name}.{name}")
            return self.host_operation(getattr, host, name)
        if issubclass(owner.host, BaseException):
            if name in ("__cause__", "__context__", "characters_written"):
                return None
            if name == "__suppress_context__":
                return False
            if name == "args":
                return value.attrs.get("args", Tup())
            if name in ("errno", "strerror", "filename"):
                return self.error_part(value, name)
            if name in ("name", "path", "msg", "value", "code", "obj", "name_from"):
                return self.error_detail(value, name)
            return self.outcome(f"{owner.name}.{name}")
        if name == "__dict__":
            return self.instance_data(value, name)
        if name == "__doc__":
            return self.weakly("__doc__")
        self.assume("opaque", "attribute")
        return self.outcome(f"{owner.name}.{name}")

    def error_part(self, value, name):
        items = value.attrs.get("args", Tup()).items
        place = ("errno", "strerror", "filename").index(name)
        return items[place] if 2 <= len(items) and place < len(items) else None

    def error_detail(self, value, name):
        items = value.attrs.get("args", Tup()).items
        if name in ("msg", "value", "code") and items:
            return items[0]
        return None

    def undecided_env(self, args, out):
        """A lookup in the process environment."""
        self.assume("external", out)
        shown = [a.label if type(a) is Out else self.show(a) for a in args[:1]]
        return self.outcome(f"{out}({''.join(shown)})")


SIGNS = {
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
}
_TEXT = {
    str: "capitalize casefold center expandtabs format format_map join ljust lower lstrip replace "
    "removeprefix removesuffix rjust rstrip strip swapcase title translate upper zfill",
    int: "count find index rfind rindex",
    bool: "endswith isalnum isalpha isascii isdecimal isdigit isidentifier islower isnumeric "
    "isprintable isspace istitle isupper startswith",
    list: "split rsplit splitlines",
    tuple: "partition rpartition",
    bytes: "encode",
}
SCALAR_RESULTS = {
    str: {n: kind for kind, names in _TEXT.items() for n in names.split()},
    bytes: {
        **{
            n: bytes if kind is str else kind
            for kind, names in _TEXT.items()
            for n in names.split()
        },
        "decode": str,
        "hex": str,
    },
    list: {
        **dict.fromkeys("append extend insert remove clear sort reverse".split()),
        "index": int,
        "count": int,
        "copy": list,
    },
    dict: {**dict.fromkeys(("update", "clear")), "copy": dict},
    set: dict.fromkeys("add discard remove update clear".split()),
    int: {"bit_length": int, "to_bytes": bytes, "is_integer": bool},
    float: {"is_integer": bool, "hex": str},
    tuple: {"index": int, "count": int},
}

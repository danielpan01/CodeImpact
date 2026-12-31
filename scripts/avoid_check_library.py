"""Rules for functions of the standard library."""

import itertools
import json
import ntpath
import operator
import posixpath
import re
import struct
import types

from scripts.avoid_check_arity import refused
from scripts.avoid_check_builtin import RULES, class_member, copy_of, fill, one, rule
from scripts.avoid_check_foreign import CHANGERS
from scripts.avoid_check_kinds import KINDS, Kind
from scripts.avoid_check_object import value_of
from scripts.avoid_check_optional import ERRORS, OTHERS
from scripts.avoid_check_outer import MODULES, member
from scripts.avoid_check_protocol import concrete
from scripts.avoid_check_state import shared
from scripts.avoid_check_values import (
    END,
    MISSING,
    Bound,
    Broken,
    Class,
    Descriptor,
    Function,
    Generator,
    Group,
    Instance,
    Iterator,
    Listing,
    Method,
    Module,
    Native,
    Outer,
    Stop,
    Table,
    Unknown,
    contents,
    placed,
    plain,
)

# The forms of dates and times that every release reads.
ISO = re.compile(
    r"(\d{4}-\d\d-\d\d)?(.?\d\d(:\d\d(:\d\d(\.\d{3}(\d{3})?)?)?)?"
    r"([+-]\d\d:\d\d(:\d\d(\.\d{6})?)?)?)?"
)

# Functions without callbacks and without effects. They run on complete operands.
PURE = {
    "math": """acos acosh asin asinh atan atan2 atanh ceil comb copysign cos cosh degrees dist erf
    erfc exp expm1 fabs floor fmod frexp fsum gamma gcd hypot isclose isfinite isinf isnan isqrt
    lcm ldexp lgamma log log10 log1p log2 modf nextafter perm pow prod radians remainder sin sinh
    sqrt tan tanh trunc ulp""",
    "builtins": "chr ord hex oct bin",
    "json": "loads",
    "html": "escape unescape",
    "textwrap": "dedent indent wrap fill shorten",
    "shlex": "split quote join",
    "keyword": "iskeyword issoftkeyword",
    "binascii": "hexlify unhexlify b2a_hex a2b_hex crc32",
    "base64": """b64encode b64decode urlsafe_b64encode urlsafe_b64decode standard_b64encode
    standard_b64decode b32encode b32decode b16encode b16decode""",
    "urllib.parse": "quote unquote quote_plus unquote_plus urljoin urlencode",
    "unicodedata": "normalize category name lookup combining",
    "string": "capwords",
    "calendar": "isleap leapdays monthrange weekday",
    "colorsys": "rgb_to_hsv hsv_to_rgb rgb_to_hls hls_to_rgb rgb_to_yiq yiq_to_rgb",
    "re": "escape",
    "fnmatch": "translate",
    "statistics": "mean fmean median mode stdev pstdev variance pvariance",
    "operator": "index",
    "zlib": "crc32 adler32",
    "struct": "calcsize",
    "decimal": "Decimal",
    "fractions": "Fraction",
    "datetime": "date datetime time timedelta timezone",
    "uuid": "UUID",
    "ipaddress": """ip_address ip_network ip_interface IPv4Address IPv6Address IPv4Network
    IPv6Network""",
    "pathlib": "PurePosixPath PureWindowsPath",
}
KIND = {
    "str": """escape unescape dedent indent fill shorten quote unquote quote_plus unquote_plus
    urljoin urlencode normalize category name capwords chr hex oct bin join translate""",
    "int": "ord gcd lcm comb perm isqrt ceil floor trunc crc32 adler32 calcsize index",
    "bool": "isclose isfinite isinf isnan iskeyword issoftkeyword isleap",
    "bytes": "hexlify unhexlify b2a_hex a2b_hex b64encode b64decode b32encode b32decode",
}
# Functions that look at or change the machine. They never call back.
CALM = {
    "os": """getcwd getpid listdir makedirs mkdir remove unlink rename replace rmdir removedirs
    chmod stat access getuid cpu_count urandom utime symlink link readlink walk scandir umask
    getlogin fspath close write read fsync truncate getppid uname get_terminal_size times
    getloadavg strerror lstat chdir isatty kill killpg setsid""",
    "os.path": """exists isfile isdir getsize getmtime getctime getatime abspath realpath
    expanduser expandvars islink samefile relpath ismount lexists""",
    "time": """time sleep monotonic perf_counter process_time time_ns monotonic_ns
    perf_counter_ns strftime strptime localtime gmtime mktime ctime asctime tzset""",
    "random": """random randint uniform seed getrandbits gauss randrange betavariate
    expovariate normalvariate triangular Random SystemRandom""",
    "secrets": "token_hex token_bytes token_urlsafe randbelow choice compare_digest",
    "uuid": "uuid1 uuid4 getnode uuid3 uuid5",
    "platform": """system release version machine node platform python_version processor uname
    python_implementation python_version_tuple architecture mac_ver""",
    "shutil": """rmtree copy copyfile copytree move which disk_usage make_archive copy2
    get_terminal_size unpack_archive copyfileobj copymode copystat""",
    "tempfile": """mkdtemp mkstemp gettempdir mktemp NamedTemporaryFile TemporaryDirectory
    TemporaryFile SpooledTemporaryFile""",
    "socket": "gethostname gethostbyname getfqdn inet_aton inet_ntoa",
    "getpass": "getuser",
    "locale": "setlocale getlocale getpreferredencoding getdefaultlocale",
    "hashlib": """sha256 sha1 md5 sha512 sha224 sha384 blake2b blake2s new sha3_256 pbkdf2_hmac
    sha3_512""",
    "hmac": "new compare_digest digest",
    "io": "StringIO BytesIO TextIOWrapper BufferedReader BufferedWriter",
    "gc": "collect enable disable isenabled get_stats",
    "glob": "glob iglob escape",
    "importlib.metadata": "version metadata",
    "sys": """getsizeof getrecursionlimit setrecursionlimit getdefaultencoding
    getfilesystemencoding intern getrefcount gettrace getswitchinterval""",
    "struct": "pack unpack unpack_from iter_unpack",
    "traceback": "format_exc print_exc format_exception format_tb print_stack format_stack",
    "zoneinfo": "ZoneInfo available_timezones",
    "sqlite3": "connect",
    "csv": "reader writer DictReader DictWriter",
    "configparser": "ConfigParser RawConfigParser",
    "string": "Template Formatter",
    "ast": "parse literal_eval dump",
    "tomllib": "loads load",
    "warnings": "simplefilter filterwarnings resetwarnings",
    "logging": """getLevelName basicConfig disable Formatter StreamHandler FileHandler NullHandler
    captureWarnings getLevelNamesMapping""",
    "logging.handlers": "RotatingFileHandler TimedRotatingFileHandler",
    "zipfile": "ZipFile is_zipfile",
    "gzip": "open compress decompress",
    "zlib": "compress decompress",
    "calendar": "month monthcalendar timegm",
    "email.message": "EmailMessage Message",
    "email.utils": "formatdate parsedate_to_datetime parseaddr formataddr",
    "mimetypes": "guess_type guess_extension",
    "threading": "Lock RLock Event Semaphore BoundedSemaphore Condition get_ident active_count",
    "queue": "Queue LifoQueue SimpleQueue",
    "contextvars": "ContextVar",
    "difflib": "SequenceMatcher unified_diff ndiff get_close_matches",
    "urllib.parse": "urlparse urlsplit parse_qs parse_qsl urlunparse urlunsplit",
    "argparse": "ArgumentParser",
    "xml.etree.ElementTree": "fromstring parse Element SubElement tostring",
    "codecs": "open encode decode",
    "fnmatch": "fnmatch fnmatchcase filter",
    "bisect": "bisect bisect_left bisect_right",
    "builtins": "open memoryview",
    "pprint": "pformat pprint",
    "inspect": "cleandoc",
    "signal": "alarm",
    "decimal": "getcontext localcontext",
    "ssl": "create_default_context",
}
CALM_KIND = {
    "str": """getcwd strftime ctime asctime mkdtemp gettempdir mktemp gethostname getfqdn getuser
    system release version machine node platform python_version processor token_hex token_urlsafe
    abspath realpath expanduser expandvars relpath format_exc pformat getLevelName strerror
    python_implementation cleandoc getdefaultencoding getfilesystemencoding dump escape""",
    "int": """getpid getsize randint getrandbits randrange randbelow time_ns monotonic_ns
    perf_counter_ns getsizeof getrecursionlimit getrefcount bisect bisect_left bisect_right""",
    "float": "time monotonic perf_counter process_time random uniform gauss getmtime getctime",
    "bool": """exists isfile isdir islink samefile ismount lexists access compare_digest isenabled
    is_zipfile fnmatch fnmatchcase""",
    "bytes": "urandom token_bytes pack compress decompress tostring",
}
# Results of these functions are contents, not places.
CONTENTS = {"open", "loads", "load", "parse", "connect", "reader", "sha256", "md5", "sha1"}
LOADERS = {
    "importlib": "reload find_loader",
    "importlib.util": "spec_from_file_location module_from_spec find_spec spec_from_loader",
    "runpy": "run_module run_path",
    "pickle": "loads load dumps dump Pickler Unpickler",
    "pkgutil": "iter_modules walk_packages get_data find_loader",
    "multiprocessing": "Process Pool Queue Manager get_context Pipe",
    "os": "fork execv execve execvp spawnl spawnv startfile",
    "importlib.metadata": "entry_points distribution distributions",
    "inspect": """getmembers currentframe stack getmodule getsource getsourcefile getfile
    getsourcelines getmro getmembers_static getclosurevars""",
    "sys": "_getframe settrace setprofile exc_info",
    "gc": "get_objects get_referrers get_referents",
    "atexit": "unregister",
    "abc": "update_abstractmethods",
    "importlib_metadata": "entry_points distribution distributions Distribution EntryPoint",
    "pkg_resources": "iter_entry_points load_entry_point get_distribution get_entry_map",
    "logging.config": "dictConfig fileConfig",
}
# Functions that give every caller the same object.
SHARED = set(
    """getLogger getcontext current_thread main_thread get_event_loop get_running_loop
    getLoggerClass current_task get_event_loop_policy active_children enumerate current_process
    translation get_ident getLevelNamesMapping get_logger getlocale localeconv""".split()
)


def names_of(table):
    return [(module, name) for module, names in table.items() for name in names.split()]


def kinds_of(table):
    return {name: kind for kind, names in table.items() for name in names.split()}


PURE_KIND, CALM_RESULT = kinds_of(KIND), kinds_of(CALM_KIND)


def pure_rule(full, real, kind):
    def run(m, args, named):
        if any(type(v) is str and len(v) > 20_000 for v in args):
            raise Stop("text limit")
        if m.consult(full):
            return m.outside(full, args, named)
        return (yield from m.pure(full, real, args, named, kind))

    return run


def calm_rule(full, kind):
    def run(m, args, named):
        return m.calm_call(full, args, named, kind)
        yield

    return run


def loader_rule(full):
    def run(m, args, named):
        if m.loose and full.rpartition(".")[2] in ("currentframe", "_getframe", "stack"):
            return Unknown(why=full, wild=2)
        raise Broken(f"{full}() can find captured code")
        yield

    return run


for module, name in names_of(PURE):
    RULES[f"{module}.{name}"] = pure_rule(
        f"{module}.{name}", getattr(MODULES[module], name), PURE_KIND.get(name)
    )
for module, name in names_of(CALM):
    RULES[f"{module}.{name}"] = calm_rule(f"{module}.{name}", CALM_RESULT.get(name))
for module, name in names_of(LOADERS):
    RULES[f"{module}.{name}"] = loader_rule(f"{module}.{name}")


# Paths ----------------------------------------------------------------------------------------


def at_place(name, found, args):
    """Follow the path of a captured file through the functions of os.path."""
    if name == "join":
        texts = [a for a in args[1:] if isinstance(a, str)]
        step = posixpath.join(*texts) if texts and len(texts) == len(args) - 1 else None
        found.place = placed(args, step)
    elif name != "basename":
        found.place = placed(args, ".." if name == "dirname" else "")
    return found


def path_rule(name):
    """Text functions of os.path. The result counts when both platforms agree."""

    def run(m, args, named):
        whole = [concrete(v) for v in args]
        if any(v is MISSING for v in whole) or named:
            if m.wildness(args):
                return m.outside(f"os.path.{name}", args, named)
            m.hazard(name)
            kind = None if name in ("split", "splitext") else "str"
            if kind is None:
                return Unknown("str", "part of a path"), Unknown("str", "part of a path")
            return at_place(name, Unknown(kind, "path"), args)
        found = [m.native(getattr(p, name), *whole) for p in (posixpath, ntpath)]
        if found[0] == found[1]:
            return found[0]
        if isinstance(found[0], tuple):
            return tuple(
                a if a == b else Unknown("str", "path") for a, b in zip(*found, strict=True)
            )
        return Unknown("str" if isinstance(found[0], str) else "bool", "path")
        yield

    return run


for name in ("join", "basename", "dirname", "split", "splitext", "normpath", "isabs", "normcase"):
    RULES[f"os.path.{name}"] = path_rule(name)


# functools and operator -----------------------------------------------------------------------


@rule("functools.partial")
def partial_rule(m, args, named):
    return Native("partial", function=args[0], args=tuple(args[1:]), named=dict(named))
    yield


@rule("functools.partialmethod")
def partial_method_rule(m, args, named):
    raise Stop("partialmethod")
    yield


@rule("functools.reduce")
def reduce_rule(m, args, named):
    items = yield from m.unpack(args[1])
    if items is None:
        raise Stop("reduce over an undecided source")
    if len(args) > 2:
        items.insert(0, args[2])
    if not items:
        raise m.error(TypeError, "reduce() of empty iterable with no initial value")
    value = items[0]
    for v in items[1:]:
        value = yield from m.call(args[0], [value, v])
    return value


@rule("functools.lru_cache", "functools.cache")
def cache_rule(m, args, named):
    if args and isinstance(args[0], (Function, Method, Descriptor, Class, Native)):
        return Native("cached", function=args[0], table=Table((), site=m.site))
    limited = one(args, named, "maxsize", 128)
    if limited is not None and (not isinstance(limited, int) or limited < 64):
        raise Stop("small cache")

    def attach(k, more, options):
        return Native("cached", function=more[0], table=Table((), site=k.site))
        yield

    return Bound("functools.lru_cache", attach)
    yield


@rule("functools.cached_property")
def cached_property_rule(m, args, named):
    return Descriptor("cached_property", args[0])
    yield


@rule("functools.singledispatch")
def dispatch_rule(m, args, named):
    return Native("dispatch", function=args[0], registry={}, method=False)
    yield


@rule("functools.singledispatchmethod")
def dispatch_method_rule(m, args, named):
    return Native("dispatch", function=args[0], registry={}, method=True)
    yield


@rule("functools.cmp_to_key")
def comparison_key_rule(m, args, named):
    raise Stop("cmp_to_key")
    yield


@rule("functools.wraps")
def wraps_rule(m, args, named):
    if named:
        raise Stop("wraps with other attributes")

    def attach(k, more, options):
        return (yield from adopt(k, more[0], args[0]))

    return Bound("functools.wraps", attach, tuple(args))
    yield


@rule("functools.update_wrapper")
def update_wrapper_rule(m, args, named):
    return (yield from adopt(m, args[0], args[1]))


def adopt(m, wrapper, wrapped):
    """Copy the attributes of a wrapped function."""
    if not isinstance(wrapper, Function):
        raise Stop("wraps of another object")
    if isinstance(wrapped, Method):
        wrapped = wrapped.function
    wrapper.attrs["__wrapped__"] = wrapped
    if isinstance(wrapped, Function):
        for name, value in wrapped.attrs.items():
            if name not in ("__wrapped__", "__annotations__"):
                wrapper.attrs.setdefault(name, value)
        wrapper.attrs["__name__"] = wrapped.attrs.get("__name__", wrapped.name)
        wrapper.attrs["__qualname__"] = Unknown("str", "qualified name")
    else:
        for name in ("__name__", "__qualname__"):
            wrapper.attrs[name] = Unknown("str", name)
    wrapper.attrs["__doc__"] = Unknown(why="documentation")
    return wrapper
    yield


OPERATORS = {
    "add": operator.add,
    "sub": operator.sub,
    "mul": operator.mul,
    "truediv": operator.truediv,
    "floordiv": operator.floordiv,
    "mod": operator.mod,
    "pow": operator.pow,
    "and_": operator.and_,
    "or_": operator.or_,
    "xor": operator.xor,
}
COMPARISONS = {
    "lt": ("__lt__", "__gt__", operator.lt),
    "le": ("__le__", "__ge__", operator.le),
    "gt": ("__gt__", "__lt__", operator.gt),
    "ge": ("__ge__", "__le__", operator.ge),
}


def operator_rule(name, fn):
    def run(m, args, named):
        return (yield from m.combine(name.rstrip("_"), fn, *args))

    return run


def comparison_rule(parts):
    def run(m, args, named):
        return (yield from m.order(*parts, *args))

    return run


for name, fn in OPERATORS.items():
    RULES[f"operator.{name}"] = operator_rule(name, fn)
for name, parts in COMPARISONS.items():
    RULES[f"operator.{name}"] = comparison_rule(parts)


@rule("operator.eq")
def equal_rule(m, args, named):
    return (yield from m.equal(*args))


@rule("operator.ne")
def unequal_rule(m, args, named):
    return (yield from m.unequal(*args))


@rule("operator.contains")
def contains_rule(m, args, named):
    return (yield from m.contains(*args))


@rule("operator.getitem")
def item_rule(m, args, named):
    return (yield from m.item(*args))


@rule("operator.itemgetter")
def item_getter_rule(m, args, named):
    def get(k, more, options):
        found = []
        for index in args:
            found.append((yield from k.item(more[0], index)))
        return found[0] if len(found) == 1 else tuple(found)

    return Bound("operator.itemgetter", get)
    yield


@rule("operator.attrgetter")
def attribute_getter_rule(m, args, named):
    if not all(isinstance(a, str) for a in args):
        raise Stop("attrgetter with a computed name")

    def get(k, more, options):
        found = []
        for path in args:
            value = more[0]
            for name in path.split("."):
                value = yield from k.attribute(value, name)
            found.append(value)
        return found[0] if len(found) == 1 else tuple(found)

    return Bound("operator.attrgetter", get)
    yield


@rule("operator.methodcaller")
def method_caller_rule(m, args, named):
    if not isinstance(args[0], str):
        raise Stop("methodcaller with a computed name")

    def run(k, more, options):
        return (yield from k.call((yield from k.attribute(more[0], args[0])), args[1:], named))

    return Bound("operator.methodcaller", run, tuple(args[1:]))
    yield


# itertools ------------------------------------------------------------------------------------


@rule("itertools.chain")
def chain_rule(m, args, named):
    return chained(m, m.sequence_iterator(list(args), args), args)
    yield


@rule("itertools.chain.from_iterable")
def chain_all_rule(m, args, named):
    source = yield from m.iterate(args[0])
    if m.unbounded(source):
        return Unknown("iterator", "undecided source", max(m.wildness([source]), 0))
    return chained(m, source, (source,))


def chained(m, outer, parts):
    state = [None]

    def step(machine):
        while True:
            if state[0] is None:
                found = yield from machine.advance(outer)
                if found is END:
                    return END
                state[0] = yield from machine.iterate(found)
                if machine.unbounded(state[0]):
                    raise Stop("chain with an undecided source")
            item = yield from machine.advance(state[0])
            if item is not END:
                return item
            state[0] = None

    return Iterator(step, parts)


def finite(name, fn):
    """Combinatoric iterators over complete lists of members."""

    def run(m, args, named):
        rows = []
        iterables = args if name == "product" else args[:1]
        for a in iterables:
            items = yield from m.unpack(a)
            if items is None:
                return Unknown("iterator", name, m.wildness(args))
            rows.append(items)
        rest = [] if name == "product" else list(args[1:])
        if not all(isinstance(v, int) for v in [*rest, *named.values()]):
            raise Stop(f"undecided {name}")
        found = list(itertools.islice(fn(*rows, *rest, **named), m.limits["items"] + 1))
        if len(found) > m.limits["items"]:
            raise Stop("item limit")
        return m.sequence_iterator(found, [v for row in rows for v in row])

    return run


for name in ("product", "permutations", "combinations", "combinations_with_replacement"):
    RULES[f"itertools.{name}"] = finite(name, getattr(itertools, name))


@rule("itertools.count")
def count_rule(m, args, named):
    state = [one(args, named, "start", 0), one(args, named, "step", 1, 1)]
    if not all(isinstance(v, (int, float)) for v in state):
        raise Stop("undecided count")

    def step(machine):
        state[0] += state[1]
        return state[0] - state[1]
        yield

    return Iterator(step)
    yield


@rule("itertools.repeat")
def repeat_rule(m, args, named):
    left = [one(args, named, "times", None, 1)]
    if left[0] is not None and not isinstance(left[0], int):
        raise Stop("undecided repetition")

    def step(machine):
        if left[0] is not None:
            if left[0] <= 0:
                return END
            left[0] -= 1
        return args[0]
        yield

    return Iterator(step, (args[0],))
    yield


@rule("itertools.cycle")
def cycle_rule(m, args, named):
    items = yield from m.unpack(args[0])
    if items is None:
        return Unknown("iterator", "cycle", m.wildness(args))
    state = [0]

    def step(machine):
        if not items:
            return END
        state[0] += 1
        return items[(state[0] - 1) % len(items)]
        yield

    return Iterator(step, items)


@rule("itertools.islice")
def slice_rule(m, args, named):
    source = yield from m.iterate(args[0])
    bounds = args[1:]
    if m.unbounded(source):
        return Unknown("iterator", "islice", m.wildness([source]))
    if not all(b is None or isinstance(b, int) for b in bounds):
        raise Stop("undecided islice")
    part = slice(*bounds)
    start, last, stride = part.start or 0, part.stop, part.step or 1
    state = [0, start]

    def step(machine):
        while last is None or state[1] < last:
            item = yield from machine.advance(source)
            if item is END:
                return END
            state[0] += 1
            if state[0] - 1 == state[1]:
                state[1] += stride
                return item
        return END

    return Iterator(step, (source,))


@rule("itertools.takewhile", "itertools.dropwhile")
def unused_rule(m, args, named):
    raise Stop("takewhile")
    yield


@rule("itertools.starmap")
def star_map_rule(m, args, named):
    source = yield from m.iterate(args[1])
    if m.unbounded(source):
        raise Stop("starmap over an undecided source")

    def step(machine):
        item = yield from machine.advance(source)
        if item is END:
            return END
        more = yield from machine.unpack(item)
        if more is None:
            raise Stop("undecided number of arguments")
        return (yield from machine.call(args[0], more))

    return Iterator(step, tuple(args))


@rule("itertools.zip_longest")
def zip_longest_rule(m, args, named):
    rows = []
    for a in args:
        items = yield from m.unpack(a)
        if items is None:
            return Unknown("iterator", "zip_longest", m.wildness(args))
        rows.append(items)
    found = list(itertools.zip_longest(*rows, fillvalue=named.get("fillvalue")))
    return m.sequence_iterator(found, [v for row in rows for v in row])


@rule("itertools.accumulate")
def accumulate_rule(m, args, named):
    items = yield from m.unpack(args[0])
    if items is None or len(args) > 1 or named:
        raise Stop("accumulate")
    found = []
    for v in items:
        if found:
            v = yield from m.combine("add", operator.add, found[-1], v)
        found.append(v)
    return m.sequence_iterator(found, found)


@rule("itertools.groupby")
def group_rule(m, args, named):
    key = one(args, named, "key", None, 1)
    items = yield from m.unpack(args[0])
    if items is None:
        raise Stop("groupby over an undecided source")
    groups = []
    for v in items:
        k = v if key is None else (yield from m.call(key, [v]))
        if groups and (yield from m.truth((yield from m.equal(groups[-1][0], k)))):
            groups[-1][1].append(v)
        else:
            groups.append((k, [v]))
    found = [(k, m.sequence_iterator(vs, vs)) for k, vs in groups]
    return m.sequence_iterator(found, items)


# collections, copy and contextlib -------------------------------------------------------------


@rule("collections.defaultdict")
def default_table_rule(m, args, named):
    table = Table((), site=m.site, kind="defaultdict", factory=args[0] if args else None)
    return (yield from fill(m, table, args[1:], named))


@rule("collections.OrderedDict")
def ordered_table_rule(m, args, named):
    return (yield from fill(m, Table((), site=m.site, kind="OrderedDict"), args, named))


@rule("collections.Counter")
def counter_rule(m, args, named):
    table = Table((), site=m.site, kind="Counter")
    yield from m.call(m.value_attribute(table, "update"), args, named)
    return table


@rule("collections.deque")
def deque_rule(m, args, named):
    found = Listing((), site=m.site, kind="deque")
    found.limit = one(args, named, "maxlen", None, 1)
    if found.limit is not None and not isinstance(found.limit, int):
        raise Stop("undecided maxlen")
    if args:
        yield from m.extend(found, args[0])
    return found


@rule("collections.ChainMap")
def chain_map_rule(m, args, named):
    raise Stop("ChainMap")
    yield


@rule("builtins.dict.fromkeys")
def from_keys_rule(m, args, named):
    items = yield from m.unpack(args[0])
    found = Table((), site=m.site)
    value = args[1] if len(args) > 1 else None
    if items is None:
        found.items, found.wild = None, m.wildness(args)
        return found
    for k in items:
        yield from m.put(found, k, value)
    return found


@rule("copy.copy")
def copy_rule(m, args, named):
    v = args[0]
    if isinstance(v, (Listing, Table, Group)):
        return copy_of(m, v)
    if isinstance(v, Instance) and isinstance(v.cls, Class):
        for name in ("__copy__", "__reduce__", "__reduce_ex__", "__getstate__", "__setstate__"):
            found = m.find(v.cls, name)
            if found is not None and found[0] is not Outer and isinstance(found[0], Function):
                if name != "__copy__":
                    raise Stop("copy protocol")
                return (yield from m.call_special(v, name, []))
        if v.cls.opaque or v.cls.members is not None:
            return v if v.cls.members is not None else m.outside("copy.copy", [v], {})
        fresh = Instance(v.cls, dict(v.attrs), v.payload)
        if isinstance(v.payload, (Listing, Table, Group)):
            fresh.payload = copy_of(m, v.payload)
        fresh.open = v.open
        return fresh
    if plain(v) or isinstance(v, (tuple, Function, Class, Unknown)):
        return v
    raise Stop("copy of a library object")
    yield


@rule("copy.deepcopy")
def deep_copy_rule(m, args, named):
    return (yield from deep(m, args[0], {}))


def deep(m, v, memo):
    if plain(v) or isinstance(v, (Function, Class, Outer, Method, Bound, Module)):
        return v
    if id(v) in memo:
        return memo[id(v)]
    if isinstance(v, Unknown):
        if v.wild > 1:
            raise Stop("copy of an undecided object")
        return v
    if isinstance(v, tuple):
        items = []
        for x in v:
            items.append((yield from deep(m, x, memo)))
        return tuple(items)
    if isinstance(v, (Listing, Table, Group)):
        found = memo[id(v)] = copy_of(m, v)
        if v.items is None:
            if v.wild > 1:
                raise Stop("copy of undecided objects")
            return found
        if isinstance(v, Table):
            for k, x in v.items.items():
                found.items[k] = yield from deep(m, x, memo)
        elif isinstance(v, Listing):
            for k, x in enumerate(v.items):
                found.items[k] = yield from deep(m, x, memo)
        return found
    if isinstance(v, Instance) and isinstance(v.cls, Class) and not v.cls.opaque:
        for name in ("__reduce__", "__reduce_ex__", "__getstate__", "__setstate__"):
            found = m.find(v.cls, name)
            if found is not None and isinstance(found[0], Function):
                raise Stop("copy protocol")
        found = m.find(v.cls, "__deepcopy__")
        if found is not None and isinstance(found[0], Function):
            return (yield from m.call_special(v, "__deepcopy__", [Table()]))
        if v.cls.members is not None:
            return v
        fresh = memo[id(v)] = Instance(v.cls)
        fresh.open = v.open
        if v.payload is not MISSING:
            fresh.payload = yield from deep(m, v.payload, memo)
        for name, x in v.attrs.items():
            fresh.attrs[name] = yield from deep(m, x, memo)
        return fresh
    raise Stop("copy of a library object")


@rule("contextlib.contextmanager", "contextlib.asynccontextmanager")
def manager_rule(m, args, named):
    return Native("manager function", function=args[0])
    yield


def null_rule(name):
    def run(m, args, named):
        value = tuple(args) if name == "suppress" else one(args, named, "enter_result", None)
        return Native("null", name=name, value=value)
        yield

    return run


for name in ("nullcontext", "suppress", "closing"):
    RULES[f"contextlib.{name}"] = null_rule(name)


# Text -----------------------------------------------------------------------------------------


def safe_pattern(text, flags):
    """Compile a pattern unless nested repetition could make it very slow."""
    try:
        tree = re._parser.parse(text, int(flags))
    except (re.error, OverflowError, RecursionError) as error:
        raise Stop(f"pattern: {error}") from None

    def depth(node, inside):
        for item in node:
            op, arg = item if isinstance(item, tuple) else (None, item)
            name = str(op)
            if name in ("MAX_REPEAT", "MIN_REPEAT", "POSSESSIVE_REPEAT"):
                low, high, body = arg
                loose = int(high) - int(low) > 12
                if loose and inside:
                    raise Stop("pattern with nested repetition")
                depth(body, inside or loose)
            elif isinstance(arg, (tuple, list)):
                for part in arg:
                    if isinstance(part, (list, re._parser.SubPattern)):
                        depth(part, inside)
                    elif isinstance(part, tuple):
                        depth([part], inside)
            elif isinstance(arg, re._parser.SubPattern):
                depth(arg, inside)

    depth(tree, False)
    return re.compile(text, int(flags))


def pattern_rule(name):
    def run(m, args, named):
        if m.consult(f"re.{name}"):
            return m.outside(f"re.{name}", args, named)
        pattern, rest = args[0], list(args[1:])
        at = {"compile": 1, "sub": 4, "subn": 4, "split": 3}.get(name, 2)
        flags = one(args, named, "flags", 0, at)
        named = {k: v for k, v in named.items() if k != "flags"}
        if len(args) > at:
            rest = rest[: at - 1]
        if isinstance(flags, (Unknown, Native)):
            flags = Unknown("int", "flags")
        if not isinstance(pattern, (str, bytes, re.Pattern)) or isinstance(flags, Unknown):
            if m.wildness([*args, *named.values()]):
                raise Stop("undecided pattern with a captured value")
            m.hazard("pattern")
            return m.calm_value(None, f"re.{name}")
        compiled = pattern
        if not isinstance(pattern, re.Pattern):
            compiled = safe_pattern(pattern, flags)
        if name == "compile":
            return compiled
        return (yield from m.call((yield from m.attribute(compiled, name)), rest, named))

    return run


for name in ("compile", "match", "search", "fullmatch", "findall", "finditer", "sub", "split"):
    RULES[f"re.{name}"] = pattern_rule(name)


@rule("json.dumps")
def dumps_rule(m, args, named):
    for v in inner_objects(args[0]):
        m.inspect(v, "json.dumps")
    if m.consult("json.dumps"):
        return m.outside("json.dumps", args, named)
    whole = concrete(args[0])
    options = {k: concrete(v) for k, v in named.items()}
    if whole is not MISSING and MISSING not in options.values() and "cls" not in named:
        return m.native(json.dumps, whole, **options)
    if any(named.get(k) is not None for k in ("cls", "default")):
        return m.outside("json.dumps", args, named)
    if captured_inside(args[0]):
        raise m.error(TypeError, "object is not JSON serializable")
    m.hazard("json.dumps")
    return Unknown("str", "json.dumps")
    yield


def inner_objects(v, depth=0):
    """Objects of captured classes in a value. The encoder asks subclasses of dict and list."""
    if isinstance(v, Instance) and isinstance(v.cls, Class):
        return [v]
    if depth > 6 or not isinstance(v, (tuple, Listing, Table)):
        return []
    return [found for x in contents(v) for found in inner_objects(x, depth + 1)]


def captured_inside(v, depth=0):
    if isinstance(v, Instance):
        return v.payload is MISSING
    if isinstance(v, (Function, Class, Method)):
        return True
    if depth > 6 or not isinstance(v, (tuple, Listing, Table)):
        return False
    return any(captured_inside(x, depth + 1) for x in contents(v) if x is not None)


@rule("json.dump")
def dump_rule(m, args, named):
    yield from dumps_rule(m, args[:1], named)
    if m.wildness(args[1:2]):
        m.outside("json.dump", args[1:2], {})


@rule("json.load")
def load_rule(m, args, named):
    if named or m.wildness(args):
        return m.outside("json.load", args, named)
    m.hazard("json.load")
    return m.calm_value(None, "json.load")
    yield


@rule("json.loads")
def loads_rule(m, args, named):
    if named:
        return m.outside("json.loads", args, named)
    return (yield from m.pure("json.loads", json.loads, args, named))


# Runtime --------------------------------------------------------------------------------------


@rule("sys.exit")
def exit_rule(m, args, named):
    raise m.stated(SystemExit, *args)
    yield


@rule("importlib.import_module")
def import_rule(m, args, named):
    name = args[0]
    if not isinstance(name, str) or len(args) > 1 or named or name.startswith("."):
        raise Broken("import of a computed name")
    return (yield from m.import_module(name))


@rule("os.getenv")
def environment_rule(m, args, named):
    environ = m.process_value("os.environ")
    return (yield from m.call((yield from m.attribute(environ, "get")), args, named))


@rule("warnings.warn")
def warn_rule(m, args, named):
    m.outlet("warnings")
    category = args[1] if len(args) > 1 else named.get("category")
    message = args[0]
    if isinstance(category, Class) and not isinstance(message, Instance):
        message = yield from m.call(category, [message])
    yield from m.text(message)
    m.hazard("warning filter")


@rule("struct.calcsize")
def size_of_format(m, args, named):
    if args and isinstance(args[0], str) and args[0][:1] not in ("<", ">", "=", "!"):
        m.hazard("format")
        return Unknown("int", "size on this machine")
    return (yield from m.pure("struct.calcsize", struct.calcsize, args, named, "int"))


@rule("warnings.catch_warnings")
def catch_warnings_rule(m, args, named):
    value = Listing(None, site=m.site) if named.get("record") else None
    return Native("null", name="warnings", value=value)
    yield


@rule("atexit.register")
def at_exit_rule(m, args, named):
    m.note_native(m.later)
    m.later.data["calls"].append((args[0], tuple(args[1:]), dict(named)))
    return args[0]
    yield


@rule("inspect.signature")
def signature_rule(m, args, named):
    fn = args[0].function if isinstance(args[0], Method) else args[0]
    if not isinstance(fn, Function) or "__wrapped__" in fn.attrs:
        raise Stop("signature of another object")
    keys = [fn.node, *((fn.node, a) for a in fn.info.local)]
    for table in (m.side.calls, m.side.defaults, m.side.notes):
        for key in keys:
            if key in table:
                m.touch(table[key])
    return m.calm_value(None, "signature")
    yield


def question(test):
    def run(m, args, named):
        v = args[0].function if isinstance(args[0], Method) else args[0]
        if isinstance(v, Function):
            return Unknown("bool", "inspection") if "_is_coroutine" in v.attrs else test(v)
        if isinstance(v, (Unknown, Native, Outer)):
            return Unknown("bool", "inspection")
        return False
        yield

    return run


def asynchronous(fn):
    return type(fn.node).__name__ == "AsyncFunctionDef" and not fn.info.generator


RULES["inspect.iscoroutinefunction"] = question(asynchronous)
RULES["asyncio.iscoroutinefunction"] = question(asynchronous)
RULES["inspect.isfunction"] = question(lambda fn: True)
RULES["inspect.isgeneratorfunction"] = question(
    lambda fn: fn.info.generator and type(fn.node).__name__ == "FunctionDef"
)


@rule("inspect.isclass")
def is_class_rule(m, args, named):
    v = args[0]
    if isinstance(v, Unknown) or isinstance(v, Outer) and v.real is MISSING:
        return Unknown("bool", "inspection")
    return isinstance(v, Class) or isinstance(v, Outer) and isinstance(v.real, type)
    yield


@rule("inspect.iscoroutine", "inspect.isawaitable")
def is_coroutine_rule(m, args, named):
    v = args[0]
    if isinstance(v, (Unknown, Native, Instance)):
        return Unknown("bool", "inspection")
    return isinstance(v, Generator) and v.kind == "coroutine"
    yield


# Logging --------------------------------------------------------------------------------------


class LoggerKind(Kind):
    """A logger only formats its arguments until captured code is attached to it."""

    LEVELS = {"debug", "info", "warning", "warn", "error", "exception", "critical", "log", "fatal"}

    def attribute(self, m, v, name):
        def write(machine, args, named):
            machine.outlet("logging")
            with machine.perhaps():
                for a in [*args, *contents(named), *machine.handling[-1:]]:
                    if captured_or_deep(machine, a):
                        yield from machine.text(a)
            if machine.received:
                machine.outside("logging", [], {})

        def plug(machine, args, named):
            if any(machine.wildness([a]) for a in args):
                machine.outside(f"logging.{name}", args, named)
            return None
            yield

        if name in self.LEVELS:
            return Bound(f"logging.{name}", write, (v,))
        if name == "getChild":
            return Bound(name, lambda k, a, n: value_of(Native("logger", name="child")), (v,))
        if name in ("addHandler", "removeHandler", "addFilter", "removeFilter", "setLevel"):
            return Bound(f"logging.{name}", plug, (v,))
        if name in ("handlers", "level", "name", "parent", "propagate", "disabled", "filters"):
            return m.calm_value(None, f"logging.logger.{name}")
        if name in ("isEnabledFor", "getEffectiveLevel", "hasHandlers"):
            return Bound(name, lambda k, a, n: value_of(Unknown(None, name)), (v,))
        raise Stop(f"{name} of a logger")
        yield

    def assign(self, m, v, name, value):
        if m.wildness([value]):
            m.alter(f"logger.{name}")
            m.outside(f"logger.{name}", [value], {})
        return
        yield


def captured_or_deep(m, v):
    return bool(m.wildness([v]))


KINDS["logger"] = LoggerKind()


@rule("logging.getLogger")
def logger_rule(m, args, named):
    return Native("logger", name="logger")
    yield


def root_logging(name):
    def run(m, args, named):
        logger = Native("logger", name="root")
        yield from m.call((yield from m.attribute(logger, name)), args, named)

    return run


for name in LoggerKind.LEVELS - {"log", "fatal", "warn"}:
    RULES[f"logging.{name}"] = root_logging(name)


# Lookup of rules ------------------------------------------------------------------------------


def resolve(name):
    """The real object of a qualified name, or MISSING."""
    parts = name.split(".")
    for cut in range(len(parts) - 1, 0, -1):
        found = MODULES.get(".".join(parts[:cut]))
        if found is not None:
            for part in parts[cut:]:
                found = member(found, part)
                if found is MISSING:
                    break
            return found
    return MISSING


def index_rules():
    """Rules by the identity of a real object, and by name for everything else."""
    known, foreign = {}, {}
    for name, fn in RULES.items():
        real = resolve(name)
        if real is MISSING:
            foreign[name] = fn
        else:
            known[id(real)] = fn
    return known, foreign


class Library:
    """Calls of names that are not captured."""

    rules, foreign = {}, {}
    type_modules = {"typing_extensions", "typing", "numpy", "numpy.typing", "collections"}

    def has_rule(self, fn):
        if isinstance(fn, Outer):
            if fn.real is MISSING:
                return fn.name in self.foreign
            return id(fn.real) in self.rules
        return False

    def call_outer(self, fn, args, named):
        if fn.name.rpartition(".")[2] in CHANGERS:
            self.alter(fn.name)
        found = self.rules.get(id(fn.real)) if fn.real is not MISSING else None
        if isinstance(fn.real, types.BuiltinMethodType):
            found = found or RULES.get(fn.name)
        if fn.name.startswith("asyncio."):
            for v in args:
                if isinstance(v, Generator) and v.function is not None:
                    self.lent[v.function.symbol] = None
        if fn.name.startswith("traceback.") and self.handling:
            with self.perhaps():
                yield from self.text(self.handling[-1])
        if found is None and fn.real is MISSING:
            found = self.foreign.get(fn.name)
        if found is not None:
            why = refused(fn.name, None if fn.real is MISSING else fn.real, args, named)
            if why:
                raise Stop(f"{fn.name}: {why}")
            return (yield from found(self, args, named))
        real = fn.real
        if real is MISSING:
            return self.outside(fn.name, args, named)
        if isinstance(real, type):
            if issubclass(real, BaseException):
                if real is OSError and 2 <= len(args) <= 5 and args[0] not in OTHERS:
                    if type(args[0]) is not int or args[0] not in ERRORS:
                        return Unknown("exception", "system error")
                    fn = self.outer_of(ERRORS[args[0]])
                return Instance(fn, {"args": tuple(args)})
            if issubclass(real, tuple) and hasattr(real, "_fields"):
                return self.outside(fn.name, args, named)
        if class_member(real) and args:
            bound = yield from self.attribute(args[0], real.__name__)
            return (yield from self.call(bound, args[1:], named))
        if isinstance(real, types.BuiltinMethodType) and isinstance(real.__self__, type):
            if real.__self__ in (str, bytes, int, float):
                return (yield from self.pure(fn.name, real, args, named))
            if real.__name__ == "fromisoformat" and args and isinstance(args[0], str):
                if not ISO.fullmatch(args[0]):
                    self.hazard("a newer form of dates")
            if real.__name__ in ("fromisoformat", "strptime", "combine", "fromordinal"):
                return (yield from self.pure(fn.name, real, args, named))
            if not self.wildness([*args, *named.values()]):
                self.hazard(fn.name)
                return self.calm_value(None, fn.name)
        found = self.outside(fn.name, args, named)
        return found if isinstance(real, type) or not isinstance(found, Unknown) else shared(found)

    def calm_value(self, kind, why):
        found = Unknown(kind, why)
        found.calm = True
        return found

    def calm_call(self, name, args, named, kind=None):
        """A library function that never calls back. Captured operands make it an outside call."""
        self.restless(f"calls {name}")
        values = [*args, *named.values()]
        if self.wildness(values):
            return self.outside(name, args, named)
        self.hazard(name)
        found = self.calm_value(kind, name)
        found.shared = name.rpartition(".")[2] in SHARED
        return found if name.rpartition(".")[2] in CONTENTS else self.carry(found, values)

"""How many operands the functions of the library take."""

import ast
import functools
import inspect

from scripts.avoid_check_values import Instance, Unknown

ANY = None
CODING = "encoding errors"
FIXTURE = "fixture_function scope params autouse ids name loop_scope"
VARIABLE = "name bound covariant contravariant"
MOMENT = "hour minute second microsecond tzinfo fold"

# Name: smallest number, largest number and keywords, where Python gives no signature. A keyword
# can stand for a required operand. None as largest number or as keywords means any.
TABLE = {
    "atexit.register": (1, ANY, ANY),
    "atexit.unregister": (1, 1, ""),
    "binascii.b2a_hex": (1, 3, "data sep bytes_per_sep"),
    "binascii.hexlify": (1, 3, "data sep bytes_per_sep"),
    "builtins.bool": (0, 1, ""),
    "builtins.bytearray": (0, 3, f"source {CODING}"),
    "builtins.bytes": (0, 3, f"source {CODING}"),
    "builtins.classmethod": (1, 1, ""),
    "builtins.dict": (0, 1, ANY),
    "builtins.dir": (0, 1, ""),
    "builtins.filter": (2, 2, ""),
    "builtins.frozenset": (0, 1, ""),
    "builtins.getattr": (2, 3, ""),
    "builtins.int": (0, 2, "base"),
    "builtins.iter": (1, 2, ""),
    "builtins.map": (2, ANY, ""),
    "builtins.max": (1, ANY, "key default"),
    "builtins.min": (1, ANY, "key default"),
    "builtins.next": (1, 2, ""),
    "builtins.print": (0, ANY, "sep end file flush"),
    "builtins.range": (1, 3, ""),
    "builtins.set": (0, 1, ""),
    "builtins.slice": (1, 3, ""),
    "builtins.staticmethod": (1, 1, ""),
    "builtins.str": (0, 3, f"object {CODING}"),
    "builtins.super": (0, 2, ""),
    "builtins.type": (1, 3, ANY),
    "builtins.vars": (0, 1, ""),
    "builtins.zip": (0, ANY, "strict"),
    "collections.OrderedDict": (0, 1, ANY),
    "collections.defaultdict": (0, 2, ANY),
    "collections.deque": (0, 2, "iterable maxlen"),
    "contextvars.ContextVar": (1, 1, "default"),
    "csv.reader": (1, 2, ANY),
    "csv.writer": (1, 2, ANY),
    "datetime.date": (3, 3, "year month day"),
    "datetime.datetime": (3, 8, f"year month day {MOMENT}"),
    "datetime.time": (0, 5, MOMENT),
    "datetime.timedelta": (
        0,
        7,
        "days seconds microseconds milliseconds minutes hours weeks",
    ),
    "datetime.timezone": (1, 2, "offset name"),
    "functools.partial": (1, ANY, ANY),
    "functools.reduce": (2, 3, ""),
    "itertools.chain": (0, ANY, ""),
    "itertools.islice": (2, 4, ""),
    "itertools.product": (0, ANY, "repeat"),
    "itertools.repeat": (1, 2, "object times"),
    "itertools.zip_longest": (0, ANY, "fillvalue"),
    "keyword.iskeyword": (1, 1, ""),
    "keyword.issoftkeyword": (1, 1, ""),
    "math.hypot": (0, ANY, ""),
    "math.log": (1, 2, ""),
    "os.get_terminal_size": (0, 1, ""),
    "os.utime": (1, 2, "path times ns dir_fd follow_symlinks"),
    "pytest.approx": (1, 4, "expected rel abs nan_ok"),
    "pytest.exit": (0, 3, "reason returncode msg"),
    "pytest.fail": (0, 2, "reason pytrace msg"),
    "pytest.fixture": (0, 1, FIXTURE.removesuffix(" loop_scope")),
    "pytest.importorskip": (1, 3, "modname minversion reason exc_type"),
    "pytest.param": (0, ANY, "marks id"),
    "pytest.skip": (0, 2, "reason allow_module_level msg"),
    "pytest.xfail": (0, 1, "reason"),
    "pytest.yield_fixture": (0, 1, FIXTURE.removesuffix(" loop_scope")),
    "pytest_asyncio.fixture": (0, 1, FIXTURE),
    "socket.gethostbyname": (1, 1, ""),
    "socket.gethostname": (0, 0, ""),
    "socket.inet_aton": (1, 1, ""),
    "socket.inet_ntoa": (1, 1, ""),
    "sqlite3.connect": (1, 8, ANY),
    "struct.pack": (1, ANY, ""),
    "sys.getsizeof": (1, 2, "object default"),
    "threading.Lock": (0, 0, ""),
    "threading.get_ident": (0, 0, ""),
    "time.asctime": (0, 1, ""),
    "time.ctime": (0, 1, ""),
    "time.gmtime": (0, 1, ""),
    "time.localtime": (0, 1, ""),
    "time.mktime": (1, 1, ""),
    "time.monotonic": (0, 0, ""),
    "time.monotonic_ns": (0, 0, ""),
    "time.perf_counter": (0, 0, ""),
    "time.perf_counter_ns": (0, 0, ""),
    "time.process_time": (0, 0, ""),
    "time.sleep": (1, 1, ""),
    "time.strftime": (1, 2, ""),
    "time.strptime": (1, 2, ""),
    "time.time": (0, 0, ""),
    "time.time_ns": (0, 0, ""),
    "time.tzset": (0, 0, ""),
    "typing.ParamSpec": (1, 1, VARIABLE),
    "typing.TypeVar": (1, ANY, VARIABLE),
    "typing.TypeVarTuple": (1, 1, "name"),
    "typing.type_check_only": (1, 1, ""),
    "unicodedata.name": (1, 2, ""),
    "unittest.mock.AsyncMock": (0, 6, ANY),
    "unittest.mock.MagicMock": (0, 6, ANY),
    "unittest.mock.Mock": (0, 6, ANY),
    "unittest.mock.NonCallableMagicMock": (0, 6, ANY),
    "unittest.mock.NonCallableMock": (0, 6, ANY),
    "unittest.mock.PropertyMock": (0, 6, ANY),
    "warnings.warn": (1, 4, "message category stacklevel source"),
    "xml.etree.ElementTree.Element": (1, 2, ANY),
    "xml.etree.ElementTree.SubElement": (2, 3, ANY),
    "zoneinfo.ZoneInfo": (1, 1, "key"),
    # Methods of containers
    "dict.clear": (0, 0, ""),
    "dict.copy": (0, 0, ""),
    "dict.items": (0, 0, ""),
    "dict.keys": (0, 0, ""),
    "dict.values": (0, 0, ""),
    "dict.popitem": (0, 0, ""),
    "dict.setdefault": (1, 2, ""),
    "OrderedDict.popitem": (0, 1, "last"),
    "OrderedDict.move_to_end": (1, 2, "key last"),
    "OrderedDict.pop": (1, 2, "key default"),
    "OrderedDict.setdefault": (1, 2, "key default"),
    "dict.fromkeys": (1, 2, ""),
    "dict.get": (1, 2, ""),
    "dict.pop": (1, 2, ""),
    "dict.update": (0, 1, ANY),
    "set.add": (1, 1, ""),
    "set.discard": (1, 1, ""),
    "set.remove": (1, 1, ""),
    "set.issubset": (1, 1, ""),
    "set.issuperset": (1, 1, ""),
    "set.isdisjoint": (1, 1, ""),
    "set.symmetric_difference": (1, 1, ""),
    "set.symmetric_difference_update": (1, 1, ""),
    "set.clear": (0, 0, ""),
    "set.copy": (0, 0, ""),
    "set.pop": (0, 0, ""),
    "frozenset.issubset": (1, 1, ""),
    "frozenset.issuperset": (1, 1, ""),
    "frozenset.isdisjoint": (1, 1, ""),
    "frozenset.symmetric_difference": (1, 1, ""),
    "frozenset.copy": (0, 0, ""),
    "deque.append": (1, 1, ""),
    "deque.appendleft": (1, 1, ""),
    "deque.extend": (1, 1, ""),
    "deque.extendleft": (1, 1, ""),
    "deque.remove": (1, 1, ""),
    "deque.count": (1, 1, ""),
    "deque.clear": (0, 0, ""),
    "deque.copy": (0, 0, ""),
    "deque.pop": (0, 0, ""),
    "deque.popleft": (0, 0, ""),
    "deque.reverse": (0, 0, ""),
    "deque.insert": (2, 2, ""),
    "deque.rotate": (0, 1, ""),
    "set.difference": (0, ANY, ""),
    "set.difference_update": (0, ANY, ""),
    "set.intersection": (0, ANY, ""),
    "set.intersection_update": (0, ANY, ""),
    "set.union": (0, ANY, ""),
    "set.update": (0, ANY, ""),
    "frozenset.difference": (0, ANY, ""),
    "frozenset.intersection": (0, ANY, ""),
    "frozenset.union": (0, ANY, ""),
    "list.index": (1, 3, ""),
    "deque.index": (1, 3, ""),
    "tuple.index": (1, 3, ""),
}
# The first operand is a function or a class.
CALLABLE = set(
    """abc.abstractmethod contextlib.asynccontextmanager contextlib.contextmanager enum.unique
    dataclasses.dataclass functools.cache functools.cached_property functools.partial
    functools.singledispatch functools.singledispatchmethod functools.total_ordering
    pytest.deprecated_call
    typing.no_type_check typing.overload unittest.expectedFailure pytest.raises pytest.warns
    contextlib.suppress functools.partialmethod""".split()
)
TEXTS = set(
    """operator.attrgetter operator.methodcaller typing.TypeVar typing.ParamSpec typing.NewType
    typing.TypeVarTuple contextvars.ContextVar""".split()
)
RECORDS = {"dataclasses.asdict", "dataclasses.astuple", "dataclasses.replace"}
PLAIN = (str, bytes, int, float, complex)


@functools.cache
def signature(real):
    try:
        return inspect.signature(real)
    except (TypeError, ValueError):
        return None


def refused(name, real, args, named):
    """Why the call certainly or possibly fails, or None. Nothing is evaluated for it."""
    name = name.replace("typing_extensions.", "typing.")
    first = args[0] if args else None
    if name == "logging.getLogger" and args and first is not None:
        if not isinstance(first, str) and getattr(first, "kind", None) != "str":
            return "the first operand may be no text"
    if name in RECORDS and args and not isinstance(first, (Instance, Unknown)):
        return "the first operand is no data class"
    if name == "contextlib.suppress" and any(isinstance(v, PLAIN) or v is None for v in args):
        return "an operand is no class"
    if name == "itertools.count" and any(isinstance(v, (str, bytes, tuple)) for v in args):
        return "an operand is no number"
    if name in CALLABLE and any(isinstance(v, PLAIN) for v in args[:1]):
        return "the first operand is no function or class"
    if name in TEXTS and args and isinstance(first, (int, float, tuple, type(None))):
        return "the first operand is no text"
    if name == "typing.TypeVar" and (len(args) == 2 or len(args) > 2 and "bound" in named):
        return "wrong constraints"
    if name in ("pytest.raises", "pytest.warns", "pytest.deprecated_call"):
        words = {"match", "check", "expected_exception", "expected_warning"}
        if len(args) < 2 and not (name.endswith("call") and args) and named.keys() - words:
            return "an unknown keyword"
        few = not name.endswith("call") and not args and not named
        return "a missing operand" if few else None
    if name == "builtins.type" and len(args) == 2:
        return "two operands"
    if name in TABLE:
        few, many, words = TABLE[name]
        if len(args) + len(named) < few or many is not None and len(args) > many:
            return "the number of operands"
        if words is not None and named.keys() - set(words.split()):
            return "an unknown keyword"
        return None
    if real is None:
        return None
    known = signature(real)
    if known is None:
        return "a call without a known signature"
    try:
        known.bind(*args, **named)
    except TypeError as error:
        return str(error)
    return None


def refused_method(kind, name, args, named):
    """The same for a method of a container."""
    for base in kind.__mro__:
        if f"{base.__name__}.{name}" in TABLE:
            return refused(f"{base.__name__}.{name}", None, args, named)
    return refused(f"{kind.__name__}.{name}", getattr(kind, name, None), [None, *args], named)


# Number of members between the brackets of a name in typing.
MEMBERS = {
    1: """List Set FrozenSet Type Iterable Iterator Sequence MutableSequence AbstractSet MutableSet
    Collection Container Reversible Awaitable AsyncIterable AsyncIterator Deque Counter Optional
    ClassVar Final KeysView ValuesView ContextManager AsyncContextManager Required NotRequired
    ReadOnly TypeGuard TypeIs Pattern Match Unpack IO SupportsAbs SupportsRound""",
    2: """Dict Mapping MutableMapping DefaultDict OrderedDict ChainMap ItemsView AsyncGenerator
    Callable""",
    3: "Generator Coroutine",
}
COUNT = {name: count for count, names in MEMBERS.items() for name in names.split()}
FREE = {"Literal", "Annotated", "Union", "Tuple", "Concatenate", "Generic", "Protocol"}


def wrong_members(name, members):
    """Whether `typing.Name[members]` can fail."""
    if name not in FREE and COUNT.get(name) != len(members):
        return True
    if name in ("Annotated", "Concatenate") and len(members) < 2:
        return True
    if name in ("Union", "Literal", "Generic", "Protocol") and not members:
        return True
    if name == "Callable" and (isinstance(members[0], PLAIN) or members[0] is None):
        return True
    if name == "Literal":
        return False
    return any(wrong_type(v) for v in members[: 1 if name == "Annotated" else None])


def wrong_type(value):
    if isinstance(value, str):
        try:
            compile(value, "<type>", "eval", ast.PyCF_ONLY_AST)
        except (SyntaxError, ValueError):
            return True
        return False
    return isinstance(value, PLAIN) or isinstance(value, tuple)

"""Standard modules and names of every release since 3.8, on every platform and in every build.

A guarded import that asks for anything else may fail, so both outcomes are followed.
"""

import sys

RUNNING = sys.version_info[:2]
STEADY = frozenset(
    """abc argparse array ast asyncio atexit base64 binascii bisect builtins calendar cmath cmd
    code codecs collections collections.abc colorsys concurrent concurrent.futures configparser
    contextlib contextvars copy copyreg csv dataclasses datetime decimal difflib dis doctest
    email email.header email.message email.mime.multipart email.mime.text email.utils encodings
    enum errno faulthandler filecmp fileinput fnmatch fractions ftplib functools gc getopt
    getpass gettext glob hashlib heapq hmac html html.entities html.parser http http.client
    http.cookiejar http.cookies http.server importlib importlib.abc importlib.machinery
    importlib.metadata importlib.util inspect io ipaddress itertools json json.decoder
    json.encoder keyword linecache locale logging logging.config logging.handlers marshal math
    mimetypes numbers operator optparse os os.path pathlib pdb pickle pkgutil platform pprint
    profile queue random re reprlib runpy sched secrets select selectors shelve shlex shutil
    signal site smtplib socket socketserver stat statistics string struct subprocess symtable
    sys sysconfig tarfile tempfile textwrap threading time timeit token tokenize trace
    traceback tracemalloc types typing unicodedata unittest unittest.mock urllib urllib.error
    urllib.parse urllib.request uuid venv warnings wave weakref webbrowser xml xml.dom
    xml.dom.minidom xml.etree xml.etree.ElementTree xml.sax xmlrpc xmlrpc.client zipapp zipfile
    zipimport""".split()
) | frozenset(
    f"{module}.{name}"
    for module, names in {
        "abc": "ABC ABCMeta abstractmethod",
        "asyncio": """CancelledError Event Future Lock Queue Semaphore Task TimeoutError all_tasks
        create_task current_task ensure_future gather get_event_loop get_running_loop
        iscoroutinefunction new_event_loop run set_event_loop sleep wait wait_for""",
        "collections": """ChainMap Counter OrderedDict UserDict UserList UserString defaultdict
        deque namedtuple""",
        "collections.abc": """AsyncGenerator AsyncIterable AsyncIterator Awaitable Callable
        Collection Container Coroutine Generator Hashable ItemsView Iterable Iterator KeysView
        Mapping MappingView MutableMapping MutableSequence MutableSet Reversible Sequence Set
        Sized ValuesView""",
        "concurrent.futures": "Future ThreadPoolExecutor as_completed wait",
        "configparser": "ConfigParser NoOptionError NoSectionError RawConfigParser",
        "contextlib": """AbstractAsyncContextManager AbstractContextManager AsyncExitStack
        ContextDecorator ExitStack asynccontextmanager closing contextmanager nullcontext
        redirect_stderr redirect_stdout suppress""",
        "contextvars": "Context ContextVar Token copy_context",
        "copy": "copy deepcopy",
        "dataclasses": """InitVar asdict astuple dataclass field fields is_dataclass make_dataclass
        replace""",
        "datetime": "date datetime time timedelta timezone tzinfo",
        "enum": "Enum Flag IntEnum IntFlag auto unique",
        "functools": """cached_property cmp_to_key lru_cache partial partialmethod reduce
        singledispatch singledispatchmethod total_ordering update_wrapper wraps""",
        "html": "escape unescape",
        "html.entities": "codepoint2name html5 name2codepoint",
        "html.parser": "HTMLParser",
        "http": "HTTPStatus",
        "importlib": "import_module invalidate_caches reload",
        "importlib.metadata": """PackageNotFoundError distribution entry_points files metadata
        requires version""",
        "importlib.util": "find_spec module_from_spec spec_from_file_location",
        "inspect": """Parameter Signature cleandoc getdoc getmembers getmodule getsource isabstract
        isclass iscoroutinefunction isfunction isgenerator isgeneratorfunction ismethod
        signature unwrap""",
        "io": "BytesIO StringIO TextIOWrapper open",
        "itertools": """accumulate chain combinations compress count cycle dropwhile filterfalse
        groupby islice permutations product repeat starmap takewhile tee zip_longest""",
        "json": "JSONDecodeError JSONDecoder JSONEncoder dump dumps load loads",
        "logging": "Formatter Handler Logger LoggerAdapter NullHandler StreamHandler getLogger",
        "math": "ceil comb dist floor gcd inf isclose isqrt nan perm pi prod sqrt",
        "os": "PathLike environ fspath getcwd makedirs path scandir walk",
        "pathlib": "Path PurePath PurePosixPath PureWindowsPath",
        "queue": "Empty Full LifoQueue PriorityQueue Queue SimpleQueue",
        "shutil": "copy copyfile copytree move rmtree which",
        "subprocess": """CalledProcessError DEVNULL PIPE Popen STDOUT TimeoutExpired check_call
        check_output run""",
        "tempfile": "NamedTemporaryFile TemporaryDirectory gettempdir mkdtemp mkstemp",
        "threading": "Condition Event Lock RLock Semaphore Thread Timer current_thread local",
        "time": "monotonic perf_counter process_time sleep strftime time",
        "types": """CodeType CoroutineType FunctionType GeneratorType LambdaType MappingProxyType
        MethodType ModuleType SimpleNamespace TracebackType""",
        "typing": """AbstractSet Any AnyStr AsyncContextManager AsyncGenerator AsyncIterable
        AsyncIterator Awaitable BinaryIO Callable ChainMap ClassVar Collection Container
        ContextManager Coroutine Counter DefaultDict Deque Dict Final ForwardRef FrozenSet
        Generator Generic Hashable IO ItemsView Iterable Iterator KeysView List Literal Mapping
        MappingView Match MutableMapping MutableSequence MutableSet NamedTuple NewType NoReturn
        Optional OrderedDict Pattern Protocol Reversible Sequence Set Sized SupportsAbs
        SupportsBytes SupportsComplex SupportsFloat SupportsIndex SupportsInt SupportsRound
        TYPE_CHECKING Text TextIO Tuple Type TypeVar TypedDict Union ValuesView cast final
        get_args get_origin get_type_hints no_type_check overload runtime_checkable""",
        "unittest": """IsolatedAsyncioTestCase TestCase TestLoader TestSuite TextTestRunner main
        mock skip skipIf skipUnless""",
        "unittest.mock": """ANY AsyncMock DEFAULT MagicMock Mock NonCallableMagicMock
        NonCallableMock PropertyMock call create_autospec mock_open patch seal sentinel""",
        "urllib.error": "HTTPError URLError",
        "urllib.parse": """parse_qs parse_qsl quote quote_plus unquote unquote_plus urldefrag
        urlencode urljoin urlparse urlsplit urlunparse urlunsplit""",
        "urllib.request": "Request build_opener urlopen urlretrieve",
        "weakref": "WeakKeyDictionary WeakSet WeakValueDictionary finalize proxy ref",
    }.items()
    for name in names.split()
)

# What came to builtin classes and calls after Python 3.8, with its first release.
FIRST = {
    name: release
    for release, names in {
        (3, 9): """str.removeprefix str.removesuffix bytes.removeprefix bytes.removesuffix
        bytearray.removeprefix bytearray.removesuffix dict.__or__ dict.__ior__ dict.__ror__
        collections.OrderedDict.__or__ collections.OrderedDict.__ior__
        collections.defaultdict.__or__ collections.defaultdict.__ior__ list.__class_getitem__
        dict.__class_getitem__ tuple.__class_getitem__ set.__class_getitem__
        frozenset.__class_getitem__ pathlib.PurePath.with_stem pathlib.PurePath.is_relative_to
        types.GenericAlias""",
        (3, 10): """builtins.aiter builtins.anext builtins.EncodingWarning int.bit_count
        type.__or__ type.__ror__ types.NoneType types.EllipsisType types.NotImplementedType
        types.UnionType zip(strict=) dataclass(slots=) dataclass(kw_only=)
        dataclass(match_args=)""",
        (3, 11): """builtins.ExceptionGroup builtins.BaseExceptionGroup BaseException.add_note
        object.__getstate__ re.NOFLAG dataclass(weakref_slot=) fromisoformat(text)""",
        (3, 12): "int.is_integer",
        (3, 13): "builtins.PythonFinalizationError",
        (3, 14): "float.from_number complex.from_number",
    }.items()
    for name in names.split()
}
# Names that only Windows has.
WINDOWS = frozenset({"builtins.WindowsError", "OSError.winerror"})
RECENT = frozenset(name.rpartition(".")[2] for name in (*FIRST, *WINDOWS))

"""Names of the standard library that some release since 3.8 lacks.

The tables come from the public names of 3.9, 3.12, 3.13 and 3.14. A name that came or went between
3.9 and 3.12 stands under 3.10, the first release that can differ. What came with 3.9 follows its
documentation.
"""

NINE = """
ast: unparse
asyncio: PidfdChildWatcher to_thread
functools: cache
gc: is_finalized
importlib.resources: as_file files
math: lcm nextafter ulp
os: pidfd_open waitstatus_to_exitcode
random: randbytes
random.Random: randbytes
sys: platlibdir
tracemalloc: reset_peak
types: GenericAlias
typing: Annotated
xml.etree.ElementTree: indent
statistics.NormalDist: zscore
pathlib.Path: is_relative_to readlink with_stem
pathlib.PurePath: is_relative_to with_stem
str: removeprefix removesuffix
bytes: removeprefix removesuffix
bytearray: removeprefix removesuffix
dict: __class_getitem__ __ior__ __or__ __ror__
list: __class_getitem__
tuple: __class_getitem__
set: __class_getitem__
frozenset: __class_getitem__
type: __class_getitem__
collections.deque: __class_getitem__
collections.Counter: __class_getitem__
collections.OrderedDict: __class_getitem__ __ior__ __or__ __ror__
collections.defaultdict: __class_getitem__ __ior__ __or__ __ror__
collections.ChainMap: __class_getitem__ __ior__ __or__ __ror__
collections.UserDict: __ior__ __or__ __ror__
"""

ADDED_10 = """
BaseException: add_note
abc: update_abstractmethods
ast: Match MatchAs MatchClass MatchMapping MatchOr MatchSequence MatchSingleton MatchStar
  MatchValue ParamSpec TryStar TypeAlias TypeVar TypeVarTuple match_case pattern type_param
asyncio: Barrier BrokenBarrierError Runner Server TaskGroup Timeout
  create_eager_task_factory eager_task_factory timeout timeout_at
base64: b32hexdecode b32hexencode
builtins: BaseExceptionGroup EncodingWarning ExceptionGroup aiter anext
calendar: APRIL AUGUST DECEMBER Day FEBRUARY JANUARY JULY JUNE MARCH MAY Month NOVEMBER
  OCTOBER SEPTEMBER
codecs: unregister
collections.Counter: total
collections.abc: Buffer
contextlib: AsyncContextDecorator aclosing chdir
csv: QUOTE_NOTNULL QUOTE_STRINGS
ctypes: BigEndianUnion LittleEndianUnion SIZEOF_TIME_T c_time_t
dataclasses: KW_ONLY
datetime: UTC
enum: CONFORM CONTINUOUS EJECT EnumCheck EnumType FlagBoundary KEEP NAMED_FLAGS ReprEnum
  STRICT StrEnum UNIQUE bin global_enum global_enum_repr global_flag_repr global_str member
  nonmember pickle_by_enum_name pickle_by_global_name property show_flag_values verify
errno: EQFULL
fractions.Fraction: __int__ is_integer
gzip: READ_BUFFER_SIZE
hashlib: file_digest scrypt
http: HTTPMethod
importlib.metadata: DeprecatedNonAbstract DeprecatedTuple EntryPoints FreezableDefaultDict
  Lookup PackageMetadata Pair Sectioned SimplePath always_iterable method_cache
  packages_distributions pass_none unique_everseen
importlib.util: Loader
inspect: AGEN_CLOSED AGEN_CREATED AGEN_RUNNING AGEN_SUSPENDED BufferFlags get_annotations
  getasyncgenlocals getasyncgenstate getmembers_static iskeyword ismethodwrapper
  markcoroutinefunction
int: bit_count is_integer
io: text_encoding
itertools: batched pairwise
locale: getencoding localize
logging: getHandlerByName getHandlerNames getLevelNamesMapping logAsyncioTasks
logging.Logger: getChildren
math: cbrt exp2 sumprod
operator: call
os: O_EVTONLY O_FSYNC O_NOFOLLOW_ANY O_SYMLINK PRIO_DARWIN_BG PRIO_DARWIN_NONUI
  PRIO_DARWIN_PROCESS PRIO_DARWIN_THREAD login_tty
os.path: isjunction splitroot
pathlib.Path: hardlink_to is_junction walk with_segments
pathlib.PurePath: with_segments
platform: freedesktop_os_release
random: binomialvariate
random.Random: binomialvariate
re: NOFLAG
shelve: DEFAULT_PROTOCOL
socket: ETHERTYPE_ARP ETHERTYPE_IP ETHERTYPE_IPV6 ETHERTYPE_VLAN IP_ADD_SOURCE_MEMBERSHIP
  IP_BLOCK_SOURCE IP_DROP_SOURCE_MEMBERSHIP IP_PKTINFO IP_RECVTOS IP_UNBLOCK_SOURCE
  TCP_CONNECTION_INFO TCP_KEEPALIVE
socketserver: ForkingUnixDatagramServer ForkingUnixStreamServer
sqlite3: Blob LEGACY_TRANSACTION_CONTROL SQLITE_ABORT SQLITE_ABORT_ROLLBACK SQLITE_AUTH
  SQLITE_AUTH_USER SQLITE_BUSY SQLITE_BUSY_RECOVERY SQLITE_BUSY_SNAPSHOT SQLITE_BUSY_TIMEOUT
  SQLITE_CANTOPEN SQLITE_CANTOPEN_CONVPATH SQLITE_CANTOPEN_DIRTYWAL SQLITE_CANTOPEN_FULLPATH
  SQLITE_CANTOPEN_ISDIR SQLITE_CANTOPEN_NOTEMPDIR SQLITE_CANTOPEN_SYMLINK SQLITE_CONSTRAINT
  SQLITE_CONSTRAINT_CHECK SQLITE_CONSTRAINT_COMMITHOOK SQLITE_CONSTRAINT_FOREIGNKEY
  SQLITE_CONSTRAINT_FUNCTION SQLITE_CONSTRAINT_NOTNULL SQLITE_CONSTRAINT_PINNED
  SQLITE_CONSTRAINT_PRIMARYKEY SQLITE_CONSTRAINT_ROWID SQLITE_CONSTRAINT_TRIGGER
  SQLITE_CONSTRAINT_UNIQUE SQLITE_CONSTRAINT_VTAB SQLITE_CORRUPT SQLITE_CORRUPT_INDEX
  SQLITE_CORRUPT_SEQUENCE SQLITE_CORRUPT_VTAB SQLITE_DBCONFIG_DEFENSIVE
  SQLITE_DBCONFIG_DQS_DDL SQLITE_DBCONFIG_DQS_DML SQLITE_DBCONFIG_ENABLE_FKEY
  SQLITE_DBCONFIG_ENABLE_FTS3_TOKENIZER SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION
  SQLITE_DBCONFIG_ENABLE_QPSG SQLITE_DBCONFIG_ENABLE_TRIGGER SQLITE_DBCONFIG_ENABLE_VIEW
  SQLITE_DBCONFIG_LEGACY_ALTER_TABLE SQLITE_DBCONFIG_LEGACY_FILE_FORMAT
  SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE SQLITE_DBCONFIG_RESET_DATABASE
  SQLITE_DBCONFIG_TRIGGER_EQP SQLITE_DBCONFIG_TRUSTED_SCHEMA SQLITE_DBCONFIG_WRITABLE_SCHEMA
  SQLITE_EMPTY SQLITE_ERROR SQLITE_ERROR_MISSING_COLLSEQ SQLITE_ERROR_RETRY
  SQLITE_ERROR_SNAPSHOT SQLITE_FORMAT SQLITE_FULL SQLITE_INTERNAL SQLITE_INTERRUPT
  SQLITE_IOERR SQLITE_IOERR_ACCESS SQLITE_IOERR_AUTH SQLITE_IOERR_BEGIN_ATOMIC
  SQLITE_IOERR_BLOCKED SQLITE_IOERR_CHECKRESERVEDLOCK SQLITE_IOERR_CLOSE
  SQLITE_IOERR_COMMIT_ATOMIC SQLITE_IOERR_CONVPATH SQLITE_IOERR_CORRUPTFS SQLITE_IOERR_DATA
  SQLITE_IOERR_DELETE SQLITE_IOERR_DELETE_NOENT SQLITE_IOERR_DIR_CLOSE
  SQLITE_IOERR_DIR_FSYNC SQLITE_IOERR_FSTAT SQLITE_IOERR_FSYNC SQLITE_IOERR_GETTEMPPATH
  SQLITE_IOERR_LOCK SQLITE_IOERR_MMAP SQLITE_IOERR_NOMEM SQLITE_IOERR_RDLOCK
  SQLITE_IOERR_READ SQLITE_IOERR_ROLLBACK_ATOMIC SQLITE_IOERR_SEEK SQLITE_IOERR_SHMLOCK
  SQLITE_IOERR_SHMMAP SQLITE_IOERR_SHMOPEN SQLITE_IOERR_SHMSIZE SQLITE_IOERR_SHORT_READ
  SQLITE_IOERR_TRUNCATE SQLITE_IOERR_UNLOCK SQLITE_IOERR_VNODE SQLITE_IOERR_WRITE
  SQLITE_LIMIT_ATTACHED SQLITE_LIMIT_COLUMN SQLITE_LIMIT_COMPOUND_SELECT
  SQLITE_LIMIT_EXPR_DEPTH SQLITE_LIMIT_FUNCTION_ARG SQLITE_LIMIT_LENGTH
  SQLITE_LIMIT_LIKE_PATTERN_LENGTH SQLITE_LIMIT_SQL_LENGTH SQLITE_LIMIT_TRIGGER_DEPTH
  SQLITE_LIMIT_VARIABLE_NUMBER SQLITE_LIMIT_VDBE_OP SQLITE_LIMIT_WORKER_THREADS
  SQLITE_LOCKED SQLITE_LOCKED_SHAREDCACHE SQLITE_LOCKED_VTAB SQLITE_MISMATCH SQLITE_MISUSE
  SQLITE_NOLFS SQLITE_NOMEM SQLITE_NOTADB SQLITE_NOTFOUND SQLITE_NOTICE
  SQLITE_NOTICE_RECOVER_ROLLBACK SQLITE_NOTICE_RECOVER_WAL SQLITE_OK_LOAD_PERMANENTLY
  SQLITE_OK_SYMLINK SQLITE_PERM SQLITE_PROTOCOL SQLITE_RANGE SQLITE_READONLY
  SQLITE_READONLY_CANTINIT SQLITE_READONLY_CANTLOCK SQLITE_READONLY_DBMOVED
  SQLITE_READONLY_DIRECTORY SQLITE_READONLY_RECOVERY SQLITE_READONLY_ROLLBACK SQLITE_ROW
  SQLITE_SCHEMA SQLITE_TOOBIG SQLITE_WARNING SQLITE_WARNING_AUTOINDEX
ssl: OP_ENABLE_KTLS OP_ENABLE_MIDDLEBOX_COMPAT OP_IGNORE_UNEXPECTED_EOF
  OP_LEGACY_SERVER_CONNECT OP_NO_RENEGOTIATION Purpose VERIFY_ALLOW_PROXY_CERTS
  VERIFY_X509_PARTIAL_CHAIN
statistics: LinearRegression correlation covariance linear_regression
sys: activate_stack_trampoline deactivate_stack_trampoline exception get_int_max_str_digits
  getunicodeinternedsize is_stack_trampoline_active orig_argv set_int_max_str_digits
  stdlib_module_names
sysconfig: expand_makefile_vars get_default_scheme get_preferred_scheme
tarfile: AbsoluteLinkError AbsolutePathError FilterError LinkOutsideDestinationError
  OutsideDestinationError SpecialFileError data_filter fully_trusted_filter tar_filter
threading: getprofile gettrace setprofile_all_threads settrace_all_threads
type: __or__ __ror__
types: EllipsisType NoneType NotImplementedType UnionType get_original_bases
typing: Concatenate LiteralString Never NotRequired ParamSpec ParamSpecArgs ParamSpecKwargs
  Required Self TypeAlias TypeAliasType TypeGuard TypeVarTuple Unpack assert_never
  assert_type clear_overloads dataclass_transform get_overloads is_typeddict override
  reveal_type
unittest: doModuleCleanups enterModuleContext
unittest.mock: InvalidSpecError open_spec
uuid: main
"""

ADDED_13 = """
ast: PyCF_OPTIMIZED_AST
asyncio: EventLoop QueueShutDown
base64: z85decode z85encode
builtins: PythonFinalizationError
concurrent.futures: InvalidStateError
configparser: MultilineContinuationError UNNAMED_SECTION
copy: replace
enum: EnumDict
errno: ENOTCAPABLE
glob: translate
html.parser: html5_entities
http.client: CONTENT_TOO_LARGE RANGE_NOT_SATISFIABLE UNPROCESSABLE_CONTENT URI_TOO_LONG
inspect.Signature: format
math: fma
mimetypes: guess_file_type
os: grantpt posix_openpt ptsname unlockpt waitid waitid_result
os.path: ALLOW_MISSING isdevdrive
pathlib: UnsupportedOperation
pathlib.Path: from_uri full_match parser
pathlib.PurePath: full_match parser
platform: AndroidVer IOSVersionInfo android_ver ios_ver
queue: ShutDown
random: main
re: PatternError
site: gethistoryfile register_readline
socket: SO_BINDTODEVICE
ssl: HAS_PSK
stat: SF_DATALESS SF_FIRMLINK SF_RESTRICTED SF_SETTABLE SF_SUPPORTED SF_SYNTHETIC
  UF_DATAVAULT UF_SETTABLE UF_TRACKED
statistics: kde kde_random pi
tarfile: LinkFallbackError
time: CLOCK_MONOTONIC_RAW_APPROX CLOCK_UPTIME_RAW_APPROX
traceback: BUILTIN_EXCEPTION_LIMIT
typing: NoDefault ReadOnly TypeIs get_protocol_members is_protocol
unittest.mock: ThreadingMixin ThreadingMock
warnings: deprecated
"""

ADDED_14 = """
ast: Interpolation TemplateStr compare
asyncio: FrameCallGraphEntry FutureCallGraph capture_call_graph format_call_graph
  future_add_to_awaited_by future_discard_from_awaited_by print_call_graph
bytearray: resize
collections: heapq
complex: from_number
concurrent.futures: InterpreterPoolExecutor
configparser: InvalidWriteError UnnamedSectionDisabledError
ctypes: CField c_double_complex c_float_complex c_longdouble_complex memoryview_at
datetime.date: strptime
datetime.time: strptime
decimal: IEEEContext IEEE_CONTEXT_MAX_BITS
decimal.Decimal: from_number
float: from_number
fnmatch: filterfalse
fractions.Fraction: from_number
functools: Placeholder
heapq: heapify_max heappop_max heappush_max heappushpop_max heapreplace_max
http.server: HTTPSServer ThreadingHTTPSServer
importlib.util: cache_from_source decode_source module_from_spec source_from_cache
  spec_from_file_location spec_from_loader
inspect: CO_HAS_DOCSTRING CO_METHOD ispackage
io: Reader Writer
memoryview: __class_getitem__ count index
operator: is_none is_not_none
os: readinto reload_environ
pathlib: DirEntryInfo E2BIG EACCES EADDRINUSE EADDRNOTAVAIL EAFNOSUPPORT EAGAIN EALREADY
  EAUTH EBADARCH EBADEXEC EBADMACHO EBADMSG EBADRPC EBUSY ECANCELED ECHILD ECONNABORTED
  ECONNREFUSED ECONNRESET EDEADLK EDESTADDRREQ EDEVERR EDOM EDQUOT EEXIST EFAULT EFBIG
  EFTYPE EHOSTDOWN EHOSTUNREACH EIDRM EILSEQ EINPROGRESS EINTR EIO EISCONN EISDIR EMFILE
  EMLINK EMSGSIZE EMULTIHOP ENAMETOOLONG ENEEDAUTH ENETDOWN ENETRESET ENETUNREACH ENFILE
  ENOATTR ENOBUFS ENODATA ENODEV ENOEXEC ENOLCK ENOLINK ENOMEM ENOMSG ENOPOLICY ENOPROTOOPT
  ENOSPC ENOSR ENOSTR ENOSYS ENOTBLK ENOTCAPABLE ENOTCONN ENOTEMPTY ENOTRECOVERABLE ENOTSOCK
  ENOTSUP ENOTTY ENXIO EOPNOTSUPP EOVERFLOW EOWNERDEAD EPERM EPFNOSUPPORT EPIPE EPROCLIM
  EPROCUNAVAIL EPROGMISMATCH EPROGUNAVAIL EPROTO EPROTONOSUPPORT EPROTOTYPE EPWROFF EQFULL
  ERANGE EREMOTE EROFS ERPCMISMATCH ESHLIBVERS ESHUTDOWN ESOCKTNOSUPPORT ESPIPE ESRCH ESTALE
  ETIME ETIMEDOUT ETOOMANYREFS ETXTBSY EUSERS EWOULDBLOCK EXDEV PathInfo copy_info copyfile2
  copyfileobj ensure_different_files ensure_distinct_paths errorcode magic_open
pathlib.Path: copy copy_into info move move_into
platform: invalidate_caches
socket: IP_RECVTTL
ssl: HAS_PHA
sys: is_remote_debug_enabled remote_exec
types: CapsuleType
typing: evaluate_forward_ref
uuid: MAX NIL uuid6 uuid7 uuid8
zipfile: ZIP_ZSTANDARD ZSTANDARD_VERSION
"""

REMOVED_10 = """
ast: Bytes Ellipsis NameConstant Num Str
asyncio: coroutine
base64: test
binascii: a2b_hqx b2a_hqx rlecode_hqx rledecode_hqx
calendar: February January
complex: __float__ __int__
configparser: SafeConfigParser
gettext: bind_textdomain_codeset ldgettext ldngettext lgettext lngettext
glob: magic_check magic_check_bytes
html.parser: attrfind_tolerant charref commentclose endendtag endtagfind entityref
  incomplete interesting_normal locatestarttagend_tolerant piclose starttagopen
  tagfind_tolerant
importlib: find_loader
importlib.util: module_for_loader set_loader set_package
inspect: ArgSpec formatargspec getargspec k mod_dict v
inspect.Signature: from_builtin from_function
io: OpenWrapper
json.decoder: STRINGCHUNK WHITESPACE
json.encoder: ESCAPE ESCAPE_ASCII HAS_UTF8 i
locale: format k v
logging.config: IDENTIFIER
os: O_EXEC O_SEARCH
pathlib: EINVAL nt supports_symlinks
pathlib.Path: __class_getitem__ link_to
pathlib.PurePath: __class_getitem__
pickle: PyStringMap
pkgutil: ImpImporter ImpLoader
smtplib: OLDSTYLE_AUTH
socket: TCP_INFO
sqlite3: enable_shared_cache version version_info
ssl: RAND_pseudo_bytes match_hostname wrap_socket
sys: stderr stdin stdout
sysconfig: pardir
unicodedata: ucnhash_CAPI
unittest: load_tests
urllib.parse: MAX_CACHE_SIZE Quoter
zipfile: FastLookup
"""

REMOVED_13 = """
configparser: LegacyInterpolation
importlib.metadata: DeprecatedTuple
locale: resetlocale
logging.handlers: ST_DEV ST_INO ST_MTIME
pathlib: EBADF ELOOP ENOENT ENOTDIR
re: T TEMPLATE template
typing: AsyncContextManager ContextManager Pattern io re
unittest: findTestCases getTestCaseNames makeSuite
"""

REMOVED_14 = """
asyncio: AbstractChildWatcher AbstractEventLoopPolicy DefaultEventLoopPolicy
  FastChildWatcher MultiLoopChildWatcher PidfdChildWatcher SafeChildWatcher
  ThreadedChildWatcher get_child_watcher set_child_watcher
pkgutil: find_loader get_loader
shutil: ExecError
typing: ForwardRef
urllib.request: FancyURLopener MAXFTPCACHE URLopener ftpcache
warnings: WarningMessage
"""


def table(*texts):
    """The dotted names of these texts with their release."""
    found = {}
    for minor, text in texts:
        for line in text.replace("\n  ", " ").strip().splitlines():
            owner, _, names = line.partition(": ")
            found.update(dict.fromkeys((f"{owner}.{n}" for n in names.split()), minor))
    return found


ADDED = table((9, NINE), (10, ADDED_10), (13, ADDED_13), (14, ADDED_14))
REMOVED = table((10, REMOVED_10), (13, REMOVED_13), (14, REMOVED_14))
MEMBERS = frozenset(d.rpartition(".")[2] for d in ADDED | REMOVED)

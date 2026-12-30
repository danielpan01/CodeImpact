"""Names of the standard library that a release from 3.8 on or a platform does not have.

Taken from the version and platform conditions of the typeshed stub files, with the additions
of release 3.9 and the modules that depend on the build."""

# fmt: off
import sys

MODULES = set("""
_winapi aifc annotationlib asynchat asyncio.graph asyncio.mixins asyncio.taskgroups
asyncio.threads asyncio.timeouts asyncio.tools asyncio.unix_events asyncio.windows_events
asyncio.windows_utils asyncore audioop binhex bz2 cgi cgitb chunk compression compression.bz2
compression.gzip compression.lzma compression.zlib compression.zstd concurrent.futures.interpreter
concurrent.interpreters crypt ctypes ctypes.util ctypes.wintypes curses curses.ascii
curses.has_key curses.panel curses.textpad dbm dbm.gnu dbm.ndbm dbm.sqlite3 distutils
encodings.mbcs encodings.oem ensurepip fcntl formatter graphlib grp idlelib imghdr imp
importlib.metadata.diagnose importlib.readers importlib.resources importlib.resources.abc
importlib.resources.readers importlib.resources.simple importlib.simple lib2to3 lzma mailcap
msilib msvcrt multiprocessing.popen_fork multiprocessing.popen_forkserver
multiprocessing.popen_spawn_posix multiprocessing.popen_spawn_win32 multiprocessing.shared_memory
nis nntplib nt ossaudiodev parser pathlib.types pipes posix posixshmem pty pwd
pydoc_data.module_docs readline resource smtpd sndhdr spwd sqlite3 ssl string.templatelib sunau
symbol syslog telnetlib termios tkinter tkinter.tix tomllib tty turtle turtledemo uu winreg
winsound wsgiref.types xdrlib zlib zoneinfo
""".split())
NAMES = {
    "abc": "update_abstractmethods",
    "argparse": "ArgumentParser.color ArgumentParser.suggest_on_error",
    "ast": """
AsyncFunctionDef.type_params Bytes ClassDef.type_params Constant.n Constant.s Ellipsis
FunctionDef.type_params Interpolation Match MatchAs MatchClass MatchMapping MatchOr MatchSequence
MatchSingleton MatchStar MatchValue NameConstant NodeVisitor.visit_Bytes
NodeVisitor.visit_Ellipsis NodeVisitor.visit_Match NodeVisitor.visit_MatchAs
NodeVisitor.visit_MatchClass NodeVisitor.visit_MatchMapping NodeVisitor.visit_MatchOr
NodeVisitor.visit_MatchSequence NodeVisitor.visit_MatchSingleton NodeVisitor.visit_MatchStar
NodeVisitor.visit_MatchValue NodeVisitor.visit_NameConstant NodeVisitor.visit_Num
NodeVisitor.visit_ParamSpec NodeVisitor.visit_Str NodeVisitor.visit_TryStar
NodeVisitor.visit_TypeAlias NodeVisitor.visit_TypeVar NodeVisitor.visit_TypeVarTuple
NodeVisitor.visit_match_case Num ParamSpec PyCF_OPTIMIZED_AST Str TemplateStr TryStar TypeAlias
TypeVar TypeVarTuple alias.col_offset alias.end_col_offset alias.end_lineno alias.lineno compare
get_source_segment match_case pattern type_param unparse
""",
    "asyncio": """
AbstractChildWatcher AbstractEventLoop.connect_accepted_socket AbstractEventLoop.sock_recvfrom
AbstractEventLoop.sock_recvfrom_into AbstractEventLoop.sock_sendto AbstractEventLoopPolicy
AbstractServer.abort_clients AbstractServer.close_clients Barrier BaseChildWatcher
BaseDefaultEventLoopPolicy BaseEventLoop.sock_recvfrom BaseEventLoop.sock_recvfrom_into
BaseEventLoop.sock_sendto BrokenBarrierError CONNECT_PIPE_INIT_DELAY CONNECT_PIPE_MAX_DELAY
DefaultEventLoopPolicy ERROR_CONNECTION_ABORTED ERROR_CONNECTION_REFUSED EventLoop
FastChildWatcher FrameCallGraphEntry FutureCallGraph Handle.get_context INFINITE IocpProactor
MultiLoopChildWatcher NULL PidfdChildWatcher PipeServer ProactorEventLoop Queue.shutdown
QueueShutDown Runner SafeChildWatcher Server.abort_clients Server.close_clients
StreamWriter.start_tls Task.cancelling Task.get_context Task.uncancel TaskGroup
ThreadedChildWatcher Timeout WindowsProactorEventLoopPolicy WindowsSelectorEventLoopPolicy
capture_call_graph coroutine create_eager_task_factory eager_task_factory format_call_graph
get_child_watcher open_unix_connection print_call_graph set_child_watcher start_unix_server
timeout timeout_at to_thread
""",
    "asyncio.base_events": """
BaseEventLoop.sock_recvfrom BaseEventLoop.sock_recvfrom_into BaseEventLoop.sock_sendto
Server.abort_clients Server.close_clients
""",
    "asyncio.constants": """
FLOW_CONTROL_HIGH_WATER_SSL_READ FLOW_CONTROL_HIGH_WATER_SSL_WRITE SSL_SHUTDOWN_TIMEOUT
THREAD_JOIN_TIMEOUT
""",
    "asyncio.coroutines": "coroutine",
    "asyncio.events": """
AbstractEventLoop.connect_accepted_socket AbstractEventLoop.sock_recvfrom
AbstractEventLoop.sock_recvfrom_into AbstractEventLoop.sock_sendto AbstractEventLoopPolicy
AbstractServer.abort_clients AbstractServer.close_clients BaseDefaultEventLoopPolicy
Handle.get_context _AbstractEventLoopPolicy.get_child_watcher
_AbstractEventLoopPolicy.set_child_watcher get_child_watcher set_child_watcher
""",
    "asyncio.exceptions": "BrokenBarrierError",
    "asyncio.locks": "Barrier",
    "asyncio.queues": "Queue.shutdown QueueShutDown",
    "asyncio.runners": "Runner",
    "asyncio.sslproto": """
AppProtocolState SSLAgainErrors SSLProtocol.get_buffer SSLProtocol.max_size SSLProtocolState
_SSLProtocolTransport.get_read_buffer_limits _SSLProtocolTransport.get_read_buffer_size
_SSLProtocolTransport.get_write_buffer_limits _SSLProtocolTransport.set_read_buffer_limits
add_flowcontrol_defaults
""",
    "asyncio.streams": "StreamWriter.start_tls open_unix_connection start_unix_server",
    "asyncio.tasks": """
Task.cancelling Task.get_context Task.uncancel create_eager_task_factory eager_task_factory
""",
    "asyncio.trsock": """
TransportSocket.accept TransportSocket.bind TransportSocket.close TransportSocket.connect
TransportSocket.connect_ex TransportSocket.detach TransportSocket.ioctl TransportSocket.listen
TransportSocket.makefile TransportSocket.recv TransportSocket.recv_into TransportSocket.recvfrom
TransportSocket.recvfrom_into TransportSocket.recvmsg TransportSocket.recvmsg_into
TransportSocket.send TransportSocket.sendall TransportSocket.sendfile TransportSocket.sendmsg
TransportSocket.sendmsg_afalg TransportSocket.sendto TransportSocket.set_inheritable
TransportSocket.share
""",
    "base64": "b32hexdecode b32hexencode z85decode z85encode",
    "bdb": """
Bdb.backend Bdb.disable_current_event Bdb.dispatch_opcode Bdb.restart_events Bdb.set_enterframe
Bdb.set_stepinstr Bdb.start_trace Bdb.stop_trace Bdb.user_opcode Breakpoint.clearBreakpoints
""",
    "binascii": "a2b_hqx b2a_hqx rlecode_hqx rledecode_hqx",
    "bisect": "key",
    "builtins": """
AttributeError.name AttributeError.obj BaseException.add_note BaseExceptionGroup EncodingWarning
ExceptionGroup ImportError.name_from NameError.name OSError.winerror PythonFinalizationError
SyntaxError.end_lineno SyntaxError.end_offset WindowsError aiter anext bytearray.removeprefix
bytearray.removesuffix bytearray.resize bytes.removeprefix bytes.removesuffix complex.from_number
float.from_number int.bit_count int.is_integer str.removeprefix str.removesuffix
""",
    "calendar": """
APRIL AUGUST DECEMBER Day FEBRUARY JANUARY JULY JUNE MARCH MAY Month NOVEMBER OCTOBER SEPTEMBER
""",
    "codecs": """
code_page_decode code_page_encode mbcs_decode mbcs_encode oem_decode oem_encode unregister
""",
    "collections": """
AsyncGenerator AsyncIterable AsyncIterator Awaitable ByteString Callable Collection Container
Coroutine Counter.total Generator Hashable ItemsView Iterable Iterator KeysView Mapping
MappingView MutableMapping MutableSequence MutableSet Reversible Sequence Sized UserDict.get
UserString.removeprefix UserString.removesuffix ValuesView dict_items dict_keys dict_values
""",
    "collections.abc": """
Buffer dict_items.isdisjoint dict_items.mapping dict_keys.isdisjoint dict_keys.mapping
dict_values.mapping
""",
    "concurrent.futures": """
InterpreterPoolExecutor ProcessPoolExecutor.kill_workers ProcessPoolExecutor.terminate_workers
ThreadPoolExecutor.BROKEN ThreadPoolExecutor.prepare_context
""",
    "concurrent.futures.process": """
ProcessPoolExecutor.kill_workers ProcessPoolExecutor.terminate_workers _ResultItem.exit_pid
_SafeQueue.shutdown_lock
""",
    "concurrent.futures.thread": """
ThreadPoolExecutor.BROKEN ThreadPoolExecutor.prepare_context WorkerContext _WorkItem.args
_WorkItem.fn _WorkItem.kwargs _WorkItem.task
""",
    "configparser": """
InvalidWriteError LegacyInterpolation MultilineContinuationError ParsingError.combine
ParsingError.filename RawConfigParser.readfp SafeConfigParser UNNAMED_SECTION
UnnamedSectionDisabledError
""",
    "contextlib": "AsyncContextDecorator aclosing chdir",
    "copy": "replace",
    "csv": "QUOTE_NOTNULL QUOTE_STRINGS",
    "ctypes": """
BigEndianUnion CField COMError CopyComPointer DllCanUnloadNow DllGetClassObject FormatError
GetLastError HRESULT LittleEndianUnion OleDLL WINFUNCTYPE WinDLL WinError c_double_complex
c_float_complex c_longdouble_complex c_time_t get_last_error memoryview_at oledll set_last_error
windll
""",
    "ctypes.util": "dllist find_msvcrt",
    "ctypes.wintypes": "HCONV HCONVLIST HCURSOR HDDEDATA HDROP HFILE HRESULT HSZ",
    "curses": """
BUTTON5_CLICKED BUTTON5_DOUBLE_CLICKED BUTTON5_PRESSED BUTTON5_RELEASED BUTTON5_TRIPLE_CLICKED
assume_default_colors has_extended_color_support
""",
    "dataclasses": "Field.doc Field.kw_only KW_ONLY",
    "datetime": "UTC date.strptime time.strptime",
    "decimal": "Decimal.from_number IEEEContext IEEE_CONTEXT_MAX_BITS",
    "dis": """
Bytecode.show_offsets Bytecode.show_positions Instruction.baseopcode Instruction.baseopname
Instruction.cache_offset Instruction.end_offset Instruction.is_jump_target Instruction.jump_target
Instruction.make Instruction.oparg Positions _Instruction.cache_info _Instruction.is_jump_target
_Instruction.label _Instruction.line_number _Instruction.positions _Instruction.start_offset
hasarg hasexc hasjump hasnargs
""",
    "doctest": """
DocTestRunner.skips TestResults.attempted TestResults.failed TestResults.skipped
""",
    "email.errors": "InvalidDateDefect",
    "email.headerregistry": "ReferencesHeader",
    "encodings": "win32_code_page_search_function",
    "enum": """
CONFORM CONTINUOUS EJECT EnumCheck EnumDict EnumType FlagBoundary KEEP NAMED_FLAGS ReprEnum STRICT
StrEnum UNIQUE _EnumDict.member_names _EnumDict.update bin global_enum global_enum_repr
global_flag_repr global_str member nonmember pickle_by_enum_name pickle_by_global_name property
show_flag_values verify
""",
    "errno": """
EADV EAUTH EBADARCH EBADE EBADEXEC EBADFD EBADMACHO EBADR EBADRPC EBADRQC EBADSLT EBFONT ECHRNG
ECOMM EDEADLOCK EDEVERR EDOTDOT EFTYPE EHWPOISON EISNAM EKEYEXPIRED EKEYREJECTED EKEYREVOKED
EL2HLT EL2NSYNC EL3HLT EL3RST ELIBACC ELIBBAD ELIBEXEC ELIBMAX ELIBSCN ELNRNG EMEDIUMTYPE
EMULTIHOP ENAVAIL ENEEDAUTH ENOANO ENOATTR ENOCSI ENOKEY ENOMEDIUM ENONET ENOPKG ENOPOLICY ENOTBLK
ENOTCAPABLE ENOTNAM ENOTUNIQ EPROCLIM EPROCUNAVAIL EPROGMISMATCH EPROGUNAVAIL EPWROFF EQFULL
EREMCHG EREMOTEIO ERESTART ERFKILL ERPCMISMATCH ESHLIBVERS ESRMNT ESTRPIPE EUCLEAN EUNATCH EXFULL
WSABASEERR WSAEACCES WSAEADDRINUSE WSAEADDRNOTAVAIL WSAEAFNOSUPPORT WSAEALREADY WSAEBADF
WSAECONNABORTED WSAECONNREFUSED WSAECONNRESET WSAEDESTADDRREQ WSAEDISCON WSAEDQUOT WSAEFAULT
WSAEHOSTDOWN WSAEHOSTUNREACH WSAEINPROGRESS WSAEINTR WSAEINVAL WSAEISCONN WSAELOOP WSAEMFILE
WSAEMSGSIZE WSAENAMETOOLONG WSAENETDOWN WSAENETRESET WSAENETUNREACH WSAENOBUFS WSAENOPROTOOPT
WSAENOTCONN WSAENOTEMPTY WSAENOTSOCK WSAEOPNOTSUPP WSAEPFNOSUPPORT WSAEPROCLIM WSAEPROTONOSUPPORT
WSAEPROTOTYPE WSAEREMOTE WSAESHUTDOWN WSAESOCKTNOSUPPORT WSAESTALE WSAETIMEDOUT WSAETOOMANYREFS
WSAEUSERS WSAEWOULDBLOCK WSANOTINITIALISED WSASYSNOTREADY WSAVERNOTSUPPORTED
""",
    "faulthandler": "dump_c_stack register unregister",
    "fnmatch": "filterfalse",
    "fractions": "Fraction.from_number Fraction.is_integer",
    "ftplib": "FTP_TLS.certfile FTP_TLS.keyfile FTP_TLS.ssl_version",
    "functools": "Placeholder cache",
    "gc": "is_finalized",
    "genericpath": "isdevdrive isjunction islink lexists",
    "gettext": """
NullTranslations.lgettext NullTranslations.lngettext NullTranslations.output_charset
NullTranslations.set_output_charset bind_textdomain_codeset ldgettext ldngettext lgettext
lngettext
""",
    "glob": "translate",
    "gzip": "GzipFile.filename GzipFile.readinto GzipFile.readinto1",
    "hashlib": "file_digest",
    "heapq": "heapify_max heappop_max heappush_max heappushpop_max heapreplace_max",
    "http": """
HTTPMethod HTTPStatus.CONTENT_TOO_LARGE HTTPStatus.EARLY_HINTS HTTPStatus.IM_A_TEAPOT
HTTPStatus.RANGE_NOT_SATISFIABLE HTTPStatus.TOO_EARLY HTTPStatus.UNPROCESSABLE_CONTENT
HTTPStatus.URI_TOO_LONG HTTPStatus.is_client_error HTTPStatus.is_informational
HTTPStatus.is_redirection HTTPStatus.is_server_error HTTPStatus.is_success
""",
    "http.client": """
CONTENT_TOO_LARGE HTTPConnection.get_proxy_response_headers HTTPSConnection.cert_file
HTTPSConnection.key_file RANGE_NOT_SATISFIABLE UNPROCESSABLE_CONTENT URI_TOO_LONG
""",
    "http.cookiejar": "MozillaCookieJar.header",
    "http.server": """
HTTPSServer SimpleHTTPRequestHandler.index_pages ThreadingHTTPSServer
""",
    "imaplib": "IMAP4.idle IMAP4_SSL.certfile IMAP4_SSL.keyfile Idler",
    "importlib": "find_loader",
    "importlib.abc": """
Finder Loader.module_repr MetaPathFinder.find_module PathEntryFinder.find_loader
PathEntryFinder.find_module ResourceReader Traversable TraversableResources
""",
    "importlib.machinery": """
AppleFrameworkLoader BuiltinImporter.find_module BuiltinImporter.module_repr
FrozenImporter.find_module FrozenImporter.module_repr NamespaceLoader PathFinder.find_module
WindowsRegistryFinder.find_module
""",
    "importlib.metadata": """
Deprecated DeprecatedList DeprecatedNonAbstract DeprecatedTuple Distribution.name
Distribution.origin EntryPoint.dist EntryPoint.group EntryPoint.matches EntryPoint.name
EntryPoint.value EntryPoints MetadataPathFinder.invalidate_caches PackageMetadata SelectableGroups
packages_distributions
""",
    "importlib.resources": "Anchor Resource ResourceReader abc as_file files",
    "importlib.util": "module_for_loader set_loader set_package",
    "inspect": """
AGEN_CLOSED AGEN_CREATED AGEN_RUNNING AGEN_SUSPENDED ArgSpec BufferFlags CO_HAS_DOCSTRING
CO_METHOD FrameInfo.code_context FrameInfo.filename FrameInfo.frame FrameInfo.function
FrameInfo.index FrameInfo.lineno FrameInfo.positions Signature.format Traceback.code_context
Traceback.filename Traceback.function Traceback.index Traceback.lineno Traceback.positions
formatargspec get_annotations getargspec getasyncgenlocals getasyncgenstate getmembers_static
ismethodwrapper ispackage markcoroutinefunction
""",
    "io": "Reader Writer text_encoding",
    "ipaddress": "IPv4Address.ipv6_mapped _IPAddressBase.version",
    "itertools": "batched pairwise",
    "locale": """
ABDAY_1 ABDAY_2 ABDAY_3 ABDAY_4 ABDAY_5 ABDAY_6 ABDAY_7 ABMON_1 ABMON_10 ABMON_11 ABMON_12 ABMON_2
ABMON_3 ABMON_4 ABMON_5 ABMON_6 ABMON_7 ABMON_8 ABMON_9 ALT_DIGITS AM_STR CODESET CRNCYSTR DAY_1
DAY_2 DAY_3 DAY_4 DAY_5 DAY_6 DAY_7 D_FMT D_T_FMT ERA ERA_D_FMT ERA_D_T_FMT ERA_T_FMT LC_MESSAGES
MON_1 MON_10 MON_11 MON_12 MON_2 MON_3 MON_4 MON_5 MON_6 MON_7 MON_8 MON_9 NOEXPR PM_STR RADIXCHAR
THOUSEP T_FMT T_FMT_AMPM YESEXPR bind_textdomain_codeset bindtextdomain dcgettext dgettext format
getencoding gettext localize nl_langinfo resetlocale textdomain
""",
    "logging": """
LogRecord.taskName Logger.getChildren LoggerAdapter.merge_extra getHandlerByName getHandlerNames
getLevelNamesMapping
""",
    "logging.handlers": """
QueueHandler.listener SysLogHandler.createSocket SysLogHandler.timeout
""",
    "mailbox": """
Maildir.add_flag Maildir.get_flags Maildir.get_info Maildir.remove_flag Maildir.set_flags
Maildir.set_info
""",
    "math": "cbrt comb dist exp2 fma isqrt lcm nextafter perm prod sumprod ulp",
    "mimetypes": "MimeTypes.guess_file_type guess_file_type",
    "mmap": """
MADV_DODUMP MADV_DOFORK MADV_DONTDUMP MADV_DONTFORK MADV_DONTNEED MADV_FREE MADV_FREE_REUSABLE
MADV_FREE_REUSE MADV_HUGEPAGE MADV_HWPOISON MADV_MERGEABLE MADV_NOHUGEPAGE MADV_NORMAL MADV_RANDOM
MADV_REMOVE MADV_SEQUENTIAL MADV_UNMERGEABLE MADV_WILLNEED MAP_32BIT MAP_ANON MAP_ANONYMOUS
MAP_DENYWRITE MAP_EXECUTABLE MAP_HASSEMAPHORE MAP_JIT MAP_NOCACHE MAP_NOEXTEND MAP_NORESERVE
MAP_POPULATE MAP_PRIVATE MAP_RESILIENT_CODESIGN MAP_RESILIENT_MEDIA MAP_SHARED MAP_STACK MAP_TPRO
MAP_TRANSLATED_ALLOW_EXECUTE MAP_UNIX03 PROT_EXEC PROT_READ PROT_WRITE mmap.madvise mmap.seekable
""",
    "modulefinder": """
EXTENDED_ARG IMPORT_NAME LOAD_CONST STORE_GLOBAL STORE_NAME STORE_OPS
""",
    "multiprocessing.connection": "PipeConnection",
    "multiprocessing.context": """
ForkContext ForkProcess ForkServerContext ForkServerProcess
""",
    "multiprocessing.dummy": "Condition.locked Queue.is_shutdown Queue.shutdown",
    "multiprocessing.heap": "Arena.fd Arena.name rebuild_arena reduce_arena",
    "multiprocessing.managers": """
BaseListProxy.clear BaseListProxy.copy DictProxy.copy DictProxy.get DictProxy.items DictProxy.keys
DictProxy.pop DictProxy.values SetProxy SyncManager.set
""",
    "multiprocessing.process": "BaseProcess.interrupt",
    "multiprocessing.reduction": """
ACKNOWLEDGE AbstractReducer.DupFd AbstractReducer.DupHandle AbstractReducer.duplicate
AbstractReducer.recvfds AbstractReducer.sendfds AbstractReducer.steal_handle DupFd DupHandle
duplicate recvfds sendfds steal_handle
""",
    "multiprocessing.resource_sharer": "DupFd DupSocket",
    "multiprocessing.synchronize": "SemLock.locked",
    "multiprocessing.util": "WARNING warn",
    "ntpath": "isdevdrive isjunction isreserved splitroot",
    "opcode": "hasarg hasexc hasjump hasnargs",
    "operator": "call is_none is_not_none",
    "os": """
CLD_CONTINUED CLD_DUMPED CLD_EXITED CLD_KILLED CLD_STOPPED CLD_TRAPPED CLONE_FILES CLONE_FS
CLONE_NEWCGROUP CLONE_NEWIPC CLONE_NEWNET CLONE_NEWNS CLONE_NEWPID CLONE_NEWTIME CLONE_NEWUSER
CLONE_NEWUTS CLONE_SIGHAND CLONE_SYSVSEM CLONE_THREAD CLONE_VM DirEntry.is_junction EFD_CLOEXEC
EFD_NONBLOCK EFD_SEMAPHORE EX_CANTCREAT EX_CONFIG EX_DATAERR EX_IOERR EX_NOHOST EX_NOINPUT
EX_NOPERM EX_NOUSER EX_OK EX_OSERR EX_OSFILE EX_PROTOCOL EX_SOFTWARE EX_TEMPFAIL EX_UNAVAILABLE
EX_USAGE EventFD F_LOCK F_TEST F_TLOCK F_ULOCK GRND_NONBLOCK GRND_RANDOM MFD_ALLOW_SEALING
MFD_CLOEXEC MFD_HUGETLB MFD_HUGE_16GB MFD_HUGE_16MB MFD_HUGE_1GB MFD_HUGE_1MB MFD_HUGE_256MB
MFD_HUGE_2GB MFD_HUGE_2MB MFD_HUGE_32MB MFD_HUGE_512KB MFD_HUGE_512MB MFD_HUGE_64KB MFD_HUGE_8MB
MFD_HUGE_MASK MFD_HUGE_SHIFT NGROUPS_MAX O_ACCMODE O_ASYNC O_BINARY O_CLOEXEC O_DIRECT O_DIRECTORY
O_DSYNC O_EVTONLY O_EXEC O_EXLOCK O_FSYNC O_LARGEFILE O_NDELAY O_NOATIME O_NOCTTY O_NOFOLLOW
O_NOFOLLOW_ANY O_NOINHERIT O_NONBLOCK O_PATH O_RANDOM O_RSYNC O_SEARCH O_SEQUENTIAL O_SHLOCK
O_SHORT_LIVED O_SYMLINK O_SYNC O_TEMPORARY O_TEXT O_TMPFILE PIDFD_NONBLOCK POSIX_FADV_DONTNEED
POSIX_FADV_NOREUSE POSIX_FADV_NORMAL POSIX_FADV_RANDOM POSIX_FADV_SEQUENTIAL POSIX_FADV_WILLNEED
POSIX_SPAWN_CLOSE POSIX_SPAWN_CLOSEFROM POSIX_SPAWN_DUP2 POSIX_SPAWN_OPEN PRIO_DARWIN_BG
PRIO_DARWIN_NONUI PRIO_DARWIN_PROCESS PRIO_DARWIN_THREAD PRIO_PGRP PRIO_PROCESS PRIO_USER P_ALL
P_DETACH P_OVERLAY P_PGID P_PID P_PIDFD RTLD_DEEPBIND RTLD_GLOBAL RTLD_LAZY RTLD_LOCAL
RTLD_NODELETE RTLD_NOLOAD RTLD_NOW RWF_APPEND RWF_DSYNC RWF_HIPRI RWF_NOWAIT RWF_SYNC SCHED_BATCH
SCHED_DEADLINE SCHED_FIFO SCHED_IDLE SCHED_NORMAL SCHED_OTHER SCHED_RESET_ON_FORK SCHED_RR
SEEK_DATA SEEK_HOLE SPLICE_F_MORE SPLICE_F_MOVE SPLICE_F_NONBLOCK ST_APPEND ST_MANDLOCK ST_NOATIME
ST_NODEV ST_NODIRATIME ST_NOEXEC ST_NOSUID ST_RDONLY ST_RELATIME ST_SYNCHRONOUS ST_WRITE
TFD_CLOEXEC TFD_NONBLOCK TFD_TIMER_ABSTIME TFD_TIMER_CANCEL_ON_SET WCONTINUED WCOREDUMP WEXITED
WEXITSTATUS WIFCONTINUED WIFEXITED WIFSIGNALED WIFSTOPPED WNOHANG WNOWAIT WSTOPPED WSTOPSIG
WTERMSIG WUNTRACED XATTR_CREATE XATTR_REPLACE XATTR_SIZE_MAX add_dll_directory chflags chown
chroot confstr confstr_names copy_file_range ctermid environb eventfd eventfd_read eventfd_write
fchdir fchmod fchown fdatasync fork forkpty fpathconf fstatvfs fwalk get_blocking
get_handle_inheritable getegid getenvb geteuid getgid getgrouplist getgroups getloadavg getpgid
getpgrp getpriority getrandom getresgid getresuid getsid getuid getxattr grantpt initgroups killpg
lchflags lchmod lchown listdrives listmounts listvolumes listxattr lockf login_tty major makedev
memfd_create minor mkfifo mknod nice openpty pathconf pathconf_names pidfd_open pipe2
posix_fadvise posix_fallocate posix_openpt posix_spawn posix_spawnp pread preadv process_cpu_count
ptsname pwrite pwritev readinto readv register_at_fork reload_environ removexattr
sched_get_priority_max sched_get_priority_min sched_getaffinity sched_getparam sched_getscheduler
sched_param sched_rr_get_interval sched_setaffinity sched_setparam sched_setscheduler sched_yield
sendfile set_blocking set_handle_inheritable setegid seteuid setgid setgroups setns setpgid
setpgrp setpriority setregid setresgid setresuid setreuid setsid setuid setxattr spawnlp spawnlpe
spawnvp spawnvpe splice startfile stat_result.st_birthtime stat_result.st_birthtime_ns
stat_result.st_blksize stat_result.st_blocks stat_result.st_file_attributes stat_result.st_flags
stat_result.st_gen stat_result.st_rdev stat_result.st_reparse_tag statvfs sync sysconf
sysconf_names tcgetpgrp tcsetpgrp timerfd_create timerfd_gettime timerfd_gettime_ns
timerfd_settime timerfd_settime_ns ttyname uname unlockpt unshare wait wait3 wait4 waitid
waitid_result waitstatus_to_exitcode writev
""",
    "os.path": "isdevdrive isjunction isreserved splitroot",
    "pathlib": """
Path.copy Path.copy_into Path.from_uri Path.hardlink_to Path.info Path.is_junction Path.link_to
Path.move Path.move_into Path.readlink Path.walk Path.with_stem PurePath.full_match
PurePath.is_relative_to PurePath.parser PurePath.with_segments PurePath.with_stem
UnsupportedOperation
""",
    "pdb": """
Pdb.MAX_CHAINED_EXCEPTION_DEPTH Pdb.colorize Pdb.complete_multiline_names Pdb.completedefault
Pdb.completenames Pdb.do_exceptions Pdb.execRcLines Pdb.mode Pdb.rlcompleter
Pdb.set_convenience_variable Pdb.set_trace Pdb.set_trace_async Pdb.user_opcode get_default_backend
getsourcelines set_default_backend set_trace_async
""",
    "pkgutil": "ImpImporter ImpLoader find_loader get_loader",
    "platform": """
AndroidVer IOSVersionInfo android_ver freedesktop_os_release invalidate_caches ios_ver
""",
    "poplib": "POP3_SSL.certfile POP3_SSL.keyfile",
    "posixpath": "isdevdrive isjunction splitroot",
    "pyclbr": "Function.is_async _Object.end_lineno",
    "pydoc": """
HTMLDoc.parentlink get_pager pipe_pager plain_pager tempfile_pager tty_pager
""",
    "pyexpat": """
XMLParserType.SetAllocTrackerActivationThreshold XMLParserType.SetAllocTrackerMaximumAmplification
""",
    "pyexpat.errors": """
XML_ERROR_AMPLIFICATION_LIMIT_BREACH XML_ERROR_INVALID_ARGUMENT XML_ERROR_NOT_STARTED
XML_ERROR_NO_BUFFER XML_ERROR_RESERVED_NAMESPACE_URI XML_ERROR_RESERVED_PREFIX_XML
XML_ERROR_RESERVED_PREFIX_XMLNS
""",
    "queue": "Queue.is_shutdown Queue.shutdown ShutDown",
    "random": "Random.binomialvariate Random.randbytes binomialvariate randbytes",
    "re": """
NOFLAG PatternError RegexFlag.NOFLAG RegexFlag.T RegexFlag.TEMPLATE T TEMPLATE template
""",
    "reprlib": "Repr.fillvalue Repr.indent",
    "sched": """
Event.action Event.argument Event.kwargs Event.priority Event.sequence Event.time
""",
    "select": "PIPE_BUF devpoll epoll kevent kqueue poll",
    "selectors": "DefaultSelector.fileno EpollSelector KqueueSelector PollSelector",
    "signal": """
CTRL_BREAK_EVENT CTRL_C_EVENT ITIMER_PROF ITIMER_REAL ITIMER_VIRTUAL ItimerError SIGALRM SIGBREAK
SIGBUS SIGCHLD SIGCLD SIGCONT SIGEMT SIGHUP SIGINFO SIGIO SIGIOT SIGKILL SIGPIPE SIGPOLL SIGPROF
SIGPWR SIGQUIT SIGRTMAX SIGRTMIN SIGSTKFLT SIGSTOP SIGSYS SIGTRAP SIGTSTP SIGTTIN SIGTTOU SIGURG
SIGUSR1 SIGUSR2 SIGVTALRM SIGWINCH SIGXCPU SIGXFSZ SIG_BLOCK SIG_SETMASK SIG_UNBLOCK Sigmasks
Signals.CTRL_BREAK_EVENT Signals.CTRL_C_EVENT Signals.SIGALRM Signals.SIGBREAK Signals.SIGBUS
Signals.SIGCHLD Signals.SIGCLD Signals.SIGCONT Signals.SIGEMT Signals.SIGHUP Signals.SIGINFO
Signals.SIGIO Signals.SIGIOT Signals.SIGKILL Signals.SIGPIPE Signals.SIGPOLL Signals.SIGPROF
Signals.SIGPWR Signals.SIGQUIT Signals.SIGRTMAX Signals.SIGRTMIN Signals.SIGSTKFLT Signals.SIGSTOP
Signals.SIGSYS Signals.SIGTRAP Signals.SIGTSTP Signals.SIGTTIN Signals.SIGTTOU Signals.SIGURG
Signals.SIGUSR1 Signals.SIGUSR2 Signals.SIGVTALRM Signals.SIGWINCH Signals.SIGXCPU Signals.SIGXFSZ
alarm getitimer pause pidfd_send_signal pthread_kill pthread_sigmask setitimer siginterrupt
sigpending sigtimedwait sigwait sigwaitinfo struct_siginfo
""",
    "site": "gethistoryfile register_readline",
    "smtplib": "SMTP_SSL.certfile SMTP_SSL.keyfile",
    "socket": """
AF_ALG AF_ASH AF_ATMPVC AF_ATMSVC AF_AX25 AF_BLUETOOTH AF_BRIDGE AF_CAN AF_ECONET AF_HYPERV
AF_IRDA AF_KEY AF_LINK AF_LLC AF_NETBEUI AF_NETLINK AF_NETROM AF_PACKET AF_PPPOX AF_QIPCRTR AF_RDS
AF_ROSE AF_ROUTE AF_SECURITY AF_SYSTEM AF_TIPC AF_UNIX AF_VSOCK AF_WANPIPE AF_X25 AI_DEFAULT
AI_MASK AI_V4MAPPED_CFG ALG_OP_DECRYPT ALG_OP_ENCRYPT ALG_OP_SIGN ALG_OP_VERIFY
ALG_SET_AEAD_ASSOCLEN ALG_SET_AEAD_AUTHSIZE ALG_SET_IV ALG_SET_KEY ALG_SET_OP ALG_SET_PUBKEY
AddressFamily.AF_ALG AddressFamily.AF_ASH AddressFamily.AF_ATMPVC AddressFamily.AF_ATMSVC
AddressFamily.AF_AX25 AddressFamily.AF_BLUETOOTH AddressFamily.AF_BRIDGE AddressFamily.AF_CAN
AddressFamily.AF_ECONET AddressFamily.AF_HYPERV AddressFamily.AF_IRDA AddressFamily.AF_KEY
AddressFamily.AF_LINK AddressFamily.AF_LLC AddressFamily.AF_NETBEUI AddressFamily.AF_NETLINK
AddressFamily.AF_NETROM AddressFamily.AF_PACKET AddressFamily.AF_PPPOX AddressFamily.AF_QIPCRTR
AddressFamily.AF_RDS AddressFamily.AF_ROSE AddressFamily.AF_ROUTE AddressFamily.AF_SECURITY
AddressFamily.AF_SYSTEM AddressFamily.AF_TIPC AddressFamily.AF_UNIX AddressFamily.AF_VSOCK
AddressFamily.AF_WANPIPE AddressFamily.AF_X25 AddressInfo.AI_DEFAULT AddressInfo.AI_MASK
AddressInfo.AI_V4MAPPED_CFG BDADDR_ANY BDADDR_LOCAL BTPROTO_HCI BTPROTO_L2CAP BTPROTO_RFCOMM
BTPROTO_SCO CAN_BCM CAN_BCM_CAN_FD_FRAME CAN_BCM_RX_ANNOUNCE_RESUME CAN_BCM_RX_CHANGED
CAN_BCM_RX_CHECK_DLC CAN_BCM_RX_DELETE CAN_BCM_RX_FILTER_ID CAN_BCM_RX_NO_AUTOTIMER
CAN_BCM_RX_READ CAN_BCM_RX_RTR_FRAME CAN_BCM_RX_SETUP CAN_BCM_RX_STATUS CAN_BCM_RX_TIMEOUT
CAN_BCM_SETTIMER CAN_BCM_STARTTIMER CAN_BCM_TX_ANNOUNCE CAN_BCM_TX_COUNTEVT CAN_BCM_TX_CP_CAN_ID
CAN_BCM_TX_DELETE CAN_BCM_TX_EXPIRED CAN_BCM_TX_READ CAN_BCM_TX_RESET_MULTI_IDX CAN_BCM_TX_SEND
CAN_BCM_TX_SETUP CAN_BCM_TX_STATUS CAN_EFF_FLAG CAN_EFF_MASK CAN_ERR_FLAG CAN_ERR_MASK CAN_ISOTP
CAN_J1939 CAN_RAW CAN_RAW_ERR_FILTER CAN_RAW_FD_FRAMES CAN_RAW_FILTER CAN_RAW_JOIN_FILTERS
CAN_RAW_LOOPBACK CAN_RAW_RECV_OWN_MSGS CAN_RTR_FLAG CAN_SFF_MASK CMSG_LEN CMSG_SPACE
EAI_ADDRFAMILY EAI_BADHINTS EAI_MAX EAI_OVERFLOW EAI_PROTOCOL EAI_SYSTEM ETHERTYPE_ARP
ETHERTYPE_IP ETHERTYPE_IPV6 ETHERTYPE_VLAN ETH_P_ALL HVSOCKET_ADDRESS_FLAG_PASSTHRU
HVSOCKET_CONNECTED_SUSPEND HVSOCKET_CONNECT_TIMEOUT HVSOCKET_CONNECT_TIMEOUT_MAX HV_GUID_BROADCAST
HV_GUID_CHILDREN HV_GUID_LOOPBACK HV_GUID_PARENT HV_GUID_WILDCARD HV_GUID_ZERO HV_PROTOCOL_RAW
IOCTL_VM_SOCKETS_GET_LOCAL_CID IPPROTO_CBT IPPROTO_EON IPPROTO_GGP IPPROTO_GRE IPPROTO_HELLO
IPPROTO_ICLFXBM IPPROTO_IGP IPPROTO_IPCOMP IPPROTO_IPIP IPPROTO_IPV4 IPPROTO_L2TP IPPROTO_MAX
IPPROTO_MPTCP IPPROTO_ND IPPROTO_PGM IPPROTO_RDP IPPROTO_RSVP IPPROTO_ST IPPROTO_TP
IPPROTO_UDPLITE IPPROTO_XTP IPV6_DSTOPTS IPV6_NEXTHOP IPV6_PATHMTU IPV6_RECVDSTOPTS IPV6_RECVERR
IPV6_RECVHOPLIMIT IPV6_RECVHOPOPTS IPV6_RECVPATHMTU IPV6_RECVPKTINFO IPV6_RTHDRDSTOPTS
IPV6_RTHDR_TYPE_0 IPV6_USE_MIN_MTU IPX_TYPE IP_ADD_SOURCE_MEMBERSHIP IP_BIND_ADDRESS_NO_PORT
IP_BLOCK_SOURCE IP_DEFAULT_MULTICAST_LOOP IP_DEFAULT_MULTICAST_TTL IP_DROP_SOURCE_MEMBERSHIP
IP_FREEBIND IP_MAX_MEMBERSHIPS IP_PKTINFO IP_RECVDSTADDR IP_RECVERR IP_RECVOPTS IP_RECVORIGDSTADDR
IP_RECVRETOPTS IP_RECVTOS IP_RECVTTL IP_RETOPTS IP_TRANSPARENT IP_UNBLOCK_SOURCE
J1939_EE_INFO_NONE J1939_EE_INFO_TX_ABORT J1939_FILTER_MAX J1939_IDLE_ADDR J1939_MAX_UNICAST_ADDR
J1939_NLA_BYTES_ACKED J1939_NLA_PAD J1939_NO_ADDR J1939_NO_NAME J1939_NO_PGN
J1939_PGN_ADDRESS_CLAIMED J1939_PGN_ADDRESS_COMMANDED J1939_PGN_MAX J1939_PGN_PDU1_MAX
J1939_PGN_REQUEST LOCAL_PEERCRED MSG_BCAST MSG_CMSG_CLOEXEC MSG_CONFIRM MSG_DONTWAIT MSG_EOF
MSG_EOR MSG_ERRQUEUE MSG_FASTOPEN MSG_MCAST MSG_MORE MSG_NOSIGNAL MsgFlag.MSG_BCAST
MsgFlag.MSG_CMSG_CLOEXEC MsgFlag.MSG_CONFIRM MsgFlag.MSG_DONTWAIT MsgFlag.MSG_EOF MsgFlag.MSG_EOR
MsgFlag.MSG_ERRQUEUE MsgFlag.MSG_FASTOPEN MsgFlag.MSG_MCAST MsgFlag.MSG_MORE MsgFlag.MSG_NOSIGNAL
NETLINK_CRYPTO NETLINK_DNRTMSG NETLINK_FIREWALL NETLINK_IP6_FW NETLINK_NFLOG NETLINK_ROUTE
NETLINK_USERSOCK NETLINK_XFRM NI_IDN PACKET_BROADCAST PACKET_FASTROUTE PACKET_HOST PACKET_LOOPBACK
PACKET_MULTICAST PACKET_OTHERHOST PACKET_OUTGOING PF_CAN PF_PACKET PF_RDS PF_SYSTEM RCVALL_MAX
RCVALL_OFF RCVALL_ON RCVALL_SOCKETLEVELONLY RDS_CANCEL_SENT_TO RDS_CMSG_RDMA_ARGS
RDS_CMSG_RDMA_DEST RDS_CMSG_RDMA_MAP RDS_CMSG_RDMA_STATUS RDS_CONG_MONITOR RDS_FREE_MR RDS_GET_MR
RDS_GET_MR_FOR_DEST RDS_RDMA_DONTWAIT RDS_RDMA_FENCE RDS_RDMA_INVALIDATE RDS_RDMA_NOTIFY_ME
RDS_RDMA_READWRITE RDS_RDMA_SILENT RDS_RDMA_USE_ONCE RDS_RECVERR SCM_CREDENTIALS SCM_CREDS
SCM_J1939_DEST_ADDR SCM_J1939_DEST_NAME SCM_J1939_ERRQUEUE SCM_J1939_PRIO SCM_RIGHTS
SIO_KEEPALIVE_VALS SIO_LOOPBACK_FAST_PATH SIO_RCVALL SOCK_CLOEXEC SOCK_NONBLOCK SOL_ALG SOL_ATALK
SOL_AX25 SOL_CAN_BASE SOL_CAN_RAW SOL_HCI SOL_IPX SOL_NETROM SOL_RDS SOL_RFCOMM SOL_ROSE SOL_TIPC
SO_BINDTODEVICE SO_BINDTOIFINDEX SO_BTH_ENCRYPT SO_BTH_MTU SO_BTH_MTU_MAX SO_BTH_MTU_MIN SO_DOMAIN
SO_EXCLUSIVEADDRUSE SO_INCOMING_CPU SO_J1939_ERRQUEUE SO_J1939_FILTER SO_J1939_PROMISC
SO_J1939_SEND_PRIO SO_MARK SO_ORIGINAL_DST SO_PASSCRED SO_PASSSEC SO_PEERCRED SO_PEERSEC
SO_PRIORITY SO_PROTOCOL SO_REUSEPORT SO_USELOOPBACK SO_VM_SOCKETS_BUFFER_MAX_SIZE
SO_VM_SOCKETS_BUFFER_MIN_SIZE SO_VM_SOCKETS_BUFFER_SIZE SYSPROTO_CONTROL SocketKind.SOCK_CLOEXEC
SocketKind.SOCK_NONBLOCK TCP_CC_INFO TCP_CONGESTION TCP_CONNECTION_INFO TCP_CORK TCP_DEFER_ACCEPT
TCP_FASTOPEN_CONNECT TCP_FASTOPEN_KEY TCP_FASTOPEN_NO_COOKIE TCP_INFO TCP_INQ TCP_KEEPALIVE
TCP_KEEPIDLE TCP_LINGER2 TCP_MD5SIG TCP_MD5SIG_EXT TCP_NOTSENT_LOWAT TCP_QUEUE_SEQ TCP_QUICKACK
TCP_REPAIR TCP_REPAIR_OPTIONS TCP_REPAIR_QUEUE TCP_REPAIR_WINDOW TCP_SAVED_SYN TCP_SAVE_SYN
TCP_SYNCNT TCP_THIN_DUPACK TCP_THIN_LINEAR_TIMEOUTS TCP_TIMESTAMP TCP_TX_DELAY TCP_ULP
TCP_USER_TIMEOUT TCP_WINDOW_CLAMP TCP_ZEROCOPY_RECEIVE TIPC_ADDR_ID TIPC_ADDR_NAME
TIPC_ADDR_NAMESEQ TIPC_CFG_SRV TIPC_CLUSTER_SCOPE TIPC_CONN_TIMEOUT TIPC_CRITICAL_IMPORTANCE
TIPC_DEST_DROPPABLE TIPC_HIGH_IMPORTANCE TIPC_IMPORTANCE TIPC_LOW_IMPORTANCE
TIPC_MEDIUM_IMPORTANCE TIPC_NODE_SCOPE TIPC_PUBLISHED TIPC_SRC_DROPPABLE TIPC_SUBSCR_TIMEOUT
TIPC_SUB_CANCEL TIPC_SUB_PORTS TIPC_SUB_SERVICE TIPC_TOP_SRV TIPC_WAIT_FOREVER TIPC_WITHDRAWN
TIPC_ZONE_SCOPE UDPLITE_RECV_CSCOV UDPLITE_SEND_CSCOV VMADDR_CID_ANY VMADDR_CID_HOST
VMADDR_CID_LOCAL VMADDR_PORT_ANY VM_SOCKETS_INVALID_VERSION errorTab fromshare recv_fds send_fds
sethostname
""",
    "socketserver": """
ForkingMixIn ForkingTCPServer ForkingUDPServer ForkingUnixDatagramServer ForkingUnixStreamServer
TCPServer.allow_reuse_port ThreadingUnixDatagramServer ThreadingUnixStreamServer
UnixDatagramServer UnixStreamServer
""",
    "sqlite3": """
Blob Connection.autocommit Connection.blobopen Connection.create_window_function
Connection.deserialize Connection.getconfig Connection.getlimit Connection.serialize
Connection.setconfig Connection.setlimit Error.sqlite_errorcode Error.sqlite_errorname
LEGACY_TRANSACTION_CONTROL OptimizedUnicode SQLITE_ABORT SQLITE_ABORT_ROLLBACK SQLITE_AUTH
SQLITE_AUTH_USER SQLITE_BUSY SQLITE_BUSY_RECOVERY SQLITE_BUSY_SNAPSHOT SQLITE_BUSY_TIMEOUT
SQLITE_CANTOPEN SQLITE_CANTOPEN_CONVPATH SQLITE_CANTOPEN_DIRTYWAL SQLITE_CANTOPEN_FULLPATH
SQLITE_CANTOPEN_ISDIR SQLITE_CANTOPEN_NOTEMPDIR SQLITE_CANTOPEN_SYMLINK SQLITE_CONSTRAINT
SQLITE_CONSTRAINT_CHECK SQLITE_CONSTRAINT_COMMITHOOK SQLITE_CONSTRAINT_FOREIGNKEY
SQLITE_CONSTRAINT_FUNCTION SQLITE_CONSTRAINT_NOTNULL SQLITE_CONSTRAINT_PINNED
SQLITE_CONSTRAINT_PRIMARYKEY SQLITE_CONSTRAINT_ROWID SQLITE_CONSTRAINT_TRIGGER
SQLITE_CONSTRAINT_UNIQUE SQLITE_CONSTRAINT_VTAB SQLITE_CORRUPT SQLITE_CORRUPT_INDEX
SQLITE_CORRUPT_SEQUENCE SQLITE_CORRUPT_VTAB SQLITE_DBCONFIG_DEFENSIVE SQLITE_DBCONFIG_DQS_DDL
SQLITE_DBCONFIG_DQS_DML SQLITE_DBCONFIG_ENABLE_FKEY SQLITE_DBCONFIG_ENABLE_FTS3_TOKENIZER
SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION SQLITE_DBCONFIG_ENABLE_QPSG SQLITE_DBCONFIG_ENABLE_TRIGGER
SQLITE_DBCONFIG_ENABLE_VIEW SQLITE_DBCONFIG_LEGACY_ALTER_TABLE SQLITE_DBCONFIG_LEGACY_FILE_FORMAT
SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE SQLITE_DBCONFIG_RESET_DATABASE SQLITE_DBCONFIG_TRIGGER_EQP
SQLITE_DBCONFIG_TRUSTED_SCHEMA SQLITE_DBCONFIG_WRITABLE_SCHEMA SQLITE_EMPTY SQLITE_ERROR
SQLITE_ERROR_MISSING_COLLSEQ SQLITE_ERROR_RETRY SQLITE_ERROR_SNAPSHOT SQLITE_FORMAT SQLITE_FULL
SQLITE_INTERNAL SQLITE_INTERRUPT SQLITE_IOERR SQLITE_IOERR_ACCESS SQLITE_IOERR_AUTH
SQLITE_IOERR_BEGIN_ATOMIC SQLITE_IOERR_BLOCKED SQLITE_IOERR_CHECKRESERVEDLOCK SQLITE_IOERR_CLOSE
SQLITE_IOERR_COMMIT_ATOMIC SQLITE_IOERR_CONVPATH SQLITE_IOERR_CORRUPTFS SQLITE_IOERR_DATA
SQLITE_IOERR_DELETE SQLITE_IOERR_DELETE_NOENT SQLITE_IOERR_DIR_CLOSE SQLITE_IOERR_DIR_FSYNC
SQLITE_IOERR_FSTAT SQLITE_IOERR_FSYNC SQLITE_IOERR_GETTEMPPATH SQLITE_IOERR_LOCK SQLITE_IOERR_MMAP
SQLITE_IOERR_NOMEM SQLITE_IOERR_RDLOCK SQLITE_IOERR_READ SQLITE_IOERR_ROLLBACK_ATOMIC
SQLITE_IOERR_SEEK SQLITE_IOERR_SHMLOCK SQLITE_IOERR_SHMMAP SQLITE_IOERR_SHMOPEN
SQLITE_IOERR_SHMSIZE SQLITE_IOERR_SHORT_READ SQLITE_IOERR_TRUNCATE SQLITE_IOERR_UNLOCK
SQLITE_IOERR_VNODE SQLITE_IOERR_WRITE SQLITE_LIMIT_ATTACHED SQLITE_LIMIT_COLUMN
SQLITE_LIMIT_COMPOUND_SELECT SQLITE_LIMIT_EXPR_DEPTH SQLITE_LIMIT_FUNCTION_ARG SQLITE_LIMIT_LENGTH
SQLITE_LIMIT_LIKE_PATTERN_LENGTH SQLITE_LIMIT_SQL_LENGTH SQLITE_LIMIT_TRIGGER_DEPTH
SQLITE_LIMIT_VARIABLE_NUMBER SQLITE_LIMIT_VDBE_OP SQLITE_LIMIT_WORKER_THREADS SQLITE_LOCKED
SQLITE_LOCKED_SHAREDCACHE SQLITE_LOCKED_VTAB SQLITE_MISMATCH SQLITE_MISUSE SQLITE_NOLFS
SQLITE_NOMEM SQLITE_NOTADB SQLITE_NOTFOUND SQLITE_NOTICE SQLITE_NOTICE_RECOVER_ROLLBACK
SQLITE_NOTICE_RECOVER_WAL SQLITE_OK_LOAD_PERMANENTLY SQLITE_OK_SYMLINK SQLITE_PERM SQLITE_PROTOCOL
SQLITE_RANGE SQLITE_READONLY SQLITE_READONLY_CANTINIT SQLITE_READONLY_CANTLOCK
SQLITE_READONLY_DBMOVED SQLITE_READONLY_DIRECTORY SQLITE_READONLY_RECOVERY
SQLITE_READONLY_ROLLBACK SQLITE_ROW SQLITE_SCHEMA SQLITE_TOOBIG SQLITE_WARNING
SQLITE_WARNING_AUTOINDEX enable_shared_cache version version_info
""",
    "sqlite3.dbapi2": """
Blob LEGACY_TRANSACTION_CONTROL OptimizedUnicode SQLITE_ABORT SQLITE_ABORT_ROLLBACK SQLITE_AUTH
SQLITE_AUTH_USER SQLITE_BUSY SQLITE_BUSY_RECOVERY SQLITE_BUSY_SNAPSHOT SQLITE_BUSY_TIMEOUT
SQLITE_CANTOPEN SQLITE_CANTOPEN_CONVPATH SQLITE_CANTOPEN_DIRTYWAL SQLITE_CANTOPEN_FULLPATH
SQLITE_CANTOPEN_ISDIR SQLITE_CANTOPEN_NOTEMPDIR SQLITE_CANTOPEN_SYMLINK SQLITE_CONSTRAINT
SQLITE_CONSTRAINT_CHECK SQLITE_CONSTRAINT_COMMITHOOK SQLITE_CONSTRAINT_FOREIGNKEY
SQLITE_CONSTRAINT_FUNCTION SQLITE_CONSTRAINT_NOTNULL SQLITE_CONSTRAINT_PINNED
SQLITE_CONSTRAINT_PRIMARYKEY SQLITE_CONSTRAINT_ROWID SQLITE_CONSTRAINT_TRIGGER
SQLITE_CONSTRAINT_UNIQUE SQLITE_CONSTRAINT_VTAB SQLITE_CORRUPT SQLITE_CORRUPT_INDEX
SQLITE_CORRUPT_SEQUENCE SQLITE_CORRUPT_VTAB SQLITE_DBCONFIG_DEFENSIVE SQLITE_DBCONFIG_DQS_DDL
SQLITE_DBCONFIG_DQS_DML SQLITE_DBCONFIG_ENABLE_FKEY SQLITE_DBCONFIG_ENABLE_FTS3_TOKENIZER
SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION SQLITE_DBCONFIG_ENABLE_QPSG SQLITE_DBCONFIG_ENABLE_TRIGGER
SQLITE_DBCONFIG_ENABLE_VIEW SQLITE_DBCONFIG_LEGACY_ALTER_TABLE SQLITE_DBCONFIG_LEGACY_FILE_FORMAT
SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE SQLITE_DBCONFIG_RESET_DATABASE SQLITE_DBCONFIG_TRIGGER_EQP
SQLITE_DBCONFIG_TRUSTED_SCHEMA SQLITE_DBCONFIG_WRITABLE_SCHEMA SQLITE_EMPTY SQLITE_ERROR
SQLITE_ERROR_MISSING_COLLSEQ SQLITE_ERROR_RETRY SQLITE_ERROR_SNAPSHOT SQLITE_FORMAT SQLITE_FULL
SQLITE_INTERNAL SQLITE_INTERRUPT SQLITE_IOERR SQLITE_IOERR_ACCESS SQLITE_IOERR_AUTH
SQLITE_IOERR_BEGIN_ATOMIC SQLITE_IOERR_BLOCKED SQLITE_IOERR_CHECKRESERVEDLOCK SQLITE_IOERR_CLOSE
SQLITE_IOERR_COMMIT_ATOMIC SQLITE_IOERR_CONVPATH SQLITE_IOERR_CORRUPTFS SQLITE_IOERR_DATA
SQLITE_IOERR_DELETE SQLITE_IOERR_DELETE_NOENT SQLITE_IOERR_DIR_CLOSE SQLITE_IOERR_DIR_FSYNC
SQLITE_IOERR_FSTAT SQLITE_IOERR_FSYNC SQLITE_IOERR_GETTEMPPATH SQLITE_IOERR_LOCK SQLITE_IOERR_MMAP
SQLITE_IOERR_NOMEM SQLITE_IOERR_RDLOCK SQLITE_IOERR_READ SQLITE_IOERR_ROLLBACK_ATOMIC
SQLITE_IOERR_SEEK SQLITE_IOERR_SHMLOCK SQLITE_IOERR_SHMMAP SQLITE_IOERR_SHMOPEN
SQLITE_IOERR_SHMSIZE SQLITE_IOERR_SHORT_READ SQLITE_IOERR_TRUNCATE SQLITE_IOERR_UNLOCK
SQLITE_IOERR_VNODE SQLITE_IOERR_WRITE SQLITE_LIMIT_ATTACHED SQLITE_LIMIT_COLUMN
SQLITE_LIMIT_COMPOUND_SELECT SQLITE_LIMIT_EXPR_DEPTH SQLITE_LIMIT_FUNCTION_ARG SQLITE_LIMIT_LENGTH
SQLITE_LIMIT_LIKE_PATTERN_LENGTH SQLITE_LIMIT_SQL_LENGTH SQLITE_LIMIT_TRIGGER_DEPTH
SQLITE_LIMIT_VARIABLE_NUMBER SQLITE_LIMIT_VDBE_OP SQLITE_LIMIT_WORKER_THREADS SQLITE_LOCKED
SQLITE_LOCKED_SHAREDCACHE SQLITE_LOCKED_VTAB SQLITE_MISMATCH SQLITE_MISUSE SQLITE_NOLFS
SQLITE_NOMEM SQLITE_NOTADB SQLITE_NOTFOUND SQLITE_NOTICE SQLITE_NOTICE_RECOVER_ROLLBACK
SQLITE_NOTICE_RECOVER_WAL SQLITE_OK_LOAD_PERMANENTLY SQLITE_OK_SYMLINK SQLITE_PERM SQLITE_PROTOCOL
SQLITE_RANGE SQLITE_READONLY SQLITE_READONLY_CANTINIT SQLITE_READONLY_CANTLOCK
SQLITE_READONLY_DBMOVED SQLITE_READONLY_DIRECTORY SQLITE_READONLY_RECOVERY
SQLITE_READONLY_ROLLBACK SQLITE_ROW SQLITE_SCHEMA SQLITE_TOOBIG SQLITE_WARNING
SQLITE_WARNING_AUTOINDEX enable_shared_cache version version_info
""",
    "sre_compile": """
ATOMIC_GROUP CALL CH_NEGATE POSSESSIVE_REPEAT POSSESSIVE_REPEAT_ONE SRE_FLAG_TEMPLATE
""",
    "sre_constants": """
ATOMIC_GROUP CALL CH_NEGATE POSSESSIVE_REPEAT POSSESSIVE_REPEAT_ONE SRE_FLAG_TEMPLATE
""",
    "sre_parse": """
ATOMIC_GROUP CALL CH_NEGATE MAXWIDTH POSSESSIVE_REPEAT POSSESSIVE_REPEAT_ONE SRE_FLAG_TEMPLATE
Tokenizer.checkgroupname Verbose expand_template
""",
    "ssl": """
HAS_PHA HAS_PSK OP_ENABLE_KTLS OP_IGNORE_UNEXPECTED_EOF OP_LEGACY_SERVER_CONNECT
Options.OP_ENABLE_KTLS Options.OP_IGNORE_UNEXPECTED_EOF Options.OP_LEGACY_SERVER_CONNECT RAND_egd
RAND_pseudo_bytes SSLContext.security_level SSLObject.get_unverified_chain
SSLObject.get_verified_chain SSLSocket.get_unverified_chain SSLSocket.get_verified_chain
VERIFY_ALLOW_PROXY_CERTS VERIFY_X509_PARTIAL_CHAIN VerifyFlags.VERIFY_ALLOW_PROXY_CERTS
VerifyFlags.VERIFY_X509_PARTIAL_CHAIN enum_certificates enum_crls match_hostname wrap_socket
""",
    "stat": """
IO_REPARSE_TAG_APPEXECLINK IO_REPARSE_TAG_MOUNT_POINT IO_REPARSE_TAG_SYMLINK SF_DATALESS
SF_FIRMLINK SF_RESTRICTED SF_SETTABLE SF_SUPPORTED SF_SYNTHETIC UF_DATAVAULT UF_SETTABLE
UF_TRACKED
""",
    "statistics": """
LinearRegression correlation covariance fmean kde kde_random linear_regression
""",
    "string": "Template.get_identifiers Template.is_valid",
    "subprocess": """
ABOVE_NORMAL_PRIORITY_CLASS BELOW_NORMAL_PRIORITY_CLASS CREATE_BREAKAWAY_FROM_JOB
CREATE_DEFAULT_ERROR_MODE CREATE_NEW_CONSOLE CREATE_NEW_PROCESS_GROUP CREATE_NO_WINDOW
DETACHED_PROCESS HIGH_PRIORITY_CLASS IDLE_PRIORITY_CLASS NORMAL_PRIORITY_CLASS
REALTIME_PRIORITY_CLASS STARTF_USESHOWWINDOW STARTF_USESTDHANDLES STARTUPINFO STD_ERROR_HANDLE
STD_INPUT_HANDLE STD_OUTPUT_HANDLE SW_HIDE
""",
    "symtable": """
Symbol.is_comp_cell Symbol.is_comp_iter Symbol.is_free_class Symbol.is_type_parameter
SymbolTableType
""",
    "sys": """
_flags.context_aware_warnings _flags.gil _flags.safe_path _flags.thread_inherit_context
_flags.warn_default_encoding abiflags activate_stack_trampoline deactivate_stack_trampoline
dllhandle exception getdlopenflags getunicodeinternedsize getwindowsversion
is_remote_debug_enabled is_stack_trampoline_active last_exc monitoring orig_argv platlibdir
remote_exec setdlopenflags stdlib_module_names winver
""",
    "sysconfig": "get_default_scheme get_preferred_scheme",
    "tarfile": "TarFile.stream TarFile.zstopen",
    "tempfile": """
SpooledTemporaryFile.detach SpooledTemporaryFile.read1 SpooledTemporaryFile.readinto
SpooledTemporaryFile.readinto1
""",
    "threading": """
Condition.locked _RLock.locked get_native_id getprofile gettrace setprofile_all_threads
settrace_all_threads
""",
    "time": """
CLOCK_BOOTTIME CLOCK_MONOTONIC CLOCK_MONOTONIC_RAW CLOCK_MONOTONIC_RAW_APPROX
CLOCK_PROCESS_CPUTIME_ID CLOCK_REALTIME CLOCK_TAI CLOCK_THREAD_CPUTIME_ID CLOCK_UPTIME_RAW
CLOCK_UPTIME_RAW_APPROX clock_getres clock_gettime clock_gettime_ns clock_settime clock_settime_ns
pthread_getcpuclockid tzset
""",
    "tkinter": """
Misc.after_info Misc.busy Misc.busy_cget Misc.busy_config Misc.busy_configure Misc.busy_current
Misc.busy_forget Misc.busy_hold Misc.busy_status Misc.info_patchlevel Misc.tk_busy
Misc.tk_busy_cget Misc.tk_busy_config Misc.tk_busy_configure Misc.tk_busy_current
Misc.tk_busy_forget Misc.tk_busy_hold Misc.tk_busy_status PhotoImage.copy_replace PhotoImage.data
PhotoImage.read Tk.createfilehandler Tk.deletefilehandler Tk.split _WmAttributes.disabled
_WmAttributes.modified _WmAttributes.notify _WmAttributes.titlepath _WmAttributes.toolwindow
_WmAttributes.transparent _WmAttributes.transparentcolor _WmAttributes.type _WmAttributes.zoomed
""",
    "token": """
ASYNC AWAIT EXCLAMATION FSTRING_END FSTRING_MIDDLE FSTRING_START SOFT_KEYWORD TSTRING_END
TSTRING_MIDDLE TSTRING_START
""",
    "tokenize": """
ASYNC AWAIT EXCLAMATION FSTRING_END FSTRING_MIDDLE FSTRING_START SOFT_KEYWORD StopTokenizing
TSTRING_END TSTRING_MIDDLE TSTRING_START Untokenizer.add_backslash_continuation
Untokenizer.escape_brackets
""",
    "traceback": """
FrameSummary.colno FrameSummary.end_colno FrameSummary.end_lineno
StackSummary.format_frame_summary TracebackException.end_lineno TracebackException.end_offset
TracebackException.exc_type_str TracebackException.exceptions TracebackException.print
""",
    "tracemalloc": "reset_peak",
    "turtle": """
RawTurtle.fill RawTurtle.poly RawTurtle.settiltangle TNavigator.teleport TPen.teleport
TurtleScreen.no_animation TurtleScreen.save fill no_animation poly save settiltangle teleport
""",
    "types": """
AsyncGeneratorType.ag_suspended CapsuleType CodeType.co_branches CodeType.co_exceptiontable
CodeType.co_lines CodeType.co_linetable CodeType.co_positions CodeType.co_qualname
CoroutineType.cr_suspended EllipsisType FrameType.f_generator GeneratorType.gi_suspended
GenericAlias NoneType NotImplementedType UnionType get_original_bases
""",
    "typing": """
Annotated AsyncContextManager Concatenate ContextManager ForwardRef.evaluate LiteralString Never
NoDefault NotRequired ParamSpec ParamSpecArgs ParamSpecKwargs ReadOnly Required Self TypeAlias
TypeAliasType TypeGuard TypeIs TypeVar.evaluate_bound TypeVar.evaluate_constraints
TypeVar.evaluate_default TypeVar.has_default TypeVarTuple Unpack assert_never assert_type
clear_overloads dataclass_transform evaluate_forward_ref get_overloads get_protocol_members
is_protocol is_typeddict override reveal_type
""",
    "typing_extensions": """
ForwardRef.evaluate ParamSpec.evaluate_default TypeAliasType.evaluate_value TypeVar.evaluate_bound
TypeVar.evaluate_constraints TypeVar.evaluate_default TypeVarTuple.evaluate_default
""",
    "unicodedata": "ucnhash_CAPI",
    "unittest": """
IsolatedAsyncioTestCase.enterAsyncContext IsolatedAsyncioTestCase.loop_factory
TestCase.assertAlmostEquals TestCase.assertDictContainsSubset TestCase.assertEndsWith
TestCase.assertEquals TestCase.assertHasAttr TestCase.assertIsSubclass TestCase.assertNoLogs
TestCase.assertNotAlmostEquals TestCase.assertNotEndsWith TestCase.assertNotEquals
TestCase.assertNotHasAttr TestCase.assertNotIsSubclass TestCase.assertNotRegexpMatches
TestCase.assertNotStartsWith TestCase.assertRaisesRegexp TestCase.assertRegexpMatches
TestCase.assertStartsWith TestCase.assert_ TestCase.enterClassContext TestCase.enterContext
TestCase.failIf TestCase.failIfAlmostEqual TestCase.failIfEqual TestCase.failUnless
TestCase.failUnlessAlmostEqual TestCase.failUnlessEqual TestCase.failUnlessRaises
TestProgram.durations TestProgram.usageExit TestResult.addDuration TestResult.collectedDurations
TextTestResult.durations TextTestRunner.durations doModuleCleanups enterModuleContext
findTestCases getTestCaseNames load_tests makeSuite
""",
    "unittest.async_case": """
IsolatedAsyncioTestCase.enterAsyncContext IsolatedAsyncioTestCase.loop_factory
""",
    "unittest.case": """
TestCase.assertAlmostEquals TestCase.assertDictContainsSubset TestCase.assertEndsWith
TestCase.assertEquals TestCase.assertHasAttr TestCase.assertIsSubclass TestCase.assertNoLogs
TestCase.assertNotAlmostEquals TestCase.assertNotEndsWith TestCase.assertNotEquals
TestCase.assertNotHasAttr TestCase.assertNotIsSubclass TestCase.assertNotRegexpMatches
TestCase.assertNotStartsWith TestCase.assertRaisesRegexp TestCase.assertRegexpMatches
TestCase.assertStartsWith TestCase.assert_ TestCase.enterClassContext TestCase.enterContext
TestCase.failIf TestCase.failIfAlmostEqual TestCase.failIfEqual TestCase.failUnless
TestCase.failUnlessAlmostEqual TestCase.failUnlessEqual TestCase.failUnlessRaises
enterModuleContext
""",
    "unittest.loader": "findTestCases getTestCaseNames makeSuite",
    "unittest.main": "TestProgram.durations TestProgram.usageExit",
    "unittest.mock": """
ThreadingMixin ThreadingMock _patch_dict.decorate_async_callable _patch_dict.decorate_callable
""",
    "unittest.result": "TestResult.addDuration TestResult.collectedDurations",
    "unittest.runner": "TextTestResult.durations TextTestRunner.durations",
    "urllib.parse": "MAX_CACHE_SIZE",
    "urllib.request": "FancyURLopener HTTPRedirectHandler.http_error_308 URLopener",
    "uuid": "MAX NIL main uuid6 uuid7 uuid8",
    "venv": "EnvBuilder.create_git_ignore_file",
    "warnings": "deprecated",
    "webbrowser": "Galeon Grail MacOSX MacOSXOSAScript WindowsDefault",
    "xml.etree.ElementTree": "_IterParseIterator.close indent",
    "xml.parsers.expat.errors": """
XML_ERROR_AMPLIFICATION_LIMIT_BREACH XML_ERROR_INVALID_ARGUMENT XML_ERROR_NOT_STARTED
XML_ERROR_NO_BUFFER XML_ERROR_RESERVED_NAMESPACE_URI XML_ERROR_RESERVED_PREFIX_XML
XML_ERROR_RESERVED_PREFIX_XMLNS
""",
    "xml.sax.handler": "LexicalHandler",
    "xxlimited": "Error Null Xxo.x_exports error roj",
    "zipfile": """
CompleteDirs.inject Path.filename Path.glob Path.is_symlink Path.match Path.relative_to Path.rglob
Path.stem Path.suffix Path.suffixes ZIP_ZSTANDARD ZSTANDARD_VERSION ZipFile.mkdir
ZipInfo.compress_level
""",
    "zipimport": """
zipimporter.create_module zipimporter.exec_module zipimporter.find_loader zipimporter.find_module
zipimporter.find_spec zipimporter.invalidate_caches
""",
    "zlib": "ZLIBNG_VERSION",
}
# fmt: on
NAMES = {module: frozenset(text.split()) for module, text in NAMES.items()}


class Timeout(Exception):
    """TimeoutError of asyncio and concurrent.futures before release 3.11."""


class SocketTimeout(OSError):
    """socket.timeout before release 3.10."""


# Later releases have one class for all of them, the built-in TimeoutError.
MERGED = {
    "asyncio.TimeoutError": Timeout,
    "asyncio.exceptions.TimeoutError": Timeout,
    "concurrent.futures.TimeoutError": Timeout,
    "socket.timeout": SocketTimeout,
}


def later(cls):
    return TimeoutError if cls in (Timeout, SocketTimeout) else cls


# The constructor picks a subclass for these numbers, which are equal on all POSIX systems.
ERRORS = {
    1: PermissionError,
    2: FileNotFoundError,
    3: ProcessLookupError,
    4: InterruptedError,
    10: ChildProcessError,
    13: PermissionError,
    17: FileExistsError,
    20: NotADirectoryError,
    21: IsADirectoryError,
    32: BrokenPipeError,
}
OTHERS = {*range(5, 11), 12, 14, 15, 16, 18, 19, *range(22, 32), 33, 34} - ERRORS.keys()
SIGNALS = {1, 2, 3, 4, 5, 6, 8, 9, 11, 13, 14, 15}  # the same number on all systems
PUBLIC = {"__future__", "_thread", "_weakref"}


def optional(full):
    """The module, the name of a module or the member of a class is missing somewhere."""
    parts = full.split(".")
    if parts[0].startswith("_") and parts[0] in sys.stdlib_module_names - PUBLIC:
        return True
    for k in range(len(parts), 0, -1):
        module, rest = ".".join(parts[:k]), ".".join(parts[k:])
        if module in MODULES or rest in NAMES.get(module, ()):
            return True
    return False

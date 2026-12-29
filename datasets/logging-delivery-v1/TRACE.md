# Before selection · source review

Constructor flow v1 retained no unchanged picks in these two projects.
Its operation selector admits only modified constructors. Both dotted
methods below stop there. This pre-implementation inventory records
the next missing fact per caller. Line numbers refer to both revisions
unless marked base → head. All judgments are development drafts.

## [pykit3/k3ut](../meridian-v1/screen/meridian_300.json)

`6b9c00d96f6209d43b66c20ac39d6a6a0eb4cd9c` → `520578dc04aa8655a234924662e259d8814ed429`.
All IDs have prefix `test/test_ut.py::`. Resolve the literal package
mapping at pyproject.toml 51–54 to the root initializer before following
the import at 8. Without that mapping the package binding is missing.

| Caller | First additional obligation and source route |
| --- | --- |
| `TestDd.test_dd_reports_its_caller` | Bind alias 10 to the exported function. The first call at 21 precedes assertLogs, so no dependence on its replacement handlers. |
| `TestWaitListening.test_wait_listening_bounds_each_wait_by_timeout` | Bind the socket context manager to its mock at 81–86. The first connect raises TimeoutError on the call at 87. |
| `TestWaitListening.test_wait_listening_closes_the_socket_when_setsockopt_fails` | The entered object at 121–125 must raise OSError at setsockopt before connect on the call at 126. |
| `TestWaitListening.test_wait_listening_connects_after_a_refusal` | The first element at 113 must be an exception and belong to the entered mock at 111–115. Call at 116. |
| `TestWaitListening.test_wait_listening_retries_a_failed_socket` | The patch at 102 must intercept construction itself on the call at 105. No socket entry needed. |

For each patch, positive interval, first iteration and the exact exception
edge matter. The try at 203 → 205 encounters the failure at construction
204 → 206, option 205 → 207 or connect 210 → 212. The OSError handler
at 212 → 214 emits through dd at 213 → 215 before the time check.
No later retry or clock outcome is required. The two real-socket tests
at 34 and 48 have no forced failure and remain uncertain.

In the initializer, follow the wrapper 115 → 117, join 123 → 125 and
setup 125 → 127 to the empty cache at 16, early guard 79 → 81,
named logger 87 → 89 and DEBUG 88 → 90. Registration depends on the
empty-handler branch 91 → 93, successful file handler setup 96–98 →
98–100 and logger filter attachment 100 → 102. Follow the cache store
112 → 114, lookup and DEBUG emission 127–129 → 129–131. The logger
filter reaches the changed expression at 60, from stack slicing to
current frame lookup. Handler formatting follows that lookup.

## [lifeomic/logging-py](../meridian-v1/screen/meridian_351.json)

`08f99331317134c6eb004ec392b32169316b4b6d` → `1a2ea4f0ec5590ea003a499376a93d68359b409d`.
All IDs have prefix `tests/logger_test.py::LoggerTest.`. Validate the
stderr and provider-specific datetime, socket and os patches at 12–32.

| Caller | First additional obligation and source route |
| --- | --- |
| `test_extra` | Package import 7 and re-export 2 must yield the configured logger at 101. The INFO record at 102 supplies bar. |
| `test_normal_context` | Context entry at 138–143 must deliver account through the normal stack. INFO at 144 excludes error context. |
| `test_error_context` | Context entry at 162–167 must establish both stacks. ERROR at 168 merges account and error. |
| `test_json_logger_exception_includes_error` | Direct class import 8 and construction 245 must install the handler. TypeError at 247 reaches exception at 249. Context supplies parentContext. |
| `test_json_logger_will_log_additional_context_using_child` | Construction 225 and child 226 must produce a distinct, configured receiver with parentContext and childContext before INFO at 227. |

In the provider, scoped entry pushes two contexts at 103–108 and yields
the factory result at 110. Check logger, handler, formatter, filter,
level and return at 161–175, then filter merge and acceptance 186–201
using the stack helpers 204–217. Direct instances initialize at 46–56,
children reconstruct at 58–63 and the override merges context into
extra at 65–69. Both routes require handler delivery to format at
268–269 → 282–283, then record iteration at 260–263. A non-reserved
public key reaches append at 264 → serialization attempt at 265.
The attempt alone says nothing about the exception or model_dump path.
Seven plain-record uncertainties need a version-dependent field and
stay separate from explicit application fields.

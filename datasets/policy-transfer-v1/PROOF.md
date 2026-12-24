# Where the evidence ends

Read [the error inventory](INVENTORY.md) first. Its ordering put identity
before delegation and operation proof before any attempt to remove a
fallback. The [protocol](PROTOCOL.md) and [decision rules](RELEASE.md)
precede the two screens. All tests and observations below are static.
An affected draft means the source depends on the edit under the stated
conditions. It makes no prediction about a test failing.

## Group A and slice A

The [blind Group A result](group-a-first.json) records **one** direct
edit and no unchanged recommendation from any of the three engines.
The source screen admits an unsuccessful HTTP response. The existing
policy proof first requires a changed `retry.py::perform` in a package
with a verified wrapper. Here two star exports and a context manager
hide the HTTP path. The [source trace](group-a/TRACE.md) proves the
500 and the invalid URL exit separately. Both create the policy options.

A development control and the real `test_exponential_retry` both failed
to produce a recommendation on frozen policy. A new independent
constructor path now explains these six tests in the full pair.
All calls below are the first statement. The constructor first calls
`super().__init__` with forwarded named arguments.

| Source | Function | Base → head call | Forwarding in both revisions |
| --- | --- | --- | --- |
| tests/test_client.py | test_change_client_retry_options | 305 → 305 | 58–65 |
| tests/test_client.py | test_change_headers | 441 → 452 | 58–65 |
| tests/test_client.py | test_multiply_methods_by_requests | 419 → 430 | 58–65 |
| tests/test_client.py | test_not_retry_server_errors | 329 → 329 | 58–65 |
| tests/test_retry_options.py | test_exponential_retry | 13 → 13 | 58–65 |
| tests/test_retry_options.py | test_fibonacci_retry | 32 → 32 | 163–170 |

Both files import the classes from the package at 18 and 3–9 respectively.
The **last** unconditional export at `aiohttp_retry/__init__.py:2`
supplies both public names. The provider must define them uniquely,
without export filtering or a competing later write. Only this narrow
one- or two-import initializer is supported. In `aiohttp_retry/retry_options.py`,
ExponentialRetry (46–69) and FibonacciRetry (152–174) have one plain base,
RetryOptionsBase (13–42). No override of allocation or attribute writes
is admitted. The methods argument defaults to None. After passive copies
and empty-set defaults at 24–31, lines 33–34 supply the set of strings.
Line 35 originally assigns that set. In head it builds an uppercase set.
Even when all elements were uppercase, the caller reaches changed setup.
The test → concrete initializer → base initializer proof scores 72 with
two incoming initializer callers. The final test enters only at six
unchanged slots. The same six additions on the whole head follow the
direct edit `test_dont_retry_if_not_in_retry_methods`.

The first blind report is preserved. During development the absence of
an explicit pytest mark prompted a further negative driver control.
The [driver data](group-a-driver.json) adds repository metadata to the
comparison for all arms. The replay checks the Git blob IDs in both
original trees and demands identical original reference results.
The four async entries require pytest auto mode in pyproject.toml and
the pytest-aiohttp dependency in requirements_ci.txt. They assume
normal plugin and fixture behavior. Removing either revision's driver
evidence leaves just the two synchronous tests. No plugin, HTTP request
or upstream test runs during evaluation.

The 500 caller `test_internal_error` at 79–86 still has no path. Its
line 80 awaits a fixture-dependent helper **before** the constructor at
81. In both revisions the edited check at `client.py:92` follows context
entry, request dispatch and a real response. Resolving initial setup
does not establish an HTTP result. Moving past an unknown helper, accepting
a dynamic argument, or inferring a general star export could fabricate a
path. Constructor analysis is limited to one edited initializer in a
one-level package, 16 files and 100,000 source characters per revision,
64 candidate tests and a literal, keyword-only construction site.

## Receiver and helper dispatch

[The two-revision trace](DISPATCH.md) records the receiver portion of A
and the driven helper portion of B. A policy callback can be bound
through the verified local class and constructor, through a direct alias
or through a checked partial. A helper and an alias together need both
slices. The helper → wrapper edge is shared by two callers with separate
test → helper evidence. Only the first attempt is modeled. Hook invocation
after a continue decision stops short of assuming successful completion.
The target interpreter scenario is Python 3.10. Missing version facts,
deeper delegation, competing attributes and opaque returns retain their
prior evidence.

## Slice C

First record exits without changing membership. Then try withholding
the exact module fallback. The real python-aioretry tests `test_success`,
`test_success_instance_normal_rp`, `test_success_instance_str_rp` and
`test_error_usage` demonstrably bypass the failed-attempt decision.
Their test-module registration and other provider edits prevent a
whole-change exclusion. They stay recommended. No exit evidence is
used to demote a competing path.

Three failing controls isolate the changed decision block by keeping
the provider preamble, aliases, package and test intact. They prove
first-try success, a missing receiver at lookup, or construction followed
by close without driving the coroutine. Withholding requires exactly
three files, a single test and one conservative path through its
decorated job to the provider module. Both revisions must pass the
provider contract. Only the module and perform may change. Comparing
the remaining syntax independently after removing the two decision
blocks checks for companion edits. Retain the graph, remove only the
proved test from impacted and recommended, and update the two counts.
The controls also cover setup, registration, changed package execution,
deleted symbols, second calls, direct edits, independent paths,
annotation or namespace observation and incomplete evidence on either
side. The file and candidate limits for wrapper proofs are 32 files,
150,000 characters per revision and 64 candidate tests.

## Independent checks

Each engine builds its own report. Re-index each revision and validate
the union, order, revision evidence, actual path and stable IDs. The
successor additionally checks the old edge subset, traverses lexical
definitions independently, checks operation node classes, expressions
and ranges on each side, reconciles all new edges against the exact
call sites and recomputes the distance and fan-in score. A missed
proof leaves the earlier recommendation in place. The replay compares
all 281 old inputs, label maps, direct edit flags, order, retained
witnesses and three report digests with their pinned originals.

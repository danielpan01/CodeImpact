# Meridian v1 · where the 49 missing paths break

The [inventory](misses.json) covers the unchanged affected IDs absent from
[Prism combined](../prism-v1/fresh-first.json) in the primary draft. A cold
replay of Prism inference and verification on each of the 14 source pairs
reproduced these queues before successor work. Each case carries the common
first missing dependency, first unestablished prerequisite, environment,
alternative paths and two commit identities. Each test supplies a directed
source trace with inclusive [file, first line, last line] ranges in **both**
revisions, ending at the operation nominated before the original prediction.
These are inspection notes. Executable evidence requires a separately verified
certificate. No affected judgment was independently adjudicated by a human.

| First dependency to investigate | Empty unchanged | Wrong only | Partial | Misses |
| --- | --- | --- | --- | ---: |
| Public package binding | 072, 145, 227 | | 257 | 17 |
| Registered callback or event | 102, 124, 137 | | 068 | 12 |
| Generated child launcher | | 310 | | 8 |
| Context entry after setup | | | 242 | 7 |
| Dynamically loaded file or search root | 157, 159 | | | 2 |
| Yielded receiver and consumed iterator | 250 | | | 2 |
| Decorated function on an instance | | 320 | | 1 |

The counts assign one group per ID. The two cache tests in 257 also need
decorator delivery. Both use a package export or a qualified package
attribute before the wrapper must serialize bound arguments. Registration
spans four projects too, but Click, logging, Markdown and HTMLParser require
different activation contracts. The eight launcher misses are one dependency
on one project's generated script and shell. Treating their commands as
literal direct calls would erase the largest ambiguity.

**Priority before implementation.** Investigate the common public-call
boundary first. Follow imported names to *actual calls* in 072 and 145,
where seven direct or forwarded paths precede any callback result. Classify
the declared native child in 072 and socket setup in 145 as explicit
environment assumptions. An imported function is insufficient. In 072
the five decorator paths also need inspection of a signature and a successful
guard sequence. One relies on a disputed native docstring conversion.
In 227 a prepared mock and awaited client deletion stand between the export
and changed comparison. In 257 the reordered predicate comes after eleven
earlier type checks and a custom-key check. A public binding alone cannot
discharge any of these later prerequisites.

A negative run count in 145, an unawaited coroutine in 227, a merely
registered handler in 137, and a provided but unconsumed generator in 250
illustrate different stopping points. None can justify suppressing a prior
fallback. In 242 the send path requires persisted settings and implicit
context entry, even for a test about exit behavior. In 310 and 320 the
existing unchanged picks do not establish those missing paths. Keep the
original draft disagreements and the [whole-head discrepancy](../prism-v1/MISSES.md#why-whole-head-has-one-more-miss)
outside this unchanged count.

## What the new call pass actually recovered

[Producer](../../scripts/meridian_reach.py) · [Module writes](../../scripts/meridian_reach_scope.py) · [Checker](../../scripts/meridian_reach_check.py) · [Owner reconstruction](../../scripts/meridian_reach_owners.py) · [Controls](../../tests/test_meridian_reach.py)

On the 28-project Prism panel, append the independently checked calls to
Prism combined in stable ID order. This isolates additions from withdrawals,
restorations and a separate ranking experiment. None displaces an existing
pick. All 11 gains are conditional. The source-only addition count is zero.
The public export boundary is shared across two development repositories.
Each environment contract has just one positive project here. These results
do not establish prospective transfer.

| Pool | Budget | Original TP | With calls TP | FP either | Uncertain either |
| --- | --- | ---: | ---: | ---: | ---: |
| Unchanged | 1 | 13 | 15 | 6 | 0 |
| Unchanged | 3 | 31 | 37 | 15 | 3 |
| Unchanged | 5 | 44 | 53 | 23 | 4 |
| Unchanged | 10 | 63 | 74 | 35 | 7 |
| Unchanged | All | 67 | 78 | 38 | 7 |
| Whole head | 1 | 16 | 17 | 5 | 0 |
| Whole head | 3 | 40 | 43 | 13 | 2 |
| Whole head | 5 | 53 | 59 | 21 | 3 |
| Whole head | 10 | 75 | 86 | 35 | 6 |
| Whole head | All | 81 | 92 | 38 | 7 |

Unchanged selections rise from 112 to 123 of 241. Classified precision
moves from 67/105 to 78/116 (67.24%). Recall moves from 67/116 to 78/116
(67.24%). There are 38 remaining draft misses. Two formerly empty queues
gain affected tests. The [guard analysis](EXTRAS.md) measures precision
improvement from fewer unnecessary recommendations separately.

Each ID below was absent from both original queues. Ranks are one-based.
The corresponding [snapshot paths](misses.json) include the intervals of
each changed statement. Operation coordinates in a certificate use one-based
lines and zero-based UTF-8 byte offsets with exclusive ends.

| ID | Whole / unchanged rank | Test site | Reason |
| --- | --- | ---: | --- |
| `tests/test.py::TestDefinedFunction.test_call_method` | 4 / 1 | 175 | The ordinary local class body applies the decorator, skips the explicitly excluded receiver, then inspects the next parameter. |
| `tests/test.py::TestGetTypeName.test_none` | 5 / 2 | 201 | Direct call with None. |
| `tests/test.py::TestGetTypeName.test_type_parsing_exception` | 6 / 3 | 205 | Context entry precedes a direct call with integer 1. |
| `tests/test.py::TestGetTypeName.test_typing_types` | 7 / 4 | 195 | The first assertion evaluates the helper with typing.List. |
| `tests/test.py::TestTool.test_default_val_in_desc` | 8 / 5 | 83 | Decorator application observes an annotated string default. |
| `tests/test.py::TestTool.test_param_type_exception` | 9 / 6 | 94 | The first annotated argument is inspected before the unannotated second argument. |
| `tests/test.py::TestTool.test_return_desc_required_exception` | 10 / 7 | 118 | The first annotation precedes return-description policy. |
| `tests/tcp_latency_test.py::test_latencyPoint_return_is_float` | 1 / 1 | 11 | Direct call uses the declared port and timeout defaults. |
| `tests/tcp_latency_test.py::test_latencyPoint_unreachable_host` | 2 / 2 | 6 | An unreachable destination still allows an attempt. |
| `tests/tcp_latency_test.py::test_tcpLatency_multiple_runs` | 3 / 3 | 22–24 | The local iteration count is ten. The first iteration suffices. |
| `tests/tcp_latency_test.py::test_tcpLatency_valid_list_return` | 4 / 4 | 29 | The default count of one supplies a first probe. |

### [072 · llm-tool](../prism-v1/screen/prism_072.json)

`native-package-v1` requires a working Maturin installation of the exact
captured package with its declared source root and available native child.
An authenticated build declaration establishes the intended names. It does
not establish installation, successful native initialization or absence of
external interference. Assume ordinary import of that child without edits
to the Python namespace beyond publication. No native function behavior is
modeled. The test's line 6 resolves via the initializer's wildcard export.
The helper guard in `python/llm_tool/tool.py` at line 44 is different on both
sides. Base inspects an attribute. Head first compares identity with str.
There is no claim about either branch result.

For decorated callers, source establishes the default policy, immutable
captures, application of the returned local function, absence of a docstring,
first non-skipped parameter and presence of its annotation. The operation
is reached while constructing the right side of a mapping write, before
attempting the write itself. The call at base 86 / head 88 is earlier than
any later return-metadata rejection. Use the inherited CPython 3.12 model of
inspect.signature on plain functions, including the private Parameter
default slot and empty sentinel. No introspection of live target objects
occurs. A nonempty docstring in
`tests/test.py::TestTool.test_return_type_required_exception` needs a native
parser at base 61 / head 63 before parameter inspection. It remains missing
under draft A and uncertain in the disagreement analysis. Conversely,
`tests/test.py::TestTool.test_param_desc_exception` enables the earlier
description requirement. The call pass stops before the conversion.
The three edited test definitions retain their prior ranks.

### [145 · tcp-latency](../prism-v1/screen/prism_145.json)

`socket-setup-v1` requires ordinary clock and delay behavior, successful
IPv4 stream allocation and valid timeout installation in the former setup.
Both calls route via the initializer's wildcard. For forwarded probes, the
first iteration at lines 73–77 has a nonnegative sleep and passes bound
arguments to the same helper. In `tcp_latency/tcp_latency.py`, the base
witness is the connect attempt at 118 and the head witness the connection
factory call at 115. Both are inside the protected block. No network
result, shutdown or successful measurement is asserted. The negative-run
control has no first iteration. No socket or timer was used by the proof.

## Boundaries and reproduction

Plain functions, already loaded local imports, immutable aliases, stored
callables, explicit invocation, local closures and a direct unshadowed
unittest.TestCase with optional supported setUp writes are recognized.
A single local pytest fixture can supply a function. Under
`pytest-provider-v1`, ordinary pytest selects the provider without plugin
interference. Only direct, synchronous, parameterless fixture declarations
with the bare fixture decorator qualify. Supplying a
value and calling it are separate steps. The fixture and setup extensions
have authored coverage here. No unseen project gain is inferred from it.

A revision uses at most 32 files, 150,000 characters and 30,000 parsed nodes.
Nesting stops at depth 20, reserving three extra levels per try block.
A skipped Boolean operand, private class name, unknown implicit class slot
or invalid declaration context can block a proof. These checks cover
specific invalid AST contexts and do not certify full Python compilability.
Import recursion stops at six active modules. A namespace permits at most
256 writes across the loaded graph. Calls allow eight simultaneous frames,
12 invocations of source-defined functions, 300 prefix visits and 32 events
per side. Six local function identities and eight immutable captured cells
per definition are the limits. A first loop iteration or at most one
explicitly skipped parameter is supported. Unsupported continuation, mutation,
active package setup or an unknown owner vetoes the claim. The independent
consumer builds new ASTs, checks declarations and package membership, binds
arguments and requires every event and exact terminal location. Neither
pass can weaken an existing recommendation.

Development profiling of the repeated syntax walks on 072 and 145 found
72 and 22 calls to the lexical binder respectively. A bounded per-revision
table now stores up to 128 immutable name sets keyed by the owning AST for
one entry file. The same prepared traversals used 34 and 13 calls. A cold
walk discards this table for each test. No conclusions, receiver state,
event histories or syntax objects pass to the independent verifier. These
diagnostic counts do not replace the release benchmark.

```sh
.venv/bin/pytest --no-cov tests/test_meridian_reach.py
make evaluate-meridian audit-meridian
```

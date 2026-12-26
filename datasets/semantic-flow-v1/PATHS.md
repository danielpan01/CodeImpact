# What the evidence establishes

These examples are **development data**. Read the [isolation ledger](ISOLATION.md)
for the other 109 removals, the 52 retained Valideer controls, timezone
inputs and the Colorlog veto. All ranges are one-based and inclusive.
Use `make explain-semantic-flow CASE=… TEST=…` to inspect a decision,
including any earlier path. Keep changes in membership, verification of an
existing explanation and diagnostic observations separate.

## Stored calls and returned instances

A binding at capture time and a method lookup on the eventual receiver
are distinct obligations. The [receiver layer](../../scripts/semantic_receiver.py)
checks both snapshots before admitting a proposed addition from the older
engine. It requires an ordinary class, a single applicable definition, a
known built-in decorator in its actual lexical environment, stable imported
names and no unmodeled writes. Refuse a private name that Python would
mangle. Dunder special names have different lookup rules. Inheritance,
an alternate definition, indirect mutation, custom allocation, decorators
or an unknown class-body effect can all stop the proof. A rejected
proposal never authorizes deleting an older independent path. The older
reader's independent binding checks remain in force as well.

The [torrentool path](../receiver-dispatch-v1/PATHS.md) for
`tests/test_bencode.py::test_decode_simple` survives, including the
final list terminator at `Bencode.decode`. The edited `test_bogus` and
six binary uncertainties remain. [Five different callers](ISOLATION.md)
can now be withheld after closing both registration and execution paths.

For a new instance, track the export, a stored factory and ordinary
aliases, bind arguments, inspect construction, check the return and
follow that same object to the writer. A conditional return, rebinding,
escape or an intervening unsupported operation stops propagation. A
resolved ordinary constructor alone cannot prove that a later statement
executes. The [general rule's controls](../../tests/test_semantic_receiver.py)
exercise positive class and static methods, direct returns and unsafe
mutations. This capability made **zero** measured additions or upgrades.

### recv_document

`tests/test_ass.py::TestDocument.test_dump_encoding` stays at whole-head
rank 2 with its original conservative explanation. The directly edited
`tests/test_ass.py::TestDocument.test_parse_dump` stays first. No control
for defaults, section dumping or exceptions becomes a recommendation.

In both [snapshots](../receiver-dispatch-v1/screen/recv_document.json),
test import 16 and `ass/__init__.py` 15 and 17 connect the stored method
and its alias to `ass/document.py` 77–125. Test lines 38–43 use four
BOM-aware decoder spellings. The authenticated `tests/test.ass` is
1,614 bytes, blob `c52fa19142921bb4af2d40484648d94ee67dc14a`,
SHA-256 `771a353a1fbed766dca08557186315bc1d7568a20fe5379e60034aed8558ff88`.
The first header is `[Script Info]`. All observations are over captured
bytes and syntax. CodeImpact never opens the named fixture as an upstream path.

`cls()` at 81 goes through 61–62. A local is populated at 85–116 and
119–123, then returned at 125. On normal completion the last return
feeds test 46–48 and `Document.dump_file` 145–148. The changed
section loop is 150–152 before and 151–157 after. Even assuming ordinary
file and context-manager entry, section construction and typed line
conversion can fail before the object returns. Warning handling and
a nonempty mapping also matter. The [specific trace](../../scripts/semantic_document.py)
is diagnostic only. It establishes neither loop entry nor successful output.

## Two bilateral exclusions

### recv_number

`tests/json5kit_test.py::test_json5_to_json` loses its whole-head rank 2
fallback. Inspect [the pinned input](../receiver-dispatch-v1/screen/recv_number.json).
The sole parameter row at 115–133 / 117–135 supplies two invocations
at 136–137 / 138–139. The entry in `src/json5kit/__init__.py`
399–400 / 401–402 uses `Json5Parser` 57–396 / 57–398. Its primitive
dispatch at 175–216 handles these values before the numeric path at
207–208. `parse_number` 278–294 / 278–296 gains signed handling.

The [cursor](../../scripts/semantic_literal.py) records zero-based
half-open spans in the decoded literal. It visits two identifier keys
at 31–34 and 67–79, a quoted key at 233–244, comments at 43–50,
81–99 and 252–258, and an array at 120–215. Both calls see three
strings and null. Digits inside a key, string or comment do not put
the cursor at a numeric value. A numeric array element, a signed
value, an unknown row or an unsupported grammar vetoes exclusion.
The guard outcome and any resulting number need no computation.

The [source check](../../scripts/semantic_parser.py) also checks the
parser implementation against the recognized transitions, helper
bindings, parameter effects and runner setup. A second traversal checks
all dependencies including the companion edit. `test_json5_roundtrip`
stays a direct edit including the signed parameters.
`test_json5_visitor_transformer` remains selected. The transformer
argument path escapes the finite input proof.

### recv_nested

`tests/test_parser.py::TestParser.test_is_valid_wrong` loses unchanged
rank 2. In [both revisions](../receiver-dispatch-v1/screen/recv_nested.json)
test 7–8 and 16–21, import 1, package export 1 and
`nested_multipart_parser/parser.py` 9–10 establish the data and
constructor. Validation at 60–67 / 64–71 reaches the ordered iteration
at 46 / 50. The first key is `key[]]]`. The audited split shape
at 12–27 gives one part `key`. Reconstructed length 3 differs from
7. Line 26 raises before `set_type` 29–40 / 29–44. Its handler
65–66 / 69–70 returns through 67 / 71. The later property at
69–76 / 73–80 provides no alternate setter path.

The [exception proof](../../scripts/semantic_exception.py) never runs
an upstream regular expression. It requires this supported syntax,
ordered first failure, a matching handler and no finally or subsequent
independent work. A valid prefix followed by a failure cannot undo
a setter invocation. The non-invocation control `test_is_valid_no_call`
stays out. Valid cases, `tests/test_drf.py::TestDrfParser.test_querydict_mutable`
and both direct edits `test_parser_rewrite_key_boject` and
`test_parser_rewrite_key_list` stay in.

## aiohttp_methods

The only two uncapped development misses in #175 are now **conditional**
additions. Their unchanged ranks are 26 and 27, whole-head 27 and 28.
Neither increases affected counts at budgets through ten. The scenario
and exact external source versions are in [CONTRACTS.md](CONTRACTS.md).
The repository leaves aiohttp unpinned. Without those assumptions
(`Experiment(..., scenario=None)`) the two recommendations remain absent.
The [controls](../../tests/test_semantic_engine.py) check both outcomes.

* `tests/test_client.py::test_add_trace_request_ctx` constructs a fresh
  `TraceConfig` and registers a local callback on its still-mutable
  signal. Registration precedes client construction at 168 on each side.
  No callback delivery or eventual request is asserted.
* `tests/test_client.py::test_additional_params` evaluates the
  `BasicAuth` constructor first. The accepted literal credentials meet
  the audited constructor preconditions. The call at 468 / 479 enters
  the shared helper at 28–38, which constructs the client at 37.

Both enter `aiohttp_retry/client.py::RetryClient.__init__` 190–211.
Line 210 reaches `aiohttp_retry/retry_options.py` 46–69 and its
super call 58–65 reaches `RetryOptionsBase.__init__` 14–38. The actual
edit at 35 changes assignment to normalization. No success of a network
operation, scheduling, authentication or behavioral difference follows.
See also the [original model and blockers](../http-dispatch-v1/PROOF.md).
The prerequisite rule declines conflicting imports, constructor overrides,
invalid arguments, mutated callbacks and unsupported setup sequences.

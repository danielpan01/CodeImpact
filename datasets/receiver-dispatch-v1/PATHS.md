# Development traces

Review the [prior labels](../argument-dispatch-v1/screen/annotations.json)
and [earlier observations](../argument-dispatch-v1/FRESH.md). The
[ID ledger](DECISIONS.md) enumerates changed selections and retained
controls with per-side line numbers. The [comparison CLI](GUIDE.md)
returns the complete prior or current evidence and decision.

## Stored class receiver · [torrentool](../argument-dispatch-v1/screen/arg_bencode.json)

`48c5e480900714803035f74528bb18ca8d2cbb57` →
`9079c1ddd436af5b969685e5a4cfda02a2ee8d0c`.

Both revisions of `tests/test_bencode.py::test_decode_simple` import
`Bencode` at L3 through `torrentool/api.py` L5 from `torrentool/bencode.py`
L11. Assignment L8 captures `Bencode.read_string`. The receiver is the
class itself. The frozen trace checks local alias rebindings, changed
classes, inheritance, indirect writes, module-level builtin shadowing,
eager calls on the binding path and registration.

Release review exposed two unsupported synthetic cases. An external
read of `Reader.__read` cannot use an ordinary double-underscore method
by that spelling, and a class member named `classmethod` can shadow the
decorator inside the class body. The original trace can accept both.
The [release reader](../../scripts/evaluate_receiver_dispatch.py) now
checks the declaring class on each side of every new stored path against
the authenticated input. It rejects these cases before displaying or
replaying a result. The frozen inference code and observations are intact.
Neither hazard is present in the recorded path.

Before L44 the assertions at L36–42 must succeed. The first two calls
consume the complete payloads `spam` and the empty string. The next
four parse integers 3, −3, 4 and 0, consuming their own delimiters.
The source cursor and returned scalar are checked against each literal
comparison. L44 supplies `l4:spam4:eggse`. In `read_string`, the
non-bytes argument becomes ASCII bytes, `byte_keys` defaults to
`None` and `cls.decode` receives both at base L189 and head L196.
The same class is bound to `cls` again.

| Zero-based input range | Decoder step |
| --- | --- |
| [0,1) | Start list, push the creator on both stacks |
| [1,7) | Length four, consume `spam` |
| [7,13) | Length four, consume `eggs` including its initial `e` |
| [13,14) | Terminator at the cursor, enter L162 |

The test reaches `compress_stack()` at base L163 and head L164 inside
the new exception handler's try block. This establishes the call.
The valid list supplies a container, so this example does not establish
delivery of the new exception. An unmatched `e` also reaches compression
with an empty container stack. The directly added
`tests/test_torrent.py::test_bogus` remains first. Its second malformed
string has that unmatched terminator at offset six. The first encounters
`b` instead. The scanner declines incomplete fields, unknown arguments,
non-ASCII inputs, nested containers and dictionaries. The first valid
witness suffices without evaluating the remaining assertions.

The stored slice adds one resolved path in both revisions at rank 14
whole-head and 13 unchanged. Capped recall stays fixed. A positive-only
rule cannot remove `test_decode_errors` on the invalid prefix or
`test_from_string` on a scalar. The companion module also has a direct
edit and the experiment has no closed negative contract for Torrent
construction or setters. Six binary cases stay uncertain. A payload
or a terminator inside their absent byte streams cannot be inferred
from fixture names.

## Sibling validators · [LocalizationKit](../argument-dispatch-v1/screen/arg_tokens.json)

`675b08241b039b7569ce495064f596dbc5d8888c` →
`7773efc36a4f6b33522d18291d327dc5bf96adbb`.

The ordinary `configuration` fixture in `tests/conftest.py` resolves
`tests/config.toml` relative to its own path. Both authenticated texts
set `blacklist = []`. Missing `opt_in` uses the empty list default.
Check the package entry point, imports and concrete class surfaces
against the discovery loop. `run_tests` at `localizationkit/__init__.py`
L51–70 filters by blacklist and opt-in state before construction.
Eight candidates remain. `InvalidTokens` inherits the false opt-in
default. The optional import of `TokenAdjacency` during collection cannot
make that opt-in class eligible.

Keep `tests/test_base_calls.py::test_base_call`. Its L14 registry call
includes `InvalidTokens`, with inherited `LocalizationTestCase.execute`
at `localizationkit/tests/test_case.py` L75 calling `self.run_test()`
at L81. The selected implementation compiles the edited pattern at base
L24 and head L31, then changes match filtering at L27 → L34.
This is a selection and dispatch trace under normal setup. The existing
graph witness remains conservative. Keep the directly edited
`tests/test_invalid_tokens.py::test_invalid_tokens` too.

Each of twelve other dedicated tests constructs a different concrete
sibling at every accepted site. Even validators skipped by registry
policy can be explicitly constructed. The inherited receiver calls
that sibling's own method. No change to class creation, config, package
imports, fixture setup or registration remains after isolating the edit.
Each withheld witness was a module fallback. The fixture shape, class
bases, methods, imports and client grammar are deliberately restrictive.

## Extraction and loading · [tomlparse](../argument-dispatch-v1/screen/arg_config.json)

`a50b217df95646a1ffac4b9cb35d03383938bff0` →
`714280524f7c00340b83ccb9efc0f9b65d494cde`.

All ten clients construct `tomlparse.argparse.ArgumentParser`. The
four controls call `extract_args` at L67. It queries the standard
superclass with an empty list at L72 and then uses the supplied
arguments or `sys.argv` and namespace at L73. Even a nonempty config
string here does not invoke the override. The local namespace class is
empty. Comparing defaults and changed values supplies no other loader.

The override extracts arguments and reads the namespace. Its empty
config guard is at L122 → L121. A nonempty path delegates at L127 →
L126. Five tests take this route and the sixth (`test_remove_nested_keys`)
calls `load_toml` directly after extraction. Preserve all six. Base
L93–94 opens the path then passes a file object to the loader. Head
L93 passes a path to the loader. `test_missing_toml` reaches the
attempt with `./tests/missing.toml` on both sides. Successful opening
or parsing is unnecessary for this judgment.

## Scope of the proofs

The negative slices require complete pinned layouts and authenticated
supplemental records. They retain a recommendation on any unsupported
shape. The prior report must have a conservative witness. Every
outgoing edge is checked for changed dependencies, alternate calls,
one-sided paths and fixtures. The graph check supplements the source
check where a receiver call, dynamic discovery or fixture is absent
from the graph. The validator and superclass contracts are specific
to the inspected layouts. They do not establish general Python or
pytest equivalence.

The fourth former holdout, `arg_timezone`, stays unchanged. It requires
a decoder instance, date extraction and offset-sensitive dispatch
through a different implementation. No new rule closes this path.
All previous recoveries, exclusions, uncertain observations and human
review status remain subject to the original release rules.

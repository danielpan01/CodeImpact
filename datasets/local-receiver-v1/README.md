# Fresh local receivers across range loops

**The affected local test moved from sixth to first.** The new call edge
raises its score from 40 to 81. The other 18 recommendations retain their
exact scores and witnesses. Both draft-affected tests remain selected
without a budget. The second, `LegacyShortUUIDTest.test_random`, remains
sixteenth and outside all four budgets.

This is a regression measurement on the [previously held-out shortuuid
change](../heldout-ranking-v1/README.md). The sample informed the rule.
All 19 definitions have frozen source drafts, with 2 affected, 17 unaffected,
zero uncertain and zero unreviewed. Independent review is pending.
No upstream tests were run.

## Exact rankings

The full pair and production-only projection have the **same** picks,
misses, scores and evidence. The projection applies the head
`shortuuid/main.py` to the base. The five other edits are outside Python.
Both scopes run independently, and the gate checks equality of the
supported inputs and results. The unchanged universe is the whole head.

The table lists both rankings in pick order. Every definition below has
the prefix `shortuuid/test_shortuuid.py::`. Take the first K rows in the
corresponding column for each budget.

| Rank | Frozen predecessor | Local receiver |
| ---: | --- | --- |
| 1 | `ClassShortUUIDTest.test_alphabet` | `ClassShortUUIDTest.test_random` |
| 2 | `ClassShortUUIDTest.test_decoding` | `ClassShortUUIDTest.test_alphabet` |
| 3 | `ClassShortUUIDTest.test_encoded_length` | `ClassShortUUIDTest.test_decoding` |
| 4 | `ClassShortUUIDTest.test_encoding` | `ClassShortUUIDTest.test_encoded_length` |
| 5 | `ClassShortUUIDTest.test_generation` | `ClassShortUUIDTest.test_encoding` |
| 6 | `ClassShortUUIDTest.test_random` | `ClassShortUUIDTest.test_generation` |
| 7 | `CliTest.test_decode_command` | `CliTest.test_decode_command` |
| 8 | `CliTest.test_encode_command` | `CliTest.test_encode_command` |
| 9 | `CliTest.test_shortuuid_command_produces_uuid` | `CliTest.test_shortuuid_command_produces_uuid` |
| 10 | `DecodingEdgeCasesTest.test_decode_dict` | `DecodingEdgeCasesTest.test_decode_dict` |

| K | Affected hits before → after | Precision before → after | Recall before → after | Displaced from the budget |
| ---: | ---: | ---: | ---: | --- |
| 1 | 0 → 1 | 0/1 → 1/1 | 0/2 → 1/2 | `ClassShortUUIDTest.test_alphabet` |
| 3 | 0 → 1 | 0/3 → 1/3 | 0/2 → 1/2 | `ClassShortUUIDTest.test_encoded_length` |
| 5 | 0 → 1 | 0/5 → 1/5 | 0/2 → 1/2 | `ClassShortUUIDTest.test_generation` |
| 10 | 1 → 1 | 1/10 → 1/10 | 1/2 → 1/2 | None |

The predecessor misses both `ClassShortUUIDTest.test_random` and
`LegacyShortUUIDTest.test_random` at K=1, 3 and 5. At K=10 it misses only
the legacy test. The successor misses only that legacy test at every
budget. Every slot is filled and no uncertain or unreviewed test is picked.
No affected pick is displaced. Unbudgeted selection stays at 2 TP, 17 FP,
0 FN and 0 TN.

## Both revisions, separate proof

The [capture and Git receipts](../heldout-ranking-v1/case.json) pin
`d131d16b28f8a577a3d102ebe279084320a37549` and
`5dda33eb1839c491c3f36ce70329527b32e1e9a3`. The analyzer reads syntax
only, under the original assumption of ordinary imports on a common
supported interpreter.

1. The test module imports `unittest` at line 4 and `ShortUUID` from
   `shortuuid.main` at line 16. The import precedes the path adjustment
   at 19. The plain `unittest.TestCase` subclass starts at 69. The test
   at 87–93 has no setup override, decorator or other parameters. The
   class call at 88 resolves to `shortuuid/main.py::ShortUUID` at 42
   in each index. The package initializer re-exports names and the CLI
   declares functions. Its main guard does not run on import. Module
   initialization constructs a separate global instance and binds methods.
   It does not replace the class or its instance methods.
2. The class inherits only `object`. Lines 43–47 bind the omitted argument
   to `None`, select a literal alphabet and call the setter. The setter
   (114–123 before, 113–122 after) constructs a sorted list of 57 unique
   characters. The successful length check stores just `_alphabet` and
   `_alpha_len`. The property at 49–52 gives 22 because
   `57**21 < 2**128 < 57**22`. Neither field shadows the ordinary
   `random` method. No hook replaces construction or attribute lookup.
3. The first loop binds only `i` over `range(1000)`. At line 90
   `su.random()` uses the default length. The second loop binds the
   same counter over `range(1, 100)`. At 93 `su.random(i)` takes a
   positive length from 1 through 99. The two calls use the same local
   without passing it to another callable or rebinding it. The assertions
   compare builtin lengths with an integer or the exact counter.
4. Before, lines 102–108 use `os.urandom`, hexadecimal conversion,
   `int_to_string` (10–26), padding and a length slice. The helper reads
   the alphabet without changing it. After, lines 102–107 join one
   `secrets.choice` character per iteration. Under normal returns both
   yield strings of the requested length. Neither stores to or exposes the
   receiver. The proof describes static call sites, without claiming
   successful runtime execution or 1,099 observed calls.

### Witnesses and limits

The new `call` goes from `ClassShortUUIDTest.test_random` directly to
`shortuuid/main.py::ShortUUID.random`. It records lines 90 and 93 separately
in each revision, with the target ranges above. One distinct incoming
caller at distance one gives `90 - 10 + 1 = 81`. Only the two corresponding
unresolved-call diagnostics disappear. All 67 old graph edges remain.

The former local witness and the other five `ClassShortUUIDTest` picks
use a `call` to `shortuuid/main.py::ShortUUID` followed by a conservative
`module` edge to `shortuuid/main.py::<module>`. The same types apply to
`DecodingEdgeCasesTest.test_decode_dict`. The three CLI picks, the legacy
generation bypass and the legacy random test use a `module` edge to
`shortuuid/test_shortuuid.py::<module>` and an `import` edge to
`shortuuid/main.py::<module>`. Each of these fallback paths scores 40
and holds in both revisions. The alphabet and UUID-generation controls
still bypass the changed method. This milestone does not prune fallbacks.

The complex package relies on audited syntax for initialization, peer
tests, helper bodies, the length property and each version of the method.
The caller, constructor flow and setter stores are checked separately.
A smaller two-module form supports renamed classes with a literal setter
and a constant string return. Other setup or mutation patterns decline.
A broader receiver proof needs fresh validation.

The remaining missing link is the module assignment
`random = _global_instance.random` at 136 before and 135 after. The test
imports that bound method on line 14 and calls it at 64 and 66. Proving
the global instance and the lifetime of that alias is separate work.

## Offline replay

Run `make evaluate-heldout-ranking` for the original comparison and
`make evaluate-local-receiver` for the successor. Use
`.venv/bin/python -m scripts.evaluate_local_receiver --reverse` to reverse
snapshot order. The successor replays the frozen comparison, checks the
[engine transition](../../benchmarks/local-receiver-v1-preservation.json)
and validates both new graphs against the source indexes. It writes
`reports/local-receiver-v1.json` only after matching the
[pinned successor](successor.json). Each projection records exact budget
IDs, misses and displacements. Both use the common witness and typed edge
tables, including the earlier constructor witness. Stable report hashes
exclude only `stats.elapsed_ms`.

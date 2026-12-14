# Imported bound methods on the shortuuid regression

**Both draft-affected tests now occupy the first two slots.**
The local test keeps first place. The legacy test moves from sixteenth
to second. No affected pick is displaced. All 19 definitions still receive
a recommendation, including 17 draft false positives.

This sample informed development. It measures a regression against
[frozen source drafts](../heldout-ranking-v1/labels.json). Independent
review remains pending. There are no uncertain or unreviewed definitions.
All findings describe static reachability. No captured Python was run.

## Picks, misses and evidence

The full pair and production-only projection are replayed separately.
Their supported Python files are identical because the other five edits
are outside Python. Scores, paths and rankings agree in both projections.

Every ID below starts with `shortuuid/test_shortuuid.py::`. Each budget
takes the first K rows. The prior column gives the rank in the
[local-receiver replay](../local-receiver-v1/README.md).
The last column identifies the exact path described below the table.

| Rank | Prior | Test | Score | Evidence |
| ---: | ---: | --- | ---: | --- |
| 1 | 1 | `ClassShortUUIDTest.test_random` | 82 | Local call |
| 2 | 16 | `LegacyShortUUIDTest.test_random` | 82 | Imported call |
| 3 | 2 | `ClassShortUUIDTest.test_alphabet` | 40 | Constructor |
| 4 | 3 | `ClassShortUUIDTest.test_decoding` | 40 | Constructor |
| 5 | 4 | `ClassShortUUIDTest.test_encoded_length` | 40 | Constructor |
| 6 | 5 | `ClassShortUUIDTest.test_encoding` | 40 | Constructor |
| 7 | 6 | `ClassShortUUIDTest.test_generation` | 40 | Constructor |
| 8 | 7 | `CliTest.test_decode_command` | 40 | Import |
| 9 | 8 | `CliTest.test_encode_command` | 40 | Import |
| 10 | 9 | `CliTest.test_shortuuid_command_produces_uuid` | 40 | Import |

All four evidence forms hold **in each revision**.

* **Local call** goes directly to `shortuuid/main.py::ShortUUID.random`
  by a `call` at 90 and 93. This edge is unchanged.
* **Imported call** goes to the same method by a new `call` at 64 and 66.
  The prior recommendation used the import path below. It remains in the
  graph. The new witness replaces that fallback in the ranking.
* **Constructor** goes by `call` to `shortuuid/main.py::ShortUUID`, then
  by `module` to `shortuuid/main.py::<module>`.
* **Import** goes by `module` to `shortuuid/test_shortuuid.py::<module>`,
  then by `import` to `shortuuid/main.py::<module>`.

The last two paths are conservative. All 17 draft-unaffected definitions
retain these paths and scores. Eleven have constructor evidence and six
have import evidence. In particular, `ClassShortUUIDTest.test_alphabet`
at 95–116 manipulates local alphabets and uses the codecs and UUID
generation. `LegacyShortUUIDTest.test_generation` at 23–27 uses the
separate `uuid` alias, UUID4 or UUID5 and `encode`. Neither invokes the
edited method. No fallback was pruned.

| K | Precision before → after | Recall before → after | Remaining affected miss | Displaced |
| ---: | ---: | ---: | --- | --- |
| 1 | 1/1 → 1/1 | 1/2 → 1/2 | `LegacyShortUUIDTest.test_random` | None |
| 3 | 1/3 → 2/3 | 1/2 → 2/2 | None | `ClassShortUUIDTest.test_decoding` |
| 5 | 1/5 → 2/5 | 1/2 → 2/2 | None | `ClassShortUUIDTest.test_encoding` |
| 10 | 1/10 → 2/10 | 1/2 → 2/2 | None | `DecodingEdgeCasesTest.test_decode_dict` |

The legacy test was the only affected miss at every prior budget.
Without a budget the matrix remains 2 TP, 17 FP, 0 FN and 0 TN.
All 68 prior edges survive. Two distinct incoming test IDs at distance
one give each resolved call a score of `90 - 10 + 2 = 82`. The existing
stable-ID tie-break puts the local test first. It previously scored 81,
and the legacy test scored 40. Only the two unresolved diagnostics for
`random` at 64 and 66 disappear.

## Assignment and invocation in the captured source

The [frozen pair](../heldout-ranking-v1/case.json) pins
`d131d16b28f8a577a3d102ebe279084320a37549` and
`5dda33eb1839c491c3f36ce70329527b32e1e9a3`.
The analyzer checks each snapshot independently under the existing
ordinary-import and normal-return assumptions.

| Operation | Base lines | Head lines |
| --- | ---: | ---: |
| `shortuuid/main.py` class, initializer and default length property | 42–52 | 42–52 |
| Setter | 114–123 | 113–122 |
| `_global_instance = ShortUUID()` | 132 | 131 |
| `random = _global_instance.random` | 136 | 135 |
| `shortuuid/test_shortuuid.py` import | 14 | 14 |
| `LegacyShortUUIDTest.test_random` calls | 64, 66 | 64, 66 |
| Target `ShortUUID.random` | 102–108 | 102–107 |

1. The class inherits from `object` with ordinary construction and
   attribute lookup. Its omitted argument takes the literal alphabet.
   The setter deduplicates and sorts the 57 symbols and writes only
   `_alphabet` and `_alpha_len`. Neither shadows the method. The property
   gives length 22 because `57**21 < 2**128 < 57**22`.
2. Reading the plain function through that instance binds its function
   and receiver at assignment. The other exports only capture methods.
   Package initialization re-exports the names, and CLI import declares
   functions without invoking the command. The test imports directly
   from `shortuuid.main` before the path adjustment at 19. The legacy
   alphabet test changes data and restores it at 59 on normal completion.
   It never rebinds the saved method. The CLI patches target printing.
3. The plain TestCase has no setup override. The first assertion calls
   the imported name with no arguments and checks length 22. The second
   calls the same name with the positive counter over `range(1, 100)`.
   The counter is the only local store. The base implementation converts
   random bytes and pads and slices the encoded integer. The head joins
   one choice per character. Each reads the initialized alphabet and
   leaves lookup and the receiver intact. Only the invocation lines are
   evidence of calls.

The bounded rule also accepts a renamed passive two-file example. It can
distinguish a later inert class or instance attribute replacement from a
write before capture. Unknown imports, escapes, dynamic stores, custom
lookup and unverified setup retain conservative behavior. See the
[architecture](../../docs/ARCHITECTURE.md#imported-bound-methods) for scope.

## Reproduce offline

Run `make evaluate-heldout-ranking`, `make evaluate-local-receiver` and
`make evaluate-bound-alias`. Use
`.venv/bin/python -m scripts.evaluate_bound_alias --reverse` to reverse
snapshot order. The gate checks the [engine transition](../../benchmarks/bound-alias-v1-preservation.json),
both historical receipts and the [new receipt](successor.json) before
writing `reports/bound-alias-v1.json`. Each projection includes the
before and after budget rows. The shared witness and typed edge tables
retain all source ranges. Stable analyzer digests exclude only
`stats.elapsed_ms`.

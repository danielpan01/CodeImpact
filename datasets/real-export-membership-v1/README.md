# Fresh export membership search

**Ranking is unmeasured.** No change in the [declared search](PROTOCOL.md)
had an unchanged test that read the edited export list and tested a common
input with a different membership answer. No candidate reached the
named-import bypass, licensing, capture or labeling stages. There was no
independent review. No upstream code ran.

The intended comparison was CodeImpact at
`cfb6880c58ac5ee6c0dc432c5e7b07a97850570b` and
`7850aa50a00ae57cb748a199fbc2fa442feea5bc`. Neither engine ran on
candidates. The full and production-only comparisons are both null.
At 1, 3, 5 and 10 slots there are no estimates for picks, misses,
displacements, precision, recall or uncertain picks. Uncapped false
positives and revision-specific recommendation evidence are also
unavailable. The [Multidict regression](../export-membership-v1/README.md)
measures a read of reordered data with two unchanged true answers.
It cannot answer the new question.

## What the search found

The [ledger](search.json) records 15,296 adjacent first-parent pairs.
Of 32 declared repositories, 17 reached the 600-pair cap and 13 reached
the root sooner. GitHub returned `Repository not found` for both bare
clone and `ls-remote` at the declared slugs `pydantic/annotated-types`
and `python-dateutil/dateutil`. These two gaps have no screened pairs.
No substitute repositories were added.

| First exclusion | Pairs |
| --- | ---: |
| No changed package initializer | 14,304 |
| No difference between supported literal sequences, or no comparable pair of assignments | 908 |
| Sequence changed with the same set of names | 6 |
| Addition or removal without a common supported test file mentioning `__all__` | 76 |
| Addition or removal with only comments or string contents in tests | 2 |

The final two rows cover 78 changes across 82 initializer paths. At the
pair level 60 only add names, nine only remove names and nine do both.
The screen inspected 1,783 test-file occurrences across the 156 trees,
counting the same file again in each revision. An independent Git text
search over Python blobs with the same filename and directory filters
agreed on every test path mentioning `__all__`. In 76 pairs neither
revision had a mention. The remaining two pairs are below.

## Closest apparent readers

Both changes add a name to `isort/stdlibs/__init__.py`. Each name
would answer false then true **if queried**. The captured test source
contains no such query.

| Pair in PyCQA/isort | Base tuple | Head tuple | Added name |
| --- | --- | --- | --- |
| 14 | [f756e56 lines 4–17](https://github.com/PyCQA/isort/blob/f756e5653afcf6d79ec4d0240b1868cbebd8fafd/isort/stdlibs/__init__.py#L4-L17) | [0a09c78 lines 4–18](https://github.com/PyCQA/isort/blob/0a09c783808cfe77bb3269250f663ff733d23302/isort/stdlibs/__init__.py#L4-L18) | `py314` |
| 72 | [26cf27d lines 4–16](https://github.com/PyCQA/isort/blob/26cf27dcef72b2e2a99569b95462bd58bf1b7880/isort/stdlibs/__init__.py#L4-L16) | [724d5e0 lines 4–17](https://github.com/PyCQA/isort/blob/724d5e0bd3a343bf10991590dc7dffb3a1c49280/isort/stdlibs/__init__.py#L4-L17) | `py313` |

In each pair the same five test paths mention the spelling. Static AST
inspection on each side finds no name, attribute or explicit import of
`__all__` in those files. The screen preserves the test IDs and comparison
lines for seven unchanged definitions per pair. Their membership checks
examine output, error messages or sorted code.

For example, `test_check_newline_in_imports` looks for a success message
in captured output at [1005](https://github.com/PyCQA/isort/blob/0a09c783808cfe77bb3269250f663ff733d23302/tests/unit/test_isort.py#L1004-L1005)
and [1015](https://github.com/PyCQA/isort/blob/724d5e0bd3a343bf10991590dc7dffb3a1c49280/tests/unit/test_isort.py#L1014-L1015).
In the same file, `test_reexport` checks the order of names in formatted
source text at [5508–5514](https://github.com/PyCQA/isort/blob/0a09c783808cfe77bb3269250f663ff733d23302/tests/unit/test_isort.py#L5508-L5514)
and [5597–5603](https://github.com/PyCQA/isort/blob/724d5e0bd3a343bf10991590dc7dffb3a1c49280/tests/unit/test_isort.py#L5597-L5603).
That order-sensitive sample never reads the package tuple. Neither a
different predicate outcome in a test nor any runtime result was observed.

## Reproduction

Run `make evaluate-real-export-membership` offline. It checks the protocol
and ledger SHA-256 pins, repository order, budget, pair references and
exclusions, then writes `reports/real-export-membership-v1.json`. The gate
rejects an unresolved candidate. It does not fetch repositories or infer
source facts from the absence of recommendations.

For each accessible repository the ledger stores the observed default
branch tip and a chain beginning at the cutoff. For one-based position
`i`, head is `chain[i-1]` and base is `chain[i]`. An absent `checks[i]`
means no package initializer changed. For each set change, the ledger
includes initializer blob IDs, name deltas and the SHA-256 digest of each
side's supported test inventory. Hash Git tree order, concatenating the
blob ID, a space, the UTF-8 path and a NUL byte for each test file.

To independently repeat the source screen offline, supply local bare
repositories named by the final slug component plus `.git`, with all
objects reachable from the recorded tips. For example, the isort mirror
would be `/path/to/mirrors/isort.git`. The optional pass recomputes the
first-parent chains, changed initializers, literal export deltas, test
inventories and comparison locations. It needs no checkout.

```sh
.venv/bin/python -m scripts.search_export_membership --mirrors /path/to/mirrors
```

A follow-up search should start from actual membership expressions in
tests, then trace the tested names through export history. Include the
revision before a fix to a missing export, where the same assertion may
already exist. Keep reordered tuples and authored removals as separate
controls. The current search gives no basis for a scoring change.

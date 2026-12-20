# Postponed typing imports through a package

**Keep the candidate offline.** It removes all 22 draft false positives on
the development change and none of the 13 on the first eligible fresh
change. All protection and cost checks passed. There is no evidence of a
fresh improvement. The shipped analyzer, ranking, report schema and
[original audit](../annotation-impact-v1/README.md) stay unchanged.

[Protocol](PROTOCOL.md) · [Development trace and proof](PROOF.md) ·
[History decisions](search.json) · [Draft source review](labels.json) ·
[First result](first-result.json) · [Raw resource samples](resources.json)

## What was frozen

Started on clean main at `03c7d9d0e59f47da621cc0dd3c0177c9d8406149`.
Both predecessor reports matched before edits. The four earlier source
pairs now count as development data. The initial pass-through adapter
failed seven focused cases and passed 39. Further red tests caught
same-line fields, alias shadowing, builtin rebinding, missing evidence
on a single side and explicit client exports.

The protocol preceded history screening. The
[development freeze](freeze.json) pins the candidate, 57 authored pairs,
regressions, settings, benchmark, search and predecessor inputs. The
candidate was fixed before inspecting the batched leads. The
[holdout freeze](holdout-freeze.json) binds that freeze, snapshots,
license, source rationales, draft labels, ledger and timings before
the first holdout analysis. Independent review is pending. No candidate
change followed measurement.

## Search and source review

The 12 pinned histories produced 1,917 batched pairs. Stop rules count
1,752 decisions, through Tomli pair 35 and exhaustion of the remaining
11 prefixes. Of these, 1,107 had no qualifying child edit, 369 lacked
postponement on both sides, 241 had no typing binding delta, 31 had no
matching function, and four needed source review. Prior searches
mention the three rejected heads, but neither commit of the selected
pair occurred in the starting tree. The unit of freshness is a change.
Tomli shares an author and a closely related edit with Tomli-W.

| Lead in search order | Discovered base / head | Decision |
| --- | ---: | --- |
| hukkin/tomli 35, `5646e6923d` | 13 / 13 | First eligible change, `_parser.load` |
| agronholm/cbor2 22, `0b8d689f01` | 171 / 171 | Above 80 |
| agronholm/cbor2 60, `2eeaab89c8` | 170 / 170 | Above 80 |
| tinche/cattrs 63, `d1368b2dea` | 217 / 217 | Above 80 |

One of two possible slots filled. No replacement search. The
[Tomli capture](tomli_load.json) pairs base
`3dd938e0bf1287630cd18fb1fb09833f02d4ccfa` with
[5646e6923d895725aad7ecfa32be19861812d1fc](https://github.com/hukkin/tomli/commit/5646e6923d895725aad7ecfa32be19861812d1fc).
Copyright 2021 Taneli Hukkinen, [MIT](tomli.LICENSE). It includes raw
commit records, recursive trees, source hashes, licenses, project and
test configuration, and all 12 supported Python files per side
(42,950 → 42,945 bytes). Only bare objects and captured data were read.
Nothing was checked out, installed, imported or executed from upstream.

Only `src/tomli/_parser.py` changes. Both revisions postpone at 5.
Line 10 exchanges `BinaryIO` for `IO`, preserving `Any` and `NamedTuple`.
The only changed-name reference in either snapshot is the annotation
of `__fp` at 57, now `IO[bytes]`. The unchanged default is `float`.
The binary test reaches read, decode and delegation at 59–66. Text mode
still reaches the same TypeError. The helpers at 12–20, constants at
22–50, error at 53 and `Output(NamedTuple)` fields at 227–229 are
independent. No test reads the exposed child names or the hints.

The first caller in lexical order is `TestData.test_invalid` at
`tests/test_data.py:37–47`. All three test modules use a relative
import at line 9, 7 or 12. In both revisions `tests/__init__.py:9`
aliases Tomli as `tomllib`. Package lines 5 and 8 export `load`, `loads`
and `TOMLDecodeError`. Line 11 assigns the exception's module.
`test_module_name` observes that unchanged assignment at
`tests/test_error.py:43`. Ten tests call `loads`, two call `load`
(`tests/test_misc.py:24,35`) and one constructs the exception. The
[review](labels.json) covers every discovered ID, with ranges and
calls in each revision. No direct edit, removal, uncertain or unreviewed
definition. `fuzzer/fuzz.py::test_one_input` is outside discovery.

**Exact transfer failure.** The first failing guard excludes additional
package files `_re.py` and `_types.py`. The parser also imports those
siblings, defines other classes and has a nonliteral default. The
initializer exports and mutates an exception. The callers are unittest
methods behind an extra package alias. All 13 retained witnesses on
both sides have the same four hops from method to test module to
`tests/__init__.py` to `src/tomli/__init__.py` to the parser module.
Each scores 20. The direct three-hop proof cannot certify these paths.
Removing a file bound alone would not establish transfer.

## Results at fixed budgets

Each cell gives precision then recall as exact counts. A dash means
an empty denominator. Uncertain picks use slots and are outside precision
and recall. Unchanged and whole-head populations coincide except for
Termcolor, which has two edited tests. Both engines match unless split
below. No affected slot was lost in either population in any case.

| Real pair and population | K=1 | K=3 | K=5 | K=10 |
| --- | --- | --- | --- | --- |
| IO baseline | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |
| IO candidate | — · — | — · — | — · — | — · — |
| Mapping | 1/1 · 1/21 | 3/3 · 3/21 | 5/5 · 5/21 | 9/10 · 9/21 |
| Future annotations | 1/1 · 1/20 | 3/3 · 3/20 | 5/5 · 5/20 | 10/10 · 10/20 |
| RGB unchanged | — · 0/2 | 0/1 · 0/2 | 1/2 · 1/2 | 2/3 · 2/2 |
| RGB whole head | 1/1 · 1/4 | 2/2 · 2/4 | 2/3 · 2/4 | 4/5 · 4/4 |
| Fresh Tomli | 0/1 · — | 0/3 · — | 0/5 · — | 0/10 · — |

RGB has 1, 2, 3 and 5 uncertain unchanged picks and 0, 1, 2 and 5
whole-head picks. All five remain selected at full depth. The 57
authored pairs retain 15 affected and 42 uncertain selections and
remove six unaffected selections. The independent signature reader,
six readers beside an ordinary call, and the companion body edit all
retain their original evidence. The fresh sample has no affected test,
so its recall is undefined. Preservation on controls cannot establish
recall on new changes.

In [first-result.json](first-result.json), each case records exact
`removed` and ranked `retained` IDs, labels, direct edits, proof sites
and both stable report hashes. `witnesses` is keyed by ID, with edge IDs
pointing into `evidence_edges` for before and after sites. A retained
witness is stored once because the replay requires exact equality.
`unchanged` and `whole_head` include full rankings, uncertain and missed
IDs, exact picks and scores for every budget, including authored cases.
`both` means both strategies agree. The canonical analyzer digest omits
only elapsed time. The replay validates both reports against source
indexes, including surviving and deleted symbols.

## Resource gate

macOS 26.6.2 arm64, Python 3.12.0, hash seed 11. Each engine and pair
received a warmup with evidence validation, then six fresh processes
in alternating order. The clock covers one analysis including the
candidate proof. Process peak RSS includes interpreter and inputs.
The replay recomputes the budget decision from [frozen samples](resources.json).
Machine timings are excluded from fresh deterministic measurements.

| Pair | Median ms baseline → candidate | Change / allowed | Maximum RSS MiB baseline → candidate |
| --- | ---: | ---: | ---: |
| Tomli-W IO, 10 files per side | 93.044 → 106.182 | +14.120% / +20% | 51.67 → 51.16 |
| Traitlets, 34 files per side | 1,746.789 → 1,652.372 | −5.405% / +10% | 132.72 → 130.14 |

Both pass the additional 12 MiB maximum RSS allowance. Traitlets
(413,958 → 415,612 Python bytes) exits before the provider scan and
has identical output. Treat its lower median as run variation.

## Reproduce

```sh
make evaluate-postponed-imports
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_postponed_imports --reverse
cmp datasets/postponed-imports-v1/first-result.json reports/postponed-imports-v1.json
.venv/bin/python -m scripts.postponed_holdout
PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_postponed_imports
```

The last command prints new local samples without changing the receipt.
For optional history verification, give `scripts.postponed_holdout`
`--mirrors /path/to/bare-objects` with each repository named
`<project>.git` at its pinned tip and sufficient first-parent history.
Normal replay requires neither Git mirrors nor network access.

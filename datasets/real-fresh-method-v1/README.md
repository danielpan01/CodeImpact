# Fresh immediate-receiver ranking on Bracex

**At K=1, both engines pick `tests/test_brace.py::TestBraces.test_bash_cases`.**
The pick reaches the edited loop on a captured input. The immediate-method
resolver adds zero edges, recovers zero tests and displaces zero picks on this
change. All 13 recommended tests have score 40. The stable test ID breaks the
tie. Each engine's full stable report has SHA-256
`33c8766977cbdf3b6b9275c2c6166b4c1543b2094e52538f3c3a5b1175accfdb`.
[First measurement, including per-edge revision witnesses](first-result.json)

## Selection and capture

The predeclared order comprised five unused repositories, with up to 60
first-parent pairs each. Bracex was first. At the December 2024 cutoff its
`master` tip was `14645af4bf4de0e1abe4fd6c29bf98871f549273`. Among the
first 31 pairs, 14 had no production edit, nine had multiple production
edits, seven changed code outside method bodies, and one added or removed a
production file. Pair 32 qualified. The structural screen prefetched the
first 60 pairs. Eligibility review stopped at 32. The four later repositories
received no eligibility review. [Protocol](PROTOCOL.md) · [Ordered exclusions](search.json)

The base is `9619f81493ed234bd7cb5971caa6faf695c6d7a4`; the head is
`b11a36d94ef94e77846f3bbb5bc2602073047f91`. The complete supported snapshot
has six Python files in each revision. Only `bracex/__init__.py` differs.
The full change is therefore also the production-only projection. There is
no companion test edit. The capture retains both raw commit objects, recursive
trees, Python source and hashes, MIT license text, the two brace-data files,
and test invocation metadata. Both revisions' CI matrices list Python 3.6–3.9.
All inspection used Git objects and source text. [Upstream change](https://github.com/facelessuser/bracex/commit/b11a36d94ef94e77846f3bbb5bc2602073047f91) · [Captured provenance](case.json)

## Source proof in both revisions

* Use the unchanged `TestExpansionLimit.test_expansion_no_limit_iexpand` as
  the simplest positive. Line 231 calls `list(bracex.iexpand('{1..11}', limit=0))`.
  Iteration enters `iexpand`. Line 56 calls
  `ExpandBrace(keep_escapes).expand(string)` inside `enumerate`.
  The omitted constructor option binds to `False`. The method receives the
  nonempty string. The outer loop advances the inner generator before checking
  its own limit. The test's `list` forces iteration. [Test](https://github.com/facelessuser/bracex/blob/b11a36d94ef94e77846f3bbb5bc2602073047f91/tests/test_brace.py#L228-L231) · [Helper](https://github.com/facelessuser/bracex/blob/b11a36d94ef94e77846f3bbb5bc2602073047f91/bracex/__init__.py#L40-L59)
* Package initialization imports standard-library `itertools` and `re` and
  two constants from the captured `__meta__`. That module imports
  `collections.namedtuple` and `re`, defines `Version`, constructs the literal
  release version and obtains its canonical text. The package builds character
  lists and two regexes at lines 27–31. Its only `ExpandBrace` class binds
  directly to `object`; construction uses inherited `__new__`.
  Lines 128–133 set `detph` (the captured spelling), `expanding` and
  `keep_escapes`. No initializer store shadows `expand`, no attribute hook
  intercepts it, and the tests install no substitute. The method is an
  undecorated instance generator at line 390. [Base package](https://github.com/facelessuser/bracex/blob/9619f81493ed234bd7cb5971caa6faf695c6d7a4/bracex/__init__.py#L21-L56) · [Class](https://github.com/facelessuser/bracex/blob/b11a36d94ef94e77846f3bbb5bc2602073047f91/bracex/__init__.py#L125-L133) · [Metadata initialization](https://github.com/facelessuser/bracex/blob/b11a36d94ef94e77846f3bbb5bc2602073047f91/bracex/__meta__.py#L186-L190)
* Both revisions take the nonempty arm at line 396. The base iterates
  `self.get_literals(next(i), i, 0)` at line 398. The head binds its result
  there, checks it against `None` at 399 and iterates at 400. This is a
  defensive change. The author describes the top-level result as already
  non-`None`; calling the edited operation is sufficient for an affected
  reachability label. No runtime failure or output difference was measured.
  [Base method](https://github.com/facelessuser/bracex/blob/9619f81493ed234bd7cb5971caa6faf695c6d7a4/bracex/__init__.py#L390-L412) · [Head method](https://github.com/facelessuser/bracex/blob/b11a36d94ef94e77846f3bbb5bc2602073047f91/bracex/__init__.py#L390-L414)
* Eight parametrized tests call the unchanged `eval_brace_cases` classmethod,
  which consumes `iexpand` at line 120. Each table includes a nonempty row.
  The empty-string row of `test_empty_expand` takes the bypass, while another
  row from that same definition reaches line 398. For the K=1 test, the
  first captured brace-case row agrees with the expected first entry.
  Lines 181–186 reach the public `expand` helper, whose line 43 consumes
  `iexpand`. This trace assumes ordinary pytest collection with the repository
  root as cwd for the captured relative data files. CI invokes tox, whose
  recorded test command targets `tests`. These labels concern the captured
  test invocation; runner execution and third-party plugins were not measured.
  [Test data and source ranges](case.json) · [Per-definition rationales](labels.json)
* The four unchanged `TestVersion` tests construct, compare, render or parse
  version tuples. Importing `bracex.__meta__` initializes the package but
  never advances the expansion generator. All four are source-backed bypasses
  and remain unselected. [Version tests](https://github.com/facelessuser/bracex/blob/b11a36d94ef94e77846f3bbb5bc2602073047f91/tests/test_versions.py)

## Picks, misses and typed evidence

All 17 discovered tests were unchanged. The frozen labels contain 13 affected,
four unaffected and zero uncertain definitions. The inventory found zero
outside-discovery definitions. Labels were drafted and frozen before either
candidate analysis. Independent review is pending. [Freeze and engine hashes](freeze.json)

The order below is identical for both engines' combined and conservative-only
lists. All paths have evidence in **both** revisions. Each entry in the table
is a suffix of `tests/test_brace.py::`. Each two-hop witness ends at
`bracex/__init__.py::<module>`.

| Rank | Test ID suffix | Retained witness |
| ---: | --- | --- |
| 1 | TestBraces.test_bash_cases | call to public `expand` → module |
| 2 | TestBraces.test_dollar_expand | test module → import |
| 3 | TestBraces.test_empty_expand | test module → import |
| 4 | TestBraces.test_internal_errors | test module → import |
| 5 | TestBraces.test_negative_incr_expand | test module → import |
| 6 | TestBraces.test_nested_expand | test module → import |
| 7 | TestBraces.test_order_expand | test module → import |
| 8 | TestBraces.test_pad_expand | test module → import |
| 9 | TestBraces.test_sequence_expand | test module → import |
| 10 | TestExpansionLimit.test_expansion_limt_expand | call to public `expand` → module |
| 11 | TestExpansionLimit.test_expansion_limt_iexpand | call to `iexpand` → module |
| 12 | TestExpansionLimit.test_expansion_no_limit_expand | call to public `expand` → module |
| 13 | TestExpansionLimit.test_expansion_no_limit_iexpand | call to `iexpand` → module |

| Budget | Exact picks by rank | Missed affected ranks | Classified precision | Recall |
| ---: | --- | --- | ---: | ---: |
| 1 | 1 | 2–13 | 1/1 | 1/13 |
| 3 | 1–3 | 4–13 | 3/3 | 3/13 |
| 5 | 1–5 | 6–13 | 5/5 | 5/13 |
| 10 | 1–10 | 11–13 | 10/10 | 10/13 |

Neither combined list has unnecessary or uncertain picks or unused slots.
Each resolved-only list picks zero, misses all 13 affected IDs and leaves its
entire budget unused. Its precision is undefined and recall is 0/13.
Without a slot limit both engines select 13 TP, 0 FP, 0 FN and 4 TN.
The four bypasses were eligible competitors but none received a recommendation
from either engine. This case provides no observation of an affected test
displacing a bypass at K=1.

## Replay and next measurement

Run `make evaluate-real-fresh-method` offline. It validates source hashes,
complete captures, discovery, labels, budgets, revision evidence and both
engine identities against the first measurement. The existing
`make evaluate-fresh-method-budget` retains the separate python-bibtexparser
uncaptured-import control and its authored positive. To reproduce the search
from a local bare mirror named `bracex.git`, run
`.venv/bin/python -m scripts.search_fresh_methods <mirror-directory>`.

The active rule accepts flat modules and a zero-argument helper returning a
plain immediate call. Bracex instead places its class in a package initializer,
forwards a Boolean and string through a generator, and calls the method
inside `enumerate`. In both source indexes for both engines, the helper has a call edge to the
`ExpandBrace` class. The dispatch edge from that helper to `ExpandBrace.expand`
at the same line is absent.
A bounded next experiment would prove the package binding and consumed
generator for the literal-input test at line 231, using an unconsumed generator
and a constructor override as bypass controls. Measure any resulting rank
change against the frozen picks above.

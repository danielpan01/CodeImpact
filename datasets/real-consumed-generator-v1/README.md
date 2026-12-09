# Fresh ranking evaluation for consumed generator methods

**No revision pair qualified in the 400-pair search.** Fifteen pairs changed an
existing synchronous generator method and also changed other production code.
Selection stopped at the declared budget. The two frozen engines therefore have
no fresh K=1, 3, 5 or 10 picks, misses, precision, recall or typed witnesses to
report. No fresh labels were drafted or independently reviewed. Bracex remains
the measured regression case. [Predeclared protocol](PROTOCOL.md) · [Pair-by-pair ledger](search.json)

| Repository | Pairs | No supported production change | No existing generator-body edit established | Generator with other production edits | Eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| wbolster/jsonlines | 100 | 56 | 44 | 0 | 0 |
| jd/tenacity | 100 | 47 | 52 | 1 | 0 |
| andialbrecht/sqlparse | 100 | 52 | 45 | 3 | 0 |
| tqdm/tqdm | 100 | 22 | 67 | 11 | 0 |
| Total | 400 | 177 | 208 | 15 | 0 |

The screen compared production syntax after masking only the bodies of methods
with an in-scope yield. It ignored formatting and docstrings, retained changes to
signatures, registration and other definitions, and compared each head to its
first parent. The ledger identifies the
changed production paths and the matching methods in each of the 15 pairs.
For example, the Tenacity pair changed both retry iterators and initialization,
and the tqdm notebook edit at `2527b355` also changed CLI output code. No pair
was rejected based on an analyzer recommendation.

## Closest source trace

sqlparse changed `StatementSplitter.process` between
`60486b91ca7b4183313b06f62f7b559f4920f099` and
`7334ac99152d02bb09ab0abe79377174c2867f7c`. In each revision:

1. `tests/test_split.py::test_split_stream` creates a fresh `StringIO` over
   `SELECT 1; SELECT 2;`, calls `sqlparse.parsestream`, checks the generator's
   type, and consumes it with `list(stmts)` before checking the count at lines
   122–126. [Base test](https://github.com/andialbrecht/sqlparse/blob/60486b91ca7b4183313b06f62f7b559f4920f099/tests/test_split.py#L122-L126) · [Head test](https://github.com/andialbrecht/sqlparse/blob/7334ac99152d02bb09ab0abe79377174c2867f7c/tests/test_split.py#L122-L126)
2. `parsestream` constructs `engine.FilterStack`, enables grouping and returns
   `stack.run(stream, encoding)`. At the type assertion the outer generator
   exists. Its body has yet to construct the inner splitter. On consumption the
   outer generator tokenizes the stream, calls `StatementSplitter().process(stream)`
   at line 34 and advances that inner generator at line 37. The two revisions
   share the same filter-stack blob. [Public entry point](https://github.com/andialbrecht/sqlparse/blob/7334ac99152d02bb09ab0abe79377174c2867f7c/sqlparse/__init__.py#L33-L42) · [Iterator creation and consumption](https://github.com/andialbrecht/sqlparse/blob/7334ac99152d02bb09ab0abe79377174c2867f7c/sqlparse/engine/filter_stack.py#L28-L47)
3. The fresh splitter resets its level to zero. As it reads the SQL tokens it
   reaches the statement-boundary condition at base line 102 and head lines
   106–107. Both recognize the semicolons. The head also tests for a `GO`
   keyword when the semicolon condition is false. This test exercises the edited
   decision with ordinary SQL. The added `test_split_go` supplies the examples
   that take the new branch. [Base generator](https://github.com/andialbrecht/sqlparse/blob/60486b91ca7b4183313b06f62f7b559f4920f099/sqlparse/engine/statement_splitter.py#L79-L107) · [Head generator](https://github.com/andialbrecht/sqlparse/blob/7334ac99152d02bb09ab0abe79377174c2867f7c/sqlparse/engine/statement_splitter.py#L79-L112)

Two facts exclude this pair. First, the production diff also inserts a pattern
for `GO` followed by a count into `sqlparse/keywords.py` at line 81. The lexer
compiles this table and uses it before the splitter sees the tokens. Second,
the type assertion is an intermediate observation within the consuming test.
The adjacent encoding and Unicode tests also call `list`. The other generator
type assertions in `tests/test_tokenize.py` consume a lexer stream and a
flattened token, respectively. None establishes a distinct unchanged test
that constructs the splitter iterator and leaves it unadvanced.
[Production and companion-test diff](https://github.com/andialbrecht/sqlparse/commit/7334ac99152d02bb09ab0abe79377174c2867f7c) · [Lexer initialization](https://github.com/andialbrecht/sqlparse/blob/7334ac99152d02bb09ab0abe79377174c2867f7c/sqlparse/lexer.py#L54-L80)

The ledger pins both Git trees, complete supported-source manifest digests,
and the cited file blobs, SHA-256 hashes and line ranges. Both supported trees
contain 35 Python files. Discovery counted 272 definitions at base and 273 at
head, also exceeding the predeclared 150-definition review budget. The captured
license is BSD-3-Clause. This was a single source audit. The fresh ranking
question remains open for an isolated edit with a distinct unconsumed control.
[License](https://github.com/andialbrecht/sqlparse/blob/7334ac99152d02bb09ab0abe79377174c2867f7c/LICENSE)

## Reproducing the exclusions

With bare mirrors named `jsonlines.git`, `tenacity.git`, `sqlparse.git` and
`tqdm.git` under one directory, these commands verify all first-parent pairs,
source ranges and manifest hashes using local Git objects. The ledger pins the
default-branch tips used to resolve the cutoff. No checkout is required.

```sh
.venv/bin/python -m scripts.replay_consumed_generator_search /path/to/mirrors
.venv/bin/python -m scripts.replay_consumed_generator_search /path/to/mirrors --reverse
```

The Bracex replay remains available with `make evaluate-consumed-generator`.

# Export membership history from existing readers

**Fresh ranking remains unmeasured.** Five package assertions supplied
eleven literal names. Across 359 comparisons of the same input with the
reader present on both sides, no membership predicate changed. All nine
name additions coincided with the introduction of the test file. The
other two names stayed absent. A sixth assertion targets a regular module.

Neither frozen engine ran on these candidates. The full and production-only
projections are null. Picks, misses, displacements, classified precision,
recall, uncertain outcomes, uncapped counts and recommendation evidence
at K = 1, 3, 5 and 10 are unavailable. No pair reached capture, licensing
or draft labeling. There was no independent review or upstream execution.

## Selection

The [protocol](PROTOCOL.md) fixed the search before source inspection.
The [roster](roster.json) preserves the ordered GitHub query results
as repository names only. Of 51 distinct lookups, 19 exceeded the size
limit. The other 32 supplied canonical public slugs, repository IDs and
default branches. The reserve list was unused. All 32 bare histories
were accessible. The prior search's two unavailable slugs were resolved
to [annotated-types/annotated-types](https://github.com/annotated-types/annotated-types)
and [dateutil/dateutil](https://github.com/dateutil/dateutil). Neither
had a qualifying assertion. The [earlier ledger](../real-export-membership-v1/search.json)
remains intact.

The screen inspected 905 supported test files at the cutoff. Thirty files
in ten repositories mentioned `__all__`. Eight repositories had no
files under the supported naming policy. A scan of every Python
membership comparison in the 30 files confirmed the six direct sites
below. Variable operands stayed in scope for fixture and loop review.
Both variable inputs came from literal loops. None came from a fixture.
No site or input exceeded the declared limits. The three histories
reached their roots within 76, 165 and 412 first-parent pairs respectively.

## Traces

Each reader below uses the comparison itself as its assertion expression.
The table reports what the expression means **if reached**. There is no
claim that an enclosing test passed or failed. In particular, an earlier
attribute check may stop a test before it reads the exports.

| Reader at the pinned start | Input and operator | Pairs with this reader on both sides | Decision |
| --- | --- | ---: | --- |
| [Trendspyg, test_package_level_exports](https://github.com/flack0x/trendspyg/blob/9f07b2573e7287df85df9202da206569024723e9/tests/test_monitor.py#L223-L226) | Four strings from line 224, `in` | 25 | Always present while the reader exists |
| [Python CQRS, test_wrap_container_is_internal](https://github.com/pypatterns/python-cqrs/blob/cfac230dc8b3dd9a147e8dfca996fa4cf099f7c5/tests/unit/test_scoped_dependencies.py#L1549-L1553) | `wrap_container`, `not in` | 30 | Always absent |
| [Python CQRS, test_harness_is_not_on_the_package_root](https://github.com/pypatterns/python-cqrs/blob/cfac230dc8b3dd9a147e8dfca996fa4cf099f7c5/tests/unit/test_testing_harness/test_lifecycle.py#L49-L50) | `test_harness`, `not in` | 10 | Always absent |
| [Onestep, test_db_package_exports_the_async_interface](https://github.com/mic1on/onestep/blob/6e91c31ac641271c89b89abed96f75e4ec11e905/apps/control-plane/backend/tests/test_async_db_session.py#L997-L1008) | Four strings from line 1006, `in` | 42 | Always present while the reader exists |
| [Onestep, test_connectors_namespace_exports_http_fetcher](https://github.com/mic1on/onestep/blob/6e91c31ac641271c89b89abed96f75e4ec11e905/tests/test_http_fetcher.py#L408-L412) | `HttpFetcher`, `in` | 51 | Always present while the reader exists |
| [Onestep, test_public_naming_is_backend_specific](https://github.com/mic1on/onestep/blob/6e91c31ac641271c89b89abed96f75e4ec11e905/plugins/onestep-mysql/tests/test_mysql_execution_backend.py#L82-L87) | `SQLExecutionBackend`, `not in` | 57 | Outside package scope. Line 85 imports `onestep_sql.mysql.execution_backend`, a single Python file. |

The five package sites account for 158 reader-pair observations. Counting
each loop value separately gives 359 input-pair observations. The same literal
can contribute observations across many commits.

### Export additions

- **Trendspyg.** The import at line 12 binds the package. The loop checks
  `watch_google_trends_rss`, `diff_trends`, `filter_changes` and
  `post_webhook` after an attribute check. The [base list at 61–87](https://github.com/flack0x/trendspyg/blob/f28354769f3e15c13b896bb4d69847e9f0bebacf/trendspyg/__init__.py#L61-L87)
  omits all four. The [head at 85–88](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/trendspyg/__init__.py#L85-L88)
  adds them with [the test itself](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/tests/test_monitor.py#L223-L226).
  Each literal would give false then true. The base has **no assertion**.
  The unchanged [async import control at 16–20](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/tests/test_async_mocked.py#L16-L20)
  explicitly imports `download_google_trends_rss_async` and checks
  callability without reading the list. Applying production files to
  base tests would leave the reader absent.
- **Onestep database.** Line 1000 binds `onestep_control_plane_api.db`.
  Four identity checks precede membership. The [database change](https://github.com/mic1on/onestep/commit/decceda3892aaff16644db0b4ceb9deacec73563)
  adds `async_engine`, `AsyncSessionLocal`, `session_scope` and
  `get_async_session` to the list in the same change as the loop.
  The first parent is `5c763dad45c10c30af112f85b1aa1c7012abbaf0`.
- **Onestep connectors.** Line 409 binds `onestep.connectors`. An
  identity assertion precedes membership. The [connector change](https://github.com/mic1on/onestep/commit/25b2e2c6379cf6c9113a4c6b9a2346a60f55f322)
  adds both `HttpFetcher` and its reader. The first parent is
  `7e237b2d64cc905fed55a50381c72317e6e75110`. Both Onestep pairs
  also exceed the supported Python snapshot limit on both sides.

### Other checks

The two CQRS readers import `cqrs` at lines 16 and 1 respectively.
Neither tested name enters the [root tuple](https://github.com/pypatterns/python-cqrs/blob/cfac230dc8b3dd9a147e8dfca996fa4cf099f7c5/src/cqrs/__init__.py#L191-L272).
The positive membership answer is false, so the negative predicate and
the direct assertion expression are true. The two order-sensitive list
equalities at [Onestep lines 2165 and 2171](https://github.com/mic1on/onestep/blob/6e91c31ac641271c89b89abed96f75e4ec11e905/tests/contract/test_onestep_sql_shared.py#L2165-L2174)
and four other export assertions were counted separately. Ipytest
[parameterizes names from the export list](https://github.com/chmp/ipytest/blob/ea052c6ee76121d8504ec5ad35aa3b3fec9a7846/tests/test_ipytest.py#L192-L194)
and checks attribute existence. No membership predicate occurs there.

## Replay

Run `make evaluate-export-reader-history`. It checks the protocol,
roster and [ledger](search.json) hashes offline and writes
`reports/export-reader-history-v1.json`. The report gives each tested
name, its operator, declaration changes, and the presence of the assertion
on either side. A changed package predicate with a common reader stops
the exhaustion gate for review.

The ledger records the cutoff commit, supported test inventory digest,
comparison locations and exclusions for each repository. In each traced
history, index zero is the cutoff commit. Increasing indices follow first
parents. A file record applies from its index up to the next record.
A null blob denotes an absent file. Test digests cover the definition
including decorators with line endings normalized to LF. Each literal
export declaration has a line range and the subset of tested names
present. No ranking information is used.

With local bare repositories named by the recorded numeric GitHub ID
and a `.git` suffix, repeat the complete source check offline.

```sh
.venv/bin/python -m scripts.search_export_readers --mirrors /path/to/bare-repositories
```

The next controlled comparison can isolate the four Trendspyg list
entries with the **same head tests, imports and implementations** on both
sides. That would hold the attribute checks constant. Such an authored
projection must stay separate from fresh upstream results.

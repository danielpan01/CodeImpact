# Fresh export membership outcome protocol

Recorded December 14, 2026 before retrieving candidate repositories or
examining their recommendations. The Multidict replay matched its pin.
Compare the engines at `cfb6880c58ac5ee6c0dc432c5e7b07a97850570b`
and `7850aa50a00ae57cb748a199fbc2fa442feea5bc` with the prior
Multidict settings, default scoring and ID tie breaks. No analyzer tuning.

## Order, budget and stopping rule

The following slugs are absent from the prior CodeImpact corpus, datasets,
benchmarks and docs. Use the default branch from GitHub in this order.

1. pytest-dev/pluggy
2. pytest-dev/pytest-asyncio
3. pytest-dev/pytest-mock
4. pytest-dev/pytest-xdist
5. pytest-dev/pytest-subtests
6. aio-libs/aiojobs
7. aio-libs/aiohappyeyeballs
8. aio-libs/aiohttp-session
9. aio-libs/aiohttp-security
10. aio-libs/aiohttp-jinja2
11. aio-libs/aiohttp-remotes
12. aio-libs/aiomysql
13. aio-libs/aiopg
14. aio-libs/aiokafka
15. python-jsonschema/referencing
16. python-jsonschema/jsonschema
17. python-jsonschema/jsonschema-specifications
18. jpadilla/pyjwt
19. agronholm/cbor2
20. hynek/argon2-cffi
21. python-attrs/cattrs
22. pydantic/annotated-types
23. pydantic/pydantic-extra-types
24. more-itertools/more-itertools
25. jcrist/msgspec
26. pyca/pyopenssl
27. django/asgiref
28. encode/starlette
29. agronholm/apscheduler
30. python-dateutil/dateutil
31. PyCQA/isort
32. psf/requests

Start with the first commit in first-parent traversal at or before
2025-12-31 23:59:59 UTC. Screen at most 600 adjacent first-parent
pairs per repository, newest first, at most 19,200 pairs overall.
Stop at the root or budget and advance in order. Record inaccessible
repositories, tips, starts, pairs and reasons. Stop the entire search
at the first eligible pair. Order ties by package path then reader ID,
input in source order and bypass ID. Never substitute another case
after selection. If exhausted, report the comparison as unmeasured.

## Eligibility by source alone

* Require a production package or subpackage initializer at the same
  path with a single explicit list or tuple of literal strings assigned
  to `__all__` on both sides. Require a name addition or removal.
  Exclude computed or subsequently modified exports and reorder-only edits.
* Require a discovered test with identical source including decorators in
  each revision. It must explicitly apply Python `in` or `not in` to that
  export collection in the test body, via the package attribute or an
  explicit import. Search supported test files mentioning `__all__`.
  Verify import, initialization, fixture or parameter binding and control
  flow. Require the same exact source-visible string to be tested in
  both revisions and its predicate to change truth value. Allow constants,
  literal rows, and finite enumeration with source-proved common inputs.
  Exclude new-only rows, order/index/equality checks alone, wildcard-only
  dependencies and ambiguous inputs. Keep order-sensitive reads separate.
* Require an unchanged discovered control using an explicit named import
  from that same package that bypasses the tuple and other changed behavior.
  Allow companion changes only with a coherent production-only projection
  applying the production Python paths to base while preserving base tests
  and setup. Both witnesses must still qualify there. The projection may
  coincide with the full Python change.
* Require both complete supported Python trees within existing limits,
  UTF-8, verifiable raw commits, Git trees, blobs and MIT, Apache-2.0 or
  BSD-3-Clause redistribution terms. Inspect bare objects as data only.
  No upstream checkout, execution, import, installation or collection.

## Freeze and comparison

Before measuring, freeze the protocol, ledger, exact revisions, captures,
source and license hashes, engine hashes, settings, cited ranges and
draft labels. Inventory every definition in both heads and record review
status, uncertainty and discovery gaps. Label a path to changed data or
behavior, or a directly changed test, affected. A demonstrated bypass is
unaffected. Use uncertain for unresolved dependencies. Separately record
reads, input-level predicate answers, order-sensitive assertions and any
observed runtime outcome. No upstream tests will run during this study.

Rank unchanged definitions and separately each complete head by descending
score then ascending stable ID. At K = 1, 3, 5 and 10 report the exact
picks, affected misses, entrants, displacements, uncertain picks and
unused slots. Precision excludes uncertain picks. Recall includes every
affected draft in that population. Mark empty denominators undefined.
Report uncapped TP/FP/FN/TN and uncertain outcomes. Validate typed
witnesses per revision. Preserve the first measurement even if unchanged
or worse.

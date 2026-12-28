# Meridian v1 · why 39 affected unchanged tests were absent

**Post-observation source review.** The [first observation](fresh-first.json)
selected 28 of 67 unchanged definitions marked affected in the
[primary draft](screen/annotations.json). The other **39** were absent
from all 36 orders, even without a cutoff. Moving recommendations up the
queue could not have recovered any of them. Both [agent drafts](screen/second.json)
marked these 39 affected. Human review remains pending.

| Panel | Projects | Affected unchanged | Selected affected | Missed | Projects with misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| General | 12 | 27 | 21 | 6 | 4 |
| Mechanism-enriched | 12 | 40 | 7 | 33 | 6 |
| Total | 24 | 67 | 28 | 39 | 10 |

Nine of these projects had **empty unchanged queues** and account for
38 misses. Cases 027 and 351 still had two and three direct picks
respectively in the whole-head queue. Only 026 had partial unchanged
coverage. Its two picks reached JSONP. The omitted test exercises a
different edit in the same file.

## What actually stopped the call search

All 39 rows say `No supported bilateral operation prefix`. This is the
[engine's default diagnostic](../../scripts/meridian_engine.py#L96-L105).
The [target selector](../../scripts/meridian_reach.py#L44-L104) found
**zero eligible operations in all ten projects**. The
[early return](../../scripts/meridian_reach.py#L757-L760) precedes
construction of the scope and the per-test trace. The observed stop
therefore says nothing about whether a particular binding or fixture
would have succeeded. No case limit fired here.

| Edited operation for the missed route | Cases | IDs | Why the selector stops |
| --- | --- | ---: | --- |
| Method body | 026, 232, 300, 346, 351 | 24 | Dotted owners are excluded. A containing class is ineligible as a function. |
| Local function | 271 | 7 | The helper has a dotted owner. In its parent the changed statement is a local declaration and there are two outer try blocks. |
| Short-circuit predicate | 132, 356 | 4 | One side of each changed guard contains `and`. The selector rejects a Boolean operation in either expression. |
| Loop body | 027 | 2 | The first differing statements are loops. No single outer protected call qualifies. |
| New assignment before a changed mapping | 051 | 2 | The first differing pair starts with assignments. The later comprehension has no qualifying protected call. |

These counts classify one reached operation per definition. Other
changes in the same file also matter when checking why the candidate
set was empty. In 026 the separate `jsonp` branches changed under an
unchanged predicate. In 027 all three changed utilities differ inside
loops. The inventory preserves those distinctions.

## Where the source paths need more evidence

The [39-row inventory](fresh-misses.json) compares each route with the
saved dependency graph. A caller may have a module edge, a helper call,
or a class construction without a path to the actual edit. This second
classification starts at the test and counts the first missing link on
each reviewed route. It describes obligations for a future experiment.
It does not report more runtime stops or additional selections.

| First missing link | Cases | IDs |
| --- | --- | ---: |
| Bind the package root used by the caller | 051, 300, 346 | 16 |
| Follow the public export to the invoked provider | 027, 351 (three), 356 | 8 |
| Supply and invoke the fixture's returned command runner | 271 | 7 |
| Apply a callable decorator and enter its returned wrapper | 232 | 4 |
| Follow a constructed logger to instance behavior | 351 (two) | 2 |
| Dispatch to the configured encoder | 026 | 1 |
| Dispatch to a local visitor | 132 | 1 |

### General projects

* **[026 · dkjason](screen/meridian_026.json)**. The graph links
  `test_dumps` at 40 to `dumps` at 95–98. The default encoder passed to
  the JSON library must receive the datetime. After earlier type checks,
  `DkJSONEncoder.default` at 63 changes percent substitution to an
  f-string. This path never needs the screening anchor at 214.
* **[027 · epyjson](screen/meridian_027.json)**. The module import at
  5 leaves the wildcard exports and actual calls to resolve. The generic
  network's first load has three power entries. The call at 106 reaches
  balancing at 868–870 → 893–896. The call at 116 uses a clone of a
  different fixture. Its first line has two terminals and impedance
  data. Head adds a removal attempt at 798. The bilateral load edit at
  812–814 → 815–817 requires the earlier line, connection and voltage
  updates to finish. The pinned load at 175–185 supplies the power list.
* **[051 · dfa](screen/meridian_051.json)**. Imports at 7–9 literally
  name the `src` package. [Module naming](../../src/codeimpact/analyzer.py#L100-L106)
  strips that component. The saved graph lacks the test calls to
  `minimize` at 206 and 273. One automaton uses explicit transition
  writes, the other a complete dictionary. Every continuing refinement
  increases the group count, bounded by six or seven states. A nonempty
  resulting partition reaches the mapping at 88–93 → 91–97.
* **[132 · astatine](screen/meridian_132.json)**. The saved graph
  includes construction at 89 and the call from `visit_If` at 87.
  Traversal must connect them. The parameter row at 57 produces an
  `If` whose test is a false constant. The predicate at 116 changes
  from a `NameConstant` check to a version branch, with the
  `Constant` check at 120 on Python 3.12.

### Mechanism-enriched projects

* **[232 · logveil](screen/meridian_232.json)**. Four callers reach the
  public factory. One passes the function directly, three apply the
  returned decorator. The inherited call creates a wrapper. Invocations
  at 111, 119, 128 and 138 add an integer to a string. The resulting
  `TypeError` matches the default exception policy. This enables the
  added check for a previous rethrow at 269 → 270. Logging and rethrow
  follow the changed condition.
* **[271 · run-in-subdirectory](screen/meridian_271.json)**. Seven
  tests need a fixture with five dependencies and explicitly invoke
  its returned function. Preserve the successful executable lookup,
  including the absolute-path marker, default argv patch and directory
  options. The graph has the comprehension-to-helper call at 126 → 127.
  Reaching its first token requires passing the parser, directory and
  lookup guards. Line 118 changes path construction before any process
  launch. The help control exits at 57.
* **[300 · k3ut](screen/meridian_300.json)**. The setuptools mapping
  at 51–54 of `pyproject.toml` binds the package to the root initializer.
  One test logs at 21. Four mock failures during socket creation, option
  setup or connection enter the handler at 212–213 → 214–215. A fresh
  DEBUG logger must register and deliver to its filter before the
  stack lookup at 60. The two real-socket uncertainties remain separate.
* **[346 · light-cache](screen/meridian_346.json)**. Nine callers import
  `Cacher` through literal `src.simple_cache`. Its initializer re-exports
  the class. Each call omits `persist_cache`, so the field is true
  before the unconditional helper call at 16 becomes a guarded call at
  18–19. Even a falsey directory reaches it. Four static expiration
  tests use the same class without constructing it.
* **[351 · logging-py](screen/meridian_351.json)**. Three callers need
  the exported context manager and its yielded logger. Two have a
  recorded class call but need instance setup and inherited log delivery.
  Explicit extra fields, context filtering or the logger's context
  merge supply an eligible record key. Formatting at 268–269 → 282–283
  leads to the field loop. The old append at 264 becomes a serialization
  attempt followed by append at 264–266. This establishes no need for a
  failing serialization or a fallback conversion. Plain records remain
  sensitive to standard fields such as `taskName`.
* **[356 · yamltopy](screen/meridian_356.json)**. The graph has the
  tests' `run` calls and the internal call to `save_py`. Connect the
  wildcard export to `main` at 47, 56 or 64 under patched argv. The
  pinned JSON or YAML mapping must load and convert first. All three
  outputs have parent `tmp`, enabling the existence check at 39 on
  both sides. Missing input fails earlier. No generated file is needed
  to inspect this operation.

## Priority for a separate study

Start with **package identity and an independently checked path to an
edited statement**. Root or export resolution occurs first for 24 IDs
in six projects. The 24 method misses in the first table are a different
set. Literal `src` packages alone account for 11 IDs across 051 and 346.
Preserve competing roots and decline ambiguous owners. Pair the
constructor case with its static controls. A successful import alone
establishes neither a constructor call nor a completed refinement.

Logging delivery is a separate opportunity across two projects and ten
IDs. Case 300 needs enabled filter delivery. Case 351 needs the right
handler, formatter and a qualifying record field. The seven fixture
paths in 271 all come from one project. None of these counts forecasts
recoveries or transfer. Keep this panel as development evidence for any
successor and use new projects for its prospective evaluation.

## Audit trail

For each of the 24 projects, take the [sealed primary labels](screen/annotations.json)
marked affected, exclude direct edits and subtract the complete
`orders.combined` list in [fresh-first.json](fresh-first.json).
The inventory retains every resulting stable ID, both commit IDs,
the source receipt, each call site and the actual target. Follow a
caller's `path` through the case's `sites`. Each entry gives a file and
inclusive line range for each side. Python text is in
`inputs.<side>.files` and supplemental text in `review_data.<side>`.
Outgoing non-module edge IDs refer to the fourth nested `reference`
object's `edges` in the observation. Module edges are conservative.

These are static readings under the [screen assumptions](screen/context.json).
No upstream project, dependency or test ran. The review changes no
labels, evidence, release decision or frozen order.

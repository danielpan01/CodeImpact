# Held-out ranking on shortuuid

**The first pick did not improve.** Both frozen analyzers rank a bypass,
`ClassShortUUIDTest.test_alphabet`, first. The two tests that exercise the
edited random-string generator rank sixth and sixteenth. A ten-test budget
therefore covers one of two draft-affected tests. All 19 definitions have
source drafts. Independent review is pending.

## Replay and scope

Run `make evaluate-heldout-ranking` offline. The command verifies the
[freeze](freeze.json), recomputes the rankings and checks the
[first measurement](first-result.json) before writing
`reports/heldout-ranking-v1.json`. Use
`.venv/bin/python -m scripts.evaluate_heldout_ranking --reverse` to reverse
snapshot file order. The gate validates each typed path against independently
rebuilt base and head indexes. The stable digest omits only `stats.elapsed_ms`.

The engines are CodeImpact `44e5756e580502625899ea6b03a0c8be2a585014`
(archived fresh-method analyzer) and `e41ea561e084726339e0a35dbe3eacf48d2924ed`
(merged main). Their entry files and transitive local source dependencies
matched the respective commits before measurement. Both use the same saved
defaults, including `test-files-v3`, guarded writes and the existing score.
The measurement changes neither engine.

The [protocol](PROTOCOL.md) predates the search. We examined tests first
in `skorokithakis/shortuuid`, then walked first-parent pairs from the cutoff.
The [ledger](search.json) records seven exclusions and the first qualifying
pair at position eight. That ended the search before `python-hyper/hpack`.
This is one change from one previously unused repository. It measures the
two frozen engines on this case. Future refinements using this example
should treat it as regression data.

| Snapshot | Git commit | Root tree |
| --- | --- | --- |
| Base | [d131d16b28f8a577a3d102ebe279084320a37549](https://github.com/skorokithakis/shortuuid/tree/d131d16b28f8a577a3d102ebe279084320a37549) | `ceca1137d689ec39da7786b2f682841bf5f8da29` |
| Head | [5dda33eb1839c491c3f36ce70329527b32e1e9a3](https://github.com/skorokithakis/shortuuid/commit/5dda33eb1839c491c3f36ce70329527b32e1e9a3) | `105a2a398910af4016d5ab7ce10a6e48a200859c` |

The [capture](case.json) includes the raw commits, complete recursive
inventories, Git blob identities, SHA-256 hashes for Python sources and
the [BSD-3-Clause license](COPYING) of Stavros Korokithakis. Each tree
has five supported Python files, 13 other files and the license. All
were read as data from Git objects without checking out or running upstream
code. Both sides have 19 test-shaped definitions, 19 discovered, none
outside discovery and no unparseable files. No tests changed.

**Production-only projection.** Replace just `shortuuid/main.py` in the
base with its head blob, including the supporting import change. The full
pair also edits `.pre-commit-config.yaml`, `.travis.yml`, `CHANGELOG.md`,
`README.md` and `pyproject.toml`. None changes the Python inputs or supplies
a vendor-tree signal. The gate separately analyzes the reconstructed
projection, requires identical witnesses, scores, picks and stable reports,
and stores the common results once per engine. These are two views of one
observation. The package minimum rises from Python 3.5 to 3.6. The source
review assumes normal imports on a common runtime such as CPython 3.9,
listed in both GitHub Actions matrices. Installation and migration effects
on Python 3.5 fall outside the labels.

## What the source establishes

The [drafts](labels.json) cite both revisions for each test and its
production paths. The test module imports the CLI and names from
`shortuuid.main` at lines 10–17 before adjusting `sys.path` at 19.
The package initializer re-exports those bindings. The test classes inherit
`unittest.TestCase` without custom setup. The class constructor at
`main.py:42–47` calls the alphabet setter (114–123 before, 113–122 after).
It stores alphabet fields and leaves method lookup intact.

* **Global alias.** [LegacyShortUUIDTest.test_random, lines 63–66](https://github.com/skorokithakis/shortuuid/blob/5dda33eb1839c491c3f36ce70329527b32e1e9a3/shortuuid/test_shortuuid.py#L63-L66)
  calls the name imported on line 14. A fresh global instance is built at
  132 before and 131 after. The assignment at 136 before and 135 after
  binds its `random` method. Importing that name does not invoke it.
* **Local receiver.** [ClassShortUUIDTest.test_random, lines 87–93](https://github.com/skorokithakis/shortuuid/blob/5dda33eb1839c491c3f36ce70329527b32e1e9a3/shortuuid/test_shortuuid.py#L87-L93)
  constructs `su` on line 88 and calls `su.random` on lines 90 and 93.
  No intervening reassignment or method replacement occurs.
* Both tests request the default length (22 from the default alphabet and
  lines 49–52) and explicit positive lengths 1–99. The
  [base implementation](https://github.com/skorokithakis/shortuuid/blob/d131d16b28f8a577a3d102ebe279084320a37549/shortuuid/main.py#L102-L108)
  converts bytes from `os.urandom` through hexadecimal and integer encoding.
  The [head implementation](https://github.com/skorokithakis/shortuuid/blob/5dda33eb1839c491c3f36ce70329527b32e1e9a3/shortuuid/main.py#L102-L107)
  joins a choice from the alphabet for each requested character. These
  calls exercise the change even if the length assertions pass.
* **Bypasses.** The first source-order control,
  `LegacyShortUUIDTest.test_generation` (23–27), takes the bound `uuid`
  alias. Its four inputs use standard UUID4 or UUID5 then `encode`
  (83–100, 54–64). The first-ranked `ClassShortUUIDTest.test_alphabet`
  (95–116) constructs two instances, sets and inspects alphabet state,
  uses UUID generation and codecs, and checks invalid setters. None
  dispatches to the edited generator. The other controls exercise codecs,
  lengths, padding, error handling and CLI dispatch. The CLI patch replaces
  printing only. Its empty argument list reaches `uuid`, while its subcommands
  reach `encode` or `decode`. The tests do not import the Django integration.

These classifications measure source reachability. They make no claim about
runtime failures, random output quality or external test plugins.

## Exact combined ranking

All IDs below have the prefix `shortuuid/test_shortuuid.py::`. Each budget
takes ranks 1 through K, identically for both engines and both views. Every
score is 40. The stable ID breaks the tie. All 19 recommendations survive
without a budget, giving 2 TP, 17 FP, 0 FN and 0 TN against the drafts.

| Rank | Definition | Draft | Evidence |
| ---: | --- | --- | --- |
| 1 | `ClassShortUUIDTest.test_alphabet` | Unaffected | Constructor |
| 2 | `ClassShortUUIDTest.test_decoding` | Unaffected | Constructor |
| 3 | `ClassShortUUIDTest.test_encoded_length` | Unaffected | Constructor |
| 4 | `ClassShortUUIDTest.test_encoding` | Unaffected | Constructor |
| 5 | `ClassShortUUIDTest.test_generation` | Unaffected | Constructor |
| 6 | `ClassShortUUIDTest.test_random` | Affected | Constructor |
| 7 | `CliTest.test_decode_command` | Unaffected | Import |
| 8 | `CliTest.test_encode_command` | Unaffected | Import |
| 9 | `CliTest.test_shortuuid_command_produces_uuid` | Unaffected | Import |
| 10 | `DecodingEdgeCasesTest.test_decode_dict` | Unaffected | Constructor |
| 11 | `EncodingEdgeCasesTest.test_decode_dict` | Unaffected | Constructor |
| 12 | `LegacyShortUUIDTest.test_alphabet` | Unaffected | Constructor |
| 13 | `LegacyShortUUIDTest.test_decoding` | Unaffected | Import |
| 14 | `LegacyShortUUIDTest.test_encoding` | Unaffected | Import |
| 15 | `LegacyShortUUIDTest.test_generation` | Unaffected | Import |
| 16 | `LegacyShortUUIDTest.test_random` | Affected | Import |
| 17 | `ShortUUIDPaddingTest.test_consistency` | Unaffected | Constructor |
| 18 | `ShortUUIDPaddingTest.test_decoding` | Unaffected | Constructor |
| 19 | `ShortUUIDPaddingTest.test_padding` | Unaffected | Constructor |

| K | Picks by rank | Affected picks | Missed affected IDs by rank | Precision | Recall | Uncertain / unreviewed picks |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 1 | 1 | None | 6, 16 | 0/1 | 0/2 | 0 / 0 |
| 3 | 1–3 | None | 6, 16 | 0/3 | 0/2 | 0 / 0 |
| 5 | 1–5 | None | 6, 16 | 0/5 | 0/2 | 0 / 0 |
| 10 | 1–10 | 6 | 16 | 1/10 | 1/2 | 0 / 0 |

All slots fill. There are no uncertain or unreviewed definitions. Every
witness is conservative and holds in **both revisions**. The conservative-only
list is identical to the combined list. Resolved-only has zero picks,
undefined precision and 0/2 recall at every budget.

* **Constructor** (12 paths) means a `call` edge from the test to
  `shortuuid/main.py::ShortUUID`, then a `module` edge to
  `shortuuid/main.py::<module>`. The first pick has calls at 97–98 and
  rank 6 has one at 88. The second edge supplies conservative evidence.
* **Import** (7 paths) means a `module` edge to
  `shortuuid/test_shortuuid.py::<module>` and an `import` edge from
  lines 11–17 to `shortuuid/main.py::<module>`. Ranks 15 and 16 share
  this path despite calling different aliases.

The top-level import swap leaves the production module as a change seed.
The method is another seed. The class outline is unchanged. Both indexes
leave the calls at lines 64, 66, 90 and 93 unresolved, with no incoming
edge to `ShortUUID.random`. The immediate-call resolver does not propagate
the receiver through the local assignment and loops. The imported alias
also needs a bound-method assignment on a module-level instance.

**Next accuracy experiment.** Start with the local receiver at rank 6.
Require an exact imported class, verified initialization, ordinary method
lookup and no reassignment, mutation or escape before either call.
Keep `test_alphabet` and `test_generation` as controls. Measure whether
a real call edge improves the first pick while preserving independent
module evidence. Handle the global alias as a separate proof.

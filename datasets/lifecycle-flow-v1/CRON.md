# Text input and ordered validation

The offline [input rule](../../scripts/lifecycle_cron.py) asks whether a
regular system record enters an edited validation chain. It establishes
entry only. It makes no claim about exit codes, account existence or the
eventual command. The authenticated snapshots, text, labels and original
judgments remain in the [source review](../semantic-flow-v1/screen/TRACE.md#sem_cron--enriched--pin-91).

## Direct observations

| Unchanged definition in `test_main.py` | Caller | Mode | First full row | Result on both sides |
| --- | ---: | --- | ---: | --- |
| `test_system_valid_file_returns_zero` | 384–385 | system | 12 | `*/13` reaches user validation |
| `test_system_incorrect_file_returns_non_zero` | 413–414 | system | 37 | `60` reaches user validation before minute rejection |
| `test_user_incorrect_file_returns_non_zero` | 442–443 | user | — | No system-field proof |
| `test_user_valid_file_returns_zero` | 471–472 | user | — | No system-field proof |

Both system definitions were missing from the shipped recommendations.
The rule proposes two additions and no exclusions. It has no role in the
nested pytest contract.

1. Inspect the five patch targets and their reverse positional binding.
   Establish Linux, file existence and the CI flag value from the test.
   Check the module alias and the explicit positional argument in
   `patch("sys.argv", ...)`. A mock of path existence alone cannot provide
   input bytes.
2. Check ordinary package initialization and the relative helper imports.
   In `checkcrontab/main.py`, check argument declarations and the logging
   setup. At 196 the basename selects system parsing. The CI flag prevents
   insertion of a host file. After deduplication the one request reaches
   the read helper at 233.
3. Check the read and consumption at 47–91. Match the relative path against
   the supplied revision's authenticated text. Inspect its bounded prefix.
   The invalid example has seven short rows at 12, 15, 18, 21, 24, 27 and
   30. Check the short-row diagnostic, reread, formatting and continuation
   path in source before using row 37.
4. In `checkcrontab/checker.py`, confirm normal records bypass the
   environment and special-keyword cases. Check the seven-field bounds
   and field six assignment at 334. Both inputs send `root` at 362.
   Minute validation follows at 373. The package's prior Linux test falls
   through to the chain at base 167–174. The head starts the chain at
   165–174 and tests Windows later.

The operation and test ranges are one-based and inclusive. Each side
retains its own file argument, SHA-256, row number, minute, user and
ordered Python statement sites. Supplemental text and Git identities are
verified at the screen boundary against the captured blob and recursive
tree. The inspector consumes those verified records. Caller-supplied text
alone cannot authenticate provenance.

## Limits and assumptions

Assume isolated standard-library imports, ordinary `unittest.mock` and
`argparse` behavior, conventional logging handlers and successful reads
of the authenticated text relative to the project root. These are static
environment assumptions. No target code, schedule or mock runs. No
clock, account, command, environment variable or path on the host is
consulted. No upstream regex is evaluated.

* Work within the revision and path limits in
  [lifecycle IR](../../scripts/lifecycle_ir.py). Require one changed
  function, no conftest, no competing standard-library modules, one
  relative path of at most 160 characters and ASCII text of at most
  32 KiB. Stop after 128 physical lines or a line over 512 characters.
* Skip blank lines, comments and verified short rows. Stop on an
  unverified row, control character, continuation, assignment,
  special-keyword record or extra fields. Require five bounded schedule
  tokens, an ordinary user token and one absolute command token. This
  recognizes record structure without deciding validity.
* The CLI, parser and logging prefixes are narrow AST grammars. Equivalent
  code outside the grammar remains unproved. The rule supports renaming
  the package, test file, test, provider helpers, CLI alias, patch alias,
  injected parameters and input path. Some other local identifiers and
  the precise parser configuration still have to match. General-purpose
  mock, shell and scheduling inference remain unsupported.
* The process caches only authored syntax patterns. Verified import maps
  and logging prerequisites are scoped to a single immutable revision per
  request. Development profiling on this active input counted 14 module
  checks before this sharing and six afterwards. Instrumented call counts
  fell from 1,059,710 to 948,406. This establishes reduced reconstruction
  work. Timing during concurrent development is unsuitable for a release
  claim.

Run `.venv/bin/python -m pytest --no-cov tests/test_lifecycle_cron.py`.
The 40 controls cover both row witnesses, two independent user bypasses,
malformed text, one-sided source changes, competing imports, environment
binding, renamed helpers and request-local invalidation. The adjoining
[adversarial review](../../tests/test_lifecycle_review.py) checks a further
20 controls on pytest and unittest lifecycle ordering.

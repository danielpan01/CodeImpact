# Which problems are worth solving?

The starting [inventory](INVENTORY.md) counts 55 whole-head misses,
627 unnecessary selections, 397 selected uncertain definitions and 324
budget-only issues. The 54 unchanged misses exclude an inherited
direct-label omission in `life_tokens`, at
`tests/test_tokenizer.py::TestForwardTokenizer.test_count_characters`.
The label and original membership are preserved. No forced direct pick
is added to make the arithmetic close.

The inventory carries the reference witness, candidate witness when
available, direct status, score, ranks, changed definitions, relevant
operations, graph alternatives, review status, budget history and a first
blocker where recorded. The aggregate for a possible operation is a
candidate set. A changed enclosing class and one of its methods may
both be in the reachable set. Neither the counts nor first blockers
can be summed into promised gains.

## Development choices

| Opportunity | Evidence that changes the decision | Remaining boundary |
| --- | --- | --- |
| 17 serializer misses | Default settings, serializer metadata, ordinary validation and actual entry into the changed comprehension or list expression | Conditional Django and DRF version and startup prerequisites |
| 14 automock misses | Four explicit plugin fixture paths and ten factory paths, including three driver-dependent async definitions | The recorded coverage profile alone does not prove this driver was selected |
| Six application misses | Module import constructs one matched application, confirms template provenance and reaches the changed registration lookup | Earlier sibling imports and explicit runner state are assumptions. No endpoint call follows from registration |
| Three first-page misses | First iteration, concrete search defaults, URL values and a fresh session reach the new header | Requires Requests initialization, no warning failure and no custom hooks |
| 21 hashing false positives | A closed package facade separates two test modules from the changed nested hash implementation | Nine sibling controls close. Other callers can reach the provider, inspect classes or use wrappers |
| Six authentication false positives | Several body-level bypasses are plausible under patched return values or pre-existing database rows | Class initialization and independent fixtures remain open. Retain all six |

A narrow package boundary has lower withdrawal risk than generalizing
from a missing edge. Of the 627 unnecessary picks, 597 have conservative
witnesses and 30 resolved witnesses. The largest clusters have multiple
changes, active initializers or shared registration.

* Valideer has 52 controls sharing test registrations. A guard on one
  accepting validator does not close companion collection or all registry
  and superclass paths.
* Scrape.do contributes 46, Politeclient 36 and Rtry 33. Constructor,
  startup, rate limiting or scheduler behavior and multiple changed
  symbols keep a single-method proof from closing the whole change.
* The 39 `init_guard` controls end at a module with changed initialization.
  The three 31-control Humanize projections share repository history.
  Counting them as separate experiments would exaggerate breadth.
* Fifteen timezone controls depend on parser and import state. The 13
  Tomli controls include an actual type import and signature edit. Even
  the caller named `test_load` cannot be classified just from the name.
* The remaining 13 Colorlog controls combine inherited logging policy
  and a shared formatter fixture. Receiver identity alone would not
  settle setup or independent imports.

## Authentication paths

Both revisions import the configured Django user model at line 11 and
read its username field during class creation at line 21. In
`firebase_auth/authentication.py`, lines 28–46 get the token, verify it
and only then delegate to credentials. Lines 74–91 guard the provider
and email before looking up a user. The missing-user exception can call
the creation method. These source readings motivate follow-up work.
No runner configuration here authenticates all settings, manager state,
pytest-django setup or patch delivery.

All IDs below are relative to `tests/test_authentication.py::`.
The JSON inventory records these observations alongside the graph.

| Test | Body-level distinction | Outcome |
| --- | --- | --- |
| `test_valid_authentication` | Patched verification returns the payload. The user fixture suggests a successful database lookup | Retain |
| `test_authenticate_with_invalid_token` | A patched method returns None before verification | Retain |
| `test_authenticate_with_anonymous_method` | Mutating the provider to anonymous suggests rejection before lookup | Retain |
| `test_authenticate_with_email_verification_disabled` | The disabled guard leaves the database lookup relevant | Retain |
| `test_authenticate_with_email_verification_enabled` | The unverified email suggests rejection if the setting mutation is visible | Retain |
| `test_authenticate_raises_exception` | Parameterized verification exceptions should bypass creation if the patch binds | Retain |
| `test_create_new_user_with_firebase_payload` | The missing-user path can reach the edited creation method | Preserve affected fallback |

The inherited collector and merchant witnesses were reconstructed again.
The post-freeze coroutine and class-construction counterexamples now
fail during inference. No independent human adjudication or upstream
execution occurred.

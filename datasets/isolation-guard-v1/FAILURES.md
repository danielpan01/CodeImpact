# What a checked avoidance can still miss

These are authored, inert source pairs. In the common program,
`archive.BOOKS` starts as a one-item list and `charge(n)` returns `n` while
the list is nonempty. Otherwise it calls the edited helper `cost(n)`.
A missing state change can therefore invalidate the path underlying a
withdrawal. Only the multiplier inside `cost` differs between revisions.
See the exact minimal programs in
[`CHANGES`](../../scripts/isolation_guard_campaign.py). To print one
without running either analyzer, use the following command from the checkout.

```sh
.venv/bin/python -c 'from scripts.isolation_guard_campaign import examples; print(next(x.pair for x in examples("development", True) if x.family=="runTest"))'
```

## Ancestor results

**Accepted** means the avoidance producer and checker of milestone 98
and the isolation producer and checker of milestone 100 all accepted their
respective records. **Avoidance stopped** and **isolation stopped** give
the first unsupported stage. See `development.json` for the exact stage
for each program. A green ancestor verdict is a proof observation. It
does not show that the protection policy actually removed the test.

### Confirmed same-file omissions

| Family | Minimal stimulus | Ancestor | Missing fact and successor veto |
|---|---|---|---|
| runTest | `class Cart(unittest.TestCase)` with only `runTest` clearing the list | Accepted | The ordinary test-name search misses the default method. Refuse test-case driver and lifecycle overrides. |
| module-setup | `setup()` clears the list before a peer test | Accepted | Older framework setup spelling fell outside enumerated hooks. Refuse lifecycle declarations and aliases, including imports. This depends on the runner version. |
| module-getattr | Module `__getattr__` clears the list before raising | Accepted | The runner can look for absent attributes. Ordinary explicit calls cannot close interception. Refuse interception in all files. |
| augmented | `rows = archive.BOOKS` followed by `rows *= 0` | Accepted | Rebinding a local appeared harmless to both prior methods even though in-place multiplication can empty a shared list. Require independent, local allocation. |

The earlier cross-file contract treats the proof's own file as settled
by the earlier avoidance checks. Repeating that contract could reproduce
the same omission, even with a separately written checker. The new layer
visits the caller's file as well as siblings, test infrastructure and
production sources. `test_confirmed_parent_gap` checks all four ancestor
acceptances before requiring refusal. No frozen record changes.

### Additional attack surface

Some rows below are deliberately inactive or depend on a framework
assumption. Acceptance alone is **not** evidence that a changed operation
ran. The correction is to withhold the new permission when a prerequisite
is unresolved. A historical stop is a useful negative control, never a new
correction credited to this study.

| Family | Minimal stimulus | Ancestor | Risk or missing fact and extra test |
|---|---|---|---|
| alias-chain | Borrow a shared list twice, then `+=` | Avoidance stopped | Local names do not establish allocation. Check the originating display and competing bindings. |
| stored-mutator | Save `BOOKS.clear`, then call the name | Avoidance stopped | Attribute loads can transfer mutation authority. Reject saved mutators. |
| nested | Capture a borrowed list inside a helper | Avoidance stopped | A new stack frame need not create a new list. Check enclosing allocation and stores. |
| exception | Borrow inside a try with early returns, then multiply in place | Accepted | A conditional local store does not sever the object's identity. Require an unconditional earlier local allocation. |
| lazy | A deferred type alias whose value mutates the list | Avoidance stopped | Registration cannot establish when or whether a lazy value is evaluated. Decline type aliases. |
| decorator | A custom decorator clears the list at definition time | Avoidance stopped | Require a known decorator and bounded options. |
| registry | A saved `Sized.register` enrolls `int` | Accepted | Remote registry changes can escape field analysis. Reject registration references as well as calls. No dependence on this registry is asserted for the illustrative charge helper. |
| fixture-lifetime | Session fixture returns the list | Accepted | The fixture is not requested in the minimal control. Decline unsupported scopes even if the parent sees no interaction. |
| conftest | Autouse setup replaces the list | Avoidance stopped | Scan conftest bindings, implicit selection and imported-owner writes. |
| indirect | Store a shared object in a new list, then clear through index zero | Avoidance stopped | Container freshness says nothing about its elements. Decline indirect mutations. |
| unpacked | Unpack a borrowed element before in-place multiplication | Avoidance stopped | Require a local literal source for the elements. |
| alias-overwrite | Replace a fresh local through `from archive import BOOKS as rows` | Accepted | Stores include imports, exception names, pattern capture and scope declarations. A fresh display does not survive rebinding. |
| descriptor | A descriptor defines `__get__` | Accepted | Defining a descriptor does not prove a lookup. Decline implicit descriptor calls instead of assuming they cannot run. |
| suspend | Save a borrowed value, yield, then inspect the saved reference | Accepted | Intervening code can make a saved fact stale. Refuse unmodeled resumes, even in an uncalled generator. |
| attribute | A class defines `__setattr__` | Accepted | Attribute stores may run custom code. Refuse interception independently of explicit calls. |
| implicit | A base class defines `__init_subclass__` | Avoidance stopped | Creating a child can trigger an implicit effect. Veto implicit creation hooks. |
| inherited | Construct a subclass that inherits its initializer | Avoidance stopped | Reject unsupported bases, implicit constructors and unverified inheritance. |
| star | Unresolved wildcard in the test file | Avoidance stopped | An imported hook or competing binding cannot be ruled out. Reject wildcard imports there. |
| cycle | Two root modules import each other | Accepted | Neither module participates in the minimal call. The guard deliberately refuses an unresolved absolute root cycle. |
| ambiguous-root | Duplicate module under a second directory | Isolation stopped | Verify module collisions against the complete tree. |
| path | A package setting relocates imports | Accepted | A different root could select different source. Check raw and structured settings independently. |
| coverage | Coverage configuration names a plugin | Accepted | Captured hooks alone cannot exclude startup effects. Reject configured coverage plugins regardless of name. |
| plugin | A declared pytest entry point | Isolation stopped | Reject alternate plugin delivery for exclusions. This rule has no authority to add recommendations. |

### Controls and scope of conclusions

The four positive families exercise a local list mutation, a captured
fresh list, a terminal fixture yield and an ordinary class method. Each
works without a shared hazard in the same file. Focused tests additionally
exercise literal parametrization, imported enum values, aliases, return
and exception paths, detached settings, checker faults, forged evidence,
reversed input and one-sided changes. The scanner is intentionally stricter
than a warning about dynamic code. A project containing an unsupported
construct can retain an otherwise sound fallback. No new removal originates
from this guard.

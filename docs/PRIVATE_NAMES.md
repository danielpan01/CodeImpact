# A keyword that looks right and misses the method

**Offline study for [roadmap 85](BUILD_PLAN.md#next-decisions-after-horizon).**
A test constructs the correct object and asks it to decorate a local
function. Can that call reach the edited wrapper? A keyword spelling
can change the answer even when every import is correct.

## Try the comparison

```sh
.venv/bin/python -m scripts.evaluate_private_names --examples
```

This [three-case comparison](../scripts/evaluate_private_names.py#L64)
uses inert Python snapshots and synthetic revision records. It needs
no downloaded project, token or historical report. The output gives
the original and candidate test orders, the reason for each decision
and the head revision's evidence. Both revisions have to pass.

| Example | Source fact | Earlier decision | New check |
| --- | --- | --- | --- |
| `keyword` | `shop/store.py:2` declares `Shelf.connect(self, __role)`. The test uses `@s.connect(__role='ok')` at `test_storage.py:2`. | Horizon, Prism, Meridian and the package check accept a path to the edited wrapper. | Withhold the unsupported addition. The parameter key is `_Shelf__role` and the caller supplies `__role`. |
| `positional` | Only the call changes to `@s.connect('ok')`. | The same path is accepted. | Keep `test_storage.py::test_case` with its original evidence. Position supplies the argument. |
| `local` | `test_book.py:5–7` writes `__role='bad'`, then `_T__role='ok'`, then calls `dispatch(__role)`. | Horizon removes a resolved path using the first value. Prism and Meridian already veto that removal. | Replaying Horizon directly restores `test_book.py::T.test_travel`. The read on line 7 uses the write on line 6. |

The [Python private-name rule](https://docs.python.org/3.12/reference/expressions.html#private-name-mangling)
changes the parameter as part of its class definition. The
[call rules](https://docs.python.org/3.12/reference/expressions.html#calls)
match keyword labels to the resulting parameter names. The older
[factory binder](../scripts/horizon_callable.py#L105) compares the raw
source spellings. The [package check](PACKAGE_SAFETY.md) can establish
the identity of the receiver without establishing a valid argument
binding. Withholding that path leaves dependency unknown. It never
establishes that a test can be skipped.

## How the evidence is checked

1. The [producer](../scripts/private_names.py) follows the receiver
   through up to four ordinary method calls. For each declaration it
   records the method owner, source name, runtime key, call site,
   parameter spans and supplied argument spans. For a guarded dispatch
   it records the preceding literal writes, callee and local reads in
   order, including the previous write to each runtime key.
2. The [checker](../scripts/private_names_check.py) verifies both
   revision records and the underlying Horizon claim. It separately
   parses source at the cited sites, locates the declaring class and
   methods, reconstructs the keys and searches backward for prior
   writes. The full receipt must match, including the claim digest and
   both commit identities. The verifier does not import the producer.
3. Missing or inconsistent evidence restores an excluded test in its
   former relative position or withholds an unsupported addition. A
   single bad side suffices. The check cannot add a new path, overturn
   a previous veto or reclassify the strength of an existing witness.

The [regressions](../tests/test_private_names.py) cover renamed classes
and parameters, leading underscores, an all-underscore class, special
names ending in two underscores, a second forwarding method, and
duplicate runtime keys. They also alter call spans, reorder or remove
parameters, swap commit records, fabricate success and change a source
after capture. The local control distinguishes an actual overwrite
from a write to another name.

## Bounds and decision

The [historical replay](../scripts/evaluate_private_names.py#L91) starts
from the authenticated Meridian combined order. It revalidates the three
affected source pairs, runs the earlier package checks on those pairs,
then reviews six `atlas_inject` additions, five `atlas_processor`
additions and the two `atlas_keys` withdrawals. The other 557 orders
pass through unchanged. The earlier [probe matrix](PACKAGE_SAFETY.md#probe-matrix)
still applies, with the private-local row now independently reproduced
against Horizon. The [validation record](VALIDATION.md#private-name-safety)
contains the commands and observations.

This layer covers private parameters on existing decorator factory
paths and local names before a guarded dispatch. It declines ambiguous
keys, expanded private calls and competing keyword bindings, including
cases where a catch-all parameter could receive a different value.
It relies on the existing checked parent for receiver identity, graph
coverage and ordinary argument semantics. A previously declined call
using the explicit mangled spelling stays declined.

The concurrent constructor study looks for new paths to edits inside
constructors. This check only
reviews existing paths and exclusions. Neither study changes the public
analyzer or dashboard.

**Roadmap 85 remains open.** Further work includes general field
ownership, first rejected arguments, indirect source inspection, runner
records and layout eligibility. The original release vetoes and
[Meridian timing limit](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
remain in force. These are authored controls and a retrospective review.
No new accuracy gain, runtime outcome or release eligibility follows.

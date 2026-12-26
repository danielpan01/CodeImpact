# Equality and nonescaping wrapper observations

A collection can compare objects implicitly. A hash, property read or
constructor may also call equality. [The offline rule](../../scripts/lifecycle_membership.py)
requires a specific projection with a closed body on the constructed receiver.
It cannot remove an arbitrary test merely because the text contains `hash`.

## Obligations

On each revision the only substantive edit is a type-equality versus
type-identity guard in the wrapper's equality method. The wrapper stores
one underlying value, optionally with a parent link. Reject competing
descriptors, arbitrary constructor effects, dynamic bases, implicit hooks,
unverified fixture providers, unreadable setup, active registration and
additional graph paths. A wrapper supplied as test data must not escape to
an unknown helper. Literal parameter rows select exact fixtures before
the comparison. Resolve all rows, including subclass-specific policy.
Ordinary pytest collection, Python builtins and declared plain model
construction are assumed. A model cannot independently import the wrapper.
The rule assumes no out-of-tree mutation or custom plugin behavior.

Accept a comparison between two scalar observations, a scalar setter on the
underlying model, clearing its child data, or a proved exception before
membership. A method that hashes its underlying node has a separate proof
from the one that iterates child wrappers for length. Retain unresolved
equality and membership. In particular a direct append to a node's child
list does not establish that wrapper removal avoids a later comparison.
Use at most 16 parameter rows, six fixture levels, 128 fixture expansions,
eight test statements, five property levels and 14 evidence steps.

## Development replay

For [sem_bookmarks](../semantic-flow-v1/screen/sem_bookmarks.json) the
changed operation in both revisions is
`src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` line 50.
The hash at 33–34 delegates to the stored node. The child iterator at
36–41 constructs wrappers. Membership at 43–47 can compare those wrappers.
The append method rejects an immovable item at 150–151 before line 152
checks membership. All three rows of the invalid append test establish
this rejection, including the subclass override at 198–200. The ordinary
append, parent, containment, lookup and remove recommendations stay in place.

Thirteen of 22 draft false positives are withdrawn. All have prefix
`tests/test_safaribookmarks.py::TestSafariBookmarkItem.`.

| Bypass | Definition suffixes |
| --- | --- |
| Hash or length | `test_hash`, `test_len` |
| Read scalar properties | `test_str`, `test_id`, `test_title`, `test_url`, `test_movable`, `test_is_bookmark`, `test_is_folder` |
| Assign scalar properties | `test_set_title`, `test_set_url` |
| Clear node children | `test_empty` |
| Reject before membership | `test_append_error` |

Nine draft false positives remain, plus all six uncertain selections.

| Prefix | Definitions | First missing fact |
| --- | --- | --- |
| `tests/test_safaribookmarks.py::TestSafariBookmarks.` | `test_dump` | The external stream and serialization calls exceed the scalar projection contract. |
| Same | `test_dump__error` | The temporary path fixture and resulting text-mode file are external. |
| Same | `test_load__error` | Independent receiver dependency. A text-mode rejection at 231–232 in isolation does not close all paths. |
| `tests/test_cli.py::TestCLI.` | `test_run`, `test_list`, `test_edit__invalid`, `test_edit__valid`, `test_empty__invalid`, `test_empty__valid` | Fixture setup copies an unverified binary file at 26–30. Command selection and monkeypatches exceed the supported setup. |
| Same, uncertain | `test_add__invalid`, `test_add__valid`, `test_move__invalid`, `test_move__valid`, `test_remove__invalid`, `test_remove__valid` | Same prerequisites, with insufficient binary data to adjudicate membership. |

Replay with `.venv/bin/pytest --no-cov tests/test_lifecycle_membership.py`.
The [shared checks](../../scripts/lifecycle_bypass.py) apply before either
side can withhold a recommendation. Tests cover alternate calls, eager
dictionary-key comparisons, properties replacing stored fields, competing
model imports, premature mutation, and moving or losing the rejection.
All results use inherited draft labels. No runtime or independent human
adjudication is claimed.

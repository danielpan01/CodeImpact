# Decision table before candidate measurement

Development data are the authored controls and the three Webcolors views.
The source audit and [language rules](SEMANTICS.md) motivate two proof
contexts. Neither labels nor ranks are inputs to the proof.

| Question in **each** revision | Required to narrow | Otherwise |
| --- | --- | --- |
| Same surviving top-level function? | Unique synchronous undecorated definition, no type parameters. Erasing only ordinary positional parameter annotations and the return leaves identical ASTs, including names, argument kinds, defaults, docstring and body. At least one such field changed. | Keep existing paths, including deletions and direct edits. |
| Definition and later evaluation safe? | Absent annotations or bare unshadowed builtin scalar types. No rebound module names, calls, attributes, subscriptions, forward references or arbitrary operators. An unchanged future import in the small layout merely stores strings. | Keep paths. A call or unresolved name can have effects at import or on later inspection. |
| Closed small layout? | Two flat modules. Passive, unique production bindings and literal defaults. Functions return only a literal or parameter. Test module contains explicit imports and simple test definitions, with no hooks, registrations, fixture delivery or competing bindings. | Decline except for the separately reviewed Webcolors contexts. |
| Ordinary small caller? | Unchanged test executes only direct literal calls, including explicit aliases and module access. Every site resolves to the same passive definition on both sides. | Reads of metadata, inspect and typing helpers (including aliases), validation, escapes and unproved uses retain the original recommendation and evidence. |
| Larger context? | Exact complete before and after sources covered by the Webcolors audit. Ordinary operations include unittest callbacks and conversion helpers. No annotation consumer, dispatch registration or effectful lookup of the five headers in either snapshot. | No inference from spelling or a matching function alone. |
| Independent witness? | Only remove a test if the entire semantic delta is proved annotation-only and the test passes the use proof. For mixed changes replace a proved ordinary call only with an independent surviving path validated on the original pair. | Keep the original. Never discard fallback on a companion edit or invent a call. |

Assume standard import resolution, builtins, library behavior and isolated
test delivery as in SEMANTICS.md. Only source dependency is measured.
Unknowns preserve the merged analyzer, including any existing misses.

## Release criteria

Check both populations of every individual case. Preserve every selected
affected or uncertain draft and all authored positives, the graph and
evidence contract, and affected pick counts at 1, 3, 5 and 10. Require
a source-confirmed unnecessary recommendation removed. To demonstrate
transfer require four fresh pairs from at least two repositories and at
least one source-confirmed removal on fresh data. Four unchanged results
where the proof never applies cannot validate a production exclusion.
Freeze rule and controls before holdout measurement. No tuning on this set.

## Frozen implementation boundary

The prefilter checks file count before any source scanning. The structural
case accepts two files with at most 64 top-level statements in each.
This bounds the number of candidate functions and test definitions at
the 64-reader scale used by the inherited-member rules. Alias lookup
is per actual site, without multiplying aliases by declarations.
The other accepted file count is ten, with both complete Webcolors
source hashes checked. Each side is at most 65,536 UTF-8 bytes, just
above the largest development snapshot (62,863) and below the normal
200,000 per-file and 2,000,000 total limits. The rule requires ordinary
positional-or-keyword parameters only. It checks every use site in
each admitted plain caller against each revision of the graph. The
small test source must be identical. Unchanged bystanders run in
isolation. The only extra imports permitted there are inspect and typing
or their specific introspection helpers.

For an isolated edit, restoring the approved definitions must recover
the whole base module AST. For mixed edits, the offline adapter runs
the existing selector at most once more with only these definitions
restored, requiring equal line counts, the expected AST, exact surviving
changed IDs and equality of the entire typed graph including both
sets of source locations. It uses only a surviving witness for the
specific test and keeps the original if no replacement qualifies. A
module path is still conservative. Unrelated paths, every original
edge and the actual source delta remain visible. The candidate never
imports the evaluation labels. Only offline code calls it.

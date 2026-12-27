# Generic proof safety

These checks use authored source strings and the original merchant capture. Nothing in this file contributes a prospective judgment. The [original probes](../lifecycle-flow-v1/SAFETY.md) and their implementation stay sealed.

Run `.venv/bin/pytest --no-cov tests/test_safeproof_flow.py` from the project root. Against the frozen function the first 40 checks produced 27 failures and 13 passes. Nine of the failures required a new field for the expression coordinates. The counts include variants of the same underlying mistake. A second round of 16 checks exposed five more gaps during development. All 56 pass with [the successor](../../scripts/safeproof_flow.py).

## Withdrawn and retained evidence

| Source witness | Frozen generic conclusion | Successor |
| --- | --- | --- |
| A base constructor stores `self.__send`. A subclass reads that spelling. | Add | Decline. The fresh object has `_Station__send` but the method asks for `_Ship__send`. |
| Same constructor, inherited reader written inside the base | Add | Add. Both references select the base field. |
| Base and child each store their own private field, then the inherited reader runs | Decline | Add. The child assignment no longer appears to replace the base field. The child reader sees its own unusable value. |
| Ordinary shared public field | Add | Add. No private prefix applies. |
| Two independent autouse fixtures, one calls the helper and one raises | Add or decline depending on declaration order | Decline in both orders. The exception can occur first. |
| Raising fixture requires the provider that calls the helper | Add | Add. The provider must run first. Reversing the dependency blocks the proof. |
| `active and 31` with a false flag, `active or 31` with a true flag, or an unchosen conditional arm | Add on statement entry | Decline. The operator never requests evaluation of the edited literal. |
| A guard is satisfied on just one side | Add on statement entry | Decline. The same claim must be justified in each revision. |

These outcomes concern the generic witness. A declined witness never removes an independent graph path or an existing conservative recommendation. Guards on unsupported calls, delayed lambda bodies, chained comparisons, computed owners, name-mangling collisions, unresolved inputs, private locals, competing descriptors and unsupported signatures also stop the trace. No source text is run.

## Bounded decisions

The offline resolver reuses the frozen revision index, caller binding, fixture visibility, closure handling, fresh object identities, setup phases and step limits. Base and head have independent syntax and trace state. A supplied context whose source has changed is rejected.

* Private attribute keys use the lexical method's class with leading underscores stripped. A private access requires a unique declaration on the active receiver's lineage. A temporary attribute node carries the effective key only for assignment, preserving the original source location and cached AST.
* Function-scoped fixture parameters form prerequisites. Autouse providers and their transitive prerequisites run before other requested fixtures. When setup order is underdetermined, only single-statement synchronous no-ops or constant returns may commute with other providers. An inert prerequisite is processed before considering the remaining choices so it cannot hide a competing descendant. No schedule permutations are enumerated. Two enabled nontrivial providers stop the proof, even where a richer model might establish independence. The side's `schedule` records activation, prior requests and commutable peers. Returning a function supplies a value. A separate call is needed to enter it.
* One corresponding literal may change under matched assignment, return, expression or raise statements. The supported inner grammar covers Boolean operands, conditional expressions and dictionary values after inert keys and predecessors. A guard must have a supported truth value in the current frame. Each terminal `site` points at the expression. The side's `expression` gives one-based start and end lines with zero-based UTF-8 byte columns, end exclusive. This is source evaluation reach. It says nothing about changed output or runtime failure.
* The independent validator rebuilds the full schedule, trace, guards and terminal from source. The tests corrupt individual coordinates, bindings, activation, input identity and JSON types. A plausible location elsewhere in the right function is insufficient.

## Historical decisions

All seven [generic merchant decisions](../lifecycle-flow-v1/CHANGES.md) retain the identical trace prefix and terminal line 18 in both snapshots of `robokassa/merchant.py::OperationStateChecker.__init__`. The revised terminal isolates the changed namespace string. The four additions and three upgrades stand. Zero of those recorded precise paths were withdrawn.

Two tests also request a long constant XML fixture. An initial implementation tried to bind this value before entering the checker and hit the literal size limit. The final scheduler proves that this leaf can finish independently using the syntax of the return. It does not enlarge the value budget or use the XML contents as proof. Any later attempt to consume an oversized value still stops.

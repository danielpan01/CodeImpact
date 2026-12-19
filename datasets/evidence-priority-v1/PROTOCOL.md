# Evidence choice and fixed test budgets

Declared at CodeImpact a813844e7dafc0b29b32806e880b0e237a2b8994 after
the three regression replays and a prior-use and Git ref check. No fresh
source, history or recommendations screened yet. AnyTree and Traitlets
informed development. Keep them separate from the fresh observation.

## Search

Use these previously unused GitHub repositories in order. Their text
conversion and validation APIs can have both shared data and small readers.

1. ubernostrum/webcolors, trunk, 1d7536471e38b37b18f7cc59b16e68eb38801e0b
2. kjd/idna, master, afd11ea4d4be2164a64a948dfc335f478495f864
3. jquast/wcwidth, master, e7bee81ff11c35fd1bf03de8dbd048a24f7b7f63
4. un33k/python-slugify, master, 1993bc32d58d5ef1d4dcd3aaf740369c9671cdb2
5. pre-commit/pre-commit-hooks, main, cc3b3aa750dede728c7b218135ccb7d4fe36a59f

Start at the first first-parent commit at or before 2025-12-31T23:59:59Z
on each pin. Walk newest first, up to 300 consecutive non-root first-parent
pairs per repository, at most 1,500 pairs. Read Git objects only. No
checkout, imports, upstream dependencies or execution. Stop at the first
source-qualified pair, regardless of scores or missing analyzer evidence.
Log exclusions. If exhausted, report unmeasured.

* Require an intact MIT, BSD-3-Clause or Apache-2.0 root license and
  complete UTF-8, AST-readable supported snapshots within the existing
  300 files, 200,000 bytes/file and 2,000,000 bytes total limits, with
  2–200 discovered definitions per side. Allow companion edits.
* Screen for a surviving top-level production function with an executable
  AST change and a separately changed module-level assignment in the
  same production file or in the reader's test file. Ignore docstrings
  and formatting. Require an unchanged discovered test consuming the
  result of an explicit call to the changed function in both revisions
  and source evidence that its inputs reach the edit. This samples
  specific value reads via calls. Record their actual evidence kind
  separately from property and enumeration data edges.
* Require independent module evidence. The reader must also use the
  edited binding (including via setup, a table or a function global)
  in the two versions, with an explicit import when crossing files.
  A neighboring test edit or version bump alone is insufficient.
  Require an unchanged competitor sharing the test or production
  module that bypasses the changed operations including companion edits.
  Reject unresolved dispatch, setup or conditional reachability for
  these two roles. Within a pair take the first qualifying production
  path, function, reader ID, fallback path and bypass ID in lexical order.
* Before analysis pin both trees and complete inputs, source ranges,
  draft label and rationale per discovered head ID, review status and
  focal traces. Use uncertainty for unresolved effects. No runtime claims.

## Frozen comparison

Run the merged engine unchanged. Check each path's typed hops, source sites,
revision intersection and active changed endpoint. Reconstruct the existing
score from evidence kind, distance and distinct incoming sources. If either
witness is absent report that gap. Compare the published order with assigning
only the focal reader the independent fallback's formula score, retaining
its specific evidence. Also check the score floor (higher of the two) to
isolate any benefit of retaining priority. No changes to the selected set,
other scores or ascending stable-ID ties. Use the two setup readers together
for AnyTree and the two config-default readers together for Traitlets.

Report unchanged definitions and the whole head separately. Show exact
picks, misses, uncertain picks, classified precision, recall over eligible
affected definitions and unused slots at K=1,3,5,10 and the first changed
prefix. Undefined ratios are null. Scan all cutoffs for membership swaps.
An affected slot is lost to a negative only if the fallback admits a focal
reader excluded by the published order and displaces a draft-unaffected
pick. Separate positive exchanges, uncertainty, direct edits and the reverse
direction. Preserve null results. Consider a separate scoring experiment
only with a fresh observed loss to an unaffected competitor.

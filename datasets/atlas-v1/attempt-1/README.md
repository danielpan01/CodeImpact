# Interrupted reference join

The first invocation stopped on its first case, before any Atlas
prediction or comparison. The frozen semantic evaluator only attaches
the production graph witness to populations named `general` and
`enriched`. The new label pack used prefixed population keys. The
[original adapter](atlas_inputs.py.txt) asked for the missing production
key and raised [KeyError](error.txt). The working-directory prefix is
removed from the traceback.

The exclusive output [fresh-first.json](fresh-first.json) is the actual
zero-byte reservation. Its SHA-256 is
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
The original [freeze](freeze.json) has SHA-256
`db5fe8f85bcd08966413b66cc0618f5693058ecb99971be945f5ed662ca69902`.

The corrected adapter translates the two explicit cohort values at
the predecessor boundary and restores the original values after matching
the actual production witness. Two regression tests check this mapping.
The second recording requires the manifests to match after removal of
the single adapter digest. No predictions or measurement results were
used to make this correction.

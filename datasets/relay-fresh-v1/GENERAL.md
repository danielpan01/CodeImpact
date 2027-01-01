# General panel after the first prediction

All 17 stored orderings matched within each of the six projects, including
shipped, Compass, combined and every removal arm. On the primary draft the
combined arm selected 45 of 64 unchanged definitions, with 17 true positives,
28 false positives and no misses. Precision was 37.8% and recall was 100%.
Three directly edited definitions are outside this comparison.

**All 28 false positives had conservative module or import paths.** Both
reviewers marked all 28 unaffected. The same fallback category also retained
14 affected definitions, so discarding it wholesale would lose 14 of 17
true positives. The three selections with verified operation identities
were affected. All three attributions were classified as related to the
nominated operations. None matched exactly in both revisions.

| First evidence | Unchanged | Selected | TP | FP | TN | Uncertain, unselected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [008 typecast](first/relay_008.json) | 16 | 14 | 1 | 13 | 2 | 0 |
| [011 saltstack-vulcan](first/relay_011.json) | 7 | 1 | 1 | 0 | 6 | 0 |
| [023 cc-pyspark](first/relay_023.json) | 12 | 10 | 8 | 2 | 0 | 2 |
| [040 prefixdate](first/relay_040.json) | 7 | 5 | 1 | 4 | 2 | 0 |
| [050 osgint](first/relay_050.json) | 10 | 7 | 1 | 6 | 3 | 0 |
| [054 tdigest](first/relay_054.json) | 12 | 8 | 5 | 3 | 4 | 0 |

## Why the conservative selections survived

The stored `answer.parent.baseline.trail.operation-reach-v1.outcomes`
show 17 unproved results, nine rejected avoidance claims and two accepted
avoidance claims restored by the later isolation check. The paths below
follow the sealed sources. Diagnostic exceptions describe static analysis.
No upstream tests were run.

- [008](screen/relay_008.json) accounts for 13. Each path goes through
  the test module to `typecast/value.py`. Eleven use other converters
  or utilities. In the remaining two, decimal strings convert at line 23
  before the edited locale fallback at 26. Six avoidance checks report
  `strip` on nonstrings despite the `six.string_types` guard in
  `converter.py` lines 20–21. Four report possible callbacks or shared
  state around `re.compile` in `formats.py` line 24, two flag module
  loading and one stops at an unexplained attribute error.
- [050](screen/relay_050.json) accounts for six. Each path ends in the
  changed test module, alongside two added tests. Three tests use other
  mocked endpoints, two substitute downstream helpers and one exits in
  argument parsing. The analyzer keeps an unmatched change and reports
  possible cross-test state, including `fileJsonOutput`. The test setup
  clears that mapping at line 13. The unchanged positive at line 78
  directly calls the edited helper.
- [040](screen/relay_040.json) accounts for four. The format and date-part
  helpers depend on the parser module. Their inputs bypass both changed
  logging calls at lines 58 and 71. All four proofs stop at a modeled
  `TypeError` on the valid Python 3.11 type union in `prefixdate/__init__.py`
  line 11.
- [054](screen/relay_054.json) accounts for three. The centroid tests call
  `_add_centroid` at lines 50–54 without entering `compress`. Two local
  exclusions were reversed because the isolation checker treated
  `tdigest/tdigest.py` and `tdigest/__init__.py` as competing identities.
  The third proof could not establish the length of a captured object.
- [023](screen/relay_023.json) accounts for two. Both tests consume
  `process_record`, but UTF-16 prevents the byte-pattern match at line 71
  and invalid UTF-8 takes the continue at line 80. Neither starts the
  assignment at 86. A separate lifecycle source limit protects both.
- [011](screen/relay_011.json) selected only the constructor test. Its
  resolved path enters `Config` and reaches the YAML call at line 13.

## Sensitivity to the second draft

All three differences concern 023. The [second reviewer](second.json)
counts two unselected Spark partition tests as affected assuming successful
worker delivery. The [primary reviewer](screen/annotations.json) leaves
them uncertain. For one selected malformed URL the assignment begins, but
parsing raises before the changed attribute access. The second reviewer
counts that test as unaffected. With the same queue the alternate result is
16 TP, 29 FP, two FN and 17 TN. No disagreements were adjudicated.

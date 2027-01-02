# Build plan and portfolio strategy

## Active roadmap — updated January 1, 2027

**Recommendation accuracy is the current priority.** Milestones 1–6 match their
implemented technical scope, including local deployment preparation. Live hosting
and the developer usability pilot remain owner-deferred. The v4 source-label pilot
self-review is complete. The owner chose to skip the independent human-review pilot.

Start with [the Meridian decision](#next-decisions-after-meridian).
Historical priorities below are preserved to explain the order of experiments.

### Accuracy milestones in order

The Schema milestone started from merged commit
`9064e24c62d0e8e3efb69b4ea5f85dabcdcc013f`. Its v7 replay selected
351/519 with 22 draft TP, 315 FP, zero FN, 168 TN and all 14 uncertain
definitions selected. The new regression baseline has 313 draft false positives
with module or import evidence across Parse (121), Schema (93) and Zipp (99).
V7 has informed development. Use separately frozen changes to measure
generalization. [Merged baseline](REAL_EVALUATION_V7.md#parse-alignment-and-fixed-point-captures-across-the-hyphenated-field-edit)

1. **Completed — narrow module fallback across both Schema changes.** The
   guarded-write successor removes only `test_json_schema_array` in each case.
   V7 selects 349/519 with 22 TP, 313 FP, 0 FN, 170 TN and 14 uncertain
   selections. Classified precision is 6.57% and recall is 22/22. The fresh
   nine-definition Pathvalidate comparison showed no gain over merged main or
   the changed-module baseline. All three had two TP, six FP and one uncertain
   selection. Labels remain drafts. [Proof, per-case deltas and fresh comparison](REAL_EVALUATION_V7.md#schema-guarded-dictionary-writes)
2. **Completed — fresh evaluation v8.** Four changes from three repositories
   produced 129 discovered, source-labeled definitions. The 9064e24 and 5d72878
   analyzers each selected 63 affected, 59 unaffected and 3 uncertain tests.
   The one-hop baseline selected 63 affected, 56 unaffected and 2 uncertain.
   The fresh slice showed the v7-derived rule did not change these cases.
   Labels remain drafts with independent review pending.
   [Frozen protocol, results and next accuracy step](REAL_EVALUATION_V8.md)
3. **Completed — Identify filename-only CLI dispatch.** The literal switch and
   the verified import tree rule out the shebang fallback for two tests in
   both revisions. Identify moves from 32/36 to 30/36 selected. V8 moves from
   59 to 57 draft false positives, with all 63 affected and three uncertain
   definitions retained. V8 now serves as regression data.
   [Source audit and exact delta](REAL_EVALUATION_V8.md#identify-filename-only-cli-dispatch)
4. **Completed — audit Classify-imports cached keys.** The fixture's concrete
   `Import` renders its alias without reading `key`. Module import still
   constructs both descriptors, and the head raises the Python floor from 3.7
   to 3.8. Keep the score-40 import path. Synthetic controls exposed missing
   fallback for a cached getter read during fixture setup. The correction
   retains that evidence. All four v8 report digests reproduce the Identify
   successor. [Source trace and measured delta](REAL_EVALUATION_V8.md#classify-imports-cached-descriptor-audit)
5. **Completed — fresh cached-descriptor evaluation v9.** Both analyzers selected
   26/65 across four repositories. The sole affected test was directly edited.
   All 16 draft false positives concern registrations. Nine Any-auth definitions
   remain uncertain due to model initialization. Getter-only recall has no
   labeled positive denominator. [V9 results and coverage](REAL_EVALUATION_V9.md)
6. **Completed — audit PyBotB registration and fixture reads.** The neighboring test edit alone selects only the direct reader. Production initialization and external transport keep all eleven module fallbacks. The bounded rule distinguishes closed peer calls from a getter read in fixture setup. All four v9 report digests reproduce the predecessor. [Audit and successor replay](PYBOTB_REGISTRATION_REVIEW.md)
7. **Completed — fresh validation of a fixture setup read.** Six unchanged PDM tests request a fixture that reads the edited project configuration getter. Both frozen analyzers missed all six. On the full 18-definition slice each had 0 TP, 2 FP, 14 FN and 2 TN against the source drafts. Three getter-specific paths remain uncertain. Direct injection of a returned, getter-warmed object still lacks a fresh positive. [Search, source trace and measured results](FIXTURE_GETTER_VALIDATION.md)
8. **Completed — resolve literal pytest fixture marks through a source-visible plugin registration.** PDM gains 53 typed edges from 52 tests, including six both-revision requests for `venv_backends`. All 211 recommendations retain their evidence and scores. The 18-definition slice still has 14 draft misses and two false positives. PDM now serves as regression data. [Per-test evidence and scope](FIXTURE_GETTER_VALIDATION.md#literal-plugin-fixture-marks)
9. **Completed — trace a fixture-supplied receiver to a cold cached getter.** The authored control gains two edges and one score-70 recommendation. Both PDM revisions call installed plugins with the core object before looking up its project factory. The successor keeps all six marked tests unresolved and preserves all 211 existing scores and witnesses. [Factory audit and successor replay](FIXTURE_GETTER_VALIDATION.md#fixture-supplied-receivers)
10. **Completed — search for fresh source-constructed fixture receivers.** Across 32 pinned trees from 16 unused repositories, no eligible change supplied an unchanged marked consumer, a proved cold getter read and a bypass control. The only fixture attribute spelling match was Hatch’s standard-library `os.sep`. Fresh getter-specific recall remains unmeasured. [Protocol, exclusions and data](FIXTURE_GETTER_VALIDATION.md#fresh-search-for-a-source-constructed-receiver)
11. **Completed — audit PDM command registration.** The captured add command inherits the edited classmethod. Both test modules import an excluded command package during collection, and a session fixture constructs an earlier Core that loads installed plugins. Neither revision proves the command binding at the fixture's lookup. Zero CLI recoveries; six marked getter misses remain. [Pinned trace and per-test outcomes](PDM_COMMAND_REGISTRATION.md)
12. **Completed — measure accuracy at fixed test budgets.** Three previously unused repositories supplied 53 unchanged definitions, including 38 draft-affected and two uncertain. At ten slots per change, combined selected 19 affected in 22 picks; resolved-only selected nine in ten. Conservative paths added ten affected and two unnecessary picks without displacing a resolved pick. Fixture-only reachability remains a coverage gap. [First measurement and limits](FIXED_BUDGET_RANKING.md)
13. **Completed — audit the pyproject-hooks wheel requirements fallback.** Both revisions bind the default runner and literal hook. The external environment context and installed script resource lack a source-to-launch identity. The unchanged fallback test remains a draft miss and the nonforwarding mock retains its independent test-module witness. All four budget rankings reproduce the original measurement. [Source trace, bypass and remaining evidence](FIXED_BUDGET_RANKING.md#child-process-audit-of-the-wheel-requirements-fallback)
14. **Completed — search for fresh subprocess validation.** Twelve repositories and four 120-change histories yielded no eligible case. Autoflake supplies a module-relative child and a body-level bypass, but its examined edits exceed the predeclared review budget. No fresh test rankings or recall were measured. [Search ledger, two-revision trace and limits](SUBPROCESS_VALIDATION.md)
15. **Completed — audit the first seed-isort-config pick.** Both calls to `main` are resolved. The capture cannot establish the absence of settings files after Git setup and external import classification. `test_exclude` keeps the first slot. The isolated production initialization and test-file changes also preserve independent witnesses. All three rankings reproduce every budget. A fresh precision control should establish filesystem state at the settings lookup. [Trace and exact budget outcomes](ISORT_BUDGET_AUDIT.md)
16. **Completed — distinguish creation from rewrite in a controlled settings store.** A fresh literal mapping establishes file presence at the lookup in both revisions. At K=1 the existing-file test replaces the creation test, recovering the sole authored affected test. All three real benchmark results reproduce their frozen rankings and evidence. [Exact budgets, proof and scope](FIXED_BUDGET_RANKING.md#controlled-settings-file-creation-and-rewrite)
17. **Completed — measure branch-sensitive rankings on a fresh real change.** Both frozen engines put the same python-decouple test first and recovered 1/12 unchanged affected tests at one slot and 10/12 at ten. The companion test edit supplied every witness. Isolating the production edit yielded zero recommendations. That miss motivated the patched-stream audit in milestone 18. [Source audit, exact picks and misses](BRANCH_RANKING.md)
18. **Completed — audit the python-decouple production-only miss.** All 13 local fixture requesters depend on stream setup under the draft labeling convention. The test workflows leave the external patch implementation unresolved in both revisions. The audit recovered zero recommendations. Seek a source-owned replacement or a captured, reproducible patch environment before expanding dispatch. [Trace, controls and budget outcomes](BRANCH_RANKING.md#can-the-production-only-edit-reach-the-space-assertion)
19. **Completed — measure a source-owned fixture passing a fresh stream to a constructor.** The authored quoted test moves from a miss to the first pick with a same-revision fixture and constructor path. Empty and unquoted bypasses and the uncertain option stay unselected. The real python-decouple production-only projection still misses every requester. Seek a fresh real change using an explicit, source-visible stream provider to test generalization. [Evidence, exact budgets and controls](BRANCH_RANKING.md#authored-direct-stream-to-constructor-benchmark)
20. **Completed — search for a real fixture supplying an in-memory parser stream.** Five fresh repositories and 391 first-parent pairs yielded no qualifying change. The 72 iniconfig pairs are historical v8 controls. Generalization of the authored gain remains unmeasured. Next, benchmark literal text supplied by local fixtures or parameter tables. Python-bibtexparser supplies a real literal-text constructor and splitter edit. Iniconfig supplies an existing delimiter-change control with an unchanged empty-input bypass. Isolate the companion row addition. [Source evidence and search ledger](../datasets/real-fixture-stream-v1/README.md)
21. **Completed — rank literal parser-input changes on real source.** Both python-bibtexparser production edits select the same 30 unchanged tests. Three string-only tests bypass the raw-entry slice. The historical iniconfig row consumer ranks 23rd and misses every measured budget. Next, measure whether tracing a fresh constructor result through the local helper supplies a resolved production witness. [Seven projections, source traces and exact budgets](LITERAL_PARSER_RANKING.md)
22. **Completed — audit immediate dispatch on the freshly constructed Splitter.** Both snapshots establish the helper and constructor syntax. Package initialization eagerly loads an uncaptured `pylatexenc>=2.10` implementation before the test binds the class. The isolated regex replay retains `test_entry` seventh with score 40. Seek a passive import chain and a constructor-shadow control for the next receiver benchmark. [Source trace, separate entry dispatch and exact picks](LITERAL_PARSER_RANKING.md#fresh-receiver-audit)
23. **Measured immediate method dispatch on a fresh local receiver.** The authored positive gains a both-revision call path to the edited method and moves from score 36 to 71. It was already first at all four budgets. All four controls and all seven real parser projections reproduce their prior results. Next, seek a real change with passive initialization and competing tests to measure whether this evidence changes a budget pick. [Proof, exact picks and misses](LITERAL_PARSER_RANKING.md#authored-immediate-receiver-benchmark)
24. **Measured fresh immediate-receiver rankings on Bracex.** Both frozen engines pick `TestBraces.test_bash_cases` first and give all 13 affected tests score-40 conservative evidence. Four version-test bypasses stay unselected. At K=10 both engines miss the same three affected tests. Next, test a source-backed rule for the consumed `ExpandBrace(...).expand(string)` generator at line 56. [Search, source trace and all budget picks](../datasets/real-fresh-method-v1/README.md)
25. **Resolved a consumed fresh generator in the Bracex regression case.** The direct nonempty `iexpand` consumer rises from rank 13 to 1, replacing an affected pick at each budget. The four bypasses stay unselected and the other 12 recommendations retain their original paths. Next, measure a separate real generator-body edit with a consumed positive and an eligible, unconsumed competitor before claiming a ranking gain beyond this case. [Source proof and exact budget delta](CONSUMED_GENERATOR.md)
26. **Searched for an independent consumed-generator ranking case.** Across 400 first-parent pairs in four repositories, all 15 existing generator-body edits included companion production changes. In sqlparse an unchanged test creates and consumes the inner splitter, while its type-only assertion observes the outer iterator. Fresh precision and recall remain unmeasured. A future search can start from unchanged lazy-API tests that explicitly close or discard an unstarted iterator, then trace the generator history. [Protocol, ledger and source trace](../datasets/real-consumed-generator-v1/README.md)
27. **Measured the sqlparse generator path in controlled projections.** The splitter-only stream test ranks 238/257 through conservative package evidence. The upstream full pair ranks it 21/273 through its test module. The authored close-before-advance bypass takes K=1. Next, prove the local receiver at `parsestream → FilterStack.run` through the explicit class re-export and checked intervening method, with execution evidence specific to an advancing consumer. The inner splitter method still needs its own proof. [Source trace and reviewed budget results](../datasets/sqlparse-generator-v1/README.md)
28. **Resolved sqlparse’s returned outer generator.** Three unchanged stream tests advance the same-revision `FilterStack.run` returned at line 42. The new edge changes zero real picks at K=1, 3, 5 or 10 across the four scopes. In the new authored outer-yield pair the consumer moves from rank 2 to rank 1, while the close-only caller keeps its conservative witness. Next, audit the fresh `StatementSplitter().process(stream)` at line 34 and the consuming loop at line 37 before using it as a path to the edited splitter condition. [Evidence, budget outcomes and remaining gap](../datasets/outer-generator-v1/README.md)
29. **Resolved the sqlparse splitter call and first advance.** All three reviewed stream tests reach the added keyword check through a same-revision call path. A sibling that closes its iterator or supplies an empty stream cannot borrow their evidence. The three tests move to ranks 1–3 on the isolated splitter edit and 2–4 on the full change. Seven and six of the respective top ten remain unreviewed. The lexer-only comparison still has ten unreviewed picks and misses all four reviewed affected tests at that budget. A separate lexer-rule audit can start with `test_tokenize_simple` and distinguish visiting a rule from matching it. [Source evidence and exact budget results](../datasets/inner-generator-v1/README.md)
30. **Traced the first sqlparse lexer rule attempt.** All four reviewed consumers consult and reject the new `GO` rule in the head. They now take the first four slots on the lexer-only edit, raising reviewed recall at ten slots from 0/4 to 4/4. Six picks remain unreviewed. On the full change `test_tokenize_simple` moves from rank 96 to 25. The three splitter paths stay ahead of it. Next, audit whether the added parametrized test changes collection for unchanged neighbors in `tests/test_split.py`. Check their separate production paths before drawing any conclusions about the 20 higher-scoring module fallbacks. [Source proof, limits and rankings](../datasets/lexer-rule-v1/README.md)
31. **Separated sqlparse test registration from production reachability.** The added test keeps first place on the full and companion-only changes. The companion projection drops 23 unrelated neighbors. On the full pair, 20 neighbors keep independent production evidence, and `test_tokenize_simple` moves from rank 25 to 5. Using the same expanded drafts for both engines, full recall at five slots stays 5/18 and at ten falls from 7/18 to 5/18. Five new top-ten picks remain unreviewed. Next, start with `test_split_backslash` and prove which eager `parse` and `split` callers advance the lexer and splitter on known text. Preserve the seven uncertain file-backed paths. [Source audit and limits](../datasets/split-registration-v1/README.md) · [Budget changes](../datasets/split-registration-v1/BUDGETS.md)
32. **Traced eager sqlparse consumers on literal text.** Seven reviewed and two unreviewed tests reach the splitter through `tuple` or a list comprehension. Only the head consults the added lexer rule. Full recall rises from 5/18 to 8/18 at ten slots with no selection changes. The splitter and lexer projections reach 8/16 and 8/17. Two unreviewed callers now lead the lexer-only list, reducing reviewed hits at one, three and five slots. All seven file-backed uncertainties retain their evidence. The companion-only result still contains only the added test. Next, trace the two local strings and empty-string join in `test_split_semicolon` at lines 11–14. Separately review the new unreviewed picks before interpreting the lexer-only first slot. [Source trace and limits](../datasets/eager-sql-v1/README.md) · [Exact picks and misses](../datasets/eager-sql-v1/BUDGETS.md)
33. **Proved the joined input and reviewed the two lexer leaders.** The joined strings move `test_split_semicolon` from rank 268 to 14 on the full change and from 269 to 10 on lexer-only, displacing another draft-affected test. Hit counts stay level at all four budgets. The new source drafts for `test_parse_tokenize` and `test_issue13` raise full K=10 coverage from 8/18 to 10/20 for both engines. Independent review remains pending. All ten leading production picks now have affected drafts, and seven file-backed cases still lack payloads. Next, measure a fresh change where confirmed affected and bypass callers compete for a small budget. Freeze that review before measuring whether stronger execution evidence improves the picks. [Proof and review boundary](../datasets/joined-sql-v1/README.md) · [Full budget comparison](../datasets/joined-sql-v1/BUDGETS.md)
34. **Measured a held-out change in shortuuid.** The first eligible pair in the predeclared search has two affected and 17 unaffected source drafts. Independent review remains pending. Both frozen engines rank a bypass first. Every path scores 40 and the affected tests rank 6 and 16. Recall is 0/2 at one, three and five slots and 1/2 at ten. The full pair and production projection agree. Next, prove the local receiver from `su = ShortUUID()` to `su.random()` across the two loops before considering the separate module-level bound alias. Preserve the bypass controls and measure first-slot movement against this frozen result. Treat this case as regression data once it informs development. [Source audit and exact ranking](../datasets/heldout-ranking-v1/README.md)
35. **Resolved local receiver calls across bounded loops.** In the shortuuid regression, both `su.random` sites now resolve to the changed method in each revision. `ClassShortUUIDTest.test_random` rises from sixth to first at score 81. Recall improves from 0/2 to 1/2 at one, three and five slots. At ten it stays 1/2. All 19 selections and 18 other witnesses remain intact. Independent label review remains pending. Next, audit the module-level bound method behind `LegacyShortUUIDTest.test_random` at rank 16. Prove instance initialization, attribute lookup, the imported alias and any subsequent replacement separately. Keep the UUID generation bypass conservative where its independent module evidence still applies. [Exact picks and evidence](../datasets/local-receiver-v1/README.md)
36. **Resolved imported bound methods on the shortuuid regression.** The legacy random test moves from rank 16 to 2. The local test remains first. Both score 82, with distinct call sites in both revisions. Full and production-only recall stays 1/2 at K=1 and rises from 1/2 to 2/2 at K=3, 5 and 10. All 17 conservative false positives remain. The 19 source labels are drafts pending independent review. Next, measure a fresh change with a captured method, a competing bypass and source-visible initialization before extending the proof to more call shapes. [Exact picks, displaced tests and evidence](../datasets/bound-alias-v1/README.md)

37. **Measured the imported method on a fresh ULID change.** No single-module pair qualified in 200 screened changes. A separate multi-file comparison, declared after source screening and before measurement, used the first eligible change in that same order. Both frozen engines rank the caller 53rd and the bypass 55th among 192 unchanged tests. All five affected drafts miss the top ten on both inputs. An uncertain benchmark callback leads that ranking. Direct test edits fill the full head's first ten slots. The 213 source drafts await independent review. Next, trace the fixture-free `test_github_issue_452` through the package's `api.new` re-export, the default instance and its provider. Use the decoder in `test_github_issue_58` as a bypass before tackling the fixture that supplies two different modules. Keep the first result frozen as regression data. [Screen and source audit](../datasets/real-bound-alias-v1/README.md) · [Exact picks and misses](../datasets/real-bound-alias-v1/BUDGETS.md)

38. **Resolved fixture-free ULID calls through the package re-export.** The two direct callers rise from unchanged ranks 107 and 108 to 1 and 2 on both inputs. Issue 58 stays at 109 with its decoder fallback. Recall moves from 0/5 to 1/5 at one slot and 2/5 at three, five and ten. All 184 uncapped draft false positives remain. The full head still starts with directly changed tests. ULID now serves as regression data with independent review pending. [Proof and limits](../datasets/package-method-v1/README.md) · [Exact picks and misses](../datasets/package-method-v1/BUDGETS.md)
39. **Resolved calls through both module-valued ULID fixture rows.** The
    unchanged callers at lines 131 and 139 move from 55 and 65 to 1 and 2
    in both projections. Issues 452 and 463 keep their call evidence at
    ranks 3 and 4. An affected draft remains first. At ten slots classified
    precision rises from 2/7 to 4/7 and recall from 2/5 to 4/5. Uncapped
    selections and whole-head top-ten affected counts remain unchanged.
    ULID remains regression data with independent review pending.
    [Source proof](../datasets/module-fixture-v1/README.md) · [Budget comparison](../datasets/module-fixture-v1/BUDGETS.md)
40. **Traced the guarded provider export-list read.** A single conservative
    module edge moves the reader from 151st to fifth among unchanged tests
    on both projections. All five affected drafts are in the first five
    slots. At ten slots precision rises from 4/7 to 5/8, with two uncertain
    and three unnecessary picks. The full head still covers 8/18 at ten.
    The complete production-only ranking improves from 4/8 to 5/8.
    All 184 uncapped unchanged false positives remain. Independent review
    is pending. ULID is regression data.
    [Proof and limits](../datasets/export-list-v1/README.md) · [Exact picks and misses](../datasets/export-list-v1/BUDGETS.md)
41. **Measured fresh export-list ranking on Multidict.** Both frozen
    engines ranked the tuple reader 126th and an ABC bypass first. The
    full pair and production-only projection share the same Python edit.
    Neither engine found the one affected draft in ten slots. All 332
    selections tied on conservative evidence. The membership assertion
    reads the reordered tuple and still accepts both fixture values.
    Independent review is pending.
    [Protocol, exact rankings and source evidence](../datasets/real-export-list-v1/README.md)
42. **Traced package export tuple membership.** The Multidict reader
    moves from 126th to first in both projections. The ABC bypass moves
    to second. At ten slots classified precision rises from 0/8 to 1/8
    and draft recall from 0/1 to 1/1. All 327 uncapped false positives
    remain. Both fixture values still belong to the reordered tuple.
    Multidict now serves as regression data. Independent review remains
    pending.
    [Proof, limits and exact displacements](../datasets/export-membership-v1/README.md)
43. **Searched for a fresh change in export membership.** Across 15,296
    first-parent pairs in 30 accessible repositories, 78 changes added
    or removed literal exports. Only two had test files mentioning
    `__all__` on both sides. Both used sample source or comments and
    neither read the edited tuple. Two declared repositories were
    unavailable. Fresh ranking remains unmeasured.
    [Protocol, exclusions and replay](../datasets/real-export-membership-v1/README.md)
44. **Traced existing export assertions through package history.** All
    32 verified repositories were accessible, including the two corrected
    slugs. Five package assertions supplied eleven inputs. None changed
    membership with the reader present on both sides. Nine names were
    added with their tests and two stayed absent. Both frozen engines
    remain unchanged. Fresh ranking is unmeasured.
    [Source audit, ledger and replay](../datasets/export-reader-history-v1/README.md)
45. **Measured a controlled change to Trendspyg's export list.** Holding
    the head tests, imports and implementations fixed isolates four
    additions. Both frozen engines rank the named-import bypass first
    and the only draft-affected reader 55th via module fallback.
    Recall is 0/1 at all four budgets and 1/1 uncapped, with 159 draft
    false positives. Independent review is pending.
    [Controlled pair and first measurement](../datasets/trendspyg-membership-v1/README.md)
46. **Added module evidence for guarded literal loops in test methods.**
    In the controlled pair, the first false membership ends the base
    loop. The head reaches all four reads. The new edge at line 226
    moves the reader from 55th to ninth. At K = 10 draft precision
    rises from 0/10 to 1/10 and recall from 0/1 to 1/1. The named-import
    bypass still leads at score 50 and K = 1, 3 and 5 still miss the
    reader. Uncapped selections and all 159 false positives stay fixed.
    Trendspyg is regression data.
    [Exact picks and limits](../datasets/export-loop-v1/README.md)
47. **Audited fixed-budget ties between data reads and imports.**
    Only controlled Trendspyg loses slots to equal-score named imports
    in the five predeclared regression changes. Eight of 16 such imports
    precede the score-50 reader. It misses at one, three and five slots.
    Multidict's reader leads. Four resolved calls outrank ULID's reader.
    The 14 leading sqlparse witnesses all consult the added lexer rule.
    Eight affected pyproject-hooks drafts lack recommendations entirely.
    The recurrence criterion was unmet. Keep scoring and ordering fixed.
    [Protocol and audit](../datasets/data-read-ties-v1/README.md) ·
    [Exact picks and cutoff causes](../datasets/data-read-ties-v1/BUDGETS.md)
48. **Traced ordered equality on ULID's provider export list.**
    The production-only comparison at `tests/test_providers_package.py:23`
    moves from rank 153 to 5. At five slots it replaces the affected
    type check. At ten both fit and an uncertain mock-dependent test
    leaves the picks. Draft recall rises from 5/8 to 6/8 and classified
    precision from 5/8 to 6/9. The full pair retains direct-edit rank 15.
    The common unchanged population and all uncapped selections stay fixed.
    ULID is regression data with independent review pending.
    [Proof and limits](../datasets/export-equality-v1/README.md) ·
    [Exact budget results](../datasets/export-equality-v1/BUDGETS.md)
49. **Audited ULID's two fixture-supplied receivers.**
    Under ordinary fixture delivery both production-only revisions
    construct a real `Api` at `tests/test_api_api.py:29`. Lines 62 and 71
    enter the edited method. The provider mock is a separate dependency.
    The isolated head lacks the explicit `new` side effect added upstream.
    Mock delegation and runtime outcomes remain unmeasured. The two tests
    stay at ranks 14 and 13 with score 40. Top-ten draft recall stays
    6/8. The full replacement test keeps direct rank 1 and score 90.
    [Audit and controls](../datasets/ulid-mock-api-v1/README.md) ·
    [Pinned evidence and picks](../datasets/ulid-mock-api-v1/audit.json)

50. **Resolved method entry on fresh instances from local fixtures.**
    On ULID's production-only projection the randomness and timestamp
    callers move from ranks 13 and 14 to 1 and 2. Direct calls at lines
    71 and 62 raise top-ten draft recall from 6/8 to 8/8 and classified
    precision from 6/9 to 8/9. Smaller budgets swap affected picks.
    The full head retains its direct first pick and all budget results.
    The proof ends at `Api.new`. Provider mock behavior and runtime
    outcomes remain unmeasured. All earlier edges and uncapped
    selections survive. Independent review remains pending.
    [Boundaries and replay](../datasets/fixture-instances-v1/README.md) ·
    [Exact picks and displacements](../datasets/fixture-instances-v1/BUDGETS.md)

51. **Measured local fixture transfer on Cacheout.** The first eligible
    pair changed only production code. Both frozen engines rank
    `test_cache_clear` first and `test_cache_delete_many` third. Both
    leave `test_cache_add` unselected. All ten picks have score-30
    conservative imports. Neither engine records the method entry at
    line 290. The parametrized test, keyword constructor and package
    re-export exceed the current proof. There were no displacements at
    1, 3, 5 or 10. Draft precision at ten was 10/10 and recall was 10/11.
    Independent review is pending. ULID remains regression data.
    [Search, source traces and exact picks](../datasets/real-fixture-instances-v1/README.md)

52. **Recovered the inherited member reader on Cacheout.** The FIFO
    test enumerates two newly inherited functions at line 8. Its
    unfiltered annotations comparison can stop iteration before their
    identity checks at 17. The after-only data evidence raises FIFO
    from unselected to rank 1 with score 41. Uncapped draft recall rises
    from 10/11 to 11/11. Every measured budget swaps one affected pick
    for another. At ten, `test_cache_values` moves to rank 11. The
    original ten witnesses survive unchanged. Cacheout is regression
    data and independent review is pending.
    [Source audit, ranks and budgets](../datasets/inherited-members-v1/README.md)

53. **Measured inherited-member transfer on Traitlets.** The first
    qualifying pair came after 1,216 exclusions. Both frozen engines
    reach the `MyApp` constructor but miss the inherited member read
    inside instance setup. The reader ranks 35th among unchanged tests.
    Its unaffected sibling leads on a score-50 module fallback. At ten
    slots both engines recover 2/40 unchanged draft positives and 3/41
    on the whole head. Uncapped precision is 40/116 and 41/117
    respectively, with full draft recall and eight uncertain selections.
    No picks changed at 1, 3, 5 or 10. Independent review is pending.
    [Selection, lookup order and budgets](../datasets/real-inherited-members-v1/README.md)

54. **Traced inherited reads during instance construction.** In both
    Traitlets revisions, `MyApp()` reaches the ordered setup walk. Only
    head reads the new function at line 1048. Twenty recommendations
    gain receiver-specific data evidence. Among unchanged tests,
    `test_aliases` rises from 35th to first and the sibling bypass moves
    from first to 21st. Ten slots recover 10/40 unchanged draft positives
    and 10/41 across the whole head, up from 2/40 and 3/41. Uncapped
    selections and scoring stay fixed. The custom observer protocol
    requires the audited source contexts. Traitlets and Cacheout are
    regression data and independent review is pending.
    [Construction paths and limits](../datasets/construction-members-v1/README.md) ·
    [Exact picks and displacements](../datasets/construction-members-v1/BUDGETS.md)

55. **Proved eager reads during test-local class creation.** In both
    Traitlets revisions, executing each local `SomeSingleton` class
    statement dispatches to the inherited metaclass. Its eager helper
    reads the new member at head line 229. Five tests gain specific
    data witnesses. Their scores stay at 50. The two targets stay 22nd
    and 23rd among unchanged tests, 23rd and 24th on the whole head.
    No pick changes at 1, 3, 5 or 10 slots. Both top tens already
    contain only draft positives. The sibling retains its module
    fallback. Traitlets remains regression data with independent review
    pending.
    [Source audit](../datasets/local-class-members-v1/README.md) ·
    [Exact picks and misses](../datasets/local-class-members-v1/BUDGETS.md)

56. **Measured inherited-reader ties on a fresh AnyTree change.** The
    first qualifying change was the second first-parent pair screened.
    The unchanged root `ancestors` reader ranks 41st, or 66th with the
    25 direct test edits. Two score-50 bypasses cost it a slot starting
    at K=39 and K=64 respectively. Both bypasses and the reader retain
    only their own test-module fallback. There is no recorded property
    edge to prefer. All four fixed budgets fill with higher scores.
    At K=10 the unchanged picks cover 10/135 draft positives and the
    whole head covers 10/160. One label is uncertain and independent
    review is pending. The broad edit includes test helpers and a flag
    read during node attachment.
    [Source trace and limits](../datasets/inherited-read-ties-v1/README.md) ·
    [Exact picks and misses](../datasets/inherited-read-ties-v1/BUDGETS.md)

57. **Traced inherited properties on unittest setup receivers.** Both
    AnyTree root loads reach their edited getters in both revisions.
    All 725 earlier edges survive. Each new target has one reader, so
    the existing formula gives 41 points instead of the module's 50.
    Unchanged ranks fall from 41 and 61 to 63 and 64. Whole-head ranks
    fall from 66 and 86 to 88 and 89. No pick changes at K=1, 3, 5, 10
    or the first prior decisive cutoffs of 39 and 64. The 23 larger
    cutoffs with substitutions in each pool exchange draft positives.
    AnyTree is regression data. Independent review remains pending.
    [Source trace and budget results](../datasets/setup-properties-v1/README.md) ·
    [Exact evidence and displacements](../datasets/setup-properties-v1/successor.json)

58. **Compared specific evidence and fallback priority on Webcolors.**
    The first qualifying fresh change was pair 154. A test both calls
    the edited conversion and checks the independently changed record
    type. Its call scores 85 and ranks second. Using the import score
    of 40 moves it to 30th. At K=2 the exchange is between affected
    tests. At K=10 the fallback admits an unaffected test, dropping
    coverage from 7/24 to 6/24. All 36 tests are unchanged and have
    source drafts pending independent review. Neither the fresh change
    nor the AnyTree and Traitlets controls show an affected slot lost
    to an unaffected test by choosing the specific path. A resolved
    call does not measure transfer of the low-fan-in property effect.
    Keep scoring fixed.
    [Protocol and results](../datasets/evidence-priority-v1/README.md) ·
    [Exact ranks and misses](../datasets/evidence-priority-v1/RANKS.md)

59. **Measured annotation-aware selection offline.** On Webcolors,
    five isolated header edits lose all 29 unnecessary recommendations.
    Seven ordinary callers on the full pair keep conservative module
    evidence and top-ten coverage rises from 7/24 to 10/24. All 27
    affected authored examples survive, including annotation readers.
    The first four qualifying changes across Tomli-W and Termcolor
    preserve all 45 affected, 24 unaffected and five uncertain
    selections. None qualifies for narrowing. Keep the proof offline.
    These changes now serve as regression data. Review remains pending.
    [Decision and results](../datasets/annotation-impact-v1/README.md) ·
    [Budgets and misses](../datasets/annotation-impact-v1/BUDGETS.md)

60. **Traced postponed typing imports through package re-exports.**
    The offline proof removes all 22 Tomli-W IO false positives,
    distinguishing one `dump` caller from 21 `dumps` users. It preserves
    all 45 affected and five uncertain selections on the original pairs,
    including Mapping, NamedTuple and Termcolor. Both resource checks
    pass. The only qualifying fresh pair across 12 histories is Tomli.
    All 13 false positives survive its extra package and test imports.
    Keep production unchanged. Independent label review remains pending.
    [First result and budgets](../datasets/postponed-imports-v1/README.md) ·
    [Exact caller paths](../datasets/postponed-imports-v1/PROOF.md)

61. **Traced the test package alias and initialization order.**
    The offline rule removes all 13 Tomli typing false positives.
    The exception metadata reader stays seventh when its assignment
    changes. The sibling imports, ordinary callers and readers are
    checked on both revisions. No protected selection or affected
    budget slot was lost. Both resource checks pass. None of the
    four leads in 4,684 pairs re-exported the edited function.
    Fresh transfer remains unmeasured. Keep production unchanged.
    [Source trace](../datasets/test-package-alias-v1/TRACE.md) ·
    [Decision and budgets](../datasets/test-package-alias-v1/README.md)

62. **Separated private calls from guarded typing metadata.**
    On Humanize, the direct call observes an unchanged computation.
    An independent initialization path keeps the recommendation at
    rank 18 with score 40. All 12 regex positives survive. Affected
    counts at 1, 3, 5 and 10 stay 0, 0, 1 and 2. The only removals
    are four authored controls. The resource checks pass. Across
    8,136 pairs in 44 histories no fresh pair met the structural
    criteria. Keep the rule offline. The new first pick is also
    draft-unaffected.
    [Caller and companion trace](../datasets/guarded-typing-v1/TRACE.md) ·
    [First result and decision](../datasets/guarded-typing-v1/README.md)

63. **Distinguished equivalent guard initialization from state reads.**
    The offline successor moves the two Humanize locale tests from
    guarded-typing ranks 1 and 2 to 38 and 39. Both keep independent
    evidence through the time module. The grouped integer and years
    tests keep their original witnesses. All 12 draft positives
    survive. Compared with both references, affected counts at 1, 3,
    5 and 10 rise from 0, 0, 1 and 2 to 0, 1, 2 and 3. Both resource
    checks pass. No qualifying fresh change was found in 8,136 pairs.
    Keep production unchanged.
    [Source and displacement audit](../datasets/initialization-impact-v1/TRACE.md) ·
    [Release decision](../datasets/initialization-impact-v1/README.md)

64. **Traced public formatter calls to edited operations.**
    The offline successor moves Humanize's grouped integer and
    multi-year tests from ranks 2 and 5 to 1 and 2. The short intervals
    bypass grouping and retain conservative evidence at rank 3.
    All 12 draft positives survive. The first ten picks include three
    affected tests. All protection and resource checks pass across
    157 cases. The fresh Cachetools change yields the same 22 selections
    and order in all three arms. No fresh gain, so keep production
    unchanged.
    [Caller and branch evidence](../datasets/formatter-exports-v1/TRACE.md) ·
    [Comparison and release decision](../datasets/formatter-exports-v1/README.md)

65. **Followed returned wrappers to locked cache writes.**
    Both Cachetools callers move from 18 and 20 to 1 and 2.
    The hit skips insertion. The zero-capacity miss attempts it.
    Nine of the first ten picks are affected, up from eight.
    All ten affected selections remain, including the separate
    method and function paths. All 192 cases pass the preservation
    checks and all three resource checks pass. The fresh Backoff
    change yields identical reports against both references.
    No fresh gain, so the candidate stays offline.
    [Source paths and displacements](../datasets/returned-wrappers-v1/TRACE.md) ·
    [First result and decision](../datasets/returned-wrappers-v1/README.md)

66. **Separated retry setup from later give-up decisions.**
    The offline proof follows at most eight attempts. Two Backoff
    callers reach the edited decision on the third KeyError and move
    from 14 and 36 to 7 and 8. Four others gain setup evidence while
    bypassing that decision. All 32 positives survive. Every measured
    slot was already affected. The 218-case replay preserves affected
    and uncertain selections, per-case coverage, and the independent
    Cachetools and Humanize results. All resource checks pass.
    A previously unused Backoff limit change produces identical
    reports in all three arms. Keep the proof offline.
    [Trace and exits](../datasets/retry-wrappers-v1/TRACE.md) ·
    [Results and release decision](../datasets/retry-wrappers-v1/README.md)

67. **Traced retry limits across calls to a returned function.**
    The bounded proof separates attempts, invocations and wrapper
    instances. A changing supplier in the authored controls yields
    two then three attempts in base and two then two in head.
    Separate wrappers and coroutine calls keep two then three.
    The pinned Backoff callers each run once. Two gain stronger
    evidence and move from ranks 27 and 36 to 1 and 2. All 50
    positives survive and all four budgets remain full of positives.
    The 242-case comparison preserves affected and uncertain
    selections and passes the resource checks. The first eligible
    change from twelve new projects, Riprova, reaches a changed
    timeout application. Its reports match across all three engines.
    Keep the candidate offline pending a fresh coverage gain.
    [Trace](../datasets/retry-cells-v1/TRACE.md) ·
    [Exact differences](../datasets/retry-cells-v1/PICKS.md) ·
    [Decision](../datasets/retry-cells-v1/README.md)

68. **Traced async retry dispatch through a retrier instance.**
    Under the explicit Python 3.10 scenario, nine Riprova callers
    reach the edited timeout call. The decorated caller moves from
    rank 15 to 8 and constructor-only validation from 1 to 10.
    Affected picks at 1, 3, 5 and 10 rise from 0, 2, 2 and 6 to
    1, 3, 5 and 9. The 261-case gate preserves affected and uncertain
    selections and passes the resource checks. A new python-aioretry
    policy change produces identical reports against both references.
    Keep the proof offline.
    [Trace](../datasets/async-dispatch-v1/TRACE.md) ·
    [Exact differences](../datasets/async-dispatch-v1/PICKS.md) ·
    [Decision](../datasets/async-dispatch-v1/README.md)

69. **Separated retry policy invocation, inspection, await and unpack.**
    In python-aioretry, the first failure in `test_abandon` produces
    a synchronous pair. The zero-argument policy in
    `test_retry_policy_raises` fails at invocation. Both gain precise
    evidence. The latter moves from eighth to second among unchanged
    tests, pushing the invalid string-policy bypass out of the top
    five. Affected counts at 1, 3, 5 and 10 rise from 1, 3, 4 and 7
    to 1, 3, 5 and 7. The whole-head counts stay at 1, 3, 5 and 8.
    The 281-case replay preserves prior selections and passes the
    resource gates. Five leads from 142 changes across 16 new projects
    yielded no qualifying caller and bypass. Keep the proof offline.
    [Trace](../datasets/retry-policy-v1/TRACE.md) ·
    [Budget changes](../datasets/retry-policy-v1/PICKS.md) ·
    [Release decision](../datasets/retry-policy-v1/README.md)

70. **Compared policy binding, dispatch and exits on two blind samples.**
    The [24-project protocol](../datasets/policy-transfer-v1/PROTOCOL.md)
    found one eligible pair in each group. The first Group A result
    missed all 33 unchanged aiohttp-retry positives. After development,
    six gain constructor evidence, filling 1, 3, 5 and 6 affected slots.
    Five python-aioretry paths improve without another top-five gain.
    The successor withholds only three isolated synthetic fallbacks.
    On untouched HTTPX Retries, all four engines return the same report.
    The failed async caller ranks 47th unchanged despite reaching the
    changed delay input. Keep the proof offline. Use `make compare-policy`
    to inspect actual paths, missing evidence and budget exchanges.
    [Results](../datasets/policy-transfer-v1/README.md) ·
    [Source traces](../datasets/policy-transfer-v1/PROOF.md)

71. **Implemented offline HTTP dispatch and local evidence review.**
    The [frozen comparison](../datasets/http-dispatch-v1/README.md)
    recovers 25 additional unchanged aiohttp-retry tests and removes
    seven isolated validation recommendations under explicit contracts.
    HTTPX success bypasses the delay while reaching changed initialization.
    The 429 caller moves to first among unchanged recommendations. These
    two cases informed development. The [review UI](DASHBOARD_REVIEW.md)
    adds display budgets, navigation back from changed code and a local
    comparison reader. No analyzer default changed.

72. **Implemented offline initialization and test registration checks.**
    The [development review](../datasets/module-scope-v1/DEVELOPMENT.md)
    starts from 135 production and 23 companion false positives, plus the
    six earlier HTTP holdouts. Excluding three unused locked branches
    and 13 isolated sibling registrations preserves every affected and
    uncertain selection. Two Humanize observations regain resolved call
    evidence without reranking. Local comparison commands expose both
    source revisions, alternate paths and the first blocker.

    The [first fresh evaluation](../datasets/module-scope-v1/README.md)
    tied all references at 17/25 unchanged affected picks and 13 draft
    false positives. The first resource trial passed. Keep the experiment
    offline. The adversarial review found additional failure modes.
    Preserve its independent vetoes and use the new cases as development
    material from here on.

73. **Implemented offline package exports and ordered registry dispatch.**
    The [bilateral proofs](../datasets/package-dispatch-v1/README.md)
    recover five Persian calls and three Filetype comparisons with
    no new development false positives. The raw JXL return, earlier
    JPEG match and Persian bypasses stay excluded. Four Filetype
    judgments remain uncertain. The separate formatter trace retains
    the affected setup path, both edits and 13 Colorlog false positives.

    The [first fresh result](../datasets/package-dispatch-v1/FRESH.md)
    ties every reference at 14/19 classified precision and 14/16
    recall. Keep this candidate offline. The sample contains no
    qualifying wildcard change or edited first-match handler. Treat
    these three changes as development material going forward.

74. **Implemented offline fixture-backed batch processing.**
    [Two Cucco callers](../datasets/batch-pipeline-v1/PATHS.md)
    reach the edited loop on both sides. The former three-case
    package sample improves from 14/16 to 16/16 recall. All five
    draft false positives remain. The two Cucco watchers and four
    uncertain Filetype definitions keep their judgments. The eight
    earlier recoveries, safety vetoes and 13 unresolved Colorlog
    fallbacks remain intact.

    The [new source screen](../datasets/batch-pipeline-v1/screen/TRACE.md)
    found two wildcard cases. One also exercises an edited ordered
    predicate. No batch case qualified. The [first result](../datasets/batch-pipeline-v1/FRESH.md)
    ties all seven references at 11/19 whole-head recall and 10/18
    unchanged recall. [Riprova timing](../datasets/batch-pipeline-v1/PERFORMANCE.md)
    also exceeds the 20% cap against shipped (+27.679%).
    Keep the candidate offline. All 397 cases are
    development data going forward.

75. **Implemented offline exported-helper calls and guarded loop entry.**
    [Eight Split Folders tests](../datasets/exported-helper-v1/GUARD.md)
    reach the comparison in both revisions, including both prefix
    cases. This brings the former batch sample to 19/19 whole-head
    and 18/18 unchanged recall. No draft false positive is removed.
    [Three Valideer traces](../datasets/exported-helper-v1/FACTORY.md)
    distinguish first acceptance while leaving the separate companion
    module path intact. See the [Riprova profile](../datasets/exported-helper-v1/PERFORMANCE.md)
    for the cost of inherited proofs and ineligible calls.

    The [fresh sample](../datasets/exported-helper-v1/FRESH.md) includes
    two exported-helper changes and two file pipelines with pinned
    text. All arms tie at 39/49 whole-head and 38/48 unchanged recall.
    Worst time increases of 25.631% on python-aioretry and 24.635%
    on Riprova also exceed the existing limits. Keep the candidate
    offline. All 401 cases are now development data.

76. **Implemented bounded argument-sensitive helper dispatch offline.**
    [Bilateral proofs](../datasets/argument-dispatch-v1/PATHS.md)
    recover ten unchanged Partial JSON Parser IDs. The preview and
    block-marker checks withhold two Readsql and four Poyo draft
    false positives. The prior exported-helper sample now reaches
    49/49 whole-head and 48/48 unchanged, with zero draft false
    positives and the same three uncertain IDs unselected.
    [All three timing gates](../datasets/argument-dispatch-v1/PERFORMANCE.md)
    passed this trial. The [four fresh cases](../datasets/argument-dispatch-v1/FRESH.md)
    tie across 13 arms. Whole-head recall is 12/13 and unchanged
    recall is 10/11, with 37 false positives and nine uncertain
    picks in both pools. No strict fresh gain. Stay offline.
    Treat all 405 cases as development material going forward.

77. **Implemented stored class methods and receiver controls offline.**
    [Source-backed dispatch](../datasets/receiver-dispatch-v1/PATHS.md)
    recovers `tests/test_bencode.py::test_decode_simple` uncapped.
    Preserve the direct edit and all six uncertain binary inputs.
    The sibling-validator and superclass checks withhold twelve and
    four draft false positives respectively. The registry caller and
    all six configuration loaders stay selected. The [first fresh
    comparison](../datasets/receiver-dispatch-v1/FRESH.md) covers
    three changes, one with a stored call. All fourteen arms tied.
    Uncapped recall was 22/22 whole-head and 18/18 unchanged, with
    two false positives per pool. No strict fresh gain. Stay offline.
    Treat all 408 cases as development material going forward.

78. **Implemented semantic flow and local experiment review.**
    [Development evidence](../datasets/semantic-flow-v1/PATHS.md)
    includes stored-method safety, returned classes, parser state,
    one caught first-key failure, test isolation and versioned
    constructor prerequisites. The successor withheld 111 draft
    false positives and added two conditional HTTP callers across
    408 cases. The document writer is still diagnostic. The
    [comparison workspace](DASHBOARD_REVIEW.md#semantic-review-screenshots)
    supports review on phones and desktops, including large local files.

    [Eighteen new projects](../datasets/semantic-flow-v1/FRESH.md)
    changed the research priorities. All 22 orders agreed within each
    project. The 91 unchanged affected picks, 106 draft false positives,
    58 misses and six uncertain picks block promotion. Preserve this first
    result. Treat all 426 cases as development data from now on.

79. **Implemented lifecycle flow and evidence review offline.**
    [Lifecycle flow v1](../datasets/lifecycle-flow-v1/README.md) separates
    provider setup from invocation, carries receiver identity across
    calls and verifies bounded operation entry on both revisions. On the
    previous eighteen projects, eleven new affected picks follow from
    source and 38 more depend on one plugin scenario. Sixty-one draft
    false positives were withheld across three projects. The eager
    annotation check restored 42 Scrape.do fallbacks on older data,
    leaving 19 fewer draft false positives overall. Both python-aioretry
    and Riprova exceeded the timing limits. These are
    development observations. The [new prospective comparison](../datasets/lifecycle-flow-v1/FRESH.md)
    tied the parent on all 28 projects. Keep the engine offline.
    The [workspace](DASHBOARD_REVIEW.md#lifecycle-comparison) now exposes
    the assumptions, prior fallback, operation sites and rank changes.

80. **Implemented safe lifecycle proofs and bounded pytest configuration offline.**
    [Safe runner v1](../datasets/safe-runner-v1/README.md) starts at PR #177.
    Authored probes exposed incorrect private receiver identity, unstable
    autouse order and statement-level evidence for skipped operands. The
    [corrections](../datasets/safe-runner-v1/SAFETY.md) preserved all seven
    affected historical certificates. Runner eligibility advanced all
    23 targeted misses. Three gained bilateral setup evidence and the
    other 20 still lack delivery or expression proof. Four existing
    recommendations gained stronger evidence. The six new projects tied
    all references at every budget. The [first resource trial](../datasets/safe-runner-v1/PERFORMANCE.md)
    passed the limits against all 13 references. The worst median increases
    were 21.332% for python-aioretry, 17.378% for Riprova and 0.474% for
    Traitlets. Peak RSS rose by at most 8.25 MiB. Keep production unchanged.

81. **Measured Atlas v1 and built the local investigation workspace.**
    Rechecked 14 earlier certificates with scheduling and construction
    guards. The primary withdrew nine false positives from one project
    and recovered no additional affected tests. Conditional runner paths
    recovered 40 definitions in four development projects. The
    [23-project prospective result](../datasets/atlas-v1/FRESH.md)
    tied on all 25 arms. A [post-freeze collision](../datasets/atlas-v1/REVIEW.md)
    independently vetoes exclusion. The first [trial](../datasets/atlas-v1/PERFORMANCE.md)
    stayed within every resource limit, with just 0.386 percentage
    points of median headroom on Riprova. Reject the evidence-tier sort and
    keep all candidate behavior offline. The new [review UI](DASHBOARD_REVIEW.md)
    can be used independently of experimental inference.

### Next decisions after Meridian

**Milestones 101–104.** [Compass](../datasets/compass-v1/README.md)
reconstructs protected decisions, vetoes shared safety failures, checks
conditional fixture and factory delivery, and reuses bounded collection
refusals. See the [prospective study](../datasets/compass-fresh-v1/README.md)
for the two strata. All primary orders agreed on 36/49 draft affected
unchanged picks and 18 extra recommendations. No fresh gain or passing
resource trial. The shipped order remains unchanged.

**105–110 · [Relay](../datasets/relay-v1/README.md), offline.** The
[operation review](../datasets/relay-v1/REVIEW.md) separates two earlier
TorchCRF edits and three SQLow setup arrivals from the nominated operations.
Ask an independent human to review the paths and companion edits. Preserve
the source drafts. The Pyramid and Django adapters conditionally recover
ten and three Compass misses respectively. The property experiment separates
the relevant class in EMA but leaves all eleven extra picks protected.
The isolated runtime reuses actual collection refusals and immutable facts.
Keep the production path unchanged pending replicated transfer, independent
judgment and passing resource trials.

**111 · [Instance-aware WSGI delivery](../datasets/wsgi-delivery-v1/README.md),
offline.** On the Relay panel, now development data, ten unchanged Spewe
tests reach the edited request constructor before routing. All 94 earlier
picks retain their positions. Precision rises from 47.87% to 52.88% and
recall from 50.00% to 61.11% against the primary draft. All four Spewe
fallbacks remain. The empty POST still lacks evidence. The 596 earlier
changes have identical orders. Authored reserved controls passed.
One project cannot establish transfer.

**112 · [First access to a registered request service](../datasets/request-service-v1/README.md),
offline.** Instance-specific first reads add the nine Pyramid Services
callers on both drafts. The primary panel now has 64 TP, 49 FP, 26 FN,
92 TN and three unselected uncertain tests. All 104 earlier picks stay
in place. The six unaffected controls stay out. The 596 older changes
keep their full queues. Both authored products passed, but only one real
project exercised the new proof. Require independent transfer, source
review and passing resource gates before proposing any adoption.

**113 · Bound session lookup through a concrete Django request.** Start
with the [nine remaining misses in offline-website-logger](../datasets/relay-fresh-v1/WEB.md).
Link the actual test client and URL include to a bulk-create view and
serializer for eight nonempty event submissions. Separately prove when
HTML response middleware invokes session lookup for the GET. Distinguish
JSON responses, missing inputs and unrelated sessions. Require the
specific edited guard, bilateral evidence, independent reconstruction,
preserved queues and a second application before claiming transfer.
Keep the existing resource limits and freeze before prospective use.

**Separate safety backlog.** Investigate whether the state read by a suspended
generator can be proved disjoint from the edited operation. Start with
the retained InsightNexus control and a second project. Require
independent checking and adversarial resumption controls before lifting
any veto. Keep tox and unknown project setup outside this rule. Maintain
the original release criteria including budget protections.

### Historical priorities at milestone 100

The original sequence remains here to explain the study design.

1. **101 · Decide which code reasons a proof may answer.** Of the 30 protected
   picks with a proof and supported settings, 20 are kept because an older
   prover found no match for the edit or reached a limit. Both avoidance
   proofs answer that question directly. Milestone 100 settles the other files
   for nine of the 20. All 20 are labeled unaffected. Write the rule before
   measuring it, one reason at a time, as in the
   [contract](../datasets/protection-resolution-v1/CONTRACT.md) of milestone
   99. 14 of the 20 are in two projects with a tox environment, which the same
   contract refuses. Leave those out first. The other six are in four
   projects, one of them in Vantage. So this step can meet the condition of
   two independent projects, which milestones 99 and 100 do not.
2. **Follow more imports of neighbors.** The question about other files stays
   open for eleven tests of one project and for the older withdrawal in
   `prism_257`. There the import of a test file reads standard input or opens
   a data file and decorates with code that is not followed.
3. **Test the extended method on new projects.** Milestone 98 finds 15 more
   affected tests on Vantage and adds no unaffected one, but those projects
   led to the method, and the gain comes from two of 24. Freeze the method,
   then draw a panel that shares no repository with any earlier one. Add a
   stratum of projects with a metaclass of their own, chosen by a source
   feature before any prediction, and report it apart. The captures need
   public reads, so the owner decides when to start. Capture requirement
   lists too. Such a list is the
   [only open setting](../datasets/path-closure-v1/SETTINGS.md#evidence-that-would-settle-an-open-setting)
   in 22 of the 72 older real changes with an open setting. Another 26 have
   no captured runner files.
4. **Review the labels with people.** Every label is an agent draft, including
   both drafts of the new panel. Start where a proof and a draft label point
   in different directions. In real projects these are 4 accepted reach claims
   on tests labeled unaffected and 0 complete avoidance proofs on tests with
   another label. The authored examples add 1 and 107. Keep the first drafts
   and report both scores. This replaces the earlier item on testing transfer.
   Vantage has the new projects for that test, and draft labels now limit
   every conclusion.
5. **Repair the known errors, then extend both proofs.** The [known limits](../datasets/operation-reach-v1/LIMITS.md)
   name small programs on which the producer still makes a wrong claim. Only
   the second implementation stops them today. Six kinds of wrong avoidance
   pass both sides of the sealed method. The extension of milestone 98 repairs
   those six and several others, so build the next version on it. A wrong
   avoidance could withdraw an affected test. Milestone 99 found
   [three more forms](../datasets/protection-resolution-v1/README.md#limits)
   that both methods miss. For new steps, the [traces](../datasets/operation-reach-v1/TRACE.md)
   list the steps that stop the remaining misses, by number of independent
   projects. The [remaining extras](../datasets/path-closure-v1/REMAINING.md) list
   what still keeps each one. Take the next step from these tables, never from
   one project alone. Require one positive and two negative authored controls,
   a run over every eligible change and a new panel before any claim about new
   projects. Vantage counts as development data as soon as its results are
   open. This replaces the earlier item on decorators and exceptions.
   Milestone 95 traces 4 of the 4 decorated callers. The cost has to fall as
   well. On the [inherited workloads](../datasets/operation-reach-v1/PERFORMANCE.md)
   the combined order misses all nine time limits and six of the nine
   memory limits.

**88 · Ownership and call reach.** The [successor](../datasets/meridian-v1/README.md)
rechecks all five Prism counterexamples in both revisions and retains the
earlier vetoes. It traces package exports, local decorator application,
argument binding and first use into the edited operation. On the earlier
28 projects, 11 newly reached definitions in two formerly empty queues
require explicit installation or socket assumptions. There were no new
source-only recoveries on that panel.

**89 · Guarded exclusions and cost.** Three resolved calls in two unrelated
development projects bypass the edited branch. Unchanged precision moved
from 63.81% to 69.03% and recall from 57.76% to 67.24% in the combined arm.
This remains 15 affected picks short of 93. At 93 affected picks, reaching
80% precision would require 23 or fewer extras, against the 35 remaining.
The [cost study](../datasets/meridian-v1/PERFORMANCE.md) separates
request-local reuse from independent verification. Riprova passed at
+18.24%. Python-aioretry exceeded the 25% ceiling by 0.792 ms. Keep
the current thresholds and measure the initialization cost in a fresh
worker before extending client reuse.

**90 · Prospective transfer.** All 36 orders tied on [24 new
projects](../datasets/meridian-v1/FRESH.md). Unchanged results were
28 TP, 47 FP, 39 FN, 112 TN and two uncertain picks. No strict gain,
no replicated benefit and nine empty queues. Keep selection offline.

**91 · TestCase ownership correction.** [Case owner v1](../datasets/case-owner-v1/README.md)
withdraws both unsupported authored launcher paths in the
[post-freeze review](../datasets/meridian-v1/REVIEW.md). All four real
script additions retain bilateral support. All 2,849 historical selections
stay in order. This resolves a safety defect in a separate offline check.
Meridian's original release veto stands.

**92 · Constructor admission and receiver tracking.** [Constructor flow
v1](../datasets/constructor-flow-v1/README.md) admits one of five
previously ineligible edits. Nine Light Cache tests reach the changed
constructor operation in both revisions. Four static controls stay out.
The 24-project development panel now has 30 unchanged misses, including
15 in the other four method cases. All earlier picks retain their ranks.
The gain is confined to one project. Keep this successor offline.

**93 · Bounded logging record delivery.** [Logging delivery v1](../datasets/logging-delivery-v1/README.md)
adds five filter callers in 300 and five formatter callers in 351.
All 2,858 parent selections remain in place. Under the documented
framework assumptions the 24-project development panel reaches
47/67 unchanged affected tests, with 47 unaffected picks unchanged.
The two real-socket and seven record-field uncertainties remain open.
Keep the study offline pending independent review and fresh transfer.

**94 · Bounded fixture-returned runners.** [Fixture runner v1](../datasets/fixture-runner-v1/README.md)
connects fixture setup and a returned closure to the first path
construction in a local helper. All seven affected callers in 271
enter under explicit assumptions. The help test stays out. All 2,868
logging selections retain their ranks. On the 24 development projects
the unchanged pool reaches 54/67 affected definitions with the same
47 unaffected picks. This is one project and remains offline.

**95 · Reach of a changed operation.** [Operation reach v1](../datasets/operation-reach-v1/README.md)
adds a test when every branch that lets one of its parameter rows pass starts
a changed operation, in both revisions. A second implementation checks each
record from the raw source. The study adds 28 unchanged tests, 4 of them in
authored examples and the others in 12 projects. 11 are on the 24-project
panel, among them 4 of 4 decorated callers in change 232. All 2,875 parent
selections keep their rank and evidence. The unchanged panel reaches 65/67
affected definitions with 47 unaffected picks. Keep the study offline pending
label review.

**96 · Proven bypass and evidence order.** [Path closure v1](../datasets/path-closure-v1/README.md)
withdraws a selected test only when every branch finishes without a changed
operation in both revisions, the second implementation agrees and the captured
runner settings are supported and equal. A [source reading](../datasets/path-closure-v1/ROUTES.md)
of the 47 panel extras found that 46 avoid the edit, seven of them without any
fact about the runner or outside code. An earlier decision protects 33 of the
47, four of these seven among them, so those stay. The cuts withdraw 4
unaffected and 0 affected unchanged picks on the panel, and 20 and 0 over all
560 changes. The evidence order, measured on its own, puts 17 affected tests
in the first slot of the panel, against 16 before. The [decision ledger](../datasets/decision-ledger-v1/README.md)
shows why each test stays or leaves.

**100 · Other files of the same run.** [Cross-file state v1](../datasets/cross-file-state-v1/README.md)
asks for every avoidance proof whether another test file can change what the
proof reads. The [contract](../datasets/cross-file-state-v1/CONTRACT.md) came
first. A producer and a checker that was written without sight of it have to
agree on every collected file, in both revisions and for any order. 22 of the
23 older withdrawals pass. One in `prism_257` has no sufficient evidence and
returns to the queue. Five of the ten tests that milestone 99 kept for other
files alone may leave, all in one project and all labeled unaffected. The
panel then has 38 unaffected picks instead of 43 with the same 65 affected
ones, and the older changes have 746 instead of 750. Vantage does not change.
A gain in one project does not meet the condition of two. Keep selection
offline.

**99 · Protections because of the runner configuration.** [Protection resolution v1](../datasets/protection-resolution-v1/README.md)
asks when a proof may lift an older decision to keep a test. Milestone 98
selects 1,486 protected unchanged tests in 176 changes. 59 have an avoidance
proof, 30 of them with supported settings. Ten are kept for the runner
configuration alone, all in one project. The first version of the
[contract](../datasets/protection-resolution-v1/CONTRACT.md) withdrew these
ten, and none is labeled affected. Then an adversary wrote programs in which
that version withdraws a test that reaches the change, for example through
state that a second test file leaves behind. The final rule refuses those
programs and also the ten, because their project has a second test file. So no
protection is lifted and every total of milestone 98 stays. If other test
files changed nothing, the panel would have 33 unaffected picks instead of 43
with the same 65 affected ones. That is a diagnosis. Keep selection offline.

**98 · Classes that a project metaclass builds.** [Metaclass flow v1](../datasets/metaclass-flow-v1/README.md)
follows the class statement through the metaclass to the finished class, by a
[contract](../datasets/metaclass-flow-v1/CONTRACT.md) with a list of refused
forms. Nine of 584 changes define or name a metaclass. On the opened Vantage
projects the combined order selects 89/96 affected unchanged tests instead of
74, and 68 unaffected ones as before. Precision moves from 52.11% to 56.69%.
The 15 tests belong to two projects, and the projects are development data
now. The panel and the 560 older changes keep every total. All 281 tests of the
Traitlets workload still end without a proof. They now stop at a call of
`globals()` instead of the metaclass. The review found
[six kinds of wrong avoidance](../datasets/operation-reach-v1/LIMITS.md#wrong-avoidance-claims-that-both-implementations-accept)
that both sides of the sealed method accept. No earlier withdrawal rests on
them. Keep selection offline.

**97 · Comparison on new projects.** [Vantage v1](../datasets/vantage-v1/README.md)
fixed its [sampling rules](../datasets/vantage-v1/screen/PROTOCOL.md) before any
search. It has 12 general and 12 enriched projects with 274 test definitions,
250 of them unchanged. Two agent drafts of the labels agree on 268 definitions
and were sealed before any prediction. Among unchanged tests the combined
order selects 74/96 affected definitions and 68 unaffected ones, against 73/96
and 71 for milestone 94. Projects with more affected picks: 1. Projects with
fewer: 0. The gain is small and does not repeat across projects. These release
conditions fail for the combined order: `assumptions`, `checked proofs`,
`replication`. These are unavailable: `audits`, `resources`. Keep selection
offline.

### Next decisions after Prism

**85 · Independent resolution and source coverage.** The
[revision-local proof layer](../datasets/prism-v1/CONTRACTS.md) resolves the
six known Horizon probes and protects the earlier package collision.
Preserve the original rejections. Multiple owners of the same canonical
module ID still prevent selection on one input.

**86 · Missing paths and precision.** Development recovered 19 of the 25
affected tests in four formerly empty queues under explicit assumptions.
Six draft false positives were withdrawn across two projects. The previous
panel reached 73.10% classified precision and 89.08% recall in the combined
projection. No protected losses appeared. A single project supports each
narrow delivery scenario. Keep all candidate selection offline.

**87 · Prospective transfer and review.** On the
[28-project panel](../datasets/prism-v1/FRESH.md), the source and conditional
projections matched Horizon. Unchanged precision was 63.81% and recall
57.76%. Neither replication nor strict gain passed. The
[comparison workflow](DASHBOARD_REVIEW.md#prism-comparisons) remains
available independently. There was no consented human timing study.

The [post-freeze safety review](../datasets/prism-v1/REVIEW.md) found two
unsafe withdrawals and three unsupported additions on authored inputs.
Preserve the five negative controls alongside the Horizon and Atlas probes.

1. **88 · Establish ownership before following calls.** First address
   path mutation, companion binding observations, metaclass descriptors,
   instance shadowing and script-local imports. Then bridge ordinary
   calls across scope boundaries. Start from
   the 49 newly observed misses and nine empty unchanged queues. Prioritize
   the first missing local edge shared across unrelated projects. Preserve
   operation witnesses, runner vetoes, ambiguity stops and the complete
   predecessor suite. Measure eligible opportunities before adding more
   single-library contracts.
2. **89 · Separate direct evidence from contextual noise.** Audit the 38
   extra picks and seven uncertain selections. Target independent closed
   branches, unchanged imports and observable input prerequisites. Profile
   the inherited cost of rebuilding syntax and evidence before optimizing.
   [Riprova](../datasets/prism-v1/PERFORMANCE.md#why-riprova-failed)
   exceeded its cold median allowance by 0.282 ms without entering Prism's
   new proof search.
3. **90 · Prospective replication.** Keep all 28 observations for regression.
   Require a new prediction-blind frame, recorded disagreements, protected
   budgets, gains across independent projects, first-trial resource compliance
   and explicit owner review before any activation.

### Next decisions after Horizon

**82 · Package binding and verification.** The
[Horizon study](../datasets/horizon-v1/README.md) reproduces the unsafe
Atlas child-module decision and vetoes it independently at the flat
exclusion boundary. It verifies the nine earlier package exclusions.
The [post-freeze review](../datasets/horizon-v1/REVIEW.md) found further
gaps in transitive parent writes, from-list order, private names, source
observation and receipt handling. Safety acceptance remains open.

**83 · Activation and callable delivery.** On 483 development changes
the source projection recovered seven affected definitions and withdrew
16 draft false positives. A further 21 recoveries require new assumptions.
Installed plugin activation has support on three projects. Decorator
delivery has support on two, one requiring a model construction assumption.
Neither a single argument-guard project nor two related Tomli cases
establish transfer. Keep the ranking alternative experimental.

**84 · Transfer and review.** Two blind agent reviews covered 26 new
projects. One failed input indexing. Across 25 supported projects all
34 alternatives tied. They selected 87 of 119 affected unchanged tests
and 45 unaffected tests. Precision was 65.91% and recall 73.11%.
At the observed TP count, reaching 80% precision requires removing
24 of the 45 extras. At the observed affected population, 80% recall
requires nine more hits. Four empty queues together account for 25
of 32 misses. A better ranker cannot recover these. The
[review workspace](DASHBOARD_REVIEW.md#horizon-review-guide) and
[CLI](USAGE.md) can be assessed separately from selection.

**Decision.** Keep production stable. A series of highly specific proof
grammars has improved previously examined cases without moving orders
on either of the last two panels. Prefer a common representation for
name publication, activation and observable effects. Spend the existing
resource budget on missing dependencies before increasing ranking cost.
Riprova passed at +19.853% with just 0.256 ms of median headroom.
The separate active Tomli proof spends more CPU on verification than
on inference even after prepared syntax reuse.
Consult the [profile and first trial](../datasets/horizon-v1/PERFORMANCE.md).
Keep CPU, RSS and cold validation thresholds intact.

1. **85 · Independent resolution and source coverage.** Build a small
   revision-local event stream with an independent verifier that reads
   source. Model complete import requests, implicit writes to parents,
   class-private names, field owners and first rejected arguments.
   Require bilateral runner receipts and classify incompatible layouts
   at eligibility. Accept only after the Atlas collision and all six
   Horizon probes fail safely, all accepted earlier cuts have supported
   evidence or explicit restorations, and controls survive renaming
   and input reversal. Preserve every original receipt.
2. **86 · Coverage before ranking.** Use the four empty prospective
   queues as development cases. Separate fixture requests, bound
   methods, forwarding and first delivery from opaque runtime state.
   Model source consumption explicitly. Require affected recovery on
   at least two unrelated projects per claimed family, two formerly
   empty queues with useful coverage and a precision gain on two
   independent projects. Reject protected losses, unsupported removals,
   shared decision caches and any resource violation. Measure both
   cold discovery and verification on all references.
3. **87 · Independent transfer and workflow validation.** Freeze a new
   general and enriched frame with at least 24 previously unused supported
   projects. Require separate human review or retain draft status.
   Preserve the strict common-point gain, two-project breadth, all
   protection, browser, integrity and cost gates. Report analyst time
   to inspect a path if a consented usability pilot is available.
   For inherently missing facts such as installed plugins and callback
   scheduling, consider a separately approved owner-supplied observation
   format with bounded provenance and privacy review. Do not execute
   analyzed projects. Require separate owner approval for any rollout.

### Next decisions after Atlas

The following priorities describe the plan before Horizon.

The next step is **better static binding and delivery evidence**, with a
separate gate for withdrawing existing recommendations. Keep the current
selection architecture and frozen references until a replacement
demonstrates transfer. Eight new projects had no unchanged selections
at all. Reranking cannot fill those queues. Future owner-supplied
observations could test assumptions about configured plugins and callbacks
in a separate consented study. Keep upstream execution out of the analyzer.

| Priority | Observed reach | Design, generalization and risk |
| --- | --- | --- |
| 1. Binding and proof safety | Nine exclusions at one project plus an authored unsafe removal | Simulate implicit child binding and retain every provider name. Useful across package layouts. Small local indexes, high correctness risk. |
| 2. Runner contracts | 16 prospective misses across three pytest plugins | Separate installed entry points, explicit selection, nested option parsing and first fixture or hook use. High complexity and uncertain environments. Bound generated test data and activation work. |
| 3. Callable identity | 11 misses across two decorator projects | Track closure captures, application and invocation. Reusable across fixtures and constructors. Budget per allocation to bound memory. |
| 4. Argument and startup cuts | 40 conservative and seven resolved false positives in 11 new projects | Begin with keyword binding failure, literal option guards and early rejection. Framework registration and independent setup make exclusion risk high. Measure abstention. |
| 5. Evidence verification and performance | Active serializer, plugin, registration and generator traces | Separate verifier grammar and complete provider lists. Measure traversal, cryptographic input checks and reconstruction independently. Avoid a shared final decision cache. |
| 6. Ranking and review | Seven changed development orders and losses in two cases | Keep existing scoring. Study unresolved paths and human review time before considering a ranking change. New view filters cost no analysis time. |

The counts identify overlapping opportunities, not predicted gains.
See [the remaining errors](../datasets/atlas-v1/TRANSFER.md) and
[the timing study](../datasets/atlas-v1/PERFORMANCE.md).

**82. Package safety and independently checkable decisions.** Freeze a
successor that rejects the child-module collision on either side at
inference and verification. Preserve the prior fallback for an invalid
upgrade or refuse the projection explicitly. Retain exact identities
for every alias, hook and imported provider. Cover name changes, cycles,
literal export order, competing paths and resource limits. Accept only
after replaying all 483 changes with zero unjustified withdrawals,
zero protected losses and equal cold and prepared artifacts.

**83. Reusable runner and callable delivery.** Require an authenticated
installation or an explicitly conditional driver at each framework
boundary. Cover installed pytest fixtures, captured decorator receivers
and argument rejection across at least two independent development
projects per claimed family. Each needs an unchanged reaching definition,
a bypass and a mutation which makes the route unsupported. Keep positive
delivery separate from negative proof. Retain caps, verify all historical
signatures, measure end-to-end costs and pass each resource limit.

**84. Independent validation and product readiness.** Predeclare another
24–36-project sample with separate general and enriched cohorts. Seek
independent human review of eligibility and labels, keeping draft status
if unavailable. Report coverage of entire projects with empty queues,
early affected coverage, ranking displacements, uncertain bounds and
time to inspect a withdrawal on desktop and phone. Require a common
fresh affected-count gain over every reference, evidence of benefit in
multiple projects, zero protected regressions, full integrity checks and
the original latency and memory thresholds. Require owner approval
before any production integration.

### Next decisions after safe runner

These were the priorities before Atlas. Item 81 and the decisions above
supersede this order.

**First move the [post-freeze vetoes](../datasets/safe-runner-v1/REVIEW.md)
into the next version's inference.** Reject unscheduled coroutine delivery
and competing imported class construction before granting precision.
Keep the frozen counterexamples reproducible.

1. **Model explicit plugin activation and proxy construction separately.**
   All 460 cases are now development data. Fourteen of the latest 21 misses
   involve one plugin. Prove activation, request, fixture body, receiver
   and the first encode before lock rejection. Protect the duplicate-name
   bypass. Verify the distinction in a second project before judging
   transfer. Do not globally accept coverage or plugin flags.
2. **Investigate framework prerequisites.** Seventeen serializer misses
   need Django bootstrap, DRF field construction and a paired proof for
   comprehension versus list construction. Six new registration misses
   need import-time application setup and template provenance. Three feed
   tests need generator consumption up to request construction. Keep
   scheduling, response delivery and external files separate.
3. **Require independent precision evidence.** Review the six Django
   authentication fallbacks, disputed iterable judgment and uncertain
   cases as separate sensitivity work. Preserve every frozen label. A
   known control branch cannot close independent initialization and
   setup paths on its own.
4. **Profile end-to-end cost.** Request-local scope preparation saved
   calls but increased independent verification time in the diagnostic.
   Keep unoptimized reconstruction, exact output comparisons and all
   reference-specific limits. Check the long tail on a dedicated host
   before drawing conclusions about latency on a shared laptop.
5. **Repeat prospectively.** Seek genuinely independent examples of
   supported runner options and a reaching setup prefix. The first six
   had no such example. Require the [same common-cell gain and protections](../datasets/safe-runner-v1/RELEASE.md)
   and owner approval before considering production.

### Next accuracy milestones by observed reach

The following is the prior ordering from the semantic-flow release.
Items 79–80 and the decisions above supersede it where they overlap.

1. **Model fixture results, setup and callback identity.** Start with
   a fixture that returns a local callable, its captured bindings and
   explicit invocation. Separately verify indirect requests, ordinary
   unittest setup, constructors and async fixture arguments. The
   [fresh misses](../datasets/semantic-flow-v1/FRESH_ERRORS.md) include
   25 returned calls, five indirect requests and eight direct nested
   pytest runs at one plugin. Other projects expose missing setup and
   inherited calls. Require a separately versioned pytest driver contract
   for cross-run plugin delivery. Unsupported plugin selection or
   scheduling stays uncertain. Count unique recoveries outside that
   single project before claiming broad utility.
2. **Separate alias and data use from import fallback.** The three
   largest fresh false-positive groups contain 71 of 106 picks. Follow
   sentinel identities and fixture aliases, distinguish membership
   equality from hashing, and bind field annotations to the allocating
   receiver. Check collection and initialization independently. Audit
   the disputed tuple-adapter label before extending the oracle.
   Also revisit the 52 Valideer controls and 13 Colorlog controls
   only with a model of inherited policy and shared registration.
   The counts describe candidate investigation scope, never a promised
   number of safe exclusions.
3. **Reduce reconstruction cost without sharing conclusions.** Use
   [the cost breakdown](../datasets/semantic-flow-v1/PERFORMANCE.md)
   to prioritize repeated indexing and proof reconstruction. Maintain a
   cold validator, bound request lifetime and measure the whole process.
   Strengthen the inference-level eager typing guard before reuse.
   More general parsing of untrusted text needs a bounded language model
   for the specific grammar. The document case still needs section
   constructors and line-conversion evidence.
4. **Validate on a new panel and separate deployment review.**
   Require complete inputs and blinded source judgments. Seek independent
   adjudication of disagreements. Keep paired per-project summaries and
   exercise ordinary projects plus a reaching stored method. Preserve
   [all current gates](../datasets/semantic-flow-v1/RELEASE.md), including
   the common fresh strict affected-count gain against every reference.
   A pure precision improvement cannot pass that rule. A future,
   separately approved policy could predeclare replicated precision
   gains across multiple unseen projects with identical protected
   selections, unchanged or better affected coverage at all caps,
   independent label review and the same safety and resource gates.
   It has no effect on this study. Only after a passing evaluation and
   owner approval, port a narrow slice behind an opt-in, compare shadow
   reports to reviewed witnesses and verify rollback before considering
   the default. Keep heuristic rankings and public schemas stable.

For each accuracy change, preserve the historical datasets and exact replay
reports. Keep all draft-affected tests and uncertain selections on the pinned
regressions. Publish the per-test changes, evidence, and review status with
the metrics. The complete test suite remains the merge gate.

### Model recommendation for development prompts

Include a model recommendation whenever handing off a CodeImpact prompt.
Recommend **GPT-6.2 Astra** for analyzer design, difficult accuracy work, and
review of dependency proofs. Recommend **GPT-6.2 Sol** for scoped implementation,
routine testing, documentation, and release work. Start the next analyzer accuracy refinement on **GPT-6.2 Astra with High
reasoning**.

Reviewed reference: `8d9661f1640619741ed25e570911bea838198666` on `main`, merged in
[PR #12](https://github.com/danielpan01/CodeImpact/pull/12). Its
[post-merge quality run](https://github.com/danielpan01/CodeImpact/actions/runs/43778102565)
passed. The [repository and UI review](REPOSITORY_REVIEW.md) distinguishes this
reference from the new local review changes and records actual verification.

Milestones 8A, 8B and 8C are merged. 8C landed in
[PR #15](https://github.com/danielpan01/CodeImpact/pull/15), commit
`7084ab04dd60881a6dde6e91986911f1d9f6ece2`, with
[post-merge CI passing](https://github.com/danielpan01/CodeImpact/actions/runs/43808633061).
Milestone 7 merged in [PR #16](https://github.com/danielpan01/CodeImpact/pull/16)
at `a4d29a7c7c462c32f0bb7978e45708166b0106b0`; its
[post-merge checks passed](https://github.com/danielpan01/CodeImpact/actions/runs/43930425754).
Milestone 9A merged in [PR #17](https://github.com/danielpan01/CodeImpact/pull/17)
at `41753b3522246fe8c947a27326ada95b1c285dce`, with
[post-merge CI passing](https://github.com/danielpan01/CodeImpact/actions/runs/43965036481).
The 9B descriptor slice merged in [PR #18](https://github.com/danielpan01/CodeImpact/pull/18)
at `383b819667f91e3bcf6a39e23c1cf5a7b6b3554e`. Its
[post-merge checks passed](https://github.com/danielpan01/CodeImpact/actions/runs/43974800145).
The 9B Slugify slice merged in [PR #19](https://github.com/danielpan01/CodeImpact/pull/19)
at `614e18bfd5d7f38b0a1a8564ba470f2fc34ded20`, with
[post-merge quality checks passing](https://github.com/danielpan01/CodeImpact/actions/runs/43984577616).
The 9C literal-table slice merged in [PR #20](https://github.com/danielpan01/CodeImpact/pull/20)
at `c1bfd751b0c6f4f64434e3c6d90d08166346b6df`.
The 9C validator/export slice merged in [PR #21](https://github.com/danielpan01/CodeImpact/pull/21)
at `7f1f99d6b565fa90833f09c864661c45fb7629fe`. The 9C parameter-table slice
merged in [PR #22](https://github.com/danielpan01/CodeImpact/pull/22) at
`ed728a0851e87308c0ed454071ded12adb37eda8`.
[Literal-table review](MODULE_DATA_REVIEW.md) · [Validator/export review](VALIDATOR_EXPORT_REVIEW.md) · [Parameter-table review](PARAMETER_TABLE_REVIEW.md)
See [the discovery receipt](TEST_DISCOVERY.md) and VALIDATION.md.
The repository-review reference above remains historical.

### Completed foundation

| Milestone | Status against roadmap | Evidence / remaining boundary |
| --- | --- | --- |
| 1. Frontend foundation | Merged, PR #7 | Shared design tokens, real input workflows, Tests-first workspace and coordinated evidence |
| 2. Review interactions | Merged, PR #8 | Test search/filter/sort, exact-path graph focus, file/symbol navigation and source coloring |
| 3. Frontend release polish | Merged, PR #9 | Light/dark themes, responsive focus/recovery and cross-browser checks; separate human walkthrough waived |
| 4. Mapping fallback | Code merged, PR #10 | Eleven false positives removed; broader LFU/descriptor work and independent label review remain |
| 5. Fresh v3 evaluation | Merged, PR #11 | Frozen six-case evaluation, discovery audit and pilot materials; human pilot deferred |
| 6. Local deployment preparation | Merged, PR #12 | Disposable bounded workers, access/admission controls, performance receipt and built-server checks; live hosting deferred |

The current authored replay has no recorded false positives or false negatives.
V2 retains 205 draft false positives. The original v3 result had 43 draft false
positives and **30 excluded definitions**.
Milestone 7 adds those 30 definitions to the expanded measurement. After the
finite-set refinement, it selects 44/120, with 42 TP / 2 FP / 0 FN / 64 TN.
All 12 uncertain definitions remain unselected.
The original 90-definition denominator and its exclusions remain frozen. All labels still require independent
review. Preserve the historical datasets and measurements through subsequent work.

The November 15 review also makes a bounded phone-spacing improvement: the complete
first demo recommendation is visible without scrolling at 360×844 and 390×844 in
both themes, with all controls and report data retained. This is a local refinement,
not another replacement of the frontend. See FRONTEND_ROADMAP.md and VALIDATION.md.

### Milestone sequence and remaining work

| Order | Milestone | Why now | Done when |
| --- | --- | --- | --- |
| 7 — merged | Bounded test-discovery coverage and explicit scope | Original v3 excluded 30 definitions in `test.py`; current version covers them | Supported filename policy is explicit; discovered/outside-scope inventories are auditable; new evidence and baseline are versioned without rewriting the original v3 result |
| 8 — merged | Visual character, large-report diagnostics and UI quality gates | The owner wants rounder controls and a less bland, more distinctive interface; the LFU example exposes 3,128 raw notes and the interface needs durable regression protection | A visible refresh improves controls, typography, surfaces and identity; grouped diagnostics and visual/accessibility checks protect the result |
| 9A — merged | Cachetools fallback refinement | Literal-raising local callback proof removes one LFU false positive; 124 remain | All six affected/eight uncertain LFU selections and retained evidence preserved; separate `lfu-callback-v1` receipts |
| 9B — descriptor merged | Bounded ordinary descriptor binding | One removed false positive and 30 remain | All five selected uncertain IDs and retained evidence match the prior replay |
| 9B — Slugify merged | Known legacy dispatch avoids modern truncation | 66 Boundary false positives removed and 51 Slugify false positives remain across both cases | All affected and uncertain outcomes preserved with dedicated receipts |
| 9C — literal tables merged | Existing literal rule-table edits | 14 Inflection rule-case false positives removed, six affected definitions retained | Production and test-module contributions audited independently with exact replacement evidence |
| 9C — validator/export merged | Additive package exports with unchanged explicit members | Four validator-addition false positives removed. Two decorated tests retain fallback | Exact evidence, two-revision proof and separately versioned receipts |
| 9C — parameter tables merged, PR #22 | Inflection titleize body and test parameter data | 20 unrelated recommendations removed, one mutation/cleanup case retains fallback | Separate evidence for the source function and test-module table, measured with preserved labels |
| 10 — merged, PR #23; review pending | Fresh v4 evaluation and source-label review workflow | Frozen v4 selects 92/105 with 57 draft false positives, 16 uncertain selections and 64 outside discovery | Six frozen changes, source-only review and strict offline replay. Independent label review remains pending |
| Post-10 discovery — merged, PR #24 | Bounded mixed-case `unittest.TestCase` method discovery | Both IceCream changes now cover all 32 definitions each, with 48 draft false positives across the two changes | Frozen v4 stays runnable. A separately versioned evaluation records the new denominator, exact IDs and evidence |
| Post-10 timestamp fallback — merged, PR #25 | Guarded variadic calls on a bound instance | Synthetic controls exclude the nonempty-only path. The pinned timestamp case retains all 32 paths because initialization and external calls are unproved | The successor records zero removals. Further IceCream precision needs source evidence for those initialization and call effects |
| Post-10 inline parameter row — merged, PR #26 | One added row registered by a known pytest decorator | Closed-source controls shed the unrelated test-module contribution. The pinned small-delta case retains its 20 paths | The successor records the exact result. Further precision depends on closing the bootstrap and collection audit |
| Post-10 explicit package re-export — merged, PR #27 | Qualified package calls and passive source initialization | Closed-source controls gain exact call evidence without changing selected IDs. The pinned Humanize paths stay conservative | The successor locks the exact evidence delta |
| Humanize package initialization — audited, PR #28 | Check runtime dependency provenance before extending resolution | Both pinned trees lack an exact setuptools pin or a recorded environment sufficient to prove its effects | Keep the current fallback. Move the next proof to a captured dependency with a measured discrepancy |
| Inflection set cleanup — merged, PR #28 | One source-owned literal set insertion with matching `finally` cleanup | `inflection_title` selects 1/22. Its resolved `titleize` path is retained and its only draft false positive is removed | Two-revision proof, exact evidence and `set-cleanup-v1` receipt. [Source review](SET_CLEANUP_REVIEW.md) |
| Inflection empty-string guard — merged, PR #30 | Direct known empty argument returns before reading edited rule tables | `inflection_rules` selects 7/22. All six affected paths and the conservative `test_uncountability` path are retained | Two-revision proof and separate `empty-string-guard-v1` receipt. [Source review](EMPTY_STRING_GUARD_REVIEW.md) |
| Inflection finite uncountability guard — merged, PR #31 | Prove identity returns and rule-table bypass for every collected literal-set member | `inflection_rules` selects 6/22. The six affected paths match their prior evidence | Two-revision source and effects audit with a separate `finite-string-guards-v1` receipt. [Source review](UNCOUNTABLE_GUARD_REVIEW.md) |
| PyISO8601 Hypothesis wrappers — audited, PR #32 | Compare the pinned decorator, strategies and runner provenance | The validator case stays at 4/8. Nox leaves test dependencies unpinned, and the locked Hypothesis release uses installed entry points and pytest hooks | Retain both package paths and protect their execution boundary with regressions. [Source audit](HYPOTHESIS_VALIDATOR_AUDIT.md) |
| Bounded pytest fixture dependencies — merged, PR #33 | Connect a plain test's required parameter to its same-directory conftest fixture | The authored `test_quote` now reaches `core.price`, raising authored recall from 23/25 to 24/25 | Typed fixture evidence per revision, a separate authored receipt, and identical real-corpus replays. [Results](CORPUS.md#pytest-fixture-successor) |
| Literal runtime imports — merged, PR #34 | Resolve the authored importlib and getattr call through a literal local binding | `test_read` reaches `core.price` in both revisions. Authored recall rises to 25/25 | Existing call evidence and report versions, frozen baselines, and a separately pinned result. [Results](CORPUS.md#literal-runtime-import-successor) |
| V4 source-label pilot — self-review complete | Review the Humanize small-delta and oyaml contextual-error draft labels from pinned source | The self-review retained all 51 draft labels, including seven uncertain labels | Independent human review was skipped at the owner's direction. The review artifacts and frozen measurements are preserved. [Review record](V4_REVIEW_PILOT.md) |
| oyaml dump-versus-load boundary — audited | Trace six dump recommendations and the constructor edit in both pinned revisions | All six retain test-module fallback. The added external constructor import independently produces the same paths | Pin the runtime and dependency provenance before proving the registration, export, and test initialization effects. [Source audit](OYAML_DUMP_LOAD_AUDIT.md) |
| Fresh v5 evaluation — implemented | Freeze four changes with traceable source paths across Cached Property and Python SemVer | 102/239 selected, with 33 draft misses, 52 draft false positives and one selected uncertain definition | A separate offline replay pins all four cases, exact paths and discrepancies. Human label review was skipped. [V5 results](REAL_EVALUATION_V5.md) |
| Bounded Python SemVer equality — implemented | Trace single `==` assertions between instances of the same exact source class to the bound wrapper | The subclass case selects 5/106, adding two resolved recommendations with no new draft false positives. It retains 27 draft misses | The original v5 replay and separate `exact-equality-v1` gate preserve exact selection, evidence and discrepancy records. [Source proof and remaining misses](REAL_EVALUATION_V5.md#exact-class-equality-successor) |
| Dashboard Review plan — implemented | Track which recommendations have been inspected and which need follow-up | A searchable queue, revision-aware dependency preview and Markdown handoff work on desktop and phones | Browser-local decisions are scoped to the exact stable analysis result. The original JSON remains the complete source and evidence export. [Frontend roadmap](FRONTEND_ROADMAP.md) |
| Offline report reopening — implemented | Resume a previously exported report on desktop or phone | Schema 2.0 and 2.1 files open in the existing workspace with their recorded provenance and matching browser-local plan | Local validation gates report replacement. [Workflow and screenshots](FRONTEND_ROADMAP.md) |
| Python SemVer class-preserving prerelease factory — implemented | Track an exact receiver class through a source-defined static string helper and constructor | Eight draft-affected tests gain resolved equality evidence in both revisions. The subclass case selects 13/106 with 19 misses and two false positives | The separate `prerelease-factories-v1` replay preserves both earlier measurements. [Factory trace and results](REAL_EVALUATION_V5.md#class-preserving-prerelease-factories) |
| Python SemVer first equality assertion — implemented | Prove the first direct equality from its preceding assignments while auditing function-wide bindings | The subclass case gains two resolved recommendations at lines 64 and 155 and selects 15/106, with 17 draft misses and two false positives | A separate `first-assertion-v1` replay pins the exact operator evidence. [Results](REAL_EVALUATION_V5.md#first-equality-assertion) |
| Python SemVer exact-class less-than — implemented | Resolve the first `__lt__` call from a supported direct assertion with same-class operands | Two new resolved recommendations cite line 129 and lines 299–301. The subclass case reaches 17/106 selected with 15 draft misses and two false positives | A separate `exact-less-than-v1` replay pins the operator evidence. [Results](REAL_EVALUATION_V5.md#exact-class-less-than-evidence) |
| Python SemVer exact-class inequality — implemented | Resolve the initial call to an explicit `__ne__` from a supported direct assertion with same-class operands | One new recommendation cites line 138 in both revisions. The subclass case reaches 18/106 selected with 14 draft misses and two false positives | The separate `exact-inequality-v1` replay pins the evidence and discrepancies. [Results](REAL_EVALUATION_V5.md#exact-class-inequality-evidence) |
| Python SemVer builtin dictionary inequality — implemented | Resolve the initial `__ne__` call from a source-defined class to an exact builtin dictionary | One new recommendation cites line 167 in both revisions. The subclass case reaches 19/106 selected with 13 draft misses and two false positives | The separate `dictionary-inequality-v1` replay pins the evidence and discrepancies. [Results](REAL_EVALUATION_V5.md#inequality-with-a-builtin-dictionary) |
| Python SemVer literal pytest parameter less-than — implemented | Prove the initial `__lt__` call when every row supplies the same exact builtin tuple or list type | Two definitions gain evidence at lines 206 and 235. The subclass case reaches 21/106 selected with 11 draft misses and two false positives | The separate `parameterized-less-than-v1` replay pins both assertion ranges and the discrepancies. [Results](REAL_EVALUATION_V5.md#less-than-with-literal-pytest-parameters) |
| Python SemVer literal string parameter less-than — implemented | Resolve the first `__lt__` call from a source-class instance to a parameter whose rows are exact builtin strings | One new recommendation cites line 264 in both revisions. The subclass case reaches 22/106 selected with ten draft misses and two false positives | The separate `string-parameter-less-than-v1` replay pins the assertion range and remaining discrepancies. [Results](REAL_EVALUATION_V5.md#less-than-with-literal-pytest-string-parameters) |
| Python SemVer less-than inside `pytest.raises` — implemented | Prove the initial `__lt__` call in a single-expression `ValueError` context with literal string parameters | One new recommendation cites line 283 in both revisions. The subclass case reaches 23/106 selected with nine draft misses and two false positives | The separate `raises-less-than-v1` replay pins the comparison range and remaining discrepancies. [Results](REAL_EVALUATION_V5.md#less-than-inside-pytestraises) |
| Python SemVer greater-than inside `pytest.raises` — implemented | Prove the initial `__gt__` call in a single-expression `TypeError` context with an exact integer literal | One new recommendation cites line 291 in both revisions. The subclass case reaches 24/106 selected with eight draft misses and two false positives | The separate `raises-greater-than-v1` replay pins the comparison range and remaining discrepancies. [Results](REAL_EVALUATION_V5.md#greater-than-inside-pytestraises) |
| Python SemVer keyed `min` and `max` — implemented | Follow two literal inputs through a source-proved helper and key, then resolve the initial ordering call | Four new recommendations cite helper lines 217 and 236 in both revisions. The subclass case reaches 28/106 selected with four draft misses and two false positives | The `keyed-extrema-v1` replay pins both call hops and the remaining discrepancies. The three-parameter `test_prerelease_order` remains outside the proof. [Results](REAL_EVALUATION_V5.md#keyed-min-and-max) |
| Python SemVer keyed comparisons from literal pytest tables — implemented | Follow two named string columns through the same key and helper proof | `test_prerelease_order` gains both-revision evidence at test line 43 and helper line 236. The subclass case reaches 29/106 selected with three draft misses and two false positives | The separate `keyed-parameters-v1` replay pins both call hops for the definition. Shared helpers cannot supply a missing revision proof. [Results](REAL_EVALUATION_V5.md#keyed-min-and-max-from-literal-pytest-tables) |
| Python SemVer factory equality with literal pytest dictionaries — implemented | Resolve the first `__eq__` call from an exact source-class factory result to a dictionary column | `test_should_parse_version_with_optional_minor_and_patch` gains both-revision evidence at line 103. The subclass case reaches 30/106 selected with two draft misses and two false positives | The `parameter-dictionary-equality-v1` replay pins the definition-level path and its evidence. The neighboring legacy parser remains unselected. [Results](REAL_EVALUATION_V5.md#factory-equality-with-literal-pytest-dictionaries) |
| Python SemVer replacement equality with literal pytest keywords — implemented | Verify the receiver, initialized field reads, builtin dictionary update, constructor binding and raising handler | `test_should_return_versioninfo_with_replaced_parts` gains both-revision evidence at line 45. The subclass case reaches 31/106 selected with one draft miss and two false positives | The `parameter-replace-equality-v1` replay pins the definition-level path. The neighboring legacy replacement test remains unselected. [Results](REAL_EVALUATION_V5.md#replacement-equality-with-literal-pytest-keywords) |
| Python SemVer rich comparison through a changed helper — implemented | Verify the wrapper, bound operator and equal normalized core fields for first direct `<` or `!=` assertions | The prerelease case gains two recommendations at lines 138 and 299–301 and upgrades evidence at line 129. It reaches 73/105 selected with two draft misses | The `comparison-helper-v1` replay pins each test's evidence by revision. The subclass case keeps its prior recommendations. [Results](REAL_EVALUATION_V5.md#rich-comparison-paths-to-the-changed-helper) |
| Python SemVer comparison helper through dictionary conversion — implemented | Follow a direct `!=` assertion through the wrapper and verified `cls(**other)` branch for a builtin `dict` of literal keywords | `test_should_compare_version_dictionaries` gains evidence at line 167 in both revisions. The prerelease case reaches 74/105 selected with one draft miss | The `dictionary-comparison-helper-v1` replay pins the new path and three same-helper score changes. The subclass recommendations stay unchanged. [Results](REAL_EVALUATION_V5.md#rich-comparison-through-literal-dictionary-conversion) |
| Python SemVer CLI callback from a literal pytest row — implemented | Verify the namespace, context entry, re-export and forwarding wrapper, then prove equal normalized core fields | The equal-version row gives `test_should_process_parsed_cli_arguments` both-revision evidence at line 104. The prerelease case reaches 75/105 selected and covers all 35 draft affected definitions | The `namespace-callback-v1` replay pins the new path and four same-helper score changes. The subclass case retains the remaining v5 draft miss. [Results](REAL_EVALUATION_V5.md#literal-namespace-callbacks-through-the-cli) |
| Python SemVer keyed callbacks under `pytest.warns` — implemented | Verify literal callback rows, argument expansion, warning context and normal forwarding to keyed comparisons | `test_should_raise_deprecation_warnings` gains separate evidence for the `max_ver` and `min_ver` rows in both revisions. The subclass case reaches 32/106 selected and the frozen v5 sample covers all 82 draft affected definitions | The `warning-callback-v1` replay pins the addition, preserves the prior recommendations and still records 52 draft false positives and one uncertain selection. [Results](REAL_EVALUATION_V5.md#keyed-callbacks-in-pytestwarns) |
| Fresh v6 evaluation — implemented | Freeze six changes across XMLtodict, python-dotenv, and tokenize-rt on merged `060547c` | The first run selects 239/399, with 27 draft true positives, 208 false positives, zero false negatives, and four uncertain selections | The separate offline gate pins source, review artifacts, first measurement, and exact evidence. Independent label review is pending. [V6 results](REAL_EVALUATION_V6.md) |
| XML declaration-handler reachability — implemented | Bind an explicit false argument or prove a fresh Expat parser with only ordinary element and text events | Six recommendations are removed from each XMLtodict case. The v6 successor reaches 227/399 selected with 196 draft false positives and zero false negatives | Keep the frozen replay, graph, scores, and retained evidence. Unsupported input and parser bindings stay conservative. [Successor results](REAL_EVALUATION_V6.md#xml-declaration-handler-reachability) |
| XMLtodict boolean formatting options — implemented | Prove `force_cdata=True` and `xml_attribs=False` through the parser and SAX handler for ordinary literal XML | Each XMLtodict case loses three draft false positives. The v6 successor selects 221/399 definitions, with 190 draft false positives and zero false negatives | Both prior v6 replays and all retained evidence are preserved. [Successor results](REAL_EVALUATION_V6.md#xml-boolean-formatting-options) |
| XMLtodict literal attribute prefix — implemented | Prove `attr_prefix='!'` through the SAX constructor and local attribute-key loop for ordinary literal XML | `test_custom_attrib` is removed from each XMLtodict case. The successor selects 219/399 with 188 draft false positives and zero false negatives | The frozen v6 replay, both earlier successors, and retained evidence are preserved. [Successor results](REAL_EVALUATION_V6.md#xml-literal-attribute-prefix) |
| XMLtodict literal text formatting — implemented | Trace the exact text key paired with `force_cdata=True` and the literal newline separator on the source SAX handler | `test_custom_cdata` and `test_semi_structured` drop from each XMLtodict case. The successor selects 215/399 with 184 draft false positives and zero false negatives | Every call needs proof in both revisions. The graph, retained evidence, and all earlier v6 replays are preserved. [Successor results](REAL_EVALUATION_V6.md#xml-literal-text-formatting) |
| XMLtodict selective text wrapping — implemented | Prove the early return for explicit `False` and empty tuples and builtin membership for ordinary literal element-name tuples | Six recommendations drop from each XMLtodict case. The callable control stays selected. The successor selects 203/399 with 172 draft false positives and zero false negatives | Each call requires proof in both revisions. Graph edges, retained evidence, and all earlier v6 replays are preserved. [Successor results](REAL_EVALUATION_V6.md#xml-selective-cdata) |
| XMLtodict test-local CDATA callback — implemented | Trace a direct, unrebound local callback whose only operation checks an ordinary element name against a bounded literal list of exact strings | The callback test drops from each XMLtodict case. The successor selects 201/399 with 170 draft false positives and zero false negatives | Every call needs proof in both revisions, including reuse of the same callback. The predecessor replay reproduces from merged `main` at `7759650`. [Successor results](REAL_EVALUATION_V6.md#xml-test-local-cdata-callback) |
| XMLtodict test-local postprocessors — implemented | Verify attribute and element values through local integer conversion, key suffixing, and selective omission | Three postprocessor recommendations drop from each XMLtodict case. The successor selects 195/399 with 164 draft false positives and zero false negatives | Every reachable conversion needs proof in both revisions. Graph edges, retained evidence, and the prior replays are preserved. [Successor results](REAL_EVALUATION_V6.md#xml-test-local-postprocessors) |
| python-dotenv current-directory guard — implemented for closed source | Prove the literal short-circuit, re-export binding, directory setup, and collection | All three captured bodies qualify in closed examples. The frozen case retains all three candidates because eager initialization is unproved. The successor remains at 195/399 with 164 draft false positives and zero false negatives | Keep opaque imports and fixture setup conservative. The prior replays, all six v6 analyses, and the loading-flag case are preserved. [Successor results](REAL_EVALUATION_V6.md#dotenv-explicit-current-directory-search) |
| tokenize-rt middle-token reachability — implemented | Prove that ordinary numeric source cannot enter the edited middle-token branch while retaining independent module fallback | Twelve recommendations switch from resolved calls to test-module evidence across the two cases. The replay still selects 195/399, with 164 draft false positives and zero false negatives | Audit the test-module registration changes separately before considering further reductions. [Successor results](REAL_EVALUATION_V6.md#tokenizer-middle-token-reachability) |
| Additive pytest registration — implemented | Isolate an added test's marks, literal parameters, and direct imports from unchanged numeric-input callers | Six template-string recommendations drop and six named-escape recommendations reroute to the independent production module. V6 selects 189/399, with 158 draft false positives and zero false negatives | The active production-module contribution stays conservative. [Successor results](REAL_EVALUATION_V6.md#additive-pytest-registration) |
| Tokenizer named-escape initializer — implemented | Prove the complete isolated regex initialization, sole helper read, and guarded call for closed numeric-input tests | Six named-escape recommendations drop. V6 selects 183/399, with 152 draft false positives and zero false negatives | Opaque initialization, unrelated edits, and independent helper callers retain evidence. [Successor results](REAL_EVALUATION_V6.md#isolated-named-escape-regex-initialization) |
| Unchanged Token and Offset operations — implemented | Trace exact literal NamedTuple construction, equality, the offset property, and token matching through both revisions | Three recommendations drop per tokenizer case. V6 selects 177/399, with 146 draft false positives and zero false negatives | Collection and initialization are checked independently. Unproved calls and independent paths retain evidence. [Successor results](REAL_EVALUATION_V6.md#unchanged-token-and-offset-operations) |
| Unchanged tokenizer regex helpers — implemented | Prove the literal hit and miss through the partition helper and all four rows through the unchanged string parser | Three recommendations drop per tokenizer case. V6 selects 171/399, with 140 draft false positives and zero false negatives | Shadowed compilers, unresolved cases, cache inspection, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V6.md#unchanged-tokenizer-regex-helpers) |
| Fresh token lists and unchanged helpers — implemented | Trace reverse iteration and string-part lookup at index zero after the closed converter returns a fresh list | Three recommendations drop per tokenizer case. V6 selects 165/399, with 134 draft false positives and zero false negatives | Unsupported inputs, helper rebinding, and independent setup paths retain evidence. [Successor results](REAL_EVALUATION_V6.md#fresh-token-lists-and-unchanged-helpers) |
| Parenthesized strings and call boundaries — implemented | Trace eight literal rows through the closed token converter and the unchanged backward search | Two recommendations drop per tokenizer case. V6 selects 161/399, with 130 draft false positives and zero false negatives | Unknown rows, shadowed keyword bindings, and independent paths remain eligible. [Successor results](REAL_EVALUATION_V6.md#parenthesized-strings-and-call-boundaries) |
| Adjacent and multiline ordinary strings — implemented | Trace four audited string-part rows and every token and byte offset in one multiline assertion | Two recommendations drop per tokenizer case. V6 selects 157/399, with 126 draft false positives and zero false negatives | Unproved source spellings, starts, bindings, or independent paths retain evidence. [Successor results](REAL_EVALUATION_V6.md#adjacent-and-multiline-ordinary-strings) |
| Version-gated f-string tokenization — implemented | Prove the empty f-string search in both version branches and exact brace restoration for two audited literals | Three recommendations drop in the template case and one in the named-escape case. V6 selects 153/399, with 122 draft false positives and zero false negatives | The changed Unicode helper and directly added tests retain their evidence. [Successor results](REAL_EVALUATION_V6.md#version-gated-f-string-tokenization) |
| Unchanged tokenizer CLI test — implemented | Model the built-in pytest fixtures, one explicit filename, and the seven printed token records for the fixed assignment | One recommendation drops per tokenizer case. V6 selects 151/399, with 120 draft false positives and zero false negatives | Changed CLI bodies, unproved fixtures, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V6.md#unchanged-tokenizer-cli-test) |
| Unchanged brace escape assertions — implemented | Verify additive registration, the bound helper and regex initializer, and all four literal rows in each revision | One template-case recommendation drops. V6 selects 150/399, with 119 draft false positives and zero false negatives | Roundtrip cases still need a verified working directory and file binding. Independent paths and added tests retain evidence. [Successor results](REAL_EVALUATION_V6.md#unchanged-brace-escape-assertions) |
| Tokenizer roundtrip runner audit — implemented | Trace the pinned caller workflows, observed delegate and checkout revisions, tox commands, and relative-file provenance | Both roundtrip recommendations retain their exact evidence. The offline audit replay pins the unchanged 150/399 result | Historical run context, dependency versions and encoding remain unproved. [Runner audit](REAL_EVALUATION_V6.md#roundtrip-runner-audit) |
| Dotenv file and stream setup audit — implemented | Trace the two `dotenv_values` calls, the five added registrations, and the package initialization path independently | Both recommendations retain their score-50 test-module evidence. A production-only diagnostic selects neither candidate | Audited test setup still depends on uncaptured `sh` and Click effects during collection. [Dotenv values audit](REAL_EVALUATION_V6.md#dotenv-explicit-file-and-stream-audit) |
| Fresh v7 evaluation — implemented | Measure the merged `302fbbb` analyzer on six unseen changes from parse, schema, and zipp | The first v7 replay selects 417/519, with 22 draft true positives, 381 false positives, zero false negatives, and 14 uncertain selections | V6 is regression data. [V7 results](REAL_EVALUATION_V7.md) |
| Parse fractional-seconds directive — implemented | Check the isolated `%f` edit independently from key-only regex initialization and the added test's registration | Two recommendations drop. V7 selects 415/519 with 379 draft false positives, zero false negatives, and 14 uncertain selections | A next slice can audit fixed date-only and time-only literal readers. [Successor results](REAL_EVALUATION_V7.md#fractional-seconds-directive-successor) |
| Parse literal dates and times — implemented | Prove all literal date, ordinal-date and clock inputs in four tests against the isolated `%f` edit | Four more recommendations drop. V7 selects 411/519 with 375 draft false positives, zero false negatives, and 14 uncertain selections | Runtime-derived years, timezone inputs, and multi-field formats retain evidence. [Successor results](REAL_EVALUATION_V7.md#literal-date-and-time-successor) |
| Parse literal UTC datetimes — implemented | Audit the `%z` value, key-only initialization, local `timezone` import, UTC assertion, and version mark in both revisions | Two more recommendations drop. V7 selects 409/519 with 373 draft false positives, zero false negatives, and 14 uncertain selections | Other offsets, dynamic bindings, runtime-derived date assertions, and multi-field formats retain evidence. [Successor results](REAL_EVALUATION_V7.md#literal-utc-datetime-successor) |
| Parse literal date captures — implemented | Check all six literal calls, including month names, decimal fields, and positional and named assertions | One more recommendation drops. V7 selects 408/519 with 372 draft false positives, zero false negatives, and 14 uncertain selections | Locale changes in captured setup and unsupported formats or assertions retain evidence. [Successor results](REAL_EVALUATION_V7.md#literal-date-capture-successor) |
| Parse legacy datetime group counts — implemented | Trace the seven literal aliases through key-only dispatch, their unchanged converters, and the trailing fixed capture | One more recommendation drops. V7 selects 407/519 with 371 draft false positives, zero false negatives, and 14 uncertain selections | Unsupported inputs, custom converters, mismatched captures, and initialization changes retain evidence. [Successor results](REAL_EVALUATION_V7.md#legacy-datetime-successor) |
| Parse plain captures — implemented | Verify untyped fixed, named, and mixed captures in three literal tests before typed dispatch | Three recommendations drop without reroutes. V7 selects 404/519 with 368 draft false positives, zero false negatives, and 14 uncertain selections | Repeated or typed fields, malformed inputs, unproved initialization, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#plain-capture-successor) |
| Parse repeated named captures — implemented | Verify the first capture, the matching or mismatching backreference, and the single conversion for successful decimal matches | Four recommendations drop without reroutes. V7 selects 400/519 with 364 draft false positives, zero false negatives, and 14 uncertain selections | Mismatched field types, custom converters, unsupported inputs, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#repeated-named-capture-successor) |
| Parse literal decimal and word captures — implemented | Check six fixed and named capture calls, their typed values, and the two failed matches | Four recommendations drop without reroutes. V7 selects 396/519 with 360 draft false positives, zero false negatives, and 14 uncertain selections | Signs, numeric prefixes, unknown or custom formats, altered initialization, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#literal-decimal-and-word-capture-successor) |
| Parse literal aligned captures — implemented | Verify six left-, right-, and center-aligned calls, their space padding, exact capture boundaries, and the decimal converter's space handling | Four recommendations drop without reroutes. V7 selects 392/519 with 356 draft false positives, zero false negatives, and 14 uncertain selections | Custom fills, widths, unsupported numeric forms, altered initialization, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#literal-aligned-capture-successor) |
| Parse literal fixed-point captures — implemented | Verify eight calls through sign, width, precision, the anchored fixed-point group, and builtin float conversion | Two recommendations drop without reroutes. V7 selects 390/519 with 354 draft false positives, zero false negatives, and 14 uncertain selections | Datetime `%f`, custom converters, unsupported fixed-point forms, altered initialization, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#literal-fixed-point-successor) |
| Parse deferred Match evaluation — implemented | Verify the literal anchored parse and full-range search, Match handoff, and immediate fixed tuple assertions | Two recommendations drop without reroutes. V7 selects 388/519 with 352 draft false positives, zero false negatives, and 14 uncertain selections | Custom converters, explicit search bounds, missing matches, iterator routes, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#deferred-parse-match-successor) |
| Parse bounded literal `findall` — implemented | Verify the eager and deferred capture comprehensions, match-end progress, and case-sensitive no-match result | Three recommendations drop without reroutes. V7 selects 385/519 with 349 draft false positives, zero false negatives, and 14 uncertain selections | Other formats, custom converters, explicit bounds, unproved progress, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#literal-parse-findall-successor) |
| Parse bounded eager search — implemented | Verify the first unanchored match for literal plain and decimal captures and the positional-offset miss | Three recommendations drop without reroutes. V7 selects 382/519 with 346 draft false positives, zero false negatives, and 14 uncertain selections | Unsupported first matches, custom converters, explicit end bounds, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#literal-eager-parse-search-successor) |
| Parse bounded literal escaping — implemented | Verify anchored doubled-brace matches and misses, and index-zero captures beside escaped punctuation | Four recommendations drop without reroutes. V7 selects 378/519 with 342 draft false positives, zero false negatives, and 14 uncertain selections | Malformed braces, typed fields, unsupported assertions, altered initialization, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#literal-parse-escaping-successor) |
| Parse bounded untyped captures and flags — implemented | Verify newline and Unicode captures and both outcomes of the literal case-sensitivity test | Four recommendations drop without reroutes. V7 selects 374/519 with 338 draft false positives, zero false negatives, and 14 uncertain selections | Dynamic flags, unsupported fields or access, altered initialization, and independent paths retain evidence. [Successor results](REAL_EVALUATION_V7.md#untyped-parse-capture-and-flag-successor) |
| Batched offline v7 gate — implemented | Run the reference and its successors in receipt order, passing each verified report to its immediate successor | The original 16-profile benchmark cut analyses from 136 to 16 and local wall time from 666.19 s to 99.31 s | The standalone targets and filenames remain available. Add new successor profiles to the suite in receipt order. [Validation](VALIDATION.md#batched-v7-offline-gate) |
| Batched offline v6 gate — implemented | Pass the 20 verified profile reports through the replay chain and preserve the separate roundtrip and dotenv audits | Full-profile analyses fell from 250 to 20 and measured local wall time fell from 815.10 s to 72.41 s | The standalone targets and filenames remain available. The suite still runs the production-only dotenv analysis once. [Validation](VALIDATION.md#batched-v6-offline-gate) |
| Parse hyphenated fields — implemented | Compare literal format tokens, captures, and original names across the field-name edit and verify isolated test registration | Nine recommendations drop without reroutes. V7 selects 365/519 with 329 draft false positives, zero false negatives, and 14 uncertain selections | Both added hyphenated-field tests retain direct evidence. Unsupported fields and independent paths retain fallback. The existing v7 CI suite verifies all 17 profiles. [Successor results](REAL_EVALUATION_V7.md#parse-hyphenated-field-successor) |
| Parse typed and repeated captures across the hyphenated-field edit — implemented | Verify every literal call, decimal or word capture, repeat backreference, and match failure in both revisions | Eight recommendations drop without reroutes. V7 selects 357/519 with 321 draft false positives, zero false negatives, and 14 uncertain selections | Both changed tests and the repeated-type mismatch retain evidence. The v7 suite verifies 18 profiles. [Successor results](REAL_EVALUATION_V7.md#parse-typed-captures-across-the-hyphenated-field-edit) |
| Parse aligned and fixed-point captures across the hyphenated-field edit — implemented | Verify the 14 literal calls, padding, conversions, and asserted results in both revisions | Six recommendations drop with zero additions or reroutes. V7 selects 351/519, with 315 draft false positives, zero false negatives and 14 uncertain selections | Classified precision rises from 6.41% to 6.53%. Recall holds at 22/22. The v7 suite includes the pinned successor. [Per-test results](REAL_EVALUATION_V7.md#parse-alignment-and-fixed-point-captures-across-the-hyphenated-field-edit) |
| 11 | Developer pilot and usability iteration — owner-deferred | Other developers can expose workflow problems not visible to automated tests | Owner resumes the pilot; actual participants complete prepared tasks; feedback and resulting changes are documented |
| 12 | Controlled hosted pilot — owner-deferred | The service is verified locally, not on a real host | Owner chooses/authorizes a host; TLS, secrets, Linux isolation/resource behavior, rate limits, recovery and privacy are verified there |
| 13 | Integrations and persistence — conditional | Accounts, server-side report storage, CI annotations or private repositories need real usage requirements | A specific pilot need justifies one bounded feature and its access/data-retention model |

Milestones 8A–8C are merged; their visual, diagnostics and accessibility gates
remain active. **Milestone 7 is merged** with one filename extension,
a pre-analysis source-label draft, separately versioned measurements and preserved
history. Milestone 10 merged in PR #23 with frozen v4 inputs and a separate
source review workflow. PR #24 adds bounded mixed-case unittest discovery. The
timestamp follow-up now distinguishes nonempty and empty calls in a closed
source route and audits the actual instance, setup and dependencies in both
revisions. The IceCream precision gap remains open at the package initialization
and uncaptured frame-reader boundaries. [Timestamp replay](REAL_EVALUATION_V4.md#icecream-timestamp-successor)

The inline-row follow-up separates a bounded `datetime.timedelta` parameter
cell from a changed production body. Humanize's pinned package initialization
and collection dependencies still retain the test-module fallback.
[Humanize row replay](REAL_EVALUATION_V4.md#humanize-inline-parameter-row-successor)

The Humanize audit found no verifiable setuptools pin in either revision's
packaging or CI metadata. The source shows the re-export, but the
`pkg_resources` import and distribution lookup keep the binding unproved.
[Package initialization audit](HUMANIZE_INITIALIZATION_AUDIT.md)

The two remaining v3 discrepancies are conservative Hypothesis paths in the
validator-addition case. The audit reproduced the locked dependency metadata
and found that Nox does not use it to install test dependencies. A narrower
execution proof would need a verified runner and plugin inventory in addition
to the decorator source. [Current v3 results](REAL_EVALUATION_V3.md) ·
[Workflow and effects audit](HYPOTHESIS_VALIDATOR_AUDIT.md)

### Milestone 7: bounded test-discovery coverage — implemented

The acceptance list below is satisfied within the documented static-discovery
boundary. [TEST_DISCOVERY.md](TEST_DISCOVERY.md) records the policy, labels, exact
result changes, historical preservation and UI evidence; [VALIDATION.md](VALIDATION.md)
records actual checks and the publication recheck.

1. Inspect the existing filename/symbol rules and the frozen v3 discovery audit.
   Specify a small supported policy, starting with literal `test.py` as motivated
   by Ordered Set. Do not run pytest collection, import project configuration,
   install upstream dependencies or execute source.
2. Add failing tests for supported names, excluded utility files, nested/class
   definitions, duplicate names, before/head differences and deleted tests.
   Avoid interpreting every `test_` function in arbitrary production code as a test.
3. Draft source-based affected/unaffected/uncertain labels for newly included
   definitions before examining recommendations. Preserve the original 30-entry
   outside-discovery inventory and all original v3 labels/receipts.
4. Implement the smallest bounded change. Report the discovery policy and distinguish
   zero discovered tests, no recommended tests, and known unsupported definitions.
   Any report-contract extension must be explicit, versioned and exercised by the UI.
5. Preserve every old baseline and add a deliberately reviewed current baseline.
   Keep original versus expanded-denominator metrics separate. Do not call a newly
   discovered test affected solely because it was previously omitted.
6. Run focused regressions, all four evaluations, full checks, pilot verification
   and browser tests. Verify stable IDs, evidence, deleted-symbol behavior and
   determinism. Document what discovery still cannot see.

### Milestone 8: visual character, diagnostics and UI quality

The owner wants a less generic appearance with rounder buttons and more character.
Deliver the visual refresh first, then diagnostics and automated protection. Keep
the warm light/graphite dark foundation while improving surface contrast, typography,
action hierarchy and a recognizable CodeImpact identity. Apply the detailed direction in
[FRONTEND_ROADMAP.md](FRONTEND_ROADMAP.md#visual-direction) and the delivery slices in
[FRONTEND_ROADMAP.md](FRONTEND_ROADMAP.md#ongoing-professional-ui-quality).

- **8A — Visual refresh (merged in PR #13):** introduce consistent rounded controls (10–12 px starting
  target), softer outer panels, stronger headings and clear primary/secondary actions.
  Refine the wordmark and a small dependency-graph motif. Reduce repeated boxed
  sections, use purposeful surface tints, and coordinate Tests, Map, Changes and
  evidence. Improve empty/loading/error states and restrained interaction feedback.
  Verify before/after desktop, tablet and phone screens in both themes. A radius-only
  adjustment does not complete this slice.
- **8B — Diagnostics (merged in PR #14):** group the thousands of raw diagnostics by category/file with
  counts, search and expandable complete entries. Keep raw warnings in exports and preserve exact
  evidence; do not make unknowns disappear to improve presentation.
- **8C — Quality gates (merged in PR #15):** 16 reviewed image baselines and
  48 rendered WCAG A/AA scans, using pinned Linux ARM64/Ubuntu/Chromium/fonts and
  fixed local reports. Only fixture elapsed time is fixed; no content is masked.
  Explicit failure/recovery probes verify both gates. CI integration is included;
  the publication branch’s remote checks are recorded separately in Actions.
- Retain the phone first-result regression and 44-pixel interactive controls.
  Exercise long names, zero discovery, zero recommendations, mixed/deleted source,
  large maps, failure recovery and the built pilot access flow in both themes.
- Complete manual keyboard/zoom review alongside the rendered-accessibility scan.
  Existing token-contrast/focus checks remain useful but are not a full audit or
  certification. Record real screen-reader review only if performed.
- Keep new discovery-scope communication readable when milestone 7 introduces it.
  Explain measured coverage without implying that priority is failure probability.

Acceptance is a working UI and reviewed before/after evidence, not a collection of
screenshots or new design tokens alone. Keep the current production build and all
application/evaluation checks green. Do not add fictitious history, team activity,
completion percentages or unsupported backend actions.

Milestone 8A and the phone-spacing regression merged in PR #13. The
[visual receipt](FRONTEND_MILESTONE8A.md) preserves its design and verification
history. Milestone 8B now implements lossless category/file grouping, complete
literal search, filters, 50-note pages and report-scoped state without changing
the API or analyzer. The [diagnostics receipt](FRONTEND_MILESTONE8B.md) documents
supported formats, fallback behavior, screenshots and checks.
**8C is merged**. Its [verification and update protocol](FRONTEND_MILESTONE8C.md)
keep 8A/8B evidence intact. Milestone 7 retains these gates and is implemented.
**Milestone 9A is implemented**, with independent source-label review still pending.
See [the bounded callback proof and measurement](LFU_CALLBACK_REVIEW.md).
The 9B descriptor slice removes one false positive and preserves all eight
uncertain outcomes. The Slugify slice removes 66 conservative Boundary false positives.
The 9C literal-table, validator/export and titleize parameter-table slices are merged.
[Slugify results](SLUGIFY_FALLBACK_REVIEW.md) · [Parameter-table results](PARAMETER_TABLE_REVIEW.md)

### Later analyzer and evaluation work

For every 9-series milestone, choose one source pattern, add failing regressions,
retain unknown/rebound/side-effect controls, preserve original labels and baseline
files, and record changes in a new measurement. An improvement must not remove
valid affected paths merely to reduce selection size. Heuristic scores are not
probabilities. The literal runtime-import slice closes the last recorded authored
miss. The oyaml audit found no source-supported exclusion for the six dumping
tests. Their test-module fallback remains in the measured results.

Milestone 10 records discovery coverage and uncertainty separately. Its v4
examples were frozen before analysis. The pilot provides source-only packets,
blank review templates, and a validated summary for Humanize small delta and
oyaml contextual error. The original draft author completed the self-review of
all 51 classifications. The owner chose to skip the independent human-review
pilot. The v4 labels remain drafts, and frozen reports retain the review status
recorded when measured. [Review record](V4_REVIEW_PILOT.md)

### Deployment and product decision gates

Live hosting and the developer usability pilot stay deferred until the owner
explicitly resumes them. Current work may prepare checklists and local tests without claiming
those gates are complete. Before a hosted pilot, validate the exact Linux deployment,
TLS and secrets, host memory limits, source/log retention, readiness, worker cleanup,
concurrent requests and service-wide rate limits. Measure latency and memory under
representative pilot load. Existing single-machine sequential timings are not an SLO
or a capacity claim; the workers are resource-isolated processes, not an OS sandbox.

Keep the public fixture demo and owner-controlled pilot access small. Add individual
identity/private GitHub authorization only with a defined permission and revocation
model. Add report storage only with ownership, retention/deletion and source privacy
requirements. Add queues/caching only after measured latency or usage requires them.
No database, queue or new framework is an automatic next step.

### Completion rule for future work

Run focused tests plus `make check`, `make evaluate`, `make evaluate-real`,
`make evaluate-real-v2`, `make evaluate-real-v3`, `make evaluate-real-v4`,
`make evaluate-real-v4-unittest`, `make evaluate-real-v4-variadic`,
`make evaluate-real-v4-parameter-rows`, `make evaluate-real-v4-reexports`, `make evaluate-real-v5`,
`make evaluate-real-v5-equality`, `make evaluate-real-v5-factories`,
`make evaluate-real-v5-first-assertion`, `make evaluate-real-v5-less-than`,
`make evaluate-real-v5-inequality`, `make evaluate-real-v5-dictionary-inequality`,
`make evaluate-real-v5-parameterized-less-than`, `make evaluate-real-v5-string-parameter-less-than`,
`make evaluate-real-v5-raises-less-than`, `make evaluate-real-v5-raises-greater-than`,
`make evaluate-real-v5-keyed-extrema`, `make evaluate-real-v5-keyed-parameters`,
`make evaluate-real-v5-parameter-dictionary-equality`, `make evaluate-real-v5-parameter-replace-equality`,
`make evaluate-real-v5-comparison-helper`, `make evaluate-real-v5-dictionary-comparison-helper`,
`make evaluate-real-v5-namespace-callback`, `make evaluate-real-v5-warning-callback`,
`make evaluate-real-v6-suite`,
`make evaluate-real-v7-suite`,
`make verify-pilot`, and
`cd web && npm run test:e2e` for application changes. Include frontend formatting
for UI work. Verify relevant determinism and unchanged historical receipts, update
actual results, and leave changes unstaged/uncommitted for the owner's publication.

Historical sections below are retained as historical records. Their old “next”
items and time estimates do not override the active sequence above.

## Original build strategy and milestone history

The local starter is the first vertical slice. A credible flagship project comes
from improving its correctness, evaluating it honestly, and making it useful to
someone besides its author. Treat the following time ranges as estimates.

## 1. Own the engine (1–2 focused days)

Run the demo. Read models.py, analyzer.py and the tests in that order. Draw the graph
for `test_create_order → create_order → checkout → discount` by hand, then explain
why reverse traversal is needed. Change the demo yourself and predict the result.
Inspect module fallback, a deleted function and an unrelated test.

Acceptance: explain stable IDs, AST fingerprints, edge direction, union semantics,
BFS cycle handling, risk scoring, false positives and false negatives without AI.
Review all generated files, then make your own first commit and push.

## 2. Harden analysis (2–4 days)

A 25-case authored dependency corpus is implemented locally in the November 10,
2026 corpus milestone. It covers imports/re-exports, fixture injection, conditional
definitions, nested scopes, class dispatch and module rebinding, retaining exact
known discrepancies and all difficult cases in overall metrics. See [CORPUS.md](CORPUS.md)
and VALIDATION.md. These small authored labels are not real-repository accuracy.

The bounded function-local import extension is now implemented locally: direct
local aliases resolve after their import, ambiguous bindings suppress precision,
and fallback imports belong to their function. The existing `local_import` case
moves from FN to TP with its authored labels unchanged; the other 24 case reports
are identical. See CORPUS.md and the separate VALIDATION.md entry for the boundary
and observed checks. At that milestone precision was 23/29 and recall 23/25 on these authored
labels, not production accuracy.

Bounded module-level rebinding removed a misleading call in `module_rebinding`.
At that milestone its FP remained through fallback, with priority 23 instead of 72.
The subsequent aggregate-selection refinement removes that FP and five others
without changing labels or graph evidence. Current authored counts are TP 23,
FP 0, FN 2, TN 32, with two uncertain selections. See CORPUS.md and the separate
validation records. Fixture injection, runtime imports and constructor/factory
flow need further bounded work, preceded by independent label review and fresh
evaluation cases.
Source revision provenance and changed-code inspection are already in
starting commit `546ee8e`: report 2.0 retains per-revision evidence and exact typed
paths, labels mixed paths, and shows bounded before/after code.
Worker-level budgets for adversarial ASTs and performance measurement remain future
work, separate from this corpus milestone.

Acceptance: no recommendation lacks a valid edge-by-edge path. Publish supported
and unsupported case tables. Compare conservative module-only selection against
symbol-level selection instead of assuming finer graphs are always better.

## 3. Real GitHub PR input (2–3 days)

Implemented locally November 8, 2026; present in starting commit `2604fd7` for the
November 10 milestone.
See VALIDATION.md for observed mocked/live results. Complete supported Python trees
are read from exact merge-base/head revisions; truncated listings fail explicitly.
This completes the public, stateless slice below, not private authorization or hosting.

Implement read-only public PR ingestion first. Validate an exact GitHub PR URL;
fetch metadata, pin base/head SHAs, compute/read the correct merge base, retrieve
bounded source blobs from both revisions, and feed the existing engine. Support
fork heads, pagination, deleted files, API rate limits, private/404 responses, timeouts
and branch movement. Never silently accept a truncated tree or patch.

Use mocked HTTP contract tests plus one manual real-PR smoke test. Keep all tokens
server-side. Do not execute a repository or use its installation scripts. Only after
this works add GitHub App authorization for private repos.

Acceptance: a pasted real PR produces the same stable report as equivalent local
snapshots; repeated runs use the pinned SHAs; errors are actionable and visible.

## 4. Durable jobs and deployment (2–4 days)

Add a worker and job state machine only when remote analyses need asynchronous
execution. Postgres can store jobs/reports; Redis can back a queue and cache if that
operational complexity is justified. Cache by repository, pinned revisions, analyzer
version and configuration. Include idempotency, cancellation, retries and quotas.

Deploy with authentication, isolated parsing workers, request/job limits, protected
secrets, structured logs and health checks. Avoid storing source longer than needed.
Connect the UI to job progress and a shareable report. Include a public fixture demo
that needs no credentials. A deployment is separate from a cloud ChatGPT chat.

Acceptance: an interrupted job recovers correctly, unauthorized report access fails,
and a fresh user can complete the workflow on desktop and phone.

## 5. Measure and present (2–3 days)

The local authored corpus supplies a reproducible first step (25 cases, no live
test execution). Real-repository evaluation v1 now adds six pinned source changes
across three public repositories, offline provenance validation and a label review
pack. Its labels are agent drafted; independent review remains outstanding. See
[REAL_EVALUATION.md](REAL_EVALUATION.md): the first run selected 171/201 definitions
with 102 false positives. Class/module selection removed 98 FPs; bounded constructor/factory argument tracking
now removes the remaining four. Current selection: 56/201, TP 45, FP 0, FN 0, TN 123,
with 33 uncertain tests (11 selected). Sources and draft labels are unchanged; archived baselines preserve the
original measurement. These cases informed the fix and are regression data, not
an unseen benchmark. Next: independently review the labels and reserve fresh
changes before further constructor/factory or fixture-flow work.
Evaluate a fixed, documented set of Python changes with independently reviewed
labels and, where practical, mutation tests. Run trusted fixture code only in a separate controlled
evaluation environment—not in the analyzer. Report repository counts, source sizes,
revisions, machine specs and repeat counts. Measure median/p95 runtime, selection
size, recall against known affected/failing tests, and false positives.

Do not use one tiny demo as an accuracy claim. Publish examples where static analysis
misses a dependency. Keep correctness and test reduction separate metrics.

The strongest 60-second demo:

1. Show a real diff changing a pricing function.
2. Show the graph lighting up through callers to an API test.
3. Click the recommended test and show the exact path and source evidence.
4. Delete or rename a function and show that old dependencies are retained.
5. Show an unaffected subsystem and a clearly labeled unresolved case.
6. Finish with measured evaluation results and the passing CI run.

Resume bullet template, only after measurement:

> Built CodeImpact, a Python change-impact analyzer using AST indexing and graph
> traversal; visualized PR blast radius and explained test recommendations across
> [N] evaluated changes, with [measured recall] and [measured p95 latency].

## Should you one-shot it with Codex?

One-shot a bounded vertical slice, then review. Do not one-shot the entire GitHub
integration, deployment and accuracy story as an opaque final product. The scaffold
already supplies the first slice. Use [CODEX_PROMPT.md](CODEX_PROMPT.md) to direct the
next implementation with explicit acceptance tests. Keep your own commits between
phases. The engineering signal is your ability to explain tradeoffs and evidence.

## Original fresh validation v2 — November 12, 2026

Fresh evaluation v2 is implemented against the frozen `bef99db` analyzer: six
previously unused changes across Atomicwrites, Python Slugify and Cachetools.
It adds pre-analysis receipts, a 581-label draft review pack, preserved first
measurements and all three offline evaluation gates in CI. The engine and both
existing datasets are unchanged. See REAL_EVALUATION_V2.md and VALIDATION.md.

Observed draft-label results are TP 65, FP 284, FN 44, TN 166, with 13 selected
of 22 uncertain definitions. The next target identified by that original measurement was bounded
module-level `functools.partial` call binding, motivated by all 44 Slugify misses.
Begin with source-derived regressions and rebinding/unknown-target controls;
preserve the frozen v2 first measurement and explicitly version any new baseline.
General dispatcher-argument filtering and protocol-specific fallback narrowing
need separate bounded milestones. Independent label review remains outstanding;
the fixture-injection/runtime-import authored misses are not fixed by evaluation.

## Completed bounded partial binding — November 12, 2026

Module-level `functools.partial` calls now bind to uniquely resolved plain functions,
including the bounded package re-exports needed by Slugify. Scope/rebinding/order
controls and revision evidence are covered by regression tests. All 44 v2 Slugify
misses are selected; seven additional false positives are openly recorded. The first
v2 baseline remained untouched and a separate `module-partial-v1` baseline gated
that intermediate behavior. See REAL_EVALUATION_V2.md and VALIDATION.md for measured results.

The next work identified by the partial milestone was bounded argument-sensitive reachability for ordinary function and partial
calls. Begin with the seven newly exposed unicode-bypass/early-validation controls,
then legacy dispatch controls; preserve unknown/overridden arguments and before/head
evidence. Do not mix that work with Cachetools protocol fallback changes. Keep the
original and partial baselines, labels and uncertain counts intact. Human review of
the drafted labels remains outstanding. Fixture injection and runtime imports also
remain separate limitations.

## Completed bounded call-argument guards — November 12, 2026

Existing resolved call paths now use bounded immutable argument checks for branch
bypasses and early type-validation exits. Exactly seven newly exposed Slugify false
positives are removed; all 109 v2 affected labels remain selected. At that milestone, v2 was
109 TP, 284 FP, 0 FN, 166 TN, plus 13/22 uncertain selections. Both prior baselines
remain intact and `argument-guards-v1` separately records current behavior. Other
fallback evidence, graph IDs, revision paths and the scoring formula remain intact.

The next analyzer candidate identified then was bounded protocol-aware fallback narrowing for Cachetools,
starting with source-based LFU versus unrelated cache controls (136 recorded false
positives), with the descriptor/classmethod fallback (31) scoped separately. Do not
claim independent accuracy or remove uncertain IDs. Preserve all three recorded v2
measurements and obtain human label review before broader accuracy claims. Slugify's
remaining 117 fallback false positives, fixture injection and runtime imports also
remain open; the current call-path filter does not solve those mechanisms.

## Bounded mapping fallback — merged in PR #10

Body-only mapping edits can exclude known unrelated receivers from aggregate module
fallback. Eleven FIFO/LRU/RR controls leave the LFU recommendation list; all six
affected and eight uncertain LFU definitions remain. Overall v2 is 395/581 selected:
109 TP, 273 FP, 0 FN, 177 TN, plus 13/22 uncertain selections. Authored/v1 reports and
the other five v2 case analyses are unchanged. No protocol call edges or stronger
reason labels are invented; retained scores are unchanged and all fallback paths remain valid.

The new `mapping-fallback-v1` receipt preserves the original, partial and argument
baselines. Human label review is **pending**, with no reviewer or approval invented;
see [MAPPING_FALLBACK_REVIEW.md](MAPPING_FALLBACK_REVIEW.md). Remaining LFU mistakes
(125), descriptor fallback (31) and Slugify fallback (117) stay recorded. The subsequent
fresh evaluation freezes unused changes/labels before analysis.
Human participation remains deferred; neither milestone supplies independent
accuracy or human usability evidence.

## Fresh evaluation and pilot preparation — November 14, 2026

Six unused changes across three repositories were labeled and frozen against the
merged PR #10 engine before measurement. Results: 41 TP, 43 FP, 0 FN, 6 TN;
84/90 discovered definitions selected. Ordered Set also has 30 test-shaped functions
outside discovery; that case has undefined recall, not a perfect score. All labels
remain drafts. The first result and its mistakes are preserved in a separate v3
gate; all 72 historical corpus files and the three previous reports are unchanged.
The dashboard explains zero discovery and the two-case walkthrough is prepared.
The owner deferred the human pilot; no participant feedback was collected.
See REAL_EVALUATION_V3.md and VALIDATION.md. This technical work merged in PR #11,
commit `02598a155bda061b56d03a0fcee161e13df10e89`, with post-merge CI passing.

## Performance, isolation and local deployment — November 14, 2026

Milestone 6 leaves the analyzer and all 106 historical corpus files unchanged.
The API now runs each analysis in a fresh process with wall/CPU/RSS/output bounds,
reaps failed or cancelled workers, and limits admission before buffering source.
The built same-origin pilot server requires a shared access key for submitted code,
keeps the demo public, and exposes readiness and source-free request logs.
Six fixed inputs have ten measured repetitions each; the largest measured case
has median wall time 1.12 seconds and maximum worker peak RSS 85.1 MiB on this Mac.
These figures are local observations, not multi-user capacity or accuracy claims.

Local HTTP and desktop/phone browser checks verify deployment preparation. Linux
hard address-space enforcement has a dedicated Linux CI test; this Mac verifies
the RSS watchdog and CPU/wall limits. The owner explicitly deferred live
hosting and reaffirmed that deferral when authorizing publication on November 15.

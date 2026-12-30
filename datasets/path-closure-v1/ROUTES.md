# Path closure v1 · why 49 picks are still in the queue

[All routes as data](routes.json) · [First review of the same picks](../meridian-v1/FRESH_EXTRAS.md) · [Current budgets](../fixture-runner-v1/BUDGETS.md) · [Study rules](POLICIES.md)

**46 of the 47 draft unaffected picks avoid the edit in both revisions, once a few facts about the
runner and outside code are known. Seven need no such fact. One pick has to stay.** It avoids the
edit only when it runs alone in a new process. In the usual test order it runs the edited line.

This is a source reading of the seven projects behind the 47 extra and two uncertain unchanged
picks on the 24-project panel. It withdraws nothing and changes no label. Labels are drafts and
human review is pending. No upstream code was run.

## The picks in numbers

The middle columns say where the recorded evidence path ends. Slots count unchanged tests only.

| Project | Slots | Resolved call | Production module | Own test module | Extra | Uncertain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 038 | 6 | 0 | 1 | 0 | 1 | 0 |
| 046 | 2, 4–11, 14–18 | 0 | 14 | 0 | 14 | 0 |
| 159 | 3–7 | 4 | 1 | 0 | 5 | 0 |
| 246 | 1, 2, 4, 5 | 0 | 0 | 4 | 4 | 0 |
| 273 | 1–7, 9 | 3 | 0 | 5 | 8 | 0 |
| 276 | 3 | 0 | 1 | 0 | 1 | 0 |
| 352 | 1–10, 12–17 | 0 | 0 | 16 | 14 | 2 |
| **Total** |  | **7** | **17** | **25** | **47** | **2** |

## What each pick still needs

Every pick is in exactly one line of this table. The facts in one line are needed together, and
none of them can be dropped.

| Missing facts | Extra | Uncertain | Picks |
| --- | ---: | ---: | --- |
| none | 7 | 0 | three in 159, all four in 246 |
| codec lookup | 1 | 0 | 159, unknown encoding |
| attribute replacement | 1 | 0 | 159, configuration loader |
| view registration, version process | 3 | 0 | 273, the three path validator tests |
| view registration, version process, request dispatch | 5 | 0 | 273, the five request tests |
| runner settings, declared plugins | 25 | 1 | 11 in 046, 14 and the nested function in 352 |
| runner settings, declared plugins, attribute replacement | 3 | 0 | 046, replaced setup method |
| runner settings, declared plugins, form state, outside base | 1 | 0 | 038 |
| declared plugins, process isolation | 1 | 0 | 276, the second fact cannot be shown from source, so the pick stays |
| runner settings, declared plugins, dynamic modules | 0 | 1 | 352, `test_hashable`, points to the edit, so the pick stays |
| **Total** | **47** | **2** | |

| Fact | What has to be known |
| --- | --- |
| runner settings | The captured settings are supported and equal in everything that selects, collects or wraps the test. |
| declared plugins | The outside runner plugins that the project declares add no route to the edit. |
| codec lookup | No codec and no search function knows the invalid name, so the lookup raises `LookupError`. |
| attribute replacement | The standard patch helper replaces the attribute on that object for the whole call and restores it afterwards. |
| view registration | The outside application gets the package name and the view. It calls no project code while the package is imported. |
| version process | The Git program that the package starts for its version number runs no project code. |
| request dispatch | The test client calls a view only for a request, once, with the path from the address. |
| form state | A form created without data does not contain the two token keys. |
| outside base | The outside base classes never call a method that only the project defines. |
| process isolation | The test runs alone in a new process. |
| dynamic modules | Five generated modules load and three hash comparisons hold before the stage runs. |

## What keeps them today

The first blocker is never the only one. Every pick is in exactly one line, so the lines add up.

| First blocker | Also fails | Extra | Uncertain | Picks |
| --- | --- | ---: | ---: | --- |
| earlier decision | file count, symbol count, evidence | 29 | 2 | 1 in 038, 14 in 046, 16 in 352 |
| change shape: file count and symbol count | evidence | 10 | 0 | 4 in 246, 5 in 273, 1 in 276 |
| change shape: file count | edges | 4 | 0 | 4 in 159 |
| change shape: file count and symbol count | edges | 3 | 0 | 3 in 273 |
| change shape: file count | evidence | 1 | 0 | 1 in 159 |
| **Total** | | **47** | **2** | |

An earlier release kept 29 extra and both uncertain picks because it could not verify the project
file. New evidence does not lift such a decision. The recorded guard has four conditions of its own:

| Condition | Fails for, of 49 |
| --- | ---: |
| File count: two or three Python files per revision | 49 |
| Symbol count: two or four changed symbols | 44, all outside 159 |
| Evidence: resolved calls only | 42 |
| Edges: only permitted kinds of dependency | the other 7 |

Lifting the first blocker alone frees no pick. Verified runner settings are necessary for 29 extra
picks and sufficient for none, because the source part has to be proved as well.

## One example for the largest group

`test_append_suffix` in 352 is in the largest group of every count above. It ends at its own test
module, an earlier decision keeps it, and only the runner settings and the declared plugin are
missing. It also takes the first slot, so it is the first unchanged test that a reviewer opens.

The change edits two methods of `Stage`, adds an import to the test module and extends `test_stage`.
The test has three statements and checks that a file name gets a suffix in front of its ending.

| Route | Lines (base / head) | Result |
| --- | --- | --- |
| The test calls `append_suffix` and the path method of that name | `memori/pathman.py` 50–72 and 160–180 | They call two other text helpers and `os.path`. None of them names a stage. |
| The test module gets `from ast import Break` | `tests/memori_test.py` before 1 / 1 | The name exists and nothing reads it. |
| The body of `test_stage` grows | `tests/memori_test.py` before 97 / 98–108 | It runs only as its own test, in temporary folders. |
| The runner starts with `--pycodestyle` | `pyproject.toml` 38–43 | Not accepted by the recorded contract. This is the only open part. |

The pick is there because it shares a file with the edit. The source closes that path. What remains is
a question about the runner, not about the test.

## Which general checks would settle them

The first four checks split the 46 picks without overlap. The others are needed in addition. The
same seven projects have 16 affected unchanged picks. Each of them reaches the edited place in both
revisions, and none of these checks may settle one of them.

| Check | Extra picks | No outside fact needed | What it must keep |
| --- | --- | ---: | --- |
| **Closed calls.** Nothing that the test, its fixtures or its constructors evaluate names an edited function. Any method with the name of an edited method counts. An object that stores functions counts as a caller of all of them. | 29: 11 in 046, 4 in 246, 14 in 352 | 4 | Callers of the edited method, and requests to a registered view |
| **Early exit.** Known arguments decide the conditions in front of the edit, and a return or raise ends the call. | 13: 4 in 159, 8 in 273, 1 in 038 | 2 | The same function with one valid source, a missing key or both tokens |
| **Stand-in.** Every call to the only function that leads to the edit meets a replacement that is active on that object for the whole call. | 3 in 046 | 0 | Tests that replace only the outside constructor |
| **Inspection only.** A function is looked up or tested for being callable, never called. | 1 in 159 | 1 | Any later call of the same object |
| Inert definitions. An edit that runs at import binds a name that the test never reads, succeeds and leaves the module collectable. | 41, and both uncertain picks | | A missing import name, a star import, a parameter row of the wrong width |
| No runner settings. The complete tree shows that there are no settings for the runner and no conftest file. | 17, all picks in 159, 246 and 273 | | A settings file that was not captured |
| Write before read. The test replaces the shared value before it is used. | the 5 request tests in 273 | | A test that reads what another test left |
| State from other tests. The result depends on a module level object that another test changes. | 1 in 276 | | This pick |

A closure over names alone is not enough. Without the rule for stored functions it would also remove
the affected `test_invalid_path` in 273, whose request reaches the edit through the application.

If the unprotected picks were withdrawn step by step, classified precision on this panel could rise
from 54/101 (53.47%) to these upper bounds. They are arithmetic on draft labels, not results. The four
picks in 246 need no outside fact either, but an earlier study decided to keep them.

| Withdrawn | Picks | Upper bound |
| --- | ---: | ---: |
| no outside fact | 3 | 54/98 (55.10%) |
| plus codec lookup and attribute replacement | 5 | 54/96 (56.25%) |
| plus view registration and version process | 8 | 54/93 (58.06%) |
| plus request dispatch | 13 | 54/88 (61.36%) |

Thirty-four extra picks remain: 33 behind an earlier decision and the one in 276. Even with all 13
missed tests recovered the bound is 67/101 (66.34%).

For diagnosis only, and without effect on any arm, this table counts the avoidance proofs that both
implementations accept when the whole change, only its production files or only its test files apply.

<!-- table projections -->

| Change | Project | Whole change | Production files only | Test files only | Same tests |
| --- | --- | ---: | ---: | ---: | ---: |
| meridian_038 | mosparo/django-integration | 0/1 | 0/1 | 0/1 | yes |
| meridian_046 | DhaniAAA/panen-tweet | 10/14 | 10/14 | not edited | yes |
| meridian_159 | farfarfun/funapi | 4/5 | 4/5 | not edited | yes |
| meridian_246 | marataj/strf_hint | 3/4 | 3/4 | 3/4 | yes |
| meridian_273 | mghorbani2357/Mockend | 0/8 | 0/8 | 0/8 | yes |
| meridian_276 | jessebrennan/cutest | 0/1 | 0/1 | not edited | yes |
| meridian_352 | vanandrew/memori | 0/16 | 0/16 | 0/16 | yes |
| **Total** |  | 17/49 | 17/49 | 3/29 | yes |

<!-- end projections -->

## 159 · one source, valid encoding, readable configuration

| Edit | File | Runs | Base | Head |
| --- | --- | --- | --- | --- |
| Positional arguments of the final configuration call become keyword arguments. The operand edits are on lines 66 to 70. | `src/funapi/generate/core.py` | when called | 65–72 | 65–72 |

All five picks are in `tests/test_smoke.py` and have no earlier protection.

| Slot | Test | Lines | What the source shows | Missing facts |
| ---: | --- | --- | --- | --- |
| 3 | `test_generate_api_rejects_unknown_encoding` | 236–240 | One source is set. Line 51 looks up the name `invalid-encoding`. If the lookup raises, 53 raises. If it returned, 55 to 65 would run. | codec lookup |
| 4 | `test_generate_api_rejects_url_and_path_together` | 228–233 | Both arguments are set, so 41 and 43 are false and 46 raises. A path object is always true. | nothing |
| 5 | `test_generate_api_requires_url_or_path` | 217–225 | Both arguments are None. The three conditions on 41, 43 and 45 are false and line 48 raises. Codec, loader and edit come later. | nothing |
| 6 | `test_generate_api_wraps_config_load_error` | 243–260 | The configuration path is set, so 59 calls the loader. The replacement raises and 61 raises again. The codec lookup on 51 may go either way, because its failure also ends the call. | attribute replacement |
| 7 | `test_import_generate_submodule` | 42–46 | The test imports the package and checks that its function exists and is callable. It never calls the function. | nothing |

* **Both or neither.** Lines 41 to 48 accept exactly one source. Two sources end on 46 and none on
  48. Both raise before the codec, the loader and the edit.
* **Codec.** Line 51 decides alone for the invalid name. In the loader test both outcomes end before
  the edit, so that test needs no codec fact.
* **Loader patch.** Test lines 248 to 252 replace the loader on the outside class that line 59 uses.
  The replacement raises, line 61 raises again, and the call on 255 to 257 is inside the patch block.
* **Must stay.** Two affected tests pass exactly one source, a valid encoding and no configuration
  path. They reach line 65 from test lines 276 and 294 to 299.

## 273 · present key, missing key and carried configuration

| Edit | File | Runs | Base | Head |
| --- | --- | --- | --- | --- |
| The return for an unknown path part gets a third value. | `mockend/__init__.py` | when called | 34 | 34 |
| Pagination sorts the stored keys instead of the request body. | `mockend/__init__.py` | when called | 96 | 96 |
| Pagination returns serialized records instead of a list. | `mockend/__init__.py` | when called | 100 | 100 |
| The test module imports one more standard library name. | `tests/test_mockend.py` | when imported | before 3 | 3 |
| Other test methods are edited, added, moved or removed. | `tests/test_mockend.py` | when imported | 24–43, 62–83, 128–220 | 25–44, 63–121, 165–264 |

All eight picks are in `tests/test_mockend.py` and have no earlier protection. Every one needs
view registration and version process. Importing the package creates the application, registers the
edited view and starts Git for the version number.

| Slot | Test | Lines | What the source shows | Also missing |
| ---: | --- | --- | --- | --- |
| 1 | `test_interactive_mode_path_validation` | 253–264 / 297–308 | The first part is a key, the flag is set and it is the last but one part. Line 32 returns before the second part is looked up. That lookup would miss and reach 34. | nothing |
| 2 | `test_nested_path_validation` | 236–251 / 280–295 | All three parts are keys on their level and no level is interactive. The loop ends and 36 returns. | nothing |
| 3 | `test_simple_path_validation` | 224–234 / 268–278 | The single part is a key of the literal dictionary and no interactive flag is set. The loop ends and 36 returns. | nothing |
| 4 | `test_abortion` | 101–110 / 139–148 | The configured code makes 71 leave the handler before the pagination block. | request dispatch |
| 5 | `test_delay_endpoint` | 45–60 / 46–61 | The replaced entry has no interactive flag, so 86 is false for every path and 95 to 100 cannot run. | request dispatch |
| 6 | `test_dummy_mode` | 112–125 / 150–163 | Dummy mode returns on 74 to 81, before the pagination block. | request dispatch |
| 7 | `test_invalid_method` | 88–99 / 126–137 | Only a read method is configured, so the write request leaves on 68. | request dispatch |
| 9 | `test_simple_endpoint` | 11–22 / 12–23 | The replaced entry has no interactive flag, so 86 is false for every path and 95 to 100 cannot run. | request dispatch |

* **Present or missing key.** `validate_path` returns on line 36 when every path part is known. Only
  an unknown part reaches the edited line 34.
* **Interactive return and loop.** Line 32 leaves for the last but one part. In the interactive test
  the second part is unknown, so the loop would reach 34 in the next round. The early return comes
  first. With one more path part it would not.
* **Carried configuration.** `config` is a module level dictionary that all request tests share.
  Each of the five picks replaces the whole `users` entry before its request, no replacement sets the
  interactive flag, and no test writes another key. Values from earlier tests cannot matter here.
* **Must stay.** `test_invalid_path` asks for an unknown second part and reaches 34. It writes no
  configuration, so it depends on what ran before. It reaches 34 alone and in the default order.
  After an interactive test it would leave on line 32.

## 246 · collecting a test is not running it

| Edit | File | Runs | Base | Head |
| --- | --- | --- | --- | --- |
| The call passes the span as a second argument. | `source/recognizer.py` | when called | 90–92 | 86–88 |
| Skipped parts now add zeros to the mask. | `source/recognizer.py` | when called | before 148 | 144 |
| The parameter rows of another test change. | `tests/test_recognizer.py` | when imported | 181 | 181–182 |

All four picks are in `tests/test_recognizer.py`. The lifecycle study decided to keep them, because it
could not match the edit. The cuts respect that. So the proofs below show what a trace can settle, and
the picks stay in the queue.

| Slot | Test | Lines | What the source shows | Missing facts |
| ---: | --- | --- | --- | --- |
| 1 | `test_check_string_group` | 70–85 | The static classifier compares one character with four constant groups and calls nothing in the project. | nothing |
| 2 | `test_match_patterns` | 18–59 | The method reads constant tables and calls `generate_format_regex` and `get_format_types` of the unchanged table class. | nothing |
| 4 | `test_retrieve_unmatched` | 62–67 | The method scans the mask that the test has set. It is called by the edited method, not the other way round. | nothing |
| 5 | `test_split_format_components` | 88–140 | The method only calls the character classifier. | nothing |

* **Collection.** Importing the test module evaluates the decorators of all tests. The edited rows
  hold string constants, belong to `test_encode_format` and end up in no other test.
* **Sibling rows.** Every row keeps two values for two names in both revisions. This has to be
  checked. A row of another width makes the runner drop the whole module, and then every test in it
  is affected.
* **Settings.** Each complete tree holds five Python files and no file with runner settings. That is
  an authenticated absence.
* **Must stay.** `test_recognize_single_codes` calls the edited method on line 171.

## 046 · replacing the setup or only the browser

| Edit | File | Runs | Base | Head |
| --- | --- | --- | --- | --- |
| Three browser options are added, one is removed and the user agent text changes. | `panen_tweet/core.py` | when called | 59–61, 65, 73–76 | 62–64, 77–80 |
| The version string changes. | `panen_tweet/__init__.py` | when imported | 29 | 29 |
| The packaging version changes. | `setup.py` | never | 13 | 13 |

The picks are in `tests/test_basic.py` and `tests/test_new_features.py` (slots 16 to 18). An
earlier decision protects all 14. Each needs the runner settings and the declared plugin.

| Slot | Test | Lines | What the source shows | Also missing |
| ---: | --- | --- | --- | --- |
| 2 | `test_scrape_with_date_range_no_driver` | 120–135 | The attribute is replaced on the class, so the object from the fixture finds the stand-in. It returns False and 292 (base 288) returns before anything else. | attribute replacement |
| 4 | `test_init_custom_values` | 20–32 | The constructor stores its arguments and calls nothing. | nothing |
| 5 | `test_init_default_values` | 10–18 | The constructor stores its arguments and calls nothing. | nothing |
| 6 | `test_login_with_token` | 78–86 | The method sends a cookie to the supplied stand-in. | nothing |
| 7 | `test_login_without_token` | 69–76 | The missing token ends the method at its first check. | nothing |
| 8 | `test_quit_with_driver` | 39–43 | The method closes the supplied stand-in. | nothing |
| 9 | `test_quit_with_no_driver` | 34–37 | The new object has no driver and no folder, so the method does nothing. | nothing |
| 10 | `test_save_to_csv` | 104–114 | The method writes a table to a file. | nothing |
| 11 | `test_scrape_tweets_returns_list` | 88–102 | The method reads pages from the supplied stand-in. Setup belongs to its caller. | nothing |
| 14 | `test_date_format` | 240–247 | The body uses the standard library only. | nothing |
| 15 | `test_url_encoding` | 231–238 | The body uses the standard library only. | nothing |
| 16 | `test_auto_resume` | 29–69 | The first context on 41 replaces the attribute on this object. It is entered first and left last, and the only call on 49 to 57 is inside the block. | attribute replacement |
| 17 | `test_download_media_success` | 10–27 | The method downloads one address through a replaced outside function. | nothing |
| 18 | `test_scrape_with_media_download` | 71–107 | The first context on 88 replaces the attribute on this object. It is entered first and left last, and the only call on 93 to 101 is inside the block. | attribute replacement |

* **Setup or constructor.** Three picks replace `setup_driver` itself. The four affected tests replace
  only the outside browser constructor and installer, so the edited setup body runs.
* **Time of the replacement.** The decorator in slot 2 replaces the attribute on the class after the
  fixture has built its object and until the test body ends. The constructor on lines 25 to 40 calls
  no setup, so the earlier start does not matter. In slots 16 and 18 the replacement sits on the
  object, is entered first, and the only call is inside the block.
* **Names bound at import.** Three files of the test folder import the class. All of them hold the same
  class object, and the method is looked up at the call. No file stores the method under another name. Such
  a name would keep the original method.
* **Version strings.** `panen_tweet/__init__.py` binds the new version on import. No captured file
  reads it. `setup.py` is never imported.
* **Must stay.** `test_setup_driver_success`, `test_setup_driver_failure`,
  `test_scrape_with_date_range_success` and `test_scrape_with_date_range_lang_query`.

## 352 · an import, a registration and a stage that runs

| Edit | File | Runs | Base | Head |
| --- | --- | --- | --- | --- |
| A stage that runs clears its stored results first. | `memori/stage.py` | when called | before 166 | 168 |
| Comparing stored and current hashes tolerates a missing key. | `memori/stage.py` | when called | 376–377 | 379–383 |
| The test module imports one more standard library name. | `tests/memori_test.py` | when imported | before 1 | 1 |
| The body of the stage test grows. | `tests/memori_test.py` | when that test runs | before 97 | 98–108 |

All 16 picks are in `tests/memori_test.py`, end at that module and are protected by an earlier
decision. Each needs the runner settings and the declared plugin.

| Slot | Test | Lines | What the source shows | Also missing |
| ---: | --- | --- | --- | --- |
| 1 | `test_append_suffix` | 664–667 / 676–679 | Text handling only. The path class forwards to the same function on 160 to 180. | nothing |
| 2 | `test_create_output_path` | 514–535 / 526–547 | The decorator checks an argument name, creates a folder and calls the local function of the test. | nothing |
| 3 | `test_create_symlink_to_folder` | 595–612 / 607–624 | Links are created on disk inside a temporary working folder. | nothing |
| 4 | `test_create_symlink_to_path` | 574–592 / 586–604 | Links are created on disk. | nothing |
| 5 | `test_create_symlinks_to_input_files` | 554–571 / 566–583 | The decorator links two temporary files and calls the local function of the test. | nothing |
| 6 | `test_get_path_and_prefix` | 658–661 / 670–673 | Text handling only. The path class forwards to the same function on 150 to 158. | nothing |
| 7 | `test_get_prefix` | 652–655 / 664–667 | Text handling only. The path class forwards to the same function on 140 to 148. | nothing |
| 8 | `test_get_wrapped_callable` | 505–511 / 517–523 | The helper follows a function attribute. The wrapped function is inspected and never called. | nothing |
| 9 | `test_get_wrapped_callable. test_function_with_decorator` (uncertain) | 506–508 / 518–520 | The body returns its three arguments. The surrounding test unwraps and inspects the function and never calls it. | nothing |
| 10 | `test_hashable` (uncertain) | 275–502 / 287–514 | The first run on 511 (base 499) starts with an empty folder. No stored hash exists, so the stage executes and passes the reset. The generated modules and the comparisons before it have to succeed first. | dynamic modules |
| 12 | `test_redefine_result_key` | 269–272 / 281–284 | The function copies a dictionary and renames one key. | nothing |
| 13 | `test_repath` | 676–679 / 688–691 | Text handling only. The path class forwards to the same function on 204 to 224. | nothing |
| 14 | `test_replace_suffix` | 670–673 / 682–685 | Text handling only. The path class forwards to the same function on 182 to 202. | nothing |
| 15 | `test_use_abspaths` | 538–551 / 550–563 | The decorator rewrites path arguments and calls the local function of the test. | nothing |
| 16 | `test_use_output_path_working_directory` | 633–649 / 645–661 | The decorator changes the working folder and calls the local function of the test. | nothing |
| 17 | `test_working_directory` | 615–630 / 627–642 | The context manager changes the working folder and changes it back. | nothing |

* **Eager import.** The new first line binds a standard library name that the file never reads. It
  has no other effect, but a proof has to show that the name exists. A failed import would stop the
  whole module.
* **Registration.** Collection binds each test function and runs no body. The edited lines of
  `test_stage` belong to that test only.
* **Execution.** A stage runs in three tests: `test_stage`, which was edited itself, `test_pipeline`
  and `test_hashable`. The other picks use path and file helpers.
* **Must stay.** `test_pipeline` runs its first stage in an empty folder on line 215 (base 203).

## 038 · data owned by an outside form

| Edit | File | Runs | Base | Head |
| --- | --- | --- | --- | --- |
| A new condition skips form fields by the class name of their widget. | `mosparo_django/fields.py` | when called | before 174 | 174–175 |
| Another test is added. | `tests/test_MosparoField.py` | when imported | before 110 | 110–152 |

The pick is in `tests/test_MosparoField.py` and is protected by an earlier decision.

| Slot | Test | Lines | What the source shows | Also missing |
| ---: | --- | --- | --- | --- |
| 6 | `test_mosparo_field_verify_data_without_mosparo_tokens` | 51–63 | Without the two token keys 92 raises before 96 enters the edited loop. The form is created without data. Its attribute comes from the outside constructor and hides the literal of the test class. | form state, outside base |

* **Outside data.** The test class declares `data = {"name": "Test"}`, but the outside constructor sets
  its own attribute on each form. Either value lacks the two tokens, so line 92 raises before line 96
  starts the edited loop. The captured source cannot show what the constructor stores.
* **Outside base.** The object with the edited method comes from an outside class. That class would
  have to call `prepare_form_data` by itself to reach the edit.
* **Must stay.** Five affected tests submit both tokens and pass line 96.

## 276 · a registration from an earlier test

| Edit | File | Runs | Base | Head |
| --- | --- | --- | --- | --- |
| The text written before each executed sample test changes. | `src/cutest/__init__.py` | when called | 416 | 416 |

The pick is in `test/test_smoke.py`. It has no earlier protection.

| Slot | Test | Lines | What the source shows | Missing facts |
| ---: | --- | --- | --- | --- |
| 3 | `test_sample_tests` | 28–32 | The loop on 369 runs a suite for every registered call in the list. A new process starts with the empty list from 304, and then nothing runs. | declared plugins, process isolation |

* **Alone.** `sample.test_1.calls` starts as an empty list. The runner receives nothing and runs nothing.
* **Uncaptured list.** The tree holds `requirements.dev.txt` with 24 bytes. Its text was not captured,
  so a declared runner plugin cannot be ruled out.
* **In the usual order.** `test/test_runner.py` runs first in the same process. Its line 12 executes
  the sample suite, which calls `test_1` and stores the call. `test_sample_module` and
  `test_sample_suite` do the same just before this test. The runner then executes the stored suite and
  writes the edited message on line 416, in both revisions.
* **Consequence.** No check may withdraw this pick. A check that looks at one test at a time would,
  unless it records the state that other tests can leave.

## Disagreements with the draft labels

No label was changed. These are findings for the human review.

| Pick | Draft | Second draft | Decision | This reading |
| --- | --- | --- | --- | --- |
| 276 `test_sample_tests` | unaffected | unaffected | none | Right for a test that runs alone, which the label protocol assumes. In the usual order the test runs the edited line. |
| 352 `test_get_wrapped_callable. test_function_with_decorator` | uncertain | unaffected | unaffected | Unaffected. No runner collects a function nested in a test body, and nothing calls it. |
| 352 `test_hashable` | uncertain | affected | uncertain | Affected if the generated modules load. Its stage call on line 511 (base 499) executes the edited method. |

The reading agrees with the other 46 labels.

## How the reading was done

Each pick has routes of twelve kinds in the data file: call, fixture, parametrization, inheritance,
module import, package initialization, collection, definition, shared state, callback, plugin and
configuration. A route has one result per revision with its path and lines.

| Result | Meaning |
| --- | --- |
| `disjoint` | The captured source shows that the route cannot start the edit. |
| `open` | One named fact is missing. |
| `entry` | The route starts the edit. With `"effect": "inert"` the edit only binds something that the test never reads. |

An edit inside a function has a route of all twelve kinds for each pick. An edit that runs only at
import, or only in another test, names the few kinds that can carry it and says why.

The reading assumes a compatible Python with the declared dependencies, a plain test run at the
repository root, the documented behavior of the language, and outside code that enters the project
only through a function, name or path it received.

The sources are the tracked captures of the first review. File hashes were compared with the complete
Git trees of both revisions. A script compared every cited range with the captured text. This
prints one of them:

```sh
.venv/bin/python -I - meridian_159 head src/funapi/generate/core.py 41 48 <<'EOF'
import json, sys
case, side, path, first, last = sys.argv[1:]
capture = json.load(open(f"datasets/meridian-v1/screen/{case}.json"))
files = capture["inputs"][side]["files"] | capture["review_data"][side]
print("\n".join(files[path].splitlines()[int(first) - 1 : int(last)]))
EOF
```

One reader made this review with the draft labels in view. It is no second label set and no
measurement. The seven projects have guided earlier fixes, so a check that settles these picks still
needs a test on other projects.

# Meridian v1 prospective source panel

**24 changes from 24 previously unused public Python projects.** Both
cohorts filled under the [source-only protocol](screen/PROTOCOL.md).
Each pair has an unchanged test reaching an edited operation in both
revisions and a separate unchanged bypass. The [screen ledger](screen/TRACE.md)
explains the 400 candidates, exclusions, two bilateral module conflicts
and limits on detecting related projects.

These are the frozen judgments used **before predictions**. Test IDs
are source-discovered definitions, including nested definitions. No
upstream code, test or dependency ran. Reaching an operation can matter
even if it returns the same value. No label asserts a test failure.

| Cohort | Projects | Head tests | Direct edits | Affected unchanged | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 12 | 134 | 3 | 27 | 100 | 4 |
| Mechanism-enriched | 12 | 124 | 14 | 40 | 59 | 11 |
| Combined | 24 | 258 | 17 | 67 | 159 | 15 |

## What the panel exercises

General admission imposed no specific mechanism. Both groups require
small reviewable changes with positive and negative controls. The sample
therefore cannot measure prevalence across Python repositories.

Enriched admissions comprise four primary receiver cases, three exports,
three forwarding examples, one fixture and one returned callable.
Mechanisms overlap. Across both cohorts three cases involve fixtures,
two involve explicitly invoking a returned callable and one uses a
decorator on the witness path. These source tags do not establish which
rules fire. In particular the panel does not supply a verified nested
pytest driver, nor does it guarantee coverage of every empty-queue
mechanism from development. Search themes are distinct from source tags.

## Inspect source and review differences

Run from the repository root with the CodeImpact environment active.

```sh
python -m scripts.meridian_screen
python -m scripts.meridian_screen --blind meridian_271
python -m scripts.meridian_screen --human-worksheet
python -m scripts.meridian_screen --read meridian_271
python -m scripts.meridian_screen --review meridian_038
```

Use `--blind` for source, operation spans and discovered tests without
judgments. The unsigned human worksheet starts empty. The two reviewers
were agents, working in separate prediction-blind contexts. Human
review remains pending. Read [the first draft](screen/annotations.json),
[additional supporting sites](screen/context.json),
[the second draft](screen/second.json) and
[the seven disagreements](screen/adjudication.json). The reconciliation
is a sensitivity scenario from reviewer A. The primary draft is unchanged.

| Unchanged labels | Affected | Unaffected | Uncertain |
| --- | ---: | ---: | ---: |
| Primary | 67 | 159 | 15 |
| Second agent | 70 | 163 | 8 |
| Reconciled sensitivity | 67 | 163 | 11 |

## Input receipts

Each case number links to both complete supported Python snapshots, raw
commit and tree receipts, source hashes, license text and attribution.
Each project link opens the upstream change. All 24 carry MIT notices.
The panel retains 171 Python files per side, 707,157 base bytes and
723,331 head bytes, plus 40 configuration files and 15 supplemental
inputs per side. Cases 027 and 356 retain text fixtures. No target
archives or executables are required for offline verification.

The operation ranges below are inclusive. The [manifest](screen/blind.json)
pins each file and both ranges. The labels account for companion edits
and other changed operations beyond the nominated witness.

### General

| Case | Project and change | Operation and lines, base → head | Reaching test | Bypass |
| --- | --- | --- | --- | --- |
| [025](screen/meridian_025.json) | [anarkiwi/vesselasid](https://github.com/anarkiwi/vesselasid/commit/7ae0dafe3e38d37315355d63983d0c541e39c6b1) | Bit-packing arithmetic · 86 → 88 | `TestBitOps.test_encodebits` | `TestBitOps.test_lohi` |
| [026](screen/meridian_026.json) | [datakortet/dkjason](https://github.com/datakortet/dkjason/commit/b39fb0641baba3a8ccf74401a677023bbcc5656f) | Nested JSONP encoding · 214 → 214 | `test_jsonp` | `test_jsonname` |
| [027](screen/meridian_027.json) | [bsgip/epyjson](https://github.com/bsgip/epyjson/commit/5a8cf48769c1712e2e01c194ad4b56cd1045bc08) | Load balancing on a pinned network · 868–870 → 893–896 | `test_set_loads` | `test_reorder` |
| [037](screen/meridian_037.json) | [danionella/daio](https://github.com/danionella/daio/commit/bf76be8f9f8715f4119894677e491e490145bf66) | Default video codec selection · 184 → 184 | `test_video` | `test_trivial` |
| [038](screen/meridian_038.json) | [mosparo/django-integration](https://github.com/mosparo/django-integration/commit/df5611a64690826c8db8e85f8163ab36a1572f6d) | Django form field verification · 167–186 → 167–189 | `test_mosparo_field_verify_data` | `test_frontend_config` |
| [046](screen/meridian_046.json) | [DhaniAAA/panen-tweet](https://github.com/DhaniAAA/panen-tweet/commit/d6dd467428adfa39663aa36c3e8ab5bd2c79d819) | Browser option construction before mocked driver creation · 73–76 → 77–80 | `TestTwitterScraper.test_setup_driver_success` | `TestUtilities.test_date_format` |
| [051](screen/meridian_051.json) | [ozan2003/dfa](https://github.com/ozan2003/dfa/commit/0890a480e23760966e2f641c12c711c2db219179) | Mapping minimized states · 88–93 → 91–97 | `TestDFA.test_minimize` | `TestDFA.test_empty_string` |
| [104](screen/meridian_104.json) | [priimak/sprats](https://github.com/priimak/sprats/commit/d1031591d076898de02a87aad67d0aa728948040) | Integer-backed conversion · 97–114 → 97–121 | `test_variable` | `test_app_config` |
| [132](screen/meridian_132.json) | [python-formate/astatine](https://github.com/python-formate/astatine/commit/4957bea3c017ff266c4ec973f14450c667db156a) | Visitor dispatch on an If node · 116–125 → 116–121 | `test_is_type_checking` | `test_get_toplevel_comments` |
| [133](screen/meridian_133.json) | [Lars147/pykitty](https://github.com/Lars147/pykitty/commit/de4d622e03d32a173ac41859fc5e9ad5c4fb1689) | Expense share text conversion · 244–246 → 244–250 | `TestParseExpenses.test_parse_expenses` | `TestKittySplitUserParser.test_parse` |
| [159](screen/meridian_159.json) | [farfarfun/funapi](https://github.com/farfarfun/funapi/commit/49a847bddf3365da4625e068379c79c78e2c42e3) | Passing generator configuration · 65–72 → 65–72 | `test_generate_api_builds_config_and_delegates_without_network` | `test_generate_api_requires_url_or_path` |
| [162](screen/meridian_162.json) | [ahojukka5/Dijkstra](https://github.com/ahojukka5/Dijkstra/commit/632b344a8f2cabdcc0a9d8fc466f63c32e99a5f1) | Inherited shortest-path initialization · 15 → 15 | `test_dijkstra` | `test_abstract_dijkstra_spf` |

### Mechanism-enriched

| Case | Project and change | Operation and lines, base → head | Reaching test | Bypass |
| --- | --- | --- | --- | --- |
| [232](screen/meridian_232.json) | [MeGaNeKoS/logveil](https://github.com/MeGaNeKoS/logveil/commit/279f19b3ca975f0fa16a5c1f980ae965e1f87048) | Decorator handling an argument error · 269–270 → 270–272 | `TestDecorators.test_log_on_error` | `TestDecorators.test_handler` |
| [246](screen/meridian_246.json) | [marataj/strf_hint](https://github.com/marataj/strf_hint/commit/8b87ec9464b74eb5a5ecce85df673cc05bf5dbd2) | Fixture-built recognizer with an unmatched span · 90–92 → 86–88 | `test_recognize_single_codes` | `test_check_string_group` |
| [271](screen/meridian_271.json) | [egormkn/run-in-subdirectory](https://github.com/egormkn/run-in-subdirectory/commit/c2fa7bfcbf82b2c7b4154bdc05ea97389c4b660c) | Fixture-returned command runner with process mocks · 118 → 118 | `test_allows_passing_command_as_the_first_positional_argument` | `test_prints_help` |
| [273](screen/meridian_273.json) | [mghorbani2357/Mockend](https://github.com/mghorbani2357/Mockend/commit/5fe0086c46f7aac09dc7c4209c8fe7b546bdb60d) | Flask route rejecting an unconfigured path · 34 → 34 | `TestEndPoints.test_invalid_path` | `TestPathValidator.test_simple_path_validation` |
| [276](screen/meridian_276.json) | [jessebrennan/cutest](https://github.com/jessebrennan/cutest/commit/004427991fd6fd95849b967e623b7e19f1f03ee4) | Reporting a registered test under verbose execution · 416 → 416 | `SmokeTest.test_sample_module` | `RunnerTest.test_prune` |
| [279](screen/meridian_279.json) | [risqcapital/pyagnostics](https://github.com/risqcapital/pyagnostics/commit/e2e154ebbf73dc468ddd8b7f9e78e28784885775) | Rich rendering of a labeled block · 41 → 41 | `test_labeled_source_block_preserves_whitespace` | `test_read_span_with_context_lines` |
| [300](screen/meridian_300.json) | [pykit3/k3ut](https://github.com/pykit3/k3ut/commit/520578dc04aa8655a234924662e259d8814ed429) | Debug record filter locating the caller · 60 → 60 | `TestDd.test_dd_reports_its_caller` | `TestProcError.test_nothing` |
| [306](screen/meridian_306.json) | [liskin/arbtt-chart](https://github.com/liskin/arbtt-chart/commit/7a03970f6630e59191b417cdf66cfd64d37d0bc3) | First-index type check during table preparation · 86–91 → 86–91 | `test_prepare` | `test_bar` |
| [346](screen/meridian_346.json) | [fpcorso/light-cache](https://github.com/fpcorso/light-cache/commit/c7894aeb206fcbf3aa6530290ec2d30313fc3439) | Constructor handling of the cache directory · 16 → 18–19 | `test_is_cache_directory_needed_with_valid_directory` | `test_is_expired_with_future_expiration` |
| [351](screen/meridian_351.json) | [lifeomic/logging-py](https://github.com/lifeomic/logging-py/commit/1a2ea4f0ec5590ea003a499376a93d68359b409d) | Formatter handling of explicit extra fields · 264 → 264–278 | `LoggerTest.test_extra` | `EventTest.test_event` |
| [352](screen/meridian_352.json) | [vanandrew/memori](https://github.com/vanandrew/memori/commit/f4b4ac1bf86b3f9149a6e79e10533c8dac32e13e) | First run of a pipeline stage · 165–186 → 165–189 | `test_pipeline` | `test_append_suffix` |
| [356](screen/meridian_356.json) | [szikszail/yamltopy](https://github.com/szikszail/yamltopy/commit/8f4e34d1dbf1dfc0967ee16fc52f4dd3ae6a59ac) | Checking the output directory for a pinned JSON input · 39–44 → 39–44 | `test_should_handle_json` | `test_should_fail_if_input_is_not_found` |

## Independence and verification boundaries

All 24 project owners differ within this panel. Two owners appear in
earlier records for *other* repositories. Atlas screened
`python-formate/formate-black` without admitting a change. Prism's
metadata mentions `pykit3/k3proc`. Neither is the repository, operation,
or observed history used here. Additional pykit3 leads in slots 309 and
328 were excluded from this sample to avoid counting one family twice.
Disjoint observed history and source review cannot establish absence of
all shared ancestry.

The offline verifier authenticates the inventory and reconstructs the
selection and review checks. Python 3.12 emits syntax warnings for
invalid escape sequences while parsing upstream text. These remain
unmodified. The source seal is
`4adeae8cea4e64122e70ae389c5300f7357aae9eb0bcb010874834d230375ae2`.

The initial capture screened all 400 slots. An optional serial rerun
of the full mechanical screen against private stores was stopped during
slot 22 to avoid duplicating a long acquisition step. A separate check
matched all 400 original acquisition ledgers, all 234 detailed layouts
and all 24 fresh reconstructions of admitted pairs against the sealed
records. It did not recompute every mechanical exclusion. For a local
private acquisition directory, use the first command to check those
receipts. The second redoes all mechanical screening against existing
bare stores. Both operate offline.

```sh
python -m scripts.meridian_screen --receipts "$PRIVATE_MIRRORS"
python -m scripts.meridian_screen --mirrors "$PRIVATE_MIRRORS"
```

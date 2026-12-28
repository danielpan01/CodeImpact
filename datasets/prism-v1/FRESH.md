# Prism v1 prospective source panel

**28 changes from 28 previously unused public Python projects** qualified
under the [source-only protocol](screen/PROTOCOL.md). Both groups filled
their 14-project quotas. One unchanged caller reaches a specific changed
operation on both sides of each pair. A second unchanged caller bypasses
the change. We did not use predicted recommendations to choose cases.

This is the **input** to the transfer experiment. The table below counts
labels before prediction. It says nothing about successful execution,
test failures or production accuracy. For acquisition, exclusions and
review history see the [selection ledger](screen/TRACE.md).

| Group | Projects | Head tests | Direct edits | Other affected | Unaffected | Uncertain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 14 | 137 | 9 | 67 | 59 | 2 |
| Mechanism-enriched | 14 | 119 | 6 | 49 | 58 | 6 |
| Combined | 28 | 256 | 15 | 116 | 117 | 8 |

These are [reviewer A’s original judgments](screen/annotations.json).
[Reviewer B](screen/second.json) worked from the same authenticated
operations and snapshots without predictions or A’s labels. Both were
Codex agents. The [reconciled sensitivity](screen/adjudication.json)
retains three additional uncertainties, one in 072 and two in 257,
leaving 113 affected unchanged definitions. All reviews are drafts
pending independent human review.

The enriched group spans six primary mechanisms. Five projects use
receivers, three exercise guards, two use package exports, two invoke
returned callables, one launches a generated script and one uses separate
entry points in a shared module. Tags can overlap. In particular, 299 and
320 both call decorated functions through stored receivers. The latter
injects fake clients. The general group includes explicit Markdown plugin
activation. No pair establishes nested pytest plugin activation as a
transfer family. A screen mechanism describes the source path, without
implying that a candidate resolves it.

## Inspect the controls

Each case number links to a complete supported snapshot pair and both
license receipts. Project names link to the exact upstream change. The
table shows the two selected test names and the nominated operation's
base and head line ranges. Full stable IDs, file paths, intermediate
calls, assumptions and remaining uncertainties are available in
[annotations](screen/annotations.json) and [context](screen/context.json).

```sh
make verify-prism-source
.venv/bin/python -m scripts.prism_screen --read prism_299
.venv/bin/python -m scripts.prism_screen --review prism_257
```

To conduct a new blind review, open only the [protocol](screen/PROTOCOL.md),
the blank worksheet and one or more source packs. The remainder of this
page reveals judgments.

```sh
.venv/bin/python -m scripts.prism_screen --human-worksheet
.venv/bin/python -m scripts.prism_screen --blind prism_320
```

### General

| Case | Project | Changed operation, base → head | Reaching test | Bypass |
| --- | --- | --- | --- | --- |
| [008](screen/prism_008.json) | [Delgan/win32-setctime](https://github.com/Delgan/win32-setctime/commit/e6ac90102533e8ed89ad50276261bf2c0e95e837) | Windows file flags after timestamp validation · 58 → 58 | `test_setctime` | `test_timestamp_exceeds_lower_bound` |
| [027](screen/prism_027.json) | [zxibizz/django-raw-sugar](https://github.com/zxibizz/django-raw-sugar/commit/c137a40fb8453894feb98b59dd41a1c070ee82fb) | Returned queryset and deferred parameters · 82 → 82 | `DynamicQueringTest.test_deferred_params_2` | `DynamicQueringTest.test_readme_example_0` |
| [054](screen/prism_054.json) | [marius92mc/github-stargazers](https://github.com/marius92mc/github-stargazers/commit/953016d1a0e6bffa14fc8f621b2009a500eb0051) | Mocked HTTP response status · 51 → 51 | `test_get_all_stargazers_has_all_stargazers` | `test_wrong_argument_raises` |
| [068](screen/prism_068.json) | [sivakov512/python-markdown-full-yaml-metadata](https://github.com/sivakov512/python-markdown-full-yaml-metadata/commit/47901809db5ee1db7750bed96ada369c93a2f0a7) | Registered Markdown preprocessor · 52–53 → 52–53 | `test_plain_metadata` | `test_meta_is_acceccable_before_parsing` |
| [071](screen/prism_071.json) | [harrison-broadbent/libgen-api](https://github.com/harrison-broadbent/libgen-api/commit/afc417fddaad79698362575d94ea1b530cae51a0) | Title and author URL construction · 49–51 → 49–51 | `TestBasicSearching.test_title_search` | `TestBasicSearching.test_raise_error_on_short_search` |
| [072](screen/prism_072.json) | [HeyFireHQ/llm-tool](https://github.com/HeyFireHQ/llm-tool/commit/d5fb83d6cb7d94bc784bee2250c3594abaa255df) | Exported type conversion and decorator validation · 44 → 44 | `TestGetTypeName.test_none` | `TestGlobalToolConfig.test_default` |
| [102](screen/prism_102.json) | [hammer-space/hstk](https://github.com/hammer-space/hstk/commit/a4c348a04633d22773d027ff760bd60ac0c6564b) | Generator-backed command assembly · 187 → 187 | `test_simple_eval` | `test_cli_loads` |
| [124](screen/prism_124.json) | [python273/telegraph](https://github.com/python273/telegraph/commit/728f731d2bed889ffe859f3d07b7edd8825f4af3) | Unsupported HTML tag rejection · 64 → 64 | `TestHTMLConverter.test_html_to_nodes_not_allowed_tag` | `TestHTMLConverter.test_html_to_nodes` |
| [137](screen/prism_137.json) | [alikins/color_bucket_logger](https://github.com/alikins/color_bucket_logger/commit/0eaf3a5bff0d1eeac0cb759982744bb16c51069e) | Log-record color grouping · 196 → 196 | `test_get_name_color` | `test_find_format_attrs` |
| [145](screen/prism_145.json) | [dgzlopes/tcp-latency](https://github.com/dgzlopes/tcp-latency/commit/1b19ed7333ae87a48e03fedd555e669580f44a70) | Direct and repeated connection attempts · 118 → 115 | `test_latencyPoint_return_is_float` | `test_tcpLatency_negative_runs` |
| [157](screen/prism_157.json) | [Spark-Autonomy/clingwrap](https://github.com/Spark-Autonomy/clingwrap/commit/6312442cee698b5c790aba698fe2fafff5da0271) | Loaded launch fixture and local relay closure · 293 → 293–297 | `test_topic_relays` | `test_basic_node` |
| [159](screen/prism_159.json) | [GeorgesAlkhouri/l3wtransformer](https://github.com/GeorgesAlkhouri/l3wtransformer/commit/da4a6023b9bd7d44d334fe62f43f182ecd8ba9b3) | Mapped conversion of an empty string · 144 → 155–156 | `Testl3wtransformerMethods.test_empty` | `Testl3wtransformerMethods.test_word_to_ngrams` |
| [165](screen/prism_165.json) | [theno/utlz](https://github.com/theno/utlz/commit/231226dd18dcd92e991a051cc6f450a921a6fea1) | Lazy property lookup · 493 → 493 | `test_lazy_val` | `test_flat_list` |
| [166](screen/prism_166.json) | [zhangt58/pyrpn](https://github.com/zhangt58/pyrpn/commit/a3a1a4b8dd8962f2932fe6790a89ec56e824dcf3) | Arithmetic dispatch and exception matching · 109 → 113 | `TestRpn.test_rpn_sqrt` | `TestRpn.test_repr` |

### Mechanism-enriched

| Case | Project | Changed operation, base → head | Reaching test | Bypass |
| --- | --- | --- | --- | --- |
| [227](screen/prism_227.json) | [rednafi/fork-purger](https://github.com/rednafi/fork-purger/commit/5831d150a19ed9c74b8b85e9ab2ae2392ec78342) | Exported async call with mocked response · 69 → 70 | `test_delete_forked_repo_error` | `test_get_forked_repos_ok` |
| [238](screen/prism_238.json) | [roadsideseb/python-panopticon](https://github.com/roadsideseb/python-panopticon/commit/234e6341b31c04b400c867eb4d27ba6bc722b237) | Class-level configuration write · 50 → 50 | `test_can_create_prefixed_metric_name` | `test_check_url_for_empty_url` |
| [239](screen/prism_239.json) | [Yelp/named_decorator](https://github.com/Yelp/named_decorator/commit/d0bb2abee94b3ec794f143f0656145312ae62259) | Test module decorator application · 34–38 → 34–41 | `test_decorators_work` | `test_get_function_closure` |
| [242](screen/prism_242.json) | [jon-edward/py-telegram-notifier](https://github.com/jon-edward/py-telegram-notifier/commit/f5e26813d05977eeda8771d96a2306d2e320c3f9) | Context entry and text escaping · 60 → 60 | `NotifierTest.test_should_safely_send_message_to_bot_by_escaping_special_characters` | `ConfigTest.test_should_safely_get_empty_config_when_none_exists` |
| [250](screen/prism_250.json) | [and-semakin/flake8-pytestrail](https://github.com/and-semakin/flake8-pytestrail/commit/2dd9b0e583e2dd7693a91b2452f8a4d7609949d1) | Fixture-produced checker and sample AST · 101–112 → 101–115 | `TestTR003.test_it_checks_file_for_tr003` | `TestTR002.test_it_checks_file_for_tr002` |
| [257](screen/prism_257.json) | [richard-hartmann/binfootprint](https://github.com/richard-hartmann/binfootprint/commit/60ec6981d73c633fe99813149ee4448ca5261529) | Ordered state and partial dispatch · 444–449 → 444–449 | `test_getstate` | `test_version_tag` |
| [270](screen/prism_270.json) | [temmyzeus/text_explore](https://github.com/temmyzeus/text_explore/commit/7641e7cbc0efe705b294af7cf36c0337a6caeeb9) | Loop over a literal word · 150–151 → 153–154 | `test_count_syllables` | `test_count_chars` |
| [277](screen/prism_277.json) | [amhsirak/jsonwiz](https://github.com/amhsirak/jsonwiz/commit/e81db03918397505be67c724a5626f15771cba67) | Typed boolean setter · 89 → 89–96 | `test_set_value_with_data_type` | `test_get_value` |
| [278](screen/prism_278.json) | [alexk307/cache_deco](https://github.com/alexk307/cache_deco/commit/5cc821fd79df955ba66481b7d2358aefed9b1fc2) | Explicit call to a returned cache wrapper · 17 → 28 | `TestRedisCache.test_cache_miss` | `TestRedisClient.test_get` |
| [299](screen/prism_299.json) | [haarcuba/dryable](https://github.com/haarcuba/dryable/commit/4711df90b121032d6551cfc43727ed97ea7936f7) | Fixture receiver and dry-run decorator · 31–32 → 31–32 | `test_decorator` | `test_nonDryRun` |
| [306](screen/prism_306.json) | [monomonedula/nvelope](https://github.com/monomonedula/nvelope/commit/81d5a3622985433fa5aa99ef160984fb233a2b15) | Inherited dictionary conversion · 109–120 → 109–120 | `test_obj_from_json` | `test_datetime_iso_conv` |
| [310](screen/prism_310.json) | [nicfit/Parcyl](https://github.com/nicfit/Parcyl/commit/19a6227e7ec66b3d381f8ff30432480bd0409e50) | Fixture-generated setup launcher · 187–188 → 187–188 | `test_default_setup_noargs` | `test_empty_setup` |
| [318](screen/prism_318.json) | [Rudra-K/feedunify](https://github.com/Rudra-K/feedunify/commit/922816692791887c6955ae8b998168d485b04df7) | Ordered connector predicates · 10–22 → 10–22 | `test_forge_fetches_and_skips_sources` | `test_rss_connector_fetches_and_parses_data` |
| [320](screen/prism_320.json) | [robhowley/lambda-warmer-py](https://github.com/robhowley/lambda-warmer-py/commit/870651c49ea8db9422e17da9e6d48d67f4d2c1f1) | Stored decorated function and fake client · 108–112 → 110–114 | `TestWarmerFanOut.test_warmer_fan_out` | `TestWarmerFanOut.test_if_not_warmer_do_not_bother` |

## Limits

The sample favors small, permissively licensed projects with readable
controls and modest test inventories. Windows, historical Python versions,
package activation and declared framework delivery are case-specific
assumptions. Certain cases reach an attempt before a service response
or file write. That is a weaker claim than establishing completion.
The labels count discovered definitions, including nested IDs in 278
whose independent test execution is uncertain. No additional text fixture
was necessary for the paired controls.

The [sealed inventory](screen/freeze.json) SHA-256 is
`56140692bd851f0560675b9b704a9cba8a3a66f5cdf3661649d32892ce0c4a4c`.
Before redistribution, review upstream license and attribution records
and the public example data included in the tests.

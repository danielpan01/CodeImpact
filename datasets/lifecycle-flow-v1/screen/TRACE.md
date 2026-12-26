# Source-only review · lifecycle-flow-v1

This is a prospective **draft**. Codex performed the review against the
[locked source protocol](PROTOCOL.md), without predictions. Independent
human review is pending. The [frame](frame.json) was fixed before the
first source fetch. The [search ledger](search.json) retains all accepted,
excluded and skipped leads, along with the full mechanical rejection
ledger. The [annotations](annotations.json) retain every discovered head
definition, both source locations when available, direct edits, labels,
rationales, and one changed operation per selected pair with an unchanged
reaching caller and unchanged bypass.

## Review a case without running inference

From the repository root, with CodeImpact's local environment active, run

```sh
python -m scripts.lifecycle_screen
python -m scripts.lifecycle_screen --review life_registry > /tmp/registry-review.json
```

Use the first command for checks and counts. In the second command replace
`life_registry` with any linked case ID below. Read `annotations.operation`
for the two witnesses and inclusive spans, then `annotations.labels` for
the full inventory. Inspect the exact modules in `case.inputs` and any
configuration or supplemental text in `case.review_data`. Under
`case.revisions` each side carries its raw commit and a receipt with
parent and tree identities, full recursive tree entries, source hashes
and license. Review as inert text only. Never evaluate the snippets,
render supplied templates or install upstream dependencies.

## Accountability

| Panel | Projects | Pairs | Leads | Above review cap | Source exclusions | Skipped by stop rule | Included |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 112 | 3,517 | 156 | 22 | 42 | 80 | 12 |
| Enriched | 144 | 4,686 | 211 | 28 | 94 | 73 | 16 |
| Total | 256 | 8,203 | 367 | 50 | 136 | 153 | 28 |

All 256 exact tips were available. Bounded inspection covered 9,257
first-parent revisions and 14,467 distinct fetched commits including
side history. There were zero shared commit IDs with the available
comparison histories. A different named project in package metadata
motivated a separate alias exclusion. Shared ancestry outside the fetch
window, undisclosed mirrors and third-party file origins can remain
undetected. There were 131 stops at 40 pairs, 47 at four leads and 78
at a root. The mechanical rejections comprise 4,898 without a module
edit, 1,011 other edits, 595 multiple-module changes, 509 layout
rejections, 424 missing licenses, 199 discovery-size rejections, 92
parse failures, 80 limit violations, 26 ambiguities and 2 with
insufficient unchanged definitions.

| Panel | Head definitions | Edited | Affected including edits | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 274 | 7 | 60 | 194 | 20 | 0 |
| Enriched | 276 | 11 | 84 | 184 | 8 | 0 |
| Total | 550 | 18 | 144 | 378 | 28 | 0 |

The 56 revision snapshots include 657 supported Python files counting
both sides. These are project samples with a source-visible positive and
negative control. Neither group is a random draw from all Python changes.
Discovery follows the fixed CodeImpact policy, including nested
definitions. Actual runner collection, execution and failures are
unobserved. Labels assume isolated execution with ordinary compatible
dependencies and framework setup unless the rationale records a stronger
restriction. Generated values do not suffice when a draw could return
early. Reaching a changed operation includes argument evaluation before
a request, and does not require a changed output.

## Selected changes

Links on IDs open the full source packs. Links on project names point to
the exact upstream changes. The primary mechanism is assigned with the
quota order in the protocol. Secondary mechanisms can overlap.

### General

| Pin | Case | Project and commit | Primary | Base → head operation |
| ---: | --- | --- | --- | --- |
| 16 | [life_plot](life_plot.json) | [JeroenDelcour/tplot · 8b12564f](https://github.com/JeroenDelcour/tplot/commit/8b12564f1993b6a6c1fa1c304a6e514c200511c1) | collection | `tplot/figure.py` 252–254 → 252–257 |
| 24 | [life_identicon](life_identicon.json) | [azaghal/pydenticon · 57a095aa](https://github.com/azaghal/pydenticon/commit/57a095aafd9b2ec0c6f20961463898bdf023017c) | receiver | `pydenticon/__init__.py` 221 → 221 |
| 27 | [life_number](life_number.json) | [syenchuk/smspdudecoder · 9a2283ec](https://github.com/syenchuk/smspdudecoder/commit/9a2283ec732227a4e2c94d11815ce609844ec55f) | parser | `smspdudecoder/elements.py` 130–131 → 130–131 |
| 28 | [life_commands](life_commands.json) | [micmurawski/poetry-plugin-lambda-build · 0bd3f9b4](https://github.com/micmurawski/poetry-plugin-lambda-build/commit/0bd3f9b47356dc564ad10824dc17a1de47d63ab5) | collection | `poetry_plugin_lambda_build/utils.py` 18–21 → 19–22 |
| 33 | [life_orders](life_orders.json) | [danpaquin/coinbasepro-python · 2711b68d](https://github.com/danpaquin/coinbasepro-python/commit/2711b68d3acf286b1c8295392bd869c8ed5ea923) | fixture | `cbpro/authenticated_client.py` 236–239 → 236–239 |
| 39 | [life_datasets](life_datasets.json) | [SuryaThiru/mlgauge · fcdab7dc](https://github.com/SuryaThiru/mlgauge/commit/fcdab7dcccaeea5c48972754dcbbbe289c51e775) | fixture | `mlgauge/analysis.py` 290 → 290–292 |
| 43 | [life_workers](life_workers.json) | [lambdapioneer/busybee · 3cc37301](https://github.com/lambdapioneer/busybee/commit/3cc373012a230c588c41fd781b2a430f581e68f3) | callback | `busybee/_busybee.py` 65 → 65 |
| 50 | [life_hashing](life_hashing.json) | [rayanht/paprika · 643b91df](https://github.com/rayanht/paprika/commit/643b91df39d6d766d049378a197f68f3fc81912e) | collection | `paprika/oo.py` 86 → 86–87 |
| 51 | [life_epoch](life_epoch.json) | [OctaveLauby/olutils · 6579a6b3](https://github.com/OctaveLauby/olutils/commit/6579a6b3817040dc014a5ad33b8d0cece260bd13) | ordinary | `olutils/conversion/temporality.py` 16 → 16 |
| 52 | [life_collector](life_collector.json) | [ByteInternet/elasticmetrics · 31a9bf3f](https://github.com/ByteInternet/elasticmetrics/commit/31a9bf3ff4fc05ad7e2249eecab7d49f7cc32670) | setup | `elasticmetrics/http.py` 100 → 100 |
| 61 | [life_feed](life_feed.json) | [lukasschwab/arxiv.py · d8fe7165](https://github.com/lukasschwab/arxiv.py/commit/d8fe7165a4007746dc4759a3c4bb0e99acce61b0) | setup | `arxiv/__init__.py` 692 → 692 |
| 64 | [life_hub](life_hub.json) | [anka-afk/astrbot_sowing_discord · 4d46c0d2](https://github.com/anka-afk/astrbot_sowing_discord/commit/4d46c0d2ad99dc7949fc7558dceee91d8626a78b) | fixture | `main.py` 308 → 308 |

### Enriched

| Pin | Case | Project and commit | Primary | Base → head operation |
| ---: | --- | --- | --- | --- |
| 114 | [life_queryset](life_queryset.json) | [Undertone0809/cushy-storage · 246f8479](https://github.com/Undertone0809/cushy-storage/commit/246f8479cf3841a9b3bf7674461826b307c19cda) | inherited | `cushy_storage/orm.py` 90–94 → 90–97 |
| 120 | [life_cascade](life_cascade.json) | [enricostara/eventure · 398586ed](https://github.com/enricostara/eventure/commit/398586ed15a6862b6e74701ab3f7c72faa5da038) | collection | `src/eventure/event_query.py` 152–165 → 152–161 |
| 123 | [life_walrus](life_walrus.json) | [MarcoGorelli/auto-walrus · a32e1444](https://github.com/MarcoGorelli/auto-walrus/commit/a32e14443fe820843437e667dc38e1e82b9f17d6) | fixture | `auto_walrus.py` 274 → 274 |
| 132 | [life_connector](life_connector.json) | [night-crawler/async-fetcher · 0a00cfd1](https://github.com/night-crawler/async-fetcher/commit/0a00cfd1953bf7665c97d2d500f991f6f882ca65) | inherited | `async_fetcher/utils.py` 34 → 34 |
| 134 | [life_fields](life_fields.json) | [shosca/django-rest-dataclasses · 9e9b23b7](https://github.com/shosca/django-rest-dataclasses/commit/9e9b23b7012dddd78e5a12c635a9ebe493d6da32) | inherited | `rest_dataclasses/serializers.py` 146 → 146 |
| 136 | [life_tables](life_tables.json) | [almarklein/itemdb · 7e5c3989](https://github.com/almarklein/itemdb/commit/7e5c3989ccf8f63081449ed3d37f103045c95971) | exception | `itemdb.py` 279–280 → 279–280 |
| 151 | [life_timers](life_timers.json) | [paquiteau/hydra-callbacks · 80be8200](https://github.com/paquiteau/hydra-callbacks/commit/80be8200f11ea5d4d46a69e923255ac1bcd984fe) | collection | `src/hydra_callbacks/logger.py` 73–76 → 73–76 |
| 152 | [life_device](life_device.json) | [SeraphicCorp/py-switchbot-api · 6304b6ab](https://github.com/SeraphicCorp/py-switchbot-api/commit/6304b6abe65d87a50ad5c76e8da92163a03facde) | fixture | `switchbot_api/__init__.py` 244 → 243 |
| 158 | [life_representation](life_representation.json) | [chrisbouchard/easyrepr · 7257124d](https://github.com/chrisbouchard/easyrepr/commit/7257124d71d6f23f685bb657310512b925574783) | descriptor | `easyrepr/descriptor.py` 85 → 85 |
| 187 | [life_registry](life_registry.json) | [orsinium-labs/astypes · 7de28f7e](https://github.com/orsinium-labs/astypes/commit/7de28f7eb79ecd8d1f9f1d9b9a133ae04bd684c4) | stored | `astypes/_handlers.py` 73 → 74 |
| 191 | [life_toml](life_toml.json) | [kieran-ryan/pyprojectsort · 5a32b3fa](https://github.com/kieran-ryan/pyprojectsort/commit/5a32b3fa36aea43c8be156f8738f9557c1987754) | parser | `pyprojectsort/main.py` 168 → 168 |
| 203 | [life_tokens](life_tokens.json) | [Poio-NLP/pressagio · e4f4b507](https://github.com/Poio-NLP/pressagio/commit/e4f4b507aed6b3da34ac2de96176ca65658d49dd) | setup | `pressagio/tokenizer.py` 191 → 191 |
| 209 | [life_graphs](life_graphs.json) | [pckroon/hypothesis-networkx · 4e1ea0fd](https://github.com/pckroon/hypothesis-networkx/commit/4e1ea0fd76e81997d6101140a3450e7f78179fcc) | collection | `hypothesis_networkx/strategy.py` 130–133 → 130–135 |
| 213 | [life_results](life_results.json) | [devolo/adaptavist · a242f199](https://github.com/devolo/adaptavist/commit/a242f1995786834610179a57d9af9007f609f6d8) | parser | `adaptavist/adaptavist.py` 774–780 → 774–778 |
| 222 | [life_weights](life_weights.json) | [Hackathonners/vania · 5778005f](https://github.com/Hackathonners/vania/commit/5778005fe1ccdcacf72d786d058aa500abe917b2) | setup | `vania/fair_distributor.py` 44–45 → 44–45 |
| 223 | [life_sort](life_sort.json) | [tdegeus/conda_envfile · fd505737](https://github.com/tdegeus/conda_envfile/commit/fd5057370bc4034f3d97060b215bc9b515ad8df2) | fixture | `conda_envfile/__init__.py` 820 → 820 |

### Mechanism coverage

| Reaching or bypass path | General | Enriched |
| --- | ---: | ---: |
| stored | 0 | 1 |
| closure | 0 | 0 |
| setup | 2 | 2 |
| fixture | 3 | 3 |
| inherited | 1 | 4 |
| factory | 0 | 1 |
| callback | 1 | 2 |
| descriptor | 0 | 1 |
| async | 1 | 1 |
| collection | 6 | 12 |
| parser | 3 | 6 |
| exception | 1 | 8 |
| receiver | 8 | 9 |
| argument | 7 | 12 |
| ordinary | 1 | 0 |
| companion | 4 | 7 |

The stored-method witness in `life_registry` crosses a bound method alias,
a re-export and registered handlers. Its bypass calls a separate API
on the type object. No returned fixture closure qualified. Treat closure
transfer as untested. The descriptor example concerns representation
binding, without an annotated bytes reader. The callback examples do
not establish transfer of nested pytest scheduling.

### Review dependencies and uncertain judgments

The pinned JSON responses for `life_device` and `life_results`, text for
`life_tokens` and two recipe files for `life_sort` are byte-limited, hashed
against the corresponding Git blobs and available in both revisions.
Configuration contents, where present, are similarly isolated. The
`life_tokens` fixture credits Peter Panter and gives its Wikisource origin.
See the separate attribution in the annotations. Source review does not
independently clear third-party rights.

The 28 uncertain definitions concern unpinned build delivery
(`life_commands`, 2), sandbox setup (`life_orders`, 18), async test
activation (`life_connector`, 4), incomplete inference
(`life_registry`, 1) and generated input bounds (`life_graphs`, 3).
They remain in the review population. No judgment derives from an engine
recommendation.

## Search reproducibility

The ordered frame is authoritative. The GitHub metadata searches used
the three size, star and creation windows from the protocol with
`language:Python fork:false archived:false sort:stars`. Search themes
below are in query order per focus. The queries only concerned metadata
and directory entries, never analyzer outcomes. GitHub search can change
over time, and the earlier local metadata catalogs are outside the pack.

**General**

`topic:python-package`, `topic:python-library`, `topic:python-module`, `topic:python-utilities`, `topic:python-cli`, `topic:python3`, `topic:library`, `topic:python-lib`, `topic:cli`, `topic:python-tool`, `topic:python-programming`, `topic:utilities`, `topic:helpers`, `topic:python-tools`, `topic:toolkit`, `topic:package`, `topic:data-science`, `topic:tools`, `topic:math`, `topic:simple`, `topic:automation`, `topic:api-client`, `topic:machine-learning`, `topic:testing-tools`, `topic:django`, `topic:utils`, `topic:python-client`, `topic:flask`, `topic:python-wrapper`, `python library`, `python package`, `python client`, `utility library`, `utilities for python`, `simple library`, `command line`.

**Fixtures**

`topic:pytest-plugin`, `topic:pytest`, `topic:unittest`, `topic:testing`, `topic:unit-testing`, `topic:mock`, `topic:pytest-fixture`, `topic:fixture`, `topic:django-testing`, `topic:pytest-plugins`, `topic:test-automation`, `topic:unit-tests`, `topic:mock-server`, `topic:testing-library`, `pytest fixture`, `mock pytest`, `test framework`, `pytest helper`, `test plugin`, `testing library`, `testing utilities`.

**Receivers**

`topic:decorator`, `topic:decorator-pattern`, `topic:factory`, `topic:factory-pattern`, `topic:builder`, `topic:builder-pattern`, `topic:dataclasses`, `topic:validation`, `topic:serialization`, `topic:deserialization`, `topic:serializer`, `topic:query-builder`, `topic:orm`, `topic:data-structures`, `topic:model`, `topic:classes`, `topic:dependency-injection`, `object model`, `python classes`, `class based`, `object mapper`, `class decorators`, `factory pattern`.

**Arguments**

`topic:parser`, `topic:parsing`, `topic:argument-parser`, `topic:cli-parser`, `topic:configuration`, `topic:formatting`, `topic:formatter`, `topic:cli-library`, `topic:validator`, `topic:file-format`, `topic:converter`, `topic:encoding`, `topic:decoding`, `topic:encoder`, `topic:decoder`, `topic:config`, `topic:schema`, `topic:command-line-parser`, `argument parser`, `config parser`, `file parser`, `parser library`, `string library`.

**Events**

`topic:async`, `topic:async-await`, `topic:asyncio`, `topic:asynchronous`, `topic:aiohttp`, `topic:aio`, `topic:asyncio-python`, `topic:callback`, `topic:event-emitter`, `topic:events`, `topic:event-driven`, `topic:dispatch`, `topic:state-machine`, `topic:plugin`, `topic:middleware`, `topic:hooks`, `topic:signal`, `topic:signals`, `event handler`, `async client`, `async manager`, `async utility`, `asynchronous library`, `callback function`, `async http`.

### Independent mirror replay

An optional source-only check accepts a directory containing private,
fresh bare Git stores named `p001.git` through `p256.git` by frame
position, fetched to depth 41 at the exact listed tip. Acquisition used
HTTPS only, disabled hooks, global and system Git config, redirects,
submodule recursion, tags and automatic maintenance, enabled Git object
checks and used empty templates. No worktrees, submodules or archives
are needed. Use only trusted locally initialized bare stores. Ordinary
offline replay uses the checked-in receipts without network access.

```sh
python -m scripts.lifecycle_screen --mirrors /path/to/bare-stores
```

The mirror check replays the mechanical pair stream and compares selected
source captures. It cannot adjudicate the source reviewer's interpretation
of calls or exclusions.

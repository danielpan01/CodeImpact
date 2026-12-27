# Atlas prospective panel · source review

Codex performed a separate source-only review. No analyzer predictions
were available to this reviewer. All judgments are **draft** and await
independent human review. They describe source reach under the stated
environment assumptions. No target was checked out, executed, built,
installed or imported. A reaching test may still pass, and an unaffected
label is no guarantee that a test can safely be skipped.

## Frozen search

The [protocol](PROTOCOL.md) and [frame](frame.json) were fixed before
fetching. The hashes in [the verifier](../../../scripts/atlas_screen.py)
bind both files. All 260 pinned GitHub tips were acquired on the first
attempt in depth-41 HTTPS bare stores using object checks, no hooks,
no tags, no submodules and no redirects. There were no acquisition
interruptions. The [ledger](search.json) records every consecutive pair,
mechanical disposition, source decision and skipped lead. The first
parent histories include 8,721 distinct commits, including the bounded
tail after the four-lead stop. Including side ancestry gives 12,968
distinct revisions. 124 histories stopped at root, 101 at the pair
limit and 35 at the lead limit.

| Cohort | Repositories | Pairs | Mechanical exclusions | Review cap | Source exclusions | Skipped | Eligible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 100 | 2,984 | 2,845 | 49 | 71 | 8 | 11 |
| Enriched | 160 | 4,866 | 4,685 | 56 | 61 | 52 | 12 |
| Total | 260 | 7,850 | 7,530 | 105 | 132 | 60 | 23 |

The mechanical exclusions comprise 4,669 without a module edit, 929
other edit shapes, 623 without the required license, 552 with multiple
module changes, 542 layout changes, 125 over the mechanical review cap,
40 parse failures, 32 over resource limits, 11 with too few unchanged
tests and seven ambiguous cases. Of the 320 leads, the stricter manual
review limit excludes 105. Decisions on 155 other leads yielded 23
eligible projects. The other 60 leads belong to already represented
projects or follow quota completion. A newly inserted or deleted
standalone operation without an edited counterpart on the other side
cannot supply the required bilateral control.

**One general slot remained unfilled.** Two provisional general leads
failed license inspection before the source lock. In hypothesis-csv,
the Apache root license conflicts with the MIT package and documentation
notices. In RPGenie, Python headers identify GPL while the root license
identifies MIT. The search continued in the original order to exhaustion
of the general frame. The enriched quota was reached at frame entry 225.
The two quotas are independent. No substitutions followed measurement.

## Contamination and provenance

No shared observed revision with an earlier screen or other Atlas pin
was found. Additional source checks found no matches for the 92 selected
commit and tree IDs or owner/name pairs in 566 historical dataset JSONs,
and no duplicated ordered pair of operation ASTs among the 23 new
changes or against 73 earlier source-screened operations. Package URLs
were also checked, including wimglenn/pytest-freezer, xlevus/diana,
alingse/thrift-fmt and the flask-mandrill reference in flask-sendgrid.
These checks cannot rule out undisclosed forks, unobserved history or
rewritten copies.

Each capture contains repository and change links, full first-parent
commit and Git tree identities, file hashes, complete supported snapshots,
license notices and configuration. Across base and head, respectively,
there are 213 and 214 Python files totaling 670,212 and 677,149 UTF-8
bytes, with 35 configuration texts per side. Twelve additional texts
per side (9,754 bytes) pin the admin templates, wrapper settings,
Copier configuration and profiler stubs. Every supplemental path and
blob is checked against the corresponding Git tree. License counts are
19 MIT, two Apache-2.0 and two BSD-3-Clause. Retain upstream notices
and the case-level contributor attributions in the [annotations](annotations.json).

## Source judgments

| Cohort | Definitions | Direct edits | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 99 | 7 | 43 | 54 | 2 | 0 |
| Enriched | 99 | 6 | 44 | 52 | 3 | 0 |
| Total | 198 | 13 | 87 | 106 | 5 | 0 |

Direct edits are included in affected totals. The unchanged populations
contain 36 general and 38 enriched affected definitions. Every head
definition has a rationale and all available source spans. Each operation
has both changed ranges, an unchanged reaching test and a distinct
unchanged bypass. No inference about actual scheduling, service
availability, timing, eventual assertions or runtime failures was needed.

The enriched primary categories are plugin (3), registration (3),
framework (3), argument (2), proxy (1) and generator (0). Generator
consumption has no isolated primary example in that arm. It is secondary
in the Copie example, where a filter generator selects a configuration
file before dispatch. The general join example consumes a source iterator.
There is no basis for claiming generic generator transfer from these
few examples. The enriched limits case varies the same validator's
arguments on the bypass path. A separate validator reaches the changed
operand. Only the keys, padding and other same-dispatch controls can
speak to narrowing a branch within the edited flow.

The three plugin cases assume activation of the captured pytest11 entry
in an otherwise compatible environment, including nested runs by
pytester where explicitly requested. This is a source review assumption,
not evidence that an analyzer has established delivery. The uncertain
definitions concern TLS server prerequisites (two) and reconstructing
registered class identities across copying, serialization and parallel
dispatch (three).

## Review index

The first 11 rows are general. The next 12 are enriched. Open a linked
capture to inspect source and click the head revision for the upstream
change. The operation column gives line spans in base and head order.

| Source pack | Repository | Base → head | Primary | Operation | Affected | Unaffected | Uncertain |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [atlas_processor](atlas_processor.json) | [miguelteixeiraa/crinkle](https://github.com/miguelteixeiraa/crinkle) | 715e09146 → [57ddb99ac](https://github.com/miguelteixeiraa/crinkle/commit/57ddb99ac744279d03b68e9cabe765cdb8c718ef) | registration | 48–61 → 48–62 | 5 | 9 | 0 |
| [atlas_document](atlas_document.json) | [Kozea/Flask-WeasyPrint](https://github.com/Kozea/Flask-WeasyPrint) | 1c20447b9 → [9b618917a](https://github.com/Kozea/Flask-WeasyPrint/commit/9b618917ab92bb361c0bbf67b97b517634a1fe35) | registration | 134 → 133 | 1 | 5 | 0 |
| [atlas_join](atlas_join.json) | [Tadaboody/good_smell](https://github.com/Tadaboody/good_smell) | acb0c6691 → [40c20c4be](https://github.com/Tadaboody/good_smell/commit/40c20c4be3c750503e7b84340935d91a8b574695) | generator | 62–69 → 62–70 | 2 | 3 | 0 |
| [atlas_variance](atlas_variance.json) | [jacobgil/confidenceinterval](https://github.com/jacobgil/confidenceinterval) | 484fff791 → [9c747bd19](https://github.com/jacobgil/confidenceinterval/commit/9c747bd199a3e2647449940871b6e02a843ce1ae) | argument | 426 → 427 | 6 | 8 | 0 |
| [atlas_matrix](atlas_matrix.json) | [GeoStat-Framework/pentapy](https://github.com/GeoStat-Framework/pentapy) | be49a7ce1 → [ff7d30d63](https://github.com/GeoStat-Framework/pentapy/commit/ff7d30d63dedbd245ef6f89199d7d96131efb813) | setup | 78 → 78 | 3 | 1 | 0 |
| [atlas_adapter](atlas_adapter.json) | [simon-weber/gpsoauth](https://github.com/simon-weber/gpsoauth) | ba19f4434 → [5439bbf79](https://github.com/simon-weber/gpsoauth/commit/5439bbf792a1b51ea319d520c2baa97af00cf5a0) | framework | 85 → 85 | 3 | 4 | 2 |
| [atlas_extract](atlas_extract.json) | [kichik/email-scraper](https://github.com/kichik/email-scraper) | 80bd4cd09 → [7ff4cf541](https://github.com/kichik/email-scraper/commit/7ff4cf541379d2c84a661dae386f04c64024bede) | parser | 33 → 37 | 7 | 3 | 0 |
| [atlas_send](atlas_send.json) | [frankV/flask-sendgrid](https://github.com/frankV/flask-sendgrid) | 7486c3168 → [0605a8243](https://github.com/frankV/flask-sendgrid/commit/0605a824339ee6b9fae0e68c7777245f528d0ba5) | framework | 70 → 70 | 5 | 6 | 0 |
| [atlas_preprocess](atlas_preprocess.json) | [CakeCrusher/mimicbot](https://github.com/CakeCrusher/mimicbot) | 5de452ce4 → [231f42343](https://github.com/CakeCrusher/mimicbot/commit/231f423439a6ca0b34e5d265df7b1656717ee9be) | framework | 58 → 58 | 2 | 5 | 0 |
| [atlas_admin](atlas_admin.json) | [inueni/django-subadmin](https://github.com/inueni/django-subadmin) | 21ca199e2 → [babab9a33](https://github.com/inueni/django-subadmin/commit/babab9a33f160ac632b4344e6c064bb14f8c1ec6) | registration | 380 → 380 | 6 | 7 | 0 |
| [atlas_learn](atlas_learn.json) | [jacobkrantz/Simple-HOHMM](https://github.com/jacobkrantz/Simple-HOHMM) | 49cd0000a → [f1f6401fb](https://github.com/jacobkrantz/Simple-HOHMM/commit/f1f6401fbba01fcfd9f8b082f6c484122205e9e5) | framework | 95 → 95–96 | 3 | 3 | 0 |
| [atlas_inject](atlas_inject.json) | [xlevus/python-diana](https://github.com/xlevus/python-diana) | 00544962b → [d57f1baa4](https://github.com/xlevus/python-diana/commit/d57f1baa499570ea18ca03a0c374aa85bd07f917) | proxy | 141–144 → 141–145 | 6 | 2 | 0 |
| [atlas_format](atlas_format.json) | [lleites/topyn](https://github.com/lleites/topyn) | 867deaeaa → [976126f26](https://github.com/lleites/topyn/commit/976126f26c6ea2651d479572749a9384925c08a4) | framework | 13 → 13 | 6 | 1 | 0 |
| [atlas_freezer](atlas_freezer.json) | [pytest-dev/pytest-freezer](https://github.com/pytest-dev/pytest-freezer) | 58eff01b7 → [94f6e8dde](https://github.com/pytest-dev/pytest-freezer/commit/94f6e8dde60cd392b9d39650306a4ce1370ff919) | plugin | 18 → 15 | 4 | 1 | 0 |
| [atlas_forbidden](atlas_forbidden.json) | [valentinogagliardi/django-monitus](https://github.com/valentinogagliardi/django-monitus) | f2278150b → [5b8a68be3](https://github.com/valentinogagliardi/django-monitus/commit/5b8a68be38addb9a5b7c6279883215be15bcdaf4) | registration | 13–21 → 13–28 | 2 | 4 | 0 |
| [atlas_loaders](atlas_loaders.json) | [wojole/pytest-testconfig](https://github.com/wojole/pytest-testconfig) | 8828ffdc6 → [3523a3168](https://github.com/wojole/pytest-testconfig/commit/3523a31683de1cd7d0521cc7df5b7c1099ab7a05) | plugin | 79 → 79–81 | 3 | 4 | 0 |
| [atlas_wrapped](atlas_wrapped.json) | [paulroujansky/pydeco](https://github.com/paulroujansky/pydeco) | 586551fce → [9bb31e8cf](https://github.com/paulroujansky/pydeco/commit/9bb31e8cf801f6316fd0c5c554000ae26256019a) | registration | 59 → 61–64 | 1 | 5 | 3 |
| [atlas_padding](atlas_padding.json) | [thrift-labs/thrift-fmt](https://github.com/thrift-labs/thrift-fmt) | 07dd97e78 → [52510db30](https://github.com/thrift-labs/thrift-fmt/commit/52510db304335f1af932b31b65ebb70d338da43d) | argument | 405 → 404 | 4 | 8 | 0 |
| [atlas_endpoint](atlas_endpoint.json) | [DreamLab/AsyncOpenStackClient](https://github.com/DreamLab/AsyncOpenStackClient) | 8ebfaac88 → [fa51b66dc](https://github.com/DreamLab/AsyncOpenStackClient/commit/fa51b66dc20aac3f7b84ecc881769c9a03b57dd1) | framework | 31 → 31 | 4 | 9 | 0 |
| [atlas_template](atlas_template.json) | [12rambau/pytest-copie](https://github.com/12rambau/pytest-copie) | b0903f4a9 → [9e3732a1b](https://github.com/12rambau/pytest-copie/commit/9e3732a1bd436a5bff63624044e1a64a4bab1cf8) | plugin | 83–89 → 83–90 | 9 | 4 | 0 |
| [atlas_keys](atlas_keys.json) | [rafa-acioly/animal_case](https://github.com/rafa-acioly/animal_case) | f140c403b → [37415d482](https://github.com/rafa-acioly/animal_case/commit/37415d4828964eae76df0744947512b0a9b037ac) | framework | 44 → 44 | 1 | 4 | 0 |
| [atlas_limits](atlas_limits.json) | [dolong2110/long-banking-system](https://github.com/dolong2110/long-banking-system) | e792e53a5 → [d10314e6d](https://github.com/dolong2110/long-banking-system/commit/d10314e6d409c9010894249c8f610f8cf6369ccb) | argument | 152–154 → 152–154 | 1 | 1 | 0 |
| [atlas_profiler](atlas_profiler.json) | [duboviy/pybenchmark](https://github.com/duboviy/pybenchmark) | 01f3ae6ba → [2a0178709](https://github.com/duboviy/pybenchmark/commit/2a01787094e3f2ee93e42853971cfdcee51060a6) | registration | 118–119 → 118 | 3 | 9 | 0 |

## Offline review commands

From the repository root, validate the complete panel or print a pack
containing a single pair of snapshots, both control IDs, all labels and
the trace. Neither command computes recommendations.

```sh
.venv/bin/python -m scripts.atlas_screen
.venv/bin/python -m scripts.atlas_screen --review atlas_inject
```

With separate local depth-41 bare stores named `p001.git` through
`p260.git` in frame order, add `--mirrors DIRECTORY` to check the raw
mechanical ledger, side history and selected captures. The mirrors
are optional, contain untrusted upstream objects and are excluded from
the repository. Routine checks use the sealed files alone.

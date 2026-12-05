# Fresh cached-descriptor evaluation v9

The descriptor-fixture correction at `ff754f5` produced the same four stable reports as `f81d5ae`. Both selected 26 of 65 Python test definitions. One was draft-affected, 16 were draft-unaffected and nine were uncertain. The only labeled positive directly edited its test body. This sample gives no estimate of recall for unchanged tests that read a changed getter during fixture setup. [First measurement, exact IDs and typed paths](../datasets/real-v9/first-result.json)

## Cases and measurement

Each repository contributes one change. The table shows counts against the frozen head labels. U lists selected and unselected uncertain definitions. Precision and recall exclude U. A dash denotes a zero denominator. Each analyzer row applies independently to both pins.

| Repository and edit | Method | Selected / discovered | TP | FP | FN | TN | U in / out | Precision | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Django-stubs, getter body | Both analyzers and one hop | 0/13 | 0 | 0 | 0 | 13 | 0/0 | — | — |
| RNApolis, getter body | Both analyzers | 0/24 | 0 | 0 | 0 | 24 | 0/0 | — | — |
| RNApolis, getter body | One hop | 11/24 | 0 | 11 | 0 | 13 | 0/0 | 0% | — |
| **Getter bodies** | **Both analyzers** | **0/37** | 0 | 0 | 0 | 37 | 0/0 | — | — |
| Getter bodies | One hop | 11/37 | 0 | 11 | 0 | 26 | 0/0 | 0% | — |
| PyBotB, registration | All three | 12/12 | 1 | 11 | 0 | 0 | 0/0 | 8.33% | 100% |
| Any-auth, registration | Both analyzers | 14/16 | 0 | 5 | 0 | 2 | 9/0 | 0% | — |
| Any-auth, registration | One hop | 0/16 | 0 | 0 | 0 | 7 | 0/9 | — | — |
| **Registrations** | **Both analyzers** | **26/28** | 1 | 16 | 0 | 2 | 9/0 | 5.88% | 100% |
| Registrations | One hop | 12/28 | 1 | 11 | 0 | 7 | 0/9 | 8.33% | 100% |
| **Overall** | **Both analyzers** | **26/65** | **1** | **16** | **0** | **39** | **9/0** | **5.88%** | **1/1** |
| Overall | One hop | 23/65 | 1 | 22 | 0 | 33 | 0/9 | 4.35% | 1/1 |

**Correction delta.** The exact lists of added IDs, removed IDs, recovered positives, newly unnecessary recommendations and newly missed positives are all empty in every case. The 26 retained scores, evidence paths and revision witnesses match, as do the full timing-independent report digests. Across the nine uncertain definitions the selection delta is also empty. Relative to one hop, the analyzers omit eleven RNApolis false positives and add five Any-auth false positives and nine uncertain selections. [Outcome buckets by stable ID](../datasets/real-v9/first-result.json)

## What the tests exercise

- **PyBotB.** The fixture constructs a fresh client. The edited `test_botb_api_botbr` explicitly indexes `botb.botbr_levels[0]`. Its score-90 evidence is the changed test itself. The other eleven tests use separate API methods. For example, `test_botb_api_misc` exercises the Firki interpreter and sprite version endpoint. Its score-40 path goes through the test module to `pybotb/botb.py::<module>` in both revisions. All eleven false positives have this path shape. No live HTTP requests were made. [Registration and test edit](https://github.com/serialuart/pyBotB/commit/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75)
- **Any-auth.** The constructor accepts the session fixture's MongoDB client. The five organization tests exercise the existing `organizations` descriptor. The new `role_assignments` getter imports its implementation on access. All five false positives pass through the test module, the backend package initializer and the client module, with score 30. The four project and five user definitions also import `UserInDB`, which loads the edited role-assignment model module. Constructing its new Pydantic subclass during collection leaves an external initialization effect unresolved. All nine remain uncertain. [Registration and companion role-model changes](https://github.com/allen2c/any-auth/commit/497167062e16354864c67ad044d7d5b17cf9a476)
- **Django-stubs.** A cached hook dictionary gains the `alias` key. The discovered Python tests exercise configuration and runtime extensions. The change also edits a YAML mypy test that exercises the affected alias lookup. YAML scenarios and type-check-only assertions are outside the Python definition denominator. [Getter edit and YAML assertion](https://github.com/typeddjango/django-stubs/commit/b7f43dd272d03d232d1c79669d54fa56ec155c60)
- **RNApolis.** The cached `Residue3D.chi_class` getter changes its classification bounds. The discovered mapping and membership tests use unchanged identity fields. Hashing uses model, label and auth, ordering compares residue identifiers, and representation uses the full name. The torsion-angle unit test invokes the lower-level function directly. No captured Python caller reads the edited getter. [Getter-only change](https://github.com/tzok/rnapolis-py/commit/beaea941367113f1e4f779480f068311a82b0ad7)

The discovery inventory contains 65 admitted and zero excluded test-shaped Python definitions in each revision. It counts definitions once regardless of parameter rows. Every head definition has a source rationale. No independent reviewer submitted labels. The four cases cover a direct cached read, bypasses in fixtures, and identity-based consumers. They supply no labeled positive for a fixture warming the edited getter before a render-only assertion, or for equality, hashing or sorting indirectly reading an edited key. [Source-only review pack](../datasets/real-v9/REVIEW.md) · [Discovery inventory](../datasets/real-v9/discovery.json)

## Pins and replay

The protocol specified two cases per stratum and one per repository per stratum. Three monthly commit-search windows and an earlier-history extension were needed. The screening ledger records eligibility failures, including a duplicate of RNApolis history. The fourth pin comes from canonical upstream. The sample is purposive. Each package declares or exercises an interpreter range that is stable across its pair. PyBotB declares Python 3.9+ and tests 3.9–3.12. Any-auth declares 3.11 through versions below 4. Django-stubs declares 3.8+ and includes 3.9–3.13 CI jobs. RNApolis declares Python 3 and shows a 3.10 CI job. These declarations do not establish which interpreter a particular user installed. [Protocol](../datasets/real-v9/PROTOCOL.md) · [Selection ledger](../datasets/real-v9/selection.json) · [Pinned interpreter metadata](../datasets/real-v9/interpreter)

Run `make evaluate-real-v9` offline. The gate verifies both engine source manifests, settings, raw Git commit objects, recursive tree and supported blob hashes, license bytes, interpreter metadata, discovery and label coverage. It validates each analyzer path against the revision indexes and compares the entire stable measurement to the immutable first result. The one-hop baseline retains its original ID-based definition. The only excluded report field is `stats.elapsed_ms`. V8 remains regression data. [Freeze receipt](../datasets/real-v9/freeze.json)

## PyBotB registration successor

`make evaluate-real-v9-cached-registration` verifies the candidate against all four original stable reports. PyBotB still selects 12/12, including the direct getter assertion and eleven module fallbacks. The neighboring edit alone explains one selection. The opaque transport and initialization prevent an exclusion for the miscellaneous test. All 26 v9 selections, scores and revision paths remain identical. The next measurement needs a fresh example of an unchanged test whose fixture reads the edited getter. A 360-change search yielded none. [Source audit, per-edit results and search](PYBOTB_REGISTRATION_REVIEW.md)

A subsequent fixture-first validation found six PDM tests whose marked setup reads an edited cached getter. Both frozen analyzers missed all six. Its targeted 18-definition denominator and first report are separate from the original 65-definition v9 measurement. [Fresh fixture-getter results](FIXTURE_GETTER_VALIDATION.md)

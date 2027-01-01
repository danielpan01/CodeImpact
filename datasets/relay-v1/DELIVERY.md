# Conditional request delivery · 106

## Reserved before implementing the producer

The [generator](../../scripts/relay_delivery_campaign.py) has SHA-256
`db3c379edf045aa3541aaa190f14d8e77180871e6995fe3aa0470fb588c4e1d4`.
The manifests commit to both source revisions, the test ID and expected
decision in generation order. Each phase has 1,404 unique paired sources,
108 expected arrivals and 1,296 refusals. Run with `--inventory` to
reconstruct either manifest without the engine.

| Phase | SHA-256 |
| --- | --- |
| Development | `4eacb6f66581baa8b3400daa51e415d3463ff50c98b81517d87a38a89fcdc444` |
| Reserved | `15ebdd2f2f66fd81c09c77cd3af661348d2877dce72d6efe4670fea36cdde108` |

The synthetic Pyramid programs vary the method, statement context,
registration order, object binding, fixture API and hazard. Seven hazards
differ between phases. A refusal is the required conservative outcome,
including for possible unproved calls. The common grammar limits the
meaning of these numbers. Transfer requires real projects.

## Source contract

[Inference](../../scripts/relay_delivery.py) sees only the two Python
source maps, eligible test IDs, a captured runner inventory per revision
and enabled adapters. The [decision layer](../../scripts/relay_decisions.py)
excludes direct edits, previous recommendations, previous withdrawals and
vetoes before requesting evidence. It appends verified callers by stable
ID. No existing reason, score, position or graph edge changes. A refusal
says nothing about whether the code can execute.

The [common representation](../../scripts/relay_delivery_syntax.py)
records a test, application identity, receiver constraints, request method,
literal route, possible endpoints, relevant header constraints and
a sequence of source dependencies. Claims carry both input hashes,
the configuration hash, explicit assumptions, and both paths. Each
location names its phase, lexical owner, AST kind, SHA-256 of canonical
JSON encoding of the AST dump and exact span in UTF-8 byte columns with an
exclusive end. The last site identifies the particular changed operation.
Earlier sites explain dependencies, including definitions and configuration
read by the invoked handler. They are not timestamps. Raw header contents
are absent from the report.

Before activation the engine checks for the relevant APIs in both
snapshots. A candidate needs complete matching Python blob hashes,
an untruncated inventory, an unchanged supported runner configuration,
a single sibling conftest, unambiguous modules and a synchronous test
whose AST is unchanged. Bounds include 256 caller IDs, 128 files per
revision, 1.5 million source characters across the pair, 100,000 nodes
per revision, 4,096 tree rows per side, a 256-character literal path and
a 4,096-character ASCII header. Unsupported calls, route patterns,
middleware, mutations on the modeled client chain and competing providers
decline. Each search is request-local.

Both contracts assume direct, isolated pytest collection, compatible
installed dependencies from the exact source, ordinary successful setup,
and no extra startup effects, external configuration or sibling state.
Neither infers a passing assertion, runtime failure or avoidance. They
do not model invocations of tox or setup.py. The Django adapter permits
the declared pytest-django plugin, a computed distribution name and a
custom setup.py test command under this direct invocation contract.
The original base and head have different PyJWT requirements. The
analysis assumes each compatible dependency environment separately.
These conditional additions give no authority to bypass the stricter
runner checks used for withdrawals.

## Pyramid

The [adapter](../../scripts/relay_delivery_pyramid.py) binds the test
parameter to the unique yielding fixture by source. In the
[Compass capture](../compass-fresh-v1/screen/compass_032.json),
`tests/conftest.py` lines 4–12 set up a configurator with autocommit
disabled, include a named package and yield the very same object.
`src/pyramid_retry/__init__.py` lines 266–299 on base and 272–305 on head
declare the deferred action. The action reads the positive attempt
count and optional activation callback, calls the policy factory, and
passes the returned nested function to `set_execution_policy`. The
test can supply a local hook in settings before commitment. The policy
is assumed committed when that configurator builds its WSGI app.

The ordinary test at lines 7–22 builds the app at 18, wraps it in
WebTest at 19 and sends GET at 20. The other nine have their own traces,
including the requests inside expected-exception contexts. An execution
policy runs at the router before view matching. A request to this
application reaches the callback even if a view will subsequently raise.
No conclusion about which view ran follows from that entry. The two
predicate-validation controls call `commit` without sending requests.

The same two initial context operations precede the activation check
on both sides. The check at base 85–92 becomes the first statement of
a new protected region at head 84–105. Correspondence requires the
same owner and a structurally equal first guard inside the new try.
Entry into that region does **not** demonstrate that the exception
handler at 103–105 executes. The alternate supported edit changes
arguments of the first direct call on the policy's router.

## Django

The [second adapter](../../scripts/relay_delivery_django.py) reads
the [captured setup](../compass-fresh-v1/screen/compass_076.json) under
an initially unconfigured settings assumption. The hook at
`tests/conftest.py` lines 7–14 supplies the settings module.
`tests/settings.py` line 12 identifies the URL module. Its middleware
must belong to a small supported set. The test client is constructed
in `setUp` and the first supported request must use that exact field.
Under legacy synchronous Client and URL behavior, POST to `/jwt/` matches
`tests/urls.py` line 8. The separate login route on line 9 has a different
provider. The named view at `tests/views.py` line 8 places the
authentication mixin first and supplies the matching HTTP method. An
override of dispatch, unsupported route or additional middleware
prevents this inference.

In `jwt_auth/mixins.py`, dispatch calls authenticate at 27. The reader
uses the request's authorization metadata and the configured prefix.
Guards at 46–55 reject missing, one-part and excess-part credentials.
The admitted inputs are one generated token, one generated token whose
payload expiry has passed, and one invalid literal token. All three have
two fields. A validity decision occurs downstream of the call at 58.
The handler binding at 9 uses the default in `jwt_auth/settings.py`
lines 14–18. Resolution checks the dotted string loader, the configured
module, the callback definition and the absence of an application
override. `jwt_auth/utils.py` lines 45–51 and 49–55 are the changed
decode calls. The head builds an options dictionary before this call.
The evidence reaches the changed call expression without assuming a
successful decode. The two existing direct login callers remain in place.

## Checks, observations and corrections

The [checker](../../scripts/relay_delivery_check.py) parses raw files
again and reconstructs all sites. It independently follows the latest
client allocation backwards, checks request method, route uniqueness,
header bytes, name survival, startup bindings, callback return and
installation, correspondence, lexical ownership and the entire serialized
claim. Its order and precondition checks run even if the producer's
dispatch test is bypassed. The adapters' structural grammar, runner
reader and Python parser are shared. This is a partially independent
replay and can retain errors common to both passes.

Before the first holdout, source probes showed that a suspended
authentication method, a later local binding, an import ancestor or
a shadowed builtin could invalidate the call. Those probes now veto
the addition. The first implementation passed 72 focused tests. Its
first campaign results follow. The holdout ran only after the
implementation hashes were recorded. Each phase used the input SHA-256
above. Counts distinguish refusals from actual operation evidence.

| Version | Phase | Python hash seed | Arrivals | Refusals | Mismatches |
| --- | --- | ---: | ---: | ---: | ---: |
| request-delivery-v1 | Development | 11 | 108 | 1,296 | 0 |
| request-delivery-v1 | First reserved run | 73 | 108 | 1,296 | 0 |
| request-delivery-v2 | Development replay | 11 | 108 | 1,296 | 0 |
| request-delivery-v2 | Former holdout replay | 73 | 108 | 1,296 | 0 |

The original generator misindents nested deferred registration in 54
reserved negatives. Those are syntax refusals. There are 1,404 distinct
parsed AST pairs in development and 1,350 in the reserved phase. Preserve
all original inputs. A corrected nested registration appears separately
in the [regression suite](../../tests/test_relay_delivery.py).

**Post-holdout defect.** The first version accepted a header prefix
assignment that overwrote the parsed fields. The source then compared
a character of the prefix to the whole prefix and rejected the request.
The checker had assumed that both source variables survived. Of eight
additional controls, seven passed the original gate, including a loader
overwriting the target name, an absent decoder setting, and conservative
alias controls for the policy context and router. These mutations have
different consequences. A reused name after its last relevant read can
still be valid. Version 2 deliberately requires distinct live names in
the supported prefixes. It also checks the settings fields used by the
decoder. This repair preceded the separate prospective freeze. The
former holdout is now regression data. **All 80 delivery tests passed**
on CPython 3.12.0. No new human judgment was made.

The [archive delta](delivery-pre-alias.patch) reconstructs v1 from v2.
Its SHA-256 is `02491d66b48edde0eb6cc9ddc2aee4ca90546b1cee1553e7c832f327ee3c4220`.
The generator and main module stayed identical. Use
`git apply --check datasets/relay-v1/delivery-pre-alias.patch` to check
applicability without modifying the checkout.

| Original file | v1 SHA-256 |
| --- | --- |
| scripts/relay_delivery.py | `eba025fb998f9cb2b73963c0734aaf47b92655cb2f6ad03089ccdd872ef234d8` |
| scripts/relay_delivery_check.py | `bae46358001336199b3cfe9adc7708663f2efc0ddea567f373de3be5de059ebc` |
| scripts/relay_delivery_django.py | `fb8dd41ea219a86d96c660ae2ccb6f12663e50776b4d314477717bce3a705f14` |
| scripts/relay_delivery_pyramid.py | `e63c5a4dfc5e8bd0d521d4300f5e959a144c2414d3a1b63495e7a8b7af3786c1` |
| scripts/relay_delivery_syntax.py | `e48c8502cb65820bd859a348dc7014737bfe2aac516818c5533cd9b74f9092e3` |
| tests/test_relay_delivery.py | `1d1413398265d10b75b53437e3043648e3bcc8e79586a2dfb645ad0844ce2a54` |

## Compass development replay

An additional source-only pass over all 12 old Compass cases ran each
adapter on its own, neither and both, against the frozen combined order.
For each arm, inference finished before joining judgments. The shared
engine has no authority to infer framework delivery without an adapter.
All 96 unchanged definitions retain their original draft classifications.

| Enabled | TP | FP | FN | TN | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Neither | 36 | 18 | 13 | 29 | 66.67% | 73.47% | 69.90% |
| Django | 39 | 18 | 10 | 29 | 68.42% | 79.59% | 73.58% |
| Pyramid | 46 | 18 | 3 | 29 | 71.88% | 93.88% | 81.42% |
| Both | 49 | 18 | 0 | 29 | 73.13% | 100.00% | 84.48% |

The following are the only additions. None was classified unaffected.
All thirteen require external behavior and stay conditional.

```text
tests/test_it.py::test_BeforeRetry_event_is_raised
tests/test_it.py::test_BeforeRetry_event_is_raised_from_squashed_exception
tests/test_it.py::test_activate_hook_falls_back_to_default_attempts
tests/test_it.py::test_activate_hook_overrides_default_attempts
tests/test_it.py::test_handled_error_is_retried
tests/test_it.py::test_raising_IRetryableError_instance_is_caught
tests/test_it.py::test_raising_IRetryableError_type_is_caught
tests/test_it.py::test_raising_RetryableException_is_caught
tests/test_it.py::test_raising_nonretryable_is_not_caught
tests/test_it.py::test_retryable_exception_is_ignored_on_last_attempt
tests/test_mixins.py::JSONWebTokenAuthMixinTestCase.test_post_expired_token_failing_jwt_auth
tests/test_mixins.py::JSONWebTokenAuthMixinTestCase.test_post_invalid_token_failing_jwt_auth
tests/test_mixins.py::JSONWebTokenAuthMixinTestCase.test_post_json_passing_jwt_auth
```

Each adapter has a single contributing development project. Renamed
packages and alternate routes and methods are useful controls within
this grammar. They cannot establish independent project transfer.
Keep both adapters offline. External installation, startup effects,
order-dependent configuration, general middleware, arbitrary views and
asynchronous delivery remain open.

```sh
.venv/bin/pytest --no-cov tests/test_relay_delivery.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.relay_delivery_campaign
PYTHONHASHSEED=73 .venv/bin/python -m scripts.relay_delivery_campaign --holdout
```

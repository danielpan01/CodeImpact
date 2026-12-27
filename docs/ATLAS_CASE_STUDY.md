# Can a dependency graph tell which tests enter a changed operation?

A test named `test_bottle` can depend on Flask registration before its
body starts. A test importing the very package that changed can be
entirely independent of an edited hash function. CodeImpact's offline
Atlas study investigated both situations. It also found an example where
the proposed filter could hide a real dependency.

[Run the demo](ATLAS_PORTFOLIO.md) · [Inspect measurements](../datasets/atlas-v1/README.md) ·
[See the safety finding](../datasets/atlas-v1/REVIEW.md)

## Starting point

A useful baseline is to follow imports back to tests. That catches
initialization effects and many dynamic calls. A popular package facade
can also put hundreds of unrelated tests on the same path. Discarding
all module edges would lose registration, fixture and initialization
dependencies. Following only function calls misses a factory that returns
a callable, a generator that runs later or a framework that supplies the
receiver.

The shipped tool builds separate indexes for two revisions. It finds
changed symbols and follows incoming edges to possible callers, keeping
deleted symbols available. The UI can show precisely which source edges
exist on each side. For review, a conservative import can be useful even
where the analyzer cannot show entry into an edited expression.

Successive offline studies added argument binding, package exports,
receiver identification and lifecycle ordering. Safe Runner also checked
pytest configuration before granting stronger evidence. A
[460-case inventory](../datasets/atlas-v1/INVENTORY.md) records 627
remaining unchanged false positives, 597 of them conservative, and
54 unchanged misses. They cluster by project. Counting repeated
projections as independent repositories would overstate the evidence.

## Design

```mermaid
flowchart TD
    A[Authenticated source pairs] --> B[Separate bounded syntax and binding contexts]
    C[Verified Safe Runner evidence] --> D[Recheck scheduling and construction]
    B --> D
    D --> E[Candidate operations and guards]
    F[Explicit versioned runner assumptions] -. conditional .-> E
    E --> G[Bilateral events or refusal]
    G --> H[Cold reconstruction and structural checks]
    H --> I[Orders, obligations and comparison exports]
    J[Frozen draft judgments] --> K[Paired evaluation and vetoes]
    I --> K
    L[Supplemental adversarial audit] --> K
```

Every additional inference starts with an unchanged test identity,
changed definition and concrete prerequisites. Test labels enter only
when comparing finished results. The request owns its syntax products.
A proof is limited to 32 files, 150,000 characters and 30,000 AST nodes,
with up to 32 transitions per side. A discovery must supply the test,
source spans, intermediate events, concrete operation and applicable
assumptions. A withdrawal also needs the original witness, the supported
bypass and closure over competing dependencies. A refusal leaves the
prior order intact unless a prior certificate fails its own safety check.

The verifier separately walks proof locations, checks change ranges,
arguments, execution order, prerequisites and earlier edges, and repeats
analysis cold. It shares lower-level grammar. The independent
[counterexample](../datasets/atlas-v1/REVIEW.md) below illustrates why
reproducing an inference is insufficient to establish general soundness.

## Four ways to reach a change

The following are **conditional development findings**. The scenario is
a specified setup for an individual run. Nothing here asserts that the
repository installed those versions or ran that configuration. See
[the exact paths](../datasets/atlas-v1/CHANGES.md) and
[the contract](../datasets/atlas-v1/CONTRACTS.md).

| Development project | What the analyzer follows | Where the proof stops | Draft recoveries |
| --- | --- | --- | ---: |
| pytest-automock | Explicit plugin selection, fixture delivery, proxy construction, first serialization, with an async driver where required | `pytest_automock/mock.py` line 28, before later lock rejection | 14 |
| django-rest-dataclasses | Settings, setup, inherited fields, validation and writable field discovery | `rest_dataclasses/serializers.py` line 146, comprehension versus list construction | 17 |
| apiman | Import of a shared example package, application construction, template prerequisites and registration | `apiman/flask.py` line 36, registration lookup before endpoint dispatch | 6 |
| arxiv.py | Concrete search input, first iteration and construction of a request on a fresh session | `arxiv/__init__.py` line 692, header argument before network delivery | 3 |

The apiman example is particularly useful in an interview. All six tests
share module initialization. The effect in Flask depends on the earlier
sibling modules having loaded successfully and on the current application
being newly imported. The method lookup changes from
`before_first_request` to `before_request`. No route callback or HTTP
response needs to be inferred.

```sh
make evaluate-atlas
make explain-atlas CASE=safe_register TEST='tests/test_examples.py::test_bottle' CANDIDATE=conditional
```

## A precision gain and a counterexample

Nine Paprika controls across error handling and utility helpers import
sibling providers. The change is in the nested hash function in
`paprika/oo.py` at line 86. The restricted analysis finds no route from
those providers to the changed body. Other tests share that package
but use decorators or classes which can reach the provider. Keep those
recommendations. The six Django authentication controls likewise retain
independent initialization and setup obligations.

An authored probe subsequently showed a weakness. Loading a package child
can bind an attribute on the parent **after** a wildcard import gave the
same name to a sibling function. A test stores the resulting module and
calls through it. Both the rule and its validator missed that implicit
binding. The example is separate from the measured tests. The
supplemental check found no such collision among the nine withdrawals
and vetoed the rule for production. The archived observation remains
unchanged.

## What improved?

All rows below use unchanged tests without a cap. Counts are draft
source judgments. The primary includes inherited conditional evidence
from predecessors. It introduces no new framework scenarios.

| Population | Engine | TP | FP | FN | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 460 development changes | Shipped | 982 | 819 | 170 | 54.53% | 85.24% | 66.51% |
| | Safe Runner | 1,098 | 627 | 54 | 63.65% | 95.31% | 76.33% |
| | Atlas primary | 1,098 | 618 | 54 | 63.99% | 95.31% | 76.57% |
| | Atlas conditional | 1,138 | 618 | 14 | 64.81% | 98.78% | 78.27% |
| 11 general projects | Every arm | 29 | 25 | 7 | 53.70% | 80.56% | 64.44% |
| 12 enriched projects | Every arm | 14 | 22 | 24 | 38.89% | 36.84% | 37.84% |
| All 23 prospective projects | Every arm | 43 | 47 | 31 | 47.78% | 58.11% | 52.44% |

The entire primary precision gain disappears without Paprika. Removing
the largest conditional contributor still leaves 23 additional affected
definitions in three projects. Neither improvement transferred. Every
new case had the same order under all 25 arms. Fifteen projects had all
unchanged positives selected. The other eight had no unchanged picks,
accounting for every miss. Reranking a queue cannot repair an empty one.
Reordering the historical queue by evidence strength also
[displaced affected callers](../datasets/atlas-v1/RANKING.md).

## Cost, limitations and next decision

The [development profile and uncached trial](../datasets/atlas-v1/PERFORMANCE.md)
separate analysis from validation. Reusing ASTs significantly reduced
work for the serializer and first-page paths. Repeated cold proof
reconstruction remains expensive. A warmed syntax table cannot stand
in for independent verification.

**Keep Atlas offline.** The [new cases](../datasets/atlas-v1/TRANSFER.md)
point to installed plugin discovery, nested driver boundaries, stored
decorator receivers and argument-specific exits. Follow these across
projects. Independently test package side effects and binding order
before permitting any further exclusions. The next review should retain
a broad cohort, a separate enriched sample and explicit human
adjudication of disputed examples. The product can demonstrate local
analysis, evidence and reproducible rejection today. It cannot guarantee
safe test omission.

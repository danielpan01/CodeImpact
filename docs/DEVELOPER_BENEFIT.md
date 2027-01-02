# Milestone 7 · Does CodeImpact help developers choose tests faster?

**The local study is ready. Zero developers have participated.** Whether people
make better decisions or save time is still unknown. The offline comparison
below gives a reason to test that question. Keep running the full suite.

## What we can measure now

On the [24-project panel](PRODUCT_TRANSFER.md), start with a budget of up to
three unchanged test definitions per change. Both methods use 69
inspections across the panel. Reading in file order reaches
**22 of 54** tests labeled affected. Starting with CodeImpact and filling
any remaining places in file order reaches **36 of 54**. Eleven projects
gain hits, thirteen tie and none lose hits. Both orders include two tests
with uncertain judgments. Even the better order leaves 18 affected tests
outside this budget.

| Maximum per change | Inspections per method | Affected in file order | Affected with suggestions first | Projects with at least one hit, file order → suggestions first |
| --- | ---: | ---: | ---: | ---: |
| 1 | 24 | 5 | 18 | 5 → 18 |
| 3 | 69 | 22 | 36 | 15 → 22 |
| 3, omitting both related Dephell projects | 63 | 22 | 33 | 15 → 20 |

File order sorts the head revision by path, starting line and test ID.
Suggestions first takes the shipped queue, then fills unused places in that
order without duplicates. This is a review strategy simulated offline. It
does not change the product. File order is a mechanical reference. A
developer could read a diff, use search or recognize a relevant assertion
immediately. Reading different tests can also take different amounts of time.

### What if review stops at the end of the queue?

With no backfill, the three-test cap gives just 45 inspections. The queue
contains 29 affected, 14 unaffected and two uncertain tests. Eight projects
still have at least one missed affected test. To compare by the number of
tests actually suggested, choose the same number uniformly without replacement
within each project. The exact expected number of hits is the sum of each
project's inspection count times its fraction labeled affected.

| Shipped suggestions per change | Inspected | Affected | Expected under uniform selection | Projects with a miss |
| --- | ---: | ---: | ---: | ---: |
| Up to 1 | 21 | 17 | 7.62 | 13 |
| Up to 3 | 45 | 29 | 17.41 | 8 |
| All | 72 | 37 | 27.08 | 3 |

The last three projects have empty queues after removing directly edited
tests. They account for [all 17 remaining misses](PRODUCT_TRANSFER.md#limits-and-decision).
**An empty queue cannot justify skipping required tests.** The frozen
panel includes 144 unchanged definitions, seven directly edited tests
excluded here and one set of draft source judgments. Reaching a changed
operation can leave an assertion intact. No upstream tests ran. This is
a retrospective look at existing evidence. Neither order represents
observed developer behavior.

Reproduce the [saved counts](../studies/developer-benefit-v1/budget.json)
from the sealed Milestone 6 inputs with the project environment.

```sh
.venv/bin/python -W 'ignore:invalid escape sequence:SyntaxWarning' -m scripts.developer_budget
```

## Run the local study

Read the [protocol](../studies/developer-benefit-v1/PROTOCOL.md) before
anyone begins. The eight assignments cover all four task positions in both
conditions. Each developer reviews four different Python changes, two with
source alone and two with the same source plus the shipped recommendations
and paths. The examples test specific suggestions, broad suggestions and a
missed dependency. Each decision includes the newly failing test or “None
of these”, confidence and whether to skip the rest of the required suite.

1. From the repository root after [setup](../README.md#quick-start), use
   the prepared files under `reports/milestone-7/sessions/`. On a new
   checkout run the commands below once. Preparation refuses to overwrite a
   directory. Use `--output` with a fresh path for another copy.

   ```sh
   .venv/bin/python -m scripts.developer_benefit prepare
   mkdir -p reports/milestone-7/responses
   .venv/bin/python -m scripts.developer_benefit score
   ```

2. Rehearse with `preview.html` and `preview-inverse.html` in a desktop
   browser. Only the facilitator should see previews, the answer key or the
   complete packet. Preview downloads cannot count. Use the same desktop
   setup for all participants. The [release checks](VALIDATION.md#release-checks-for-product-milestones-7-and-8)
   covered pointer input in Chromium, Firefox and WebKit and keyboard
   input in WebKit. See [browser verification](VALIDATION.md#product-milestone-7)
   to repeat the rehearsal locally.
3. Give each consenting Python developer **only their own HTML file** in
   arrival order, P01 through P08. It runs offline. Allow up to three minutes
   per decision plus untimed breaks. Avoid hints, execution and repeat attempts.
   A person can withdraw at any point. Leave a withdrawn slot missing.
4. Accept only voluntarily shared downloads. Keep them privately in the
   ignored `reports/milestone-7/responses/` directory. The page transmits
   nothing. Honor removal requests by slot before aggregation. Delete raw
   files after checking aggregates and within 30 days. Do not publish them.
5. After checking consent, distinct people and version, run the scorer.
   The flag records the facilitator's confirmation for this run. The files
   alone cannot establish who took part.

   ```sh
   .venv/bin/python -m scripts.developer_benefit score --confirm-human
   ```

The [manifest](../studies/developer-benefit-v1/manifest.json) binds the
assignments, scoring code, task definitions, protocol, presentation and
validated advice. Preparation checks the current analyzer against it.
Scoring uses the issued version even if later analyzer work changes the
recommendations. Preserve version 1 when introducing new materials.

## Read the result

With zero responses the scorer returns no estimates. Partial results show
missing slots and receive no decision. Only eight distinct complete sessions
can trigger the predeclared pilot rule.

- Compare each person's number of safe, correct decisions out of two in
  each condition. A safe, correct response identifies the right outcome and
  retains the required suite. Check total correct picks, unsafe skips and
  high-confidence mistakes separately.
- Divide the median `elapsed_ms_saved` by 1,000 for seconds saved per task.
  It compares each person's average time with source alone minus their
  average assisted time. The penalized comparison charges 180 seconds for
  wrong or unsafe answers, passes and timeouts. It guards against apparent
  speed from giving up early. It is a score, separate from elapsed time.
- Check the paired gains, ties and losses, individual tasks, interruptions
  and starting condition. A favorable `joint_signal` requires gains in
  decision quality and both timing measures, with no increase in unsafe skips
  or confident errors. The [exact rules](../studies/developer-benefit-v1/PROTOCOL.md#measurements)
  were set before collection.

The study times review of a prepared change. Setup, report generation,
dashboard navigation, test execution and CI duration are outside its scope.
Eight volunteers and four short tasks can inform the next experiment.
They cannot establish general productivity gains or justify a release.
The older [dashboard walkthrough](DEVELOPER_PILOT.md) remains separate.

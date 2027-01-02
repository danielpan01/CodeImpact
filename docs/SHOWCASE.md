# Why review an API test when only pricing changed?

**[Try the interactive demo](https://danielpan01.github.io/CodeImpact/)** · [Watch the minute-long demo](media/codeimpact/demo.mp4) · [One-page project brief](media/codeimpact/CodeImpact.pdf) · [Captions](media/codeimpact/demo.vtt) · [Try the three examples locally](USAGE.md#preview-the-recorded-walkthrough)

A checkout service increases its discount from 10% to 15%. An API test
still expects a total of 90 on an order of 100. The test file never changed.
How would a reviewer find it?

## The walkthrough in text

### 0:00–0:18 · Find the unchanged test

In the [checkout example](../src/codeimpact/demo.py), the four tests cover
pricing, checkout, the API and health checks. CodeImpact recommends the
first three. The API test, `test_create_order`, ranks third. The inspector
shows a resolved path in both revisions. The score orders the review queue.
It does not estimate failure probability.

### 0:18–0:30 · Read the evidence

Choose **Map this path** and follow the arrows from caller to dependency.

```text
test_create_order  →  create_order  →  checkout  →  discount
tests/test_api.py     shop/api.py     shop/cart.py  shop/pricing.py
```

The calculation changes from `total * 0.10` to `total * 0.15`. Checkout
subtracts that discount, giving 85. Before changing the assertion, verify
that 15% is the intended rule. A path explains why to investigate. The
reviewer decides whether the code or the expectation needs a fix.

![Checkout map showing the API test, its three calls and the edited discount function in both revisions.](media/codeimpact/checkout-map.png)

### 0:30–0:41 · Check the inputs

In a [real django-rss-filter change](https://github.com/loopwerk/django-rss-filter/commit/e57fbb7a47815c474c393624d8f67f0951efd137),
the filter starts checking for missing links. The new test
`test_entry_without_link` ranks first. The existing
`UtilsTest.test_filter_categories` ranks second because it calls
`filter_feed`. Check whether its input actually exercises the new guard.
[Recorded revisions and Loopwerk MIT notice](media/codeimpact/NOTICE.txt)

### 0:41–0:49 · Inspect a miss

The [dynamic lookup example](../scripts/static_demo.py) discovers
`test_standard_rate` but cannot connect
`getattr(import_module("rates"), "standard")` to the edited function.
The empty queue means no supported path was found. Manually check the
attribute and keep the full suite.

### 0:49–1:00 · Hand off a decision

Back in checkout, select the API test in **Review plan**, choose
**Flag follow-up** and **Download Markdown**. The [actual export](media/codeimpact/review-plan.md)
contains the flagged test, its evidence and two pending tests. It reminds
the next reviewer to keep the full suite as a merge gate.

The silent video uses local browser captures of the three saved reports.
The close-ups, pointer, highlights and captions guide the viewer. The
[full app](../README.md#analyze-your-own-change) accepts new analyses.

## Under the hood

1. The [Python analyzer](../src/codeimpact/analyzer.py) indexes syntax
   trees and compares definitions in the base and head revisions. The old
   graph preserves callers of deleted code. Project files stay inert.
2. Starting at each change, the analyzer walks dependencies in reverse
   to find tests. The report presents the path in the direction a reader
   follows the calls. A path assembled from both revisions may never
   have existed in either one alone.
3. The [review workspace](../web/src/ReviewWorkspace.tsx) connects the
   ranking to the [evidence inspector](../web/src/EvidenceInspector.tsx)
   and the source diff. Conservative import links require more scrutiny
   than resolved calls. The [CLI and API](USAGE.md) share the analyzer.

## How well did the ranking work?

The [24-project study](PRODUCT_TRANSFER.md) covered 144 unchanged test
definitions after excluding seven edited tests. Source review labeled
54 affected, 85 unaffected and five uncertain. Here is how the shipped
analyzer performed at two review limits.

| Per project | Recommended | Labeled affected | Labeled unaffected | Uncertain | Affected outside the selection |
| --- | ---: | ---: | ---: | ---: | ---: |
| Up to three suggestions | 45 | 29 | 14 | 2 | 25 |
| Entire queue | 72 | 37 | 33 | 2 | 17 |

The three projects with no unchanged recommendations account for all 17
misses in the full queue. An experimental analysis removed nine extra picks,
all in one project. Two later rules for missed tests and false alarms had
no eligible cases. All three changes remain experimental.

These are draft judgments about reaching an edit. No upstream tests ran.
Keep the full suite. The [developer study](DEVELOPER_BENEFIT.md) asks a
different question. Do people choose better tests or decide faster when
they see the evidence? No participant results are available yet.

[Reproduce the counts](PRODUCT_TRANSFER.md#reproduce-the-comparison) ·
[Check the recording](VALIDATION.md#product-milestone-8)

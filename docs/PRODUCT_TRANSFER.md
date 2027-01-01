# Milestone 6 · Do the improvements carry over?

**The Milestone 4 and 5 rules changed zero recommendations on 24
previously unseen repositories.** The complete test order matched Relay
in every case. Keep both rules offline. The experiment found no evidence
that their earlier gains carry over to new projects.

There was one useful result from the earlier research. Compared with the
shipped analyzer, the experimental order removed nine draft false positives
while keeping the same 37 affected unchanged tests. **All nine came from
one project.** Leaving it out erased the difference.

## Reproduce the comparison

From the project root after [setup](../README.md#quick-start), run

```sh
.venv/bin/python -W 'ignore:invalid escape sequence:SyntaxWarning' -m scripts.evaluate_product_transfer
```

The warning filter quiets old regex escapes in the archived RDF source.
Read across the six rows. Shipped is the current analyzer. Compass and Relay
are earlier experimental orders. The last three rows add the two
[Milestone 4](MISSED_TESTS.md) steps, then the [Milestone 5](FALSE_POSITIVES.md)
review. Add `--json` for individual IDs, the five review budgets and the
effect of leaving out each project. See the [frozen records and commands](../datasets/product-transfer-v1/README.md).

## Where the nine came from

Open [the nested dictionary change](../datasets/product-transfer-v1/transfer_125.json)
and its [first observation](../datasets/product-transfer-v1/first/transfer_125.json).
The edit changes how two exception messages are constructed. The tests
for a list containing a non-hashable key and for a missing key in strict
mode reach those edits. An empty list and a successful lookup bypass both.

Shipped put the two reaching tests at positions **6 and 9** out of 11.
The earlier operation analysis already puts them at **1 and 2**. A reviewer
with a three-test budget now sees both. This is a source
reach judgment. The edited string expressions can produce the same text.

| Unchanged tests per project | Shipped hits | Experimental hits | Shipped extras | Experimental extras |
| --- | ---: | ---: | ---: | ---: |
| 1 | 17 | 18 | 3 | 2 |
| 3 | 29 | 31 | 14 | 11 |
| 5 | 34 | 36 | 23 | 18 |
| 10 | 37 | 37 | 32 | 24 |
| All | 37 | 37 | 33 | 24 |

All five experimental orders agree. An uncertain selection occupies a
slot but stays outside classified rates. Each order selects one uncertain
test at the first cutoff and two at every other cutoff.

## What transferred

| Unchanged, uncapped | Hits | Extras | Misses | Correct omissions | Uncertain picks | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped, all 24 | 37 | 33 | 17 | 52 | 2 | 52.86% | 68.52% |
| Experimental, general 12 | 25 | 11 | 3 | 38 | 2 | 69.44% | 89.29% |
| Experimental, enriched 12 | 12 | 13 | 14 | 23 | 0 | 48.00% | 46.15% |
| Experimental, all 24 | 37 | 24 | 17 | 61 | 2 | 60.66% | 68.52% |

There are 144 unchanged definitions. Five have uncertain draft judgments,
including three unselected in every complete order. All seven directly
edited tests were selected separately. Each definition counts once, even
when parameterized. The mean experimental precision across the 21 projects
with classified picks is 74.76%. Mean recall across all 24 is 87.50%.
Equal project weighting gives less influence to large clusters of misses.

**The new rules had no eligible cases.** Milestone 4 requires the audited
Pandance package environment and a particular test file. Neither matched
here. Milestone 5 requires a conservative top-level function stopped at
the call depth limit and one of two audited source pairs. No candidate
met the first condition. No pair matched either audit. The tie measures
the reach of these safeguards. It leaves the accuracy of a future
general-purpose version unknown. Removing the safeguards would change
the method under evaluation.

## Limits and decision

The [plan](../datasets/product-transfer-v1/PROTOCOL.md) required distinct
projects and an unchanged reaching and bypassing test for each change.
The review missed a relationship between two Dephell repositories. They
share an owner and a cached-property helper. After the freeze, the
[family audit](../scripts/transfer_families.py) flagged both. Keeping the
original results and separately omitting both leaves **22 projects** with
33 hits, 18 extras, 17 misses, 54 correct omissions and two uncertain
picks in the experimental order. The product rules still change no picks.
The panel cannot establish independent replication across 24 families.

The three projects below account for all 17 unchanged misses under the
[draft judgments](../datasets/product-transfer-v1/review.json). These are
useful review cases for further development. The recorded obstacles are
starting points for investigation.

| Project | Misses | First question for review |
| --- | ---: | --- |
| [bh1745-python](../datasets/product-transfer-v1/transfer_244.json) | 10 | Does the fake bus installed in the module table reach the first device read in isolation? |
| [rdfpandas](../datasets/product-transfer-v1/transfer_185.json) | 4 | Why did the independent check disagree about reaching the URI test for nonempty frames? |
| [a-la-mode](../datasets/product-transfer-v1/transfer_040.json) | 3 | Does constructing the example graph during test collection reach task registration? |

One reviewer labeled source under compatible-dependency assumptions.
No upstream tests ran. Human adjudication, failure prediction and developer
time savings remain unmeasured. The sample favors small, reviewable
projects with both controls. It cannot estimate general Python accuracy.
These observations are now development material. Preserve the original
[Meridian result](../datasets/meridian-v1/FRESH.md), the
[release gates](../datasets/meridian-v1/RELEASE.md) and the full test
suite. The [developer pilot](DEVELOPER_PILOT.md) remains deferred.

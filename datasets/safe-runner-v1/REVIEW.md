# Adversarial checks after the first observation

Two new authored counterexamples were found after prediction. They are not
part of any measured population. No prospective label, selection, engine,
rule or timing arm was changed. Both are additional reasons to keep the
experiment offline.

* The frozen generic trace can follow a synchronous fixture returning a
  callable into a marked coroutine test body. A mark does not establish a
  driver under the bare pytest scenario. An authored ordinary synchronous
  test and its marked variant both received an addition. Only the former
  supports a body-entry claim under this scenario.
* An imported ordinary-looking class can define a method named
  `__slots__`. Its function object would be used as a slots declaration.
  The frozen passive-class rule accepts this shape even though class
  creation can fail before setup. A one-sided insertion in an authored
  patch-provider module reproduced the false claim.

The additional [independent audit](../../scripts/audit_safe_runner.py)
reconstructs every new or revalidated positive, verifies typed coordinates
and rejects an unsupported async request under the direct runner contract
or an imported class with a competing construction hook. It fails the
audit instead of rewriting an observation. Use `make audit-safe-runner` after
materialization. The two regressions require the frozen behavior to remain
observable and the independent check to reject it. This audit is separate
from the timed engine. Its cost and decisions are not attributed to that
engine.

Move these checks to inference in the next independently frozen version.
Require a pinned async delivery scenario before crossing the invocation
boundary. A synchronous fixture can still reach an edit before the test
body starts. In the earlier merchant proofs the constructor is reached
during synchronous setup. The seven collector proofs concern plain
synchronous TestCase methods.

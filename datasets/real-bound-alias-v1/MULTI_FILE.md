# Supplemental comparison decision

December 13, 2026, after source screening and before any candidate analysis.
The [original protocol](PROTOCOL.md) required one production module.
No pair qualified under that extra restriction. The isolated-edit ranking
comparison is unmeasured. Keep that result and the entire 200-pair ledger.

The requested reachability question can also be measured on a change
that spans production modules. Use a **separate, source-informed comparison**.
This extension was decided after inspecting the diffs. It is not a second
preregistered sample. Remove only the single-production-module restriction,
allowing supporting provider, export and registration edits for the same
feature. Keep the existing order, budget, eligibility for source paths,
frozen settings and metrics. No further searching. Stop at the first
qualifying entry in the same ledger and keep it regardless of outcomes.

That entry is ULID pair 9, `b85fda2a71100e1729a6a77c0e937885602ca2f7`
to `c111067b72b38d105f4cda991d29d65a77ce0d03`. The unchanged
`tests/test_api_package.py::test_new_returns_ulid_instance` calls
`api.new()` through default and monotonic modules supplied by the fixture.
The same file's `test_package_has_dunder_all` observes the interface and
bypasses generation. No measurements have been seen. Preserve the full
pair and project **all** eight production changes onto the base tests.
Projecting only the method body would call a provider API missing at base.

Use dependency on the changed production behavior, including the new
provider and public exports, as the review criterion. Count directly
changed tests separately. A test that already consumes a changed API can
be affected even if its assertion would still pass. Mere import of the
package without consulting the changed behavior does not count. Preserve
explicit uncertainty for ambiguous external setup. Use the unchanged
intersection as the primary competition across both scopes and also
evaluate each complete head against its own drafts. Freeze both reviews
and their ranges before measuring. Make no isolated alias-effect claim.

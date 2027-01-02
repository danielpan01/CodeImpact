# CodeImpact review plan

` Checkout service · discount 10% → 15% `

Statuses record evidence review. Keep the full test suite as the merge gate.

## Follow-up (1)

- ` tests/test_api.py::test_create_order ` · heuristic priority 62/100
  - ` Resolved call path ` · Both revisions
  - Path: ` tests/test_api.py::test_create_order ` → ` shop/api.py::create_order ` → ` shop/cart.py::checkout ` → ` shop/pricing.py::discount `

## Pending (2)

- ` tests/test_pricing.py::test_discount ` · heuristic priority 82/100
  - ` Resolved call path ` · Both revisions
  - Path: ` tests/test_pricing.py::test_discount ` → ` shop/pricing.py::discount `
- ` tests/test_cart.py::test_checkout ` · heuristic priority 72/100
  - ` Resolved call path ` · Both revisions
  - Path: ` tests/test_cart.py::test_checkout ` → ` shop/cart.py::checkout ` → ` shop/pricing.py::discount `

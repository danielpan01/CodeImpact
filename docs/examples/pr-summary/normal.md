## CodeImpact · Python change review

**Advisory only.** Keep the full suite as a gate. An omitted test can still be affected.

Local preview · normal · illustrative inputs without GitHub links

Head tests **4** · Direct test edits **0** · Changed symbols **2**

- modified `shop/pricing.py::<module>`
- modified `shop/pricing.py::discount`

### Unchanged tests to inspect · 3 of 3

**Rank 1 · `tests/test_pricing.py::test_discount`**

Resolved call path · both revisions · modified target

`tests/test_pricing.py::test_discount → shop/pricing.py::discount`

Check the expected result of this direct call.

**Rank 2 · `tests/test_cart.py::test_checkout`**

Resolved call path · both revisions · modified target

`tests/test_cart.py::test_checkout → shop/cart.py::checkout → shop/pricing.py::discount`

Check which inputs `shop/cart.py::checkout` passes to the changed code.

**Rank 3 · `tests/test_api.py::test_create_order`**

Resolved call path · both revisions · modified target

`tests/test_api.py::test_create_order → shop/api.py::create_order → shop/cart.py::checkout → shop/pricing.py::discount`

Check which inputs `shop/cart.py::checkout` passes to the changed code.

Ranks are heuristic. A path does not prove that the edited line runs.

    .venv/bin/python -m scripts.pr_summary --preview normal

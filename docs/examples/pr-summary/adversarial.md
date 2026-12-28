## CodeImpact · Python change review

**Advisory only.** Keep the full suite as a gate. An omitted test can still be affected.

Local preview · adversarial · illustrative inputs without GitHub links

Head tests **1** · Direct test edits **0** · Changed symbols **2**

- modified `rates.py::<module>`
- modified `rates.py::rate`

### Unchanged tests to inspect · 1 of 1

**Rank 1 · `test_\x60\x5d\x28\x40team\x29\x0a\x3cimg src\x3dx\x3e\u202e.py::test_rate`**

Resolved call path · both revisions · modified target

`test_\x60\x5d\x28\x40team\x29\x0a\x3cimg src\x3dx\x3e\u202e.py::test_rate → rates.py::rate`

Check the expected result of this direct call.

Ranks are heuristic. A path does not prove that the edited line runs.

    .venv/bin/python -m scripts.pr_summary --preview adversarial

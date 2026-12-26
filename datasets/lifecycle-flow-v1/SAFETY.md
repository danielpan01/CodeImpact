# Post-freeze adversarial review

**Two additional reasons to withhold release.** The following authored
probes isolate the generic proof function, with no target execution or
study predictions. They were designed after the freeze during independent
code review. They contribute zero cases to any accuracy estimate.
Never use these observations to revise the first prospective measurement.

| Probe | What the source supports | What the sealed function returned |
| --- | --- | --- |
| Public attribute | The fixture builds a subclass. A base constructor stores the function. The test invokes it through the same attribute. | Add |
| Private attribute | The base stores `_Valve__check`. The subclass requests `_Basin__check`, which is absent. | **Add, incorrect receiver proof** |
| Two unrelated autouse fixtures | One calls the helper and another raises. Their relative order is not established by dependencies. | **Add for one declaration order, retain for the reverse** |
| Short circuit | The return statement starts but the edited right operand is never needed. | Add with statement-entry evidence only |

The private-name result is a reproducible unsupported positive. The autouse
result is an unstable assertion of delivery. A third result illustrates
the distinction between entry and expression coverage. None of these
examples authorizes a removal. The proofs are diagnostic here. They
must not be promoted as a general execution model.

## Scope of the observed data

Among recorded decisions the generic fixture route contributed only
the four new picks and three upgrades in `sem_merchant`. In both snapshots
`robokassa/merchant.py` 16 writes `self.__password`. This value is not read
by a different class before the changed namespace assignment on line 18.
The later use at 116 does not participate in the witness. Neither fixture
requires ordering two unrelated autouse providers. The terminal statement
is an unconditional dictionary assignment on the active constructor path.
The other positive routes use separate contracts. No generic addition or
upgrade was made on the 28 prospective projects. The review found no
reason to alter an individual recorded classification or deny any specific
withdrawal on these grounds.

## Reproduce the challenges

From the checkout root with the project environment installed, run the
following snippet. It passes literal source strings to the analyzer.
It never imports or runs those snippets.

```sh
.venv/bin/python - <<'PY'
from codeimpact.models import AnalysisRequest
from scripts.lifecycle_flow import prove

target = "def prepare():\n return 31\n"
valves = """class Valve:
 def __init__(self):
  self.__check = prepare
class Basin(Valve):
 def release(self):
  self.__check()
"""
fixture = """from pytest import fixture
from water import Basin
@fixture
def tap():
 return Basin()
def test_drop(tap):
 tap.release()
"""
imports = "from pytest import fixture\nfrom water import prepare\n"
fill = "@fixture(autouse=True)\ndef fill():\n prepare()\n"
drain = "@fixture(autouse=True)\ndef drain():\n raise ValueError\n"
empty = "def test_drop():\n pass\n"
check = "@fixture\ndef check():\n return prepare\ndef test_drop(check):\n check(False)\n"

for label, production, tests in [
    ("public", target + valves.replace("__check", "check"), fixture),
    ("private", target + valves, fixture),
    ("fill first", target, imports + fill + drain + empty),
    ("drain first", target, imports + drain + fill + empty),
    ("short circuit", "def prepare(active):\n return active and 31\n", imports + check),
]:
    pair = AnalysisRequest.model_validate({
        side: {"files": {"water.py": production.replace("31", number),
                         "test_flood.py": tests}}
        for side, number in [("base", "31"), ("head", "41")]
    })
    result = prove(pair, "test_flood.py::test_drop", "water.py::prepare")
    print(label, result["action"], result["reason"])
PY
```

A successor should qualify private fields by their declaring class or
decline them, require a dependency order or prove order independence,
and inspect the changed expression's control dependencies. Require
negative controls for each before evaluating any new sample. Do not
overwrite these receipts or call a later fix a prospective result.

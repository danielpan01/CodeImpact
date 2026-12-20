"""Authored private-call, reader and guard controls for the offline comparison."""

from codeimpact.models import AnalysisRequest

LIB = "clockwork.py"
TEST = "test_clock.py"
CALL = TEST + "::test_value"
BASE = """from __future__ import annotations
import typing
from typing import Any
def _step(x: typing.Any, *, count=1) -> typing.Any:
    return x + count
"""
HEAD = """from __future__ import annotations
TYPE_CHECKING = False
if TYPE_CHECKING:
    from typing import Any
def _step(x: Any, *, count=1) -> Any:
    return x + count
"""
CLIENT = """import clockwork as api
def test_value():
    assert api._step(4) == 5
"""
READERS = """import inspect
import typing
def test_annotations():
    assert api._step.__annotations__
def test_signature():
    assert inspect.signature(api._step)
def test_evaluated():
    assert typing.get_type_hints(api._step)
def test_binding():
    assert api.Any
def test_both():
    assert api._step(2) and typing.get_type_hints(api._step)
"""


def examples():
    cases = {}

    def add(name, base=BASE, head=HEAD, test=CLIENT, label="uncertain", *, extras=None):
        def files(source):
            return {"files": {LIB: source, TEST: test, **(extras or {})}}

        pair = AnalysisRequest(label=name, base=files(base), head=files(head))
        labels = {CALL: label}
        if test.endswith(READERS):
            for reader in ("annotations", "signature", "evaluated", "binding", "both"):
                labels[TEST + "::test_" + reader] = "affected"
        cases[name] = pair, labels

    add("ordinary", label="unaffected")
    add(
        "direct",
        test=CLIENT.replace("import clockwork as api", "from clockwork import _step as f").replace(
            "api._step", "f"
        ),
        label="unaffected",
    )
    add("readers", test=CLIENT + READERS, label="unaffected")
    add(
        "standard",
        head=HEAD.replace("TYPE_CHECKING = False", "from typing import TYPE_CHECKING"),
        label="unaffected",
    )
    add(
        "mixed",
        BASE + "def extra(): return 1\n",
        HEAD + "def extra(): return 2\n",
        CLIENT + "    assert api.extra() == 1\n",
        "affected",
    )
    add("body", head=HEAD.replace("x +", "x -"), label="affected")
    add("default", head=HEAD.replace("count=1", "count=2"), label="affected")
    add(
        "runtime",
        BASE.replace("return x", "return Any, x"),
        HEAD.replace("return x", "return Any, x"),
        label="affected",
    )
    add("real_guard", head=HEAD.replace("False", "True"))
    add("rebound", head=HEAD.replace("if TYPE", "TYPE_CHECKING = False\nif TYPE"))
    add(
        "shadowed",
        head=HEAD.replace("TYPE_CHECKING = False", "from flags import TYPE_CHECKING"),
        extras={"flags.py": "TYPE_CHECKING = True\n"},
    )
    add("local_typing", extras={"typing.py": "Any = object()\n"})
    add("base_shadow", base=BASE.replace("def _step", "typing = None\ndef _step"))
    add("head_shadow", head=HEAD.replace("def _step", "Any = int\ndef _step"))
    add("base_eager", base=BASE.split("\n", 1)[1])
    add("head_eager", head=HEAD.split("\n", 1)[1], label="affected")
    add(
        "initializer",
        BASE + "saved = _step.__annotations__\n",
        HEAD + "saved = _step.__annotations__\n",
    )
    add(
        "hint_at_import",
        test=CLIENT + "from typing import get_type_hints as read\nread(api._step)\n",
        label="affected",
    )
    add("escape", test=CLIENT + "    callback = api._step\n")
    add(
        "alias_read",
        test=CLIENT + "    fn = api._step\n    assert fn.__annotations__\n",
        label="affected",
    )
    add("mutated", test=CLIENT.replace("def test", "api._step = int\ndef test"))
    add("wildcard", test=CLIENT + "from clockwork import *\n")
    add("export", BASE + '__all__ = ["Any"]\n', HEAD + '__all__ = ["Any"]\n')
    add("decorator", *(s.replace("def _step", "@wrap\ndef _step") for s in (BASE, HEAD)))
    add(
        "runtime_class",
        BASE + "class Box: value = Any\n",
        HEAD + "class Box: value = Any\n",
        label="affected",
    )
    add("string_hint", test=CLIENT + "    key = 'api._step'\n")
    return cases

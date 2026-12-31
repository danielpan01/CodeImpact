"""Wrong claims that both sides of the sealed parent accept. The extension makes none of them.

The list is in datasets/operation-reach-v1/LIMITS.md. Each program is text and never runs.
`touched` holds the change. The word after the bar is what Python does, `neither` where the
answer depends on outside code.
"""

import contextlib
import re
from pathlib import Path

import pytest

HEAD = """import abc


def touched():
    return <1|2>


"""
TEST = "import lib\n\n\ndef test_it():\n    lib.work()\n"
PROGRAMS = """
+ validator without __get__ | reached
class Slot:
    def __set_name__(self, owner, name): self.name = name
    def __set__(self, obj, value): obj.__dict__[self.name] = value
class Box:
    size = Slot()
def work():
    b = Box(); b.size = 3
    if b.size == 3: touched()

+ validator without __get__ inverted | avoided
class Slot:
    def __set_name__(self, owner, name): self.name = name
    def __set__(self, obj, value): obj.__dict__[self.name] = value
class Box:
    size = Slot()
def work():
    b = Box(); b.size = 3
    if b.size != 3: touched()

+ only __delete__ write | reached
class Slot:
    def __get__(self, obj, kind): return 7
    def __delete__(self, obj): pass
class Box:
    size = Slot()
def work():
    try: Box().size = 3
    except AttributeError: touched()

+ outside descriptor | neither
import outside
class Box:
    size = outside.Field()
def work():
    b = Box()
    b.size = 3
    if b.size != 3: touched()

+ outside property | neither
import outside
class Box:
    @outside.prop
    def size(self): return 5
    def __init__(self): self.__dict__["size"] = 3
def work():
    if Box().size != 3: touched()

+ property mock | reached
from unittest import mock
class Box:
    size = 4
    def __init__(self): self.size = 3
def work():
    box = Box()
    with mock.patch.object(Box, "size", new_callable=mock.PropertyMock, return_value=5):
        if box.size == 5: touched()

+ class dict write | reached
class Box: size = 3
def work():
    try: Box.__dict__["size"] = 4
    except TypeError: touched()

+ type of an abc by attribute | avoided
class Box(abc.ABC): pass
def work():
    if Box.__class__ is type: touched()

+ type of an abc by attribute inverted | reached
class Box(abc.ABC): pass
def work():
    if Box.__class__ is not type: touched()

+ type of an abc by keyword | reached
class Box(metaclass=abc.ABCMeta): pass
def work():
    if type(Box) is abc.ABCMeta: touched()

+ patch of a name without a slot | reached
from unittest import mock
class Box:
    __slots__ = ()
    size = 1
def work():
    try:
        with mock.patch.object(Box(), "size", 3): pass
    except AttributeError: touched()

+ patch of an enumeration member | reached
import enum
from unittest import mock
class Color(enum.Enum):
    RED = 1
def work():
    try:
        with mock.patch.object(Color, "RED", 3): pass
    except AttributeError: touched()
"""


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def programs():
    for part in re.split(r"^\+ ", PROGRAMS, flags=re.M)[1:]:
        title, _, text = part.partition("\n")
        name, truth = title.split(" | ")
        yield pytest.param(truth.strip(), text, id=name)


def accepted(text, extended):
    """The claims for `test_it` that the producer makes and the second implementation confirms."""
    from scripts import (
        avoid_check,
        metaclass_avoid_check,
        metaclass_reach_check,
        metaclass_run,
        operation_bypass,
        operation_harness,
        operation_record,
        reach_check,
    )

    texts = [re.sub(r"<(1)\|(2)>", rf"\{side}", HEAD) + text for side in (1, 2)]
    base, head = ({"lib.py": lib, "test_lib.py": TEST} for lib in texts)
    given = tuple(map(operation_record.digest, (base, head))), "test_lib.py::test_it"
    with metaclass_run.extended() if extended else contextlib.nullcontext():
        worlds = operation_harness.worlds(base, head)
        proof, _ = operation_harness.prove(worlds, "test_lib.py", "test_it")
        verdict = operation_bypass.clear(worlds, "test_lib.py", "test_it")
    reach, avoid = reach_check, avoid_check
    if extended:
        reach, avoid = metaclass_reach_check, metaclass_avoid_check
    out = set()
    if proof is not None:
        record = operation_record.reach(*given, proof)
        out |= {"reached"} if reach.check(base, head, record) is None else set()
    if not verdict.failed:
        record = operation_record.avoid(*given, verdict)
        out |= {"avoided"} if avoid.check(base, head, record) is None else set()
    return out


@pytest.mark.parametrize(("truth", "text"), list(programs()))
def test_the_parent_accepts_the_wrong_claim_and_the_extension_does_not(truth, text):
    assert accepted(text, extended=False) - {truth}
    assert not accepted(text, extended=True) - {truth}

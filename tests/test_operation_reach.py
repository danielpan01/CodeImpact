"""Authored base and head pairs with a hand-derived answer. A scenario is text and never runs."""

import re
from pathlib import Path

import pytest

EDIT = re.compile(r"<<(.*?)=>(.*?)>>", re.S)
LEVEL = ("1", "2")

# Open entries of the defect lists. A case that shows one names it in brackets after its title and
# has to fail until the fix. Then the bracket goes away.
DEFECTS = {
    "R18": "merged arms lose the values that both of them bind",
}


def unresolved(number):
    return pytest.mark.xfail(strict=True, reason=f"{number}: {DEFECTS[number]}")


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def revisions(text):
    """Both snapshots of one text. `=== path` opens a file and `<<old=>new>>` is an edit."""
    files = [part.split("\n", 1) for part in re.split(r"^=== ", text, flags=re.M)[1:]]
    return [{path: EDIT.sub(rf"\{side}", body) for path, body in files} for side in (1, 2)]


def cut(text, span):
    line, start, last, end = span
    rows = text.encode().splitlines(keepends=True)[line - 1 : last]
    rows[-1] = rows[-1][:end]
    rows[0] = rows[0][start:]
    return b"".join(rows).decode()


def reach(text, name="test_dock"):
    """Tier and changed operations of the proof in base and in head. None without a proof."""
    from scripts.operation_harness import prove, worlds

    sides = revisions(text)
    proof, reason = prove(worlds(*sides), "test_dock.py", name)
    if proof is None:
        assert not re.match("internal|unresolved test|test file", reason)
        return None
    runs = [list(proof[side].values()) for side in ("base", "head")]
    marks = [{run.mark for run in side if run.outcome == "reached"} for side in runs]
    assert {m.hunk for m in marks[0]} == {m.hunk for m in marks[1]}
    aside = any(run.outcome != "reached" for side in runs for run in side)
    texts = [
        {cut(files[m.path], m.span) for m in side} for files, side in zip(sides, marks, strict=True)
    ]
    return "conditional" if aside else "confirmed", *texts


def check(text, tier, operation=LEVEL):
    name = "Shared.test_dock" if "class Shared" in text else "test_dock"
    assert reach(text, name) == (tier and (tier, *({part} for part in operation)))


def cases(table):
    """`+ name` has to be proved, `~ name` with a script set aside, `- name` not at all."""
    found = []
    for part in re.split(r"^(?=[-+~] )", table, flags=re.M)[1:]:
        title, text = part.split("\n", 1)
        name, _, number = title[2:].rstrip("]").partition(" [")
        tier = {"+": "confirmed", "~": "conditional"}.get(title[0])
        marks = unresolved(number) if number else ()
        found.append(pytest.param(text, tier, id=name.replace(" ", "-"), marks=marks))
    return found


# Decorators. The edit adds an operand to the policy of an inherited wrapper and a marker below it.

POLICY = (
    "isinstance(fault, self.catch)",
    'isinstance(fault, self.catch) and not hasattr(fault, "noted")',
)
WATCH = """=== harbor/__init__.py
from harbor.watch import Relay, Rescue, rescue
=== harbor/watch.py
from functools import wraps


class Relay:
    def carry(self, job, *cargo, **notes):
        return job(*cargo, **notes)

    def __call__(self, job):
        @wraps(job)
        def shell(*cargo, **notes):
            return self.carry(job, *cargo, **notes)

        return shell


class Tagged(Relay):
    def __init__(self, label):
        self.label = label

    def carry(self, job, *cargo, **notes):
        return super().carry(job, *cargo, **notes)


class Rescue(Tagged):
    def __init__(self, label="rescue", catch=None, again=True):
        super().__init__(label)
        self.catch = Exception if catch is None else catch
        self.again = again
        self.slips = []

    def carry(self, job, *cargo, **notes):
        try:
            return super().carry(job, *cargo, **notes)
        except BaseException as fault:
            self.settle(job, fault)

    def settle(self, job, fault):
        if isinstance(fault, self.catch)<<=> and not hasattr(fault, "noted")>>:
            self.slips.append(job.__name__)
            <<=>fault.noted = True>>
        if self.again:
            raise


def rescue(job=None, **options):
    keeper = Rescue(**options)
    return keeper if job is None else keeper(job)
=== test_dock.py
import os
from contextlib import suppress
from functools import partial

import pytest
from pytest import raises

import harbor
from harbor import Relay, Rescue, rescue


def tow(weight, rope):
    return weight + rope


def calm(weight, rope):
    return (weight, rope)


"""

APPLICATION = """
+ factory application
def test_dock():
    guarded = Rescue()(tow)
    with raises(TypeError):
        guarded(4, "hemp")
+ decorator syntax
@Rescue()
def lift(weight, rope):
    return weight + rope

def test_dock():
    with raises(TypeError):
        lift(4, "hemp")
+ bare decorator function
@rescue
def lift(weight, rope):
    return weight + rope

def test_dock():
    with raises(TypeError):
        lift(4, "hemp")
+ chained aliases
def test_dock():
    maker = Rescue
    wrap = maker(label="winch", catch=TypeError)
    guarded = wrap(tow)
    again = guarded
    with raises(TypeError):
        again(4, "hemp")
+ decorated method
class Crane:
    @Rescue()
    def lift(self, rope):
        return 4 + rope

def test_dock():
    with raises(TypeError):
        Crane().lift("hemp")
+ wrapper taken from a registry
CREW = []

def enlist(job):
    CREW.append(rescue(job))
    return job

@enlist
def lift(weight, rope):
    return weight + rope

def test_dock():
    with raises(TypeError):
        CREW[0](4, "hemp")
- registration without application
CREW = []

def enlist(job):
    CREW.append(rescue(job))
    return job

@enlist
def lift(weight, rope):
    return weight + rope

def test_dock():
    with raises(TypeError):
        lift(4, "hemp")
- factory without application
def test_dock():
    keeper = Rescue()
    with raises(TypeError):
        tow(4, "hemp")
- decoration without invocation
def test_dock():
    guarded = Rescue()(tow)
    assert guarded.__name__ == "tow"
- successful call
def test_dock():
    guarded = Rescue()(tow)
    assert guarded(4, 5) == 9
- original reached through the wrapped attribute
def test_dock():
    guarded = Rescue()(tow)
    with raises(TypeError):
        guarded.__wrapped__(4, "hemp")
- statement after the failing one
def test_dock():
    guarded = Rescue()(tow)
    with raises(TypeError):
        tow(4, "hemp")
        guarded(4, "hemp")
- evaluation failure in an argument
def test_dock():
    guarded = Rescue()(tow)
    with raises(TypeError):
        guarded(4 + "hemp", 5)
"""

BINDING = """
+ unpacked literals
def test_dock():
    cargo, notes = [4], {"rope": "hemp"}
    with raises(TypeError):
        Rescue()(tow)(*cargo, **notes)
+ argument rejected by the wrapped function
def test_dock():
    with raises(TypeError):
        Rescue()(tow)(4)
- argument rejected by the runner
def test_dock():
    with raises(TypeError):
        Rescue()(tow)(4, "hemp", job=tow)
- argument rejected by the wrapper
class Strict(Rescue):
    def __call__(self, job):
        def shell(weight):
            return self.carry(job, weight)

        return shell

def test_dock():
    with raises(TypeError):
        Strict()(tow)(4, "hemp")
- dynamic positional arguments
def test_dock():
    cargo = os.environ.get("CARGO", "").split()
    Rescue(again=False)(tow)(*cargo)
- dynamic keyword arguments
def test_dock():
    notes = dict(os.environ)
    Rescue(again=False)(tow)(**notes)
~ unknown text may fail
def test_dock():
    rope = os.environ.get("ROPE", "hemp")
    with raises(TypeError):
        Rescue()(tow)(4, rope)
"""

CLASSES = """
+ two delegating overrides
class Outer(Rescue):
    def carry(self, job, *cargo, **notes):
        return super().carry(job, *cargo, **notes)

class Outermost(Outer):
    def carry(self, job, *cargo, **notes):
        return super().carry(job, *cargo, **notes)

def test_dock():
    with raises(TypeError):
        Outermost()(tow)(4, "hemp")
- overridden call operator
class Loose(Rescue):
    def __call__(self, job):
        return job

def test_dock():
    with raises(TypeError):
        Loose()(tow)(4, "hemp")
- override without the handler
class Loose(Rescue):
    def carry(self, job, *cargo, **notes):
        return job(*cargo, **notes)

def test_dock():
    with raises(TypeError):
        Loose()(tow)(4, "hemp")
- super that starts past the handler
class Loose(Rescue):
    def carry(self, job, *cargo, **notes):
        return super(Rescue, self).carry(job, *cargo, **notes)

def test_dock():
    with raises(TypeError):
        Loose()(tow)(4, "hemp")
- invalid super without a class cell
def carry(self, job, *cargo, **notes):
    return super().carry(job, *cargo, **notes)

class Loose(Rescue):
    pass

Loose.carry = carry

def test_dock():
    with raises(RuntimeError):
        Loose()(tow)(4, "hemp")
- invalid super with a foreign class
class Buoy:
    pass

class Loose(Rescue):
    def carry(self, job, *cargo, **notes):
        return super(Buoy, self).carry(job, *cargo, **notes)

def test_dock():
    with raises(TypeError):
        Loose()(tow)(4, "hemp")
+ multiple inheritance with a mixin behind
class Direct(Relay):
    def carry(self, job, *cargo, **notes):
        return job(*cargo, **notes)

class Firm(Rescue, Direct):
    pass

def test_dock():
    with raises(TypeError):
        Firm()(tow)(4, "hemp")
- multiple inheritance with a mixin in front
class Direct(Relay):
    def carry(self, job, *cargo, **notes):
        return job(*cargo, **notes)

class Slack(Direct, Rescue):
    pass

def test_dock():
    with raises(TypeError):
        Slack()(tow)(4, "hemp")
- multiple inheritance with a swallowing mixin
class Muffle(Relay):
    def carry(self, job, *cargo, **notes):
        try:
            return super().carry(job, *cargo, **notes)
        except TypeError:
            return None

class Firm(Rescue, Muffle):
    pass

def test_dock():
    assert Firm()(tow)(4, "hemp") is None
"""

ATTRIBUTES = """
+ attribute on another instance
def test_dock():
    other, keeper = Rescue(), Rescue()
    other.settle = lambda job, fault: None
    with raises(TypeError):
        keeper(tow)(4, "hemp")
- instance attribute hides the runner
def test_dock():
    keeper = Rescue()
    keeper.carry = lambda job, *cargo, **notes: None
    assert keeper(tow)(4, "hemp") is None
- instance attribute hides the settling method
def test_dock():
    keeper = Rescue()
    keeper.settle = lambda job, fault: None
    assert keeper(tow)(4, "hemp") is None
+ implicit call ignores the instance
def test_dock():
    keeper = Rescue()
    keeper.__call__ = lambda job: job
    with raises(TypeError):
        keeper(tow)(4, "hemp")
- explicit call reads the instance
def test_dock():
    keeper = Rescue()
    keeper.__call__ = lambda job: job
    with raises(TypeError):
        keeper.__call__(tow)(4, "hemp")
- property intercepts the method
class Muted(Rescue):
    @property
    def settle(self):
        return lambda job, fault: None

def test_dock():
    assert Muted()(tow)(4, "hemp") is None
+ data descriptor outranks the instance
class Valve:
    def __get__(self, keeper, kind):
        return partial(Rescue.settle, keeper)

    def __set__(self, keeper, value):
        pass

class Piped(Rescue):
    settle = Valve()

def test_dock():
    keeper = Piped()
    keeper.settle = lambda job, fault: None
    with raises(TypeError):
        keeper(tow)(4, "hemp")
- plain descriptor yields to the instance
class Valve:
    def __get__(self, keeper, kind):
        return partial(Rescue.settle, keeper)

class Piped(Rescue):
    settle = Valve()

def test_dock():
    keeper = Piped()
    keeper.settle = lambda job, fault: None
    assert keeper(tow)(4, "hemp") is None
"""

ALIASES = """
+ name rebound after wrapping
def test_dock():
    job = tow
    guarded = Rescue()(job)
    job = calm
    with raises(TypeError):
        guarded(4, "hemp")
- class method replaced after wrapping
def test_dock(monkeypatch):
    guarded = Rescue()(tow)
    monkeypatch.setattr(Rescue, "carry", Relay.carry)
    with raises(TypeError):
        guarded(4, "hemp")
- patched module attribute
def test_dock(monkeypatch):
    monkeypatch.setattr(harbor, "Rescue", Relay)
    with raises(TypeError):
        harbor.Rescue()(tow)(4, "hemp")
+ patched module attribute after the import
def test_dock(monkeypatch):
    monkeypatch.setattr(harbor, "Rescue", Relay)
    with raises(TypeError):
        Rescue()(tow)(4, "hemp")
- patch context has ended
def test_dock(monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(harbor, "Relay", Rescue)
    with raises(TypeError):
        harbor.Relay()(tow)(4, "hemp")
- ambiguous alias
def test_dock():
    maker = Rescue if os.environ.get("HARBOR") else Relay
    with raises(TypeError):
        maker()(tow)(4, "hemp")
- late bound loop variable
def test_dock():
    makers = []
    for kind in (Rescue, Relay):
        makers.append(lambda job: kind()(job))
    with raises(TypeError):
        makers[0](tow)(4, "hemp")
+ loop value captured by a default
def test_dock():
    makers = []
    for kind in (Rescue, Relay):
        makers.append(lambda job, kind=kind: kind()(job))
    with raises(TypeError):
        makers[0](tow)(4, "hemp")
"""

DELIVERY = """
+ nonmatching exception reaches the first condition
def test_dock():
    with raises(TypeError):
        Rescue(catch=KeyError)(tow)(4, "hemp")
- swallowed below the handler
def mute(job):
    def shell(*cargo):
        try:
            return job(*cargo)
        except TypeError:
            return None

    return shell

def test_dock():
    assert Rescue()(mute(tow))(4, "hemp") is None
+ swallowed above the handler
def mute(job):
    def shell(*cargo):
        try:
            return job(*cargo)
        except TypeError:
            return None

    return shell

def test_dock():
    assert mute(Rescue()(tow))(4, "hemp") is None
- nested wrappers and the outer one stops
def gate(job):
    def shell(*cargo):
        if len(cargo) > 1:
            return None
        return job(*cargo)

    return shell

def test_dock():
    assert gate(Rescue()(tow))(4, "hemp") is None
- unknown context manager
import portvendor

def lift(weight, rope):
    with portvendor.session():
        return weight + rope

def test_dock():
    Rescue(again=False)(lift)(4, "hemp")
- suppressing manager
def lift(weight, rope):
    with suppress(TypeError):
        return weight + rope

def test_dock():
    assert Rescue()(lift)(4, "hemp") is None
+ manager for another type
def lift(weight, rope):
    with suppress(KeyError):
        return weight + rope

def test_dock():
    with raises(TypeError):
        Rescue()(lift)(4, "hemp")
- exit method returns text
class Dampen:
    def __enter__(self):
        return self

    def __exit__(self, kind, fault, trace):
        return "done"

def lift(weight, rope):
    with Dampen():
        return weight + rope

def test_dock():
    assert Rescue()(lift)(4, "hemp") is None
- coroutine never awaited
async def lift(weight, rope):
    return weight + rope

def test_dock():
    Rescue()(lift)(4, "hemp").close()
- generator advanced outside
def lift(weight, rope):
    yield weight + rope

def test_dock():
    stream = Rescue()(lift)(4, "hemp")
    with raises(TypeError):
        next(stream)
+ generator consumed inside
def lift(weight, rope):
    yield weight + rope

def drain(weight, rope):
    return list(lift(weight, rope))

def test_dock():
    with raises(TypeError):
        Rescue()(drain)(4, "hemp")
"""

ROWS = """
- one undecided branch
def test_dock():
    if os.environ.get("HARBOR"):
        with raises(TypeError):
            Rescue()(tow)(4, "hemp")
+ both branches arrive [R18]
def test_dock():
    if os.environ.get("HARBOR"):
        rope = "hemp"
    else:
        rope = "jute"
    with raises(TypeError):
        Rescue()(tow)(4, rope)
~ failing branch set aside
def test_dock():
    if os.environ.get("HARBOR"):
        raise RuntimeError("closed")
    with raises(TypeError):
        Rescue()(tow)(4, "hemp")
- failing branch of a test that may fail
@pytest.mark.xfail(raises=RuntimeError)
def test_dock():
    if os.environ.get("HARBOR"):
        raise RuntimeError("closed")
    with raises(TypeError):
        Rescue()(tow)(4, "hemp")
- expected failure that does not run
@pytest.mark.xfail(run=False)
def test_dock():
    with raises(TypeError):
        Rescue()(tow)(4, "hemp")
+ one row of two
@pytest.mark.parametrize("rope", [5, "hemp"])
def test_dock(rope):
    Rescue(again=False)(tow)(4, rope)
- row hidden by a bare skip mark
@pytest.mark.parametrize("rope", [5, pytest.param("hemp", marks=pytest.mark.skip)])
def test_dock(rope):
    Rescue(again=False)(tow)(4, rope)
+ second inheriting owner
class Shared:
    maker = Relay

    def test_dock(self):
        with raises(TypeError):
            self.maker()(tow)(4, "hemp")

class TestOpen(Shared):
    pass

class TestShut(Shared):
    maker = Rescue
- second owner overrides the test
class Shared:
    maker = Relay

    def test_dock(self):
        with raises(TypeError):
            self.maker()(tow)(4, "hemp")

class TestOpen(Shared):
    pass

class TestShut(Shared):
    maker = Rescue

    def test_dock(self):
        pass
"""


@pytest.mark.parametrize(
    "text,tier",
    cases(APPLICATION + BINDING + CLASSES + ATTRIBUTES + ALIASES + DELIVERY + ROWS),
)
def test_policy_of_an_inherited_wrapper(text, tier):
    check(WATCH + text, tier, POLICY)


# Smaller subjects. A case holds the changed library, a dashed line and the unchanged test.

GEAR = """=== gear.py
from functools import wraps


def note(fault, level=0):
    return None


def tow(weight, rope):
    return weight + rope


def calm(*cargo):
    return cargo


def burst(*cargo):
    raise KeyError(*cargo)


"""
DOCK = """=== test_dock.py
import gear
from pytest import raises


"""


def geared(text):
    library, test = text.split("---\n")
    return GEAR + library + DOCK + test


SHELL = """def shell(*cargo):
        try:
            return job(*cargo)
        except TypeError as fault:
            note(fault, <<1=>2>>)
            raise"""

CLOSURES = """
+ returned nested callable
def keep(job):
    SHELL

    return shell
---
def test_dock():
    with raises(TypeError):
        gear.keep(gear.tow)(4, "hemp")
- captured name rebound to a harmless function
def keep(job):
    SHELL

    job = calm
    return shell
---
def test_dock():
    assert gear.keep(gear.tow)(4, "hemp") == (4, "hemp")
- wrapped function replaced before the call
def keep(job):
    SHELL

    def swap(other):
        nonlocal job
        job = other

    shell.swap = swap
    return shell
---
def test_dock():
    guarded = gear.keep(gear.tow)
    guarded.swap(gear.calm)
    assert guarded(4, "hemp") == (4, "hemp")
- wraps copies the muting attribute
def keep(job):
    SHELL

    @wraps(job)
    def outer(*cargo):
        return None if getattr(outer, "muted", False) else shell(*cargo)

    return outer
---
def test_dock():
    def lift(weight, rope):
        return weight + rope

    lift.muted = True
    assert gear.keep(lift)(4, "hemp") is None
+ attribute set after wraps
def keep(job):
    SHELL

    @wraps(job)
    def outer(*cargo):
        return None if getattr(outer, "muted", False) else shell(*cargo)

    return outer
---
def test_dock():
    def lift(weight, rope):
        return weight + rope

    guarded = gear.keep(lift)
    lift.muted = True
    with raises(TypeError):
        guarded(4, "hemp")
""".replace("SHELL", SHELL)

KINDS = """def shield(job, *cargo, kinds=(ValueError, TypeError)):
    try:
        return job(*cargo)
    except kinds as fault:
        note(fault, <<1=>2>>)
        raise"""

HANDLERS = """
+ default handler types
KINDS
---
def test_dock():
    with raises(TypeError):
        gear.shield(gear.tow, 4, "hemp")
+ explicit parent type
KINDS
---
def test_dock():
    with raises(KeyError):
        gear.shield(gear.burst, kinds=LookupError)
- mismatched exception type
KINDS
---
def fail():
    raise LookupError("rope")

def test_dock():
    with raises(LookupError):
        gear.shield(fail, kinds=KeyError)
- explicit empty tuple
KINDS
---
def test_dock():
    with raises(TypeError):
        gear.shield(gear.tow, 4, "hemp", kinds=())
- earlier clause reraises
def shield(job):
    try:
        return job()
    except LookupError:
        raise
    except KeyError as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    with raises(KeyError):
        gear.shield(gear.burst)
- sibling clause raises the handled type
def shield(job):
    try:
        return job()
    except KeyError:
        raise ValueError("late")
    except ValueError as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    with raises(ValueError):
        gear.shield(gear.burst)
- list instead of a handler type
def shield(job):
    try:
        return job()
    except [KeyError] as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    with raises(TypeError):
        gear.shield(gear.burst)
- error number selects a subclass
def shield():
    try:
        raise OSError(2, "rope")
    except FileNotFoundError:
        return 0
    except OSError as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    assert gear.shield() == 0
- else clause is not protected
def shield(job):
    try:
        ready = True
    except KeyError as fault:
        note(fault, <<1=>2>>)
    else:
        return job()
---
def test_dock():
    with raises(KeyError):
        gear.shield(gear.burst)
- finally that returns
def inner(job):
    try:
        return job()
    finally:
        return None

def shield(job):
    try:
        return inner(job)
    except KeyError as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    assert gear.shield(gear.burst) is None
+ finally that only cleans up
def inner(job):
    try:
        return job()
    finally:
        note(None)

def shield(job):
    try:
        return inner(job)
    except KeyError as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    gear.shield(gear.burst)
- reraise passes the statement
def shield(job):
    try:
        return job("rope")
    except KeyError as fault:
        if fault.args:
            raise
        note(fault, <<1=>2>>)
---
def test_dock():
    with raises(KeyError):
        gear.shield(gear.burst)
+ no arguments and no reraise
def shield(job):
    try:
        return job()
    except KeyError as fault:
        if fault.args:
            raise
        note(fault, <<1=>2>>)
---
def test_dock():
    gear.shield(gear.burst)
- handler name is gone afterwards
def shield(job):
    try:
        return job()
    except KeyError as fault:
        pass
    note(fault, <<1=>2>>)
---
def test_dock():
    with raises(NameError):
        gear.shield(gear.burst)
- evaluation failure before the protected call
def shield(job, *cargo):
    size = len(cargo[0])
    try:
        return job(*cargo)
    except TypeError as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    with raises(TypeError):
        gear.shield(gear.tow, 4, "hemp")
- exception class rejects its arguments
class Snag(Exception):
    def __init__(self, code, text):
        self.code = code

def shield():
    try:
        raise Snag("rope")
    except Snag as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    with raises(TypeError):
        gear.shield()
""".replace("KINDS", KINDS)

BOUNDS = """
- cycle of calls
def spin(turns):
    return spin(turns + 1)

def shield():
    try:
        return spin(0)
    except KeyError as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    with raises(RecursionError):
        gear.shield()
+ recursion that ends
def sink(depth):
    if depth == 0:
        raise KeyError("rope")
    return sink(depth - 1)

def shield(depth):
    try:
        return sink(depth)
    except KeyError as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    gear.shield(3)
- loop without an end
def shield(ready):
    while ready:
        note(None)
    note(None, <<1=>2>>)
---
def test_dock():
    gear.shield(True)
- loop over the limit
def shield(turns):
    total = 0
    for turn in range(turns):
        total += turn % 3
    if total < 0:
        note(None, <<1=>2>>)
---
def test_dock():
    gear.shield(5_000)
+ loop within the limit
def shield(turns):
    total = 0
    for turn in range(turns):
        total += turn % 3
    if total == 3:
        note(None, <<1=>2>>)
---
def test_dock():
    gear.shield(3)
- generator never advanced
def stream(job):
    try:
        yield job()
    except KeyError as fault:
        note(fault, <<1=>2>>)
        raise
---
def test_dock():
    assert gear.stream(gear.burst) is not None
+ generator advanced once
def stream(job):
    try:
        yield job()
    except KeyError as fault:
        note(fault, <<1=>2>>)
        raise
---
def test_dock():
    with raises(KeyError):
        next(gear.stream(gear.burst))
- stop raised inside a generator
def dry():
    raise StopIteration
    yield

def shield():
    try:
        return next(dry())
    except StopIteration as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    with raises(RuntimeError):
        gear.shield()
"""

VALUES = """
- equality of a text enum
from enum import Enum

class Hue(str, Enum):
    RED = "red"

def shield(hue):
    if hue != "red":
        note(None, <<1=>2>>)
---
def test_dock():
    gear.shield(gear.Hue.RED)
- private name of a subclass
class Latch:
    def __init__(self):
        self.__open = False

    def pull(self):
        if self.__open:
            note(None, <<1=>2>>)

class Loose(Latch):
    def __init__(self):
        super().__init__()
        self.__open = True
---
def test_dock():
    gear.Loose().pull()
- surplus argument for a plain class
class Boat:
    def run(self):
        note(None, <<1=>2>>)
---
def test_dock():
    with raises(TypeError):
        gear.Boat(3).run()
- deleted method falls back to the parent
class Boat:
    def run(self):
        return 0

class Tug(Boat):
    def run(self):
        note(None, <<1=>2>>)
---
def test_dock():
    del gear.Tug.run
    assert gear.Tug().run() == 0
- nothing to pop from an empty set
def shield():
    set().pop()
    note(None, <<1=>2>>)
---
def test_dock():
    with raises(KeyError):
        gear.shield()
- order of a set decides
def shield():
    for item in {"rope", "hemp"}:
        if item == "rope":
            note(None, <<1=>2>>)
        return item
---
def test_dock():
    assert gear.shield()
- minor release decides
import sys

def shield():
    if sys.version_info >= (3, 11):
        note(None, <<1=>2>>)
---
def test_dock():
    gear.shield()
- undecided assertion that the test expects to fail
def shield():
    note(None, <<1=>2>>)
---
import os

def test_dock():
    with raises(AssertionError):
        assert os.environ.get("HARBOR") == "open"
        gear.shield()
        assert 0
- conversion error that the test expects
def shield(text):
    size = int(text)
    note(None, <<1=>2>>)
---
import os

def test_dock():
    with raises(ValueError):
        gear.shield(os.environ.get("HARBOR", "x"))
"""

# One revision has a clause, a definition or an operand that the other one lacks.

CLAUSE = """def shield(job):
    try:
        return job()
    except LookupError:
        return 0
    <<=>except TypeError: return 1>>
"""
OVERRIDE = """class Boat:
    def carry(self, job):
        return job()

class Tug(Boat):
    label = "tug"
    <<=>def carry(self, job): return 1>>

class Raft(Tug):
    def carry(self, job):
        return 0
"""

SIDES = f"""
- earlier clause takes the exception
{CLAUSE}
---
def test_dock():
    assert gear.shield(gear.burst) == 0
- no exception for the added clause
{CLAUSE}
---
def test_dock():
    assert gear.shield(gear.calm) == ()
- receiver with a nearer override
{OVERRIDE}
---
def test_dock():
    assert gear.Raft().carry(gear.burst) == 0
- parent method named directly
{OVERRIDE}
---
def test_dock():
    with raises(KeyError):
        gear.Boat.carry(gear.Tug(), gear.burst)
"""

OPERATIONS = """
+ omitted argument reads the default
def wait(turns=<<1=>2>>):
    return turns
---
def test_dock():
    assert gear.wait() > 0
- explicit argument replaces the default
def wait(turns=<<1=>2>>):
    return turns
---
def test_dock():
    assert gear.wait(turns=5) == 5
- constant never read
LIMIT = <<1=>2>>

def over(size):
    return size > LIMIT
---
def test_dock():
    assert gear.note(None) is None
- constant replaced before the read
LIMIT = <<1=>2>>

def over(size):
    return size > LIMIT
---
def test_dock():
    gear.LIMIT = 5
    assert gear.over(9)
- class default behind an instance value
class Boat:
    size = <<1=>2>>

    def __init__(self):
        self.size = 5
---
def test_dock():
    assert gear.Boat().size == 5
- docstring edit
def wait():
    '''<<Short=>Long>> pause.'''
    return 3
---
def test_dock():
    assert gear.wait() == 3
- message of a passing assertion
def wait(turns):
    assert turns > 0, <<"short"=>"none">>
    return turns
---
def test_dock():
    assert gear.wait(3) == 3
- nested function never called
def wait():
    def inner():
        return <<1=>2>>

    return inner
---
def test_dock():
    assert gear.wait()
- method of a local class
def wait():
    class Inner:
        def run(self):
            return <<1=>2>>

    return Inner
---
def test_dock():
    assert gear.wait()
- unused branch in another form
def wait(quiet, turns):
    return 0 if quiet else <<1=>turns>>
---
def test_dock():
    assert gear.wait(True, 5) == 0
- element over nothing in another form
def wait(items):
    return [<<item=>item.name>> for item in items]
---
def test_dock():
    assert gear.wait([]) == []
+ assigned value comes before the target
def wait(slots):
    slots[slots["key"]] = <<1=>2>>
---
def test_dock():
    with raises(KeyError):
        gear.wait({})
- subscript target after a failing value
def wait(job, slots):
    slots[<<1=>2>>] = job()
---
def test_dock():
    with raises(KeyError):
        gear.wait(gear.burst, {})
- augmented target comes before the value
def wait(slots):
    slots["key"] += <<1=>2>>
---
def test_dock():
    with raises(KeyError):
        gear.wait({})
+ setter runs and the setter changed
class Boat:
    @property
    def size(self):
        return 3

    @size.setter
    def size(self, value):
        note(value, <<1=>2>>)
---
def test_dock():
    gear.Boat().size = 5
- getter runs and the setter changed
class Boat:
    @property
    def size(self):
        return 3

    @size.setter
    def size(self, value):
        note(value, <<1=>2>>)
---
def test_dock():
    assert gear.Boat().size == 3
- fallback definition that is not used
try:
    import json

    def wait(item):
        return 0
except ImportError:
    def wait(item):
        return <<1=>2>>
---
def test_dock():
    assert gear.wait(None) == 0
"""

SPELLING = """
+ composed letters name one function
def ﬁx(job):
    try:
        return job()
    except KeyError as fault:
        note(fault, <<1=>2>>)
---
def test_dock():
    gear.fix(gear.burst)
- two spellings of one identifier
def wait():
    µ = 3
    return <<µ=>μ>>
---
def test_dock():
    assert gear.wait() == 3
"""


@pytest.mark.parametrize("text,tier", cases(CLOSURES + HANDLERS + BOUNDS + VALUES))
def test_delivery_to_a_changed_operand(text, tier):
    check(geared(text), tier)


@pytest.mark.parametrize("text,tier", cases(SIDES + OPERATIONS + SPELLING))
def test_right_boundary_of_an_edit(text, tier):
    check(geared(text), tier)


@pytest.mark.parametrize(
    "text,old,new",
    [
        pytest.param(
            f"{CLAUSE}---\ndef test_dock():\n"
            '    with raises(TypeError):\n        gear.shield(lambda: gear.tow(4, "hemp"))\n',
            "",
            "except TypeError: return 1",
            id="exception-passes-an-added-clause",
        ),
        pytest.param(
            f"{OVERRIDE}---\ndef test_dock():\n"
            "    with raises(KeyError):\n        gear.Tug().carry(gear.burst)\n",
            "",
            "def carry(self, job): return 1",
            id="lookup-passes-an-added-override",
        ),
        pytest.param(
            "LIMIT = <<1=>2>>\n\n\ndef over(size):\n    return size > LIMIT\n"
            "---\ndef test_dock():\n    assert gear.over(9)\n",
            "LIMIT = 1",
            "LIMIT = 2",
            id="function-reads-a-changed-constant",
        ),
        pytest.param(
            "def wait(quiet):\n    if quiet:\n        return 0\n    <<note(None, 1)=>>>\n"
            "    return 1\n---\ndef test_dock():\n    assert gear.wait(False) == 1\n",
            "note(None, 1)",
            "",
            id="place-of-a-removed-statement",
        ),
    ],
)
def test_change_that_exists_on_one_side(text, old, new):
    check(geared(text), "confirmed", (old, new))


IMPORTS = """
+ renamed through two packages
from .watch import run as launch
=== port/__init__.py
from harbor import launch as start
---
from port import start as run
+ star export
from .loose import run
from .watch import *
---
from harbor import run
- star export limited by a list
from .loose import run
from .watch import *
=== harbor/watch.py
__all__ = ["other"]


def other():
    return None


def run(job):
    try:
        return job()
    except KeyError:
        return <<1=>2>>
---
from harbor import run
- competing imports and the later one wins
from .watch import run
from .loose import run
---
from harbor import run
- optional outside module
try:
    from swiftport import run
except ImportError:
    from .watch import run
---
from harbor import run
- optional local module
try:
    from swiftport import run
except ImportError:
    from .watch import run
=== swiftport.py
def run(job):
    return 0
---
from harbor import run
- missing name in a captured module
try:
    from .loose import halt
    from .watch import run
except ImportError:
    from .loose import run
---
from harbor import run
- attribute wins over the submodule
from .loose import run as watch
---
from harbor import watch as run
- absolute import of a namesake
from watch import run
=== watch.py
def run(job):
    return 0
---
from harbor import run
- cycle of imports
=== harbor/watch.py
from .crew import SIZE


def run(job):
    try:
        return job()
    except KeyError:
        return <<1=>2>>
=== harbor/crew.py
from .watch import run

SIZE = 1
---
from harbor.watch import run
- two owners of one module name
from crew import run
=== crew.py
def run(job):
    try:
        return job()
    except KeyError:
        return <<1=>2>>
=== src/crew.py
def run(job):
    return 0
---
from harbor import run
"""


@pytest.mark.parametrize("text,tier", cases(IMPORTS))
def test_name_through_a_package(text, tier):
    package, test = text.split("---\n")
    library = """=== harbor/watch.py
def run(job):
    try:
        return job()
    except KeyError:
        return <<1=>2>>
=== harbor/loose.py
def run(job):
    return 0
=== harbor/__init__.py
"""
    call = '\n\ndef burst():\n    raise KeyError("rope")\n\n\ndef test_dock():\n    run(burst)\n'
    check(f"{library}{package}=== test_dock.py\n{test}{call}", tier)


# One edit moves through a handler. A run lists the places that it evaluates, in order.

KEEPER = """=== gear.py
class Keeper:
    def __init__(self, catch, again):
        self.catch = catch
        self.again = again
        self.notes = []

    def run(self, job):
        try:
            value = job()
            self.notes.append("sent")
        except Exception as fault:
            self.settle(fault)
        else:
            return value
        finally:
            self.notes.append("done")
        return None

    def settle(self, fault):
        if isinstance(fault, self.catch) and not hasattr(fault, "noted"):
            self.notes.append("caught")
        if self.again:
            raise fault
        self.notes.append("kept")


def burst():
    raise KeyError("rope")


def marked():
    snag = KeyError("rope")
    snag.noted = True
    raise snag


def calm():
    return 3


def leave():
    raise SystemExit(3)
"""
CLAUSE_TYPE = "except {} as fault:\n            self.settle(fault)"
PLACES = {
    # place: (old text, new text, operation in base, operation in head)
    "sent": ('"sent"', '"posted"', '"sent"', '"posted"'),
    "type": (
        "except Exception",
        "except (Exception, KeyboardInterrupt)",
        CLAUSE_TYPE.format("Exception"),
        CLAUSE_TYPE.format("(Exception, KeyboardInterrupt)"),
    ),
    "guard": ("self.catch)", "(self.catch, OSError))", "self.catch", "(self.catch, OSError)"),
    "operand": ('"noted"):', '"logged"):', '"noted"', '"logged"'),
    "body": ('"caught"', '"held"', '"caught"', '"held"'),
    "again": ("if self.again:", "if self.again is True:", "self.again", "self.again is True"),
    "raise": ("raise fault", "raise fault from None", "raise fault", "raise fault from None"),
    "kept": ('"kept"', '"calmed"', '"kept"', '"calmed"'),
    "result": ("return value", "return [value]", "value", "[value]"),
    "done": ('"done"', '"over"', '"done"', '"over"'),
    "after": ("return None", "return self.notes", "None", "self.notes"),
}


@pytest.mark.parametrize(
    "kind,again,job,ends,places",
    [
        ("KeyError", True, "burst", "KeyError", "type guard operand body again raise done"),
        ("ValueError", True, "burst", "KeyError", "type guard again raise done"),
        ("KeyError", True, "marked", "KeyError", "type guard operand again raise done"),
        ("KeyError", False, "burst", "", "type guard operand body again kept done after"),
        ("KeyError", True, "calm", "", "sent result done"),
        ("KeyError", True, "leave", "SystemExit", "type done"),
    ],
    ids=["matching", "other-type", "already-marked", "kept", "success", "exit-request"],
)
def test_steps_of_a_handler_are_different_operations(kind, again, job, ends, places):
    call = f"gear.Keeper({kind}, {again}).run(gear.{job})"
    test = f"{DOCK}def test_dock():\n    {f'with raises({ends}): ' if ends else ''}{call}\n"
    found, expected = {}, {}
    for place, (old, new, base, head) in PLACES.items():
        assert KEEPER.count(old) == 1
        found[place] = reach(KEEPER.replace(old, f"<<{old}=>{new}>>") + test)
        expected[place] = ("confirmed", {base}, {head}) if place in places.split() else None
    assert found == expected


def test_span_counts_utf8_bytes():
    from scripts.operation_harness import prove, worlds

    library = "=== gear.py\ndef løft(job):\n    '''Prøv.'''\n    return \"æøå\", <<1=>2>>\n"
    test = "=== test_dock.py\nfrom gear import løft\n\n\ndef test_dock():\n    løft(None)\n"
    proof, _ = prove(worlds(*revisions(library + test)), "test_dock.py", "test_dock")
    for side in ("base", "head"):
        [run] = proof[side].values()
        assert (run.mark.path, run.mark.symbol) == ("gear.py", "gear.py::løft")
        assert run.mark.span == (3, 21, 3, 22)


@pytest.mark.parametrize(
    "lines,kinds",
    [
        pytest.param(
            'size = os.environ.get("HARBOR")\n    assert size\n    size.strip()',
            {"external", "assertion", "opaque"},
            id="undecided-text",
        ),
        pytest.param(
            'os.environ["HARBOR"]',
            {"external"},
            id="required-key",
        ),
    ],
)
def test_proof_lists_what_it_leans_on(lines, kinds):
    from scripts.operation_harness import prove, worlds

    library = f"import os\n\n\ndef shield():\n    {lines}\n    note(None, <<1=>2>>)\n"
    text = geared(f"{library}---\ndef test_dock():\n    gear.shield()\n")
    proof, _ = prove(worlds(*revisions(text)), "test_dock.py", "test_dock")
    for side in ("base", "head"):
        assert kinds <= {kind for run in proof[side].values() for kind, _ in run.assumed}

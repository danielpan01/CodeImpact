"""Authored scenarios for the reach and avoidance proofs: event records, outcomes, inert text.

A scenario picks one value for every dimension of its family. A builder writes the choice down
twice, once as event records and once as Python text, for the base and for the head revision.
The expected outcome is decided from the records alone. The text is only ever parsed. Nothing
here imports the analyzer, a producer or a checker.

Decision table. A script is one way to answer every undecided condition of a parameter row.

    what the scripts do, in both revisions                             expected outcome
    some row: every script begins a changed operation                  confirmed
    some row: one does, every other fails the test before it           conditional
    no script of any row touches a change, startup is harmless         avoided
    anything else                                                      undecided

How the records are read:

* A change is entered when its smallest changed expression or statement begins, when control
  passes the place where the other revision has an extra statement, or when a changed name,
  default or override is looked up while the test runs. An import alias is the same name.
* A changed module statement that runs during import is not entered by the test. It is harmless
  only if it binds names that the test never reads. A test enters the change when it reads a name
  whose own definition read the changed name or ran the change during import.
* A script fails the test when an exception leaves it. A skip ends the row without failing it.
  A reach claim may assume that an undecided skip mark is false, but only if it says so. `needs`
  lists that per row.
* For a reach claim an outside call returns and leaves project state alone, and an undecided
  assertion holds if its failure would end the test. A caught failure is an ordinary branch.
* For an avoidance claim an outside call may also raise and may call the project code that it was
  given.
* The platform and the release of Python are undecided. A guarded import has two outcomes, unless
  every machine and every release since 3.8 has the name. The same holds for a test for a feature,
  also when it is a `try` around its use. A reach claim may take the name for granted, but only if
  it says so. `steps` grades every row by the names that a claim takes for granted. When nothing can
  take the error of a missing name, the test passes only where the name exists, and no entry is
  needed. Conditions about one machine agree with each other. A claim may still name a change that
  needs a combination which no machine has, next to the changes that can come first (`first`).
* An outside context manager may swallow an exception, so both answers are followed. A file or a
  lock never does.
* `beyond` names a reason why the contract grants no avoidance claim although nothing touches the
  change: a row that never finishes, or a script that ends in an error that follows from known
  values, such as a missing argument. A `raise`, an `assert` and outside code may end a script.
* Setup runs before the body, teardown after it, also when the body raises. Defaults, decorators
  and class bodies run once, during import. Arguments run left to right before binding, and a
  call that does not fit its signature raises before the body.
"""

import hashlib
import random
from collections.abc import Callable, Iterable, Iterator
from itertools import combinations, islice, product
from typing import Any, NamedTuple

Events = tuple[Any, ...]
Dims = dict[str, str]
SIDES = ("base", "head")
OUTCOMES = ("confirmed", "conditional", "avoided", "undecided")

# A handler for a role catches that role and every role below it.
ABOVE = {
    "child": "error",
    "error": "parent",
    "parent": "any",
    "other": "any",
    "type": "any",
    "key": "lookup",
    "lookup": "any",
    "attribute": "any",
    "runtime": "any",
    "assertion": "any",
    "doubt": "assertion",
    "outside": "any",
    "any": "base",
    "exit": "base",
    "skip": "base",
    "failed": "base",
}


# Errors of the language itself. No `raise` statement of a scenario uses these roles.
PLAIN_ERRORS = {"type", "key", "lookup", "attribute"}


def caught(role: str, classes: tuple[str, ...] | None) -> bool:
    """Does a handler for these roles, or a bare one, catch this role?"""
    if classes is None:
        return True
    seen: str | None = role
    while seen is not None:
        if seen in classes:
            return True
        seen = ABOVE.get(seen)
    return False


class Script(NamedTuple):
    """One complete run of a row: the changes entered in order, and how it ended."""

    order: tuple[int, ...]
    end: str
    touched: bool
    role: str = ""  # the exception that left it
    needs: tuple[str, ...] = ()
    features: tuple[Any, ...] = ()
    settled: bool = False  # one condition about the machine decided a later one


# Platforms and minor releases that a run may use. A condition about them is a set of these.
HOSTS = frozenset(product(("win32", "darwin", "linux", "wasi"), range(8, 16)))


def hosts(text: str) -> frozenset[Any]:
    """`12-` means the releases since 3.12, `9-12` a range, and `darwin linux` two platforms."""
    low, dash, high = text.partition("-")
    if not dash:
        return frozenset(host for host in HOSTS if host[0] in text.split())
    return frozenset(host for host in HOSTS if int(low or 0) <= host[1] <= int(high or 99))


def shared(tokens: Iterable[Any]) -> frozenset[Any]:
    """The hosts on which all of these names are there."""
    left = HOSTS
    for token in tokens:
        left = left & hosts(token[2]) if token[0] == "on" else left
    return left


class Reader:
    """Runs event records under one set of answers and notes the questions still open."""

    def __init__(
        self,
        answers: dict[str, Any],
        wary: bool,
        seen: set[Any],
        given: frozenset[Any],
        apart: bool = False,
    ) -> None:
        self.answers, self.wary, self.seen, self.given = answers, wary, seen, given
        self.hosts, self.apart, self.settled = shared(given), apart, False
        self.pending: list[dict[str, Any]] = []
        self.order: list[int] = []
        self.touched = False
        self.handled: list[str] = []
        self.needs: set[str] = set()
        self.features: set[Any] = set()
        self.turns: dict[str, int] = {}

    def ask(self, name: str, options: tuple[Any, ...], fresh: bool = False) -> Any:
        if fresh:
            self.turns[name] = self.turns.get(name, 0) + 1
        key = f"{name}@{self.turns.get(name, 0)}"
        if key not in self.answers:
            self.pending.extend({**self.answers, key: other} for other in options[1:])
            self.answers = {**self.answers, key: options[0]}
        return self.answers[key]

    def truth(self, token: Any) -> bool:
        if isinstance(token, bool):
            return token
        if isinstance(token, tuple) and token[0] in {"there", "on"}:  # an import or a feature
            if token[1]:
                self.features.add(token)
            if token in self.given:
                return True
            if token[0] == "there":
                return bool(self.ask(f"there {token[1]}", (True, False)))
            some = hosts(token[2])
            if self.apart:
                return bool(self.ask(f"on {token[1:]}", (True, False), fresh=not token[1]))
            known = self.hosts <= some or not self.hosts & some
            self.settled = self.settled or known
            found = self.hosts <= some if known else bool(self.ask(f"on {token[2]}", (True, False)))
            self.hosts = self.hosts & some if found else self.hosts - some
            return found
        if isinstance(token, tuple):  # state that an outside call was handed
            return bool(self.ask("handed", (True, False), fresh=True)) if self.wary else token[1]
        return bool(self.ask(token[1:], (True, False), fresh=token[0] == "!"))

    def run(self, events: Events, path: tuple[Any, ...]) -> Any:
        """Follow the records in order. A signal says how control left them early."""
        for index, event in enumerate(events):
            here = (*path, index)
            self.seen.add(here)
            signal = getattr(self, "on_" + event[0])(here, *event[1:])
            if signal is not None:
                return signal
        return None

    def on_do(self, here: Any) -> None:
        return None

    def on_note(self, here: Any, token: str) -> None:
        return None

    def on_edit(self, here: Any, site: int, kind: str) -> None:
        self.order.append(site)

    def on_taint(self, here: Any, why: str) -> None:
        self.touched = True

    def on_skipif(self, here: Any, token: Any) -> Any:
        """A skip mark with an undecided condition. A reach claim has to name the assumption."""
        if self.wary:
            return ("raise", "skip") if self.truth(token) else None
        self.needs.add("skip")
        if isinstance(token, tuple):
            self.hosts -= hosts(token[2])
        return None

    def on_pose(self, here: Any, name: str) -> None:
        self.turns[name] = self.turns.get(name, 0) + 1

    def on_if(self, here: Any, how: str, token: Any, then: Events, other: Events) -> Any:
        if self.truth(token):
            return self.run(then, (*here, "then"))
        return self.run(other, (*here, "other"))

    def on_loop(self, here: Any, how: str, rounds: Any, other: Events) -> Any:
        if rounds and rounds[0] == "open":
            _, name, body = rounds
            rounds = (body,) * self.ask(name, (1, 0, 2), fresh=True)
        for turn, body in enumerate(rounds):
            signal = self.run(body, (*here, turn if len(set(rounds)) > 1 else 0))
            if signal == ("break",):
                return None
            if signal is not None and signal != ("continue",):
                return signal
        return self.run(other, (*here, "other"))

    def on_break(self, here: Any) -> Any:
        return ("break",)

    def on_continue(self, here: Any) -> Any:
        return ("continue",)

    def on_return(self, here: Any) -> Any:
        return ("return",)

    def on_raise(self, here: Any, role: str) -> Any:
        return ("raise", role)

    def on_again(self, here: Any) -> Any:
        return ("raise", self.handled[-1])

    def on_need(self, here: Any, token: Any) -> Any:
        if isinstance(token, bool):
            return None if token else ("raise", "assertion")
        return None if self.truth(token) else ("raise", "doubt")

    def on_outside(self, here: Any, name: str) -> Any:
        if self.wary and self.ask("raises " + name, (False, True), fresh=True):
            return ("raise", "outside")
        return None

    def on_hand(self, here: Any, how: str, body: Events) -> None:
        # The outside may call this with other arguments, so any change inside is within reach.
        if self.wary and any(True for _ in sites(body)):
            self.touched = True

    def on_hold(self, here: Any, how: str, body: Events) -> None:
        return None

    def on_loader(self, here: Any, how: str) -> None:
        self.touched = self.touched or self.wary  # it may start any captured module

    def on_call(self, here: Any, how: str, body: Events) -> Any:
        signal = self.run(body, (*here, "body"))
        return None if signal == ("return",) else signal

    def catches(self, role: str, classes: tuple[str, ...] | None) -> bool:
        if role == "outside" and classes is not None and not {"any", "base"} & {*classes}:
            return bool(self.ask("matches", (False, True), fresh=True))
        return caught(role, classes)

    def on_try(
        self, here: Any, how: str, body: Events, handlers: Any, other: Events, final: Events
    ) -> Any:
        signal = self.run(body, (*here, "body"))
        if signal is None:
            signal = self.run(other, (*here, "other"))
        elif signal[0] == "raise":
            for index, (clause, classes, action) in enumerate(handlers):
                early = self.run(clause, (*here, index, "clause"))
                if early is not None:
                    signal = early
                    break
                if self.catches(signal[1], classes):
                    self.handled.append(signal[1])
                    signal = self.run(action, (*here, index, "action"))
                    self.handled.pop()
                    break
        last = self.run(final, (*here, "final"))
        return signal if last is None else last

    def on_with(
        self, here: Any, how: str, enter: Events, leave: Events, classes: Any, body: Events
    ) -> Any:
        """A manager. The classes it swallows, or a demand that one of them arrives."""
        signal = self.run(enter, (*here, "enter"))
        if signal is not None:
            return signal
        signal = self.run(body, (*here, "body"))
        raised = signal is not None and signal[0] == "raise"
        if how == "generator" and raised:
            return signal  # the code after the yield is skipped
        last = self.run(leave, (*here, "leave"))
        if last is not None:
            return last
        if raised and classes and self.catches(signal[1], classes):
            return None
        if raised and how == "outside" and self.ask("swallows", (False, True), fresh=True):
            return None
        return ("raise", "failed") if how == "demand" and not raised else signal


def sites(events: Any) -> Iterator[tuple[int, str]]:
    """Every change written anywhere below these records, whether or not it can run."""
    if isinstance(events, tuple):
        if len(events) == 3 and events[0] == "edit":
            yield events[1], events[2]
        else:
            for item in events:
                yield from sites(item)


def scripts(
    events: Events,
    wary: bool,
    seen: set[Any],
    given: frozenset[Any] = frozenset(),
    apart: bool = False,
) -> list[Script]:
    """Every script of one row in one revision. The features in `given` are there.

    With `apart`, conditions about the machine do not decide each other.
    """
    waiting: list[dict[str, Any]] = [{}]
    found = []
    while waiting:
        if len(found) >= 512:
            raise ValueError("Too many scripts for one authored row")
        reader = Reader(waiting.pop(), wary, seen, given, apart)
        signal = reader.run(events, ())
        waiting.extend(reader.pending)
        end, role = "done", ""
        if signal is not None and signal[0] != "return":
            role = signal[-1]
            end = {"skip": "skipped", "doubt": "doubted"}.get(role, signal[0])
        told = tuple(sorted(reader.needs)), tuple(sorted(reader.features))
        found.append(Script(tuple(reader.order), end, reader.touched, role, *told, reader.settled))
    return found


class Program(NamedTuple):
    """What both revisions do. Any harm at startup or an unclear owner rules a proof out."""

    rows: dict[str, tuple[Events, ...]]
    harm: tuple[str, ...]
    notes: tuple[Any, ...]
    lost: str = ""


class Expected(NamedTuple):
    outcome: str
    rows: tuple[str, ...]  # the same grades for every parameter row
    steps: tuple[tuple[tuple[Any, str], ...], ...]  # per row: names taken for granted, grade
    first: tuple[tuple[int, ...], ...]  # the changes that a claim about the row may name
    needs: tuple[tuple[str, ...], ...]  # the assumptions that a reach claim has to list
    beyond: str  # why an avoidance claim would be true but is not granted
    key: str  # digest of the normalized records


def grade(runs: list[Script]) -> str:
    """How far one row of one revision supports a reach claim."""
    if not any(s.order for s in runs):
        return "undecided"
    rest = [s.end for s in runs if not s.order]
    if any(end not in {"raise", "doubted"} for end in rest):
        return "undecided"
    return "conditional" if "raise" in rest else "confirmed"


def ladder(events: Events, runs: list[Script], seen: set[Any]) -> tuple[tuple[Any, str], ...]:
    """The grade of a claim that takes these names for granted, for every choice of names."""
    names = sorted({name for run in runs for name in run.features})
    steps = [((), grade(runs))]
    for count in range(1, len(names) + 1):
        for some in combinations(names, count):
            runs = scripts(events, False, seen, frozenset(some)) if shared(some) else []
            steps.append((some, grade(runs)))
    return tuple(steps)


def decide(program: Program) -> Expected:
    """Apply the decision table to the records of both revisions."""
    grades, steps, firsts, needs, shapes = [], [], [], [], []
    clean, beyond = not program.harm, ""
    for index in range(len(program.rows["base"])):
        sides = []
        leads: list[set[int]] = []
        for side in SIDES:
            events = program.rows[side][index]
            seen: set[Any] = set()
            lean = scripts(events, False, seen)
            wary = scripts(events, True, seen)
            sides.append(ladder(events, lean, seen))
            if any(s.settled for s in lean):
                lean = scripts(events, False, set(), apart=True)
            leads.append({s.order[0] for s in lean if s.order})
            clean = clean and not any(s.order or s.touched for s in wary)
            if any(s.role in PLAIN_ERRORS for s in wary):
                beyond = "an error from known values"
            elif not any(s.end == "done" for s in wary):
                beyond = beyond or "a row never finishes"
            shapes.append(normal(events, seen))
        # Both revisions are the same program until the first change is entered.
        if sides[0] != sides[1] or leads[0] != leads[1]:
            raise ValueError(f"The revisions differ before a change: {sides} {leads}")
        steps.append(sides[0])
        grades.append(min((level for _, level in sides[0]), key=OUTCOMES.index))
        firsts.append(tuple(sorted(leads[0])))
        needs.append(tuple(sorted({need for script in lean for need in script.needs})))
    outcome = min(grades, key=OUTCOMES.index)
    if program.lost:
        outcome, grades = "undecided", ["undecided"] * len(grades)
    elif outcome == "undecided" and clean:
        outcome = "avoided"
    parts = shapes, program.harm, program.notes, program.lost
    key = hashlib.sha256(repr(parts).encode()).hexdigest()
    beyond = beyond if outcome == "avoided" else ""
    told = tuple(steps), tuple(firsts), tuple(needs)
    return Expected(outcome, tuple(grades), *told, beyond, key)


def normal(events: Events, seen: set[Any]) -> Any:
    """The records without names, inert steps and the details of code that never runs."""
    names: dict[Any, int] = {}

    def number(value: Any) -> int:
        return names.setdefault(value, len(names))

    def token(value: Any) -> Any:
        if isinstance(value, tuple) and value[0] in {"there", "on"}:
            return value[0], bool(value[1]), number(value)
        return ("open", number(value[1:])) if isinstance(value, str) else value

    def dead(items: Any) -> Any:
        inside = tuple(sorted({(number(("site", k)), kind) for k, kind in sites(items)}))
        return (("dead", inside),) if inside else ()

    def walk(items: Events, path: tuple[Any, ...]) -> tuple[Any, ...]:
        result: list[Any] = []
        for index, event in enumerate(items):
            here = (*path, index)
            if here not in seen:
                return (*result, *dead(items[index:]))
            tag = event[0]
            if tag in {"do", "pose"}:
                continue
            if tag == "edit":
                result.append(("edit", number(("site", event[1])), event[2]))
            elif tag == "if":
                _, how, truth, then, other = event
                branches = walk(then, (*here, "then")), walk(other, (*here, "other"))
                result.append(("if", how, token(truth), *branches))
            elif tag == "need" or tag == "skipif":
                result.append((tag, token(event[1])))
            elif tag == "loop":
                _, how, rounds, other = event
                if rounds and rounds[0] == "open":
                    shape: Any = ("open", walk(rounds[2], (*here, 0)))
                else:
                    same = len(set(rounds)) == 1
                    shape = tuple(
                        walk(body, (*here, 0 if same else turn)) for turn, body in enumerate(rounds)
                    )
                result.append(("loop", how, shape, walk(other, (*here, "other"))))
            elif tag == "try":
                _, how, body, handlers, other, final = event
                acts = tuple(
                    (
                        walk(clause, (*here, i, "clause")),
                        classes,
                        walk(action, (*here, i, "action")),
                    )
                    for i, (clause, classes, action) in enumerate(handlers)
                )
                tail = walk(other, (*here, "other")), walk(final, (*here, "final"))
                result.append(("try", how, walk(body, (*here, "body")), acts, *tail))
            elif tag == "with":
                _, how, enter, leave, classes, body = event
                parts = (
                    walk(part, (*here, name))
                    for part, name in ((enter, "enter"), (leave, "leave"), (body, "body"))
                )
                result.append(("with", how, classes, *parts))
            elif tag == "call":
                result.append(("call", event[1], walk(event[2], (*here, "body"))))
            elif tag in {"hold", "hand"}:
                result.append((tag, event[1], dead(event[2])))
            else:
                result.append(event)
        return tuple(result)

    # Conditions about hosts are compared by the combinations that can happen.
    found = walk(events, ())
    sets = [hosts(name[2]) for name in names if isinstance(name, tuple) and name[0] == "on"]
    return found, tuple(sorted({tuple(host in some for some in sets) for host in HOSTS}))


# Writing. Every constructor returns records and text for the same thing.

MARK, GAP = 0xE000, 0xE100
VERBS = """fold blend trim weigh carve gather polish stitch temper braid rinse sift stack mend steep
prune hoist dredge tally etch coil graft hem kindle ladle muster notch plait quilt rake""".split()
NOUNS = """ribbon harbor lantern pebble orchard saddle kettle meadow anchor compass feather granite
hollow ivory juniper ledger marble nectar opal pillar quarry rafter sickle thimble umber velvet
willow yarrow zephyr bramble cinder drizzle ember fjord gable hazel inlet jetty knoll linden
mallow nettle osprey paddock quill russet sorrel tundra upland verbena wicker yonder""".split()
TONES = """Quiet Amber Brisk Copper Dusty Early Faded Gentle Hasty Idle Jolly Keen Lofty Mossy
Narrow Olive Paper Rustic Silver Tidy""".split()


def table(text: str) -> dict[str, list[str]]:
    """Rows of cells between bars. An indented line continues the row above it."""
    rows = text.strip().replace("\n    ", " ").splitlines()
    split = ([cell.strip() for cell in row.split(" | ")] for row in rows)
    return {name: cells for name, *cells in split}


def code(cell: str, **words: str) -> tuple[str, ...]:
    """The lines of a cell. `>` is one level of indentation, a dot is a blank line."""
    lines = []
    for item in () if cell == "-" else cell.split(" ;; "):
        text = item.lstrip(">")
        lines.append("" if item == "." else "    " * (len(item) - len(text)) + text.format(**words))
    return tuple(lines)


# Statement changes: base and head. {x} is a known value, {a} and {b} are new names.
CHANGES = table("""
value | {a} = {x} * 2 | {a} = {x} * 3
operator | {a} = {x} + 2 | {a} = {x} - 2
insert | - | {a} = {x} * 2
delete | {a} = {x} * 2 | -
guarded | {a} = {x} | if {x}: ;; >{a} = {x}
type | {a} = 1 | {a} = True
sign | {a} = 0.0 | {a} = -0.0
call | {a} = str({x}) | {a} = repr({x})
swap | {a} = {x} ;; {b} = 7 | {b} = 7 ;; {a} = {x}
text | {a} = "low" | {a} = "high"
member | {a} = [{x}, 1] | {a} = [{x}, 2]
keyword | {a} = dict(size=1) | {a} = dict(size=2)
prefix | {a} = "x" | {a} = b"x"
augmented | {a} = {x} ;; {a} += 1 | {a} = {x} ;; {a} += 2
""")
EVERYDAY = ("value", "operator", "insert", "delete", "guarded", "call", "text", "member")
LITERALS = (("5", "6"), ('"low"', '"high"'), ("1", "True"), ("(1, 2)", "(2, 1)"), ("None", "0"))

# Undecided conditions: when the answer may change, an import, and the text of both revisions. A
# fresh one may change at any time and a steady one holds for the whole run. The others hold on
# some platforms or releases, and a claim can take a name in front for granted.
OPEN = (
    ("fresh", "import os", 'os.environ.get("{0}")', 'os.environ.get("{1}")'),
    ("fresh", "import os", 'os.getenv("{0}") == "1"', 'os.getenv("{1}") == "1"'),
    ("fresh", "import random", "random.random() < 0.5", "random.random() < 0.6"),
    ("on win32", "import sys", 'sys.platform == "win32"', 'sys.platform == "darwin"'),
    ("fresh", "import shutil", 'shutil.which("{0}")', 'shutil.which("{1}")'),
    ("fresh", "import socket", 'socket.gethostname() == "{0}"', 'socket.gethostname() == "{1}"'),
    ("on win32", "import os", 'os.name == "nt"', 'os.name == "posix"'),
    ("fork on darwin linux", "import os", 'hasattr(os, "fork")', 'hasattr(os, "startfile")'),
    ("fresh", "import os", '"{0}" in os.environ', '"{1}" in os.environ'),
    ("fresh", "import os", 'os.path.exists("{0}")', 'os.path.exists("{1}")'),
    ("on 12-", "import sys", "sys.version_info >= (3, 12)", "sys.version_info >= (3, 11)"),
    ("steady", "import sys", "sys.maxsize > 2**32", "sys.maxsize > 2**31"),
    ("steady", "import sys", 'getattr(sys, "frozen", False)', 'getattr(sys, "bundled", False)'),
    (
        "on win32",
        "import platform",
        'platform.system() == "Windows"',
        'platform.system() == "Linux"',
    ),
    ("fresh", "import time", "time.time() > 5", "time.time() > 6"),
    ("cbrt on 11-", "import math", 'hasattr(math, "cbrt")', 'hasattr(math, "exp2")'),
    ("removeprefix on 9-", "", 'hasattr(str, "removeprefix")', 'hasattr(str, "removesuffix")'),
    ("bit_count on 10-", "", 'hasattr(int, "bit_count")', 'hasattr(int, "is_integer")'),
    ("NOFLAG on 11-", "import re", 'hasattr(re, "NOFLAG")', 'hasattr(re, "TEMPLATE")'),
)
# error, parent, unrelated. KeyError and TypeError stay out: lookups and bad calls raise them.
STANDARD = (
    ("ZeroDivisionError", "ArithmeticError", "ValueError"),
    ("FileNotFoundError", "OSError", "ValueError"),
    ("NotImplementedError", "RuntimeError", "OSError"),
    ("UnicodeError", "ValueError", "OSError"),
    ("ModuleNotFoundError", "ImportError", "ArithmeticError"),
    ("OverflowError", "ArithmeticError", "OSError"),
)
FIXED = {
    "type": "TypeError",
    "key": "KeyError",
    "runtime": "RuntimeError",
    "lookup": "LookupError",
    "attribute": "AttributeError",
    "assertion": "AssertionError",
    "any": "Exception",
    "base": "BaseException",
    "exit": "SystemExit",
}


VENDORS = ("requests", "httpx", "redis", "boto3")


class Infeasible(Exception):
    """This choice of values cannot be written down."""


class Part(NamedTuple):
    """Statements: what happens, and the text that says so."""

    events: Events = ()
    lines: tuple[str, ...] = ()


class Term(NamedTuple):
    """An expression: what evaluating it does, and its text."""

    events: Events
    text: str


class Place(NamedTuple):
    """A point in a function where an expression with a known number is at hand."""

    path: str
    name: str
    value: int


Body = Callable[[Place], Part]


def join(*parts: Part) -> Part:
    events = tuple(event for part in parts for event in part.events)
    return Part(events, tuple(text for part in parts for text in part.lines))


def line(text: str, *events: Any) -> Part:
    return Part(events, (text,))


def indent(lines: Iterable[str]) -> tuple[str, ...]:
    return tuple("    " + text for text in lines)


def nest(head: str, *body: Part) -> tuple[str, ...]:
    """A block. A block left empty by a missing statement needs a placeholder."""
    lines = join(*body).lines
    solid = any(ord(text.strip()[0]) < GAP for text in lines if text.strip())
    return (head, *indent(lines), *(() if solid else ("    pass",)))


class Module:
    def __init__(self) -> None:
        self.imports: list[str] = []
        self.blocks: list[tuple[str, ...]] = []

    def text(self) -> list[str]:
        lines = [*self.imports]
        for block in self.blocks:
            lines += ["", "", *block] if lines else [*block]
        return lines


class Plan:
    """One revision of one scenario while it is being written."""

    def __init__(self, dims: Dims, side: str, value: int = 3) -> None:
        self.dims, self.side, self.value = dims, side, value
        self.sites = {name: k for k, name in enumerate(dims["site"].split("+"))}
        self.rng = random.Random(repr(sorted(dims.items())))
        self.used: set[str] = set()
        self.modules: dict[str, Module] = {}
        self.dotted: dict[str, str] = {}
        self.paths: dict[str, str] = {}
        self.home: dict[str, str] = {}
        self.known: dict[tuple[str, str], str] = {}
        self.classes: dict[str, str] = {}
        self.placed: set[str] = set()
        self.offered: set[str] = set()
        self.rows: list[Events] = []
        self.harm: list[str] = []
        self.notes: list[Any] = []
        self.lost = ""
        self.copies: list[tuple[str, str]] = []
        self.target = ("", "")

    # Names, modules and references

    def fresh(self, kind: str) -> str:
        """A new name. Both revisions draw the same ones."""
        while True:
            noun = self.rng.choice(NOUNS)
            name = {
                "call": f"{self.rng.choice(VERBS)}_{noun}",
                "type": self.rng.choice(TONES) + noun.title(),
                "constant": noun.upper(),
            }.get(kind, noun)
            if name not in self.used:
                self.used.add(name)
                return name

    def module(self, path: str) -> Module:
        return self.modules.setdefault(path, Module())

    def path(self, role: str) -> str:
        if role not in self.paths:
            raise Infeasible(role)
        return self.paths[role]

    def need(self, path: str, text: str) -> None:
        if text not in self.module(path).imports:
            self.module(path).imports.append(text)

    def add(self, path: str, lines: Iterable[str], name: str = "") -> None:
        self.module(path).blocks.append(tuple(lines))
        if name:
            self.home[name] = path

    def refer(self, name: str, path: str, style: str = "") -> str:
        """How this module names something. The spelling varies and never changes the meaning."""
        home = self.home[name]
        if home == path:
            return name
        if (path, name) in self.known:
            return self.known[path, name]
        target = self.dotted[home]
        package, _, stem = target.rpartition(".")
        inside = bool(package) and self.dotted.get(path, "").rpartition(".")[0] == package
        inside = inside or (bool(package) and self.dotted.get(path) == package)
        near = f"from .{stem} import {name}"
        far = f"from {target} import {name}"
        alias = self.fresh("call" if name.islower() else "type")
        options = {
            "near": (near, name),
            "far": (far, name),
            "alias": (f"{far} as {alias}", alias),
            "module": (
                (f"from {package} import {stem}", f"{stem}.{name}")
                if package
                else (f"import {stem}", f"{stem}.{name}")
            ),
            "short": (f"import {target} as {alias}", f"{alias}.{name}"),
            "up": (f"from ..{stem} import {name}", name),
        }
        above = self.dotted.get(path, "").rpartition(".")[0].rpartition(".")[0]
        drawn = self.rng.choice(("near", "far", "near") if inside else ("far", "alias", "module"))
        if package and above == package and self.rng.random() < 0.5:
            drawn = "up"
        text, reference = options[style or drawn]
        self.need(path, text)
        self.known[path, name] = reference
        return reference

    def function(
        self, path: str, name: str, params: str, *body: Part, marks: Iterable[str] = ()
    ) -> str:
        self.add(path, (*marks, *nest(f"def {name}({params}):", *body)), name)
        return name

    # Changes

    def spot(self, name: str, place: Place) -> Part:
        """A statement that is there to be changed, if the scenario asks for this place."""
        self.offered.add(name)
        site = self.sites.get(name)
        if site is None:
            return Part()
        self.placed.add(name)
        kind = self.dims.get("change") or self.rng.choice(EVERYDAY)
        words = {"x": place.name, "a": self.fresh("value"), "b": self.fresh("value")}
        lines = code(CHANGES[kind][SIDES.index(self.side)], **words)
        event = ("edit", site, {"insert": "inserted", "delete": "deleted"}.get(kind, "replaced"))
        if not lines:
            return Part((event,), (chr(GAP + site),))
        return Part((event,), tuple(chr(MARK + site) + text for text in lines))

    def pick(self, name: str, base: str, head: str, kind: str = "replaced") -> Term:
        """An expression that is there to be changed."""
        self.offered.add(name)
        site = self.sites.get(name)
        if site is None:
            return Term((), base)
        self.placed.add(name)
        return Term(
            (("edit", site, kind),), chr(MARK + site) + (base if self.side == "base" else head)
        )

    def literal(self, name: str) -> Term:
        return self.pick(name, *self.rng.choice(LITERALS))

    def lines(self, name: str, base: Iterable[str], head: Iterable[str]) -> tuple[str, ...]:
        """Changed lines outside of any running function."""
        self.offered.add(name)
        site = self.sites.get(name)
        base, head = tuple(base), tuple(head)
        if site is None:
            return base
        self.placed.add(name)
        chosen = base if self.side == "base" else head
        return tuple(chr(MARK + site) + text for text in chosen) or (chr(GAP + site),)

    def extra(self, name: str, way: str, lines: Iterable[str]) -> tuple[str, ...]:
        """A definition that only one revision has: the base if it is removed, or the head."""
        return self.lines(name, lines, []) if way == "removed" else self.lines(name, [], lines)

    def read(self, name: str, kind: str = "binding") -> Events:
        """Looking up a name whose definition is changed by `lines` or `pick`."""
        return (("edit", self.sites[name], kind),) if name in self.sites else ()

    def derived(self, name: str) -> Events:
        """Reading a value that the change helped to compute during import."""
        return self.read(name, "derived")

    # Conditions and exceptions

    def test(self, truth: Any, place: Place, site: str = "") -> tuple[Part, Term, Any]:
        """Earlier statements, a condition with this truth, and its token in the records."""
        n, v = place.name, place.value
        if truth == "over":
            limit = int(self.dims["limit"])
            return Part(), self.pick(site, f"{n} > {limit}", f"{n} >= {limit + 1}"), v > limit
        if truth is None:
            key = self.fresh("value")
            kind, need, base, head = self.rng.choice(OPEN)
            if need:
                self.need(place.path, need)
            words = key.upper(), self.fresh("constant")
            term = self.pick(site, base.format(*words), head.format(*words))
            if kind != "fresh":
                name, _, where = kind.partition("on ")
                token = "?" + base if kind == "steady" else ("on", name.strip(), where)
                if self.rng.random() < 0.5:
                    return Part(), term, token
                return Part(term.events, (f"{key} = {term.text}",)), Term((), key), token
            if self.rng.random() < 0.5:
                return Part(), term, "!" + key
            return (
                Part((*term.events, ("pose", key)), (f"{key} = {term.text}",)),
                Term((), key),
                ("?" + key),
            )
        options = (
            (
                (f"{n} > {v - 1}", f"{n} > {v - 2}"),
                (f"{n} == {v}", f"{n} >= {v}"),
                (f"{n} != {v + 1}", f"{n} != {v + 2}"),
                (f"{n} in ({v}, {v + 4})", f"{n} in ({v}, {v + 5})"),
                (f"not {n} > {v}", f"not {n} > {v + 1}"),
                (f"{v + 2} > {n}", f"{v + 3} > {n}"),
            )
            if truth
            else (
                (f"{n} > {v}", f"{n} > {v + 1}"),
                (f"{n} == {v + 1}", f"{n} == {v + 2}"),
                (f"{n} < {v}", f"{n} < {v - 1}"),
                (f"not {n} == {v}", f"not {n} >= {v}"),
                (f"{n} in ({v + 1}, {v + 4})", f"{n} in ({v + 2}, {v + 4})"),
                (f"{n} is None", f"{n} is False"),
            )
        )
        return Part(), self.pick(site, *self.rng.choice(options)), truth

    def when(
        self, truth: Any, place: Place, then: Part, other: Part | None = None, site: str = ""
    ) -> Part:
        prior, term, token = self.test(truth, place, site)
        rest = other or Part()
        lines = nest(f"if {term.text}:", then) + (nest("else:", rest) if other else ())
        event = ("if", "if", token, then.events, rest.events)
        return join(prior, Part((*term.events, event), lines))

    def role(self, role: str, path: str) -> str:
        """The class that plays a role, defined on first use."""
        if role in FIXED:
            return FIXED[role]
        if not self.classes:
            style = self.dims.get("classes") or self.rng.choice(("builtin", "project", "mixed"))
            home = self.paths["errors"]
            error, parent, other = self.rng.choice(STANDARD)
            child, own, top, apart = (self.fresh("type") + "Error" for _ in range(4))
            made = []
            if style == "project":
                made = [(top, "Exception"), (own, top), (apart, "Exception")]
                error, parent, other = own, top, apart
            elif style == "mixed":
                made = [(top, "Exception"), (own, f"{top}, {parent}"), (apart, "Exception")]
                error, other = own, apart
            for name, bases in (*made, (child, error)):
                self.add(home, nest(f"class {name}({bases}):"), name)
            self.classes = {"error": error, "parent": parent, "other": other, "child": child}
        name = self.classes[role]
        return self.refer(name, path) if name in self.home else name

    def throw(self, role: str, place: Place) -> Part:
        name = self.role(role, place.path)
        word = self.fresh("value")
        ending = self.rng.choice(("{0}", '{0}("{1}")', "{0}({2})", '{0}("{1}") from None'))
        return line("raise " + ending.format(name, word, place.name), ("raise", role))

    # Small shared statements

    def idle(self, place: Place) -> Part:
        return line(f"{self.fresh('value')} = {place.name}", ("do",))

    def give(self, place: Place) -> Part:
        return line(f"return {place.name}", ("return",))

    def step(self, inner: Body, place: Place, argument: str = "") -> tuple[str, Term]:
        """Move a body into a helper function, so that an expression can run it."""
        name, param = self.fresh("call"), self.fresh("value")
        within = Place(place.path, param, place.value)
        body = inner(within)
        self.function(place.path, name, param, body, line(f"return {param}"))
        event = ("call", "function", body.events)
        return name, Term((event,), f"{name}({argument or place.name})")

    # Finishing

    def finish(self) -> tuple[dict[str, str], dict[int, set[tuple[str, int]]]]:
        """The texts, and the lines on which each change may be reported."""
        files: dict[str, str] = {}
        where: dict[int, set[tuple[str, int]]] = {}
        for path, module in self.modules.items():
            kept: list[str] = []
            waiting: list[int] = []
            for text in module.text():
                codes = {ord(c) for c in text if MARK <= ord(c) < GAP + 0x100}
                text = "".join(c for c in text if ord(c) not in codes)
                gaps = [code - GAP for code in codes if code >= GAP]
                if gaps:
                    solid = [i for i, old in enumerate(kept, 1) if old.strip()]
                    for site in gaps:
                        where.setdefault(site, set()).update((path, i) for i in solid[-1:])
                    waiting += gaps
                    if not text.strip():
                        continue
                kept.append(text.rstrip())
                if text.strip():
                    here = (*waiting, *(code - MARK for code in codes if code < GAP))
                    for site in here:
                        where.setdefault(site, set()).add((path, len(kept)))
                    # A changed decorator may be reported at the definition below it.
                    waiting = [*here] if text.lstrip().startswith("@") else []
            files[path] = "\n".join(kept) + "\n" if kept else ""
        return files, where


# The grammar. First, what can happen in a function on the way to a point.

STATES: dict[str, bool | None] = {"true": True, "false": False, "open": None}
BEFORE = (
    *(f"{word} {state}" for word in ("if", "else", "return", "raise") for state in STATES),
    *("plain", "both open", "exit open", "same flag out", "same flag in", "walrus", "no walrus"),
    *("loop none", "loop one", "loop two", "loop open", "loop else", "loop else broken"),
    *("break first", "break late", "continue first", "continue all"),
    *("while false", "while once", "while forever"),
    *("match hit", "match miss", "match rest", "key present", "key missing"),
    *("lookup present", "lookup missing", "lookup caught", "lookup idle", "lookup else"),
    *("assert true", "assert open", "assert caught"),
    *("finally after return", "after return", "after swallowed", "after suppressed"),
    *("inside suppressed", "try else", "with plain", "enter raises", "recursion"),
    *("and true", "and false", "and open", "or true", "or false", "ternary true", "ternary false"),
    *("chain true", "chain false", "filter true", "filter false", "eager default", "lazy default"),
    *("any stops", "any short", "generator idle", "generator run", "generator source"),
    *("lambda idle", "lambda run", "map idle", "map run", "sort key", "reduce one", "reduce two"),
    *("nested idle", "nested run"),
)


def before(plan: Plan, how: str, inner: Body, place: Place) -> Part:
    """One way to arrive, or not to arrive, at the inner part."""
    if how.startswith("fact "):
        return fact(plan, how, inner, place)
    n, v, path = place.name, place.value, place.path
    word, _, last = how.rpartition(" ")
    state = STATES.get(last)
    a, i = plan.fresh("value"), plan.fresh("value")
    stop, go = ("if", "if", True), ("if", "if", False)
    site = "condition"
    if last in STATES and word in {"if", "else", "return", "raise"}:
        if word == "if":
            return plan.when(state, place, inner(place), site=site)
        if word == "else":
            return plan.when(state, place, plan.idle(place), inner(place), site=site)
        leave = plan.give(place) if word == "return" else plan.throw("error", place)
        return join(plan.when(state, place, leave, site=site), inner(place))
    if last in STATES and word in {"and", "or", "ternary", "filter"}:
        if word == "filter":
            _, term = plan.step(inner, place, i)
            _, test, token = plan.test(state, Place(path, i, v), site)
            text = f"{a} = [{term.text} for {i} in ({n},) if {test.text}]"
            return line(text, *test.events, ("if", "filter", token, term.events, ()))
        prior, test, token = plan.test(state, place, site)
        _, term = plan.step(inner, place)
        text = {
            "and": f"{a} = {test.text} and {term.text}",
            "or": f"{a} = {test.text} or {term.text}",
            "ternary": f"{a} = {term.text} if {test.text} else 0",
        }[word]
        branches = ((), term.events) if word == "or" else (term.events, ())
        return join(prior, line(text, *test.events, ("if", word, token, *branches)))
    match how:
        case "plain":
            return inner(place)
        case "over":
            return plan.when("over", place, inner(place), site=site)
        case "both open":
            sides = line(f"{a} = 1"), line(f"{a} = 2")
            return join(plan.when(None, place, *sides, site=site), inner(place))
        case "exit open":
            plan.need(path, "import sys")
            leave = line("sys.exit(2)", ("raise", "exit"))
            return join(plan.when(None, place, leave, site=site), inner(place))
        case "same flag out" | "same flag in":
            kind, need, text, _ = plan.rng.choice(OPEN)
            if need:
                plan.need(path, need)
            pose = line(f"{a} = {text.format(plan.fresh('constant'))}", ("pose", a))
            name, _, where = kind.partition("on ")
            token = ("on", name.strip(), where) if where else "?" + a
            body, leave = inner(place), plan.give(place)
            if how.endswith("out"):
                first = Part((("if", "if", token, leave.events, ()),), nest(f"if {a}:", leave))
            else:
                first = Part((("if", "if", token, (), leave.events),), nest(f"if not {a}:", leave))
            then = Part((("if", "if", token, body.events, ()),), nest(f"if {a}:", body))
            return join(pose, first, then)
        case "walrus" | "no walrus":
            body, hit = inner(place), how == "walrus"
            text = f"if ({a} := {n} - {v - 1 if hit else v}):"
            return Part((("if", "walrus", hit, body.events, ()),), nest(text, body))
        case "loop none":
            body = inner(place)
            empty = plan.rng.choice(("()", "range(0)", "[]", '""'))
            events = ("loop", "for", (), ()), ("hold", "loop body", body.events)
            return Part(events, nest(f"for {i} in {empty}:", body))
        case "loop one" | "loop two":
            body, turns = inner(place), 1 if how == "loop one" else 2
            many = plan.rng.choice((f"range({turns})", "(4,)" if turns == 1 else "(4, 5)"))
            return Part(
                (("loop", "for", (body.events,) * turns, ()),), nest(f"for {i} in {many}:", body)
            )
        case "loop open":
            body = inner(place)
            plan.need(path, "import os")
            return Part(
                (("loop", "for", ("open", i, body.events), ()),),
                nest(f'for {i} in os.listdir("."):', body),
            )
        case "loop else" | "loop else broken":
            body = inner(place)
            if how == "loop else":
                loop = nest(f"for {i} in (1, 2):", plan.idle(place))
                rounds: Events = ((), ())
            else:
                loop = nest(f"for {i} in (1, 2):", Part((), nest(f"if {i} == 2:", line("break"))))
                rounds = (((*go, (("break",),), ()),), ((*stop, (("break",),), ()),))
            return Part((("loop", "for", rounds, body.events),), (*loop, *nest("else:", body)))
        case "break first" | "break late" | "continue first" | "continue all":
            body = inner(place)
            leave = ("break",) if how.startswith("break") else ("continue",)
            hit, miss = ((*stop, (leave,), ()), *body.events), ((*go, (leave,), ()), *body.events)
            rounds = {
                "break first": (hit, miss),
                "break late": (miss, hit),
                "continue first": (hit, miss),
                "continue all": (hit, hit),
            }[how]
            text = {"break late": f"{i} == 2", "continue all": f"{i} > 0"}.get(how, f"{i} == 1")
            guard = Part((), nest(f"if {text}:", line(leave[0])))
            return Part((("loop", "for", rounds, ()),), nest(f"for {i} in (1, 2):", guard, body))
        case "while false":
            body = inner(place)
            _, test, _ = plan.test(False, place, site)
            events = (*test.events, ("loop", "while", (), ()), ("hold", "loop body", body.events))
            return Part(events, nest(f"while {test.text}:", body))
        case "while once":
            body = inner(place)
            loop = nest(f"while {a} < 1:", line(f"{a} += 1"), body)
            return Part((("loop", "while", (body.events,), ()),), (f"{a} = 0", *loop))
        case "while forever":
            body = inner(place)
            loop = nest("while True:", body, line("break"))
            return Part((("loop", "while", ((*body.events, ("break",)),), ()),), loop)
        case "match hit" | "match miss" | "match rest":
            body = inner(place)
            rest, hit = how == "match rest", how == "match hit"
            first = nest(f"case {v if hit else v + 1}:", Part() if rest else body)
            last_case = nest("case _:", body if rest else Part())
            branches = ((), body.events) if rest else (body.events, ())
            return Part(
                (("if", "match", hit, *branches),),
                (f"match {n}:", *indent(first), *indent(last_case)),
            )
        case "key present" | "key missing":
            body, hit = inner(place), how == "key present"
            text = nest(f'if "{"x" if hit else "y"}" in {a}:', body)
            return Part((("if", "key", hit, body.events, ()),), (f'{a} = {{"x": {n}}}', *text))
        case "lookup present" | "lookup missing":
            hit = how == "lookup present"
            read = line(
                f'{i} = {a}["{"x" if hit else "y"}"]', *(() if hit else (("raise", "key"),))
            )
            return join(line(f'{a} = {{"x": {n}}}'), read, inner(place))
        case "lookup caught" | "lookup idle" | "lookup else":
            body, hit = inner(place), how != "lookup caught"
            read = line(f'{i} = {a}["{"x" if hit else "y"}"]')
            late = how == "lookup else"
            lines = (
                f'{a} = {{"x": {n}}}',
                *nest("try:", read),
                *nest("except KeyError:", plan.idle(place) if late else body),
                *(nest("else:", body) if late else ()),
            )
            handler = ((), ("key",), () if late else body.events)
            events = () if hit else (("raise", "key"),)
            other = body.events if late else ()
            return Part((("try", "try", events, (handler,), other, ()),), lines)
        case "assert true" | "assert open":
            prior, test, token = plan.test(True if last == "true" else None, place, site)
            need = line(f"assert {test.text}", *test.events, ("need", token))
            return join(prior, need, inner(place))
        case "assert caught":
            prior, test, token = plan.test(None, place, site)
            leave = plan.give(place)
            events = (*test.events, ("need", token))
            lines = (
                *nest("try:", line(f"assert {test.text}")),
                *nest("except AssertionError:", leave),
            )
            handler = ((), ("assertion",), leave.events)
            held = Part((("try", "try", events, (handler,), (), ()),), lines)
            return join(prior, held, inner(place))
        case "finally after return":
            body, leave = inner(place), plan.give(place)
            lines = (*nest("try:", leave), *nest("finally:", body))
            return Part((("try", "try", leave.events, (), (), body.events),), lines)
        case "after return":
            body, leave = inner(place), plan.give(place)
            lines = (*nest("try:", leave), *nest("finally:", plan.idle(place)))
            return join(Part((("try", "try", leave.events, (), (), ()),), lines), body)
        case "after swallowed":
            fail = plan.throw("error", place)
            lines = (
                *nest("try:", fail),
                *nest(f"except {plan.role('error', path)}:", plan.idle(place)),
            )
            swallow = ("try", "try", fail.events, (((), ("error",), ()),), (), ())
            return join(Part((swallow,), lines), inner(place))
        case "after suppressed" | "inside suppressed":
            plan.need(path, "import contextlib")
            head = f"with contextlib.suppress({plan.role('error', path)}):"
            fail, body = plan.throw("error", place), inner(place)
            if how == "after suppressed":
                quiet = Part(
                    (("with", "suppress", (), (), ("error",), fail.events),), nest(head, fail)
                )
                return join(quiet, body)
            both = join(fail, body)
            return Part((("with", "suppress", (), (), ("error",), both.events),), nest(head, both))
        case "try else":
            body = inner(place)
            lines = (
                *nest("try:", plan.idle(place)),
                *nest(f"except {plan.role('error', path)}:", plan.idle(place)),
                *nest("else:", body),
            )
            handler = ((), ("error",), ())
            return Part((("try", "try", (), (handler,), body.events, ()),), lines)
        case "with plain" | "enter raises":
            body, name = inner(place), plan.fresh("type")
            broken = how == "enter raises"
            fail = plan.throw("error", place._replace(name="self")) if broken else Part()
            plan.add(
                path,
                nest(
                    f"class {name}:",
                    Part((), nest("def __enter__(self):", fail if broken else line("return self"))),
                    line(""),
                    Part((), nest("def __exit__(self, *details):", line("return None"))),
                ),
                name,
            )
            enter = fail.events if broken else ()
            return Part(
                (("with", "manager", enter, (), (), body.events),), nest(f"with {name}():", body)
            )
        case "recursion":
            name, param = plan.fresh("call"), plan.fresh("value")
            body = inner(Place(path, param, 0))
            again = line(f"return {name}({param} - 1)")
            plan.function(
                path,
                name,
                param,
                Part((), nest(f"if {param} > 0:", again)),
                body,
                line(f"return {param}"),
            )
            events: Events = (("if", "if", False, (), ()), *body.events)
            for _ in range(v):
                events = (("if", "if", True, (("call", "recursion", events), ("return",)), ()),)
            return line(f"{a} = {name}({n})", ("call", "function", events))
        case "nested idle" | "nested run":
            name, body = plan.fresh("call"), inner(place)
            made = Part((("hold", "closure", body.events),), nest(f"def {name}():", body))
            if how == "nested idle":
                return made
            return join(Part((), made.lines), line(f"{name}()", ("call", "closure", body.events)))
    return lazy(plan, how, inner, place, a, i)


def lazy(plan: Plan, how: str, inner: Body, place: Place, a: str, i: str) -> Part:
    """Forms in which an expression decides whether and when a helper runs."""
    n, v = place.name, place.value
    if how == "reduce one" or how == "reduce two":
        plan.need(place.path, "import functools")
        _, term = plan.step(inner, place, i)
        many = f"[{n}]" if how == "reduce one" else f"[{n}, {n}]"
        event = "hold" if how == "reduce one" else "call"
        text = f"{a} = functools.reduce(lambda {i}, _: {term.text}, {many})"
        return line(text, (event, "reduce", term.events))
    name, term = plan.step(inner, place)
    looped = term.text.replace(f"({n})", f"({i})")
    texts: dict[str, tuple[str, Events]] = {
        "chain true": (f"{v - 1} < {n} < {term.text}", (("if", "chain", True, term.events, ()),)),
        "chain false": (f"{v} < {n} < {term.text}", (("if", "chain", False, term.events, ()),)),
        "eager default": (
            f'{{"x": {n}}}.get("x", {term.text})',
            (("note", "eager default"), *term.events),
        ),
        "lazy default": (
            f'{{"x": {n}}}.get("x") or {term.text}',
            (("if", "or", v != 0, (), term.events),),
        ),
        "any stops": (
            f"any({i} > {v - 1} for {i} in ({n}, {term.text}))",
            (("note", "eager members"), *term.events),
        ),
        "any short": (
            f"any({i} > {v - 1} or {looped} for {i} in ({n}, {n}))",
            (("if", "any", True, (), term.events),),
        ),
        "generator idle": (
            f"({looped} for {i} in ({n},))",
            (("hold", "generator", term.events),),
        ),
        "generator run": (
            f"list({looped} for {i} in ({n},))",
            (("call", "generator", term.events),),
        ),
        "generator source": (
            f"({i} for {i} in ({term.text},))",
            (("note", "eager source"), *term.events),
        ),
        "lambda idle": (f"lambda: {term.text}", (("hold", "lambda", term.events),)),
        "lambda run": (f"(lambda: {term.text})()", (("call", "lambda", term.events),)),
        "map idle": (f"map({name}, ({n},))", (("hold", "map", term.events),)),
        "map run": (f"list(map({name}, ({n},)))", (("call", "map", term.events),)),
        "sort key": (f"sorted([{n}], key={name})", (("call", "sort key", term.events),)),
    }
    if how not in texts:
        raise KeyError(how)
    text, events = texts[how]
    return Part(events, (f"{a} = {text}",))


# Facts about values: earlier lines, a condition, whether it holds, and module definitions.
# {a} to {d} are new local names, {n} is bound to 3, {F} is a function, {K} a class, {G} a constant.
FACTS = table("""
alias append | {a} = [] ;; {b} = {a} ;; {b}.append({n}) | {a} | yes
copy append | {a} = [] ;; {b} = list({a}) ;; {b}.append({n}) | {a} | no
slice append | {a} = [] ;; {b} = {a}[:] ;; {b}.append({n}) | {a} | no
alias extend | {a} = [1] ;; {b} = {a} ;; {b} += [2] | len({a}) == 2 | yes
rebound add | {a} = [1] ;; {b} = {a} ;; {b} = {b} + [2] | len({a}) == 2 | no
tuple extend | {a} = (1,) ;; {b} = {a} ;; {b} += (2,) | len({a}) == 2 | no
late closure | {a} = [lambda: {c} for {c} in range(3)] | {a}[0]() == 0 | no
early closure | {a} = [lambda {c}={c}: {c} for {c} in range(3)] | {a}[0]() == 0 | yes
swap | {a}, {b} = 1, 2 ;; {a}, {b} = {b}, {a} | {a} == 2 | yes
shared row | {a} = [[]] * 2 ;; {a}[0].append(1) | {a}[1] | yes
own row | {a} = [[] for _ in range(2)] ;; {a}[0].append(1) | {a}[1] | no
shared value | {a} = dict.fromkeys("xy", []) ;; {a}["x"].append(1) | {a}["y"] | yes
nested alias | {a} = {{"x": [1]}} ;; {b} = dict({a}) ;; {b}["x"].append(2) | len({a}["x"]) == 2 |
    yes
kept default | {a} = {{"x": 1}} ;; {b} = {a}.setdefault("x", 5) | {b} == 1 | yes
new default | {a} = {{}} ;; {a}.setdefault("x", []).append(1) | {a}["x"] | yes
popped | {a} = {{"x": 1}} ;; {a}.pop("x") | "x" in {a} | no
merged | {a} = {{**{{"x": 1}}, **{{"x": 2}}}} | {a}["x"] == 2 | yes
updated | {a} = {{"x": 1}} ;; {a}.update(x=2) | {a}["x"] == 1 | no
equal keys | {a} = {{1: "x", True: "y"}} | {a}[1] == "y" | yes
equal members | {a} = {{1, 1.0, True}} | len({a}) == 1 | yes
found first | {a} = "ribbon".find("r") | {a} | no
found none | {a} = "ribbon".find("z") | {a} | yes
split blank | {a} = " x ".split() | len({a}) == 1 | yes
split space | {a} = " x ".split(" ") | len({a}) == 1 | no
strip set | {a} = "www.mow".lstrip("w.") | {a} == "mow" | yes
sorted copy | {a} = [2, 1] ;; {b} = sorted({a}) | {a}[0] == 2 | yes
sort in place | {a} = [2, 1] ;; {a}.sort() | {a}[0] == 2 | no
sort result | {a} = [2, 1].sort() | {a} is None | yes
spent iterator | {a} = iter([1]) ;; {b} = list({a}) ;; {b} = list({a}) | {b} | no
half spent | {a} = ({c} for {c} in (1, 2)) ;; {b} = 1 in {a} ;; {b} = list({a}) | {b} == [2] | yes
short zip | {a} = list(zip([1, 2], [1])) | len({a}) == 2 | no
all empty | - | all([]) | yes
any empty | - | any([]) | no
floor | - | -7 // 2 == -3 | no
remainder | - | -7 % 3 == 2 | yes
half even | - | round(2.5) == 2 | yes
float sum | - | 0.1 + 0.2 == 0.3 | no
bool number | - | True == 1 | yes
bool type | - | type(True) is int | no
bool kind | - | isinstance(True, int) | yes
text order | - | "10" < "9" | yes
chained | - | 1 < {n} > 2 | yes
grouped | - | (1 < {n}) > 2 | no
or value | {a} = 0 or "x" | {a} == "x" | yes
and value | {a} = [] and 1 | {a} == [] | yes
new lists | {a} = [] ;; {b} = [] | {a} is {b} | no
same list | {a} = {b} = [] | {a} is {b} | yes
negation | - | not {n} == 2 | yes
inner scope | {c} = 5 ;; {a} = [{c} for {c} in range(3)] | {c} == 5 | yes
outer scope | for {c} in range(3): ;; >{a} = {c} | {c} == 2 | yes
bytes | - | b"x" == "x" | no
empty part | - | "" in "x" | yes
whole member | - | "x" in ["xy"] | no
repeated none | - | "x" * 0 | no
text number | - | int("07") == 7 | yes
cut number | - | int(-3.9) == -3 | yes
text truth | - | bool("False") | yes
star rest | {a}, *{b} = [1] | {b} | no
star middle | {a}, *{b}, {c} = (1, 2, 3, 4) | {b} == [2, 3] | yes
number copy | {a} = {b} = 0 ;; {a} += 1 | {b} | no
shrinking loop | {a} = [1, 2, 3] ;; for {b} in {a}: ;; >{a}.remove({b}) | {a} == [2] | yes
insertion order | {a} = {{"y": 1, "x": 2}} | list({a})[0] == "y" | yes
last member | {a} = [1, 2, 3] | {a}[-1] == 3 | yes
step slice | {a} = [1, 2, 3][::2] | {a} == [1, 3] | yes
far slice | {a} = [1, 2][5:] | {a} | no
joined | - | "-".join(["x", "y"]) == "x-y" | yes
padded | - | f"{{{n}:03d}}" == "003" | yes
percent | - | "%s" % {n} == "3" | yes
counted from one | {a} = list(enumerate("x", 1)) | {a}[0][0] == 1 | yes
empty least | - | min([], default=None) is None | yes
summed lists | - | sum([[1], [2]], []) == [1, 2] | yes
pair of parts | - | divmod(7, 2) == (3, 1) | yes
kind in tuple | - | isinstance({n}, (str, int)) | yes
stored nothing | - | {{"x": None}}.get("x", 1) is None | yes
one member | {a} = (1) | {a} == (1,) | no
nothing and zero | - | None == 0 | no
list and tuple | - | [] == () | no
range length | - | len(range(1, 10, 3)) == 3 | yes
removed alias | {a} = [1] ;; {b} = {a} ;; del {a}[0] | {b} | no
cleared alias | {a} = {{"x": 1}} ;; {b} = {a} ;; {a}.clear() | {b} | no
rebound alias | {a} = {{"x": 1}} ;; {b} = {a} ;; {a} = {{}} | {b} | yes
replaced once | - | "xxx".replace("x", "y", 1) == "yxx" | yes
first divider | - | "k=v=w".partition("=")[2] == "v=w" | yes
last divider | - | "k=v=w".rsplit("=", 1)[0] == "k=v" | yes
set difference | - | {{1, 2}} - {{2}} == {{1}} | yes
key order | - | {{"x": 1, "y": 2}} == {{"y": 2, "x": 1}} | yes
member order | - | [1, 2] == [2, 1] | no
finally wins | - | {F}() == 2 | yes | def {F}(): ;; >try: ;; >>return 1 ;; >finally: ;; >>return 2
finally late | - | {F}() == 1 | yes | def {F}(): ;; >{a} = 1 ;; >try: ;; >>return {a} ;; >finally:
    ;; >>{a} = 2
grown default | {F}(1) | {F}(1) == 1 | no | def {F}({a}, {b}=[]): ;; >{b}.append({a}) ;; >return
    len({b})
class scope | - | {K}().go() == 1 | yes | {G} = 1 ;; . ;; . ;; class {K}: ;; >{G} = 2 ;; . ;; >def
    go(self): ;; >>return {G}
shared attribute | {K}.{a}.append(1) | {K}().{a} | yes | class {K}: ;; >{a} = []
own attribute | {b} = {K}() ;; {b}.{a} = 5 | {K}.{a} == 3 | yes | class {K}: ;; >{a} = 3
global write | {F}() | {G} == 5 | yes | {G} = 0 ;; . ;; . ;; def {F}(): ;; >global {G} ;; >{G} = 5
local write | {F}() | {G} == 5 | no | {G} = 0 ;; . ;; . ;; def {F}(): ;; >{G} = 5
counter | {a} = {F}() ;; {a}() | {a}() == 2 | yes | def {F}(): ;; >{b} = 0 ;; . ;; >def {c}(): ;;
    >>nonlocal {b} ;; >>{b} += 1 ;; >>return {b} ;; . ;; >return {c}
own counters | {a} = {F}() ;; {d} = {F}() ;; {a}() | {d}() == 1 | yes | def {F}(): ;; >{b} = 0 ;; .
    ;; >def {c}(): ;; >>nonlocal {b} ;; >>{b} += 1 ;; >>return {b} ;; . ;; >return {c}
changed argument | {a} = [] ;; {F}({a}) | {a} | yes | def {F}({b}): ;; >{b}.append(1)
rebound argument | {a} = [] ;; {F}({a}) | {a} | no | def {F}({b}): ;; >{b} = [1]
handed out | {a} = {K}() ;; {a}.go().append(1) | {a}.{b} | yes | class {K}: ;; >def __init__(self):
    ;; >>self.{b} = [] ;; . ;; >def go(self): ;; >>return self.{b}
copied out | {a} = {K}() ;; {a}.go().append(1) | {a}.{b} | no | class {K}: ;; >def __init__(self):
    ;; >>self.{b} = [] ;; . ;; >def go(self): ;; >>return list(self.{b})
paused | {a} = {F}() ;; next({a}) | next({a}) == 2 | yes | def {F}(): ;; >yield 1 ;; >yield 2
absent attribute | - | hasattr({K}(), "{a}") | no | class {K}: ;; >pass
computed attribute | - | {K}().{a} == 4 | yes | class {K}: ;; >@property ;; >def {a}(self): ;;
    >>return 4
third python | - | sys.version_info[0] >= 3 | yes | import sys
second python | - | sys.version_info < (3,) | no | import sys
type checker | - | typing.TYPE_CHECKING | no | import typing
infinity | - | math.inf > {n} | yes | import math
base name | - | os.path.basename("a/b") == "b" | yes | import os
timeout alias | - | asyncio.TimeoutError is TimeoutError | on 11- | import asyncio
pool timeout | - | futures.TimeoutError is TimeoutError | on 11- | from concurrent import futures
socket timeout | - | issubclass(socket.timeout, TimeoutError) | on 10- | import socket
timeout passes | try: ;; >raise TimeoutError ;; except asyncio.TimeoutError: ;; >{a} = 1 ;;
    except OSError: ;; >{a} = 2 | {a} == 2 | on -10 | import asyncio
float total | - | sum([0.1] * 10) == 1.0 | on 12-
class property | - | {K}.{a} == 4 | on 9-12 | class {K}: ;; >@classmethod ;; >@property ;;
    >def {a}(cls): ;; >>return 4
protocol member | {a} = isinstance({K}(), {G}) | {K}.{b} | on -11 | import typing ;; . ;; . ;;
    @typing.runtime_checkable ;; class {G}(typing.Protocol): ;; >{c}: int ;; . ;; . ;; class {K}: ;;
    >{b} = [] ;; . ;; >@property ;; >def {c}(self): ;; >>{K}.{b}.append(1) ;; >>return 1
old flag | - | hasattr(re, "TEMPLATE") | TEMPLATE on -12 | import re
slice key | try: ;; >{a} = {{slice(1): 1}} ;; except TypeError: ;; >{a} = None | {a} | on 12-
odd truth | try: ;; >{a} = bool(NotImplemented) ;; except TypeError: ;; >{a} = None | {a} | on -13
empty replace | - | "".replace("", "x", 1) == "x" | on 9-
plain manager | try: ;; >with object(): ;; >>pass ;; except TypeError: ;; >{a} = 1 ;; except
    AttributeError: ;; >{a} = 2 | {a} == 1 | on 11-
stored partial | - | {K}().{a}() == 2 | on 14- | import functools ;; . ;; . ;; def {F}(*{b}): ;;
    >return len({b}) ;; . ;; . ;; class {K}: ;; >{a} = functools.partial({F}, 1)
static early | - | {K}.{b} == 4 | on 10- | class {K}: ;; >@staticmethod ;; >def {a}(): ;;
    >>return 4 ;; . ;; >try: ;; >>{b} = {a}() ;; >except TypeError: ;; >>{b} = 0
indented note | - | {F}.__doc__ == "x\\n    y" | on -12 | def {F}(): ;; >"x\\n    y"
library alias | try: ;; >{a} = collections.deque[int] ;; except TypeError: ;; >{a} = None |
    {a} is None | on -8 | import collections
field default | - | {G} is None | on 11- | import dataclasses ;; . ;; . ;; @dataclasses.dataclass ;;
    class {K}: ;; >{a}: int = 1 ;; . ;; . ;; try: ;; >@dataclasses.dataclass ;; >class {G}: ;;
    >>{b}: {K} = {K}() ;; except ValueError: ;; >{G} = None
shared field | {a} = {K}() ;; {d} = {G}({a}) == {G}({a}) | {K}.{b} | on 13- | import dataclasses
    ;; . ;; . ;; class {K}: ;; >{b} = [] ;; . ;; >def __eq__(self, other): ;; >>{K}.{b}.append(1)
    ;; >>return True ;; . ;; . ;; @dataclasses.dataclass ;; class {G}: ;; >{c}: object
late field | try: ;; >{F}() ;; >{a} = 1 ;; except TypeError: ;; >{a} = 2 | {a} == 2 | yes |
    import dataclasses ;; . ;; . ;; def {F}(): ;; >@dataclasses.dataclass ;; >class {K}: ;;
    >>{b}: int = 1 ;; >>{c}: int
list field | try: ;; >{F}() ;; >{a} = 1 ;; except ValueError: ;; >{a} = 2 | {a} == 2 | yes |
    import dataclasses ;; . ;; . ;; def {F}(): ;; >@dataclasses.dataclass ;; >class {K}: ;;
    >>{b}: list = []
tuple field | try: ;; >{F}() ;; >{a} = 1 ;; except ValueError: ;; >{a} = 2 | {a} == 2 | no |
    import dataclasses ;; . ;; . ;; def {F}(): ;; >@dataclasses.dataclass ;; >class {K}: ;;
    >>{b}: tuple = ()
equal enum values | try: ;; >{F}() ;; >{a} = 1 ;; except ValueError: ;; >{a} = 2 | {a} == 2 | yes |
    import enum ;; . ;; . ;; def {F}(): ;; >@enum.unique ;; >class {K}(enum.Enum): ;; >>{b} = 1 ;;
    >>{c} = 1
own enum values | try: ;; >{F}() ;; >{a} = 1 ;; except ValueError: ;; >{a} = 2 | {a} == 2 | no |
    import enum ;; . ;; . ;; def {F}(): ;; >@enum.unique ;; >class {K}(enum.Enum): ;; >>{b} = 1 ;;
    >>{c} = 2
enum name twice | try: ;; >{F}() ;; >{a} = 1 ;; except TypeError: ;; >{a} = 2 | {a} == 2 | yes |
    import enum ;; . ;; . ;; def {F}(): ;; >class {K}(enum.Enum): ;; >>{b} = 1 ;; >>{b} = 2
full enum base | try: ;; >{F}() ;; >{a} = 1 ;; except TypeError: ;; >{a} = 2 | {a} == 2 | yes |
    import enum ;; . ;; . ;; class {K}(enum.Enum): ;; >{b} = 1 ;; . ;; . ;; def {F}(): ;;
    >class {G}({K}): ;; >>{c} = 2
empty enum base | try: ;; >{F}() ;; >{a} = 1 ;; except TypeError: ;; >{a} = 2 | {a} == 2 | no |
    import enum ;; . ;; . ;; class {K}(enum.Enum): ;; >pass ;; . ;; . ;; def {F}(): ;;
    >class {G}({K}): ;; >>{c} = 2
closed base | try: ;; >{F}() ;; >{a} = 1 ;; except TypeError: ;; >{a} = 2 | {a} == 2 | yes |
    def {F}(): ;; >class {K}(bool): ;; >>{b} = 1
layout conflict | try: ;; >{F}() ;; >{a} = 1 ;; except TypeError: ;; >{a} = 2 | {a} == 2 | yes |
    def {F}(): ;; >class {K}(int, str): ;; >>{b} = 1
no order | try: ;; >{F}() ;; >{a} = 1 ;; except ValueError: ;; >{a} = 2 | {a} == 2 | yes |
    import functools ;; . ;; . ;; def {F}(): ;; >@functools.total_ordering ;; >class {K}: ;;
    >>{b} = 1
negative length | try: ;; >{a} = bool({K}()) ;; except ValueError: ;; >{a} = 2 | {a} == 2 | yes |
    class {K}: ;; >def __len__(self): ;; >>return -1
text without text | try: ;; >{a} = str({K}()) ;; except TypeError: ;; >{a} = 2 | {a} == 2 | yes |
    class {K}: ;; >def __str__(self): ;; >>return 1
patch without target | try: ;; >with mock.patch.object({K}, "{b}", 1): ;; >>{a} = 1 ;;
    except AttributeError: ;; >{a} = 2 | {a} == 2 | yes | from unittest import mock ;; . ;; . ;;
    class {K}: ;; >pass
strict zip | try: ;; >{a} = list(zip([1], [], strict=True)) ;; except ValueError: ;; >{a} = 2 ;;
    except TypeError: ;; >{a} = 3 | {a} == 2 | strict on 10-
cancelled task | asyncio.run({F}()) | {G} | no | import asyncio ;; . ;; {G} = [] ;; . ;; . ;;
    async def {d}(): ;; >{G}.append(1) ;; . ;; . ;; async def {F}(): ;;
    >{a} = asyncio.create_task({d}()) ;; >{a}.cancel() ;; >await asyncio.wait([{a}])
started task | asyncio.run({F}()) | {G} | yes | import asyncio ;; . ;; {G} = [] ;; . ;; . ;;
    async def {d}(): ;; >{G}.append(1) ;; . ;; . ;; async def {F}(): ;;
    >{a} = asyncio.create_task({d}()) ;; >await asyncio.sleep(0) ;; >{a}.cancel() ;;
    >await asyncio.wait([{a}])
""")


def fact(plan: Plan, how: str, inner: Body, place: Place) -> Part:
    """`fact NAME yes` puts the inner part where the condition holds, `no` where it fails."""
    _, _, rest = how.partition(" ")
    name, _, side = rest.rpartition(" ")
    earlier, test, holds, *extra = FACTS[name]
    if test == "-" or ("{n}" in test and place.value != 3):
        raise Infeasible(how)
    words = {key: plan.fresh("value") for key in "abcd"}
    words |= {"F": plan.fresh("call"), "K": plan.fresh("type"), "G": plan.fresh("constant")}
    words["n"] = place.name
    if extra:
        plan.add(place.path, code(extra[0], **words))
    body = inner(place)
    head = f"if {test.format(**words)}:"
    known, _, where = holds.partition("on ")
    truth: Any = ("on", known.strip(), where) if where else holds == "yes"
    first = Part((), code(earlier, **words))
    if side == "yes":
        return join(
            first, Part((("if", "fact " + name, truth, body.events, ()),), nest(head, body))
        )
    lines = (*nest(head, plan.idle(place)), *nest("else:", body))
    return join(first, Part((("if", "fact " + name, truth, (), body.events),), lines))


# Second, how a call can fail, how its arguments bind, and who deals with an exception.

ERRORS = ("none", "early", "late", "nested", "open", "first argument", "last argument")

# Signature, arguments, order of evaluation, and what binding does. {n} and {r} are parameters,
# {a} is the known value, {x} a literal that may change, {d} a default, {o} an unknown keyword.
BINDINGS = table("""
positional | {n}, {r} | {a}, {x} | ax | fits
keyword | {n}, {r} | {a}, {r}={x} | ax | fits
swapped keywords | {n}, {r} | {r}={x}, {n}={a} | xa | fits
default | {n}, {r}={d} | {a} | a | default
default given | {n}, {r}={d} | {a}, {x} | ax | fits
default by name | {n}, *, {r}={d} | {a} | a | default
star | {n}, {r} | *({a}, {x}) | ax | fits
star default | {n}, {r}={d} | *({a},) | a | default
double star | {n}, {r} | **{{"{n}": {a}, "{r}": {x}}} | ax | fits
collect | *{n}, **{r} | {a}, {o}={x} | ax | fits
keyword only | {n}, *, {r} | {a}, {r}={x} | ax | fits
position only | {n}, {r}, / | {a}, {x} | ax | fits
missing | {n}, {r} | {a} | a | fails
missing name | {n}, *, {r} | {a} | a | fails
surplus | {n} | {a}, {x} | ax | fails
unexpected | {n}, {r}={d} | {a}, {o}={x} | ax | fails
twice | {n}, {r}={d} | {a}, {n}={x} | ax | fails
named position | {n}, /, {r}={d} | {r}={x}, {n}={a} | xa | fails
positioned name | {n}, *, {r}={d} | {a}, {x} | ax | fails
star missing | {n}, {r} | *({a},) | a | fails
star surplus | {n} | *({a}, {x}) | ax | fails
""")

HANDLERS: dict[str, tuple[tuple[str, ...] | None, ...]] = {
    "same": (("error",),),
    "parent": (("parent",),),
    "child": (("child",),),
    "other": (("other",),),
    "tuple": (("other", "error"),),
    "bare": (None,),
    "any": (("any",),),
    "type": (("type",),),
    "second": (("other",), ("error",)),
    "shadowed": (("parent",), ("error",)),
}
REACTIONS = ("pass", "again", "again true", "again false", "again open", "swap", "return")
MANAGERS = (
    *("suppress same", "suppress other", "manager keep", "manager drop", "manager some"),
    *("generator keep", "generator drop", "generator final", "final plain", "final return"),
    *("outside manager", "outside file", "outside lock"),
)
POLICIES = ("none", *MANAGERS, *(f"{who}/{what}" for who in HANDLERS for what in REACTIONS))


def faulty(plan: Plan, how: str, place: Place) -> Part:
    """The place to change, and a failure near it."""
    spot = plan.spot("body", place)
    match how:
        case "early":
            return join(plan.throw("error", place), spot)
        case "late":
            return join(spot, plan.throw("error", place))
        case "open":
            return join(plan.when(None, place, plan.throw("error", place)), spot)
        case "nested":
            _, term = plan.step(lambda p: plan.throw("error", p), place)
            return join(line(term.text, *term.events), spot)
    return spot


def bound(plan: Plan, how: str, error: str, inner: Body, place: Place) -> Term:
    """Call a function of the core module through one way of binding arguments."""
    signature, call, order, result = BINDINGS[how]
    name, n, r = plan.fresh("call"), plan.fresh("value"), plan.fresh("value")
    words = {"n": n, "r": r, "o": plan.fresh("value")}
    pieces = {"a": Term((), place.name)}
    if "x" in order:
        pieces["x"] = plan.literal("argument")
    if error.endswith("argument"):
        _, broken = plan.step(lambda p: plan.throw("error", p), place)
        if error == "last argument" and len(order) < 2:
            raise Infeasible(how)
        early, late = order[0], order[-1]
        spare = pieces.get("x", Term((), "5"))
        pieces = {early: broken, late: spare} if error == "first argument" else {}
        pieces = pieces or {early: spare, late: broken}
        if len(order) == 1:
            pieces = {early: broken}
    default = plan.pick("default", "2", "3", "default") if "{d}" in signature else Term((), "2")
    home = plan.paths["core"]
    body = inner(Place(home, f"{n}[0]" if how == "collect" else n, place.value))
    plan.function(home, name, signature.format(d=default.text, **words), body, line(f"return {n}"))
    text = call.format(**{key: term.text for key, term in pieces.items()}, **words)
    events = tuple(event for key in order for event in pieces[key].events)
    if result == "fails":
        events += (("note", "bind " + how), ("raise", "type"))
        events += (("hold", "unbound", (*default.events, *body.events)),)
    else:
        given = (("hold", "given", default.events),)
        events += default.events if result == "default" else given
        events += (("call", "bind " + how, body.events),)
    return Term(events, f"{plan.refer(name, place.path)}({text})")


def react(plan: Plan, how: str, place: Place, name: str) -> Part:
    """What a handler does. A bare raise passes the exception on."""
    spot = plan.spot(name, place)
    again = line("raise", ("again",))
    if how == "again":
        return join(spot, again)
    if how.startswith("again "):
        site = "policy" if name == "handler" else "second policy"
        return join(spot, plan.when(STATES[how[6:]], place, again, site=site), plan.idle(place))
    if how == "swap":
        return join(spot, plan.throw("other", place))
    if how == "return":
        return join(spot, plan.give(place))
    return join(spot, plan.idle(place))


def scoped(plan: Plan, how: str, core: Body, place: Place) -> Part:
    """The code around a call that may fail, and one place after it."""
    body = core(place)
    kind, _, reaction = how.partition("/")
    if how == "none":
        return join(body, plan.spot("after", place))
    if not reaction:
        return join(managed(plan, how, body, place), plan.spot("after", place))
    lines, handlers = nest("try:", body), []
    for index, classes in enumerate(HANDLERS[kind]):
        name = ("handler", "second handler")[index]
        clause = Term((), "")
        if classes is not None:
            words = ", ".join(plan.role(role, place.path) for role in classes)
            wide = f"({words}, KeyboardInterrupt)"
            clause = plan.pick(
                ("clause", "second clause")[index],
                f"({words})" if len(classes) > 1 else words,
                wide,
            )
        action = react(plan, reaction, place, name)
        handlers.append((clause.events, classes, action.events))
        lines += nest(f"except {clause.text}:" if classes is not None else "except:", action)
    other = plan.spot("else", place)
    final = plan.spot("final", place)
    lines += nest("else:", other) if other.lines else ()
    lines += nest("finally:", final) if final.lines else ()
    event = ("try", "try", body.events, tuple(handlers), other.events, final.events)
    return join(Part((event,), lines), plan.spot("after", place))


def managed(plan: Plan, how: str, body: Part, place: Place) -> Part:
    """Context managers and plain finally blocks."""
    path = place.path
    kind, _, detail = how.partition(" ")
    if kind == "final":
        final = join(plan.spot("final", place), plan.idle(place))
        if detail == "return":
            final = join(final, plan.give(place))
        lines = (*nest("try:", body), *nest("finally:", final))
        return Part((("try", "try", body.events, (), (), final.events),), lines)
    if kind == "outside":
        enter, how, head = (("outside", "enters"),), "manager", f'open("{plan.fresh("value")}.txt")'
        if detail == "manager":
            vendor = plan.rng.choice(VENDORS)
            plan.need(path, f"import {vendor}")
            how, head = "outside", f"{vendor}.{plan.fresh('call')}()"
        elif detail == "lock":
            plan.need(path, "import threading")
            enter, head = (), "threading.Lock()"
        return Part((("with", how, enter, (), (), body.events),), nest(f"with {head}:", body))
    if kind == "suppress":
        plan.need(path, "import contextlib")
        role = "error" if detail == "same" else "other"
        name = plan.role(role, path)
        clause = plan.pick("clause", name, f"{name}, KeyboardInterrupt")
        event = ("with", "suppress", clause.events, (), (role,), body.events)
        return Part((event,), nest(f"with contextlib.suppress({clause.text}):", body))
    name = plan.fresh("type" if kind == "manager" else "call")
    enter = plan.spot("enter", Place(path, "4", 4))
    leave = plan.spot("leave", Place(path, "4", 4))
    if kind == "manager":
        result = "None"
        if detail == "some":
            result = f"kind is not None and issubclass(kind, {plan.role('error', path)})"
        elif detail == "drop":
            result = "True"
        plan.add(
            path,
            nest(
                f"class {name}:",
                Part((), nest("def __enter__(self):", enter, line("return self"))),
                line(""),
                Part(
                    (),
                    nest(
                        "def __exit__(self, kind, value, trace):", leave, line(f"return {result}")
                    ),
                ),
            ),
            name,
        )
        classes = {"keep": (), "drop": ("base",), "some": ("error",)}[detail]
        event = ("with", "manager", enter.events, leave.events, classes, body.events)
        return Part((event,), nest(f"with {name}():", body))
    plan.need(path, "import contextlib")
    hold = line("yield 4")
    lines = (*hold.lines, *leave.lines)
    event = ("with", "generator", enter.events, leave.events, (), body.events)
    if detail != "keep":
        head = f"except {plan.role('error', path)}:" if detail == "drop" else "finally:"
        lines = (*nest("try:", hold), *nest(head, leave))
        caught_by = (((), ("error",), leave.events),) if detail == "drop" else ()
        final = leave.events if detail == "final" else ()
        event = ("try", "generator", body.events, caught_by, (), final)
    plan.add(
        path,
        ("@contextlib.contextmanager", *nest(f"def {name}():", enter, Part((), lines))),
        name,
    )
    events = (event,) if detail == "keep" else (*enter.events, event)
    return Part(events, nest(f"with {name}():", body))


# Third, how the test gets hold of the function that it calls.

ACCESS = (
    *("direct", "reexport", "factory", "factory early", "factory picks true"),
    *("factory picks false", "factory picks open", "decorator", "decorator factory"),
    *("decorator drops", "decorator guards true", "decorator guards false"),
    *("decorator guards open", "decorator registers", "decorator stacked", "decorator class"),
    *("inherited call", "replaced call", "super call", "inherited method", "replaced method"),
    *("super method", "mixin first", "mixin last", "stored method", "class method"),
    *("static method", "property function", "own attribute", "table", "table other", "listed"),
    *("partial", "partial keyword", "partial idle", "getattr", "import module", "rebound"),
    *("defined first", "defined last", "defined by platform", "defined by flag"),
    *("defined by lowered flag", "typing import", "fallback import", "fallback missing"),
    *("fallback none", "fallback flag"),
    *("module getattr", "cached", "cached twice", "dispatch kind", "dispatch other"),
    *("coroutine run", "coroutine idle", "generator list", "generator next", "generator idle"),
    *("constructor", "dataclass", "higher order", "higher order ignores", "lambda"),
    *("protocol str", "protocol bool", "protocol iter", "protocol eq", "protocol getitem"),
    *("protocol call", "protocol len", "protocol add", "protocol contains"),
    *("class property", "protocol check"),
)
TRIGGERS = {
    "str": ("__str__(self)", 'return "x"', "str({o})"),
    "bool": ("__bool__(self)", "return True", "bool({o})"),
    "iter": ("__iter__(self)", "return iter((1, 2))", "[{i} for {i} in {o}]"),
    "eq": ("__eq__(self, other)", "return True", "{o} == 1"),
    "getitem": ("__getitem__(self, key)", "return key", "{o}[0]"),
    "call": ("__call__(self)", "return 1", "{o}()"),
    "len": ("__len__(self)", "return 2", "len({o})"),
    "add": ("__add__(self, other)", "return other", "{o} + 1"),
    "contains": ("__contains__(self, item)", "return True", "1 in {o}"),
}


def access(plan: Plan, how: str, body: Body, user: str) -> Term:
    """Define the function in the library and write the call that the test makes."""
    path, value = plan.paths["api"], plan.value
    name, n = plan.fresh("call"), plan.fresh("value")
    place, end = Place(path, n, value), line(f"return {n}")

    def refer(what: str) -> str:
        return plan.refer(what, user)

    def plain(marks: Iterable[str] = ()) -> Events:
        part = body(place)
        plan.function(path, name, n, part, end, marks=marks)
        return part.events

    def spare(label: str = "") -> tuple[str, Events]:
        other = label or plan.fresh("call")
        part = plan.spot("unused", place)
        plan.function(path, other, n, part, end)
        return other, part.events

    word, _, detail = how.partition(" ")
    if word == "decorator":
        return decorated(plan, detail, body, name, place, user)
    if how.rpartition(" ")[2] in {"call", "method"} or word == "mixin" or how == "own attribute":
        if word != "protocol":
            return owned(plan, how, body, name, place, user)
    if word in {"coroutine", "generator"}:
        return delayed(plan, how, body, name, place, user)
    match how:
        case "direct":
            events = plain()
            return Term((("call", "function", events),), f"{refer(name)}({value})")
        case _ if how == "reexport" or how == "typing import" or word == "fallback":
            return rerouted(plan, how, plain, spare, name, user)
        case "factory" | "factory early":
            make, k = plan.fresh("call"), plan.fresh("value")
            layer, part = plan.spot("layer", Place(path, k, 2)), body(place)
            made = Part((), nest(f"def {name}({n}):", part, end))
            plan.function(path, make, k, layer, made, line(f"return {name}"))
            call = ("call", "closure", part.events)
            if how == "factory":
                return Term((("call", "factory", layer.events), call), f"{refer(make)}(2)({value})")
            quick = plan.fresh("call")
            plan.add(path, (f"{quick} = {make}(2)",), quick)
            early = plan.derived("layer")
            return Term((*early, ("hold", "factory", ()), call), f"{refer(quick)}({value})")
        case "factory picks true" | "factory picks false" | "factory picks open":
            events = plain()
            other, rest = spare()
            make, k = plan.fresh("call"), plan.fresh("value")
            state = STATES[how.rpartition(" ")[2]]
            prior, test, token = plan.test(state, Place(path, k, 2), "layer")
            chosen = Part((), nest(f"if {test.text}:", line(f"return {name}")))
            plan.function(path, make, k, prior, chosen, line(f"return {other}"))
            pick = ("if", "picked", token)
            calls = (("call", "function", events),), (("call", "function", rest),)
            return Term(
                (*prior.events, *test.events, (*pick, *calls)), f"{refer(make)}(2)({value})"
            )
        case "property function":
            events, owner = plain(), plan.fresh("type")
            layer = plan.spot("layer", Place(path, "4", 4))
            head = Part((), ("@property", *nest("def go(self):", layer, line(f"return {name}"))))
            plan.add(path, nest(f"class {owner}:", head), owner)
            return Term(
                (("call", "property", layer.events), ("call", "function", events)),
                f"{refer(owner)}().go({value})",
            )
        case "table" | "table other" | "listed":
            events = plain()
            other, rest = spare()
            table = plan.fresh("constant")
            if how == "listed":
                base, head = f"{table} = [{name}, {other}]", f"{table} = [{other}, {name}]"
            else:
                base = f'{table} = {{"x": {name}, "y": {other}}}'
                head = f'{table} = {{"x": {other}, "y": {name}}}'
            plan.add(path, plan.lines("layer", [base], [head]), table)
            index = {"table": '"x"', "table other": '"y"', "listed": "0"}[how]
            used, held = (rest, events) if how == "table other" else (events, rest)
            return Term(
                (*plan.read("layer"), ("call", "table", used), ("hold", "table", held)),
                f"{refer(table)}[{index}]({value})",
            )
        case "partial" | "partial keyword" | "partial idle":
            events = plain()
            plan.need(user, "import functools")
            given = f"{n}={value}" if how == "partial keyword" else f"{value}"
            text = f"functools.partial({refer(name)}, {given})"
            if how == "partial idle":
                return Term((("hold", "partial", events),), text)
            return Term((("call", "partial", events),), text + "()")
        case "getattr":
            events = plain()
            alias = plan.refer(name, user, "short").rpartition(".")[0]
            return Term((("call", "getattr", events),), f'getattr({alias}, "{name}")({value})')
        case "import module":
            events = plain()
            plan.need(user, "import importlib")
            text = f'importlib.import_module("{plan.dotted[path]}").{name}({value})'
            return Term((("call", "import module", events),), text)
        case "rebound":
            events = plain()
            (other, rest), third = spare(), plan.fresh("call")
            plan.function(path, third, n, end)
            plan.add(path, plan.lines("layer", [f"{name} = {other}"], [f"{name} = {third}"]))
            return Term(
                (*plan.read("layer"), ("hold", "rebound", events), ("call", "rebound", rest)),
                f"{refer(name)}({value})",
            )
        case "defined first" | "defined last":
            if how == "defined first":
                events = plain()
                _, rest = spare(name)
                calls = ("hold", "redefined", events), ("call", "function", rest)
            else:
                _, rest = spare(name)
                calls = ("hold", "redefined", rest), ("call", "redefined", plain())
            return Term(calls, f"{refer(name)}({value})")
        case "defined by platform" | "defined by flag" | "defined by lowered flag":
            return conditional(plan, how, body, name, place, user)
        case "module getattr":
            events = plain()
            top = plan.path("package")
            source = plan.dotted[path].rpartition(".")[2]
            inner = nest(
                f'if name == "{name}":',
                line(f"from .{source} import {name}"),
                line(f"return {name}"),
            )
            plan.function(
                top, "__getattr__", "name", Part((), inner), line("raise AttributeError(name)")
            )
            package = plan.dotted[top]
            plan.need(user, f"import {package}")
            return Term((("call", "module getattr", events),), f"{package}.{name}({value})")
        case "cached" | "cached twice":
            plan.need(path, "import functools")
            events = plain(["@functools.lru_cache(maxsize=None)"])
            text = f"{refer(name)}({value})"
            twice = how == "cached twice"
            return Term((("call", how, events),), f"[{text}, {text}]" if twice else text)
        case "dispatch kind" | "dispatch other":
            plan.need(path, "import functools")
            part, rest = body(place), plan.spot("unused", place)
            first, second = (rest, part) if how == "dispatch kind" else (part, rest)
            mark = ("@functools.singledispatch",)
            plan.function(path, name, n, first, end, marks=mark)
            other = plan.fresh("call")
            plan.function(path, other, n, second, end, marks=(f"@{name}.register(int)",))
            calls = ("hold", "dispatch", first.events), ("call", "dispatch", second.events)
            return Term(calls, f"{refer(name)}({value})")
        case "constructor" | "dataclass":
            owner = plan.fresh("type")
            param = "self." + n if how == "dataclass" else n
            _, term = plan.step(body, Place(path, param, value))
            if how == "dataclass":
                plan.need(path, "import dataclasses")
                hook = Part((), nest("def __post_init__(self):", line(term.text)))
                lines = nest(f"class {owner}:", line(f"{n}: int"), line(""), hook)
                plan.add(path, ("@dataclasses.dataclass", *lines), owner)
            else:
                hook = Part((), nest(f"def __init__(self, {n}):", line(f"self.{n} = {term.text}")))
                plan.add(path, nest(f"class {owner}:", hook), owner)
            return Term((("call", how, term.events),), f"{refer(owner)}({value})")
        case "higher order" | "higher order ignores":
            events, apply = plain(), plan.fresh("call")
            fn, k = plan.fresh("call"), plan.fresh("value")
            layer = plan.spot("layer", Place(path, k, value))
            runs = how == "higher order"
            result = line(f"return {fn}({k})" if runs else f"return {k}")
            plan.function(path, apply, f"{fn}, {k}", layer, result)
            tail = ("call" if runs else "hold", "passed", events)
            return Term(
                (("call", "higher order", (*layer.events, tail)),),
                f"{refer(apply)}({refer(name)}, {value})",
            )
        case "class property" | "protocol check":  # some releases run the body, others do not
            owner, shape = plan.fresh("type"), plan.fresh("type")
            _, term = plan.step(body, Place(path, str(value), value))
            marks = ("@classmethod", "@property") if how == "class property" else ("@property",)
            hook = nest("def go(self):", line(f"return {term.text}"))
            plan.add(path, nest(f"class {owner}:", Part((), (*marks, *hook))), owner)
            text = f"{refer(owner)}.go"
            if how == "protocol check":
                plan.need(path, "import typing")
                lines = nest(f"class {shape}(typing.Protocol):", line("go: int"))
                plan.add(path, ("@typing.runtime_checkable", *lines), shape)
                text = f"isinstance({refer(owner)}(), {refer(shape)})"
            call = ("call", how, term.events)
            token = "on", "", "9-12" if how == "class property" else "-11"
            return Term((("if", "release", token, (call,), ()),), text)
        case "lambda":
            events, quick, k = plain(), plan.fresh("call"), plan.fresh("value")
            plan.add(path, (f"{quick} = lambda {k}: {name}({k})",), quick)
            return Term((("call", "lambda", events),), f"{refer(quick)}({value})")
    head, result, trigger = TRIGGERS[detail]
    owner = plan.fresh("type")
    _, term = plan.step(body, Place(path, str(value), value))
    hook = Part((), nest(f"def {head}:", line(term.text), line(result)))
    plan.add(path, nest(f"class {owner}:", hook), owner)
    text = trigger.format(o=f"{refer(owner)}()", i=plan.fresh("value"))
    return Term((("call", how, term.events),), text)


def decorated(plan: Plan, how: str, body: Body, name: str, place: Place, user: str) -> Term:
    """A function behind a decorator. Its wrapper runs at each call, the decorator once."""
    path, n, value = place
    deco, fn, wrapper = plan.fresh("call"), plan.fresh("call"), plan.fresh("call")
    out, other = plan.fresh("value"), plan.fresh("call")
    within = Place(path, "args[0]", value)
    kind = how.partition(" ")[0]
    layer, late = Part(), Part()
    if kind != "registers":
        layer = plan.spot("layer", within)
    if kind in {"", "factory", "stacked"}:
        late = plan.spot("layer after", within)
    part = body(place)
    call: Events = (("call", "function", part.events),)
    run = line(f"{out} = {fn}(*args, **kwargs)", *call)
    inside = join(layer, run, late, line(f"return {out}", ("return",)))
    if kind == "drops":
        held = ("hold", "dropped", part.events)
        inside = join(layer, line("return args[0]", ("return",), held))
    elif kind == "guards":
        leave = line(f"return {fn}(*args, **kwargs)", *call, ("return",))
        inside = join(
            layer, plan.when(STATES[how.rpartition(" ")[2]], within, leave), line("return None")
        )
    wraps = ()
    if kind != "class" and plan.rng.random() < 0.5:
        plan.need(path, "import functools")
        wraps = (f"@functools.wraps({fn})",)
    made = Part((), (*wraps, *nest(f"def {wrapper}(*args, **kwargs):", inside)))
    give = line(f"return {wrapper}")
    plan.function(path, other, fn, line(f"return {fn}"))
    base, head = f"@{deco}", f"@{other}"
    if kind == "factory":
        middle, k = plan.fresh("call"), plan.fresh("value")
        outer = Part((), nest(f"def {middle}({fn}):", made, give))
        plan.function(path, deco, k, outer, line(f"return {middle}"))
        base, head = f'@{deco}("low")', f'@{deco}("high")'
    elif kind == "registers":
        table = plan.fresh("constant")
        plan.add(path, (f"{table} = {{}}",), table)
        keep = line(f"{table}[{fn}.__name__] = {fn}")
        plan.function(path, deco, fn, keep, line(f"return {fn}"))
    elif kind == "class":
        deco = plan.fresh("type")
        inside = join(layer, line(f"return self.{fn}(*args)", *call, ("return",)))
        plan.add(
            path,
            nest(
                f"class {deco}:",
                Part((), nest(f"def __init__(self, {fn}):", line(f"self.{fn} = {fn}"))),
                line(""),
                Part((), nest("def __call__(self, *args):", inside)),
            ),
            deco,
        )
        base = f"@{deco}"
    else:
        plan.function(path, deco, fn, made, give)
    marks = plan.lines("decorator", [base], [head])
    events: Events = (("call", "wrapper " + kind, inside.events),)
    if kind == "registers":
        events = call
    elif kind == "stacked":
        shell, hull = plan.fresh("call"), plan.fresh("call")
        shield = nest(f"def {hull}(*args, **kwargs):", line(f"return {fn}(*args, **kwargs)"))
        plan.function(path, shell, fn, Part((), shield), line(f"return {hull}"))
        marks = (f"@{shell}", *marks)
        events = (("call", "outer wrapper", events),)
    plan.function(path, name, n, part, line(f"return {n}"), marks=marks)
    return Term((*plan.read("decorator"), *events), f"{plan.refer(name, user)}({value})")


def owned(plan: Plan, how: str, body: Body, name: str, place: Place, user: str) -> Term:
    """Functions found on classes: inherited, replaced, mixed in, bound or shadowed."""
    path, n, value = place
    word, _, kind = how.partition(" ")
    method = "__call__" if kind == "call" else name
    top, owner = plan.fresh("type"), plan.fresh("type")
    part, end = body(place), line(f"return {n}")
    head = f"def {method}(self, {n}):"
    marks: tuple[str, ...] = ()
    if word in {"class", "static"}:
        marks = (f"@{word}method",)
        head = f"def {method}({'cls, ' if word == 'class' else ''}{n}):"
    plan.add(path, nest(f"class {top}:", Part((), (*marks, *nest(head, part, end)))), top)
    call = ("call", how, part.events)
    if word in {"class", "static"}:
        return Term((call,), f"{plan.refer(top, user)}.{method}({value})")
    if word == "stored":
        quick = plan.fresh("call")
        plan.add(path, (f"{quick} = {top}().{method}",), quick)
        return Term((call,), f"{plan.refer(quick, user)}({value})")
    unused = Part()
    if word in {"replaced", "mixin", "own"}:
        unused = plan.spot("unused", place)
    own = Part((), nest(f"def {method}(self, {n}):", unused, end))
    label = line(f"{plan.fresh('value')} = 1")
    dead, live = ("hold", how, part.events), ("call", "own", unused.events)
    events: Events = (call,)
    if word == "inherited":
        extra = plan.lines("override", [], own.lines)
        plan.add(path, nest(f"class {owner}({top}):", label, Part((), extra)), owner)
        events = (*plan.read("override", "absent"), call)
    elif word == "replaced":
        plan.add(path, nest(f"class {owner}({top}):", label, line(""), own), owner)
        events = dead, live
    elif word == "super":
        layer, late = plan.spot("layer", place), plan.spot("layer after", place)
        out = plan.fresh("value")
        up = line(f"{out} = super().{method}({n})", call)
        inside = join(layer, up, late, line(f"return {out}", ("return",)))
        lines = nest(f"def {method}(self, {n}):", inside)
        plan.add(path, nest(f"class {owner}({top}):", Part((), lines)), owner)
        events = (("call", "own", inside.events),)
    elif word == "mixin":
        mixin = plan.fresh("type")
        plan.add(path, nest(f"class {mixin}:", own), mixin)
        first = how == "mixin first"
        bases = f"{mixin}, {top}" if first else f"{top}, {mixin}"
        plan.add(path, nest(f"class {owner}({bases}):", label), owner)
        held = ("hold", "behind", unused.events)
        events = (dead, live) if first else (call, held)
    else:  # an attribute of the instance hides the method
        other = plan.fresh("call")
        plan.function(path, other, n, unused, end)
        hide = Part((), nest("def __init__(self):", line(f"self.{method} = {other}")))
        plan.add(path, nest(f"class {owner}({top}):", hide), owner)
        events = dead, live
    made = plan.refer(owner, user)
    return Term(events, f"{made}()({value})" if kind == "call" else f"{made}().{method}({value})")


def delayed(plan: Plan, how: str, body: Body, name: str, place: Place, user: str) -> Term:
    """Coroutines and generators: calling one runs nothing yet."""
    path, n, value = place
    word, _, use = how.partition(" ")
    part, late = body(place), Part()
    if word == "coroutine":
        lines = nest(f"async def {name}({n}):", part, line(f"return {n}"))
    else:
        late = plan.spot("layer after", place)
        lines = nest(f"def {name}({n}):", part, line(f"yield {n}"), late)
    plan.add(path, lines, name)
    call = f"{plan.refer(name, user)}({value})"
    if use == "run":
        plan.need(user, "import asyncio")
        return Term((("call", how, part.events),), f"asyncio.run({call})")
    if use == "idle":
        return Term((("hold", how, (*part.events, *late.events)),), call)
    if use == "list":
        return Term((("call", how, (*part.events, *late.events)),), f"list({call})")
    rest = ("hold", "unread", late.events)
    return Term((("call", how, (*part.events, rest)),), f"next({call}, None)")


def rerouted(
    plan: Plan,
    how: str,
    plain: Callable[[], Events],
    spare: Callable[[], tuple[str, Events]],
    name: str,
    user: str,
) -> Term:
    """Another module passes the name on."""
    events = plain()
    other, rest = spare()
    path = plan.paths["api"]
    gate = plan.path("package") if how == "reexport" else plan.path("side")
    package, _, stem = plan.dotted[path].rpartition(".")
    source = f".{stem}" if package else stem
    call, idle = ("call", "function", events), ("hold", "spare", rest)
    if how == "reexport":
        base, head = f"from {source} import {name}", f"from {source} import {other} as {name}"
        plan.module(gate).imports += plan.lines("layer", [base], [head])
        result: Events = (*plan.read("layer"), call, idle)
    elif how == "typing import":
        plan.need(gate, "from typing import TYPE_CHECKING")
        lines = (
            *nest("if TYPE_CHECKING:", line(f"from {source} import {name}")),
            *nest("else:", line(f"from {source} import {other} as {name}")),
        )
        plan.add(gate, lines)
        result = ("hold", "typing", events), ("call", "function", rest)
    elif how in {"fallback none", "fallback flag"}:
        native, quick = plan.fresh("value") + "_native", plan.fresh("call")
        k, flag = plan.fresh("value"), plan.fresh("constant")
        yes, no, test = (f"import {native}",), (f"{native} = None",), f"{native} is None"
        if how == "fallback flag":
            yes, no, test = (*yes, f"{flag} = True"), (f"{flag} = False",), f"not {flag}"
        lines = (*nest("try:", Part((), yes)), *nest("except ImportError:", Part((), no)))
        plan.need(gate, f"from {source} import {name}")
        plan.add(gate, lines)
        slow = Part((), nest(f"if {test}:", line(f"return {name}({k})")))
        plan.function(gate, quick, k, slow, line(f"return {native}.{name}({k})"))
        name = quick
        outside = (("outside", "native"),)
        result = (("call", how, (("if", "import", "?native", outside, (call,)),)), idle)
    else:
        absent = how == "fallback missing"
        first = f"from {source}_native import {name}" if absent else f"from {source} import {name}"
        second = f"from {source} import {name if absent else f'{other} as {name}'}"
        plan.add(gate, (*nest("try:", line(first)), *nest("except ImportError:", line(second))))
        result = call, idle
        if absent:  # a compiled module would not be part of the captured source
            result = (("if", "import", "?native", (), (call,)), idle)
    plan.home[name] = gate
    return Term(result, f"{plan.refer(name, user)}({plan.value})")


def conditional(plan: Plan, how: str, body: Body, name: str, place: Place, user: str) -> Term:
    """Two definitions of one name, chosen while the module is imported."""
    path, n, value = place
    part, unused = body(place), plan.spot("unused", place)
    token: Any = how == "defined by flag"
    if how == "defined by platform":
        plan.need(path, "import sys")
        test, token = 'sys.platform == "win32"', ("on", "", "win32")
    else:
        test = plan.fresh("constant")
        plan.add(path, (f"{test} = {token}",), test)
    end = line(f"return {n}")
    lines = (
        *nest(f"if {test}:", Part((), nest(f"def {name}({n}):", part, end))),
        "",
        *nest("else:", Part((), ("", *nest(f"def {name}({n}):", unused, end)))),
    )
    plan.add(path, lines, name)
    calls = (("call", "function", part.events),), (("call", "function", unused.events),)
    return Term((("if", "definition", token, *calls),), f"{plan.refer(name, user)}({value})")


# Fourth, where the files are, how the test is collected, and what runs around it.

LAYOUTS = (
    *("src", "flat", "inner tests", "namespace", "single", "nested"),
    *("stale module", "stdlib name", "twin roots", "test shadow", "test package"),
)
OWNERS = ("function", "class", "unittest", "inherited", "nested class")
SETUPS = (
    *("none", "fixture", "yield fixture", "finalizer fixture", "conftest fixture"),
    *("replaced fixture", "extended fixture", "chained fixture", "module fixture", "late fixture"),
    *("autouse fixture", "autouse conftest", "usefixtures", "idle fixture", "setup_module"),
    *("setUp", "tearDown", "addCleanup", "setUpClass", "inherited setUp", "replaced setUp"),
    *("super setUp", "setup_method", "teardown_method", "setup_class", "setup_function"),
)
MARKS = (
    *("none", "skip", "unmet skip", "open skip", "inner skip"),
    *("xfail", "xfail idle", "importorskip"),
)
OUTSIDE = (
    *("none", "call", "guarded call", "value", "callback exit", "callback thread"),
    *("callback method", "callback list", "callback known", "loader process", "loader name"),
    *("loader import", "filled list", "unfilled list"),
)


def arrange(plan: Plan, how: str) -> None:
    """Choose the files. How roles share modules is only spelling."""
    names = {role: plan.fresh("value") for role in ("core", "api", "errors", "side", "sub")}
    pack = plan.fresh("value")
    shared = plan.rng.choice((("api", "errors", "core"), ("api", "core"), ("errors", "core"), ()))
    root = plan.rng.choice(("src/", ""))
    if how == "flat" or how.startswith(("src", "twin", "test")):
        root = "" if how == "flat" else "src/"
    parts = [pack, names["sub"]] if how == "nested" else [] if how == "single" else [pack]
    if how == "stale module":
        shared = ("api", "errors", "core")
    for role in ("core", "api", "errors", "side"):
        name = names["core"] if role in shared and "core" in shared else names[role]
        path = root + "/".join([*parts, name]) + ".py"
        if how == "stale module" and role != "side":
            plan.paths["stale"], path = path, path.removesuffix(".py") + "/__init__.py"
        plan.paths[role] = path
        plan.dotted[path] = ".".join([*parts, name])
    if how not in {"single", "namespace"}:
        for depth in range(1, len(parts) + 1):
            init = root + "/".join(parts[:depth]) + "/__init__.py"
            plan.module(init)
            plan.dotted[init] = ".".join(parts[:depth])
            plan.paths["package"] = init
    name = f"test_{plan.fresh('value')}"
    if how == "inner tests":
        folder = f"{root}{pack}/tests"
        plan.module(f"{folder}/__init__.py")
        plan.dotted[f"{folder}/{name}.py"] = f"{pack}.tests.{name}"
    else:
        folder = plan.rng.choice(("tests", "tests", "tests/unit", "test"))
        # The first folder above the test that is not a package comes first on the import path.
        packaged = {"test package": True, "twin roots": False, "test shadow": False}
        if packaged.get(how, plan.rng.random() < 0.25):
            plan.module(f"{folder}/__init__.py")
    plan.paths["test"] = f"{folder}/{name}.py"
    plan.paths["conftest"] = f"{folder}/conftest.py"
    if how.startswith(("twin", "test")):
        plan.copies.append((root, "" if how == "twin roots" else folder + "/"))
        if how != "test package":  # a copy below a package has another full name
            plan.lost = "two owners of one module"
    if how == "stdlib name":
        text, stale = plan.fresh("value"), root + pack + "/json.py"
        spot = plan.spot("stale", Place(stale, text, 3))
        plan.function(stale, "loads", text, spot, line(f"return {text}"))
        plan.notes.append(("stale", spot.events))


def beside(plan: Plan, how: str, place: Place) -> Part:
    """An outside operation next to the call."""
    path, n = place.path, place.name
    out, later, k = plan.fresh("value"), plan.fresh("call"), plan.fresh("value")
    vendor = plan.rng.choice(VENDORS)
    if how == "none":
        return Part()
    if how == "value":
        plan.need(path, "import os")
        return line(f'{out} = os.environ.get("{out.upper()}")', ("do",))
    if how == "call" or how == "guarded call":
        plan.need(path, f"import {vendor}")
        ask = line(f'{out} = {vendor}.get("{later}")', ("outside", "call"))
        if how == "call":
            return ask
        action = join(plan.spot("fallback", place), line(f"{out} = None"))
        lines = (*nest("try:", ask), *nest("except Exception:", action))
        return Part((("try", "try", ask.events, (((), ("any",), action.events),), (), ()),), lines)
    word, _, detail = how.partition(" ")
    if word == "loader":
        target = plan.dotted[plan.paths["core"]]
        if detail == "process":
            plan.need(path, "import subprocess")
            plan.need(path, "import sys")
            text = f'subprocess.run([sys.executable, "-m", "{target}"])'
            return line(text, ("loader", how))
        plan.need(path, "import runpy" if detail == "name" else "import importlib")
        if detail == "name":
            return line(f'runpy.run_module("{target}")', ("loader", how))
        return line(f'importlib.import_module("{target}")', ("note", how))
    if word in {"filled", "unfilled"}:
        plan.need(path, f"import {vendor}")
        spot = plan.spot("callback", place)
        test = out if word == "filled" else f"not {out}"
        token = ("handed", word == "unfilled")
        event = ("outside", "fills"), ("if", "outside state", token, spot.events, ())
        lines = (f"{out} = []", f"{vendor}.fill({out})", *nest(f"if {test}:", spot))
        return Part(event, lines)
    spot = plan.spot("callback", Place(path, k, place.value))
    if detail == "method":
        owner = plan.fresh("type")
        hook = Part((), nest(f"def {later}(self, {k}):", spot, line(f"return {k}")))
        plan.add(path, nest(f"class {owner}:", hook), owner)
        plan.need(path, f"import {vendor}")
        return line(f"{vendor}.send({owner}())", ("hand", how, spot.events))
    plan.function(path, later, k, spot, line(f"return {k}"))
    if detail == "known":
        return line(f"{out} = sorted([{n}], key={later})", ("call", "sort key", spot.events))
    need, text = {
        "exit": ("import atexit", f"atexit.register({later}, {n})"),
        "thread": ("import threading", f"threading.Thread(target={later}, args=({n},)).start()"),
        "list": (f"import {vendor}", f"{vendor}.send([{later}])"),
    }[detail]
    plan.need(path, need)
    return line(text, ("hand", how, spot.events))


def entry(plan: Plan) -> Body:
    """The body of the function that the test calls."""
    d = plan.dims
    error, binding = d.get("error", "none"), d.get("binding", "none")

    def follow(steps: list[str], place: Place) -> Part:
        if not steps:
            return faulty(plan, error, place)
        return before(plan, steps[0], lambda p: follow(steps[1:], p), place)

    def core(place: Place) -> Part:
        steps = d.get("before", "plain").split(" | ")
        if binding == "none":
            if error.endswith("argument"):
                raise Infeasible(error)
            return follow(steps, place)
        term = bound(plan, binding, error, lambda p: follow(steps, p), place)
        return line(f"{plan.fresh('value')} = {term.text}", *term.events)

    def body(place: Place) -> Part:
        first = beside(plan, d.get("outside", "none"), place)
        if d.get("layout") == "stdlib name":
            plan.need(place.path, "import json")
            first = join(line(f'{plan.fresh("value")} = json.loads("1")'), first)
        return join(first, scoped(plan, d.get("policy", "none"), core, place))

    return body


def exercise(plan: Plan, term: Term, unit: bool, user: str) -> Part:
    """The statements of the test. A call that always raises in base is expected to raise."""
    runs = scripts(term.events, False, set())
    roles = tuple(sorted({s.role for s in runs if s.end == "raise"}))
    if roles and all(s.end == "raise" for s in runs):
        names = ", ".join(plan.role(role, user) for role in roles)
        names = f"({names})" if len(roles) > 1 else names
        head = f"with self.assertRaises({names}):"
        if not unit:
            plan.need(user, "import pytest")
            head = f"with pytest.raises({names}):"
        event = ("with", "demand", (), (), roles, term.events)
        return Part((event,), nest(head, line(term.text)))
    out = plan.fresh("value")
    check = plan.rng.choice(
        ("assert [{0}]", "assert len([{0}]) == 1", 'assert "x" in {{"x": {0}}}')
    )
    return Part(term.events, (f"{out} = {term.text}", check.format(out)))


def owners(setup: str) -> tuple[str, ...]:
    """The kinds of test that can have this setup."""
    if setup == "setup_function":
        return ("function",)
    if setup in {"setup_method", "teardown_method", "setup_class"}:
        return ("class", "inherited", "nested class")
    if setup in {"tearDown", "addCleanup"} or "setUp" in setup:
        return ("unittest",)
    if setup.endswith("fixture") and not setup.startswith(("autouse", "idle")):
        return tuple(owner for owner in OWNERS if owner != "unittest")
    return OWNERS


class Stage:
    """The test module while it is being written."""

    def __init__(self, plan: Plan, owner: str) -> None:
        self.plan, self.owner = plan, owner
        self.test, self.conf = plan.paths["test"], plan.paths["conftest"]
        self.early: list[Any] = []
        self.late: list[Any] = []
        self.params: list[str] = []
        self.marks: list[str] = []
        self.methods: list[tuple[str, ...]] = []
        self.shared: list[tuple[str, ...]] = []
        self.head, self.word, self.base = Part(), "def", "TestCase"

    def aid(self, label: str, user: str) -> Term:
        """A library helper with a place to change."""
        plan, lib = self.plan, self.plan.paths["core"]
        name, k = plan.fresh("call"), plan.fresh("value")
        part = plan.spot(label, Place(lib, k, 4))
        plan.function(lib, name, k, part, line(f"return {k}"))
        return Term((("call", "function", part.events),), f"{plan.refer(name, user)}(4)")

    def fixture(
        self, path: str, name: str, *body: Part, options: str = "", param: str = ""
    ) -> None:
        self.plan.need(path, "import pytest")
        mark = f"@pytest.fixture({options})" if options else "@pytest.fixture"
        self.plan.add(path, (mark, *nest(f"def {name}({param}):", *body)))

    def setup(self, how: str) -> None:
        """Everything that runs around the test body, in order."""
        plan, test, conf = self.plan, self.test, self.conf
        name = plan.fresh("value")
        if self.owner not in owners(how):
            raise Infeasible(how)
        if how == "none":
            return
        if how.endswith("fixture") and not how.startswith(("autouse", "idle", "late")):
            self.params.append(name)
        user = conf if "conftest" in how else test
        if how == "tearDown" or how == "teardown_method" or how == "addCleanup":
            last = self.aid("teardown", test)
            self.late.append(("call", how, last.events))
            if how == "addCleanup":
                self.head = line(f"self.addCleanup(lambda: {last.text})")
            else:
                self.methods.append(nest(f"def {how}(self):", line(last.text)))
            return
        first = self.aid("setup", user)
        give = line(f"return {first.text}")
        ran = ("call", how, first.events)
        match how:
            case "fixture" | "conftest fixture" | "module fixture":
                options = 'scope="module"' if how == "module fixture" else ""
                self.fixture(user, name, give, options=options)
            case "yield fixture" | "finalizer fixture":
                last, held = self.aid("teardown", test), plan.fresh("value")
                self.late.append(("call", how, last.events))
                if how == "yield fixture":
                    steps = (f"{held} = {first.text}", f"yield {held}", last.text)
                    self.fixture(test, name, Part((), steps))
                else:
                    end = line(f"request.addfinalizer(lambda: {last.text})")
                    self.fixture(test, name, end, give, param="request")
            case "replaced fixture" | "extended fixture":
                outer = self.aid("outer setup", conf)
                self.fixture(conf, name, line(f"return {outer.text}"))
                extends = how == "extended fixture"
                self.fixture(test, name, give, param=name if extends else "")
                self.early.append(("call" if extends else "hold", "outer", outer.events))
            case "chained fixture":
                outer, other = self.aid("outer setup", test), plan.fresh("value")
                self.fixture(test, other, line(f"return {outer.text}"))
                self.fixture(test, name, give, param=other)
                self.early.append(("call", "outer", outer.events))
            case "late fixture":
                self.fixture(test, name, give)
                self.params.append("request")
                self.head = line(f'request.getfixturevalue("{name}")', ran)
                return
            case "autouse fixture" | "autouse conftest":
                self.fixture(user, name, give, options="autouse=True")
            case "usefixtures":
                self.fixture(test, name, give)
                self.marks.append(f'@pytest.mark.usefixtures("{name}")')
            case "idle fixture":
                self.fixture(test, name, give)
                ran = ("hold", how, first.events)
            case "setup_module" | "setup_function":
                param = "module" if how == "setup_module" else "function"
                plan.add(test, nest(f"def {how}({param}):", line(first.text)))
            case "setUp" | "setup_method":
                self.methods.append(nest(f"def {how}(self):", line(f"self.{name} = {first.text}")))
            case "setUpClass" | "setup_class":
                body = nest(f"def {how}(cls):", line(f"cls.{name} = {first.text}"))
                self.methods.append(("@classmethod", *body))
            case "inherited setUp":
                self.shared.append(nest("def setUp(self):", line(first.text)))
            case "replaced setUp" | "super setUp":
                outer, up = self.aid("outer setup", test), line("super().setUp()")
                self.shared.append(nest("def setUp(self):", line(outer.text)))
                calls = how == "super setUp"
                self.methods.append(
                    nest("def setUp(self):", *((up,) if calls else ()), line(first.text))
                )
                self.early.append(("call" if calls else "hold", "outer", outer.events))
        self.early.append(ran)

    def mark(self, how: str, row: Events) -> Events:
        """Marks decide whether the row runs at all, and whether a failure counts."""
        plan = self.plan
        if how == "none":
            return row
        plan.need(self.test, "import pytest")
        if how in {"skip", "xfail idle"}:
            text = "xfail(run=False, " if how == "xfail idle" else "skip("
            self.marks.append(f'@pytest.mark.{text}reason="later")')
            return ("raise", "skip"), ("hold", how, row)
        if how == "unmet skip":
            self.marks.append('@pytest.mark.skipif(False, reason="later")')
        elif how == "open skip":
            plan.need(self.test, "import sys")
            self.marks.append('@pytest.mark.skipif(sys.platform == "win32", reason="later")')
            return (("skipif", ("on", "", "win32")), *row)
        elif how == "xfail":
            self.marks.append('@pytest.mark.xfail(reason="later")')
            return (("with", "xfail", (), (), ("base",), row),)
        return row

    def write(self, body: Part, marks: str) -> None:
        plan, test = self.plan, self.test
        if marks == "inner skip":
            leave = line('pytest.skip("later")', ("raise", "skip"))
            self.head = join(self.head, plan.when(None, Place(test, "4", 4), leave))
        elif marks == "importorskip":
            self.head = join(line('pytest.importorskip("yaml")', ("note", marks)), self.head)
        body = join(self.head, body)
        held = (
            (("try", "row", body.events, (), (), tuple(self.late)),) if self.late else body.events
        )
        row = self.mark(marks, (*self.early, *held))
        name = "test_" + plan.fresh("call")
        if self.owner == "function":
            head = f"{self.word} {name}({', '.join(self.params)}):"
            plan.add(test, (*self.marks, *nest(head, body)))
            plan.target = (test, name)
        else:
            head = f"{self.word} {name}({', '.join(['self', *self.params])}):"
            methods = [*self.methods, (*self.marks, *nest(head, body))]
            plan.target = (test, f"{self.classes(methods)}.{name}")
        plan.rows.append(row)

    def classes(self, methods: list[tuple[str, ...]]) -> str:
        """Write the owning class, and what it inherits from."""

        def spaced(items: list[tuple[str, ...]]) -> Part:
            return Part((), tuple(t for i, m in enumerate(items) for t in (("",) * bool(i) + m)))

        plan, test = self.plan, self.test
        base, label = "", line(f"{plan.fresh('value')} = 1")
        if self.owner == "unittest":
            plan.need(test, "import unittest")
            base = f"(unittest.{self.base})"
        if self.shared:
            shared = plan.fresh("type")
            plan.add(test, nest(f"class {shared}{base}:", spaced(self.shared)))
            base = f"({shared})"
        if self.owner == "nested class":
            outer, inner = f"Test{plan.fresh('type')}", f"Test{plan.fresh('type')}"
            body = Part((), nest(f"class {inner}:", spaced(methods)))
            plan.add(test, nest(f"class {outer}:", body))
            return f"{outer}.{inner}"
        name = plan.fresh("type")
        if self.owner == "inherited":
            plan.add(test, nest(f"class {name}:", spaced(methods)))
            plan.add(test, nest(f"class Test{plan.fresh('type')}({name}):", label))
            return name
        name = f"{name}Test" if self.owner == "unittest" else f"Test{name}"
        plan.add(test, nest(f"class {name}{base}:", spaced(methods)))
        return name


def compose(plan: Plan) -> None:
    """The general scenario. Every dimension that is not named keeps its plain value."""
    d = plan.dims
    arrange(plan, d.get("layout") or plan.rng.choice(("src", "flat")))
    user, owner = plan.paths["test"], d.get("owner", "function")
    stage = Stage(plan, owner)
    stage.setup(d.get("setup", "none"))
    term = access(plan, d.get("access", "direct"), entry(plan), user)
    if "stale" in plan.paths:
        stale, spot = plan.paths["stale"], Part()
        for name in [name for name, home in plan.home.items() if home == plan.paths["core"]]:
            if name.islower() and not name.startswith("_"):
                k = plan.fresh("value")
                spot = Part() if spot.lines else plan.spot("stale", Place(stale, k, 3))
                plan.notes.append(("stale", spot.events))
                plan.add(stale, nest(f"def {name}({k}):", spot, line(f"return {k}")))
    stage.write(exercise(plan, term, owner == "unittest", user), d.get("marks", "none"))


# Fifth, families with a builder of their own.

# Parameters and a harmless body of the methods that syntax and builtins look up on a class.
METHODS = table("""
__str__ | - | return "x"
__repr__ | - | return "x"
__format__ | spec | return "x"
__bool__ | - | return True
__len__ | - | return 2
__eq__ | other | return True
__ne__ | other | return False
__lt__ | other | return True
__gt__ | other | return True
__hash__ | - | return 1
__add__ | other | return self
__radd__ | other | return self
__iadd__ | other | return self
__neg__ | - | return 1
__abs__ | - | return 1
__int__ | - | return 1
__index__ | - | return 0
__getitem__ | key | return key
__setitem__ | key, value | return None
__delitem__ | key | return None
__contains__ | item | return True
__iter__ | - | return iter((1, 2))
__next__ | - | return 1
__reversed__ | - | return iter(())
__call__ | *parts | return 1
__enter__ | - | return self
__exit__ | *details | return None
__getattr__ | name | return 1
__setattr__ | name, value | return None
__fspath__ | - | return "x"
keys | - | return []
__rmul__ | other | return 1
__rsub__ | other | return 1
__pow__ | other | return 1
__rpow__ | other | return 1
__divmod__ | other | return 1, 1
__round__ | - | return 1
__float__ | - | return 1.0
__complex__ | - | return 1j
__bytes__ | - | return b"x"
__dir__ | - | return []
__delattr__ | name | return None
""")

# Statements on an object {o} (and {p}), then the lookups that they make in turn. In each lookup
# the first method that the class has is the one that runs. "-" works without any of them, and
# "?" only asks whether the class has the method.
USES = table("""
str | {a} = str({o}) | __str__ __repr__ -
print | print({o}) | __str__ __repr__ -
percent | {a} = "%s" % {o} | __str__ __repr__ -
repr | {a} = repr({o}) | __repr__ -
format | {a} = f"{{{o}}}" | __format__ __str__ __repr__ -
format method | {a} = "{{}}".format({o}) | __format__ __str__ __repr__ -
format repr | {a} = f"{{{o}!r}}" | __repr__ -
format str | {a} = f"{{{o}!s}}" | __str__ __repr__ -
nested repr | {a} = str([{o}]) | __repr__ -
truth | if {o}: ;; >{a} = 1 | __bool__ __len__ -
negation | {a} = not {o} | __bool__ __len__ -
or | {a} = {o} or 1 | __bool__ __len__ -
ternary | {a} = 1 if {o} else 2 | __bool__ __len__ -
assert | assert {o} | __bool__ __len__ -
all | {a} = all([{o}]) | __bool__ __len__ -
filter | {a} = list(filter(None, [{o}])) | __bool__ __len__ -
length | {a} = len({o}) | __len__
equal | {a} = {o} == 1 | __eq__ -
equal reversed | {a} = 1 == {o} | __eq__ -
equal itself | {a} = {o} == {o} | __eq__ -
unequal | {a} = {o} != 1 | __ne__ __eq__ -
member | {a} = {o} in [1] | __eq__ -
same member | {a} = {o} in [{o}]
same lists | {a} = [{o}] == [{o}]
identity | {a} = {o} is None
match | match {o}: ;; >case 1: ;; >>{a} = 1 ;; >case _: ;; >>pass | __eq__ -
less | {a} = {o} < 1 | __lt__
less reversed | {a} = 1 < {o} | __gt__
sort pair | {a} = sorted([{o}, {p}]) | __lt__
sort single | {a} = sorted([{o}])
largest | {a} = max({o}, {p}) | __gt__
smallest | {a} = min({o}, {p}) | __lt__
hash | {a} = hash({o}) | __hash__ -
set | {a} = {{{o}}} | __hash__ -
key | {a} = {{{o}: 1}} | __hash__ -
lookup | {a} = {{"x": 1}}.get({o}) | __hash__ -
add | {a} = {o} + 1 | __add__
add reversed | {a} = 1 + {o} | __radd__
sum | {a} = sum([{o}]) | __radd__
grow | {o} += 1 | __iadd__ __add__
negative | {a} = -{o} | __neg__
absolute | {a} = abs({o}) | __abs__
whole | {a} = int({o}) | __int__ __index__
index | {a} = [5, 6][{o}] | __index__
range | {a} = range({o}) | __index__
item | {a} = {o}[0] | __getitem__
item set | {o}[0] = 1 | __setitem__
item deleted | del {o}[0] | __delitem__
contains | {a} = 1 in {o} | __contains__ __iter__
loop | for {a} in {o}: ;; >pass | __iter__
unpack | {a}, {b} = {o} | __iter__
list | {a} = list({o}) | __iter__ | __len__ -
spread | {a} = [*{o}] | __iter__ | __len__ -
set of | {a} = set({o}) | __iter__
iter | {a} = iter({o}) | __iter__
next | {a} = next({o}) | __next__
reversed | {a} = reversed({o}) | __reversed__
call | {a} = {o}() | __call__
with | with {o}: ;; >{a} = 1 | __enter__ | __exit__
missing attribute | {a} = {o}.absent | __getattr__
checked attribute | {a} = hasattr({o}, "absent") | __getattr__ -
present attribute | {a} = {o}.label
attribute set | {o}.size = 1 | __setattr__ -
path | import os ;; . ;; {a} = os.fspath({o}) | __fspath__
kind | {a} = isinstance({o}, str)
stored | {a} = [{o}, {o}]
merge | {a} = {{**{o}}} | keys
as mapping | {a} = dict({o}) | keys
keywords | {a} = dict(**{o}) | keys
update | {a} = {{}} ;; {a}.update({o}) | keys
update in place | {a} = {{}} ;; {a} |= {o} | keys
keys from | {a} = dict.fromkeys([{o}]) | __hash__ -
pairs | {a} = dict([({o}, 1)]) | __hash__ -
key deleted | {a} = {{1: 1}} ;; del {a}[{o}] | __hash__ | __eq__
key popped | {a} = {{"x": 1}} ;; {a}.pop({o}, 1) | __hash__ -
nothing popped | {a} = {{}} ;; {a}.pop({o}, 1)
key default | {a} = {{}} ;; {a}.setdefault({o}, 1) | __hash__ -
key member | {a} = {o} in {{"x": 1}} | __hash__ -
set member | {a} = {o} in {{"x"}} | __hash__ -
set add | {a} = set() ;; {a}.add({o}) | __hash__ -
set discard | {a} = {{"x"}} ;; {a}.discard({o}) | __hash__ -
set union | {a} = {{"x"}}.union([{o}]) | __hash__ -
frozen | {a} = frozenset([{o}]) | __hash__ -
tuple hash | {a} = hash(({o}, 1)) | __hash__ -
join number | {a} = [1] ;; {a} += {o} | __radd__
join items | {a} = [1] ;; {a} += {o} | __iter__ | __len__ -
extend | {a} = [1] ;; {a}.extend({o}) | __iter__ | __len__ -
slice set | {a} = [1] ;; {a}[0:1] = {o} | __iter__
insert | {a} = [1] ;; {a}.insert({o}, 2) | __index__
pop at | {a} = [1, 2] ;; {a}.pop({o}) | __index__
slice | {a} = [1, 2, 3][{o}:] | __index__
repeat | {a} = [1] * {o} | __rmul__ __index__
bytes | {a} = bytes({o}) | __bytes__ __index__ __iter__
byte array | {a} = bytearray({o}) | __index__ __iter__
number base | {a} = int("1", {o}) | __index__
float | {a} = float({o}) | __float__ __index__
complex | {a} = complex({o}) | __complex__ __float__ __index__
round | {a} = round({o}) | __round__
hex | {a} = hex({o}) | __index__
percent number | {a} = "%d" % ({o},) | __int__ __index__
percent repr | {a} = "%r" % ({o},) | __repr__ -
power | {a} = pow({o}, 2) | __pow__
power reversed | {a} = 2**{o} | __rpow__
divided | {a} = divmod({o}, 2) | __divmod__
list plus | {a} = [1] + {o} | __radd__
set minus | {a} = {{1}} - {o} | __rsub__
enumerate | {a} = list(enumerate({o})) | __iter__
zip | {a} = list(zip({o}, [1])) | __iter__
tuple | {a} = tuple({o}) | __iter__ | __len__ -
sum items | {a} = sum({o}) | __iter__
least item | {a} = min({o}) | __iter__
first item | {a} = next(iter({o}), 1) | __iter__
star arguments | print(*{o}) | __iter__ | __len__ -
star rest | {a}, *{b} = {o} | __iter__
map | {a} = list(map({o}, [1])) | __call__
lazy map | {a} = map({o}, [1])
sort key | {a} = sorted([1, 2], key={o}) | __call__
filter call | {a} = list(filter({o}, [1])) | __call__
any | {a} = any([{o}]) | __bool__ __len__ -
and | {a} = {o} and 1 | __bool__ __len__ -
truth of list | {a} = bool([{o}])
count | {a} = [1].count({o}) | __eq__ -
position | {a} = [1].index({o}) | __eq__
tuple equal | {a} = (1, {o}) == (1, 2) | __eq__ -
tuple differs early | {a} = (1, {o}) == (2, 2)
list longer | {a} = [{o}] == [1, 2]
dict equal | {a} = {{1: {o}}} == {{1: 1}} | __eq__ -
dict other keys | {a} = {{1: {o}}} == {{2: 1}}
list less | {a} = [{o}] < [1] | __eq__ __lt__
text of items | {a} = ",".join(map(str, [{o}])) | __str__ __repr__ -
default attribute | {a} = getattr({o}, "absent", 1) | __getattr__ -
attribute deleted | del {o}.size | __delattr__
names | {a} = dir({o}) | __dir__ -
callable | {a} = callable({o}) | ?__call__
sized | {a} = hasattr(type({o}), "__len__") | ?__len__
iterable | from collections.abc import Iterable ;; . ;; {a} = isinstance({o}, Iterable) | ?__iter__
iterable class | from collections.abc import Iterable ;; . ;; {a} = issubclass(type({o}), Iterable)
    | ?__iter__
iterable case | from collections.abc import Iterable ;; . ;; match {o}: ;;
    >case Iterable(): ;; >>{a} = 1 ;; >case _: ;; >>pass | ?__iter__
convertible | import typing ;; . ;; {a} = isinstance({o}, typing.SupportsInt) | ?__int__
path kind | import os ;; . ;; {a} = isinstance({o}, (int, os.PathLike)) | ?__fspath__
""")


def signature(method: str) -> tuple[str, str]:
    params, result = METHODS[method]
    return f"def {method}({'self' if params == '-' else 'self, ' + params}):", result


def implicit(plan: Plan) -> None:
    """Syntax and builtins that run methods nobody calls by name."""
    d = plan.dims
    arrange(plan, plan.rng.choice(("src", "flat")))
    path, user = plan.paths["api"], plan.paths["test"]
    cell, *chained = USES[d["use"]]
    asked = {chain[1:] for chain in chained if chain[0] == "?"}
    lookups = [
        tuple(None if m == "-" else m for m in chain.split())
        for chain in chained
        if chain[0] != "?"
    ]
    edited, form = d["method"], d["form"]
    lacking = form in {"added", "removed"}  # one revision does not have the method
    have = {chain[0] for chain in lookups if None not in chain}
    if d["company"] == "all":
        have |= {name for chain in lookups for name in chain if name}
    hashed = any("__hash__" in chain for chain in lookups)
    if not lacking:
        have.add(edited)
        if hashed and "__eq__" in have:
            have.add("__hash__")
    elif edited in have:
        raise Infeasible("added twice")
    owner, name, n = plan.fresh("type"), plan.fresh("call"), plan.fresh("value")
    words = {key: plan.fresh("value") for key in "abop"}
    # An explicit __eq__ without __hash__ makes the class unhashable.
    if lacking and edited == "__eq__" and hashed and "__hash__" not in have:
        events: list[Any] = [("taint", "equality removes the hash")]
    else:
        events = []
    chains = [
        next((m for m in chain if m is None or m in have or (lacking and m == edited)), None)
        for chain in lookups
    ]
    hooks, spots = [], {}
    for method in sorted(name for name in have if name):
        head, result = signature(method)
        spots[method] = plan.spot("body", Place(path, "4", 4)) if method == edited else Part()
        hooks.append(nest(head, spots[method], line(result)))
    extra: tuple[str, ...] = ()
    if lacking:
        head, result = signature(edited)
        extra = plan.extra("body", form, nest(head, line(result)))
    label = line("label = 1")
    body = [Part((), ("", *hook)) for hook in hooks]
    if form == "inherited":
        top = plan.fresh("type")
        plan.add(path, nest(f"class {top}:", label, *body), top)
        plan.add(path, nest(f"class {owner}({top}):", line("size = 2")), owner)
    else:
        plan.add(path, nest(f"class {owner}:", label, Part((), extra), *body), owner)
    for method in chains:
        if method == edited and lacking:
            events += plan.read("body", "absent")
        elif method:
            events.append(("call", "implicit " + method, spots[method].events))
    plan.notes.append(("class", form, *sorted(name for name in have if name)))
    if edited in asked and lacking:
        events += plan.read("body", "absent")
    elif edited not in chains:
        site = plan.sites["body"]
        events.append(("hold", "method " + edited, (("edit", site, "replaced"),)))
    if d["use"] == "path":
        plan.need(path, "import os")
    made = [f"{words[key]} = {owner}()" for key in "op" if "{" + key in cell]
    steps = Part((), (*made, *code(cell, **words)))
    plan.function(path, name, n, steps, line(f"return {n}"))
    term = Term((("call", "use " + d["use"], tuple(events)),), f"{plan.refer(name, user)}(3)")
    Stage(plan, "function").write(exercise(plan, term, False, user), "none")


# Classes in order of definition with their bases, then the resolution order of the last one.
SHAPES: dict[str, tuple[tuple[tuple[str, str], ...], str]] = {
    "one": ((("A", ""),), "A"),
    "chain": ((("A", ""), ("B", "A")), "BA"),
    "long chain": ((("A", ""), ("B", "A"), ("C", "B")), "CBA"),
    "mixin": ((("A", ""), ("B", "A"), ("M", ""), ("C", "MB")), "CMBA"),
    "diamond": ((("A", ""), ("B", "A"), ("C", "A"), ("D", "BC")), "DBCA"),
    "two lines": ((("A", ""), ("B", "A"), ("C", ""), ("D", "C"), ("E", "BD")), "EBADC"),
}
MEMBERS = ("method", "property", "classmethod", "constructor", "attribute")


def resolved(plan: Plan) -> None:
    """Which definition does an attribute lookup find, and which places does it pass?"""
    d = plan.dims
    arrange(plan, plan.rng.choice(("src", "flat")))
    path, user = plan.paths["api"], plan.paths["test"]
    classes, order = SHAPES[d["shape"]]
    owners, edited, up = d["owners"], d["edited"], d["super"] == "yes"
    member, k, way = d["member"], plan.fresh("value"), d.get("way", "added")
    if up and member == "attribute":
        raise Infeasible("super needs a function")
    if edited in owners and way == "removed":
        raise Infeasible("the class keeps its definition")
    names = {key: plan.fresh("type") for key, _ in classes}
    go = "__init__" if member == "constructor" else plan.fresh("call")
    chain = [key for key in order if key in owners]
    ran = chain if up else chain[:1]
    place = Place(path, "4" if member == "property" else k, 4)
    param = "" if member == "property" else ", " + k
    mark = (f"@{member}",) if member in {"property", "classmethod"} else ()
    head = f"def {go}({'cls' if member == 'classmethod' else 'self'}{param}):"
    end = line("self.size = 1" if member == "constructor" else "return 1")
    events: list[Any] = []
    if edited not in owners:
        plain = (f"{go} = 1",) if member == "attribute" else (*mark, *nest(head, end))
        after = order[order.index(edited) + 1 :]
        passed = any(key in after for key in ran) and (
            up or edited not in order[order.index(ran[0]) :]
        )
        events += plan.read("body", "absent") if passed else ()
    for key, bases in classes:
        body: list[Part] = [line(f"{plan.fresh('value')} = 1")]
        if key == edited and edited not in owners:
            body.append(Part((), plan.extra("body", way, plain)))
        elif key in owners and member == "attribute":
            base, changed = f"{go} = 2", f"{go} = 3"
            body.append(
                Part((), plan.lines("body", [base], [changed]) if key == edited else (base,))
            )
            if key == ran[0] and key == edited:
                events += plan.read("body")
        elif key in owners:
            spot = plan.spot("body", place) if key == edited else Part()
            steps = [spot]
            if up and key != chain[-1]:
                call = f"super().{go}" + ("" if member == "property" else f"({k})")
                above = line(call if member == "constructor" else f"{plan.fresh('value')} = {call}")
                steps = [above, spot] if plan.rng.random() < 0.5 else [spot, above]
            body.append(Part((), ("", *mark, *nest(head, *steps, end))))
            if key in ran:
                events.append(("call", "found", spot.events))
            elif key == edited:
                events.append(("hold", "hidden", spot.events))
        base = f"({', '.join(names[item] for item in bases)})" if bases else ""
        plan.add(path, nest(f"class {names[key]}{base}:", *body), names[key])
    if not any(True for _ in sites(tuple(events))):
        events.append(("hold", "never found", (("edit", plan.sites["body"], "replaced"),)))
    last = plan.refer(names[classes[-1][0]], user)
    text = {
        "method": f"{last}().{go}(3)",
        "classmethod": f"{last}.{go}(3)",
        "constructor": f"{last}(3)",
    }.get(member, f"{last}().{go}")
    plan.notes.append((d["shape"], owners, edited, member, way))
    Stage(plan, "function").write(exercise(plan, Term(tuple(events), text), False, user), "none")


# A name {v} that stands at several levels: the reader, and the levels whose change it enters.
SCOPES = table("""
module | def {f}({n}): ;; >return {n} + {v} | module
local | def {f}({n}): ;; >{v} = {local} ;; >return {n} + {v} | local
parameter | def {f}({n}, {v}=4): ;; >return {n} + {v} | -
enclosing | def {f}({n}): ;; >{v} = {outer} ;; . ;; >def {g}({k}): ;; >>return {k} + {v} ;; . ;;
    >return {g}({n}) | outer
all levels | def {f}({n}): ;; >{v} = {outer} ;; . ;; >def {g}({k}): ;; >>{v} = {local} ;; >>return
    {k} + {v} ;; . ;; >return {g}({n}) | outer local
class body | class {K}: ;; >{v} = {member} ;; . ;; >def {g}(self, {k}): ;; >>return {k} + {v} ;; .
    ;; . ;; def {f}({n}): ;; >return {K}().{g}({n}) | module
through self | class {K}: ;; >{v} = {member} ;; . ;; >def {g}(self, {k}): ;; >>return {k} +
    self.{v} ;; . ;; . ;; def {f}({n}): ;; >return {K}().{g}({n}) | member
instance first | class {K}: ;; >{v} = {member} ;; . ;; >def __init__(self): ;; >>self.{v} = {local}
    ;; . ;; >def {g}(self, {k}): ;; >>return {k} + self.{v} ;; . ;; . ;; def {f}({n}): ;; >return
    {K}().{g}({n}) | local
comprehension | def {f}({n}): ;; >return [{v} for {v} in range({n})] | -
comprehension reads | def {f}({n}): ;; >return [{k} + {v} for {k} in range({n})] | module
loop name | def {f}({n}): ;; >for {v} in (1, 2): ;; >>{n} += {v} ;; >return {n} | -
written first | def {g}(): ;; >global {v} ;; >{v} = {local} ;; . ;; . ;; def {f}({n}): ;; >{g}() ;;
    >return {n} + {v} | local
written later | def {g}(): ;; >global {v} ;; >{v} = {local} ;; . ;; . ;; def {f}({n}): ;; >{n} +=
    {v} ;; >{g}() ;; >return {n} | module local
lambda | {f} = lambda {n}: {n} + {v} | module
nested read | def {f}({n}): ;; >def {g}(): ;; >>return {v} ;; . ;; >return {n} + {g}() | module
nested unread | def {f}({n}): ;; >def {g}(): ;; >>return {v} ;; . ;; >return {n} | -
attribute of same name | class {K}: ;; >{v} = {member} ;; . ;; . ;; def {f}({n}): ;; >return {n} +
    {K}.{v} | member
keyword of same name | def {f}({n}): ;; >return dict({v}={n}) | -
text of same name | def {f}({n}): ;; >return {{"{v}": {n}}}["{v}"] | -
""")
LEVELS = ("module", "outer", "local", "member")


def scoping(plan: Plan) -> None:
    """The same name at several levels: only the one that is found counts."""
    d = plan.dims
    arrange(plan, plan.rng.choice(("src", "flat")))
    path, user = plan.paths["api"], plan.paths["test"]
    cell, entered = SCOPES[d["reader"]]
    level = d["level"]
    if level != "module" and "{" + level + "}" not in cell:
        raise Infeasible(level)
    words = {key: plan.fresh("value") for key in "nvk"}
    words |= {"f": plan.fresh("call"), "g": plan.fresh("call"), "K": plan.fresh("type")}
    texts = {}
    for index, key in enumerate(LEVELS):
        changed = plan.pick("body", str(index + 2), str(index + 7)) if key == level else None
        texts[key] = changed.text if changed else str(index + 2)
    plan.add(path, (f"{words['v']} = {texts['module']}",), words["v"])
    plan.add(path, code(cell, **words, **texts), words["f"])
    kind = "replaced" if level in {"outer", "local"} else "binding"
    event = ("edit", plan.sites["body"], kind)
    events = (("call", "reads " + d["reader"], (event,)),)
    if level not in entered.split():
        events = (("hold", f"{d['reader']} hides {level}", (event,)),)
    term = Term(events, f"{plan.refer(words['f'], user)}(3)")
    Stage(plan, "function").write(exercise(plan, term, False, user), "none")


# An import that may fail: the statement, the name it binds, whether that is there, and which
# part would be missing. A name that is missing raises ImportError, not ModuleNotFoundError.
ASKED = table("""
package | import {v} | {v} | maybe | module
package alias | import {v} as {w} | {w} | maybe | module
package part | from {v} import {w} | {w} | maybe | either
package module | import {v}.{w} as {x} | {x} | maybe | module
loaded package | {w} = importlib.import_module("{v}") | {w} | maybe | module
platform module | import {P} | {P} | maybe | module
release module | import {R} | {R} | maybe | module
platform name | from {Q[0]} import {Q[1]} | {Q[1]} | maybe | name
release name | from math import {S} | {S} | maybe | name
steady module | import {T} | {T} | always | module
steady name | from operator import {U} | {U} | always | name
own module | from {o} import {m} | {m} | always | module
own name | from {o}.{m} import {h} | {h} | always | name
own missing name | from {o}.{m} import {w} | {w} | never | name
new builtin | {x} = {B} | {x} | maybe | feature
new method | {x} = {M[0]} | {x} | maybe | feature
new operator | {x} = {O} | {x} | maybe | feature
new argument | {x} = {A} | {x} | maybe | feature
""")
STORES = {
    "P": ("winreg", "msvcrt", "fcntl", "termios", "pwd", "resource", "curses", "tkinter"),
    "Q": (("os", "fork"), ("os", "startfile"), ("signal", "SIGALRM"), ("socket", "AF_UNIX")),
    "R": ("tomllib", "zoneinfo", "graphlib", "distutils", "imp", "asyncore", "telnetlib"),
    "S": ("cbrt", "exp2", "ulp", "sumprod"),
    "T": ("json", "re", "textwrap", "string", "decimal"),
    "U": ("neg", "pos", "index", "truth"),
    "B": ("aiter", "anext", "EncodingWarning", "ExceptionGroup", "BaseExceptionGroup"),
    "M": (
        ('"ribbon".removeprefix("r")', "removeprefix"),
        ('"ribbon".removesuffix("n")', "removesuffix"),
        ("(6).bit_count()", "bit_count"),
    ),
    "O": ('{"a": 1} | {"b": 2}', "list[int]", "dict[str, int]", "int | str"),
    "A": ("list(zip([1], [2], strict=True))", "sorted(zip([3], [4], strict=True))"),
}
# What a reach claim has to name. Operators and arguments have no plain name.
NAMED = {"platform module": "{P}", "release module": "{R}", "platform name": "{Q[1]}"}
NAMED |= {"release name": "{S}", "new builtin": "{B}", "new method": "{M[1]}"}
NAMED |= {"new operator": "*", "new argument": "*"}
# What fails on a release or a machine without it.
FAILS = {"new builtin": "NameError", "new method": "AttributeError"}
FAILS |= {"new operator": "TypeError", "new argument": "TypeError"}
# Who deals with a missing one, and what that covers.
GUARDS = table("""
same | except {E}: | all
narrow | except ModuleNotFoundError: | module
pair | except ({E}, EOFError): | all
wide | except Exception: | all
widest | except BaseException: | all
named | except {E} as {e}: | all
bare | except: | all
alias | except {G}: | all
second | except OSError: ;; >{e} = 1 ;; except {E}: | all
suppress | contextlib.suppress({E}) | all
suppress wide | contextlib.suppress(Exception) | all
suppress narrow | contextlib.suppress(ModuleNotFoundError) | module
suppress other | contextlib.suppress(OSError) | none
other | except OSError: | none
""")
TOLD = ("value", "early value", "flag", "else", "inline", "definition", "early definition")


def optional(plan: Plan) -> None:
    """A guarded import or a feature of newer releases, and the two branches that it chooses."""
    d = plan.dims
    arrange(plan, plan.rng.choice(("src", "flat")))
    path, user, side = plan.paths["api"], plan.paths["test"], plan.paths["side"]
    statement, bound, there, part = ASKED[d["asked"]]
    head, covers = GUARDS[d["guard"]]
    told, early, manager = d["told"], d["told"].startswith("early"), head.startswith("contextlib")
    defined = told.endswith("definition")
    words: dict[str, Any] = {key: plan.rng.choice(some) for key, some in STORES.items()}
    words |= {key: plan.fresh("value") for key in "wxe"}
    words["v"] = plan.rng.choice((*VENDORS, "uvloop", "lz4", plan.fresh("value") + "_native"))
    words["o"], _, words["m"] = plan.dotted[side].rpartition(".")
    words |= {"G": plan.fresh("constant"), "h": plan.fresh("call")}
    words["E"] = FAILS.get(d["asked"], "ImportError")
    if path == side:
        raise Infeasible("a module that imports itself")
    n, run, flag = plan.fresh("value"), plan.fresh("call"), plan.fresh("constant")
    plan.function(side, words["h"], n, line(f"return {n}"))
    ask, name = statement.format(**words), bound.format(**words)
    missed = covers == "all" or covers == "module" and part not in {"name", "feature"}
    token: Any = there != "never"
    if part == "feature":
        if covers == "module":
            raise Infeasible("an import error")
    if there == "maybe" and missed:
        token = "there", NAMED.get(d["asked"], "{v}").format(**words)
    if there == "never" and not missed:
        raise Infeasible("the module cannot be imported")
    if manager and told in {"value", "else", "inline", "definition"}:
        raise Infeasible("a manager has no handler")
    if defined and (
        part in {"module", "feature"} or name in {"fork", "startfile", "SIGALRM", "AF_UNIX"}
    ):
        raise Infeasible("not a function of one number")
    local = d["moment"] == "function"
    if told == "inline" and not local:
        raise Infeasible("nothing runs in the test")
    place = Place(path, n, 3)
    yes, no = plan.spot("there", place), plan.spot("gone", place)
    if defined and yes.lines:
        raise Infeasible("outside code")
    before: tuple[str, ...] = ()
    good, bad = [ask], [f"{name} = None"]
    test = f"{name} is None"
    if told == "flag" or told == "else":
        good += [f"{flag} = True"] if told == "flag" else []
        bad, test = [f"{flag} = False"], f"not {flag}"
        before = (f"{flag} = False",) if manager else ()
    elif early:
        before, bad = (f"{name} = None",), ["pass"]
    if defined:
        slow = nest(f"def {name}({n}):", no, line(f"return {n}"))
        before, bad = ((*slow, ""), ["pass"]) if early else ((), [*slow])
    otherwise = Part()
    if told == "else":
        otherwise = line(f"{flag} = True")
    elif told == "inline":
        bad, otherwise = [*(no.lines or (f"{words['e']} = 2",))], yes
    if manager:
        plan.need(path, "import contextlib")
        asking = (*before, *nest(f"with {head.format(**words)}:", Part((), tuple(good))))
    else:
        *first, last = code(head, **words)
        asking = (*before, *nest("try:", Part((), tuple(good))), *first)
        asking += nest(last, Part((), tuple(bad)))
        asking += nest("else:", otherwise) if otherwise.lines else ()
    if d["guard"] == "alias":
        plan.add(path, (f"{words['G']} = {words['E']}",), words["G"])
    if d["asked"] == "loaded package":
        plan.need(path, "import importlib")
    if not local:
        plan.add(path, asking)
    follow = nest(f"if {test}:", no) if no.lines else ()
    if yes.lines:
        follow = nest(f"if {test}:", line(f"{words['e']} = 2"), Part()) + nest("else:", yes)
    follow = () if told == "inline" else follow
    if defined:
        follow = (f"{words['x']} = {name}({n})",)
    body = Part((), (*(asking if local else ()), *follow))
    plan.function(path, run, n, body, line(f"return {n}"))
    events = (("if", "present", token, yes.events, no.events),)
    plan.notes.append(("guard", d["asked"], d["guard"], told, d["moment"]))
    term = Term((("call", "guarded", events),), f"{plan.refer(run, user)}(3)")
    Stage(plan, "function").write(exercise(plan, term, False, user), "none")


PATCH_TOOLS = (
    *("monkeypatch object", "monkeypatch name", "monkeypatch context", "with name"),
    *("with object", "decorator", "start stop", "assignment", "fixture", "autouse fixture"),
    *("setUp", "with value", "with error", "with wraps", "class decorator"),
)
MOMENTS = ("active", "late", "undone", "around")
LOOKUPS = ("own", "module", "default", "table")


def patched(plan: Plan) -> None:
    """A replaced helper: who is patched, when, and where the caller looks the helper up."""
    d = plan.dims
    arrange(plan, plan.rng.choice(("src", "flat")))
    home, user, test = plan.paths["core"], plan.paths["side"], plan.paths["test"]
    tool, moment, lookup, owner = d["tool"], d["moment"], d["lookup"], d["patched"]
    helper, fake, run = plan.fresh("call"), plan.fresh("call"), plan.fresh("call")
    n, k = plan.fresh("value"), plan.fresh("value")
    place = Place(home, k, 3)
    original, stand_in = plan.spot("original", place), plan.spot("replacement", place)
    plan.function(home, helper, k, original, line(f"return {k}"))
    plan.function(home, fake, k, stand_in, line("return 0"))
    if owner == "home" and lookup == "module" or owner == "user" and lookup == "own":
        works = True
    elif owner == "user" and lookup == "module":
        raise Infeasible("the caller has no such name")
    else:
        works = False  # the caller kept its own reference
    here = plan.refer(helper, user, "module" if lookup == "module" else "far")
    params = n
    called = f"{here}({n})"
    if lookup == "default":
        step = plan.fresh("call")
        params, called = f"{n}, {step}={here}", f"{step}({n})"
    elif lookup == "table":
        table = plan.fresh("constant")
        plan.add(user, (f"{table} = [{here}]",), table)
        called = f"{table}[0]({n})"
    caught_here = plan.spot("handler", Place(user, n, 3))
    layer = plan.spot("caller", Place(user, n, 3))
    out = plan.fresh("value")
    lines = (
        *nest("try:", line(f"{out} = {called}")),
        *nest("except ValueError:", caught_here, line(f"{out} = 0")),
    )
    plan.function(user, run, params, layer, Part((), lines), line(f"return {out}"))
    call = f"{plan.refer(run, test)}(3)"

    raising = tool == "with error"
    swapped: Events = (("call", "replacement", stand_in.events),)
    if raising:
        swapped = (("raise", "other"),)
    elif tool == "with value":
        swapped = (("note", "canned value"),)
    elif tool == "with wraps":
        swapped = (("call", "wrapped", original.events),)

    def calling(active: bool) -> Events:
        inner = swapped if active and works else (("call", "function", original.events),)
        handler = ((), ("other",), caught_here.events)
        return (("call", "function", (*layer.events, ("try", "try", inner, (handler,), (), ()))),)

    where = plan.dotted[home if owner == "home" else user]
    name = f'"{where}.{helper}"'
    package, _, stem = where.rpartition(".")
    unit = tool == "setUp"
    stage = Stage(plan, "unittest" if unit else "function")
    if (
        tool in {"monkeypatch object", "monkeypatch context", "with object", "assignment"}
        or raising
    ):
        plan.need(test, f"from {package} import {stem}" if package else f"import {stem}")
    new = plan.refer(fake, test)
    if not tool.startswith(("monkeypatch", "assignment", "fixture", "autouse")):
        plan.need(test, "from unittest import mock")
    text = {
        "monkeypatch object": f'monkeypatch.setattr({stem}, "{helper}", {new})',
        "monkeypatch name": f"monkeypatch.setattr({name}, {new})",
        "monkeypatch context": f'patch.setattr({stem}, "{helper}", {new})',
        "with object": f'mock.patch.object({stem}, "{helper}", {new})',
        "with value": f"mock.patch({name}, return_value=4)",
        "with error": f'mock.patch.object({stem}, "{helper}", side_effect=ValueError)',
        "with wraps": f"mock.patch({name}, wraps={plan.refer(helper, test)})",
    }.get(tool, f"mock.patch({name}, {new})")
    before_call, after_call = Part(calling(False), (call,)), Part(calling(True), (call,))
    plain = Part(calling(False), (call,))
    unused = ("hold", "original", original.events), ("hold", "replacement", stand_in.events)
    plan.notes.append(("patch", tool, moment, lookup, owner))
    check = line("assert True", *unused)
    if tool in {"fixture", "autouse fixture"}:
        if moment != "active":
            raise Infeasible(moment)
        title = plan.fresh("value")
        options = "autouse=True" if tool.startswith("autouse") else ""
        body = line(f"monkeypatch.setattr({name}, {new})")
        stage.fixture(test, title, body, options=options, param="monkeypatch")
        if not options:
            stage.params.append(title)
        return stage.write(join(after_call, check), "none")
    if tool == "setUp":
        if moment not in {"active", "undone"}:
            raise Infeasible(moment)
        patcher = plan.fresh("value")
        start = (f"self.{patcher} = {text}", f"self.{patcher}.start()")
        stop = line(f"self.{patcher}.stop()")
        if moment == "active":
            stage.methods.append(nest("def tearDown(self):", stop))
        stage.methods.insert(0, nest("def setUp(self):", Part((), start)))
        body = join(stop, plain) if moment == "undone" else after_call
        return stage.write(join(body, check), "none")
    if tool == "decorator" or tool == "class decorator":
        if moment != "active":
            raise Infeasible(moment)
        if tool == "decorator":
            stage.marks.append(f"@{text}")
            return stage.write(join(after_call, check), "none")
        # A patch on a class covers its tests and not the fixtures that ran before.
        stage = Stage(plan, "class")
        title = plan.fresh("value")
        stage.methods.append(("@pytest.fixture(autouse=True)", *nest(f"def {title}(self):", plain)))
        plan.need(test, "import pytest")
        stage.early.append(("call", "fixture", plain.events))
        stage.write(join(after_call, check), "none")
        block = plan.module(test).blocks[-1]
        plan.module(test).blocks[-1] = (f"@{text}", *block)
        return None
    if tool.startswith("monkeypatch") and tool != "monkeypatch context":
        stage.params.append("monkeypatch")
        on, off = (line(text),), (line("monkeypatch.undo()"),)
    elif tool == "start stop":
        patcher = plan.fresh("value")
        on = line(f"{patcher} = {text}"), line(f"{patcher}.start()")
        off = (line(f"{patcher}.stop()"),)
    elif tool == "assignment":
        kept = plan.fresh("value")
        on = line(f"{kept} = {stem}.{helper}"), line(f"{stem}.{helper} = {new}")
        off = (line(f"{stem}.{helper} = {kept}"),)
    else:
        head = f"with {text}:"
        idle = line("assert True")
        if tool == "monkeypatch context":
            stage.params.append("monkeypatch")
            head, idle = "with monkeypatch.context() as patch:", line(text)
            after_call = Part(after_call.events, (text, *after_call.lines))
        inside = Part(after_call.events, nest(head, after_call))
        empty = Part((), nest(head, idle))
        steps = {
            "active": (inside,),
            "late": (before_call, empty),
            "undone": (empty, plain),
            "around": (before_call, inside, plain),
        }[moment]
        return stage.write(join(*steps, check), "none")
    steps = {
        "active": (*on, after_call, *off),
        "late": (before_call, *on, *off),
        "undone": (*on, *off, plain),
        "around": (before_call, *on, after_call, *off),
    }[moment]
    stage.write(join(*steps, check), "none")
    return None


# How a function uses asyncio: earlier lines, an expression, and what it needs. `start` runs the
# coroutine {c}, or raises when a loop is running already. `need` raises when none is running.
# `ask` may raise when none is running, because an earlier `asyncio.run` took the loop of the
# thread away and newer releases make no other one. A reach claim has to say that it returns, unless
# nothing can take the error. `gone` always raises.
LOOPS = table("""
run | - | asyncio.run({c}) | start
own loop | - | asyncio.new_event_loop().run_until_complete({c}) | start
kept loop | {x} = asyncio.new_event_loop() | {x}.run_until_complete({c}) | start
closed loop | {x} = asyncio.new_event_loop() ;; {x}.close() | {x}.run_until_complete({c}) | gone
thread loop | - | asyncio.get_event_loop().run_until_complete({c}) | ask, start
loop | - | asyncio.get_event_loop() | ask
loop after run | asyncio.run({c}) | asyncio.get_event_loop() | gone
running loop | - | asyncio.get_running_loop() | need
current task | - | asyncio.current_task() | need
""")
DRIVERS = ("plain", "mark", "case", "nested run", "awaited")
TAMERS: dict[str, tuple[str, tuple[str, ...]]] = {
    "same": ("except RuntimeError:", ("runtime",)),
    "wide": ("except Exception:", ("any",)),
    "other": ("except KeyError:", ("key",)),
    "suppress": ("with contextlib.suppress(RuntimeError):", ("runtime",)),
}


def looped(plan: Plan) -> None:
    """Calls that depend on whether an event loop is running."""
    d = plan.dims
    arrange(plan, plan.rng.choice(("src", "flat")))
    path, user, driver = plan.paths["api"], plan.paths["test"], d["driver"]
    n, k, a, x = (plan.fresh("value") for _ in range(4))
    run, inner, place = plan.fresh("call"), plan.fresh("call"), Place(path, n, 3)
    earlier, text, needs = LOOPS[d["uses"]]
    busy, fails = driver != "plain", ("raise", "runtime")
    if d["uses"] == "loop after run" and busy:
        raise Infeasible("the first run fails")
    plan.need(path, "import asyncio")
    first, attempt = Part(), Part()
    if "{c}" in earlier + text:
        inside = plan.spot("inside", Place(path, k, 3))
        plan.add(path, nest(f"async def {inner}({k}):", inside, line(f"return {k}")), inner)
        runs: Any = ("call", "coroutine", inside.events)
    head, classes = TAMERS[d["guard"]]
    acts: list[Any] = []
    for what in needs.split(", "):
        if what == "start":
            acts.append(fails if busy else runs)
        elif what == "gone" or what == "need" and not busy:
            acts.append(fails)
        elif what == "ask" and not busy and caught("runtime", classes):
            acts.append(("if", "loop", ("there", "get_event_loop"), (), (fails,)))
    words = {"c": f"{inner}({n})", "x": x}
    first = Part((runs,) if "{c}" in earlier else (), code(earlier, **words))
    attempt = line(f"{a} = {text.format(**words)}", *acts)
    handler, other = plan.spot("handler", place), plan.spot("else", place)
    leave = plan.give(place) if d["then"] == "return" else Part()
    after = plan.spot("after", place)
    if d["guard"] == "suppress":
        if leave.lines or handler.lines or other.lines:
            raise Infeasible("a manager has no handler")
        plan.need(path, "import contextlib")
        tried = Part((("with", "suppress", (), (), classes, attempt.events),), nest(head, attempt))
    else:
        act = join(handler, leave)
        lines = (*nest("try:", attempt), *nest(head, act))
        lines += nest("else:", other) if other.lines else ()
        parts = attempt.events, (((), classes, act.events),), other.events, ()
        tried = Part((("try", "try", *parts),), lines)
    body = nest(f"def {run}({n}):", first, tried, after, line(f"return {n}"))
    plan.add(path, (f"async {body[0]}", *body[1:]) if driver == "awaited" else body, run)
    events = (("call", "function", (*first.events, *tried.events, *after.events)),)
    term = Term(events, f"{plan.refer(run, user)}(3)")
    stage = Stage(plan, "unittest" if driver == "case" else "function")
    if driver == "nested run":
        main = plan.fresh("call")
        plan.need(user, "import asyncio")
        plan.add(user, nest(f"async def {main}():", line(f"return {term.text}")))
        term = Term(events, f"asyncio.run({main}())")
    elif busy:
        stage.word, stage.base = "async def", "IsolatedAsyncioTestCase"
        if driver != "case":
            plan.need(user, "import pytest")
            stage.marks.append("@pytest.mark.asyncio")
        if driver == "awaited":
            term = Term(events, f"await {term.text}")
    plan.notes.append(("loop", driver, d["uses"], d["guard"]))
    stage.write(exercise(plan, term, driver == "case", user), "none")


# Changed module statements: fixed lines before, base, head, and whether it only binds names.
STARTUP = table("""
constant | - | {v} = 3 | {v} = 4 | names
annotated | - | {v}: int = 3 | {v}: int = 4 | names
computed | - | {v} = dict(size=1) | {v} = dict(size=2) | names
list | - | {v} = [1, 2] | {v} = [1, 2, 3] | names
augmented | {v} = 3 | {v} += 1 | {v} += 2 | names
function default | - | def {v}({w}=1): | def {v}({w}=2): | names
class base | class {K}: ;; >pass | class {v}: | class {v}({K}): | names
name added | - | - | {v} = 4 | names
name removed | - | {v} = 4 | - | names
function added | - | - | def {v}(): ;; >return 1 | names
class added | - | - | class {v}: ;; >pass | names
function removed | - | def {v}(): ;; >return 1 | - | names
class removed | - | class {v}: ;; >pass | - | names
import added | - | - | import json | names
import removed | - | import json | - | names
module docstring | - | "Before." | "After." | names
comment | - | # before | # after | names
main guard | - | if __name__ == "__main__": ;; >print(1) | if __name__ == "__main__": ;; >print(2)
    | names
typing block | from typing import TYPE_CHECKING | if TYPE_CHECKING: ;; >{v} = 3 | if TYPE_CHECKING:
    ;; >{v} = 4 | names
item set | {T} = {{}} | {T}["x"] = 1 | {T}["x"] = 2 | effect
appended | {T} = [] | {T}.append(1) | {T}.append(2) | effect
outside call | import logging | logging.basicConfig(level=10) | logging.basicConfig(level=20) |
    effect
looped | {T} = {{}} | for {v} in (1, 2): ;; >{T}[{v}] = 1 | for {v} in (1, 3): ;; >{T}[{v}] = 1 |
    effect
own call | {T} = [] ;; . ;; . ;; def {w}({k}): ;; >{T}.append({k}) ;; . | {w}(1) | {w}(2) | effect
registered | {T} = {{}} ;; . ;; . ;; def {w}({k}): ;; >{T}[{k}.__name__] = {k} ;; >return {k} ;; .
    | - | @{w} ;; def {v}(): ;; >return 1 | effect
hooked subclass | {T} = [] ;; . ;; . ;; class {K}: ;; >def __init_subclass__(cls): ;;
    >>{T}.append(cls) ;; . | - | class {v}({K}): ;; >pass | effect
attribute set | class {K}: ;; >pass ;; . | {K}.{v} = 1 | {K}.{v} = 2 | effect
""")

# How the test meets the changed name {v}: module lines after the change, an expression in the
# function that the test calls, and what evaluating it means.
READS = table("""
never | - | 0 | none
read | - | {v} | read
skipped | - | 0 and {v} | dead
shadowed | - | [{v} for {v} in (1, 2)] | none
copied | {c} = [{v}] | {c} | derived
copied unread | {c} = [{v}] | 0 | none
decided | {c} = 1 if {v} else 2 | {c} | derived
default used | def {f}({k}={v}): ;; >return {k} | {f}() | derived
default given | def {f}({k}={v}): ;; >return {k} | {f}(5) | none
in function | def {f}(): ;; >return {v} | {f}() | read
in idle function | def {f}(): ;; >return {v} | 0 | none
class value | class {C}: ;; >{k} = {v} | {C}.{k} | derived
class value unread | class {C}: ;; >{k} = {v} | {C}.__name__ | none
""")
NAMES = ("constant", "annotated", "computed", "list", "augmented")


def started(plan: Plan) -> None:
    """A changed statement at module level, and what the test sees of it."""
    d = plan.dims
    arrange(plan, plan.rng.choice(("src", "flat")))
    path, user = plan.paths["core"], plan.paths["test"]
    form, how, route = d["form"], d["read"], d["route"]
    *texts, effect = STARTUP[form]
    after, text, meaning = READS[how]
    if form not in NAMES and how != "never":
        raise Infeasible(how)
    words = {key: plan.fresh("value") for key in "vwkc"}
    words |= {"T": plan.fresh("constant"), "f": plan.fresh("call")}
    words |= {"K": plan.fresh("type"), "C": plan.fresh("type")}
    rest = ("    return 1",) if form == "function default" else ()
    rest = ("    pass",) if form == "class base" else rest
    fixed, base, head, later = (code(cell, **words) for cell in (*texts, after))
    if fixed:
        plan.add(path, fixed)
    plan.add(path, (*plan.lines("body", base, head), *rest), words["v"])
    if later:
        plan.add(path, later)
    if effect == "effect" and route not in {"unimported", "never imported late"}:
        plan.harm.append("a changed module statement has an effect")
    name, n = plan.fresh("call"), plan.fresh("value")
    home, seen = path, text.format(**words)
    first = Part()
    if route in {"unimported", "imported late", "never imported late"}:
        if how != "never" and (how != "read" or route != "imported late"):
            raise Infeasible(route)
        home, stem = plan.paths["side"], plan.dotted[path].rpartition(".")[2]
        source = f"from .{stem} import {words['v']}" if how == "read" else f"from . import {stem}"
        if route == "imported late":
            first = line(source)
        elif route == "never imported late":
            plan.function(home, words["f"], "", line(source))
    if route == "other module":
        if how not in {"never", "read", "skipped"}:
            raise Infeasible(route)
        home = plan.paths["side"]
        plan.refer(words["v"], home, "far") if how != "never" else None
        plan.need(home, f"import {plan.dotted[path]}") if how == "never" else None
    plan.function(home, name, n, first, line(f"return [{n}, {seen}]"))
    event = {"read": plan.read("body"), "derived": plan.derived("body")}.get(meaning, ())
    if not event:
        event = (*first.events, ("hold", f"{form} {how}", plan.read("body")))
    if route == "from the test" and meaning == "read":
        seen = plan.refer(words["v"], user)
        term = Term(event, f"[{seen}]")
    elif route == "from the test":
        raise Infeasible(route)
    else:
        term = Term((("call", "function", event),), f"{plan.refer(name, user)}(3)")
    plan.notes.append(("startup", form, how, route))
    Stage(plan, "function").write(exercise(plan, term, False, user), "none")


ROWS = {"hit": 9, "miss": 1, "hit skipped": 8, "miss skipped": 2, "hit open": 7}
STYLES = ("rows", "stacked", "fixture rows", "class rows", "two owners")


def tabled(plan: Plan) -> None:
    """Several rows of one test. Each has its own value, and may be skipped."""
    d = plan.dims
    kinds = d["rows"].split(", ")
    values = [ROWS[kind] + 10 * i * (ROWS[kind] > 5) for i, kind in enumerate(kinds)]

    def reached(own: Plan, value: int) -> Term:
        own.value = value
        arrange(own, own.rng.choice(("src", "flat")))
        return access(own, "direct", entry(own), own.paths["test"])

    # The text is the same for every row. Only the records depend on its value.
    events = [reached(Plan(d, plan.side), value).events for value in values]
    text = reached(plan, values[0]).text
    user, style = plan.paths["test"], d["style"]
    plan.need(user, "import pytest")
    n = plan.fresh("value")
    old = f"({values[0]})"
    call = text.replace(old, f"({n})")
    items, rows = [], []
    for value, kind, row in zip(values, kinds, events, strict=True):
        mark = {
            "skipped": 'pytest.mark.skip(reason="later")',
            "open": 'pytest.mark.skipif(sys.platform == "win32", reason="later")',
        }.get(kind.partition(" ")[2])
        items.append(f"pytest.param({value}, marks={mark})" if mark else str(value))
        if kind.endswith("skipped"):
            row = (("raise", "skip"), ("hold", "skipped row", row))
        elif kind.endswith("open"):
            plan.need(user, "import sys")
            row = (("skipif", ("on", "", "win32")), *row)
        rows.append(row)
    body = line(f"assert [{call}]")
    name, table = "test_" + plan.fresh("call"), f"[{', '.join(items)}]"
    mark_line = f'@pytest.mark.parametrize("{n}", {table})'
    if style == "rows":
        plan.add(user, (mark_line, *nest(f"def {name}({n}):", body)))
    elif style == "stacked":
        m = plan.fresh("value")
        plan.add(
            user,
            (mark_line, f'@pytest.mark.parametrize("{m}", ["x"])')
            + nest(f"def {name}({n}, {m}):", body),
        )
    elif style == "fixture rows":
        plan.add(
            user,
            (
                f"@pytest.fixture(params={table})",
                *nest(f"def {n}(request):", line("return request.param")),
            ),
        )
        plan.add(user, nest(f"def {name}({n}):", body))
    elif style == "class rows":
        owner = f"Test{plan.fresh('type')}"
        plan.add(
            user,
            (mark_line, *nest(f"class {owner}:", Part((), nest(f"def {name}(self, {n}):", body)))),
        )
        name = f"{owner}.{name}"
    else:
        if any(" " in kind for kind in kinds):
            raise Infeasible(style)
        owner = plan.fresh("type")
        inner = Part(
            (), nest(f"def {name}(self):", line(f"assert [{text.replace(old, f'(self.{n})')}]"))
        )
        plan.add(user, nest(f"class {owner}:", inner))
        for value in values:
            plan.add(
                user, nest(f"class Test{plan.fresh('type')}({owner}):", line(f"{n} = {value}"))
            )
        name = f"{owner}.{name}"
    plan.rows = rows
    plan.target = (user, name)
    plan.notes.append(("rows", style))


# The families: which values of which dimensions meet each other.


class Scenario(NamedTuple):
    """One choice. Its records and text are written on demand."""

    family: str
    choice: tuple[tuple[str, str], ...]


class Written(NamedTuple):
    base: dict[str, str]
    head: dict[str, str]
    path: str
    qual: str
    where: dict[str, dict[int, set[tuple[str, int]]]]
    expected: Expected


BUILDERS: dict[str, Callable[[Plan], None]] = {
    "implicit": implicit,
    "guard": optional,
    "loop": looped,
    "resolution": resolved,
    "scope": scoping,
    "patch": patched,
    "startup": started,
    "rows": tabled,
}


def written(scenario: Scenario) -> tuple[dict[str, Plan], Program]:
    """Write both revisions of a scenario. A place that never appears makes it infeasible."""
    dims = dict(scenario.choice)
    dims.setdefault("site", "body")
    plans = {}
    for side in SIDES:
        plan = Plan(dims, side)
        BUILDERS.get(scenario.family, compose)(plan)
        if plan.placed != set(plan.sites):
            raise Infeasible(", ".join(sorted(set(plan.sites) - plan.placed)))
        plans[side] = plan
    base = plans["base"]
    if base.target != plans["head"].target:
        raise ValueError("The revisions name different tests")
    rows = {side: tuple(plan.rows) for side, plan in plans.items()}
    # Where the files are and how the change looks are mechanisms of their own when chosen.
    chosen = tuple(
        (key, dims[key]) for key in ("change", "classes", "marks", "owner") if key in dims
    )
    layout = dims.get("layout", "src")
    chosen += (("layout", "src" if layout == "flat" else layout),)
    return plans, Program(rows, tuple(base.harm), (*base.notes, *chosen), base.lost)


def expected(scenario: Scenario) -> Expected:
    """The outcome that the records call for."""
    return decide(written(scenario)[1])


def write(scenario: Scenario) -> Written:
    """The inert text of both revisions with the outcome that the records call for."""
    plans, program = written(scenario)
    texts, where = {}, {}
    for side, plan in plans.items():
        texts[side], where[side] = plan.finish()
    for old, new in plans["base"].copies:
        for path, text in list(texts["base"].items()):
            if path.startswith(old) and not path.startswith("test"):
                for side in SIDES:
                    texts[side][new + path.removeprefix(old)] = text
    path, qual = plans["base"].target
    return Written(texts["base"], texts["head"], path, qual, where, decide(program))


def grid(family: str, **values: Iterable[str]) -> Iterator[Scenario]:
    """Every combination."""
    for row in product(*values.values()):
        yield Scenario(family, tuple(sorted(zip(values, row, strict=True))))


INNER = ("handler", "clause", "policy", "else", "final", "after", "enter", "leave")
CALLED = ("body", "argument", "default", "condition")
LAYER = ("layer", "layer after", "decorator", "unused", "override")
AROUND = ("setup", "teardown", "outer setup", "stale")
SECOND = ("second handler", "second clause", "second policy")
PLACES = (*CALLED, *INNER, *SECOND, *LAYER, *AROUND, "callback", "fallback")
FAR = "__repr__ __len__ __eq__ __iter__ __call__ __getattr__ __hash__ __add__".split()

# The dimensions of the general scenario, for pairwise coverage.
WIDE: dict[str, tuple[str, ...]] = {
    "access": ACCESS,
    "policy": POLICIES,
    "before": BEFORE,
    "site": PLACES,
    "setup": SETUPS,
    "binding": ("none", *BINDINGS),
    "change": tuple(CHANGES),
    "outside": OUTSIDE,
    "layout": LAYOUTS,
    "marks": MARKS,
    "error": ERRORS,
    "owner": OWNERS,
}
PLAIN = {"access": "direct", "before": "plain", "change": "value", "layout": "src"}
PLAIN |= {"owner": "function", "site": "body"}

# One context in which each place exists. Every other place is part of any scenario.
NEEDS = {
    name: dict(pair.split(": ") for pair in cells[0].split(", "))
    for name, cells in table("""
argument | binding: positional
default | binding: default
condition | before: if true
handler | policy: same/pass, error: early
second handler | policy: second/pass, error: early
clause | policy: same/pass, error: early
second clause | policy: second/pass, error: early
policy | policy: same/again true, error: early
second policy | policy: second/again true, error: early
else | policy: same/pass
final | policy: same/pass
after | policy: same/pass
enter | policy: manager drop
leave | policy: manager drop
layer | access: factory
layer after | access: decorator
decorator | access: decorator
unused | access: factory picks true
override | access: inherited method
setup | setup: fixture
teardown | setup: yield fixture
outer setup | setup: chained fixture
stale | layout: stale module
callback | outside: callback exit
fallback | outside: guarded call
""").items()
}


def feasible(choice: dict[str, str], family: str = "wide") -> Scenario | None:
    scenario = Scenario(family, tuple(sorted(choice.items())))
    try:
        written(scenario)
    except Infeasible:
        return None
    return scenario


def rotating(
    family: str, places: tuple[str, ...], step: int, **values: Iterable[str]
) -> Iterator[Scenario]:
    """Every combination once, at the first possible place. The place to start from moves on."""
    for index, row in islice(enumerate(product(*values.values())), 0, None, step):
        choice = dict(zip(values, row, strict=True))
        turn = index * 7 % len(places)
        for site in places[turn:] + places[:turn]:
            found = feasible({**choice, "site": site}, family)
            if found:
                yield found
                break


def exhaustive() -> Iterator[Scenario]:
    """Products that are small enough to be written out in full."""
    yield from grid(
        "access",
        access=ACCESS,
        site=("body", *LAYER, "after"),
        before=("plain", "if false", "if open", "return true", "raise open", "loop two"),
    )
    yield from grid("flow", before=(f"{a} | {b}" for a in BEFORE for b in BEFORE), site=["body"])
    yield from grid("flow", before=BEFORE, site=("body", "condition"))
    sides = [f"fact {name} {side}" for name in FACTS for side in ("yes", "no")]
    outer = ("", "loop two | ", "if true | ")
    yield from grid("value", before=(a + b for a in outer for b in sides), site=["body"])
    yield from grid(
        "change",
        change=CHANGES,
        before=("plain", "if false", "return open", "raise open", "loop two", "and true"),
        site=("body", "setup", "handler", "after"),
        policy=("none", "same/pass"),
        error=("none", "early"),
        setup=("none", "fixture"),
    )
    yield from grid(
        "outside",
        outside=OUTSIDE,
        site=("body", "callback", "fallback", "after"),
        policy=("none", "any/pass", "same/pass"),
        before=("plain", "if false", "if open", "raise open"),
    )
    lists = (", ".join(row) for size in (1, 2, 3) for row in product(ROWS, repeat=size))
    yield from grid("rows", rows=lists, style=STYLES, limit=["5"], before=["over"], site=["body"])
    yield from grid("scope", reader=SCOPES, level=LEVELS, site=["body"])
    routes = ("same module", "other module", "from the test", "unimported")
    routes += ("imported late", "never imported late")
    yield from grid("startup", form=STARTUP, read=READS, route=routes, site=["body"])
    yield from grid(
        "patch",
        tool=PATCH_TOOLS,
        moment=MOMENTS,
        lookup=LOOKUPS,
        patched=("user", "home"),
        site=("original", "replacement", "handler", "caller"),
    )
    for use, (_, *lookups) in USES.items():
        near = dict.fromkeys(" ".join(lookups).replace("?", "").split())
        near.pop("-", None)
        yield from grid(
            "implicit",
            use=[use],
            method=(*near, *(name for name in FAR if name not in near)),
            form=("body", "added", "removed", "inherited"),
            company=("needed", "all"),
            site=["body"],
        )
    yield from grid(
        "guard",
        asked=ASKED,
        guard=GUARDS,
        told=TOLD,
        moment=("module", "function"),
        site=("gone", "there"),
    )
    yield from grid(
        "loop",
        driver=DRIVERS,
        uses=LOOPS,
        guard=TAMERS,
        then=("pass", "return"),
        site=("inside", "handler", "else", "after"),
    )
    for shape, (classes, _) in SHAPES.items():
        keys = [key for key, _ in classes]
        some = [c for size in range(1, len(keys) + 1) for c in combinations(keys, size)]
        yield from grid(
            "resolution",
            shape=[shape],
            owners=("".join(owners) for owners in some),
            edited=keys,
            super=("no", "yes"),
            way=("added", "removed"),
            member=MEMBERS if len(keys) < 5 else ("method",),
            site=["body"],
        )


def targeted(step: int = 1) -> Iterator[Scenario]:
    """Triples of dimensions that decide together, and the order of two changes.

    A larger step takes only every so many combinations, for a quick look.
    """
    places = (*INNER, *CALLED[:3], *SECOND)
    bindings = ("none", *BINDINGS)
    yield from rotating("exception", places, step, binding=bindings, error=ERRORS, policy=POLICIES)
    one = grid(
        "exception", binding=["positional"], error=ERRORS, policy=POLICIES, site=(*INNER, *SECOND)
    )
    yield from islice(one, 0, None, step)
    around = (*AROUND, "body")
    yield from rotating(
        "stage", around, step, layout=LAYOUTS, owner=OWNERS, marks=MARKS, setup=SETUPS
    )
    pairs = [f"{a}+{b}" for a in PLACES for b in PLACES if a != b]
    names = ("binding", "error", "policy", "setup", "owner")
    for row in ORDERS:
        fixed = {name: [value] for name, value in zip(names, row, strict=True)}
        before = ("plain", "if open", "return false", "loop two")
        yield from islice(grid("order", **fixed, before=before, site=pairs), 0, None, step)


ORDERS = (
    ("default", "none", "same/pass", "yield fixture", "function"),
    ("positional", "early", "second/again true", "extended fixture", "function"),
    ("missing", "none", "type/pass", "none", "function"),
    ("star default", "late", "tuple/return", "super setUp", "unittest"),
    ("keyword", "first argument", "any/again false", "tearDown", "unittest"),
    ("default given", "open", "same/swap", "fixture", "class"),
)


class Pairs:
    """Which values of two different dimensions have not been put together yet."""

    def __init__(self) -> None:
        names = list(WIDE)
        self.open = {
            (a, b): {pair: None for pair in product(WIDE[a], WIDE[b])}
            for a, b in combinations(names, 2)
        }
        self.total = sum(map(len, self.open.values()))
        self.excluded: list[tuple[str, str, str, str]] = []

    def gain(self, choice: dict[str, str], name: str, value: str) -> int:
        """How many open pairs this value would close."""
        count = 0
        for other, chosen in choice.items():
            if (name, other) in self.open:
                count += (value, chosen) in self.open[name, other]
            elif other != name:
                count += (chosen, value) in self.open[other, name]
        return count

    def close(self, choice: dict[str, str]) -> None:
        for (a, b), waiting in self.open.items():
            waiting.pop((choice[a], choice[b]), None)


def allowed(choice: dict[str, str]) -> bool:
    """Whether these values can stand in one scenario."""
    if "setup" in choice and "owner" in choice and choice["owner"] not in owners(choice["setup"]):
        return False
    if choice.get("access") in {"reexport", "module getattr"}:  # they need a package file
        if choice.get("layout") in {"namespace", "single"}:
            return False
    error, binding = choice.get("error", "none"), choice.get("binding", "positional")
    if error.endswith("argument") and binding == "none":
        return False
    return error != "last argument" or len(BINDINGS[binding][2]) > 1


def offered(choice: dict[str, str]) -> set[str]:
    plan = Plan({**choice, "site": "body"}, "base")
    try:
        compose(plan)
    except Infeasible:
        return set()
    return plan.offered


def fill(pairs: Pairs, seed: dict[str, str], turn: int) -> Scenario | None:
    """A possible row with these two values that closes many open pairs."""
    needs = NEEDS.get(seed.get("site", ""), {})
    plain = {name: PLAIN.get(name, "none") for name in WIDE}
    plain["owner"] = owners(seed.get("setup", "none"))[0]
    for start in ({**needs, **seed}, dict(seed)):
        choice = dict(start)
        for step, (name, values) in enumerate(WIDE.items()):
            if name in choice or name == "site":
                continue
            first = (turn * 5 + step) % len(values)
            fits = [v for v in values[first:] + values[:first] if allowed({**choice, name: v})]
            if fits:
                choice[name] = max(fits, key=lambda v: pairs.gain(choice, name, v))
        for row in (plain | choice, plain | start):
            there = {seed["site"]} if "site" in seed else offered(row)
            sites = [site for site in WIDE["site"] if site in there]
            sites.sort(key=lambda s: -pairs.gain(row, "site", s))
            for site in sites[:3]:
                found = feasible({**row, "site": site})
                if found:
                    return found
    return None


def each_value() -> Iterator[Scenario]:
    """A few rows of the general scenario that show every value at least once."""
    pairs = Pairs()
    shown: set[tuple[str, str]] = set()
    for turn, (name, value) in enumerate((n, v) for n, some in WIDE.items() for v in some):
        found = None if (name, value) in shown else fill(pairs, {name: value}, turn)
        if found:
            shown |= {*found.choice}
            pairs.close(dict(found.choice))
            yield found


def pairwise(pairs: Pairs | None = None) -> Iterator[Scenario]:
    """Rows that put every two values together, unless the grammar excludes the pair."""
    pairs = pairs or Pairs()
    turn = 0
    for (a, b), waiting in sorted(pairs.open.items(), key=lambda item: -len(item[1])):
        while waiting:
            one, two = next(iter(waiting))
            found = fill(pairs, {a: one, b: two}, turn)
            turn += 1
            if found:
                pairs.close(dict(found.choice))
                yield found
            else:
                pairs.excluded.append((a, one, b, two))
                waiting.pop((one, two))

"""A second implementation that confirms or refutes a claim of operation reach.

It parses both revisions again, aligns them itself and follows the named row itself. The record
only says which test and row to follow and what to compare the result with.
"""

import functools
import sys
import time

from scripts.reach_check_align import Aligner
from scripts.reach_check_builtins import Builtins
from scripts.reach_check_calls import Calls
from scripts.reach_check_compare import Refusal, agree, compare, leans
from scripts.reach_check_escape import Escape
from scripts.reach_check_expr import Expressions
from scripts.reach_check_items import Items
from scripts.reach_check_kinds import Kinds
from scripts.reach_check_limits import LIMITS
from scripts.reach_check_methods import Methods
from scripts.reach_check_objects import Objects
from scripts.reach_check_ops import Operators, Undecided
from scripts.reach_check_outer import Outer
from scripts.reach_check_records import Records
from scripts.reach_check_runner import Runner
from scripts.reach_check_shape import malformed
from scripts.reach_check_source import Snapshot, Unreadable, digest
from scripts.reach_check_special import Special
from scripts.reach_check_state import State
from scripts.reach_check_stmt import Statements
from scripts.reach_check_text import Texts
from scripts.reach_check_values import Arrived, Raised, Skipped, Stop, Subsumed, class_of

FRAMES = 40_000  # host frames. The limits of the evaluator are reached before
ROOTS = ("", "src", "lib", "python")


class Machine(
    State,
    Objects,
    Calls,
    Operators,
    Items,
    Expressions,
    Statements,
    Texts,
    Outer,
    Escape,
    Builtins,
    Methods,
    Kinds,
    Records,
    Special,
    Runner,
):
    """One script of one revision."""


class Slow(RuntimeError):
    """The machine was too slow to finish. This is no answer about the record."""


class Script:
    """The arrivals of one script and how it ended without one: None, "aside" or a refusal."""

    __slots__ = ("end", "events")

    def __init__(self, events, end=None):
        self.events, self.end = events, end


class Side:
    """What the checker found in one revision."""

    def __init__(self):
        # `failing` has the assumptions of the scripts that end in an uncaught exception.
        self.scripts, self.failing, self.rows = [], [], None


def check(base, head, record):
    """Return None to accept, or a text that says why not."""
    limit = sys.getrecursionlimit()
    try:
        problem = malformed(record)
        if problem is not None:
            return f"malformed: {problem}"
        sys.setrecursionlimit(max(limit, FRAMES))
        return decide(base, head, record)
    except Refusal as refusal:
        return str(refusal)
    except Unreadable as error:
        return f"undecided: {error}"
    except (RecursionError, MemoryError):
        return "undecided: the program is nested too deeply"
    except Slow:
        raise
    except Exception as error:  # a defect of the checker says nothing about the record
        return f"undecided: the checker stopped with {type(error).__name__} at {where(error)}"
    finally:
        sys.setrecursionlimit(limit)


@functools.lru_cache(maxsize=4)
def parsed(base, head):
    """Both revisions. The keys are sorted (path, text) pairs."""
    return Snapshot(dict(base)), Snapshot(dict(head))


@functools.lru_cache(maxsize=8)
def aligned(base, head, late):
    """The places where the revisions differ. Ties of the alignment can go to either side."""
    return Aligner(*parsed(base, head), late)


def frozen(files):
    if type(files) is not dict or not all(
        type(k) is str and type(v) is str for k, v in files.items()
    ):
        raise Refusal("malformed: a snapshot is not a map from path to text")
    return tuple(sorted(files.items()))


def decide(base, head, record):
    pairs = frozen(base), frozen(head)
    for name, files in (("base", base), ("head", head)):
        if digest(files) != record[name]["source"]:
            raise Refusal(f"malformed: {name} was made from another snapshot")
    snapshots = parsed(*pairs)
    path = record["test"].partition("::")[0]
    if any(path not in s.files for s in snapshots):
        raise Refusal("disagrees: a revision does not hold the test file")
    deadline = time.monotonic() + LIMITS["seconds"]
    refused = places_before = None
    for late in (False, True):
        # Equal statements can be paired in more than one way, and each way is allowed.
        alignment = aligned(*pairs, late)
        if late and alignment.places() == places_before:
            break
        places_before, hints = alignment.places(), set()
        for both, fresh in ((False, False), (True, False), (False, True), (True, True)):
            if (both and "both" not in hints) or (fresh and "fresh" not in hints):
                continue
            mode = Mode(not both, fresh, hints)
            try:
                return confirm(snapshots, alignment.sides, record, deadline, mode)
            except Refusal as refusal:
                refused = refused or refusal
    raise refused


class Mode:
    """How to treat what the contract leaves open. An arrival can lean on either reading.

    A lean run takes every guarded import as found, under `dependency`. Otherwise it is followed
    both ways. A fresh run asks an undecided container again whether it holds something.
    """

    def __init__(self, lean, fresh, hints):
        self.lean, self.fresh, self.hints = lean, fresh, hints


def confirm(snapshots, sides, record, deadline, mode):
    """Explore both revisions and compare them with the record under one alignment."""
    matched, sizes, failing = [], [], 0
    for name, snapshot, marks in zip(("base", "head"), snapshots, sides, strict=True):
        side = explore(snapshot, marks, record["test"], record["row"], deadline, mode)
        if name == "base" and side.rows != record["rows"]:
            raise Refusal(f"disagrees: base has {side.rows} rows")
        if side.rows is None or side.rows <= record["row"]:
            raise Refusal(f"disagrees: {name} does not have the row")
        rows, aside = compare(name, snapshot, side, record[name])
        matched.append(rows)
        sizes.append(len(side.scripts))
        failing += aside
        for assumptions in side.failing:
            leans([assumptions], record["assumptions"])
    if failing and record["tier"] != "conditional":
        raise Refusal("disagrees: a script ends in an uncaught exception")
    agree(matched, record, sizes)
    return None


def explore(snapshot, marks, test, row, deadline, mode):
    """Follow every script. The first alternative of a decision comes first."""
    side, script, steps, turns = Side(), (), 0, 0
    roots = [r for r in ROOTS if r == "" or r in snapshot.folders]
    roots = tuple(dict.fromkeys(roots + places(snapshot, test.partition("::")[0])))
    while script is not None:
        turns += 1
        if turns > LIMITS["scripts"]:
            raise Refusal("undecided: too many scripts")
        if time.monotonic() > deadline:
            raise Slow(f"{test} took more than {LIMITS['seconds']} seconds")
        machine = Machine(snapshot, marks, roots, script)
        machine.lean, machine.fresh, machine.hints = mode.lean, mode.fresh, mode.hints
        follow(machine, side, test, row)
        steps += LIMITS["steps"] - machine.steps
        if steps > LIMITS["total"]:
            raise Refusal("undecided: the step limit of a revision is exhausted")
        if machine.rows_found is not None:
            if side.rows not in (None, machine.rows_found):
                raise Refusal("undecided: the number of rows is undecided")
            side.rows = machine.rows_found
        script = following(machine.trail)
    if not any(script.events for script in side.scripts):
        raise Refusal("disagrees: every script ends in an uncaught exception")
    return side


def places(snapshot, path):
    """The folders that the runner adds for the test file and its conftest files."""
    folder, found = path.rpartition("/")[0], [snapshot.place(path)[0]]
    parts = folder.split("/") if folder else []
    for depth in range(len(parts) + 1):
        conftest = "/".join([*parts[:depth], "conftest.py"])
        if conftest in snapshot.files:
            found.append(snapshot.place(conftest)[0])
    return found


def follow(machine, side, test, row):
    """Run one script and record how it ends."""
    try:
        machine.run_test(test, row)
    except Arrived:
        side.scripts.append(Script([machine.event, *machine.passed]))
        return
    except Subsumed:
        return
    except Raised as error:
        end = "aside"
        if machine.expects_failure:
            end = "disagrees: an expected failure ends a script"
        elif not machine.passed:
            machine.assume("baseline", raised(error.value))
            side.failing.append(machine.assumptions)
    except Skipped:
        raise Refusal("disagrees: the runner skips this row") from None
    except Undecided:
        end = "undecided: an undecided key"
    except Stop as stop:
        end = f"undecided: {stop}"
    else:
        word = "undecided" if machine.weak else "disagrees"
        end = f"{word}: a script ends without a changed operation"
    if end != "aside" and not machine.passed:
        raise Refusal(end)
    side.scripts.append(Script(machine.passed, end))


def where(error):
    """The innermost place of a host exception."""
    trace = error.__traceback__
    while trace.tb_next is not None:
        trace = trace.tb_next
    return f"{trace.tb_frame.f_code.co_name}:{trace.tb_lineno}"


def raised(value):
    kind = class_of(value)
    text = value.attrs.get("args") if hasattr(value, "attrs") else None
    shown = getattr(kind, "name", None) or getattr(kind, "label", "an exception")
    first = text.items[0] if text is not None and getattr(text, "items", ()) else ""
    return f"{shown} {first if type(first) is str else ''}".strip()


def following(trail):
    """The next script in depth-first order, or None."""
    for index in range(len(trail) - 1, -1, -1):
        pick, count, _ = trail[index]
        if pick + 1 < count:
            return (*(t[0] for t in trail[:index]), pick + 1)
    return None

"""Follow every row and script of a test in one revision."""

from scripts.avoid_check_diff import span
from scripts.avoid_check_machine import Machine
from scripts.avoid_check_state import Script, Shared
from scripts.avoid_check_tests import Runner
from scripts.avoid_check_values import Again, Broken, Merged, Raised, Stop, Thing, Touch

BUDGET = dict(scripts=600, steps=1_500_000, restarts=60, rows=80)


class Vague(Exception):
    """A changed operation may be touched, but only on a path that is not concrete."""


class Findings:
    """What one revision does, as far as the record talks about it."""

    def __init__(self):
        self.rows, self.scripts, self.exact = None, 0, True
        self.entered, self.possible = {}, {}
        self.loaded, self.exposed, self.imported = {}, {}, {}
        self.distributions, self.assumed, self.inert = {}, {}, {}
        self.operations, self.opaques, self.orders = {}, {}, {}
        self.handed = {}  # what the creation of a class gives to its outside base
        self.lent = {}  # what a documented rule keeps and runs itself
        self.reads, self.mentions, self.steps = {}, {}, {}  # state from before the row
        self.outlets = {}  # documented operations that use replaceable objects of the process
        self.spare = {}  # changed or moved startup statements that need not be listed

    def add(self, m):
        self.entered |= m.entered
        self.possible |= m.possible
        self.loaded |= dict.fromkeys(m.paths)
        self.exposed |= m.exposed
        self.imported |= m.imported
        self.distributions |= m.distributions
        self.assumed |= m.assumed
        self.operations |= m.operations
        self.opaques |= m.opaques
        self.orders[m.signature()] = None
        if m.received:
            self.possible |= m.reach().symbols()
        self.handed |= m.handed
        self.lent |= m.lent
        self.outlets |= m.outlets
        self.reads |= m.reads
        self.mentions |= m.mentions
        self.steps |= m.shared_steps
        for path in m.paths:
            self.spare |= m.world.spare(path)
        for path, statement, marks in m.inert:
            entry = self.inert.setdefault((path, span(statement)), {})
            entry |= {mark.span: None for mark in marks}


class Clock:
    """Budget of one check over all rows, scripts and both revisions."""

    def __init__(self, limits=None):
        self.limits = {**BUDGET, **(limits or {})}
        self.steps = self.scripts = 0

    def count(self, m):
        self.steps += m.steps
        self.scripts += 1
        if self.scripts > self.limits["scripts"]:
            raise Stop("script limit")
        if self.steps > self.limits["steps"]:
            raise Stop("total step limit")


def explore(world, test, clock):
    """Every row of the test with every script."""
    found, row = Findings(), 0
    while found.rows is None or row < found.rows:
        finished = follow(world, test, row, found, clock)
        if not finished:
            raise Broken("no script of a row finishes")
        row += 1
    return found


def follow(world, test, row, found, clock):
    shared, path, finished, restarts = Shared(), [], 0, 0
    counted = 0
    while path is not None:
        script = Script(path)
        m = Machine(world, script, shared)
        ended = complete = False
        try:
            complete = play(m, test, row, found, clock)
            ended = True
        except Merged:
            pass
        except Again:
            shared.dirty = True
        except Raised as error:
            if error.value in m.tracked:
                raise Broken(f"uncaught exception {describe(error)}") from None
            ended = True
        except Touch as touch:
            if m.starting and touch.how != "startup" or not shared.vague and not m.watching:
                raise
            raise Vague(f"{touch.mark.text()} ({touch.how})") from None
        except RecursionError:
            raise Stop("recursion limit") from None
        clock.count(m)
        if shared.dirty:
            restarts += 1
            if restarts > clock.limits["restarts"]:
                raise Stop("restart limit")
            shared.dirty, path, finished, counted = False, [], 0, 0
            continue
        if ended:
            found.add(m)
            counted += 1
            finished += complete
        path = Script.after(script.path)
    found.scripts += counted
    return finished


def play(m, test, row, found, clock):
    runner = Runner(m, test)
    m.drive(runner.load())
    table = m.drive(runner.rows())
    if len(table) > clock.limits["rows"]:
        raise Stop("row limit")
    if found.rows is None:
        found.rows = len(table)
    if found.rows != len(table):
        raise Stop("the number of rows depends on an undecided value")
    m.row_start = Thing.clock
    m.drive(runner.play(table[row]))
    return True


def describe(error):
    """A short text for an exception of the analyzed program."""
    value = error.value
    cls = getattr(value, "cls", value)
    name = getattr(cls, "name", type(value).__name__)
    args = getattr(value, "attrs", {}).get("args", ())
    first = args[0] if isinstance(args, tuple) and args and isinstance(args[0], str) else ""
    return f"{name}: {first[:80]}"

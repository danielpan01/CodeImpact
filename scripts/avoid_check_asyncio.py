"""Event loop rules: what a coroutine test, tasks and timers run, and in which order.

The loop is followed like the documented one: callbacks run in the order in which they were
registered, and a new callback waits for the next turn. A timer may be late, so a turn is
followed with and without it, and two timers fire in both orders unless the later one is longer.
"""

import asyncio
import contextlib

from scripts.avoid_check_builtin import rule
from scripts.avoid_check_kinds import KINDS, Kind
from scripts.avoid_check_object import value_of
from scripts.avoid_check_values import (
    MISSING,
    Bound,
    Class,
    Generator,
    Group,
    Instance,
    Listing,
    Native,
    Outer,
    Raised,
    Stop,
    Thing,
    Unknown,
)

COROUTINES = {"asyncio coroutine", "mock coroutine", "patched coroutine"}
RUNNING, THREAD, PLUGIN = "asyncio.running", "asyncio.thread", "asyncio.plugin"
DRIVER = "asyncio.driver"  # mark or fixture that drives a coroutine test


# The loop -------------------------------------------------------------------------------------


class Entry:
    """A callback of the loop. A timer has a delay, which is None when it is not known."""

    def __init__(self, run, delay=None, project=False):
        self.run, self.delay, self.project, self.off = run, delay, project, False


class Job:
    """The suspended body of a task with its part of the stacks of the machine."""

    def __init__(self, body, child):
        self.body, self.child = body, child
        self.guards, self.handling = [child], []


@contextlib.contextmanager
def stacks(m, job):
    """Put the stacks of a job on top of those of the machine, and take them off again."""
    guards, handling, depth = len(m.guards), len(m.handling), m.depth
    m.guards += job.guards
    m.handling += job.handling
    try:
        yield
    finally:
        job.guards, job.handling = m.guards[guards:], m.handling[handling:]
        del m.guards[guards:], m.handling[handling:]
        m.depth = depth


class Loop:
    def __init__(self, m, plugin=False):
        self.m, self.plugin = m, plugin
        self.ready, self.timers, self.jobs = [], [], {}
        self.stopping = self.closed = self.active = False
        self.task = self.goal = None  # the task that runs, and what the loop runs for
        self.floor = 0
        self.fresh = []  # timeouts of the current step: place in line, state, callback
        self.heard = False  # the program listens to a future that is no task
        self.last = 0  # step of the machine at which the loop stopped or was closed
        self.handle = Native("event loop", loop=self)

    # Callbacks ----------------------------------------------------------------------------

    def soon(self, run, project=False):
        """call_soon()"""
        self.m.note_native(self.handle)
        entry = Entry(run, project=project)
        self.ready.append(entry)
        return entry

    def later(self, delay, run, project=False):
        """call_later()"""
        self.m.note_native(self.handle)
        entry = Entry(run, delay, project)
        if delay != float("inf"):
            self.timers.append(entry)
        return entry

    def drop(self, entry):
        entry.off = True
        if entry in self.timers:
            self.timers.remove(entry)

    def due(self):
        """Choose the timers that fire now. Only a loop without other callbacks waits for one."""
        while self.timers:
            first = [
                t for k, t in enumerate(self.timers) if not any(sure(s, t) for s in self.timers[:k])
            ]
            late = self.ready and not any(t.delay is not None and t.delay <= 0 for t in first)
            pick = self.m.choose(len(first) + bool(late), "timer")
            if pick == len(first):
                return
            self.timers.remove(first[pick])
            self.ready.append(first[pick])
        if not self.ready:
            raise Stop("the event loop waits for something that never happens")

    def turn(self):
        self.m.tick()
        for task in self.jobs:
            # Received code that can reach a task or its future could end the wait at any time.
            own(self.m, task)
            if task.data["waiter"] is not None:
                own(self.m, task.data["waiter"])
        self.due()
        for _ in range(len(self.ready)):
            entry = self.ready.pop(0)
            if not entry.off:
                entry.run()

    def run(self, future, more=0):
        """run_until_complete(). Some runners need up to `more` turns until they stop."""
        m = self.m
        if self.closed:
            raise m.error(RuntimeError, "Event loop is closed")
        alone(m)
        self.trusted()
        done = []
        when_done(m, future, done.append)
        m.special[RUNNING], self.active, self.goal = self, True, future
        try:
            while not done:
                self.turn()
            while more and (self.ready or self.timers) and m.choose(2, "end of a coroutine"):
                self.turn()
                more -= 1
        finally:
            m.special[RUNNING], self.active, self.goal = None, False, None
            self.last = m.steps

    def trusted(self):
        """Outside code that holds the loop could run what is scheduled."""
        if self.handle in self.m.exposed_things and not self.active:
            if self.jobs or self.ready or self.timers:
                raise Stop("outside code may run the event loop")

    # Tasks --------------------------------------------------------------------------------

    def crowded(self):
        """Other code of the program goes on when the current task fails."""
        waiting = [*self.ready, *self.timers]
        return len(self.jobs) > 1 or any(e.project and not e.off for e in waiting)

    def idle(self):
        """Nothing but the current task can run before it goes on, and the loop waits for it."""
        if self.task is None or self.task is not self.goal or self.task.data["must"]:
            return False
        return len(self.jobs) == 1 and not self.ready and not self.timers

    def step(self, task, failure=None):
        """Run a task until it waits for something or ends."""
        m, d, job = self.m, task.data, self.jobs.get(task)
        if job is None:
            return
        if d["must"]:
            if failure is None or is_cancel(m, failure.value) is not True:
                failure = cancelled(m)
            d["must"] = False
        d["waiter"] = None
        job.guards[0] = job.child or self.crowded()
        watching, vague, self.fresh = len(m.watching), m.vague, []
        token = found = error = None
        with stacks(m, job):
            self.task, self.floor = task, len(m.guards) - len(job.guards)
            try:
                token = job.body.send(None) if failure is None else job.body.throw(failure)
            except StopIteration as finished:
                found = finished.value
            except Raised as raised:
                error = raised
            finally:
                self.task = None
        self.hasten()
        if token is not None:
            if len(m.watching) > watching or m.vague > vague:
                raise Stop("a task waits inside of a loop without a known length")
            m.pulse()
            self.rest(task, token)
            return
        del self.jobs[task]
        if error is None:
            finish(m, task, *(("cancelled",) if d["must"] else ("done", found)))
        elif is_cancel(m, error.value) is True:
            finish(m, task, "cancelled")
        else:
            finish(m, task, "failed", error.value)
            ends = tuple(m.outer_of(c) for c in (KeyboardInterrupt, SystemExit))
            if m.belongs(error.value, ends) is True:
                raise error

    def hasten(self):
        """A timeout that is over when it starts comes before the tasks that start after it."""
        for place, d, fire in reversed(self.fresh):
            if d["timer"] and d["timer"][0] in self.timers and len(self.ready) > place:
                if self.m.choose(2, "a timeout that is over at once"):
                    self.timers.remove(d["timer"][0])
                    d["timer"] = [Entry(fire)]
                    self.ready.insert(place, d["timer"][0])

    def rest(self, task, token):
        """A task waits for a future, or for the next turn."""
        if token[0] != "wait":
            raise Stop(f"suspension: {token[0]}")
        d, future = task.data, token[1]
        if future is None:
            self.soon(lambda: self.step(task))
            return
        d["waiter"] = future
        when_done(self.m, future, lambda v: self.wake(task, v))
        if d["must"] and cancel(self.m, future):
            d["must"] = False

    def wake(self, task, future):
        failure = None
        try:
            outcome(self.m, future)
        except Raised as error:
            failure = error
        self.step(task, failure)

    def invoke(self, fn, args):
        """Call a function of the program. An exception of it only reaches the log."""
        m = self.m
        size, depth = len(m.guards), m.depth
        m.guards.append(True)
        try:
            m.drive(m.call(fn, list(args)))
        except Raised as error:
            ends = tuple(m.outer_of(c) for c in (KeyboardInterrupt, SystemExit))
            if m.belongs(error.value, ends) is True:
                raise Stop("a callback of the event loop ends the process") from None
        finally:
            del m.guards[size:]
            m.depth = depth

    # The end ------------------------------------------------------------------------------

    def observers(self):
        """Unfinished tasks whose code or callbacks would notice that they are cancelled."""
        if self.heard:
            return list(self.jobs)
        return [
            t
            for t, job in self.jobs.items()
            if len(job.guards) > 1 or any(isinstance(c, Thing) for c in t.data["calls"])
        ]

    def released(self):
        """An asynchronous generator with open blocks is closed at an undecided time."""
        for g in Thing.heap:
            if isinstance(g, Generator) and g.kind == "async_generator":
                if g.state == "suspended" and g.guards and g.born > self.handle.born:
                    raise Stop("an asynchronous generator that is released inside of a block")

    def shut(self):
        """The end of asyncio.run(): cancel all tasks and let them finish."""
        m = self.m
        if self.closed:
            return
        self.trusted()
        if self.observers():
            left = list(self.jobs)
            for task in in_any_order(m, left):
                cancel(m, task)
            self.run(gathered(m, self, left, True))
            if self.jobs:
                raise Stop("a task that starts while the event loop shuts down")
        self.jobs.clear()
        for _ in range(2):
            if any(e.project and not e.off for e in [*self.ready, *self.timers]):
                self.run(new_task(m, self, nothing(), child=False))
        self.released()
        self.close()

    def close(self):
        self.ready, self.timers, self.closed = [], [], True
        self.last = self.m.steps

    def end(self, m, args, named):
        """The loop goes away. Some runners cancel its tasks, others release them."""
        self.trusted()
        if not self.closed:
            self.released()
            if self.jobs and not self.plugin:
                raise Stop("tasks that are left on an event loop")
        if self.observers() or self.jobs and (self.ready or self.timers):
            if m.steps > self.last + 1:  # this call is one step
                raise Stop("tasks that end before the last code of the program")
        with m.perhaps():
            if self.plugin and self.jobs and (self.ready or self.timers):
                # Coroutines of the runner itself give the tasks a few more turns.
                if m.choose(2, "end of the runner"):
                    self.run(new_task(m, self, nothing(), child=False), more=4)
            if any(e.project and not e.off for e in [*self.ready, *self.timers]):
                raise Stop("a callback of the event loop that may still run")
            left = self.observers()
            if not left:
                return
            if self.plugin and not m.choose(2, "end of the event loop"):
                self.shut()
                return
            for task in in_any_order(m, left):
                job = self.jobs.pop(task)
                with stacks(m, job), contextlib.suppress(StopIteration, Raised):
                    m.guards.append(True)
                    job.body.throw(m.error(GeneratorExit))
        return
        yield


def sure(first, second):
    """A timer that was set earlier and is shorter fires first. Equal times may be swapped."""
    return first.delay is not None and second.delay is not None and first.delay < second.delay


def in_any_order(m, items):
    if len(items) > 3:
        raise Stop("undecided order of many tasks")
    items = list(items)
    while items:
        yield items.pop(m.choose(len(items), "order of tasks"))


def running(m):
    return m.special.get(RUNNING)


def backend(m):
    """anyio also runs a test without an asyncio loop, and trio always does."""
    loop = running(m)
    if loop is not None and loop.plugin and m.special.get(DRIVER) in ("anyio", "trio"):
        if m.special[DRIVER] == "trio" or ask(m, "another backend"):
            raise m.stated(RuntimeError, "no running event loop")
    return loop


def alone(m):
    """Only one loop runs at a time, unless an outside package changed that."""
    if any(name.startswith("nest_asyncio") for name in m.distributions):
        raise Stop("nested event loops")
    if running(m) is not None:
        raise m.error(RuntimeError, "Cannot run the event loop while another loop is running")


def current(m, what):
    """The loop that runs, or else the loop of the thread."""
    loop = running(m)
    if loop is not None:
        return loop
    m.restless("uses an event loop")
    loop = m.special.get(THREAD, MISSING)
    if loop is None:
        raise m.error(RuntimeError, "There is no current event loop")
    plugin = m.special.get(PLUGIN)
    if plugin is not None and (plugin.jobs or plugin.ready):
        raise Stop("the event loop of the thread beside the one of the runner")
    m.hazard(what)
    if loop is MISSING:
        loop = m.special[THREAD] = new_loop(m)
    return loop


def new_loop(m, plugin=False):
    """A loop that nobody shuts down in an orderly way. The end of the run looks at it."""
    loop = Loop(m, plugin)
    m.later.data["calls"].append((Bound("end of the event loop", loop.end), (), {}))
    return loop


def handle_of(m, loop):
    """The loop as a value. Two loops that may be the same one support no comparison."""
    if loop.plugin and isinstance(m.special.get(THREAD), Loop):
        raise Stop("the event loop of the thread may be the one of the runner")
    return loop.handle


def ask(m, what):
    """A difference between releases. The answer stays the same along a script."""
    return m.drive(m.truth(m.release(("asyncio", what), "bool")))


# Futures and tasks ----------------------------------------------------------------------------


def new_future(m, loop, role="future", **more):
    return Native("future", role=role, loop=loop, state="pending", value=None, calls=[], **more)


def new_task(m, loop, value, child=True):
    task = new_future(m, loop, "task", coroutine=value, waiter=None, must=False, requests=0)
    loop.jobs[task] = Job(m.wait(value), child)
    loop.soon(lambda: loop.step(task))
    if loop.task is not None:
        m.guards[loop.floor] = True  # the new task goes on when the current one fails
    return task


def is_future(v):
    return isinstance(v, Native) and v.kind == "future"


def is_coroutine(v):
    if isinstance(v, Generator):
        return v.kind == "coroutine"
    return isinstance(v, Native) and v.kind in COROUTINES


def outside(values):
    """Nothing but values of outside code."""
    return bool(values) and all(isinstance(v, (Unknown, Outer)) for v in values)


def own(m, v):
    """Outside code that can reach an object of the loop may have changed it."""
    if v in m.exposed_things or getattr(v, "lost", False):
        raise Stop(f"{v.kind} that outside code received")
    return v


def ensure(m, loop, value, child=True):
    """ensure_future()"""
    if is_future(value):
        if own(m, value).data["loop"] is not loop:
            raise Stop("a future of another event loop")
        return value
    if not is_coroutine(value):
        if isinstance(value, Native):
            raise Stop(f"await of {value.kind}")
        known = isinstance(value, Instance)
        if known and isinstance(value.cls, Class) and m.find(value.cls, "__await__") is None:
            known = False
        if not known and not isinstance(value, (Unknown, Outer)):
            raise m.error(TypeError, "a future, a coroutine or an awaitable is required")
    return new_task(m, loop, value, child)


def cancelled(m):
    return m.error(asyncio.CancelledError)


def is_cancel(m, value):
    return m.belongs(value, m.outer_of(asyncio.CancelledError))


def when_done(m, future, call):
    """add_done_callback() with a function of this module or of the program."""
    if future.data["state"] == "pending":
        m.note_native(future)
        future.data["calls"].append(call)
    else:
        schedule(future, call)


def schedule(future, call):
    loop = future.data["loop"]
    if isinstance(call, Thing):
        loop.soon(lambda: loop.invoke(call, [future]), project=True)
    else:
        loop.soon(lambda: call(future))


def finish(m, future, state, value=None):
    d = future.data
    m.note_native(future)
    d["state"], d["value"] = state, value
    if future in m.exposed_things:
        m.expose(value)
    calls, d["calls"] = d["calls"], []
    for call in calls:
        schedule(future, call)


def complete(m, future, value=None):
    """Set a result unless the future is finished."""
    if future.data["state"] == "pending":
        finish(m, future, "done", value)


def outcome(m, future):
    """result()"""
    state, value = future.data["state"], future.data["value"]
    if state == "pending":
        raise m.error(asyncio.InvalidStateError, "Result is not set.")
    if state == "cancelled":
        raise cancelled(m)
    if state == "failed":
        raise Raised(value)
    return value


def cancel(m, future):
    """cancel() of a future, of a task and of gather()."""
    d = future.data
    if d["state"] != "pending":
        return False
    if d["role"] == "gathering":
        found = [cancel(m, child) for child in d["children"]]
        d["asked"] = d["asked"] or any(found)
        return any(found)
    if d["role"] == "future":
        finish(m, future, "cancelled")
        return True
    m.note_native(future)
    d["requests"] += 1
    if d["waiter"] is None or not cancel(m, d["waiter"]):
        d["must"] = True
    return True


def cut(m):
    """An outside context manager around a wait may be a timeout that cancels the task."""
    loop, names = running(m), [*m.operations, *m.opaques]
    if loop is None or not any(n.startswith("with ") or "enter" in n for n in names):
        return
    if not loop.idle() and any(m.guards[loop.floor + 1 :]):
        raise Stop("a wait beside other tasks inside of an outside context manager")
    m.hazard("an outside context manager cancels the task")


def wait_on(m, future, inside=True):
    """await of a future. Outside code that waits (not `inside`) can fail in any case."""
    if own(m, future).data["state"] == "pending":
        if running(m) is not future.data["loop"]:
            raise Stop("a future of another event loop")
        if inside:
            cut(m)
        yield ("wait", future)
    return outcome(m, future)


def cancel_and_wait(m, loop, task):
    waiter = new_future(m, loop)
    when_done(m, task, lambda v: complete(m, waiter))
    cancel(m, task)
    yield from wait_on(m, waiter)


def gathered(m, loop, values, quiet):
    """gather()"""
    made = {}
    for v in values:
        if v not in made:
            made[v] = ensure(m, loop, v)
    children = [made[v] for v in values]
    outer = new_future(m, loop, "gathering", children=children, asked=False)
    left = [len(made)]

    def done(child):
        left[0] -= 1
        if outer.data["state"] != "pending":
            return
        state = child.data["state"]
        if not quiet and state != "done":
            error = child.data["value"] if state == "failed" else cancelled(m).value
            finish(m, outer, "failed", error)
        elif not left[0] and outer.data["asked"]:
            finish(m, outer, "failed", cancelled(m).value)
        elif not left[0]:
            finish(m, outer, "done", Listing([result(c) for c in children]))

    def result(child):
        return cancelled(m).value if child.data["state"] == "cancelled" else child.data["value"]

    if not made:
        finish(m, outer, "done", Listing([]))
    ready = [c for c in made.values() if c.data["state"] != "pending"]
    if ready and loop.crowded():
        raise Stop("gather() with a finished task beside others")
    for child in made.values():
        when_done(m, child, done)
    return outer


# Delays and timeouts --------------------------------------------------------------------------


def span(m, value):
    """A delay in seconds: 0 when it is over at once, None when it is not known."""
    if isinstance(value, Unknown):
        if value.kind not in (None, "int", "float", "bool"):
            raise m.error(TypeError, "a number is required")
        return 0 if m.choose(2, "delay") else None
    if type(value) not in (int, float, bool) or value != value:
        raise Stop("unusual delay")
    return max(value, 0)


def sleeping(m, delay, value):
    loop = running(m)
    if loop is None or not isinstance(delay, (Unknown, int, float)):
        raise Stop("sleep outside of an event loop or with an unusual delay")
    cut(m)
    if loop.idle():
        m.pulse()
        return value
    delay = span(m, delay)
    if delay == 0:
        yield ("wait", None)
        return value
    future = new_future(m, loop)
    timer = loop.later(delay, lambda: complete(m, future, value))
    try:
        return (yield from wait_on(m, future))
    finally:
        loop.drop(timer)


def pause(m):
    """Outside code may suspend the current task for any time, or not at all."""
    loop = running(m)
    if loop is None or loop.idle():
        return
    if m.choose(2, "suspension by outside code"):
        return
    future = new_future(m, loop)
    timer = loop.later(None, lambda: complete(m, future))
    try:
        yield from wait_on(m, future, inside=False)
    except Raised:
        if not m.choose(2, "outside code is cancelled"):
            raise
    finally:
        loop.drop(timer)
    m.pulse()


def lonely(m):
    """A place where outside code suspends the current task again and again."""
    loop = running(m)
    if loop is not None and not loop.idle():
        raise Stop("asynchronous iteration beside other tasks")


def too_late(m):
    """TimeoutError. Before 3.11 the one of asyncio is another class than the builtin one."""
    if ask(m, "wait_for in the same task"):
        return m.stated(TimeoutError)
    return Raised(Unknown("exception", "asyncio.TimeoutError"))


def waited_for(m, value, timeout):
    """wait_for()"""
    if timeout is None or outside([value]):
        return (yield from m.wait(value))
    loop, delay = running(m), span(m, timeout)
    if loop is None:
        raise Stop("wait_for() outside of an event loop")
    if delay == 0:
        if is_future(value):
            raise Stop("wait_for() without any time for a task")
        task = ensure(m, loop, value)
        yield from cancel_and_wait(m, loop, task)
        raise too_late(m)
    if ask(m, "wait_for in the same task"):
        limit = new_limit(delay)
        start_limit(m, limit)
        try:
            found = yield from m.wait(value)
        except Raised as error:
            stop_limit(m, limit, error.value)
            raise
        stop_limit(m, limit, None)
        return found
    waiter = new_future(m, loop)
    timer = loop.later(delay, lambda: complete(m, waiter))
    task = ensure(m, loop, value)
    when_done(m, task, lambda v: complete(m, waiter))
    try:
        try:
            yield from wait_on(m, waiter)
        except Raised:
            if task.data["state"] != "pending" and ask(m, "wait_for that is cancelled at its end"):
                return outcome(m, task)
            if ask(m, "wait_for that waits for a cancelled task"):
                yield from cancel_and_wait(m, loop, task)
            else:
                cancel(m, task)
            raise
        if task.data["state"] != "pending":
            return outcome(m, task)
        yield from cancel_and_wait(m, loop, task)
        if task.data["state"] == "cancelled" or m.choose(2, "wait_for"):
            raise too_late(m)
        return outcome(m, task)
    finally:
        loop.drop(timer)


def new_limit(delay):
    return Native("asyncio timeout", delay=delay, state="created", task=None, before=0, timer=[])


def start_limit(m, v):
    """Enter asyncio.timeout()."""
    d, loop = v.data, running(m)
    if d["state"] != "created":
        raise m.error(RuntimeError, "Timeout has already been entered")
    if loop is None or loop.task is None:
        raise m.error(RuntimeError, "Timeout should be used inside a task")
    m.note_native(v)
    d.update(state="entered", task=loop.task, before=loop.task.data["requests"])
    plan(m, v, d["delay"])


def plan(m, v, delay):
    """Set the timer of a timeout, or none."""
    loop, d = running(m), v.data
    for timer in d["timer"]:
        loop.drop(timer)

    def fire():
        d["state"], d["timer"] = "expiring", []
        cancel(m, d["task"])

    if delay is MISSING:
        d["timer"] = []
    else:
        d["timer"] = [loop.soon(fire) if delay == 0 else loop.later(delay, fire)]
        loop.fresh.append((len(loop.ready), d, fire))


def stop_limit(m, v, failure):
    """Leave asyncio.timeout(). The cancellation that it caused becomes a TimeoutError."""
    d = v.data
    plan(m, v, MISSING)
    if d["state"] != "expiring":
        d["state"] = "exited"
        return
    d["state"], task = "expired", d["task"].data
    task["requests"] = max(task["requests"] - 1, 0)
    if task["requests"] <= d["before"] and failure is not None:
        if m.matches(failure, m.outer_of(asyncio.CancelledError)):
            raise m.stated(TimeoutError)


def waiting(m, futures, timeout, when):
    """wait()"""
    loop, items = running(m), (yield from m.unpack(futures))
    if loop is None or items is None or not all(is_future(v) for v in items):
        raise Stop("asyncio.wait() with something else than tasks")
    if when not in ("ALL_COMPLETED", "FIRST_COMPLETED", "FIRST_EXCEPTION"):
        raise Stop("undecided end of asyncio.wait()")
    items = list(dict.fromkeys(ensure(m, loop, v) for v in items))
    if not items:
        raise m.error(ValueError, "Set of Tasks/Futures is empty.")
    waiter, left, timers = new_future(m, loop), [len(items)], []
    if timeout is not None:
        timers.append(loop.later(span(m, timeout), lambda: complete(m, waiter)))

    def seen(child):
        left[0] -= 1
        failed = when == "FIRST_EXCEPTION" and child.data["state"] == "failed"
        if left[0] <= 0 or when == "FIRST_COMPLETED" or failed:
            for timer in timers:
                loop.drop(timer)
            complete(m, waiter)

    for v in items:
        when_done(m, v, seen)
    try:
        yield from wait_on(m, waiter)
    finally:
        for timer in timers:
            loop.drop(timer)
        for v in items:
            forget(v, seen)
    pending = [v for v in items if v.data["state"] == "pending"]
    return Group([v for v in items if v not in pending]), Group(pending)


def forget(future, call):
    """remove_done_callback()"""
    calls = future.data["calls"]
    future.data["calls"] = [c for c in calls if c is not call]
    return len(calls) - len(future.data["calls"])


# Kinds ----------------------------------------------------------------------------------------


def take(m, args, named, names, *defaults):
    """Bind the arguments of a library function. The last ones have defaults."""
    if any(isinstance(v, Native) and v.kind == "rest" for v in [*args, *named.values()]):
        raise Stop("undecided number of arguments")
    names = names.split()
    if "loop" in named and "loop" not in names:
        raise Stop("a loop argument that newer releases refuse")
    found = dict(zip(names, args, strict=False))
    if len(args) > len(names) or any(k in found or k not in names for k in named):
        raise m.error(TypeError, "wrong arguments")
    found |= named
    for name, value in zip(names[len(names) - len(defaults) :], defaults, strict=True):
        found.setdefault(name, value)
    if len(found) < len(names):
        raise m.error(TypeError, "missing an argument")
    return [found[n] for n in names]


def only(args, named):
    """The single argument of a method."""
    if len(args) != 1 or named:
        raise Stop("arguments of a method of asyncio")
    return args[0]


def coroutine(name, body, *parts):
    """The coroutine object of a library function. `body` starts it."""
    return Native("asyncio coroutine", name=name, body=body, parts=parts, used=False)


def nothing():
    return coroutine("nothing", lambda: value_of(None))


class Methods(Kind):
    """An object of asyncio. `methods` maps names to functions (m, v, args, named)."""

    real, methods = object, {}

    def attribute(self, m, v, name):
        own(m, v)
        fn = self.methods.get(name)
        if fn is None:
            raise Stop(f"{name} of {v.kind}")
        return Bound(name, lambda k, args, named: value_of(fn(k, own(k, v), args, named)), (v,))
        yield

    def belongs(self, m, v, real):
        return m.subclass(self.real, real)


class CoroutineKind(Methods):
    def wait(self, m, v):
        if v.data["used"]:
            raise m.error(RuntimeError, "cannot reuse already awaited coroutine")
        m.note_native(own(m, v))
        v.data["used"] = True
        return (yield from v.data["body"]())

    def belongs(self, m, v, real):
        return None

    def shut(m, v, args, named):
        v.data["used"] = True

    methods = {"close": shut}


def awaited(m, v, args, named):
    """__await__()"""
    return Generator(m.wait(v), None, "generator", None)


CoroutineKind.methods["__await__"] = awaited


class FutureKind(Methods):
    """Future, Task and the result of gather()."""

    def wait(self, m, v):
        return wait_on(m, v)

    def iterate(self, m, v):
        return awaited(m, v, [], {})
        yield

    def attribute(self, m, v, name):
        if name in TASK and v.data["role"] != "task":
            raise m.error(AttributeError, f"no attribute '{name}'")
        if v.data["loop"].plugin and running(m) is None and v.data["state"] == "pending":
            raise Stop("a task of the runner outside of its event loop")
        return (yield from super().attribute(m, v, name))

    def belongs(self, m, v, real):
        return m.subclass(asyncio.Task if v.data["role"] == "task" else asyncio.Future, real)

    def put(state):
        def run(m, v, args, named):
            value = only(args, named)
            m.note_native(v)
            if v.data["role"] == "task":
                raise m.error(RuntimeError, "Task does not support this operation")
            if v.data["state"] != "pending":
                raise m.error(asyncio.InvalidStateError, "invalid state")
            if state == "failed" and isinstance(value, (Class, Outer)):
                value = m.drive(m.call(value, []))
            finish(m, v, state, value)

        return run

    def exception(m, v, args, named):
        if v.data["state"] == "failed":
            if is_cancel(m, v.data["value"]) is None and m.choose(2, "cancelled by outside code"):
                raise Raised(v.data["value"])
            return v.data["value"]
        outcome(m, v)

    def is_cancelled(m, v, args, named):
        if v.data["state"] == "failed" and is_cancel(m, v.data["value"]) is None:
            return Unknown("bool", "cancelled by outside code")
        return v.data["state"] == "cancelled"

    def listen(m, v, args, named):
        call = only(args, named)
        if not isinstance(call, Thing):
            raise Stop("a callback that is no function")
        if v.data["role"] != "task":
            v.data["loop"].heard = True
        when_done(m, v, call)

    def uncancel(m, v, args, named):
        m.note_native(v)
        v.data["requests"] = max(v.data["requests"] - 1, 0)
        if not v.data["requests"] and v.data["must"]:
            raise Stop("uncancel() depends on the release")
        return v.data["requests"]

    methods = {
        "result": lambda m, v, args, named: outcome(m, v),
        "exception": exception,
        "done": lambda m, v, args, named: v.data["state"] != "pending",
        "cancelled": is_cancelled,
        "cancel": lambda m, v, args, named: cancel(m, v),
        "add_done_callback": listen,
        "remove_done_callback": lambda m, v, args, named: forget(v, only(args, named)),
        "set_result": put("done"),
        "set_exception": put("failed"),
        "get_loop": lambda m, v, args, named: handle_of(m, v.data["loop"]),
        "get_name": lambda m, v, args, named: Unknown("str", "name of a task"),
        "set_name": lambda m, v, args, named: None,
        "get_coro": lambda m, v, args, named: v.data["coroutine"],
        "uncancel": uncancel,
        "cancelling": lambda m, v, args, named: v.data["requests"],
        "__await__": awaited,
    }


TASK = {"get_name", "set_name", "get_coro", "uncancel", "cancelling"}


class TimerKind(Methods):
    """What call_soon() and call_later() return."""

    def off(m, v, args, named):
        v.data["loop"].drop(v.data["entry"])

    methods = {
        "cancel": off,
        "cancelled": lambda m, v, args, named: Unknown("bool", "cancelled callback"),
        "when": lambda m, v, args, named: Unknown("float", "time of the event loop"),
    }


class LoopKind(Kind):
    """An event loop. Its transports, threads and signals are outside code."""

    def belongs(self, m, v, real):
        return True if real in (asyncio.AbstractEventLoop, object) else None

    def attribute(self, m, v, name):
        loop, fn = v.data["loop"], LOOP.get(name)
        if name in ("run_forever", "stop", "set_task_factory", "get_task_factory"):
            raise Stop(f"{name}() of an event loop")
        if fn is None:
            return Bound(
                name, lambda k, a, n: value_of(k.outside(f"asyncio loop.{name}", a, n)), (v,)
            )
        return Bound(name, lambda k, a, n: value_of(fn(k, loop, a, n)), (v,))
        yield


def here(m, loop):
    """The program schedules something on a loop. Another one must not be running."""
    m.restless("uses an event loop")
    if running(m) not in (None, loop):
        raise Stop("work for another event loop")
    if loop.closed:
        raise m.error(RuntimeError, "Event loop is closed")
    if loop.handle in m.exposed_things and not loop.active:
        raise Stop("outside code may run the event loop")
    return loop


def loop_soon(m, loop, args, named):
    if set(named) - {"context"} or not args:
        raise Stop("arguments of call_soon()")
    entry = here(m, loop).soon(lambda: loop.invoke(args[0], args[1:]), project=True)
    alert(m, loop)
    return Native("asyncio callback", loop=loop, entry=entry, parts=tuple(args))


def loop_later(exact):
    def run(m, loop, args, named):
        if set(named) - {"context"} or len(args) < 2:
            raise Stop("arguments of call_later()")
        delay = span(m, args[0]) if exact else None
        entry = here(m, loop).later(delay, lambda: loop.invoke(args[1], args[2:]), project=True)
        alert(m, loop)
        return Native("asyncio callback", loop=loop, entry=entry, parts=tuple(args))

    return run


def alert(m, loop):
    if loop.task is not None:
        m.guards[loop.floor] = True


def loop_task(m, loop, args, named):
    value, *_ = take(m, args, named, "coro name context", None, None)
    if outside([value]) and not loop.jobs:
        return m.outside("asyncio loop.create_task", [value], {})
    if not is_coroutine(value) and not outside([value]):
        raise m.error(TypeError, "a coroutine was expected")
    return new_task(m, here(m, loop), value)


def loop_run(m, loop, args, named):
    (value,) = take(m, args, named, "future")
    m.restless("runs an event loop")
    if outside([value]) and not loop.jobs and not loop.ready:
        return m.outside("asyncio loop.run_until_complete", [value], {})
    task = ensure(m, loop, value, child=False)
    loop.run(task)
    return outcome(m, task)


def loop_close(m, loop, args, named):
    m.restless("closes an event loop")
    if loop.active:
        raise m.error(RuntimeError, "Cannot close a running event loop")
    loop.close()


LOOP = {
    "run_until_complete": loop_run,
    "create_task": loop_task,
    "create_future": lambda m, loop, args, named: new_future(m, loop),
    "call_soon": loop_soon,
    "call_soon_threadsafe": loop_soon,
    "call_later": loop_later(True),
    "call_at": loop_later(False),
    "time": lambda m, loop, args, named: Unknown("float", "time of the event loop"),
    "is_running": lambda m, loop, args, named: loop.active,
    "is_closed": lambda m, loop, args, named: loop.closed,
    "close": loop_close,
    "set_debug": lambda m, loop, args, named: None,
    "get_debug": lambda m, loop, args, named: Unknown("bool", "debug mode"),
    "shutdown_asyncgens": lambda m, loop, args, named: coroutine(
        "shutdown_asyncgens", lambda: value_of(loop.released())
    ),
    "shutdown_default_executor": lambda m, loop, args, named: coroutine(
        "shutdown_default_executor", lambda: value_of(None)
    ),
}


class LimitKind(Methods):
    """asyncio.timeout()"""

    def enter(self, m, v, asynchronous):
        if not asynchronous:
            raise m.error(TypeError, "'Timeout' object needs 'async with'")
        start_limit(m, own(m, v))

        def leave(failure):
            stop_limit(m, v, failure)
            return False
            yield

        return v, leave, False
        yield

    def move(m, v, args, named):
        if v.data["state"] not in ("created", "entered"):
            raise m.error(RuntimeError, "Cannot change state of finished Timeout")
        delay = MISSING if only(args, named) is None else None
        if v.data["state"] == "created":
            v.data["delay"] = delay
        else:
            plan(m, v, delay)

    methods = {
        "when": lambda m, v, args, named: Unknown(why="time of a timeout"),
        "expired": lambda m, v, args, named: v.data["state"] in ("expiring", "expired"),
        "reschedule": move,
    }


class RunnerKind(Methods):
    """asyncio.Runner"""

    real = getattr(asyncio, "Runner", object)

    def enter(self, m, v, asynchronous):
        def leave(failure):
            v.data["loop"].shut()
            m.special[THREAD] = None
            return False
            yield

        m.special[THREAD] = own(m, v).data["loop"]
        return v, leave, True
        yield

    def run(m, v, args, named):
        value, _ = take(m, args, named, "coro context", None)
        if not is_coroutine(value):
            raise Stop("Runner.run() without a coroutine")
        alone(m)
        m.special[THREAD] = v.data["loop"]
        return loop_run(m, v.data["loop"], [value], {})

    def close(m, v, args, named):
        v.data["loop"].shut()
        m.special[THREAD] = None

    methods = {
        "run": run,
        "close": close,
        "get_loop": lambda m, v, args, named: v.data["loop"].handle,
    }


# Locks and queues -----------------------------------------------------------------------------


def queued(m, v, name):
    """Wait in one of the lines of an object. The place in the line is given up at the end."""
    loop, line = running(m), v.data[name]
    if loop is None:
        raise Stop("a lock outside of an event loop")
    m.note_native(v)
    future = new_future(m, loop)
    line.append(future)
    try:
        yield from wait_on(m, future)
    finally:
        if future in line:
            line.remove(future)


def wake_next(m, line):
    """Finish the first future of a line that still waits."""
    for future in line:
        if future.data["state"] == "pending":
            finish(m, future, "done", True)
            return True
    return False


class LockKind(Methods):
    real = asyncio.Lock

    def acquired(self, m, v):
        d = v.data
        if d["locked"] or any(w.data["state"] != "cancelled" for w in d["line"]):
            try:
                yield from queued(m, v, "line")
            except Raised:
                if not d["locked"] and d["line"] and d["line"][0].data["state"] == "pending":
                    wake_next(m, d["line"][:1])
                raise
        m.note_native(v)
        d["locked"] = True
        return True

    def released(self, m, v):
        if not v.data["locked"]:
            raise m.error(RuntimeError, "Lock is not acquired.")
        m.note_native(v)
        v.data["locked"] = False
        wake_next(m, v.data["line"][:1])

    def enter(self, m, v, asynchronous):
        if not asynchronous:
            raise m.error(TypeError, "an asynchronous lock needs 'async with'")
        yield from self.acquired(m, own(m, v))

        def leave(failure):
            self.released(m, own(m, v))
            return False
            yield

        return None, leave, False

    def attribute(self, m, v, name):
        own(m, v)
        if name == "acquire":
            return Bound(
                name,
                lambda k, a, n: value_of(coroutine(name, lambda: self.acquired(k, v), v)),
                (v,),
            )
        if name == "release":
            return Bound(name, lambda k, a, n: value_of(self.released(k, own(k, v))), (v,))
        if name == "locked":
            return Bound(name, lambda k, a, n: value_of(self.closed(k, own(k, v))), (v,))
        raise Stop(f"{name} of {v.kind}")
        yield

    def closed(self, m, v):
        return v.data["locked"]


class SemaphoreKind(LockKind):
    """Releases differ in who gets a free place first, so nobody may ask in that moment."""

    real = asyncio.Semaphore

    def belongs(self, m, v, real):
        return m.subclass(asyncio.BoundedSemaphore if v.data["most"] else asyncio.Semaphore, real)

    def check(self, v):
        if any(w.data["state"] == "done" for w in v.data["line"]):
            raise Stop("the order at a semaphore depends on the release")

    def acquired(self, m, v):
        d = v.data
        self.check(v)
        if d["value"] > 0:
            m.note_native(v)
            d["value"] -= 1
            return True
        try:
            yield from queued(m, v, "line")
        except Raised:
            raise Stop("a cancelled wait for a semaphore") from None
        return True

    def released(self, m, v):
        d = v.data
        if d["most"] and d["value"] >= d["most"]:
            raise m.error(ValueError, "BoundedSemaphore released too many times")
        m.note_native(v)
        if not wake_next(m, d["line"]):
            d["value"] += 1

    def closed(self, m, v):
        self.check(v)
        return v.data["value"] == 0


class EventKind(Methods):
    real = asyncio.Event

    def ready(m, v):
        if not v.data["value"]:
            yield from queued(m, v, "line")
        return True

    def change(value):
        def run(m, v, args, named):
            m.note_native(v)
            was, v.data["value"] = v.data["value"], value
            if value and not was:
                while wake_next(m, v.data["line"]):
                    continue

        return run

    methods = {
        "is_set": lambda m, v, args, named: v.data["value"],
        "set": change(True),
        "clear": change(False),
        "wait": lambda m, v, args, named: coroutine("wait", lambda: EventKind.ready(m, v), v),
    }


class QueueKind(Methods):
    real = asyncio.Queue

    def belongs(self, m, v, real):
        return m.subclass(asyncio.LifoQueue if v.data["last"] else asyncio.Queue, real)

    def attribute(self, m, v, name):
        if name == "maxsize":
            return own(m, v).data["most"]
        return (yield from super().attribute(m, v, name))

    def full(m, v, args=(), named=None):
        return 0 < v.data["most"] <= len(v.data["items"])

    def add(m, v, args, named):
        (item,) = take(m, args, named, "item")
        d = v.data
        if QueueKind.full(m, v):
            raise m.error(asyncio.QueueFull)
        m.note_native(v)
        d["items"].append(item)
        d["open"] += 1
        QueueKind.wake(m, v, "getters")

    def remove(m, v, args=(), named=None):
        d = v.data
        if not d["items"]:
            raise m.error(asyncio.QueueEmpty)
        m.note_native(v)
        item = d["items"].pop(-1 if d["last"] else 0)
        QueueKind.wake(m, v, "putters")
        return item

    def wake(m, v, name):
        """A waiter leaves the line as soon as it is woken up."""
        line = v.data[name]
        while line:
            future = line.pop(0)
            if future.data["state"] == "pending":
                finish(m, future, "done")
                return

    def adding(m, v, item):
        yield from QueueKind.patient(m, v, "putters", lambda: QueueKind.full(m, v))
        QueueKind.add(m, v, [item], {})

    def removing(m, v):
        yield from QueueKind.patient(m, v, "getters", lambda: not v.data["items"])
        return QueueKind.remove(m, v)

    def patient(m, v, name, test):
        """Wait while the queue is full or empty. Who is woken up in vain wakes up the next."""
        while test():
            loop = running(m)
            if loop is None:
                raise Stop("a queue outside of an event loop")
            m.note_native(v)
            future = new_future(m, loop)
            v.data[name].append(future)
            try:
                yield from wait_on(m, future)
            except Raised:
                given = future.data["state"] == "done"
                if future in v.data[name]:
                    v.data[name].remove(future)
                if given and not test():
                    QueueKind.wake(m, v, name)
                raise

    def finished(m, v, args, named):
        d = v.data
        if d["open"] <= 0:
            raise m.error(ValueError, "task_done() called too many times")
        m.note_native(v)
        d["open"] -= 1
        while not d["open"] and wake_next(m, d["joiners"]):
            continue

    def joined(m, v):
        if v.data["open"] > 0:
            yield from queued(m, v, "joiners")

    methods = {
        "put_nowait": add,
        "get_nowait": remove,
        "put": lambda m, v, args, named: QueueKind.new_put(m, v, args, named),
        "get": lambda m, v, args, named: coroutine("get", lambda: QueueKind.removing(m, v), v),
        "join": lambda m, v, args, named: coroutine("join", lambda: QueueKind.joined(m, v), v),
        "task_done": finished,
        "qsize": lambda m, v, args, named: len(v.data["items"]),
        "empty": lambda m, v, args, named: not v.data["items"],
        "full": full,
    }

    def new_put(m, v, args, named):
        (item,) = take(m, args, named, "item")
        return coroutine("put", lambda: QueueKind.adding(m, v, item), v, item)


KINDS.update(
    {
        "event loop": LoopKind(),
        "future": FutureKind(),
        "asyncio coroutine": CoroutineKind(),
        "asyncio callback": TimerKind(),
        "asyncio timeout": LimitKind(),
        "asyncio runner": RunnerKind(),
        "asyncio lock": LockKind(),
        "asyncio semaphore": SemaphoreKind(),
        "asyncio event": EventKind(),
        "asyncio queue": QueueKind(),
    }
)


# Functions of the module ----------------------------------------------------------------------


@rule("asyncio.run")
def run_main(m, args, named):
    main, _, factory = take(m, args, named, "main debug loop_factory", None, None)
    m.restless("runs an event loop")
    if factory is not None:
        raise Stop("asyncio.run() with a loop factory")
    alone(m)
    if outside([main]):
        return m.outside("asyncio.run", [main], {})
    if not is_coroutine(main):
        if isinstance(main, (Native, Instance)):
            raise Stop("asyncio.run() without a coroutine")
        raise m.error(ValueError, "a coroutine was expected")
    loop, failure = Loop(m), None
    task = new_task(m, loop, main, child=False)
    try:
        loop.run(task)
    except Raised as error:
        failure = error
    loop.shut()
    m.special[THREAD] = None
    if failure is not None:
        raise failure
    return outcome(m, task)
    yield


@rule("asyncio.Runner")
def new_runner(m, args, named):
    if args or named.get("loop_factory") is not None:
        raise Stop("asyncio.Runner with a loop factory")
    return Native("asyncio runner", loop=Loop(m))
    yield


@rule("asyncio.sleep")
def sleep(m, args, named):
    delay, value = take(m, args, named, "delay result", None)
    return coroutine("sleep", lambda: sleeping(m, delay, value), delay, value)
    yield


@rule("asyncio.wait_for")
def wait_for(m, args, named):
    value, timeout = take(m, args, named, "fut timeout")
    if isinstance(timeout, Unknown) and timeout.kind is None and not outside([value]):
        timeout = None if m.choose(2, "timeout") else timeout
    return coroutine("wait_for", lambda: waited_for(m, value, timeout), value)
    yield


@rule("asyncio.wait")
def wait(m, args, named):
    fs, timeout, when = take(m, args, named, "fs timeout return_when", None, "ALL_COMPLETED")
    return coroutine("wait", lambda: waiting(m, fs, timeout, when), fs)
    yield


@rule("asyncio.gather")
def gather(m, args, named):
    named = dict(named)
    quiet = named.pop("return_exceptions", False)
    if outside(args) and not named:
        return m.outside("asyncio.gather", args, named)
    if named or any(isinstance(v, Native) and v.kind == "rest" for v in args):
        raise Stop("undecided arguments of gather()")
    quiet = yield from m.truth(quiet)
    return gathered(m, here(m, current(m, "asyncio.gather")), args, quiet)


@rule("asyncio.shield")
def shield(m, args, named):
    (value,) = take(m, args, named, "arg")
    if outside([value]):
        return m.outside("asyncio.shield", [value], {})
    loop = here(m, current(m, "asyncio.shield"))
    inner = ensure(m, loop, value)
    if inner.data["state"] != "pending":
        return inner
    outer = new_future(m, loop, children=[inner])

    def passed(child):
        if outer.data["state"] == "pending":
            finish(m, outer, child.data["state"], child.data["value"])

    when_done(m, inner, passed)
    return outer
    yield


@rule("asyncio.create_task")
def create_task(m, args, named):
    if running(m) is None:
        if outside(args[:1]):
            return m.outside("asyncio.create_task", args, named)
        raise m.error(RuntimeError, "no running event loop")
    return loop_task(m, running(m), args, named)
    yield


@rule("asyncio.ensure_future")
def ensure_future(m, args, named):
    (value,) = take(m, args, named, "coro_or_future")
    if outside([value]):
        return m.outside("asyncio.ensure_future", [value], {})
    return ensure(m, here(m, current(m, "asyncio.ensure_future")), value)
    yield


@rule("asyncio.timeout")
def timeout(m, args, named):
    (delay,) = take(m, args, named, "delay")
    if running(m) is None:
        raise m.error(RuntimeError, "no running event loop")
    return new_limit(MISSING if delay is None else span(m, delay))
    yield


@rule("asyncio.timeout_at")
def timeout_at(m, args, named):
    (when,) = take(m, args, named, "when")
    return new_limit(MISSING if when is None else None)
    yield


@rule("asyncio.get_event_loop")
def get_event_loop(m, args, named):
    backend(m)
    return handle_of(m, current(m, "asyncio.get_event_loop"))
    yield


@rule("asyncio.get_running_loop")
def get_running_loop(m, args, named):
    if backend(m) is None:
        raise m.error(RuntimeError, "no running event loop")
    return handle_of(m, running(m))
    yield


@rule("asyncio.new_event_loop")
def new_event_loop(m, args, named):
    m.restless("creates an event loop")
    return new_loop(m).handle
    yield


@rule("asyncio.set_event_loop")
def set_event_loop(m, args, named):
    m.restless("changes the event loop")
    (value,) = take(m, args, named, "loop")
    if value is not None and not (isinstance(value, Native) and value.kind == "event loop"):
        raise Stop("set_event_loop() with an outside loop")
    if running(m) is not None or m.special.get(PLUGIN) is not None:
        raise Stop("set_event_loop() beside the loop of a runner")
    m.special[THREAD] = None if value is None else value.data["loop"]
    return None
    yield


@rule("asyncio.current_task")
def current_task(m, args, named):
    if args or named:
        raise Stop("current_task() of a loop")
    if backend(m) is None:
        raise m.error(RuntimeError, "no running event loop")
    return running(m).task
    yield


@rule("asyncio.all_tasks")
def all_tasks(m, args, named):
    loop = running(m)
    if args or named or loop is None or loop.plugin:
        raise Stop("all_tasks() may name tasks of the runner")
    return Group(loop.jobs)
    yield


@rule("asyncio.Future")
def new_free_future(m, args, named):
    loop = named.get("loop")
    if args or set(named) - {"loop"} or not isinstance(loop, (Native, type(None))):
        raise Stop("arguments of a future")
    loop = current(m, "asyncio.Future") if loop is None else loop.data["loop"]
    return new_future(m, here(m, loop))
    yield


@rule("asyncio.iscoroutine")
def check_coroutine(m, args, named):
    v = only(args, named)
    if isinstance(v, (Unknown, Instance)) or isinstance(v, Native) and v.kind == "mock":
        return Unknown("bool", "inspection")
    return is_coroutine(v)
    yield


@rule("asyncio.isfuture")
def check_future(m, args, named):
    v = only(args, named)
    if isinstance(v, (Unknown, Instance)) or isinstance(v, Native) and v.kind == "mock":
        return Unknown("bool", "inspection")
    return is_future(v)
    yield


@rule("asyncio.Lock")
def new_lock(m, args, named):
    take(m, args, named, "")
    return Native("asyncio lock", locked=False, line=[])
    yield


@rule("asyncio.Event")
def new_event(m, args, named):
    take(m, args, named, "")
    return Native("asyncio event", value=False, line=[])
    yield


def new_semaphore(bounded):
    def run(m, args, named):
        (value,) = take(m, args, named, "value", 1)
        if type(value) is not int:
            raise Stop("undecided value of a semaphore")
        if value < 0:
            raise m.error(ValueError, "Semaphore initial value must be >= 0")
        return Native("asyncio semaphore", value=value, most=value if bounded else 0, line=[])
        yield

    return run


rule("asyncio.Semaphore")(new_semaphore(False))
rule("asyncio.BoundedSemaphore")(new_semaphore(True))


def new_queue(last):
    def run(m, args, named):
        (most,) = take(m, args, named, "maxsize", 0)
        if type(most) is not int:
            raise Stop("undecided size of a queue")
        lines = dict(getters=[], putters=[], joiners=[])
        return Native("asyncio queue", items=[], most=most, open=0, last=last, **lines)
        yield

    return run


rule("asyncio.Queue")(new_queue(False))
rule("asyncio.LifoQueue")(new_queue(True))


# The runner of coroutine tests ----------------------------------------------------------------


def driven(m, value):
    """Run a coroutine in the loop of the runner."""
    if any(isinstance(c, Class) and "loop_factory" in c.names for c in Thing.heap):
        raise Stop("a loop factory that the runner calls")
    loop = m.special.get(PLUGIN)
    if loop is None:
        loop = m.special[PLUGIN] = new_loop(m, plugin=True)
    other = m.special.get(THREAD)
    if isinstance(other, Loop) and (other.jobs or other.ready or other.timers):
        raise Stop("work on the event loop of the thread, which may be the one of the runner")
    task = new_task(m, loop, value, child=False)
    loop.run(task, more=2)
    return outcome(m, task)


def run_test(m, value):
    """A coroutine that the runner drives to its end."""
    return driven(m, value)
    yield


def run_next(m, generator):
    """The next item of an asynchronous generator that the runner drives, or END."""
    return driven(m, coroutine("fixture", lambda: m.advance_async(generator), generator))
    yield

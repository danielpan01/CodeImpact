"""Isolated operation worker. Cache refusals and a syntax predicate, never a heap.

Like metaclass_run.extended this adapter runs in an offline process with no
other engine installed. No changes to any of the frozen methods are needed.
"""

from threading import RLock, get_ident
from types import GeneratorType

from scripts import operation_arms as arms
from scripts import operation_bypass as bypass
from scripts import operation_harness as harness
from scripts.operation_values import Raised, Stop

_LOCK = RLock()
_ORIGINAL = harness.Run, harness.Delivery, bypass.runner_code


class IndexedRun(harness.Run):
    """Dispatch on parser node classes without rebuilding a method name per step."""

    def ev(self, n, f):
        self.tick()
        key = id(n)
        if mark := self.side.nodes.get(key):
            self.hit(mark)
        after = self.side.after.get(key)
        try:
            out = _EVALUATE.get(type(n), IndexedRun.unsupported)(self, n, f)
            if type(out) is GeneratorType:
                out = yield from out
        except Raised as exc:
            if after is not None and (self.wary or exc.node is n):
                self.hit(after)
            raise
        if after is not None:
            self.hit(after)
        return out


_EVALUATE = {
    cls: getattr(IndexedRun, "e_" + name)
    for name, cls in vars(harness.ast).items()
    if isinstance(cls, type) and hasattr(IndexedRun, "e_" + name)
}


def study(base, head, inputs, tests=None, checks=None, *, stats=None, indexed=True):
    """A single invocation owns both worlds. Re-enter the original on unsupported contexts."""
    with _LOCK:
        if (harness.Run, harness.Delivery, bypass.runner_code) != _ORIGINAL:
            return arms.study(base, head, inputs, tests, checks)
        run, delivery, runner = _ORIGINAL
        owner = get_ident()
        memo, hooks = {}, {}
        counts = {} if stats is None else stats

        def startup(world):
            # The hook predicate examines only the aligned changed syntax.
            if get_ident() != owner:
                return runner(world)
            if world not in hooks:
                hooks[world] = runner(world)
            else:
                counts["scans_saved"] = counts.get("scans_saved", 0) + 1
            return hooks[world]

        class Observed(delivery):
            def collect(self):
                r = self.run
                if (
                    get_ident() != owner
                    or self.row
                    or r.script
                    or r.blind
                    or self.stale
                    or r.steps
                    or r.taken
                    or r.held
                    or r.memory is not None
                ):
                    return super().collect()
                # Collection precedes definition lookup. A new branch, script, stale
                # state, or revision cannot borrow this stop. Charge every logical step.
                key = r.world, self.path, r.wary
                if key in memo:
                    reason, r.steps = memo[key]
                    counts["hits"] = counts.get("hits", 0) + 1
                    counts["steps_saved"] = counts.get("steps_saved", 0) + r.steps
                    raise Stop(reason)
                counts["collected"] = counts.get("collected", 0) + 1
                try:
                    return super().collect()
                except Stop as stop:
                    if (
                        str(stop)
                        and not r.taken
                        and not r.held
                        and r.rows == 1
                        and r.memory is None
                        and not r.admitted
                        and not r.lenient
                        and r.steps < min(harness.LIMITS[k] for k in ("steps", "total", "complete"))
                        and len(memo) < 4096
                    ):
                        memo[key] = str(stop), r.steps
                    raise

        try:
            harness.Run = IndexedRun if indexed else run
            harness.Delivery = Observed
            bypass.runner_code = startup
            return arms.study(base, head, inputs, tests, checks)
        finally:
            harness.Run, harness.Delivery, bypass.runner_code = _ORIGINAL
            # A traceback may keep a stopped run alive until cyclic GC.
            memo.clear()
            hooks.clear()

"""Request-local acceleration of a strict prefix of operation-arms-v1.

Only a Stop during the first collect can be reused. No Delivery, interpreter state,
test-specific refusal, second revision, proof or decision is stored. Both engines
start with an empty branch script and a single row. Lookup of the test follows
collect(). A different outcome, including an edit at startup, always defers.
"""

from collections import Counter

from scripts import operation_arms as arms
from scripts import operation_bypass as bypass
from scripts import operation_harness as harness
from scripts.operation_values import Stop


def stopped(world, path, wary):
    run = harness.Run(world, (), wary, False)
    run.rows, run.lenient, run.admitted = 1, False, False
    delivery = harness.Delivery(run, path, "", 0)
    delivery.stale = {} if wary else ()
    try:
        delivery.collect()
    except Stop as error:
        if (
            str(error)
            and run.rows == 1
            and not run.taken
            and not run.held
            and run.steps < min(harness.LIMITS["total"], bypass.LIMITS["complete"])
        ):
            return str(error)
    except Exception:
        # A speculative prefix may reach a change or hit an unsupported expression.
        # The unabridged path owns the actual result, including any failures.
        pass
    return None


def study(base, head, inputs, tests=None, checks=None, *, stats=None):
    arms.accept(inputs)
    checks = checks or arms.checkers()
    all_tests = set(inputs["tests"]) - set(inputs["direct"])
    todo = sorted(all_tests if tests is None else set(tests))
    arms.need(set(todo) <= all_tests, "A test to study is edited or unknown")
    try:
        pair = arms.worlds(base, head)
    except Stop as stop:
        return {s: arms.unasked(str(stop)) for s in todo}
    sources, selected = (arms.digest(base), arms.digest(head)), set(inputs["parent"])
    freq = Counter(s.partition("::")[0] for s in todo)
    first, results, cache = pair[0], {}, {}
    for sid in todo:
        path, _, name = sid.partition("::")
        if absent := [n for n, f in (("base", base), ("head", head)) if path not in f]:
            results[sid] = arms.unasked(f"the test file is not in {' and '.join(absent)}")
            continue
        if freq[path] >= 3:
            try:
                if path not in cache:
                    reason = stopped(first, path, False)
                    cautious = None
                    if reason and any(x.startswith(path + "::") for x in selected):
                        bypass.names(first)
                        cautious = stopped(first, path, True)
                    cache[path] = (reason, cautious)
                reason, cautious = cache[path]
                if reason and (sid not in selected or cautious):
                    still = []
                    if sid in selected:
                        if (hook := bypass.runner_code(first)) is not None:
                            still.append(["plugins", hook])
                        other = bypass.borrowed(first, path, name)
                        still.append(
                            [
                                "paths",
                                f"{other} takes over this definition"
                                if other is not None
                                else cautious,
                            ]
                        )
                    results[sid] = dict(record=None, open=[*still, ["reach", reason]])
                    if stats is not None:
                        stats["skipped"] = stats.get("skipped", 0) + 1
                    continue
            except Exception:
                # Preparation has no authority to replace a normal answer.
                cache[path] = (None, None)
        record, tag, still = arms.attempt(pair, sources, sid, sid in selected)
        answer = results[sid] = dict(record=record, open=still)
        if tag is not None:
            answer["mechanism"] = tag
        if record is not None and (problem := arms.confirm(base, head, record, checks)) is not None:
            answer["refused"] = problem
    return results

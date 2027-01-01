"""Offline source-only worker. No study IDs, annotations or draft judgments."""

import json
import sys
import time
import warnings

from codeimpact.real_evaluate import require
from scripts import (
    compass_live,
    operation_arms,
    relay_decisions,
    relay_runtime,
    vantage_arms,
    vantage_run,
)
from scripts.benchmark_operation import peak
from scripts.evaluate_metaclass_flow import journal
from scripts.scope_study import serialize


def predict(files, reverse):
    require(files.keys() == {"base", "head", "capture"}, "Bad source input")
    stages = {}

    def timed(key, fn, *args):
        start, cpu = time.perf_counter_ns(), time.process_time_ns()
        result = fn(*args)
        stages[key] = dict(
            ns=time.perf_counter_ns() - start,
            cpu_ns=time.process_time_ns() - cpu,
            peak_bytes=peak(),
        )
        return result

    collected = {}

    def contrast(base, head, inputs):
        collected["inputs"] = inputs
        ordinary = timed("ordinary", operation_arms.study, base, head, inputs)
        other = timed("optimized", relay_runtime.study, base, head, inputs)
        require(serialize(ordinary) == serialize(other), "Operation results differ")
        return operation_arms.settle(inputs, other)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        _, check = vantage_run.rules()
        result = timed(
            "through_operation", vantage_arms.apply, files, contrast, check, reverse, True
        )
        if result["unavailable"] or result["audit"] != "passed":
            return dict(error="upstream analysis unavailable", partial=result, timing=stages)
        previous = timed("through_compass_remaining", compass_live.finish, files, result, reverse)
        step = result["trail"][vantage_arms.OPERATION]
        claims = journal(step) | previous["metaclass"].get("claims", {})
        sources = [dict(sorted(files[s].items(), reverse=reverse)) for s in ("base", "head")]
        new = timed(
            "relay",
            relay_decisions.infer,
            *sources,
            collected["inputs"],
            previous["decisions"],
            claims,
        )
        return dict(answer=dict(parent=previous, relay=new), timing=stages)


if __name__ == "__main__":
    raw = sys.stdin.buffer.read(16_777_217)
    require(len(raw) <= 16_777_216, "Source limit")
    started, cpu = time.perf_counter_ns(), time.process_time_ns()
    response = predict(json.loads(raw), "--reverse" in sys.argv)
    response["timing"]["total"] = dict(
        ns=time.perf_counter_ns() - started, cpu_ns=time.process_time_ns() - cpu, peak_bytes=peak()
    )
    sys.stdout.buffer.write(serialize(response))

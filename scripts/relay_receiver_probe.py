"""Reproduce a diagnostic callback stop and its sensitivity. Never called by inference."""

import argparse
import ast
import hashlib
import json

from scripts import (
    compass_capture_screen,
    compass_fresh,
    isolation_guard,
    operation_arms,
    operation_bypass,
    operation_harness,
    relay_receiver,
    relay_receiver_check,
    vantage_arms,
)
from scripts.operation_values import Stop


class Locate(operation_harness.Run):
    def mentioned(self, fn, holders):
        try:
            return super().mentioned(fn, holders)
        except Stop:
            self.stop = dict(
                path=fn.module.path,
                function=fn.node.name,
                line=fn.node.lineno,
                attributes=sorted(
                    [x.lineno, x.col_offset, x.attr]
                    for x in ast.walk(fn.node)
                    if isinstance(x, ast.Attribute)
                    and x.attr in {"exec", "eval", "__import__", "import_module"}
                ),
            )
            raise


class Sensitivity(operation_harness.World):
    def body(self, node):
        # An intentionally insufficient diagnostic. Keep load, write and import sets intact.
        reads, attrs, writes, binds, imports = super().body(node)
        return reads, attrs - {"eval"}, writes, binds, imports


def locate(world, path, name):
    sample = Locate(world, (), True, False)
    sample.rows, sample.lenient, sample.admitted = 1, False, False
    task = operation_harness.Delivery(sample, path, name, 0)
    task.stale = {}
    try:
        operation_harness.drive(task.execute())
    except Stop as e:
        return dict(reason=str(e), site=getattr(sample, "stop", None))
    return None


def probe(case_id):
    files = vantage_arms.source(compass_capture_screen.blind_pack(case_id)["case"])
    name = case_id + ".json"
    raw = (compass_fresh.FIRST / name).read_bytes()
    receipt = json.loads((compass_fresh.DATA / "receipt.json").read_bytes())
    if hashlib.sha256(raw).hexdigest() != receipt["first"][name]:
        raise ValueError("Altered first observation")
    answer = json.loads(raw)["answer"]
    prior = answer["decisions"]
    a, b = files["base"], files["head"]
    args = a, b, prior["discovered"]
    facts = relay_receiver.study(*args)
    if not facts["targets"] or not relay_receiver_check.verify(*args, facts):
        raise ValueError("Missing or unverified property diagnostics")
    ordinary = operation_harness.worlds(a, b)
    diagnostic = tuple(Sensitivity(w.side) for w in operation_harness.worlds(a, b))
    settings = {k: operation_arms.captured(files[k], files["capture"], k) for k in ("base", "head")}
    observations = {}
    for sid in prior["orders"]["combined"]:
        if sid in prior["direct"]:
            continue
        path, _, qual = sid.partition("::")
        observations[sid] = dict(
            locations=[locate(world, path, qual) for world in ordinary],
            initial=operation_bypass.clear(ordinary, path, qual).failed,
            diagnostic=operation_bypass.clear(diagnostic, path, qual).failed,
            guard=isolation_guard.review(a, b, settings, sid)["reason"],
            holds=answer["obligations"].get(sid, {}).get("protections"),
        )
    return dict(facts=facts, avoidance=observations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_id")
    print(json.dumps(probe(parser.parse_args().case_id), indent=2, sort_keys=True))

"""Property-dispatch challenges. Generated Python is parsed only. No analyzed code runs."""

import argparse
import ast
import copy
import hashlib
import json
from collections import Counter
from itertools import product
from pathlib import Path

from scripts import relay_receiver, relay_receiver_check

DATA = Path(__file__).resolve().parents[1] / "datasets" / "relay-v1"
FREEZE, RESULT = (DATA / f"receiver-{s}.json" for s in ("freeze", "holdout"))
PATH = "test_objects.py"
SID = PATH + "::test_use"
KEY = PATH + "::Parent.amount#get"

# The two indices specify which original allocation reaches each field after the edits.
EDITS = (
    ("pass", (0, 1)),
    ("link = w; link.left = b", (1, 1)),
    ("link = v; link.right = b", (0, 1)),
    ("w = v", (1, 0)),
    ("w.right = w.left", (0, 0)),
    ("tmp = w.left; w.left = w.right; w.right = tmp", (1, 0)),
)
ORDINARY = ("out.amount", "out.amount = 7", "out.amount = 8; out.amount")
UNKNOWN = (
    "unknown(w); out.amount",
    "setattr(w, 'left', b); out.amount",
    "getattr(out, 'amount')",
    "Parent.amount = b; out.amount",
    "out.__class__ = Other",
    "out.__dict__['amount'] = a",
    "if opaque:\n        out.amount",
    "out.amount; del w.left",
    "alias = w.choose; alias(True).amount",
    "out = mutate(out); out.amount",
    "w.left = a; w.left += b",
    "pending = lambda: out.amount",
)
DECLARATIONS = """class Parent:
    @property
    def amount(self):
        return {number}
    @amount.setter
    def amount(self, value):
        self.new = value
class Child(Parent):
    {branch}
class Other:
    def __init__(self):
        self.amount = 3
class Pair:
    def __init__(self, left, right):
        self.left = left
        self.right = right
    def choose(self, condition):
        if condition:
            return self.left
        return self.right
"""
SECOND_HOP = """class Envelope:
    def __init__(self, inner):
        self.inner = inner
    def read(self, prefer):
        return self.inner.choose(condition=prefer)
"""


def cases(holdout):
    """One independent oracle per paired program from the layout's reference indices."""
    classes = ("Parent", "Child", "Other")
    choices = product(classes, classes, [True, False], [True, False], EDITS, ORDINARY + UNKNOWN)
    for i, (a, b, override, left, (edit, after), operation) in enumerate(choices):
        branch = "@property\n    def amount(self): return 5" if override else "pass"
        start = DECLARATIONS + (SECOND_HOP if holdout else "")
        if holdout:
            start += "def wrap(x, y): return Pair(right=y, left=x)\n"
            make, choice = "wrap(x=a, y=b)", f"Envelope(inner=w).read(prefer={left})"
        else:
            start += "def wrap(x, y): return Pair(x, y)\n"
            make, choice = "wrap(a, b)", f"w.choose({left})"
        start += f"""def test_use():
    a = {a}()
    b = {b}()
    w = {make}
    v = Pair(b, a)
    {edit}
    out = {choice}
    """
        target = (a, b)[after[0 if left else 1]]
        getter = target == "Parent" or target == "Child" and not override
        # Choose the side independently of whether a changed getter would be invoked.
        faulty = operation in UNKNOWN
        spread = (i // len(UNKNOWN + ORDINARY) + i) % 3
        programs, answers = [], []
        for j in range(2):
            open_side = faulty and spread in (j, 2)
            sink = operation if not faulty or open_side else ORDINARY[0]
            text = start.format(branch=branch, number=j + 1) + sink + "\n"
            programs.append({PATH: text})
            if open_side or (target == "Child" and override and sink != ORDINARY[0]):
                # The override is a new read-only property, independent of its parent's setter.
                answers.append("open")
            else:
                answers.append("getter" if getter and sink != ORDINARY[1] else "separate")
        yield programs, answers


def dump(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def mutate(report, i):
    changed = copy.deepcopy(report)
    side = "head" if (i // 5) % 2 else "base"
    row = changed["tests"][SID][side]
    match i % 5:
        case 0:
            changed["targets"][KEY][0][1] += 1
        case 1:
            changed["sources"].reverse()
        case 2:
            row["trace"].append(["new", 99, "Other", [1, 1, 1, 8]])
        case 3:
            row["state"] = "closed" if row["state"] == "open" else "open"
        case _:
            row["accesses"] = [] if row["accesses"] else [KEY]
    return changed


def run(holdout):
    pairs, totals, differences, observation = set(), Counter(), [], hashlib.sha256()
    for i, (files, expected) in enumerate(cases(holdout)):
        token = digest(dump([ast.dump(ast.parse(part[PATH])) for part in files]))
        if token in pairs:
            raise ValueError(f"Duplicate source pair at {i}")
        pairs.add(token)
        report = relay_receiver.study(*files, [SID])
        approved = relay_receiver_check.verify(*files, [SID], report)
        rejected = False
        actual = []
        if not report["refusal"]:
            for side in ("base", "head"):
                result = report["tests"][SID][side]
                state, reads = result["state"], result["accesses"]
                actual.append(
                    "open"
                    if state == "open" and not reads
                    else "getter"
                    if state == "closed" and reads == [KEY]
                    else "separate"
                    if state == "closed" and not reads
                    else "invalid"
                )
            rejected = not relay_receiver_check.verify(*files, [SID], mutate(report, i))
        if expected != actual or not approved or not rejected:
            differences.append([i, expected, actual, approved, rejected])
        totals.update(expected)
        totals["original_verified"] += approved
        totals["mutation_rejected"] += rejected
        observation.update(dump([token, expected, report, approved, rejected]))
    return dict(
        pairs=len(pairs),
        sides=dict(totals),
        errors=differences,
        observations_sha256=observation.hexdigest(),
    )


def pins():
    return {
        p.name: digest(p.read_bytes())
        for p in (
            Path(__file__),
            Path(relay_receiver.__file__),
            Path(relay_receiver_check.__file__),
        )
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--freeze", action="store_true")
    modes.add_argument("--holdout", action="store_true")
    modes.add_argument("--record-holdout", action="store_true")
    args = parser.parse_args()
    if args.holdout or args.record_holdout:
        frozen = FREEZE.read_bytes()
        if json.loads(frozen)["pins"] != pins():
            raise ValueError("Changed receiver dependency")
        result = dict(seed=73, freeze=digest(frozen), **run(True))
        if args.record_holdout:
            with RESULT.open("xb") as f:
                f.write(dump(result))
        elif RESULT.read_bytes() != dump(result):
            raise ValueError("Changed first reserved observation")
    else:
        result = dict(seed=11, pins=pins(), **run(False))
        if args.freeze and not result["errors"]:
            with FREEZE.open("xb") as f:
                f.write(dump(result))
        elif FREEZE.exists() and FREEZE.read_bytes() != dump(result):
            raise ValueError("Changed development observation")
    print(dump(result).decode())
    if result["errors"]:
        raise SystemExit("Receiver disagreements")


if __name__ == "__main__":
    main()

"""Check an avoidance proof of a program in which a project metaclass builds classes.

The rules are in datasets/metaclass-flow-v1/CONTRACT.md. The checker of the operation contract does
everything else. It runs here with another machine, and only while `installed` is active. That
machine also corrects some answers about classes without a project metaclass."""

import contextlib

from scripts import avoid_check, avoid_check_explore, avoid_check_share
from scripts.avoid_check_kinds import KINDS
from scripts.metaclass_avoid_check_machine import BuiltChanges, BuiltMachine, BuiltRunner
from scripts.metaclass_avoid_check_patch import PATCH_KINDS

PARTS = {"Machine": BuiltMachine, "Runner": BuiltRunner, "Changes": BuiltChanges}
# Worlds remember what the tests of a file leave behind. The parent checker needs its own ones.
KEPT = {}


@contextlib.contextmanager
def installed(kept):
    """Run the parent checker with the parts of this one and another store of worlds."""
    places = [(avoid_check, "KEPT", kept)]
    for module in (avoid_check_explore, avoid_check_share):
        places += [(module, name, part) for name, part in PARTS.items() if hasattr(module, name)]
    old = [(module, name, getattr(module, name)) for module, name, _ in places]
    kinds = {name: KINDS[name] for name in PATCH_KINDS}
    try:
        for module, name, part in places:
            setattr(module, name, part)
        KINDS.update(PATCH_KINDS)
        yield
    finally:
        KINDS.update(kinds)
        for module, name, part in old:
            setattr(module, name, part)


def check(base, head, record):
    """None accepts the record. Otherwise the text names the first problem."""
    with installed(KEPT):
        return avoid_check.check(base, head, record)

"""Check reach records of programs whose classes a project metaclass builds.

The parent checker decides everything else. This module replaces its machine while one record is
checked and puts it back afterwards. The caches of the parent hold parsed text and alignments,
which do not depend on the machine.
"""

import contextlib

from scripts import reach_check
from scripts.metaclass_reach_check_build import Building
from scripts.metaclass_reach_check_objects import ClassObjects


class Machine(ClassObjects, Building, reach_check.Machine):
    """One script of one revision, with the steps of the metaclass contract."""

    def __init__(self, *args):
        super().__init__(*args)
        self.statements, self.spaces = [], {}


@contextlib.contextmanager
def installed():
    """Let the parent follow its scripts with the machine of this module."""
    parent, reach_check.Machine = reach_check.Machine, Machine
    try:
        yield
    finally:
        reach_check.Machine = parent


def check(base, head, record):
    """Return None to accept, or a text that says why not."""
    with installed():
        return reach_check.check(base, head, record)

"""Small, inspectable export and branch controls for the offline comparison."""

from codeimpact.models import AnalysisRequest

CLIENT = "test_render.py"
LIB = "display/digits.py"
CLOCK = "display/clock.py"
INIT = "display/__init__.py"
DIRECT = CLIENT + "::test_group"
YEARS = CLIENT + "::test_years"
SHORT = CLIENT + "::test_seconds"
GROUP = LIB + "::group"
DURATION = CLOCK + "::duration"
EXPORT = """from .digits import group
from .clock import duration
"""
BEFORE = """import math
import re
def group(n):
    return re.sub('0', '_', str(n))
"""
AFTER = """import math
def group(n):
    import re
    return re.sub('0', '_', str(n))
"""
ELAPSED = """from .digits import group
def duration(seconds):
    years = seconds // (365 * 24 * 60 * 60)
    if years <= 1:
        return "short"
    return group(years)
"""
TEST = """import display
def test_group():
    assert display.group(1000) == '1___'
"""
INTERVALS = """def test_years():
    elapsed = 1000 * 365 * 86400
    assert display.duration(elapsed) == '1___'
def test_seconds():
    assert display.duration(67) == 'short'
"""


def examples():
    cases = {}

    def add(key, tests=TEST, *, init=EXPORT, base=None, head=None, labels=None):
        files = {CLIENT: tests, INIT: init, CLOCK: ELAPSED}
        pair = AnalysisRequest(
            label=key,
            base={"files": {**files, LIB: BEFORE, **(base or {})}},
            head={"files": {**files, LIB: AFTER, **(head or {})}},
        )
        cases[key] = pair, labels or {DIRECT: "uncertain"}

    hit = {DIRECT: "affected"}
    add("public", labels=hit)
    add(
        "package_alias",
        TEST.replace("import display", "import display as view").replace("display.", "view."),
        labels=hit,
    )
    named = TEST.replace("import display", "from display import digits_as_text as fmt").replace(
        "display.group", "fmt"
    )
    add(
        "named_alias",
        named,
        init=EXPORT.replace("import group", "import group as digits_as_text"),
        labels=hit,
    )
    both = TEST + INTERVALS
    add("intervals", both, labels={**hit, YEARS: "affected", SHORT: "unaffected"})
    add(
        "literal_return",
        TEST.replace("1___", "v1000"),
        base={LIB: "import math\ndef group(n): return 'v' + str(n)\n"},
        head={LIB: "import math\ndef group(n): return '#' + str(n)\n"},
        labels=hit,
    )
    add(
        "other_call",
        TEST + "    assert marker() == 1\n" + "def marker(): return 1\n",
        head={CLIENT: TEST + "    assert marker() == 1\n" + "def marker(): return 2\n"},
        labels=hit,
    )
    add("input", TEST.replace("1000", "size()"))
    add("shadow", TEST.replace("test_group():", "test_group(display):"))
    add("local", TEST + "    display = other\n")
    add("wildcard", TEST + "from vendor import *\n")
    add("rebound", init=EXPORT + "group = duration\n")
    add("ambiguous", init=EXPORT + "from .digits import group\n")
    add("hook", init=EXPORT + "register()\n")
    add("mutation", TEST + "display.group = other\n")
    add("missing_import", init=EXPORT + "from .unknown import magic\n")
    add("shadow_stdlib", base={"re.py": "pass\n"}, head={"re.py": "pass\n"})
    add("sibling_effect", head={CLOCK: ELAPSED + "register()\n"})
    add("only_before", head={INIT: EXPORT + "group = duration\n"})
    add("only_after", base={INIT: EXPORT + "group = duration\n"})
    add("late_binding", head={LIB: AFTER.replace("    return", "    re = other\n    return")})
    add(
        "branch_change",
        both,
        head={CLOCK: ELAPSED.replace("<= 1", "<= 2000")},
        labels={**hit, YEARS: "affected", SHORT: "unaffected"},
    )
    add(
        "companion",
        both,
        head={CLOCK: ELAPSED.replace('"short"', '"brief"')},
        labels={**hit, YEARS: "affected", SHORT: "affected"},
    )
    return cases

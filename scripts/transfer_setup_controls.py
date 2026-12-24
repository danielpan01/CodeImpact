"""Small policy-option construction examples for the Group A delegation path."""

from codeimpact.models import AnalysisRequest

POLICY = "kit/config.py"
TEST = "tests/test_settings.py::test_policy"
SOURCE = """from __future__ import annotations

class Options:
    def __init__(self, verbs=None):
        if verbs is None:
            verbs = {"GET", "POST"}
        self.verbs: set[str] = verbs

class Fast(Options):
    def __init__(self, tries=2, verbs=None):
        super().__init__(verbs=verbs)
"""
CLIENT = """from kit import Fast as Short

def test_policy():
    opts = Short(tries=3)
"""


def examples():
    cases = {}
    for name, mutation in {
        "simple": None,
        "local": ("test", "    opts", "    Short = fake\n    opts"),
        "binding": ("test", "tries=3", "unknown=3"),
        "custom": (
            "src",
            "    def __init__(self, tries",
            "    def __new__(cls): pass\n    def __init__(self, tries",
        ),
        "mixed": ("src", "Fast(Options)", "Fast(Other, Options)"),
        "late": ("src", "        super", "        load()\n        super"),
        "missing": ("src", "super().__init__(verbs=verbs)", "pass"),
        "overwrite": ("pkg", "import *", "import *\nFast = fake"),
        "hidden": ("src", "class Options", "__all__ = []\nclass Options"),
        "unknown": ("test", "tries=3", "tries=opaque()"),
        "later": ("test", "    opts", "    return\n    opts"),
    }.items():
        a = dict(src=SOURCE, pkg="from .config import *\n", test=CLIENT)
        b = a | {"src": SOURCE.replace(" = verbs\n", " = {v.upper() for v in verbs}\n")}
        if mutation:
            path, old, new = mutation
            side = a if name in {"late", "local", "hidden", "binding"} else b
            assert old in side[path]
            side[path] = side[path].replace(old, new)

        def files(row):
            return {
                "files": {
                    POLICY: row["src"],
                    "kit/__init__.py": row["pkg"],
                    TEST.split("::")[0]: row["test"],
                }
            }

        cases[name] = (
            AnalysisRequest(label=name, base=files(a), head=files(b)),
            {TEST: "affected" if name == "simple" or a["test"] != b["test"] else "uncertain"},
        )
    return cases

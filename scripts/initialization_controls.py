"""Guard substitutions, observable initializers and independent formatter edits."""

import ast

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require

PROVIDER = "labels.py"
CLIENT = "test_display.py"
ORDINARY = CLIENT + "::test_message"
IMPORT = "from typing import TYPE_CHECKING"
FALSE = "TYPE_CHECKING = False"
BEFORE = f"""from __future__ import annotations
{IMPORT}
if TYPE_CHECKING:
    import pathlib
MESSAGE = "ok"
def read(path: pathlib.Path | None = None):
    return MESSAGE
"""
AFTER = BEFORE.replace(IMPORT, FALSE)
CALL = """import labels as data
def test_message():
    assert data.read() == "ok"
"""
OBSERVER = CLIENT + "::test_namespace"
FORMAT = "def render(value): return str(value)\n"
NEW_FORMAT = FORMAT.replace("return str", "return '+' + str")
I18N = "src/humanize/i18n.py"
TEST = "tests/test_i18n.py::"
LOCALES = [TEST + "TestActivate.test_" + k + "_locale" for k in ("en", "none")]
FORMATTERS = [TEST + "test_" + k for k in ("intcomma", "naturaldelta")]


def examples():
    cases = {}

    def add(
        key,
        before=BEFORE,
        after=AFTER,
        tests=CALL,
        label="uncertain",
        *,
        extra=None,
        base=None,
        head=None,
        observer=None,
    ):
        shared = {CLIENT: tests, **(extra or {})}
        pair = AnalysisRequest(
            label=key,
            base={"files": {**shared, PROVIDER: before, **(base or {})}},
            head={"files": {**shared, PROVIDER: after, **(head or {})}},
        )
        labels = {ORDINARY: label}
        if observer:
            labels[OBSERVER] = observer
        cases[key] = pair, labels

    add("inert", label="unaffected")
    add("reverse", AFTER, BEFORE, label="unaffected")
    add("read_state", after=AFTER.replace('"ok"', '"changed"'), label="affected")
    add("state_only", after=BEFORE.replace('"ok"', '"changed"'), label="affected")
    add(
        "namespace",
        tests=CALL + "def test_namespace(): return vars(data)\n",
        label="unaffected",
        observer="uncertain",
    )
    add(
        "import_cache",
        tests=CALL + 'def test_namespace():\n    import sys\n    return "typing" in sys.modules\n',
        label="unaffected",
        observer="uncertain",
    )
    add("read_guard", tests=CALL + "    assert data.TYPE_CHECKING is False\n")
    add(
        "format",
        BEFORE + FORMAT,
        AFTER + NEW_FORMAT,
        CALL + "    assert data.render(2) == '2'\n",
        "affected",
    )
    add("true_guard", after=AFTER.replace(FALSE, "TYPE_CHECKING = True"))
    add("shadow", extra={"typing.py": "TYPE_CHECKING = True\n"})
    add("conflict", before=BEFORE.replace(IMPORT, IMPORT + "\nTYPE_CHECKING = False"))
    add("rebound", after=AFTER.replace(FALSE, FALSE + "\nTYPE_CHECKING = False"))
    add("wrong_order", after=AFTER.replace(FALSE, "").replace("MESSAGE", FALSE + "\nMESSAGE", 1))
    add("hook", BEFORE + "record()\n", AFTER + "record()\n")
    add("new_effect", after=AFTER + "record()\n")
    add("initializer", BEFORE.replace('"ok"', "load()"), AFTER.replace('"ok"', "load()"))
    add("wildcard", tests=CALL + "from labels import *\n")
    add("alias_escape", tests=CALL + "    alias = data\n    return alias.__dict__\n")
    add("observer_at_setup", tests=CALL + "seen = vars(data)\n")
    add("body", after=AFTER.replace("return MESSAGE", "return 'bad'"), label="affected")
    add(
        "foreign_guard",
        before=BEFORE.replace("from typing", "from guards"),
        extra={"guards.py": "TYPE_CHECKING = False\n"},
    )
    add("mode", after=AFTER.split("\n", 1)[1], label="affected")
    add("mutation", tests=CALL.replace("def test", "data.read = str\ndef test"))
    add("new_client", head={CLIENT: CALL + "    assert data.read()\n"}, label="affected")
    return cases


def projections(pair, records):
    """Exchange the entire provider, retaining its binding and all other files."""
    a, b = (v.files[I18N] for v in (pair.base, pair.head))
    require(
        a.count(IMPORT) == 1
        and ast.dump(ast.parse(a.replace(IMPORT, FALSE))) == ast.dump(ast.parse(b)),
        "Unexpected guard delta",
    )
    for key, source in (("guard", pair.base), ("companions", pair.head)):
        view = pair.model_copy(deep=True)
        view.label = "init_" + key
        view.head = source.model_copy(deep=True)
        view.head.files[I18N] = b if key == "guard" else a
        labels = (
            records
            if key == "companions"
            else {
                sid: {
                    **row,
                    "label": "unaffected",
                    "rationale": "Unchanged setup. No guard or import-cache observer.",
                }
                for sid, row in records.items()
            }
        )
        yield view, labels

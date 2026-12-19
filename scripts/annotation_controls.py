"""Source-only probes. Labels describe dependencies, never predicted test failures."""

from codeimpact.models import AnalysisRequest

OLD = "def f(x: int) -> int: return x\n"
NEW = "def f(x: str) -> int: return x\n"
IMPORT = "from lib import f\n"
CALL = "def test_call(): f(1)\n"
TEST = "test_use.py::"


def controls():
    cases = {}

    def add(name, old=OLD, new=NEW, test=IMPORT + CALL, label="uncertain", *, head=None):
        request = AnalysisRequest(
            label=name,
            base={"files": {"lib.py": old, "test_use.py": test}},
            head={"files": {"lib.py": new, "test_use.py": head or test}},
        )
        labels = label if isinstance(label, dict) else {"call": label}
        cases[name] = (request, {TEST + "test_" + k: v for k, v in labels.items()})

    readers = (
        IMPORT
        + "import inspect\nfrom inspect import signature as sig\nimport typing\n"
        + CALL
        + "def test_read(): return f.__annotations__['x']\n"
        + "def test_signature(): return sig(f).parameters['x'].annotation\n"
        + "def test_mapping(): return inspect.get_annotations(f)['x']\n"
        + "def test_hints(): return typing.get_type_hints(f)['x']\n"
        + "def test_both(): f(1); return f.__annotations__\n"
    )
    labels = dict.fromkeys(("read", "signature", "mapping", "hints", "both"), "affected")
    add("readers", test=readers, label=labels | {"call": "unaffected"})
    add("ordinary", label="unaffected")
    add("return", OLD, OLD.replace("-> int", "-> str"), label="unaffected")
    add("alias", test="from lib import f as fn\ndef test_call(): fn(1)\n", label="unaffected")
    add("qualified", test="import lib as m\ndef test_call(): m.f(1)\n", label="unaffected")
    future = "from __future__ import annotations\n"
    add("postponed", future + OLD, future + NEW, readers, labels | {"call": "unaffected"})
    for name, annotation in [
        ("effect", "register()"),
        ("unresolved", "Missing"),
        ("raising", "1 / 0"),
        ("attribute", "plugin.model"),
    ]:
        add(name, new=NEW.replace(": str", ": " + annotation))
    add(
        "forward",
        new=NEW.replace(": str", ": 'Missing'"),
        test=IMPORT + "import typing\ndef test_call(): typing.get_type_hints(f)\n",
        label="affected",
    )
    add(
        "metadata_body",
        OLD.replace("return x", "return f.__annotations__"),
        NEW.replace("return x", "return f.__annotations__"),
        label="affected",
    )
    add(
        "reflect",
        test=IMPORT + "def test_call(): f(1); getattr(f, '__annotations__')\n",
        label="affected",
    )
    add("dynamic", test=IMPORT + "def test_call(): f(1); consume(globals())\n")
    decorator = "def validate(fn):\n    fn.hints = fn.__annotations__\n    return fn\n@validate\n"
    add("validator", decorator + OLD, decorator + NEW, label="affected")
    dispatch = (
        "from functools import singledispatch\n@singledispatch\n"
        "def convert(x): return 0\n@convert.register\n"
    )
    add("dispatch", dispatch + OLD, dispatch + NEW, label="affected")
    add("shadow", "str = object()\n" + OLD, "str = object()\n" + NEW)
    add("rebound", OLD + "str = unknown\n", NEW + "str = unknown\n")
    add("shadow_import", "from plugin import str\n" + OLD, "from plugin import str\n" + NEW)
    add(
        "shadow_alias",
        test=IMPORT + "from inspect import signature as check\n"
        "def test_call(): f(1); check = unknown; check(f)\n",
    )
    effect = "seen = []\ndef register(): seen.append(1); return int\n"
    add(
        "import_effect",
        effect + OLD,
        effect + NEW.replace(": str", ": register()"),
        "import lib\ndef test_call(): lib.f(1); return lib.seen\n",
    )
    add(
        "consumer",
        test=IMPORT + "from inspect import signature as check\ndef test_call(): f(1); check(f)\n",
        label="affected",
    )
    add("before_shadow", "str = 1\n" + OLD, NEW)
    add("after_shadow", OLD, "str = 1\n" + NEW)
    many = "".join(f"a{i} = 1\n" for i in range(65))
    add("over_limit", OLD + many, NEW + many)
    add("shadow_builtin", "str = 1\n" + OLD, "str = 1\n" + NEW)
    add("import_swap", test=IMPORT + CALL, head=IMPORT + "from other import f\n" + CALL)
    add("import_swap_back", test=IMPORT + "from other import f\n" + CALL, head=IMPORT + CALL)
    add(
        "added",
        OLD,
        NEW + "def g(): return 1\n",
        "import lib\ndef test_call(): lib.g()\n",
        "affected",
    )
    add("cap", OLD, NEW, IMPORT + CALL + "#" * 68000)

    add("body", new=NEW.replace("return x", "return 0"), label="affected")
    add(
        "default",
        OLD.replace("x: int", "x: int = 1"),
        NEW.replace("x: str", "x: str = 2"),
        IMPORT + "def test_call(): f()\n",
        "affected",
    )
    add("keyword", new=NEW.replace("(x", "(*, x"), label="affected")
    add(
        "rename",
        new=NEW.replace("x", "y"),
        test=IMPORT + "def test_call(): f(x=1)\n",
        label="affected",
    )
    add("type_parameter", OLD.replace("f(", "f[T]("), NEW.replace("f(", "f[T]("))
    add(
        "method",
        "class A:\n    " + OLD.replace("f(", "f(self, "),
        "class A:\n    " + NEW.replace("f(", "f(self, "),
        "from lib import A\ndef test_call(): A().f(1)\n",
    )
    add(
        "nested",
        "def outer():\n    " + OLD + "    return f(1)\n",
        "def outer():\n    " + NEW + "    return f(1)\n",
        "from lib import outer\ndef test_call(): outer()\n",
    )
    add("direct", head=IMPORT + "def test_call(): f(2)\n", label="affected")
    add(
        "deleted",
        OLD + "def gone(): return 1\n",
        NEW,
        "import lib\ndef test_call(): lib.gone()\n",
        "affected",
    )
    add(
        "two_targets",
        OLD + "def g(): return 1\n",
        NEW + "def g(): return 2\n",
        "from lib import f, g\ndef test_call(): f(1); g()\n",
        "affected",
    )
    add(
        "fallback",
        "flag = 1\n" + OLD,
        "flag = 2\n" + NEW,
        "import lib\ndef test_call(): lib.f(1); return lib.flag\n",
        "affected",
    )
    add("companion", "flag = 1\n" + OLD, "flag = 2\n" + NEW, label="unaffected")
    # Same test AST, different import binding. A before-only ordinary call cannot
    # cancel the independently edited operation reached in the other snapshot.
    left = "from lib import f as run\ndef test_call(): run(1)\n"
    right = left.replace("import f", "import g")
    for name, test, head in [("before", right, left), ("after", left, right)]:
        add(
            name,
            OLD + "def g(x): return 1\n",
            NEW + "def g(x): return 2\n",
            test,
            "affected",
            head=head,
        )
    return cases

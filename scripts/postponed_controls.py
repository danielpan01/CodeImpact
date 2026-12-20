"""Independent source-only examples for the postponed typing-import proof."""

from codeimpact.models import AnalysisRequest

SOURCE = "kit/codec.py"
PACKAGE = "kit/__init__.py"
TEST = "test_api.py"
FUTURE = "from __future__ import annotations\n"
BASE = (
    FUTURE + "from typing import BinaryIO, NamedTuple\n"
    "def write(fp: BinaryIO, n=1): return n\n"
    "def other(): return 2\n"
)
HEAD = BASE.replace("BinaryIO, NamedTuple", "IO, NamedTuple").replace("BinaryIO", "IO[bytes]")
EXPORT = "__all__ = ('write', 'other')\nfrom .codec import write, other\n"
CALL = "import kit\ndef test_call(): kit.write(1)\n"


def examples():
    cases = {}

    def add(
        key,
        a=BASE,
        b=HEAD,
        client=CALL,
        package=EXPORT,
        label="uncertain",
        *,
        extra=None,
        after=None,
    ):
        left = {SOURCE: a, PACKAGE: package, TEST: client, **(extra or {})}
        right = left | {SOURCE: b} | (after or {})
        req = AnalysisRequest(label=key, base={"files": left}, head={"files": right})
        labels = label if isinstance(label, dict) else {"call": label}
        cases[key] = (req, {f"{TEST}::test_{k}": v for k, v in labels.items()})

    add("ordinary", label="unaffected")
    add(
        "renamed",
        client="import kit as k\ndef test_call(): k.save(1)\n",
        package="from kit.codec import write as save, other\n",
        label="unaffected",
    )
    add(
        "from_alias",
        client="from kit import write as out\ndef test_call(): out(1)\n",
        label="unaffected",
    )
    add("sibling", client="import kit\ndef test_call(): kit.other()\n", label="unaffected")
    add(
        "optional",
        BASE.replace("BinaryIO", "Optional").replace(": Optional,", ": Optional[int],"),
        HEAD.replace("IO, NamedTuple", "NamedTuple").replace("IO[bytes]", "int | None"),
        label="unaffected",
    )
    readers = (
        "import inspect\nfrom typing import get_type_hints as hints\n"
        + CALL
        + "def test_read(): return kit.write.__annotations__\n"
        "def test_signature(): return inspect.signature(kit.write)\n"
        "def test_mapping(): return inspect.get_annotations(kit.write)\n"
        "def test_evaluate(): return hints(kit.write)\n"
        "def test_both(): kit.write(1); return kit.write.__annotations__\n"
        "def test_escape(): fn = kit.write; return hints(fn)\n"
    )
    names = ("read", "signature", "mapping", "evaluate", "both", "escape")
    add("mixed", client=readers, label=dict.fromkeys(names, "affected") | {"call": "unaffected"})
    add(
        "independent_reader",
        client="from kit import write as send\n"
        "from inspect import signature as sig\ndef test_call(): return sig(send)\n",
        label="affected",
    )
    for key, path in [
        ("shadow_typing", "typing.py"),
        ("src_shadow", "src/typing/__init__.py"),
        ("collision", "kit/write.py"),
        ("setup", "tests/conftest.py"),
    ]:
        add(key, extra={path: "def unknown(): pass\n"})
    for key, code in [
        ("rebound", "IO = unknown\n"),
        ("star", "from plugin import *\n"),
        ("star_typing", "from typing import *\n"),
        ("dynamic", "data = globals()\n"),
        ("hook", "def __getattr__(name): return 0\n"),
        ("runtime", "def reader(): return IO\n"),
        ("self_read", "def inspect_it(): return write.__annotations__\n"),
        ("export_binding", "__all__ = ('IO', 'write')\n"),
    ]:
        add(key, BASE + code, HEAD + code)
    for key, marker in [
        ("alias", "from kit.codec import IO as data\n"),
        ("direct", "import kit.codec as child\n"),
        ("wildcard", "from kit import *\n"),
    ]:
        add(key, client=marker + CALL)
    add(
        "runtime_use",
        BASE.replace("return n", "return BinaryIO"),
        HEAD.replace("return n", "return IO"),
        label="affected",
    )
    add("mode", b=HEAD.removeprefix(FUTURE))
    add("effect", b=HEAD.replace("IO[bytes]", "IO[lookup()]"))
    add("default", b=HEAD.replace("n=1", "n=2"), label="affected")
    add(
        "decorator",
        BASE.replace("def write", "@validate\ndef write"),
        HEAD.replace("def write", "@validate\ndef write"),
    )
    add(
        "class_effect",
        BASE + "class Record(NamedTuple):\n    stream: BinaryIO\n",
        HEAD + "class Record(NamedTuple):\n    stream: IO[bytes]\n",
    )
    add(
        "class_reader",
        BASE + "class Record:\n    meta = write.__annotations__\n",
        HEAD + "class Record:\n    meta = write.__annotations__\n",
    )
    add("string_hint", BASE + "def f(x: 'BinaryIO'): pass\n", HEAD + "def f(x: 'BinaryIO'): pass\n")
    add(
        "initializer_consumer",
        package=EXPORT + "metadata = write.__annotations__\n",
        client="import kit\ndef test_call(): return kit.metadata\n",
        label="affected",
    )
    add("package_alias", package=EXPORT + "from .codec import IO as public\n")
    add("changed_export", after={PACKAGE: EXPORT + "new_name = write\n"})
    add(
        "helper",
        client="import kit\ndef read(): return kit.write.__annotations__\n"
        "def test_call(): kit.write(1); read()\n",
        label="affected",
    )
    add("dynamic_read", client="import kit\ndef test_call(): getattr(kit, 'write')(1)\n")
    add("opaque", client="import kit\ndef test_call(): consumer(kit.write)\n")
    add(
        "companion",
        b=HEAD.replace("return 2", "return 3"),
        client="import kit\ndef test_call(): kit.write(1); kit.other()\n",
        label="affected",
    )
    add(
        "deleted",
        b=HEAD.replace("def other(): return 2\n", ""),
        client="import kit\ndef test_call(): kit.other()\n",
        label="affected",
    )
    add("direct_edit", after={TEST: CALL.replace("(1)", "(2)")}, label="affected")
    add(
        "client_export",
        client="from kit import write as out\n__all__ = ('out',)\ndef test_call(): out(1)\n",
    )
    add("same_line", BASE.replace("n=1", "n: BinaryIO=1"), HEAD.replace("n=1", "n: BinaryIO=1"))
    add("other_client", extra={"other.py": "from kit.codec import BinaryIO as stream\n"})
    add(
        "alias_shadow",
        client="from kit import write as send\n"
        "def test_call():\n    def send(x): return x\n    send(1)\n",
    )
    add(
        "inspect_alias",
        client="import kit\nfrom inspect import signature as sig\n"
        "def test_call(): kit.write(1); sig(kit.write)\n",
        label="affected",
    )
    add("private_alias", client="from kit import codec as c\n" + CALL)
    add("package_shadow", extra={"vendor/kit/__init__.py": EXPORT})
    add("mixed_import", client=CALL + "from kit.codec import write as out\n")
    add("external_alias", client=CALL + "from sys import modules as index\n")
    add(
        "internal_alias",
        client="from auxiliary import value\n" + CALL,
        extra={"auxiliary.py": "import kit\nvalue = kit.write\n"},
    )
    add("wildcard_child", extra={"other.py": "from kit.codec import *\n"})
    add("rebound_builtin", BASE + "frozenset = object\n", HEAD + "frozenset = object\n")
    # Only one revision uses the public import. The other imports the child directly.
    other = "from kit import write as run\ndef test_call(): run(1)\n"
    opaque = "from kit.codec import write as run\ndef test_call(): run(1)\n"
    add("before_only", client=other, after={TEST: opaque})
    add("after_only", client=opaque, after={TEST: other})
    add("before_rebind", a=BASE + "BinaryIO = object()\n")
    add("after_rebind", b=HEAD + "IO = object()\n")
    add("broken", extra={"broken.py": "def "})
    add("bound", extra={f"aux{i}.py": "" for i in range(30)})
    return cases

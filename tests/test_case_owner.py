"""Milestone 91. The snippets are inert. The parent really accepts the disputed helpers."""

from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture(autouse=True)
def package_path(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


SID = "checks/test_lamp.py::Lantern.test_lamp"
FILE = "checks/test_lamp.py"


def launcher(base, head=None, *, reverse=False, edit=None):
    from scripts import review_meridian

    def side(field, changed):
        files = review_meridian.example(field, changed, reverse)["files"]
        if edit:
            edit(files, changed)
        return {"files": files}

    return AnalysisRequest(base=side(base, False), head=side(head or base, True))


def run(pair):
    from scripts import check_prism, meridian_engine, review_prism, semantic_inputs

    parent, tests, atlas = review_prism.prior(pair, semantic_inputs.settings()[0])
    args = check_prism.authored_runner(pair)
    h, p = meridian_engine.ancestors(
        pair, parent, tests, atlas, None, None, args["extra"], args["revisions"], True
    )
    args.update(previous=h, prism=p)
    original = meridian_engine.infer(pair, parent, tests, atlas, **args)
    meridian_engine.verify(pair, parent, tests, atlas, original, **args)
    order = original["orders"]["combined"]
    categories = original["categories"]["combined"]
    from scripts import case_owner, case_owner_check

    result = case_owner.project(pair, order, categories, p["decisions"])
    case_owner_check.verify(pair, order, categories, p["decisions"], result)
    return result, (pair, order, categories, p["decisions"])


@pytest.mark.parametrize("field", ["light", "illuminate", "_classSetupFailed", "_class_cleanups"])
@pytest.mark.parametrize("reverse", [False, True])
def test_real_meridian_contradictions(field, reverse):
    result, (_, order, prior, _) = run(launcher(field, reverse=reverse))
    assert SID in order and prior[SID] == "script"
    if field in ("light", "illuminate"):
        assert SID in result["order"]
    else:
        assert SID not in result["order"]


@pytest.mark.parametrize("field, line", [("_classSetupFailed", 390), ("_class_cleanups", 391)])
def test_replacement_is_source_backed(field, line):
    result, _ = run(launcher(field))
    proof = result["checks"][SID]
    assert proof["base"]["helper"]["kind"] == "class-write"
    assert proof["head"]["helper"]["site"][0] == line
    assert proof["base"]["helper"]["writer"] == "TestCase.__init_subclass__"
    assert proof["base"]["helper"]["identity"] != proof["head"]["helper"]["identity"]


def resolve(src, field="send", *, receiver="Packet", instance=True, extra=None):
    from scripts import case_owner, case_owner_check
    from scripts.case_owner_contract import Query

    files = {"src/mail.py": src, **(extra or {})}
    query = Query("src/mail.py", receiver, field, instance)
    result = case_owner.lookup(files, "base", query)
    case_owner_check.verify_lookup(files, "base", query, result)
    return result


@pytest.mark.parametrize(
    "decorator, kind",
    [("", "method"), ("@staticmethod\n    ", "static"), ("@classmethod\n    ", "class")],
)
def test_order_and_private_names(decorator, kind):
    src = (
        f"class Transport:\n    {decorator}def send(first): pass\n"
        "class Packet(Transport):\n    pass\n"
    )
    value = resolve(src)
    assert (value["owner"], value["kind"]) == ("Transport", kind)
    own = resolve(src.replace("    pass\n", "    def send(this): pass\n"))
    assert (own["owner"], own["kind"]) == ("Packet", "method")
    private = src.replace("send", "__send")
    assert resolve(private, "__send")["kind"] == "unknown"
    assert resolve(private, "_Transport__send")["owner"] == "Transport"


@pytest.mark.parametrize(
    "field",
    [
        "_classSetupFailed",
        "_class_cleanups",
        "_testMethodName",
        "_outcome",
        "_cleanups",
        "_type_equality_funcs",
    ],
)
def test_ordinary_class_does_not_inherit_framework_fields(field):
    src = f"class Packet:\n    @staticmethod\n    def {field}(): pass\n"
    assert resolve(src, field)["kind"] == "static"
    framed = "from unittest import TestCase as Runner\n" + src.replace("Packet:", "Packet(Runner):")
    found = resolve(framed, field)
    assert found["kind"] == ("class-write" if field.startswith("_class") else "instance-write")
    if found["kind"] == "instance-write":
        assert resolve(framed, field, instance=False)["kind"] == "static"


def test_new_class_hook_overwrites_arbitrary_member_on_child_only():
    src = """class Transport:
    def __init_subclass__(child):
        child.send = None
    def send(self): pass
class Packet(Transport):
    @staticmethod
    def send(): pass
"""
    assert resolve(src, receiver="Transport")["kind"] == "method"
    assert resolve(src)["kind"] == "class-write"
    assert (
        resolve(src.replace("send", "publish"), "publish")["writer"]
        == "Transport.__init_subclass__"
    )
    assert resolve(src.replace("child.send", "child.other"))["kind"] == "static"


def test_instance_setup_and_late_rebinding():
    src = """class Base:
    def __init__(obj):
        obj.send = False
class Packet(Base):
    @classmethod
    def send(cls): pass
"""
    assert resolve(src)["kind"] == "instance-write"
    assert resolve(src, instance=False)["kind"] == "class"
    assert resolve(src + "    def __init__(s): pass\n")["kind"] == "class"
    assert resolve(src + "Packet.send = 3\n")["kind"] == "unknown"
    assert resolve(src.replace("obj.send", "obj.address") + "    send = 3\n")["kind"] == "value"
    testcase = """import unittest as ut
class Parent(ut.TestCase):
    def setUp(me): me.send = 7
class Packet(Parent):
    def send(self): pass
"""
    assert resolve(testcase)["writer"] == "Parent.setUp"
    assert resolve(testcase + "    def setUp(me): pass\n")["kind"] == "method"


@pytest.mark.parametrize(
    "extra",
    [
        "def __getattribute__(self,k): return None",
        "def __init__(self): setup(self)",
        "def __init__(self): setattr(self, 'send', False)",
        "def __init__(self): self.__class__.send = False",
        "def __init__(self): self.__dict__['send'] = 2",
        "def __new__(cls): return other",
        "def __init__(self): self.send = 1 if enabled else 2",
        "__slots__ = ('send',)",
        "@property\n    def send(self): pass",
        "def __init__(self): raise KeyError()",
        "def __init__(self): self.__class__ = Other",
        "def __init__(self): r = self; r.send = 2",
    ],
)
def test_unresolved_lifecycle(extra):
    assert resolve(f"class Packet:\n    def send(self): pass\n    {extra}\n")["kind"] == "unknown"


@pytest.mark.parametrize(
    "prefix",
    [
        "class Packet(Unknown):",
        "class Packet(Packet):",
        "class Packet(make()):",
        "class Packet(metaclass=Active):",
        "class Packet(B,C):",
        "@register\nclass Packet:",
        "import unittest as x\nx = custom\nclass Packet(x.TestCase):",
        "import unittest\nclass Packet(unittest.IsolatedAsyncioTestCase):",
        "from harness import TestCase\nclass Packet(TestCase):",
        "class Packet(unittest.TestCase):",
        "class Runner:\n    def __init_subclass__(cls): register(cls)\nclass Packet(Runner):",
        "from remote import staticmethod\nclass Packet:",
    ],
)
def test_uncertain_base_or_decorator(prefix):
    assert resolve(prefix + "\n    @staticmethod\n    def send(): pass\n")["kind"] == "unknown"


def test_framework_override_local_replacement_and_unrelated_class():
    src = """import unittest
class Other:
    def __init__(self): self.send = 3
class Packet(unittest.TestCase):
    def send(self): pass
"""
    assert resolve(src)["kind"] == "method"
    assert resolve(src, extra={"src/unittest/__init__.py": ""})["kind"] == "unknown"
    assert resolve(src + "    def addTypeEqualityFunc(self, a, b): pass\n")["kind"] == "unknown"
    assert resolve(src + "    def setUpClass(cls): pass\n")["kind"] == "unknown"
    assert resolve(src + "    def setUp(self): mystery()\n")["kind"] == "unknown"


def test_bounds_and_unrelated_spelling():
    src = "class Packet:\n    def send(self): pass\n"
    assert resolve(src + "#" * 160000)["kind"] == "unknown"
    chain = "class C0:\n    def send(self): pass\n" + "".join(
        f"class C{i}(C{i - 1}): pass\n" for i in range(1, 10)
    )
    assert resolve(chain, receiver="C9")["kind"] == "unknown"
    assert resolve("class Other:\n    def send(self): pass\n" + src)["owner"] == "Packet"


@pytest.mark.parametrize("field", ["_classSetupFailed", "_class_cleanups"])
@pytest.mark.parametrize("side", ["base", "head"])
def test_one_sided_collision_or_shadow(side, field):
    from scripts import case_owner, case_owner_check
    from scripts.case_owner_contract import Query

    def files(s):
        parent = "(ut.TestCase)" if s == side else ""
        return dict(
            files={
                "test_box.py": (
                    f"import unittest as ut\nclass Box{parent}:\n"
                    f"    @staticmethod\n    def {field}(): pass\n"
                )
            }
        )

    pair = AnalysisRequest(base=files("base"), head=files("head"))
    query = Query("test_box.py", "Box", field)
    facts = {s: case_owner.lookup(getattr(pair, s).files, s, query) for s in ("base", "head")}
    assert facts[side]["kind"] == "class-write"
    assert facts["base" if side == "head" else "head"]["kind"] == "static"
    for s, record in facts.items():
        case_owner_check.verify_lookup(getattr(pair, s).files, s, query, record)
    # A real added/removed binding can also edit the test itself. That direct
    # selection survives regardless of the helper's ownership.
    outcome, _ = run(launcher(field, "light") if side == "base" else launcher("light", field))
    assert outcome["categories"][SID] == "direct"


def test_launcher_vector_also_requires_class_ownership():
    def edit(files, head):
        files[FILE] = files[FILE].replace("argv", "_class_cleanups")

    result, (_, _, prior, _) = run(launcher("light", edit=edit))
    assert prior[SID] == "script"
    assert SID not in result["order"]
    assert result["checks"][SID]["head"]["vector"]["kind"] == "class-write"


def test_overridden_framework_prerequisite_cannot_launch():
    result, (_, _, prior, _) = run(launcher("addTypeEqualityFunc"))
    assert prior[SID] == "script"
    assert SID not in result["order"]


def test_keep_independent_paths():
    def edit(files, changed):
        files["checks/test_other.py"] = (
            "from shop.desk import console\ndef test_other():\n    console(['cmd','draw'])\n"
        )

    result, (_, order, kinds, _) = run(launcher("_class_cleanups", edit=edit))
    other = "checks/test_other.py::test_other"
    assert SID in order and kinds[other] == "resolved"
    assert result["order"] == [other] and result["categories"] == {other: "resolved"}


def test_fallback_with_ambiguous_owner_kept():
    def edit(files, changed):
        if changed:
            files["unittest.py"] = "pass\n"

    result, (_, order, kinds, _) = run(launcher("_classSetupFailed", edit=edit))
    assert result["order"] == order and result["categories"][SID] == kinds[SID] == "conservative"


def test_reject_tampered_proofs_and_detached_activations(monkeypatch):
    from scripts import case_owner, case_owner_check

    result, inputs = run(launcher("light"))

    def broken(*args, **kwargs):
        raise AssertionError("Verifier invoked inference")

    monkeypatch.setattr(case_owner, "lookup", broken)
    monkeypatch.setattr(case_owner, "project", broken)
    case_owner_check.verify(*inputs, result)
    for field, value in [
        ("owner", "Fake"),
        ("kind", "method"),
        ("identity", "x"),
        ("key", "no"),
        ("site", [10, 1, 10, 3]),
        ("framework", None),
    ]:
        forged = deepcopy(result)
        forged["checks"][SID]["base"]["helper"][field] = value
        with pytest.raises(ValueError):
            case_owner_check.verify(*inputs, forged)
    for field in ["test", "vector", "helper", "invocation"]:
        forged = deepcopy(result)
        del forged["checks"][SID]["head"][field]
        with pytest.raises(ValueError):
            case_owner_check.verify(*inputs, forged)
    forged = deepcopy(result)
    forged["checks"][SID]["base"] = forged["checks"][SID]["head"]
    with pytest.raises(ValueError):
        case_owner_check.verify(*inputs, forged)
    forged = deepcopy(result)
    del forged["checks"][SID]
    with pytest.raises(ValueError):
        case_owner_check.verify(*inputs, forged)
    forged = deepcopy(inputs[-1])
    forged[SID]["before"]["steps"][3]["site"][0] += 1
    with pytest.raises(ValueError):
        case_owner_check.verify(*inputs[:-1], forged, result)


@pytest.mark.parametrize("changed", ["base", "head"])
def test_vector_change_keeps_real_fallback_and_requires_both_sides(changed):
    from scripts import case_owner, case_owner_check

    def change(files, head):
        if head == (changed == "head"):
            files[FILE] = files[FILE].replace("argv", "_class_cleanups")

    pair = launcher("light", edit=change)
    result, (_, order, prior, _) = run(pair)
    assert prior[SID] == result["categories"][SID] == "conservative"
    assert result["order"] == order

    # Test the lower-level bilateral ownership gate independently. Assemble two
    # valid, side-specific script witnesses without pretending this is the
    # actual parent selection after a change to the companion module.
    _, (_, _, _, plain) = run(launcher("light"))

    def both(files, head):
        files[FILE] = files[FILE].replace("argv", "_class_cleanups")

    _, (_, _, _, shadow) = run(launcher("light", edit=both))
    key = "before" if changed == "base" else "after"
    combined = deepcopy(plain)
    combined[SID][key] = shadow[SID][key]
    inputs = pair, [SID], {SID: "script"}, combined
    projected = case_owner.project(*inputs)
    case_owner_check.verify(*inputs, projected)
    assert not projected["order"]
    assert projected["checks"][SID][changed]["vector"]["kind"] == "class-write"


def test_same_test_keeps_real_alternate_call():
    def edit(files, changed):
        files[FILE] = "from shop.desk import console\n" + files[FILE].replace(
            "        with tempfile.", "        console(['cmd','draw'])\n        with tempfile."
        )

    result, (_, order, kinds, _) = run(launcher("_class_cleanups", edit=edit))
    assert kinds[SID] == result["categories"][SID] == "resolved"
    assert order == result["order"]


def test_shadowed_module_or_ambiguous_import_does_not_establish_framework():
    code = "import unittest\nclass Packet(unittest.TestCase):\n    def send(self): pass\n"
    assert resolve(code, extra={"tests/unittest.py": ""})["kind"] == "unknown"
    assert (
        resolve(
            code.replace("import unittest", "import unittest.TestCase as C").replace(
                "Packet(unittest.TestCase)", "Packet(C)"
            )
        )["kind"]
        == "unknown"
    )
    assert resolve("# coding: latin-1\n" + code)["kind"] == "unknown"


def test_nested_writes_and_late_method():
    code = """class Base:
    def __init_subclass__(cls): cls.send = 0
class Middle(Base):
    def __init_subclass__(cls): cls.other = 1
class Packet(Middle):
    pass
"""
    assert resolve(code)["owner"] == "Middle"
    assert resolve(code + "    send = None\n    def send(s): pass\n")["kind"] == "method"
    assert (
        resolve(code + "    def __init__(p): p.send = None; p.send = 0\n")["kind"]
        == "instance-write"
    )


def test_verifier_rejects_forged_retention_and_authenticated_source_drift(monkeypatch, tmp_path):
    from scripts import case_owner_check
    from scripts import case_owner_contract as spec

    result, inputs = run(launcher("_class_cleanups"))
    altered = deepcopy(result)
    altered["order"].append(SID)
    altered["categories"][SID] = "script"
    altered["checks"][SID]["retained"] = True
    with pytest.raises(ValueError):
        case_owner_check.verify(*inputs, altered)
    # Replace the pinned source with different bytes without touching any archive.
    (tmp_path / "case.py.txt").write_text("class TestCase: pass\n")
    monkeypatch.setattr(spec, "SOURCE", tmp_path)
    with pytest.raises(ValueError):
        case_owner_check.verify(*inputs, result)


def test_missing_evidence_and_missing_snapshot():
    from scripts import case_owner_check

    result, inputs = run(launcher("light"))
    with pytest.raises(ValueError):
        case_owner_check.verify(*inputs[:-1], {}, result)
    inputs[0].head.files.pop(FILE)
    with pytest.raises(ValueError):
        case_owner_check.verify(*inputs, result)


def test_receipt_records_pre_use_checks_and_observed_invocation():
    from scripts import case_owner_check

    result, inputs = run(launcher("light"))
    facts = result["checks"][SID]["base"]
    assert facts["invocation"][0] == 14
    assert [row["method"] for row in facts["helper"]["phases"]] == [
        "TestCase.__init_subclass__",
        "TestCase.__init__",
        "TestCase.run",
        "TestCase.setUp",
    ]
    assert [row["method"] for row in facts["vector"]["phases"]] == ["TestCase.__init_subclass__"]
    facts["helper"]["phases"].pop(0)
    with pytest.raises(ValueError):
        case_owner_check.verify(*inputs, result)


def test_stops_at_class_header_and_does_not_claim_framework_aliases():
    assert (
        resolve("import unittest.TestCase as C\nclass Packet(C):\n    def send(s): pass\n")["kind"]
        == "unknown"
    )
    src = "from unittest import TestCase\nclass Packet(TestCase):\n    def send(s): pass\n"
    assert resolve("# coding: latin-1\n" + src)["kind"] == "unknown"
    assert (
        resolve(
            "class Packet:\n    def send(s): pass", extra={str(k) + ".py": "" for k in range(32)}
        )["kind"]
        == "unknown"
    )


@pytest.mark.parametrize("rename", ["class", "receiver", "local", "distinct"])
def test_private_spelling_respects_lexical_owner(rename):
    def edit(files, head):
        if rename == "class":
            files[FILE] = files[FILE].replace("Lantern", "__Lantern")
        else:
            receiver = "_Lantern__v" if rename == "local" else "__v"
            local = {"receiver": "_Lantern__v", "local": "__v", "distinct": "__other"}[rename]
            files[FILE] = files[FILE].replace("self", receiver).replace("shape", local)

    result, (_, order, prior, _) = run(launcher("__light", edit=edit))
    [sid] = order
    assert prior[sid] == "script"
    if rename == "distinct":
        assert result["order"] == [sid]
        assert result["checks"][sid]["head"]["helper"]["key"] == "_Lantern__light"
    else:
        assert result["order"] == []
        assert result["checks"][sid]["base"]["blocked"] == "Private name conflict"


def test_unrelated_eager_hook_can_also_rebind_the_selected_class():
    code = """class Packet:
    def send(self): pass
class Base:
    def __init_subclass__(cls):
        Packet.send = None
class Other(Base):
    pass
"""
    assert resolve(code)["kind"] == "unknown"
    assert resolve(code.replace("Packet.send", "cls.send"))["kind"] == "method"


def test_conditional_projection_requires_actual_class_owner_even_for_a_renamed_launcher():
    def edit(files, head):
        files[FILE] = files[FILE].replace("Lantern", "Relay").replace("test_lamp", "test_switch")

    result, (_, order, prior, _) = run(launcher("_class_cleanups", edit=edit))
    [sid] = order
    assert prior[sid] == "script" and sid.endswith("::Relay.test_switch")
    assert not result["order"]


def test_cannot_certify_an_omitted_write_even_with_consistent_forward_projection(monkeypatch):
    from scripts import case_owner, case_owner_check

    _, inputs = run(launcher("_classSetupFailed"))
    monkeypatch.setattr(case_owner, "_writes", lambda fn: [])
    unsound = case_owner.project(*inputs)
    assert unsound["order"] == [SID]
    with pytest.raises(ValueError):
        case_owner_check.verify(*inputs, unsound)


def test_an_altered_contract_is_not_a_valid_unknown_result(monkeypatch, tmp_path):
    from scripts import case_owner, case_owner_contract

    _, inputs = run(launcher("light"))
    (tmp_path / "case.py.txt").write_text("class TestCase: pass\n")
    monkeypatch.setattr(case_owner_contract, "SOURCE", tmp_path)
    with pytest.raises(ValueError, match="Pin drift"):
        case_owner.project(*inputs)


def test_setup_cannot_replace_delivery():
    code = """from unittest import TestCase
class Packet(TestCase):
    def setUp(self): self._callTestMethod = False
    def send(self): pass
"""
    assert resolve(code)["kind"] == "unknown"
    assert resolve(code.replace("_callTestMethod", "unrelated"))["kind"] == "method"

"""Adversarial review of singleton input and test lifecycle prerequisites."""

from pathlib import Path

import pytest


@pytest.fixture
def authored(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.lifecycle_identity import prove
    from tests.test_lifecycle_identity import APP, SID, TARGET, TEST, example

    def check(arg="Z", *, extra="", provider=APP, caller=TEST, reexport=""):
        pair = example(arg, extra, provider, caller)
        for revision in (pair.base, pair.head):
            revision.files["demo/__init__.py"] += reexport
        assert prove(pair, SID, TARGET)["action"] == "retain"

    return check, APP, TEST


def test_reflective_builtin_can_supply_the_marker(authored):
    check, _, _ = authored
    check("__builtins__['getattr'](demo,'FIRST')")


def test_allowlisted_method_name_can_still_be_a_reexport(authored):
    check, _, _ = authored
    check("demo.append", reexport="from .dispatch import FIRST as append\n")


def test_eager_sibling_variadic_annotation_calls_the_matcher(authored):
    check, _, _ = authored
    check("2", extra=" def test_other(self,*args: demo.visit([Z],[9])): pass\n")


def test_all_arguments_are_bound_before_call_entry(authored):
    check, _, _ = authored
    check("Z, missing")


def test_testcase_does_not_supply_a_second_bound_argument(authored):
    check, _, test = authored
    check(caller=test.replace("test_case(self)", "test_case(x, /, self)"))


def test_unpacking_overwrites_the_key_before_the_branch(authored):
    check, app, _ = authored
    check(provider=app.replace("key,value", "key,key"))


def test_unavailable_keyword_only_argument_blocks_setup(authored):
    check, app, _ = authored
    check(provider=app.replace("visit(keys, items)", "visit(keys, items, *, mode)"))


def test_set_up_may_be_a_generator_body(authored):
    check, _, test = authored
    check(caller=test.replace("self.check=demo.visit", "self.check=demo.visit\n  yield 1"))


def test_named_input_may_rebind_the_callee_after_import(authored):
    check, app, _ = authored
    check(provider=app + "\nvisit = None\n")

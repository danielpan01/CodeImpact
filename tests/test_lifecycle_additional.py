"""Independent negative controls for prerequisite order and lexical lifetime."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def sources(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ('value="blue"', "value=explode()"),
        ('value="blue"', 'value: missing="blue"'),
        ('value="blue"', 'value="blue", *, extra=explode()'),
    ],
)
def test_nested_headers_are_eager_even_when_arguments_are_supplied(before, after):
    from scripts.lifecycle_flow import prove
    from tests.test_lifecycle_flow import CALL, FIX, SID, TARGET, sample

    pair = sample(CALL.replace("dispatch()", 'dispatch("blue")'), FIX.replace(before, after))
    assert prove(pair, SID, TARGET)["action"] == "retain"


def test_explicit_usefixtures_precedes_plain_argument_setup():
    from scripts.lifecycle_flow import prove
    from tests.test_lifecycle_flow import FIX, SID, TARGET, sample

    pair = sample(
        """import pytest
@pytest.mark.usefixtures("stop")
def test_signal(delivered):
 pass
""",
        FIX
        + """
@serve
def stop():
 raise Exception()
@serve
def delivered(dispatch):
 return dispatch()
""",
    )
    assert prove(pair, SID, TARGET)["action"] == "retain"


def test_implicit_package_initialization_precedes_module_binding():
    from scripts.lifecycle_flow import prove
    from tests.test_lifecycle_flow import FIX, SID, TARGET, sample

    pair = sample(fix=FIX.replace("from studio", "from pkg.studio"))
    for side in (pair.base, pair.head):
        side.files["src/pkg/studio.py"] = side.files.pop("src/studio.py")
        side.files["src/pkg/__init__.py"] = "raise RuntimeError()"
    assert prove(pair, SID, TARGET.replace("src/", "src/pkg/"))["action"] == "retain"


def test_importing_the_test_package_can_call_the_identity_guard():
    from scripts.lifecycle_identity import prove
    from tests.test_lifecycle_identity import SID, TARGET, example

    pair = example("2")
    for side in (pair.base, pair.head):
        side.files["suite/__init__.py"] = "from demo import FIRST, visit\nvisit([FIRST], [1])"
    assert prove(pair, SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        ("hutils/unittest.py", "_key: str", "_key: str, *, required"),
        ("hutils/unittest.py", "_key: str", "_key: str=explode()"),
        (
            "tests/test_unittest.py",
            "def test_assert_same(self):",
            "async def test_assert_same(self):",
        ),
        (
            "tests/test_unittest.py",
            "def test_assert_same(self):",
            "def test_assert_same(self):\n        if False: yield",
        ),
        ("tests/test_unittest.py", "def test_assert_same(self):", "def test_assert_same(self):"),
    ],
)
def test_lookup_needs_a_runnable_test_and_compatible_helper(path, old, new):
    import json

    from codeimpact.models import AnalysisRequest
    from scripts.lifecycle_lookup import prove
    from tests.test_lifecycle_lookup import SID, TARGET

    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "datasets/semantic-flow-v1/screen/sem_keys.json").read_text())
    pair = AnalysisRequest.model_validate(data["inputs"])
    for side in (pair.base, pair.head):
        assert old in side.files[path]
        side.files[path] = side.files[path].replace(old, new)
        if old == new:
            side.files[path] += "\nFuncTestCaseAPITests.assert_same = None\n"
    assert prove(pair, SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "path,append",
    [
        ("tests/__init__.py", "raise RuntimeError()"),
        ("tests/test_unittest.py", "def setUpModule(): raise RuntimeError()"),
        ("hutils/__init__.py", "TestCaseMixin.assert_same = None"),
        ("hutils/unittest.py", "TestCaseMixin.assertEqual = None"),
        ("tests/conftest.py", "def pytest_runtest_setup(item): raise RuntimeError()"),
    ],
)
def test_independent_startup_blocks_key_proof(path, append):
    import json

    from codeimpact.models import AnalysisRequest
    from scripts.lifecycle_lookup import prove
    from tests.test_lifecycle_lookup import SID, TARGET

    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "datasets/semantic-flow-v1/screen/sem_keys.json").read_text())
    pair = AnalysisRequest.model_validate(data["inputs"])
    pair.head.files[path] = pair.head.files.get(path, "") + "\n" + append + "\n"
    assert prove(pair, SID, TARGET)["action"] == "retain"

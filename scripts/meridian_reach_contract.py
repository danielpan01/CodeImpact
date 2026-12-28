"""Vocabulary and display formatting only. Both passes own their facts."""

from dataclasses import dataclass

BUILTINS = frozenset("bool str type int float list Exception hasattr range".split())
LIBRARIES = frozenset(
    """
    typing.List typing.Dict typing.Tuple typing.Union typing.Optional typing.Callable
    typing._BaseGenericAlias dataclasses.dataclass statistics.mean time.monotonic time.sleep
    unittest.TestCase pytest.fixture
    """.split()
)
MODULES = frozenset("unittest typing inspect argparse socket time pytest".split())
RESERVED = frozenset(
    """
    __path__ __builtins__ __getattr__ __dir__ __name__ __test__ __all__ __class__
    __file__ __package__ __spec__ __debug__ __loader__ __annotations__ __dict__
    setup_module setUpModule setup_function tearDownModule pytest_plugins pytestmark load_tests
    """.split()
)
# A deliberately broad veto. No ownership is inferred from this list alone.
FRAMEWORK = (
    "_",
    "assert",
    "fail",
    "setUp",
    "tearDown",
    "setup_",
    "teardown_",
    "run",
    "debug",
    "skip",
    "add",
    "do",
    "enter",
    "defaultTest",
    "countTest",
    "shortDescription",
    "id",
    "longMessage",
    "maxDiff",
    "subTest",
)


@dataclass(frozen=True)
class Reference:
    """A symbolic name, never an imported object or a target-supplied callable."""

    key: str


def display(value):
    return value.key if isinstance(value, Reference) else repr(value)


def describe(parameters):
    return "Bind " + (
        ", ".join(f"{k}={display(v)}" for k, v in parameters.items()) or "no arguments"
    )

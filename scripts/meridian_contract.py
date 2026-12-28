"""Wire vocabulary and finite limits. No inference or verification state."""

from scripts.atlas_core import span

# CPython 3.12 unittest.TestCase.__init__ and run. These instance writes precede
# the test. A non-data descriptor cannot override them.
TEST_FIELDS = frozenset(
    "_testMethodName _outcome _testMethodDoc _cleanups _subtest _type_equality_funcs "
    "_asyncioRunner _asyncioTestContext".split()
)
DYNAMIC = frozenset({"__getattr__", "__getattribute__", "__setattr__", "__delattr__"})
MUTATE = frozenset({"vars", "setattr", "delattr", "__dict__", "__setattr__", "__delattr__"})
READ = frozenset({"read_text", "read_bytes", "open"})
MAX_FILES = 64
MAX_TEXT = 400_000
MAX_NODES = 100_000
MAX_EVENTS = 128
KINDS = ("scoped-call", "guard-dominance")
OPTIONS = ("safe", "ordinary", "assumptions", "cuts", "source", "combined", "ranking")


def event(path, node, role, name):
    return dict(path=path, site=span(node), role=role, name=name)


def record(events):
    events = sorted(events, key=lambda e: (e["path"], e["site"], e["role"], e["name"]))
    blocked = next(
        (
            x["role"]
            for x in events
            if x["role"]
            in {
                "path mutation",
                "companion observed",
                "descriptor conflict",
                "instance write",
                "local module",
                "dynamic lookup",
                "inventory limit",
                "unresolved launch",
            }
        ),
        None,
    )
    return dict(events=events, blocked=blocked, limit=False)


def limit():
    return dict(events=[], blocked="inventory limit", limit=True)


PATH_SLOTS = frozenset(
    {
        "_str",
        "_raw_paths",
        "_parts",
        "_drv",
        "_root",
        "_tail_cached",
        "_tail",
        "_parts_normcase_cached",
        "_str_normcase_cached",
        "__class__",
        "__fspath__",
        "__str__",
        "open",
        "read_text",
        "read_bytes",
    }
)

# Data descriptors declared by type and object on the CPython 3.12 baseline.
META = frozenset(
    """
__basicsize__ __itemsize__ __flags__ __weakrefoffset__ __base__ __dictoffset__
__name__ __qualname__ __bases__ __mro__ __module__ __abstractmethods__ __dict__
__doc__ __text_signature__ __annotations__ __type_params__ __class__
""".split()
)

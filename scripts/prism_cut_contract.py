"""Finite vocabulary and serialization for the closed-call research contract.

No binding, traversal, comparison or validation logic lives here. The two
passes must supply their own complete set of call sites and bypasses.
"""

from scripts.atlas_core import event, module, span

REASON = (
    "The companion changes only a different test. Closed startup and every "
    "consumer route bypass the edited expressions."
)
IMPORTS = frozenset(
    "pytest os re pickle datetime srt unittest collections inspect types django".split()
)
MEMBERS = {
    "pathlib": ("Path",),
    "typing": ("List",),
    "datetime": ("timedelta",),
    "unittest.mock": ("MagicMock",),
    "django.db.models": ("ForeignKey", "ManyToManyField", "OneToOneField"),
    "django.db": ("models",),
    "django.apps": ("apps",),
}
ANNOTATIONS = frozenset(
    (
        "int",
        "str",
        "bool",
        "float",
        "dict",
        "srt.Subtitle",
        "List[srt.Subtitle]",
        "List[dict]",
        "List[str]",
    )
)
SAFE_CALLS = frozenset(
    """
    abs int str list dict enumerate len range sorted
    ValueError FileNotFoundError pytest.raises srt.Subtitle datetime.timedelta
    srt.parse open os.path.abspath os.path.normpath os.path.relpath os.path.isfile
    self.assertEqual
    """.split()
)
MEMBER_CALLS = frozenset("append extend strip split startswith join read".split())
ATTRIBUTES = MEMBER_CALLS | frozenset(
    "content start end index abspath normpath relpath isfile path Subtitle timedelta "
    "parse raises assertEqual".split()
)
LIMIT = 12
TEXT = {
    "disjoint": "All statically possible local calls stay in unedited functions.",
    "selector": "An exact string match excludes the alternative containing the edited helper.",
    "empty": "An empty list takes the first branch, excluding the edited loop.",
}


def side(sid, target, test, binding, operations, companion, calls, guards, reads):
    """Format independently obtained locations in lexical order, preserving both sides."""
    caller = sid.partition("::")[0]
    steps = [
        event("test", sid, test, "Ordinary test with no setup, fixtures or cleanup."),
        event("import", module(caller), binding, "One source-owned provider in a flat package."),
    ]
    if companion:
        steps.append(
            event(
                "registration",
                module(caller),
                companion,
                "A separate test declaration. Its body is deferred.",
            )
        )
    # These are sites of potential calls, not a runtime execution schedule.
    for owner, node, destination in sorted(calls, key=lambda c: (c[0] != sid, c[0], span(c[1]))):
        steps.append(event("invocation", owner, node, f"Check possible call to {destination}."))
    for owner, node, path in sorted(reads, key=lambda r: (r[0], span(r[1]))):
        steps.append(
            event("argument", owner, node, f"Read operand resolves to data path {path!r}.")
        )
    for owner, node, kind, value, excluded in sorted(
        guards, key=lambda g: (g[0], span(g[1]), span(g[4]))
    ):
        steps.append(event("guard", owner, node, f"{TEXT[kind]} Bound value {value!r}."))
        steps.append(
            event("prerequisite", owner, excluded, "This site requires the alternative branch.")
        )
    cut = guards[0][2] if guards else "disjoint"
    steps.extend(
        [
            event("bypass", sid, test, TEXT[cut]),
            event("operation", target, operations[0], "First edited expression excluded."),
        ]
    )
    return dict(
        target=target,
        expression=span(operations[0]),
        operations=[span(node) for node in operations],
        cut=cut,
        steps=steps,
    )

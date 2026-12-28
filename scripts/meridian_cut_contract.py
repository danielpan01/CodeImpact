"""Finite vocabulary and evidence serialization. No claim selection or binding logic."""

from scripts.atlas_core import event, module, span

IMPORTS = frozenset({"os", "time", "copy", "json", "argparse", "pytest"})
RESERVED = ("__", "pytest", "setup", "teardown", "load_tests")
NATIVE = frozenset({"byref", "get_last_error", "wintypes", "FormatError", "WinDLL", "WinError"})
PLAIN = frozenset({"int", "str", "bool", "float", "list", "len", "isinstance", "ValueError"})
METHODS = frozenset({"isdigit", "split", "index", "extend", "lower"})
AUXILIARY = frozenset(
    {"LICENSE", "LICENSE.txt", "README.md", "MANIFEST.in", ".gitignore", ".travis.yml"}
)
REASON = (
    "Every call binds the same discriminator. A rejecting guard or an unselected "
    "branch precedes the only production edit. Startup and collection have no "
    "independent observation in the isolated runner."
)
NOTES = {
    "range": "Outside the strict bounds. Even successful setup leads to a raise before the edit.",
    "selector": "The literal comparison is false. The edited suite cannot run.",
}


def certificate(
    sid,
    test,
    binding,
    peer,
    target,
    calls,
    value,
    predicate,
    branch,
    operation,
    kind,
    fixture,
    conversion,
    revision,
):
    """Both passes supply a complete independent list. Call sites are possibilities."""
    owner = module(sid.split("::")[0])
    steps = [
        event("test", sid, test, "Unchanged isolated test."),
        event("import", owner, binding, "One unshadowed provider, with no active runner hooks."),
    ]
    if peer:
        steps.append(
            event("registration", owner, peer, "Deferred sibling. No read or write observes it.")
        )
    if fixture:
        steps.append(event("fixture", sid, fixture, "Standard isolated temporary directory."))
    for caller, node, destination, name, bound, source, operand in calls:
        steps.extend(
            [
                event("invocation", caller, node, f"Possible call to {destination}."),
                event("argument", source, operand, f"{name} receives {bound!r}."),
            ]
        )
    if conversion:
        steps.append(event("binding", target, conversion, f"Integer conversion gives {value!r}."))
    steps.extend(
        [
            event("guard", target, predicate, f"Discriminator at comparison is {value!r}."),
            event("bypass", target, branch, NOTES[kind]),
            event("operation", target, operation, "The excluded edit."),
        ]
    )
    return dict(target=target, expression=span(operation), steps=steps, cut=kind, revision=revision)

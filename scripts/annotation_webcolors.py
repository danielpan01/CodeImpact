"""Derive the Webcolors views from the audited Git pair, without writing snapshots."""

import ast
import hashlib

from codeimpact.models import Snapshot
from codeimpact.real_evaluate import require
from codeimpact.v4_evaluate import source_inventory
from scripts import evaluate_evidence_priority as priority

MODULE = "src/webcolors.py"
# Only these complete headers introduce no new or changed module bindings.
HEADERS = {
    "normalize_hex": (313, 315),
    "_normalize_integer_rgb": (329, 331),
    "name_to_hex": (374, 376),
    "hex_to_name": (426, 428),
    "_percent_to_integer": (569, 570),
}
ANNOTATIONS = "c078d1be468b2bb84ebfbb99b4bcf6d2baa3f978498845a2e7f9279442f87949"
REMAINDER = "f95061e6c0257c919d3b54ab9f47b9b4b2855d7e37c53054747b2965e346d89a"


def _erase(source, *, annotated):
    """Erase exactly the audited fields. Preserve binding, defaults and nested syntax."""
    tree = ast.parse(source, type_comments=True)
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    for name in HEADERS:
        node = functions[name]
        require(not node.decorator_list and not node.type_params, f"Header drift: {name}")
        for value in [node.returns, *(arg.annotation for arg in node.args.args)]:
            if annotated:
                require(
                    isinstance(value, ast.Name) and value.id in {"str", "int"},
                    f"Unsupported annotation: {name}",
                )
            else:
                require(value is None, f"Unexpected annotation: {name}")
        node.returns = None
        for arg in node.args.args:
            arg.annotation = None
    return tree, functions


def _project(snapshot, original, lines, digest, *, annotated, policy):
    source = "".join(lines)
    require(hashlib.sha256(source.encode()).hexdigest() == digest, "Webcolors projection drift")
    projected, _ = _erase(source, annotated=annotated)
    require(ast.dump(original) == ast.dump(projected), "Non-annotation edit in projection")
    derived = Snapshot(files={**snapshot.files, MODULE: source})
    require(
        source_inventory(derived, policy=policy) == source_inventory(snapshot, policy=policy),
        "Projected test inventory drift",
    )
    return derived.files


def views():
    """Return base, head and draft label by stable ID for each comparison."""
    request, settings, records, _ = priority.inputs()
    base, head = request.base.files, request.head.files
    old_tree, before = _erase(base[MODULE], annotated=False)
    new_tree, after = _erase(head[MODULE], annotated=True)
    left, right = base[MODULE].splitlines(True), head[MODULE].splitlines(True)
    for name, (i, j) in HEADERS.items():
        require((before[name].lineno, after[name].lineno) == (i, j), f"Line drift: {name}")
        require(ast.dump(before[name]) == ast.dump(after[name]), f"Binding or body drift: {name}")
        left[i - 1], right[j - 1] = right[j - 1], left[i - 1]
    require(
        [ast.dump(n) for n in before["hex_to_rgb"].body]
        != [ast.dump(n) for n in after["hex_to_rgb"].body],
        "Missing independent body edit",
    )
    policy = settings["policy"]
    annotations = _project(request.base, old_tree, left, ANNOTATIONS, annotated=True, policy=policy)
    remainder = _project(request.head, new_tree, right, REMAINDER, annotated=False, policy=policy)
    # The separate source review in datasets/annotation-impact-v1/webcolors/
    # finds no annotation readers. Every original positive has another cause.
    labels = {sid: record["label"] for sid, record in records.items()}
    return {
        "webcolors-full": (base, head, labels),
        "webcolors-annotations": (base, annotations, dict.fromkeys(labels, "unaffected")),
        "webcolors-remainder": (base, remainder, labels.copy()),
    }

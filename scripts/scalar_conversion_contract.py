"""Scope bounds and evidence vocabulary for direct, unary scalar conversions."""

import ast
from copy import copy

from codeimpact.real_evaluate import require
from scripts import receiver_state_contract as state
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, name, span
from scripts.fixture_activation_contract import scalar

NAMES = frozenset(("str", "int", "bool"))
STANDARD = "The captured module globals and standard built-ins remain unchanged."


def closed(tree):
    """Allow the forwarding study's modules and simple module-level data aliases."""
    for stmt in body(tree):
        if isinstance(stmt, ast.Assign):
            require(isinstance(one(stmt.targets), ast.Name), "Open global write")
            require(
                all(
                    isinstance(n, (ast.Name, ast.Load, ast.Attribute, ast.Subscript, ast.Constant))
                    for n in ast.walk(stmt.value)
                ),
                "Open global expression",
            )
        else:
            require(
                isinstance(stmt, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef)),
                "Open module scope",
            )
    for node in ast.walk(tree):
        require(not isinstance(node, (ast.Global, ast.Nonlocal, ast.NamedExpr)), "Dynamic binding")
        if isinstance(node, ast.Name):
            require(
                node.id not in {"__builtins__", "builtins", "globals", "exec"}, "Open namespace"
            )
        if isinstance(node, ast.alias):
            require(
                node.name.split(".")[0] not in {"builtins", "__builtins__"}
                and node.asname != "__builtins__",
                "Open namespace",
            )


def unary(call):
    require(isinstance(call.func, ast.Name) and call.func.id in NAMES, "Unknown conversion")
    if call.keywords or len(call.args) != 1 or isinstance(call.args[0], ast.Starred):
        raise state.Stop("open-conversion", call)
    return call.args[0]


def primitive(atom, node):
    if atom["kind"] != "scalar" or not scalar(ast.Constant(value=atom["value"])):
        raise state.Stop("unknown-scalar", node)
    return atom["value"]


def evidence(call, atom, value):
    require(scalar(ast.Constant(value=value)), "Unbounded result")
    return dict(
        callee="builtins." + call.func.id,
        callable_site=span(call.func),
        argument=span(one(call.args)),
        input=atom,
        input_type=type(atom["value"]).__name__,
        output=dict(kind="scalar", value=value, origin=span(call)),
        output_type=type(value).__name__,
    )


def assumptions(row):
    if "needs" in row and any(
        e["kind"] == "conversion" for side in state.SIDES for e in row[side]["events"]
    ):
        row["needs"].append(["builtins", STANDARD])
    return row


def _locations(tree, owner, first, second):
    """Only inspect the exact two mappings already authenticated by the previous layer."""
    cls = one(c for c in body(tree) if isinstance(c, ast.ClassDef) and c.name == owner)
    methods = [f for f in body(cls) if isinstance(f, ast.FunctionDef)]
    fn, dest = (
        one(f for f in methods if f.args.kwarg and span(f.args.kwarg) == item["parameter"])
        for item in (first, second)
    )
    ctor = one(f for f in methods if f.name == "__init__")
    entry = one(c for c in ast.walk(ctor) if isinstance(c, ast.Call) and span(c) == first["input"])
    write, end = body(fn)
    forward = end.value
    call = forward.keywords[0].value
    use = one(body(dest)[0].value.args)
    require(
        entry.func.attr == fn.name
        and forward.func.attr == dest.name
        and span(call) == second["initial"][0]["site"]
        and span(one(use.keywords)) == second["expansion"]
        and isinstance(use.func, ast.Attribute)
        and isinstance(use.func.value, ast.Name)
        and not (fn.type_params or dest.type_params or cls.type_params),
        "Detached forwarding route",
    )
    return ctor, entry, fn, call, write, use


def fixed_signature(fn):
    """Strip the proven-empty keyword capture only for binding, never for name lookup."""
    fixed = copy(fn)
    fixed.args = copy(fn.args)
    fixed.args.kwarg = None
    return fixed


def diagnostic(rev, old, project):
    if not old.get("forwarding"):
        return old
    try:
        path, owner = old["owner"].split("::")
        tree = rev.tree(path)
        ctor, entry, fn, call, write, use = _locations(tree, owner, *old["forwarding"])
        parameter = name(unary(call))
        positional, conversion = project(tree, ctor, entry, fn, call, parameter)
        first, second = old["forwarding"]
        converted, choices = second["keys"]
        require(
            converted == body(fn)[-1].value.keywords[0].arg
            and choices == one(write.targets).slice.value
            and first["write"]["literal"] == [n.value for n in write.value.elts],
            "Detached keyword values",
        )
        projection = dict(
            status="conditional",
            needs=[
                [
                    "dispatch",
                    "The displayed methods receive the calls and reach these expressions.",
                ],
                ["builtins", STANDARD],
            ],
            parameter=span(one(p for p in fn.args.args if p.arg == parameter)),
            conversion=dict(site=span(call), **conversion),
            target=ast.unparse(use.func),
            site=span(use),
            positional=[positional],
            keywords=[
                dict(key=converted, value=conversion["output"]),
                dict(
                    key=choices,
                    value=dict(
                        kind="literal-list",
                        value=first["write"]["literal"],
                        origin=span(write.value),
                    ),
                ),
            ],
        )
    except (state.Stop, *DECLINE):
        projection = dict(status="unresolved")
    return dict(old, projection=projection)

"""Eager SELECT consumers within the audited generator and lexer environment."""

import ast
from dataclasses import dataclass
from typing import TYPE_CHECKING

from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import body
from codeimpact.format_directives import library_fingerprint
from codeimpact.inner_generator import Advancement, Trail, _condition, _select_rule
from codeimpact.lexer_rule import WITH_RULE
from codeimpact.models import SourceLocation
from codeimpact.partial_bindings import dotted

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


@dataclass(frozen=True)
class EagerRead:
    text: str
    call: int
    consumer: int
    word_rule: int
    lookup: int
    attempted_rule: int | None
    decision: tuple[int, int]


def _joined_pair(statements: list[ast.stmt], arg: ast.Call) -> str | None:
    """An exact str separator and a fresh list cannot dispatch to custom code."""
    match arg:
        case ast.Call(
            func=ast.Attribute(value=ast.Constant(value=""), attr="join"),
            args=[ast.List(elts=[ast.Name(id=left), ast.Name(id=right)])],
            keywords=[],
        ) if left != right:
            pass
        case _:
            return None
    # The only two statements before the parse must initialize these locals.
    # In particular, no assignment or other call can intervene.
    match statements[:2]:
        case [
            ast.Assign(targets=[ast.Name(id=a)], value=ast.Constant(value=str() as first)),
            ast.Assign(targets=[ast.Name(id=b)], value=ast.Constant(value=str() as second)),
        ] if (a, b) == (left, right) and len(first) + len(second) <= 128:
            return first + second
    return None


def _literal(fn: ast.FunctionDef, call: ast.Call) -> str | None:
    """Only the first unconditional consumer after any checked literal assignments."""
    if not ordinary_args(fn, 0) or fn.decorator_list or call.keywords or len(call.args) != 1:
        return None
    arg = call.args[0]
    statements = body(fn)
    if isinstance(arg, ast.Name):
        match statements:
            case [
                ast.Assign(targets=[ast.Name(id=name)], value=ast.Constant() as value),
                *rest,
            ] if name == arg.id:
                arg = value
                statements = rest
            case _:
                return None
    if isinstance(arg, ast.Call):
        text = _joined_pair(statements, arg)
        statements = statements[2:]
    elif isinstance(arg, ast.Constant) and isinstance(arg.value, str):
        text = arg.value
    else:
        return None
    if (
        text is None
        or not statements
        or not isinstance(statements[0], ast.Assign)
        or statements[0].value is not call
    ):
        return None
    # The first six characters form one ordinary word. A single space and
    # a non-dot, non-whitespace boundary rule out the earlier name lookaheads.
    if (
        8 <= len(text) <= 128
        and text[:7] in {"SELECT ", "select "}
        and (text[7] in "*'\"" or (text[7].isascii() and text[7].isalpha()))
    ):
        return text
    return None


def eager_paths(
    index: "Index", streams: dict[Trail, Advancement], attempts: dict[str, str]
) -> dict[tuple[str, ...], EagerRead]:
    """Reuse only the audited declarations. Establish input and consumption per test."""
    # inner_paths requires the exact run body, so its outer proof necessarily
    # used the audited package, tests and imports (never the single-yield case).
    routes = {(entry, run, process) for _, entry, run, process in streams}
    if len(routes) != 1 or not index.partials:
        return {}
    entry, run, process = routes.pop()
    public = index.nodes[entry].path
    package = public.rsplit("/", 1)[0]
    parse, split = f"{public}::parse", f"{public}::split"
    parser, splitter = index.syntax[parse], index.syntax[split]
    if not isinstance(parser, ast.FunctionDef) or not isinstance(splitter, ast.FunctionDef):
        return {}
    # These two definitions are unmasked in the closed import audit. tuple
    # is builtin, both defaults are None for encoding, and strip defaults to
    # False. No filter runs before the loop in run advances process.
    match body(parser), body(splitter):
        case (
            [
                ast.Return(
                    value=ast.Call(
                        func=ast.Name(id="tuple"), args=[ast.Call() as stream], keywords=[]
                    ) as consume
                )
            ],
            [
                ast.Assign(targets=[ast.Name(id=stack)], value=ast.Call() as construct),
                ast.Return(
                    value=ast.ListComp(
                        generators=[
                            ast.comprehension(iter=ast.Call() as iterate, ifs=[], is_async=0)
                        ]
                    )
                ),
            ],
        ):
            pass
        case _:
            return {}
    binding = index.call_bindings.get(stream)
    scope = index.partials.scopes[public]
    if (
        not binding
        or binding.target != entry
        or binding.source != parse
        or scope.wildcard
        or scope.counts["tuple"]
        or "tuple" in scope.blocked
        or dotted(construct.func) != "engine.FilterStack"
        or dotted(iterate.func) != f"{stack}.run"
    ):
        return {}
    rules_path = f"{package}/keywords.py"
    table = index.partials.binding(rules_path, "SQL_REGEX")
    decision = _condition(index.syntax[process])
    if not decision or not isinstance(table, ast.Assign) or not isinstance(table.value, ast.List):
        return {}
    rule = (
        table.value.elts[39]
        if library_fingerprint(index.partials.trees[rules_path]) == WITH_RULE
        else None
    )
    result: dict[tuple[str, ...], EagerRead] = {}
    for call, bound in index.call_bindings.items():
        sid = bound.source
        if bound.target not in {parse, split} or index.nodes[sid].kind != "test":
            continue
        fn = index.syntax[sid]
        if not isinstance(fn, ast.FunctionDef) or not (text := _literal(fn, call)):
            continue
        # is_keyword uppercases just the word. Both tables yield Keyword.DML.
        # Level remains zero, punctuation is false and the new disjunct runs.
        word = _select_rule(
            index.partials, f"{package}/lexer.py::tokenize", package, text[:6].upper()
        )
        if not word:
            continue
        trail: tuple[str, ...]
        if bound.target == parse:
            trail = (sid, parse, entry, run, process)
            advance = consume
        else:
            trail = (sid, split, run, process)
            advance = iterate
            index.add_edge(
                split,
                run,
                "call",
                f"{public}:{iterate.lineno} list comprehension advances FilterStack.run",
                SourceLocation(
                    path=public, line=iterate.lineno, end_line=iterate.end_lineno or iterate.lineno
                ),
            )
        result[trail] = EagerRead(
            text,
            call.lineno,
            advance.lineno,
            *word,
            rule.lineno if rule else None,
            (decision.test.lineno, decision.test.end_lineno or decision.test.lineno),
        )
        if rule:
            path = index.nodes[sid].path
            target = f"{rules_path}::<module>"
            origin = (
                "two joined literals"
                if isinstance(call.args[0], ast.Call)
                else "literal SELECT input"
            )
            index.add_edge(
                sid,
                target,
                "module",
                f"{path}:{call.lineno} calls {bound.target} "
                f"with {origin}. Consumption at {public}:{advance.lineno} advances "
                f"FilterStack.run. At position zero SQL_REGEX[39] ({rules_path}:{rule.lineno}) "
                "rejected SELECT before the word rule.",
                SourceLocation(
                    path=path, line=call.lineno, end_line=call.end_lineno or call.lineno
                ),
            )
            attempts[sid] = target
    return result

"""First-advance evidence for one added ordered lexer rule, without running regexes."""

import ast
import copy
import hashlib
import json
from typing import TYPE_CHECKING, Literal

from codeimpact.format_directives import library_fingerprint
from codeimpact.inner_generator import Advancement, Trail
from codeimpact.models import SourceLocation
from codeimpact.outer_generator import EQUIVALENT_CONTEXT, _stream_context, _test
from codeimpact.partial_bindings import dotted

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

# Audited initialization, lexer singleton and ordered declarations. Only the
# caller literal and independently checked outer stream uses are factored out.
CONTEXT = "0e5a789479e83982fde24c0a0b94df7869ecf3682d2faaf3bce36cbcff12b100"
WITH_RULE = "0bfa4729ab8348b64872323594a15176c1e05cb6d0e36b0ffe510c65eacb9999"


def _audited(index: "Index", caller: str, literal: ast.Constant) -> bool:
    if not index.partials or any(s.parse_status != "parsed" for s in index.sources.values()):
        return False
    parts = []
    for path, tree in index.partials.trees.items():
        if path == caller:
            tree = copy.deepcopy(tree, {id(literal): ast.Constant(value="")})
        elif path.startswith("tests/"):
            tree = _stream_context(tree)
        digest = library_fingerprint(tree)
        parts.append((path, EQUIVALENT_CONTEXT.get(digest, digest)))
    encoded = json.dumps(sorted(parts), separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest() == CONTEXT


def _direct(index: "Index", tokenize: str) -> tuple[str, str, int] | None:
    for call, binding in index.call_bindings.items():
        if binding.target != tokenize or index.nodes[binding.source].kind != "test":
            continue
        fn = index.syntax[binding.source]
        if not isinstance(fn, ast.FunctionDef):
            continue
        match fn.body:
            case [
                ast.Assign(
                    targets=[ast.Name(id=name)], value=ast.Constant(value=str() as text) as literal
                ),
                ast.Assign(
                    targets=[ast.Name(id=stream)],
                    value=ast.Call(args=[ast.Name(id=arg)], keywords=[]) as site,
                ),
                ast.Assert(
                    test=ast.Call(
                        func=ast.Name(id="isinstance"),
                        args=[ast.Name(id=checked), kind],
                        keywords=[],
                    )
                ),
                ast.Assign(
                    value=ast.Call(
                        func=ast.Name(id="list"), args=[ast.Name(id=consumed)], keywords=[]
                    ) as advance
                ),
                *_,
            ] if (
                site is call
                and name == arg
                and stream == checked == consumed
                and dotted(kind) == "types.GeneratorType"
            ):
                # This context admits a single direct caller of this shape.
                # Bound the complete-tree fingerprint to one check per index.
                if _audited(index, index.nodes[binding.source].path, literal):
                    return binding.source, text, advance.lineno
                return None
    return None


def first_scan(text: str) -> Literal["earlier", "rejected", "matched"] | None:
    """Only the audited position-zero prefixes. Absence means no proof."""
    if not 1 <= len(text) <= 128:
        return None
    # Wildcard and CREATE stop at earlier rules. Never infer a later advance.
    if text == "*" or text == "CREATE":
        return "earlier"
    # These words miss the 39 earlier alternatives, including the three
    # context-sensitive name rules (preceding dot, following dot or '(').
    if text[:7] in {"select ", "SELECT "} and len(text) >= 8 and text[7] in "*0123456789ö":
        return "rejected"
    if text == "GO":
        return "rejected"
    # Exactly one space and ASCII digits up to end of input establish the
    # required digit run and word boundary. No captured pattern is compiled.
    if text.startswith("GO ") and text[3:].isascii() and text[3:].isdigit():
        return "matched"
    return None


def rule_dependencies(index: "Index", streams: dict[Trail, Advancement]) -> dict[str, str]:
    """Attach a caller-scoped module-data witness only where this rule exists."""
    if len(index.sources) != 35 or not index.partials:
        return {}
    tables = [
        path
        for path, tree in index.partials.trees.items()
        if path.endswith("/keywords.py") and library_fingerprint(tree) == WITH_RULE
    ]
    if len(tables) != 1:
        return {}
    rules_path = tables[0]
    lexer_path = rules_path.removesuffix("keywords.py") + "lexer.py"
    table = index.partials.binding(rules_path, "SQL_REGEX")
    if not isinstance(table, ast.Assign) or not isinstance(table.value, ast.List):
        return {}
    row = table.value.elts[39]
    match row:
        case ast.Tuple(elts=[ast.Constant(value=r"GO(\s\d+)\b"), action]) if (
            dotted(action) == "tokens.Keyword"
        ):
            pass
        case _:
            return {}
    tokenize = f"{lexer_path}::tokenize"
    inputs = []
    if direct := _direct(index, tokenize):
        inputs.append(direct)
    for (test, _, _, _), witness in streams.items():
        fn = index.syntax[test]
        if isinstance(fn, ast.FunctionDef) and (consumer := _test(fn)) and consumer[1]:
            inputs.append((test, witness.text, consumer[1]))
    if not inputs:
        return {}
    # Both routes pin the default instance, the ordered compile/match pairs
    # and the get_tokens body. Read line numbers from this revision's syntax.
    entry = index.syntax[tokenize]
    method = index.syntax[f"{lexer_path}::Lexer.get_tokens"]
    if not isinstance(entry, ast.FunctionDef) or not isinstance(method, ast.FunctionDef):
        return {}
    returned = entry.body[-1]
    match method.body[-1]:
        case ast.For(
            body=[
                ast.For(body=[ast.Assign(value=ast.Call(func=ast.Name(id="rexmatch")) as scan), *_])
            ]
        ):
            pass
        case _:
            return {}
    target = f"{rules_path}::<module>"
    result = {}
    for test, text, advance in inputs:
        outcome = first_scan(text)
        if outcome in ("matched", "rejected"):
            path = index.nodes[test].path
            index.add_edge(
                test,
                target,
                "module",
                f"{path}:{advance} advances the stream from tokenize → Lexer.get_tokens "
                f"({lexer_path}:{returned.lineno}). At position zero {lexer_path}:{scan.lineno} "
                f"attempted SQL_REGEX[39] ({rules_path}:{row.lineno}). The GO rule {outcome} "
                "the input.",
                SourceLocation(path=path, line=advance, end_line=advance),
            )
            result[test] = target
    return result


def isolated_rule_edit(before: "Index", after: "Index", target: str) -> bool:
    """Exclude unrelated module changes, including edits to the ordered prefix."""
    old, new = before.syntax.get(target), after.syntax.get(target)
    return (
        isinstance(old, ast.Module)
        and isinstance(new, ast.Module)
        and {library_fingerprint(old), library_fingerprint(new)}
        == {WITH_RULE, EQUIVALENT_CONTEXT[WITH_RULE]}
    )

"""Trace an audited lexer stream into a freshly constructed splitter on first advance."""

import ast
import copy
from dataclasses import dataclass
from typing import TYPE_CHECKING

from codeimpact.cached_registration import from_name
from codeimpact.equality import body
from codeimpact.format_directives import library_fingerprint
from codeimpact.models import SourceLocation
from codeimpact.outer_generator import STREAM_BODY
from codeimpact.partial_bindings import PartialBindings, dotted

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

Trail = tuple[str, str, str, str]


@dataclass(frozen=True)
class Advancement:
    text: str
    lex: int
    word_rule: int
    keyword_lookup: int
    create: int
    advance: int
    condition: tuple[int, int]


def _select_input(test: ast.AST) -> str | None:
    if not isinstance(test, ast.FunctionDef):
        return None
    match body(test)[0]:
        case ast.Assign(
            value=ast.Call(
                func=ast.Name(id="StringIO"), args=[ast.Constant(value=str() as text)], keywords=[]
            )
        ):
            # With either reviewed rule table SELECT followed by space and a
            # digit or ö reaches the word rule and KEYWORDS_COMMON. Earlier
            # name lookaheads for '(' and '.' cannot match this boundary.
            if 8 <= len(text) <= 128 and text.startswith("SELECT ") and text[7] in "0123456789ö":
                return text
    return None


def _select_rule(
    partials: PartialBindings, lex_target: str, package: str, text: str
) -> tuple[int, int] | None:
    """Locate the matching word rule and its first dictionary in the audited lexer."""
    if lex_target != f"{package}/lexer.py::tokenize":
        return None
    source = f"{package}/keywords.py"
    rules = partials.binding(source, "SQL_REGEX")
    words = partials.binding(source, "KEYWORDS_COMMON")
    if not (
        isinstance(rules, ast.Assign)
        and isinstance(rules.value, ast.List)
        and isinstance(words, ast.Assign)
        and isinstance(words.value, ast.Dict)
    ):
        return None
    word = text.partition(" ")[0]
    for row in rules.value.elts:
        match row:
            case ast.Tuple(
                elts=[ast.Constant(value=r"\w[$#\w]*"), ast.Name(id="PROCESS_AS_KEYWORD")]
            ):
                for key, action in zip(words.value.keys, words.value.values, strict=True):
                    if (
                        isinstance(key, ast.Constant)
                        and key.value == word
                        and dotted(action) == "tokens.Keyword.DML"
                    ):
                        return row.lineno, key.lineno
    return None


def _condition(process: ast.AST | None) -> ast.If | None:
    if isinstance(process, ast.FunctionDef):
        match body(process):
            case [_, ast.For(body=[*_, ast.If() as decision]), _]:
                return decision
    return None


def decision_changed(before: "Index", after: "Index", target: str) -> bool:
    """Require an added or removed alternative reached by the first token."""
    old = before.syntax.get(target)
    new = copy.deepcopy(after.syntax.get(target))
    left, right = _condition(old), _condition(new)
    if not old or not new or not left or not right:
        return False
    # SELECT is not punctuation. It reaches the second disjunct, but skips
    # the value check inside the first. Mask only the new alternative.
    simple, extended = left.test, right.test
    if isinstance(simple, ast.BoolOp) and isinstance(simple.op, ast.Or):
        simple, extended = extended, simple
    match extended:
        case ast.BoolOp(op=ast.Or(), values=[original, extra]):
            if ast.dump(original) != ast.dump(simple):
                return False
            keyword_guard = ast.parse(
                "ttype is T.Keyword and value.split()[0] == 'GO'", mode="eval"
            )
            if ast.dump(extra) != ast.dump(keyword_guard.body):
                return False
        case _:
            return False
    right.test = left.test
    return ast.dump(old) == ast.dump(new)


def inner_paths(index: "Index", consumers: set[tuple[str, str, str]]) -> dict[Trail, Advancement]:
    """Build on the outer proof's per-test advancement and closed import environment."""
    result: dict[Trail, Advancement] = {}
    if not index.partials:
        return result
    for test, entry, run in sorted(consumers):
        text = _select_input(index.syntax[test])
        method = index.syntax[run]
        if text is None or not isinstance(method, ast.FunctionDef):
            continue
        # The structural outer rule also permits a single literal yield.
        # Only the audited stream body proves a fresh empty preprocessor list,
        # the tokenizer arguments, and an unconditional loop over this result.
        if library_fingerprint(ast.Module(body=method.body, type_ignores=[])) != STREAM_BODY:
            continue
        match body(method):
            case [
                ast.Assign(value=ast.Call() as lex),
                _,
                ast.Assign(
                    targets=[ast.Name(id=stream)],
                    value=ast.Call(
                        func=ast.Attribute(
                            value=ast.Call(func=ast.Name(id=owner), args=[], keywords=[]) as ctor,
                            attr=member,
                        ),
                        args=[ast.Name(id=argument)],
                        keywords=[],
                    ) as site,
                ),
                ast.For(iter=ast.Name(id=advanced)) as loop,
            ] if stream == advanced == argument:
                pass
            case _:
                continue
        class_call, lexer_call = index.call_bindings.get(ctor), index.call_bindings.get(lex)
        if not class_call or not lexer_call or class_call.source != run or lexer_call.source != run:
            continue
        rule = _select_rule(
            index.partials, lexer_call.target, index.nodes[entry].path.rsplit("/", 1)[0], text
        )
        if rule is None:
            continue
        path = index.nodes[run].path
        export = index.partials.binding(path, owner, method)
        cls = index.syntax.get(class_call.target)
        if (
            not isinstance(export, ast.ImportFrom)
            or not export.module
            or not from_name(export, export.module, owner)
            or class_call.target != f"{export.module.replace('.', '/')}.py::{owner}"
            or not isinstance(cls, ast.ClassDef)
        ):
            continue
        target = f"{class_call.target}.{member}"
        process = index.syntax.get(target)
        decision = _condition(process)
        if not decision or process not in cls.body:
            continue
        # Both audited splitter classes use ordinary lookup and reset level to
        # zero. The first Keyword.DML token cannot trigger the early yield.
        # _change_splitlevel returns 0; Token construction and append precede
        # the condition. No grouping or later lexer match is needed to reach it.
        result[test, entry, run, target] = Advancement(
            text,
            lex.lineno,
            *rule,
            site.lineno,
            loop.lineno,
            (decision.test.lineno, decision.test.end_lineno or decision.test.lineno),
        )
        index.add_edge(
            run,
            target,
            "call",
            f"{path}:{site.lineno} obtains {owner}.{member} generator; "
            f"for loop at line {loop.lineno} advances it",
            SourceLocation(path=path, line=site.lineno, end_line=site.end_lineno or site.lineno),
        )
    return result

"""Conditional single-node plugin proofs. No loading, setup or target invocation occurs."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import safeproof_flow
from scripts.argument_syntax import DECLINE, one
from scripts.atlas_core import Context, check_sites, span
from scripts.atlas_plugin_context import deliver
from scripts.atlas_plugin_proxy import direct, encoder
from scripts.atlas_plugin_scope import DRIVER, Program, authenticate
from scripts.lifecycle_fixtures import arguments
from scripts.lifecycle_flow import Trace, operation
from scripts.scope_companion import Blocked, check
from scripts.semantic_core import SIDES

REJECT = (*DECLINE, OSError, OverflowError)
REASON = "Conditional plugin scenario reaches the edited expression."
PHASES = {
    "invoke": "invocation",
    "field": "storage",
    "closure": "factory",
    "method": "receiver",
    "branch": "guard",
    "test": "invocation",
}


def applicable(target, pair):
    """Syntactic prefilter only. Activation is checked independently on each side."""
    p, _, name = target.partition("::")
    if "." in name or not name.isidentifier() or p not in pair.head.files:
        return False
    files = pair.head.files
    return "pytest_plugins" in files.get("conftest.py", "") or "gzip" in files[p]


class Delivery(safeproof_flow.SafeTrace):
    """Use the existing ordered fixture and value model only after literal activation."""

    def __init__(self, program, target, stmt, edit):
        self.program = program
        super().__init__(program.rev, program.sid, target, stmt, edit)

    def request(self, key):
        if key not in self.providers:
            symbol = self.visible[key].symbol
            fn = self.rev.definition(symbol)
            self.program.add(
                "request",
                symbol,
                one(fn.decorator_list),
                "Fixture " + key + " requested by activation or binding.",
            )
        return super().request(key)

    def add(self, kind, symbol, node, detail):
        if kind == "operation":
            for predicate, required in self.guards:
                check(self.guard(predicate) == required, "Skipped operand")
                self.program.add("guard", symbol, predicate, "Operand guard is " + str(required))
            node = self.expression
            detail = "Edited literal evaluated."
        Trace.add(self, kind, symbol, node, detail)
        self.program.add(PHASES.get(kind, kind), symbol, node, detail)

    def value(self, frame, node, *, awaited=False):
        if isinstance(node, ast.IfExp):
            condition = self.truth(frame, node.test)
            self.add("branch", frame.symbol, node.test, "Select conditional arm " + str(condition))
            return self.value(frame, node.body if condition else node.orelse, awaited=awaited)
        return super().value(frame, node, awaited=awaited)


def _generic(program, target, stmt, edit):
    check(
        program.manifest["registration"] == "literal" and not program.options,
        "Missing local registration",
    )
    check(all(p.scope == "function" for p in program.providers.values()), "Competing fixture scope")
    check(
        not any(
            isinstance(node, ast.AsyncFunctionDef)
            for path in program.env
            for node in program.rev.walk(path)
        ),
        "Unverified asynchronous generic delivery",
    )
    proof = Delivery(program, target, stmt, edit).proof()
    check(
        any(r["symbol"].partition("::")[0] == program.plugin for r in proof["schedule"]),
        "No plugin request",
    )
    return "plugin", dict(expression=proof["expression"], schedule=proof["schedule"])


def _compression(p, target, edit):
    check(not any(v.auto for v in p.providers.values()), "Competing autouse fixture")
    if arguments(p.test):
        deliver(p, target)
        kind = "plugin"
    else:
        direct(p, target)
        kind = "factory"
    p.add(
        "argument",
        target,
        one(edit.args),
        "Standard encoder input is a bounded tuple and empty keyword mapping.",
    )
    option = "explicit mtime" if edit.keywords else "default mtime"
    p.add(
        "operation",
        target,
        edit,
        "Compression call with " + option + ". No claim about the response.",
    )
    return kind, dict(expression=span(edit))


def _pair(pair, sid, target, extra, revisions):
    reserved = authenticate()
    if revisions is not None:
        check(
            all(isinstance(revisions[key], dict) for _, key in SIDES), "Incomplete plugin receipts"
        )
    programs = [
        Program(
            getattr(pair, key),
            sid,
            extra[key],
            revisions[key] if revisions is not None else None,
            reserved,
        )
        for _, key in SIDES
    ]
    functions = [p.rev.definition(target) for p in programs]
    stmts = operation(*functions)
    compression = all(isinstance(n, ast.Return) and isinstance(n.value, ast.Call) for n in stmts)
    if compression:
        edits = encoder(programs, functions)
    else:
        edits = safeproof_flow.edited_expressions(*stmts)
    kinds = set()
    proof = {}
    for (side, _), p, stmt, edit in zip(SIDES, programs, stmts, edits, strict=True):
        kind, facts = (
            _compression(p, target, edit) if compression else _generic(p, target, stmt, edit)
        )
        kinds.add(kind)
        proof[side] = dict(target=target, steps=p.steps, runner=p.manifest, **facts)
    return dict(
        action="add",
        kind=one(kinds),
        reason=REASON,
        assumptions=[DRIVER],
        **proof,
    )


def prove(pair, sid, target, *, extra, revisions, enabled=True):
    if not applicable(target, pair):
        return None
    try:
        check(enabled is True, "Plugin driver disabled")
        return _pair(pair, sid, target, extra, revisions)
    except REJECT as exc:
        return dict(
            action="retain",
            kind="plugin",
            reason=(
                str(exc) if isinstance(exc, Blocked) else "Unsupported plugin source or binding"
            )[:180],
        )


def _chain(rev, facts):
    """Check the receiver, statement order and call nesting directly from certificate sites."""

    def location(step, cls):
        return one(
            n
            for n in ast.walk(rev.node(step["symbol"]))
            if isinstance(n, cls) and span(n) == step["site"]
        )

    steps = facts["steps"]
    require(steps[1]["phase"] == "activation", "Missing plugin activation")
    if "schedule" in facts:
        seen = set()
        for item in facts["schedule"]:
            require(
                item["name"] not in seen and set(item["requires"]) <= seen, "Invalid fixture order"
            )
            seen.add(item["name"])
        return
    constructor, write, build, receiver, invoke, inner, end = steps[-7:]
    require(
        [s["phase"] for s in steps[-7:]]
        == [
            "constructor",
            "storage",
            "invocation",
            "receiver",
            "invocation",
            "argument",
            "operation",
        ],
        "Disconnected receiver proof",
    )
    owner = constructor["symbol"].rpartition(".")[0]
    init = location(constructor, ast.FunctionDef)
    store = location(write, ast.Assign)
    call = location(build, ast.Call)
    read = location(receiver, ast.Attribute)
    helper = owner + "." + call.func.attr
    require(
        init.name == "__init__"
        and write["symbol"] == build["symbol"] == constructor["symbol"]
        and store.lineno < call.lineno
        and call.func.value.id == one(store.targets).value.id
        and one(store.targets).attr == read.attr
        and receiver["symbol"] == invoke["symbol"] == helper
        and read.value.id == rev.node(helper).args.args[0].arg
        and location(invoke, ast.Call).func is read,
        "Receiver or invocation identity",
    )
    terminal = location(end, ast.Call)
    require(
        inner["symbol"] == end["symbol"]
        and terminal.func.attr == "compress"
        and one(terminal.args) is location(inner, ast.Call),
        "Disconnected encoding operation",
    )


def verify(pair, sid, target, row, *, extra, revisions):
    """Cold source reconstruction, independently of ranking and the inference dispatcher."""
    try:
        ctx = Context(pair, extra, revisions)
        check_sites(ctx, sid, row)
        reserved = authenticate()
        programs = []
        for side, key in SIDES:
            revision = None if revisions is None else revisions[key]
            require(revisions is None or isinstance(revision, dict), "Missing receipt")
            programs.append(Program(getattr(pair, key), sid, extra[key], revision, reserved))
            _chain(getattr(ctx, key), row[side])
        functions = [program.rev.definition(target) for program in programs]
        statements = operation(*functions)
        proxy = all(isinstance(n, ast.Return) and isinstance(n.value, ast.Call) for n in statements)
        edits = (
            encoder(programs, functions)
            if proxy
            else safeproof_flow.edited_expressions(*statements)
        )
        require(
            set(row) == {"action", "kind", "assumptions", "reason", "before", "after"}
            and row["action"] == "add"
            and row["assumptions"] == [DRIVER]
            and row["reason"] == REASON,
            "Invalid plugin decision",
        )
        for (side, key), program, stmt, edit in zip(
            SIDES, programs, statements, edits, strict=True
        ):
            facts = row[side]
            require(
                facts["target"] == target and facts["steps"][0]["symbol"] == sid, "Detached path"
            )
            terminal = facts["steps"][-1]
            require(
                terminal["phase"] == "operation"
                and terminal["symbol"] == target
                and terminal["site"] == facts["expression"],
                "Invalid terminal",
            )
            snapshot = getattr(pair, key)
            require(
                canonical_hash(snapshot.files) == facts["runner"]["source"],
                "Wrong source inventory",
            )
            kind, detail = (
                _compression(program, target, edit)
                if proxy
                else _generic(program, target, stmt, edit)
            )
            rebuilt = dict(target=target, steps=program.steps, runner=program.manifest, **detail)
            require(
                kind == row["kind"] and canonical_hash(rebuilt) == canonical_hash(facts),
                "Plugin proof or prerequisite drift",
            )
    except REJECT as exc:
        raise ValueError("Invalid conditional plugin evidence") from exc

"""Rebuild direct builtin resolution, exact typed arguments and their downstream uses."""

import ast
import re

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    call_binding_check,
    fixture_activation_check,
    fixture_identity_check,
    keyword_forwarding_check,
    receiver_state_check,
)
from scripts import call_effects_contract as effects
from scripts import receiver_state_contract as state
from scripts import scalar_conversion_contract as rules
from scripts.argument_syntax import one
from scripts.atlas_core import DECLINE, span
from scripts.external_activation_contract import equal
from scripts.fixture_activation_contract import prepare


def _lookup(tree, fn, target):
    """Check the complete lexical scope, including assignments after the use."""
    rules.closed(tree)
    label = target.id
    for stmt in [*tree.body, *fn.body]:
        match stmt:
            case ast.ClassDef(name=k) | ast.FunctionDef(name=k):
                bound = [k]
            case ast.Import(names=aliases) | ast.ImportFrom(names=aliases):
                bound = [a.asname or a.name.split(".")[0] for a in aliases]
            case ast.Assign(targets=targets):
                bound = [
                    n.id
                    for dst in targets
                    for n in ast.walk(dst)
                    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
                ]
            case _:
                continue
        if label in bound or "*" in bound:
            raise state.Stop("shadowed-builtin", target)
    if any(isinstance(n, ast.arg) and n.arg == label for n in ast.iter_child_nodes(fn.args)):
        raise state.Stop("shadowed-builtin", target)
    return "builtins." + label


def _recompute(key, operand, node):
    # Only exact, bounded primitives reach these operations. Never dispatch by target name.
    raw = rules.primitive(operand, node)
    match key:
        case "builtins.str":
            return str(raw)
        case "builtins.bool":
            return bool(raw)
        case "builtins.int":
            if raw is None or (type(raw) is str and not re.fullmatch(r"[+-]?[0-9]+", raw)):
                raise state.Stop("unproved-conversion", node)
            result = int(raw, 10) if type(raw) is str else int(raw)
            if abs(result) >= 2**64:
                raise state.Stop("conversion-limit", node)
            return result
        case _:
            raise ValueError("Unsupported callable")


def _project(tree, ctor, entry, fn, call, parameter):
    binding, values = call_binding_check.reconstruct(
        rules.fixed_signature(fn), entry, ctor, receiver=True
    )
    require(
        binding["rejection"] is None and values[parameter] is one(entry.keywords).value,
        "Wrong argument origin",
    )
    atom = state.literal(values[parameter])
    key = _lookup(tree, fn, call.func)
    value = _recompute(key, atom, call)
    return state.literal(values[fn.args.args[1].arg]), rules.evidence(call, atom, value)


class Replay(keyword_forwarding_check.Replay):
    def __init__(self, owners, record, module, tree):
        super().__init__(owners, record, module)
        self.tree = tree

    def invoke(self, caller, fn, node, env, stack, *, terminal=False):
        match node.func:
            case ast.Name(id=k) if k in rules.NAMES and fn in self.owners[0][1]:
                key = _lookup(self.tree, fn, node.func)
            case _:
                return super().invoke(caller, fn, node, env, stack, terminal=terminal)
        if len(stack) >= 6:
            raise state.Stop("call-limit", node)
        pos = state.emit(self.row, "builtin", caller, node.func, callee=key, scope=span(fn))
        source = rules.unary(node)
        if isinstance(source, ast.Call):
            operand = self.invoke(caller, fn, source, env, (*stack, None))
        else:
            operand = self.operand(source, env)
        state.emit(
            self.row, "argument", caller, source, lookup=pos, index=0, label=None, value=operand
        )
        result = _recompute(key, operand, node)
        detail = rules.evidence(node, operand, result)
        via = state.emit(self.row, "conversion", caller, node, lookup=pos, **detail)
        return dict(kind="scalar", value=result, origin=span(node), via=via)


def _inspect(rev, path, sid, old, previous, source):
    try:
        if old["status"] == "unbound-parent":
            return rules.diagnostic(rev, old, _project)
        file, cls, _, _, row = fixture_activation_check._receiver(rev, path, sid)
        owners, entry, obj, calls, module, record = effects.scope(
            rev, path, file, cls, row, previous, source, forwarding=True
        )
        Replay(owners, record, module, rev.tree(file)).reconstruct(entry, obj, calls, previous)
        return record
    except state.Stop as exc:
        return dict(**record, status=exc.reason, stop=exc.site)
    except DECLINE:
        return dict(status="unsupported")


def verify(pair, evidence, *, runner, pins, sources, bindings):
    try:
        require(evidence.keys() == {"parent", "tests", "links"}, "Unexpected receipt")
        parent = evidence["parent"]
        prior = keyword_forwarding_check.verify(
            pair, parent, runner=runner, pins=pins, sources=sources, bindings=bindings
        )
        require(prior["status"] == "verified", "Unverified keyword flow")
        lifecycle = parent["parent"]["parent"]["parent"]
        paths = fixture_identity_check.verify(pair, lifecycle["parent"]["paths"])
        revs = prepare(pair, paths, runner["extra"])
        tests = {}
        for sid, old in prior["tests"].items():
            sides = {
                k: _inspect(
                    revs[k],
                    paths["revisions"][k],
                    sid,
                    old[k],
                    lifecycle["tests"][sid].get(k, {}),
                    sources[k],
                )
                for k in reversed(state.SIDES)
            }
            tests[sid] = rules.assumptions(receiver_state_check._pair(sides))
        require(equal(tests, evidence["tests"]), "Altered argument values")
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        require(links == evidence["links"], "Detached conversion evidence")
        return dict(status="verified", runner_sha256=prior["runner_sha256"], tests=tests)
    except DECLINE:
        return dict(status="unverified")

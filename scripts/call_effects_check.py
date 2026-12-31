"""Verify nested calls against the two sources and the caller's trusted bindings."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    call_binding_check,
    fixture_activation_check,
    fixture_identity_check,
    receiver_state_check,
)
from scripts import call_effects_contract as contract
from scripts import receiver_state_contract as state
from scripts.atlas_core import DECLINE, span
from scripts.external_activation_contract import equal
from scripts.fixture_activation_contract import prepare
from scripts.fixture_identity_syntax import identifier


def _schedule(expr):
    pending = [("visit", expr)]
    while pending:
        action, node = pending.pop()
        if action != "visit":
            yield action, node
        elif isinstance(node, ast.Call):
            pending.append(("invoke", node))
            for kw in reversed(node.keywords):
                if kw.arg is None:
                    pending.append(("expand-keywords", kw))
                pending.append(("visit", kw.value))
            pending.extend(("visit", x) for x in reversed(node.args))
            pending.append(("lookup", node.func))
        else:
            require(not isinstance(node, ast.Starred), "Open expansion")
            yield "read", node


class Replay(receiver_state_check.Rebuild):
    def __init__(self, owners, record, module):
        super().__init__(owners, record)
        self.module = module

    def resolve(self, fn, target, env):
        mod = self.module
        if mod and fn in mod.functions:
            raise state.Stop("open-effect", target)
        match target:
            case ast.Attribute(value=obj, attr=attr):
                identifier(attr)
            case _:
                raise state.Stop("unknown-callable", target)
        if isinstance(obj, ast.Name) and obj.id not in env:
            require(mod and obj.id == mod.alias and fn in self.owners[0][1], "Unbound global")
            for member in mod.functions:
                if member.name == attr:
                    return mod.path + "::" + member.name, member, None
            raise state.Stop("unknown-external", target)
        receiver = self.operand(obj, env)
        if receiver["kind"] != "instance":
            raise state.Stop("different-receiver", target)
        if self.last(attr) is not None:
            raise state.Stop("shadowed-method", target)
        for owner, methods in self.owners:
            for method in methods:
                if method.name == attr:
                    return owner + "." + attr, method, receiver
        raise state.Stop("unknown-method", target)

    def arguments(self, caller, fn, node, env, lookup, target, receiver, stack):
        projected = contract.inert(node, receiver is not None)
        tokens = iter([*projected.args, *(k.value for k in projected.keywords)])
        supplied = {}
        if receiver is not None:
            supplied[next(tokens)] = receiver
        for index, arg in enumerate([*node.args, *node.keywords]):
            expr, label = (arg.value, arg.arg) if isinstance(arg, ast.keyword) else (arg, None)
            token = next(tokens)
            require(span(token) == span(expr), "Argument location")
            if isinstance(expr, ast.Call):
                # The outer callee has been selected but has not yet entered its body.
                atom = self.invoke(caller, fn, expr, env, (*stack, None))
            else:
                atom = self.operand(expr, env)
            supplied[token] = atom
            state.emit(
                self.row,
                "argument",
                caller,
                expr,
                lookup=lookup,
                index=index,
                label=label,
                value=atom,
            )
        require(next(tokens, None) is None, "Extra argument")
        binding, inputs = call_binding_check.reconstruct(target, projected, fn)
        if binding["rejection"] is not None:
            state.emit(self.row, "reject", caller, node, lookup=lookup, binding=binding)
            raise state.Stop("rejected-arguments", node)
        values = {
            k: supplied[expr] if expr in supplied else state.literal(expr)
            for k, expr in inputs.items()
        }
        return binding, values

    def invoke(self, caller, fn, node, env, stack, *, terminal=False):
        key, target, receiver = self.resolve(fn, node.func, env)
        if len(stack) >= 6 or key in stack:
            raise state.Stop("call-limit", node)
        lookup = state.emit(
            self.row,
            "lookup",
            caller,
            node.func,
            callee=key,
            definition=span(target),
            receiver=receiver,
        )
        binding, values = self.arguments(caller, fn, node, env, lookup, target, receiver, stack)
        start = state.emit(
            self.row,
            "call",
            caller,
            node,
            lookup=lookup,
            callee=key,
            binding=binding,
            arguments=values,
        )
        if terminal:
            self.activation(key, target, values)
            return None
        result = self.suite(key, target, values, (*stack, key))
        if result is None:
            result = dict(kind="scalar", value=None, origin=span(target))
        if self.module and target in self.module.functions:
            effects = []
            for i in range(len(self.events) - 1, start, -1):
                event = self.events[i]
                require(
                    event["caller"] == key and event["kind"] in ("write", "return"), "Open effect"
                )
                if event["kind"] == "write":
                    effects.append(i)
            state.emit(
                self.row,
                "effect",
                caller,
                node,
                callee=key,
                call=start,
                writes=effects[::-1],
                result=result,
            )
        return dict(result, via=start)


def _inspect(rev, path, sid, old, previous, source):
    try:
        if old["status"] == "unbound-parent":
            return contract.references(rev, old, _schedule)
        file, cls, _, _, row = fixture_activation_check._receiver(rev, path, sid)
        owners, entry, obj, calls, module, record = contract.scope(
            rev, path, file, cls, row, previous, source
        )
        Replay(owners, record, module).reconstruct(entry, obj, calls, previous)
        return record
    except state.Stop as exc:
        return dict(**record, status=exc.reason, stop=exc.site)
    except DECLINE:
        return dict(status="unsupported")


def verify(pair, evidence, *, runner, pins, sources, bindings):
    try:
        require(evidence.keys() == {"parent", "tests", "links"}, "Unexpected receipt")
        parent = evidence["parent"]
        base = receiver_state_check.verify(
            pair, parent, runner=runner, pins=pins, sources=sources, bindings=bindings
        )
        require(base["status"] == "verified", "Unverified parent")
        lifecycle = parent["parent"]
        paths = fixture_identity_check.verify(pair, lifecycle["parent"]["paths"])
        revs = prepare(pair, paths, runner["extra"])
        tests = {}
        for sid, old in base["tests"].items():
            prior = lifecycle["tests"][sid]
            sides = {
                k: _inspect(
                    revs[k], paths["revisions"][k], sid, old[k], prior.get(k, {}), sources[k]
                )
                for k in reversed(state.SIDES)
            }
            tests[sid] = receiver_state_check._pair(sides)
        require(equal(tests, evidence["tests"]), "Altered nested calls")
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        require(links == evidence["links"], "Detached effects")
        return dict(status="verified", runner_sha256=base["runner_sha256"], tests=tests)
    except DECLINE:
        return dict(status="unverified")

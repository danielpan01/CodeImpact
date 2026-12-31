"""Reconstruct expansion snapshots from the preceding capture and ordered writes."""

import ast
from itertools import groupby

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    call_binding_check,
    call_effects_check,
    fixture_activation_check,
    fixture_identity_check,
    receiver_state_check,
)
from scripts import call_effects_contract as effects
from scripts import keyword_forwarding_contract as rules
from scripts import receiver_state_contract as state
from scripts.atlas_core import DECLINE, span
from scripts.external_activation_contract import equal
from scripts.fixture_activation_contract import prepare


def latest(history):
    """First insertion fixes the order. Search backward for the surviving value."""
    labels = list(dict.fromkeys(item["key"] for item in history))
    require(len(labels) <= rules.LIMIT, "Too many entries")
    return [next(item for item in reversed(history) if item["key"] == k) for k in labels]


class Replay(call_effects_check.Replay):
    def contents(self, ref):
        initial = self.events[ref]
        require(initial["kind"] == "capture", "Expected keyword parameter")
        history = [dict(item, source=ref) for item in initial["items"]]
        for i in range(ref + 1, len(self.events)):
            event = self.events[i]
            if event["kind"] == "set-key" and event["capture"] == ref:
                history.append(dict(key=event["key"], value=event["value"], source=i))
        return latest(history)

    def operand(self, node, env):
        match node:
            case ast.Subscript(value=obj, slice=index):
                ref = rules.capture_id(obj, env)
                label = rules.key(index)
                for entry in self.contents(ref):
                    if entry["key"] == label:
                        return dict(entry["value"], mapping=ref, key=label, entry=entry["source"])
                raise state.Stop("missing-key", node)
            case _:
                return rules.checked(super().operand(node, env), node)

    def store(self, key, stmt, env, value):
        match stmt:
            case ast.Assign(targets=[ast.Subscript(value=obj, slice=index)]):
                require(key.startswith(self.owners[0][0] + "."), "Foreign write")
                ref = rules.capture_id(obj, env)
                label = rules.key(index)
                prior = {e["key"]: e["source"] for e in self.contents(ref)}
                require(label in prior or len(prior) < rules.LIMIT, "Mapping capacity")
                state.emit(
                    self.row,
                    "set-key",
                    key,
                    stmt,
                    capture=ref,
                    key=label,
                    previous=prior.get(label),
                    value=value,
                )
            case _:
                super().store(key, stmt, env, value)

    def literal(self, expr, caller, env, evaluate, depth=0):
        if not isinstance(expr, ast.Dict):
            ref = rules.capture_id(expr, env)
            return self.contents(ref), ref
        require(depth < 3 and len(expr.values) <= rules.LIMIT, "Open dictionary")
        history = []
        for i, source in enumerate(expr.values):
            label = expr.keys[i]
            if label is None:
                items, ref = self.literal(source, caller, env, evaluate, depth + 1)
                state.emit(self.row, "unpack", caller, source, capture=ref, items=items)
                history.extend(items)
            else:
                k = rules.key(label)
                value = evaluate(source)
                pos = state.emit(
                    self.row, "item", caller, source, key=k, key_site=span(label), value=value
                )
                history.append(dict(key=k, value=value, source=pos))
            require(
                len({item["key"] for item in history}) <= rules.LIMIT, "Too many dictionary keys"
            )
        return latest(history), None

    def arguments(self, caller, fn, node, env, lookup, target, receiver, stack):
        signature = target.args
        if signature.kwarg is None and not any(k.arg is None for k in node.keywords):
            return super().arguments(caller, fn, node, env, lookup, target, receiver, stack)
        rules.bounds(node)

        def evaluate(expr):
            if isinstance(expr, ast.Call):
                return self.invoke(caller, fn, expr, env, (*stack, None))
            return self.operand(expr, env)

        def argument(index, label, expr):
            atom = evaluate(expr)
            i = state.emit(
                self.row,
                "argument",
                caller,
                expr,
                lookup=lookup,
                index=index,
                label=label,
                value=atom,
            )
            return atom, i

        positionals = [] if receiver is None else [receiver]
        for index, expr in enumerate(node.args):
            positionals.append(argument(index, None, expr)[0])
        history = []

        def add(label, site, atom, pos):
            for old, _, _, original in history:
                if old == label:
                    rules.duplicate(self.row, caller, site, lookup, label, original, pos)
            require(len(node.args) + len(history) < rules.LIMIT, "Expansion budget")
            history.append((label, site, atom, pos))

        indexed = enumerate(node.keywords, start=len(node.args))
        for expansion, group in groupby(indexed, key=lambda pair: pair[1].arg is None):
            if expansion:
                for _, kw in group:
                    items, ref = self.literal(kw.value, caller, env, evaluate)
                    pos = state.emit(
                        self.row, "expand", caller, kw, lookup=lookup, capture=ref, items=items
                    )
                    for entry in items:
                        add(entry["key"], kw, entry["value"], pos)
            else:
                block = [(kw, *argument(i, kw.arg, kw.value)) for i, kw in group]
                for kw, atom, pos in block:
                    add(kw.arg, kw, atom, pos)

        def explicit(label):
            return signature.kwarg is None or any(
                a.arg == label for a in [*signature.args, *signature.kwonlyargs]
            )

        keep = [e for e in history if explicit(e[0])]
        fixed, call = rules.project(node, target, receiver, [(k, site) for k, site, _, _ in keep])
        binding, inputs = call_binding_check.reconstruct(fixed, call, fn)
        binding["keywords"] = [dict(key=k, source=pos) for k, _, _, pos in history]
        if binding["rejection"] is not None:
            state.emit(self.row, "reject", caller, node, lookup=lookup, binding=binding)
            raise state.Stop("rejected-arguments", node)
        tokens = dict(zip(call.args, positionals, strict=True))
        for kw, (label, _, value, _) in zip(call.keywords, keep, strict=True):
            require(kw.arg == label, "Wrong keyword")
            tokens[kw.value] = value
        values = {k: tokens[t] if t in tokens else state.literal(t) for k, t in inputs.items()}
        if signature.kwarg:
            extras = [dict(key=k, value=v, source=i) for k, _, v, i in history if not explicit(k)]
            values[signature.kwarg.arg] = rules.capture(self.row, lookup, signature.kwarg, extras)
        return binding, values


def _inspect(rev, path, sid, old, receiver, previous, source):
    try:
        if old["status"] == "unbound-parent":
            return rules.diagnostic(rev, old, receiver)
        file, cls, _, _, row = fixture_activation_check._receiver(rev, path, sid)
        owners, entry, obj, calls, module, record = effects.scope(
            rev, path, file, cls, row, previous, source, forwarding=True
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
        prior = call_effects_check.verify(
            pair, parent, runner=runner, pins=pins, sources=sources, bindings=bindings
        )
        require(prior["status"] == "verified", "Unverified argument effects")
        receiver = parent["parent"]
        lifecycle = receiver["parent"]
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
                    receiver["tests"][sid][k],
                    lifecycle["tests"][sid].get(k, {}),
                    sources[k],
                )
                for k in reversed(state.SIDES)
            }
            tests[sid] = receiver_state_check._pair(sides)
        require(equal(tests, evidence["tests"]), "Altered keyword flow")
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        require(links == evidence["links"], "Detached keyword evidence")
        return dict(status="verified", runner_sha256=prior["runner_sha256"], tests=tests)
    except DECLINE:
        return dict(status="unverified")

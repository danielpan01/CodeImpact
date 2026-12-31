"""Follow fresh keyword dictionaries, their ordered writes and subsequent call expansions."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    call_binding,
    call_effects,
    fixture_activation,
    fixture_identity_check,
    receiver_state,
)
from scripts import call_effects_contract as effects
from scripts import keyword_forwarding_contract as rules
from scripts import receiver_state_contract as state
from scripts.argument_syntax import one
from scripts.atlas_core import DECLINE, span
from scripts.fixture_activation_contract import prepare


class Forward(call_effects.Forward):
    def __init__(self, owners, record, module):
        super().__init__(owners, record, module)
        self.maps = {}

    def read(self, expr, env):
        if not isinstance(expr, ast.Subscript):
            return rules.checked(super().read(expr, env), expr)
        ref = rules.capture_id(expr.value, env)
        mapping = self.maps[ref]
        label = rules.key(expr.slice)
        if label not in mapping:
            raise state.Stop("missing-key", expr)
        item = mapping[label]
        return dict(item["value"], mapping=ref, key=label, entry=item["source"])

    def write(self, caller, stmt, env, value):
        dst = one(stmt.targets)
        if not isinstance(dst, ast.Subscript):
            return super().write(caller, stmt, env, value)
        require(caller.startswith(self.row["owners"][0] + "."), "External mapping write")
        ref = rules.capture_id(dst.value, env)
        mapping = self.maps[ref]
        label = rules.key(dst.slice)
        i = state.emit(
            self.row,
            "set-key",
            caller,
            stmt,
            capture=ref,
            key=label,
            previous=mapping.get(label, {}).get("source"),
            value=value,
        )
        mapping[label] = dict(key=label, value=value, source=i)
        require(len(mapping) <= rules.LIMIT, "Mapping limit")

    def arguments(self, caller, fn, call, env, lookup, method, receiver):
        rest = method.args.kwarg
        if not rest and all(k.arg is not None for k in call.keywords):
            return super().arguments(caller, fn, call, env, lookup, method, receiver)
        rules.bounds(call)

        def evaluate(expr):
            if isinstance(expr, ast.Call):
                return self.call(caller, fn, expr, env)
            return self.read(expr, env)

        def snapshot(expr, depth=0):
            if not isinstance(expr, ast.Dict):
                ref = rules.capture_id(expr, env)
                return list(self.maps[ref].values()), ref
            require(depth < 3 and len(expr.keys) <= rules.LIMIT, "Dictionary bound")
            values = {}
            for k, v in zip(expr.keys, expr.values, strict=True):
                if k is None:
                    inner, ref = snapshot(v, depth + 1)
                    state.emit(self.row, "unpack", caller, v, capture=ref, items=inner)
                    for item in inner:
                        values[item["key"]] = item
                else:
                    label = rules.key(k)
                    value = evaluate(v)
                    i = state.emit(
                        self.row, "item", caller, v, key=label, key_site=span(k), value=value
                    )
                    values[label] = dict(key=label, value=value, source=i)
                require(len(values) <= rules.LIMIT, "Dictionary size")
            return list(values.values()), None

        supplied = [receiver] if receiver is not None else []
        for i, arg in enumerate(call.args):
            atom = evaluate(arg)
            state.emit(
                self.row, "argument", caller, arg, lookup=lookup, index=i, label=None, value=atom
            )
            supplied.append(atom)

        merged = {}
        offset = 0
        while offset < len(call.keywords):
            group = []
            kw = call.keywords[offset]
            if kw.arg is None:
                items, ref = snapshot(kw.value)
                idx = state.emit(
                    self.row, "expand", caller, kw, lookup=lookup, capture=ref, items=items
                )
                group = [(item["key"], kw, item["value"], idx) for item in items]
                offset += 1
            else:
                # Contiguous named arguments are evaluated together before the next merge.
                while offset < len(call.keywords) and call.keywords[offset].arg is not None:
                    kw = call.keywords[offset]
                    value = evaluate(kw.value)
                    idx = state.emit(
                        self.row,
                        "argument",
                        caller,
                        kw.value,
                        lookup=lookup,
                        index=len(call.args) + offset,
                        label=kw.arg,
                        value=value,
                    )
                    group.append((kw.arg, kw, value, idx))
                    offset += 1
            for label, site, value, idx in group:
                if label in merged:
                    rules.duplicate(self.row, caller, site, lookup, label, merged[label][2], idx)
                merged[label] = (site, value, idx)
                require(len(merged) + len(call.args) <= rules.LIMIT, "Keyword bound")

        fixed = {p.arg for p in [*method.args.args, *method.args.kwonlyargs]}
        keys = []
        extras = []
        for label, (site, value, idx) in merged.items():
            if rest and label not in fixed:
                extras.append(dict(key=label, value=value, source=idx))
            else:
                keys.append((label, site))
                supplied.append(value)
        target, projected = rules.project(call, method, receiver, keys)
        binding = call_binding.bind(target, projected, fn)
        binding["keywords"] = [dict(key=k, source=v[2]) for k, v in merged.items()]
        if binding["rejection"]:
            state.emit(self.row, "reject", caller, call, lookup=lookup, binding=binding)
            raise state.Stop("rejected-arguments", call)
        defaults = {
            tuple(span(d)): d for d in [*method.args.defaults, *method.args.kw_defaults] if d
        }
        for token in binding["inputs"]:
            if token["kind"] == "default":
                supplied.append(state.literal(defaults[tuple(token["origin"])]))
        bound = {k: supplied[i] for k, i in binding["bindings"].items()}
        if rest:
            mapping = rules.capture(self.row, lookup, rest, extras)
            ref = mapping["capture"]
            self.maps[ref] = {item["key"]: dict(item, source=ref) for item in extras}
            bound[rest.arg] = mapping
        return binding, bound


def _side(rev, path, sid, old, receiver, previous, source):
    try:
        if old["status"] == "unbound-parent":
            return rules.diagnostic(rev, old, receiver)
        file, cls, _, _, row = fixture_activation._dispatch(rev, path, sid)
        owners, entry, obj, calls, module, record = effects.scope(
            rev, path, file, cls, row, previous, source, forwarding=True
        )
        Forward(owners, record, module).trace(entry, obj, calls, previous)
        return record
    except state.Stop as exc:
        return dict(**record, status=exc.reason, stop=exc.site)
    except DECLINE:
        return dict(status="unsupported")


def propose(pair, *, runner, sources):
    try:
        parent = call_effects.propose(pair, runner=runner, sources=sources)
        receiver = parent["parent"]
        lifecycle = receiver["parent"]
        paths = fixture_identity_check.verify(pair, lifecycle["parent"]["paths"])
        revs = prepare(pair, paths, runner["extra"])
        tests = {}
        for sid, old in parent["tests"].items():
            sides = {
                k: _side(
                    rev,
                    paths["revisions"][k],
                    sid,
                    old[k],
                    receiver["tests"][sid][k],
                    lifecycle["tests"][sid].get(k, {}),
                    sources[k],
                )
                for k, rev in revs.items()
            }
            tests[sid] = receiver_state._compare(sides)
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        return dict(parent=parent, tests=tests, links=links)
    except DECLINE:
        return None

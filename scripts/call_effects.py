"""Resolve a callable before evaluating its arguments and applying its effects."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import call_binding, fixture_activation, fixture_identity_check, receiver_state
from scripts import call_effects_contract as contract
from scripts import receiver_state_contract as state
from scripts.atlas_core import DECLINE, span
from scripts.fixture_activation_contract import prepare
from scripts.fixture_identity_syntax import identifier


def _walk(expr):
    if not isinstance(expr, ast.Call):
        yield "read", expr
        return
    yield "lookup", expr.func
    for arg in expr.args:
        require(not isinstance(arg, ast.Starred), "Unknown argument order")
        yield from _walk(arg)
    for kw in expr.keywords:
        yield from _walk(kw.value)
        if kw.arg is None:
            yield "expand-keywords", kw
    yield "invoke", expr


class Forward(receiver_state.Forward):
    def __init__(self, owners, record, module):
        super().__init__(owners, record)
        self.module = module
        self.external = {fn.name: fn for fn in module.functions} if module else {}
        self.local = set(owners[0][1])
        self.depth = 0

    def lookup(self, fn, func, env):
        if fn in self.external.values():
            raise state.Stop("open-effect", func)
        if not isinstance(func, ast.Attribute):
            raise state.Stop("unknown-callable", func)
        key = identifier(func.attr)
        if (
            self.module
            and fn in self.local
            and isinstance(func.value, ast.Name)
            and func.value.id == self.module.alias
            and self.module.alias not in env
        ):
            if key not in self.external:
                raise state.Stop("unknown-external", func)
            return self.module.path + "::" + key, self.external[key], None
        obj = self.read(func.value, env)
        if obj["kind"] != "instance":
            raise state.Stop("different-receiver", func)
        if key in self.fields:
            raise state.Stop("shadowed-method", func)
        if key not in self.methods:
            raise state.Stop("unknown-method", func)
        return *self.methods[key], obj

    def arguments(self, caller, fn, call, env, lookup, method, receiver):
        projected = contract.inert(call, receiver is not None)
        supplied = [receiver] if receiver is not None else []
        values = [(None, arg) for arg in call.args] + [(k.arg, k.value) for k in call.keywords]
        for i, (label, expr) in enumerate(values):
            if isinstance(expr, ast.Call):
                value = self.call(caller, fn, expr, env)
            else:
                value = self.read(expr, env)
            supplied.append(value)
            state.emit(
                self.row, "argument", caller, expr, lookup=lookup, index=i, label=label, value=value
            )
        binding = call_binding.bind(method, projected, fn)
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
        return binding, bound

    def call(self, caller, fn, call, env, *, terminal=False):
        key, method, receiver = self.lookup(fn, call.func, env)
        if key in self.active or self.depth >= 6:
            raise state.Stop("call-limit", call)
        self.depth += 1
        lookup = state.emit(
            self.row,
            "lookup",
            caller,
            call.func,
            callee=key,
            definition=span(method),
            receiver=receiver,
        )
        binding, bound = self.arguments(caller, fn, call, env, lookup, method, receiver)
        position = state.emit(
            self.row,
            "call",
            caller,
            call,
            lookup=lookup,
            callee=key,
            binding=binding,
            arguments=bound,
        )
        if terminal:
            self.finish(key, method, bound)
            return None
        self.active.append(key)
        result = self.run(key, method, bound)
        self.active.pop()
        self.depth -= 1
        if result is None:
            result = dict(kind="scalar", value=None, origin=span(method))
        if receiver is None:
            # A completed leaf can only affect the tracked object through these explicit writes.
            writes = [
                i
                for i in range(position + 1, len(self.row["events"]))
                if self.row["events"][i]["kind"] == "write"
            ]
            state.emit(
                self.row,
                "effect",
                caller,
                call,
                callee=key,
                call=position,
                writes=writes,
                result=result,
            )
        return dict(result, via=position)


def _side(rev, path, sid, old, previous, source):
    try:
        if old["status"] == "unbound-parent":
            return contract.references(rev, old, _walk)
        file, cls, _, _, row = fixture_activation._dispatch(rev, path, sid)
        owners, entry, obj, calls, module, record = contract.scope(
            rev, path, file, cls, row, previous, source
        )
        Forward(owners, record, module).trace(entry, obj, calls, previous)
        return record
    except state.Stop as exc:
        return dict(**record, status=exc.reason, stop=exc.site)
    except DECLINE:
        return dict(status="unsupported")


def propose(pair, *, runner, sources):
    try:
        parent = receiver_state.propose(pair, runner=runner, sources=sources)
        lifecycle = parent["parent"]
        paths = fixture_identity_check.verify(pair, lifecycle["parent"]["paths"])
        revs = prepare(pair, paths, runner["extra"])
        tests = {}
        for sid, old in parent["tests"].items():
            prior = lifecycle["tests"][sid]
            sides = {
                k: _side(rev, paths["revisions"][k], sid, old[k], prior.get(k, {}), sources[k])
                for k, rev in revs.items()
            }
            tests[sid] = receiver_state._compare(sides)
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        return dict(parent=parent, tests=tests, links=links)
    except DECLINE:
        return None

"""Resolve unary built-ins on exact scalar values inside the keyword-flow review."""

import ast

from codeimpact.partial_bindings import audit
from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    call_binding,
    fixture_activation,
    fixture_identity_check,
    keyword_forwarding,
    receiver_state,
)
from scripts import call_effects_contract as effects
from scripts import receiver_state_contract as state
from scripts import scalar_conversion_contract as rules
from scripts.argument_syntax import one
from scripts.atlas_core import DECLINE, span
from scripts.fixture_activation_contract import prepare


def _resolve(tree, fn, target):
    rules.closed(tree)
    key = target.id
    args = fn.args
    params = [*args.args, *args.kwonlyargs]
    if args.kwarg:
        params.append(args.kwarg)
    if any(p.arg == key for p in params):
        raise state.Stop("shadowed-builtin", target)
    for scope in (audit(fn.body, local=True), audit(tree.body)):
        if scope.wildcard or scope.counts[key]:
            raise state.Stop("shadowed-builtin", target)
    return "builtins." + key


def _convert(call, atom):
    value = rules.primitive(atom, call)
    key = call.func.id
    if key == "str":
        if type(value) is bool:
            return "True" if value else "False"
        if value is None:
            return "None"
        return value if type(value) is str else f"{value:d}"
    if key == "bool":
        return len(value) > 0 if type(value) is str else value is not None and value != 0
    require(key == "int", "Unknown conversion")
    if type(value) is int:
        return value
    if type(value) is bool:
        return 1 if value else 0
    if type(value) is str:
        digits = value[1:] if value.startswith(("+", "-")) else value
        if digits and all("0" <= digit <= "9" for digit in digits):
            number = 0
            for digit in digits:
                number = number * 10 + ord(digit) - ord("0")
                if number.bit_length() > 64:
                    raise state.Stop("conversion-limit", call)
            return -number if value.startswith("-") else number
    raise state.Stop("unproved-conversion", call)


def _project(tree, ctor, entry, fn, call, parameter):
    _resolve(tree, fn, call.func)
    binding = call_binding.bind(rules.fixed_signature(fn), entry, ctor, receiver=True)
    require(binding["rejection"] is None, "Rejected entry")
    source = binding["inputs"][binding["bindings"][parameter]]
    kw = one(entry.keywords)
    require(source["kind"] == "keyword" and source["origin"] == span(kw.value), "Implicit input")
    atom = state.literal(kw.value)
    return state.literal(one(entry.args)), rules.evidence(call, atom, _convert(call, atom))


class Forward(keyword_forwarding.Forward):
    def __init__(self, owners, record, module, tree):
        super().__init__(owners, record, module)
        self.tree = tree

    def call(self, caller, fn, call, env, *, terminal=False):
        target = call.func
        if fn not in self.local or not isinstance(target, ast.Name) or target.id not in rules.NAMES:
            return super().call(caller, fn, call, env, terminal=terminal)
        key = _resolve(self.tree, fn, target)
        if self.depth >= 6:
            raise state.Stop("call-limit", call)
        lookup = state.emit(self.row, "builtin", caller, target, callee=key, scope=span(fn))
        expr = rules.unary(call)
        self.depth += 1
        atom = (
            self.call(caller, fn, expr, env) if isinstance(expr, ast.Call) else self.read(expr, env)
        )
        self.depth -= 1
        state.emit(
            self.row, "argument", caller, expr, lookup=lookup, index=0, label=None, value=atom
        )
        info = rules.evidence(call, atom, _convert(call, atom))
        i = state.emit(self.row, "conversion", caller, call, lookup=lookup, **info)
        return dict(info["output"], via=i)


def _side(rev, path, sid, old, previous, source):
    try:
        if old["status"] == "unbound-parent":
            return rules.diagnostic(rev, old, _project)
        file, cls, _, _, row = fixture_activation._dispatch(rev, path, sid)
        owners, entry, obj, calls, module, record = effects.scope(
            rev, path, file, cls, row, previous, source, forwarding=True
        )
        Forward(owners, record, module, rev.tree(file)).trace(entry, obj, calls, previous)
        return record
    except state.Stop as exc:
        return dict(**record, status=exc.reason, stop=exc.site)
    except DECLINE:
        return dict(status="unsupported")


def propose(pair, *, runner, sources):
    try:
        parent = keyword_forwarding.propose(pair, runner=runner, sources=sources)
        lifecycle = parent["parent"]["parent"]["parent"]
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
                    lifecycle["tests"][sid].get(k, {}),
                    sources[k],
                )
                for k, rev in revs.items()
            }
            tests[sid] = rules.assumptions(receiver_state._compare(sides))
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        return dict(parent=parent, tests=tests, links=links)
    except DECLINE:
        return None

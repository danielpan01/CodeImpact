"""Follow an external class lookup, initialization and distinct returned objects."""

import ast

from codeimpact.partial_bindings import audit
from codeimpact.real_evaluate import canonical_hash, require
from scripts import external_constructor_contract as rules
from scripts import fixture_activation, fixture_identity_check, receiver_state, scalar_conversion
from scripts import receiver_state_contract as state
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, span
from scripts.fixture_activation_contract import prepare
from scripts.fixture_identity_syntax import identifier


def _publish(rows, export, base):
    symbols = {n.name: n for n in rows}
    if export:
        symbols = {identifier(a.asname or a.name): symbols[a.name] for a in export.names}
    parent = symbols.pop(base)
    member, product = one(symbols.items())
    return parent, product, member


def _local(fn, key):
    scope = audit(fn.body, local=True)
    return (
        scope.wildcard
        or scope.counts[key]
        or any(isinstance(p, ast.arg) and p.arg == key for p in ast.iter_child_nodes(fn.args))
    )


def _import(tree, fn, key):
    scope = audit(tree.body)
    require(
        not _local(fn, key)
        and scope.counts[key] == 1
        and not scope.wildcard
        and key not in scope.blocked,
        "Shadowed name",
    )
    return one(
        (s, a)
        for s in tree.body
        if isinstance(s, ast.ImportFrom)
        for a in s.names
        if (a.asname or a.name) == key
    )


class Forward(scalar_conversion.Forward):
    def __init__(self, owners, record, tree, init):
        super().__init__(owners, record, None, tree)
        self.init = init
        self.objects = {}

    def read(self, expr, env):
        if isinstance(expr, ast.Attribute):
            obj = super().read(expr.value, env)
            if obj["kind"] == "external-object":
                fields = self.objects[obj["allocation"]]
                label = identifier(expr.attr)
                if label not in fields:
                    raise state.Stop("missing-object-field", expr)
                index, value = fields[label]
                return dict(value, object=obj, field=label, object_write=index)
        return super().read(expr, env)

    def call(self, caller, fn, call, env, *, terminal=False):
        info = self.row["external"]
        func = call.func
        target = func if info["direct"] else getattr(func, "value", None)
        if (
            fn not in self.local
            or not isinstance(target, ast.Name)
            or target.id != info["alias"]
            or not (info["direct"] or isinstance(func, ast.Attribute))
        ):
            return super().call(caller, fn, call, env, terminal=terminal)
        if _local(fn, info["alias"]):
            raise state.Stop("shadowed-import", func)
        if not info["direct"] and func.attr != info["member"]:
            raise state.Stop("unknown-external", func)
        if self.depth >= 6:
            raise state.Stop("call-limit", call)
        key = info["class_id"]
        lookup = state.emit(
            self.row,
            "constructor-lookup",
            caller,
            func,
            callee=key,
            public=info["public"],
            definition=info["definition"],
        )
        self.depth += 1
        signature, bound = self.arguments(
            caller, fn, rules.implicit(call), env, lookup, self.init, {}
        )
        receiver = self.init.args.args[0].arg
        allocation = len(self.row["events"])
        obj = rules.result(key, call, allocation)
        bound[receiver] = obj
        callee = key + ".__init__"
        state.emit(
            self.row,
            "initialize",
            caller,
            call,
            lookup=lookup,
            callee=callee,
            definition=span(self.init),
            implicit_receiver=receiver,
            binding=signature,
            arguments=bound,
        )
        fields = self.objects[allocation] = {}
        for stmt in body(self.init):
            if isinstance(stmt, ast.Pass):
                continue
            field = one(stmt.targets).attr
            value = self.read(stmt.value, bound)
            if value["kind"] != "scalar":
                raise state.Stop("open-object-value", stmt.value)
            index = state.emit(
                self.row,
                "object-write",
                callee,
                stmt,
                allocation=allocation,
                field=field,
                value=value,
            )
            fields[field] = (index, value)
        self.depth -= 1
        position = state.emit(
            self.row, "object-return", caller, call, allocation=allocation, result=obj
        )
        return dict(obj, returned=position)


def _side(rev, path, sid, old, previous, source):
    if old["status"] == "unbound-parent":
        return rules.diagnostic(rev, old, previous, _import)
    if old["status"] != "unsupported" or not previous.get("binding"):
        return old
    try:
        file, cls, _, _, row = fixture_activation._dispatch(rev, path, sid)
        owners, entry, obj, calls, init, record = rules.scope(
            rev, path, file, cls, row, previous, source, _publish
        )
        Forward(owners, record, rev.tree(file), init).trace(entry, obj, calls, previous)
        return record if any(e["kind"] == "object-return" for e in record["events"]) else old
    except state.Stop as exc:
        return dict(**record, status=exc.reason, stop=exc.site)
    except DECLINE:
        return old


def propose(pair, *, runner, sources):
    try:
        parent = scalar_conversion.propose(pair, runner=runner, sources=sources)
        lifecycle = parent["parent"]["parent"]["parent"]["parent"]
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

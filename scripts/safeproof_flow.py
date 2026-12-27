"""Successor to the frozen generic lifecycle proof, used offline only.

The frozen trace supplies the bounded call, setup and fixture value model.
A claim ends at entry to a specific edited expression in each revision.
"""

import ast

from codeimpact.partial_bindings import audit
from codeimpact.real_evaluate import canonical_hash, require
from scripts.argument_syntax import DECLINE, body, one
from scripts.lifecycle_evidence import validate_sites
from scripts.lifecycle_fixtures import arguments, requests, visibility
from scripts.lifecycle_flow import Frame, Trace, operation
from scripts.lifecycle_ir import LIMITS, Revision, scalar
from scripts.scope_companion import Blocked, check
from scripts.semantic_core import SIDES, private


def changed_slot(left, right):
    check(len(left) == len(right), "Unmatched expression list")
    return one(
        i for i, (a, b) in enumerate(zip(left, right, strict=True)) if ast.dump(a) != ast.dump(b)
    )


def statement_shell(stmt):
    """Include unchanged lvalues, annotations and exception causes in the match."""
    if isinstance(stmt, ast.Raise):
        return ast.dump(stmt.cause) if stmt.cause else None
    if isinstance(stmt, ast.Assign):
        return tuple(ast.dump(target) for target in stmt.targets)
    if isinstance(stmt, ast.AnnAssign):
        return ast.dump(stmt.target), ast.dump(stmt.annotation), stmt.simple
    return None


def edited_expressions(left, right):
    """Find one paired leaf and the ordered conditions on the path to it.

    Only descend through shapes whose evaluation order is explicit here.
    Reject deferred expressions, multiple changes and unknown predecessors.
    """
    check(type(left) is type(right), "Unmatched statement")
    expressions = []
    for stmt in (left, right):
        value = stmt.exc if isinstance(stmt, ast.Raise) else stmt.value
        check(value is not None, "Missing edited expression")
        expressions.append(value)
    check(
        statement_shell(left) == statement_shell(right),
        "Changed assignment, annotation or exception context",
    )

    guards = [[], []]
    while True:
        a, b = expressions
        check(type(a) is type(b), "Unmatched expression")
        if isinstance(a, ast.Constant):
            for node in expressions:
                scalar(node)
            return tuple(zip(expressions, guards, strict=True))
        if isinstance(a, ast.BoolOp):
            check(type(a.op) is type(b.op), "Edited Boolean operator")
            index = changed_slot(a.values, b.values)
            for i, node in enumerate(expressions):
                expected = isinstance(node.op, ast.And)
                guards[i].extend((test, expected) for test in node.values[:index])
                expressions[i] = node.values[index]
        elif isinstance(a, ast.IfExp):
            arms = [(node.test, node.body, node.orelse) for node in expressions]
            index = changed_slot(*arms)
            for i, arm in enumerate(arms):
                if index:
                    guards[i].append((arm[0], index == 1))
                expressions[i] = arm[index]
        elif isinstance(a, ast.Dict):
            check(
                len(a.keys) == len(b.keys) <= LIMITS["fields"]
                and all(isinstance(k, ast.Constant) for k in (*a.keys, *b.keys))
                and [ast.dump(k) for k in a.keys] == [ast.dump(k) for k in b.keys],
                "Unknown mapping key or order",
            )
            index = changed_slot(a.values, b.values)
            for i, node in enumerate(expressions):
                for prior in node.keys[: index + 1] + node.values[:index]:
                    scalar(prior)
                expressions[i] = node.values[index]
        else:
            raise Blocked("Unknown evaluation order or deferred expression")
        check(len(guards[0]) <= LIMITS["statements"], "Guard budget")


def activation(rev, plan):
    """Function scope only. Static dependencies of autouse fixtures run early."""
    needs = {
        key: set(arguments(rev.definition(provider.symbol))) - {"request"}
        for key, provider in plan.items()
    }
    active = {key for key, provider in plan.items() if provider.auto}
    for key in reversed(plan):  # requests() inserts dependencies first.
        if key in active:
            active.update(needs[key])
    return needs, active


def inert(fn):
    """A total, independent setup can commute with any other enabled setup."""
    rows = body(fn)
    if len(rows) != 1 or isinstance(fn, ast.AsyncFunctionDef):
        return False
    row = rows[0]
    return isinstance(row, ast.Pass) or (
        isinstance(row, ast.Return) and (row.value is None or isinstance(row.value, ast.Constant))
    )


def mangled(cls, name):
    prefix = cls.name.lstrip("_")
    return "_" + prefix + name if prefix and private(name) else name


class SafeTrace(Trace):
    def __init__(self, rev, sid, target, stmt, edit):
        super().__init__(rev, sid, target, stmt)
        self.expression, self.guards = edit
        self.schedule = []
        self.current = None

    def field_key(self, frame, name):
        if not private(name):
            return name
        owner, _, method = frame.symbol.partition("::")[2].partition(".")
        check(
            method and "." not in method and self.rev.names(frame.path).counts[owner] == 1,
            "Unresolved lexical owner for private field",
        )
        cls = self.rev.definition(frame.path + "::" + owner)
        check(
            isinstance(cls, ast.ClassDef)
            and self.rev.definition(frame.symbol) in cls.body
            and frame.receiver
            and frame.receiver.kind == "instance",
            "Unverified private field receiver",
        )
        key = mangled(cls, name)
        check(key != name, "Unsupported underscore-only class")
        owners = [
            self.rev.definition(link)
            for link in self.rev.lineage(frame.receiver.key)
            if "::" in link
        ]
        check(
            [owner for owner in owners if mangled(owner, name) == key] == [cls],
            "Ambiguous private owner after name mangling",
        )
        return key

    def assign(self, frame, target, val):
        if isinstance(target, ast.Attribute):
            key = self.field_key(frame, target.attr)
            if key.startswith("_") and "__" in key.lstrip("_"):
                # v1 checks the literal field against methods. Also guard a
                # descriptor written privately but reached via its mangled key.
                check(frame.receiver and frame.receiver.kind == "instance", "Unknown owner")
                for owner in self.rev.lineage(frame.receiver.key):
                    if "::" in owner:
                        cls = self.rev.definition(owner)
                        check(
                            not any(mangled(cls, n) == key for n in audit(cls.body).counts),
                            "Private field or descriptor conflict",
                        )
            if key != target.attr:
                target = ast.copy_location(
                    ast.Attribute(value=target.value, attr=key, ctx=target.ctx), target
                )
        super().assign(frame, target, val)

    def value(self, frame, node, *, awaited=False):
        if isinstance(node, ast.Name) and "." in frame.symbol.partition("::")[2]:
            check(not private(node.id), "Unsupported private local or global")
        if isinstance(node, ast.Attribute) and private(node.attr):
            key = self.field_key(frame, node.attr)
            receiver = self.value(frame, node.value)
            check(
                receiver == frame.receiver and key in self.objects[receiver.data],
                "Private field absent on this lexical owner",
            )
            return self.attribute(receiver, key)
        return super().value(frame, node, awaited=awaited)

    def expand(self, fn, pos, kw, kind, awaited=False):
        if "." in fn.key.partition("::")[2]:
            check(not any(map(private, kw)), "Private keyword binding")
        return super().expand(fn, pos, kw, kind, awaited)

    def pytest(self):
        path, local = self.sid.split("::")
        test = self.rev.definition(self.sid)
        check(self.rev.names(path).counts[local] == 1, "Test rebinding")
        check(
            not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(test)),
            "Generator test",
        )
        plan = requests(self.rev, self.sid)
        check(plan, "No fixture entry")
        self.features.add("fixtures")
        self.visible = visibility(self.rev, path)
        check("request" not in self.visible, "Reserved request fixture")
        self.pending = set()
        needs, active = activation(self.rev, plan)
        while pending := plan.keys() - self.providers.keys():
            group = pending & active or pending
            enabled = sorted(name for name in group if needs[name] <= self.providers.keys())
            # Drain inert dependencies first to expose any hidden competitors
            # they enable. A leaf that can only return a constant may commute
            # with the witness without materializing its unused return value.
            independent = [
                k
                for k in enabled
                if plan[k].symbol != self.target and inert(self.rev.definition(plan[k].symbol))
            ]
            prerequisite = [k for k in independent if any(k in needs[n] for n in group)]
            work = [k for k in enabled if k not in independent]
            check(prerequisite or len(work) <= 1, "Unordered fixtures can prevent execution")
            key = (prerequisite or work or independent)[0]
            self.schedule.append(
                dict(
                    name=key,
                    symbol=plan[key].symbol,
                    requires=sorted(needs[key]),
                    autouse=plan[key].auto,
                    early=key in active,
                    inert=key in independent,
                    commuting=[plan[k].symbol for k in independent if k != key],
                )
            )
            self.request(key)
        self.run(Frame(self.sid, test, {n: self.providers[n] for n in arguments(test)}), "test")

    def block(self, frame, kind):
        prior = self.current
        self.current = frame
        try:
            return super().block(frame, kind)
        finally:
            self.current = prior

    def guard(self, node):
        if isinstance(node, ast.BoolOp):
            for operand in node.values:
                result = self.guard(operand)
                if result == isinstance(node.op, ast.Or):
                    return result
            return result
        if isinstance(node, ast.IfExp):
            return self.guard(node.body if self.guard(node.test) else node.orelse)
        return self.truth(self.current, node)

    def add(self, kind, symbol, node, detail):
        if kind == "operation":
            for predicate, required in self.guards:
                check(self.guard(predicate) == required, "Edited operand skipped by guard")
                super().add("branch", symbol, predicate, "Operand guard is " + str(required))
            node = self.expression
            detail = "Evaluation reaches edited literal"
        super().add(kind, symbol, node, detail)

    def proof(self):
        node = self.expression
        return dict(
            super().proof(),
            expression=[node.lineno, node.col_offset, node.end_lineno, node.end_col_offset],
            schedule=self.schedule,
        )


def prove(pair, sid, target, *, revisions=None):
    stage = "pair"
    try:
        revs = revisions or [Revision(pair.base), Revision(pair.head)]
        check(
            len(revs) == 2
            and revs[0] is not revs[1]
            and revs[0].files == pair.base.files
            and revs[1].files == pair.head.files,
            "Detached revision",
        )
        stmts = operation(*(rev.definition(target) for rev in revs))
        edits = edited_expressions(*stmts)
        facts = {}
        for (stage, _), rev, stmt, edit in zip(SIDES, revs, stmts, edits, strict=True):
            facts[stage] = SafeTrace(rev, sid, target, stmt, edit).proof()
        features = sorted(set().union(*(set(item["features"]) for item in facts.values())))
        kind = next(
            (k for k in ("closures", "setup", "fixtures", "receiver") if k in features),
            "dependencies",
        )
        return dict(
            action="add",
            contract=None,
            kind=kind,
            reason="Verified lifecycle reaches the edited expression.",
            features=features,
            **facts,
        )
    except DECLINE as exc:
        return dict(
            action="retain",
            kind="dependencies",
            contract=None,
            reason=(stage + " — " + (str(exc) or "Unverified prerequisite"))[:180],
        )


def validate(pair, sid, row):
    """Independently reconstruct schedule, operands and dispatch in fresh contexts."""
    require(row["action"] in {"add", "upgrade"}, "No generic positive")
    validate_sites(pair, sid, row)
    expected = prove(pair, sid, row["before"]["target"])
    require(
        canonical_hash(dict(row, action="add")) == canonical_hash(expected),
        "Detached expression or setup certificate",
    )

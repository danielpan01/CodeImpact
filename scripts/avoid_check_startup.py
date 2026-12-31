"""Startup code: what a changed statement may do, and which names it leaves changed."""

import ast

from scripts.avoid_check_diff import DEFINITIONS, IMPORTS, own_name
from scripts.avoid_check_values import Raised, Thing, Touch


def bound(statement):
    """Names that a namespace statement may bind, in every branch."""
    if isinstance(statement, DEFINITIONS):
        return [own_name(statement)]
    found = {}
    for n in ast.walk(statement):
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            found[n.id] = None
        elif isinstance(n, DEFINITIONS):
            found[own_name(n)] = None
        elif isinstance(n, IMPORTS):
            found |= dict.fromkeys(a.asname or a.name.split(".")[0] for a in n.names)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            found[n.name] = None
    return list(found)


class Startup:
    """Statements of modules and class bodies. The machine supplies everything else."""

    def touch(self, mark):
        """A changed operation is reached. A statement that only binds names may do that."""
        if self.loose:
            return
        if self.binding is None:
            raise Touch(mark, "startup" if self.starting else "run")
        self.hits[mark] = None

    def arrive(self, mark, fr):
        # The extra statement of a namespace is judged where it exists, in the other revision.
        if fr.kind == "function" or not self.starting:
            self.touch(mark)

    def restless(self, what):
        """A changed startup statement does more than bind a name."""
        if self.binding is not None and not self.loose:
            raise Touch(self.binding[0], what)

    # Changed names --------------------------------------------------------------------------

    def changed_name(self, node, name):
        """The mark of a module or class name that differs or was made from such a name."""
        return self.side.names.get((node, name)) or self.tainted.get((node, name))

    def changed_names(self, node):
        """All changed names of a module or a class with their marks."""
        for table in (self.side.names, self.tainted):
            for (holder, name), mark in list(table.items()):
                if holder is node:
                    yield name, mark

    def changed_note(self, node):
        """The mark of an annotation that differs or reads a changed name."""
        return self.side.notes.get(node) or self.noted.get(node)

    # Statements -----------------------------------------------------------------------------

    def statement(self, s, fr):
        self.tick(s)
        if fr.kind != "function" and (self.starting or isinstance(s, DEFINITIONS)):
            nodes = self.world.altered(s, fr.module.path)
            marks = [self.side.before.get(n) or self.side.after.get(n) for n in nodes]
            if marks and not self.starting:
                self.touch(marks[0])
            if marks:
                return (yield from self.changed(s, fr, marks))
            if self.starting and self.binding is None:
                return (yield from self.unchanged(s, fr))
        mark = self.side.before.get(s)
        if mark is not None:
            self.touch(mark)
        return (yield from self.actions[type(s)](s, fr))

    def changed(self, s, fr, marks):
        """A startup statement that differs. The record has to list it."""
        self.inert.append((fr.module.path, s, marks))
        if self.binding is not None:
            return (yield from self.actions[type(s)](s, fr))
        signal, hits = yield from self.quietly(s, fr, marks[0])
        others = [mark for mark in hits if mark not in marks]
        if others and isinstance(s, DEFINITIONS):
            self.tainted[fr.node, own_name(s)] = others[0]
        return signal

    def quietly(self, s, fr, mark):
        """Run a statement that may do nothing but bind names."""
        kept = self.binding, self.hits
        self.binding, self.hits = (mark, Thing.clock), {}
        try:
            signal = yield from self.actions[type(s)](s, fr)
            return signal, self.hits
        except Raised:
            raise Touch(mark, "a changed statement can fail") from None
        finally:
            self.binding, self.hits = kept

    def unchanged(self, s, fr):
        """A startup statement without a difference. It may still read a changed name."""
        stacks = (self.guards, self.handling, self.watching)
        sizes = [len(stack) for stack in stacks]
        self.notice(s, fr)
        self.startup.append((s, fr, Thing.clock, self.depth))
        try:
            return (yield from self.actions[type(s)](s, fr))
        except Touch as touch:
            if touch.how != "startup":
                raise
            mark = touch.mark
        finally:
            self.startup.pop()
        for stack, size in zip(stacks, sizes, strict=True):
            del stack[size:]
        signal, _ = yield from self.quietly(s, fr, mark)
        for name in bound(s):
            self.tainted[fr.node, name] = mark
        return signal

    def note(self, node, fr, owner):
        """Evaluate an annotation. A changed name in it only changes the annotations."""
        if self.binding is None:
            try:
                return (yield from self.ev(node, fr))
            except Touch as touch:
                if touch.how != "startup":
                    raise
                mark = touch.mark
        else:
            mark = self.binding[0]
        kept = self.binding, self.hits
        self.binding, self.hits = (mark, Thing.clock), {}
        try:
            value = yield from self.ev(node, fr)
            if self.hits:
                self.noted.setdefault(owner, next(iter(self.hits)))
            return value
        except Raised:
            raise Touch(mark, "an annotation can fail") from None
        finally:
            self.binding, self.hits = kept

    # Order of effects -----------------------------------------------------------------------

    def label_of(self, s, fr):
        return fr.module.path, self.world.symbols.get(s) or self.world.shape(s)

    def notice(self, s, fr):
        """Remember how many effects came before a statement that reads something."""
        if self.effects and self.world.reads(s, fr.module.path):
            self.seen.setdefault(self.label_of(s, fr), []).append(len(self.effects))

    def effect(self):
        """A startup statement changes what others can see, or runs outside code."""
        if self.starting and self.startup:
            label = self.label_of(*self.startup[-1][:2])
            if not self.effects or self.effects[-1] != label:
                self.effects.append(label)

    def signature(self):
        """Effects of the initialization in their order, and what was read between them."""
        return tuple(self.effects), frozenset((k, tuple(v)) for k, v in self.seen.items())

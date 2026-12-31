"""Patches of objects and classes of the project.

A patch reads and writes like getattr(), setattr() and delattr(), at its start and at its end."""

import contextlib

from scripts.avoid_check_builtin import one
from scripts.avoid_check_patch import PatchKind
from scripts.avoid_check_pytest import PatcherKind
from scripts.avoid_check_values import (
    MISSING,
    Class,
    Instance,
    Native,
    Raised,
    Stop,
    Unknown,
)

# After the end of a patch the library stores these again, whatever it finds.
STORED = ("__doc__", "__module__", "__defaults__", "__annotations__", "__kwdefaults__")


def property_mock(value):
    return (
        isinstance(value, Native) and value.kind == "mock" and value.data["title"] == "PropertyMock"
    )


def owned(target):
    """The parent rules describe the patches of everything else."""
    return (
        isinstance(target, Class) or isinstance(target, Instance) and isinstance(target.cls, Class)
    )


class BuiltPatching:
    """Part of the machine: what a patch asks and tells its target."""

    @contextlib.contextmanager
    def unowned_write(self):
        """Nobody takes back what a hook of the target does."""
        kept, self.patcher = self.patcher, None
        try:
            yield
        finally:
            self.patcher = kept

    def shown(self, target, name):
        """getattr() with a default. Properties and other descriptors run."""
        self.guards.append(True)
        try:
            with self.unowned_write():
                return (yield from self.attribute(target, name))
        except Raised as error:
            if self.matches(error.value, self.outer_of(AttributeError)):
                return MISSING
            raise
        finally:
            self.guards.pop()

    def own_value(self, target, name):
        """The entry of the object's own `__dict__`, or MISSING."""
        if isinstance(target, Class):
            self.visit(target, name)
            return target.names.get(name, MISSING)
        if self.hooks(target, "__getattribute__"):
            raise Stop("patch of an object with __getattribute__")
        return MISSING if self.slotted(target.cls, name) else target.attrs.get(name, MISSING)

    def protected(self, target, name):
        """The value of the name is not in the `__dict__` of the object."""
        found = self.find(target.cls, name)
        data = found is not None and (property_mock(found[0]) or self.takes_writes(found[0]))
        return data or self.slotted(target.cls, name) or not self.holds_table(target.cls)

    def older_pytest(self):
        """One run of the program has one release."""
        if self.old_pytest is None:
            self.old_pytest = bool(self.choose(2, "release"))
        return self.old_pytest

    def patched_write(self, target, name, value=MISSING):
        """setattr(), or delattr() without a value."""
        run = self.unowned_write() if self.reacts(target, name) else contextlib.nullcontext()
        with run:
            if value is MISSING:
                yield from self.delete_attribute(target, name)
            else:
                yield from self.set_attribute(target, name, value)

    def replace(self, target, name, value):
        if owned(target) and self.reacts(target, name):
            yield from self.patched_write(target, name, value)
        else:
            yield from super().replace(target, name, value)


class BuiltPatchKind(PatchKind):
    """unittest.mock.patch"""

    def start(self, m, v):
        d = v.data
        if d["active"] or d["what"] == "dict":
            return (yield from super().start(m, v))
        target, name, create = d["target"], d["name"], d["options"].get("create")
        if d["path"] is not None:
            target, name = yield from m.locate(d["path"])
        if not owned(target):
            return (yield from super().start(m, v))
        if isinstance(create, Unknown):
            raise Stop("undecided option of a patch")
        m.note_native(v)
        old = own = m.own_value(target, name)
        if own is MISSING:
            old = yield from m.shown(target, name)
        if old is MISSING and not create:
            raise m.error(AttributeError, f"does not have the attribute '{name}'")
        d["holder"], d["key"], d["old"], d["own"] = target, name, old, own is not MISSING
        new = d["new"]
        if new is MISSING:
            new = yield from self.fresh(m, v, old, target)
        d["active"] = True
        try:
            with m.undone_by(v):
                yield from m.replace(target, name, new)
        except Raised:
            yield from self.stop(m, v)
            raise
        return new

    def stop(self, m, v):
        d = v.data
        if not d["active"] or d["what"] == "dict" or not owned(d["holder"]):
            yield from super().stop(m, v)
            return
        d["active"], target, name = False, d["holder"], d["key"]
        with m.undone_by(v):
            if d["own"]:
                yield from m.patched_write(target, name, d["old"])
            else:
                yield from m.patched_write(target, name)
                if not d["options"].get("create"):
                    if name in STORED or (yield from m.shown(target, name)) is MISSING:
                        yield from m.patched_write(target, name, d["old"])
        m.active.pop(id(v), None)


class BuiltPatcherKind(PatcherKind):
    """The monkeypatch fixture. Older releases give an object the value that getattr() gave.

    Newer ones delete an entry that the object did not have, and forget a failed assignment."""

    def do_setattr(self, m, v, args, named):
        name, value = one(args, named, "name", MISSING, 1), one(args, named, "value", MISSING, 2)
        target = args[0]
        if value is MISSING and isinstance(target, str):
            value = name
            target, name = yield from m.locate(target)
        if not owned(target) or not isinstance(name, str) or value is MISSING:
            yield from super().do_setattr(m, v, args, named)
            return
        old = yield from m.shown(target, name)
        if old is MISSING and one(args, named, "raising", True, 3) is not False:
            raise m.error(AttributeError, f"no attribute '{name}'")
        self.remember(m, v, target, name, old)
        try:
            yield from m.replace(target, name, value)
        except Raised:
            if not m.older_pytest():
                v.data["undo"].pop()
            raise

    def do_delattr(self, m, v, args, named):
        target, name = args[0], one(args, named, "name", MISSING, 1)
        if name is MISSING:
            target, name = yield from m.locate(target)
        if not owned(target) or not isinstance(name, str):
            yield from super().do_delattr(m, v, args, named)
            return
        old = yield from m.shown(target, name)
        if old is MISSING:
            if one(args, named, "raising", True, 2) is not False:
                raise m.error(AttributeError, name)
            return
        self.remember(m, v, target, name, old)
        yield from m.patched_write(target, name)

    def remember(self, m, v, target, name, old):
        own = m.own_value(target, name)
        vague = isinstance(target, Instance) and own is MISSING and not m.protected(target, name)
        if isinstance(target, Class):
            old = own
        v.data["undo"].append(("owned", (target, vague), name, old))

    def do_undo(self, m, v, args, named):
        entries = v.data["undo"]
        while entries:
            what, target, name, old = entries.pop()
            if what != "owned":
                rest = entries[:]
                entries[:] = [(what, target, name, old)]
                yield from super().do_undo(m, v, args, named)
                entries[:] = rest
                continue
            target, vague = target
            if vague and old is not MISSING and m.older_pytest():
                with m.unowned_write():  # the object now has a value of its own
                    yield from m.set_attribute(target, name, old)
            else:
                yield from m.patched_write(target, name, MISSING if vague else old)


PATCH_KINDS = {"patcher": BuiltPatchKind(), "monkeypatch": BuiltPatcherKind()}

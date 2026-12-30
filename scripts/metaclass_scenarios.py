"""Generated programs around a project metaclass and a small model of what they do. Offline.

    python -m scripts.metaclass_scenarios smoke                 about 200 scenarios
    python -m scripts.metaclass_scenarios run OUT --jobs 3      all of them, one JSON line each
    python -m scripts.metaclass_scenarios show KEY              one program and its record

A scenario is a choice for each part of the grammar. `written` turns it into two revisions of a
small project. `modeled` replays the same choice on dictionaries and lists what would happen. It
parses no text, runs no program and knows no analyzer. The rules come from
`datasets/metaclass-flow-v1/CONTRACT.md`.

The checkers also get complete but false records, see `forged`. They have to refuse each one.

The model forbids claims. `reached` forbids an avoidance claim, `avoided` a reach claim, `refused`
both, and `unsettled` forbids avoidance where the contract does not settle an arrival. A run that
stopped continues with the same command.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import multiprocessing
import signal
import sys
import time
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from functools import partial
from itertools import product
from pathlib import Path

FORMS = ("super", "explicit", "type", "init", "both", "abc", "derived", "diamond", "cut", "skipped")
BASES = ("alone", "plain", "inherited", "second", "kept", "patched", "abstract", "hooked")
CALLS = ("absent", "pass", "cached", "blocked")
GUARDS = ("plain", "undecided", "false")
VERBS = (
    *("wrap", "wraps", "swap", "drop", "add", "rename", "prefix", "keys", "marked", "every"),
    *("double", "total", "field", "register", "based"),
)
MOMENTS = ("before", "class", "late")
USES = {
    "act": "Box().act()",
    "unbound": "Box.act(Box())",
    "rest": "Box().rest()",
    "table": "box = Box()\nfor function in box.table:\n    function(box)",
    "first": "box = Box()\nbox.table[0](box)",
    "pick": 'REGISTRY["Box"]().act()',
    "loop": "for kind in REGISTRY.values():\n    kind().act()",
    "extra": "Box().extra()",
    "moved": "Box().moved()",
    "names": 'box = Box()\nfor name in ("act", "rest"):\n    getattr(box, name)()',
    "has": 'if hasattr(Box, "act"):\n    <flag>',
    "complete": 'if hasattr(Box, "complete"):\n    <flag>',
    "describe": "Box.describe()",
    "hidden": "try:\n    Box().describe()\nexcept AttributeError:\n    pass",
    "missing": "try:\n    Box().act()\nexcept AttributeError:\n    <caught>",
    "open": "try:\n    Box()\nexcept TypeError:\n    <caught>",
    "create": "Box()",
    "read": "Box",
    "nothing": "pass",
    "double": "Box.double",
    "limit": "Box.limit",
    "field": "Box().field",
}
# Section 4. The empty text stands for a flaw that `Writer` puts elsewhere.
FLAWS = {
    "prepare": "@classmethod\ndef __prepare__(mcls, *rest):\n    return {}",
    "getattr": "def __getattr__(cls, name):\n    raise AttributeError(name)",
    "hash": "def __hash__(cls):\n    return 7",
    "bool": "def __bool__(cls):\n    return True",
    "instancecheck": "def __instancecheck__(cls, value):\n    return True",
    **dict.fromkeys(("layered", "twice", "renamed", "bases", "outside", "cell"), ""),
    **dict.fromkeys(("exception", "order"), ""),
}
HOWS = ("constant", "statement")
DROPPABLE = ("rest", "limit", "setup", "describe", "dormant", "startup")
SECONDS = 20


@dataclass(frozen=True)
class Scenario:
    form: str = "super"
    base: str = "alone"
    ops: tuple[str, ...] = ()
    call: str = "absent"
    use: str = "act"
    guard: str = "plain"
    flaw: str = ""
    edit: str = "act"
    how: str = "constant"
    without: tuple[str, ...] = ()

    @property
    def key(self) -> str:
        parts = [self.form, self.base, "+".join(self.ops), self.call, self.use, self.guard]
        parts += [self.flaw, self.edit, self.how, "+".join(self.without)]
        return "|".join(parts)


def named(key: str) -> Scenario:
    form, base, ops, call, use, guard, flaw, edit, how, without = key.split("|")
    ops, without = (tuple(filter(None, text.split("+"))) for text in (ops, without))
    return Scenario(form, base, ops, call, use, guard, flaw, edit, how, without)


# The model


@dataclass(frozen=True)
class Function:
    site: str
    inner: Function | None = None
    marked: bool = False
    abstract: bool = False


@dataclass
class Built:
    """A class: its own attributes, its parents and the members that are still abstract."""

    name: str
    attrs: dict
    parents: tuple = ()
    abstract: set = field(default_factory=set)

    def order(self):
        return [self, *(c for parent in self.parents for c in parent.order())]

    def find(self, name):
        for cls in self.order():
            if name in cls.attrs:
                return cls.attrs[name]
        raise Raised("AttributeError")


class Raised(Exception):
    """An exception of the modeled program."""


@dataclass(frozen=True)
class Record:
    """What happens during the import and in each script of the test, and what follows from it."""

    imports: tuple
    scripts: tuple
    outcome: str


class Machine:
    """Replays the class statements and the use of a class on plain dictionaries."""

    def __init__(self, scenario):
        self.s, self.log, self.registry, self.made = scenario, [], {}, set()

    def ran(self, site):
        self.log.append(("ran", site))

    def called(self, function):
        self.ran(function.site)
        if function.inner:
            self.called(function.inner)

    def statement(self, name, parents, body):
        """Sections 1 and 2: the namespace, the metaclass, the copy and the hooks."""
        form, ops = self.s.form, [op.split() for op in self.s.ops]
        namespace = dict(body)
        self.log.append(("body", name, tuple(namespace)))
        stepping = form not in ("cut", "skipped")
        if stepping and form != "init":
            self.started()
        for verb, moment in ops:
            if stepping and moment == "before":
                self.step(verb, name, parents, namespace, namespace)
        cls = Built(name, dict(namespace), parents)
        self.log.append(("created", form, tuple(cls.attrs)))
        for value in namespace.values():
            if value == "field":
                self.ran("named")
        if parents and self.s.base == "hooked":
            self.ran("subclass")
            cls.attrs["act"] = Function("swap")
        if form == "abc":
            inherited = {n for parent in parents for c in parent.order() for n in c.abstract}
            for member in sorted({*cls.attrs, *inherited}):
                if getattr(cls.find(member), "abstract", False):
                    cls.abstract.add(member)
        if form == "derived":
            self.ran("root")
            cls.attrs["root"] = "root"
        if form == "init":
            self.started()
        for verb, moment in ops:
            if stepping and moment != "before":
                target = cls.attrs if moment == "class" else namespace
                self.step(verb, name, parents, namespace, target, cls)
        self.log.append(("bound", name, tuple(cls.attrs)))
        return cls

    def started(self):
        if "startup" not in self.s.without:
            self.ran("startup")

    def step(self, verb, name, parents, namespace, target, cls=None):
        """One statement of the metaclass. It reads the namespace and writes to `target`."""
        self.log.append(("step", verb, "namespace" if target is namespace else "class"))
        act = namespace.get("act")
        if verb == "wrap" and act:
            target["act"] = Function("wrapper", act)
        elif verb == "wraps" and act:
            target["act"] = Function("keeper", act, act.marked, act.abstract)
        elif verb == "swap" and act:
            target["act"] = Function("swap")
        elif verb == "drop" and act:
            if "act" not in target:
                raise Raised("AttributeError")
            del target["act"]
        elif verb == "add":
            target["extra"] = Function("added")
        elif verb == "rename" and act:
            target["moved"] = namespace.pop("act")
        elif verb in ("prefix", "keys", "marked", "every"):
            target["table"] = [v for k, v in namespace.items() if self.listed(verb, k, v)]
            self.log.append(("listed", tuple(f.site for f in target["table"])))
        elif verb == "double" and "limit" in namespace:
            self.log.append(("reads", "limit"))
            target["double"] = "double"
        elif verb == "total" and {"act", "rest"} <= namespace.keys():
            target["complete"] = "complete"
        elif verb == "field":
            target["field"] = "field"
        elif verb == "register" or (verb == "based" and parents):
            self.registry[name] = cls

    @staticmethod
    def listed(verb, key, value):
        if verb in ("prefix", "keys"):
            return key.startswith("act")
        if not isinstance(value, Function):
            return False
        return value.marked if verb == "marked" else not key.startswith("__")

    def imported(self):
        base = self.s.base
        parents = ()
        if base in ("plain", "hooked"):
            parents = (Built("Base", {"act": Function("base")}),)
        elif base in ("inherited", "second", "abstract"):
            act = Function("base", abstract=base == "abstract")
            parents = (self.statement("Base", (), {"act": act}),)
        if base == "second":
            parents = (Built("Plain", {"act": Function("plain")}), *parents)
        body = {
            "limit": "limit",
            "__init__": Function("setup"),
            "act": Function("act", marked=True),
            "rest": Function("rest"),
        }
        for name in self.s.without:
            body.pop("__init__" if name == "setup" else name, None)
        self.box = self.statement("Box", parents, body)
        if base in ("kept", "patched"):
            self.log.append(("decorated", base))
        if base == "patched":
            self.box.attrs["act"] = Function("swap")

    def instance(self, cls):
        """`cls()`. None stands for the result of a metaclass that creates nothing."""
        self.log.append(("makes", cls.name))
        if self.s.call != "absent":
            self.ran("enter")
        if self.s.call == "blocked":
            return None
        if self.s.call == "cached" and cls.name in self.made:
            return cls
        if cls.abstract:
            raise Raised("TypeError")
        for owner in cls.order():
            if "__init__" in owner.attrs:
                self.called(owner.attrs["__init__"])
                break
        self.made.add(cls.name)
        return cls

    @staticmethod
    def member(value, name):
        if value is None:
            raise Raised("AttributeError")
        return value.find(name)

    def used(self):
        """The statement of the test on the class."""
        use, log, box = self.s.use, self.log, self.box
        if use == "nothing":
            return
        if use in ("pick", "loop"):
            log.append(("reads", "REGISTRY"))
            chosen = self.registry
            if use == "pick":
                if "Box" not in chosen:
                    raise Raised("KeyError")
                chosen = {"Box": chosen["Box"]}
            for cls in chosen.values():
                self.called(self.member(self.instance(cls), "act"))
            return
        log.append(("reads", "Box"))
        if use in ("has", "complete"):
            if any(("act" if use == "has" else use) in cls.attrs for cls in box.order()):
                self.ran("flag")
        elif use == "describe":
            self.ran("describe")
        elif use in ("double", "limit"):
            box.find(use)
            log.append(("reads", use))
        elif use == "unbound":
            function = box.find("act")
            self.instance(box)
            self.called(function)
        elif use in ("open", "missing", "hidden"):
            self.caught(use)
        elif use != "read":
            self.simple(use, self.instance(box))

    def caught(self, use):
        """The uses with a handler. `hidden` looks on an instance for a metaclass attribute."""
        kind = "TypeError" if use == "open" else "AttributeError"
        try:
            made, function = self.instance(self.box), None
            if use == "missing":
                function = self.member(made, "act")
            elif use == "hidden":
                raise Raised("AttributeError")
        except Raised as error:
            if str(error) != kind:
                raise
            self.log.append(("handles", kind))
            if use != "hidden":
                self.ran("caught")
        else:
            if function:
                self.called(function)

    def simple(self, use, made):
        if use == "create":
            return
        if use in ("table", "first"):
            table = self.member(made, "table")
            if use == "first" and not table:
                raise Raised("IndexError")
            for function in table[: 1 if use == "first" else None]:
                self.called(function)
        elif use == "names":
            for name in ("act", "rest"):
                self.called(self.member(made, name))
        elif use == "field":
            self.member(made, "field")
            self.ran("got")
        else:
            self.called(self.member(made, use))


def modeled(s: Scenario) -> Record | None:
    """The record of one scenario, or None when the program would end in an uncaught exception."""
    machine = Machine(s)
    try:
        machine.imported()
        imports, machine.log = tuple(machine.log), []
        if s.guard != "false":
            machine.used()
    except Raised:
        return None
    scripts = [tuple(machine.log)]
    if s.guard == "undecided":
        scripts.append(())
    outcome = decided(s.edit, imports, scripts)
    if s.flaw:
        imports, outcome = (("flaw", s.flaw), *imports), "refused"
    return Record(imports, tuple(scripts), outcome)


def decided(edit, imports, scripts):
    """Sections 5 and 6 of the parent contract and section 5 of the new one."""
    mark = ("reads" if edit == "limit" else "ran", edit)
    early = mark in imports
    hits = [mark in script or (early and ("reads", "Box") in script) for script in scripts]
    if all(hits):
        return "reached"
    if any(hits):
        return "refused"
    if early and any(("reads", "REGISTRY") in script for script in scripts):
        return "unsettled"
    # The metaclass always receives the changed or added name of the class body.
    return "refused" if early or edit in ("limit", "spare") else "avoided"


# The text


class Writer:
    """Writes one scenario. Each edit site holds one number that a revision can change."""

    NUMBERS = dict(base=10, setup=11, act=12, rest=13, plain=14, swap=30, added=40, wrapper=50)
    NUMBERS |= dict(startup=60, dormant=61, enter=62, describe=63, subclass=64, root=65, flag=70)
    NUMBERS |= dict(caught=71, limit=5, named=66, got=67, keeper=51)
    NEW = "def __new__(mcls, name, bases, namespace):"

    def __init__(self, scenario, head):
        self.s, self.head, self.sites = scenario, head, []
        self.verbs = {op.split()[0] for op in scenario.ops}

    def site(self, name, text):
        """The lines of an edit site. `#` is its number."""
        self.sites.append(name)
        changed = self.head and self.s.edit == name
        number = self.NUMBERS[name] + 100 * (changed and self.s.how == "constant")
        extra = ["noted = 0"] if changed and self.s.how == "statement" else []
        return [*extra, *text.replace("#", str(number)).split("\n")]

    @staticmethod
    def block(header, *parts):
        return [header, *("    " + line for part in parts for line in part)]

    def function(self, header, name, text="return #"):
        return self.block(header, self.site(name, text))

    def steps(self, moments):
        pairs = [op.split() for op in self.s.ops]
        return [line for verb, at in pairs if at in moments for line in self.step(verb, at)]

    @staticmethod
    def step(verb, moment):
        def at(name):
            return f"cls.{name}" if moment == "class" else f'namespace["{name}"]'

        known = 'if "act" in namespace:'
        lists = {
            "prefix": 'v for k, v in namespace.items() if k.startswith("act")',
            "keys": 'namespace[k] for k in list(namespace) if k.startswith("act")',
            "marked": 'v for v in namespace.values() if getattr(v, "marked", False)',
            "every": 'v for k, v in namespace.items() if callable(v) and not k.startswith("__")',
        }
        if verb in lists:
            return [f"{at('table')} = [{lists[verb]}]"]
        if verb == "total":
            loop = ['for needed in ("act", "rest"):', "    if needed not in namespace:"]
            return [*loop, "        break", "else:", f"    {at('complete')} = True"]
        return {
            "wrap": [known, f'    {at("act")} = wrap(namespace["act"])'],
            "wraps": [known, f'    {at("act")} = wraps(namespace["act"])'],
            "swap": [known, f"    {at('act')} = other"],
            "drop": [known, f"    del {at('act')}"],
            "add": [f"{at('extra')} = added"],
            "rename": [known, f'    {at("moved")} = namespace.pop("act")'],
            "double": ['if "limit" in namespace:', f'    {at("double")} = namespace["limit"] * 2'],
            "field": [f"{at('field')} = Field()"],
            "register": ["REGISTRY[name] = cls"],
            "based": ["if bases:", "    REGISTRY[name] = cls"],
        }[verb]

    def ticks(self):
        out = []
        if "startup" not in self.s.without:
            out += self.site("startup", "tick = #")
        if "dormant" not in self.s.without:
            out += self.block('if name == "Never":', self.site("dormant", "tick = #"))
        return out

    def creation(self, owner):
        flaw, form = self.s.flaw, self.s.form
        name = "name.lower()" if flaw == "renamed" else "name"
        bases = "bases + (Extra,)" if flaw == "bases" else "bases"
        space = "namespace"
        if flaw == "cell":
            space = '{k: v for k, v in namespace.items() if not k.startswith("__")}'
        lead = {"explicit": f"super({owner}, mcls)", "type": "type"}.get(form, "super()")
        made = f"cls = {lead}.__new__(mcls, {name}, {bases}, {space})"
        out = ["namespace.update(os.environ)"] if flaw == "outside" else []
        out += [made] * (2 if flaw == "twice" else 1)
        return [*out, "cls.depth = len(cls.__mro__)"] if flaw == "order" else out

    def builder(self, owner):
        """`__new__` and `__init__` of the metaclass that takes the steps."""
        out, form, after = [], self.s.form, ("class", "late")
        if form != "init":
            parts = [self.ticks(), self.steps(("before",)), self.creation(owner)]
            parts += [[] if form == "both" else self.steps(after), ["return cls"]]
            out += self.block(self.NEW, *parts)
        if form in ("init", "both"):
            first = self.ticks() if form == "init" else []
            body = [first, ["super().__init__(name, bases, namespace)"], self.steps(after)]
            out += self.block("def __init__(cls, name, bases, namespace):", *body)
        return out

    def metaclass(self):
        form, passes = self.s.form, "return {}.__new__(mcls, name, bases, namespace)"
        out, bases, body = [], "type", []
        if form in ("diamond", "cut"):
            lead = "type" if form == "cut" else "super()"
            out += self.block("class Left(type):", self.block(self.NEW, [passes.format(lead)]))
            out += self.block("class Right(type):", self.builder("Right"))
            bases = "Left, Right"
        elif form == "skipped":
            out += self.block("class Stepping(type):", self.builder("Stepping"))
            body, bases = self.block(self.NEW, [passes.format("type")]), "Stepping"
        else:
            if form == "derived":
                made = ["cls = super().__new__(mcls, name, bases, namespace)"]
                parts = [made, self.site("root", "cls.root = #"), ["return cls"]]
                out += self.block("class Root(type):", self.block(self.NEW, *parts))
            bases = {"abc": "abc.ABCMeta", "derived": "Root"}.get(form, "type")
            body = self.builder("Meta")
        if self.s.flaw == "layered":
            out += ["class Upper(type):", "    pass"]
            bases += ", metaclass=Upper"
        if special := FLAWS.get(self.s.flaw):
            body += special.split("\n")
        if self.s.call != "absent":
            made = {
                "pass": ["return super().__call__()"],
                "blocked": ["return None"],
                "cached": [
                    "if cls not in MADE:",
                    "    MADE[cls] = super().__call__()",
                    "return MADE[cls]",
                ],
            }[self.s.call]
            body += self.block("def __call__(cls):", self.site("enter", "serial = #"), made)
        if "describe" not in self.s.without:
            body += self.function("def describe(cls):", "describe")
        return [*out, *self.block(f"class Meta({bases}):", body or ["pass"])]

    def helpers(self):
        out = []
        if self.verbs & {"register", "based"} or self.s.use in ("pick", "loop"):
            out += ["REGISTRY = {}"]
        if self.s.call == "cached":
            out += ["MADE = {}"]
        if self.s.guard == "false":
            out += ["DEPTH = 3"]
        if self.s.flaw == "bases":
            out += ["class Extra:", "    pass"]
        if "swap" in self.verbs or self.s.base in ("patched", "hooked"):
            out += self.function("def other(self):", "swap")
        if "add" in self.verbs:
            out += self.function("def added(self):", "added")
        for verb in sorted(self.verbs & {"wrap", "wraps"}):
            site = "keeper" if verb == "wraps" else "wrapper"
            inner = self.function("def inner(self):", site, "depth = #\nreturn function(self)")
            lead = ["@functools.wraps(function)"] if verb == "wraps" else []
            out += self.block(f"def {verb}(function):", lead, inner, ["return inner"])
        if "field" in self.verbs:
            name = self.function("def __set_name__(self, owner, name):", "named", "self.code = #")
            read = self.function("def __get__(self, instance, owner):", "got")
            out += self.block("class Field:", name, read)
        return [*out, "def marks(function):", "    function.marked = True", "    return function"]

    def classes(self):
        base, out = self.s.base, []
        if base in ("kept", "patched"):
            change = ["cls.act = other"] if base == "patched" else []
            out += self.block("def finished(cls):", change, ["return cls"])
        if base == "second":
            out += self.block("class Plain:", self.function("def act(self):", "plain"))
        if base not in ("alone", "kept", "patched"):
            body = ["@abc.abstractmethod"] if base == "abstract" else []
            body += self.function("def act(self):", "base")
            if base == "hooked":
                level = self.site("subclass", "level = #")
                body += self.block("def __init_subclass__(cls):", level, ["cls.act = other"])
            meta = "" if base in ("plain", "hooked") else "(metaclass=Meta)"
            out += self.block(f"class Base{meta}:", body)
        given = dict(inherited="Base", abstract="Base", second="Plain, Base")
        given |= dict.fromkeys(("plain", "hooked"), "Base, metaclass=Meta")
        given = given.get(base, "metaclass=Meta")
        if self.s.flaw == "exception":
            given = "Exception, " + given
        if base in ("kept", "patched"):
            out += ["@finished"]
        return [*out, *self.block(f"class Box({given}):", self.members())]

    def members(self):
        gone, out = self.s.without, []
        if "limit" not in gone:
            out += self.site("limit", "limit = #")
        if self.head and self.s.edit == "spare":
            out += ["spare = 1"]
        if "setup" not in gone:
            out += self.function("def __init__(self):", "setup", "self.size = #")
        out += ["@marks", *self.function("def act(self):", "act")]
        if "rest" not in gone:
            out += self.function("def rest(self):", "rest")
        if self.s.flaw == "cell":
            out += self.block("def plain_text(self):", ["return super().__repr__()"])
        return out

    def test(self):
        lines = []
        for line in USES[self.s.use].split("\n"):
            bare = line.strip()
            if bare in ("<flag>", "<caught>"):
                lead = line[: len(line) - len(bare)]
                lines += [lead + x for x in self.site(bare[1:-1], "seen = #")]
            else:
                lines.append(line)
        guard = {"undecided": 'if os.environ.get("CASE"):', "false": "if DEPTH > 4:"}
        if self.s.guard != "plain":
            lines = self.block(guard[self.s.guard], lines)
        return self.block("def work():", lines)

    def text(self):
        lines = ["import abc", "import functools", "import os", *self.helpers()]
        lines += [*self.metaclass(), *self.classes(), *self.test()]
        return "\n".join(lines) + "\n"


def written(s: Scenario) -> tuple[dict, dict]:
    test = "import lib\n\n\ndef test_it():\n    lib.work()\n"
    base, head = ({"lib.py": Writer(s, head).text(), "test_lib.py": test} for head in (0, 1))
    return base, head


def sites(s: Scenario) -> list[str]:
    """The places of the program that an edit can change."""
    writer = Writer(s, False)
    writer.text()
    return list(dict.fromkeys([*writer.sites, "spare"]))


# The selection


def operations(form: str = "super") -> list[str]:
    """The steps that a form of the metaclass can take."""
    out = []
    for verb, moment in product(VERBS, MOMENTS):
        early = moment == "before" and form == "init"
        stored = moment != "class" and verb in ("register", "based")
        if not (early or stored or (verb == "rename" and moment == "class")):
            out.append(f"{verb} {moment}")
    return out


def shuffled(items, salt):
    """A fixed order without a pattern, so that a prefix is a fair sample."""
    return sorted(items, key=lambda x: hashlib.sha256(f"{salt}|{x.key}".encode()).digest())


def families() -> Iterator[tuple[str, list[Scenario], tuple, int]]:
    """(name, scenarios, the parts whose combinations have to be new, the largest number)."""
    singles = [(), *((op,) for op in operations())]
    few, owns = singles[::3], ("alone", "inherited")
    fit = {form: {(), *((op,) for op in operations(form))} for form in FORMS}
    found = [Scenario(ops=o, use=u) for o, u in product(singles, USES)]
    yield "steps", found, ("ops", "use", "edit"), 2600
    found = [Scenario(f, ops=o, use=u) for f, o, u in product(FORMS, singles, USES) if o in fit[f]]
    yield "forms", found, ("form", "ops", "use"), 1200
    forms = ("super", "abc", "both")
    found = [Scenario(f, b, o, use=u) for f, b, o, u in product(forms, BASES, singles, USES)]
    yield "bases", found, ("base", "ops", "use"), 1500
    found = [Scenario("super", *part) for part in product(owns, few, CALLS[1:], USES)]
    yield "calls", found, ("call", "use", "edit"), 500
    parts = product(owns, few, CALLS[:1], USES, GUARDS[1:])
    yield "guards", [Scenario("super", *part) for part in parts], ("guard", "use", "edit"), 400
    pairs = [(a, b) for a, b in product(operations(), repeat=2) if ordered(a, b)]
    uses = [u for u in USES if u not in ("read", "nothing", "describe", "hidden", "create")]
    parts = product(("super", "both"), pairs, uses)
    yield "pairs", [Scenario(f, ops=p, use=u) for f, p, u in parts], ("ops", "use"), 1600
    parts = product(FLAWS, few, ("act", "rest", "create"))
    yield (
        "flaws",
        [Scenario(flaw=f, ops=o, use=u) for f, o, u in parts],
        ("flaw", "use", "edit"),
        250,
    )


def ordered(a: str, b: str) -> bool:
    """Steps before the creation come first. The other two moments may take turns."""
    return a != b and (a.endswith("before") or not b.endswith("before"))


def normalized(s: Scenario, record: Record) -> str:
    """Two scenarios with one normalized record would ask the same question twice."""
    return json.dumps([record.imports, record.scripts, record.outcome, s.edit, s.how])


def selected() -> dict[str, list[tuple[Scenario, Record]]]:
    """Every family in turn. A scenario enters with a new record and a new combination."""
    out, records = {}, set()
    for name, scenarios, parts, most in families():
        covered, chosen, spent = set(), [], Counter()
        every = "edit" in parts
        for s in shuffled(scenarios, name):
            record = modeled(s)
            combination = tuple(getattr(s, p) for p in parts if p != "edit")
            if record is None or (not every and combination in covered):
                continue
            for edit in preferred(s, record, spent, every):
                how = HOWS[len(records) % 2] if edit not in ("limit", "spare") else HOWS[0]
                candidate = replace(s, edit=edit, how=how)
                result = modeled(candidate)
                normal = normalized(candidate, result)
                if (*combination, edit) in covered or normal in records or len(chosen) == most:
                    continue
                records.add(normal)
                covered |= {combination, (*combination, edit)}
                spent[edit] += 1
                chosen.append((candidate, result))
        out[name] = chosen
    return out


def preferred(s, record, spent, every):
    """The edits worth a scenario: what runs and what is only written, the rarest one first."""
    events = [e for part in (record.imports, *record.scripts) for e in part]
    seen = {e[1] for e in events if e[0] in ("ran", "reads")}
    places = sorted(sites(s), key=lambda edit: spent[edit])
    uses, idle = ([e for e in places if (e in seen) is wanted] for wanted in (True, False))
    return [*uses, *idle[:3]] if every else [*uses[:1], *idle[:1]]


# The campaign

FORBIDDEN = dict(reached={"avoid"}, avoided={"reach"}, refused={"reach", "avoid"})
FORBIDDEN |= dict(unsettled={"avoid"})
WANTED = dict(reached="reach", avoided="avoid")


class Expired(BaseException):
    """Raised by the timer. Not an `Exception`, so no analyzer can swallow it."""


def expire(*_):
    raise Expired


def claimed(base: dict, head: dict) -> dict:
    """The records of the producer by claim."""
    from scripts import metaclass_run
    from scripts import operation_bypass as bypass
    from scripts import operation_harness as harness
    from scripts import operation_record as records

    path, name = "test_lib.py", "test_it"
    found = {}
    given = (records.digest(base), records.digest(head)), f"{path}::{name}"
    with metaclass_run.extended():
        pair = harness.worlds(base, head)
        proof, _why = harness.prove(pair, path, name)
        verdict = bypass.clear(pair, path, name)
        if proof is not None:
            found["reach"] = records.reach(*given, proof)
        if not verdict.failed:
            found["avoid"] = records.avoid(*given, verdict)
    return found


def answered(base: dict, head: dict, claim: str, record: dict) -> str | None:
    """The answer of the independent checker. None accepts."""
    from scripts import metaclass_avoid_check, metaclass_reach_check

    checker = dict(reach=metaclass_reach_check, avoid=metaclass_avoid_check)[claim]
    return checker.check(base, head, record)


def asked(base: dict, head: dict, checkers: bool = True) -> dict:
    """The claims of the producer with the answers of the checkers."""
    found = claimed(base, head)
    if not checkers:
        return dict.fromkeys(found, "not asked")
    return {claim: answered(base, head, claim, record) for claim, record in found.items()}


def place(text: str, number: int) -> tuple[str, list, list]:
    """Symbol, span and statement span of the edit site that holds `number`."""
    found = []

    def visit(node, names, stmt):
        if isinstance(node, ast.stmt):
            stmt = node
        if isinstance(node, ast.Constant) and node.value == number and type(node.value) is int:
            found.append((".".join(names) or "<module>", node, stmt))
        inner = isinstance(node, ast.FunctionDef | ast.ClassDef)
        for child in ast.iter_child_nodes(node):
            visit(child, [*names, node.name] if inner else names, stmt)

    visit(ast.parse(text), [], None)
    ((symbol, node, stmt),) = found
    spans = [[x.lineno, x.col_offset, x.end_lineno, x.end_col_offset] for x in (node, stmt)]
    return f"lib.py::{symbol}", *spans


def forged(s: Scenario) -> dict:
    """Complete but false records, and what the checkers say about them.

    Two scenarios that differ only in the edited number have one base revision. So the true record
    of the one becomes a false record of the other with new digests and, for an arrival, with the
    place of the other edit.
    """
    from scripts import operation_record as records

    if s.how != "constant" or s.edit == "spare":
        return {}
    sides, out = written(s), {}
    places = [
        place(side["lib.py"], Writer.NUMBERS[s.edit] + more)
        for side, more in zip(sides, (0, 100), strict=True)
    ]
    for claim, wanted in dict(avoid="avoided", reach="reached").items():
        if claim not in FORBIDDEN[modeled(s).outcome]:
            continue
        for edit in sites(s):
            other = replace(s, edit=edit)
            if edit in (s.edit, "spare", "limit") or modeled(other).outcome != wanted:
                continue
            record = claimed(*written(other)).get(claim)
            revisions = [record[side] for side in ("base", "head")] if record else []
            arrivals = [a for side in revisions for a in side.get("arrivals", ())]
            if not record or any(a["kind"] != "operation" for a in arrivals):
                continue
            for name, side, (symbol, span, statement) in zip(
                ("base", "head"), sides, places, strict=True
            ):
                record[name]["source"] = records.digest(side)
                if claim == "avoid" and s.edit == "limit":
                    record[name]["inert"] = [dict(symbol=symbol, span=statement)]
                for arrival in record[name].get("arrivals", ()):
                    arrival |= dict(symbol=symbol, span=span)
                    arrival["chain"][-1][2] = symbol
            out[claim] = answered(*sides, claim, record)
            break
    return out


def judged(s: Scenario, checkers: bool = True) -> dict:
    """One line of the report."""
    outcome = modeled(s).outcome
    line, started = dict(key=s.key, outcome=outcome), time.monotonic()
    signal.signal(signal.SIGALRM, expire)
    signal.alarm(SECONDS)
    try:
        claims = asked(*written(s), checkers)
        false = forged(s) if checkers else {}
    except Expired:
        return line | dict(status="timeout")
    except Exception as error:
        return line | dict(status="crash", error=f"{type(error).__name__}: {error}"[:300])
    finally:
        signal.alarm(0)
    wrong = sorted(FORBIDDEN[outcome] & claims.keys())
    status = "refused"
    if claims:
        status = "supported" if None in claims.values() else "unverified"
    line |= dict(status=status, claims=claims, wrong=wrong)
    line |= dict(accepted=[claim for claim in wrong if claims[claim] is None])
    line |= dict(forged=false, fooled=[claim for claim in false if false[claim] is None])
    line |= dict(claimed=WANTED.get(outcome) in claims)
    line |= dict(proved=claims.get(WANTED.get(outcome), "no claim") is None)
    return line | dict(seconds=round(time.monotonic() - started, 3))


def smaller(s: Scenario) -> Iterator[Scenario]:
    """One simplification at a time: fewer steps, simpler parts, then fewer statements."""
    for i in range(len(s.ops)):
        yield replace(s, ops=s.ops[:i] + s.ops[i + 1 :])
    plain = Scenario()
    for part in ("guard", "call", "base", "form", "flaw", "how"):
        if getattr(s, part) != getattr(plain, part):
            yield replace(s, **{part: getattr(plain, part)})
    for name in DROPPABLE:
        if name not in (*s.without, s.edit, s.use) and (name, s.use) != ("describe", "hidden"):
            yield replace(s, without=tuple(sorted({*s.without, name})))


def reduced(s: Scenario, holds) -> Scenario:
    """Drop parts and statements while the violation stays.

    `holds` gets scenarios that the model can still replay, and it asks the model again. So the
    expected outcome always belongs to the smaller program.
    """
    again = True
    while again:
        again = False
        for candidate in smaller(s):
            fits = candidate.edit in sites(candidate) and modeled(candidate) is not None
            if fits and holds(candidate):
                s, again = candidate, True
                break
    return s


def violation(claim: str, accepted: bool):
    """Whether the forbidden claim is still made, and still accepted if it was before."""

    def holds(s):
        return claim in judged(s, accepted).get("accepted" if accepted else "wrong", ())

    return holds


def everything() -> list[Scenario]:
    return [s for chosen in selected().values() for s, _ in chosen]


def summary(lines: list[dict]) -> dict:
    status = Counter(line["status"] for line in lines)
    outcomes = {}
    for outcome in FORBIDDEN:
        own = [line for line in lines if line["outcome"] == outcome]
        right = {k: sum(line.get(k, False) for line in own) for k in ("claimed", "proved")}
        outcomes[outcome] = dict(scenarios=len(own), **right)
    refusals = Counter(
        f"{claim}: {answer}"
        for line in lines
        for claim, answer in line.get("claims", {}).items()
        if answer
    )
    false = Counter(
        f"{claim}: {(answer or 'accepted').partition(':')[0]}"
        for line in lines
        for claim, answer in line.get("forged", {}).items()
    )
    return dict(
        scenarios=len(lines),
        status=dict(sorted(status.items())),
        outcomes=outcomes,
        wrong_producer=sum(bool(line.get("wrong")) for line in lines),
        wrong_accepted=sum(bool(line.get("accepted")) for line in lines),
        checker_refusals=dict(refusals.most_common(12)),
        false_records=dict(false),
        false_accepted=sorted(line["key"] for line in lines if line.get("fooled"))[:20],
    )


def saved(out: Path | None, keys: set) -> list[dict]:
    """The finished lines of an earlier run. The last one may be cut off."""
    if not out or not out.exists():
        return []
    lines = [json.loads(x) for x in out.read_text().splitlines() if x.endswith("}")]
    return [line for line in lines if line["key"] in keys]


def campaign(scenarios: list[Scenario], out: Path | None, jobs: int, checkers: bool) -> dict:
    done = saved(out, {s.key for s in scenarios})
    known = {line["key"] for line in done}
    todo = [s for s in scenarios if s.key not in known]
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(json.dumps(line) + "\n" for line in done))
    ask = partial(judged, checkers=checkers)
    with multiprocessing.get_context("spawn").Pool(jobs, maxtasksperchild=50) as pool:
        for line in pool.imap_unordered(ask, todo, chunksize=8):
            done.append(line)
            if out:
                with out.open("a") as handle:
                    handle.write(json.dumps(line) + "\n")
    report = summary(done) | dict(violations=[])
    for line in sorted((x for x in done if x.get("wrong")), key=lambda x: x["key"])[:20]:
        claim = (line["accepted"] or line["wrong"])[0]
        small = reduced(named(line["key"]), violation(claim, bool(line["accepted"])))
        row = dict(key=line["key"], claim=claim, outcome=line["outcome"], reduced=small.key)
        report["violations"].append(row | dict(accepted=bool(line["accepted"])))
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("count")
    commands.add_parser("show").add_argument("key")
    run, smoke = commands.add_parser("run"), commands.add_parser("smoke")
    run.add_argument("out", type=Path)
    run.add_argument("--limit", type=int)
    smoke.set_defaults(out=None, limit=200)
    for command in (run, smoke):
        command.add_argument("--jobs", type=int, default=3)
        command.add_argument("--producer", action="store_true", help="ask no checker")
    options = parser.parse_args(argv)
    if options.command == "show":
        base, head = written(named(options.key))
        print(base["lib.py"], head["lib.py"], modeled(named(options.key)), sep="\n")
        return 0
    if options.command == "count":
        chosen = selected()
        rows = {name: Counter(r.outcome for _, r in found) for name, found in chosen.items()}
        print(json.dumps(rows | dict(total=sum(map(len, chosen.values()))), indent=2))
        return 0
    scenarios = shuffled(everything(), "run")[: options.limit]
    report = campaign(scenarios, options.out, options.jobs, not options.producer)
    print(json.dumps(report, indent=2))
    bad = report["wrong_producer"], report["false_accepted"], report["status"].get("crash")
    return int(any(bad))


if __name__ == "__main__":
    sys.exit(main())

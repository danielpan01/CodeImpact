"""Check a proof that a test avoids every changed operation, without trusting the proof."""

import ast
import hashlib
import json

from scripts.avoid_check_diff import align, definitions, parse, span
from scripts.avoid_check_explore import Clock, Vague, explore
from scripts.avoid_check_optional import optional
from scripts.avoid_check_share import conflict
from scripts.avoid_check_values import Stop, Touch
from scripts.avoid_check_world import OUTSIDE, World
from scripts.operation_contract import ASSUMPTIONS, LIMITS, TIERS, VERSION

NAMED = {"asyncio test runner"}  # details that both sides call by the same name
KEYS = {"version", "claim", "test", "tier", "base", "head", "assumptions"}
KEPT = {}
SIDE = {"source", "rows", "scripts", "entered", "loaded", "inert", "exposed"}


class Malformed(Exception):
    pass


def check(base, head, record):
    """None accepts the record. Otherwise the text names the first problem."""
    try:
        validate(base, head, record)
    except Malformed as error:
        return f"malformed: {error}"
    trees = [parse(files) for files in (base, head)]
    if None in trees:
        return "undecided: a revision cannot be parsed"
    try:
        return judge(trees, (base, head), record)
    except RecursionError:
        return "undecided: recursion limit"


def judge(trees, files, record):
    for side, tree in zip(("base", "head"), trees, strict=True):
        known = symbols(tree)
        for key in ("entered", "exposed"):
            for symbol in record[side][key]:
                if symbol not in known:
                    return f"malformed: {side}.{key} names the unknown {symbol}"
        for entry in record[side]["inert"]:
            path, _, name = entry["symbol"].partition("::")
            if path not in tree or name != (body_of(tree[path], entry["span"]) or "<module>"):
                return f"malformed: {side}.inert has the wrong symbol {entry['symbol']}"
        for path in record[side]["loaded"]:
            if path not in tree:
                return f"malformed: {side}.loaded names the unknown {path}"
        if record["test"] not in known:
            return "malformed: the test is not defined in both revisions"
    clock, found = Clock(), []
    for side, world in zip(("base", "head"), worlds(trees, files, record), strict=True):
        answer = derive(world, record["test"], clock)
        if isinstance(answer, str):
            word, _, rest = answer.partition(": ")
            return f"{word}: {side}: {rest}"
        found.append(answer)
    return compare(found, record)


def worlds(trees, files, record):
    """Both revisions with their differences. The latest pair is kept for the next record."""
    key = tuple(record[side]["source"] for side in ("base", "head"))
    if key not in KEPT:
        KEPT.clear()
        KEPT[key] = [World(*parts) for parts in zip(files, trees, align(*trees), strict=True)]
    return KEPT[key]


def derive(world, test, clock):
    """Findings of one revision, or a text that explains why there are none."""
    try:
        found = explore(world, test, clock)
        problem = conflict(world, test, found)
        return f"undecided: {problem}" if problem else found
    except Touch as touch:
        word = "undecided" if touch.mark.moved else "disagrees"
        return f"{word}: {touch.mark.text()} ({touch.how})"
    except Vague as vague:
        return f"undecided: may touch {vague}"
    except Stop as stop:
        return f"undecided: {stop}"


# Comparison with the record -------------------------------------------------------------------


def compare(found, record):
    """The findings must agree with everything that the record states."""
    base, head = found
    if base.loaded.keys() != head.loaded.keys():
        names = sorted(base.loaded.keys() ^ head.loaded.keys())
        return f"disagrees: the revisions initialize different modules: {names[0]}"
    if not same_order(base.orders, head.orders):
        return "undecided: effects of the initialization happen in another order"
    changed = [i for i in base.imported.keys() ^ head.imported.keys() if not harmless(*i)]
    if changed:
        module, name = min(changed, key=str)
        return f"disagrees: the revisions import different outside names: {module} {name or ''}"
    for side, mine in zip(("base", "head"), found, strict=True):
        problem = compare_side(mine, record[side])
        if problem is not None:
            word, _, rest = problem.partition(": ")
            return f"{word}: {side}: {rest}"
    return compare_tier(found, record)


def same_order(base, head):
    """Statements of both revisions start after the same effects."""
    common = {k for _, seen in base for k, _ in seen} & {k for _, seen in head for k, _ in seen}
    found = [
        {(order, frozenset(p for p in seen if p[0] in common)) for order, seen in side}
        for side in (base, head)
    ]
    return found[0] == found[1]


def harmless(module, name):
    """An import that only binds a name of the standard library."""
    if module.split(".")[0] not in OUTSIDE:
        return False
    if name is None:
        return "." not in module or module in ("collections.abc", "os.path")
    return name == "" or name != "*" and not optional(f"{module}.{name}")


def compare_side(mine, listed):
    if mine.rows is not None and mine.rows != listed["rows"]:
        return f"disagrees: the test has {mine.rows} rows"
    entered = set(listed["entered"])
    missing = mine.entered.keys() - entered
    if missing:
        return f"disagrees: the test enters {min(missing)}"
    extra = entered - mine.entered.keys() - mine.possible.keys()
    if extra:
        return f"disagrees: the test does not enter {min(extra)}"
    loaded = set(listed["loaded"])
    if loaded != mine.loaded.keys():
        return f"disagrees: initialized modules differ in {min(loaded ^ mine.loaded.keys())}"
    exposed = set(listed["exposed"])
    missing = mine.exposed.keys() - exposed - mine.handed.keys()
    if missing:
        return f"undecided: outside code receives {min(missing)}"
    extra = exposed - mine.exposed.keys() - mine.lent.keys()
    if extra:
        return f"undecided: outside code does not receive {min(extra)}"
    return compare_inert(mine, listed["inert"])


def compare_inert(mine, listed):
    """The listed statements are the changed startup statements that ran."""
    left = {(e["symbol"].split("::")[0], tuple(e["span"])) for e in listed}
    for path, where in sorted(mine.inert.keys() - left):
        return f"disagrees: changed startup statement at {path} {list(where)} is not listed"
    for path, where in sorted(left - mine.inert.keys()):
        # An import that only moved and a changed statement that did not run are no difference.
        if (path, where) not in mine.spare:
            return f"disagrees: changed startup statement at {path} {list(where)} did not run"
    return None


def inside(a, b):
    return b[:2] <= a[:2] and a[2:] <= b[2:]


def compare_tier(found, record):
    """The record may not claim to lean on less than my own derivation does."""
    kinds = {kind for kind, _ in record["assumptions"]}
    listed = {detail for kind, detail in record["assumptions"] if kind == "dependency"}
    tier = "isolated" if "isolation" in kinds else "dependency" if listed else "closed"
    if record["tier"] != tier:
        return f"malformed: the tier {record['tier']} does not fit the assumptions"
    assumed = {pair for f in found for pair in f.assumed}
    needed = {kind for kind, _ in assumed} & {"plugin", "collection", "decorator"}
    if any(f.operations for f in found):
        needed |= {"external", "isolation"}
    if needed - kinds:
        return f"disagrees: the record leaves out the assumption {min(needed - kinds)}"
    for name in sorted(NAMED):
        if ("plugin", name) in assumed and ["plugin", name] not in record["assumptions"]:
            return f"disagrees: the record leaves out the assumption {name}"
    distributions = {d for f in found for d in f.distributions}
    if distributions - listed:
        return f"disagrees: the test needs the distribution {min(distributions - listed)}"
    if listed - distributions:
        return f"disagrees: the test does not import {min(listed - distributions)}"
    return None


# Validation -----------------------------------------------------------------------------------


def validate(base, head, record):
    """Shape, types, order and digests. Raises Malformed."""
    if not isinstance(record, dict) or set(record) != KEYS:
        raise Malformed("wrong keys of the record")
    if record["version"] != VERSION or record["claim"] != "avoid":
        raise Malformed("wrong version or claim")
    if not isinstance(record["test"], str) or record["test"].count("::") != 1:
        raise Malformed("wrong test")
    if not isinstance(record["tier"], str) or record["tier"] not in TIERS:
        raise Malformed("wrong tier")
    pairs = record["assumptions"]
    if not isinstance(pairs, list):
        raise Malformed("assumptions are not a list")
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2 or not all(text(v) for v in pair):
            raise Malformed("an assumption is not a pair of texts")
        if pair[0] not in ASSUMPTIONS:
            raise Malformed(f"unknown assumption {pair[0]}")
    ordered("assumptions", [tuple(p) for p in pairs])
    for side, files in (("base", base), ("head", head)):
        validate_side(side, files, record[side])


def text(value):
    return isinstance(value, str) and bool(value)


def ordered(name, values):
    if any(a >= b for a, b in zip(values, values[1:], strict=False)):
        raise Malformed(f"{name} is not sorted or repeats an entry")


def validate_side(side, files, part):
    if not isinstance(part, dict) or set(part) != SIDE:
        raise Malformed(f"wrong keys of {side}")
    if part["source"] != digest(files):
        raise Malformed(f"{side}.source is not the digest of the snapshot")
    for key, most in (("rows", LIMITS["rows"]), ("scripts", LIMITS["scripts"])):
        if type(part[key]) is not int or not 1 <= part[key] <= most:
            raise Malformed(f"wrong {side}.{key}")
    if part["scripts"] < part["rows"]:
        raise Malformed(f"{side} has fewer scripts than rows")
    for key in ("entered", "loaded", "exposed"):
        if not isinstance(part[key], list) or not all(text(v) for v in part[key]):
            raise Malformed(f"{side}.{key} is not a list of texts")
        ordered(f"{side}.{key}", part[key])
    if not isinstance(part["inert"], list):
        raise Malformed(f"{side}.inert is not a list")
    seen = []
    for entry in part["inert"]:
        if not isinstance(entry, dict) or set(entry) != {"symbol", "span"}:
            raise Malformed(f"wrong entry of {side}.inert")
        seen.append(validate_place(side, files, entry))
    if len(set(seen)) != len(seen):
        raise Malformed(f"{side}.inert repeats an entry")


def validate_place(side, files, entry):
    """A span inside of a captured file."""
    symbol, place = entry["symbol"], entry["span"]
    if not text(symbol) or "::" not in symbol:
        raise Malformed(f"wrong symbol in {side}.inert")
    path = symbol.partition("::")[0]
    if path not in files:
        raise Malformed(f"{side}.inert names an unknown path")
    if not isinstance(place, list) or len(place) != 4 or any(type(v) is not int for v in place):
        raise Malformed(f"wrong span in {side}.inert")
    lines = files[path].splitlines() or [""]
    for line, column in (place[:2], place[2:]):
        if not 1 <= line <= len(lines) or not 0 <= column <= len(lines[line - 1].encode()):
            raise Malformed(f"a span of {side}.inert is outside of the file")
    if place[:2] > place[2:]:
        raise Malformed(f"a span of {side}.inert ends before it starts")
    return symbol, tuple(place)


def digest(files):
    text = json.dumps(files, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()


def symbols(trees):
    """All symbols of a revision."""
    found = {f"{path}::<module>" for path in trees}
    for path, tree in trees.items():
        found |= {f"{path}::{name}" for _, name in definitions(tree)}
    return found


def body_of(tree, place):
    """Names of the classes whose body holds a span directly, from the outside in."""
    names, node = [], tree
    while node is not None:
        inner = None
        for n in node.body:
            if (
                isinstance(n, ast.ClassDef)
                and inside(tuple(place), span(n))
                and place != [*span(n)]
            ):
                if any(inside(tuple(place), span(s)) for s in n.body):
                    inner = n
        if inner is not None:
            names.append(inner.name)
        node = inner
    return ".".join(names)

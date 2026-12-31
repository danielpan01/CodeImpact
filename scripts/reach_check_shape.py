"""Strict validation of a reach record before anything in it is used."""

import re

from scripts.operation_contract import ASSUMPTIONS, KINDS, LIMITS, VERSION

RECORD = {"version", "claim", "test", "tier", "row", "rows", "base", "head", "assumptions"}
SIDE = {"source", "arrivals", "scripts", "aside"}
ARRIVAL = {"kind", "symbol", "span", "chain"}
RUNNER_SPAN = [0, 0, 0, 0]
LARGEST = 1_000_000
SYMBOL = re.compile(r"[^\0]+\.py::[^\0]+")


def malformed(record):
    """The first defect of the record, or None."""
    if type(record) is not dict:
        return "the record is not an object"
    if set(record) != RECORD:
        return f"the keys are {sorted(map(str, record))}"
    if record["version"] != VERSION or record["claim"] != "reach":
        return "another version or claim"
    if not symbol(record["test"]):
        return "test is not a test id"
    if record["tier"] not in ("confirmed", "conditional"):
        return "an unknown tier"
    if not count(record["row"]) or not count(record["rows"], 1) or record["row"] >= record["rows"]:
        return "row and rows do not fit"
    found = assumptions(record["assumptions"])
    if found is not None:
        return found
    for side in ("base", "head"):
        found = revision(record[side])
        if found is not None:
            return f"{side}: {found}"
    conditional = record["tier"] == "conditional"
    if any((record[side]["aside"] > 0) != conditional for side in ("base", "head")):
        return "the tier does not fit the scripts that were set aside"
    if conditional != any(kind == "baseline" for kind, _ in record["assumptions"]):
        return "the baseline assumption does not fit the scripts that were set aside"
    return None


def text(value):
    return type(value) is str and bool(value) and len(value) < 2_000


def symbol(value):
    return text(value) and SYMBOL.fullmatch(value) is not None


def count(value, low=0):
    return type(value) is int and low <= value <= LARGEST


def spans(value):
    """[line, column, end line, end column] in this order. The runner has no place."""
    if type(value) is not list or len(value) != 4 or not all(count(x) for x in value):
        return False
    return value == RUNNER_SPAN or (value[0] >= 1 and value[:2] <= value[2:])


def assumptions(rows):
    if type(rows) is not list:
        return "assumptions is not a list"
    for row in rows:
        if type(row) is not list or len(row) != 2 or not all(map(text, row)):
            return "an assumption is not a pair of texts"
        if row[0] not in ASSUMPTIONS or row[0] == "isolation":
            return f"the assumption {row[0]} is unknown here"
    if len({tuple(row) for row in rows}) != len(rows):
        return "an assumption is repeated"
    return None


def revision(side):
    if type(side) is not dict or set(side) != SIDE:
        return "the keys are wrong"
    source = side["source"]
    if type(source) is not str or not re.fullmatch(r"[0-9a-f]{64}", source):
        return "source is not a digest"
    if not count(side["scripts"], 1) or not count(side["aside"]):
        return "scripts or aside is not a count"
    if side["scripts"] > LIMITS["paths"]:
        return "more scripts than a producer may follow"
    arrivals = side["arrivals"]
    if type(arrivals) is not list or not arrivals:
        return "there is no arrival"
    if side["aside"] + len(arrivals) > side["scripts"]:
        return "more arrivals than scripts"
    seen = []
    for item in arrivals:
        if type(item) is not dict or set(item) != ARRIVAL:
            return "the keys of an arrival are wrong"
        if not text(item["kind"]) or item["kind"] not in KINDS or not symbol(item["symbol"]):
            return "the kind or symbol of an arrival is wrong"
        if not spans(item["span"]) or item["span"] == RUNNER_SPAN:
            return "the span of an arrival is wrong"
        found = chain(item["chain"])
        if found is not None:
            return found
        if item in seen:
            return "an arrival is repeated"
        seen.append(item)
    return None


def chain(rows):
    """The runner has no span. The caller of a suspended function need not be active any more."""
    if type(rows) is not list:
        return "a chain is not a list"
    for index, row in enumerate(rows):
        if type(row) is not list or len(row) != 3 or not spans(row[1]) or not symbol(row[2]):
            return "a chain entry is wrong"
        if row[0] != "" and not symbol(row[0]):
            return "the caller of a chain entry is wrong"
        if (row[0] == "") != (row[1] == RUNNER_SPAN) or (index == 0 and row[0] != ""):
            return "the chain does not start at the runner"
    return None

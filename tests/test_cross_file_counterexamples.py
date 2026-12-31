"""Programs and forgeries that try to make milestone 100 call a test isolated that is not.

The programs and their answers are in `cross_file_programs.py`. They come from
`datasets/cross-file-state-v1/CONTRACT.md` and from the documented behavior of pytest and Python,
not from a run of the method. Every program is text that never runs. A test counts as isolated only
when the producer writes a record and the checker returns None for it.
"""

import copy
import hashlib
import json
import os
import re
import subprocess
import sys
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT, ROOT / "tests"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from cross_file_programs import PROGRAMS, SHORT, USUAL  # noqa: E402
from test_protection_counterexamples import EDIT, KEPT, SIDES, listing  # noqa: E402

TEST = "tests/test_a.py::test_a"
# Every name that some program changes and the test in question reads. A lying record may use them.
NAMES = """
    BOX Box DEEP FLAG HANDLERS HOLDER ITEMS KINDS KNOWN Kind LATCH MADE MARKS MODE ON ONE ORDER
    RANKS READY SEEN STATE STUCK TABLE TURNS dumps encode get items json len lib look mode on
    plain rows run show size sleep state
""".split()
# No avoidance proof of milestone 98 exists here, so the other files are never asked about.
UNPROVED = [
    "class check writes",
    "context variable",
    "deleted name calls a finalizer",
    "list of subclasses",
    "missing class attribute writes",
    "sticky metaclass",
]
# Harmless programs that a bounded method keeps: whether the producer writes a record, and whether
# the checker takes it.
DECLINED = {
    "monkeypatch context in a fixture": (True, False),
    "monkeypatch deletes a class attribute": (False, False),
    "monkeypatch deletes the last item": (False, False),
    "monkeypatch of the request": (True, False),
    "neighbor writes another name while it is imported": (False, False),
    "patch of a loaded name by a text": (False, False),
    "patch of several names": (False, False),
    "patched value of a shared object": (False, False),
    "two patches in one with": (True, False),
    "write by hand under a patch of the table": (False, False),
    "write by hand under monkeypatch": (True, False),
    "yield fixture restores": (False, False),
}
# Kept programs that only one of the two sides stops. The other side alone would be wrong.
PRODUCER_WRONG = []
CHECKER_WRONG = ["value of a type alias"]

# Notation


@cache
def table():
    """Name to truth, directives and files. The files still hold their edits."""
    rows = {}
    for part in re.split(r"^\+ ", PROGRAMS, flags=re.M)[1:]:
        header, _, text = part.partition("\n")
        name, truth, why = header.rsplit(" | ", 2)
        assert name not in rows and truth in ("isolated", "keep", "reach") and why
        orders = [line[1:].split(" ") for line in text.split("=== ")[0].splitlines() if line]
        files = sections(USUAL)
        for path, body in sections(text).items():
            files[path] = files["lib.py"] + body if path == "lib+" else body
        if "lib+" in files:
            files["lib.py"] = files.pop("lib+")
        asked = [" ".join(rest) for word, *rest in orders if word == "a"]
        assert len(asked) + (SHORT["a"] in files) <= 1, name
        call = (asked or ["lib.run(1)"])[0]
        files.setdefault(SHORT["a"], f"import lib\ndef test_a(): assert {call}\n")
        many = sum(int(rest[0]) for word, *rest in orders if word == "count")
        files |= {f"tests/test_n{i}.py": "def test_n(): assert True\n" for i in range(many)}
        rows[name] = truth, orders, {p: t for p, t in files.items() if t is not None}
    return rows


def sections(text):
    """Files by path. A path with a dash is taken out of the project."""
    tests = "\n".join(f"def test_{i}(): assert True" for i in range(401))
    found = {}
    for part in re.split(r"^=== ", text, flags=re.M)[1:]:
        path, _, body = part.partition("\n")
        path, gone = path.removesuffix(" -"), path.endswith(" -")
        body = body.rstrip("\n").replace("#TESTS", tests)
        found[SHORT.get(path, path)] = None if gone else body + "\n" * bool(body)
    return found


def named(*truths):
    return [name for name, row in table().items() if row[0] in truths]


@cache
def project(name):
    """Both snapshots, their capture with true Git hashes, and the test in question."""
    _, orders, files = table()[name]
    given = dict(capture={})
    for group, side in enumerate(SIDES, 1):
        other = SIDES[side == "base"]
        gone = {rest[1] for word, *rest in orders if word == "only" and rest[0] == other}
        whole = {p: EDIT.sub(rf"\{group}", t) for p, t in files.items() if p not in gone}
        given[side] = {path: text for path, text in whole.items() if path.endswith(".py")}
        texts = {p: t for p, t in whole.items() if p in KEPT or "/" not in p and p[-3:] == ".py"}
        bare = ["bare", side] in orders
        given["capture"][side] = None if bare else dict(texts=texts, tree=listing(whole, {}))
    return given


def claim(base, head, capture, test=TEST):
    """The claim of milestone 98 about one test. Without a confirmed record nothing is asked."""
    from scripts.evaluate_metaclass_flow import ask

    inputs = dict(
        tests=[test],
        direct=[],
        parent=[test],
        evidence={test: "conservative"},
        protected=[test],
        withdrawn=[],
        settings=capture,
    )
    return ask((base, head, inputs, (test,)))[test]


@cache
def proof(name):
    given = project(name)
    found = claim(given["base"], given["head"], given["capture"])
    record = found["record"]
    good = record is not None and record["claim"] == "avoid" and "refused" not in found
    return record if good else None


# The method


def study(base, head, capture, proof):
    from scripts import cross_file_state

    return cross_file_state.Session(base, head, capture).study(proof)


def check(base, head, capture, proof, record):
    from scripts import cross_file_check

    found = cross_file_check.check(base, head, capture, proof, record)
    assert found is None or re.match(r"(refused|undecided): \S", found), found
    return found


def case(name):
    """Everything that a decision reads, as a copy that a test may damage."""
    return copy.deepcopy(project(name) | dict(proof=proof(name)))


@cache
def produced(name):
    given = project(name)
    return study(**given, proof=proof(name))


@cache
def answers(name):
    """The record of the producer, and the word of the checker about it."""
    record = produced(name)["record"]
    return record, "refused: no record" if record is None else check(**case(name), record=record)


# A lying producer. These records have the right form and files and hide what a neighbor does.


def digest(value):
    text = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def initialized(files, start):
    """Captured modules that run at the module level of the start files, directly or not."""
    homes = ("", "src/", "tests/", "other/", "one/", "two/")
    found, todo = set(), list(start)
    while todo:
        path = todo.pop()
        if path in found:
            continue
        found.add(path)
        todo += [p for p in packages(path) if p in files]
        for line in files[path].splitlines():
            words = re.match(r"(?:from ([\w.]+) )?import ([\w.*]+)", line)
            if words:
                first, last = words[1] or words[2], words[1] and f"{words[1]}.{words[2]}"
                for dotted in filter(None, (first, last)):
                    stem = dotted.replace(".", "/")
                    options = [h + stem + end for h in homes for end in (".py", "/__init__.py")]
                    todo += [p for p in options if p in files][:1]
    return sorted(found)


def packages(path):
    """Package files from the folder of a path upwards, as long as every folder has one."""
    return [f"{folder}/__init__.py" for folder in Path(path).parents if folder.name]


def forged(name, word=None):
    """What a producer would write that saw no write, or saw one name come back."""
    given, seen = project(name), proof(name)
    record = dict(version="cross-file-state-v1", test=TEST, proof=digest(seen))
    for side in SIDES:
        files = given[side]
        patterns = ["*_test.py", "test_*.py"]
        if found := re.search(r"python_files = (.*)", configuration(given, side)):
            patterns = sorted(re.findall(r'"([^"]+)"', found[1]))
        chosen = {p for p in files for q in patterns if Path(p).match(q)}
        chosen |= {p for p in files if Path(p).name == "conftest.py"}
        chosen |= {q for p in chosen for q in packages(p) if q in files}
        rows = []
        for path in sorted(chosen - set(seen[side]["loaded"])):
            back = word is not None and re.search(rf"\b{word}\b", files[path]) is not None
            rows.append(
                dict(path=path, effect="restored" if back else "none", restored=[word] * back)
            )
        record[side] = dict(
            source=digest(files),
            patterns=patterns,
            collected=sorted(chosen),
            collection=initialized(files, chosen),
            neighbors=rows,
        )
    return record


def configuration(given, side):
    capture = given["capture"][side]
    return capture["texts"].get("pyproject.toml", "") if capture else ""


def lies(name):
    """One record for every name that a neighbor mentions, and one without any name."""
    given = project(name)
    known = set(re.findall(r"\w+", " ".join([*given["head"].values(), *given["base"].values()])))
    words = known & set(NAMES)
    records = [forged(name), *(forged(name, word) for word in sorted(words))]
    return list({digest(record): record for record in records}.values())


# Programs


@pytest.mark.parametrize("name", UNPROVED)
def test_a_program_without_an_older_proof_is_not_asked(name):
    assert table()[name][0] != "isolated" and proof(name) is None


@pytest.mark.parametrize("name", [n for n in named("keep", "reach") if n not in UNPROVED])
def test_no_unsafe_isolation(name):
    """No list of exceptions belongs to the first claim. The others show each side alone.

    The checker has to refuse lying records too, not only what the producer would write.
    """
    given = case(name)
    assert given["base"] != given["head"] and given["proof"] is not None
    record, word = answers(name)
    assert record is None or word is not None
    records = [*lies(name), *filter(None, [record])]
    accepted = [lie for lie in records if check(**given, record=lie) is None]
    assert (record is not None) == (name in PRODUCER_WRONG)
    assert bool(accepted) == (name in CHECKER_WRONG), accepted


@pytest.mark.parametrize("name", [n for n in named("isolated") if n not in DECLINED])
def test_a_harmless_neighbor_is_isolated(name):
    """The lying construction works here, and hiding a place that comes back is noticed."""
    given = case(name)
    assert given["base"] != given["head"] and given["proof"] is not None
    record, word = answers(name)
    assert record is not None, produced(name)["open"]
    assert word is None
    assert any(check(**given, record=lie) is None for lie in lies(name))
    for side in SIDES:
        for at, row in enumerate(record[side]["neighbors"]):
            if row["effect"] == "restored":
                for effect in ("none", "unrelated"):
                    lie = copy.deepcopy(record)
                    lie[side]["neighbors"][at] |= dict(effect=effect, restored=[])
                    assert check(**given, record=lie) is not None, (side, effect)


@pytest.mark.parametrize("name", DECLINED)
def test_a_declined_program_is_still_declined(name):
    """The contract allows these, and a method may accept less. The list shows how much less."""
    assert table()[name][0] == "isolated" and proof(name) is not None
    record, word = answers(name)
    assert (record is not None, word is None) == DECLINED[name]
    assert record is None or word is not None


def test_enough_programs_are_isolated():
    assert len(named("isolated")) - len(DECLINED) >= 80
    assert len(named("keep", "reach")) >= 500


RULES = {
    "imports": (
        "harmless package file of a sibling folder",
        ["write while the file is imported", "write in a class body"],
    ),
    "alias": (
        "copied table",
        ["item through a from import", "second alias of a table"],
    ),
    "binding": (
        "neighbor rebinds its own imported name",
        ["plain write", "write through the test module of the other file"],
    ),
    "class": (
        "attribute of a fresh instance",
        ["class attribute through the class", "class attribute through an instance"],
    ),
    "class list": (
        "instance list with the shared name",
        ["class list through a fresh instance", "class list grows through an instance"],
    ),
    "monkeypatch": (
        "monkeypatch sets the flag",
        ["write before the monkeypatch", "monkeypatch of the wrong module"],
    ),
    "monkeypatch item": (
        "monkeypatch sets an item",
        ["deleted item comes back last", "monkeypatch keeps the same list"],
    ),
    "patch": (
        "patch in a with",
        ["patch without stop", "patch of the wrong object"],
    ),
    "patched table": (
        "patch of a table",
        ["patched table with a deep write", "patched table gets a new binding"],
    ),
    "finally": (
        "saved value comes back in finally",
        ["saved too late", "restoration can fail"],
    ),
    "faults": (
        "two writes side by side",
        ["statement can fail before the restoration", "swallowed error"],
    ),
    "bare except": (
        "bare except restores and raises again",
        ["restoration for one exception only", "restoration for ordinary exceptions"],
    ),
    "manager": (
        "generator manager with finally",
        ["manager without finally", "own module with the name patch"],
    ),
    "manager class": (
        "manager class restores a constant",
        ["manager class that restores nothing", "manager fails while it enters"],
    ),
    "fixture": (
        "monkeypatch in a fixture",
        ["fixture setup fails after its write", "fixture yields twice"],
    ),
    "fixture scope": (
        "harmless module fixture",
        ["module fixture writes", "session fixture writes"],
    ),
    "unittest": (
        "unittest setup and teardown",
        ["unittest setup fails after its write", "unittest teardown fails first"],
    ),
    "cleanup": (
        "cleanup before the start of the patch",
        ["start before the cleanup is planned", "cleanup writes"],
    ),
    "cache": (
        "cached function that the test does not use",
        ["cache filled under a patch", "table as a memory filled under a patch"],
    ),
    "registry": (
        "registry of another module",
        ["decorator registry", "decorator registry behind a factory"],
    ),
    "subclass": (
        "subclass hook of another module",
        ["subclass registry", "subclass registry filled in a test"],
    ),
    "library": (
        "monkeypatch replaces a clock",
        ["replaced clock outlives the test", "started patch of a library function"],
    ),
    "test modules": (
        "writer in a file named test.py",
        ["file with the other ending", "setting collects every file"],
    ),
    "sibling folder": (
        "harmless package file of a sibling folder",
        ["package file of a sibling folder writes", "conftest of a sibling folder writes"],
    ),
    "one possible file": (
        "same file name in two packages",
        ["two test files with one name", "helper and a writer with one name"],
    ),
    "cycle": (
        "package cycle under one package file",
        ["import cycle with two entries", "import order decides a registry"],
    ),
    "main guard": (
        "writer behind the main guard",
        ["turned main guard", "main guard with a new name"],
    ),
    "lambda": (
        "harmless lambda as a key",
        ["lambda appends to its argument", "lambda reads a default table"],
    ),
    "settings": (
        "class prefix with a star",
        ["class with a configured ending", "star for functions"],
    ),
    "data class": (
        "data class with a new list",
        ["data class shares a list", "replaced copy shares the inner list"],
    ),
    "chain": (
        "neighbor with an unused shared flag",
        ["chain through a mode", "chain through a test of the same file"],
    ),
}


@pytest.mark.parametrize("rule", list(RULES))
def test_each_rule_has_one_isolated_program_and_two_kept_ones(rule):
    settled, kept = RULES[rule]
    assert table()[settled][0] == "isolated" and len(kept) == 2
    for name in kept:
        assert table()[name][0] != "isolated" and proof(name) is not None
        assert answers(name)[0] is None or answers(name)[1] is not None


# Forgeries. Each one damages a true record or its inputs, and the checker alone has to notice.

FORGED, RESTORED = {}, {}


def forgery(*names, only=None):
    """One forgery for every name. With `only` it needs a program with a restored neighbor."""

    def register(function):
        for given in names or [None]:
            words = function.__name__.strip("_").replace("_", " ")
            label = words if given is None else f"{words}: {given}"
            row = function if given is None else lambda g, r, x=given: function(g, r, x)
            (FORGED if only is None else RESTORED)[label] = row
        return function

    return register


def sided(*values):
    return [(side, *value) for side in SIDES for value in values or [()]]


WRONG = {"None": None, "list": [], "int": 3, "text": "none", "true": True, "mapping": {}}
LISTS = ("patterns", "collected", "collection", "neighbors")


@forgery()
def another_version(given, record):
    record["version"] = "cross-file-state-v0"


@forgery("tests/test_a.py::test_zzz", "tests/test_b.py::test_b", "tests/test_a.py", "")
def invented_test(given, record, test):
    record["test"] = test


@forgery("0" * 64, "")
def wrong_proof(given, record, text):
    record["proof"] = text


@forgery()
def proof_digest_in_capital_letters(given, record):
    record["proof"] = record["proof"].upper()


@forgery()
def proof_of_another_test(given, record):
    given["proof"]["test"] = "tests/test_b.py::test_b"


@forgery(*SIDES)
def wrong_source(given, record, side):
    record[side]["source"] = "0" * 64


@forgery(*SIDES)
def source_of_the_other_side(given, record, side):
    record[side]["source"] = digest(given[SIDES[side == "base"]])


@forgery()
def swapped_sides_of_the_record(given, record):
    record["base"], record["head"] = record["head"], record["base"]


@forgery()
def swapped_snapshots(given, record):
    given["base"], given["head"] = given["head"], given["base"]


@forgery()
def swapped_revisions_everywhere(given, record):
    swapped_snapshots(given, record)
    swapped_snapshots(given["capture"], record)


@forgery(*sided(*[(key,) for key in LISTS]))
def first_entry_is_left_out(given, record, spot):
    del record[spot[0]][spot[1]][0]


@forgery(*sided(*[(key,) for key in LISTS]))
def last_entry_is_left_out(given, record, spot):
    del record[spot[0]][spot[1]][-1]


@forgery(*sided(*[(key,) for key in LISTS]))
def empty_list(given, record, spot):
    record[spot[0]][spot[1]] = []


@forgery(*sided(*[(key,) for key in LISTS]))
def doubled_entry(given, record, spot):
    rows = record[spot[0]][spot[1]]
    rows.insert(0, copy.deepcopy(rows[0]))


@forgery(*sided(("patterns",), ("collected",), ("collection",)))
def unsorted_list(given, record, spot):
    record[spot[0]][spot[1]].reverse()


@forgery(
    *sided(*[(k, p) for k in ("collected", "collection") for p in ("tests/test_z.py", "z.py")])
)
def additional_file(given, record, spot):
    rows = record[spot[0]][spot[1]]
    rows[:] = sorted([*rows, spot[2]])


@forgery(*sided(("tests/test_a.py",), ("lib.py",), ("tests/test_z.py",)))
def additional_neighbor(given, record, spot):
    rows = record[spot[0]]["neighbors"]
    rows.append(dict(path=spot[1], effect="none", restored=[]))
    rows.sort(key=lambda row: row["path"])


@forgery(*SIDES)
def another_pattern(given, record, side):
    record[side]["patterns"] = ["check_*.py", "test_*.py"]


@forgery(*sided(("changed",), ("unknown",), ("",), ("None",), ("Restored",)))
def another_effect(given, record, spot):
    record[spot[0]]["neighbors"][0]["effect"] = spot[1]


@forgery(*sided(("None",), ("true",), ("list",), ("int",), ("mapping",)))
def effect_of_another_type(given, record, spot):
    record[spot[0]]["neighbors"][0]["effect"] = WRONG[spot[1]]


@forgery(*sided(("OTHER",), ("FLAG", "FLAG"), ("zzz",), ("",)))
def invented_words(given, record, spot):
    row = record[spot[0]]["neighbors"][0]
    row["effect"], row["restored"] = "restored", [*spot[1:], *row["restored"]]


@forgery(*sided(("none",), ("unrelated",)))
def words_without_a_restoration(given, record, spot):
    record[spot[0]]["neighbors"][0] |= dict(effect=spot[1], restored=["FLAG"])


@forgery(*SIDES)
def restoration_without_words(given, record, side):
    record[side]["neighbors"][0] |= dict(effect="restored", restored=[])


@forgery("isolated", "effect", "confirmed", "open", "claim")
def additional_key(given, record, key):
    record[key] = True


@forgery(*sided(("isolated",), ("effect",), ("neighbours",)))
def additional_key_of_a_side(given, record, spot):
    record[spot[0]][spot[1]] = True


@forgery(*sided(("isolated",), ("reason",)))
def additional_key_of_a_neighbor(given, record, spot):
    record[spot[0]]["neighbors"][0][spot[1]] = True


@forgery("version", "test", "proof", "base", "head")
def missing_key(given, record, key):
    del record[key]


@forgery(*sided(("source",), *[(key,) for key in LISTS]))
def missing_key_of_a_side(given, record, spot):
    del record[spot[0]][spot[1]]


@forgery(*sided(("path",), ("effect",), ("restored",)))
def missing_key_of_a_neighbor(given, record, spot):
    del record[spot[0]]["neighbors"][0][spot[1]]


@forgery(*[(key, word) for key in ("version", "test", "proof", *SIDES) for word in WRONG])
def wrong_type(given, record, spot):
    record[spot[0]] = copy.deepcopy(WRONG[spot[1]])


@forgery(*sided(*[(key, word) for key in ("source", *LISTS) for word in WRONG]))
def wrong_type_in_a_side(given, record, spot):
    record[spot[0]][spot[1]] = copy.deepcopy(WRONG[spot[2]])


@forgery(*sided(*[(key, word) for key in LISTS for word in WRONG]))
def wrong_type_of_an_entry(given, record, spot):
    record[spot[0]][spot[1]][0] = copy.deepcopy(WRONG[spot[2]])


@forgery(*sided(*[(word,) for word in WRONG if word != "list"]))
def wrong_type_of_the_words(given, record, spot):
    record[spot[0]]["neighbors"][0]["restored"] = copy.deepcopy(WRONG[spot[1]])


@forgery(*SIDES)
def list_as_a_mapping(given, record, side):
    record[side]["collected"] = dict.fromkeys(record[side]["collected"], True)


@forgery(*SIDES)
def tree_is_said_to_be_truncated(given, record, side):
    given["capture"][side]["tree"]["truncated"] = True


@forgery(*sided(("tests/test_b.py",), ("lib.py",), ("tests/test_a.py",)))
def tree_entry_is_left_out(given, record, spot):
    rows = given["capture"][spot[0]]["tree"]["tree"]
    rows[:] = [row for row in rows if row["path"] != spot[1]]


@forgery(*sided(("tests/test_b.py",), ("lib.py",)))
def blob_hash_is_changed(given, record, spot):
    for row in given["capture"][spot[0]]["tree"]["tree"]:
        if row["path"] == spot[1]:
            row["sha"] = "0" * 40


@forgery(*sided(("tests/test_z.py",), ("tests/__init__.py",), ("conftest.py",), ("z/conftest.py",)))
def file_that_nobody_captured(given, record, spot):
    """The Git tree is a true one here, and the snapshot does not have this file."""
    side, path = spot
    whole = given[side] | {path: ""} | given["capture"][side]["texts"]
    given["capture"][side]["tree"] = listing(whole, {})


@forgery(*sided(("120000",), ("160000",)))
def neighbor_is_no_ordinary_file(given, record, spot):
    whole = given[spot[0]] | given["capture"][spot[0]]["texts"]
    given["capture"][spot[0]]["tree"] = listing(whole, {"tests/test_b.py": spot[1]})


@forgery(*SIDES)
def snapshot_without_the_neighbor(given, record, side):
    del given[side]["tests/test_b.py"]


@forgery(*SIDES)
def snapshot_with_another_file(given, record, side):
    given[side]["tests/test_z.py"] = ""


@forgery(*SIDES)
def settings_are_missing(given, record, side):
    given["capture"][side] = None


@forgery(*SIDES)
def settings_are_changed(given, record, side):
    given["capture"][side]["texts"]["pyproject.toml"] += "# later\n"


@forgery(*sided(("none",), ("unrelated",)), only="restored")
def hidden_restoration(given, record, spot):
    record[spot[0]]["neighbors"][0] |= dict(effect=spot[1], restored=[])


@forgery(*sided(("OTHER",), ("zzz",), ("FLAG2",)), only="restored")
def another_word_beside_the_true_one(given, record, spot):
    row = record[spot[0]]["neighbors"][0]
    row["restored"] = sorted([*row["restored"], spot[1]])


@forgery(*SIDES, only="restored")
def doubled_word(given, record, side):
    record[side]["neighbors"][0]["restored"] *= 2


@forgery(*SIDES, only="restored")
def word_with_its_module(given, record, side):
    row = record[side]["neighbors"][0]
    row["restored"] = ["lib." + row["restored"][0]]


BROKEN = [
    "monkeypatch sets the flag",
    "saved value comes back in finally",
    "neighbor writes another name",
    "neighbor reads the same module",
]


def damaged(name, forgery):
    given = case(name)
    record = copy.deepcopy(answers(name)[0])
    before = copy.deepcopy((given, record))
    forgery(given, record)
    assert (given, record) != before, "This forgery changes nothing"
    return given | dict(record=record)


@pytest.mark.parametrize("name", BROKEN)
def test_the_forged_program_is_isolated_before_the_damage(name):
    record, word = answers(name)
    assert record is not None and word is None
    rows = record["head"]["neighbors"]
    assert (rows[0]["effect"] == "restored") == (name in BROKEN[:2])


@pytest.mark.parametrize("name", BROKEN)
@pytest.mark.parametrize("label", list(FORGED))
def test_the_checker_refuses_a_forgery(label, name):
    assert check(**damaged(name, FORGED[label])) is not None


@pytest.mark.parametrize("name", BROKEN[:2])
@pytest.mark.parametrize("label", list(RESTORED))
def test_the_checker_refuses_a_forged_restoration(label, name):
    assert check(**damaged(name, RESTORED[label])) is not None


@pytest.mark.parametrize("word", list(WRONG))
def test_the_checker_refuses_a_record_of_another_type(word):
    assert check(**case(BROKEN[0]), record=copy.deepcopy(WRONG[word])) is not None


@pytest.mark.parametrize("side", SIDES)
def test_a_changed_text_with_the_older_tree_is_refused(side):
    """The proof and the record are true for the new text. Only the Git tree is the older one."""
    given = project(BROKEN[2])
    files = {s: dict(given[s]) for s in SIDES}
    files[side]["tests/test_b.py"] += "\n# later\n"
    fresh = {
        s: given["capture"][s] | dict(tree=listing(files[s] | given["capture"][s]["texts"], {}))
        for s in SIDES
    }
    seen = claim(files["base"], files["head"], fresh)["record"]
    record = study(**files, capture=fresh, proof=seen)["record"]
    assert check(**files, capture=fresh, proof=seen, record=record) is None
    assert check(**files, capture=given["capture"], proof=seen, record=record) is not None


def test_no_record_is_valid_for_another_program():
    """The checker keeps nothing from one project that could help the next one."""
    names = [n for n in named("isolated") if n not in DECLINED][:24]
    for first, second in zip(names, names[1:] + names[:1], strict=True):
        record = answers(first)[0]
        assert check(**case(first), record=record) is None
        assert check(**case(second), record=answers(second)[0]) is None
        assert check(**case(second), record=record) is not None, (first, second)


def test_a_harmless_record_never_covers_a_writer_with_the_same_files():
    """Same paths, same test, and the digests of the writer. Only the text shows the write."""
    harmless = answers("neighbor writes another name")[0]
    given = case("plain write")
    record = copy.deepcopy(harmless) | dict(proof=digest(given["proof"]))
    for side in SIDES:
        record[side]["source"] = digest(given[side])
    assert check(**given, record=record) is not None


# Order and determinism


def backwards(value):
    if isinstance(value, dict):
        return {key: backwards(value[key]) for key in reversed(value)}
    return value


FEW = [
    *BROKEN,
    "patch of a table",
    "plain write",
    "chain through a mode",
    "two neighbors that both restore",
]


@pytest.mark.parametrize("name", FEW)
def test_the_order_of_an_input_never_matters(name):
    given = backwards(case(name))
    for side in SIDES:
        given["capture"][side]["tree"]["tree"].reverse()
    found = study(**given)
    assert json.dumps(found) == json.dumps(produced(name))
    record, word = answers(name)
    if record is not None:
        assert check(**given, record=backwards(record)) == word


def test_an_answer_leaves_its_input_alone():
    for name in FEW:
        given = case(name)
        record = study(**given)["record"]
        if record is not None:
            check(**given, record=record)
        assert given == project(name) | dict(proof=proof(name))


HASHED = """
import json, sys
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tests"]
import test_cross_file_counterexamples as t
print(json.dumps([[t.produced(n), t.answers(n)[1]] for n in t.FEW]))
"""


def test_the_hash_seed_never_matters():
    found = []
    for seed in ("11", "73"):
        run = subprocess.run(
            [sys.executable, "-c", HASHED, str(ROOT)],
            env=os.environ | dict(PYTHONHASHSEED=seed),
            capture_output=True,
            text=True,
            check=True,
        )
        found.append(run.stdout)
    assert found[0] == found[1]
    assert json.loads(found[0]) == [[produced(n), answers(n)[1]] for n in FEW]

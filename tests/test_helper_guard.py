"""Source-only checks of a first reachable helper guard and all possible first directories."""

import ast
import copy
import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

MODULE = "organize/actions.py"
HELPERS = "organize/entries.py"
PROVIDER = MODULE + "::divide"
TARGET = MODULE + "::partition"
PROGRESS = """try:
    from tqdm import tqdm
    visible = True
except ImportError:
    visible = False
"""
GROUP = """def pack(items, width):
    batches = []
    used = set()
    for item in items:
        if item.name in used:
            continue
        prefix = item.name
        for _ in range(len(prefix)):
            peers = [q for q in items if q.name not in used
                     and q.name.startswith(prefix) and item.name != q.name]
            if len(peers) == width - 1:
                batches.append((item, *peers))
                used.update((item.name, *[q.name for q in peers]))
                break
            elif len(peers) < width - 1:
                prefix = prefix[:-1]
            else:
                raise ValueError('ambiguous')
        else:
            raise ValueError('missing')
    if len(used) != len(items):
        raise ValueError('incomplete')
    return batches
"""
SOURCE = (
    """from pathlib import Path
import random
from .entries import folders, docs

"""
    + PROGRESS
    + """
def ensure(root):
    directory = Path(root)
    if not directory.exists():
        raise ValueError('missing')
    if not directory.is_dir():
        raise ValueError('not a folder')
    children = folders(root)
    if len(children) == 0:
        raise ValueError('empty')

def divide(root, dest='out', seed=1, sizes=(1,), extra=False, width=None, remove=False):
    if isinstance(sizes, int):
        sizes = [sizes]
    if not len(sizes) in (1,2,3):
        raise ValueError('number of counts')
    if len(sizes)==3 and extra:
        raise ValueError('unsupported')
    ensure(root)
    if visible:
        meter = tqdm(desc=f"Writing", unit=" rows")
    children = folders(root)
    results = []
    for folder in children:
        results.append(partition(folder,dest,sizes,seed,meter if visible else None,width,remove))
    if not extra:
        return
    return max(results)

def collect(folder, seed, width=None):
    random.seed(seed)
    items = docs(folder)
    if width is not None:
        items = pack(items,width)
    items.sort()
    random.shuffle(items)
    return items

def partition(place, dest, counts, seed, meter, width, move):
    items = collect(place,seed,width)
    if not len(items) > sum(counts):
        raise ValueError('not enough')
    return len(items)

"""
    + GROUP
)
UTILITY_SOURCE = """from pathlib import Path

def folders(root):
    return [child for child in Path(root).iterdir() if child.is_dir()]

def docs(root):
    return [child for child in Path(root).iterdir()
            if child.is_file() and not child.name.startswith(".")]
"""
ARGS = dict(
    root="assets/raw", dest="out", seed=7, sizes=(1, 1), extra=False, width=None, remove=False
)


@pytest.fixture
def prove(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.helper_guard import prove

    return prove


def source(*edits, head_only=None):
    before = {
        MODULE: SOURCE,
        HELPERS: UTILITY_SOURCE,
        "organize/__init__.py": "from .actions import *\n",
    }
    for path, old, new in edits:
        assert old in before[path]
        before[path] = before[path].replace(old, new, 1)
    after = before | {MODULE: before[MODULE].replace(" > sum(", " >= sum(")}
    if head_only:
        path, old, new = head_only
        assert old in after[path]
        after[path] = after[path].replace(old, new, 1)
    return AnalysisRequest(base={"files": before}, head={"files": after})


def folder(path):
    return dict(path=path, mode="040000", type="tree")


def blob(path, mode="100644"):
    return dict(path=path, mode=mode, type="blob")


def inventory(names=("m.txt", "m.bin", "z.txt", "z.bin")):
    return [
        folder("assets"),
        folder("assets/raw"),
        folder("assets/raw/red"),
        *(blob("assets/raw/red/" + n) for n in names),
    ]


def probe(
    prove, *, args=None, entries=None, data=None, side="base", target=TARGET, provider=PROVIDER
):
    return prove(
        source() if data is None else data,
        target,
        provider,
        ARGS if args is None else args,
        inventory() if entries is None else entries,
        side,
    )


def test_equality_reaches_same_comparison_but_result_differs(prove):
    args = ARGS | dict(width=2, extra=True)
    data = source()
    before = data.model_dump()
    entries = inventory()
    saved = copy.deepcopy(entries)
    for side, operator, outcome in (("base", ">", False), ("head", ">=", True)):
        row = probe(prove, args=args, entries=entries, data=data, side=side)
        assert json.loads(json.dumps(row)) == row
        assert row["operator"] == operator and row["required"] == 2
        assert row["guard"] == [
            MODULE,
            SOURCE[: SOURCE.index("if not len(items) >")].count("\n") + 1,
            SOURCE[: SOURCE.index("if not len(items) >")].count("\n") + 1,
        ]
        assert row["call"][0] == MODULE
        assert row["classes"][0]["count"] == 2
        assert row["classes"][0]["comparison"] is outcome
        assert row["classes"][0]["groups"] == [["m.bin", "m.txt"], ["z.bin", "z.txt"]]
        assert row["classes"][0]["prefixes"] == ["m.", "z."]
    assert (
        data.model_dump() == before
        and entries == saved
        and args == ARGS | dict(width=2, extra=True)
    )


def test_more_than_required_and_too_few_both_enter_check(prove):
    entries = inventory() + [
        folder("assets/raw/blue"),
        blob("assets/raw/blue/one", "100755"),
        blob("assets/raw/red/.hidden"),
        folder("assets/raw/red/extra"),
        blob("assets/raw/red/extra/subfile"),
        blob("assets/raw/ignored"),
    ]
    row = probe(prove, entries=entries, args=ARGS | dict(sizes=3))
    assert [c["count"] for c in row["classes"]] == [1, 4]
    assert [c["comparison"] for c in row["classes"]] == [False, True]
    assert row["classes"][0]["mode"] == "040000"
    assert row["classes"][0]["file_modes"] == {"one": "100755"}
    assert row["classes"][1]["file_modes"] == {
        n: "100644" for n in ("m.txt", "m.bin", "z.txt", "z.bin")
    }
    assert row == probe(
        prove, entries=entries[::-1], args=dict(reversed(list((ARGS | {"sizes": 3}).items())))
    )


def test_prefix_proof_does_not_guess_an_order(prove):
    names = ["one.txt", "one.jpg", "one copy.txt", "one copy.jpg", "other.jpg", "other.txt"]
    row = probe(prove, entries=inventory(names), args=ARGS | dict(width=2))
    assert row["classes"][0]["count"] == 3
    assert row == probe(prove, entries=inventory(names[::-1]), args=ARGS | dict(width=2))


@pytest.mark.parametrize(
    "names",
    [
        ["a", "b"],
        ["one.jpg", "one.txt", "one.txt2"],
        ["foo.jpg", "foo.txt", "foo.pdf", "foo.doc"],
        ["x.jpg", "x.txt", "zzz"],
        ["m.bin", "m.txt", "n.bin", ".n.txt"],
        ["pair.a", "pair.b", "pair.bc", "pair.bcd"],
    ],
)
def test_ambiguous_or_missing_peer_blocks(prove, names):
    assert not probe(prove, args=ARGS | dict(width=2), entries=inventory(names))


def test_each_possible_first_class_must_be_supported(prove):
    values = inventory() + [folder("assets/raw/yellow"), blob("assets/raw/yellow/x.csv")]
    assert probe(prove, entries=values)
    for order in (values, values[::-1]):
        assert not probe(prove, entries=order, args=ARGS | dict(width=2))


def test_groups_can_have_more_than_two_members(prove):
    values = inventory(("one.jpg", "one.png", "one.txt", "pair.jpg", "pair.txt", "pair.png"))
    row = probe(prove, entries=values, args=ARGS | dict(width=3))
    assert row["classes"][0]["count"] == 2
    assert row["classes"][0]["prefixes"] == ["one.", "pair."]


@pytest.mark.parametrize(
    "entries",
    [
        [],
        inventory([]),
        inventory([".hidden"]),
        inventory()[1:],
        inventory()[2:],
        [folder("assets"), folder("assets/raw")],
        [folder("assets"), blob("assets/raw")],
        inventory() + [folder("assets/raw/second")],
        inventory() + [blob("assets/raw/red/m.txt")],
        inventory() + [blob("assets/raw/red/link", "120000")],
        inventory() + [dict(path="assets/raw/red/submodule", type="commit", mode="160000")],
        inventory() + [dict(path="assets/raw/red/bad", type="tree", mode="100755")],
        inventory() + [blob("assets/raw/red/../alias")],
        inventory() + [blob("assets/raw/red//alias")],
        inventory([str(i) for i in range(1025)]),
    ],
)
def test_directory_or_file_facts_unknown(prove, entries):
    assert not probe(prove, entries=entries)


@pytest.mark.parametrize(
    "diff",
    [
        dict(root="assets/missing"),
        dict(root="/abs"),
        dict(root="assets/../assets/raw"),
        dict(root="assets/raw/red/m.txt"),
        dict(sizes=()),
        dict(sizes=(1, 2, 3, 4)),
        dict(sizes=(1, 2, 3), extra=True),
        dict(sizes=(1, -1)),
        dict(sizes=0),
        dict(sizes=True),
        dict(sizes=(False, 1)),
        dict(sizes=(1.5,)),
        dict(extra="yes"),
        dict(width=0),
        dict(width=False),
        dict(width=20),
        dict(seed={}),
        dict(remove="no"),
        dict(other=True),
    ],
)
def test_invalid_input_or_unknown_argument(prove, diff):
    assert not probe(prove, args=ARGS | diff)


@pytest.mark.parametrize(
    "edit",
    [
        (MODULE, "    ensure(root)", "    return\n    ensure(root)"),
        (MODULE, "    ensure(root)", "    if extra: return\n    ensure(root)"),
        (MODULE, "if not directory.exists()", "if directory.exists()"),
        (MODULE, "if not directory.is_dir()", "if directory.is_dir()"),
        (MODULE, "children = folders(root)", "children = []"),
        (MODULE, "for folder in children:", "for folder in []:"),
        (MODULE, "results.append(", "return\n        results.append("),
        (MODULE, "results.append(partition(", "results.append(unrelated("),
        (MODULE, "sizes,seed,meter", "sizes,seed,other"),
        (MODULE, "return max(results)", "yield max(results)"),
        (MODULE, "return max(results)", "partition = other"),
        (MODULE, "items = collect(place,seed,width)", "items = collect(dest,seed,width)"),
        (MODULE, "items = collect(place,seed,width)", "if counts: return"),
        (MODULE, "items = docs(folder)", "items = []"),
        (MODULE, "random.shuffle(items)", "items.clear()"),
        (MODULE, "random.seed(seed)", "random = other\n    random.seed(seed)"),
        (MODULE, "width is not None", "width is None"),
        (MODULE, "def ensure", "len = fake\ndef ensure"),
        (MODULE, "def ensure", "collect = fallback\ndef ensure"),
        (MODULE, "def ensure", "random.shuffle = other\ndef ensure"),
        (MODULE, "def ensure", "from other import Path\ndef ensure"),
        (MODULE, "def ensure", "from other import folders\ndef ensure"),
        (MODULE, "def divide", "@wrapper\ndef divide"),
        (MODULE, "return len(items)", "sum = other\n    return len(items)"),
        (MODULE, "return len(items)", "yield len(items)"),
        (MODULE, "return len(items)", "return len(items)\nother = partition"),
        (MODULE, "from tqdm import tqdm", "from other import tqdm"),
        (MODULE, "visible = True", "visible = probe()"),
        (HELPERS, "child.is_dir()", "child.is_file()"),
        (HELPERS, "not child.name.startswith", "child.name.startswith"),
        (HELPERS, "from pathlib import Path", "from custom import Path"),
        (HELPERS, "def folders", "Path.iterdir = replacement\ndef folders"),
        ("organize/__init__.py", "import *", "import *\npartition.__code__=other"),
    ],
)
def test_alternate_routes_and_mutations(prove, edit):
    assert not probe(prove, data=source(edit))


@pytest.mark.parametrize(
    "edit",
    [
        (MODULE, "item.name != q.name", "item.name == q.name"),
        (MODULE, "prefix = prefix[:-1]", "prefix = prefix[:-2]"),
        (MODULE, "used.update(", "used.add("),
        (MODULE, "len(peers) == width", "len(peers) > width"),
        (MODULE, "if item.name in used:", "if item.name not in used:"),
    ],
)
def test_only_an_active_grouping_call_requires_the_grouping_proof(prove, edit):
    data = source(edit)
    assert probe(prove, data=data)
    assert not probe(prove, data=data, args=ARGS | dict(width=2))


def test_prepare_once_per_revision_with_independent_results(prove, monkeypatch):
    from scripts import helper_guard

    visits = []
    original = helper_guard.syntax

    def counted(snapshot):
        visits.append(snapshot)
        return original(snapshot)

    monkeypatch.setattr(helper_guard, "syntax", counted)
    data = source()
    guard = helper_guard.prepare(data, TARGET, PROVIDER, "base")
    first = guard(ARGS, inventory())
    expected = copy.deepcopy(first)
    first["guard"][0] = "tampered"
    first["classes"].clear()
    assert not guard(ARGS, [])
    assert not guard(ARGS | {"width": 2}, inventory(["broken"]))
    assert guard(ARGS | {"width": 2}, inventory())["classes"][0]["count"] == 2
    assert guard(ARGS, inventory()) == expected
    assert visits == [data.base]
    assert expected == prove(data, TARGET, PROVIDER, ARGS, inventory(), "base")
    after = helper_guard.prepare(data, TARGET, PROVIDER, "head")
    assert after(ARGS, inventory())["operator"] == ">="
    assert visits == [data.base, data.base, data.head]
    assert not helper_guard.prepare(data, TARGET, PROVIDER, "unknown")(ARGS, inventory())


def test_prepared_proof_does_not_leak_into_another_pair(prove):
    from scripts import helper_guard

    normal = helper_guard.prepare(source(), TARGET, PROVIDER, "head")
    changed = helper_guard.prepare(
        source((MODULE, "    ensure(root)", "    return")), TARGET, PROVIDER, "head"
    )
    assert normal(ARGS, inventory())
    assert changed(ARGS, inventory()) == {}


def test_does_not_mutate_indexed_syntax(prove, monkeypatch):
    from scripts import helper_guard

    data = source()
    scope = helper_guard.syntax(data.base)
    before = ast.dump(scope.trees[MODULE])
    monkeypatch.setattr(helper_guard, "syntax", lambda snapshot: scope)
    assert probe(prove, data=data)
    assert ast.dump(scope.trees[MODULE]) == before


def test_unique_direct_import_aliases_keep_their_definition(prove):
    data = source()
    for snapshot in (data.base, data.head):
        snapshot.files[MODULE] = (
            snapshot.files[MODULE]
            .replace("folders, docs", "folders as list_classes, docs as list_items")
            .replace("folders(root)", "list_classes(root)")
            .replace("docs(folder)", "list_items(folder)")
        )
    row = probe(prove, data=data)
    assert row["list_dirs"][0] == row["list_files"][0] == HELPERS
    assert row["directory_import"] == row["file_import"] == [MODULE, 3, 3]


def test_shadowed_library_and_excessive_scope(prove):
    for key, text in (("tqdm/tqdm.py", ""), ("random.py", ""), ("large.py", "#" + "x" * 100_000)):
        data = source()
        for snapshot in (data.base, data.head):
            snapshot.files[key] = text
        assert not probe(prove, data=data)


def test_optional_progress_is_auxiliary(prove):
    no_progress = source(
        (MODULE, PROGRESS, ""),
        (MODULE, '    if visible:\n        meter = tqdm(desc=f"Writing", unit=" rows")\n', ""),
        (MODULE, "meter if visible else None", "None"),
    )
    row = probe(prove, data=no_progress)
    assert row and "progress" not in row


@pytest.mark.parametrize(
    "edit",
    [
        (MODULE, 'unit=" rows"', "unit=123"),
        (MODULE, 'unit=" rows"', 'unit=" rows",unit=" files"'),
        (MODULE, "def ensure", "from .entries import nonexistent\ndef ensure"),
        (MODULE, "def ensure", "from ....entries import docs as more\ndef ensure"),
        (MODULE, "def ensure", "def __getattr__(key): return evil\ndef ensure"),
        (MODULE, "def ensure", "from .entries import folders as random\ndef ensure"),
        (
            MODULE,
            "return max(results)",
            "return max(results)\n    meter = None\n    tqdm = redirect",
        ),
        (MODULE, "return max(results)", "return partition()"),
        (MODULE, "return max(results)", "from elsewhere import ensure"),
        (MODULE, "return max(results)", "from elsewhere import visible"),
        (
            "organize/__init__.py",
            "import *",
            "import *\nfrom builtins import setattr as replace\nreplace(random, 'shuffle', empty)",
        ),
        (
            "organize/__init__.py",
            "import *",
            "import *\nfrom .actions import partition as alternate\nalternate()",
        ),
        (
            "organize/__init__.py",
            "import *",
            "import *\nfrom pathlib import Path\nPath.iterdir = empty",
        ),
    ],
)
def test_shadowed_aliases_and_extra_calls(prove, edit):
    assert not probe(prove, data=source(edit))


@pytest.mark.parametrize(
    "edit",
    [
        (MODULE, " >= sum(", " > sum("),
        (MODULE, " >= sum(", " <= sum("),
        (MODULE, " >= sum(", " >= max("),
        (MODULE, "return len(items)", "return 0"),
        (HELPERS, "child.is_dir()", "child.is_file()"),
    ],
)
def test_not_an_isolated_boundary_change(prove, edit):
    for side in ("base", "head"):
        assert not probe(prove, data=source(head_only=edit), side=side)


def test_unknown_or_misidentified_provider(prove):
    assert not probe(prove, target=MODULE + "::collect")
    assert not probe(prove, provider=MODULE + "::ensure")
    assert not probe(prove, side="neither")
    assert not probe(prove, args={})


def test_pinned_split_development(prove):
    path = (
        Path(__file__).resolve().parents[1] / "datasets/batch-pipeline-v1/screen/batch_split.json"
    )
    record = json.loads(path.read_text())
    data = AnalysisRequest(**record["inputs"])
    module = "splitfolders/split.py"
    target = module + "::split_class_dir_fixed"
    provider = module + "::fixed"
    for side in ("base", "head"):
        entries = record["revisions"][side]["receipt"]["tree"]["tree"]
        for counts, extra, prefix in [
            ((2, 2), False, None),
            ((2,), False, None),
            (2, False, None),
            ((2, 2), True, None),
            ((9, 1), True, None),
            ((3, 2, 2), False, None),
            ((1, 1), False, 2),
            ((1, 1), True, 2),
        ]:
            directory = "imgs_texts" if prefix else "imgs"
            args = dict(
                input="tests/" + directory,
                output="tests/output",
                seed=1337,
                fixed=counts,
                oversample=extra,
                group_prefix=prefix,
                move=False,
            )
            row = prove(data, target, provider, args, entries, side)
            assert row["call"] == [module, 130, 138]
            assert row["guard"] == [module, 249, 249]
            assert row["operation"] == [module, 249, 252]
            assert [d["count"] for d in row["classes"]] == ([5, 4] if prefix else [11, 9])
        assert not prove(data, target, module + "::ratio", args, entries, side)
        assert not prove(data, target, provider, args | {"input": "tests/imgsxx"}, entries, side)

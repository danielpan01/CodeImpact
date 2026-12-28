"""File observation, runner authentication and finite call shape controls."""

import ast
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def source(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))


@pytest.mark.parametrize(
    "read",
    [
        "open(__file__).read()",
        "fetch(__file__)",
        "open('pkg/mod.py').read()",
        "open(p).read()",
        "Path(__file__).read_text()",
        "reader('x.txt')",
        "getsource(fn)",
        "Path(x).read_bytes()",
        "Path('pkg/mod.py').read_text()",
    ],
)
def test_possible_reader(read):
    from scripts import prism_effects, prism_guard

    src = (
        "from pathlib import Path\n"
        "reader=open\ndef fetch(x): return open(x).read()\ndef show(): return " + read
    )
    for checker in (prism_effects.observation, prism_guard.observation):
        with pytest.raises(ValueError):
            checker({"pkg/mod.py": src})


@pytest.mark.parametrize(
    "text",
    [
        "def show(): return open('pkg/mod.py').read()",
        "def show(p): return open(p).read()",
        "def show(): return open(__file__).read()",
        "def show(p): return p.read_text()",
        "get = open",
        "def show(): return Path(__file__).read_bytes()",
        "from inspect import getsource as read",
    ],
)
def test_reader_independent(text):
    from scripts import prism_effects, prism_guard

    for checker in (prism_effects.observation, prism_guard.observation):
        with pytest.raises(ValueError):
            checker({"pkg/mod.py": text})


@pytest.mark.parametrize("body", ["open('data.txt').read()", "open('fixtures/known.json').read()"])
def test_separate_data(body):
    from scripts import prism_effects, prism_guard

    for checker in (prism_effects.observation, prism_guard.observation):
        assert checker({"pkg/io.py": "def fetch():return " + body})


@pytest.mark.parametrize(
    "bad", ["null", "duplicate", "commit", "source", "entry", "config", "raw", "partial", "valid"]
)
@pytest.mark.parametrize("side", ["base", "head"])
def test_authentication(bad, side):
    from codeimpact.models import AnalysisRequest
    from scripts import prism_effects, prism_guard

    d = json.loads((ROOT / "datasets/horizon-v1/screen/horizon_088.json").read_bytes())
    revisions = d["revisions"]
    r = revisions[side]
    extra = d["review_data"]
    if bad == "null":
        revisions[side] = None
    if bad == "partial":
        del revisions[side]
    if bad == "duplicate":
        r["receipt"]["tree"]["tree"].append(r["receipt"]["tree"]["tree"][0])
    if bad == "source":
        r["receipt"]["source_sha256"].clear()
    if bad == "entry":
        r["receipt"]["tree"]["truncated"] = True
    if bad == "config":
        extra[side].clear()
    if bad == "commit":
        r["receipt"]["commit"]["message"] = "forged"
    if bad == "raw":
        r["raw_commit_base64"] = ""
    pair = AnalysisRequest.model_validate(d["inputs"])
    for checker in (prism_effects.runner, prism_guard.runner):
        if bad == "valid":
            assert checker(pair, extra, revisions)
        else:
            with pytest.raises(ValueError):
                checker(pair, extra, revisions)


@pytest.mark.parametrize(
    "arg", ["*others", "*'abc'", "*['x',y]", "*[x for x in xs]", "**kw", "*[1]"]
)
def test_bounded_lookup(arg):
    from scripts import prism_effects, prism_guard

    for func in (prism_effects.strings, prism_guard.strings):
        with pytest.raises(ValueError):
            func(ast.parse(f"probe({arg})").body[0].value)


@pytest.mark.parametrize(
    "text",
    [
        "from other import path\ndef sibling(): path='notes.txt'\ndef leak(): return open(path)",
        "path='foo.txt'\nfrom other import path\nx=open(path)",
        "def inspect(r): return open(r / 'file.txt')",
        "def load(f): return f.with_suffix('.txt').read_text()",
        "def load(f):\n p=f.with_suffix('.txt')\n return p.read_text()",
        "def f(x): return x.open('notes.json')",
        "import io\nfn=io.open\nfn(__file__)",
        "def load():\n x=__file__\n return open(x).read()",
        "x='known.json'\nclass P:\n"
        " def __truediv__(self,y):return __file__\np=P() / 'other.json'\ns=open(p).read()",
        "from pathlib import Path\n"
        "Path=source\npath=Path(__file__) / 'other.json'\ns=open(path).read()",
        "def read(path):\n return open(path)\ndef source():\n return read(__file__)",
        "from pathlib import Path\ntext = Path(__file__).read_text",
    ],
)
def test_indirect_source_access(text):
    from scripts import prism_effects, prism_guard

    for checker in (prism_guard.observation, prism_effects.observation):
        with pytest.raises(ValueError):
            checker({"some/file.py": text})


@pytest.mark.parametrize(
    "source",
    [
        "def show(): return Path(__file__).stat()[6]",
        "def show(): return Path(__file__).lstat().st_size",
        "def show(): return os.path.getsize(__file__)",
        "path='news.txt'\ndef snapshot():\n"
        " path=__file__\n def read(): return open(path).read()\n return read()",
        "path='news.txt'\ndef snapshot():\n"
        " path='test.py'\n def read(): return open(path).read()\n return read()",
        "def snapshot():\n def zip(arg):return [('test.py',)]\n"
        " for p, in zip(Path(__file__).parent.glob('*.txt')):\n  return open(p).read()",
        "def snapshot():\n Path('data.txt').symlink_to(__file__)\n return open('data.txt').read()",
        "def snapshot():\n Path('test.py').rename('data.txt')\n return open('data.txt').read()",
        "def snapshot():\n Path('test.py').replace('data.txt')\n return open('data.txt').read()",
    ],
)
def test_metadata_and_path_mutation(source):
    from scripts import prism_effects, prism_guard

    for checker in (prism_guard.observation, prism_effects.observation):
        with pytest.raises(ValueError):
            checker({"test.py": "from pathlib import Path\n" + source})


@pytest.mark.parametrize(
    "fragment",
    [
        "Path.glob = lambda *_: [Path(__file__).parent / 'io.py']\n"
        "for p in Path(__file__).parent.glob('*.txt'):\n open(p).read()",
        "P=Path\nP.with_suffix = other",
        "setattr(Path,'glob',fake)",
        "from pathlib import Path as P\nP.parent = value",
        "def f(tmp_path): return open(tmp_path / 'file.json')",
        "def test_load(tmp_path): return open(tmp_path / 'file.json')\ntest_load(other)",
        "@pytest.mark.parametrize('p',tuple(Path(__file__).parent.glob('*.txt')))\n"
        "def read(p): return open(p)\nread(another)",
        "@pytest.mark.parametrize('p',tuple(Path(__file__).parent.glob('*.txt')))\n"
        "def test_read(p): return open(p)\nalias=test_read",
        "pytest=alt\n@pytest.mark.parametrize('p',tuple(Path(__file__).parent.glob('*.txt')))\n"
        "def test_read(p): return open(p)",
        "class A:\n def __fspath__(self): return 'io.py'\npath=A()\nopen(path)",
    ],
)
def test_path_contract_may_not_escape_or_be_monkeypatched(fragment):
    from scripts import prism_effects, prism_guard

    for check in (prism_guard.observation, prism_effects.observation):
        with pytest.raises(ValueError):
            check({"test_io.py": "import pytest\nfrom pathlib import Path\n" + fragment})


@pytest.mark.parametrize(
    "fragment",
    [
        "def test_load(tmp_path):\n path = tmp_path / 'file.json'\n return open(path)",
        "def load():\n x='a.txt'; return open(x)",
        "@pytest.mark.parametrize('p',tuple(Path(__file__).parent.glob('*.txt')))\n"
        "def test_read(p):\n return open(p)",
    ],
)
def test_stable_reader_binding(fragment):
    from scripts import prism_effects, prism_guard

    files = {"test_io.py": "import pytest\nfrom pathlib import Path\n" + fragment}
    first = prism_effects.observation(files)
    assert len(first["readers"]) == 1
    assert first == prism_guard.observation(files)


@pytest.mark.parametrize(
    "body",
    [
        """from pathlib import Path
def snapshot():
 Path.glob=lambda *_: [Path(__file__).parent / ('io.' + 'py')]
 for p in Path(__file__).parent.glob('*.txt'):
  return open(p).read()""",
        """import pytest
from pathlib import Path
@pytest.mark.parametrize('p',tuple(Path(__file__).parent.glob('*.txt')))
def read(p):
 return open(p).read()
def snapshot():
 return read(Path(__file__).parent / ('io.'+'py'))""",
    ],
)
def test_overridden_iteration_or_injected_parameter_preserves_pick(body):
    from scripts import check_prism, prism_engine

    sid, pair = check_prism.original("observer")
    for snap in (pair.base, pair.head):
        p = "src/books/io.py"
        snap.files[p] = snap.files[p].replace("def snapshot(): return open(__file__).read()", body)
    old, prior = check_prism.control(pair, sid)
    args = check_prism.authored_runner(pair)
    result = prism_engine.infer(pair, old, (sid,), prior, **args)
    assert sid in result["orders"]["combined"]
    prism_engine.verify(pair, old, (sid,), prior, result, **args)

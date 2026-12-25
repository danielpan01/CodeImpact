"""Bounded package-to-helper paths. All fixture sources stay inert strings."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_split.py"
INIT = "splitfolders/__init__.py"
MODULE = "splitfolders/split.py"
HELPER = MODULE + "::split_class_dir_fixed"
DIRECT = CLIENT + "::test_split_fixed"
ERR = CLIENT + "::test_wrong_input"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import helper_calls

    return helper_calls


@pytest.fixture
def pair():
    c = json.loads((ROOT / "datasets/batch-pipeline-v1/screen/batch_split.json").read_bytes())
    return AnalysisRequest.model_validate(c["inputs"])


def clients(api, snapshot):
    return api.bindings(
        snapshot,
        HELPER,
        {
            DIRECT,
            ERR,
            DIRECT + "_oversample_unbalanced",
            DIRECT + "_prefix",
            DIRECT + "_simple_2",
            CLIENT + "::test_split_ratio",
        },
    )


def test_package_bindings_include_defaults_and_raises(api, pair):
    for snap in (pair.base, pair.head):
        rows = clients(api, snap)
        assert rows[DIRECT]["target"] == MODULE + "::fixed"
        assert rows[DIRECT]["bindings"][:2] == [[CLIENT, 7, 7], [INIT, 3, 3]]
        assert rows[DIRECT]["call"] == [CLIENT, 126, 126]
        assert rows[DIRECT]["args"] == dict(
            input="tests/imgs",
            output="tests/output",
            seed=1337,
            fixed=(2, 2),
            oversample=False,
            group_prefix=None,
            move=False,
        )
        assert rows[DIRECT + "_simple_2"]["args"]["fixed"] == 2
        assert rows[DIRECT + "_oversample_unbalanced"]["args"]["fixed"] == (9, 1)
        assert rows[DIRECT + "_prefix"]["args"]["group_prefix"] == 2
        assert rows[ERR]["args"]["input"] == "tests/imgsxx"
        assert rows[CLIENT + "::test_split_ratio"]["target"] == MODULE + "::ratio"


@pytest.mark.parametrize(
    "path,old,new",
    [
        (
            CLIENT,
            "from splitfolders import fixed, ratio",
            "from splitfolders import fixed, ratio\nfixed=ratio",
        ),
        (
            CLIENT,
            "from splitfolders import fixed, ratio",
            "if enabled:\n    from splitfolders import fixed, ratio",
        ),
        (CLIENT, "def test_split_fixed():", "def test_split_fixed(fixed):"),
        (CLIENT, "def test_split_fixed():", "@pytest.mark.skip\ndef test_split_fixed():"),
        (CLIENT, "def test_split_fixed():", "def test_split_fixed():\n    return"),
        (CLIENT, "def test_split_fixed():", "def test_split_fixed():\n    if check: return"),
        (CLIENT, "def test_split_fixed():", "def test_split_fixed():\n    fixed=ratio"),
        (
            CLIENT,
            "def test_split_fixed():",
            "def test_split_fixed():\n    shutil.rmtree('tests/imgs')",
        ),
        (CLIENT, "def test_split_fixed():", "def test_split_fixed():\n    os=other"),
        (CLIENT, "def test_split_fixed():", "def test_split_fixed():\n    __file__='somewhere'"),
        (CLIENT, "def test_split_fixed():", "def test_split_fixed():\n    yield"),
        (CLIENT, "import os", "import wrong as os"),
        (CLIENT, "import shutil", "import other as shutil"),
        (CLIENT, "import pathlib", "import pathlib\n__file__='somewhere'"),
        (
            CLIENT,
            "shutil.rmtree(output_dir, ignore_errors=True)",
            "shutil.rmtree(input_dir, ignore_errors=True)",
        ),
        (CLIENT, '"output"', '"imgs"'),
        (CLIENT, '"imgs"', '"../imgs"'),
        (CLIENT, "fixed=(2, 2)", "fixed=other"),
        (CLIENT, "fixed=(2, 2)", "fixed=(2, 2), **options"),
        (INIT, "from .split import *", "from .split import *\nfrom .other import fixed"),
        (INIT, "from .split import *", "from .split import *\ndef __getattr__(name): return name"),
        (MODULE, "use_tqdm = False", "use_tqdm = False\n    fixed=other"),
        (MODULE, "from tqdm import tqdm", "from somewhere import fixed"),
        (MODULE, "except ImportError:", "except Exception:"),
        (MODULE, "def fixed(", "fixed=other\ndef fixed("),
        (MODULE, "def fixed(", "__all__=['ratio']\ndef fixed("),
    ],
)
def test_uncertain_path_declines(api, pair, path, old, new):
    snap = pair.head
    assert old in snap.files[path]
    snap.files[path] = snap.files[path].replace(old, new)
    assert DIRECT not in clients(api, snap)


@pytest.mark.parametrize(
    "extra",
    ["tests/conftest.py", "os.py", "shutil/__init__.py", "tqdm.py", "pytest.py", "splitfolders.py"],
)
def test_shadow_or_hook(api, pair, extra):
    pair.base.files[extra] = "pass"
    assert DIRECT not in clients(api, pair.base)


def test_explicit_alias(api, pair):
    snap = pair.base
    snap.files[INIT] = "from .split import fixed as exported\n"
    snap.files[CLIENT] = snap.files[CLIENT].replace(
        "from splitfolders import fixed, ratio", "from splitfolders import exported as fixed"
    )
    assert clients(api, snap)[DIRECT]["target"] == MODULE + "::fixed"


def test_bound_work(api, pair):
    assert not api.bindings(pair.head, HELPER, {str(i) for i in range(500)})
    pair.head.files["extra.py"] = "pass\n" * 30000
    assert not clients(api, pair.head)


@pytest.mark.parametrize(
    "path,old,new",
    [
        (CLIENT, "import pytest", "import pytest\nimport cleanup"),
        (CLIENT, "import os", "import os, cleanup"),
        (CLIENT, "fixed=(2, 2)", "fixed=b'xx'"),
        (CLIENT, "fixed=(2, 2)", "fixed=1e999"),
        (INIT, "from .split import *", "from .split import *\nfrom . import cleanup"),
        (INIT, "from .split import *", "import cleanup\nfrom .split import *"),
        (INIT, "from .split import *", "from .split import *\nfrom .cleanup import value"),
    ],
)
def test_unknown_initialization_or_nonportable_literal(api, pair, path, old, new):
    pair.base.files["cleanup.py"] = "import shutil\nshutil.rmtree('tests/imgs')"
    pair.base.files["splitfolders/cleanup.py"] = pair.base.files["cleanup.py"]
    pair.base.files[path] = pair.base.files[path].replace(old, new)
    assert DIRECT not in clients(api, pair.base)


def test_renamed_progress_flag_and_guarded_collision(api, pair):
    s = pair.head
    s.files[MODULE] = s.files[MODULE].replace("use_tqdm", "show_progress")
    assert clients(api, s)[DIRECT]["target"] == MODULE + "::fixed"
    s.files[MODULE] = s.files[MODULE].replace("show_progress", "fixed")
    assert DIRECT not in clients(api, s)

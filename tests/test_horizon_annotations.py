import copy
import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import horizon_annotations

    return horizon_annotations


SID = "tests/test_work.py::test_store"
TARGET = "src/books/io.py::save"


def author():
    return AnalysisRequest.model_validate(
        {
            k: dict(
                files={
                    "src/books/__init__.py": "from .io import save\n",
                    "src/books/io.py": "from __future__ import annotations\nfrom typing import "
                    + name
                    + "\n"
                    "def save(data: " + annotation + "):\n    return 2\n",
                    "tests/test_work.py": "import books as inventory\n"
                    "def test_store():\n"
                    "    inventory.save(None)\n"
                    "",
                }
            )
            for k, name, annotation in (
                ("base", "BinaryIO", "BinaryIO"),
                ("head", "IO", "IO[bytes]"),
            )
        }
    )


def test_annotation_cut(api):
    pair = author()
    row = api.prove(pair, SID, TARGET)
    assert row["action"] == "remove"
    api.verify(pair, SID, TARGET, row)
    corrupt = copy.deepcopy(row)
    corrupt["after"]["providers"].pop()
    with pytest.raises(ValueError):
        api.verify(pair, SID, TARGET, corrupt)


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "path,text",
    [
        ("tests/test_work.py", "other = inventory.save\n"),
        ("tests/test_work.py", "print(inventory.save.__annotations__)\n"),
        ("tests/test_work.py", "import typing\ntyping.get_type_hints(inventory.save)\n"),
        ("tests/test_work.py", "inspect(inventory)\n"),
        ("tests/test_work.py", "from books.io import *\n"),
        ("tests/test_work.py", "other = '{0.__annotations__}'.format(inventory.save)\n"),
        ("tests/conftest.py", "pass\n"),
        ("src/books/io.py", "IO = str\n"),
        ("src/books/io.py", "memo = save\n"),
        ("src/books/io.py", "def __getattr__(name): return save\n"),
        ("src/typing.py", "pass\n"),
    ],
)
def test_no_escape(api, side, path, text):
    pair = author()
    for rev in [pair.base, pair.head] if side == "base" else [pair.head]:
        rev.files[path] = rev.files.get(path, "") + text
    assert api.prove(pair, SID, TARGET) is None


@pytest.mark.parametrize(
    "path,target",
    [
        ("postponed-imports-v1/tomli_load", "src/tomli/_parser.py::load"),
        ("annotation-impact-v1/holdout/tomli_io", "src/tomli_w/_writer.py::dump"),
    ],
)
def test_repositories(api, path, target):
    data = json.loads(
        (Path(__file__).resolve().parents[1] / "datasets" / (path + ".json")).read_bytes()
    )
    pair = AnalysisRequest.model_validate(data["inputs"])
    for sid in data["discovery"]["head"]["discovered_ids"]:
        result = api.prove(pair, sid, target)
        # The sibling parser in the writer project is an external dependency.
        if "import tomli\n" in pair.head.files[sid.partition("::")[0]]:
            assert result is None
        else:
            assert result, sid
            api.verify(pair, sid, target, result)


def test_owner_work_is_local_and_all_providers_are_checked(api, monkeypatch):
    pair = author()
    for files in (pair.base.files, pair.head.files):
        files["tests/test_work.py"] += "def test_new(): inventory.save('ok')\n"
    second = "tests/test_work.py::test_new"
    ctx = api.Context(pair)
    audit = api.Context(pair)
    calls = []
    original = api.scan

    def counted(*args):
        calls.append(args[1])
        return original(*args)

    monkeypatch.setattr(api, "scan", counted)
    for key in (SID, second):
        ctx.begin()
        audit.begin()
        row = api.attempt(ctx, key, TARGET)
        api.validate(audit, key, TARGET, row)
        assert row["before"]["steps"][0]["symbol"] == key
    # Two revisions, separately indexed for production of a claim and its verification.
    assert calls.count("tests/test_work.py") == 4
    row["after"]["providers"].pop()
    with pytest.raises(ValueError):
        api.validate(audit, second, TARGET, row)
    pair.head.files["tests/test_work.py"] += "print(inventory.save.__annotations__)\n"
    assert api.prove(pair, second, TARGET) is None

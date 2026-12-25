"""Fixture contents come only from authenticated Git objects. No path is opened."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_batch.py"
PROVIDER = "cucco/batch.py"
DIR = "tests/files/batch"
ONE = DIR + "/batch_one_line"
NESTED = DIR + "/subdirectory/batch_four_lines"
DIRECT = CLIENT + "::TestConfig.test_process_file"
MANY = DIRECT + "s"
TARGET = "cucco/cucco.py::Cucco.normalize"
BINDING = dict(
    parameter="batch",
    batch=PROVIDER + "::Batch",
    attribute="_cucco",
    config_attribute="_config",
    logger_attribute="_logger",
    receiver="cucco/cucco.py::Cucco",
)


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import batch_paths

    return batch_paths


@pytest.fixture
def record():
    return json.loads((ROOT / "datasets/package-dispatch-v1/screen/pkg_cucco.json").read_bytes())


def proof(api, record, sid, *, only=None, change=None, side="base"):
    snapshot = AnalysisRequest.model_validate(record["inputs"])
    values = api.authenticate(snapshot, record)[side]
    if only is not None:
        values = tuple(x for x in values if x.path in only)
    files = getattr(snapshot, side).files
    if change:
        path, old, new = change
        assert old in files[path]
        files[path] = files[path].replace(old, new, 1)
    return api.trace(files, sid, BINDING, TARGET, values)


@pytest.mark.parametrize("side", ["base", "head"])
def test_direct_and_existential_directory(api, record, side):
    for sid in (DIRECT, MANY):
        row = proof(api, record, sid, side=side)
        assert row["file"]["path"] == ONE
        assert row["file"]["blob"] == "827aec2a4cc912ba723da9caee32e2a45c2d5e73"
        assert row["file"]["line"] == 1
        assert row["mode"] == ("direct" if sid == DIRECT else "directory")
        assert row["calls"][-1]["target"] == TARGET
        assert row["yield"] == [PROVIDER, 50, 50]
        assert row["consume"] == [PROVIDER, 93, 94]
    assert proof(api, record, MANY, only={DIR + "/batch_two_lines"})["file"]["path"].endswith(
        "two_lines"
    )


@pytest.mark.parametrize("sid", [DIRECT, MANY])
def test_missing_or_nested_fixture(api, record, sid):
    assert not proof(api, record, sid, only=set())
    assert not proof(api, record, sid, only={NESTED})
    if sid == MANY:
        result = proof(
            api,
            record,
            sid,
            only={NESTED},
            change=(
                CLIENT,
                "batch.process_files(BATCH_PATH, False)",
                "batch.process_files(BATCH_PATH, True)",
            ),
        )
        assert result["recursive"] is True


@pytest.mark.parametrize(
    "case", ["content", "commit", "tree", "source", "mode", "size", "oversize", "add"]
)
def test_provenance_failures(api, record, case):
    pair = AnalysisRequest.model_validate(record["inputs"])
    data = record["review_data"]["head"]
    revision = record["revisions"]["head"]
    tree = revision["receipt"]["tree"]
    entry = next(x for x in tree["tree"] if x["path"] == ONE)
    if case == "content":
        data[ONE] = ""
    elif case == "commit":
        revision["raw_commit_base64"] = record["revisions"]["base"]["raw_commit_base64"]
    elif case == "source":
        pair.base.files[CLIENT] += "\n"
    elif case == "tree":
        tree["truncated"] = True
    elif case == "size":
        entry["size"] += 1
    elif case == "mode":
        entry["mode"] = "120000"
    elif case == "oversize":
        data[ONE] = "x" * 33000
    else:
        data["../absent"] = "a"
    with pytest.raises(ValueError):
        api.authenticate(pair, record)


def test_empty_and_suffix(api):
    from codeimpact.real_evaluate import blob_hash

    for name, content in [(ONE, ""), (ONE + ".out", "data"), (NESTED, "true")]:
        entry = dict(
            path=name,
            type="blob",
            mode="100644",
            sha=blob_hash(content.encode()),
            size=len(content),
        )
        files = api.inventory({name: content}, [entry], "c", "t")
        assert api.choose(files, DIR, False, ".out") is None


@pytest.mark.parametrize(
    "sid,change",
    [
        (DIRECT, (PROVIDER, "for line in lines_generator(path):", "for line in []:")),
        (DIRECT, (PROVIDER, "yield line", "return line")),
        (
            DIRECT,
            (PROVIDER, "self._cucco.normalize(line)", "self._cucco.remove_accent_marks(line)"),
        ),
        (DIRECT, (PROVIDER, "_cucco.normalize(line)", "_cucco.normalize(line, [])")),
        (DIRECT, (PROVIDER, "open(output_path, 'w')", "open(path, 'w')")),
        (
            DIRECT,
            (
                PROVIDER,
                "for line in lines_generator(path):",
                "for line in lines_generator(output_path):",
            ),
        ),
        (
            DIRECT,
            (CLIENT, "batch._process_file(", "batch._cucco = other\n        batch._process_file("),
        ),
        (
            DIRECT,
            (
                CLIENT,
                "'%s/batch_one_line' % BATCH_PATH)\n        assert os",
                "'%s/../batch_one_line' % BATCH_PATH)\n        assert os",
            ),
        ),
        (
            DIRECT,
            (
                CLIENT,
                "if file.endswith(BATCH_EXTENSION):",
                "if not file.endswith(BATCH_EXTENSION):",
            ),
        ),
        (
            MANY,
            (
                PROVIDER,
                "if not file.endswith(BATCH_EXTENSION):\n                self._process_file",
                "if file.endswith(BATCH_EXTENSION):\n                self._process_file",
            ),
        ),
        (
            MANY,
            (
                PROVIDER,
                "for (path, file) in files_generator(path, recursive):",
                "for (path,file) in []:",
            ),
        ),
        (MANY, (PROVIDER, "import os", "import os\nos = fake")),
        (MANY, (PROVIDER, "if (os.path.isfile", "if (not os.path.isfile")),
        (MANY, (PROVIDER, "yield (path, file)", "return (path,file)")),
        (
            MANY,
            (PROVIDER, "self._process_file(os.path.join(path, file))", "self._process_file(file)"),
        ),
        (
            MANY,
            (
                CLIENT,
                "batch.process_files(BATCH_PATH, False)",
                "batch.process_files(BATCH_PATH, flag)",
            ),
        ),
    ],
)
def test_disconnected_or_ambiguous(api, record, sid, change):
    assert not proof(api, record, sid, change=change)


def test_helper_and_watchers_do_not_invoke_the_pipeline(api, record):
    for name in [
        "test_files_generator",
        "test_lines_generator",
        "test_watch",
        "test_watch_recursive",
    ]:
        assert not proof(api, record, CLIENT + "::TestConfig." + name)


@pytest.mark.parametrize(
    "sid,change",
    [
        (DIRECT, (PROVIDER, "if self._config.verbose:", "if self._missing.verbose:")),
        (DIRECT, (PROVIDER, "self._logger.info(", "self._cucco.info(")),
        (
            DIRECT,
            (
                CLIENT,
                "class TestConfig",
                "open('tests/files/batch/batch_one_line','w')\nclass TestConfig",
            ),
        ),
        (
            DIRECT,
            (PROVIDER, "if self._config.debug:", "yield None\n        if self._config.debug:"),
        ),
        (
            MANY,
            (
                PROVIDER,
                "self._logger.info('Processing files",
                "self._unbound.info('Processing files",
            ),
        ),
        (MANY, (CLIENT, "'tests/files/watch'", "'tests/files'")),
        (MANY, (PROVIDER, "import os", "import os\nopen = replacement")),
        (MANY, (PROVIDER, "import os", "import os\nos.listdir = replacement")),
        (
            DIRECT,
            (
                CLIENT,
                "batch._process_file('%s/batch_one_line' % BATCH_PATH)",
                "batch._process_file('%s/batch_one_line' % BATCH_PATH)\n        BATCH_PATH = None",
            ),
        ),
    ],
)
def test_environment_and_file_side_effects(api, record, sid, change):
    assert not proof(api, record, sid, change=change)


def test_output_directory_collision(api):
    from codeimpact.real_evaluate import blob_hash

    entry = dict(path=ONE, type="blob", mode="100644", sha=blob_hash(b"example"), size=7)
    directory = dict(path=ONE + ".out", type="tree", mode="040000", sha="a" * 40, size=None)
    files = api.inventory({ONE: "example"}, [entry, directory], "c", "t")
    assert api.choose(files, DIR, False, ".out") is None

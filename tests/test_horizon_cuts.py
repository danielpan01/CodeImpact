"""All negative inference here starts from a bilateral positive graph witness."""

import copy
import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import horizon_cut

    return horizon_cut


def source():
    data = json.loads((ROOT / "datasets/atlas-v1/screen/atlas_keys.json").read_bytes())
    return AnalysisRequest.model_validate(data["inputs"])


FILE = "tests/test_convert_keys.py"
MODULE = "animal_case/convert.py"
BASE = FILE + "::ConvertKeysTest.test_"
TARGET = MODULE + "::keys_to_camel_case"
NAMES = ["convert_dict_keys_to_camel_case", "invalid_option_parse_keys"]


@pytest.mark.parametrize("name", NAMES)
def test_cut_and_all_routes(api, name):
    pair = source()
    row = api.prove(pair, BASE + name, TARGET)
    assert row and row["action"] == "remove"
    assert len(row["before"]["operations"]) == 2
    api.verify(pair, BASE + name, TARGET, row)
    for side in ("before", "after"):
        forged = copy.deepcopy(row)
        forged[side]["operations"].popitem()
        with pytest.raises(ValueError):
            api.verify(pair, BASE + name, TARGET, forged)


@pytest.mark.parametrize("key", ["base", "head"])
@pytest.mark.parametrize(
    "path,old,new",
    [
        (FILE, "def setUp(self):", "def setUp(self):\n        parse_keys({})"),
        (FILE, "import unittest", "import unittest\nimport side"),
        (FILE, "type='camel'", "types='camel'"),
        (FILE, "type='camel'", "bad=other()"),
        (FILE, "type='camel'", "**kwargs"),
        (MODULE, "import re", "import re\nregister()"),
        (MODULE, "import re", "import re\nfrom other import *"),
        (MODULE, "data, types=", "data=other(), types="),
        (MODULE, "def parse_keys", "@wrapper\ndef parse_keys"),
        (
            FILE,
            "converted = parse_keys(self._snake_case_dict",
            "parse_keys({})\n        converted = parse_keys(self._snake_case_dict",
        ),
        (
            FILE,
            "def test_convert_dict_keys_to_camel_case",
            "def tearDown(self): parse_keys({})\n    def test_convert_dict_keys_to_camel_case",
        ),
    ],
)
def test_unclosed(api, key, path, old, new):
    pair = source()
    files = getattr(pair, key).files
    assert old in files[path]
    files[path] = files[path].replace(old, new)
    assert api.prove(pair, BASE + NAMES[0], TARGET) is None


@pytest.mark.parametrize(
    "condition",
    [
        "if unknown:",
        "if types in ('snake','camel'):",
        "if types not in ('invalid',):",
        "if isinstance(data, X):",
    ],
)
def test_guard_alone_cannot_clear(api, condition):
    pair = source()
    for side in (pair.base, pair.head):
        side.files[MODULE] = side.files[MODULE].replace(
            "if types not in ('snake', 'camel'):", condition
        )
    assert api.prove(pair, BASE + NAMES[1], TARGET) is None


def test_valid_caller_retained(api):
    assert api.prove(source(), BASE + "convert_dict_keys_to_snake_case", TARGET) is None

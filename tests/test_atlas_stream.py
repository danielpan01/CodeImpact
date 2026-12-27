import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def streams(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import atlas_stream

    return atlas_stream


def ask(api, call, body="yield from tokens()", provider="yield 41", start="", test_import=""):
    files = {
        "series.py": f"def tokens():\n {provider}\n\ndef read():\n {body}\n",
        "test_series.py": test_import
        + "from series import read as active\ndef test_queue():\n "
        + start
        + call
        + "\n",
    }
    c = api.Context(
        AnalysisRequest.model_validate(
            {
                k: dict(files={p: s.replace("41", r) for p, s in files.items()})
                for k, r in [("base", "41"), ("head", "83")]
            }
        )
    )
    return api.source(c, "test_series.py::test_queue", "series.py::tokens")


@pytest.mark.parametrize(
    "use",
    [
        "next(active())",
        "for item in active(): pass",
        "[n for n in active()]",
        "assert next(active())",
    ],
)
def test_first_item(streams, use):
    r = ask(streams, use)
    assert r["action"] == "add" and not r["assumptions"]


@pytest.mark.parametrize(
    "use,body",
    [
        ("active()", "yield from tokens()"),
        ("next(active())", "return\n yield from tokens()"),
        ("next(active())", "yield 3\n yield from tokens()"),
        ("next(active())", "if ok: yield from tokens()"),
        ("next(active())", "yield tokens()"),
        ("next(active())", "raise ValueError\n yield from tokens()"),
        ("next(other())", "yield from tokens()"),
        ("list(active())[:0]", "yield from tokens()"),
        ("next(active())", "yield from read()"),
        ("next(active())", "yield from []"),
        ("assert False and next(active())", "yield from tokens()"),
    ],
)
def test_no_first_witness(streams, use, body):
    assert ask(streams, use, body)["action"] == "retain"


@pytest.mark.parametrize("count", [1, 3])
def test_positive_slice(streams, count):
    assert (
        ask(
            streams,
            f"next(islice(active(), {count}))",
            test_import="from itertools import islice\n",
        )["action"]
        == "add"
    )


@pytest.mark.parametrize("count", [0, -1, "n", "False", "2.0", "2**999"])
def test_unproven_or_empty_slice(streams, count):
    assert (
        ask(
            streams,
            f"next(islice(active(), {count}))",
            test_import="from itertools import islice\n",
        )["action"]
        == "retain"
    )


def test_prior_end(streams):
    assert ask(streams, "next(active())", start="raise ValueError\n ")["action"] == "retain"


TEST = "tests/test_download.py::TestDownload.test_download_from_query"
LEAF = "arxiv/__init__.py::Client.__try_parse_feed"


def first(streams, update=None):
    from scripts.atlas_framework import prove

    d = json.loads((ROOT / "datasets/lifecycle-flow-v1/screen/life_feed.json").read_bytes())
    pair = AnalysisRequest.model_validate(d["inputs"])
    if update:
        p, a, b = update
        assert a in pair.base.files[p]
        pair.base.files[p] = pair.base.files[p].replace(a, b, 1)
    return prove(
        streams.Context(pair, d["review_data"], None if update else d["revisions"]),
        TEST,
        LEAF,
        "generator",
    )


def test_header_before_response(streams):
    observed = first(streams)
    assert observed["action"] == "add" and observed["assumptions"] == ["session-first-v1"]
    assert observed["before"]["expression"][0] == 692


@pytest.mark.parametrize(
    "a,b",
    [
        ("requests.Session()", "make_session()"),
        ("self._last_request_dt = None", "self._last_request_dt = now"),
        ("return itertools.islice(self._results(search, offset), limit)", "return iter(())"),
        (
            "return itertools.islice(self._results(search, offset), limit)",
            "return itertools.islice(self._results(search, offset), 0)",
        ),
        ("limit = search.max_results", "limit = 1 / 0\n        limit = search.max_results"),
        ("self._session.get(url", "other.get(url"),
        ("query_url_format = ", "query_url_format = compute() or "),
        ("url_args = search._url_args()", "url_args = {}"),
        ("feed = self._parse_feed(page_url, first_page=True)", "yield None"),
        ("return Client().results(self, offset=offset)", "return []"),
        (
            "class Client(object):",
            "class Client(object):\n    def __getattr__(self, key): return other",
        ),
        ("import requests", "import requests\nrequests = different"),
    ],
)
def test_no_external_witness(streams, a, b):
    assert first(streams, ("arxiv/__init__.py", a, b))["action"] == "retain"


@pytest.mark.parametrize("other", ["", "transform", "list", "iter"])
def test_consumption_requires_known_driver(streams, other):
    assert (
        first(streams, ("tests/test_download.py", "= next(", "= " + other + "("))["action"]
        == "retain"
    )


def test_verify_two_file_receipt(streams):
    from codeimpact.real_evaluate import blob_hash

    pair = AnalysisRequest.model_validate(
        {
            k: dict(
                files={
                    "reports.py": f"def emit():\n yield {v}\n",
                    "test_reports.py": "from reports import emit\ndef test_emit(): next(emit())\n",
                }
            )
            for k, v in (("base", 1), ("head", 2))
        }
    )

    def tree(files):
        rows = [
            dict(path=p, size=len(s), mode="100644", type="blob", sha=blob_hash(s.encode()))
            for p, s in files.items()
        ]
        return dict(
            receipt=dict(
                commit=dict(tree=dict(sha="tree")),
                tree=dict(sha="tree", truncated=False, tree=rows),
            )
        )

    receipts = {k: tree(getattr(pair, k).files) for k in ("base", "head")}
    args = ("test_reports.py::test_emit", "reports.py::emit")
    assert streams.source(streams.Context(pair, revisions=receipts), *args)["action"] == "add"
    receipts["base"]["receipt"]["tree"]["truncated"] = True
    assert streams.source(streams.Context(pair, revisions=receipts), *args)["action"] == "retain"

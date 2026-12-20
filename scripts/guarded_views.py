"""Split the existing pair at a binding-preserving intermediate source."""

import ast

from codeimpact.real_evaluate import require
from scripts.search_annotation_impact import signatures

PATH = "src/humanize/time.py"
HELPER = "_date_and_delta"
FIRST_PICK = "tests/test_time.py::test_date_and_delta"


def projections(pair, labels):
    middle = pair.base.model_copy(deep=True)
    lines = middle.files[PATH].splitlines(keepends=True)
    require(
        lines[13].strip() == "from typing import Any"
        and "".join(lines[64:67]).count("typing.Any") == 3,
        "Old binding drift",
    )
    lines[64:67] = [line.replace("typing.Any", "Any") for line in lines[64:67]]
    middle.files[PATH] = "".join(lines)
    a, b, c = [signatures(ast.parse(x.files[PATH]))[HELPER] for x in (pair.base, middle, pair.head)]
    require(
        a[0] != b[0] == c[0]
        and a[1] == b[1] == c[1]
        and a[2] == b[2] == [65, 87]
        and c[2] == [67, 87],
        "Projection changes the executable function",
    )
    require(all(not r["direct_edit"] for r in labels.values()), "Test edit in projections")
    for key, base, head in (("annotation", pair.base, middle), ("companions", middle, pair.head)):
        request = pair.model_copy(
            deep=True,
            update=dict(
                label="humanize_" + key,
                base=base.model_copy(deep=True),
                head=head.model_copy(deep=True),
            ),
        )
        records = (
            labels
            if key == "companions"
            else {
                sid: {
                    **row,
                    "label": "unaffected",
                    "rationale": "Only Any spelling changes. No test reads the header.",
                }
                for sid, row in labels.items()
            }
        )
        yield request, records

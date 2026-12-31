"""Live protocol on authored source, with no access to the new review pack."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import compass_live  # noqa: E402


def inputs():
    b = {
        "tools.py": "def display():\n    return 0\n",
        "test_tools.py": "from tools import display\n\ndef test_sum():\n    assert display()==1\n",
    }
    return dict(base=b, head=b | {"tools.py": b["tools.py"].replace("0", "1")}, capture=None)


def test_live_survives_order_and_checks_all_arms():
    one = compass_live.predict(inputs())
    two = compass_live.predict(inputs(), reverse=True, optimized=True)
    assert one == two
    assert one["decisions"]["orders"]["combined"] == ["test_tools.py::test_sum"]
    with pytest.raises(ValueError):
        compass_live.predict(inputs() | {"answers": []})

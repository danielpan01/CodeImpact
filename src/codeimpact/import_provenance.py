"""Narrow source-identity evidence for an otherwise omitted eager import."""

from collections.abc import Iterable
from pathlib import PurePosixPath

VENDOR = "identify/vendor"
# Git hashes the names, modes and blobs of the empty initializer and literal data module.
VENDOR_TREE = "85924bf2dee1ed7ffa7f2c0b8a746e6429ee1e20"
VendorTrees = tuple[str | None, str | None]


def import_data_tree_id(entries: Iterable[tuple[str, str, str]]) -> str | None:
    """An omitted data package may be certified by its pinned Git objects.

    Check the entire subtree and project collection configuration. Symlinked
    Python, extra pytest configuration and native import hooks remain opaque.
    """
    expected = {
        VENDOR: ("040000", VENDOR_TREE),
        "identify/vendor/__init__.py": ("100644", "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"),
        "identify/vendor/licenses.py": ("100644", "14ebfb3ea35e1cc3ff0ff401d91c0d32e99922a6"),
        "setup.cfg": ("100644", "9455e5876953bff151b97139b9d734db5da6bcaf"),
        "tox.ini": ("100644", "0e96bcaafc4e479f239e6c75a11c6969ac87c6d6"),
        "requirements-dev.txt": ("100644", "0c5a37eb0adeb312718e533d0a4fbcbea6880056"),
    }
    found = {}
    for path, mode, sha in entries:
        if path in expected:
            found[path] = (mode, sha)
        elif (
            path.startswith("identify/vendor/")
            or PurePosixPath(path).name
            in {
                "pytest.ini",
                ".pytest.ini",
                "pyproject.toml",
                "pytest.toml",
                ".pytest.toml",
                "conftest.py",
                "setup.cfg",
                "tox.ini",
            }
            or path.endswith((".so", ".pyd", ".pth", ".pyc", ".pyo"))
            or (mode in {"120000", "160000"} and path != ".activate.sh")
        ):
            return None
    return found[VENDOR][1] if found == expected else None

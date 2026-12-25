"""Optional bare mirror replay for the HTTP source screen.

Discovery can reject duplicate test names before it returns a count. This
adapter can prove only a review-size exclusion. It never admits a lead.
The ordinary frozen input reader and the analyzer do not use this module.
"""

import argparse
import ast
import json
from pathlib import Path
from unittest.mock import patch

from scripts import http_screen
from scripts.search_async_dispatch import tests as definitions


def ordinary_test_count(files):
    """Count distinct test_* IDs, a lower bound independent of special discovery rules."""
    ids = set()

    def visit(path, body, prefix=""):
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = prefix + node.name
                if not isinstance(node, ast.ClassDef) and node.name.startswith("test_"):
                    ids.add(f"{path}::{name}")
                visit(path, node.body, name + ".")

    for path, blob in files.items():
        if http_screen.is_test_file(path):
            visit(path, ast.parse(blob.decode()).body)
    return len(ids)


def mirror_definitions(files):
    try:
        return definitions(files)
    except ValueError as exc:
        if not str(exc).startswith("Ambiguous duplicate head test: "):
            raise
        count = ordinary_test_count(files)
        if count <= 100:
            raise
        print(f"Duplicate names with at least {count} distinct tests. Excluded by size.")
        return "review_size"


def replay(group, mirrors):
    result = http_screen.verify(group)
    # Use the original replay unmodified except for provably oversized
    # duplicate snapshots. Even those rows must equal the frozen ledger.
    with patch.object(http_screen, "definitions", mirror_definitions):
        http_screen.mirror_check(group, mirrors)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=sorted(http_screen.CAP))
    parser.add_argument("--mirrors", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(replay(args.group, args.mirrors), indent=2, sort_keys=True))

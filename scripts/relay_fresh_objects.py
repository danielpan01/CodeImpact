"""Optional source acquisition with one bounded Git object reader per bare store."""

import re
import subprocess
from collections import deque
from functools import lru_cache
from itertools import pairwise
from pathlib import PurePosixPath

from codeimpact.github import EXCLUDED_DIRS, MAX_TREE_ENTRIES
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES
from codeimpact.real_evaluate import blob_hash, require
from scripts import horizon_capture, lifecycle_screen, package_screen, semantic_screen
from scripts.evaluate_fixed_budget import read
from scripts.search_async_dispatch import tests
from scripts.search_fixture_receivers import git


def snapshot(get, tree):
    """Project exactly the Python blob and root license policy of the package screen."""
    pending = deque([("", tree)])
    license_found = False
    entries = 0
    files = {}
    total = 0
    while pending:
        prefix, tree_id = pending.popleft()
        raw = get(tree_id, "tree")
        offset = 0
        while offset < len(raw):
            entries += 1
            if entries > MAX_TREE_ENTRIES:
                return "limits"
            end = raw.index(b"\0", offset)
            mode, name = raw[offset:end].split(b" ", 1)
            oid = raw[end + 1 : end + 21].hex()
            require(len(oid) == 40 and b"/" not in name, "Malformed tree")
            offset = end + 21
            path = prefix + name.decode()
            if mode == b"40000":
                pending.append((path + "/", oid))
            elif mode in (b"100644", b"100755"):
                key = PurePosixPath(path)
                if EXCLUDED_DIRS.intersection(key.parts) or "\n" in path:
                    continue
                if key.suffix == ".py":
                    files[path] = oid
                elif len(key.parts) == 1 and key.name.upper().startswith(
                    ("LICENCE", "LICENSE", "COPYING")
                ):
                    license_found = True
    if not license_found:
        return "no_license"
    if len(files) > 300:
        return "limits"
    result = {}
    for path, oid in sorted(files.items()):
        raw = get(oid, "blob")
        total += len(raw)
        if len(raw) > MAX_FILE_BYTES or total > MAX_TOTAL_BYTES:
            return "limits"
        result[path] = raw
    return result


def _inspect(repo, pin, attempts, get):
    chain = [
        line.split()
        for line in git(
            repo, "log", "--format=%H %T", "--first-parent", "--max-count=41", pin["tip"]
        )
        .decode()
        .splitlines()
    ]
    pairs = []
    leads = 0
    head = snapshot(get, chain[0][1])
    for (new, new_tree), (old, old_tree) in pairwise(chain):
        base = snapshot(get, old_tree)
        screen = head if isinstance(head, str) else base
        if not isinstance(screen, str):
            screen = package_screen.screen(base, head)
        row = dict(head=new, head_tree=new_tree, base=old, base_tree=old_tree, screen=screen)
        pairs.append(row)
        if isinstance(screen, dict):
            leads += 1
            row["discoveries"] = [len(tests(data)) for data in (base, head)]
            if max(row["discoveries"]) <= horizon_capture.REVIEW_LIMIT:
                texts = {
                    side: {p: raw.decode() for p, raw in data.items()}
                    for side, data in (("base", base), ("head", head))
                }
                review = repo.with_suffix(f".{leads}.review")
                if not review.exists():
                    horizon_capture.store(review, texts)
                require(read(review.parent, review.name) == texts, "Source drift")
            if leads == package_screen.LEADS:
                break
        head = base
    stop = (
        "lead_limit"
        if leads == package_screen.LEADS
        else "history_limit"
        if len(pairs) == package_screen.HISTORY
        else "root"
    )
    if stop == "root":
        last = get(chain[-1][0], "commit").split(b"\n\n", 1)[0].splitlines()
        require(not any(line.startswith(b"parent ") for line in last), "Truncated history")
    record = dict(**pin, attempts=attempts, stop=stop, pairs=pairs, chain=[oid for oid, _ in chain])
    record["side_history"] = semantic_screen.side_history(repo, record)
    lifecycle_screen.history(record)
    return record


def inspect_project(repo, pin, attempts):
    """Use Git's read-only batch protocol. Verify type, length and object ID before reuse."""
    lifecycle_screen.validate_pin(pin)
    if attempts[-1] != "ok":
        return horizon_capture.inspect_project(repo, pin, attempts)
    require(
        not repo.is_symlink() and git(repo, "rev-parse", "--is-bare-repository").strip() == b"true",
        "Bare only",
    )
    args = [*horizon_capture.GIT, "--no-replace-objects", "--git-dir", str(repo)]
    with subprocess.Popen(
        [*args, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as process:

        @lru_cache(maxsize=64)
        def get(oid, kind):
            require(re.fullmatch("[0-9a-f]{40}", oid), "Invalid Git object")
            process.stdin.write(oid.encode() + b"\n")
            process.stdin.flush()
            header = process.stdout.readline(128).split()
            require(header[:2] == [oid.encode(), kind.encode()], "Unbound Git object")
            size = int(header[2])
            require(0 <= size <= MAX_TOTAL_BYTES, "Object too large for batch read")
            raw = process.stdout.read(size)
            require(
                process.stdout.read(1) == b"\n"
                and size == len(raw)
                and blob_hash(raw, kind) == oid,
                "Detached Git object",
            )
            return raw

        answer = _inspect(repo, pin, attempts, get)
        process.stdin.close()
        require(process.wait(timeout=10) == 0, "Incomplete Git read")
        return answer

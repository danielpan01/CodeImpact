"""Pin one study phase, reserve its first observation and journal every case.

A folder holds `manifest.json`, written once before any prediction, then one reservation and one
append-only journal per attempt. Digests chain each journal line to its reservation and through
it to the manifest. Only the process that reserved an attempt can extend it, so an interrupted
run is never continued. Its successor is a numbered attempt that names the reason.

python -m scripts.phase_manifest {freeze FOLDER PLAN.json | status FOLDER | verify FOLDER}
"""

import argparse
import ast
import fcntl
import hashlib
import json
import os
import platform
import re
import sys
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from importlib import metadata
from pathlib import Path, PurePosixPath
from time import time_ns
from typing import Any, BinaryIO

VERSION = "phase-manifest-v1"
ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "manifest.json"
ATTEMPT = re.compile(r"attempt-([1-9]\d*)\.jsonl?")
RULES = ("settings", "resources", "scoring")
PLAN = ("phase", "grammar", "order", "entries", "inputs", "sources", "overlap", "reviews", *RULES)

Record = dict[str, Any]
Snapshots = Mapping[str, Mapping[str, str]]


def need(condition: object, message: str) -> None:
    if not condition:
        raise ValueError(message)


def encode(value: Any) -> bytes:
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return (text + "\n").encode()


def decode(raw: bytes, where: str) -> Any:
    """Accept one spelling only, so a repeated key or an added blank is an alteration."""
    try:
        value = json.loads(raw)
    except ValueError:
        raise ValueError(f"Unreadable {where}") from None
    need(encode(value) == raw, f"Altered {where}")
    return value


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pin(data: bytes) -> Record:
    return dict(bytes=len(data), sha256=sha(data))


# Files


def content(root: Path, name: str) -> bytes:
    """Bytes of one regular file. No part of its path below the root may be a link."""
    parts = PurePosixPath(name).parts
    need(parts and "/".join(parts) == name and ".." not in parts, f"Unsafe path {name!r}")
    path = root
    for part in parts:
        path = path / part
        need(not path.is_symlink(), f"Linked path {name}")
    need(path.is_file(), f"Missing file {name}")
    return path.read_bytes()


def inventory(root: Path, names: Iterable[str]) -> Record:
    """Pin every file below the named paths. The names stay, so a file added later is noticed."""
    files: Record = {}
    paths = sorted(names)
    for name in paths:
        top = root / name
        found = [name]
        if ".." not in PurePosixPath(name).parts and top.is_dir() and not top.is_symlink():
            below = sorted(p for p in top.rglob("*") if p.is_symlink() or not p.is_dir())
            found = [p.relative_to(root).as_posix() for p in below]
        need(found, f"Empty folder {name}")
        for path in found:
            need(path not in files, f"Repeated file {path}")
            files[path] = pin(content(root, path))
    return dict(paths=paths, files=files)


def fingerprint(snapshots: Snapshots) -> Record:
    """One digest per revision over all of its paths and texts."""
    out = {}
    for side, files in sorted(snapshots.items()):
        need(files, f"Empty revision {side}")
        texts = {path: sha(text.encode()) for path, text in files.items()}
        out[side] = dict(files=len(texts), sha256=sha(encode(texts)))
    need(out, "Missing revisions")
    return out


# Code


def locate(root: Path, name: str) -> str | None:
    stem = name.replace(".", "/")
    choices = [f"{top}{stem}{tail}" for top in ("", "src/") for tail in ("/__init__.py", ".py")]
    return next((path for path in choices if (root / path).is_file()), None)


def imports(tree: ast.Module, package: str) -> Iterator[str]:
    """Dotted names that any import statement may load, those inside functions included."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            above = package.split(".")
            above = above[: len(above) - node.level + 1] if node.level else []
            stem = ".".join([*above, *([node.module] if node.module else [])])
            yield stem
            yield from (f"{stem}.{a.name}" for a in node.names)


def closure(root: Path, entries: Iterable[str]) -> tuple[Record, dict[str, str]]:
    """Pin the repository files that the entries can import and the packages that they name."""
    files: Record = {}
    outside: set[str] = set()
    pending, seen = list(entries), set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        parent, _, last = name.rpartition(".")
        if parent:
            pending.append(parent)
        path = locate(root, name)
        if path is not None:
            data = content(root, path)
            files[path] = pin(data)
            package = name if path.endswith("/__init__.py") else parent
            pending += imports(ast.parse(data), package)
        elif not parent and not any((root / top / last).is_dir() for top in ("", "src")):
            outside.add(last)
    owners = metadata.packages_distributions()
    packages = {}
    for name in sorted(outside - sys.stdlib_module_names):
        for owner in owners.get(name, ()):
            packages[owner] = metadata.version(owner)
        if name not in owners:
            packages[name] = "absent"
    return files, packages


def loaded(root: Path) -> set[str]:
    """Repository files behind the modules of this process, however they were imported."""
    out = set()
    for module in list(sys.modules.values()):
        file = getattr(module, "__file__", None)
        for path in {file, os.path.realpath(file)} if file else ():
            if Path(path).is_relative_to(root) and not Path(path).is_relative_to(sys.prefix):
                out.add(Path(path).relative_to(root).as_posix())
    return out


def interpreter() -> Record:
    return dict(
        implementation=platform.python_implementation(),
        python=platform.python_version(),
        optimize=sys.flags.optimize,
        hash_seed=os.environ.get("PYTHONHASHSEED", "random"),
    )


# Manifest


def disjoint(checks: Record, order: list[str]) -> Record:
    """Keep both sides of every overlap check, so that a reader can repeat it."""
    out = {}
    for name, check in sorted(checks.items()):
        need(set(check) == {"current", "earlier"}, f"Overlap {name}: needs current and earlier")
        current, earlier = check["current"], sorted(set(check["earlier"]))
        need(
            earlier
            and set(current) == set(order)
            and all(isinstance(keys, list) and keys for keys in current.values()),
            f"Overlap {name}: a side or a case has no identities",
        )
        counts = Counter(key for keys in current.values() for key in set(keys))
        twice = sorted(key for key, n in counts.items() if n > 1)
        need(not twice, f"Overlap {name}: repeated {twice[:3]}")
        shared = sorted(counts.keys() & set(earlier))
        need(not shared, f"Overlap {name}: seen before {shared[:3]}")
        out[name] = dict(current=current, earlier=earlier)
    return out


def freeze(folder: Path, plan: Mapping[str, Any], root: Path = ROOT) -> str:
    """Write the manifest once and return its digest. The plan names all that a result rests on."""
    given = json.loads(encode(dict(plan)))
    odd = sorted(set(PLAN) ^ given.keys())
    need(not odd, f"Plan: missing or unknown {odd}")
    empty = [k for k in PLAN if not given[k] and k not in ("overlap", "reviews")]
    need(not empty, f"Plan: empty {empty}")
    order, entries = given["order"], sorted(set(given["entries"]))
    need(all(order) and len(set(order)) == len(order), "Plan: blank or repeated case")
    need(set(given["sources"]) == set(order), "Plan: sources do not match the order")
    for name in entries:
        need(locate(root, name), f"Plan: unknown module {name}")
    settled = interpreter()
    need(settled["hash_seed"].isdigit(), "Set PYTHONHASHSEED before freezing")
    for name in (*given["inputs"], *given["reviews"]):
        inside = Path(folder).resolve().is_relative_to((root / name).resolve())
        need(not inside, f"The phase folder is inside the pinned path {name}")
    modules, packages = closure(root, entries)
    here = (path for path in loaded(root) if (root / path).is_file())
    modules |= {path: pin(content(root, path)) for path in here}
    manifest = given | dict(
        version=VERSION,
        entries=entries,
        inputs=inventory(root, given["inputs"]),
        reviews=inventory(root, given["reviews"]),
        sources={case: fingerprint(given["sources"][case]) for case in order},
        overlap=disjoint(given["overlap"], order),
        modules=modules,
        packages=packages,
        interpreter=settled,
    )
    folder.mkdir(parents=True, exist_ok=True)
    need(not folder.is_symlink() and not any(folder.iterdir()), "The phase folder is in use")
    raw = encode(manifest)
    create(folder / MANIFEST, raw)
    return sha(raw)


def load(folder: Path) -> tuple[Record, str]:
    need(not folder.is_symlink(), "Linked phase folder")
    raw = content(folder, MANIFEST)
    manifest = decode(raw, "manifest")
    need(manifest.get("version") == VERSION, "Unknown manifest version")
    return manifest, sha(raw)


def same(kind: str, pinned: Record, current: Record) -> None:
    for name in sorted(pinned.keys() | current.keys()):
        need(name in pinned, f"Unpinned {kind}: {name}")
        need(pinned[name] == current.get(name), f"Changed {kind}: {name}")


def check(manifest: Record, root: Path, *, derive: bool = True, recording: bool = False) -> None:
    """Refuse the first pinned fact that no longer holds.

    A replay may use another hash seed or patch release. A recorded observation may not, and it
    may not have loaded a repository module that the manifest does not pin.
    """
    for kind in ("inputs", "reviews"):
        same(kind, manifest[kind]["files"], inventory(root, manifest[kind]["paths"])["files"])
    files: Record = {}
    if derive:
        files, packages = closure(root, manifest["entries"])
        same("package", manifest["packages"], packages)
    rest = manifest["modules"].keys() - files.keys()
    same("module", manifest["modules"], files | {p: pin(content(root, p)) for p in rest})
    now, then = interpreter(), manifest["interpreter"]
    if recording:
        need(now == then, f"Changed interpreter: {now}")
        free = sorted(loaded(root) - manifest["modules"].keys())
        need(not free, f"Unpinned module: {free[:3]}")
    release = [(v["implementation"], v["python"].rpartition(".")[0]) for v in (now, then)]
    need(release[0] == release[1], f"Changed interpreter: {now}")


# Attempts


@dataclass
class Past:
    """What one attempt left behind. A torn tail is kept and never read as an entry."""

    reservation: bytes
    journal: bytes
    head: str
    reason: str | None = None
    entries: list[Record] = field(default_factory=list)
    torn: bool = False


@dataclass
class Attempt:
    """The right to extend one journal. It lives and ends with the process that reserved it."""

    folder: Path
    root: Path
    number: int
    manifest: Record
    held: BinaryIO
    past: Past


def create(path: Path, data: bytes) -> None:
    """Put a new file on disk before anything depends on it. An existing file is never touched."""
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    folder = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(folder)
    finally:
        os.close(folder)


def hold(folder: Path) -> BinaryIO | None:
    """Own the phase, or return None. The system lets go when the owning process ends."""
    stream = (folder / MANIFEST).open("rb")
    try:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        stream.close()
        return None
    return stream


def link(past: list[Past]) -> Record | None:
    """Tie an attempt to the exact bytes of the one before it."""
    if not past:
        return None
    last = past[-1]
    return dict(
        attempt=len(past),
        reservation=sha(last.reservation),
        journal=sha(last.journal),
        recorded=len(last.entries),
        torn=last.torn,
    )


def lines(past: Past, number: int, order: list[str]) -> None:
    """Follow the chain. Only an unfinished last line counts as an interruption."""
    *rows, tail = past.journal.split(b"\n")
    past.torn = bool(tail)
    for index, row in enumerate(rows):
        where = f"attempt {number} line {index + 1}"
        entry = decode(row + b"\n", where)
        need(isinstance(entry, dict) and "chain" in entry, f"Altered {where}")
        chain = entry.pop("chain")
        need(
            entry.keys() == {"attempt", "case", "index", "payload", "previous", "sha256", "time_ns"}
            and chain == sha(encode(entry))
            and entry["sha256"] == sha(encode(entry["payload"]))
            and entry["previous"] == past.head,
            f"Broken chain at {where}",
        )
        need(
            index < len(order)
            and (entry["attempt"], entry["index"], entry["case"]) == (number, index, order[index]),
            f"Unexpected case at {where}",
        )
        past.entries.append(entry)
        past.head = chain


def history(folder: Path, digest: str, order: list[str]) -> list[Past]:
    """Read every attempt in order. Interrupted ones are kept, inconsistent ones are refused."""
    names = {p.name for p in folder.iterdir()} - {MANIFEST}
    numbers = set()
    for name in sorted(names):
        match = ATTEMPT.fullmatch(name)
        need(match, f"Unexpected file {name}")
        numbers.add(int(match[1]) if match else 0)
    past: list[Past] = []
    for number in range(1, len(numbers) + 1):
        need(not past or len(past[-1].entries) < len(order), "Attempt after a complete one")
        name = f"attempt-{number}.json"
        journal = content(folder, name + "l")
        raw = content(folder, name) if name in names else b""
        row = Past(raw, journal, sha(raw))
        if raw.endswith(b"\n"):
            claim = decode(raw, f"reservation {number}")
            row.reason = claim.pop("reason", None)
            need(claim.pop("manifest", None) == digest, f"Stale reservation {number}")
            need(
                claim.keys() == {"version", "attempt", "first", "previous", "pid", "time_ns"}
                and (claim["version"], claim["attempt"]) == (VERSION, number)
                and claim["first"] is (number == 1)
                and bool(row.reason) is (number > 1),
                f"Altered reservation {number}",
            )
            need(claim["previous"] == link(past), f"Reservation {number} hides an earlier change")
            lines(row, number, order)
        else:
            need(not row.journal, f"Unreadable reservation {number}")
            row.torn = True
        past.append(row)
    return past


def reserve(folder: Path, reason: str | None = None, root: Path = ROOT) -> Attempt:
    """Claim the next attempt before any prediction. Only the first one needs no reason."""
    manifest, digest = load(folder)
    check(manifest, root, recording=True)
    held = hold(folder)
    if held is None:
        raise ValueError("An attempt is still running")
    try:
        past = history(folder, digest, manifest["order"])
        number = len(past) + 1
        if past:
            need(len(past[-1].entries) < len(manifest["order"]), "The observation is complete")
            need(reason and reason.strip(), "Name the reason for another attempt")
        else:
            need(reason is None, "The first attempt has nothing to explain")
        claim = dict(
            version=VERSION,
            attempt=number,
            first=number == 1,
            manifest=digest,
            previous=link(past),
            reason=reason,
            pid=os.getpid(),
            time_ns=time_ns(),
        )
        raw = encode(claim)
        # The journal comes first, so a reservation without one means that evidence was removed.
        create(folder / f"attempt-{number}.jsonl", b"")
        create(folder / f"attempt-{number}.json", raw)
    except BaseException:
        held.close()
        raise
    return Attempt(folder, root, number, manifest, held, Past(raw, b"", sha(raw), reason))


def record(attempt: Attempt, case: str, payload: Any, sources: Snapshots) -> str:
    """Append the prediction for the next case and return the new head of the chain."""
    order, past = attempt.manifest["order"], attempt.past
    index = len(past.entries)
    need(not attempt.held.closed and index < len(order), "The attempt has ended")
    need(case == order[index], f"Expected {order[index]}, not {case}")
    name = f"attempt-{attempt.number}.json"
    need(
        load(attempt.folder)[0] == attempt.manifest
        and content(attempt.folder, name) == past.reservation
        and content(attempt.folder, name + "l") == past.journal,
        "The phase folder changed during the attempt",
    )
    check(attempt.manifest, attempt.root, derive=False, recording=True)
    need(fingerprint(sources) == attempt.manifest["sources"][case], f"Changed source: {case}")
    entry = dict(
        attempt=attempt.number,
        case=case,
        index=index,
        payload=payload,
        previous=past.head,
        sha256=sha(encode(payload)),
        time_ns=time_ns(),
    )
    chain = sha(encode(entry))
    raw = encode(entry | dict(chain=chain))
    with (attempt.folder / (name + "l")).open("ab") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    past.journal += raw
    past.entries.append(entry)
    past.head = chain
    if index + 1 == len(order):
        attempt.held.close()
    return chain


def verify(folder: Path, root: Path = ROOT) -> Record:
    """Return the one complete observation with every pin and link checked, or refuse.

    The head commits to all bytes before it. Only a copy of it outside the folder can expose a
    folder that was rebuilt as a whole.
    """
    manifest, digest = load(folder)
    check(manifest, root)
    past = history(folder, digest, manifest["order"])
    need(past, "No attempt was reserved")
    last = past[-1]
    total = len(manifest["order"])
    need(len(last.entries) == total and not last.torn, f"Only {len(last.entries)} of {total} cases")
    seen = {e["case"]: e["sha256"] for e in last.entries}
    for number, row in enumerate(past[:-1], 1):
        for e in row.entries:
            need(e["sha256"] == seen[e["case"]], f"Attempt {number} disagrees on {e['case']}")
    return dict(
        phase=manifest["phase"],
        manifest=digest,
        attempt=len(past),
        first=len(past) == 1,
        reasons=[row.reason for row in past[1:]],
        head=last.head,
        cases={e["case"]: e["payload"] for e in last.entries},
    )


def status(folder: Path, root: Path = ROOT) -> Record:
    """Describe a phase without touching it. A broken rule is named, never repaired."""
    out: Record = dict(state="absent", attempt=0, recorded=0, total=0, torn=False, problem=None)
    if not folder.is_symlink() and not (folder / MANIFEST).exists():
        return out
    try:
        manifest, digest = load(folder)
        out.update(state="frozen", manifest=digest, total=len(manifest["order"]))
        past = history(folder, digest, manifest["order"])
        if past:
            last = past[-1]
            out.update(attempt=len(past), recorded=len(last.entries))
            out.update(torn=last.torn, head=last.head)
            held = hold(folder)
            done = out["recorded"] == out["total"] and not last.torn
            out["state"] = "complete" if done else "interrupted" if held else "running"
            if held:
                held.close()
        if out["state"] == "complete":
            verify(folder, root)
        else:
            check(manifest, root)
    except (OSError, ValueError, SyntaxError) as e:
        out.update(state="refused", problem=str(e))
    return out


def captured(root: Path, name: str) -> Record:
    """Snapshots of one saved source capture."""
    saved = json.loads(content(root, name))["inputs"]
    return {side: saved[side]["files"] for side in ("base", "head")}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "status", "verify"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("plan", type=Path, nargs="?", help="JSON. Its sources name capture files")
    args = parser.parse_args()
    try:
        if args.action == "freeze":
            need(args.plan, "Name the plan")
            plan = json.loads(args.plan.read_bytes())
            plan["sources"] = {case: captured(ROOT, name) for case, name in plan["sources"].items()}
            out: Record = dict(state="frozen", manifest=freeze(args.folder, plan))
        elif args.action == "status":
            out = status(args.folder)
        else:
            out = verify(args.folder)
            out["cases"] = len(out["cases"])
    except (OSError, ValueError, SyntaxError) as e:
        raise SystemExit(f"Refused: {e}") from None
    print(json.dumps(out, sort_keys=True, indent=2))
    raise SystemExit(1 if out.get("problem") else 0)


if __name__ == "__main__":
    main()

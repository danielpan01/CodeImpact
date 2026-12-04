"""Run the verified historical CodeImpact package in a separate interpreter."""

import hashlib
import json
import sys
from pathlib import Path

import codeimpact


def main():
    # Import just the trusted archived file. Leave all other package lookups
    # on their original paths, including dependencies with lazy analyzer imports.
    source = Path(__file__).with_name("analyzer.py")
    digest = "085bf7b67c0a7097bf11a3a25bebe59d0ee46b4ae02191288cf5e35bd5d04a88"
    if source.is_symlink() or hashlib.sha256(source.read_bytes()).hexdigest() != digest:
        print("Frozen analyzer bytes changed", file=sys.stderr)
        return 1
    from scripts.frozen_v8 import analyzer

    sys.modules["codeimpact.analyzer"] = analyzer
    codeimpact.analyzer = analyzer
    from scripts.evaluate_real_v8 import collect_in_frozen_engine

    try:
        result = collect_in_frozen_engine(Path(sys.argv[1]), reverse=sys.argv[2] == "reverse")
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

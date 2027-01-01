#!/usr/bin/env python3
"""unpack-plans-archive.py — read or restore the packed archived plans.

Why this exists: docs/plans/archive/ held 90 finished plan files (about 2.6 MB).
The repo is close to the Claude Code Directory's 10,000-file limit, and Gate 302
fails at 9,990 tracked files. Following the packing pattern in
scripts/visual_pack.py and the atlas md/md.pack.json, the archived plans are
stored as one pack, docs/plans/archive.pack.txt: a map of path (relative to
docs/plans/archive/) to the exact file text. Packing is lossless; every member
was sha256-checked against its original before the originals left git.

    python3 scripts/unpack-plans-archive.py --list            # member paths
    python3 scripts/unpack-plans-archive.py --print PATH      # one member to stdout
    python3 scripts/unpack-plans-archive.py --unpack [--out DIR]
                                                              # write members back (default DIR: docs/plans/archive)
    python3 scripts/unpack-plans-archive.py --verify          # pack parses and every member path stays inside the archive

The unpacked files are gitignored; the pack is the committed copy.
Stdlib only; Python 3.9-safe.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "docs" / "plans" / "archive.pack.txt"
DEFAULT_OUT = ROOT / "docs" / "plans" / "archive"


def load(pack: Path) -> dict:
    data = json.loads(pack.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in data.items()):
        raise ValueError(f"{pack}: expected a JSON object of path -> text")
    for name in data:
        p = PurePosixPath(name)
        if p.is_absolute() or ".." in p.parts or not name:
            raise ValueError(f"pack member {name!r} is not a relative path inside the archive")
    return data


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true")
    g.add_argument("--print", metavar="PATH")
    g.add_argument("--unpack", action="store_true")
    g.add_argument("--verify", action="store_true")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--pack", type=Path, default=PACK)
    a = ap.parse_args()
    try:
        members = load(a.pack)
    except (OSError, ValueError) as exc:
        print(f"unpack-plans-archive: {exc}", file=sys.stderr)
        return 1
    if a.list:
        for name in sorted(members):
            print(name)
        return 0
    if a.print is not None:
        if a.print not in members:
            print(f"unpack-plans-archive: no member {a.print!r}", file=sys.stderr)
            return 1
        sys.stdout.write(members[a.print])
        return 0
    if a.unpack:
        for name, body in members.items():
            dest = a.out / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(body, encoding="utf-8")
        print(f"unpacked {len(members)} archived plan files -> {a.out}")
        return 0
    print(f"unpack-plans-archive: OK, {len(members)} members")
    return 0


if __name__ == "__main__":
    sys.exit(main())

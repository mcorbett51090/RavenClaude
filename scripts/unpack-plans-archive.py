#!/usr/bin/env python3
"""unpack-plans-archive.py — read or restore the packed archived plans.

Why this exists: docs/plans/archive/ held 90 finished plan files (about 2.6 MB).
The repo is close to the Claude Code Directory's 10,000-file limit, and Gate 302
fails at 9,990 tracked files. Following the packing pattern in
scripts/visual_pack.py and the atlas md/md.pack.json, the archived plans are
stored as one pack, docs/plans/archive.pack.txt:

    {
      "format": "ravenclaude-archive-pack-v2",
      "sha256":  { "<member path>": "<sha256 of the member's UTF-8 bytes>" },
      "members": { "<member path>": "<exact file text>" }
    }

Member paths are relative to docs/plans/archive/. Packing is lossless; every
member was sha256-checked against its original before the originals left git,
and --verify repeats that check against the stored hashes.

    python3 scripts/unpack-plans-archive.py --list            # member paths
    python3 scripts/unpack-plans-archive.py --print PATH      # one member to stdout (bytes)
    python3 scripts/unpack-plans-archive.py --unpack [--out DIR]
                                                              # write members back (default DIR: docs/plans/archive)
    python3 scripts/unpack-plans-archive.py --verify          # paths safe, hashes match, and any
                                                              # already-unpacked copy is byte-identical
    python3 scripts/unpack-plans-archive.py --self-test       # round trip and refusal probes

Safety: member paths must be plain relative POSIX paths (no ".", "..", empty,
absolute, backslash, drive or NUL components), and no member may be a directory
prefix of another. Unpacking refuses symlinks in --out and its ancestors,
directory components under it, and destination files. Directories are opened component by component
with O_NOFOLLOW where the platform has it; each destination must stay inside
--out. Multiply-linked destinations are refused, and each file is restored via
fresh UTF-8 bytes and atomic replacement rather than truncating an existing
inode. Verification checks the same existing path components without writing.
Every error is reported as one line, never a traceback.

The unpacked files are gitignored; the pack is the committed copy.
Stdlib only; Python 3.9-safe.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import secrets
import stat
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "docs" / "plans" / "archive.pack.txt"
DEFAULT_OUT = ROOT / "docs" / "plans" / "archive"
FORMAT = "ravenclaude-archive-pack-v2"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
DRIVE = re.compile(r"^[A-Za-z]:")

O_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
O_DIRECTORY = getattr(os, "O_DIRECTORY", 0)
O_BINARY = getattr(os, "O_BINARY", 0)
HAVE_DIR_FD = O_NOFOLLOW != 0 and all(
    fn in getattr(os, "supports_dir_fd", set())
    for fn in (os.open, os.mkdir, os.stat, os.unlink, os.rename)
) and os.stat in getattr(os, "supports_follow_symlinks", set())


class PackError(Exception):
    """A problem with the pack or the destination; reported without a traceback."""


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _no_duplicate_keys(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise PackError(f"duplicate JSON key {key!r}")
        out[key] = value
    return out


def check_member_name(name: str) -> None:
    if not isinstance(name, str) or not name:
        raise PackError(f"pack member {name!r} is empty")
    if "\x00" in name:
        raise PackError(f"pack member {name!r} contains a NUL byte")
    if "\\" in name:
        raise PackError(f"pack member {name!r} contains a backslash")
    if name.startswith("/") or PurePosixPath(name).is_absolute() or DRIVE.match(name):
        raise PackError(f"pack member {name!r} is an absolute path")
    parts = name.split("/")
    for part in parts:
        if part == "":
            raise PackError(f"pack member {name!r} has an empty path component")
        if ":" in part:
            raise PackError(f"pack member {name!r} contains a drive or stream component")
        if part in (".", ".."):
            raise PackError(f"pack member {name!r} has a {part!r} path component")
    if posixpath.normpath(name) != name:
        raise PackError(f"pack member {name!r} is not a normalized relative path")


def check_no_prefix_collisions(names) -> None:
    ordered = sorted(names)
    seen = set(ordered)
    for name in ordered:
        parts = name.split("/")
        for i in range(1, len(parts)):
            prefix = "/".join(parts[:i])
            if prefix in seen:
                raise PackError(f"pack member {prefix!r} is a directory prefix of {name!r}")


def load(pack: Path):
    """Return (members, hashes). members maps path -> text, hashes path -> sha256."""
    try:
        raw = pack.read_bytes()
    except OSError as exc:
        raise PackError(f"cannot read pack {pack}: {exc.strerror or exc}")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise PackError(f"{pack}: pack is not valid UTF-8")
    try:
        data = json.loads(text, object_pairs_hook=_no_duplicate_keys)
    except json.JSONDecodeError as exc:
        raise PackError(f"{pack}: invalid JSON ({exc.msg} at line {exc.lineno})")
    except RecursionError:
        raise PackError(f"{pack}: JSON is nested too deeply")
    if not isinstance(data, dict):
        raise PackError(f"{pack}: expected a JSON object")

    if "members" in data or "format" in data or "sha256" in data:
        if data.get("format") != FORMAT:
            raise PackError(f"{pack}: unsupported pack format {data.get('format')!r}")
        extra = set(data) - {"format", "sha256", "members"}
        if extra:
            raise PackError(f"{pack}: unexpected top-level keys {sorted(extra)}")
        members = data.get("members")
        hashes = data.get("sha256")
        if not isinstance(members, dict) or not isinstance(hashes, dict):
            raise PackError(f"{pack}: 'members' and 'sha256' must both be JSON objects")
    else:
        # Legacy v1: a flat path -> text map with no stored hashes.
        members, hashes = data, None

    if not members:
        raise PackError(f"{pack}: pack has no members")
    for name, body in members.items():
        if not isinstance(body, str):
            raise PackError(f"pack member {name!r} is not text")
        check_member_name(name)
    check_no_prefix_collisions(members)
    if hashes is not None:
        if set(hashes) != set(members):
            raise PackError(f"{pack}: 'sha256' keys do not match the member paths")
        for name, digest in hashes.items():
            if not isinstance(digest, str) or not HEX64.match(digest):
                raise PackError(f"pack member {name!r} has a malformed sha256")
    return members, hashes


def _hash_problems(members, hashes) -> list:
    if hashes is None:
        return ["pack stores no sha256 hashes (legacy format); cannot verify contents"]
    return [f"sha256 mismatch for {name}" for name, body in members.items()
            if sha_bytes(body.encode("utf-8")) != hashes[name]]


def _is_link(st) -> bool:
    # On Windows, also reject reparse points (including directory junctions).
    return stat.S_ISLNK(st.st_mode) or bool(
        getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    )


def _checked_dir(st, label) -> None:
    if _is_link(st):
        raise PackError(f"refusing directory {label}: it is a symlink or reparse point")
    if not stat.S_ISDIR(st.st_mode):
        raise PackError(f"{label} exists and is not a directory")


def _checked_file(st, label) -> None:
    if _is_link(st):
        raise PackError(f"refusing destination {label}: it is a symlink or reparse point")
    if not stat.S_ISREG(st.st_mode):
        raise PackError(f"destination {label} exists and is not a regular file")
    if st.st_nlink != 1:
        raise PackError(f"refusing destination {label}: it has multiple hard links")


def _absolute_out(out: Path) -> Path:
    # Preserve lexical components for the ancestor check, rather than resolving
    # them (which would conceal a symlink). Explicit parent traversal is unsafe.
    if ".." in out.parts:
        raise PackError(f"refusing --out {out}: parent traversal is not allowed")
    absolute = out if out.is_absolute() else Path.cwd() / out
    if not absolute.is_absolute():
        raise PackError(f"refusing --out {out}: output is not an absolute path")
    return absolute


def _check_components(absolute: Path, *, file: bool = False) -> bool:
    """Check every existing component from the filesystem root; False if missing."""
    cur = Path(absolute.anchor)
    _checked_dir(os.lstat(cur), cur)
    for i, part in enumerate(absolute.parts[1:]):
        cur /= part
        try:
            st = os.lstat(cur)
        except FileNotFoundError:
            return False
        if file and i == len(absolute.parts) - 2:
            _checked_file(st, cur)
        else:
            _checked_dir(st, cur)
    return True


def _open_directory(absolute: Path, *, create: bool = False) -> int:
    """On dir-fd platforms, pin every directory component without following links."""
    fd = os.open(absolute.anchor, os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW)
    try:
        for part in absolute.parts[1:]:
            if create:
                try:
                    os.mkdir(part, 0o755, dir_fd=fd)
                except FileExistsError:
                    pass
            # Inspect the entry for a useful refusal, then open without following it.
            _checked_dir(os.stat(part, dir_fd=fd, follow_symlinks=False), part)
            nxt = os.open(part, os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = nxt
        return fd
    except BaseException:
        os.close(fd)
        raise


def _prepare_out(out: Path) -> Path:
    out = _absolute_out(out)
    _check_components(out)
    if HAVE_DIR_FD:
        fd = _open_directory(out, create=True)
        os.close(fd)
    else:
        out.mkdir(parents=True, exist_ok=True)
    _check_components(out)
    return out


def _read_existing(dest: Path) -> bytes | None:
    if not _check_components(dest, file=True):
        return None
    dir_fd = _open_directory(dest.parent) if HAVE_DIR_FD else None
    try:
        fd = os.open(dest.name if dir_fd is not None else dest,
                     os.O_RDONLY | O_NOFOLLOW | O_BINARY | getattr(os, "O_NONBLOCK", 0), dir_fd=dir_fd)
        with os.fdopen(fd, "rb") as stream:
            _checked_file(os.fstat(stream.fileno()), dest)
            return stream.read()
    finally:
        if dir_fd is not None:
            os.close(dir_fd)


def _destination_mode(dest: Path, dir_fd: int | None) -> int:
    try:
        st = os.stat(dest.name if dir_fd is not None else dest, dir_fd=dir_fd, follow_symlinks=False)
    except FileNotFoundError:
        return 0o644
    _checked_file(st, dest)
    return stat.S_IMODE(st.st_mode) & 0o777


def _write_fresh(dest: Path, data: bytes) -> None:
    # Never open a destination for writing: this also avoids truncating an
    # alias introduced after a preflight check. Rename replaces a directory entry.
    _check_components(dest, file=True)
    dir_fd = _open_directory(dest.parent, create=True) if HAVE_DIR_FD else None
    if dir_fd is None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        _check_components(dest, file=True)
    temp_name = ".archive-restore-" + secrets.token_hex(16)
    temp = temp_name if dir_fd is not None else dest.parent / temp_name
    target = dest.name if dir_fd is not None else dest
    created = False
    try:
        mode = _destination_mode(dest, dir_fd)
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | O_NOFOLLOW | O_BINARY, mode, dir_fd=dir_fd)
        created = True
        try:
            view = memoryview(data)
            while view:
                n = os.write(fd, view)
                view = view[n:]
        finally:
            os.close(fd)
        # Recheck existing components and the entry immediately before replacing.
        _check_components(dest, file=True)
        _destination_mode(dest, dir_fd)
        os.replace(temp, target, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
        created = False
    finally:
        try:
            if created:
                os.unlink(temp, dir_fd=dir_fd)
        finally:
            if dir_fd is not None:
                os.close(dir_fd)


def verify(members, hashes, out: Path) -> list:
    problems = _hash_problems(members, hashes)
    # A missing output is a valid pack-only verification. An existing unsafe
    # component (including any ancestor of --out) is never silently ignored.
    try:
        out = _absolute_out(out)
        if not _check_components(out):
            return problems
        for name, body in members.items():
            actual = _read_existing(out.joinpath(*name.split("/")))
            if actual is not None and actual != body.encode("utf-8"):
                problems.append(f"unpacked copy {name} differs from the pack")
    except (OSError, PackError) as exc:
        problems.append(str(exc))
    return problems


def unpack(members, out: Path) -> int:
    out = _prepare_out(out)
    written = 0
    for name in sorted(members):
        dest = out.joinpath(*name.split("/"))
        data = members[name].encode("utf-8")
        try:
            _write_fresh(dest, data)
            if _read_existing(dest) != data:
                raise PackError(f"{name} was not written byte-exactly")
        except OSError as exc:
            raise PackError(f"cannot write {name}: {exc.strerror or exc} (stopped after {written} files)")
        written += 1
    return written


def self_test() -> int:
    import subprocess
    import tempfile

    results = []

    def check(label, ok):
        results.append((label, bool(ok)))

    me = str(Path(__file__).resolve())

    def run(*args):
        p = subprocess.run([sys.executable, me, *map(str, args)], capture_output=True)
        return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")

    def pack_of(members, hashes=None, fmt=FORMAT):
        if hashes is None:
            hashes = {k: sha_bytes(v.encode("utf-8")) for k, v in members.items()}
        return json.dumps({"format": fmt, "sha256": hashes, "members": members}, ensure_ascii=False, indent=2) + "\n"

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td).resolve()
        # Real pack: round trip against the committed pack.
        rc, out, err = run("--verify")
        check("committed pack verifies", rc == 0 and b"OK" in out)
        rc, listing, err = run("--list")
        names = listing.decode().split()
        check("--list lists members", rc == 0 and len(names) > 0)
        dest = tmp / "roundtrip"
        rc, _, err = run("--unpack", "--out", dest)
        ok = rc == 0
        for n in names:
            rc2, body, _ = run("--print", n)
            ok = ok and rc2 == 0 and (dest / n).read_bytes() == body
        check("round trip is byte-exact for every member", ok)
        rc, _, _ = run("--verify", "--out", dest)
        check("--verify accepts matching unpacked copies", rc == 0)

        sample = {"a/one.md": "alpha\n", "b.md": "b\u00e9ta\n", "a/c/two.txt": "x\r\ny\n"}
        good = tmp / "good.pack"
        good.write_text(pack_of(sample), encoding="utf-8")
        d2 = tmp / "o2"
        rc, _, _ = run("--pack", good, "--unpack", "--out", d2)
        check("synthetic unpack", rc == 0 and (d2 / "a/c/two.txt").read_bytes() == b"x\r\ny\n" and (d2 / "b.md").read_bytes() == "b\u00e9ta\n".encode())
        # Simulate a Windows host normalizer without changing the actual filesystem.
        import ntpath
        from unittest.mock import patch
        try:
            with patch.object(os, "path", ntpath):
                check_member_name("nested/archived/plan.md")
            check("nested POSIX member validated independently of host normpath", True)
        except PackError:
            check("nested POSIX member validated independently of host normpath", False)
        (d2 / "b.md").write_bytes(b"old copy")
        rc, _, _ = run("--pack", good, "--verify", "--out", d2)
        check("--verify rejects changed regular copy", rc == 1)
        rc, _, _ = run("--pack", good, "--unpack", "--out", d2)
        check("existing regular copy replaced byte-exactly", rc == 0 and (d2 / "b.md").read_bytes() == sample["b.md"].encode())

        # Tampered member fails --verify.
        bad_hashes = {k: sha_bytes(v.encode("utf-8")) for k, v in sample.items()}
        tampered = dict(sample, **{"b.md": "changed\n"})
        tp = tmp / "tampered.pack"
        tp.write_text(pack_of(tampered, bad_hashes), encoding="utf-8")
        rc, _, err = run("--pack", tp, "--verify")
        check("--verify catches a tampered member", rc == 1 and "sha256 mismatch" in err and "Traceback" not in err)

        legacy = tmp / "legacy.pack"
        legacy.write_text(json.dumps(sample), encoding="utf-8")
        rc, _, err = run("--pack", legacy, "--verify")
        check("--verify refuses a pack without hashes", rc == 1 and "no sha256" in err)

        def refuses(label, content, unpack_too=True):
            p = tmp / "bad.pack"
            if isinstance(content, bytes):
                p.write_bytes(content)
            else:
                p.write_text(content, encoding="utf-8")
            rc, _, err = run("--pack", p, "--verify")
            ok = rc == 1 and "Traceback" not in err and err.startswith("unpack-plans-archive:")
            if unpack_too:
                rc2, _, err2 = run("--pack", p, "--unpack", "--out", tmp / "badout")
                ok = ok and rc2 == 1 and "Traceback" not in err2
            check(label, ok)

        h = lambda s: sha_bytes(s.encode())
        refuses("rejects member '.'", pack_of({".": "x"}))
        refuses("rejects member '..'", pack_of({"..": "x"}))
        refuses("rejects '..' component", pack_of({"a/../../x": "x"}))
        refuses("rejects '.' component", pack_of({"a/./b.md": "x"}))
        refuses("rejects empty component", pack_of({"a//b.md": "x"}))
        refuses("rejects trailing slash", pack_of({"a/": "x"}))
        refuses("rejects absolute path", pack_of({"/tmp/x": "x"}))
        refuses("rejects backslash path", pack_of({"..\\\\x": "x"}))
        refuses("rejects drive path", pack_of({"C:/x": "x"}))
        refuses("rejects drive component inside path", pack_of({"a/C:/x": "x"}))
        refuses("rejects file/dir prefix collision", pack_of({"a.md": "x", "a.md/b.md": "y"}))
        refuses("rejects duplicate keys", '{"format": "%s", "sha256": {"a.md": "%s"}, "members": {"a.md": "1", "a.md": "2"}}' % (FORMAT, h("2")))
        refuses("rejects duplicate top-level keys", '{"format": "%s", "format": "%s", "sha256": {}, "members": {}}' % (FORMAT, FORMAT))
        refuses("rejects hash key mismatch", pack_of({"a.md": "x"}, {"b.md": h("x")}))
        refuses("rejects malformed hash", pack_of({"a.md": "x"}, {"a.md": "zz"}))
        refuses("rejects invalid JSON", "{not json")
        refuses("rejects truncated JSON", '{"format": "x", "members": {')
        refuses("rejects top-level array", "[]")
        refuses("rejects non-string member", '{"a.md": 3}')
        refuses("rejects non-UTF-8 pack", b"\xff\xfe{}")
        refuses("rejects missing pack", "", unpack_too=False) if False else None
        rc, _, err = run("--pack", tmp / "does-not-exist.pack", "--verify")
        check("missing pack fails cleanly", rc == 1 and "Traceback" not in err)

        # Symlink probes (skipped where symlinks cannot be created).
        outside = tmp / "outside"
        outside.mkdir()
        try:
            (tmp / "probe-link").symlink_to(outside)
            can_symlink = True
        except (OSError, NotImplementedError):
            can_symlink = False
        if can_symlink:
            (tmp / "probe-link").unlink()
            # --out itself is a symlink
            link_out = tmp / "link-out"
            link_out.symlink_to(outside)
            rc, _, err = run("--pack", good, "--unpack", "--out", link_out)
            check("refuses --out that is a symlink", rc == 1 and "symlink" in err and not any(outside.iterdir()))
            rc, _, err = run("--pack", good, "--verify", "--out", link_out)
            check("--verify refuses symlink root", rc == 1 and "symlink" in err)
            rc, _, err = run("--pack", good, "--unpack", "--out", link_out / "nested" / "out")
            check("refuses symlink ancestor before creating output", rc == 1 and "symlink" in err and not any(outside.iterdir()))
            rc, _, err = run("--pack", good, "--verify", "--out", link_out / "missing")
            check("--verify refuses symlink ancestor even when output missing", rc == 1 and "symlink" in err)
            # symlinked directory component
            so = tmp / "sym-dir"
            so.mkdir()
            (so / "a").symlink_to(outside)
            rc, _, err = run("--pack", good, "--unpack", "--out", so)
            check("refuses a symlinked directory component", rc == 1 and "symlink" in err and not any(outside.iterdir()))
            rc, _, err = run("--pack", good, "--verify", "--out", so)
            check("--verify refuses symlinked member directory", rc == 1 and "symlink" in err)
            # symlinked destination file
            victim = outside / "victim.md"
            victim.write_text("keep\n", encoding="utf-8")
            sf = tmp / "sym-file"
            sf.mkdir()
            (sf / "b.md").symlink_to(victim)
            rc, _, err = run("--pack", good, "--unpack", "--out", sf)
            check("refuses a symlinked destination file", rc == 1 and "symlink" in err and victim.read_text() == "keep\n")
            # dangling symlink destination
            sd = tmp / "sym-dangle"
            sd.mkdir()
            (sd / "b.md").symlink_to(outside / "created.md")
            rc, _, err = run("--pack", good, "--unpack", "--out", sd)
            check("refuses a dangling symlink destination", rc == 1 and not (outside / "created.md").exists())
        # --out exists as a file
        f = tmp / "afile"
        f.write_text("x")
        rc, _, err = run("--pack", good, "--unpack", "--out", f)
        check("--out that is a file fails cleanly", rc == 1 and "Traceback" not in err)
        # destination exists as a directory
        dd = tmp / "destdir"
        (dd / "b.md").mkdir(parents=True)
        rc, _, err = run("--pack", good, "--unpack", "--out", dd)
        check("destination that is a directory fails cleanly", rc == 1 and "Traceback" not in err)
        rc, _, err = run("--pack", good, "--verify", "--out", dd)
        check("--verify refuses nonregular destinations", rc == 1 and "regular file" in err)
        # Hard-link protection: harmless synthetic files under a temporary root.
        hl = tmp / "hardlinks"
        hl.mkdir()
        original = tmp / "original-copy.md"
        original.write_bytes(b"untouched")
        try:
            os.link(original, hl / "b.md")
        except (OSError, NotImplementedError):
            pass  # Some filesystems do not implement hard links.
        else:
            rc, _, err = run("--pack", good, "--unpack", "--out", hl)
            check("refuses multiply-linked destination without modifying linked copy", rc == 1 and "hard links" in err and original.read_bytes() == b"untouched")
            rc, _, err = run("--pack", good, "--verify", "--out", hl)
            check("--verify refuses multiply-linked destination", rc == 1 and "hard links" in err)
        rc, _, _ = run("--pack", good, "--verify", "--out", tmp / "absent" / "out")
        check("missing output still permits pack-only verification", rc == 0)

    failed = [label for label, ok in results if not ok]
    for label, ok in results:
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
    print(f"unpack-plans-archive self-test: {len(results) - len(failed)}/{len(results)} passed")
    return 1 if failed else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true")
    g.add_argument("--print", metavar="PATH")
    g.add_argument("--unpack", action="store_true")
    g.add_argument("--verify", action="store_true")
    g.add_argument("--self-test", action="store_true")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--pack", type=Path, default=PACK)
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    try:
        members, hashes = load(a.pack)
        if a.list:
            for name in sorted(members):
                print(name)
            return 0
        if a.print is not None:
            if a.print not in members:
                raise PackError(f"no member {a.print!r}")
            if hashes is not None and sha_bytes(members[a.print].encode("utf-8")) != hashes[a.print]:
                raise PackError(f"sha256 mismatch for {a.print}")
            sys.stdout.buffer.write(members[a.print].encode("utf-8"))
            sys.stdout.buffer.flush()
            return 0
        if a.unpack:
            problems = _hash_problems(members, hashes)
            if problems:
                raise PackError("; ".join(problems))
            n = unpack(members, a.out)
            print(f"unpacked {n} archived plan files -> {a.out}")
            return 0
        problems = verify(members, hashes, a.out)
        if problems:
            for p in problems:
                print(f"unpack-plans-archive: {p}", file=sys.stderr)
            return 1
        print(f"unpack-plans-archive: OK, {len(members)} members, sha256 verified")
        return 0
    except PackError as exc:
        print(f"unpack-plans-archive: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"unpack-plans-archive: {exc.strerror or exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""research-library.py — generate and check the shared research library index.

The library lives in docs/research/library/: one Markdown topic doc per topic,
each with YAML frontmatter, plus README.md (the rules) and INDEX.md (generated).

    python3 scripts/research-library.py --write       # regenerate INDEX.md from topic frontmatter
    python3 scripts/research-library.py --check       # fail if the index is stale or any doc breaks the rules
    python3 scripts/research-library.py --self-test   # inline good/bad cases (no fixture files)

INDEX.md columns: Topic | File | Last verified | Status | Tags | Takeaway.
The takeaway is the first sentence of the doc's Summary section.

--check verifies:
  - INDEX.md matches what --write would produce;
  - every topic doc has valid frontmatter: title, date, last_verified, status,
    tags, applies_to, sources, superseded_by;
  - date and last_verified are ISO dates (YYYY-MM-DD), and status is one of
    current, stale, superseded (superseded needs superseded_by);
  - the sections Summary, Key findings, Recommendations, Applied-where,
    Sources, Open questions appear once each, in that order;
  - relative Markdown links in the library resolve, including reference-style
    links ([text][id], [id][] and [id]) whose definition must exist and resolve;
  - frontmatter delimiters are exact --- lines;
  - date and last_verified are not in the future;
  - no secret-like strings (private keys, GitHub/OpenAI/AWS/Slack/Google token
    shapes, bearer tokens, assigned secret values) and no email addresses;
  - no private details that must not appear in this public repository:
    hosted worker or pages domains, local agent filesystem paths, chat or message
    ids of the form t<digits>u or t<digits>s<digits>, and private repo references.
    The sensitive-text scan also checks a normalized form: Unicode NFKC, percent
    decoding, removal of zero-width formatting characters, and case folding.
--write refuses to replace INDEX.md when it is a symlink, and replaces it
atomically otherwise. Unreadable or non-UTF-8 files fail with one line.
A last_verified date older than 180 days prints a warning and does not fail.

PyYAML parses frontmatter (same dependency as concepts.py). Python 3.9-safe.
"""

from __future__ import annotations

import argparse
import bisect
import datetime as dt
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
LIB_REL = "docs/research/library"
NON_TOPIC = {"README.md", "INDEX.md"}
REQUIRED_FIELDS = ("title", "date", "last_verified", "status", "tags", "applies_to", "sources", "superseded_by")
LIST_FIELDS = ("tags", "applies_to", "sources")
STATUSES = ("current", "stale", "superseded")
SECTIONS = ("Summary", "Key findings", "Recommendations", "Applied-where", "Sources", "Open questions")
STALE_DAYS = 180
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FENCE = chr(96) * 3

SECRET_PATTERNS = (
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})")),
    ("OpenAI-style key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}")),
    ("AWS access key id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{20,}")),
    (
        "assigned secret value",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"]?(?=[A-Za-z0-9_\-./+]*\d)[A-Za-z0-9_\-./+]{16,}"
        ),
    ),
)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
REF_USE = re.compile(r"\[([^\]\n]+)\]\[([^\]\n]*)\]")
REF_DEF = re.compile(r"^ {0,3}\[([^\]\n]+)\]:\s*(\S+)", re.M)

# Public-repository scrub rule. General categories only; never embed real
# deployment hostnames, account identifiers or personal directory names.
PRIVATE_PATTERNS = (
    ("hosted worker or pages domain", re.compile(r"\b(?:workers|pages)\.dev\b")),
    ("local agent filesystem path", re.compile(r"[/\\](?:workspace|home|users)(?:[/\\]|(?=$|[\s`'\"<>)]))")),
    ("chat or message id", re.compile(r"\bt\s*\d(?:\s*\d)*\s*(?:u|s\s*\d(?:\s*\d)*)\b")),
    ("private repository reference", re.compile(r"\bravenpower-" + r"(?:net/|website\b)")),
)

# Format/control characters and the zero-width combining/variation selectors.
ZERO_WIDTH = re.compile(r"[\u034f\u180b-\u180d\ufe00-\ufe0f\U000e0100-\U000e01ef]")


def normalize_scrub_line(text: str) -> str:
    """Canonicalize for detection, not rendering, with bounded nested decoding."""
    for _ in range(8):
        decoded = unicodedata.normalize("NFKC", unquote(unicodedata.normalize("NFKC", text)))
        decoded = "".join(ch for ch in decoded if unicodedata.category(ch) != "Cf")
        decoded = unicodedata.normalize("NFKC", ZERO_WIDTH.sub("", decoded)).casefold()
        if decoded == text:
            return decoded
        text = decoded
    raise LibraryError("excessive nested encoding in public library text")


def normalize_scrub(text: str):
    """Return canonical text and original line starts for safe diagnostics."""
    parts = []
    starts = []
    offset = 0
    for line in text.split("\n"):
        starts.append(offset)
        part = normalize_scrub_line(line)
        parts.append(part)
        offset += len(part) + 1
    return "\n".join(parts), starts


class LibraryError(Exception):
    """Reported as one line, never a traceback."""


def _yaml():
    try:
        import yaml
    except ImportError:
        print("research-library: PyYAML is required (pip install pyyaml)", file=sys.stderr)
        raise SystemExit(2)
    return yaml


def split_frontmatter(text: str):
    """Return (frontmatter_text or None, body).

    Both delimiters must be a line that is exactly "---". A closing line with
    trailing text (for example "---junk") is not a delimiter, and the doc is
    treated as having no valid frontmatter.
    """
    lines = text.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r") == "---":
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1 :])
        if lines[i].startswith("---"):
            return None, text
    return None, text


def read_text(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise LibraryError(f"{path.name}: not valid UTF-8")
    except OSError as exc:
        raise LibraryError(f"{path.name}: cannot read ({exc.strerror or exc})")


def parse_iso(value):
    if isinstance(value, dt.datetime):
        return None
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str) and ISO_DATE.match(value):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def sections_of(body: str) -> list:
    out = []
    in_fence = False
    for line in body.splitlines():
        if line.startswith(FENCE):
            in_fence = not in_fence
            continue
        if not in_fence and line.startswith("## "):
            out.append(line[3:].strip())
    return out


def strip_code(text: str) -> str:
    return re.sub(FENCE + r".*?" + FENCE, "", text, flags=re.S)


def summary_first_sentence(body: str) -> str:
    lines = body.splitlines()
    start = None
    for i, l in enumerate(lines):
        if l.strip() == "## Summary":
            start = i
            break
    if start is None:
        return ""
    para = []
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        if not line.strip():
            if para:
                break
            continue
        para.append(line.strip())
    text = " ".join(para)
    in_code = False
    for i, ch in enumerate(text):
        if ch == chr(96):
            in_code = not in_code
        elif ch in ".!?" and not in_code:
            nxt = text[i + 1 : i + 2]
            if nxt == "" or nxt.isspace():
                return text[: i + 1].strip()
    return text.strip()


def cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def check_doc(name: str, text: str, lib: Path, today: dt.date):
    """Return (errors, warnings, row or None)."""
    errors = []
    warnings = []
    fm_text, body = split_frontmatter(text)
    meta = None
    if fm_text is None:
        errors.append(f"{name}: missing YAML frontmatter")
    else:
        yaml = _yaml()
        try:
            meta = yaml.safe_load(fm_text)
        except yaml.YAMLError as exc:
            errors.append(f"{name}: frontmatter is not valid YAML ({exc.__class__.__name__})")
        else:
            if not isinstance(meta, dict):
                errors.append(f"{name}: frontmatter must be a mapping")
                meta = None
    row = None
    if meta is not None:
        for field in REQUIRED_FIELDS:
            if field not in meta:
                errors.append(f"{name}: frontmatter missing '{field}'")
        title = meta.get("title")
        if "title" in meta and (not isinstance(title, str) or not title.strip()):
            errors.append(f"{name}: 'title' must be a non-empty string")
        for field in ("date", "last_verified"):
            if field in meta and parse_iso(meta[field]) is None:
                errors.append(f"{name}: '{field}' must be an ISO date (YYYY-MM-DD)")
        status = meta.get("status")
        if "status" in meta and status not in STATUSES:
            errors.append(f"{name}: 'status' must be one of {', '.join(STATUSES)}")
        for field in LIST_FIELDS:
            if field in meta:
                val = meta[field]
                if not isinstance(val, list) or not val or not all(isinstance(v, str) and v.strip() for v in val):
                    errors.append(f"{name}: '{field}' must be a non-empty list of strings")
        sb = meta.get("superseded_by")
        if "superseded_by" in meta and sb is not None and not isinstance(sb, str):
            errors.append(f"{name}: 'superseded_by' must be null or a file name")
        if status == "superseded" and not sb:
            errors.append(f"{name}: status is superseded but 'superseded_by' is empty")
        if sb and isinstance(sb, str) and not (lib / sb).exists():
            errors.append(f"{name}: superseded_by target {sb!r} does not exist")
        for field in ("date", "last_verified"):
            d = parse_iso(meta.get(field))
            if d is not None and d > today:
                errors.append(f"{name}: '{field}' {d.isoformat()} is in the future")
        lv = parse_iso(meta.get("last_verified"))
        if lv is not None and (today - lv).days > STALE_DAYS:
            warnings.append(f"{name}: last_verified {lv.isoformat()} is more than {STALE_DAYS} days ago; re-verify")
        if all(f in meta for f in REQUIRED_FIELDS) and isinstance(title, str):
            tags = meta.get("tags") if isinstance(meta.get("tags"), list) else []
            lv_s = lv.isoformat() if lv else str(meta.get("last_verified"))
            takeaway = summary_first_sentence(body)
            if not takeaway:
                errors.append(f"{name}: Summary section is empty")
            row = (title, name, lv_s, str(status), ", ".join(str(t) for t in tags), takeaway)

    found = sections_of(body)
    required_found = [x for x in found if x in SECTIONS]
    if required_found != list(SECTIONS):
        missing = [x for x in SECTIONS if x not in found]
        dup = sorted({x for x in required_found if required_found.count(x) > 1})
        detail = []
        if missing:
            detail.append("missing " + ", ".join(missing))
        if dup:
            detail.append("duplicated " + ", ".join(dup))
        if not missing and not dup:
            detail.append("out of order: " + " > ".join(required_found))
        errors.append(f"{name}: required sections must appear once each in order ({'; '.join(detail)})")
    return errors, warnings, row


def scan_sensitive(name: str, text: str) -> list:
    errors = []
    normalized, starts = normalize_scrub(text)
    seen = set()

    def report(pat, message, content, line_of):
        for m in pat.finditer(content):
            line = line_of(m.start())
            if (line, message) not in seen:
                seen.add((line, message))
                errors.append(f"{name}:{line}: {message}")

    # Retain existing raw scans and check case-insensitively after canonicalizing,
    # including patterns (e.g. cloud access-key prefixes) that were uppercase.
    for content, line_of, canonical in (
        (text, lambda pos: text.count("\n", 0, pos) + 1, False),
        (normalized, lambda pos: bisect.bisect_right(starts, pos), True),
    ):
        for label, pat in SECRET_PATTERNS:
            compiled = re.compile(pat.pattern, pat.flags | re.IGNORECASE) if canonical else pat
            report(compiled, f"{label}-like string", content, line_of)
        report(EMAIL, "email address", content, line_of)
    for label, pat in PRIVATE_PATTERNS:
        report(pat, f"{label} must not appear in the public library",
               normalized, lambda pos: bisect.bisect_right(starts, pos))
    return errors


def _check_target(name: str, tgt: str, path: Path, root: Path, errors: list) -> None:
    if tgt.startswith(("http://", "https://", "mailto:", "#", "<", "//")):
        return
    p = unquote(tgt.split("#")[0])
    if not p:
        return
    target = (root / p.lstrip("/")) if p.startswith("/") else (path.parent / p)
    if not target.exists():
        errors.append(f"{name}: link target {tgt!r} does not resolve")


def _norm_label(label: str) -> str:
    return " ".join(label.split()).lower()


def check_links(name: str, path: Path, text: str, root: Path) -> list:
    """Check inline links and reference-style links.

    Reference forms: [text][id], [text][], and shortcut [id]. A shortcut [id]
    counts as a link only when a matching definition exists, so ordinary
    bracketed text is not treated as a broken link. Every definition target
    must resolve, and every [text][id] or [text][] use must have a definition.
    """
    errors = []
    text = strip_code(text)
    defs = {}
    for m in REF_DEF.finditer(text):
        defs[_norm_label(m.group(1))] = m.group(2).strip("<>")
    for tgt in defs.values():
        _check_target(name, tgt, path, root, errors)
    body = REF_DEF.sub("", text)
    for m in REF_USE.finditer(body):
        label = m.group(2).strip() or m.group(1)
        if _norm_label(label) not in defs:
            errors.append(f"{name}: reference link [{label}] has no definition")
    for m in LINK.finditer(body):
        _check_target(name, m.group(1), path, root, errors)
    return errors


def render_index(rows: list) -> str:
    out = [
        "# Research library index",
        "",
        "Generated by " + FENCE[:1] + "python3 scripts/research-library.py --write" + FENCE[:1] + " from each topic doc's frontmatter. Do not edit by hand.",
        "",
        "Check this index before starting new research. After research, add or update a topic doc and regenerate this index. Rules: [" + FENCE[:1] + "README.md" + FENCE[:1] + "](./README.md).",
        "",
        "| Topic | File | Last verified | Status | Tags | Takeaway |",
        "|---|---|---|---|---|---|",
    ]
    for title, name, lv, status, tags, takeaway in sorted(rows, key=lambda r: r[0].lower()):
        out.append(f"| {cell(title)} | [{name}](./{name}) | {lv} | {status} | {cell(tags)} | {cell(takeaway)} |")
    return "\n".join(out) + "\n"


def evaluate(root: Path, today=None):
    """Return (errors, warnings, expected_index)."""
    today = today or dt.date.today()
    lib = root / LIB_REL
    errors = []
    warnings = []
    if not lib.is_dir():
        return [f"{LIB_REL}/ is missing"], warnings, None
    rows = []
    for path in sorted(lib.glob("*.md")):
        text = read_text(path)
        errors += scan_sensitive(path.name, text)
        errors += check_links(path.name, path, text, root)
        if path.name in NON_TOPIC:
            continue
        e, w, row = check_doc(path.name, text, lib, today)
        errors += e
        warnings += w
        if row:
            rows.append(row)
    expected = render_index(rows)
    index = lib / "INDEX.md"
    if index.is_symlink():
        errors.append("INDEX.md is a symlink; it must be a regular file")
    elif not index.exists():
        errors.append("INDEX.md is missing; run --write")
    elif read_text(index) != expected:
        errors.append("INDEX.md is out of sync with topic frontmatter; run python3 scripts/research-library.py --write")
    return errors, warnings, expected


def cmd_write(root: Path) -> int:
    lib = root / LIB_REL
    rows = []
    problems = []
    for path in sorted(lib.glob("*.md")):
        if path.name in NON_TOPIC:
            continue
        e, _w, row = check_doc(path.name, read_text(path), lib, dt.date.today())
        fm_errors = [x for x in e if "sections" not in x and "Summary section" not in x]
        if fm_errors or row is None:
            problems += fm_errors or [f"{path.name}: cannot build index row"]
        else:
            rows.append(row)
    if problems:
        for p in problems:
            print(f"research-library: {p}", file=sys.stderr)
        return 1
    index = lib / "INDEX.md"
    if index.is_symlink():
        print("research-library: refusing to write INDEX.md because it is a symlink", file=sys.stderr)
        return 1
    tmp = lib / ".INDEX.md.tmp"
    if tmp.is_symlink() or tmp.exists():
        tmp.unlink()
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(tmp, flags, 0o644)
    try:
        data = render_index(rows).encode("utf-8")
        view = memoryview(data)
        while view:
            n = os.write(fd, view)
            view = view[n:]
    finally:
        os.close(fd)
    if index.is_symlink():
        tmp.unlink()
        print("research-library: refusing to write INDEX.md because it is a symlink", file=sys.stderr)
        return 1
    os.replace(tmp, index)
    print(f"research-library: wrote {LIB_REL}/INDEX.md ({len(rows)} topics)")
    return 0


def cmd_check(root: Path) -> int:
    errors, warnings, _ = evaluate(root)
    for w in warnings:
        print(f"research-library: WARNING {w}")
    for e in errors:
        print(f"research-library: FAIL {e}")
    if errors:
        return 1
    print("research-library: OK")
    return 0


GOOD_DOC = """---
title: Example topic
date: 2026-12-01
last_verified: 2026-12-01
status: current
tags: [example, test]
applies_to: [all-agents]
sources:
  - https://example.com/doc
superseded_by: null
---

# Example topic

## Summary

The first sentence is the takeaway. A second sentence follows.

## Key findings

- One.

## Recommendations

- One.

## Applied-where

- Nowhere yet.

## Sources

- https://example.com/doc

## Open questions

- None.
"""


def _make_lib(tmp: Path, docs: dict) -> Path:
    lib = tmp / LIB_REL
    lib.mkdir(parents=True)
    (lib / "README.md").write_text("# Rules\n", encoding="utf-8")
    for name, text in docs.items():
        (lib / name).write_text(text, encoding="utf-8")
    return lib


def self_test() -> int:
    today = dt.date(2027, 1, 1)
    results = []

    def case(label, docs, mutate=None, expect_fail=True, expect_warn=False):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            lib = _make_lib(tmp, docs)
            rows = []
            for p in sorted(lib.glob("*.md")):
                if p.name in NON_TOPIC:
                    continue
                _e, _w, row = check_doc(p.name, read_text(p), lib, today)
                if row:
                    rows.append(row)
            (lib / "INDEX.md").write_text(render_index(rows), encoding="utf-8")
            if mutate:
                mutate(tmp, lib)
            errors, warnings, _ = evaluate(tmp, today)
            ok = (bool(errors) == expect_fail) and (bool(warnings) == expect_warn)
            results.append((label, ok, errors, warnings))

    case("good library passes", {"a.md": GOOD_DOC}, expect_fail=False)
    case("missing frontmatter fails", {"a.md": GOOD_DOC.split("---\n", 2)[2]})
    _fm, good_body = split_frontmatter(GOOD_DOC)
    for kind, metadata in (("empty", ""), ("null", "null"), ("comment-only", "# comment")):
        case(f"{kind} frontmatter fails", {"a.md": "---\n" + metadata + "\n---\n" + good_body})
    case("missing field fails", {"a.md": GOOD_DOC.replace("status: current\n", "")})
    case("invalid status fails", {"a.md": GOOD_DOC.replace("status: current", "status: draft")})
    case("non-ISO date fails", {"a.md": GOOD_DOC.replace("date: 2026-12-01", "date: Dec 1, 2026")})
    case("superseded without target fails", {"a.md": GOOD_DOC.replace("status: current", "status: superseded")})
    case(
        "sections out of order fail",
        {"a.md": GOOD_DOC.replace("## Key findings\n\n- One.\n\n## Recommendations", "## Recommendations\n\n- One.\n\n## Key findings")},
    )
    case("missing section fails", {"a.md": GOOD_DOC.replace("## Open questions\n\n- None.\n", "")})
    case("broken link fails", {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- See [missing](./nope.md).")})
    fake_token = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6"
    case("secret-like string fails", {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- " + fake_token)})
    fake_email = "someone" + "@" + "example.com"
    case("email address fails", {"a.md": GOOD_DOC.replace("- None.", "- Ask " + fake_email + ".")})
    case(
        "stale index fails",
        {"a.md": GOOD_DOC},
        mutate=lambda tmp, lib: (lib / "INDEX.md").write_text("# stale\n", encoding="utf-8"),
    )
    case(
        "old last_verified warns but passes",
        {"a.md": GOOD_DOC.replace("last_verified: 2026-12-01", "last_verified: 2026-01-01")},
        expect_fail=False,
        expect_warn=True,
    )


    case(
        "closing delimiter with trailing text fails",
        {"a.md": GOOD_DOC.replace("superseded_by: null\n---\n", "superseded_by: null\n---junk\n")},
    )
    case(
        "future last_verified fails",
        {"a.md": GOOD_DOC.replace("last_verified: 2026-12-01", "last_verified: 2099-01-01")},
    )
    case(
        "broken reference link fails",
        {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- See [missing][nope].")},
    )
    case(
        "reference link to a missing file fails",
        {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- See [gone][g].\n\n[g]: ./does-not-exist.md")},
    )
    case(
        "reference link to an existing file passes",
        {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- See [rules][r].\n\n[r]: ./README.md")},
        expect_fail=False,
    )
    case(
        "hosted worker domain fails",
        {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- https://example." + "workers" + ".dev/health")},
    )
    case(
        "local agent path fails",
        {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- /" + "workspace/cli-out/note.md")},
    )
    case(
        "chat message id fails",
        {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- noted in t" + "1792u")},
    )
    case(
        "private repository URL fails",
        {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- https://github.com/" + "ravenpower-" + "net/example")},
    )

    # Only reserved example hosts, placeholder paths, and invented message ids.
    # Build category-marker spellings via the checker patterns, not real accounts.
    for label, value, expected in (
        ("pages host", "https://example." + "pages" + ".dev/path", "hosted worker or pages domain"),
        ("encoded host", "https://example.workers%252Edev/path", "hosted worker or pages domain"),
        ("compatibility host", "https://example.ｗｏｒｋｅｒｓ．ｄｅｖ/path", "hosted worker or pages domain"),
        ("zero-width host", "https://example.work" + "\u200b" + "ers.dev/path", "hosted worker or pages domain"),
        ("example home path", "/" + "home/example/project", "local agent filesystem path"),
        ("example users path", "C:\\\\Users\\\\Example\\\\project", "local agent filesystem path"),
        ("uppercase chat id", "T" + "987654U", "chat or message id"),
        ("split chat id", "T 98 76 S\n54", "chat or message id"),
        ("encoded chat id", "T" + "98%37%36" + "U", "chat or message id"),
        ("bare private name category", "ravenpower-" + "website", "private repository reference"),
    ):
        case(f"{label} fails", {"a.md": GOOD_DOC.replace("- Nowhere yet.", "- " + value)})
        # Prove the intended scrub rule caught the fixture, not some other error.
        results.append((f"{label} matched intended rule",
                        any(expected in error for error in scan_sensitive("a.md", value)), [], []))

    # Diagnostics use original source-line positions, even when decoding adds
    # newlines in the canonical form.
    results.append(("normalized diagnostics preserve line number",
                    scan_sensitive("a.md", "ordinary%0Atext\nhttps://example.pages.dev") ==
                    ["a.md:2: hosted worker or pages domain must not appear in the public library"], [], []))

    def probe(label, fn):
        try:
            ok = bool(fn())
        except Exception as exc:  # a probe must not crash the suite
            ok = False
            label = f"{label} (raised {exc.__class__.__name__})"
        results.append((label, ok, [], []))

    def non_utf8():
        import subprocess
        import sys as _sys
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            lib = _make_lib(tmp, {"a.md": GOOD_DOC})
            (lib / "INDEX.md").write_text("# x\n", encoding="utf-8")
            (lib / "b.md").write_bytes(b"\xff\xfe not utf-8")
            proc = subprocess.run(
                [_sys.executable, str(Path(__file__).resolve()), "--check", "--root", str(tmp)],
                capture_output=True,
            )
            err = proc.stderr.decode("utf-8", "replace") + proc.stdout.decode("utf-8", "replace")
            return proc.returncode == 1 and "not valid UTF-8" in err and "Traceback" not in err

    def symlink_index():
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            lib = _make_lib(tmp, {"a.md": GOOD_DOC})
            outside = tmp / "outside.md"
            outside.write_text("keep\n", encoding="utf-8")
            try:
                (lib / "INDEX.md").symlink_to(outside)
            except (OSError, NotImplementedError):
                return True
            rc = cmd_write(tmp)
            return rc == 1 and outside.read_text(encoding="utf-8") == "keep\n" and (lib / "INDEX.md").is_symlink()

    probe("non-UTF-8 doc fails cleanly", non_utf8)
    probe("--write refuses a symlinked INDEX.md", symlink_index)

    _fm, body = split_frontmatter(GOOD_DOC)
    take_ok = summary_first_sentence(body) == "The first sentence is the takeaway."
    results.append(("takeaway is first Summary sentence", take_ok, [], []))

    failed = 0
    for label, ok, errors, warnings in results:
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
        if not ok:
            failed += 1
            for e in errors:
                print(f"       error: {e}")
            for w in warnings:
                print(f"       warning: {w}")
    print(f"research-library self-test: {len(results) - failed}/{len(results)} passed")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--self-test", action="store_true")
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args()
    try:
        if a.self_test:
            return self_test()
        if a.write:
            return cmd_write(a.root)
        return cmd_check(a.root)
    except LibraryError as exc:
        print(f"research-library: FAIL {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"research-library: FAIL {exc.strerror or exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

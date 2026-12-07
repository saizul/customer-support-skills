#!/usr/bin/env python3
"""Validate a support macro (canned response) library CSV and optionally export it to Markdown.

Columns: id, title, language (en/bn), body, tags. Checks: missing fields, placeholders
outside the allowed set, macros without the other-language pair, duplicate ids and titles,
near-duplicate bodies, and body length. Read-only unless --markdown is given.

Exit codes: 0 = valid, 1 = findings, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import difflib
import io
import json
import re
import sys

DEFAULT_PLACEHOLDERS = {
    "customer_name",
    "agent_name",
    "order_id",
    "ticket_id",
    "tracking_id",
    "tracking_url",
    "amount",
    "date",
    "eta",
    "product",
    "company",
    "support_phone",
    "support_email",
    "help_url",
}
PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Za-z0-9_]+)\s*\}\}")
BROKEN_PLACEHOLDER_RE = re.compile(r"(?<!\{)\{\s*[A-Za-z_]+\s*\}(?!\})|\[[A-Z_ ]{3,}\]")
LANGS = {"en", "bn"}


def pair_key(row: dict) -> str:
    """Macros pair across languages by id without a -en/-bn suffix, e.g. refund-delay-en / refund-delay-bn."""
    return re.sub(r"[-_.](en|bn)$", "", row["id"].strip().lower())


def load(text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    if not reader.fieldnames:
        raise ValueError("CSV has no header row")
    fields = {f.strip().lower(): f for f in reader.fieldnames}
    missing = [c for c in ("id", "title", "language", "body") if c not in fields]
    if missing:
        raise ValueError(f"CSV is missing column(s): {', '.join(missing)}")
    rows = []
    for r in reader:
        rows.append({k: (r.get(fields[k]) or "").strip() for k in ("id", "title", "language", "body")})
        rows[-1]["tags"] = (r.get(fields.get("tags", ""), "") or "").strip()
    return rows


def lint(
    rows: list[dict],
    allowed: set[str] | None = None,
    max_chars: int = 1200,
    similarity: float = 0.9,
    require_pairs: bool = True,
) -> list[dict]:
    allowed = allowed or DEFAULT_PLACEHOLDERS
    findings: list[dict] = []

    def add(sev, mid, msg):
        findings.append({"severity": sev, "id": mid, "message": msg})

    seen_ids: dict[str, int] = {}
    seen_titles: dict[tuple[str, str], str] = {}
    for i, r in enumerate(rows, 2):
        mid = r["id"] or f"row {i}"
        for field in ("id", "title", "language", "body"):
            if not r[field]:
                add("high", mid, f"empty '{field}' (CSV line {i})")
        lang = r["language"].lower()
        if lang and lang not in LANGS:
            add("medium", mid, f"language '{r['language']}' is not en or bn")
        if r["id"]:
            if r["id"].lower() in seen_ids:
                add("high", mid, f"duplicate id (also on CSV line {seen_ids[r['id'].lower()]})")
            seen_ids[r["id"].lower()] = i
        tkey = (r["title"].lower(), lang)
        if r["title"] and tkey in seen_titles:
            add("medium", mid, f"duplicate title '{r['title']}' (also {seen_titles[tkey]})")
        seen_titles.setdefault(tkey, mid)
        unknown = sorted({p for p in PLACEHOLDER_RE.findall(r["body"]) if p not in allowed})
        if unknown:
            add("high", mid, f"placeholder(s) not in the allowed set: {', '.join(unknown)}")
        broken = BROKEN_PLACEHOLDER_RE.findall(r["body"])
        if broken:
            add("high", mid, f"malformed placeholder(s): {', '.join(sorted(set(broken)))}; use {{{{name}}}}")
        if len(r["body"]) > max_chars:
            add("low", mid, f"body is {len(r['body'])} characters (max {max_chars})")
        if lang == "bn" and r["body"] and not re.search(r"[ঀ-৿]", r["body"]):
            add("medium", mid, "language is bn but the body has no Bangla script (Banglish?)")
    if require_pairs:
        groups: dict[str, set[str]] = {}
        for r in rows:
            if r["id"]:
                groups.setdefault(pair_key(r), set()).add(r["language"].lower())
        for key, langs in sorted(groups.items()):
            for missing in sorted(LANGS - langs):
                add("medium", key, f"no '{missing}' version (add id {key}-{missing})")
    for a in range(len(rows)):
        for b in range(a + 1, len(rows)):
            ra, rb = rows[a], rows[b]
            if not ra["body"] or not rb["body"] or ra["language"].lower() != rb["language"].lower():
                continue
            ratio = difflib.SequenceMatcher(None, ra["body"].lower(), rb["body"].lower()).ratio()
            if ratio >= similarity:
                add("low", rb["id"], f"body is {ratio:.0%} similar to '{ra['id']}'; merge them?")
    return findings


def to_markdown(rows: list[dict]) -> str:
    out = ["# Macro library", ""]
    for r in sorted(rows, key=lambda x: (pair_key(x), x["language"])):
        out.append(f"## {r['title']} ({r['language']})")
        out.append("")
        out.append(f"id: `{r['id']}`" + (f"  tags: {r['tags']}" if r["tags"] else ""))
        out.append("")
        out.append(r["body"])
        out.append("")
    return "\n".join(out)


def read_input(path: str, encoding: str = "utf-8-sig") -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding=encoding) as fh:
        return fh.read()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", help="macros CSV, or - for stdin")
    p.add_argument("--allow", default="", help="extra allowed placeholder names, comma separated")
    p.add_argument("--max-chars", type=int, default=1200, help="body length limit (default 1200)")
    p.add_argument("--similarity", type=float, default=0.9, help="near-duplicate threshold 0-1 (default 0.9)")
    p.add_argument("--no-pairs", action="store_true", help="do not require an en and bn version of each macro")
    p.add_argument("--markdown", help="write the library as Markdown to this file")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        text = read_input(args.path)
        rows = load(text)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    allowed = DEFAULT_PLACEHOLDERS | {a.strip() for a in args.allow.split(",") if a.strip()}
    findings = lint(rows, allowed, args.max_chars, args.similarity, not args.no_pairs)
    if args.markdown:
        with open(args.markdown, "w", encoding="utf-8") as fh:
            fh.write(to_markdown(rows))
    if args.json:
        print(json.dumps({"macros": len(rows), "findings": findings}, indent=2, ensure_ascii=False))
    else:
        for f in findings:
            print(f"[{f['severity'].upper()}] {f['id']}: {f['message']}")
        print(f"{len(rows)} macros, {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

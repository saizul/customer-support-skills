#!/usr/bin/env python3
"""Lint a customer support reply draft (Bangla or English) before it is sent.

Checks: unfilled placeholders, blame and robotic phrases, promises without a date,
refund or compensation promises, missing greeting or sign-off, ALL CAPS words,
too many exclamation marks, and length. Read-only.

Exit codes: 0 = no findings, 1 = findings, 2 = error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

PLACEHOLDER_RE = re.compile(
    r"\{\{?\s*[A-Za-z_][\w .-]*\}?\}|\[[A-Z][A-Z0-9 _-]{1,30}\]|<[A-Z][A-Z0-9_ -]{1,30}>|\bX{3,}\b"
)

BLAME = [
    r"\byou should have\b",
    r"\byou failed to\b",
    r"\byour fault\b",
    r"\bas i (already )?(said|mentioned)\b",
    r"\bas (already )?stated\b",
    r"\byou didn'?t read\b",
    r"\bobviously\b",
    r"\bclearly you\b",
    r"\bcalm down\b",
    r"আপনার ভুল",
    r"আপনি ভুল করেছেন",
    r"আগেই বলেছি",
]
ROBOTIC = [
    r"\bas per (our )?policy\b",
    r"\bkindly do the needful\b",
    r"\bdo the needful\b",
    r"\bwe regret to inform\b",
    r"\bplease be informed\b",
    r"\byour (call|request|ticket) is important to us\b",
    r"\bwe apologi[sz]e for any inconvenience( this may have caused)?\b",
    r"\bplease revert\b",
    r"\bthe same will be\b",
    r"\bit is what it is\b",
]
VAGUE_TIME = [
    r"\b(soon|shortly|asap|as soon as possible|in a while|at the earliest)\b",
    r"\bvery soon\b",
    r"শীঘ্রই",
    r"খুব তাড়াতাড়ি",
    r"যত দ্রুত সম্ভব",
]
CONCRETE_TIME_RE = re.compile(
    r"\b(\d{1,2}(:\d{2})?\s*(am|pm)|\d+\s*(hours?|hrs?|days?|business days?|working days?|minutes?|mins?)|"
    r"today|tomorrow|tonight|monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
    r"\d{4}-\d{2}-\d{2}|\d{1,2}[/.]\d{1,2}([/.]\d{2,4})?|"
    r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2})\b|"
    r"[০-৯\d]+\s*(ঘণ্টা|ঘন্টা|দিন|কার্যদিবস|মিনিট)|আজ|আগামীকাল|কাল",
    re.I,
)
PROMISE = [
    r"\bwe (will|'ll) (refund|reimburse|compensate|replace|credit)\b",
    r"\byou (will|'ll) (get|receive) (a |your |the )?(full )?(refund|replacement|compensation|credit|voucher)\b",
    r"\b(full|100%) refund\b",
    r"\bfree (replacement|delivery|month|upgrade)\b",
    r"\bguarantee(d)?\b",
    r"\bcompensation\b",
    r"রিফান্ড (দেওয়া|দেয়া) হবে",
    r"টাকা ফেরত (দেওয়া|দেয়া|পাবেন)",
    r"ক্ষতিপূরণ",
]
GREETING_RE = re.compile(
    r"^\s*(hi|hello|hey|dear|good (morning|afternoon|evening)|greetings|thanks for|thank you for|"
    r"assalamu|আসসালামু|সালাম|প্রিয়|হ্যালো|নমস্কার|শুভ (সকাল|সন্ধ্যা)|ধন্যবাদ)",
    re.I,
)
SIGNOFF_START_RE = re.compile(
    r"^\W*(regards|best|kind regards|thanks|thank you|cheers|sincerely|warmly|ধন্যবাদান্তে|শুভেচ্ছা|ধন্যবাদ)", re.I
)
SIGNOFF_NAME_RE = re.compile(r"(team|support|টিম|সাপোর্ট)\W*$", re.I)


def has_signoff(lines: list[str]) -> bool:
    """A sign-off is a line starting with a closing word, or a short line ending with team/support."""
    for line in lines[-2:]:
        if SIGNOFF_START_RE.search(line) or (len(line.split()) <= 8 and SIGNOFF_NAME_RE.search(line)):
            return True
    return False


CAPS_ALLOW = {
    "OK",
    "ID",
    "SMS",
    "OTP",
    "PIN",
    "URL",
    "FAQ",
    "VAT",
    "BDT",
    "USD",
    "COD",
    "API",
    "PDF",
    "SLA",
    "CEO",
    "BKASH",
    "NID",
    "TIN",
    "IT",
    "TV",
    "AC",
    "GB",
    "MB",
    "KG",
    "AM",
    "PM",
    "UTC",
    "BST",
    "EMI",
    "IVR",
    "ETA",
}


def _first(patterns: list[str], text: str) -> list[str]:
    hits = []
    for pat in patterns:
        m = re.search(pat, text, re.I)
        if m:
            hits.append(m.group(0))
    return hits


def script_mix(text: str) -> dict:
    bn = len(re.findall(r"[ঀ-৿]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    total = bn + latin or 1
    lang = "bn" if bn / total > 0.6 else "en" if latin / total > 0.6 else "mixed"
    return {"bangla_chars": bn, "latin_chars": latin, "language": lang}


def lint(text: str, max_words: int = 180, max_exclaim: int = 1, require_signoff: bool = True) -> list[dict]:
    findings: list[dict] = []

    def add(sev, code, msg, fix):
        findings.append({"severity": sev, "code": code, "message": msg, "fix": fix})

    stripped = text.strip()
    if not stripped:
        add("high", "empty", "draft is empty", "write the reply")
        return findings
    ph = sorted(set(PLACEHOLDER_RE.findall(stripped)))
    if ph:
        add("high", "placeholder", f"unfilled placeholder(s): {', '.join(ph)}", "replace with real values or remove")
    for hit in _first(BLAME, stripped):
        add(
            "high", "blame", f"blaming or condescending phrase: '{hit}'", "describe the fix, not the customer's mistake"
        )
    for hit in _first(PROMISE, stripped):
        add(
            "high",
            "promise",
            f"refund/compensation promise: '{hit}'",
            "confirm it is allowed by the written policy and approved before sending",
        )
    for hit in _first(ROBOTIC, stripped):
        add("medium", "robotic", f"robotic or stiff phrase: '{hit}'", "say it plainly, like a person")
    vague = _first(VAGUE_TIME, stripped)
    if vague and not CONCRETE_TIME_RE.search(stripped):
        add("medium", "vague-time", f"timeline without a date or time: '{vague[0]}'", "give a time frame or a date")
    first_line = stripped.splitlines()[0]
    if not GREETING_RE.search(first_line):
        add("low", "greeting", "no greeting on the first line", "start with a greeting and the customer's name")
    lines = [ln for ln in stripped.splitlines() if ln.strip()]
    if require_signoff and not has_signoff(lines):
        add("low", "signoff", "no sign-off in the last lines", "end with a sign-off and agent or team name")
    caps = [w for w in re.findall(r"\b[A-Z]{3,}\b", stripped) if w not in CAPS_ALLOW]
    if caps:
        add(
            "medium",
            "caps",
            f"ALL CAPS word(s): {', '.join(sorted(set(caps)))}",
            "use normal case; caps read as shouting",
        )
    n_ex = stripped.count("!")
    if n_ex > max_exclaim:
        add("low", "exclamation", f"{n_ex} exclamation marks (max {max_exclaim})", "use at most one")
    words = len(re.findall(r"\S+", stripped))
    if words > max_words:
        add("medium", "length", f"{words} words (max {max_words})", "cut to the answer, the next step and the timeline")
    return findings


def read_input(path: str, encoding: str = "utf-8-sig") -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding=encoding) as fh:
        return fh.read()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", help="draft reply file (.txt/.md), or - for stdin")
    p.add_argument("--max-words", type=int, default=180, help="word limit (default 180)")
    p.add_argument("--max-exclaim", type=int, default=1, help="exclamation marks allowed (default 1)")
    p.add_argument("--chat", action="store_true", help="live chat message: no sign-off required, 80-word limit")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        text = read_input(args.path)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    max_words = 80 if args.chat and args.max_words == 180 else args.max_words
    findings = lint(text, max_words=max_words, max_exclaim=args.max_exclaim, require_signoff=not args.chat)
    mix = script_mix(text)
    if args.json:
        print(json.dumps({"language": mix, "findings": findings}, indent=2, ensure_ascii=False))
    else:
        print(f"language: {mix['language']} (bangla {mix['bangla_chars']}, latin {mix['latin_chars']})")
        for f in findings:
            print(f"[{f['severity'].upper()}] {f['code']}: {f['message']}  fix: {f['fix']}")
        if not findings:
            print("OK: no findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

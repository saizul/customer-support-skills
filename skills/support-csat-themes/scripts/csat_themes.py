#!/usr/bin/env python3
"""Analyse a CSAT or NPS feedback CSV: score, themes with example quotes, and weekly trend.

Detects the score, comment and date columns, the scale (1-5 CSAT or 0-10 NPS), tags each
comment with themes from an English and Bangla keyword dictionary, and ranks the themes
that drive negative scores. Read-only.

Exit codes: 0 = ok, 1 = below the --target score, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import re
import sys

THEMES: dict[str, list[str]] = {
    "delivery": [
        r"deliver",
        r"courier",
        r"shipping",
        r"\blate\b",
        r"arriv",
        r"parcel",
        r"ডেলিভারি",
        r"কুরিয়ার",
        r"পার্সেল",
        r"দেরি",
        r"দেরিতে",
    ],
    "product quality": [
        r"quality",
        r"broken",
        r"damaged",
        r"defect",
        r"fake",
        r"original",
        r"size",
        r"\bfit\b",
        r"মান",
        r"নষ্ট",
        r"ভাঙা",
        r"নকল",
        r"সাইজ",
    ],
    "price and value": [
        r"price",
        r"expensive",
        r"cheap",
        r"value",
        r"discount",
        r"overpriced",
        r"দাম",
        r"বেশি দাম",
        r"ছাড়",
        r"অফার",
    ],
    "support experience": [
        r"support",
        r"agent",
        r"staff",
        r"rude",
        r"helpful",
        r"friendly",
        r"polite",
        r"service",
        r"ব্যবহার",
        r"সাপোর্ট",
        r"সহায়তা",
        r"আন্তরিক",
    ],
    "response time": [
        r"response",
        r"respond",
        r"repl(y|ied)",
        r"waiting",
        r"no answer",
        r"slow to",
        r"took (so )?long",
        r"উত্তর",
        r"রিপ্লাই",
        r"অপেক্ষা",
        r"সাড়া",
    ],
    "refund and return": [r"refund", r"return", r"exchange", r"money back", r"রিফান্ড", r"ফেরত", r"রিটার্ন", r"এক্সচেঞ্জ"],
    "payment": [
        r"payment",
        r"bkash",
        r"nagad",
        r"card",
        r"charged",
        r"cod\b",
        r"cash on delivery",
        r"পেমেন্ট",
        r"বিকাশ",
        r"নগদ",
        r"টাকা কেটে",
    ],
    "app and website": [
        r"\bapp\b",
        r"website",
        r"site",
        r"checkout",
        r"login",
        r"crash",
        r"bug",
        r"slow",
        r"অ্যাপ",
        r"ওয়েবসাইট",
        r"লগইন",
    ],
    "packaging": [r"packag", r"box", r"wrap", r"প্যাকেট", r"প্যাকেজিং"],
}
HEADER_ALIASES = {
    "score": ["score", "rating", "csat", "nps", "csat_score", "nps_score", "satisfaction", "stars", "rate"],
    "comment": ["comment", "comments", "feedback", "text", "reason", "verbatim", "review", "message", "remarks"],
    "date": ["date", "created_at", "created", "submitted", "submitted_at", "timestamp", "time", "responded_at"],
}
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def map_headers(fieldnames: list[str]) -> dict[str, str]:
    norm = {f.strip().lower().replace(" ", "_"): f for f in fieldnames}
    out = {}
    for key, aliases in HEADER_ALIASES.items():
        for a in aliases:
            if a in norm:
                out[key] = norm[a]
                break
        if key not in out:
            for n, orig in norm.items():
                if any(a in n for a in aliases):
                    out[key] = orig
                    break
    return out


def parse_score(value: str) -> float | None:
    value = (value or "").strip().translate(BN_DIGITS)
    m = re.match(r"^(\d+(\.\d+)?)", value)
    return float(m.group(1)) if m else None


def parse_date(value: str) -> dt.date | None:
    value = (value or "").strip()
    for candidate in (value[:19], value[:16], value[:10]):
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                return dt.datetime.strptime(candidate, fmt).date()
            except ValueError:
                continue
    return None


def tag_themes(comment: str) -> list[str]:
    return [t for t, pats in THEMES.items() if any(re.search(p, comment, re.I) for p in pats)]


def detect_scale(scores: list[float]) -> str:
    return "nps" if any(s > 5 or s == 0 for s in scores) else "csat"


def score_summary(scores: list[float], scale: str) -> dict:
    n = len(scores)
    if not n:
        return {"responses": 0}
    if scale == "nps":
        promoters = sum(1 for s in scores if s >= 9)
        detractors = sum(1 for s in scores if s <= 6)
        return {
            "responses": n,
            "nps": round(100 * (promoters - detractors) / n, 1),
            "promoters_pct": round(100 * promoters / n, 1),
            "detractors_pct": round(100 * detractors / n, 1),
            "average": round(sum(scores) / n, 2),
        }
    satisfied = sum(1 for s in scores if s >= 4)
    return {"responses": n, "csat_pct": round(100 * satisfied / n, 1), "average": round(sum(scores) / n, 2)}


def is_negative(score: float, scale: str) -> bool:
    return score <= 6 if scale == "nps" else score <= 2


def analyse(text: str, scale: str | None = None, quotes: int = 2, quote_len: int = 120) -> dict:
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    if not reader.fieldnames:
        raise ValueError("CSV has no header row")
    cols = map_headers(list(reader.fieldnames))
    if "score" not in cols:
        raise ValueError("no score/rating column found")
    rows = []
    skipped = 0
    for r in reader:
        s = parse_score(r.get(cols["score"], ""))
        if s is None:
            skipped += 1
            continue
        comment = (r.get(cols.get("comment", ""), "") or "").strip()
        rows.append({"score": s, "comment": comment, "date": parse_date(r.get(cols.get("date", ""), "") or "")})
    if not rows:
        raise ValueError("no rows with a numeric score")
    scale = scale or detect_scale([r["score"] for r in rows])
    overall = score_summary([r["score"] for r in rows], scale)
    themes: dict[str, dict] = {}
    for r in rows:
        r["themes"] = tag_themes(r["comment"]) if r["comment"] else []
        for t in r["themes"]:
            th = themes.setdefault(t, {"theme": t, "mentions": 0, "negative": 0, "examples": []})
            th["mentions"] += 1
            if is_negative(r["score"], scale):
                th["negative"] += 1
                if len(th["examples"]) < quotes:
                    c = r["comment"]
                    th["examples"].append(c if len(c) <= quote_len else c[: quote_len - 3].rstrip() + "...")
    ranked = sorted(themes.values(), key=lambda t: (-t["negative"], -t["mentions"], t["theme"]))
    for t in ranked:
        t["negative_share_pct"] = round(100 * t["negative"] / t["mentions"], 1)
    weekly: dict[str, list[float]] = {}
    for r in rows:
        if r["date"]:
            y, w, _ = r["date"].isocalendar()
            weekly.setdefault(f"{y}-W{w:02d}", []).append(r["score"])
    trend = [{"week": k, **score_summary(v, scale)} for k, v in sorted(weekly.items())]
    untagged = sum(1 for r in rows if r["comment"] and not r["themes"])
    return {
        "scale": scale,
        "overall": overall,
        "themes": ranked,
        "weekly": trend,
        "comments": sum(1 for r in rows if r["comment"]),
        "untagged_comments": untagged,
        "skipped_rows": skipped,
    }


def headline(o: dict, scale: str) -> str:
    if scale == "nps":
        return f"NPS {o['nps']:+.0f} (promoters {o['promoters_pct']}%, detractors {o['detractors_pct']}%)"
    return f"CSAT {o['csat_pct']}% (4-5 of 5), average {o['average']}"


def read_input(path: str, encoding: str = "utf-8-sig") -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding=encoding) as fh:
        return fh.read()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", help="feedback CSV, or - for stdin")
    p.add_argument("--scale", choices=["csat", "nps"], help="force the scale (default: detect)")
    p.add_argument("--quotes", type=int, default=2, help="example quotes per theme (default 2)")
    p.add_argument("--target", type=float, help="target CSAT %% or NPS; exit 1 when below it")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        text = read_input(args.path)
        result = analyse(text, args.scale, args.quotes)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    o, scale = result["overall"], result["scale"]
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{headline(o, scale)} from {o['responses']} responses")
        print("\n| Theme | Mentions | Negative | Negative share | Example |")
        print("| --- | --- | --- | --- | --- |")
        for t in result["themes"]:
            ex = t["examples"][0] if t["examples"] else ""
            print(f"| {t['theme']} | {t['mentions']} | {t['negative']} | {t['negative_share_pct']}% | {ex} |")
        if result["weekly"]:
            print("\nWeekly:")
            for w in result["weekly"]:
                print(f"  {w['week']}: {headline(w, scale)}, n={w['responses']}")
        print(f"\nUntagged comments: {result['untagged_comments']}; skipped rows: {result['skipped_rows']}")
    current = o.get("nps") if scale == "nps" else o.get("csat_pct")
    return 1 if args.target is not None and current is not None and current < args.target else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Triage a support tickets CSV: category, priority P1-P4 and SLA due time per ticket.

Rules are English and Bangla keyword matches (Banglish included). Headers are detected
flexibly (id, subject, body/message/description, created_at/date, channel, tier/plan).
Read-only unless --out is given.

Exit codes: 0 = no P1 tickets, 1 = at least one P1 ticket, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import re
import sys

CATEGORIES: list[tuple[str, list[str]]] = [
    (
        "spam/other",
        [r"\bseo services\b", r"\bguest post\b", r"\bbacklinks?\b", r"\bcrypto investment\b", r"\bloan offer\b"],
    ),
    (
        "refund/return",
        [
            r"\brefund",
            r"\breturn",
            r"\bexchange\b",
            r"\bmoney back\b",
            r"\bcancel(l?ed|lation)? (my )?order\b",
            r"রিফান্ড",
            r"ফেরত",
            r"রিটার্ন",
            r"এক্সচেঞ্জ",
            r"বদল",
            r"\btaka ferot\b",
            r"\bferot\b",
        ],
    ),
    (
        "billing/payment",
        [
            r"\bcharged twice\b",
            r"\bdouble charge",
            r"\bcharged\b",
            r"\bpayment\b",
            r"\binvoice\b",
            r"\bbilling\b",
            r"\bbkash\b",
            r"\bnagad\b",
            r"\brocket\b",
            r"\bcard\b",
            r"\bsubscription\b",
            r"\bdeducted\b",
            r"টাকা কেটে",
            r"টাকা কাটা",
            r"পেমেন্ট",
            r"বিকাশ",
            r"নগদ",
            r"বিল",
            r"\btaka kete\b",
            r"\btaka kata\b",
        ],
    ),
    (
        "delivery",
        [
            r"\bdeliver",
            r"\bshipping\b",
            r"\bshipment\b",
            r"\bcourier\b",
            r"\btracking\b",
            r"\bparcel\b",
            r"\bnot (yet )?(arrived|received)\b",
            r"\bwhere is my order\b",
            r"\blate\b",
            r"ডেলিভারি",
            r"পার্সেল",
            r"কুরিয়ার",
            r"পাইনি",
            r"পৌঁছায়নি",
            r"\bpai ?ni\b",
            r"\bashe ?ni\b",
        ],
    ),
    (
        "account/login",
        [
            r"\blog ?in\b",
            r"\bsign ?in\b",
            r"\bpassword\b",
            r"\botp\b",
            r"\blocked\b",
            r"\bhacked\b",
            r"\baccount\b",
            r"\bverification code\b",
            r"পাসওয়ার্ড",
            r"লগইন",
            r"অ্যাকাউন্ট",
            r"একাউন্ট",
            r"ওটিপি",
            r"হ্যাক",
        ],
    ),
    (
        "bug/technical",
        [
            r"\bbug\b",
            r"\berror\b",
            r"\bcrash",
            r"\bnot working\b",
            r"\bdoesn'?t work\b",
            r"\bbroken\b",
            r"\bblank (page|screen)\b",
            r"\b500\b",
            r"\bfreez",
            r"\bslow\b",
            r"\bdown\b",
            r"কাজ করছে না",
            r"সমস্যা",
            r"এরর",
            r"ক্র্যাশ",
            r"\bkaj korche na\b",
        ],
    ),
    (
        "complaint",
        [
            r"\bworst\b",
            r"\bterrible\b",
            r"\bdisappointed\b",
            r"\brude\b",
            r"\bscam\b",
            r"\bfraud\b",
            r"\bunacceptable\b",
            r"\bcomplain",
            r"অভিযোগ",
            r"বাজে",
            r"প্রতারণা",
            r"খারাপ ব্যবহার",
        ],
    ),
    (
        "how-to",
        [
            r"\bhow (do|can|to)\b",
            r"\bwhere can i\b",
            r"\bis it possible\b",
            r"\bcan i\b",
            r"\bdo you (have|offer)\b",
            r"কিভাবে",
            r"কীভাবে",
            r"কোথায়",
            r"\bkivabe\b",
        ],
    ),
]

# Signals that raise priority. P1 = urgent risk to money, security or legal; P2 = customer blocked.
P1_SIGNALS = [
    r"\bhacked\b",
    r"\bfraud\b",
    r"\bunauthori[sz]ed\b",
    r"\bcharged twice\b",
    r"\bdouble charge",
    r"\bstolen\b",
    r"\blawyer\b",
    r"\blegal action\b",
    r"\bconsumer court\b",
    r"\bpolice\b",
    r"\bdata (leak|breach)\b",
    r"\beveryone\b.*\b(down|not working)\b",
    r"\bsite is down\b",
    r"\boutage\b",
    r"হ্যাক",
    r"প্রতারণা",
    r"দুইবার টাকা",
    r"দুবার টাকা",
    r"ভোক্তা অধিকার",
    r"মামলা",
    r"পুলিশ",
]
P2_SIGNALS = [
    r"\burgent\b",
    r"\basap\b",
    r"\bimmediately\b",
    r"\bcan'?t (log ?in|access|pay|order|checkout)\b",
    r"\bcannot (log ?in|access|pay|order|checkout)\b",
    r"\blocked out\b",
    r"\bnot received\b",
    r"\bdeducted\b",
    r"টাকা কেটে",
    r"জরুরি",
    r"এখনই",
    r"পাইনি",
    r"ঢুকতে পারছি না",
]
BASE_PRIORITY = {
    "billing/payment": 2,
    "account/login": 2,
    "refund/return": 3,
    "delivery": 3,
    "bug/technical": 3,
    "complaint": 3,
    "how-to": 4,
    "spam/other": 4,
}
SLA_HOURS = {1: 2, 2: 8, 3: 24, 4: 72}
HEADER_ALIASES = {
    "id": ["id", "ticket_id", "ticket", "ticket id", "#", "number"],
    "subject": ["subject", "title", "topic"],
    "body": ["body", "message", "description", "text", "content", "comment", "details"],
    "created_at": ["created_at", "created", "date", "created date", "timestamp", "received", "time"],
    "channel": ["channel", "source", "via", "medium"],
    "tier": ["tier", "plan", "segment", "customer_tier", "priority_customer", "vip"],
}
VIP_TIERS = {"vip", "enterprise", "premium", "gold", "platinum", "business", "pro", "yes", "true"}
PUBLIC_CHANNELS = {"facebook", "facebook comment", "twitter", "x", "review", "app store", "play store", "google review"}


def map_headers(fieldnames: list[str]) -> dict[str, str]:
    norm = {f.strip().lower().replace("-", "_"): f for f in fieldnames}
    out = {}
    for key, aliases in HEADER_ALIASES.items():
        for a in aliases:
            a2 = a.replace("-", "_")
            if a2 in norm:
                out[key] = norm[a2]
                break
    return out


def parse_time(value: str) -> dt.datetime | None:
    value = (value or "").strip()
    if not value:
        return None
    for fmt in (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M",
        "%Y-%m-%d",
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y",
        "%d-%m-%Y %H:%M",
        "%d-%m-%Y",
    ):
        try:
            return dt.datetime.strptime(value.replace("Z", "")[:19], fmt)
        except ValueError:
            continue
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def _any(patterns: list[str], text: str) -> str | None:
    for pat in patterns:
        m = re.search(pat, text, re.I)
        if m:
            return m.group(0)
    return None


def classify(text: str) -> tuple[str, list[str]]:
    scores: list[tuple[int, int, str, list[str]]] = []
    for order, (cat, pats) in enumerate(CATEGORIES):
        hits = [m.group(0) for p in pats if (m := re.search(p, text, re.I))]
        if hits:
            scores.append((len(hits), -order, cat, hits))
    if not scores:
        return "spam/other", []
    # spam wins outright when it matches; otherwise most hits, ties broken by list order
    spam = [s for s in scores if s[2] == "spam/other"]
    best = spam[0] if spam else max(scores)
    return best[2], best[3]


def triage_ticket(row: dict, cols: dict[str, str]) -> dict:
    subject = row.get(cols.get("subject", ""), "") or ""
    body = row.get(cols.get("body", ""), "") or ""
    text = f"{subject}\n{body}"
    category, hits = classify(text)
    priority = BASE_PRIORITY[category]
    reasons = [f"category {category}"]
    p1 = _any(P1_SIGNALS, text)
    p2 = _any(P2_SIGNALS, text)
    if p1:
        priority, reasons = 1, reasons + [f"urgent signal '{p1}'"]
    elif p2 and priority > 2:
        priority, reasons = 2, reasons + [f"blocking signal '{p2}'"]
    tier = (row.get(cols.get("tier", ""), "") or "").strip().lower()
    if tier in VIP_TIERS and priority > 1 and category != "spam/other":
        priority -= 1
        reasons.append(f"tier {tier}")
    channel = (row.get(cols.get("channel", ""), "") or "").strip().lower()
    if channel in PUBLIC_CHANNELS and priority > 2 and category == "complaint":
        priority -= 1
        reasons.append(f"public channel {channel}")
    created = parse_time(row.get(cols.get("created_at", ""), ""))
    due = created + dt.timedelta(hours=SLA_HOURS[priority]) if created else None
    return {
        "id": row.get(cols.get("id", ""), "") or "",
        "subject": subject.strip()[:80],
        "category": category,
        "priority": f"P{priority}",
        "sla_hours": SLA_HOURS[priority],
        "due": due.strftime("%Y-%m-%d %H:%M") if due else "",
        "keywords": ", ".join(dict.fromkeys(hits))[:80],
        "reason": "; ".join(reasons),
    }


def triage(text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    if not reader.fieldnames:
        raise ValueError("CSV has no header row")
    cols = map_headers(list(reader.fieldnames))
    if "subject" not in cols and "body" not in cols:
        raise ValueError("CSV needs a subject or body/message column")
    rows = [triage_ticket(r, cols) for r in reader]
    for i, r in enumerate(rows, 1):
        r["id"] = r["id"] or str(i)
    rows.sort(key=lambda r: (r["priority"], r["due"] or "9999"))
    return rows


def summary(rows: list[dict]) -> dict:
    out: dict = {"total": len(rows), "by_priority": {}, "by_category": {}}
    for r in rows:
        out["by_priority"][r["priority"]] = out["by_priority"].get(r["priority"], 0) + 1
        out["by_category"][r["category"]] = out["by_category"].get(r["category"], 0) + 1
    return out


def read_input(path: str, encoding: str = "utf-8-sig") -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding=encoding) as fh:
        return fh.read()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", help="tickets CSV, or - for stdin")
    p.add_argument("--json", action="store_true", help="print JSON")
    p.add_argument("--out", help="write the triaged tickets to this CSV file")
    args = p.parse_args(argv)
    try:
        text = read_input(args.path)
        rows = triage(text)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["id"])
            w.writeheader()
            w.writerows(rows)
    if args.json:
        print(json.dumps({"summary": summary(rows), "tickets": rows}, indent=2, ensure_ascii=False))
    else:
        print("| ID | Priority | Category | Due | Subject | Why |")
        print("| --- | --- | --- | --- | --- | --- |")
        for r in rows:
            print(f"| {r['id']} | {r['priority']} | {r['category']} | {r['due']} | {r['subject']} | {r['reason']} |")
        s = summary(rows)
        print("\n" + ", ".join(f"{k}: {v}" for k, v in sorted(s["by_priority"].items())) + f" (total {s['total']})")
    return 1 if any(r["priority"] == "P1" for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())

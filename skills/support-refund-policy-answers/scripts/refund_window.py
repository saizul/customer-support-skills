#!/usr/bin/env python3
"""Check a refund, return or exchange request against a written policy window.

Computes the last eligible day (calendar or business days, from purchase or delivery),
how many days are left or how late the request is, and applies condition rules
(opened, used, final sale, damaged or wrong item). The policy values come from the
company's written policy; this script only does the date arithmetic. Read-only.

Exit codes: 0 = eligible, 1 = not eligible or needs human review, 2 = error.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys

WEEKDAYS = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
SELLER_FAULT = {"damaged", "wrong-item", "defective", "missing-parts"}
KNOWN_CONDITIONS = SELLER_FAULT | {"opened", "used", "final-sale", "no-receipt", "tags-removed"}


def parse_date(value: str) -> dt.date:
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return dt.datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"cannot read date '{value}' (use YYYY-MM-DD or DD/MM/YYYY)")


def add_days(start: dt.date, days: int, business: bool, weekend: set[int], holidays: set[dt.date]) -> dt.date:
    if not business:
        return start + dt.timedelta(days=days)
    d, left = start, days
    while left > 0:
        d += dt.timedelta(days=1)
        if d.weekday() not in weekend and d not in holidays:
            left -= 1
    return d


def check(
    purchased: dt.date,
    requested: dt.date,
    window_days: int,
    delivered: dt.date | None = None,
    start: str = "delivery",
    business: bool = False,
    weekend: set[int] | None = None,
    holidays: set[dt.date] | None = None,
    conditions: set[str] | None = None,
    excluded: set[str] | None = None,
    defect_window_days: int | None = None,
) -> dict:
    weekend = weekend if weekend is not None else {4, 5}
    holidays = holidays or set()
    conditions = conditions or set()
    excluded = excluded if excluded is not None else {"used", "final-sale"}
    reasons: list[str] = []
    if requested < purchased:
        raise ValueError("request date is before the purchase date")
    if start == "delivery" and delivered is None:
        reasons.append("no delivery date given; counted from purchase (ask for the delivery date)")
        base = purchased
        review = True
    else:
        base = delivered if start == "delivery" and delivered else purchased
        review = False
    last_day = add_days(base, window_days, business, weekend, holidays)
    fault = conditions & SELLER_FAULT
    if fault and defect_window_days is not None:
        last_day = max(last_day, add_days(base, defect_window_days, business, weekend, holidays))
    days_left = (last_day - requested).days
    in_window = days_left >= 0
    blocked = sorted((conditions & excluded) - SELLER_FAULT) if not fault else []
    if in_window:
        reasons.append(f"request is inside the window (last day {last_day.isoformat()})")
    else:
        reasons.append(f"request is {-days_left} day(s) after the last day {last_day.isoformat()}")
    if fault:
        reasons.append(f"seller-fault condition: {', '.join(sorted(fault))}; condition exclusions do not apply")
    for c in blocked:
        reasons.append(f"condition '{c}' is excluded by the policy")
    if in_window and not blocked:
        decision = "review" if review else "eligible"
    elif not in_window and fault:
        decision = "review"
        reasons.append("seller fault outside the window: escalate; local consumer law may still apply")
    else:
        decision = "not-eligible"
    return {
        "decision": decision,
        "window_start": base.isoformat(),
        "window_days": window_days,
        "business_days": business,
        "last_eligible_day": last_day.isoformat(),
        "requested": requested.isoformat(),
        "days_left": days_left,
        "conditions": sorted(conditions),
        "reasons": reasons,
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--purchased", required=True, help="purchase or order date (YYYY-MM-DD or DD/MM/YYYY)")
    p.add_argument("--delivered", help="delivery date")
    p.add_argument("--requested", help="date the customer asked (default: today)")
    p.add_argument("--window-days", type=int, required=True, help="days allowed by the written policy")
    p.add_argument("--start", choices=["delivery", "purchase"], default="delivery", help="window starts from")
    p.add_argument("--business-days", action="store_true", help="count business days, skipping weekend and holidays")
    p.add_argument("--weekend", default="fri,sat", help="weekend days for business-day counting (default fri,sat)")
    p.add_argument("--holiday", action="append", default=[], help="holiday date to skip (repeatable)")
    p.add_argument(
        "--condition", default="", help="comma list: opened, used, final-sale, damaged, wrong-item, defective, ..."
    )
    p.add_argument(
        "--excluded", default="used,final-sale", help="conditions the policy excludes (default used,final-sale)"
    )
    p.add_argument("--defect-window-days", type=int, help="longer window for damaged, defective or wrong items")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        conditions = {c.strip().lower() for c in args.condition.split(",") if c.strip()}
        unknown = conditions - KNOWN_CONDITIONS
        if unknown:
            raise ValueError(f"unknown condition(s): {', '.join(sorted(unknown))}")
        weekend = {WEEKDAYS[d.strip().lower()[:3]] for d in args.weekend.split(",") if d.strip()}
        result = check(
            purchased=parse_date(args.purchased),
            requested=parse_date(args.requested) if args.requested else dt.date.today(),
            window_days=args.window_days,
            delivered=parse_date(args.delivered) if args.delivered else None,
            start=args.start,
            business=args.business_days,
            weekend=weekend,
            holidays={parse_date(h) for h in args.holiday},
            conditions=conditions,
            excluded={c.strip().lower() for c in args.excluded.split(",") if c.strip()},
            defect_window_days=args.defect_window_days,
        )
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"decision: {result['decision'].upper()}")
        print(
            f"window: {result['window_days']} {'business' if result['business_days'] else 'calendar'} days "
            f"from {result['window_start']}; last eligible day {result['last_eligible_day']}"
        )
        print(f"requested {result['requested']} ({result['days_left']} day(s) left)")
        for r in result["reasons"]:
            print(f"  - {r}")
    return 0 if result["decision"] == "eligible" else 1


if __name__ == "__main__":
    sys.exit(main())

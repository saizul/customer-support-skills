import datetime as dt
import json

from conftest import load_script, run_script

SKILL, SCRIPT = "support-refund-policy-answers", "refund_window.py"
rw = load_script(SKILL, SCRIPT)
D = dt.date


def test_inside_window_from_delivery():
    r = rw.check(D(2026, 11, 20), D(2026, 11, 29), 7, delivered=D(2026, 11, 24))
    assert r["decision"] == "eligible" and r["last_eligible_day"] == "2026-12-01" and r["days_left"] == 2


def test_late_request():
    r = rw.check(D(2026, 11, 20), D(2026, 12, 5), 7, delivered=D(2026, 11, 24))
    assert r["decision"] == "not-eligible" and r["days_left"] == -4


def test_missing_delivery_date_needs_review():
    r = rw.check(D(2026, 11, 20), D(2026, 11, 22), 7)
    assert r["decision"] == "review" and "ask for the delivery date" in r["reasons"][0]


def test_purchase_start_and_last_day_inclusive():
    r = rw.check(D(2026, 11, 20), D(2026, 11, 27), 7, start="purchase")
    assert r["decision"] == "eligible" and r["days_left"] == 0


def test_business_days_skip_fri_sat_and_holidays():
    # 2026-12-10 is a Thursday; next business days: Sun 13, Mon 14, Tue 15, (16 holiday), Wed 17
    r = rw.check(D(2026, 12, 10), D(2026, 12, 10), 4, start="purchase", business=True, holidays={D(2026, 12, 16)})
    assert r["last_eligible_day"] == "2026-12-17"
    r = rw.check(D(2026, 12, 10), D(2026, 12, 10), 2, start="purchase", business=True, weekend={5, 6})
    assert r["last_eligible_day"] == "2026-12-14"  # Fri 11, Mon 14 with a Sat-Sun weekend


def test_conditions():
    r = rw.check(D(2026, 11, 20), D(2026, 11, 22), 7, start="purchase", conditions={"used"})
    assert r["decision"] == "not-eligible" and any("'used'" in x for x in r["reasons"])
    r = rw.check(D(2026, 11, 20), D(2026, 11, 22), 7, start="purchase", conditions={"opened"})
    assert r["decision"] == "eligible"
    r = rw.check(D(2026, 11, 20), D(2026, 11, 22), 7, start="purchase", conditions={"opened"}, excluded={"opened"})
    assert r["decision"] == "not-eligible"


def test_seller_fault():
    r = rw.check(
        D(2026, 11, 1), D(2026, 11, 20), 7, start="purchase", conditions={"damaged", "used"}, defect_window_days=30
    )
    assert r["decision"] == "eligible" and r["last_eligible_day"] == "2026-12-01"
    r = rw.check(D(2026, 11, 1), D(2026, 11, 20), 7, start="purchase", conditions={"wrong-item"})
    assert r["decision"] == "review"


def test_request_before_purchase_is_error():
    try:
        rw.check(D(2026, 11, 20), D(2026, 11, 1), 7)
    except ValueError:
        pass
    else:
        raise AssertionError


def test_parse_date_formats():
    assert rw.parse_date("24/11/2026") == D(2026, 11, 24) == rw.parse_date("2026-11-24") == rw.parse_date("24.11.2026")


def test_cli():
    base = ["--purchased", "2026-11-20", "--delivered", "24/11/2026", "--window-days", "7"]
    r = run_script(SKILL, SCRIPT, *base, "--requested", "2026-11-29")
    assert r.returncode == 0 and "ELIGIBLE" in r.stdout
    r = run_script(SKILL, SCRIPT, *base, "--requested", "2026-12-05", "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["decision"] == "not-eligible"
    r = run_script(SKILL, SCRIPT, *base, "--condition", "smelly")
    assert r.returncode == 2 and "unknown condition" in r.stderr
    assert run_script(SKILL, SCRIPT, "--purchased", "yesterday", "--window-days", "7").returncode == 2

import csv
import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "support-ticket-triage", "triage.py"
tr = load_script(SKILL, SCRIPT)


def by_id():
    return {r["id"]: r for r in tr.triage((FIXTURES / "tickets.csv").read_text())}


def test_categories():
    r = by_id()
    assert r["T-101"]["category"] == "delivery"
    assert r["T-102"]["category"] == "how-to"
    assert r["T-103"]["category"] == "billing/payment"
    assert r["T-104"]["category"] == "refund/return"
    assert r["T-105"]["category"] == "bug/technical"
    assert r["T-106"]["category"] == "spam/other"
    assert r["T-107"]["category"] == "account/login"
    assert r["T-108"]["category"] == "complaint"
    assert r["T-109"]["category"] == "billing/payment"
    assert r["T-110"]["category"] == "account/login"


def test_priorities_and_sla():
    r = by_id()
    assert r["T-103"]["priority"] == "P1" and r["T-103"]["due"] == "2026-12-07 11:20"
    assert r["T-110"]["priority"] == "P1"
    assert r["T-101"]["priority"] == "P2"  # পাইনি is a blocking signal
    assert r["T-109"]["priority"] == "P2" and r["T-109"]["due"] == "2026-12-07 18:20"  # day-first date
    assert r["T-105"]["priority"] == "P2" and "tier vip" in r["T-105"]["reason"]
    assert r["T-108"]["priority"] == "P2" and "public channel" in r["T-108"]["reason"]
    assert r["T-102"]["priority"] == "P4" and r["T-102"]["sla_hours"] == 72
    assert r["T-106"]["priority"] == "P4"


def test_sorted_by_priority():
    rows = tr.triage((FIXTURES / "tickets.csv").read_text())
    assert [x["priority"] for x in rows] == sorted(x["priority"] for x in rows)


def test_header_aliases_and_missing_columns():
    rows = tr.triage("title,description\nRefund please,I want my money back\n")
    assert rows[0]["category"] == "refund/return" and rows[0]["id"] == "1" and rows[0]["due"] == ""
    try:
        tr.triage("foo,bar\n1,2\n")
    except ValueError as exc:
        assert "subject or body" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_banglish():
    rows = tr.triage("subject,body\norder,amar parcel ekhono pai ni\n")
    assert rows[0]["category"] == "delivery" and rows[0]["priority"] == "P3"


def test_cli(tmp_path):
    out = tmp_path / "out.csv"
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "tickets.csv"), "--out", str(out))
    assert r.returncode == 1 and "| T-103 | P1 |" in r.stdout
    assert len(list(csv.DictReader(out.open()))) == 10
    r = run_script(SKILL, SCRIPT, "-", "--json", stdin="subject\nHow do I reset my password?\n")
    data = json.loads(r.stdout)
    assert r.returncode == 0 and data["summary"]["total"] == 1
    assert run_script(SKILL, SCRIPT, str(tmp_path / "none.csv")).returncode == 2

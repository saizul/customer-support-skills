import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "support-csat-themes", "csat_themes.py"
ct = load_script(SKILL, SCRIPT)


def test_csat_overall_and_themes():
    r = ct.analyse((FIXTURES / "feedback-csat.csv").read_text())
    assert r["scale"] == "csat" and r["skipped_rows"] == 1
    o = r["overall"]
    assert o["responses"] == 10 and o["csat_pct"] == 60.0  # 6 of 10 scored 4-5 (Bangla digit ৪ counts)
    themes = {t["theme"]: t for t in r["themes"]}
    assert r["themes"][0]["theme"] == "delivery"
    assert themes["delivery"]["mentions"] == 3 and themes["delivery"]["negative"] == 2
    assert themes["response time"]["negative"] == 1
    assert themes["refund and return"]["negative_share_pct"] == 100.0
    assert "packaging" in themes
    assert any("late" in e for e in themes["delivery"]["examples"])


def test_weekly_trend():
    weeks = {w["week"]: w for w in ct.analyse((FIXTURES / "feedback-csat.csv").read_text())["weekly"]}
    assert set(weeks) == {"2026-W47", "2026-W48"}
    assert weeks["2026-W47"]["responses"] == 5 and weeks["2026-W47"]["csat_pct"] == 40.0
    assert weeks["2026-W48"]["csat_pct"] == 80.0


def test_nps_detection():
    r = ct.analyse((FIXTURES / "feedback-nps.csv").read_text())
    assert r["scale"] == "nps"
    assert r["overall"]["nps"] == 0.0  # 2 promoters, 2 detractors of 5
    themes = {t["theme"] for t in r["themes"]}
    assert {"price and value", "app and website", "delivery"} <= themes


def test_force_scale_and_quote_truncation():
    long = "delivery " + "x" * 300
    r = ct.analyse(f"rating,comment\n1,{long}\n2,late\n", scale="csat", quote_len=50)
    ex = r["themes"][0]["examples"][0]
    assert len(ex) == 50 and ex.endswith("...")


def test_errors():
    for bad in ("comment\nhello\n", "score\nabc\n", ""):
        try:
            ct.analyse(bad)
        except ValueError:
            continue
        raise AssertionError(bad)


def test_cli():
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "feedback-csat.csv"))
    assert r.returncode == 0 and "CSAT 60.0%" in r.stdout and "| delivery |" in r.stdout
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "feedback-csat.csv"), "--target", "85")
    assert r.returncode == 1
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "feedback-nps.csv"), "--json")
    assert json.loads(r.stdout)["overall"]["promoters_pct"] == 40.0
    assert run_script(SKILL, SCRIPT, "missing.csv").returncode == 2

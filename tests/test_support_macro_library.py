import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "support-macro-library", "macro_lint.py"
ml = load_script(SKILL, SCRIPT)


def msgs(findings):
    return " | ".join(f"{f['id']}: {f['message']}" for f in findings)


def test_good_library():
    rows = ml.load((FIXTURES / "macros.csv").read_text())
    assert len(rows) == 4 and ml.lint(rows) == []


def test_bad_library():
    text = msgs(ml.lint(ml.load((FIXTURES / "macros-bad.csv").read_text())))
    assert "refund_amount" in text  # unknown placeholder
    assert "malformed placeholder" in text  # {customer_name}
    assert "duplicate id" in text
    assert "duplicate title" in text
    assert "no Bangla script" in text  # cod-bn
    assert "no 'en' version" in text and "cod" in text
    assert "no 'bn' version" in text
    assert "similar to 'wrong-item-en'" in text
    assert "empty 'title'" in text and "empty 'body'" in text


def test_allow_and_pairs_options():
    rows = ml.load("id,title,language,body\nx-en,X,en,Hi {{coupon_code}}\n")
    assert any("coupon_code" in f["message"] for f in ml.lint(rows))
    assert ml.lint(rows, allowed=ml.DEFAULT_PLACEHOLDERS | {"coupon_code"}, require_pairs=False) == []


def test_pair_key():
    assert ml.pair_key({"id": "Refund-Delay-BN"}) == "refund-delay"
    assert ml.pair_key({"id": "refund_delay.en"}) == "refund_delay"


def test_missing_columns():
    try:
        ml.load("id,title\n1,x\n")
    except ValueError as exc:
        assert "language" in str(exc)
    else:
        raise AssertionError


def test_markdown_export_and_cli(tmp_path):
    md = tmp_path / "macros.md"
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "macros.csv"), "--markdown", str(md))
    assert r.returncode == 0 and "4 macros, 0 finding(s)" in r.stdout
    text = md.read_text()
    assert "## Delivery delayed - courier update (en)" in text and "পাসওয়ার্ড রিসেট" in text
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "macros-bad.csv"), "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["macros"] == 6
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "macros-bad.csv"), "--no-pairs", "--allow", "refund_amount")
    assert "refund_amount" not in r.stdout and "version" not in r.stdout
    assert run_script(SKILL, SCRIPT, "-", stdin="a,b\n1,2\n").returncode == 2

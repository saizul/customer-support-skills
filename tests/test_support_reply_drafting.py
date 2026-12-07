import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "support-reply-drafting", "reply_lint.py"
rl = load_script(SKILL, SCRIPT)


def codes(text, **kw):
    return {f["code"] for f in rl.lint(text, **kw)}


def test_good_bangla_reply_is_clean():
    text = (FIXTURES / "reply-good-bn.txt").read_text()
    assert rl.lint(text) == []
    assert rl.script_mix(text)["language"] == "bn"


def test_good_english_reply_is_clean():
    assert rl.lint((FIXTURES / "reply-good-en.txt").read_text()) == []


def test_bad_reply_has_all_problems():
    got = codes((FIXTURES / "reply-bad-en.txt").read_text())
    assert {
        "placeholder",
        "blame",
        "promise",
        "robotic",
        "vague-time",
        "greeting",
        "signoff",
        "caps",
        "exclamation",
    } <= got


def test_placeholder_variants():
    for ph in ("{name}", "{{ customer_name }}", "[ORDER ID]", "<AGENT NAME>", "XXXX"):
        assert "placeholder" in codes(f"Hi {ph}, thanks.\nRegards, Team"), ph


def test_vague_time_ok_with_concrete_time():
    assert "vague-time" not in codes("Hi Rina, we will fix it soon, by 5 pm today.\nThanks, Team")
    assert "vague-time" in codes("Hi Rina, we will fix it soon.\nThanks, Team")
    assert "vague-time" in codes("হ্যালো রিনা, শীঘ্রই সমাধান হবে।\nধন্যবাদ")
    assert "vague-time" not in codes("হ্যালো রিনা, শীঘ্রই, ২ দিনের মধ্যে সমাধান হবে।\nধন্যবাদ")


def test_bangla_promise_and_blame():
    got = codes("আসসালামু আলাইকুম, এটা আপনার ভুল। টাকা ফেরত পাবেন।\nধন্যবাদ")
    assert {"blame", "promise"} <= got


def test_allowed_acronyms_and_length():
    assert "caps" not in codes("Hi Rina, your OTP and COD order are fine.\nThanks, Team")
    assert "length" in codes("Hi Rina, " + "word " * 200 + "\nThanks, Team")
    assert "length" not in codes("Hi Rina, " + "word " * 200 + "\nThanks, Team", max_words=500)


def test_empty():
    assert codes("   ") == {"empty"}


def test_cli_json_and_exit_codes(tmp_path):
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "reply-good-bn.txt"))
    assert r.returncode == 0 and "OK" in r.stdout
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "reply-bad-en.txt"), "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["findings"]
    r = run_script(SKILL, SCRIPT, "-", "--chat", stdin="Hi Rina, done! Anything else?")
    assert r.returncode == 0, r.stdout
    assert run_script(SKILL, SCRIPT, str(tmp_path / "missing.txt")).returncode == 2

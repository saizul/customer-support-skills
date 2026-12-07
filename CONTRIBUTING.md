# Contributing to customer-support-skills

Thank you for helping! New rules, new skills, fixes, redacted fixtures and clearer docs are
all welcome. Comment on an issue before you start so nobody else picks the same one.

## Good first issues

1. triage.py: `--rules rules.json` to load company-specific keywords and SLAs
2. triage.py: detect possible incidents (same keyword cluster within an hour)
3. reply_lint.py: flag তুমি/তুই forms in Bangla replies to customers
4. reply_lint.py: `--banned phrases.txt` for brand-specific words to avoid
5. macro_lint.py: map placeholders to Zendesk and Freshdesk variable syntax on export
6. refund_window.py: read a Bangladesh public holiday list from a file
7. csat_themes.py: `--themes themes.json` to add industry dictionaries
8. New skill: help-centre article writer (see roadmap)

## Development setup

```bash
git clone https://github.com/saizul/customer-support-skills.git
cd customer-support-skills
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

## Write a new skill

1. Copy `templates/skill/` to `skills/<your-skill>/` and rename it in the frontmatter.
2. Write the description with a clear "Use when ..." sentence.
3. Keep `SKILL.md` under 400 lines; move detail to `references/`.
4. Add the skill to `.claude-plugin/marketplace.json` and add tests for its script.

## Quality bar

- Scripts are read-only, offline and standard-library only.
- Findings say what is wrong, where, and how to fix it.
- No real customer names, phone numbers, orders or messages in fixtures; use example.com and fakes.

## Pull request process

Run the validator, ruff and pytest locally, update `CHANGELOG.md` under *Unreleased*, and
describe what you tested in the PR.

# customer-support-skills

[![CI](https://github.com/saizul/customer-support-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/customer-support-skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/customer-support-skills?sort=semver)](https://github.com/saizul/customer-support-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/customer-support-skills?style=social)](https://github.com/saizul/customer-support-skills/stargazers)

**Agent Skills that turn Claude Code and Codex into a careful support teammate: replies in your brand voice in Bangla and English, a triaged queue, a clean macro library, policy-grounded refund answers, escalation handoffs and CSAT themes.**

Small e-commerce shops, SaaS teams, agencies and F-commerce pages answer the same questions
every day across email, Messenger, WhatsApp and reviews, often in two languages. These six
skills give an AI agent a repeatable way to do that work well: reply in the customer's
language without inventing facts, put the double charge before the how-to question, keep
canned responses accurate in English and Bangla, never promise a refund the policy does not
allow, and turn survey exports into the two problems worth fixing.

- **Deterministic helpers.** Five standard-library-only Python scripts lint reply drafts, triage
  ticket CSVs, validate macro libraries, compute refund windows and analyse CSAT/NPS feedback,
  with text or JSON output and CI-friendly exit codes.
- **Bilingual by design.** Keyword rules, phrase banks and macros cover Bangla script, Banglish
  and English; Bangla digits in scores are read correctly.
- **Safe by default.** Nothing is sent to customers; every draft goes back to you. Refund and
  compensation promises are flagged unless the written policy allows them.
- **Private.** Scripts are offline and read-only; customer data stays on your machine.
- **Tested.** 70+ unit tests on Python 3.10-3.13 in CI, plus a validator for the skill format
  and the plugin manifests.

## Skills

| Skill | What it does | Try asking |
| --- | --- | --- |
| [support-reply-drafting](skills/support-reply-drafting/SKILL.md) | Drafts replies in the brand voice in Bangla or English for email, chat, Messenger and reviews; lints drafts for unfilled placeholders, blame and robotic phrases, vague timelines, refund promises, missing greeting or sign-off, caps and exclamation marks | "Reply to this angry Messenger message in Bangla" |
| [support-ticket-triage](skills/support-ticket-triage/SKILL.md) | Categorises a tickets CSV (billing, refund, delivery, bug, account, how-to, complaint, spam) and assigns P1-P4 with SLA due times from English, Bangla and Banglish keywords | "Which of today's 200 tickets are urgent?" |
| [support-macro-library](skills/support-macro-library/SKILL.md) | Builds paired en/bn macros with `{{placeholders}}` from past replies; validates the CSV for unknown placeholders, missing pairs, duplicates and near-duplicates; exports a Markdown handbook | "Turn our 20 most common answers into macros in both languages" |
| [support-refund-policy-answers](skills/support-refund-policy-answers/SKILL.md) | Answers refund, return and exchange questions from the written policy; computes the last eligible day in calendar or business days with condition rules (used, final sale, damaged, wrong item) | "Can this customer still return the shoes?" |
| [support-escalation-summary](skills/support-escalation-summary/SKILL.md) | Turns a long thread into a handoff for engineering, billing, logistics or management, with timeline, evidence, the ask, a deadline and a holding reply | "Escalate this double-charge case to payments" |
| [support-csat-themes](skills/support-csat-themes/SKILL.md) | Computes CSAT or NPS from a survey export, tags comments into themes in English and Bangla, ranks negative drivers with quotes and shows the weekly trend | "What are customers unhappy about this month?" |

## Examples

```bash
# Lint a draft before sending (exit 1 on findings)
python3 skills/support-reply-drafting/scripts/reply_lint.py draft.txt

# Triage a helpdesk export into a sorted queue and a CSV
python3 skills/support-ticket-triage/scripts/triage.py tickets.csv --out triaged.csv

# Validate a bilingual macro library and export a handbook
python3 skills/support-macro-library/scripts/macro_lint.py macros.csv --markdown macros.md

# Is a return still inside a 7-day window from delivery?
python3 skills/support-refund-policy-answers/scripts/refund_window.py \
  --purchased 2026-11-20 --delivered 2026-11-24 --requested 2026-11-29 --window-days 7

# CSAT or NPS with themes and weekly trend
python3 skills/support-csat-themes/scripts/csat_themes.py feedback.csv
```

Sample triage (from `tests/fixtures/tickets.csv`):

```text
| ID | Priority | Category | Due | Subject | Why |
| T-103 | P1 | billing/payment | 2026-12-07 11:20 | Charged twice | category billing/payment; urgent signal 'Charged twice' |
| T-110 | P1 | account/login | 2026-12-07 12:30 | My account was hacked | category account/login; urgent signal 'hacked' |
| T-101 | P2 | delivery | 2026-12-07 17:00 | অর্ডার পাইনি | category delivery; blocking signal 'পাইনি' |
| T-102 | P4 | how-to | 2026-12-10 09:10 | How do I change my address? | category how-to |
```

Sample feedback analysis (from `tests/fixtures/feedback-csat.csv`):

```text
CSAT 60.0% (4-5 of 5), average 3.3 from 10 responses
| delivery | 3 | 2 | 66.7% | Parcel came 6 days late and no one updated me |
| response time | 2 | 1 | 50.0% | ৩ দিন ধরে রিপ্লাই নেই |
Weekly:
  2026-W47: CSAT 40.0% (4-5 of 5), average 2.8, n=5
  2026-W48: CSAT 80.0% (4-5 of 5), average 3.8, n=5
```

## Install

### Claude Code: plugin marketplace (recommended)

```text
/plugin marketplace add saizul/customer-support-skills
/plugin install customer-support-skills@customer-support-skills
```

Plugin skills are namespaced, e.g. `/customer-support-skills:support-ticket-triage`. Claude also picks them up when your
request matches a skill's description.

### Claude Code: copy the skills

```bash
git clone https://github.com/saizul/customer-support-skills.git
mkdir -p ~/.claude/skills && cp -r customer-support-skills/skills/* ~/.claude/skills/
```

Each release has one zip per skill and an all-skills zip under
[Releases](https://github.com/saizul/customer-support-skills/releases).

### Codex CLI

```bash
git clone https://github.com/saizul/customer-support-skills.git
mkdir -p ~/.agents/skills && cp -r customer-support-skills/skills/* ~/.agents/skills/
```

[AGENTS.md](AGENTS.md) explains how Codex and other agents should use these skills.

### Any other agent

The skills follow the open [Agent Skills format](https://agentskills.io/specification): a
folder with `SKILL.md`, `scripts/` and `references/`. Every script also works on its own
with `--help`.

## Example prompts

- "Draft a reply to this customer in Bangla; the parcel is at the Dhaka hub and arrives tomorrow."
- "Check my reply before I send it."
- "Triage this Freshdesk export and tell me what the team should do first."
- "Make English and Bangla macros for delivery delay, refund status and password reset."
- "Our policy is 7 days from delivery. The customer received it on 24 November and asked today. Eligible?"
- "Summarise this 40-message thread for the dev team as a bug report."
- "Here is last month's survey CSV. What should we fix first?"

## How skills work

At startup the agent loads only each skill's `name` and `description`. When a request
matches, it reads that `SKILL.md` and follows its workflow; `references/` is read only when
a step points to it. Scripts run as normal commands, so their output is exact and repeatable.

## FAQ

**Will the agent reply to customers on its own?**
No. Every skill ends with a draft or a report for you to review. Sending stays with you or your helpdesk.

**Does customer data leave my computer?**
The scripts are offline and read-only. Your agent reads their output; remove phone numbers,
NID and card numbers from exports you do not need, and avoid pasting customer data into chats
you do not control.

**Which helpdesks are supported?**
Any tool that exports CSV: Zendesk, Freshdesk, Help Scout, Gorgias, HubSpot, Google Sheets, a
Facebook inbox export. Column names are detected flexibly.

**Is the refund skill legal advice?**
No. It applies your written policy and does date arithmetic. It points to consumer law (for
example Bangladesh's Consumer Rights Protection Act 2009) when a case may need a lawyer.

## Roadmap

Ideas for new skills and checks (good first contributions):

- `support-kb-article` - turn frequent tickets into help-centre articles in both languages
- `support-qa-scorecard` - score agent replies against a QA rubric
- `support-sla-report` - first-response and resolution times from a helpdesk export
- `support-review-replies` - Google, Facebook and app store review responses at scale
- Bengali-language theme dictionaries for more industries (food delivery, telecom, fintech)

## Contributing

New rules, phrase banks, redacted fixtures and fixes are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md):

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py && ruff check . && ruff format --check . && pytest
```

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report security issues privately
as described in [SECURITY.md](SECURITY.md). Product names are trademarks of their owners; this project is independent.

## Author

Built by [Saizul Amin](https://saizul.com/).

## License

[MIT](LICENSE) (c) Saizul Amin

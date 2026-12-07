---
name: support-macro-library
description: Build and maintain a bilingual (English and Bangla) library of support macros, canned responses and saved replies from past tickets and replies, with {{placeholder}} variables, tags and paired en/bn versions, then validate the library CSV with a script that flags empty fields, unknown or malformed placeholders, macros missing their other-language pair, duplicate ids or titles, near-duplicate bodies and overlong replies, and exports a Markdown handbook. Use when the user asks to create, clean up, translate or audit macros, canned responses, saved replies, quick replies or templates for Zendesk, Freshdesk, Help Scout, Gmail or Facebook Messenger, or wants templates for the most frequent questions.
license: MIT
compatibility: Python 3.10+ standard library only. Offline; writes only the Markdown file named with --markdown.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Support macro library

Most support volume is the same twenty questions. A good macro library answers them in the
brand voice, in both languages, with variables the helpdesk fills in, and is reviewed like
code so it stays accurate.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Make canned responses for our most common questions"
- "Turn these 50 past replies into macros", "translate our macros to Bangla"
- "Audit our saved replies", "clean up duplicate templates"

## When not to use

- A one-off reply to a single customer: `support-reply-drafting`
- Finding which questions are most frequent in a ticket export: run `support-ticket-triage` first
- Refund rules themselves: `support-refund-policy-answers` (macros must quote the policy, not invent it)

## Workflow

1. **Find the frequent questions.** From a ticket export (triage categories), past replies,
   or the user's list. Aim for 10-25 macros covering most volume; one macro per intent.
2. **Draft each macro** following [references/macro-style.md](references/macro-style.md):
   a clear title, an id like `delivery-delay-en` / `delivery-delay-bn`, a short body with
   `{{placeholders}}` for every variable fact, and tags. Write the Bangla version as natural
   Bangla, not a word-for-word translation. Leave policy facts (windows, fees) exactly as the
   company's written policy states them; ask when unknown.
3. **Save as CSV** with the header `id,title,language,body,tags` (UTF-8). Line breaks inside
   a body are fine when the field is quoted.
4. **Validate.**
   ```bash
   python3 scripts/macro_lint.py macros.csv
   python3 scripts/macro_lint.py macros.csv --allow coupon_code,branch_name --json
   python3 scripts/macro_lint.py macros.csv --markdown macros.md
   ```
   Fix every HIGH finding. For near-duplicates, merge or make the difference explicit in the title.
   Use `--no-pairs` for an English-only or Bangla-only team.
5. **Hand over** the CSV and Markdown handbook, the list of placeholders the helpdesk must map
   (Zendesk `{{ticket.requester.first_name}}`, Freshdesk `{{ticket.contact.name}}` and so on), and
   a review date. Do not import into the helpdesk yourself unless asked.

## Output

```text
macros.csv: 18 macros (9 en, 9 bn), 0 findings
Placeholders to map: customer_name, order_id, tracking_url, eta, agent_name
Top macros: delivery-delay, refund-status, change-address, payment-deducted-no-order, login-otp
Handbook: macros.md
```

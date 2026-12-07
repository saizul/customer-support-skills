# AGENTS.md

Guidance for Codex CLI and other coding agents that use or work on this repository.

## Using the skills

The skills live in `skills/<name>/SKILL.md` and follow the Agent Skills format.

1. Pick the skill whose `description` matches the user's request:

   | Request is about | Skill |
   | --- | --- |
   | replying to a customer, tone, translating a reply, checking a draft | `support-reply-drafting` |
   | sorting, prioritising, tagging or routing many tickets | `support-ticket-triage` |
   | canned responses, macros, saved replies, templates | `support-macro-library` |
   | refund, return, exchange, cancellation eligibility | `support-refund-policy-answers` |
   | escalating, handing off, summarising a long thread, bug report from support | `support-escalation-summary` |
   | CSAT, NPS, survey or review feedback themes | `support-csat-themes` |

2. Read that `SKILL.md` completely and follow its Workflow section in order.
3. Paths such as `scripts/x.py` and `references/y.md` are relative to the skill folder.
   `${CLAUDE_SKILL_DIR}` in the text means that folder.

## Safety rules (apply to every skill)

- Never send, post or submit a reply, close a ticket or import macros without the user's
  explicit confirmation. Produce drafts.
- Never promise refunds, replacements, discounts or compensation beyond the company's written
  policy. If the policy is missing or unclear, ask the user.
- Do not invent order status, dates, amounts or policy facts; ask or leave a marked gap.
- Protect customer personal data: quote only what is needed, never repeat full phone, NID or
  card numbers, passwords or OTPs, and never ask customers for passwords or OTPs.
- Verify script output by reading the tickets or comments; keyword rules have false positives.
- Refund and consumer-law notes are not legal advice.

## Working on this repository

```bash
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

- Scripts: Python 3.10+ standard library only, `#!/usr/bin/env python3`, `argparse` with
  `--help`, `--json` for structured output, exit 0/1/2 (ok / findings / error).
- Every script needs tests in `tests/`. Use `example.com` addresses and obviously fake
  names, orders and amounts in fixtures.

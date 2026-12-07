---
name: support-ticket-triage
description: Triage a queue of customer support tickets from a CSV export (Zendesk, Freshdesk, Help Scout, Gmail, Facebook inbox or a spreadsheet) with a script that detects the columns, assigns each ticket a category (billing/payment, refund/return, delivery, bug/technical, account/login, how-to, complaint, spam/other) and a priority P1-P4 from English, Bangla and Banglish keyword rules (fraud, hacked, charged twice, টাকা কেটে গেছে, রিফান্ড, ডেলিভারি পাইনি, পাসওয়ার্ড), bumps VIP tiers and public complaints, and computes an SLA due time. Use when the user asks to triage, prioritise, sort, tag or route support tickets, emails or inbox messages, find the urgent ones, or plan who handles what today.
license: MIT
compatibility: Python 3.10+ standard library only. Offline; writes only the CSV named with --out.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Support ticket triage

Turn an unsorted queue into an ordered work list: the money, security and legal problems
first, blocked customers next, questions last. The script is deterministic keyword rules; you
review its output, correct the misfires and explain the queue.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Triage these tickets", "which of these 200 emails are urgent?"
- "Tag and route this inbox export", "sort the queue by priority"
- "What should the team handle first today?"

## When not to use

- Writing the replies: `support-reply-drafting`
- Recurring answers for frequent categories: `support-macro-library`
- Analysing satisfaction scores and comments: `support-csat-themes`

## Workflow

1. **Get the export.** A CSV with a header row. Needed: `subject` or `body`/`message`.
   Optional: `id`, `created_at`, `channel`, `tier`. Ask the user to remove phone numbers,
   card numbers and NID numbers they do not need; the script does not need them.
2. **Run the triage.**
   ```bash
   python3 scripts/triage.py tickets.csv
   python3 scripts/triage.py tickets.csv --json
   python3 scripts/triage.py tickets.csv --out triaged.csv
   ```
   Exit code 1 means at least one P1 ticket exists.
3. **Review the result.** Read every P1 and P2 ticket yourself; keyword rules miss sarcasm,
   mixed issues and new problems. Spot-check the `spam/other` bucket for real customers.
   Priority definitions, SLA defaults and routing are in
   [references/priority-matrix.md](references/priority-matrix.md); use the company's own
   SLAs when the user has them.
4. **Look for clusters.** Several tickets with the same error, courier or payment method in
   one hour usually means an incident: tell the user and suggest one status update instead of
   many replies.
5. **Present** the ordered queue, the counts by priority and category, the incidents you
   suspect, and suggested owners (billing team, courier desk, tech). Do not reply to or close
   tickets.

## Output

```text
| ID | Priority | Category | Due | Subject | Why |
| T-104 | P1 | billing/payment | 2026-12-07 11:00 | Charged twice for one order | urgent signal 'charged twice' |
| T-101 | P2 | delivery | 2026-12-07 17:00 | অর্ডার পাইনি | blocking signal 'পাইনি' |
| T-107 | P4 | how-to | 2026-12-10 09:00 | How do I change my address? | category how-to |

P1: 1, P2: 3, P3: 5, P4: 2 (total 11)
Possible incident: 3 tickets about bKash payment failures since 10:00.
```

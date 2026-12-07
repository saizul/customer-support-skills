---
name: support-escalation-summary
description: Write a structured escalation or handoff summary from a long customer conversation, ticket thread or chat transcript (English, Bangla or mixed) for engineering, billing, logistics, a team lead or management, with a one-line problem statement, customer impact, timeline, steps already tried, evidence, what is being asked of the receiving team, deadline, and a holding reply for the customer, with personal data minimised. Use when the user asks to escalate a ticket, hand a case to another team or shift, summarise a long thread, file a bug report from a support conversation, brief a manager on an angry or VIP customer, or prepare an incident note when many customers report the same problem.
license: MIT
compatibility: No scripts. Works from pasted text or exported threads.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Support escalation summary

A good escalation lets the receiving team act without reading forty messages or asking the
customer the same questions again. It is short, factual, separates facts from guesses, and
says exactly what is needed by when.

## When to use

- "Escalate this to the dev team", "write this up for billing / the courier desk"
- "Summarise this thread for my manager", "handoff note for the next shift"
- "Turn this chat into a bug report", "several customers report the same thing; write an incident note"

## When not to use

- Replying to the customer: `support-reply-drafting` (this skill only adds a holding reply)
- Deciding refund eligibility: `support-refund-policy-answers`
- Sorting a whole queue: `support-ticket-triage`

## Workflow

1. **Read the whole thread** and extract facts with their source (customer said, agent
   checked, system log). Mark anything unverified as "reported" or "unconfirmed".
2. **Choose the receiver and template** from [references/escalation-templates.md](references/escalation-templates.md):
   engineering (bug), billing or payments, logistics, management (VIP, legal, social media
   risk), or incident (many customers).
3. **Write the summary.**
   - One-line problem statement: who, what, since when, impact.
   - Severity and why (use the triage P1-P4 scale).
   - Timeline with dates and times, oldest first.
   - What was tried and the result.
   - Evidence: order or ticket ids, screenshots, error text, transaction ids (last 4 digits only).
   - The ask: the decision or action needed, the owner, the deadline.
   - Customer expectation already set ("we promised an update by 6 pm").
4. **Minimise personal data.** Use customer id or first name; no full phone numbers, NID,
   card numbers, passwords or OTPs. Link the ticket instead of pasting contact details.
5. **Add a holding reply** for the customer in their language that promises only an update
   time, not an outcome. Present both; do not post or send anything.

## Output

```text
ESCALATION to Payments | P1 | needed by 2026-12-07 16:00
Problem: Customer #C-2291 charged twice (bKash, ৳2,450 x2) for order A1042 on 6 Dec; one order created.
Impact: customer out of pocket ৳2,450; posted on our Facebook page.
Timeline: 6 Dec 21:14 payment 1 (trx ...7KQ2); 21:15 payment 2 (trx ...8LM9); 7 Dec 10:02 ticket opened.
Tried: confirmed one order in admin; gateway shows two successful payments (unconfirmed by finance).
Ask: confirm duplicate and reverse trx ...8LM9; reply with refund reference.
Customer told: update by 6 pm today.
Holding reply (bn): ... বিষয়টি আমাদের পেমেন্ট টিম দেখছে, আজ সন্ধ্যা ৬টার মধ্যে আপডেট জানাব।
```

---
name: support-refund-policy-answers
description: Answer customer refund, return, exchange, cancellation and warranty questions strictly from the company's written policy, quoting the clause that applies, with a script that computes eligibility and the last eligible day from purchase, delivery and request dates, the policy window in calendar or business days (Friday-Saturday weekend and holidays by default for Bangladesh), and condition rules such as opened, used, final sale, damaged, defective or wrong item. Use when the user asks whether a customer can get a refund or return, how many days are left, how to reply to a refund request or chargeback threat, or wants a refund policy FAQ in Bangla or English. Never promises money beyond the written policy; not legal advice.
license: MIT
compatibility: Python 3.10+ standard library only. Offline and read-only.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Refund and return policy answers

Refund replies go wrong in two ways: the agent invents a rule ("we never refund") or promises
money the policy does not allow. This skill grounds every answer in the written policy and
does the date arithmetic with a script, so the answer is consistent across agents.

The written policy is the source of truth. If there is no written policy, say so and ask the
user for the rule before answering. Consumer law can override a store policy; this is not
legal advice.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Can this customer still return the shoes?", "is this refund within policy?"
- "How do I answer this refund request?", "customer threatens a chargeback or complaint"
- "Write a refund/return FAQ from our policy", "explain the policy in Bangla"

## When not to use

- General reply tone and wording: `support-reply-drafting` (use it after the decision here)
- Writing or changing the policy itself: that is a business and legal decision; offer a
  checklist from [references/policy-checklist.md](references/policy-checklist.md) only
- Payment failures with no refund request: `support-ticket-triage` routes them to billing

## Workflow

1. **Get the policy text** (website page, terms, internal SOP). Quote the exact clause you
   rely on. Note: window length, start (purchase or delivery), calendar or business days,
   exclusions (used, final sale, hygiene items, digital goods), who pays return shipping,
   refund method and timing (original payment, bKash/Nagad, store credit; days to process).
2. **Get the case facts**: purchase date, delivery date, request date, item condition,
   reason (changed mind vs damaged, defective, wrong item), payment method.
3. **Run the check.**
   ```bash
   python3 scripts/refund_window.py --purchased 2026-11-20 --delivered 2026-11-24 \
     --requested 2026-11-29 --window-days 7
   python3 scripts/refund_window.py --purchased 2026-11-20 --delivered 2026-11-24 \
     --requested 2026-12-05 --window-days 7 --condition damaged --defect-window-days 30 --json
   python3 scripts/refund_window.py --purchased 2026-11-20 --window-days 5 --start purchase \
     --business-days --holiday 2026-12-16
   ```
   Decisions: `eligible`, `not-eligible`, `review` (missing facts, or seller fault outside the
   window). Exit code 0 only for `eligible`.
4. **Decide the answer.** Eligible: explain the steps, timeline and refund method from the
   policy. Not eligible: say so kindly, quote the rule, and offer what the policy allows
   (exchange, repair, store credit). Review: list what is missing or escalate to a lead with
   `support-escalation-summary`. Never approve exceptions yourself; the user decides.
5. **Mention consumer law when it matters.** Damaged, defective, wrong or falsely described
   goods may be protected by law regardless of the store window. In Bangladesh, consumers
   can complain to the Directorate of National Consumer Rights Protection (DNCRP) under the
   Consumer Rights Protection Act 2009. Suggest the user check with a lawyer for disputes;
   see [references/policy-checklist.md](references/policy-checklist.md).
6. **Draft the reply** with `support-reply-drafting`, in the customer's language. Do not send it.

## Output

```text
Decision: ELIGIBLE (policy section 3.1 "returns accepted within 7 days of delivery")
Last eligible day: 2026-12-01; request on 2026-11-29, 2 days left.
Next steps for the customer: return pickup within 3 working days; refund to bKash within
7 working days after inspection (policy 3.4).
Draft reply ready for review (Bangla). Not sent.
```

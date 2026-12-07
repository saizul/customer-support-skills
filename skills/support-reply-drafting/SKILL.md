---
name: support-reply-drafting
description: Draft customer support replies in the company's brand voice in Bangla script or English (mirroring Banglish only when the customer writes it), for email, live chat, Facebook Messenger, WhatsApp and app reviews, then lint the draft with a script that flags unfilled placeholders, blaming or robotic phrases, vague promises without a date, refund or compensation promises, missing greeting or sign-off, ALL CAPS and excess exclamation marks. Use when the user asks to reply to a customer, answer a complaint or review, rewrite a reply to sound friendlier or more on-brand, translate a reply between Bangla and English, or check a draft before sending. Drafts only; nothing is sent without the user's confirmation.
license: MIT
compatibility: Python 3.10+ standard library only. Offline and read-only.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Support reply drafting

Write the reply a good senior agent would send: it answers the actual question, says what
happens next and when, and sounds like the brand, in the customer's language. Then lint it
so the mechanical mistakes (a left-over `{name}`, a promised refund nobody approved) never
reach the customer.

Never send, post or submit a reply yourself. Hand the final draft to the user.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Reply to this customer", "draft an answer to this complaint", "respond to this 1-star review"
- "Make this reply friendlier / shorter / more professional / match our tone"
- "Write this in Bangla", "translate the reply to English", Messenger or WhatsApp replies
- "Check my reply before I send it"

## When not to use

- Refund, return or exchange eligibility: `support-refund-policy-answers` decides first, then draft here
- Sorting a queue of many tickets: `support-ticket-triage`
- Reusable templates for frequent questions: `support-macro-library`
- Handing a case to another team: `support-escalation-summary`

## Workflow

1. **Collect context.** The customer's message (whole thread if any), order or account facts
   the user gives you, the channel (email, chat, social, review), and the brand voice. If the
   company has a voice guide, use it; otherwise use [references/voice-guide.md](references/voice-guide.md).
   Do not invent order status, dates, amounts or policy. Ask, or leave a clearly marked gap.
2. **Pick the language.** Reply in the customer's language. Bangla in Bangla script; if the
   customer wrote Banglish (Bangla in Latin letters), reply in Bangla script unless the brand
   guide says to mirror Banglish. English stays English. Keep product names, order IDs and
   amounts (৳1,250 / BDT 1,250) exactly as in the source.
3. **Structure the reply.**
   - Greeting with the name; one line that shows you understood the problem (acknowledge, do
     not over-apologise; one sincere apology when the company was at fault).
   - The answer or the fix, in steps if the customer must do something.
   - The next step with an owner and a time frame ("within 2 working days", "by Thursday").
   - Sign-off with agent or team name.
   Chat and Messenger: 1-3 short messages, no formal sign-off. Public reviews: short, no
   personal data, move details to a private channel.
4. **Respect the policy line.** Never promise a refund, replacement, discount or
   compensation unless the user confirms it is allowed and approved. Use wording like
   "I have asked our team to review a refund and will update you by ...".
5. **Lint the draft.**
   ```bash
   python3 scripts/reply_lint.py draft.txt
   python3 scripts/reply_lint.py draft.txt --chat          # live chat: 80 words, no sign-off
   python3 scripts/reply_lint.py - --json < draft.txt
   ```
   Fix every HIGH finding. Medium and low findings are judgment calls; explain any you keep.
6. **Offer variants when useful**: a shorter chat version, or the same reply in the other
   language. Present the final draft and wait for the user to send it.

## Output

```text
Draft (Bangla, Messenger):
আসসালামু আলাইকুম রাহিম ভাই, অর্ডার #A1042 দেরিতে পৌঁছানোর জন্য দুঃখিত।
কুরিয়ার জানিয়েছে পার্সেলটি আজ ঢাকা হাবে আছে; আগামীকাল সন্ধ্যা ৭টার মধ্যে ডেলিভারি হবে।
দেরি হলে এই নম্বরে জানাবেন, আমি নিজে ফলো আপ করব। - নাদিয়া, সাপোর্ট টিম

Lint: OK (no findings). Facts used: order #A1042, courier update from the user.
Not sent; copy it into Messenger when you are happy with it.
```

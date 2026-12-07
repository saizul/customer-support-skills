---
name: support-csat-themes
description: Analyse customer satisfaction feedback from a CSV export (CSAT 1-5, NPS 0-10, star ratings, post-chat surveys, Google Forms, Typeform, Zendesk or Freshdesk satisfaction ratings, app reviews) with a script that detects the score, comment and date columns and the scale, computes CSAT percent or NPS, tags English and Bangla comments into themes (delivery, product quality, price and value, support experience, response time, refund and return, payment, app and website, packaging), ranks the themes that drive negative scores with short example quotes, and shows the weekly trend. Use when the user asks what customers are unhappy about, to summarise survey or review feedback, calculate CSAT or NPS, find feedback themes or pain points, or prepare a monthly support quality report.
license: MIT
compatibility: Python 3.10+ standard library only. Offline and read-only.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# CSAT and feedback themes

Scores tell you whether customers are happy; comments tell you why. This skill computes the
score correctly for the scale, groups comments into themes in both languages, and points at
the two or three problems worth fixing first, with real quotes as evidence.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "What are customers complaining about this month?", "summarise this survey export"
- "Calculate our CSAT / NPS", "is satisfaction getting better week by week?"
- "Monthly support quality report", "themes in our Play Store reviews"

## When not to use

- Sorting open tickets for action: `support-ticket-triage`
- Replying to an individual reviewer: `support-reply-drafting`

## Workflow

1. **Get the export** as CSV with a header row: a score column (score, rating, csat, nps,
   stars), and ideally a comment and a date column. Remove names, emails and phone numbers
   first; the analysis does not need them.
2. **Run the analysis.**
   ```bash
   python3 scripts/csat_themes.py feedback.csv
   python3 scripts/csat_themes.py feedback.csv --scale nps --json
   python3 scripts/csat_themes.py feedback.csv --target 85   # exit 1 when CSAT is below 85%
   ```
   The scale is detected (any 0 or score above 5 means NPS 0-10); force it with `--scale`.
3. **Check the tagging.** Read a sample of untagged comments and of each top theme. Keyword
   tagging misses sarcasm and new topics; add brand words (courier names, product names) to
   `THEMES` in the script if a theme is clearly missing. Definitions and caveats are in
   [references/metrics.md](references/metrics.md).
4. **Interpret.** Lead with the score and its trend, then the top negative themes by count and
   share, each with one or two short quotes (no names). Separate what support controls
   (response time, tone) from what other teams own (delivery, product, pricing).
5. **Recommend** two or three concrete actions with an owner, and what to measure next month.
   Note small samples (under 30 responses per week) before calling a trend.

## Output

```text
CSAT 72.0% (4-5 of 5), average 3.84 from 25 responses
| Theme | Mentions | Negative | Negative share | Example |
| delivery | 9 | 5 | 55.6% | Parcel came 6 days late and no one updated me |
| response time | 6 | 3 | 50.0% | ৩ দিন ধরে রিপ্লাই নেই |
Weekly: 2026-W47 66.7% -> 2026-W48 80.0%
Actions: courier SLA review with logistics; first-reply target under 4 hours on Messenger.
```

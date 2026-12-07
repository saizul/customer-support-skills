# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-07

### Added

- `support-reply-drafting`: brand-voice replies in Bangla and English with a phrase bank and channel rules; `reply_lint.py` flags placeholders, blame and robotic phrases, vague timelines, refund promises, missing greeting or sign-off, caps, exclamation marks and length
- `support-ticket-triage`: `triage.py` assigns categories and P1-P4 priorities with SLA due times from English, Bangla and Banglish keyword rules, VIP tiers and public channels
- `support-macro-library`: macro style guide and `macro_lint.py` for placeholder, language-pair, duplicate and near-duplicate checks with Markdown export
- `support-refund-policy-answers`: policy-grounded answers and `refund_window.py` for calendar or business-day windows, holidays and condition rules
- `support-escalation-summary`: handoff templates for engineering, billing, logistics, management and incidents
- `support-csat-themes`: `csat_themes.py` for CSAT and NPS, bilingual theme tagging, negative drivers with quotes and weekly trend
- Skill validator, plugin manifests, CI and release workflow.

[Unreleased]: https://github.com/saizul/customer-support-skills/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/saizul/customer-support-skills/releases/tag/v0.1.0

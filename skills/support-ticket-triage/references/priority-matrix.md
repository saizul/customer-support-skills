# Priority matrix and SLA defaults

| Priority | Meaning | Examples | Default first-response SLA |
| --- | --- | --- | --- |
| P1 | Money, security, legal or outage risk | hacked account, unauthorised or double charge, fraud claim, legal threat, consumer complaint to authority, site down for everyone | 2 hours |
| P2 | Customer blocked or out of pocket | cannot log in, payment deducted but order not placed, parcel not received past promised date, VIP customer issue | 8 hours |
| P3 | Problem with a workaround | refund or return request, late delivery inside the window, bug with a workaround, complaint | 24 hours |
| P4 | Question or low impact | how-to, product question, feature request, spam | 72 hours |

The script's base priority per category: billing/payment and account/login P2; refund/return,
delivery, bug/technical and complaint P3; how-to and spam/other P4. Then:

- any P1 signal sets P1;
- a blocking signal raises P3/P4 to P2;
- a VIP tier (vip, enterprise, premium, gold, platinum, business, pro) raises one level;
- a complaint on a public channel (Facebook comment, review sites, app stores) raises one level.

## Routing suggestions

| Category | Owner |
| --- | --- |
| billing/payment | Billing or finance desk; check the payment gateway (bKash, Nagad, card) dashboard first |
| refund/return | Support lead, using `support-refund-policy-answers` |
| delivery | Logistics or courier desk; have the tracking ID ready |
| account/login | Support with account access; never ask for passwords or OTPs |
| bug/technical | Product or engineering, using `support-escalation-summary` |
| complaint | Senior agent or team lead |
| how-to | Any agent; good candidates for macros |

## Bangla and Banglish signals

The rules include common phrases: টাকা কেটে গেছে / taka kete geche (deducted), দুইবার টাকা
(charged twice), রিফান্ড, ফেরত, ডেলিভারি, পার্সেল, পাইনি / pai ni (not received), পাসওয়ার্ড,
লগইন, হ্যাক, কাজ করছে না (not working), অভিযোগ (complaint), কিভাবে / kivabe (how).
Add brand-specific words (product names, courier names) by extending `CATEGORIES` in the script.

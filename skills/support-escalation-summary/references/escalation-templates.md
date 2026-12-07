# Escalation templates

## Engineering (bug)

```text
Title: [area] short description of the failure
Severity: P1-P4 and why | Customers affected: n (ticket ids)
Steps to reproduce: 1. ... 2. ... 3. ...
Expected / actual:
Environment: app version, OS, browser, device, network (mobile data / Wi-Fi), account type
Error text or screenshot:
First reported / still happening:
Workaround given to customers:
Ask and deadline:
```

## Billing or payments

```text
Customer id | order id | payment method (bKash, Nagad, card, bank, COD)
Amounts and transaction ids (last 4 characters only) with timestamps
What the gateway shows vs what our system shows
Ask: refund, reversal, manual order creation, invoice correction
Customer told: ...
```

## Logistics or courier

```text
Order id | courier | tracking id | promised date | current status and location
Customer issue: late, lost, damaged, wrong item, failed delivery, COD dispute
Ask: locate, reattempt, return to sender, claim; deadline
```

## Management (VIP, legal, reputation)

```text
Why it needs a manager: VIP / legal threat / authority complaint / public post reach / repeat failure
Customer history: orders, previous tickets, lifetime value if known
Options with cost and risk: A) ... B) ... C) ...
Recommendation and the decision needed by:
```

## Incident (many customers)

```text
Start time | symptoms | customers and tickets so far | trend (rising / stable)
Suspected cause (unconfirmed) | owner investigating
Customer-facing status message (en + bn) | next update time
```

## Holding replies

- en: "Thanks for your patience. I've passed this to our payments team with all the details,
  and I'll update you by 6 pm today."
- bn: "ধৈর্য ধরার জন্য ধন্যবাদ। সব তথ্যসহ বিষয়টি আমাদের পেমেন্ট টিমকে জানিয়েছি, আজ সন্ধ্যা ৬টার মধ্যে আপডেট জানাব।"
